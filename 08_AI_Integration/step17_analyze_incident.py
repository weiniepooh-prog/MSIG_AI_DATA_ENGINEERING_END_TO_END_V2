"""step17_analyze_incident.py — Sanitized LLM incident diagnosis for a failed/blocked run.

Objective : Build sanitized evidence (no secrets/PII, injection-filtered log text, approved schema metadata),
            call the LLM (REAL_API via OpenRouter/Anthropic, or OFFLINE_MOCK), validate structured JSON output,
            store the interaction for audit and request human review. No automatic remediation.
Config    : .env LLM_MODE=REAL_API|OFFLINE_MOCK, LLM_PROVIDER=openrouter|anthropic, LLM_MODEL ; --mode overrides
Command   : python 08_AI_Integration/step17_analyze_incident.py --run-id RUN_ID [--mode OFFLINE_MOCK]
"""
from __future__ import annotations

import argparse
import json
import os

from msig_de.db import scalar
from msig_de.runtime import load_json

ap = argparse.ArgumentParser()
ap.add_argument("--run-id")
ap.add_argument("--mode", choices=["REAL_API", "OFFLINE_MOCK"])
a = ap.parse_args()
if a.mode:
    os.environ["LLM_MODE"] = a.mode
from msig_de.pipeline import run_single_task  # noqa: E402

run_id = a.run_id or scalar("SELECT run_id FROM monitoring.pipeline_runs WHERE status IN ('FAILED','BLOCKED') "
                            "ORDER BY started_at DESC LIMIT 1")
if not load_json(run_id, "incident"):
    run_single_task("create_incident", run_id)
print(json.dumps(run_single_task("llm_diagnosis", run_id), indent=2, default=str))
