"""debezium_consumer.py — Parse Debezium PostgreSQL change events and apply them to a mirror.

Objective : Understand the CDC envelope: op (c=create, u=update, d=delete, r=snapshot read), before/after row
            images, source metadata (db, schema, table, lsn, txId, ts_ms, snapshot), event ts_ms; tombstones.
Context   : M1 batch vs CDC. CDC reads the WAL, so it sees every committed change incl. DELETEs and avoids
            the updated_at watermark pitfalls (ties, late commits, hard deletes).
Input     : Kafka topics msigcdc.source.{claims,policies,premium_payments} (Kafka Connect + Debezium) —
            NOT executed here (BLOCKED_BY_INFRASTRUCTURE); the parser/apply logic is unit-tested on hand-written
            SAMPLE messages in cdc/samples/ (clearly labelled samples, not captured from a live connector).
Logic     : parse_change() → ChangeEvent; apply_change() keeps an in-memory/table mirror keyed by PK,
            idempotent by (lsn, pk) ordering: older LSNs never overwrite newer state.
Command   : python 04_Data_Engineering_Fundamentals/streaming/cdc/debezium_consumer.py --samples
            python 04_Data_Engineering_Fundamentals/streaming/cdc/debezium_consumer.py --kafka   (needs broker)
"""
from __future__ import annotations

import argparse
import json
import os
from dataclasses import dataclass, field
from pathlib import Path

OPS = {"c": "INSERT", "u": "UPDATE", "d": "DELETE", "r": "SNAPSHOT_READ", "t": "TRUNCATE"}
SAMPLES = Path(__file__).resolve().parent / "samples"


@dataclass
class ChangeEvent:
    """Representasi ternormalisasi satu change event Debezium (op, before/after, key, metadata source).

    `lsn` (posisi WAL) dipakai apply_change() untuk menolak event yang lebih lama/duplikat.
    """
    op: str
    operation: str
    table: str
    key: dict
    before: dict | None
    after: dict | None
    lsn: int | None
    tx_id: int | None
    source_ts_ms: int | None
    event_ts_ms: int | None
    snapshot: bool
    meta: dict = field(default_factory=dict)


def parse_change(key: dict | None, value: dict | None, pk: str = "claim_id") -> ChangeEvent | None:
    """value may be the full envelope (with schema/payload) or payload only. None value = tombstone."""
    if value is None:
        return None                                          # tombstone after delete (log compaction)
    payload = value.get("payload", value) if isinstance(value, dict) else None
    if not isinstance(payload, dict) or "op" not in payload:
        raise ValueError("not a Debezium change event")
    op = payload["op"]
    if op not in OPS:
        raise ValueError(f"unknown op {op}")
    src = payload.get("source", {}) or {}
    before, after = payload.get("before"), payload.get("after")
    k = (key or {}).get("payload", key) if key else None
    if not k:
        row = after or before or {}
        k = {pk: row.get(pk)}
    snap = src.get("snapshot")
    return ChangeEvent(op=op, operation=OPS[op], table=f"{src.get('schema')}.{src.get('table')}", key=k,
                       before=before, after=after, lsn=src.get("lsn"), tx_id=src.get("txId"),
                       source_ts_ms=src.get("ts_ms"), event_ts_ms=payload.get("ts_ms"),
                       snapshot=snap in (True, "true", "first", "last", "first_in_data_collection",
                                         "last_in_data_collection"),
                       meta={"connector": src.get("connector"), "db": src.get("db"), "version": src.get("version")})


def apply_change(mirror: dict, ev: ChangeEvent | None) -> str:
    """Apply to {pk_tuple: {"row":..., "lsn":...}}. Returns the action taken."""
    if ev is None:
        return "TOMBSTONE_IGNORED"
    k = tuple(sorted(ev.key.items()))
    cur = mirror.get(k)
    if cur and ev.lsn is not None and cur["lsn"] is not None and ev.lsn <= cur["lsn"] and not ev.snapshot:
        return "STALE_OR_DUPLICATE_SKIPPED"                  # at-least-once redelivery / out-of-order
    if ev.op == "d":
        mirror.pop(k, None)
        return "DELETED"
    mirror[k] = {"row": ev.after, "lsn": ev.lsn}
    return "UPSERTED"


def run_samples() -> dict:
    """Parse dan apply semua file SAMPLE di cdc/samples/ (urut nama file) ke mirror in-memory.

    Returns:
        dict berisi label sampel, aksi per file (UPSERTED/DELETED/...) dan isi akhir mirror.
    """
    mirror, log = {}, []
    for f in sorted(SAMPLES.glob("*.json")):
        msg = json.loads(f.read_text())
        ev = parse_change(msg.get("key"), msg.get("value"))
        log.append({"file": f.name, "operation": ev.operation if ev else "TOMBSTONE",
                    "action": apply_change(mirror, ev)})
    return {"label": "SAMPLE messages (hand-written, realistic Debezium 2.7 shape) — not from a live connector",
            "applied": log, "mirror_rows": {str(k): v["row"] for k, v in mirror.items()}}


def run_kafka() -> None:  # pragma: no cover — needs Kafka + Debezium (docker profile cdc)
    """Konsumsi topic Debezium msigcdc.source.claims dan apply ke mirror in-memory (loop tanpa akhir).

    Offset di-commit per pesan SETELAH apply (at-least-once). Butuh broker + Debezium; tidak dijalankan di sini.
    """
    from confluent_kafka import Consumer
    # Default host: listener HOST compose di localhost:29092; di dalam jaringan docker pakai env KAFKA_BOOTSTRAP=kafka:9092.
    c = Consumer({"bootstrap.servers": os.getenv("KAFKA_BOOTSTRAP", "localhost:29092"), "group.id": "msig-cdc-mirror",
                  "enable.auto.commit": False, "auto.offset.reset": "earliest"})
    c.subscribe(["msigcdc.source.claims"])
    mirror = {}
    while True:
        m = c.poll(1.0)
        if m is None or m.error():
            continue
        ev = parse_change(json.loads(m.key()) if m.key() else None, json.loads(m.value()) if m.value() else None)
        print(ev.operation if ev else "TOMBSTONE", apply_change(mirror, ev))
        c.commit(m, asynchronous=False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--samples", action="store_true")
    ap.add_argument("--kafka", action="store_true")
    a = ap.parse_args()
    if a.kafka:
        run_kafka()
    else:
        print(json.dumps(run_samples(), indent=2))
