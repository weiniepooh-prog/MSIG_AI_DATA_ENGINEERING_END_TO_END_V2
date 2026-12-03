"""M2 SQL correctness tests: wrong-vs-correct pairs, independent references, dialect examples.

Requires the primary DB with a populated warehouse (full load). Read-only (role msig_analyst).
Run: .venv/bin/python -m pytest 14_Testing/tests/test_sql_correctness.py -v
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest
from sqlalchemy import text

ROOT = Path(__file__).resolve().parents[2]
STAGE = ROOT / "05_AI_Assisted_SQL"
sys.path.insert(0, str(STAGE))


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, STAGE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def engine():
    from msig_de.db import get_engine
    eng = get_engine()
    try:
        with eng.connect() as c:
            n = c.execute(text("SELECT count(*) FROM warehouse.fact_claim")).scalar()
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"database unavailable: {exc}")
    if not n:
        pytest.skip("warehouse empty - run the full load first")
    return eng


@pytest.fixture(scope="module")
def pair_results(engine):
    return {r["id"]: r for r in _load("step06b_validate_sql_pairs").validate_all()}


@pytest.mark.integration
@pytest.mark.parametrize("pair_id", ["01", "02", "03", "04", "05", "06"])
def test_corrected_query_matches_independent_reference(pair_results, pair_id):
    r = pair_results[pair_id]
    assert r["correct"]["ok"], r["correct"]
    assert r["correct_matches_reference"], (r["correct_value"], r["reference_value"])


@pytest.mark.integration
@pytest.mark.parametrize("pair_id", ["01", "02", "03", "04", "05", "06"])
def test_wrong_query_is_actually_wrong(pair_results, pair_id):
    assert pair_results[pair_id]["wrong_differs_from_reference"]


@pytest.mark.integration
def test_fanout_inflates_and_preaggregation_does_not(pair_results, engine):
    r = pair_results["02"]
    assert r["wrong_value"] > r["reference_value"] * 1.5
    paid_idx = r["correct"]["columns"].index("total_paid")
    total_paid = sum(row[paid_idx] for row in r["correct"]["rows"])
    with engine.connect() as c:
        ref = c.execute(text("SELECT sum(paid_amount) FROM warehouse.fact_premium_payment "
                             "WHERE payment_status = 'SUCCESS'")).scalar()
    assert abs(total_paid - float(ref)) < 0.01


@pytest.mark.integration
def test_sensitive_columns_denied_for_analyst(pair_results):
    r = pair_results["07"]
    assert r["wrong_denied_by_privileges"], r["wrong"]
    assert r["correct"]["ok"] and not r["correct_forbidden_columns"]


@pytest.mark.integration
def test_postgresql_dialect_examples_execute(engine):
    res = _load("step06d_run_dialect_examples").run_all()
    assert len(res) >= 8
    assert all(x["status"] == "PASS" for x in res), [x for x in res if x["status"] != "PASS"]


def test_reference_dialects_are_labelled_not_executed():
    for f in ("oracle_reference.sql", "bigquery_reference.sql"):
        assert "REFERENCE ONLY, NOT EXECUTED" in (STAGE / "dialects" / f).read_text()
