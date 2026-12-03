"""DAG 1 — Basic ETL (M1/M5): a linear FULL load without AI tasks. Shows dependencies, logs, retries."""
from datetime import datetime

from airflow import DAG
from msig_common import DEFAULT_ARGS, init_task, pipeline_task

with DAG("msig_01_basic_etl", description="Basic full-load ETL (synthetic insurance claims)",
         start_date=datetime(2026, 1, 1), schedule=None, catchup=False, default_args=DEFAULT_ARGS,
         tags=["msig", "M1", "etl"], doc_md=__doc__) as dag:
    init = init_task("FULL", "airflow_basic_etl")
    steps = [pipeline_task(t) for t in ("incremental_extract", "schema_validation", "raw_staging", "transform",
                                        "quality_gate", "warehouse_publish", "refresh_data_marts", "reconciliation",
                                        "commit_watermark", "finalize")]
    prev = init
    for s in steps:
        prev >> s
        prev = s
