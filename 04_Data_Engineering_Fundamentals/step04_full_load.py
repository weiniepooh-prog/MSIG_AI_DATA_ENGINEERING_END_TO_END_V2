"""step04_full_load.py — FULL load: extract everything → schema validation → staging → transform → DQ → publish.

Objective : Initial (or rebuild) load of the warehouse from the source system with metrics + reconciliation.
Context   : M1 — full vs incremental load. Re-runnable: every write is an idempotent upsert.
Input     : source.* (loaded by 03_Database_Setup/step03_load_source_data.py)
Config    : config.yaml › pipeline.* ; data_quality.*
Logic     : msig_de.pipeline.run_pipeline(mode="FULL") — the same 19 tasks as the Airflow main DAG.
            FULL mode ignores the existing watermark, then commits a new one after reconciliation.
Output    : staging.*, warehouse.* (star schema + marts), monitoring.* (runs, tasks, metrics, recon, watermarks)
            15_Execution_Evidence/04_fundamentals/full_load_<run_id>.json
Logging   : 13_Infrastructure/runtime/logs/pipeline.jsonl (structured, sanitized)
Errors    : task failure → incident + diagnosis + human review; exit code 3.
Command   : python 04_Data_Engineering_Fundamentals/step04_full_load.py
"""
from __future__ import annotations

import json
import sys

from msig_de.config import PATHS
from msig_de.db import read_sql
from msig_de.pipeline import run_pipeline


def main() -> None:
    """Jalankan pipeline mode FULL, lampirkan hasil reconciliation, dan simpan evidence JSON.

    Exit code 0 bila run SUCCESS, 3 bila gagal (watermark tidak di-commit).
    """
    res = run_pipeline(mode="FULL", scenario="full_load")
    rec = read_sql("SELECT table_name, extracted_count, quarantined_count, deduplicated_count, published_count, "
                   "difference, status FROM monitoring.reconciliation WHERE run_id = :r", {"r": res["run_id"]})
    res["reconciliation"] = rec.to_dict("records")
    out = PATHS.evidence / "04_fundamentals"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"full_load_{res['run_id']}.json").write_text(json.dumps(res, indent=2, default=str))
    print(json.dumps(res, indent=2, default=str))
    sys.exit(0 if res["status"] == "SUCCESS" else 3)


if __name__ == "__main__":
    main()
