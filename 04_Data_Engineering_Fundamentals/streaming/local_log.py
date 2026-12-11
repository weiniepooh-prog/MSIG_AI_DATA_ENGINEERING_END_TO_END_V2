"""local_log.py — LOCAL SUBSTITUTE FOR KAFKA (not Kafka): append-only, partitioned JSONL event log.

Objective : Reproduce the broker concepts needed for training without a Kafka cluster:
            topic → partitions → monotonically increasing offsets; key-based partitioning (same aggregate
            → same partition → per-key ordering); consumers track their own offsets; replay from any offset.
Context   : M1 streaming. Kafka itself is used in KAFKA mode (kafka_client.py, needs a broker).
Input     : events (dict) + key.   Output: files <root>/<topic>/partition-<n>.jsonl, one record per line:
            {"offset": n, "key": "...", "appended_at": iso, "value": <event or raw string>}
Config    : root dir (default 13_Infrastructure/runtime/stream_log), partitions (default 3)
Errors    : corrupt lines are returned as raw strings so the consumer can dead-letter them.
Command   : imported by producer.py / consumer.py
"""
from __future__ import annotations

import json
import os
import zlib
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parents[2] / "13_Infrastructure" / "runtime" / "stream_log"


class LocalLog:
    """Pengganti Kafka lokal: satu topic = folder berisi file JSONL per partition (append-only).

    Offset = nomor baris di file partition; consumer menyimpan offset-nya sendiri sehingga bisa replay.
    """
    def __init__(self, topic: str, root: Path | str = DEFAULT_ROOT, partitions: int = 3):
        """Siapkan folder <root>/<topic> (dibuat bila belum ada) dengan jumlah partition tertentu."""
        self.topic, self.partitions = topic, partitions
        self.dir = Path(root) / topic
        self.dir.mkdir(parents=True, exist_ok=True)

    def _path(self, p: int) -> Path:
        """Kembalikan path file JSONL untuk partition `p`."""
        return self.dir / f"partition-{p}.jsonl"

    def partition_for(self, key: str) -> int:
        """Pilih partition untuk sebuah key memakai hash CRC32 yang stabil.

        Key yang sama selalu ke partition yang sama → urutan per key terjaga (seperti partitioner Kafka).
        """
        return zlib.crc32(str(key).encode()) % self.partitions   # stable hash, like Kafka's key partitioner

    def end_offset(self, p: int) -> int:
        """Hitung offset berikutnya di partition `p` (= jumlah baris file); 0 bila file belum ada."""
        path = self._path(p)
        if not path.exists():
            return 0
        with path.open("rb") as fh:
            return sum(1 for _ in fh)

    def append(self, key: str, value, raw: bool = False) -> tuple[int, int]:
        """Append one record; returns (partition, offset). raw=True writes an un-parseable line (poison demo)."""
        p = self.partition_for(key)
        off = self.end_offset(p)
        rec = {"offset": off, "key": str(key), "appended_at": datetime.now(timezone.utc).isoformat(),
               "value": value}
        line = (value if raw else json.dumps(rec, default=str))
        with self._path(p).open("a", encoding="utf-8") as fh:
            fh.write(line.replace("\n", " ") + "\n")
            fh.flush()
            os.fsync(fh.fileno())
        return p, off

    def read(self, p: int, from_offset: int, max_records: int = 100) -> list[dict]:
        """Baca maksimal `max_records` record dari partition `p` mulai dari offset `from_offset`.

        Offset diambil dari nomor baris (bukan field di record). Baris yang tidak bisa di-parse dikembalikan sebagai
        record dengan `corrupt: True` dan value berupa teks mentah, supaya consumer bisa mengirimnya ke DLQ.
        """
        out = []
        path = self._path(p)
        if not path.exists():
            return out
        with path.open(encoding="utf-8") as fh:
            for i, line in enumerate(fh):
                if i < from_offset:
                    continue
                if len(out) >= max_records:
                    break
                try:
                    rec = json.loads(line)
                    if not isinstance(rec, dict) or "value" not in rec:
                        raise ValueError("not a log record")
                    rec["offset"] = i
                except ValueError:
                    rec = {"offset": i, "key": None, "value": line.rstrip("\n"), "corrupt": True}
                out.append(rec)
        return out
