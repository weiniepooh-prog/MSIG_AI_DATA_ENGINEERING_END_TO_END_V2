"""validate_airflow.py — Execute the Airflow validation matrix against the REAL local Airflow and save evidence.

Matrix: discovery/import errors · DAG1 basic ETL · DAG2 incremental (with simulated activity) + no-change run
(ShortCircuit → skipped) · DAG3 data quality (parallel profile/GX) · DAG4 main success · DAG4 airflow-level retry ·
DAG4 quality gate BLOCKED (failure branch, DAG run FAILED) · DAG4 technical failure (one_failed path, DAG FAILED) ·
DAG4 safe rerun · DAG5 model training (candidates only, no activation).
Command: python 09_Airflow_Orchestration/validate_airflow.py   (Airflow must be running: airflow.sh start)
"""
from __future__ import annotations

import importlib.util
import json
import sys
import time
from pathlib import Path

from msig_de.config import PATHS
from msig_de.simulator import simulate_batch

spec = importlib.util.spec_from_file_location("af_api", Path(__file__).with_name("af_api.py"))
af = importlib.util.module_from_spec(spec)
spec.loader.exec_module(af)

MATRIX = [
    # (label, dag, conf, pre-action, expected DAG state, expectation on tasks)
    ("dag1_basic_etl", "msig_01_basic_etl", {}, None, "success", None),
    ("dag2_incremental_with_changes", "msig_02_incremental_watermark", {"simulate_days": 1}, None, "success", None),
    ("dag2_incremental_no_changes", "msig_02_incremental_watermark", {"simulate_days": 0}, None, "success",
     lambda t: t["schema_validation"] == "skipped"),
    ("dag3_data_quality", "msig_03_data_quality", {}, lambda: simulate_batch(seed=901), "success", None),
    ("dag4_main_success", "msig_04_main_ai_pipeline", {"mode": "INCREMENTAL"}, lambda: simulate_batch(seed=902), "success",
     lambda t: t["quarantine_batch"] == "skipped" and t["incident_on_failure"] == "skipped"),
    ("dag4_airflow_retry", "msig_04_main_ai_pipeline", {"inject": "airflow_retry:transform"},
     lambda: simulate_batch(seed=903), "success", None),
    ("dag4_quality_gate_blocked", "msig_04_main_ai_pipeline", {}, lambda: simulate_batch(inject="dq_failure", seed=904),
     "failed", lambda t: t["warehouse_publish"] == "skipped" and t["commit_watermark"] == "skipped"
     and t["llm_diagnosis"] == "success" and t["mark_run_blocked"] == "failed"),
    ("dag4_technical_failure", "msig_04_main_ai_pipeline", {"inject": "fatal:reconciliation"}, None, "failed",
     lambda t: t["reconciliation"] == "failed" and t["commit_watermark"] == "upstream_failed"
     and t["incident_on_failure"] == "success" and t["mark_run_failed"] == "failed"),
    ("dag4_safe_rerun", "msig_04_main_ai_pipeline", {}, None, "success", None),
    ("dag5_model_training", "msig_05_model_training", {"activate": False}, None, "success",
     lambda t: t["activate_models"] == "success"),
]


def main() -> None:
    """Jalankan matriks validasi Airflow (MATRIX) terhadap Airflow lokal dan simpan airflow_validation_matrix.json.

    Tiap skenario: pre-action (mis. simulate_batch), trigger, tunggu, kumpulkan evidence, cek state DAG dan task.
    Sebelum skenario technical_failure, data source yang dirusak skenario quality-gate diperbaiki (UPDATE langsung).
    --only menjalankan sebagian label dan menggabung dengan hasil lama. Exit code 7 bila ada skenario FAIL.
    """
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", help="subset of matrix labels")
    only = ap.parse_args().only
    out = PATHS.evidence / "09_airflow"
    out.mkdir(parents=True, exist_ok=True)
    path = out / "airflow_validation_matrix.json"
    results = json.loads(path.read_text()) if only and path.exists() else {}
    results["discovery"] = af.dags()
    for label, dag, conf, pre, expected, task_check in MATRIX:
        if only and label not in only:
            continue
        pre_res = pre() if pre else None
        if label == "dag4_technical_failure":   # fix the upstream defect left by the blocked scenario first
            from sqlalchemy import text

            from msig_de.db import get_engine
            with get_engine().begin() as c:
                c.execute(text("UPDATE source.claims SET claimed_amount = abs(claimed_amount), claim_status = 'SUBMITTED', "
                               "updated_at = updated_at + interval '2 hours' WHERE claimed_amount < 0 OR claim_status = 'RECEIVED'"))
        run_id = f"{label}__{time.strftime('%H%M%S')}"
        af.trigger(dag, conf, run_id)
        state = af.wait(dag, run_id, timeout=900)
        ev = af.evidence(dag, run_id)
        tstate = {t["task_id"]: t["state"] for t in ev["tasks"]}
        ok_tasks = task_check(tstate) if task_check else True
        results[label] = {"dag": dag, "run_id": run_id, "conf": conf, "pre_action": pre_res, "state": state,
                          "expected_state": expected, "task_expectations_met": ok_tasks,
                          "passed": state == expected and ok_tasks,
                          "tries": {t["task_id"]: t["try_number"] for t in ev["tasks"] if (t["try_number"] or 0) > 1},
                          "task_states": tstate}
        print(f"{label:<32} state={state:<8} expected={expected:<8} tasks_ok={ok_tasks} -> "
              f"{'PASS' if results[label]['passed'] else 'FAIL'}", flush=True)
    path.write_text(json.dumps(results, indent=2, default=str))
    sys.exit(0 if all(v.get("passed", True) for k, v in results.items() if k != "discovery") else 7)


if __name__ == "__main__":
    main()
