"""consumer.py — Idempotent consumer: broker → validation → PostgreSQL (staging.stream_claim_events).

Objective : At-least-once consumption with an idempotent sink and replay.
Context   : M1 streaming. Delivery semantics demonstrated:
            * each valid event is inserted with ON CONFLICT (event_id) DO NOTHING (idempotent sink);
            * offsets are committed AFTER the inserts of a batch (staging.stream_consumer_offsets) → a crash between
              insert and commit re-delivers events on restart (at-least-once) and the sink drops the duplicates;
            * invalid / unparseable records go to a dead-letter file (poison messages never block the partition);
            * replay = reset the group's offsets (earliest or a given offset) and consume again.
Input     : LocalLog (mode local — LOCAL SUBSTITUTE FOR KAFKA, not Kafka) or Kafka (mode kafka, not executed here)
Config    : --group, --topic, --replay-from earliest|<offset>, --max-records
Output    : staging.stream_claim_events, staging.stream_consumer_offsets, <log root>/<topic>.dlq.jsonl
Errors    : SimulatedCrash (training only, --crash-after N) aborts before the offset commit.
Command   : python 04_Data_Engineering_Fundamentals/streaming/consumer.py --group claims-sink
            python 04_Data_Engineering_Fundamentals/streaming/consumer.py --group claims-sink --replay-from earliest
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sqlalchemy import text  # noqa: E402

from event_contract import TOPIC, validate_event  # noqa: E402
from local_log import DEFAULT_ROOT, LocalLog  # noqa: E402

DDL = Path(__file__).resolve().parent / "sql" / "01_stream_tables.sql"
INSERT_SQL = text("""
INSERT INTO staging.stream_claim_events (event_id, topic, partition_no, offset_no, event_type, aggregate_type,
    aggregate_id, schema_version, event_timestamp, payload, source_system, consumed_at, latency_ms)
VALUES (CAST(:event_id AS uuid), :topic, :p, :o, :event_type, :aggregate_type, :aggregate_id, :schema_version,
        CAST(:ts AS timestamptz), CAST(:payload AS jsonb), :src, clock_timestamp(),
        EXTRACT(EPOCH FROM clock_timestamp() - CAST(:ts AS timestamptz)) * 1000)
ON CONFLICT (event_id) DO NOTHING""")


class SimulatedCrash(RuntimeError):
    """Training-only: consumer dies after inserting but before committing offsets."""


def ensure_tables(engine) -> None:
    """Jalankan DDL sql/01_stream_tables.sql (tabel staging.stream_*) dalam satu transaksi.

    Memakai cursor DBAPI langsung agar file berisi beberapa statement bisa dieksekusi sekaligus.
    """
    sql = DDL.read_text()
    with engine.begin() as c:
        with c.connection.dbapi_connection.cursor() as cur:
            cur.execute(sql)


class LocalConsumer:
    """Consumer untuk LocalLog: validasi → insert idempotent ke PostgreSQL → commit offset per consumer group.

    Offset disimpan di staging.stream_consumer_offsets (bukan di broker), sehingga replay cukup dengan seek().
    """
    def __init__(self, engine, log: LocalLog, group: str, dlq_path: Path | None = None):
        """Simpan engine, log dan nama group; DLQ default <log root>/<topic>.dlq.jsonl."""
        self.engine, self.log, self.group = engine, log, group
        self.dlq = dlq_path or (Path(log.dir).parent / f"{log.topic}.dlq.jsonl")

    # ---------------------------------------------------------------- offsets
    def committed(self, p: int) -> int:
        """Ambil offset berikutnya yang sudah di-commit group ini untuk partition `p` (0 bila belum ada)."""
        with self.engine.connect() as c:
            v = c.execute(text("SELECT next_offset FROM staging.stream_consumer_offsets WHERE consumer_group = :g "
                               "AND topic = :t AND partition_no = :p"),
                          {"g": self.group, "t": self.log.topic, "p": p}).scalar()
        return int(v or 0)

    def commit(self, p: int, next_offset: int) -> None:
        """Simpan (upsert) offset berikutnya untuk partition `p` milik group ini ke staging.stream_consumer_offsets."""
        with self.engine.begin() as c:
            c.execute(text("""INSERT INTO staging.stream_consumer_offsets (consumer_group, topic, partition_no, next_offset)
                              VALUES (:g, :t, :p, :o) ON CONFLICT (consumer_group, topic, partition_no)
                              DO UPDATE SET next_offset = EXCLUDED.next_offset, updated_at = now()"""),
                      {"g": self.group, "t": self.log.topic, "p": p, "o": next_offset})

    def seek(self, offset: int | str = "earliest") -> None:
        """Replay: move the group's offsets back (earliest = 0, or a fixed offset on every partition)."""
        target = 0 if offset == "earliest" else int(offset)
        for p in range(self.log.partitions):
            self.commit(p, target)

    # ---------------------------------------------------------------- processing
    def _dead_letter(self, rec: dict, p: int, reason: str) -> None:
        """Tambahkan satu record bermasalah ke file DLQ (JSONL) beserta partition, offset dan alasannya."""
        with self.dlq.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"dead_lettered_at": datetime.now(timezone.utc).isoformat(), "partition": p,
                                 "offset": rec["offset"], "reason": reason, "record": rec.get("value")},
                                default=str) + "\n")

    def poll(self, max_records: int = 1000, crash_after: int | None = None) -> dict:
        """Konsumsi record baru di semua partition mulai dari offset yang sudah di-commit.

        Record corrupt/invalid → DLQ; record valid → INSERT ... ON CONFLICT (event_id) DO NOTHING (AUTOCOMMIT per
        insert). Offset partition di-commit SETELAH semua record-nya ditulis (at-least-once). `crash_after` memicu
        SimulatedCrash sebelum commit untuk demo redelivery.
        Returns:
            dict statistik: read, inserted, duplicates_skipped, dead_lettered, committed (offset per partition).
        """
        stats = {"read": 0, "inserted": 0, "duplicates_skipped": 0, "dead_lettered": 0, "committed": {}}
        processed = 0
        with self.engine.connect().execution_options(isolation_level="AUTOCOMMIT") as c:
            for p in range(self.log.partitions):
                start = self.committed(p)
                recs = self.log.read(p, start, max_records)
                for rec in recs:
                    stats["read"] += 1
                    ev = rec.get("value")
                    if rec.get("corrupt"):
                        self._dead_letter(rec, p, "unparseable record")
                        stats["dead_lettered"] += 1
                    else:
                        ok, errs = validate_event(ev)
                        if not ok:
                            self._dead_letter(rec, p, "; ".join(errs)[:500])
                            stats["dead_lettered"] += 1
                        else:
                            n = c.execute(INSERT_SQL, {
                                "event_id": ev["event_id"], "topic": self.log.topic, "p": p, "o": rec["offset"],
                                "event_type": ev["event_type"], "aggregate_type": ev["aggregate_type"],
                                "aggregate_id": ev["aggregate_id"], "schema_version": ev["schema_version"],
                                "ts": ev["event_timestamp"], "payload": json.dumps(ev["payload"], default=str),
                                "src": ev["source"].get("system")}).rowcount
                            stats["inserted" if n else "duplicates_skipped"] += 1
                    processed += 1
                    if crash_after is not None and processed >= crash_after:
                        raise SimulatedCrash(f"crash after {processed} records (offsets NOT committed)")
                if recs:
                    self.commit(p, recs[-1]["offset"] + 1)       # commit AFTER the writes
                    stats["committed"][p] = recs[-1]["offset"] + 1
        return stats


def run_kafka(engine, topic: str, group: str, replay_from: str | None = None, max_batches: int | None = None) -> int:
    """KAFKA mode (needs broker; NOT executed here). Same validation + idempotent insert as LOCAL_LOG mode."""
    from kafka_client import KafkaEventConsumer
    dlq = DEFAULT_ROOT / f"{topic}.dlq.jsonl"

    def handle_batch(msgs):
        """Proses satu batch pesan Kafka: parse + validasi, invalid ke DLQ, valid di-insert idempotent.

        Dipanggil oleh KafkaEventConsumer.run() SEBELUM offset di-commit.
        """
        with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as c:
            for p, o, raw in msgs:
                try:
                    ev = json.loads(raw)
                    ok, errs = validate_event(ev)
                except ValueError as exc:
                    ok, errs, ev = False, [str(exc)], None
                if not ok:
                    with dlq.open("a") as fh:
                        fh.write(json.dumps({"partition": p, "offset": o, "reason": errs}) + "\n")
                    continue
                c.execute(INSERT_SQL, {"event_id": ev["event_id"], "topic": topic, "p": p, "o": o,
                                       "event_type": ev["event_type"], "aggregate_type": ev["aggregate_type"],
                                       "aggregate_id": ev["aggregate_id"], "schema_version": ev["schema_version"],
                                       "ts": ev["event_timestamp"], "payload": json.dumps(ev["payload"]),
                                       "src": ev["source"].get("system")})

    return KafkaEventConsumer(topic, group, replay_from).run(handle_batch, max_batches=max_batches)


def main() -> None:
    """Entry point CLI: pastikan tabel stream ada, lalu konsumsi dari LocalLog (opsional replay) atau Kafka."""
    from msig_de.db import get_engine
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["local", "kafka"], default="local")
    ap.add_argument("--group", default="claims-sink")
    ap.add_argument("--topic", default=TOPIC)
    ap.add_argument("--replay-from")
    ap.add_argument("--max-records", type=int, default=1000)
    a = ap.parse_args()
    eng = get_engine()
    ensure_tables(eng)
    if a.mode == "kafka":
        print(json.dumps({"batches": run_kafka(eng, a.topic, a.group, a.replay_from)}))
        return
    cons = LocalConsumer(eng, LocalLog(a.topic, DEFAULT_ROOT), a.group)
    if a.replay_from:
        cons.seek(a.replay_from)
    print(json.dumps(cons.poll(a.max_records), default=str))


if __name__ == "__main__":
    main()
