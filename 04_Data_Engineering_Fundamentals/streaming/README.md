# Streaming & CDC Demo (M1 — Batch vs Streaming)

Semua data **SINTETIS**. Folder ini menunjukkan perbedaan **batch**, **micro-batch**, **streaming** dan **CDC**
dengan kode yang bisa dijalankan. Kafka dan Debezium **tidak ter-install** di mesin build, maka:

- **LOCAL_LOG mode** — *local substitute for Kafka, not Kafka*: append-only partitioned JSONL log dengan offset.
  **Dijalankan** dan menghasilkan evidence.
- **KAFKA mode** dan **Debezium CDC** — kode lengkap, tetapi `BLOCKED_BY_INFRASTRUCTURE`. Bisa dijalankan dengan
  `13_Infrastructure/docker` profile `streaming` / `cdc`.

## Komponen

| File | Isi |
|---|---|
| `event_contract.py` | Event envelope JSON Schema (`event_id`, `event_type`, `event_timestamp`, `aggregate_type/aggregate_id`, `schema_version` 1–2, `payload`, `source`) + `validate_event()` |
| `local_log.py` | Broker lokal: topic → partition (hash key = `aggregate_id`, jadi urutan per entity terjaga) → offset; read/replay dari offset mana pun |
| `producer.py` | Synthetic producer + **transactional outbox relay** (`source.outbox_events` hanya dibaca; progress relay disimpan di `staging.stream_outbox_relay_progress`) |
| `consumer.py` | Idempotent consumer: validate → `INSERT … ON CONFLICT (event_id) DO NOTHING` → commit offset **setelah** write; DLQ untuk poison/invalid; `seek()` untuk replay |
| `kafka_client.py` | KAFKA mode: idempotent producer (`enable.idempotence`, `acks=all`), consumer dengan `enable.auto.commit=false` dan commit setelah DB write |
| `run_streaming_demo.py` | Skenario lengkap + invariant checks + latency + perbandingan dengan batch |
| `cdc/` | Debezium PostgreSQL connector (`pgoutput`), `register_connector.sh`, parser envelope (`op` c/u/d/r, `before`/`after`, `source.lsn/txId/ts_ms`), sample messages |
| `sql/01_stream_tables.sql` | `staging.stream_claim_events` (UNIQUE `event_id`), `staging.stream_consumer_offsets`, `staging.stream_outbox_relay_progress` |

## Dual-write problem dan transactional outbox

Jika aplikasi menulis claim ke PostgreSQL **lalu** publish ke Kafka dalam dua langkah terpisah, crash di antara
keduanya membuat DB dan stream tidak konsisten (event hilang, atau event "phantom" untuk transaksi yang di-rollback).

**Outbox**: business row + outbox row ditulis dalam **satu transaksi** DB. `msig_de/simulator.py` melakukan ini ke
`source.outbox_events`. Relay kemudian membaca outbox yang sudah committed dan mem-publish-nya. Jika relay crash,
ia melanjutkan dari progress marker (at-least-once), dan consumer melakukan dedup berdasarkan `event_id`.

## Delivery semantics

- **At-least-once**: offset di-commit *setelah* insert. Crash di antara keduanya menyebabkan redelivery.
- **Idempotent sink**: `UNIQUE(event_id)` + `ON CONFLICT DO NOTHING`. Redelivery dan producer retry tidak
  menghasilkan duplikat. Hasilnya **effectively-once** di sink.
- **Exactly-once** end-to-end membutuhkan transaksi atomik antara offset dan sink (misalnya offset disimpan di DB
  yang sama dalam satu transaksi, atau Kafka transactions + `read_committed`). Biayanya kompleksitas lebih tinggi.
- **Ordering** hanya dijamin **per partition** (per key). Urutan global antar partition tidak dijamin.
- **Poison message** dipindah ke DLQ supaya partition tidak macet. DLQ ditulis ulang setiap pass, termasuk saat replay.

## Hasil eksekusi (genuine — `15_Execution_Evidence/04_streaming/streaming_demo_results.json`)

| Langkah | Hasil terukur |
|---|---|
| Outbox relay | 682 event (3 call: 500 + 182 + 0, terkuras). Resume tanpa re-relay: 682 `event_id` unik di sink |
| Produce | +60 synthetic v1, +5 schema v2, +1 invalid, +1 poison, +3 duplicate retry |
| Crash setelah 40 record | 40 row tersimpan, offset **tidak** ter-commit (semua partition = 0) |
| Restart | 707 insert, **43 duplicate di-skip** (40 redelivery + 3 producer retry), 2 masuk DLQ; total **747 = expected** (no loss, no duplicates) |
| Replay dari earliest | 0 insert, 750 duplicate di-skip; row tetap 747 (idempotent) |
| Schema v2 | 5 event v2 diterima (backward compatible) |
| Latency streaming (100 event @25/s, poll 50 ms) | **p50 ≈ 31 ms, p95 ≈ 56 ms, max ≈ 69 ms** |
| Outbox relay lag | p50 ≈ 39 s, max ≈ 46 min. Ini mencerminkan **jadwal relay**, bukan kecepatan broker |
| Batch pipeline (read-only `monitoring.pipeline_runs`) | durasi incremental run p50 ≈ 2.5 s, tetapi freshness ≈ interval jadwal + durasi (hourly ≈ 3 600 s, daily ≈ 86 400 s) |

Angka di atas berasal dari satu run di mesin build. Nilai bisa berbeda di run lain karena outbox terus bertambah
saat simulator berjalan.

## Perbandingan

| Aspek | Batch (Airflow) | Micro-batch | Streaming (Kafka) | CDC (Debezium) |
|---|---|---|---|---|
| Latency / freshness | menit–jam (interval jadwal) | detik–menit | milidetik–detik | detik (dari WAL) |
| Deteksi perubahan | watermark `updated_at` (+ composite PK, safety lag) | sama | event eksplisit dari aplikasi / outbox | semua commit, termasuk **DELETE** dan before-image |
| Kompleksitas | rendah | sedang | tinggi (broker, offset, schema evolution) | tinggi (replication slot, `wal_level=logical`, Connect) |
| Recovery / replay | rerun DAG + watermark yang belum commit | sama | seek offset / replay dari earliest | re-snapshot / replay topic; slot menahan WAL |
| Ordering | per run | per batch | per partition/key | per tabel/key (urutan LSN) |
| Semantics | idempotent upsert per run | idempotent | at-least-once + idempotent sink | at-least-once + idempotent (LSN guard) |

**Airflow is not a streaming engine.** Airflow meng-orkestrasi batch/micro-batch (jadwal, retry, dependency).
Event processing kontinu dijalankan oleh consumer/stream processor (Kafka consumer, Flink, Spark Structured
Streaming). Airflow boleh memonitor atau mengelolanya, bukan menjalankannya per event.

**CDC** hanya untuk environment yang **authorized**. `wal_level=logical` butuh restart server, jadi konfigurasi
PostgreSQL bersama/produksi tidak diubah di sini. Profile Docker `cdc` memakai container `postgres-cdc` khusus.
`REPLICA IDENTITY FULL` diperlukan untuk before-image lengkap saat UPDATE/DELETE. Replication slot yang ditinggalkan
akan menahan WAL, jadi slot harus di-drop setelah demo.

## Perintah (dari project root, VS Code terminal)

```bash
.venv/bin/python 04_Data_Engineering_Fundamentals/streaming/run_streaming_demo.py            # demo lengkap + evidence
.venv/bin/python 04_Data_Engineering_Fundamentals/streaming/producer.py --source outbox        # relay outbox → log
.venv/bin/python 04_Data_Engineering_Fundamentals/streaming/producer.py --source synthetic --count 50 --schema-version 2
.venv/bin/python 04_Data_Engineering_Fundamentals/streaming/consumer.py --group claims-sink
.venv/bin/python 04_Data_Engineering_Fundamentals/streaming/consumer.py --group claims-sink --replay-from earliest
.venv/bin/python 04_Data_Engineering_Fundamentals/streaming/cdc/debezium_consumer.py --samples
.venv/bin/python -m pytest 14_Testing/tests/test_streaming_local_log.py 14_Testing/tests/test_streaming_debezium_parser.py -q
# KAFKA / CDC (butuh Docker):
docker compose --env-file .env -f 13_Infrastructure/docker/docker-compose.yml --profile streaming up -d
KAFKA_BOOTSTRAP=localhost:29092 .venv/bin/python 04_Data_Engineering_Fundamentals/streaming/producer.py --mode kafka --source outbox
docker compose --env-file .env -f 13_Infrastructure/docker/docker-compose.yml --profile cdc up -d
bash 04_Data_Engineering_Fundamentals/streaming/cdc/register_connector.sh
```

Output: `13_Infrastructure/runtime/stream_log/<topic>/partition-*.jsonl`, DLQ `<topic>.dlq.jsonl`, tabel
`staging.stream_*`, evidence di `15_Execution_Evidence/04_streaming/`.

Common errors:
- `relation staging.stream_claim_events does not exist` — jalankan consumer/demo sekali; `ensure_tables` membuat tabelnya.
- `KAFKA mode needs confluent-kafka` — pakai `--mode local`, atau install dependency opsional dan jalankan broker.

## Status

| Komponen | Status |
|---|---|
| Event contract + validation | IMPLEMENTED_AND_TESTED |
| LOCAL_LOG producer/consumer, crash/restart, replay, dedup, DLQ, schema v2 | IMPLEMENTED_AND_EXECUTED + IMPLEMENTED_AND_TESTED |
| Transactional outbox relay (read-only source) | IMPLEMENTED_AND_EXECUTED |
| Latency vs batch freshness | IMPLEMENTED_AND_EXECUTED |
| KAFKA mode producer/consumer (`kafka_client.py`, `consumer.run_kafka`) | SYNTAX_CHECKED_ONLY — BLOCKED_BY_INFRASTRUCTURE |
| Debezium connector config + register script | SYNTAX_CHECKED_ONLY — BLOCKED_BY_INFRASTRUCTURE |
| Debezium envelope parser / apply (sample messages) | IMPLEMENTED_AND_TESTED (hand-written samples, bukan live connector) |
| Docker Compose profiles | SYNTAX_CHECKED_ONLY (static tests) — BLOCKED_BY_INFRASTRUCTURE |
