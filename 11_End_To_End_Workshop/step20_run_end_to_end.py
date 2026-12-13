"""step20_run_end_to_end.py — Reproducible end-to-end workshop scenarios (M7) with expected vs actual outcomes.

Scenarios
  A  normal batch → publication + watermark commit
  B  systemic data-quality failure → quarantine + publication BLOCKED + incident/LLM/human review;
     upstream fix → safe rerun publishes the held changes (watermark had not moved)
  C  statistical anomalies: volume spike (alert, investigation, NOT rejected) and missing batch (count 0)
  D  pipeline failures: transient error → automatic retry; fatal publish error → FAILED, incident,
     sanitized LLM diagnosis, human review; safe rerun without duplicates
  E  AI risk enrichment (advisory) published to the warehouse with model version + timestamp
  F  security: role denial, masking, sanitized AI payload, audit trail (step19)
  G  V2 capstone dataset processed by the SAME pipeline in a separate database (msig_ai_de_v2)
  V3 optional exploration: controlled schema drift detected and refused
Input   : V1 database after bootstrap (step02 → step03 → step04 → step11 → step13)
Config  : --scenarios A B C ... (default: all) ; LLM mode from .env (REAL_API if configured, else OFFLINE_MOCK)
Output  : 15_Execution_Evidence/11_scenarios/<scenario>.json + scenario_summary.md
Command : python 11_End_To_End_Workshop/step20_run_end_to_end.py --scenarios A B C D E F G V3
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time

from sqlalchemy import text

from msig_de.config import PATHS
from msig_de.db import get_engine, read_sql, scalar
from msig_de.pipeline import run_pipeline
from msig_de.runtime import load_json
from msig_de.simulator import simulate_batch

OUT = PATHS.evidence / "11_scenarios"
PY = sys.executable  # same interpreter (.venv/bin/python or .venv\Scripts\python.exe on Windows)
V2_DB = os.getenv("LOCAL_DB_NAME", "msig_ai_de") + "_v2"


def wm(table="claims"):
    """Kembalikan watermark last_updated_at (sebagai string) untuk tabel tertentu dari monitoring.watermarks."""
    return str(scalar("SELECT last_updated_at FROM monitoring.watermarks WHERE table_name = :t", {"t": table}))


def facts():
    """Hitung jumlah baris fact_claim dan jumlah claim_number unik (keduanya harus sama: tidak ada double counting)."""
    return {"fact_claim": int(scalar("SELECT count(*) FROM warehouse.fact_claim")),
            "fact_claim_distinct_numbers": int(scalar("SELECT count(DISTINCT claim_number) FROM warehouse.fact_claim"))}


def recon(run_id):
    """Ambil hasil rekonsiliasi (extracted / quarantined / deduplicated / published / difference) untuk satu run."""
    return read_sql("SELECT table_name, extracted_count, quarantined_count, deduplicated_count, published_count, "
                    "difference, status FROM monitoring.reconciliation WHERE run_id = :r", {"r": run_id}).to_dict("records")


def tasks(run_id):
    """Ambil riwayat task (task_id, attempt, status, durasi) satu run dari monitoring.task_runs, urut waktu mulai."""
    return read_sql("SELECT task_id, attempt, status, round(duration_seconds,2) AS s FROM monitoring.task_runs "
                    "WHERE run_id = :r ORDER BY started_at", {"r": run_id}).astype(str).to_dict("records")


def check(name, cond, actual):
    """Bentuk satu hasil ekspektasi: {"expectation", "passed", "actual"} untuk laporan skenario."""
    return {"expectation": name, "passed": bool(cond), "actual": actual}


def scenario_A():
    """Skenario A: batch normal -> run SUCCESS, watermark maju, rekonsiliasi PASS, tanpa double counting."""
    sim = simulate_batch(seed=101)
    before_wm, before = wm(), facts()
    res = run_pipeline("INCREMENTAL", scenario="A_normal")
    after_wm, after = wm(), facts()
    r = recon(res["run_id"])
    return {"simulated": sim, "run": res, "reconciliation": r, "before": before, "after": after,
            "checks": [check("run SUCCESS", res["status"] == "SUCCESS", res["status"]),
                       check("watermark advanced", after_wm > before_wm, [before_wm, after_wm]),
                       check("reconciliation PASS", all(x["status"] == "PASS" for x in r), [x["status"] for x in r]),
                       check("no double counting (claim_number unique)", after["fact_claim"] == after["fact_claim_distinct_numbers"], after)]}


def scenario_B():
    """Skenario B: kegagalan kualitas data sistemik -> run BLOCKED, lalu perbaikan upstream dan safe rerun.

    Selama BLOCKED tidak ada yang dipublikasi dan watermark tidak bergerak; incident, diagnosis LLM dan human review dibuat.
    Perbaikan upstream dilakukan dengan UPDATE langsung ke source.claims (mensimulasikan tim operasional).
    """
    sim = simulate_batch(inject="dq_failure", seed=202)
    before_wm, before = wm(), facts()
    res = run_pipeline("INCREMENTAL", scenario="B_dq_failure")
    gate = load_json(res["run_id"], "gate")
    diag = load_json(res["run_id"], "llm_diagnosis") or {}
    reviews = read_sql("SELECT item_type, status FROM governance.human_review WHERE run_id = :r", {"r": res["run_id"]})
    held = scalar("SELECT count(*) FROM staging.quarantine WHERE run_id = :r AND rule_id = 'QUALITY_GATE_FAIL'", {"r": res["run_id"]})
    mid_wm, mid = wm(), facts()
    # upstream fix (operational team corrects the feed), then safe rerun
    with get_engine().begin() as c:
        fixed = c.execute(text("""UPDATE source.claims SET claimed_amount = abs(claimed_amount), claim_status = 'SUBMITTED',
                                  updated_at = updated_at + interval '2 hours'
                                  WHERE (claimed_amount < 0 OR claim_status = 'RECEIVED')
                                    -- only the uncommitted batch (above the watermark); historical rows untouched,
                                    -- same rule as 17_Praktikum/M5_AI_Pipeline_Workflow/perbaiki_upstream.sql
                                    AND updated_at > (SELECT last_updated_at FROM monitoring.watermarks
                                                      WHERE table_name = 'claims')""")).rowcount
    rerun = run_pipeline("INCREMENTAL", scenario="B_recovery_rerun")
    after_wm, after = wm(), facts()
    return {"simulated": sim, "blocked_run": res, "gate": gate, "batch_held_records": held,
            "llm": {k: diag.get(k) for k in ("mode", "provider", "model", "validation_status", "latency_ms")},
            "llm_diagnosis": diag.get("diagnosis"), "human_review": reviews.to_dict("records"),
            "upstream_fixed_rows": fixed, "rerun": rerun, "rerun_reconciliation": recon(rerun["run_id"]),
            "checks": [check("first run BLOCKED", res["status"] == "BLOCKED", res["status"]),
                       check("gate FAIL with CRITICAL rule(s)", gate and gate["decision"] == "FAIL", gate and gate["critical_rules"]),
                       check("nothing published while blocked", mid == before, [before, mid]),
                       check("watermark NOT committed while blocked", mid_wm == before_wm, [before_wm, mid_wm]),
                       check("incident + validated LLM diagnosis", diag.get("validation_status") == "VALID", diag.get("mode")),
                       check("human review requested", len(reviews) >= 2, len(reviews)),
                       check("recovery rerun SUCCESS", rerun["status"] == "SUCCESS", rerun["status"]),
                       check("watermark advanced after recovery", after_wm > before_wm, [before_wm, after_wm]),
                       check("held claims published after fix", after["fact_claim"] > before["fact_claim"], [before, after])]}


def scenario_C():
    """Skenario C: anomali statistik (volume_spike dan missing_batch).

    Batch ditandai detector anomali, dikirim ke human review dan memicu alert, tetapi run TIDAK diblokir
    (anomali = bahan investigasi, bukan alasan menolak data).
    """
    out = {}
    for inject in ("volume_spike", "missing_batch"):
        sim = simulate_batch(inject=inject, seed=303 if inject == "volume_spike" else 304)
        res = run_pipeline("INCREMENTAL", scenario=f"C_{inject}")
        day = sim["business_date"]
        flags = read_sql("SELECT detector, round(anomaly_score::numeric,3) AS score, is_anomaly, review_status "
                         "FROM monitoring.anomaly_results WHERE batch_date = :d", {"d": day}).to_dict("records")
        bm = read_sql("SELECT claim_count, (SELECT details->>'seasonal_baseline' FROM monitoring.anomaly_results "
                      "WHERE batch_date = :d AND detector='robust_seasonal') AS baseline FROM monitoring.batch_metrics "
                      "WHERE batch_date = :d", {"d": day}).to_dict("records")
        alerts = int(scalar("SELECT count(*) FROM monitoring.alerts WHERE run_id = :r AND alert_name = 'abnormal_batch_detected'",
                            {"r": res["run_id"]}))
        out[inject] = {"simulated": sim, "run": res, "batch_metrics": bm, "anomaly_results": flags, "alerts": alerts,
                       "checks": [check("run not blocked by anomaly (investigation, not rejection)", res["status"] == "SUCCESS", res["status"]),
                                  check("batch flagged by at least one detector", any(f["is_anomaly"] for f in flags), flags),
                                  check("flag sent to human review", any(f["review_status"] == "PENDING_REVIEW" for f in flags), flags),
                                  check("application alert raised", alerts > 0, alerts)]}
    out["checks"] = out["volume_spike"]["checks"] + out["missing_batch"]["checks"]
    return out


def scenario_D():
    """Skenario D: kegagalan pipeline. Error transient di-retry otomatis hingga SUCCESS; error fatal saat publish

    membuat run FAILED tanpa publikasi parsial dan tanpa commit watermark, diagnosis LLM mendeteksi prompt injection,
    lalu safe rerun mempublikasi perubahan tanpa duplikat.
    """
    sim1 = simulate_batch(seed=404)
    t = run_pipeline("INCREMENTAL", scenario="D_transient_retry", inject="transient:incremental_extract")
    sim2 = simulate_batch(seed=405)
    before_wm, before = wm(), facts()
    f = run_pipeline("INCREMENTAL", scenario="D_fatal_publish", inject="fatal:warehouse_publish")
    diag = load_json(f["run_id"], "llm_diagnosis") or {}
    mid_wm, mid = wm(), facts()
    rerun = run_pipeline("INCREMENTAL", scenario="D_safe_rerun")
    after_wm, after = wm(), facts()
    ttasks = tasks(t["run_id"])
    retried = [x for x in ttasks if x["task_id"] == "incremental_extract"]
    return {"simulated": [sim1, sim2], "transient_run": t, "transient_task_attempts": retried, "fatal_run": f,
            "fatal_tasks": tasks(f["run_id"]), "llm": {k: diag.get(k) for k in ("mode", "provider", "model",
                                                                               "validation_status", "injection_flags", "latency_ms")},
            "llm_diagnosis": diag.get("diagnosis"), "rerun": rerun, "rerun_reconciliation": recon(rerun["run_id"]),
            "checks": [check("transient error retried then SUCCESS", t["status"] == "SUCCESS" and len(retried) >= 2,
                             [(x["attempt"], x["status"]) for x in retried]),
                       check("fatal publish → run FAILED", f["status"] == "FAILED", f["status"]),
                       check("watermark not committed after failure", mid_wm == before_wm, [before_wm, mid_wm]),
                       check("nothing partially published (atomic publish)", mid == before, [before, mid]),
                       check("prompt injection in log detected + neutralized", bool(diag.get("injection_flags")), diag.get("injection_flags")),
                       check("LLM output validated (structured JSON)", diag.get("validation_status") == "VALID", diag.get("mode")),
                       check("human review required by diagnosis", (diag.get("diagnosis") or {}).get("human_review_required") is True, True),
                       check("safe rerun SUCCESS", rerun["status"] == "SUCCESS", rerun["status"]),
                       check("rerun published held changes without duplicates",
                             after["fact_claim"] == after["fact_claim_distinct_numbers"] and after["fact_claim"] > before["fact_claim"],
                             [before, after]),
                       check("watermark advanced after rerun", after_wm > before_wm, [before_wm, after_wm])]}


def scenario_E():
    """Skenario E: cek enrichment risiko AI (advisory) pada run INCREMENTAL sukses terakhir.

    Memastikan klaim punya score/kategori/versi model/timestamp dan versinya sama dengan model ACTIVE di registry.
    Sampel klaim hanya menampilkan customer_pseudo_id (pseudonim), bukan identitas asli.
    """
    run_id = scalar("SELECT run_id FROM monitoring.pipeline_runs WHERE status='SUCCESS' AND run_type='INCREMENTAL' "
                    "ORDER BY started_at DESC LIMIT 1")
    dist = read_sql("SELECT claim_risk_category, count(*) AS n, round(avg(claim_risk_score),3) AS avg_score, "
                    "min(risk_model_version) AS model_version FROM warehouse.fact_claim WHERE loaded_run_id = :r "
                    "GROUP BY 1 ORDER BY 1", {"r": run_id})
    sample = read_sql("""SELECT f.claim_number, c.customer_pseudo_id, f.claim_type, f.claimed_amount, f.claim_risk_score,
                                f.claim_risk_category, f.risk_model_version, f.risk_inference_timestamp
                         FROM warehouse.fact_claim f JOIN warehouse.dim_customer c USING (customer_key)
                         WHERE f.loaded_run_id = :r ORDER BY f.claim_risk_score DESC NULLS LAST LIMIT 5""", {"r": run_id})
    active = read_sql("SELECT model_version, metrics->>'selected' AS algorithm FROM governance.model_registry "
                      "WHERE model_name='claim_risk_classifier' AND status='ACTIVE'")
    return {"run_id": run_id, "distribution": dist.astype(str).to_dict("records"),
            "top_scored_claims_pseudonymized": sample.astype(str).to_dict("records"), "active_model": active.to_dict("records"),
            "note": "Advisory only: scores never change claim_status or decisions.",
            "checks": [check("claims enriched with score/category/version/timestamp", len(dist) > 0 and
                             sample["risk_model_version"].notna().all(), dist.to_dict("records")),
                       check("scored version == ACTIVE registry version",
                             set(dist["model_version"]) <= set(active["model_version"]), active.to_dict("records"))]}


def scenario_F():
    """Skenario F: keamanan. Menjalankan step19 (governance checks) sebagai subprocess lalu membaca laporannya.

    Lulus bila semua cek PASS, minimal 10 operasi tak berwenang DENIED, dan audit_log terisi.
    """
    p = subprocess.run([PY, "10_AI_Governance_Security/step19_execute_governance_checks.py"], cwd=PATHS.root,
                       capture_output=True, text=True)
    rep = json.loads((PATHS.governance / "outputs" / "governance_check_report.json").read_text())
    denied = [c for c in rep["checks"] if c.get("actual") == "DENIED"]
    audit = int(scalar("SELECT count(*) FROM governance.audit_log WHERE action = 'GOVERNANCE_CHECK'"))
    return {"summary": rep["summary"], "denied_operations": denied, "audit_rows_total": audit,
            "checks": [check("all governance checks pass", p.returncode == 0, rep["summary"]),
                       check("unauthorized operations denied", len(denied) >= 10, len(denied)),
                       check("audit trail written", audit > 0, audit)]}


def scenario_G():
    """Skenario G: dataset capstone V2 diproses pipeline yang SAMA di database terpisah (<LOCAL_DB_NAME>_v2).

    Setiap step (reset schema, load, full load, training model, incremental) dijalankan sebagai subprocess
    dengan env LOCAL_DB_NAME diganti, sehingga database V1 tidak tersentuh. Catatan: --reset mengosongkan DB V2.
    """
    env = {**os.environ, "LOCAL_DB_NAME": V2_DB, "DATASET_VERSION": "v2", "DATASET_SIZE": "medium"}
    steps = [["03_Database_Setup/step02_create_database_schema.py", "--reset"],
             ["03_Database_Setup/step03_load_source_data.py", "--version", "v2", "--size", "medium"],
             ["04_Data_Engineering_Fundamentals/step04_full_load.py"],
             ["06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py", "--activate"],
             ["08_AI_Integration/step13_train_claim_risk_model.py", "--activate"],
             ["04_Data_Engineering_Fundamentals/step05_incremental_load.py", "--simulate", "1"]]
    log = []
    for s in steps:
        t0 = time.time()
        p = subprocess.run([PY, *s], cwd=PATHS.root, env=env, capture_output=True, text=True)
        log.append({"step": " ".join(s), "returncode": p.returncode, "seconds": round(time.time() - t0, 1),
                    "stdout_tail": p.stdout[-1500:]})
    q = ("SELECT run_type, scenario, status, gate_decision FROM monitoring.pipeline_runs ORDER BY started_at")
    p = subprocess.run([PY, "-c", f"from msig_de.db import read_sql;import json;print(read_sql({q!r}).to_json(orient='records'))"],
                       cwd=PATHS.root, env=env, capture_output=True, text=True)
    runs = json.loads(p.stdout.strip().splitlines()[-1]) if p.returncode == 0 else []
    recon_p = subprocess.run([PY, "-c", "from msig_de.db import read_sql;print(read_sql(\"SELECT table_name, extracted_count, "
                              "quarantined_count, published_count, status FROM monitoring.reconciliation\").to_json(orient='records'))"],
                             cwd=PATHS.root, env=env, capture_output=True, text=True)
    return {"database": V2_DB, "steps": log, "runs": runs,
            "reconciliation": json.loads(recon_p.stdout.strip().splitlines()[-1]) if recon_p.returncode == 0 else [],
            "checks": [check("all V2 steps exit 0", all(x["returncode"] == 0 for x in log), [x["returncode"] for x in log]),
                       check("V2 full + incremental runs SUCCESS", runs and all(r["status"] == "SUCCESS" for r in runs),
                             [r["status"] for r in runs])]}


def scenario_V3():
    """Skenario V3 (opsional): muat dataset v3 ke DB bench dan pastikan schema drift terdeteksi.

    Lulus bila loader menolak (exit code 2) dengan status SCHEMA_DRIFT.
    """
    p = subprocess.run([PY, "03_Database_Setup/step03_load_source_data.py", "--version", "v3", "--size", "small",
                        "--db", "bench"], cwd=PATHS.root, capture_output=True, text=True)
    rep = json.loads(p.stdout[p.stdout.index("{"):]) if "{" in p.stdout else {}
    return {"result": rep, "returncode": p.returncode,
            "checks": [check("schema drift detected and load refused (exit 2)", p.returncode == 2 and rep.get("status") == "SCHEMA_DRIFT",
                             list(rep.get("drift", {})))]}


SCENARIOS = {"A": scenario_A, "B": scenario_B, "C": scenario_C, "D": scenario_D, "E": scenario_E, "F": scenario_F,
             "G": scenario_G, "V3": scenario_V3}


def main() -> None:
    """Entry point CLI: jalankan skenario terpilih (default semua), simpan scenario_<X>.json dan scenario_summary.md.

    Exception di satu skenario dicatat sebagai ekspektasi gagal lalu lanjut ke skenario berikutnya.
    Ringkasan Markdown dibangun dari SEMUA scenario_*.json yang ada. Exit code 6 bila ada ekspektasi yang tidak terpenuhi.
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenarios", nargs="+", default=list(SCENARIOS))
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    summary = []
    for name in a.scenarios:
        t0 = time.time()
        try:
            res = SCENARIOS[name]()
        except Exception as exc:  # noqa: BLE001 — record and continue with other scenarios
            res = {"error": f"{type(exc).__name__}: {exc}", "checks": [check("scenario executed", False, str(exc))]}
        res["seconds"] = round(time.time() - t0, 1)
        (OUT / f"scenario_{name}.json").write_text(json.dumps(res, indent=2, default=str))
        ok = sum(c["passed"] for c in res["checks"])
        summary.append((name, ok, len(res["checks"]), res["seconds"]))
        print(f"Scenario {name}: {ok}/{len(res['checks'])} expectations met ({res['seconds']}s)")
        for c in res["checks"]:
            if not c["passed"]:
                print(f"   ✗ {c['expectation']}: {str(c['actual'])[:200]}")
    md = ["# End-to-end scenario results (generated by step20 from all scenario_*.json)", "",
          "| Scenario | Expectations met | Seconds | Evidence |", "|---|---|---|---|"]
    for f in sorted(OUT.glob("scenario_*.json")):
        d = json.loads(f.read_text())
        ok_n = sum(c["passed"] for c in d["checks"])
        md.append(f"| {f.stem.replace('scenario_', '')} | {ok_n}/{len(d['checks'])} | {d.get('seconds')} | `{f.name}` |")
    (OUT / "scenario_summary.md").write_text("\n".join(md))
    sys.exit(0 if all(ok == tot for _, ok, tot, _ in summary) else 6)


if __name__ == "__main__":
    main()
