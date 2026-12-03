# 04_Data_Engineering_Fundamentals (M1)

**Objective**: full load, incremental load dengan watermark, ETL (Python) & ELT (SQL), star schema + marts, batch vs streaming.

| File | Fungsi |
|---|---|
| `step04_full_load.py` | FULL load 19-task pipeline + reconciliation + watermark baru |
| `step05_incremental_load.py` | simulasi aktivitas, incremental composite watermark, `--rerun` idempotency, `--inject` failure, `--strategy overlap` |
| `step16_publish_warehouse.py` | publish/marts/reconcile untuk run tertentu |
| `sql/refresh_data_marts.sql` | **ELT di PostgreSQL**: 3 data marts + business definitions |
| `streaming/` | batch vs streaming, outbox, LOCAL_LOG demo, Kafka/Debezium (tidak dieksekusi) — [streaming/README.md](streaming/README.md) |

Logika inti: `msig_de/etl.py` (extract/raw/transform/cleansing), `msig_de/warehouse.py` (upsert, marts, reconciliation, guarded watermark), `msig_de/pipeline.py`.

```bash
.venv/bin/python 04_Data_Engineering_Fundamentals/step04_full_load.py
.venv/bin/python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --rerun
.venv/bin/python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject fatal:warehouse_publish
.venv/bin/python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --rerun        # safe retry: memproses perubahan yang tertahan
```
**Watermark**: composite `(updated_at, pk) > (last_ts, last_pk)` + upper bound `now() − 5 s`. Timestamp-only gagal pada tie timestamp, late commit, clock skew; alternatif `overlap` (re-read 10 menit + dedup); CDC menghilangkan masalah ini. Watermark hanya di-*propose* saat extract dan **dikomit setelah publish + reconciliation SUCCESS**.
**Expected / evidence**: `15_Execution_Evidence/04_fundamentals/` — full load reconciliation PASS 4/4; incremental idempotent (rerun 0 extracted).
**Common errors**: lihat [../16_Technical_Documentation/troubleshooting.md](../16_Technical_Documentation/troubleshooting.md). Star schema: [../01_Architecture/star_schema.md](../01_Architecture/star_schema.md). Next: `05_AI_Assisted_SQL`.
