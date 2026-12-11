"""M2/M6 tests for the secure AI-assisted SQL workflow artifacts (metadata, profile, sampling, isolation).

Run: .venv/bin/python -m pytest 14_Testing/tests/test_sql_secure_metadata.py -v
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
STAGE = ROOT / "05_AI_Assisted_SQL"
APPROVED = STAGE / "ai_workspace" / "approved_metadata"
sys.path.insert(0, str(STAGE))


def _approved(name):
    """Baca file JSON dari folder approved_metadata; skip test bila file belum digenerate."""
    p = APPROVED / name
    if not p.exists():
        pytest.skip(f"{name} not generated yet (run step06/step07b)")
    return json.loads(p.read_text())


def test_metadata_report_pass_and_row_access_denied():
    """Memastikan ekstraksi metadata berstatus PASS memakai role metadata_preparer yang ditolak membaca baris,
    tanpa mengekspor record mentah dan tanpa auto-upload ke AI."""
    rep = _approved("metadata_extraction_report.json")
    assert rep["status"] == "PASS"
    assert rep["role_used"] == "msig_metadata_preparer"
    assert set(rep["row_access_check"].values()) == {"DENIED"}
    assert rep["raw_records_exported"] == 0 and rep["auto_upload"] is False


def test_approved_schema_has_no_restricted_warehouse_columns_or_comments():
    """Memastikan schema yang disetujui untuk AI tidak memuat kolom identitas nasabah (nama, email, telepon,
    kode) dan tidak menyertakan komentar tabel/kolom yang bisa berisi informasi sensitif."""
    schema = _approved("database_schema.json")
    cols = {c["name"] for c in schema["schemas"]["warehouse"]["dim_customer"]["columns"]}
    assert not cols & {"full_name", "email", "phone_number", "customer_code"}
    for tables in schema["schemas"].values():
        for t in tables.values():
            assert "table_comment" not in t
            assert all("comment" not in c for c in t["columns"])


def test_approved_files_contain_no_connection_details_or_values():
    """Memastikan file approved_metadata tidak berisi connection string, alamat IP, nama database,
    email, atau API key, karena file ini boleh dibagikan ke asisten AI."""
    pat = re.compile(r"postgres(ql)?://|\b\d{1,3}(\.\d{1,3}){3}\b|msig_ai_de|@example\.com|sk-or-|sb_secret")
    for f in APPROVED.glob("*"):
        assert not pat.search(f.read_text()), f.name


def test_ai_profile_suppresses_personal_values_and_rare_categories():
    """Memastikan profil data untuk AI hanya memuat kebijakan dan null rate untuk kolom pribadi, membuang kolom
    terlarang, menekan kategori langka di bawah k, dan tidak menampilkan min/max yang bisa mengidentifikasi record."""
    prof = _approved("data_profile_ai_approved.json")
    k = prof["rare_value_suppression_k"]
    cust = prof["tables"]["customers"]["columns"]
    for c in ("full_name", "email", "phone_number", "national_id", "date_of_birth", "address_line"):
        assert set(cust[c]) <= {"policy", "null_rate", "kind"}, c
    assert "diagnosis_code" not in prof["tables"]["claims"]["columns"]
    assert "bank_account_number" not in prof["tables"]["claim_settlements"]["columns"]
    for t in prof["tables"].values():
        for c in t["columns"].values():
            for v, n in (c.get("distribution") or {}).items():
                assert n >= k or v == "__SUPPRESSED__"
    amt = prof["tables"]["claims"]["columns"]["claimed_amount"]
    assert "min" not in amt and "max" not in amt  # extremes identify single records


def test_sampling_masks_restricted_columns():
    """Memastikan sampel internal menyamarkan email dan national_id serta tidak menyertakan diagnosis_code,
    agar sampel aman dipakai saat diskusi query."""
    import pandas as pd
    p = STAGE / "outputs" / "internal" / "samples" / "customers_sample.csv"
    if not p.exists():
        pytest.skip("sample not generated (run step07)")
    df = pd.read_csv(p, dtype=str)
    # valid emails -> "x***@domain"; malformed ones (no @) -> "***"; synthetic mode -> userNNNNN@example.invalid
    assert df["email"].dropna().str.fullmatch(r"\*\*\*|.\*\*\*@.+|user\d+@example\.invalid").all()
    assert df["national_id"].dropna().str.startswith(("*", "SYN")).all()
    claims = pd.read_csv(STAGE / "outputs" / "internal" / "samples" / "claims_sample.csv", nrows=1)
    assert "diagnosis_code" not in claims.columns


def test_column_policy_rules():
    """Memastikan column_policy memberi aturan yang tepat per kolom: EXCLUDE untuk data sangat sensitif,
    MASK untuk email, GENERALIZE untuk income_band, dan KEEP untuk kolom bisnis biasa."""
    from sql_safety import column_policy
    assert column_policy("claims", "diagnosis_code") == "EXCLUDE"
    assert column_policy("claim_settlements", "bank_account_number") == "EXCLUDE"
    assert column_policy("customers", "email") == "MASK"
    assert column_policy("customers", "income_band") == "GENERALIZE"
    assert column_policy("claims", "claim_status") == "KEEP"


def test_ai_workspace_isolation_config():
    """Memastikan workspace AI menolak akses ke .env, psql, dan folder outputs, serta tidak berisi file CSV,
    sehingga asisten AI hanya melihat metadata yang sudah disetujui."""
    settings = json.loads((STAGE / "ai_workspace" / ".claude" / "settings.json").read_text())
    deny = " ".join(settings["permissions"]["deny"])
    assert ".env" in deny and "psql" in deny and "outputs" in deny
    assert not list((STAGE / "ai_workspace").rglob("*.csv"))
