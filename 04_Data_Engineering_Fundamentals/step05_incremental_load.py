"""step05_incremental_load.py — Incremental load with committed watermark, idempotency and late arrivals.

Objective : Process only changes since the last COMMITTED watermark; prove idempotency and safe retry.
Context   : M1 — incremental load, watermark/checkpoint design, late-arriving data, failure + safe retry.
Input     : source.* changes (create them with --simulate N: N simulated business days of activity)
Config    : --strategy composite|overlap (config pipeline.watermark_strategy), --inject transient:TASK|fatal:TASK
Logic     : 1) optional simulation (msig_de.simulator.simulate_batch — writes source + outbox atomically)
            2) msig_de.pipeline.run_pipeline("INCREMENTAL")  3) --rerun: run again with NO new changes and show
            that 0 rows are extracted and the warehouse is unchanged (idempotency)
Output    : monitoring.watermarks, reconciliation; 15_Execution_Evidence/04_fundamentals/incremental_*.json
Errors    : failed run → watermark NOT committed → next run re-extracts the same changes (safe retry)
Command   : python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1
            python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject fatal:warehouse_publish
            python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --rerun
"""
from __future__ import annotations

import argparse
import json
import os

from msig_de.config import PATHS
from msig_de.db import read_sql
from msig_de.pipeline import run_pipeline
from msig_de.simulator import simulate_batch

SNAPSHOT_SQL = """SELECT (SELECT count(*) FROM warehouse.fact_claim) AS fact_claim_rows,
                         (SELECT COALESCE(sum(claimed_amount),0) FROM warehouse.fact_claim) AS fact_claim_amount,
                         (SELECT count(*) FROM warehouse.fact_premium_payment) AS fact_payment_rows"""


def snapshot() -> dict:
    """Ambil ringkasan isi warehouse (jumlah baris & total claimed_amount fact_claim, jumlah baris fact_premium_payment).

    Dipakai untuk membandingkan kondisi sebelum/sesudah run, terutama untuk membuktikan idempotency.
    """
    return {k: float(v) for k, v in read_sql(SNAPSHOT_SQL).iloc[0].items()}


def main() -> None:
    """Entry point CLI: opsional simulasi perubahan source, jalankan pipeline INCREMENTAL, lalu simpan evidence.

    Dengan --rerun, pipeline dijalankan sekali lagi tanpa perubahan baru; `idempotent` True bila snapshot
    warehouse tidak berubah. Watermark sebelum/sesudah dan reconciliation ikut dicatat di file JSON.
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("--simulate", type=int, default=0, help="simulate N business days of source activity first")
    ap.add_argument("--inject-source", help="dq_failure|volume_spike|missing_batch|duplicate_surge|late_batch")
    ap.add_argument("--inject", help="transient:TASK or fatal:TASK (pipeline failure injection)")
    ap.add_argument("--strategy", choices=["composite", "overlap"])
    ap.add_argument("--rerun", action="store_true", help="idempotency check: run twice without new changes")
    a = ap.parse_args()
    if a.strategy:
        os.environ["WATERMARK_STRATEGY"] = a.strategy
    evidence = {"simulated": [simulate_batch(inject=a.inject_source) for _ in range(a.simulate)],
                "before": snapshot(),
                "watermarks_before": read_sql("SELECT * FROM monitoring.watermarks ORDER BY 1").astype(str).to_dict("records")}
    res = run_pipeline("INCREMENTAL", scenario="incremental_load", inject=a.inject)
    evidence["run"] = res
    evidence["after"] = snapshot()
    if a.rerun:
        res2 = run_pipeline("INCREMENTAL", scenario="idempotency_rerun")
        evidence["rerun"] = res2
        evidence["after_rerun"] = snapshot()
        evidence["rerun_extracted"] = int(read_sql("SELECT COALESCE(sum(rows_extracted),0) AS n FROM "
                                                   "monitoring.watermark_pending WHERE run_id = :r",
                                                   {"r": res2["run_id"]})["n"][0])
        evidence["idempotent"] = evidence["after"] == evidence["after_rerun"]
    evidence["watermarks_after"] = read_sql("SELECT * FROM monitoring.watermarks ORDER BY 1").astype(str).to_dict("records")
    evidence["reconciliation"] = read_sql("SELECT * FROM monitoring.reconciliation WHERE run_id = :r",
                                          {"r": res["run_id"]}).astype(str).to_dict("records")
    out = PATHS.evidence / "04_fundamentals"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"incremental_{res['run_id']}.json").write_text(json.dumps(evidence, indent=2, default=str))
    print(json.dumps({k: evidence[k] for k in evidence if k not in ("watermarks_before", "watermarks_after")},
                     indent=2, default=str))


if __name__ == "__main__":
    main()
