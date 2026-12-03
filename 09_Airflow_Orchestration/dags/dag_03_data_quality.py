"""DAG 3 — Data quality pipeline (M3): profiling and Great Expectations in PARALLEL, then custom rules,
quarantine and the gate decision, plus the generated checklist. Validation-only: nothing is published and
no watermark is committed."""
from datetime import datetime

from airflow import DAG
from airflow.operators.bash import BashOperator
from msig_common import DEFAULT_ARGS, PROJECT, PY, RUN, init_task, pipeline_task

with DAG("msig_03_data_quality", description="Profiling + Great Expectations + rules + quarantine",
         start_date=datetime(2026, 1, 1), schedule=None, catchup=False, default_args=DEFAULT_ARGS,
         tags=["msig", "M3", "data-quality"], doc_md=__doc__) as dag:
    init = init_task("INCREMENTAL", "airflow_dq_only")
    extract, raw, transform = (pipeline_task(t) for t in ("incremental_extract", "raw_staging", "transform"))
    profile, gx, metrics = (pipeline_task(t) for t in ("profile", "great_expectations", "batch_metrics"))
    gate = pipeline_task("quality_gate")
    checklist = BashOperator(task_id="dq_checklist_report", bash_command=(
        f'cd "{PROJECT}" && "{PY}" 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py --run-id {RUN} '
        '| tail -c 2000'))
    finalize = pipeline_task("finalize")
    init >> extract >> raw >> transform >> [profile, gx, metrics] >> gate >> checklist >> finalize
