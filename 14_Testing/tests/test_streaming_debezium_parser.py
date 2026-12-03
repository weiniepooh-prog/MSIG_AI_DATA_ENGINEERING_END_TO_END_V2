"""Debezium envelope parser tests on hand-written SAMPLE messages (not captured from a live connector)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "04_Data_Engineering_Fundamentals" / "streaming" / "cdc"))
from debezium_consumer import SAMPLES, apply_change, parse_change, run_samples  # noqa: E402


def _load(name):
    m = json.loads((SAMPLES / name).read_text())
    return m.get("key"), m.get("value")


def test_ops_and_metadata():
    ev = parse_change(*_load("02_insert.json"))
    assert ev.op == "c" and ev.operation == "INSERT" and ev.before is None and ev.after["claim_id"] == 18002
    assert ev.table == "source.claims" and ev.lsn == 24100000 and ev.tx_id == 9050 and ev.source_ts_ms
    up = parse_change(*_load("03_update.json"))
    assert up.before["claim_status"] == "SUBMITTED" and up.after["claim_status"] == "UNDER_ASSESSMENT"
    snap = parse_change(*_load("01_snapshot_read.json"))
    assert snap.op == "r" and snap.snapshot
    d = parse_change(*_load("05_delete.json"))
    assert d.after is None and d.key == {"claim_id": 18001}


def test_tombstone_and_envelope_with_schema():
    assert parse_change({"claim_id": 1}, None) is None
    _, v = _load("02_insert.json")
    wrapped = {"schema": {"type": "struct"}, "payload": v}
    assert parse_change(None, wrapped).after["claim_id"] == 18002


def test_invalid_messages_raise():
    with pytest.raises(ValueError):
        parse_change(None, {"foo": 1})
    with pytest.raises(ValueError):
        parse_change(None, {"op": "x", "source": {}})


def test_apply_sequence_idempotent_and_ordered():
    res = run_samples()
    actions = [a["action"] for a in res["applied"]]
    assert actions == ["UPSERTED", "UPSERTED", "UPSERTED", "STALE_OR_DUPLICATE_SKIPPED", "DELETED", "TOMBSTONE_IGNORED"]
    assert list(res["mirror_rows"].values()) == [{**json.loads((SAMPLES / "03_update.json").read_text())["value"]["after"]}]
    mirror = {}
    newer = parse_change(*_load("03_update.json"))
    older = parse_change(*_load("02_insert.json"))
    apply_change(mirror, newer)
    assert apply_change(mirror, older) == "STALE_OR_DUPLICATE_SKIPPED"   # out-of-order older LSN ignored
