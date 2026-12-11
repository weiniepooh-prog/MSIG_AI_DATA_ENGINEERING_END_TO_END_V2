"""DAG 2 — Incremental load with watermark commit (M1).

simulate_source_activity (conf: simulate_days, inject_source) → extract changes since COMMITTED watermark →
ShortCircuit when nothing changed (downstream SKIPPED, run still succeeds) → transform → gate → publish →
reconcile → commit watermark (only after publish + reconciliation succeeded) → finalize.
"""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import ShortCircuitOperator
from msig_common import DEFAULT_ARGS, PROJECT, PY, init_task, pipeline_task


def _has_changes(ti=None):
    """Callable ShortCircuit: True bila incremental_extract mengeluarkan rows_out > 0.

    Membaca hasil JSON task tersebut dari XCom; bila False, semua task hilir di-SKIP (run tetap success).
    """
    import json
    out = ti.xcom_pull(task_ids="incremental_extract") or "{}"
    return json.loads(out).get("rows_out", 0) > 0


with DAG("msig_02_incremental_watermark", description="Incremental load with composite watermark",
         start_date=datetime(2026, 1, 1), schedule=timedelta(hours=1), catchup=False, max_active_runs=1,
         default_args=DEFAULT_ARGS, tags=["msig", "M1", "incremental"], doc_md=__doc__) as dag:
    simulate = BashOperator(
        task_id="simulate_source_activity",
        bash_command=(f'cd "{PROJECT}" && "{PY}" -c "import json;from msig_de.simulator import simulate_batch;'
                      "print(json.dumps([simulate_batch(inject={{ (dag_run.conf.get('inject_source') | tojson) if dag_run.conf.get('inject_source') else 'None' }}) "
                      "for _ in range({{ dag_run.conf.get('simulate_days', 1) }})]))\""))
    init = init_task("INCREMENTAL", "airflow_incremental")
    extract = pipeline_task("incremental_extract")
    changed = ShortCircuitOperator(task_id="has_changes", python_callable=_has_changes)
    chain = [pipeline_task(t) for t in ("schema_validation", "raw_staging", "transform", "quality_gate",
                                        "warehouse_publish", "refresh_data_marts", "reconciliation",
                                        "commit_watermark", "update_metrics", "finalize")]
    simulate >> init >> extract >> changed >> chain[0]
    for a, b in zip(chain, chain[1:]):
        a >> b
