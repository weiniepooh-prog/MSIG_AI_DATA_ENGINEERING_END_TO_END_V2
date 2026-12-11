"""step07b_profile_for_ai.py — Internal profile + sanitized, AI-approved statistical summary (M2/M3/M6).

Objective : Describe data shape (not individual records) so an AI assistant can reason about NULLs,
            cardinality and value domains when writing SQL — without seeing personal data.
Context   : M2 (AI-assisted SQL context), M6 (minimization, rare-value suppression).
Input     : source.<table> (primary DB) via role msig_source_reader in a READ ONLY transaction.
Config    : --tables ; k = config governance.rare_value_suppression_threshold (default 10).
Logic     : internal profile: count, nulls, unique, duplicates, min/max, mean, median, std, quantiles,
            full categorical distributions.
            AI-approved profile: only KEEP columns get value statistics; categorical values with
            count < k are merged into "__SUPPRESSED__"; CONFIDENTIAL numerics get rounded quartiles only
            (no min/max — extremes identify single records); RESTRICTED personal columns get null-rate only;
            CONFIDENTIAL personal/sensitive categoricals get k-suppressed aggregate counts only;
            EXCLUDE columns are omitted.
Output    : outputs/internal/data_profile_internal.json
            ai_workspace/approved_metadata/data_profile_ai_approved.json
Logging   : structured JSON log → runtime/logs/step07b.jsonl
Errors    : none expected; a column type that cannot be profiled is reported as type_only.
Command   : .venv/bin/python 05_AI_Assisted_SQL/step07b_profile_for_ai.py
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import text

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sql_safety import column_policy  # noqa: E402

from msig_de.config import CFG, PATHS  # noqa: E402
from msig_de.contracts import TABLES, column_names  # noqa: E402
from msig_de.db import get_engine  # noqa: E402
from msig_de.logging_utils import get_logger, log_event  # noqa: E402

log = get_logger("step07b")
K = CFG["governance"]["rare_value_suppression_threshold"]


def _round_sig(x, sig=2):
    """Bulatkan angka ke `sig` angka penting (mis. 12345 -> 12000) agar statistik tidak terlalu presisi.

    None, NaN, dan 0 dikembalikan apa adanya.
    """
    if x is None or (isinstance(x, float) and math.isnan(x)) or x == 0:
        return x
    return round(x, -int(math.floor(math.log10(abs(x)))) + (sig - 1))


def profile_column(s: pd.Series) -> dict:
    """Buat profil statistik satu kolom: count, null, unique, duplikat, plus statistik sesuai jenis.

    Jenis numeric -> min/max/mean/median/std/kuantil; temporal -> min/max; categorical -> distribusi (top 50).
    Ini profil INTERNAL (lengkap), belum disaring untuk AI.
    """
    out = {"count": int(s.size), "nulls": int(s.isna().sum()), "null_rate": round(float(s.isna().mean()), 5),
           "unique": int(s.nunique(dropna=True))}
    nn = s.dropna()
    out["duplicate_values"] = int(len(nn) - nn.nunique())
    if pd.api.types.is_numeric_dtype(s) and not pd.api.types.is_bool_dtype(s):
        x = nn.astype(float)
        if len(x):
            q = x.quantile([0.05, 0.25, 0.5, 0.75, 0.95])
            out.update({"kind": "numeric", "min": float(x.min()), "max": float(x.max()), "mean": float(x.mean()),
                        "median": float(x.median()), "std": float(x.std()),
                        "quantiles": {str(k): float(v) for k, v in q.items()}})
    elif pd.api.types.is_datetime64_any_dtype(s) or s.dtype == object and len(nn) and hasattr(nn.iloc[0], "isoformat"):
        out.update({"kind": "temporal", "min": str(nn.min()) if len(nn) else None, "max": str(nn.max()) if len(nn) else None})
    else:
        vc = nn.astype(str).value_counts()
        out.update({"kind": "categorical", "distribution": {k: int(v) for k, v in vc.head(50).items()}})
    return out


def approve(table: str, col: str, prof: dict) -> dict | None:
    """Saring profil internal satu kolom menjadi versi yang aman dibagikan ke AI, atau None bila kolom EXCLUDE.

    MASK hanya null rate; kolom mirip identifier tidak diberi distribusi; GENERALIZE non-kategori tanpa statistik nilai.
    Kategori dengan frekuensi < K disembunyikan (__SUPPRESSED__); numerik CONFIDENTIAL hanya kuartil yang dibulatkan.
    """
    pol = column_policy(table, col)
    cls = next(c[3] for c in TABLES[table]["columns"] if c[0] == col).split("|")[0]
    if pol == "EXCLUDE":
        return None
    base = {"policy": pol, "null_rate": prof["null_rate"], "kind": prof.get("kind")}
    if pol == "MASK":
        return base  # null-rate only: values identify people
    if prof.get("kind") == "categorical" and prof["unique"] > 0.5 * max(prof["count"] - prof["nulls"], 1):
        base.update({"kind": "identifier_like", "unique_ratio": round(prof["unique"] / max(prof["count"], 1), 3)})
        return base  # distributions of identifiers are meaningless and leak keys
    if pol == "GENERALIZE" and prof.get("kind") != "categorical":
        return base  # personal/sensitive numerics or dates: no value statistics
    if prof.get("kind") == "categorical":
        dist, suppressed = {}, 0
        for v, n in prof["distribution"].items():
            if n < K:
                suppressed += n
            else:
                dist[v] = n
        if suppressed:
            dist["__SUPPRESSED__"] = suppressed
        base.update({"unique": prof["unique"] if prof["unique"] >= K else f"<{K}", "distribution": dist})
    elif prof.get("kind") == "numeric":
        if cls == "CONFIDENTIAL":
            base["quartiles_rounded"] = {k: _round_sig(prof["quantiles"][k]) for k in ("0.25", "0.5", "0.75")}
        else:
            base.update({k: prof[k] for k in ("min", "max", "mean", "median")})
        base["unique"] = prof["unique"]
    elif prof.get("kind") == "temporal":
        base.update({"min": prof["min"], "max": prof["max"]})
    return base


def main() -> None:
    """Entry point CLI: profil tabel source lalu tulis versi internal dan versi AI-approved.

    Membaca dengan role msig_source_reader (READ ONLY). Output: data_profile_internal.json (internal),
    data_profile_ai_approved.json (ai_workspace) dan profile_summary.json di evidence 05_sql.
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("--tables", nargs="+", default=["customers", "policies", "claims", "premium_payments",
                                                    "claim_assessments", "claim_settlements"])
    a = ap.parse_args()
    internal, approved = {}, {"notice": "Aggregated, suppressed statistics of SYNTHETIC data. No records.",
                              "rare_value_suppression_k": K, "tables": {}}
    with get_engine().connect() as conn:
        with conn.begin():
            conn.execute(text("SET TRANSACTION READ ONLY"))
            conn.execute(text("SET LOCAL ROLE msig_source_reader"))
            for t in a.tables:
                df = pd.read_sql(text(f"SELECT {', '.join(column_names(t))} FROM source.{t}"), conn)
                internal[t] = {"row_count": len(df), "columns": {c: profile_column(df[c]) for c in df.columns}}
                cols = {}
                for c in df.columns:
                    ap_ = approve(t, c, internal[t]["columns"][c])
                    if ap_ is not None:
                        cols[c] = ap_
                approved["tables"][t] = {"row_count_rounded": int(_round_sig(len(df), 2)), "columns": cols}
    out_i = PATHS.sql / "outputs" / "internal"
    out_a = PATHS.sql / "ai_workspace" / "approved_metadata"
    out_i.mkdir(parents=True, exist_ok=True)
    (out_i / "data_profile_internal.json").write_text(json.dumps(internal, indent=2, default=str))
    (out_a / "data_profile_ai_approved.json").write_text(json.dumps(approved, indent=2, default=str))
    summary = {t: {"columns_internal": len(internal[t]["columns"]), "columns_ai_approved": len(approved["tables"][t]["columns"])}
               for t in internal}
    (PATHS.evidence / "05_sql" / "profile_summary.json").write_text(json.dumps(summary, indent=2))
    log_event(log, "Profiles written (internal + AI-approved)", stage="profile", status="SUCCESS", data=summary)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
