"""kafka_client.py — KAFKA mode producer/consumer (real Kafka protocol). NOT EXECUTED on this machine.

Objective : Same semantics as the LOCAL_LOG demo against a real broker (profile `streaming` in
            13_Infrastructure/docker/docker-compose.yml): topic insurance.claims.events, key = aggregate_id
            (per-entity ordering), idempotent producer (enable.idempotence, acks=all), consumer with
            enable.auto.commit=false → commit offsets ONLY after the PostgreSQL write succeeded
            (at-least-once) + UNIQUE(event_id) sink (idempotent) ⇒ effectively-once results.
Context   : M1 streaming. Status: BLOCKED_BY_INFRASTRUCTURE (no Docker/Kafka here); syntax-checked only.
Config    : KAFKA_BOOTSTRAP (default localhost:29092 = host listener); optional dependency `confluent-kafka` (see requirements.txt
            comment) — imported lazily so the rest of the demo runs without it.
Command   : python 04_Data_Engineering_Fundamentals/streaming/producer.py --mode kafka --source outbox
            python 04_Data_Engineering_Fundamentals/streaming/consumer.py --mode kafka --group claims-sink
            python 04_Data_Engineering_Fundamentals/streaming/consumer.py --mode kafka --group claims-sink --replay-from earliest
"""
from __future__ import annotations

import json
import os

# Default untuk proses di HOST: compose hanya mem-publish listener HOST di localhost:29092.
# Di dalam jaringan docker (container lain) set env KAFKA_BOOTSTRAP=kafka:9092.
BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "localhost:29092")


def _ck():
    """Import modul confluent_kafka secara lazy agar sisa demo tetap jalan tanpa dependency ini.

    Raises:
        RuntimeError dengan instruksi instalasi bila confluent-kafka belum terpasang.
    """
    try:
        import confluent_kafka  # noqa: F401
        return confluent_kafka
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError("KAFKA mode needs `pip install confluent-kafka` and a running broker "
                           "(docker compose --profile streaming up -d). Use --mode local otherwise.") from exc


class KafkaEventProducer:
    """Producer Kafka idempotent (enable.idempotence, acks=all) dengan key = aggregate_id.

    Key yang sama selalu masuk partition yang sama sehingga urutan per entitas terjaga.
    """
    def __init__(self, topic: str):
        """Buat Producer confluent-kafka ke BOOTSTRAP untuk `topic` (idempotent, acks=all, kompresi zstd)."""
        ck = _ck()
        self.topic = topic
        self.p = ck.Producer({"bootstrap.servers": BOOTSTRAP, "enable.idempotence": True, "acks": "all",
                              "linger.ms": 5, "compression.type": "zstd"})

    def send(self, event: dict) -> None:
        """Kirim satu event secara asynchronous; key = aggregate_id, schema_version dan event_type sebagai header.

        poll(0) memproses callback delivery yang tertunda tanpa memblokir.
        """
        self.p.produce(self.topic, key=str(event["aggregate_id"]), value=json.dumps(event).encode(),
                       headers={"schema_version": str(event["schema_version"]), "event_type": event["event_type"]})
        self.p.poll(0)

    def flush(self) -> None:
        """Tunggu (maks. 30 detik) sampai semua pesan di buffer terkirim ke broker."""
        self.p.flush(30)


class KafkaEventConsumer:
    """Poll → validate → write batch to PostgreSQL (ON CONFLICT DO NOTHING) → commit offsets synchronously."""

    def __init__(self, topic: str, group: str, replay_from: str | None = None):
        """Buat Consumer dengan enable.auto.commit=false dan subscribe ke `topic` untuk consumer group `group`.

        Bila replay_from="earliest", saat partition di-assign offset di-rewind ke awal (replay seluruh topic).
        """
        ck = _ck()
        self.ck, self.topic = ck, topic
        self.c = ck.Consumer({"bootstrap.servers": BOOTSTRAP, "group.id": group, "enable.auto.commit": False,
                              "auto.offset.reset": "earliest", "isolation.level": "read_committed"})
        if replay_from == "earliest":
            def _rewind(consumer, partitions):
                """Callback on_assign: set offset setiap partition ke OFFSET_BEGINNING lalu assign ulang."""
                for tp in partitions:
                    tp.offset = ck.OFFSET_BEGINNING
                consumer.assign(partitions)
            self.c.subscribe([topic], on_assign=_rewind)
        else:
            self.c.subscribe([topic])

    def run(self, handle_batch, batch_size: int = 100, max_batches: int | None = None) -> int:
        """handle_batch(list[(partition, offset, value_bytes)]) must persist durably before returning."""
        n = 0
        while max_batches is None or n < max_batches:
            msgs = self.c.consume(batch_size, timeout=1.0)
            if not msgs:
                continue
            good = [(m.partition(), m.offset(), m.value()) for m in msgs if m.error() is None]
            handle_batch(good)
            self.c.commit(asynchronous=False)   # commit AFTER the DB write => at-least-once
            n += 1
        self.c.close()
        return n
