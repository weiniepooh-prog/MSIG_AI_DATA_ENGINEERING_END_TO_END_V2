"""step08_profile_data.py — YData Profiling HTML reports (full / minimal) for staged tables.

Objective : Describe the data (completeness, uniqueness, distributions, correlations, outliers, types).
            Profiling DESCRIBES data — an unusual value is not automatically invalid (rules decide that).
Context   : M3 — profiling vs deterministic rules vs ML anomaly detection.
Input     : latest staged version of staging.stg_<table> (internal, read under msig_staging_processor)
Config    : --mode minimal|full, --tables claims policies ..., --sample N (default 20000)
Privacy   : RESTRICTED columns (names, NIK, email, phone, address, bank account, diagnosis) are EXCLUDED
            before profiling, so HTML reports contain no direct identifiers.
Output    : 06_Data_Quality_Anomaly_Detection/outputs/profiling/<table>_<mode>.html + profile_summary.json
Command   : python 06_Data_Quality_Anomaly_Detection/step08_profile_data.py --mode minimal
"""
from __future__ import annotations

import argparse
import json
import logging
import warnings

import pandas as pd
from sqlalchemy import text

from msig_de.config import PATHS
from msig_de.contracts import classification
from msig_de.db import role_session

warnings.filterwarnings("ignore")
logging.getLogger("ydata_profiling").setLevel(logging.ERROR)
OUT = PATHS.dq / "outputs" / "profiling"


def load_latest(table: str, sample: int) -> pd.DataFrame:
    """Ambil sampel acak versi terbaru tiap record dari staging.stg_<table> untuk profiling.

    Memakai role msig_staging_processor; kolom RESTRICTED tidak di-SELECT. DISTINCT ON PK + _transformed_at DESC
    memilih versi terakhir. Kolom NUMERIC (Decimal) dikonversi ke float agar bisa diprofil.
    """
    cls = classification(table)
    cols = [c for c, k in cls.items() if not k.startswith("RESTRICTED")]
    pk = cols[0]
    with role_session("msig_staging_processor") as conn:
        df = pd.read_sql(text(f"""SELECT {', '.join(cols)} FROM (SELECT DISTINCT ON ({pk}) * FROM staging.stg_{table}
                                  ORDER BY {pk}, _transformed_at DESC) x ORDER BY random() LIMIT :n"""),
                         conn, params={"n": sample})
    from decimal import Decimal
    for c in df.columns:   # NUMERIC arrives as Decimal objects; profiling needs float
        nn = df[c].dropna()
        if len(nn) and isinstance(nn.iloc[0], Decimal):
            df[c] = df[c].astype(float)
    return df


def main() -> None:
    """Entry point CLI: buat laporan ydata-profiling (HTML) per tabel staging dan ringkasannya.

    Mode minimal lebih cepat; full lebih lengkap (korelasi/interaksi). Output ke outputs/profiling:
    <table>_<mode>.html dan profile_summary_<mode>.json (missing %, duplikat, alert, kolom yang dikecualikan).
    """
    from ydata_profiling import ProfileReport
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["minimal", "full"], default="minimal")
    ap.add_argument("--tables", nargs="+", default=["claims", "policies", "premium_payments", "customers"])
    ap.add_argument("--sample", type=int, default=20000)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    summary = {}
    for t in a.tables:
        df = load_latest(t, a.sample)
        for c in df.columns:
            if df[c].dtype == object:
                try:
                    df[c] = pd.to_datetime(df[c]) if c.endswith("_date") else df[c]
                except (ValueError, TypeError):
                    pass
        rep = ProfileReport(df, title=f"{t} — synthetic data profile ({a.mode})", minimal=(a.mode == "minimal"),
                            progress_bar=False, explorative=(a.mode == "full"),
                            # chi-squared uniformity test disabled: incompatible scipy/ydata combination raises in
                            # full mode; all other statistics, correlations and interactions are kept
                            vars={"num": {"chi_squared_threshold": 0.0}, "cat": {"chi_squared_threshold": 0.0}})
        path = OUT / f"{t}_{a.mode}.html"
        rep.to_file(path)
        desc = rep.get_description()
        summary[t] = {"rows": int(len(df)), "columns": int(df.shape[1]), "report": str(path.relative_to(PATHS.root)),
                      "missing_cells_pct": round(float(df.isna().mean().mean() * 100), 3),
                      "duplicate_rows": int(df.duplicated().sum()),
                      "alerts": [str(x) for x in getattr(desc, "alerts", [])][:25],
                      "excluded_restricted_columns": [c for c, k in classification(t).items() if k.startswith("RESTRICTED")]}
        print(f"{t}: {path.name} ({len(df)} rows, {len(summary[t]['alerts'])} alerts)")
    (OUT / f"profile_summary_{a.mode}.json").write_text(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
