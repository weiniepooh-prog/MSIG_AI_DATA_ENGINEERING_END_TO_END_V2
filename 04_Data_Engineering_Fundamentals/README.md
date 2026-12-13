# 04 — Data Engineering Fundamentals (Modul M1)

> Semua data **SINTETIS** untuk training.

## Tujuan
Mempraktikkan inti data engineering: **full load**, **incremental load dengan watermark**, ETL (Python) & ELT (SQL),
publish ke **star schema + data marts**, reconciliation, serta perbandingan **batch vs streaming**. Ini fondasi yang
dipakai semua modul berikutnya — DQ (M3), monitoring (M4), dan AI (M5) berjalan di atas pipeline yang sama.

## Prasyarat
- PostgreSQL hidup dan `.env` terisi (lihat [../03_Database_Setup/README.md](../03_Database_Setup/README.md)).
- **step02 dan step03 sudah dijalankan**: schema sudah dibuat dan `source.*` terisi (mis. V1 medium).
- Untuk incremental (step05): **full load (step04) sudah SUCCESS minimal sekali** sehingga sudah ada watermark yang di-commit.

Urutan bootstrap: step01 → step02 → step03 → **step04** (folder ini) → step11 (`06_...`) → step13 (`08_AI_Integration`).
step05 dan step16 dijalankan kemudian, sesuai kebutuhan latihan.

## Isi folder

| File | Fungsi |
|---|---|
| `step04_full_load.py` | FULL load 19-task pipeline + reconciliation + watermark baru |
| `step05_incremental_load.py` | simulasi aktivitas, incremental composite watermark, `--rerun` idempotency, `--inject` failure, `--strategy overlap` |
| `step16_publish_warehouse.py` | jalankan ulang **hanya** tahap publish (`warehouse_publish` → `refresh_data_marts` → `reconciliation`) untuk satu run |
| `sql/refresh_data_marts.sql` | **ELT di PostgreSQL**: 3 data marts (`mart_claims_monthly`, `mart_premium_collection_monthly`, `mart_policy_performance`) + business definitions |
| `streaming/` | batch vs streaming, outbox, LOCAL_LOG demo, Kafka/Debezium (tidak dieksekusi) — [streaming/README.md](streaming/README.md) |

Logika inti (dipakai bersama oleh script di sini, Airflow, dan aplikasi): `msig_de/etl.py` (extract/raw/transform/cleansing),
`msig_de/warehouse.py` (upsert, marts, reconciliation, guarded watermark), `msig_de/pipeline.py` (19 task).

19 task pipeline (urut): `initialize` → `source_availability` → `incremental_extract` → `schema_validation` →
`raw_staging` → `transform` → `profile` → `great_expectations` → `batch_metrics` → `anomaly_inference` →
`quality_gate` → `claim_risk_classification` → `enrich` → `warehouse_publish` → `refresh_data_marts` →
`reconciliation` → `commit_watermark` → `update_metrics` → `finalize`.

## Cara menjalankan
Dari root proyek.

**1) Full load (step04)** — dijalankan manual / `make full`; juga bagian dari `make bootstrap`.
```bash
.venv/bin/python 04_Data_Engineering_Fundamentals/step04_full_load.py      # = make full
```
Tidak ada argumen CLI. Mode FULL mengabaikan watermark lama, lalu meng-commit watermark baru setelah reconciliation.

**2) Incremental load (step05)** — dijalankan manual / `make incremental`.
```bash
.venv/bin/python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --rerun      # = make incremental
.venv/bin/python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject fatal:warehouse_publish
.venv/bin/python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --rerun        # safe retry: memproses perubahan yang tertahan
```
Argumen step05:

| Flag | Arti |
|---|---|
| `--simulate N` | simulasikan N hari bisnis aktivitas di `source` dulu (menulis source + outbox secara atomik) |
| `--rerun` | jalankan sekali lagi tanpa perubahan baru → bukti idempotency (0 baris di-extract) |
| `--inject transient:TASK` / `fatal:TASK` | injeksi kegagalan pipeline pada task tertentu (latihan retry/incident) |
| `--inject-source dq_failure\|volume_spike\|missing_batch\|duplicate_surge\|late_batch` | injeksi masalah di data source |
| `--strategy composite\|overlap` | strategi watermark (default dari `config.yaml › pipeline.watermark_strategy`) |

**3) Publish ulang ke warehouse (step16)** — **biasanya tidak perlu dijalankan**: step04/step05 (dan DAG Airflow)
sudah menjalankan publish secara otomatis sebagai task ke-14 s/d 16. Gunakan step16 untuk **debug atau re-publish**
satu run tertentu, mis. setelah memperbaiki SQL mart, atau untuk mendemokan tahap publikasi secara terpisah.
```bash
.venv/bin/python 04_Data_Engineering_Fundamentals/step16_publish_warehouse.py --run-id <RUN_ID>
.venv/bin/python 04_Data_Engineering_Fundamentals/step16_publish_warehouse.py      # tanpa --run-id = run terbaru di monitoring.pipeline_runs
```
Yang dilakukan: gate check → upsert idempotent dalam **satu transaksi** (role `msig_publisher`, tanpa akses source)
→ refresh marts (ELT) → reconciliation. Catatan:
- Publish **ditolak** (`QualityGateBlocked`) bila keputusan gate run tersebut bukan `PASS`/`PASS_WITH_WARNINGS`.
  Keputusan gate dibaca dari folder run di `13_Infrastructure/runtime/runs/`; jika folder itu sudah dihapus
  (`make clean-runtime`), publish juga ditolak.
- Run yang dibuat dengan `--inject fatal:warehouse_publish` akan gagal lagi di step16 (injeksi tersimpan per run).
- step16 **tidak** meng-commit watermark — untuk memproses ulang perubahan yang tertahan, gunakan `step05 --rerun`.
- `<RUN_ID>` berformat seperti `full_20261211T072545_5d8fbd` / `inc_20261211T072601_689828`
  (lihat `monitoring.pipeline_runs` atau nama file evidence).

**4) Streaming demo** — lihat [streaming/README.md](streaming/README.md) (`make streaming`).

### Watermark
Composite `(updated_at, pk) > (last_ts, last_pk)` + upper bound `now() − 5 s`. Timestamp-only gagal pada tie
timestamp, late commit, clock skew; alternatif `overlap` (re-read 10 menit + dedup); CDC menghilangkan masalah ini.
Watermark hanya di-*propose* saat extract dan **dikomit setelah publish + reconciliation SUCCESS**.
Jika run gagal, watermark tidak di-commit → run berikutnya meng-extract ulang perubahan yang sama (safe retry).

## Output yang diharapkan
- Tabel: `staging.raw_*`, `staging.stg_*`, `warehouse.*` (star schema + `mart_*`), `monitoring.*`
  (pipeline_runs, task_runs, metrics, reconciliation, watermarks).
- Evidence: `15_Execution_Evidence/04_fundamentals/full_load_<run_id>.json` dan `incremental_<run_id>.json`.
- Log: `13_Infrastructure/runtime/logs/pipeline.jsonl`.
- Full load: reconciliation **PASS 4/4** (customers, policies, premium_payments, claims). Contoh baris:
  ```text
  claims  extracted 17038  quarantined 532  deduplicated 213  published 16293  difference 0  PASS
  ```
- Incremental: idempotent (rerun **0 extracted**).
- Exit code step04: `0` bila SUCCESS, `3` bila gagal (incident + diagnosis + human review dibuat).
  step05 selalu keluar dengan exit 0 — cek field `status` di JSON yang dicetak / file evidence.
- step16: mencetak JSON hasil tiga task (`warehouse_publish`, `refresh_data_marts`, `reconciliation`).

## Istilah penting
- **Full load** — memuat ulang seluruh data source; dipakai untuk load awal atau rebuild.
- **Incremental load** — hanya memproses perubahan sejak watermark terakhir yang di-commit.
- **Watermark / checkpoint** — penanda posisi terakhir yang sudah diproses (`monitoring.watermarks`).
- **Composite watermark** — watermark gabungan `(updated_at, pk)` agar baris dengan timestamp sama tidak terlewat.
- **Idempotent** — dijalankan berkali-kali hasilnya sama (upsert, bukan insert buta).
- **ETL vs ELT** — transform di Python sebelum load (ETL) vs transform di dalam database dengan SQL (ELT, contoh: marts).
- **Publish** — memindahkan baris yang lolos gate dari staging ke `warehouse`.
- **Reconciliation** — cek per tabel bahwa `published = staged − quarantined − deduplicated` (difference 0) dan total amount cocok.
- **Quality gate** — keputusan PASS / PASS_WITH_WARNINGS / FAIL dari aturan DQ; FAIL memblokir publish.
- **Late-arriving data** — baris yang muncul belakangan dengan timestamp lama; ditangani strategi watermark.

## Troubleshooting
| Gejala | Solusi |
|---|---|
| `Refusing to commit watermark` | publish/reconciliation run tsb. belum SUCCESS — perbaiki penyebab, jalankan run baru (watermark lama tetap) |
| `QualityGateBlocked` saat step16 | gate run tersebut FAIL atau folder run sudah dihapus — jalankan run baru (step05) |
| Gate FAIL berulang | cacat data di source belum diperbaiki; lihat `staging.quarantine`, perbaiki upstream lalu rerun |
| Hasil aneh saat dua pipeline jalan bersamaan | jangan jalankan Python runner dan DAG Airflow bersamaan pada DB yang sama |

Lebih lengkap: [../16_Technical_Documentation/troubleshooting.md](../16_Technical_Documentation/troubleshooting.md).
Star schema: [../01_Architecture/star_schema.md](../01_Architecture/star_schema.md).

## Selanjutnya → `05_AI_Assisted_SQL`
Catatan urutan bootstrap: setelah step04, `make bootstrap` lanjut ke step11 (`06_Data_Quality_Anomaly_Detection`)
dan step13 (`08_AI_Integration`) untuk melatih model; folder 05 bisa dipelajari setelahnya.
