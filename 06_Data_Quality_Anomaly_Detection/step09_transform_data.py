"""step09_transform_data.py — Run the raw → typed transform for an existing run (standalone stage).

Objective : Demonstrate casting, cleansing (trim/upper/synonym mapping/phone normalization) and in-batch
            version collapse independently of the full pipeline.
Input     : staging.raw_* rows of --run-id (created by extract + raw staging, e.g. step04/05 or Airflow)
Logic     : msig_de.etl.transform(run_id) via the instrumented task runner (task_runs + metrics)
Output    : staging.stg_* for the run; JSON summary of casts / cleansing / collapsed versions
Command   : python 06_Data_Quality_Anomaly_Detection/step09_transform_data.py --run-id <RUN_ID>
            (latest run if omitted)
"""
from __future__ import annotations

import argparse
import json

from msig_de.db import scalar
from msig_de.pipeline import run_single_task

ap = argparse.ArgumentParser()
ap.add_argument("--run-id")
a = ap.parse_args()
run_id = a.run_id or scalar("SELECT run_id FROM monitoring.pipeline_runs ORDER BY started_at DESC LIMIT 1")
print(json.dumps(run_single_task("transform", run_id), indent=2, default=str))
