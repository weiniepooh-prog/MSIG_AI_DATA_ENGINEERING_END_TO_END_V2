"""step12_detect_anomaly.py — Routine anomaly inference on batch metrics (separate from training).

Objective : Score batches with the ACTIVE model + robust seasonal detector; store score, flag, model_version,
            detection timestamp and review status. Anomalies trigger investigation, never rejection.
Config    : --dates 2026-07-01 2026-07-02 (default: all batches) ; --run-id for traceability
Output    : monitoring.anomaly_results ; printed summary of flagged batches
Command   : python 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py --dates 2026-07-03
"""
from __future__ import annotations

import argparse
import json

from msig_de.anomaly_model import infer
from msig_de.runtime import new_run_id

ap = argparse.ArgumentParser()
ap.add_argument("--dates", nargs="*")
ap.add_argument("--run-id")
a = ap.parse_args()
res = infer(a.run_id or new_run_id("detect"), full=not a.dates, dates=a.dates)
print(json.dumps(res, indent=2, default=str))
