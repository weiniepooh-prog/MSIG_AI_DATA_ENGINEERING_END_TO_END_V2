"""Isolation Forest training (offline, separate from inference) and routine batch inference.

Training : chronological split (config anomaly.train_test_split_date); fit ONLY on training dates;
           threshold = quantile of TRAINING anomaly scores (unsupervised calibration, no labels used);
           evaluation on the later test period against trainer-only ground truth.
Inference: loads the ACTIVE registry version, scores batch dates, writes monitoring.anomaly_results
           (score, flag, model_version, detected_at, review_status). Anomalies → human review.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sqlalchemy import text

from .anomaly import IF_FEATURES, build_features, confusion, ground_truth_days, load_batch_metrics, statistical_detectors
from .config import CFG, PATHS, dataset_selection
from .db import role_session
from .model_registry import load_active, save_and_register

MODEL_NAME = "batch_anomaly_iforest"


def _if_score(model, X: pd.DataFrame) -> np.ndarray:
    """Hitung anomaly score Isolation Forest; makin tinggi makin anomali.

    decision_function sklearn bernilai negatif untuk outlier, jadi tandanya dibalik. NaN diisi 0.0
    (rasio log 0 = sama dengan baseline).
    """
    return -model.decision_function(X.fillna(0.0))   # higher = more anomalous


def train(activate_model: bool = False) -> dict:
    """Latih Isolation Forest (unsupervised) pada batch harian, evaluasi, lalu daftarkan ke model registry.

    Alur: batch_metrics → build_features → buang hari warm-up → split kronologis (train_test_split_date) →
    fit HANYA pada hari training (tanpa label) → threshold = kuantil threshold_quantile dari skor training.
    Split kronologis meniru produksi: model hanya melihat masa lalu, lalu diuji pada periode sesudahnya.
    Ground truth trainer_only (bila ada) dipakai hanya untuk evaluasi IF vs detektor statistik.

    Efek samping: menyimpan artefak + baris governance.model_registry (aktif hanya jika activate_model=True),
    menulis CSV skor, JSON evaluasi, dan plot PNG ke folder outputs/anomaly.
    """
    a = CFG["anomaly"]
    bm = load_batch_metrics()
    feats = build_features(bm)
    feats = feats[feats["seasonal_baseline"].notna() & feats["amount_baseline"].notna()].reset_index(drop=True)
    split = pd.Timestamp(a["train_test_split_date"])
    train_mask = feats["batch_date"] < split
    p = a["isolation_forest"]
    model = IsolationForest(n_estimators=p["n_estimators"], max_samples=p["max_samples"],
                            contamination=p["contamination"], random_state=p["random_state"])
    model.fit(feats.loc[train_mask, IF_FEATURES].fillna(0.0))
    scores = _if_score(model, feats[IF_FEATURES])
    threshold = float(np.quantile(scores[train_mask.values], p["threshold_quantile"]))
    feats["iforest_score"] = scores
    feats["isolation_forest"] = scores > threshold
    stat = statistical_detectors(feats, train_mask)
    # evaluation with trainer-only ground truth (never used for fitting or thresholding)
    v, s = dataset_selection()
    gt_path = PATHS.trainer_dir(v, s) / "daily_anomaly_labels.csv"
    evaluation = {}
    if gt_path.exists():
        point, drift = ground_truth_days(pd.read_csv(gt_path))
        truth = feats["batch_date"].isin(point)
        in_drift = feats["batch_date"].isin(drift)
        # evaluation window: simulated history only (after history_end only late arrivals trickle in) and
        # excluding gradual-drift days, which are scored separately (different phenomenon than point anomalies)
        in_window = feats["batch_date"] <= pd.Timestamp(CFG["dataset"]["history_end"])
        ev = in_window & ~in_drift
        tail = ~in_window
        detectors = {"isolation_forest": feats["isolation_forest"], **{d: stat[d] for d in
                     ("global_zscore", "moving_average_zscore", "rolling_iqr", "robust_seasonal")}}
        for name, pred in detectors.items():
            pred = pred.fillna(False).astype(bool)
            evaluation[name] = {"test_period": confusion(pred[ev & ~train_mask], truth[ev & ~train_mask]),
                                "full_period": confusion(pred[ev], truth[ev]),
                                "gradual_drift_days_flagged": f"{int(pred[in_drift].sum())}/{int(in_drift.sum())}",
                                "post_history_tail_days_flagged": f"{int(pred[tail].sum())}/{int(tail.sum())}"}
        evaluation["note"] = ("Ground truth = injected point anomalies on arrival days (trainer-only). Metrics use the "
                              "simulated history window and exclude gradual-drift days (reported separately). "
                              "Post-history tail days contain only late arrivals and are reported separately.")
    params = {**p, "threshold": threshold, "features": IF_FEATURES, "rolling_window_days": a["rolling_window_days"]}
    reg = save_and_register(MODEL_NAME, {"model": model, "threshold": threshold, "features": IF_FEATURES},
                            {"dataset": f"{v}/{s}"}, "IsolationForest", f"< {split.date()}", IF_FEATURES, params,
                            evaluation, notes="Unsupervised batch anomaly detector (educational).")
    if activate_model:
        from .model_registry import activate
        activate(MODEL_NAME, reg["model_version"])
    out = PATHS.dq / "outputs" / "anomaly"
    out.mkdir(parents=True, exist_ok=True)
    feats.merge(stat, on="batch_date").to_csv(out / "anomaly_training_scores.csv", index=False)
    payload = json.dumps({"dataset": f"{v}/{s}", "registry": reg, "params": params, "evaluation": evaluation},
                         indent=2, default=str)
    (out / "anomaly_model_evaluation.json").write_text(payload)               # latest
    (out / f"anomaly_model_evaluation_{v}_{s}.json").write_text(payload)      # per dataset (V1 vs V2 kept apart)
    _plot(feats, stat, out / "anomaly_detection_plot.png", split)
    return {"registry": reg, "threshold": threshold, "train_days": int(train_mask.sum()),
            "test_days": int((~train_mask).sum()), "evaluation": evaluation}


def _plot(feats, stat, path, split):
    """Simpan plot PNG dua panel untuk materi pelatihan.

    Atas: volume harian vs baseline hari-sama, titik merah = flag Isolation Forest, garis putus = tanggal split.
    Bawah: mean claimed amount (juta IDR) vs baseline 28 hari, titik oranye = flag robust_seasonal.
    Backend "Agg" dipakai agar bisa jalan tanpa layar (server/Airflow).
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 1, figsize=(14, 7), sharex=True)
    ax[0].plot(feats["batch_date"], feats["claim_count"], lw=0.8, label="daily arrivals")
    ax[0].plot(feats["batch_date"], feats["seasonal_baseline"], lw=0.8, label="same-weekday baseline")
    m = feats["isolation_forest"]
    ax[0].scatter(feats.loc[m, "batch_date"], feats.loc[m, "claim_count"], color="red", s=18, label="IForest anomaly")
    ax[0].axvline(split, color="grey", ls="--", lw=0.8)
    ax[0].legend(); ax[0].set_title("Claim batch volume — synthetic data")
    ax[1].plot(feats["batch_date"], feats["mean_claimed_amount"] / 1e6, lw=0.8, label="mean claimed (IDR m)")
    ax[1].plot(feats["batch_date"], feats["amount_baseline"] / 1e6, lw=0.8, label="28d median baseline")
    m2 = stat["robust_seasonal"].astype(bool)
    ax[1].scatter(feats.loc[m2, "batch_date"], feats.loc[m2, "mean_claimed_amount"] / 1e6, color="orange", s=14,
                  label="robust seasonal flag")
    ax[1].legend()
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def infer(run_id: str, full: bool = False, dates: list | None = None) -> dict:
    """Score batch dates. Uses the ACTIVE Isolation Forest + the robust seasonal statistical detector.

    Inference rutin (tanpa re-training). Pilihan tanggal: `dates` eksplisit; atau full=True untuk semua tanggal;
    default = tanggal yang dihitung ulang oleh run ini (computed_run_id = run_id). Hari warm-up tidak diskor IF.
    Role DB: msig_staging_processor; upsert ke monitoring.anomaly_results (satu baris per tanggal per detektor).
    Flag anomali → review_status PENDING_REVIEW (review manusia), bukan penolakan otomatis.
    Bila tidak ada model ACTIVE, hanya detektor robust_seasonal yang ditulis.
    """
    bundle, meta = load_active(MODEL_NAME)
    with role_session("msig_staging_processor") as conn:
        bm = load_batch_metrics(conn)
        if dates is None and not full:
            dates = [d for d in pd.read_sql(text("SELECT batch_date FROM monitoring.batch_metrics "
                                                 "WHERE computed_run_id = :r"), conn, params={"r": run_id})["batch_date"]]
        feats = build_features(bm)
        stat = statistical_detectors(feats)
        sel = feats["batch_date"].isin(pd.to_datetime(dates)) if dates is not None else pd.Series(True, index=feats.index)
        if dates is not None and not sel.any():
            return {"scored_dates": 0, "model_version": meta and meta["model_version"], "anomalies": []}
        now = datetime.now(timezone.utc)
        rows, anomalies = [], []
        idx = feats.index[sel]
        warm = feats.loc[idx, "seasonal_baseline"].isna() | feats.loc[idx, "amount_baseline"].isna()
        if bundle is not None and (~warm).any():   # vectorized scoring of all eligible dates at once
            ok = idx[~warm.values]
            if_scores = pd.Series(_if_score(bundle["model"], feats.loc[ok, bundle["features"]]), index=ok)
        else:
            if_scores = pd.Series(dtype=float)
        for i in idx:
            d = feats.at[i, "batch_date"].date()
            w = bool(warm.at[i])
            details = {"claim_count": int(feats.at[i, "claim_count"]),
                       "seasonal_baseline": None if w else float(feats.at[i, "seasonal_baseline"]),
                       "log_count_ratio": None if w else round(float(feats.at[i, "log_count_ratio"]), 4),
                       "log_amount_ratio": None if w else round(float(feats.at[i, "log_amount_ratio"]), 4)}
            flag_s = bool(stat.at[i, "robust_seasonal"])
            s_score = float(np.nan_to_num(stat.at[i, "robust_seasonal_score"]))
            rows.append({"batch_date": d, "run_id": run_id, "detector": "robust_seasonal", "model_version": "rules-v1",
                         "anomaly_score": s_score, "threshold": 3.5, "is_anomaly": flag_s, "detected_at": now,
                         "review_status": "PENDING_REVIEW" if flag_s else "NOT_REQUIRED", "details": json.dumps(details)})
            if flag_s:
                anomalies.append({"batch_date": str(d), "detector": "robust_seasonal", "score": s_score})
            if i in if_scores.index:
                score = float(if_scores.at[i])
                flag = score > bundle["threshold"]
                rows.append({"batch_date": d, "run_id": run_id, "detector": "isolation_forest",
                             "model_version": meta["model_version"], "anomaly_score": score,
                             "threshold": bundle["threshold"], "is_anomaly": bool(flag), "detected_at": now,
                             "review_status": "PENDING_REVIEW" if flag else "NOT_REQUIRED",
                             "details": json.dumps(details)})
                if flag:
                    anomalies.append({"batch_date": str(d), "detector": "isolation_forest", "score": score})
        if rows:
            conn.execute(text("""
                INSERT INTO monitoring.anomaly_results (batch_date, run_id, detector, model_version, anomaly_score,
                    threshold, is_anomaly, detected_at, review_status, details)
                VALUES (:batch_date, :run_id, :detector, :model_version, :anomaly_score, :threshold, :is_anomaly,
                        :detected_at, :review_status, CAST(:details AS JSONB))
                ON CONFLICT (batch_date, detector, model_version) DO UPDATE SET run_id = EXCLUDED.run_id,
                    anomaly_score = EXCLUDED.anomaly_score, threshold = EXCLUDED.threshold,
                    is_anomaly = EXCLUDED.is_anomaly, detected_at = EXCLUDED.detected_at,
                    review_status = CASE
                        WHEN monitoring.anomaly_results.review_status IN ('PENDING_REVIEW', 'NOT_REQUIRED')
                          OR monitoring.anomaly_results.is_anomaly IS DISTINCT FROM EXCLUDED.is_anomaly
                        THEN EXCLUDED.review_status
                        ELSE monitoring.anomaly_results.review_status END,  -- keep a human decision
                    details = EXCLUDED.details"""), rows)
    return {"scored_dates": int(sel.sum()), "model_version": meta["model_version"] if meta else "NO_ACTIVE_MODEL",
            "rows_out": len(rows), "anomalies": anomalies}
