"""Konfigurasi pytest bersama: paksa LLM ke OFFLINE_MOCK dan sediakan penanda ``needs_db``
untuk melewati test yang butuh database PostgreSQL training bila database tidak terjangkau."""
import os

import pytest

os.environ.setdefault("LLM_MODE", "OFFLINE_MOCK")   # tests never call a paid API


def _db_ok():
    """Cek apakah database training bisa dihubungi (SELECT 1); kembalikan False bila gagal, tanpa melempar error."""
    try:
        from msig_de.db import scalar
        return scalar("SELECT 1") == 1
    except Exception:
        return False


DB = _db_ok()
needs_db = pytest.mark.skipif(not DB, reason="PostgreSQL training database not reachable")
