"""Structured JSON logging with mandatory sanitization.

Every record contains: timestamp, level/severity, run_id, task_id, stage, status, message.
Messages pass through security.sanitize_text, so secrets and PII never reach log files.
Logs are written to 13_Infrastructure/runtime/logs/<logger>.jsonl and to stderr.
"""
from __future__ import annotations

import json
import logging
import sys
from datetime import datetime, timezone

from .config import PATHS
from .security import sanitize_text

LOG_DIR = PATHS.runtime / "logs"


def _sanitize_obj(obj, depth: int = 0):
    """Sanitize structured log data value-by-value (keeps valid JSON).

    Redacting the serialized JSON string instead could replace an unquoted number (e.g. an amount with
    10+ digits) by a bare token and break JSON parsing, which silently dropped the log record.
    """
    if depth > 20:
        return "[TRUNCATED_DEPTH]"
    if isinstance(obj, dict):
        return {sanitize_text(str(k)): _sanitize_obj(v, depth + 1) for k, v in obj.items()}
    if isinstance(obj, (list, tuple, set)):
        return [_sanitize_obj(v, depth + 1) for v in obj]
    if obj is None or isinstance(obj, (bool, float)):
        return obj
    if isinstance(obj, int):
        return "[REDACTED_NUMBER]" if len(str(abs(obj))) >= 16 else obj   # NIK-like identifiers
    return sanitize_text(str(obj), max_chars=4000)


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
            "severity": record.levelname,
            "logger": record.name,
            "run_id": getattr(record, "run_id", None),
            "task_id": getattr(record, "task_id", None),
            "stage": getattr(record, "stage", None),
            "status": getattr(record, "status", None),
            "message": sanitize_text(record.getMessage(), max_chars=4000),
        }
        extra = getattr(record, "data", None)
        if extra:
            payload["data"] = _sanitize_obj(extra)
        if record.exc_info:
            payload["error"] = sanitize_text(self.formatException(record.exc_info), max_chars=4000)
        return json.dumps(payload, default=str)


def get_logger(name: str = "msig_de") -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    logger.setLevel(logging.INFO)
    fmt = JsonFormatter()
    fh = logging.FileHandler(LOG_DIR / f"{name.replace('.', '_')}.jsonl", encoding="utf-8")
    fh.setFormatter(fmt)
    sh = logging.StreamHandler(sys.stderr)
    sh.setFormatter(fmt)
    logger.addHandler(fh)
    logger.addHandler(sh)
    logger.propagate = False
    return logger


def log_event(logger: logging.Logger, message: str, *, level: str = "INFO", run_id=None, task_id=None,
              stage=None, status=None, data: dict | None = None) -> None:
    logger.log(getattr(logging, level), message,
               extra={"run_id": run_id, "task_id": task_id, "stage": stage, "status": status, "data": data})
