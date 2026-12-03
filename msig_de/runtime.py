"""Pipeline runtime: run registry, task instrumentation, retry with backoff, timeout, metrics.

Every pipeline task is wrapped by `run_task`, which:
  * records monitoring.task_runs (status, attempt, duration, rows in/out, sanitized error)
  * retries TRANSIENT errors (connection drops, timeouts) with exponential backoff + jitter
  * does NOT retry deterministic errors (data/quality/logic) — retrying them only wastes time
  * enforces a wall-clock timeout (SIGALRM, POSIX only)
  * emits structured logs and metrics (monitoring.metrics; exported by the Prometheus exporter)
State between tasks lives in PostgreSQL + run folder, so tasks can run as separate processes
(Airflow tasks) or in one process (python runner) with identical behaviour.
"""
from __future__ import annotations

import json
import random
import re
import signal
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from sqlalchemy import text
from sqlalchemy.exc import DBAPIError, OperationalError

from .config import CFG, PATHS
from .db import get_engine
from .logging_utils import get_logger, log_event
from .security import sanitize_text

log = get_logger("pipeline")


class TransientError(Exception):
    """Errors worth retrying (network blips, lock timeouts, temporary unavailability)."""


class QualityGateBlocked(Exception):
    """Deterministic: publication blocked by CRITICAL data-quality findings. Never retried."""


class TaskTimeout(Exception):
    pass


def new_run_id(prefix: str = "run") -> str:
    return f"{prefix}_{datetime.now(timezone.utc):%Y%m%dT%H%M%S}_{uuid.uuid4().hex[:6]}"


def safe_run_id(raw: str) -> str:
    """Airflow run_ids contain ':' and '+'; normalize to a filesystem/SQL-safe id."""
    return re.sub(r"[^A-Za-z0-9_\-]", "_", raw)[:80]


def run_dir(run_id: str) -> Path:
    p = PATHS.runtime / "runs" / run_id
    p.mkdir(parents=True, exist_ok=True)
    return p


def start_run(run_id: str, pipeline_name: str, run_type: str, dataset_version: str | None = None,
              orchestrator: str = "python", scenario: str | None = None) -> None:
    with get_engine().begin() as c:
        c.execute(text("""
            INSERT INTO monitoring.pipeline_runs (run_id, pipeline_name, run_type, dataset_version, orchestrator,
                                                  status, scenario)
            VALUES (:r, :p, :t, :v, :o, 'RUNNING', :s)
            ON CONFLICT (run_id) DO UPDATE SET status = 'RUNNING', ended_at = NULL, error_summary = NULL"""),
            {"r": run_id, "p": pipeline_name, "t": run_type, "v": dataset_version, "o": orchestrator, "s": scenario})
    log_event(log, f"Run started: {pipeline_name} ({run_type})", run_id=run_id, stage="run", status="RUNNING")


def finish_run(run_id: str, status: str, error: str | None = None, gate_decision: str | None = None) -> None:
    with get_engine().begin() as c:
        c.execute(text("""
            UPDATE monitoring.pipeline_runs
               SET status = :s, ended_at = now(), error_summary = :e,
                   gate_decision = COALESCE(:g, gate_decision),
                   duration_seconds = EXTRACT(EPOCH FROM now() - started_at)
             WHERE run_id = :r"""), {"s": status, "e": sanitize_text(error or "", 2000) or None,
                                     "g": gate_decision, "r": run_id})
    log_event(log, f"Run finished: {status}", run_id=run_id, stage="run", status=status,
              level="INFO" if status == "SUCCESS" else "ERROR")


def record_metric(run_id: str | None, task_id: str | None, name: str, value: float, unit: str = "",
                  labels: dict | None = None) -> None:
    with get_engine().begin() as c:
        c.execute(text("""INSERT INTO monitoring.metrics (run_id, task_id, metric_name, metric_value, unit, labels)
                          VALUES (:r, :t, :n, :v, :u, CAST(:l AS JSONB))"""),
                  {"r": run_id, "t": task_id, "n": name, "v": float(value), "u": unit,
                   "l": json.dumps(labels or {})})


def raise_alert(run_id: str | None, name: str, severity: str, message: str) -> None:
    with get_engine().begin() as c:
        c.execute(text("""INSERT INTO monitoring.alerts (run_id, alert_name, severity, message)
                          VALUES (:r, :n, :s, :m)"""),
                  {"r": run_id, "n": name, "s": severity, "m": sanitize_text(message, 1000)})
    log_event(log, f"ALERT {name}: {message}", run_id=run_id, stage="alert", status="FIRING",
              level="WARNING" if severity in ("INFO", "WARNING") else "ERROR")


@contextmanager
def time_limit(seconds: int):
    def _handler(signum, frame):
        raise TaskTimeout(f"Task exceeded timeout of {seconds}s")
    try:
        old = signal.signal(signal.SIGALRM, _handler)
        signal.alarm(int(seconds))
        has_alarm = True
    except (ValueError, AttributeError):  # not main thread / non-POSIX
        has_alarm = False
    try:
        yield
    finally:
        if has_alarm:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, old)


def _is_transient(exc: BaseException) -> bool:
    if isinstance(exc, (TransientError, TaskTimeout)):
        return True
    if isinstance(exc, OperationalError):
        return True
    if isinstance(exc, DBAPIError) and getattr(exc, "connection_invalidated", False):
        return True
    return False


def _task_row(run_id, task_id, attempt, status, started, rows_in=None, rows_out=None, error=None):
    with get_engine().begin() as c:
        c.execute(text("""
            INSERT INTO monitoring.task_runs (run_id, task_id, attempt, status, started_at, ended_at,
                                              duration_seconds, rows_in, rows_out, error_message)
            VALUES (:r, :t, :a, :s, :st, CASE WHEN :s = 'RUNNING' THEN NULL ELSE now() END,
                    CASE WHEN :s = 'RUNNING' THEN NULL ELSE EXTRACT(EPOCH FROM now() - :st) END, :ri, :ro, :e)
            ON CONFLICT (run_id, task_id, attempt) DO UPDATE SET status = EXCLUDED.status,
                ended_at = EXCLUDED.ended_at, duration_seconds = EXCLUDED.duration_seconds,
                rows_in = EXCLUDED.rows_in, rows_out = EXCLUDED.rows_out, error_message = EXCLUDED.error_message"""),
            {"r": run_id, "t": task_id, "a": attempt, "s": status, "st": started, "ri": rows_in, "ro": rows_out,
             "e": sanitize_text(error, 2000) if error else None})


def run_task(run_id: str, task_id: str, fn: Callable[[], dict | None], *, retries: int | None = None,
             timeout: int | None = None) -> dict:
    """Execute `fn` with instrumentation. `fn` returns a dict (may contain rows_in/rows_out)."""
    rcfg = CFG["pipeline"]["retry"]
    max_attempts = retries if retries is not None else rcfg["max_attempts"]
    timeout = timeout or CFG["pipeline"]["task_timeout_seconds"]
    with get_engine().connect() as c:
        prev = c.execute(text("SELECT COALESCE(MAX(attempt), 0) FROM monitoring.task_runs "
                              "WHERE run_id = :r AND task_id = :t"), {"r": run_id, "t": task_id}).scalar()
    for i in range(1, max_attempts + 1):
        attempt = prev + i
        started = datetime.now(timezone.utc)
        _task_row(run_id, task_id, attempt, "RUNNING", started)
        log_event(log, f"Task {task_id} attempt {attempt} started", run_id=run_id, task_id=task_id,
                  stage=task_id, status="RUNNING")
        t0 = time.time()
        try:
            with time_limit(timeout):
                result = fn() or {}
            dur = time.time() - t0
            _task_row(run_id, task_id, attempt, "SUCCESS", started, result.get("rows_in"), result.get("rows_out"))
            record_metric(run_id, task_id, "task_duration_seconds", dur, "s", {"task": task_id})
            log_event(log, f"Task {task_id} succeeded in {dur:.2f}s", run_id=run_id, task_id=task_id,
                      stage=task_id, status="SUCCESS", data={k: v for k, v in result.items() if k != "frame"})
            return result
        except Exception as exc:  # noqa: BLE001 — classify, record, then retry or re-raise
            err = f"{type(exc).__name__}: {exc}"
            transient = _is_transient(exc)
            status = "RETRY" if transient and i < max_attempts else "FAILED"
            _task_row(run_id, task_id, attempt, status, started, error=err)
            record_metric(run_id, task_id, "task_failures_total", 1, "count",
                          {"task": task_id, "transient": transient})
            log_event(log, f"Task {task_id} attempt {attempt} {status}: {err}", level="ERROR", run_id=run_id,
                      task_id=task_id, stage=task_id, status=status)
            if status == "FAILED":
                raise
            delay = min(rcfg["max_delay_seconds"], rcfg["base_delay_seconds"] * 2 ** (i - 1)) * (0.5 + random.random())
            record_metric(run_id, task_id, "task_retries_total", 1, "count", {"task": task_id})
            time.sleep(delay)
    raise RuntimeError("unreachable")


def save_json(run_id: str, name: str, payload) -> Path:
    p = run_dir(run_id) / f"{name}.json"
    p.write_text(json.dumps(payload, indent=2, default=str))
    return p


def load_json(run_id: str, name: str, default=None):
    p = run_dir(run_id) / f"{name}.json"
    return json.loads(p.read_text()) if p.exists() else default
