"""Shared helpers for the MSIG training DAGs (not a DAG itself).

Every pipeline task runs `python -m msig_de.pipeline task <task_id>` in the PROJECT virtualenv through a
BashOperator. This isolates pipeline dependencies (pandas, scikit-learn, GX) from Airflow's own pinned
dependencies and keeps task logic identical between Airflow and the local python runner.
"""
from __future__ import annotations

import os
from datetime import timedelta
from pathlib import Path

from airflow.operators.bash import BashOperator

PROJECT = Path(os.environ.get("MSIG_PROJECT_ROOT", Path(__file__).resolve().parents[2]))
PY = PROJECT / ".venv" / "bin" / "python"
RUN = '"{{ run_id }}"'

DEFAULT_ARGS = {
    "owner": "data-engineering-training",
    "retries": 1,                              # Airflow-level retry (task process failure)
    "retry_delay": timedelta(seconds=5),
    "retry_exponential_backoff": True,
    "max_retry_delay": timedelta(seconds=30),
    "execution_timeout": timedelta(minutes=10),
}


def pipeline_task(task_id: str, extra: str = "", **kwargs) -> BashOperator:
    cmd = f'cd "{PROJECT}" && "{PY}" -m msig_de.pipeline task {task_id} --run-id {RUN} {extra}'
    return BashOperator(task_id=task_id, bash_command=cmd, **kwargs)


def training_task(cli_task: str, task_id: str | None = None, extra: str = "", **kwargs) -> BashOperator:
    cmd = f'cd "{PROJECT}" && "{PY}" -m msig_de.training_tasks {cli_task} --run-id {RUN} {extra}'
    return BashOperator(task_id=task_id or cli_task, bash_command=cmd, **kwargs)


def gate_decision(run_id: str) -> str | None:
    """Read the gate decision through an Airflow Connection (read-only monitoring login)."""
    import re

    from airflow.providers.postgres.hooks.postgres import PostgresHook
    rid = re.sub(r"[^A-Za-z0-9_\\-]", "_", run_id)[:80]
    row = PostgresHook(postgres_conn_id="msig_monitoring_db").get_first(
        "SELECT gate_decision FROM monitoring.pipeline_runs WHERE run_id = %s", parameters=(rid,))
    return row[0] if row else None


def init_task(mode: str, scenario: str) -> BashOperator:
    extra = (f"--mode {mode} --scenario {scenario} --orchestrator airflow "
             "{% if dag_run.conf.get('inject') %}--inject {{ dag_run.conf.get('inject') }}{% endif %}")
    return pipeline_task("initialize", extra)
