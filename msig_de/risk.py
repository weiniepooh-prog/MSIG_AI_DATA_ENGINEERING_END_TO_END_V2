"""Educational claim-risk classifier (M5 'Enrich'). ADVISORY ONLY — never approves/rejects claims.

Label    : special_investigation_flag from claim_investigation_outcomes (synthetic; known weeks after
           submission). Only labels whose outcome_date <= label_cutoff_date are used (no future labels).
Features : computed AS-OF the claim submission date using strictly earlier events:
           log_claimed_amount, coverage_ratio, policy_tenure_days, prior_claim_count (same policy),
           claims_last_365d (same customer), late_payment_ratio, missed_payment_count, claim_type,
           product_line.
Leakage  : assessment/settlement/decision/status/outcome columns are FORBIDDEN as features
           (they are produced after or because of the investigation) — enforced by assert_no_leakage().
"""
from __future__ import annotations

import json
from datetime import datetime, timezone

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, brier_score_loss, confusion_matrix, f1_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sqlalchemy import text

from .config import CFG, PATHS, dataset_selection
from .db import copy_dataframe, role_session
from .model_registry import load_active, save_and_register
from .runtime import run_dir

MODEL_NAME = "claim_risk_classifier"
NUMERIC = ["log_claimed_amount", "coverage_ratio", "policy_tenure_days", "prior_claim_count", "claims_last_365d",
           "late_payment_ratio", "missed_payment_count"]
CATEGORICAL = ["claim_type", "product_line"]
FEATURES = NUMERIC + CATEGORICAL
FORBIDDEN = {"claim_status", "decision", "assessed_amount", "settled_amount", "assessment_date", "settlement_date",
             "days_to_settle", "outcome_category", "special_investigation_flag", "outcome_date", "label",
             "true_risk_probability", "claim_risk_score"}


def assert_no_leakage(features: list[str]) -> None:
    """Lempar ValueError bila ada fitur yang termasuk FORBIDDEN (kolom leakage).

    Kolom FORBIDDEN baru diketahui setelah/karena investigasi (status, keputusan, settlement, label),
    sehingga memakainya sebagai fitur membuat model "menyontek" jawaban dan tidak berlaku saat inference.
    """
    bad = FORBIDDEN.intersection(features)
    if bad:
        raise ValueError(f"Leakage: forbidden feature(s) {sorted(bad)}")


# ----------------------------------------------------------------------------------- reference data
WH_POLICIES = """SELECT dp.policy_id, dc.customer_id, dp.start_date, dp.sum_assured::float AS sum_assured, p.product_line
                 FROM warehouse.dim_policy dp JOIN warehouse.dim_customer dc USING (customer_key)
                 JOIN warehouse.dim_product p USING (product_key)"""
WH_CLAIMS = """SELECT f.claim_id, dp.policy_id, dc.customer_id, to_date(f.submission_date_key::text,'YYYYMMDD') AS submission_date,
                      f.claimed_amount::float AS claimed_amount, f.claim_type
               FROM warehouse.fact_claim f JOIN warehouse.dim_policy dp USING (policy_key)
               JOIN warehouse.dim_customer dc ON dc.customer_key = f.customer_key"""
WH_PAYMENTS = """SELECT dp.policy_id, f.schedule_id, to_date(f.payment_date_key::text,'YYYYMMDD') AS payment_date, f.days_late
                 FROM warehouse.fact_premium_payment f JOIN warehouse.dim_policy dp USING (policy_key)
                 WHERE f.payment_status = 'SUCCESS'"""
WH_SCHEDULES = """SELECT s.schedule_id, dp.policy_id, to_date(s.due_date_key::text,'YYYYMMDD') AS due_date
                  FROM warehouse.fact_premium_schedule s JOIN warehouse.dim_policy dp USING (policy_key)"""
VALID = "_run_id = :r AND _dq_status IN ('VALID','WARNING') AND NOT _is_duplicate"


def load_reference(conn, run_id: str | None = None) -> dict:
    """Muat data referensi (policies, claims, payments, schedules) untuk feature engineering.

    Dasar: data yang sudah dipublikasi di warehouse (dim_policy, fact_claim, fact_premium_payment
    berstatus SUCCESS, fact_premium_schedule). Bila `run_id` diberikan (mode scoring), baris staging run tsb.
    yang VALID/WARNING dan bukan duplikat ditambahkan/menggantikan versi warehouse (belum dipublikasi).
    Klaim run tsb. juga dikembalikan terpisah sebagai key "batch_claims" (klaim yang akan diskor).
    Kolom tanggal dikonversi ke datetime. `conn` = koneksi dengan akses baca warehouse & staging.
    """
    q = lambda s, p=None: pd.read_sql(text(s), conn, params=p)  # noqa: E731
    ref = {"policies": q(WH_POLICIES), "claims": q(WH_CLAIMS), "payments": q(WH_PAYMENTS), "schedules": q(WH_SCHEDULES)}
    if run_id:  # add this run's validated (not yet published) rows
        p = {"r": run_id}
        bp = q(f"""SELECT s.policy_id, s.customer_id, s.start_date, s.sum_assured::float AS sum_assured, pr.product_line
                   FROM staging.stg_policies s JOIN warehouse.dim_product pr ON pr.product_code = s.product_code
                   WHERE s._run_id = :r AND s._dq_status IN ('VALID','WARNING') AND NOT s._is_duplicate""", p)
        ref["policies"] = pd.concat([ref["policies"][~ref["policies"]["policy_id"].isin(bp["policy_id"])], bp])
        bc = q(f"SELECT claim_id, policy_id, submission_date, claimed_amount::float AS claimed_amount, claim_type "
               f"FROM staging.stg_claims WHERE {VALID}", p)
        bc = bc.merge(ref["policies"][["policy_id", "customer_id"]], on="policy_id", how="inner")
        ref["claims"] = pd.concat([ref["claims"][~ref["claims"]["claim_id"].isin(bc["claim_id"])], bc])
        ref["batch_claims"] = bc
        bpay = q(f"""SELECT p.policy_id, p.schedule_id, p.payment_date, p.payment_date - s.due_date AS days_late
                     FROM staging.stg_premium_payments p LEFT JOIN staging.stg_premium_schedules s
                       ON s.schedule_id = p.schedule_id AND s._run_id = p._run_id
                     WHERE p._run_id = :r AND p._dq_status IN ('VALID','WARNING') AND NOT p._is_duplicate
                       AND p.payment_status = 'SUCCESS'""", p)
        ref["payments"] = pd.concat([ref["payments"], bpay])
        bs = q(f"SELECT schedule_id, policy_id, due_date FROM staging.stg_premium_schedules WHERE {VALID}", p)
        ref["schedules"] = pd.concat([ref["schedules"][~ref["schedules"]["schedule_id"].isin(bs["schedule_id"])], bs])
    for k in ("policies", "claims", "payments", "schedules"):
        for c in ("start_date", "submission_date", "payment_date", "due_date"):
            if c in ref[k].columns:
                ref[k][c] = pd.to_datetime(ref[k][c])
    return ref


def build_features(claims: pd.DataFrame, ref: dict) -> pd.DataFrame:
    """As-of feature engineering. `claims` needs claim_id, policy_id, submission_date, claimed_amount, claim_type.

    Semua fitur dihitung "as-of" tanggal submission: hanya kejadian yang SEBELUM submission_date yang dihitung,
    sehingga fitur saat training sama dengan yang tersedia saat klaim baru masuk (tidak ada informasi masa depan).
    `ref` = output load_reference(). Mengembalikan claim_id, submission_date, dan kolom FEATURES; fitur
    numerik bisa NaN (mis. polis tidak ditemukan atau sum_assured nol).
    """
    c = claims[["claim_id", "policy_id", "submission_date", "claimed_amount", "claim_type"]].copy()
    c["submission_date"] = pd.to_datetime(c["submission_date"])
    # lampirkan atribut polis: customer_id, start_date, sum_assured, product_line
    c = c.merge(ref["policies"].drop_duplicates("policy_id"), on="policy_id", how="left")
    # log1p meredam ekor berat amount; nilai negatif dipotong ke 0 dulu
    c["log_claimed_amount"] = np.log1p(c["claimed_amount"].clip(lower=0))
    c["coverage_ratio"] = (c["claimed_amount"] / c["sum_assured"]).replace([np.inf, -np.inf], np.nan)
    c["policy_tenure_days"] = (c["submission_date"] - c["start_date"]).dt.days
    h = ref["claims"][["claim_id", "policy_id", "customer_id", "submission_date"]]
    # prior_claim_count: klaim lain pada POLIS yang sama dengan submission lebih awal (strictly <)
    m = c[["claim_id", "policy_id", "submission_date"]].merge(h, on="policy_id", suffixes=("", "_h"))
    m = m[(m["submission_date_h"] < m["submission_date"])]
    c["prior_claim_count"] = c["claim_id"].map(m.groupby("claim_id").size()).fillna(0)
    # claims_last_365d: klaim CUSTOMER yang sama (semua polisnya) dalam 365 hari sebelum submission
    m = c[["claim_id", "customer_id", "submission_date"]].merge(h, on="customer_id", suffixes=("", "_h"))
    m = m[(m["submission_date_h"] < m["submission_date"]) &
          (m["submission_date_h"] >= m["submission_date"] - pd.Timedelta(days=365))]
    c["claims_last_365d"] = c["claim_id"].map(m.groupby("claim_id").size()).fillna(0)
    # late_payment_ratio: porsi pembayaran sebelum submission yang telat > 7 hari (0.0 bila tak ada pembayaran)
    pay = ref["payments"]
    m = c[["claim_id", "policy_id", "submission_date"]].merge(pay, on="policy_id")
    m = m[m["payment_date"] < m["submission_date"]]
    g = m.groupby("claim_id")["days_late"]
    c["late_payment_ratio"] = c["claim_id"].map(g.apply(lambda s: float((s > 7).mean()))).fillna(0.0)
    # missed_payment_count: jadwal yang jatuh tempo > 30 hari sebelum submission dan belum dibayar
    # per tanggal submission (tidak pernah dibayar, atau baru dibayar pada/sesudah submission)
    first_paid = pay.groupby("schedule_id")["payment_date"].min()
    sch = ref["schedules"].assign(paid_date=lambda d: d["schedule_id"].map(first_paid))
    m = c[["claim_id", "policy_id", "submission_date"]].merge(sch, on="policy_id")
    missed = (m["due_date"] < m["submission_date"] - pd.Timedelta(days=30)) & \
             (m["paid_date"].isna() | (m["paid_date"] >= m["submission_date"]))
    c["missed_payment_count"] = c["claim_id"].map(m[missed].groupby("claim_id").size()).fillna(0)
    # kategori kosong diberi nilai eksplisit agar OneHotEncoder tidak menerima NaN
    c["claim_type"] = c["claim_type"].fillna("UNKNOWN")
    c["product_line"] = c["product_line"].fillna("UNKNOWN")
    assert_no_leakage(FEATURES)
    return c[["claim_id", "submission_date"] + FEATURES]


def _pipe(estimator) -> Pipeline:
    """Bungkus estimator dalam sklearn Pipeline: StandardScaler untuk NUMERIC, OneHotEncoder untuk CATEGORICAL.

    Preprocessing ikut di-fit di dalam pipeline sehingga hanya belajar dari data training dan ikut tersimpan
    di artefak model. handle_unknown="ignore": kategori baru saat inference tidak membuat error.
    """
    pre = ColumnTransformer([("num", StandardScaler(), NUMERIC),
                             ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL)])
    return Pipeline([("pre", pre), ("clf", estimator)])


def _metrics(y, p, thresholds) -> dict:
    """Hitung metrik evaluasi classifier dari label `y` (0/1) dan probabilitas `p`.

    Metrik ranking: ROC-AUC, PR-AUC (lebih informatif saat kelas positif jarang); kalibrasi: Brier score;
    plus base_rate dan n. Untuk threshold MEDIUM (thresholds["low"]) dan HIGH (thresholds["high"])
    dihitung precision, recall, F1, dan confusion matrix.
    """
    out = {"roc_auc": round(roc_auc_score(y, p), 4), "pr_auc": round(average_precision_score(y, p), 4),
           "brier": round(brier_score_loss(y, p), 4), "base_rate": round(float(np.mean(y)), 4), "n": int(len(y))}
    for name, t in (("medium_threshold", thresholds["low"]), ("high_threshold", thresholds["high"])):
        pred = (p >= t).astype(int)
        out[name] = {"threshold": t, "precision": round(precision_score(y, pred, zero_division=0), 4),
                     "recall": round(recall_score(y, pred, zero_division=0), 4),
                     "f1": round(f1_score(y, pred, zero_division=0), 4),
                     "confusion_matrix[[tn,fp],[fn,tp]]": confusion_matrix(y, pred).tolist()}
    return out


def train(activate_model: bool = False) -> dict:
    """Latih classifier risiko klaim (supervised), bandingkan LR vs RF, daftarkan yang terpilih ke registry.

    Label: special_investigation_flag dari staging.stg_claim_investigation_outcomes (versi terbaru per klaim),
    hanya yang outcome_date <= label_cutoff_date — label yang belum diketahui saat training tidak dipakai.
    Fitur as-of dari build_features() atas data warehouse. Split KRONOLOGIS (config
    risk_model.train_test_split_date, default 2026-01-01): submission < tanggal split = train,
    sisanya = test, meniru produksi (latih di masa lalu, uji di masa depan; split acak akan bocor waktu).
    Pemilihan model memakai aturan parsimony pada test PR-AUC. Ground truth trainer_only hanya untuk evaluasi.
    Role DB: msig_staging_processor (baca saja). Efek samping: artefak + governance.model_registry (aktif hanya
    jika activate_model=True) dan JSON evaluasi di outputs/claim_risk.
    """
    cfg = CFG["risk_model"]
    cutoff = pd.Timestamp(cfg["label_cutoff_date"])
    split = pd.Timestamp(cfg.get("train_test_split_date", "2026-01-01"))
    with role_session("msig_staging_processor") as conn:
        ref = load_reference(conn)
        labels = pd.read_sql(text("""SELECT DISTINCT ON (claim_id) claim_id, outcome_date, special_investigation_flag
                                     FROM staging.stg_claim_investigation_outcomes
                                     WHERE _dq_status IN ('VALID','WARNING') ORDER BY claim_id, updated_at DESC"""), conn)
    labels["outcome_date"] = pd.to_datetime(labels["outcome_date"])
    labels = labels[labels["outcome_date"] <= cutoff]            # only labels known at training time
    claims = ref["claims"][ref["claims"]["submission_date"] <= cutoff]
    feats = build_features(claims, ref).merge(labels[["claim_id", "special_investigation_flag"]], on="claim_id")
    feats = feats.dropna(subset=["coverage_ratio", "policy_tenure_days"])
    y = feats["special_investigation_flag"].astype(int).values
    tr = (feats["submission_date"] < split).values
    X = feats[FEATURES]
    candidates = {
        "logistic_regression": _pipe(LogisticRegression(max_iter=2000, C=1.0)),
        "random_forest": _pipe(RandomForestClassifier(n_estimators=400, max_depth=8, min_samples_leaf=30,
                                                      random_state=cfg["random_state"],
                                                      n_jobs=-1)),
    }
    th = cfg["thresholds"]
    comparison, fitted = {}, {}
    for name, model in candidates.items():
        model.fit(X[tr], y[tr])
        p = model.predict_proba(X[~tr])[:, 1]
        comparison[name] = {"test": _metrics(y[~tr], p, th),
                            "train": _metrics(y[tr], model.predict_proba(X[tr])[:, 1], th)}
        fitted[name] = model
    # Parsimony rule: keep the simpler, interpretable baseline unless the complex model improves
    # test PR-AUC by more than 0.01 (small gains are within noise on ~2k test claims).
    gain = comparison["random_forest"]["test"]["pr_auc"] - comparison["logistic_regression"]["test"]["pr_auc"]
    best = "random_forest" if gain > 0.01 else "logistic_regression"
    # No class re-weighting: predicted probabilities stay on the base-rate scale, so LOW/MEDIUM/HIGH thresholds
    # (config risk_model.thresholds) are interpretable. Brier score in the metrics checks calibration.
    v, s = dataset_selection()
    gt = PATHS.trainer_dir(v, s) / "claim_risk_ground_truth.csv"
    trainer_eval = {}
    if gt.exists():
        g = pd.read_csv(gt).merge(feats[["claim_id"]][~tr], on="claim_id")
        p = fitted[best].predict_proba(feats.set_index("claim_id").loc[g["claim_id"], FEATURES])[:, 1]
        trainer_eval = {"spearman_vs_hidden_true_probability": round(float(pd.Series(p).corr(
            g["true_risk_probability"].reset_index(drop=True), method="spearman")), 4)}
    importances = {}
    rf = fitted["random_forest"]
    names = rf.named_steps["pre"].get_feature_names_out()
    importances = dict(sorted(zip(names, rf.named_steps["clf"].feature_importances_.round(4).tolist()),
                              key=lambda kv: -kv[1])[:15])
    lr = fitted["logistic_regression"]
    coefs = dict(zip(lr.named_steps["pre"].get_feature_names_out(), lr.named_steps["clf"].coef_[0].round(4).tolist()))
    metrics = {"selected": best, "comparison": comparison, "trainer_only_eval": trainer_eval,
               "rf_feature_importance": importances, "lr_coefficients": coefs,
               "train_rows": int(tr.sum()), "test_rows": int((~tr).sum()), "label_cutoff": str(cutoff.date()),
               "split_date": str(split.date())}
    reg = save_and_register(MODEL_NAME, fitted[best], {"algorithm": best, "advisory_only": True},
                            best, f"submission < {split.date()} (labels known by {cutoff.date()})", FEATURES,
                            {"thresholds": th, "estimator": str(candidates[best].named_steps["clf"])}, metrics,
                            notes="Educational, advisory-only risk score on synthetic data.")
    if activate_model:
        from .model_registry import activate
        activate(MODEL_NAME, reg["model_version"])
    out = PATHS.ai / "outputs" / "claim_risk"
    out.mkdir(parents=True, exist_ok=True)
    payload = json.dumps({"dataset": f"{v}/{s}", "registry": reg, **metrics}, indent=2, default=str)
    (out / "claim_risk_model_evaluation.json").write_text(payload)              # latest
    (out / f"claim_risk_model_evaluation_{v}_{s}.json").write_text(payload)     # per dataset
    return {"registry": reg, **metrics}


def categorize(score: np.ndarray) -> np.ndarray:
    """Petakan skor probabilitas ke kategori: >= high → HIGH, >= low → MEDIUM, selain itu LOW.

    Threshold dari config risk_model.thresholds. Kategori hanya saran (advisory) untuk prioritas review.
    """
    th = CFG["risk_model"]["thresholds"]
    return np.where(score >= th["high"], "HIGH", np.where(score >= th["low"], "MEDIUM", "LOW"))


def score_run(run_id: str) -> dict:
    """Skor klaim valid milik satu run dengan model ACTIVE (inference, tanpa training).

    Fitur dibangun as-of dari warehouse + staging run ini (load_reference dengan run_id). Hasil (fitur,
    claim_risk_score, model_version) disimpan ke risk_scores.parquet di folder run; belum ditulis ke DB.
    Returns status NO_ACTIVE_MODEL / NO_CLAIMS (parquet kosong) / SCORED beserta ringkasan.
    """
    model, meta = load_active(MODEL_NAME)
    if model is None:
        return {"status": "NO_ACTIVE_MODEL", "scored": 0}
    with role_session("msig_staging_processor") as conn:
        ref = load_reference(conn, run_id)
    batch = ref.get("batch_claims", pd.DataFrame())
    if batch.empty:
        pd.DataFrame().to_parquet(run_dir(run_id) / "risk_scores.parquet")
        return {"status": "NO_CLAIMS", "scored": 0, "model_version": meta["model_version"]}
    feats = build_features(batch, ref)
    feats["claim_risk_score"] = model.predict_proba(feats[FEATURES])[:, 1].round(4)
    feats["model_version"] = meta["model_version"]
    feats.to_parquet(run_dir(run_id) / "risk_scores.parquet", index=False)
    return {"status": "SCORED", "scored": int(len(feats)), "model_version": meta["model_version"],
            "mean_score": round(float(feats["claim_risk_score"].mean()), 4), "rows_out": int(len(feats))}


def write_enrichment(run_id: str) -> dict:
    """Tulis hasil score_run() ke staging.enriched_claims (langkah ENRICH), advisory only.

    Validasi skor harus di [0, 1], tambahkan claim_risk_category dan inference_timestamp, kembalikan
    log_claimed_amount ke claimed_amount (expm1). Idempotent per run: hapus baris run_id lama lalu COPY ulang.
    Role DB: msig_staging_processor. Returns status, rows_out, dan distribusi kategori.
    """
    path = run_dir(run_id) / "risk_scores.parquet"
    if not path.exists():
        return {"status": "SKIPPED_NO_SCORES", "rows_out": 0}
    f = pd.read_parquet(path)
    if f.empty:
        return {"status": "NO_CLAIMS", "rows_out": 0}
    if not f["claim_risk_score"].between(0, 1).all():
        raise ValueError("Risk scores outside [0,1] — refusing to enrich")
    f["claim_risk_category"] = categorize(f["claim_risk_score"].values)
    f["inference_timestamp"] = datetime.now(timezone.utc).isoformat()
    f["run_id"] = run_id
    f = f.rename(columns={"log_claimed_amount": "claimed_amount"})
    f["claimed_amount"] = np.expm1(f["claimed_amount"]).round(2)
    cols = ["run_id", "claim_id", "claimed_amount", "coverage_ratio", "policy_tenure_days", "prior_claim_count",
            "claims_last_365d", "late_payment_ratio", "missed_payment_count", "claim_risk_score",
            "claim_risk_category", "model_version", "inference_timestamp"]
    for c in ("policy_tenure_days", "prior_claim_count", "claims_last_365d", "missed_payment_count"):
        f[c] = f[c].fillna(0).astype(int)
    with role_session("msig_staging_processor") as conn:
        conn.execute(text("DELETE FROM staging.enriched_claims WHERE run_id = :r"), {"r": run_id})
        copy_dataframe(f[cols].replace({np.nan: None}), "staging.enriched_claims", conn, cols)
    dist = f["claim_risk_category"].value_counts().to_dict()
    return {"status": "ENRICHED", "rows_out": int(len(f)), "category_distribution": dist,
            "advisory_only": True}
