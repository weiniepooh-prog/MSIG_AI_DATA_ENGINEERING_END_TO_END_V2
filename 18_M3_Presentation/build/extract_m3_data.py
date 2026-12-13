"""extract_m3_data.py — snapshot READ-ONLY angka/chart untuk deck M3 (dijalankan manual, bukan oleh build_M3.py).

Membaca monitoring.batch_metrics (role read-only msig_monitoring_viewer via load_batch_metrics) dan model
Isolation Forest ACTIVE dari governance.model_registry, menghitung ulang fitur + skor di memori (tidak menulis
apa pun ke database), lalu menyimpan JSON ke build/data/m3_chart_data.json. build_M3.py hanya membaca JSON ini,
sehingga build tetap reproducible tanpa database.

Pemakaian (repo root, venv project):
    .venv/bin/python 18_M3_Presentation/build/extract_m3_data.py
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from msig_de.anomaly import build_features, load_batch_metrics, statistical_detectors
from msig_de.anomaly_model import _if_score
from msig_de.model_registry import load_active

OUT = Path(__file__).resolve().parent / "data" / "m3_chart_data.json"


def main() -> None:
    """Hitung snapshot chart (baseline harian, scatter fitur, distribusi skor) dan simpan sebagai JSON."""
    bm = load_batch_metrics()
    f0 = build_features(bm)
    f = f0[f0.seasonal_baseline.notna() & f0.amount_baseline.notna()].reset_index(drop=True)
    train = f.batch_date < "2026-03-01"
    stat = statistical_detectors(f, train)
    bundle, meta = load_active("batch_anomaly_iforest")
    f["score"] = _if_score(bundle["model"], f[bundle["features"]])
    thr = float(bundle["threshold"])
    w = f0[(f0.batch_date >= "2026-06-08") & (f0.batch_date <= "2026-08-04")]
    s_all, s_tr = f["score"].to_numpy(), f.loc[train, "score"].to_numpy()
    edges = np.round(np.arange(-0.18, 0.26, 0.02), 2)
    hist, _ = np.histogram(s_all, bins=edges)
    c = bm.claim_count.astype(float)
    pick = f.batch_date.isin(pd.to_datetime(["2025-01-15", "2026-07-27", "2026-07-28"]))
    out = {
        "extracted_on": str(date.today()), "model_version": meta["model_version"], "threshold": thr,
        "days_all": int(len(bm)), "days_scored": int(len(f)), "days_train": int(train.sum()),
        "if_flagged": int((s_all > thr).sum()),
        "quantiles_rescored": {str(q): [round(float(np.quantile(s_tr, q)), 4), int((s_all > np.quantile(s_tr, q)).sum())]
                               for q in (0.90, 0.95, 0.99)},
        "count_stats": {"mean": round(c.mean(), 1), "median": c.median(), "sd": round(c.std(), 1),
                        "q1": c.quantile(.25), "q3": c.quantile(.75), "max": int(c.max())},
        "chart_baseline": {"cats": [d.strftime("%d %b") for d in w.batch_date], "count": w.claim_count.astype(float).tolist(),
                           "ma": w.ma.round(1).tolist(), "upper": (w.ma + 3 * w.sd).round(1).tolist(),
                           "seasonal": w.seasonal_baseline.round(1).tolist()},
        "scatter": {"x": f.log_count_ratio.round(3).tolist(), "y": f.log_median_ratio.round(3).tolist(),
                    "flag": (f.score > thr).tolist()},
        "hist": {"edges": edges[:-1].tolist(), "days": hist.tolist()},
        "days": f.loc[pick, ["batch_date", "claim_count", "seasonal_baseline", "seasonal_mad", "ma", "sd",
                             "log_count_ratio", "log_median_ratio", "score"]].assign(
            batch_date=lambda x: x.batch_date.dt.date.astype(str)).round(4).to_dict("records"),
        "detectors": stat.loc[pick, ["moving_average_zscore_score", "robust_seasonal_score", "moving_average_zscore",
                                     "robust_seasonal"]].round(3).to_dict("records"),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, default=str))
    print(f"wrote {OUT} ({out['days_scored']} scored days, model {out['model_version']}, threshold {thr:.4f})")


if __name__ == "__main__":
    main()
