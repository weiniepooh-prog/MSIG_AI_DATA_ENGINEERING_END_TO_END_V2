import os

import pytest

os.environ.setdefault("LLM_MODE", "OFFLINE_MOCK")   # tests never call a paid API


def _db_ok():
    try:
        from msig_de.db import scalar
        return scalar("SELECT 1") == 1
    except Exception:
        return False


DB = _db_ok()
needs_db = pytest.mark.skipif(not DB, reason="PostgreSQL training database not reachable")
