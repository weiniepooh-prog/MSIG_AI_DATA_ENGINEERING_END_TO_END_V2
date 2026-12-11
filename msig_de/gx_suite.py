"""Great Expectations (GX Core 1.x) validation suites — batch-level / systemic checks.

Division of labour:
  * GX expectations (here): declarative, batch-level contract checks with `mostly` tolerances.
    A failing CRITICAL expectation means the batch as a whole is untrustworthy → gate FAIL.
  * Custom rules (quality.py): row-level checks that QUARANTINE individual records and need
    cross-table reference data (warehouse dims), which GX does not handle natively.
Severity is carried in each expectation's `meta.severity`.
"""
from __future__ import annotations

import json
import logging

import great_expectations as gx
import pandas as pd
from sqlalchemy import text

from .contracts import VALID_VALUES, column_names
from .db import role_session
from .etl import read_stg

logging.getLogger("great_expectations").setLevel(logging.ERROR)
E = gx.expectations


def _suites() -> dict[str, list]:
    """Definisi expectation GX per tabel staging: {nama tabel: [expectation, ...]}.

    Hanya tabel claims, policies, customers dan premium_payments yang punya suite; run_gx() memvalidasi
    tabel-tabel ini saja. Severity disimpan di `meta` (CRITICAL -> gate FAIL bila gagal; WARNING -> dicatat).
    `mostly` = proporsi minimal baris yang harus lolos (mis. 0.95 = toleransi 5% baris gagal).
    Dibuat sebagai fungsi agar setiap pemanggilan mendapat objek expectation baru.
    """
    crit, warn = {"severity": "CRITICAL"}, {"severity": "WARNING"}
    return {
        "claims": [
            E.ExpectTableColumnsToMatchSet(column_set=column_names("claims"), exact_match=False, meta=crit),
            E.ExpectColumnValuesToNotBeNull(column="claim_id", meta=crit),
            E.ExpectColumnValuesToBeUnique(column="claim_id", meta=crit),
            E.ExpectColumnValuesToNotBeNull(column="claim_number", meta=crit),
            E.ExpectColumnValuesToNotBeNull(column="submission_date", meta=crit),
            E.ExpectColumnValuesToBeBetween(column="claimed_amount", min_value=1, max_value=1e11, mostly=0.95, meta=crit),
            E.ExpectColumnValuesToBeInSet(column="claim_status", value_set=sorted(VALID_VALUES["claim_status"]),
                                          mostly=0.95, meta=crit),
            E.ExpectColumnValuesToBeInSet(column="claim_type", value_set=sorted(VALID_VALUES["claim_type"]),
                                          mostly=0.98, meta=warn),
            E.ExpectColumnValuesToMatchRegex(column="claim_number", regex=r"^CLM-\d{8}-\d{6}$", mostly=0.99, meta=warn),
        ],
        "policies": [
            E.ExpectColumnValuesToNotBeNull(column="policy_id", meta=crit),
            E.ExpectColumnValuesToBeUnique(column="policy_id", meta=crit),
            E.ExpectColumnValuesToBeInSet(column="policy_status", value_set=sorted(VALID_VALUES["policy_status"]),
                                          mostly=0.95, meta=crit),
            E.ExpectColumnValuesToNotBeNull(column="sum_assured", mostly=0.98, meta=warn),
            E.ExpectColumnValuesToBeInSet(column="payment_frequency", value_set=sorted(VALID_VALUES["payment_frequency"]),
                                          meta=warn),
        ],
        "customers": [
            E.ExpectColumnValuesToNotBeNull(column="customer_id", meta=crit),
            E.ExpectColumnValuesToBeUnique(column="customer_id", meta=crit),
            E.ExpectColumnValuesToMatchRegex(column="email", regex=r"^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$",
                                             mostly=0.95, meta=warn),
            E.ExpectColumnValuesToNotBeNull(column="email", mostly=0.95, meta=warn),
        ],
        "premium_payments": [
            E.ExpectColumnValuesToNotBeNull(column="payment_id", meta=crit),
            E.ExpectColumnValuesToBeUnique(column="payment_id", meta=crit),
            E.ExpectColumnValuesToNotBeNull(column="paid_amount", mostly=0.98, meta=warn),
            E.ExpectColumnValuesToBeInSet(column="payment_status", value_set=sorted(VALID_VALUES["payment_status"]),
                                          mostly=0.99, meta=crit),
        ],
    }


def validate_frame(table: str, df: pd.DataFrame, context=None) -> list[dict]:
    """Validasi satu DataFrame dengan suite GX milik `table` dan ubah hasilnya ke format monitoring.dq_results.

    Memakai context GX ephemeral (in-memory, tanpa file konfigurasi); boleh diberikan dari luar agar dipakai
    bersama untuk beberapa tabel. Fungsi ini tidak menulis ke database.

    Returns:
        list dict per expectation: table_name, rule_id ("<tipe expectation>:<kolom>", atau "<tipe expectation>:table"
        untuk expectation level tabel), severity, passed, evaluated_rows, failed_rows, failure_rate (0-1), details.
    """
    context = context or gx.get_context(mode="ephemeral")
    ds = context.data_sources.add_or_update_pandas(f"pandas_{table}")
    asset = ds.add_dataframe_asset(name=f"stg_{table}")
    batch = asset.add_batch_definition_whole_dataframe(f"batch_{table}").get_batch(batch_parameters={"dataframe": df})
    suite = context.suites.add(gx.ExpectationSuite(name=f"{table}_suite"))
    for exp in _suites()[table]:
        suite.add_expectation(exp)
    res = batch.validate(suite)
    rows = []
    for r in res.results:
        cfg = r.expectation_config
        kw = {k: v for k, v in cfg.kwargs.items() if k not in ("batch_id",)}
        rows.append({
            "table_name": table,
            "rule_id": f"{cfg.type}:{kw.get('column', 'table')}",
            "severity": (cfg.meta or {}).get("severity", "WARNING"),
            "passed": bool(r.success),
            "evaluated_rows": int(r.result.get("element_count", len(df)) or len(df)),
            "failed_rows": int(r.result.get("unexpected_count", 0) or 0),
            "failure_rate": round(float(r.result.get("unexpected_percent", 0) or 0) / 100, 5),
            "details": {"expectation": cfg.type, "kwargs": {k: (v if k != "value_set" else f"{len(v)} values")
                                                            for k, v in kw.items() if k != "column_set"},
                        "mostly": kw.get("mostly")},
        })
    return rows


def run_gx(run_id: str) -> dict:
    """Validate this run's staging tables with GX and persist results to monitoring.dq_results.

    Role msig_staging_processor. Kolom teknis berawalan "_" dibuang sebelum validasi; tabel tanpa baris untuk
    run ini dilewati. Hasil lama dengan rule_engine='GX' untuk run_id ini dihapus dulu (idempotent).
    Keputusan gate tidak dibuat di sini, melainkan di quality.decide_gate() yang membaca hasil GX ini.

    Returns:
        ringkasan: jumlah expectation, jumlah gagal, daftar rule_id CRITICAL/WARNING yang gagal, dan `results`.
    """
    context = gx.get_context(mode="ephemeral")
    all_rows = []
    with role_session("msig_staging_processor") as conn:
        for table in _suites():
            df = read_stg(conn, table, run_id)
            if df.empty:
                continue
            df = df[[c for c in df.columns if not c.startswith("_")]]
            all_rows += validate_frame(table, df, context)
        conn.execute(text("DELETE FROM monitoring.dq_results WHERE run_id = :r AND rule_engine = 'GX'"), {"r": run_id})
        if all_rows:
            conn.execute(text("""INSERT INTO monitoring.dq_results (run_id, table_name, rule_id, rule_engine, severity,
                evaluated_rows, failed_rows, failure_rate, passed, details)
                VALUES (:run_id, :table_name, :rule_id, 'GX', :severity, :evaluated_rows, :failed_rows, :failure_rate,
                        :passed, CAST(:details AS JSONB))"""),
                [{**r, "run_id": run_id, "details": json.dumps(r["details"], default=str)} for r in all_rows])
    failed = [r for r in all_rows if not r["passed"]]
    return {"expectations": len(all_rows), "failed": len(failed),
            "critical_failed": [r["rule_id"] for r in failed if r["severity"] == "CRITICAL"],
            "warning_failed": [r["rule_id"] for r in failed if r["severity"] == "WARNING"], "results": all_rows}
