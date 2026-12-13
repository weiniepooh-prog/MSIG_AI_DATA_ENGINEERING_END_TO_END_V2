"""Batch metrics + anomaly detection (M3 + M5 'Detect').

Batch = all claim records that ARRIVED on a calendar day (created_at, Asia/Jakarta). Arrival-based
batches make missing/late feeds visible (a late batch shows as a drop, then a spike).

Detectors
---------
* moving_average_zscore : (x - MA28) / SD28 of previous 28 days               (classic, not seasonal)
* global_zscore         : (x - mean) / sd over the training history             (naive baseline)
* rolling_iqr           : outside [Q1 - k·IQR, Q3 + k·IQR] of previous 28 days
* robust_seasonal       : same-weekday median of previous 4 weeks + MAD robust z (seasonality aware)
                          on volume and mean amount, plus quality-rate guards
* isolation_forest      : unsupervised ML on seasonally-normalized features, trained on history
                          (chronological split), threshold calibrated on the TRAINING score quantile
Anomalies trigger investigation (alert + human review), never automatic rejection.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from sqlalchemy import text

from .config import CFG
from .db import role_session

BATCH_METRICS_SQL = """
WITH latest AS (   -- latest staged version of every claim across all runs
    SELECT DISTINCT ON (claim_id) claim_id, claim_number, claim_type, claimed_amount, claim_status,
           incident_date, submission_date, created_at
    FROM staging.stg_claims ORDER BY claim_id, _transformed_at DESC),
flagged AS (
    SELECT *, (created_at AT TIME ZONE 'Asia/Jakarta')::date AS batch_date,
           row_number() OVER (PARTITION BY claim_number ORDER BY claim_id) > 1 AS is_dup,
           (claimed_amount IS NULL OR claimed_amount <= 0
            OR claim_status NOT IN ('SUBMITTED','UNDER_ASSESSMENT','APPROVED','REJECTED','SETTLED')
            OR incident_date > submission_date) AS is_invalid,
           (claim_type IS NULL OR claimed_amount IS NULL) AS is_missing,
           (created_at AT TIME ZONE 'Asia/Jakarta')::date - submission_date > 3 AS is_late
    FROM latest)
SELECT batch_date, count(*) AS claim_count,
       sum(claimed_amount) FILTER (WHERE claimed_amount > 0 AND NOT is_dup) AS total_claimed_amount,
       avg(claimed_amount) FILTER (WHERE claimed_amount > 0 AND NOT is_dup) AS mean_claimed_amount,
       percentile_cont(0.5) WITHIN GROUP (ORDER BY claimed_amount) FILTER (WHERE claimed_amount > 0 AND NOT is_dup)
           AS median_claimed_amount,
       avg(is_missing::int) AS missing_rate, avg(is_dup::int) AS duplicate_rate,
       avg(is_invalid::int) AS invalid_rate, avg(is_late::int) AS late_arrival_rate,
       NULL::jsonb AS product_volume,
       EXTRACT(EPOCH FROM now() - max(created_at)) / 3600 AS freshness_hours
FROM flagged GROUP BY batch_date"""


def compute_batch_metrics(run_id: str, only_dates: list | None = None) -> dict:
    """Hitung metrik per batch harian dari staging.stg_claims dan upsert ke monitoring.batch_metrics.

    Batch = klaim yang TIBA pada satu hari kalender (created_at, Asia/Jakarta); per klaim dipakai versi
    staging terbaru. Hari tanpa kedatangan di dalam rentang diisi claim_count = 0 agar batch hilang terlihat.
    Role DB: msig_staging_processor. Metrik: volume, total/mean/median amount, missing/duplicate/invalid/
    late-arrival rate, product_volume (JSON per claim_type), freshness_hours.

    Args:
        run_id: disimpan sebagai computed_run_id (dipakai anomaly_model.infer untuk memilih tanggal run ini).
        only_dates: bila diisi, hanya tanggal ini yang ditulis; None = tulis semua tanggal.

    Returns:
        Ringkasan: jumlah tanggal, tanggal pertama/terakhir, jumlah hari volume nol, rows_out.
    """
    sql = BATCH_METRICS_SQL
    with role_session("msig_staging_processor") as conn:
        df = pd.read_sql(text(sql), conn)
        if df.empty:
            return {"dates": 0, "rows_out": 0}
        vol = pd.read_sql(text("""
            SELECT (created_at AT TIME ZONE 'Asia/Jakarta')::date AS batch_date, COALESCE(claim_type,'UNKNOWN') AS t,
                   count(*) AS n
            FROM (SELECT DISTINCT ON (claim_id) claim_id, claim_type, created_at FROM staging.stg_claims
                  ORDER BY claim_id, _transformed_at DESC) x GROUP BY 1, 2"""), conn)
        pv = vol.groupby("batch_date").apply(lambda g: json.dumps(dict(zip(g["t"], g["n"].astype(int)))))
        df["product_volume"] = df["batch_date"].map(pv)
        # missing batches: calendar days without any arrival inside the observed range
        hi = max(df["batch_date"].max(), max(only_dates)) if only_dates else df["batch_date"].max()
        full = pd.date_range(df["batch_date"].min(), hi, freq="D").date
        df = df.set_index("batch_date").reindex(full).rename_axis("batch_date").reset_index()
        df["claim_count"] = df["claim_count"].fillna(0).astype(int)
        for c in ("missing_rate", "duplicate_rate", "invalid_rate", "late_arrival_rate"):
            df[c] = df[c].fillna(0.0)
        df["product_volume"] = df["product_volume"].fillna("{}")
        if only_dates is not None:
            df = df[df["batch_date"].isin(set(only_dates))]
        df["computed_run_id"] = run_id
        rows = df.replace({np.nan: None}).to_dict("records")
        conn.execute(text("""
            INSERT INTO monitoring.batch_metrics (batch_date, claim_count, total_claimed_amount, mean_claimed_amount,
                median_claimed_amount, missing_rate, duplicate_rate, invalid_rate, late_arrival_rate, product_volume,
                freshness_hours, computed_run_id, computed_at)
            VALUES (:batch_date, :claim_count, :total_claimed_amount, :mean_claimed_amount, :median_claimed_amount,
                :missing_rate, :duplicate_rate, :invalid_rate, :late_arrival_rate, CAST(:product_volume AS JSONB),
                :freshness_hours, :computed_run_id, now())
            ON CONFLICT (batch_date) DO UPDATE SET claim_count = EXCLUDED.claim_count,
                total_claimed_amount = EXCLUDED.total_claimed_amount, mean_claimed_amount = EXCLUDED.mean_claimed_amount,
                median_claimed_amount = EXCLUDED.median_claimed_amount, missing_rate = EXCLUDED.missing_rate,
                duplicate_rate = EXCLUDED.duplicate_rate, invalid_rate = EXCLUDED.invalid_rate,
                late_arrival_rate = EXCLUDED.late_arrival_rate, product_volume = EXCLUDED.product_volume,
                freshness_hours = EXCLUDED.freshness_hours, computed_run_id = EXCLUDED.computed_run_id,
                computed_at = now()"""), rows)
    return {"dates": len(rows), "first": str(df["batch_date"].min()), "last": str(df["batch_date"].max()),
            "zero_volume_days": int((df["claim_count"] == 0).sum()), "rows_out": len(rows)}


def load_batch_metrics(conn=None) -> pd.DataFrame:
    """Baca seluruh monitoring.batch_metrics (urut batch_date) sebagai DataFrame bertipe.

    Bila `conn` tidak diberikan, membuka koneksi sendiri dengan role read-only msig_monitoring_viewer.
    batch_date dikonversi ke datetime dan kolom amount/rate (NUMERIC di DB) dipaksa menjadi float.
    """
    sql = "SELECT * FROM monitoring.batch_metrics ORDER BY batch_date"
    if conn is not None:
        df = pd.read_sql(text(sql), conn)
    else:
        with role_session("msig_monitoring_viewer") as c:
            df = pd.read_sql(text(sql), c)
    df["batch_date"] = pd.to_datetime(df["batch_date"])
    for c in ("total_claimed_amount", "mean_claimed_amount", "median_claimed_amount", "missing_rate",
              "duplicate_rate", "invalid_rate", "late_arrival_rate"):
        df[c] = pd.to_numeric(df[c], errors="coerce").astype(float)
    return df


# --------------------------------------------------------------------------------------- features
# Mean claim amount is dominated by rare full-sum-assured DEATH/CI claims (heavy tail), so the robust
# median ratio is used for amount shifts; the mean is kept only for dashboards.
# Model features are configured in config.yaml › anomaly.isolation_forest.features (default below). Inference
# always uses the feature list stored inside the ACTIVE model artifact, so changing config only affects the
# next training run.
_DEFAULT_IF_FEATURES = ["log_count_ratio", "log_median_ratio", "missing_rate", "duplicate_rate", "invalid_rate",
                        "late_arrival_rate"]
IF_FEATURES = list(CFG["anomaly"]["isolation_forest"].get("features") or _DEFAULT_IF_FEATURES)


def build_features(bm: pd.DataFrame) -> pd.DataFrame:
    """Seasonality-aware features. All baselines use ONLY past data (shift(1)) — no look-ahead.

    Membangun baseline (median hari-sama 4 minggu, median/MAD amount, MA/SD/Q1/Q3 jendela
    rolling_window_days) lalu rasio log terhadap baseline. shift(1) memastikan hari ini tidak ikut
    menghitung baseline-nya sendiri. Baris awal (warm-up) bernilai NaN karena riwayat belum cukup.
    """
    df = bm.sort_values("batch_date").reset_index(drop=True).copy()
    w = CFG["anomaly"]["rolling_window_days"]
    cnt = df["claim_count"].astype(float)
    df["weekday"] = df["batch_date"].dt.dayofweek
    # same-weekday baseline: median of previous 4 same weekdays
    df["seasonal_baseline"] = df.groupby("weekday")["claim_count"].transform(
        lambda s: s.astype(float).shift(1).rolling(4, min_periods=2).median())
    df["seasonal_mad"] = df.groupby("weekday")["claim_count"].transform(
        lambda s: s.astype(float).shift(1).rolling(4, min_periods=2).apply(
            lambda x: np.median(np.abs(x - np.median(x))), raw=True))
    amt = df["mean_claimed_amount"].ffill()
    df["amount_baseline"] = amt.shift(1).rolling(w, min_periods=7).median()
    df["amount_mad"] = amt.shift(1).rolling(w, min_periods=7).apply(lambda x: np.median(np.abs(x - np.median(x))), raw=True)
    med = df["median_claimed_amount"].ffill()
    df["median_baseline"] = med.shift(1).rolling(w, min_periods=7).median()
    df["median_mad"] = med.shift(1).rolling(w, min_periods=7).apply(lambda x: np.median(np.abs(x - np.median(x))), raw=True)
    df["ma"] = cnt.shift(1).rolling(w, min_periods=7).mean()
    df["sd"] = cnt.shift(1).rolling(w, min_periods=7).std()
    df["q1"] = cnt.shift(1).rolling(w, min_periods=7).quantile(0.25)
    df["q3"] = cnt.shift(1).rolling(w, min_periods=7).quantile(0.75)
    df["log_count_ratio"] = np.log((cnt + 1) / (df["seasonal_baseline"] + 1))
    df["log_amount_ratio"] = np.log((df["mean_claimed_amount"].fillna(df["amount_baseline"]) + 1) / (df["amount_baseline"] + 1))
    df["log_median_ratio"] = np.log((df["median_claimed_amount"].fillna(df["median_baseline"]) + 1) / (df["median_baseline"] + 1))
    return df


def statistical_detectors(df: pd.DataFrame, train_mask: pd.Series | None = None) -> pd.DataFrame:
    """Jalankan detektor statistik (tanpa ML) pada output build_features().

    Untuk tiap detektor menghasilkan kolom `<nama>_score` dan flag boolean `<nama>`: moving_average_zscore,
    global_zscore, rolling_iqr, robust_seasonal (robust z volume & median amount > 3.5, volume nol, atau
    rate kualitas > 10%). global_zscore memakai mean/SD hanya dari `train_mask` bila diberikan.
    Pada hari warm-up (baseline belum ada) flag selain global_zscore dipaksa False.
    """
    a = CFG["anomaly"]
    cnt = df["claim_count"].astype(float)
    out = pd.DataFrame({"batch_date": df["batch_date"]})
    out["moving_average_zscore_score"] = ((cnt - df["ma"]) / df["sd"].replace(0, np.nan)).abs()
    out["moving_average_zscore"] = out["moving_average_zscore_score"] > a["zscore_threshold"]
    ref = cnt[train_mask] if train_mask is not None else cnt
    out["global_zscore_score"] = ((cnt - ref.mean()) / ref.std()).abs()
    out["global_zscore"] = out["global_zscore_score"] > a["zscore_threshold"]
    iqr = df["q3"] - df["q1"]
    k = a["iqr_multiplier"]
    out["rolling_iqr_score"] = np.maximum(df["q1"] - k * iqr - cnt, cnt - df["q3"] - k * iqr) / iqr.replace(0, np.nan)
    out["rolling_iqr"] = (cnt < df["q1"] - k * iqr) | (cnt > df["q3"] + k * iqr)
    # robust seasonal: MAD floors avoid division by ~0 on low-volume days
    mad_c = np.maximum(1.4826 * df["seasonal_mad"], np.sqrt(df["seasonal_baseline"].clip(lower=1)))
    rz_c = (cnt - df["seasonal_baseline"]) / mad_c
    mad_a = np.maximum(1.4826 * df["median_mad"], 0.1 * df["median_baseline"])
    rz_a = (df["median_claimed_amount"] - df["median_baseline"]) / mad_a
    quality = (df["duplicate_rate"] > 0.10) | (df["invalid_rate"] > 0.10) | (df["missing_rate"] > 0.10)
    out["robust_seasonal_score"] = np.nanmax(np.vstack([rz_c.abs().fillna(0), rz_a.abs().fillna(0)]), axis=0)
    out["robust_seasonal"] = (rz_c.abs() > 3.5) | (rz_a.abs() > 3.5) | (cnt == 0) | quality
    warm = df["seasonal_baseline"].isna() | df["median_baseline"].isna()
    for c in ("moving_average_zscore", "rolling_iqr", "robust_seasonal"):
        out.loc[warm, c] = False
    return out


# --------------------------------------------------------------------------------------- evaluation helpers
def ground_truth_days(labels: pd.DataFrame) -> tuple[set, set]:
    """Point-anomaly arrival days and gradual-drift days from trainer-only ground truth.

    Mengubah label trainer_only (daily_anomaly_labels.csv) menjadi dua set Timestamp. Hanya untuk EVALUASI,
    tidak pernah dipakai saat training. Late batch menandai dua hari: hari drop (d) dan hari tiba (d + factor).
    """
    point, drift = set(), set()
    for _, r in labels.iterrows():
        if r["anomaly_type"] == "gradual_amount_drift":
            a, b = r["business_date"].split("..")
            drift |= set(pd.date_range(a, b).normalize())
        elif r["anomaly_type"] == "late_batch_missing_on_arrival_day":
            d = pd.Timestamp(r["business_date"])
            point |= {d, d + pd.Timedelta(days=int(r["factor"]))}  # drop on day d, spike on arrival day
        else:
            point.add(pd.Timestamp(r["business_date"]))
    return point, drift


def confusion(pred: pd.Series, truth: pd.Series) -> dict:
    """Hitung confusion matrix (tp/fp/fn/tn) serta precision, recall, F1 dari dua Series boolean sejajar.

    Pembagian dengan nol menghasilkan 0.0; metrik dibulatkan 3 desimal.
    """
    tp = int((pred & truth).sum()); fp = int((pred & ~truth).sum())
    fn = int((~pred & truth).sum()); tn = int((~pred & ~truth).sum())
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * p * r / (p + r) if p + r else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "precision": round(p, 3), "recall": round(r, 3), "f1": round(f1, 3)}
