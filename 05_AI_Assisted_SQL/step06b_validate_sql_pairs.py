"""step06b_validate_sql_pairs.py — Execute intentionally WRONG vs CORRECTED SQL and prove the difference.

Objective : Show common SQL mistakes (incorrect JOIN, fan-out, NULL handling, aggregation, date filters,
            DISTINCT misuse, sensitive column exposure) with measured, reproducible evidence.
Context   : Module M2 — reviewing AI-generated (or human) SQL before it is trusted.
Input     : 05_AI_Assisted_SQL/sql/wrong_vs_correct/*.sql + pairs.yaml (manifest with reference queries)
Config    : none (role msig_analyst, primary DB, read-only)
Logic     : ONE transaction, REPEATABLE READ + READ ONLY (consistent snapshot even if a pipeline runs),
            SET LOCAL ROLE msig_analyst; each query inside a SAVEPOINT (errors/SET LOCAL do not leak);
            compare correct result with an INDEPENDENT reference computation; record wrong-vs-correct delta.
Output    : 15_Execution_Evidence/05_sql/sql_pairs_validation.json + .md
Logging   : structured JSON log → runtime/logs/step06b.jsonl
Errors    : a corrected query that disagrees with its reference marks the pair FAIL (exit code 1).
Command   : .venv/bin/python 05_AI_Assisted_SQL/step06b_validate_sql_pairs.py
"""
from __future__ import annotations

import json
import sys
from decimal import Decimal
from pathlib import Path

import yaml

from msig_de.config import PATHS
from msig_de.db import get_engine
from msig_de.logging_utils import get_logger, log_event

log = get_logger("step06b")
PAIR_DIR = PATHS.sql / "sql" / "wrong_vs_correct"
EVID = PATHS.evidence / "05_sql"


def _num(v):
    """Konversi Decimal/int/float ke float agar hasil query bisa diserialisasi JSON dan dibandingkan."""
    return float(v) if isinstance(v, (Decimal, int, float)) else v


def run_query(cur, sql: str) -> dict:
    """Run inside a savepoint; return columns+rows or the (sanitized) error class/message."""
    cur.execute("SAVEPOINT q")
    try:
        cur.execute(sql)
        cols = [d[0] for d in cur.description]
        rows = [[_num(v) if not isinstance(v, str) else v for v in r] for r in cur.fetchall()]
        return {"ok": True, "columns": cols, "rows": rows}
    except Exception as exc:  # noqa: BLE001 — record denial/errors as evidence
        msg = str(exc).splitlines()[0]
        return {"ok": False, "error": f"{type(exc).__name__}: {msg}"}
    finally:
        cur.execute("ROLLBACK TO SAVEPOINT q")


def check_value(res: dict, column: str, agg: str | None):
    """Ambil nilai pembanding dari hasil query: jumlah kolom bila agg == "sum", selain itu nilai baris pertama."""
    i = res["columns"].index(column)
    vals = [r[i] for r in res["rows"]]
    return sum(v or 0 for v in vals) if agg == "sum" else vals[0]


def validate_all() -> list[dict]:
    """Eksekusi semua pasangan SQL salah vs benar dari pairs.yaml dan nilai hasilnya.

    Berjalan dalam satu snapshot REPEATABLE READ READ ONLY dengan role msig_analyst, lalu di-rollback.
    Pasangan "privilege" PASS bila query salah ditolak (permission denied) dan query benar tidak mengeluarkan
    kolom terlarang; pasangan lain PASS bila query benar = reference_sql dan query salah berbeda.
    """
    pairs = yaml.safe_load((PAIR_DIR / "pairs.yaml").read_text())
    out = []
    raw = get_engine().raw_connection()
    try:
        cur = raw.cursor()
        cur.execute("BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY")
        cur.execute("SET LOCAL ROLE msig_analyst")
        for p in pairs:
            wrong = run_query(cur, (PAIR_DIR / p["wrong"]).read_text())
            correct = run_query(cur, (PAIR_DIR / p["correct"]).read_text())
            rec = {"id": p["id"], "title": p["title"], "explanation": p["explanation"],
                   "wrong": wrong, "correct": correct}
            if p.get("expect_wrong_denied"):
                denied = (not wrong["ok"]) and "permission denied" in wrong["error"]
                leaked = [c for c in (correct.get("columns") or []) if c in p["forbidden_output_columns"]]
                rec.update({"wrong_denied_by_privileges": denied, "correct_forbidden_columns": leaked,
                            "status": "PASS" if denied and correct["ok"] and not leaked else "FAIL"})
            else:
                ref = run_query(cur, p["reference_sql"])
                ref_v = ref["rows"][0][0] if ref["ok"] else None
                c_v = check_value(correct, p["check_column"], p.get("check_aggregate")) if correct["ok"] else None
                w_v = check_value(wrong, p["check_column"], p.get("check_aggregate")) if wrong["ok"] else None
                tol = 1e-6 * max(1.0, abs(ref_v or 0))
                rec.update({"check_column": p["check_column"], "reference_value": ref_v, "correct_value": c_v,
                            "wrong_value": w_v,
                            "correct_matches_reference": c_v is not None and ref_v is not None and abs(c_v - ref_v) <= tol,
                            "wrong_differs_from_reference": w_v is None or ref_v is None or abs(w_v - ref_v) > tol})
                if ref_v and w_v is not None:
                    rec["wrong_error_pct"] = round(100 * (w_v - ref_v) / ref_v, 2)
                rec["status"] = "PASS" if rec["correct_matches_reference"] and rec["wrong_differs_from_reference"] else "FAIL"
            out.append(rec)
        cur.execute("ROLLBACK")
    finally:
        raw.close()
    return out


def to_markdown(results: list[dict]) -> str:
    """Render hasil validasi pasangan SQL menjadi tabel Markdown beserta penjelasan tiap kesalahan."""
    lines = ["# Wrong vs correct SQL — execution evidence", "",
             "Executed as `msig_analyst`, single REPEATABLE READ READ ONLY snapshot.", "",
             "| # | Mistake | Reference | Correct | Wrong | Wrong error | Status |", "|---|---|---|---|---|---|---|"]
    for r in results:
        if "reference_value" in r:
            lines.append(f"| {r['id']} | {r['title']} | {r['reference_value']:,.2f} | {r['correct_value']:,.2f} | "
                         f"{r['wrong_value']:,.2f} | {r.get('wrong_error_pct', '-')}% | {r['status']} |")
        else:
            lines.append(f"| {r['id']} | {r['title']} | — | approved view OK | "
                         f"{'DENIED (column privileges)' if r['wrong_denied_by_privileges'] else 'NOT DENIED'} | — | {r['status']} |")
    lines += ["", "Explanations:"] + [f"- **{r['id']}** {r['explanation']}" for r in results]
    return "\n".join(lines) + "\n"


def main() -> None:
    """Jalankan validasi pasangan SQL, tulis sql_pairs_validation.json/.md ke evidence 05_sql.

    Exit code 1 bila ada pasangan yang FAIL.
    """
    results = validate_all()
    EVID.mkdir(parents=True, exist_ok=True)
    (EVID / "sql_pairs_validation.json").write_text(json.dumps(results, indent=2, default=str))
    (EVID / "sql_pairs_validation.md").write_text(to_markdown(results))
    fails = [r["id"] for r in results if r["status"] != "PASS"]
    log_event(log, f"SQL pairs validated: {len(results) - len(fails)}/{len(results)} PASS", stage="sql_pairs",
              status="SUCCESS" if not fails else "FAILED")
    print(to_markdown(results))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
