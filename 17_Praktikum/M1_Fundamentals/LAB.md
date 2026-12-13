# M1 — Data Engineering Fundamentals
[← Panduan utama](../README.md) · [← Persiapan](../00_Persiapan/PERSIAPAN.md) · [Modul berikutnya →](../M2_AI_Assisted_SQL/LAB.md)

> **Estimasi waktu:** ±90 menit · **Tingkat kesulitan:** Dasar · **Prerequisite:** [Persiapan](../00_Persiapan/PERSIAPAN.md) selesai · **Hasil akhir:** *Pipeline architecture overview* (`latihan/m1_arsitektur.md`) terisi angka dari run Anda

## 1. Gambaran Umum

Di modul ini Anda membangun pipeline data asuransi dari nol: generate data sintetis, membuat database, memuat
sistem sumber, lalu menjalankan full load, incremental load, dan demo streaming. Business problem-nya: tim klaim
butuh warehouse yang selalu benar, tanpa baris hilang atau dobel, walaupun pipeline dijalankan ulang. Semua modul
berikutnya (M2–M7) memakai warehouse yang Anda hasilkan di sini.

## 2. Tujuan Pembelajaran

Setelah modul ini Anda bisa:

1. menjelaskan lifecycle Data Pipeline: extract → validate → transform → publish → reconcile → commit watermark;
2. membuktikan incremental load idempoten (rerun tanpa perubahan = 0 baris, warehouse identik);
3. menulis query composite Watermark yang tidak kehilangan data;
4. membandingkan latensi batch vs streaming dengan angka nyata.

## 3. Konsep Dasar

- **Data Pipeline**: rangkaian Task otomatis yang memindahkan data dari sistem sumber ke warehouse. Di proyek ini
  ada 19 Task, urutannya di `msig_de/pipeline.py` (`MAIN_TASKS`).
- **Schema**: `source` = sistem operasional (simulasi), `staging` = area kerja per run, `warehouse` = star schema
  untuk bisnis, `monitoring` = jejak operasional pipeline, `governance` = audit, model, dan LLM. Pemisahan schema
  bukan batas keamanan; batas keamanannya adalah role (dibahas di M6).
- **Full load vs incremental load**: full load membaca semua baris; incremental hanya membaca baris yang berubah
  sejak posisi terakhir.
- **Watermark**: penanda posisi terakhir yang sudah diproses, disimpan di `monitoring.watermarks` sebagai pasangan
  `(last_updated_at, last_pk)`. Watermark baru di-commit hanya setelah publish dan rekonsiliasi sukses.
- **Idempotency**: menjalankan ulang pipeline tanpa perubahan data menghasilkan warehouse yang sama persis.
- **Rekonsiliasi**: bukti bahwa `extracted = published + quarantined + duplicates`, jadi tidak ada baris hilang
  tanpa jejak.
- **Streaming**: data diproses per event begitu datang. Demo di proyek ini memakai event log lokal (pengganti
  Kafka) dengan offset, deduplikasi, dan dead-letter queue (antrean untuk event yang tidak bisa diproses).

## 4. Posisi dalam End-to-End Pipeline

```mermaid
flowchart LR
    G[Generate data<br/>02_Synthetic_Data] --> S[(source)]
    S -->|incremental_extract<br/>watermark| ST[(staging)]
    ST --> Q{quality_gate}
    Q -->|PASS| W[(warehouse)]
    Q -->|FAIL| QR[(staging.quarantine)]
    W --> R[reconciliation]
    R --> WM[(monitoring.watermarks)]
    S -.->|outbox events| SM[streaming demo]
    classDef m1 fill:#dbeafe,stroke:#1d4ed8;
    class G,S,ST,W,R,WM,SM m1;
```

Komponen biru adalah yang Anda jalankan di M1. Quality gate dan AI dibahas di M3 dan M5.

## 5. Prerequisite

- [ ] [Persiapan](../00_Persiapan/PERSIAPAN.md) selesai dan `cek_lingkungan.py` menampilkan "Laptop siap".
- [ ] Terminal berada di **root proyek** dan venv **aktif** (macOS/Linux `source .venv/bin/activate`,
      Windows `.venv\Scripts\Activate.ps1`).

```bash
python 17_Praktikum/00_Persiapan/cek_lingkungan.py
```

## 6. Daftar File yang Digunakan

| File | Fungsi | Tindakan peserta |
|---|---|---|
| [step01_generate_synthetic_data.py](../../02_Synthetic_Data/step01_generate_synthetic_data.py) | Generate CSV data sintetis | RUN |
| [step02_create_database_schema.py](../../03_Database_Setup/step02_create_database_schema.py) | Buat 5 schema + role | RUN |
| [create_readonly_logins.py](../../13_Infrastructure/native/create_readonly_logins.py) | Buat login Grafana read-only | RUN |
| [step03_load_source_data.py](../../03_Database_Setup/step03_load_source_data.py) | Muat CSV ke schema `source` | RUN |
| [step04_full_load.py](../../04_Data_Engineering_Fundamentals/step04_full_load.py) | Full load 19 Task | RUN, OBSERVE |
| [step05_incremental_load.py](../../04_Data_Engineering_Fundamentals/step05_incremental_load.py) | Simulasi + incremental + rerun | RUN, OBSERVE |
| [run_streaming_demo.py](../../04_Data_Engineering_Fundamentals/streaming/run_streaming_demo.py) | Demo streaming | RUN, OBSERVE |
| [msig_de/etl.py](../../msig_de/etl.py) | Logika `extract` (composite watermark) | REFERENCE, DO NOT EDIT |
| [latihan/m1_watermark.py](latihan/m1_watermark.py) | Latihan M1.4 | EDIT |
| [latihan/m1_arsitektur.md](latihan/m1_arsitektur.md) | Lembar kerja M1.5 | EDIT |
| [cek.py](../cek.py) | Pemeriksa otomatis | VALIDATE, DO NOT EDIT |

## 7. Urutan Latihan

| Exercise ID | Judul | Aktivitas | Estimasi |
|---|---|---|---|
| M1.1 | Siapkan data dan database | RUN | 20 menit |
| M1.2 | Full load dan rekonsiliasi | RUN, OBSERVE | 10 menit |
| M1.3 | Incremental, idempotency, dan streaming | RUN, OBSERVE | 20 menit |
| M1.4 | Composite watermark | EDIT, VALIDATE | 20 menit |
| M1.5 | Pipeline architecture overview | EDIT, VALIDATE | 20 menit |


---

### M1.1 — Siapkan data dan database

#### A. Tujuan
Menghasilkan data sintetis V1 medium, membuat database `msig_ai_de` dengan 5 schema dan role Least Privilege
(setiap role hanya diberi hak minimum yang dibutuhkan), lalu memuat sistem sumber.

#### B. Business Scenario
Sebelum ada pipeline, perusahaan butuh "sistem operasional" berisi nasabah, polis, premi, dan klaim. Kita
memakainya dalam bentuk sintetis agar aman dari data pribadi nyata.

#### C. Informasi Pengerjaan

| Item | Nilai |
|---|---|
| Estimasi waktu | 20 menit |
| Jenis aktivitas | RUN |
| Working directory | root proyek |
| File yang dibuka | — |
| File yang diedit | — |
| File yang dijalankan | `step01`, `step02`, `create_readonly_logins.py`, `step03` |
| Database impact | DDL + Write |
| Required service | PostgreSQL |
| Expected result | `source.*` terisi 130.760 baris (V1 medium) |

#### D. Kondisi Awal
Laptop baru selesai Persiapan; database `msig_ai_de` belum ada atau boleh dikosongkan.

#### E. Langkah Pengerjaan

##### Langkah 1 — Buka file
Tidak ada file yang diedit. Baca docstring di awal `step02` dan `step03` untuk melihat apa yang dibuat.

##### Langkah 2 — Pahami code yang tersedia
`step01` membuat CSV dengan seed tetap, jadi semua peserta punya data yang sama. Masalah kualitas data (nilai
negatif, duplikat, status tidak valid) sengaja disisipkan untuk M3. `step03` memeriksa kontrak schema setiap CSV,
lalu TRUNCATE dan COPY ke `source`, dan mendaftarkan klasifikasi kolom untuk governance.

##### Langkah 3 — Lengkapi latihan
Tidak ada kode yang dilengkapi.

##### Langkah 4 — Jalankan program

Generate data (hanya menulis CSV ke `02_Synthetic_Data/output/`):

```bash
python 02_Synthetic_Data/step01_generate_synthetic_data.py --version v1 --size medium
```

> **Perhatian:** perintah berikut menghapus dan membuat ulang 5 schema proyek (`--reset`), membuat database
> benchmark (`--bench`), membuat role, lalu mengosongkan (TRUNCATE) dan mengisi ulang schema `source`. Jalankan
> **sekali** di awal kursus. Menjalankannya ulang setelah modul lain menghapus hasil kerja M1–M7.

```bash
python 03_Database_Setup/step02_create_database_schema.py --reset --bench
python 13_Infrastructure/native/create_readonly_logins.py
python 03_Database_Setup/step03_load_source_data.py --version v1 --size medium
```

##### Langkah 5 — Amati hasil

> **Expected output:** `step01` (deterministik, angka Anda sama persis):

```text
v1/medium: total_rows=130760
  customers                          3,316
  policies                           4,200
  premium_payments                  22,727
  claims                            17,191
  ...
```

> **Expected output:** `step02` dan `create_readonly_logins.py` (ringkas):

```text
"objects_per_schema": {"governance": 5, "monitoring": 12, "source": 13, "staging": 25, "warehouse": 13},
"roles": ["msig_analyst", "msig_governance_reviewer", "msig_grafana_reader", "msig_metadata_preparer",
          "msig_monitoring_viewer", "msig_publisher", "msig_source_reader", "msig_staging_processor"]
msig_grafana_reader ready (member of msig_monitoring_viewer)
```

> **Expected output:** `step03` mencetak JSON dengan `"status": "LOADED"`, `"total_rows": 130760`,
> `"classified_columns": 117`.

##### Langkah 6 — Interpretasikan hasil
Ada 7 role NOLOGIN untuk kode pipeline dan 1 login read-only untuk Grafana. Kode pipeline berpindah role dengan
`SET LOCAL ROLE` (lihat `msig_de/db.py`, `role_session`), sehingga setiap Task hanya punya hak yang dibutuhkan.

##### Langkah 7 — Validasi hasil

```bash
python 17_Praktikum/cek.py M1
```

PASS untuk baris "Data source dimuat — source.claims = ... baris". Baris lain masih FAIL karena exercise
berikutnya belum dikerjakan.

##### Langkah 8 — Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| `permission denied to create database` | user `.env` tidak boleh CREATEDB | `cek_lingkungan.py` | pakai user `postgres` di `.env` |
| `SCHEMA_DRIFT`, exit code 2 | CSV versi lain (mis. V3) | lihat `--version` yang dipakai | ulangi `step01` dan `step03` dengan `--version v1` |
| `Required environment variable GRAFANA_PG_PASSWORD is not set` | variabel `.env` kosong | buka `.env` | isi sesuai Persiapan Langkah 4 |

##### Langkah 9 — Pertanyaan Pemahaman
1. Mengapa data dibuat dengan seed tetap?
2. Mengapa pemisahan schema saja tidak cukup sebagai batas keamanan?

##### Langkah 10 — Completion Checklist
- [ ] `step01`, `step02`, `create_readonly_logins.py`, `step03` selesai tanpa error.
- [ ] `cek.py M1` lulus "Data source dimuat".

##### Langkah 11 — Lanjutkan ke Exercise Berikutnya
Lanjut ke M1.2.

---

### M1.2 — Full load dan rekonsiliasi

#### A. Tujuan
Menjalankan 19 Task pipeline mode FULL dan membaca hasil rekonsiliasinya.

#### B. Business Scenario
Warehouse pertama kali diisi (atau dibangun ulang). Manajer klaim harus yakin setiap klaim di sistem sumber
tercatat: masuk warehouse, di-quarantine, atau digabung sebagai duplikat.

#### C. Informasi Pengerjaan

| Item | Nilai |
|---|---|
| Estimasi waktu | 10 menit |
| Jenis aktivitas | RUN, OBSERVE |
| Working directory | root proyek |
| File yang dibuka | `step04_full_load.py` (docstring) |
| File yang diedit | — |
| File yang dijalankan | `04_Data_Engineering_Fundamentals/step04_full_load.py` |
| Database impact | Write (`staging`, `warehouse`, `monitoring`) |
| Required service | PostgreSQL |
| Expected result | `"status": "SUCCESS"`, semua tabel rekonsiliasi PASS |

#### D. Kondisi Awal
M1.1 selesai.

#### E. Langkah Pengerjaan

##### Langkah 1 — Buka file
Tidak ada file yang diedit. Buka `step04_full_load.py`; logikanya memanggil `run_pipeline(mode="FULL")` di
`msig_de/pipeline.py`, Task yang sama dengan DAG Airflow utama.

##### Langkah 2 — Pahami code yang tersedia
Mode FULL mengabaikan watermark lama, membaca semua baris s.d. batas atas, lalu meng-commit watermark baru setelah
rekonsiliasi.

##### Langkah 3 — Lengkapi latihan
Tidak ada kode yang dilengkapi.

##### Langkah 4 — Jalankan program

> **Perhatian:** menulis ke `staging`, `warehouse`, dan `monitoring`, serta file evidence
> `15_Execution_Evidence/04_fundamentals/full_load_<run_id>.json`. Aman dijalankan ulang (upsert idempoten).

```bash
python 04_Data_Engineering_Fundamentals/step04_full_load.py
```

##### Langkah 5 — Amati hasil

> **Expected output:** bagian akhir output, diringkas (kolom `difference` tidak ditampilkan); contoh dari uji
> coba lingkungan bersih V1 medium (waktu ±20 detik). Angka Anda sama bila
> memulai dari nol; berbeda bila database sudah pernah menjalankan simulasi.

```text
"status": "SUCCESS",
"reconciliation": [
  {"table_name": "customers", "extracted_count": 3316, "quarantined_count": 10, "deduplicated_count": 0, "published_count": 3306, "status": "PASS"},
  {"table_name": "policies", "extracted_count": 4200, "quarantined_count": 49, "deduplicated_count": 0, "published_count": 4151, "status": "PASS"},
  {"table_name": "premium_payments", "extracted_count": 22727, "quarantined_count": 335, "deduplicated_count": 113, "published_count": 22279, "status": "PASS"},
  {"table_name": "claims", "extracted_count": 17191, "quarantined_count": 374, "deduplicated_count": 151, "published_count": 16666, "status": "PASS"}
]
```

##### Langkah 6 — Interpretasikan hasil
`17.191 = 16.666 published + 374 quarantined + 151 duplikat`. Task AI (`anomaly_inference`,
`claim_risk_classification`) berstatus `NO_ACTIVE_MODEL` karena model baru dilatih di M3/M5. Pipeline tetap
jalan tanpa AI: AI bersifat tambahan, bukan syarat. Catat angka claims untuk M1.5.

##### Langkah 7 — Validasi hasil

```bash
python 17_Praktikum/cek.py M1
```

PASS: "Full load SUCCESS" dan "Rekonsiliasi full load PASS semua tabel — 4/4 tabel PASS". Bila FAIL (exit code 3,
watermark tidak di-commit), baca status Task di output JSON lalu periksa M1.1.

##### Langkah 8 — Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| exit code 3 | sebuah Task gagal | `13_Infrastructure/runtime/logs/pipeline.jsonl` | perbaiki penyebab, jalankan ulang |
| rekonsiliasi FAIL | data source berubah di tengah run | ulangi `step04` | jalankan ulang; full load idempoten |

##### Langkah 9 — Pertanyaan Pemahaman
1. Apa yang dibuktikan oleh rekonsiliasi yang tidak dibuktikan oleh status SUCCESS saja?
2. Mengapa pipeline boleh jalan walaupun model AI belum ada?

##### Langkah 10 — Completion Checklist
- [ ] Full load SUCCESS, rekonsiliasi 4/4 PASS.
- [ ] Angka extracted/published/quarantined/duplikat claims sudah dicatat.

##### Langkah 11 — Lanjutkan ke Exercise Berikutnya
Lanjut ke M1.3.

---

### M1.3 — Incremental, idempotency, dan streaming

#### A. Tujuan
Membuktikan incremental load idempoten, lalu membandingkan freshness batch dengan latensi streaming.

#### B. Business Scenario
Setiap hari ada klaim baru dan update status. Pipeline harian hanya boleh mengambil perubahan, dan bila operator
menjalankannya dua kali, laporan tidak boleh dobel. Untuk notifikasi klaim masuk, tim ingin tahu apakah streaming
layak dipakai.

#### C. Informasi Pengerjaan

| Item | Nilai |
|---|---|
| Estimasi waktu | 20 menit |
| Jenis aktivitas | RUN, OBSERVE |
| Working directory | root proyek |
| File yang dibuka | `step05_incremental_load.py`, `streaming/run_streaming_demo.py` (docstring) |
| File yang diedit | — |
| File yang dijalankan | `step05_incremental_load.py --simulate 1 --rerun`, `run_streaming_demo.py` |
| Database impact | Write (`source` + jam simulasi, `staging`, `warehouse`, `monitoring`, tabel `staging.stream_*`) |
| Required service | PostgreSQL |
| Expected result | `"idempotent": true`, `"rerun_extracted": 0`; semua `checks` streaming `true` |

#### D. Kondisi Awal
M1.2 selesai (sudah ada watermark).

#### E. Langkah Pengerjaan

##### Langkah 1 — Buka file
Tidak ada file yang diedit. Baca docstring `step05_incremental_load.py` dan `streaming/run_streaming_demo.py`.

##### Langkah 2 — Pahami code yang tersedia
`--simulate 1` memanggil `simulate_batch()` di `msig_de/simulator.py`: menulis 1 hari bisnis baru (klaim baru,
update klaim, pembayaran) ke `source` beserta outbox event, lalu memajukan `source.simulation_clock` 1 hari.
Pipeline INCREMENTAL kemudian berjalan; dengan `--rerun` pipeline berjalan sekali lagi tanpa perubahan baru.
Demo streaming membaca outbox (read-only), menulis event ke log lokal 3 partisi, men-crash consumer di tengah
jalan, me-restart, lalu me-replay dari awal.

##### Langkah 3 — Lengkapi latihan
Tidak ada kode yang dilengkapi.

##### Langkah 4 — Jalankan program

> **Perhatian:** `--simulate 1` menambah 1 hari data simulasi ke schema `source` dan memajukan jam simulasi
> (`source.simulation_clock`). Ini tidak bisa di-undo tanpa mengulang M1.1. Jalankan sekali saja kecuali
> trainer meminta.

```bash
python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --rerun
```

> **Perhatian:** demo streaming mereset dan mengisi tabel demo `staging.stream_*`, menulis
> `13_Infrastructure/runtime/stream_log/`, dan file evidence `15_Execution_Evidence/04_streaming/streaming_demo_results.json`.
> Tidak mengubah `source` maupun `warehouse`.

```bash
python 04_Data_Engineering_Fundamentals/streaming/run_streaming_demo.py
```

##### Langkah 5 — Amati hasil

> **Expected output:** `step05` (contoh — angka Anda akan berbeda; tanggal bisnis = hari setelah jam simulasi
> Anda):

```text
"simulated": [{"business_date": "2026-07-01", "new_claims": 35, "claim_updates": 40, "new_payments": 30, ...}],
"before":      {"fact_claim_rows": 16666.0, ...},
"after":       {"fact_claim_rows": 16701.0, ...},
"after_rerun": {"fact_claim_rows": 16701.0, ...},
"rerun_extracted": 0,
"idempotent": true
```

> **Expected output:** demo streaming (contoh — `read`/`inserted` bergantung pada jumlah outbox event di database
> Anda, latensi bergantung laptop):

```text
"crash": {"error": "crash after 40 records (offsets NOT committed)", ...},
"restart_after_crash": {"read": 179, "inserted": 134, "duplicates_skipped": 43, "dead_lettered": 2, ...},
"replay_from_earliest": {"read": 179, "inserted": 0, "duplicates_skipped": 177, ...},
"streaming_latency": {"latency_ms_p50": 28.7, "latency_ms_p95": 56.1, ...},
"batch_freshness": {"worst_case_freshness_daily_s": 86401.2, ...},
"checks": {"no_loss": true, "no_duplicates_after_restart": true, "replay_idempotent": true, ...}
```

##### Langkah 6 — Interpretasikan hasil
- `fact_claim` bertambah sebanyak klaim **baru**; update klaim tidak menambah baris.
- Rerun tanpa perubahan mengekstrak 0 baris dan snapshot warehouse identik: pipeline idempoten.
- Watermark di-commit setelah publish dan rekonsiliasi sukses (`msig_de/warehouse.py`, `commit_watermark`).
- Streaming ±30 ms vs batch harian hingga ±24 jam. Streaming lebih segar tetapi lebih rumit: perlu offset, dedup,
  dan dead-letter queue. Catat angka ini untuk M1.5.

##### Langkah 7 — Validasi hasil

```bash
python 17_Praktikum/cek.py M1
```

PASS: "Incremental load SUCCESS dengan data baru", "Rerun idempoten (0 baris diekstrak)", "Watermark
ter-commit", dan "Demo streaming dijalankan (tanpa loss/duplikat) — 8/8 cek".

##### Langkah 8 — Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| "Rerun idempoten" FAIL | `--rerun` lupa ditulis | lihat output, ada `rerun_extracted`? | jalankan `step05` dengan `--rerun` saja (tanpa `--simulate`) |
| `"idempotent": false` | ada proses lain menulis `source` saat demo | Airflow/simulasi lain aktif? | hentikan proses lain, ulangi `--rerun` |
| streaming exit code 1 | sebuah check gagal | lihat blok `checks` | jalankan ulang demo; laporkan ke trainer bila tetap gagal |

##### Langkah 9 — Pertanyaan Pemahaman
1. Mengapa update klaim tidak menambah jumlah baris `fact_claim`?
2. Apa yang terjadi bila watermark di-commit sebelum publish lalu publish gagal? (Dibuktikan di M4.)
3. Data klaim mana yang butuh streaming dan mana yang cukup batch harian?

##### Langkah 10 — Completion Checklist
- [ ] `"idempotent": true` dan `"rerun_extracted": 0`.
- [ ] Demo streaming: semua `checks` bernilai `true`.

##### Langkah 11 — Lanjutkan ke Exercise Berikutnya
Lanjut ke M1.4.

---

### M1.4 — Composite watermark

#### A. Tujuan
Menulis query incremental extract yang tidak kehilangan baris, tidak dobel, dan konsisten.

#### B. Business Scenario
Sistem klaim sering meng-update ratusan baris pada detik yang sama (batch job malam). Query naif
`WHERE updated_at > :wm_ts` membuat sebagian update itu **hilang selamanya** dari warehouse, dan tidak ada yang tahu.

#### C. Informasi Pengerjaan

| Item | Nilai |
|---|---|
| Estimasi waktu | 20 menit |
| Jenis aktivitas | EDIT, VALIDATE |
| Working directory | root proyek |
| File yang dibuka | `latihan/m1_watermark.py`, `msig_de/etl.py` (referensi) |
| File yang diedit | `latihan/m1_watermark.py` |
| File yang dijalankan | `17_Praktikum/cek.py M1` |
| Database impact | Read-only (dijalankan sebagai `msig_source_reader`, transaksi READ ONLY) |
| Required service | PostgreSQL |
| Expected result | 3 pemeriksaan "Latihan M1.4" PASS |

#### D. Kondisi Awal
M1.1 selesai (`source.claims` terisi). File latihan masih berisi query naif.

#### E. Langkah Pengerjaan

##### Langkah 1 — Buka file
Buka [latihan/m1_watermark.py](latihan/m1_watermark.py) di VS Code.

##### Langkah 2 — Pahami code yang tersedia
Fungsi `query_incremental(table, pk)` mengembalikan string SQL. Pemeriksa memanggilnya dengan
`("claims", "claim_id")`, memilih watermark tepat di tengah sekelompok baris ber-`updated_at` kembar, lalu
membandingkan hasilnya dengan query referensi.

##### Langkah 3 — Lengkapi latihan
Kerjakan TODO `M1.4-01` (ties), `M1.4-02` (batas atas `:upper`), dan `M1.4-03` (urutan stabil).

- Input: parameter `:wm_ts`, `:wm_pk`, `:upper`; nama kolom PK di variabel `pk`.
- Expected behavior: kembalikan satu `SELECT` dari `source.{table}` yang memenuhi 4 syarat di docstring.
- Jangan diubah: nama fungsi, parameter, tipe kembalian. Jangan menulis tanggal secara hardcode.

<details><summary>Hint 1</summary>

Baris yang hilang adalah baris dengan `updated_at = :wm_ts` dan `pk > :wm_pk`. Kondisi `updated_at > :wm_ts`
membuangnya. Kondisi `>=` mengambilnya, tetapi juga mengambil ulang baris yang sudah diproses.
</details>

<details><summary>Hint 2</summary>

Bandingkan dua kolom sekaligus. PostgreSQL mendukung row-value comparison: `(a, b) > (x, y)` artinya
`a > x`, atau `a = x` dan `b > y`. Batas atas cukup satu kondisi tambahan dengan `<=`.
</details>

<details><summary>Hint 3</summary>

Kerangka (bukan jawaban siap tempel):

```text
SELECT *
FROM source.<table>
WHERE <pasangan kolom watermark> > <pasangan parameter watermark>
  AND <kolom waktu> <= <parameter batas atas>
ORDER BY <kolom yang sama dengan pasangan watermark>
```
</details>

Jika masih buntu setelah Hint 3, minta trainer menunjukkan solusi referensi.

##### Langkah 4 — Jalankan program
Pemeriksa menjalankan query Anda read-only; tidak ada perubahan data.

```bash
python 17_Praktikum/cek.py M1
```

##### Langkah 5 — Amati hasil

> **Expected output:** sebelum diperbaiki (contoh — angka Anda akan berbeda):

```text
❌ Latihan M1.4: tidak ada baris hilang (ties) — 1 baris hilang
❌ Latihan M1.4: tidak melewati batas atas :upper — 1855 baris di luar rentang
❌ Latihan M1.4: tidak ada duplikat & urutan stabil — urutan/duplikat berbeda
```

> **Expected output:** setelah benar:

```text
✅ Latihan M1.4: tidak ada baris hilang (ties) — 0 baris hilang
✅ Latihan M1.4: tidak melewati batas atas :upper — 0 baris di luar rentang
✅ Latihan M1.4: tidak ada duplikat & urutan stabil — urutan sama persis
```

##### Langkah 6 — Interpretasikan hasil
Bandingkan query Anda dengan `msig_de/etl.py` (fungsi `extract`, strategi `composite`). Logikanya sama; di
produksi `:upper` = `now()` dikurangi `pipeline.safety_lag_seconds`.

##### Langkah 7 — Validasi hasil
Ketiga baris "Latihan M1.4" harus PASS. Bila FAIL, baca `↳ petunjuk`: "baris hilang" → perbaiki M1.4-01;
"di luar rentang" → M1.4-02; "urutan/duplikat berbeda" → M1.4-03.

##### Langkah 8 — Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| `Latihan M1.4 (m1_watermark.py)` error | sintaks Python/SQL salah | `python -m py_compile 17_Praktikum/M1_Fundamentals/latihan/m1_watermark.py` | perbaiki kutip/f-string |
| `column "..." does not exist` | menulis `pk` sebagai teks, bukan `{pk}` | lihat f-string | pakai `{pk}` di dalam f-string |
| "di luar rentang" > 0 | lupa batas atas | baca WHERE | tambahkan kondisi `:upper` |

##### Langkah 9 — Pertanyaan Pemahaman
1. Mengapa `>=` pada `updated_at` saja tetap salah?
2. Mengapa urutan harus deterministik agar watermark baru benar?

##### Langkah 10 — Completion Checklist
- [ ] 3 pemeriksaan "Latihan M1.4" PASS.
- [ ] Komentar TODO di `m1_watermark.py` sudah dihapus.

##### Langkah 11 — Lanjutkan ke Exercise Berikutnya
Lanjut ke M1.5.

---

### M1.5 — Pipeline architecture overview

#### A. Tujuan
Merangkum arsitektur dan angka dari run Anda menjadi output modul.

#### B. Business Scenario
Anda diminta menjelaskan pipeline ini ke manajer IT dalam satu halaman: alur data, bukti tidak ada data hilang,
dan kapan streaming diperlukan.

#### C. Informasi Pengerjaan

| Item | Nilai |
|---|---|
| Estimasi waktu | 20 menit |
| Jenis aktivitas | EDIT, VALIDATE |
| Working directory | root proyek |
| File yang dibuka | `latihan/m1_arsitektur.md` |
| File yang diedit | `latihan/m1_arsitektur.md` |
| File yang dijalankan | `17_Praktikum/cek.py M1` |
| Database impact | None |
| Required service | — |
| Expected result | "Lembar kerja arsitektur (m1_arsitektur.md) — terisi" |

#### D. Kondisi Awal
M1.2 dan M1.3 selesai; angka sudah dicatat.

#### E. Langkah Pengerjaan

##### Langkah 1 — Buka file
Buka [latihan/m1_arsitektur.md](latihan/m1_arsitektur.md).

##### Langkah 2 — Pahami code yang tersedia
Lembar kerja punya 5 bagian. Setiap bagian diberi komentar `TODO M1.5-01` s.d. `M1.5-05` berisi tujuan dan hint.

##### Langkah 3 — Lengkapi latihan
Isi semua `TODO` dengan kalimat dan angka Anda sendiri, lalu hapus kata TODO dan blok komentar `<!-- ... -->`.
Diagram mermaid harus tetap valid (cek di https://mermaid.live).

<details><summary>Hint 1</summary>

Angka bagian 2 ada di blok `reconciliation` output M1.2. Angka bagian 3 ada di `streaming_latency` dan
`batch_freshness` output M1.3.
</details>

<details><summary>Hint 2</summary>

Untuk diagram: data yang gagal gate tidak dihapus; cari tabel quarantine di `03_Database_Setup/sql/03_staging_tables.sql`.
Untuk orkestrasi: lihat apa yang dilakukan DAG di `09_Airflow_Orchestration/dags/` (jadwal, urutan, retry).
</details>

<details><summary>Hint 3</summary>

Untuk refleksi, susun jawaban dengan pola: "Jika watermark maju sebelum ..., maka run berikutnya mulai dari ...,
sehingga perubahan yang gagal ... ."
</details>

Jika masih buntu setelah Hint 3, minta trainer menunjukkan solusi referensi.

##### Langkah 4 — Jalankan program

```bash
python 17_Praktikum/cek.py M1
```

##### Langkah 5 — Amati hasil

> **Expected output:** setelah semua exercise selesai:

```text
✅ Lembar kerja arsitektur (m1_arsitektur.md) — terisi

Ringkasan M1 Data Engineering Fundamentals: 11 lulus, 0 gagal, 0 dilewati
```

##### Langkah 6 — Interpretasikan hasil
Pemeriksa hanya memastikan tidak ada TODO tersisa. Kebenaran isi didiskusikan bersama trainer.

##### Langkah 7 — Validasi hasil
FAIL "N baris masih TODO" berarti masih ada baris yang memuat kata TODO, termasuk di blok komentar.

##### Langkah 8 — Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| masih "N baris masih TODO" | komentar `<!-- TODO ... -->` belum dihapus | cari "TODO" di VS Code (`Cmd/Ctrl+F`) | hapus blok komentar |
| diagram tidak tampil | label berisi tanda kurung/kutip | tempel ke mermaid.live | hapus karakter tersebut |

##### Langkah 9 — Pertanyaan Pemahaman
1. Di mana posisi orkestrator dalam lifecycle ini? Apa yang dikerjakannya dan apa yang tidak?
2. Bagaimana Anda membuktikan ke auditor bahwa tidak ada klaim yang hilang?

##### Langkah 10 — Completion Checklist
- [ ] Semua bagian terisi, tidak ada TODO.
- [ ] `cek.py M1`: 11 lulus, 0 gagal.

##### Langkah 11 — Lanjutkan ke Exercise Berikutnya
Modul selesai. Lanjut ke bagian 8.

---

## 8. Ringkasan Modul

- **Dikerjakan:** generate data, setup database, full load, incremental + rerun, demo streaming, composite
  watermark, lembar arsitektur.
- **Dihasilkan:** warehouse terisi, evidence di `15_Execution_Evidence/04_fundamentals/` dan `04_streaming/`,
  `latihan/m1_watermark.py` dan `latihan/m1_arsitektur.md`.
- **Yang berubah di sistem:** database `msig_ai_de` (5 schema, role), `source` terisi dan maju 1 hari simulasi,
  `staging`/`warehouse`/`monitoring` terisi, tabel demo `staging.stream_*`.
- **Konsep:** lifecycle pipeline, watermark, idempotency, rekonsiliasi, batch vs streaming.

## 9. Completion Checklist

- [ ] M1.1–M1.5 selesai.
- [ ] `python 17_Praktikum/cek.py M1` → 11 lulus, 0 gagal.

## 10. Modul Berikutnya

[M2 — AI-Assisted SQL Engineering →](../M2_AI_Assisted_SQL/LAB.md): memakai warehouse hasil M1 untuk menulis dan
memverifikasi SQL dengan bantuan AI.
