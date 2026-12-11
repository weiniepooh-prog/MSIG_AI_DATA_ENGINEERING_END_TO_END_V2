"""step02_create_database_schema.py — Create databases, schemas, tables, roles and grants.

Objective : Initialize the authorized database (local PostgreSQL fallback or dedicated Supabase project)
            with five logically separated schemas and least-privilege roles.
Context   : Module M1 (architecture) + M6 (security starts at setup, not at the end).
Input     : msig_de/contracts.py (source contract) + 03_Database_Setup/sql/*.sql
Config    : DB_TARGET in .env (LOCAL|SUPABASE); --reset drops the five project schemas first;
            --bench also creates the separate benchmark DB (msig_ai_de_bench).
Logic     : 1) create DB (LOCAL only)  2) render generated DDL (source + staging)  3) apply SQL files in
            order  4) apply roles & grants  5) verify object counts.
Output    : DB objects; rendered SQL files 02_source_tables.sql / 03_staging_tables.sql;
            15_Execution_Evidence/03_database/schema_setup_report.json
Errors    : missing credentials → RuntimeError with instructions; SQL errors abort (transactional).
Command   : python 03_Database_Setup/step02_create_database_schema.py [--reset] [--bench]
"""
from __future__ import annotations

import argparse
import json

from sqlalchemy import create_engine, text

from msig_de.config import CFG, PATHS, env
from msig_de.contracts import LOAD_ORDER, TABLES, generate_source_ddl
from msig_de.db import database_url, describe_target, get_engine, run_sql_file
from msig_de.logging_utils import get_logger, log_event

log = get_logger("step02")
SQL_DIR = PATHS.db_setup / "sql"
SCHEMAS = CFG["database"]["schemas"]


def create_database_if_missing(db_name: str) -> None:
    """LOCAL only: connect to the 'postgres' maintenance DB with autocommit and CREATE DATABASE."""
    if (env("DB_TARGET", "LOCAL") or "LOCAL").upper() != "LOCAL":
        return  # Supabase provides one database ('postgres'); schemas separate concerns there
    eng = create_engine(database_url("postgres"), isolation_level="AUTOCOMMIT")
    with eng.connect() as c:
        exists = c.execute(text("SELECT 1 FROM pg_database WHERE datname = :d"), {"d": db_name}).scalar()
        if not exists:
            c.execute(text(f'CREATE DATABASE "{db_name}"'))
            log_event(log, f"Created database {db_name}", stage="setup", status="CREATED")
    eng.dispose()


def render_staging_ddl() -> str:
    """Bangun teks DDL schema staging dari data contract (msig_de/contracts.py).

    Per tabel source dibuat staging.raw_<t> (semua kolom TEXT, schema-on-read) dan staging.stg_<t>
    (bertipe, PK = (_run_id, pk)), ditambah tabel quarantine, enriched_claims dan elt_claims_clean.
    Semua memakai CREATE ... IF NOT EXISTS sehingga aman dijalankan ulang. Hanya mengembalikan string.
    """
    out = ["-- GENERATED from msig_de/contracts.py. raw_* = text landing copy; stg_* = typed, cleansed, per run.", ""]
    for t in LOAD_ORDER:
        cols = TABLES[t]["columns"]
        raw_cols = ",\n".join(f"    {c[0]} TEXT" for c in cols)
        out.append(f"CREATE TABLE IF NOT EXISTS staging.raw_{t} (\n{raw_cols},\n"
                   "    _run_id VARCHAR(80) NOT NULL, _extracted_at TIMESTAMPTZ NOT NULL DEFAULT now(),\n"
                   "    _source_system VARCHAR(40) DEFAULT 'source_db');")
        out.append(f"CREATE INDEX IF NOT EXISTS ix_raw_{t}_run ON staging.raw_{t} (_run_id);")
        stg_cols = ",\n".join(f"    {c[0]} {c[1]}" for c in cols)
        pk = TABLES[t]["pk"][0]
        out.append(f"CREATE TABLE IF NOT EXISTS staging.stg_{t} (\n{stg_cols},\n"
                   "    _run_id VARCHAR(80) NOT NULL, _dq_status VARCHAR(12) DEFAULT 'VALID',\n"
                   "    _dq_issues TEXT, _is_duplicate BOOLEAN DEFAULT FALSE, _transformed_at TIMESTAMPTZ DEFAULT now(),\n"
                   f"    PRIMARY KEY (_run_id, {pk}));")
        out.append("")
    out.append("""CREATE TABLE IF NOT EXISTS staging.quarantine (
    quarantine_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, run_id VARCHAR(80) NOT NULL,
    table_name VARCHAR(60) NOT NULL, record_pk BIGINT, rule_id VARCHAR(80) NOT NULL, severity VARCHAR(10) NOT NULL,
    reason TEXT, record_payload JSONB, quarantined_at TIMESTAMPTZ DEFAULT now(),
    review_status VARCHAR(20) DEFAULT 'PENDING_REVIEW', resolved_at TIMESTAMPTZ,
    UNIQUE (run_id, table_name, record_pk, rule_id));
CREATE TABLE IF NOT EXISTS staging.enriched_claims (
    run_id VARCHAR(80) NOT NULL, claim_id INTEGER NOT NULL, claimed_amount NUMERIC(18,2), coverage_ratio DOUBLE PRECISION,
    policy_tenure_days INTEGER, prior_claim_count INTEGER, claims_last_365d INTEGER, late_payment_ratio DOUBLE PRECISION,
    missed_payment_count INTEGER, claim_risk_score NUMERIC(6,4), claim_risk_category VARCHAR(10),
    model_version VARCHAR(40), inference_timestamp TIMESTAMPTZ, PRIMARY KEY (run_id, claim_id));
CREATE TABLE IF NOT EXISTS staging.elt_claims_clean (
    claim_id INTEGER PRIMARY KEY, claim_number VARCHAR(30), policy_id INTEGER, claim_type VARCHAR(30),
    incident_date DATE, submission_date DATE, claimed_amount NUMERIC(18,2), claim_status VARCHAR(20),
    is_valid BOOLEAN, validation_note TEXT, _run_id VARCHAR(80));""")
    return "\n".join(out)


OUTBOX_DDL = """
-- Transactional outbox (M1 streaming concept): business row + event written in ONE transaction,
-- a relay publishes events to Kafka later => no dual-write inconsistency.
CREATE TABLE IF NOT EXISTS source.outbox_events (
    event_id UUID PRIMARY KEY, aggregate_type VARCHAR(40) NOT NULL, aggregate_id BIGINT NOT NULL,
    event_type VARCHAR(60) NOT NULL, schema_version SMALLINT NOT NULL DEFAULT 1, payload JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(), published_at TIMESTAMPTZ);
CREATE INDEX IF NOT EXISTS ix_outbox_unpublished ON source.outbox_events (created_at) WHERE published_at IS NULL;
-- Simulation clock: each simulated operational batch advances one business day (keeps arrivals continuous)
CREATE TABLE IF NOT EXISTS source.simulation_clock (
    clock_id SMALLINT PRIMARY KEY DEFAULT 1 CHECK (clock_id = 1), business_date DATE NOT NULL,
    updated_at TIMESTAMPTZ DEFAULT now());
"""


def apply_schema(reset: bool) -> dict:
    """Render file DDL hasil generate lalu jalankan semua file SQL setup secara berurutan dalam satu transaksi.

    Menulis 02_source_tables.sql dan 03_staging_tables.sql ke folder sql/. Bila `reset` True, kelima schema
    proyek di-DROP CASCADE dulu (semua data hilang). Error SQL membatalkan seluruh transaksi.
    Returns:
        dict ringkasan: target DB, jumlah tabel per schema, role msig_* yang ada, dan daftar file yang dijalankan.
    """
    (SQL_DIR / "02_source_tables.sql").write_text(generate_source_ddl() + OUTBOX_DDL, encoding="utf-8")
    (SQL_DIR / "03_staging_tables.sql").write_text(render_staging_ddl(), encoding="utf-8")
    files = ["01_create_schemas.sql", "02_source_tables.sql", "03_staging_tables.sql", "04_warehouse_tables.sql",
             "05_monitoring_tables.sql", "06_governance_tables.sql", "07_roles_and_grants.sql"]
    with get_engine().begin() as conn:
        if reset:
            for s in SCHEMAS:
                conn.exec_driver_sql(f"DROP SCHEMA IF EXISTS {s} CASCADE")
            log_event(log, "Dropped project schemas (--reset)", stage="setup", status="RESET", level="WARNING")
        for f in files:
            run_sql_file(SQL_DIR / f, conn)
            log_event(log, f"Applied {f}", stage="setup", status="OK")
        counts = conn.execute(text("""
            SELECT table_schema, count(*) FROM information_schema.tables
            WHERE table_schema = ANY(:s) GROUP BY 1 ORDER BY 1"""), {"s": SCHEMAS}).fetchall()
        roles = conn.execute(text("SELECT rolname FROM pg_roles WHERE rolname LIKE 'msig_%' ORDER BY 1")).scalars().all()
    return {"target": describe_target(), "objects_per_schema": {r[0]: r[1] for r in counts}, "roles": roles,
            "files_applied": files}


def main() -> None:
    """Entry point CLI: buat database (LOCAL), terapkan schema, opsional DB benchmark, lalu simpan report JSON.

    Dengan --bench, DB benchmark hanya diberi schema + tabel source (tanpa staging/warehouse).
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("--reset", action="store_true", help="DROP and recreate the five project schemas")
    ap.add_argument("--bench", action="store_true", help="also create benchmark database")
    args = ap.parse_args()
    create_database_if_missing(env("LOCAL_DB_NAME", "msig_ai_de"))
    report = apply_schema(args.reset)
    if args.bench:
        bench = CFG["database"]["benchmark_db_name"]
        create_database_if_missing(bench)
        with get_engine(bench).begin() as conn:
            for f in ["01_create_schemas.sql", "02_source_tables.sql"]:
                run_sql_file(SQL_DIR / f, conn)
        report["benchmark_db"] = bench
    out = PATHS.evidence / "03_database"
    out.mkdir(parents=True, exist_ok=True)
    (out / "schema_setup_report.json").write_text(json.dumps(report, indent=2, default=str))
    print(json.dumps(report, indent=2, default=str))


if __name__ == "__main__":
    main()
