"""Streaming LOCAL_LOG demo tests (local substitute for Kafka): offsets, partitioning, at-least-once +
idempotent sink, replay, dedup, DLQ, schema v2 compatibility. Uses an isolated topic + temp log dir and
cleans up its own staging.stream_* rows."""
from __future__ import annotations

import json
import sys
import uuid
from pathlib import Path

import pytest
from sqlalchemy import text

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "04_Data_Engineering_Fundamentals" / "streaming"))

from consumer import LocalConsumer, SimulatedCrash, ensure_tables  # noqa: E402
from event_contract import make_event, validate_event  # noqa: E402
from local_log import LocalLog  # noqa: E402
from producer import send, synthetic_events  # noqa: E402

from msig_de.db import get_engine  # noqa: E402


# ------------------------------------------------------------------ pure (no DB)
def test_offsets_are_monotonic_per_partition(tmp_path):
    """Memastikan offset di setiap partisi naik berurutan tanpa celah dan total offset sama dengan jumlah event,
    seperti jaminan offset pada Kafka."""
    log = LocalLog("t.offsets", tmp_path, partitions=3)
    seen = {}
    for e in synthetic_events(30, seed=3):
        p, o = send(log, e)
        assert o == seen.get(p, -1) + 1
        seen[p] = o
    assert sum(log.end_offset(p) for p in range(3)) == 30


def test_same_key_same_partition(tmp_path):
    """Memastikan key yang sama selalu dipetakan ke partisi yang sama, agar urutan event per klaim terjaga."""
    log = LocalLog("t.keys", tmp_path, partitions=3)
    assert len({log.partition_for("12345") for _ in range(10)}) == 1


def test_read_from_offset_and_corrupt_line(tmp_path):
    """Memastikan pembacaan bisa dimulai dari offset tertentu dan baris rusak ditandai corrupt,
    bukan menghentikan pembacaan."""
    log = LocalLog("t.read", tmp_path, partitions=1)
    for e in synthetic_events(5, seed=4):
        send(log, e)
    log.append("x", "{broken", raw=True)
    recs = log.read(0, 3)
    assert [r["offset"] for r in recs] == [3, 4, 5]
    assert recs[-1].get("corrupt") is True


def test_contract_accepts_v1_v2_rejects_invalid():
    """Memastikan kontrak event menerima schema v1 dan v2 (v2 membawa correlation_id) tetapi menolak
    versi tidak dikenal, event tanpa field wajib, dan input yang bukan dict."""
    assert validate_event(make_event("ClaimSubmitted", "claim", 1, {}, 1))[0]
    v2 = make_event("ClaimSubmitted", "claim", 1, {}, 2)
    assert "correlation_id" in v2 and validate_event(v2)[0]
    bad = make_event("ClaimSubmitted", "claim", 1, {}, 3)
    ok, errs = validate_event(bad)
    assert not ok and any("schema_version" in e for e in errs)
    assert not validate_event({"event_id": "nope"})[0]
    assert not validate_event("not a dict")[0]


# ------------------------------------------------------------------ integration (PostgreSQL)
@pytest.fixture()
def sink(tmp_path):
    """Fixture: menyiapkan topic unik, LocalLog di folder sementara, dan LocalConsumer ke PostgreSQL;
    setelah test, baris staging.stream_* milik topic itu dihapus."""
    eng = get_engine()
    ensure_tables(eng)
    topic = f"test.stream.{uuid.uuid4().hex[:8]}"
    log = LocalLog(topic, tmp_path, partitions=2)
    cons = LocalConsumer(eng, log, "pytest-group", dlq_path=tmp_path / "dlq.jsonl")
    yield eng, log, cons, topic
    with eng.begin() as c:
        c.execute(text("DELETE FROM staging.stream_claim_events WHERE topic = :t"), {"t": topic})
        c.execute(text("DELETE FROM staging.stream_consumer_offsets WHERE topic = :t"), {"t": topic})


def _rows(eng, topic):
    """Hitung jumlah baris di staging.stream_claim_events untuk topic tertentu."""
    with eng.connect() as c:
        return c.execute(text("SELECT count(*) FROM staging.stream_claim_events WHERE topic = :t"), {"t": topic}).scalar()


@pytest.mark.integration
def test_crash_restart_replay_dedup_dlq(sink):
    """Memastikan setelah consumer crash dan restart tidak ada data hilang atau ganda, duplikat dari retry
    dilewati, pesan rusak/pelanggar kontrak masuk DLQ, dan replay dari awal tetap idempoten."""
    eng, log, cons, topic = sink
    v1, v2 = synthetic_events(20, 1, seed=11), synthetic_events(3, 2, seed=12)
    for e in v1 + v2:
        send(log, e)
    send(log, v1[0])                                         # producer retry duplicate
    bad = make_event("ClaimSubmitted", "claim", 5, {})
    bad["schema_version"] = 99
    send(log, bad)                                           # contract violation → DLQ
    log.append("poison", "not json at all", raw=True)        # poison → DLQ
    with pytest.raises(SimulatedCrash):
        cons.poll(crash_after=10)
    assert _rows(eng, topic) == 10
    assert all(cons.committed(p) == 0 for p in range(2))     # offsets not committed before the crash
    st = cons.poll()
    assert _rows(eng, topic) == 23                           # no loss, no duplicates
    assert st["duplicates_skipped"] == 11                    # 10 redelivered + 1 producer retry
    assert st["dead_lettered"] == 2
    cons.seek("earliest")
    rp = cons.poll()
    assert rp["inserted"] == 0 and _rows(eng, topic) == 23   # replay is idempotent
    with eng.connect() as c:
        v = dict(c.execute(text("SELECT schema_version, count(*) FROM staging.stream_claim_events WHERE topic=:t "
                                "GROUP BY 1"), {"t": topic}).fetchall())
    assert v == {1: 20, 2: 3}
    dlq = [json.loads(x) for x in (cons.dlq).read_text().splitlines()]
    assert {d["reason"] for d in dlq} >= {"unparseable record"}


@pytest.mark.integration
def test_replay_from_specific_offset(sink):
    """Memastikan seek ke offset tertentu membaca ulang event dari offset itu tanpa menyisipkan baris baru,
    karena sink bersifat idempoten."""
    eng, log, cons, topic = sink
    for e in synthetic_events(6, seed=21):
        send(log, e)
    cons.poll()
    cons.seek(2)
    st = cons.poll()
    expected = sum(max(0, log.end_offset(p) - 2) for p in range(2))
    assert st["read"] == expected and st["inserted"] == 0
