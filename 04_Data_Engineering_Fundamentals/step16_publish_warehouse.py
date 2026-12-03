"""step16_publish_warehouse.py — Publish a validated run to the star schema, refresh marts, reconcile.

Objective : Standalone demonstration of the publication stage: gate check → idempotent upserts in ONE
            transaction (msig_publisher role, no source access) → ELT mart refresh → reconciliation.
Command   : python 04_Data_Engineering_Fundamentals/step16_publish_warehouse.py [--run-id RUN_ID]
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
out = {t: run_single_task(t, run_id) for t in ("warehouse_publish", "refresh_data_marts", "reconciliation")}
print(json.dumps(out, indent=2, default=str))
