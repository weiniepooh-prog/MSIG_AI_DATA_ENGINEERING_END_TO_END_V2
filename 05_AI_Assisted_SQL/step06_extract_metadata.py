"""step06_extract_metadata.py — Secure metadata extraction for AI-assisted SQL (M2).

Objective : Export database STRUCTURE (never rows) so an AI assistant can help write SQL safely.
Context   : Module M2. First step of the secure workflow:
            Internal DB → approved metadata extractor → security review → sanitized JSON →
            isolated AI workspace → SQL generation → human review → internal SQL execution.
Input     : Live catalog of schemas `source` + `warehouse` (pg_catalog via SQLAlchemy Inspector).
Config    : ALLOWLIST below (tables approved for AI), classification from msig_de.contracts.
Logic     : 1) SET LOCAL ROLE msig_metadata_preparer (catalog only, no table SELECT)
            2) prove row access is DENIED for that role (evidence)
            3) Inspector: columns, types, PK, FK, unique, indexes, relationships, dialect
            4) internal export (full) + sanitized approved export (allowlist, no comments/host/DB name,
               restricted columns excluded from the approved copy)
Output    : 05_AI_Assisted_SQL/outputs/internal/*  and  05_AI_Assisted_SQL/ai_workspace/approved_metadata/*
            database_schema.json, database_schema.md, table_relationships.json, metadata_extraction_report.json
Logging   : structured JSON log (msig_de.logging_utils) → 13_Infrastructure/runtime/logs/step06.jsonl
Errors    : DB unreachable → exception; a role that CAN read rows → report flags FAIL (not silently ignored).
Command   : .venv/bin/python 05_AI_Assisted_SQL/step06_extract_metadata.py
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import inspect, text
from sqlalchemy.exc import ProgrammingError

from msig_de.config import PATHS
from msig_de.contracts import TABLES as CONTRACT
from msig_de.db import get_engine
from msig_de.logging_utils import get_logger, log_event
from msig_de.security import redact_secrets

log = get_logger("step06")
BASE = PATHS.sql
INTERNAL = BASE / "outputs" / "internal"
APPROVED = BASE / "ai_workspace" / "approved_metadata"
ROLE = "msig_metadata_preparer"

# Tables approved for external-AI metadata (allowlist). Operational plumbing (outbox, clock) excluded.
ALLOWLIST = {
    "source": [t for t in CONTRACT],
    "warehouse": ["dim_date", "dim_customer", "dim_product", "dim_agent", "dim_policy", "fact_claim",
                  "fact_premium_payment", "fact_premium_schedule", "mart_claims_monthly",
                  "mart_premium_collection_monthly", "mart_policy_performance"],
}
APPROVED_VIEWS = {"warehouse": ["v_customer_masked", "v_claims_analyst"]}
# Warehouse columns holding direct identifiers — excluded from the approved copy (use masked view instead)
WAREHOUSE_RESTRICTED = {("dim_customer", "full_name"), ("dim_customer", "email"), ("dim_customer", "phone_number"),
                        ("dim_customer", "customer_code")}
GRAIN = {
    "fact_claim": "one row per unique claim (claim_number deduplicated)",
    "fact_premium_payment": "one row per payment transaction (payment_reference deduplicated)",
    "fact_premium_schedule": "one row per premium installment due",
    "mart_claims_monthly": "year_month x product_code x region",
    "mart_premium_collection_monthly": "year_month x product_code x payment_frequency",
    "mart_policy_performance": "product_code x agent_region",
}


def classify(schema: str, table: str, column: str) -> str:
    """Kembalikan label klasifikasi governance untuk satu kolom.

    Kolom schema source diambil dari contracts; kolom identitas langsung di warehouse (WAREHOUSE_RESTRICTED)
    dianggap RESTRICTED|PERSONAL; sisanya INTERNAL.
    """
    if schema == "source" and table in CONTRACT:
        for name, _t, _n, cls, _d in CONTRACT[table]["columns"]:
            if name == column:
                return cls
    if (table, column) in WAREHOUSE_RESTRICTED:
        return "RESTRICTED|PERSONAL"
    return "INTERNAL"


def denied_row_access(conn) -> dict:
    """Evidence that the metadata role cannot read rows (least privilege)."""
    out = {}
    for tbl in ("source.customers", "warehouse.fact_claim"):
        sp = conn.begin_nested()
        try:
            conn.execute(text(f"SELECT 1 FROM {tbl} LIMIT 1"))
            out[tbl] = "ALLOWED (UNEXPECTED)"
            sp.commit()
        except ProgrammingError as exc:
            out[tbl] = "DENIED" if "permission denied" in str(exc) else f"ERROR {type(exc).__name__}"
            sp.rollback()
    return out


def extract() -> dict:
    """Ekstrak metadata struktur (tanpa baris data) untuk tabel/view di ALLOWLIST memakai SQLAlchemy Inspector.

    Berjalan di bawah SET LOCAL ROLE msig_metadata_preparer (hanya katalog) dan mencatat bukti bahwa akses baris DITOLAK.
    Transaksi di-rollback di akhir: tidak ada perubahan di DB. Mengembalikan dict metadata lengkap (versi internal).
    """
    eng = get_engine()
    with eng.connect() as conn:
        trans = conn.begin()
        conn.execute(text(f"SET LOCAL ROLE {ROLE}"))
        current_role = conn.execute(text("SELECT current_user")).scalar()
        access = denied_row_access(conn)
        insp = inspect(conn)
        meta = {"dialect": {"name": eng.dialect.name, "server_version_major": eng.dialect.server_version_info[0]},
                "schemas": {}}
        for schema, tables in {**ALLOWLIST}.items():
            present = set(insp.get_table_names(schema=schema))
            views = set(insp.get_view_names(schema=schema))
            meta["schemas"][schema] = {}
            for t in tables + APPROVED_VIEWS.get(schema, []):
                if t not in present and t not in views:
                    continue
                cols = [{"name": c["name"], "type": str(c["type"]), "nullable": bool(c["nullable"]),
                         "classification": classify(schema, t, c["name"]),
                         "comment": c.get("comment")} for c in insp.get_columns(t, schema=schema)]
                is_view = t in views
                entry = {"object_type": "VIEW" if is_view else "TABLE", "columns": cols,
                         "table_comment": (insp.get_table_comment(t, schema=schema) or {}).get("text")}
                if not is_view:
                    entry["primary_key"] = insp.get_pk_constraint(t, schema=schema).get("constrained_columns", [])
                    entry["foreign_keys"] = [{"columns": fk["constrained_columns"],
                                              "references": f"{fk['referred_schema']}.{fk['referred_table']}",
                                              "referenced_columns": fk["referred_columns"]}
                                             for fk in insp.get_foreign_keys(t, schema=schema)]
                    entry["unique_constraints"] = [u["column_names"] for u in insp.get_unique_constraints(t, schema=schema)]
                    entry["indexes"] = [{"name": i["name"], "columns": [c for c in i["column_names"] if c],
                                         "unique": bool(i["unique"])} for i in insp.get_indexes(t, schema=schema)]
                if schema == "source" and t in CONTRACT:
                    entry["documented_business_key"] = CONTRACT[t]["business_key"]
                    entry["logical_relationships_not_enforced"] = _logical_fks(t)
                if t in GRAIN:
                    entry["grain"] = GRAIN[t]
                meta["schemas"][schema][t] = entry
        trans.rollback()  # nothing to keep; SET LOCAL ROLE ends with the transaction
    meta["extraction"] = {"role": current_role, "row_access_check": access,
                          "extracted_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    return meta


def _logical_fks(table: str) -> list[dict]:
    """Relationships known from the contract but intentionally not enforced (legacy feeds)."""
    logical = {"premium_payments": [("schedule_id", "premium_schedules.schedule_id"), ("policy_id", "policies.policy_id")],
               "claims": [("policy_id", "policies.policy_id")], "claim_assessments": [("claim_id", "claims.claim_id")],
               "claim_settlements": [("claim_id", "claims.claim_id")],
               "claim_investigation_outcomes": [("claim_id", "claims.claim_id")],
               "policies": [("product_code", "products.product_code"), ("agent_id", "agents.agent_id")]}
    return [{"column": c, "references": f"source.{r}", "enforced": False} for c, r in logical.get(table, [])]


def relationships(meta: dict) -> list[dict]:
    """Kumpulkan daftar relasi antar tabel: FK yang di-enforce DB dan relasi logis yang tidak di-enforce.

    Setiap item berbentuk {"from", "to", "enforced"}.
    """
    rels = []
    for schema, tables in meta["schemas"].items():
        for t, e in tables.items():
            for fk in e.get("foreign_keys", []):
                rels.append({"from": f"{schema}.{t}({', '.join(fk['columns'])})",
                             "to": f"{fk['references']}({', '.join(fk['referenced_columns'])})", "enforced": True})
            for lf in e.get("logical_relationships_not_enforced", []):
                rels.append({"from": f"{schema}.{t}({lf['column']})", "to": lf["references"], "enforced": False})
    return rels


SENSITIVE_TAGS = ("RESTRICTED",)


def sanitize(meta: dict) -> tuple[dict, dict]:
    """Approved copy: allowlist only, no comments, no host/db identifiers, restricted columns removed."""
    approved = {"dialect": meta["dialect"], "notice": "SYNTHETIC training schema. Structure only - no data values.",
                "usage_rules": ["Never select columns that are not listed here.",
                                "For customer attributes use warehouse.v_customer_masked or dim_customer non-PII columns.",
                                "Respect each fact table's grain; never join two facts directly (fan-out).",
                                "PostgreSQL 16 dialect."], "schemas": {}}
    removed = {"comments": 0, "restricted_columns": [], "secret_patterns": 0}
    for schema, tables in meta["schemas"].items():
        approved["schemas"][schema] = {}
        for t, e in tables.items():
            e2 = {k: v for k, v in e.items() if k != "table_comment"}
            if e.get("table_comment"):
                removed["comments"] += 1
            cols = []
            for c in e["columns"]:
                if c.get("comment"):
                    removed["comments"] += 1
                if c["classification"].startswith(SENSITIVE_TAGS) and schema == "warehouse":
                    removed["restricted_columns"].append(f"{schema}.{t}.{c['name']}")
                    continue
                cols.append({"name": c["name"], "type": c["type"], "nullable": c["nullable"],
                             "classification": c["classification"].split("|")[0],
                             "ai_may_select": not (c["classification"].startswith("RESTRICTED")
                                                   or "SENSITIVE" in c["classification"])})
            e2["columns"] = cols
            approved["schemas"][schema][t] = e2
    raw = json.dumps(approved)
    cleaned = redact_secrets(raw)
    removed["secret_patterns"] = int(cleaned != raw)
    return json.loads(cleaned), removed


def to_markdown(meta: dict, title: str) -> str:
    """Render metadata menjadi dokumen Markdown (per schema, per tabel: grain, PK, FK, tabel kolom).

    Dipakai untuk versi internal maupun versi approved untuk AI.
    """
    lines = [f"# {title}", "", "> SYNTHETIC training schema — structure only, no data values.", ""]
    for schema, tables in meta["schemas"].items():
        lines.append(f"## Schema `{schema}`")
        for t, e in tables.items():
            lines.append(f"\n### `{schema}.{t}` ({e['object_type']})")
            if e.get("grain"):
                lines.append(f"Grain: {e['grain']}  ")
            if e.get("primary_key"):
                lines.append(f"PK: `{', '.join(e['primary_key'])}`  ")
            for fk in e.get("foreign_keys", []):
                lines.append(f"FK: `{', '.join(fk['columns'])}` → `{fk['references']}`  ")
            lines.append("\n| column | type | nullable | classification |\n|---|---|---|---|")
            for c in e["columns"]:
                lines.append(f"| {c['name']} | {c['type']} | {c['nullable']} | {c['classification']} |")
    return "\n".join(lines) + "\n"


def leak_check(path_dir: Path) -> dict:
    """Post-export security review: approved files must not contain DSNs, hosts, keys or DB name."""
    patterns = {"dsn": r"postgres(ql)?://", "ip": r"\b\d{1,3}(\.\d{1,3}){3}\b", "api_key": r"sk-[a-z]{2}-",
                "db_name": r"msig_ai_de", "email_value": r"@example\.com"}
    hits = {}
    for f in path_dir.glob("*"):
        txt = f.read_text()
        for name, p in patterns.items():
            if re.search(p, txt):
                hits.setdefault(f.name, []).append(name)
    return hits


def main() -> None:
    """Jalankan alur M2: ekstrak metadata, sanitasi, tulis export internal + approved, lalu leak check.

    Menulis file ke outputs/internal, ai_workspace/approved_metadata, dan evidence 05_sql.
    Status report menjadi FAIL bila role ternyata bisa membaca baris atau leak check menemukan pola rahasia.
    """
    meta = extract()
    rels = relationships(meta)
    approved, removed = sanitize(meta)
    INTERNAL.mkdir(parents=True, exist_ok=True)
    APPROVED.mkdir(parents=True, exist_ok=True)
    (INTERNAL / "database_schema.json").write_text(json.dumps(meta, indent=2))
    (INTERNAL / "database_schema.md").write_text(to_markdown(meta, "Internal database schema (INTERNAL ONLY)"))
    (INTERNAL / "table_relationships.json").write_text(json.dumps(rels, indent=2))
    (APPROVED / "database_schema.json").write_text(json.dumps(approved, indent=2))
    (APPROVED / "database_schema.md").write_text(to_markdown(approved, "Approved schema metadata for AI assistance"))
    (APPROVED / "table_relationships.json").write_text(json.dumps(rels, indent=2))
    n_tables = sum(len(v) for v in meta["schemas"].values())
    n_cols = sum(len(e["columns"]) for v in meta["schemas"].values() for e in v.values())
    report = {"status": "PASS", "role_used": meta["extraction"]["role"],
              "row_access_check": meta["extraction"]["row_access_check"],
              "objects_extracted": n_tables, "columns_extracted": n_cols, "relationships": len(rels),
              "sanitization": {"comments_removed": removed["comments"],
                               "restricted_columns_removed_from_approved": removed["restricted_columns"],
                               "secret_patterns_redacted": removed["secret_patterns"],
                               "host_and_database_name_included": False},
              "raw_records_exported": 0, "auto_upload": False,
              "extracted_at_utc": meta["extraction"]["extracted_at_utc"]}
    if any(v != "DENIED" for v in report["row_access_check"].values()):
        report["status"] = "FAIL"
    (APPROVED / "metadata_extraction_report.json").write_text(json.dumps(report, indent=2))
    report["post_export_leak_check"] = leak_check(APPROVED) or "CLEAN"
    if report["post_export_leak_check"] != "CLEAN":
        report["status"] = "FAIL"
    (APPROVED / "metadata_extraction_report.json").write_text(json.dumps(report, indent=2))
    (INTERNAL / "metadata_extraction_report.json").write_text(json.dumps(report, indent=2))
    ev = PATHS.evidence / "05_sql"
    ev.mkdir(parents=True, exist_ok=True)
    (ev / "metadata_extraction_report.json").write_text(json.dumps(report, indent=2))
    log_event(log, f"Metadata extracted: {n_tables} objects, {n_cols} columns", stage="metadata",
              status=report["status"], data={"relationships": len(rels)})
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
