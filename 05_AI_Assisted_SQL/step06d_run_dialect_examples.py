"""step06d_run_dialect_examples.py — Execute the PostgreSQL dialect examples (Oracle/BigQuery are reference only).

Objective : Prove every PostgreSQL example in dialects/postgresql_examples.sql runs on the warehouse.
Context   : Module M2 — dialect differences (dates, NULL, pagination, naming, casting, aggregation, windows).
Input     : 05_AI_Assisted_SQL/dialects/postgresql_examples.sql (blocks separated by "-- name: <id>")
Config    : none; role msig_analyst, READ ONLY transaction.
Logic     : split blocks → execute each in a savepoint → record row count, columns, status.
Output    : 15_Execution_Evidence/05_sql/dialect_examples_postgresql.json
Logging   : structured JSON log → runtime/logs/step06d.jsonl
Errors    : any failing example → status FAIL and exit code 1.
Command   : .venv/bin/python 05_AI_Assisted_SQL/step06d_run_dialect_examples.py
"""
from __future__ import annotations

import json
import re
import sys

from msig_de.config import PATHS
from msig_de.db import get_engine
from msig_de.logging_utils import get_logger, log_event

log = get_logger("step06d")
SQL_FILE = PATHS.sql / "dialects" / "postgresql_examples.sql"


def blocks() -> list[tuple[str, str]]:
    """Pecah file postgresql_examples.sql menjadi daftar (nama, sql) berdasarkan penanda `-- name: <nama>`."""
    parts = re.split(r"^-- name: (\S+)\s*$", SQL_FILE.read_text(), flags=re.M)
    return [(parts[i], parts[i + 1].strip()) for i in range(1, len(parts), 2)]


def run_all() -> list[dict]:
    """Eksekusi setiap blok SQL contoh dalam transaksi READ ONLY dengan role msig_analyst.

    Tiap blok diisolasi SAVEPOINT sehingga satu kegagalan tidak menghentikan blok lain; semuanya di-rollback.
    Mengembalikan status PASS/FAIL, jumlah baris, dan nama kolom per blok.
    """
    out = []
    raw = get_engine().raw_connection()
    try:
        cur = raw.cursor()
        cur.execute("BEGIN READ ONLY")
        cur.execute("SET LOCAL ROLE msig_analyst")
        for name, sql in blocks():
            cur.execute("SAVEPOINT s")
            try:
                cur.execute(sql)
                rows = cur.fetchall()
                out.append({"name": name, "status": "PASS", "rows": len(rows), "columns": [d[0] for d in cur.description]})
            except Exception as exc:  # noqa: BLE001
                out.append({"name": name, "status": "FAIL", "error": str(exc).splitlines()[0]})
            cur.execute("ROLLBACK TO SAVEPOINT s")
        cur.execute("ROLLBACK")
    finally:
        raw.close()
    return out


def main() -> None:
    """Jalankan contoh dialek PostgreSQL dan tulis hasilnya ke evidence dialect_examples_postgresql.json.

    Contoh Oracle/BigQuery hanya referensi (tidak dieksekusi). Exit code 1 bila ada blok yang FAIL.
    """
    res = run_all()
    doc = {"dialect": "PostgreSQL", "executed": True, "results": res,
           "oracle": "REFERENCE ONLY - NOT EXECUTED", "bigquery": "REFERENCE ONLY - NOT EXECUTED"}
    (PATHS.evidence / "05_sql" / "dialect_examples_postgresql.json").write_text(json.dumps(doc, indent=2))
    fails = [r for r in res if r["status"] != "PASS"]
    log_event(log, f"Dialect examples: {len(res) - len(fails)}/{len(res)} PASS", stage="dialects",
              status="SUCCESS" if not fails else "FAILED")
    print(json.dumps(doc, indent=2))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
