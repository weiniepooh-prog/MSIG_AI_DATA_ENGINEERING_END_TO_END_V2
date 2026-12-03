"""step14_enrich_claim_data.py — Score claims of a run with the ACTIVE risk model and write the enrichment.

Adds claim_risk_score, claim_risk_category (LOW/MEDIUM/HIGH via config thresholds), model_version and
inference_timestamp to staging.enriched_claims (published to warehouse.fact_claim by the publish task).
Command   : python 08_AI_Integration/step14_enrich_claim_data.py [--run-id RUN_ID]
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
print(json.dumps({"classification": run_single_task("claim_risk_classification", run_id),
                  "enrichment": run_single_task("enrich", run_id)}, indent=2, default=str))
