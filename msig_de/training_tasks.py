"""Model-training workflow tasks (used by the separate Airflow model-training DAG).

prepare_history → train_anomaly / train_risk (parallel, CANDIDATE versions) → evaluate (acceptance gates)
→ activate (only when explicitly requested AND gates passed — controlled activation, audited).
CLI: python -m msig_de.training_tasks <task> --run-id RUN_ID [--activate]
"""
from __future__ import annotations

import argparse
import json
import sys

from .config import PATHS
from .db import get_engine, read_sql
from .runtime import safe_run_id

ACCEPTANCE = {"risk_min_test_roc_auc": 0.60, "risk_max_test_brier": 0.15,
              "anomaly_min_full_recall_robust_or_iforest": 0.40}


def _state_path(run_id):
    """Path file state JSON untuk satu run training: runtime/training/<run_id>.json (folder dibuat bila perlu)."""
    p = PATHS.runtime / "training" / f"{run_id}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def _load(run_id):
    """Membaca state run training (hasil task-task sebelumnya); dict kosong bila file belum ada."""
    p = _state_path(run_id)
    return json.loads(p.read_text()) if p.exists() else {}


def _save(run_id, data):
    """Menimpa file state run training dengan `data` (pemanggil menggabungkan state lama lebih dulu)."""
    _state_path(run_id).write_text(json.dumps(data, indent=2, default=str))


def prepare_history(run_id):
    """Task 1: menghitung metrik batch harian dan mencatat jumlah label yang sudah ada di staging.

    Memanggil anomaly.compute_batch_metrics(run_id) dan menghitung baris staging.stg_claim_investigation_outcomes
    (label_rows_staged). Hasil disimpan ke state run dan dikembalikan.
    """
    from .anomaly import compute_batch_metrics
    bm = compute_batch_metrics(run_id)
    labels = read_sql("SELECT count(*) AS n FROM staging.stg_claim_investigation_outcomes")["n"][0]
    out = {"batch_metrics": bm, "label_rows_staged": int(labels)}
    _save(run_id, {**_load(run_id), "prepare_history": out})
    return out


def train_anomaly(run_id):
    """Task 2a: melatih model anomali (anomaly_model.train) sebagai versi CANDIDATE, tanpa aktivasi.

    Versi dan hasil evaluasinya disimpan di state run untuk dipakai `evaluate` dan `activate`.
    """
    from .anomaly_model import train
    r = train(activate_model=False)
    _save(run_id, {**_load(run_id), "anomaly": {"version": r["registry"]["model_version"], "evaluation": r["evaluation"]}})
    return {"candidate": r["registry"]["model_version"]}


def train_risk(run_id):
    """Task 2b: melatih classifier risiko klaim (risk.train) sebagai versi CANDIDATE, tanpa aktivasi.

    Menyimpan versi, model terpilih, dan metrik test model terpilih di state run.
    """
    from .risk import train
    r = train(activate_model=False)
    _save(run_id, {**_load(run_id), "risk": {"version": r["registry"]["model_version"], "selected": r["selected"],
                                             "test": r["comparison"][r["selected"]]["test"]}})
    return {"candidate": r["registry"]["model_version"], "selected": r["selected"]}


def evaluate(run_id):
    """Task 3: acceptance gate untuk model kandidat berdasarkan ambang di ACCEPTANCE.

    Risk: ROC AUC test >= minimum dan Brier score test <= maksimum. Anomaly: recall full period terbaik antara
    robust_seasonal dan isolation_forest >= minimum. Hasil disimpan ke state; bila ada cek yang gagal ->
    RuntimeError (task Airflow gagal).
    """
    s = _load(run_id)
    t = s["risk"]["test"]
    ev = s["anomaly"]["evaluation"]
    best_recall = max(ev.get("robust_seasonal", {}).get("full_period", {}).get("recall", 0),
                      ev.get("isolation_forest", {}).get("full_period", {}).get("recall", 0))
    checks = {"risk_roc_auc": t["roc_auc"] >= ACCEPTANCE["risk_min_test_roc_auc"],
              "risk_brier": t["brier"] <= ACCEPTANCE["risk_max_test_brier"],
              "anomaly_recall": best_recall >= ACCEPTANCE["anomaly_min_full_recall_robust_or_iforest"]}
    out = {"acceptance_criteria": ACCEPTANCE, "checks": checks, "passed": all(checks.values())}
    _save(run_id, {**s, "evaluation": out})
    if not out["passed"]:
        raise RuntimeError(f"Candidate models failed acceptance: {checks}")
    return out


def activate(run_id, approved: bool):
    """Task 4: mengaktifkan kedua model kandidat bila evaluasi lulus DAN aktivasi disetujui.

    Evaluasi tidak lulus -> RuntimeError. `approved=False` (dari dag_run.conf.activate) -> tidak ada perubahan,
    mengembalikan activated=False. Bila disetujui, memanggil model_registry.activate untuk batch_anomaly_iforest
    lalu claim_risk_classifier (actor `airflow:<run_id>`) dan mengembalikan daftar model ACTIVE.
    """
    from .model_registry import activate as act
    s = _load(run_id)
    if not s.get("evaluation", {}).get("passed"):
        raise RuntimeError("Refusing activation: evaluation did not pass")
    if not approved:
        return {"activated": False, "reason": "activation not approved (dag_run.conf.activate != true)"}
    act("batch_anomaly_iforest", s["anomaly"]["version"], actor=f"airflow:{run_id}")
    act("claim_risk_classifier", s["risk"]["version"], actor=f"airflow:{run_id}")
    with get_engine().connect() as c:
        active = read_sql("SELECT model_name, model_version FROM governance.model_registry WHERE status='ACTIVE'", conn=c)
    return {"activated": True, "active": active.to_dict("records")}


def main(argv=None):
    """Entry point CLI: `python -m msig_de.training_tasks <task> --run-id RUN_ID [--activate true|false]`.

    run_id dinormalisasi dengan safe_run_id; hasil task dicetak sebagai JSON (maks. 4000 karakter). Untuk task
    `activate`, aktivasi hanya disetujui bila nilai --activate adalah 'true' (tidak peka huruf besar/kecil).
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("task", choices=["prepare_history", "train_anomaly", "train_risk", "evaluate", "activate"])
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--activate", default="false")
    a = ap.parse_args(argv)
    rid = safe_run_id(a.run_id)
    fn = {"prepare_history": prepare_history, "train_anomaly": train_anomaly, "train_risk": train_risk,
          "evaluate": evaluate}.get(a.task)
    res = fn(rid) if fn else activate(rid, a.activate.lower() == "true")
    print(json.dumps(res, default=str)[:4000])
    sys.exit(0)


if __name__ == "__main__":
    main()
