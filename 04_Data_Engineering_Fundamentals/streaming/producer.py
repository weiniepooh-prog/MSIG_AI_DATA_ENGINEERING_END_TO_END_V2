"""producer.py — Event producer: synthetic claim events OR transactional-outbox relay → broker.

Objective : Publish envelope events (event_contract.py) keyed by aggregate_id.
Context   : M1 streaming + transactional outbox.
            DUAL-WRITE PROBLEM: an app that writes the claim row to PostgreSQL AND publishes to Kafka in two
            separate steps can crash between them → DB and stream disagree (lost or phantom events).
            OUTBOX: the app writes the business row + an outbox row in ONE DB transaction
            (msig_de.simulator does exactly this into source.outbox_events); a relay later reads committed
            outbox rows and publishes them. If the relay crashes it simply resumes from its progress marker
            (at-least-once), and consumers dedup by event_id.
            This demo NEVER writes to source.*: instead of setting outbox.published_at, relay progress is kept in
            staging.stream_outbox_relay_progress (last created_at, event_id).
Input     : --source synthetic (generated) | outbox (source.outbox_events, read-only)
Config    : --mode local (LocalLog, executed) | kafka (KafkaEventProducer, needs broker); --count N; --topic
Output    : records in the local log (13_Infrastructure/runtime/stream_log/<topic>/partition-*.jsonl) or Kafka
Errors    : invalid events are still produced (to demonstrate consumer-side DLQ) only via --inject-invalid
Command   : python 04_Data_Engineering_Fundamentals/streaming/producer.py --source outbox --mode local
            python 04_Data_Engineering_Fundamentals/streaming/producer.py --source synthetic --count 50
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sqlalchemy import text  # noqa: E402

from event_contract import TOPIC, make_event  # noqa: E402
from local_log import DEFAULT_ROOT, LocalLog  # noqa: E402

CLAIM_TYPES = ["HOSPITALIZATION", "OUTPATIENT", "SURGERY", "ACCIDENT"]


def get_broker(mode: str, topic: str, root=DEFAULT_ROOT):
    """Kembalikan target publish sesuai mode: KafkaEventProducer untuk "kafka", selain itu LocalLog.

    kafka_client di-import hanya saat mode kafka, sehingga mode local tidak butuh confluent-kafka.
    """
    if mode == "kafka":
        from kafka_client import KafkaEventProducer
        return KafkaEventProducer(topic)
    return LocalLog(topic, root)


def send(broker, event: dict) -> tuple[int, int] | None:
    """Publish satu event ke broker dengan key = aggregate_id ("unknown" bila tidak ada).

    Returns:
        (partition, offset) untuk LocalLog; None untuk Kafka (pengiriman asynchronous).
    """
    if isinstance(broker, LocalLog):
        return broker.append(str(event.get("aggregate_id", "unknown")), event)
    broker.send(event)
    return None


def synthetic_events(n: int, schema_version: int = 1, seed: int | None = None) -> list[dict]:
    """Buat `n` event ClaimSubmitted sintetis dengan claim_id di rentang 9.5 juta (tidak bentrok dengan id source).

    Memakai random.Random(seed) sehingga hasil bisa direproduksi bila seed diberikan. Tidak mengirim apa pun.
    """
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        cid = rng.randint(9_500_000, 9_599_999)   # synthetic ids, disjoint from source ids
        out.append(make_event("ClaimSubmitted", "claim", cid,
                              {"claim_id": cid, "claim_type": rng.choice(CLAIM_TYPES),
                               "claimed_amount": round(rng.lognormvariate(15.5, 0.7), -3)},
                              schema_version=schema_version))
    return out


def relay_outbox(engine, broker, relay_name: str = "outbox_to_stream", batch: int = 500) -> dict:
    """Read committed outbox rows after the relay's progress marker and publish them (source stays read-only)."""
    with engine.begin() as c:
        prog = c.execute(text("SELECT last_created_at, last_event_id FROM staging.stream_outbox_relay_progress "
                              "WHERE relay_name = :n"), {"n": relay_name}).fetchone()
        params = {"lim": batch}
        where = ""
        if prog and prog[0] is not None:
            where = "WHERE (created_at, event_id) > (:ts, :eid)"
            params.update(ts=prog[0], eid=prog[1])
        rows = c.execute(text(f"""SELECT event_id, aggregate_type, aggregate_id, event_type, schema_version, payload,
                                         created_at FROM source.outbox_events {where}
                                  ORDER BY created_at, event_id LIMIT :lim"""), params).fetchall()
        for r in rows:
            ev = make_event(r.event_type, r.aggregate_type, r.aggregate_id, r.payload, schema_version=1,
                            source_system="source_db_outbox", event_id=str(r.event_id), ts=r.created_at)
            ev["source"]["table"] = "source.outbox_events"
            send(broker, ev)
        if rows:
            last = rows[-1]
            c.execute(text("""INSERT INTO staging.stream_outbox_relay_progress (relay_name, last_created_at, last_event_id,
                                  relayed_count, updated_at) VALUES (:n, :ts, :eid, :k, now())
                              ON CONFLICT (relay_name) DO UPDATE SET last_created_at = EXCLUDED.last_created_at,
                                  last_event_id = EXCLUDED.last_event_id, updated_at = now(),
                                  relayed_count = staging.stream_outbox_relay_progress.relayed_count + EXCLUDED.relayed_count"""),
                      {"n": relay_name, "ts": last.created_at, "eid": last.event_id, "k": len(rows)})
    return {"relayed": len(rows)}


def main() -> None:
    """Entry point CLI: relay outbox atau produce event sintetis ke LocalLog/Kafka, lalu cetak ringkasan JSON."""
    from msig_de.db import get_engine
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", choices=["synthetic", "outbox"], default="synthetic")
    ap.add_argument("--mode", choices=["local", "kafka"], default="local")
    ap.add_argument("--count", type=int, default=50)
    ap.add_argument("--schema-version", type=int, default=1)
    ap.add_argument("--topic", default=TOPIC)
    a = ap.parse_args()
    broker = get_broker(a.mode, a.topic)
    if a.source == "outbox":
        res = relay_outbox(get_engine(), broker)
    else:
        evs = synthetic_events(a.count, a.schema_version)
        for e in evs:
            send(broker, e)
        res = {"produced": len(evs)}
    if a.mode == "kafka":
        broker.flush()
    print(json.dumps({"mode": a.mode, "topic": a.topic, **res}))


if __name__ == "__main__":
    main()
