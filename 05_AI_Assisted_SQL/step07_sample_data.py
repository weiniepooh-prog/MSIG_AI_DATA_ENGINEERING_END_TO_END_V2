"""step07_sample_data.py — Internal, read-only, privacy-protected data sampling (M2/M6).

Objective : Give engineers a small, protected sample to sanity-check AI-generated SQL INTERNALLY.
            Samples are NEVER placed in the AI workspace and never uploaded anywhere.
Context   : M2 secure AI-assisted SQL; M6 minimization/masking.
Input     : source.<table> on the primary DB, read via role msig_source_reader (SELECT-only).
Config    : --tables (default customers policies claims premium_payments), --rows (default from
            config governance.sample_default_rows), --seed, --synthetic (replace restricted values with
            synthetic substitutes instead of masking).
Logic     : per column policy (sql_safety.column_policy): KEEP / MASK / GENERALIZE / EXCLUDE;
            reproducible sample (setseed + ORDER BY random()), read-only transaction.
Output    : 05_AI_Assisted_SQL/outputs/internal/samples/<table>_sample.csv + sampling_report.json
Logging   : structured JSON log → runtime/logs/step07.jsonl (no values logged)
Errors    : write attempts are impossible (READ ONLY transaction + SELECT-only role).
Command   : .venv/bin/python 05_AI_Assisted_SQL/step07_sample_data.py --rows 200 [--synthetic]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import text

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sql_safety import MASKERS, column_policy, synthetic_value  # noqa: E402

from msig_de.config import CFG, PATHS  # noqa: E402
from msig_de.contracts import column_names  # noqa: E402
from msig_de.db import get_engine  # noqa: E402
from msig_de.logging_utils import get_logger, log_event  # noqa: E402

log = get_logger("step07")
OUT = PATHS.sql / "outputs" / "internal" / "samples"


def sample_table(conn, table: str, rows: int, synthetic: bool) -> tuple[pd.DataFrame, dict]:
    """Ambil sampel acak `rows` baris dari source.<table> dan terapkan kebijakan kolom.

    Kolom EXCLUDE tidak pernah di-SELECT; kolom MASK di-mask atau diganti nilai sintetis (bila `synthetic`).
    Mengembalikan (DataFrame sampel, info berisi jumlah baris dan kebijakan per kolom).
    """
    policies = {c: column_policy(table, c) for c in column_names(table)}
    selected = [c for c, p in policies.items() if p != "EXCLUDE"]  # excluded columns are never even read
    df = pd.read_sql(text(f"SELECT {', '.join(selected)} FROM source.{table} ORDER BY random() LIMIT :n"),
                     conn, params={"n": rows})
    for c in selected:
        if policies[c] == "MASK":
            if synthetic:
                df[c] = [synthetic_value(c, i) for i in range(1, len(df) + 1)]
            else:
                df[c] = df[c].map(MASKERS.get(c, lambda v: None if v is None else "***"))
    return df, {"rows": len(df), "policy": policies}


def main() -> None:
    """Entry point CLI: buat sampel ter-mask/sintetis per tabel ke outputs/internal/samples (INTERNAL saja).

    Membaca dengan role msig_source_reader dalam transaksi READ ONLY; setseed membuat sampel reprodusibel.
    Menulis CSV per tabel dan sampling_report.json (juga disalin ke evidence 05_sql).
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("--tables", nargs="+", default=["customers", "policies", "claims", "premium_payments"])
    ap.add_argument("--rows", type=int, default=CFG["governance"]["sample_default_rows"])
    ap.add_argument("--seed", type=float, default=0.42)
    ap.add_argument("--synthetic", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    report = {"mode": "SYNTHETIC_SUBSTITUTION" if a.synthetic else "MASKING", "rows_requested": a.rows,
              "destination": "INTERNAL ONLY (outputs/internal/samples) - never AI workspace", "tables": {}}
    with get_engine().connect() as conn:
        with conn.begin():
            conn.execute(text("SET TRANSACTION READ ONLY"))
            conn.execute(text("SET LOCAL ROLE msig_source_reader"))
            conn.execute(text("SELECT setseed(:s)"), {"s": a.seed})
            for t in a.tables:
                df, info = sample_table(conn, t, a.rows, a.synthetic)
                df.to_csv(OUT / f"{t}_sample.csv", index=False)
                report["tables"][t] = info
    (OUT / "sampling_report.json").write_text(json.dumps(report, indent=2))
    ev = PATHS.evidence / "05_sql"
    ev.mkdir(parents=True, exist_ok=True)
    (ev / "sampling_report.json").write_text(json.dumps(report, indent=2))
    log_event(log, f"Sampled {len(a.tables)} tables ({report['mode']})", stage="sampling", status="SUCCESS",
              data={t: v["rows"] for t, v in report["tables"].items()})
    print(json.dumps({t: {"rows": v["rows"], "excluded": [c for c, p in v["policy"].items() if p == "EXCLUDE"],
                          "masked": [c for c, p in v["policy"].items() if p == "MASK"]}
                      for t, v in report["tables"].items()}, indent=2))


if __name__ == "__main__":
    main()
