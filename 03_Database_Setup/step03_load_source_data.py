"""step03_load_source_data.py — Load a synthetic dataset into the `source` schema (operational simulation).

Objective : Populate the simulated operational system from generated CSVs, and register the
            column classification (governance) for every source column.
Context   : M1 (sources), M6 (classification registry exists from day one).
Input     : 02_Synthetic_Data/output/<version>/<size>/source/*.csv
Config    : --version / --size ; --db bench loads into the benchmark DB instead (SQL benchmarking).
Logic     : 1) schema-contract check of every CSV (V3 drift is detected and refused)
            2) TRUNCATE source tables (synthetic only!)  3) COPY in FK-safe order  4) classification.
Output    : source.* rows; governance.column_classification; evidence JSON.
Errors    : schema drift → exit code 2 with drift report; missing files → FileNotFoundError.
Command   : python 03_Database_Setup/step03_load_source_data.py --version v1 --size medium
"""
from __future__ import annotations

import argparse
import json
import sys
import time

import pandas as pd
from sqlalchemy import text

from msig_de.config import CFG, PATHS, dataset_selection
from msig_de.contracts import LOAD_ORDER, TABLES, column_names
from msig_de.db import copy_dataframe, get_engine
from msig_de.logging_utils import get_logger, log_event
from msig_de.schema_validation import validate_columns

log = get_logger("step03")


def register_classification(conn) -> int:
    """Write the column classification registry (governance) from the data contract."""
    conn.execute(text("DELETE FROM governance.column_classification WHERE schema_name = 'source'"))
    rows = []
    for t, spec in TABLES.items():
        for name, _typ, _null, cls, desc in spec["columns"]:
            tags = cls.split("|")
            personal, sensitive = "PERSONAL" in tags, "SENSITIVE" in tags
            restricted = tags[0] == "RESTRICTED"
            rule = ("EXCLUDE" if restricted and sensitive else "PSEUDONYMIZE" if name in ("national_id",) else
                    "MASK" if restricted else "GENERALIZE" if personal else "NONE")
            rows.append({"schema_name": "source", "table_name": t, "column_name": name, "classification": tags[0],
                         "is_personal": personal, "is_sensitive": sensitive,
                         "ai_metadata_allowed": True,                 # names/types are approved metadata
                         "ai_values_allowed": not (personal or sensitive or restricted),
                         "protection_rule": rule, "description": desc})
    conn.execute(text("""INSERT INTO governance.column_classification
        (schema_name, table_name, column_name, classification, is_personal, is_sensitive, ai_metadata_allowed,
         ai_values_allowed, protection_rule, description)
        VALUES (:schema_name, :table_name, :column_name, :classification, :is_personal, :is_sensitive,
                :ai_metadata_allowed, :ai_values_allowed, :protection_rule, :description)"""), rows)
    return len(rows)


def load(version: str, size: str, db_name: str | None = None) -> dict:
    """Validasi CSV satu dataset terhadap data contract lalu muat ke schema `source` (TRUNCATE + COPY).

    Bila ada schema drift (mis. dataset V3), tidak ada yang ditulis dan status "SCHEMA_DRIFT" dikembalikan.
    Bila lolos: semua tabel source (termasuk outbox_events & simulation_clock) di-TRUNCATE, di-COPY dalam urutan
    aman-FK, lalu classification didaftarkan (hanya DB utama, `db_name` None) dan ANALYZE dijalankan.
    Returns:
        dict report: status, jumlah baris per tabel, total_rows, classified_columns, durasi.
    """
    src = PATHS.dataset_dir(version, size) / "source"
    frames, drift = {}, {}
    for t in LOAD_ORDER:
        df = pd.read_csv(src / f"{t}.csv", dtype=str, keep_default_na=False, na_values=[""])
        result = validate_columns(t, list(df.columns))
        if not result["compatible"]:
            drift[t] = result
        frames[t] = df
    if drift:
        log_event(log, "Schema drift detected; refusing to load into source", level="ERROR", stage="load",
                  status="DRIFT", data=drift)
        return {"status": "SCHEMA_DRIFT", "drift": drift}
    t0 = time.time()
    counts = {}
    with get_engine(db_name).begin() as conn:
        conn.execute(text("TRUNCATE " + ", ".join(f"source.{t}" for t in reversed(LOAD_ORDER)) +
                          ", source.outbox_events, source.simulation_clock CASCADE"))
        for t in LOAD_ORDER:
            counts[t] = copy_dataframe(frames[t], f"source.{t}", conn, column_names(t))
        n_cls = register_classification(conn) if db_name is None else 0
        conn.execute(text("ANALYZE"))
    report = {"status": "LOADED", "version": version, "size": size, "database": db_name or "primary",
              "rows": counts, "total_rows": sum(counts.values()), "classified_columns": n_cls,
              "seconds": round(time.time() - t0, 1)}
    log_event(log, f"Loaded {version}/{size} into source ({report['total_rows']} rows)", stage="load",
              status="SUCCESS", data=counts)
    return report


def main() -> None:
    """Entry point CLI: muat dataset ke DB utama atau benchmark, simpan report JSON sebagai evidence.

    Exit code 2 bila schema drift terdeteksi (berguna agar orchestrator/CI tahu load ditolak), 0 bila sukses.
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", choices=list(CFG["dataset"]["versions"]))
    ap.add_argument("--size", choices=list(CFG["dataset"]["sizes"]))
    ap.add_argument("--db", choices=["primary", "bench"], default="primary")
    args = ap.parse_args()
    v, s = dataset_selection(args.version, args.size)
    db = CFG["database"]["benchmark_db_name"] if args.db == "bench" else None
    report = load(v, s, db)
    out = PATHS.evidence / "03_database"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"load_report_{v}_{s}_{args.db}.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
    sys.exit(2 if report["status"] == "SCHEMA_DRIFT" else 0)


if __name__ == "__main__":
    main()
