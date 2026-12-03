# Lab M1 — Data Engineering Fundamentals

**Topik:** data pipeline lifecycle, batch vs streaming, orchestration basics
**Output yang diharapkan:** *Pipeline architecture overview*, yaitu `latihan/m1_arsitektur.md` yang terisi angka dari run Anda
**Waktu:** ±90 menit · **Jalur:** Inti (semua OS)

## Tujuan

Setelah lab ini Anda bisa:
1. menjelaskan lifecycle pipeline: *extract → validate → transform → publish → reconcile → commit*,
2. membuktikan **incremental load idempoten** (rerun tanpa perubahan = 0 baris, warehouse identik),
3. menulis query **composite watermark** yang tidak kehilangan data,
4. membandingkan latensi **batch vs streaming** dengan angka nyata.

## Prasyarat

- `00_Persiapan` selesai, dan `cek_lingkungan.py` menampilkan 🎉.
- Terminal di **root proyek** dan venv **aktif**:
  macOS/Linux `source .venv/bin/activate` · Windows `.venv\Scripts\Activate.ps1`

---

## Langkah 1 — Generate data sintetis (V1, medium)

```bash
python 02_Synthetic_Data/step01_generate_synthetic_data.py --version v1 --size medium
```

Output yang diharapkan (deterministik, angka Anda **sama persis**):
```
v1/medium: total_rows=130760
  customers                          3,316
  policies                           4,200
  premium_payments                  22,727
  claims                            17,191
  ...
```
**Konsep:** data dibuat dengan *seed* tetap, sehingga semua peserta punya data yang sama. Masalah kualitas data
(nilai negatif, duplikat, status tidak valid) **sengaja** disisipkan untuk M3.

## Langkah 2 — Buat database, 5 schema, dan role least-privilege

```bash
python 03_Database_Setup/step02_create_database_schema.py --reset --bench
python 13_Infrastructure/native/create_readonly_logins.py
```

Output yang diharapkan (ringkas):
```
"objects_per_schema": {"governance": 5, "monitoring": 12, "source": 13, "staging": 25, "warehouse": 13},
"roles": ["msig_analyst", "msig_governance_reviewer", "msig_grafana_reader", "msig_metadata_preparer",
          "msig_monitoring_viewer", "msig_publisher", "msig_source_reader", "msig_staging_processor"]
msig_grafana_reader ready (member of msig_monitoring_viewer)
```
**Konsep:** `source` = sistem operasional, `staging` = area kerja per run, `warehouse` = star schema untuk bisnis,
`monitoring` = jejak operasional pipeline, `governance` = audit, model, dan LLM. Pemisahan schema **bukan** batas
keamanan. Batas keamanannya adalah role (M6).

## Langkah 3 — Muat data ke schema `source`

```bash
python 03_Database_Setup/step03_load_source_data.py --version v1 --size medium
```
Diharapkan: `"status": "LOADED"`, `"total_rows": 130760`, `"classified_columns": 117`.

## Langkah 4 — Full load (19 task)

```bash
python 04_Data_Engineering_Fundamentals/step04_full_load.py
```
Waktu ±20 detik. Bagian akhir output yang diharapkan:
```
"status": "SUCCESS",
"reconciliation": [
  {"table_name": "customers", "extracted_count": 3316, "quarantined_count": 10,  "deduplicated_count": 0,   "published_count": 3306,  "status": "PASS"},
  {"table_name": "policies",  "extracted_count": 4200, "quarantined_count": 49,  "deduplicated_count": 0,   "published_count": 4151,  "status": "PASS"},
  {"table_name": "premium_payments", "extracted_count": 22727, "quarantined_count": 335, "deduplicated_count": 113, "published_count": 22279, "status": "PASS"},
  {"table_name": "claims",    "extracted_count": 17191, "quarantined_count": 374, "deduplicated_count": 151, "published_count": 16666, "status": "PASS"}
]
```
**Baca angkanya:** `17.191 = 16.666 published + 374 quarantined + 151 duplikat`. Rekonsiliasi membuktikan tidak ada
baris yang hilang tanpa jejak. Task AI (`anomaly_inference`, `claim_risk_classification`) berstatus
`NO_ACTIVE_MODEL` karena model baru dilatih di M3/M5. **Pipeline tetap jalan tanpa AI**, karena AI bersifat tambahan,
bukan syarat.

## Langkah 5 — Incremental load dan bukti idempotency

```bash
python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --rerun
```
`--simulate 1` mensimulasikan 1 hari bisnis baru di sistem sumber, lalu pipeline berjalan **dua kali**.

Cuplikan output yang diharapkan:
```
"simulated": [{"business_date": "2026-07-01", "new_claims": 39, "claim_updates": 40, "new_payments": 30, ...}],
"before":      {"fact_claim_rows": 16666, ...},
"after":       {"fact_claim_rows": 16705, ...},
"after_rerun": {"fact_claim_rows": 16705, ...},
"rerun_extracted": 0,
"idempotent": true
```
**Konsep:**
- Run pertama mengambil `39 + 40 = 79` baris klaim yang berubah, dan `fact_claim` bertambah 39 (update tidak menambah baris).
- Rerun tanpa perubahan: 0 baris, warehouse identik. Ini yang disebut **idempoten**: aman dijalankan ulang kapan pun.
- Watermark baru di-*commit* **setelah** publish dan rekonsiliasi sukses (lihat `msig_de/warehouse.py › commit_watermark`).

## Langkah 6 — Batch vs streaming

```bash
python 04_Data_Engineering_Fundamentals/streaming/run_streaming_demo.py
```
Demo memakai *event log* lokal (pengganti Kafka): 3 partisi, consumer di-*crash* di tengah jalan, lalu di-restart dan
di-*replay*. Cuplikan output:
```
"crash": {"error": "crash after 40 records (offsets NOT committed)", ...},
"restart_after_crash": {"read": 179, "inserted": 134, "duplicates_skipped": 43, "dead_lettered": 2, ...},
"replay_from_earliest": {"read": 179, "inserted": 0, "duplicates_skipped": 177, ...},
"streaming_latency": {"latency_ms_p50": 28.7, "latency_ms_p95": 56.1, ...},
"batch_freshness": {"worst_case_freshness_daily_s": 86401.2, ...},
"checks": {"no_loss": true, "no_duplicates_after_restart": true, "replay_idempotent": true, ...}
```
**Bandingkan:** streaming ±30 ms, batch harian hingga ±24 jam. Streaming lebih segar, tetapi lebih rumit: perlu
offset, dedup, dan *dead-letter queue*.

---

## Latihan M1.4 — Composite watermark (copas)

File: `17_Praktikum/M1_Fundamentals/latihan/m1_watermark.py`

Query naif `WHERE updated_at > :wm_ts` punya 2 bug. Pertama, baris yang `updated_at`-nya **sama persis** dengan
watermark (banyak baris di-update pada detik yang sama) **hilang selamanya**. Kedua, tidak ada batas atas, sehingga
snapshot tidak konsisten. Coba perbaiki sendiri 10 menit, lalu cek:

```bash
python 17_Praktikum/cek.py M1
```
Sebelum diperbaiki, pemeriksa menampilkan:
```
❌ Latihan M1.4: tidak ada baris hilang (ties) — 1 baris hilang
❌ Latihan M1.4: tidak melewati batas atas :upper — 1723 baris di luar rentang
```

<details><summary>▶ Kode untuk ditempel (ganti isi fungsi <code>query_incremental</code>)</summary>

```python
def query_incremental(table: str, pk: str) -> str:
    # (updated_at, pk) > (:wm_ts, :wm_pk) = row-value comparison:
    #   updated_at > wm_ts, ATAU updated_at = wm_ts DAN pk > wm_pk  → ties tidak hilang, tidak dobel.
    # updated_at <= :upper → snapshot tetap walau source terus berubah selama extract.
    # ORDER BY updated_at, pk → urutan deterministik; baris terakhir = watermark baru.
    return f"""
        SELECT *
        FROM source.{table}
        WHERE (updated_at, {pk}) > (:wm_ts, :wm_pk)
          AND updated_at <= :upper
        ORDER BY updated_at, {pk}
    """
```
</details>

Setelah ditempel:
```
✅ Latihan M1.4: tidak ada baris hilang (ties) — 0 baris hilang
✅ Latihan M1.4: tidak melewati batas atas :upper — 0 baris di luar rentang
✅ Latihan M1.4: tidak ada duplikat & urutan stabil — urutan sama persis
```
Bandingkan dengan kode produksi di `msig_de/etl.py` (fungsi `extract`, strategi `composite`): logikanya sama.

## Latihan M1.5 — Pipeline architecture overview (output modul)

Isi `latihan/m1_arsitektur.md` dengan angka dari Langkah 4–6, lalu hapus semua kata `TODO`.
Cek: `python 17_Praktikum/cek.py M1`. Hasil akhir yang diharapkan: **semua ✅**.

## Diskusi

1. Di mana posisi **orkestrator** (Airflow) dalam lifecycle ini? Apa yang dikerjakannya dan apa yang **tidak**?
2. Apa yang terjadi jika watermark di-commit **sebelum** publish lalu publish gagal? (Jawabannya dibuktikan di M4.)
3. Untuk klaim asuransi, data mana yang butuh streaming dan mana yang cukup batch harian?

## Troubleshooting

| Gejala | Solusi |
|---|---|
| `SCHEMA_DRIFT` saat load (exit 2) | Anda memuat versi data berbeda. Ulangi Langkah 1–3 dengan `--version v1` |
| `permission denied to create database` | user di `.env` harus boleh `CREATEDB` (pakai `postgres`) |
| Ingin mulai dari nol | ulangi Langkah 2 (`--reset` menghapus 5 schema proyek), lalu Langkah 3–4 |
