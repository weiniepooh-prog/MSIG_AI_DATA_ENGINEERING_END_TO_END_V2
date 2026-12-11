"""Shared helpers for stage 05 (kept inside the stage on purpose: stage-local, importable via sys.path).

Column policy derived from the governance classification in msig_de.contracts:
  KEEP      : not personal / sensitive / restricted          → values usable (internal + AI summaries)
  MASK      : RESTRICTED + PERSONAL (names, email, phone, ID)→ masked or synthetic-substituted (internal sample only)
  GENERALIZE: CONFIDENTIAL + PERSONAL (gender, city, income) → internal only; AI gets suppressed distributions
  EXCLUDE   : RESTRICTED + SENSITIVE (diagnosis, bank acct)  → never sampled
"""
from __future__ import annotations

from msig_de.contracts import TABLES
from msig_de.security import mask_email, mask_id, mask_name, mask_phone


def column_policy(table: str, column: str) -> str:
    """Tentukan kebijakan kolom (KEEP / MASK / GENERALIZE / EXCLUDE) dari klasifikasi governance di contracts.

    Aturan: RESTRICTED+SENSITIVE -> EXCLUDE, RESTRICTED lainnya -> MASK, PERSONAL/SENSITIVE -> GENERALIZE,
    selain itu -> KEEP. Dipakai step07/step07b untuk memutuskan perlakuan tiap kolom sebelum sampling/profiling.
    """
    cls = next(c[3] for c in TABLES[table]["columns"] if c[0] == column)
    tags = cls.split("|")
    if tags[0] == "RESTRICTED" and "SENSITIVE" in tags:
        return "EXCLUDE"
    if tags[0] == "RESTRICTED":
        return "MASK"
    if "PERSONAL" in tags or "SENSITIVE" in tags:
        return "GENERALIZE"
    return "KEEP"


MASKERS = {"email": mask_email, "phone_number": mask_phone, "full_name": mask_name, "agent_name": mask_name,
           "national_id": mask_id, "address_line": lambda v: None if v is None else "***",
           "date_of_birth": lambda v: None if v is None else str(v)[:4] + "-**-**"}


def synthetic_value(column: str, i: int):
    """Kembalikan nilai sintetis deterministik untuk kolom PII ke-`i` (pengganti nilai asli).

    Kolom yang tidak dikenal mendapat nilai generik "SYN_<i>". Tidak ada data asli yang dipakai.
    """
    return {"email": f"user{i:05d}@example.invalid", "phone_number": f"0800000{i:05d}",
            "full_name": f"Person {i:05d}", "agent_name": f"Agent {i:05d}", "national_id": f"SYN{i:013d}",
            "address_line": f"Synthetic Street {i}", "date_of_birth": "1980-01-01"}.get(column, f"SYN_{i}")
