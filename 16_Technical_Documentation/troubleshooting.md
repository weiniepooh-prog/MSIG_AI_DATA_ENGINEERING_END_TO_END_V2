# Troubleshooting (berdasarkan gejala)

Dokumen ini membantu Anda mendiagnosis dan memperbaiki masalah pada pipeline MSIG AI Data Engineering
**mulai dari gejala yang terlihat** (pesan error, status run, halaman kosong), bukan dari nama teknologi. Setiap gejala
berisi kemungkinan penyebab, langkah diagnosis dengan command yang benar-benar ada di repository (read-only lebih
dulu), hasil yang diharapkan saat sistem sehat, resolusi yang aman, dan cara memvalidasi ulang. Semua data di
project ini **sintetis**.

- **Audience:** peserta workshop, trainer, Data Engineer yang mengoperasikan atau menerima handover project.
- **Prerequisites:** repository sudah di-clone, `.venv` sudah dibuat ([environment_setup.md](environment_setup.md)),
  PostgreSQL lokal tersedia. Paham dasar terminal dan SQL `SELECT`.
- **Last verified:** 2026-12-13. Semua query diagnosis di dokumen ini dijalankan read-only pada DB lokal
  `msig_ai_de` pada tanggal tersebut. Command yang menulis database **tidak** dijalankan saat verifikasi; command
  tersebut ditandai **Perhatian — mengubah database**.

> **Istilah singkat.** *Symptom* (gejala) = hal yang Anda lihat, misalnya error atau status. *Root cause* = penyebab
> sebenarnya. *Read-only* = hanya membaca, tidak mengubah data. *Re-validation* = pemeriksaan ulang setelah
> perbaikan untuk memastikan masalah benar-benar selesai. *Run ID* = ID unik satu eksekusi pipeline, misalnya
> `inc_20261211T140051_0bd3c5` (`inc_` = INCREMENTAL, `full_` = FULL).

---

## Daftar isi

- [0. Cara memakai dokumen ini](#0-cara-memakai-dokumen-ini)
- [1. Indeks gejala](#1-indeks-gejala)
- [2. Database dan environment](#2-database-dan-environment)
- [3. Ingestion, schema, dan watermark](#3-ingestion-schema-dan-watermark)
- [4. Data Quality dan Quality Gate](#4-data-quality-dan-quality-gate)
- [5. Model AI, anomaly, dan LLM](#5-model-ai-anomaly-dan-llm)
- [6. Orchestration (Airflow)](#6-orchestration-airflow)
- [7. Observability (exporter, Prometheus, Grafana)](#7-observability-exporter-prometheus-grafana)
- [8. Streamlit dan praktikum](#8-streamlit-dan-praktikum)
- [9. Instalasi dan platform](#9-instalasi-dan-platform)
- [10. Riwayat masalah nyata saat build](#10-riwayat-masalah-nyata-saat-build)
- [11. Langkah berikutnya](#11-langkah-berikutnya)

---

## 0. Cara memakai dokumen ini

### 0.1 Konteks bisnis dan tujuan teknis

Pipeline klaim asuransi MSIG berjalan setiap batch (harian/per jam). Bila sebuah run gagal atau berhenti di Quality
Gate, data klaim baru tidak terpublikasi ke `warehouse.fact_claim`, sehingga laporan klaim, skor risiko, dan
monitoring menjadi basi. Dokumen ini bertujuan agar penyebab dapat ditemukan dengan **bukti** (tabel monitoring,
file runtime, log) dan diperbaiki **tanpa merusak state** (watermark, data warehouse, audit log).

### 0.2 Posisi dalam alur end-to-end

Troubleshooting dipakai di semua lifecycle (lihat [EXECUTION_LIFECYCLES.md](EXECUTION_LIFECYCLES.md)):
setup awal (Lifecycle B), training (C), pipeline operasional (D), service persisten (E), dan praktikum (F). Untuk
incident yang sudah tercatat di `monitoring.incidents` dan perlu keputusan manusia, gunakan
[runbook_incidents.md](runbook_incidents.md). Untuk keterbatasan yang memang disengaja, lihat
[known_limitations.md](known_limitations.md).

### 0.3 File yang relevan untuk diagnosis

| File Path | Function/Class | Purpose | Called By |
|---|---|---|---|
| [`msig_de/db.py`](../msig_de/db.py) | `read_sql()` | Menjalankan `SELECT` dan mengembalikan DataFrame; dipakai untuk semua query diagnosis di bawah | query diagnosis manual, Streamlit |
| [`msig_de/pipeline.py`](../msig_de/pipeline.py) | `run_pipeline()`, `main()`, `MAIN_TASKS`, `FAILURE_TASKS`, `NO_RETRY` | Runner pipeline; exit code 3 bila status run bukan SUCCESS | `step04`, `step05`, DAG Airflow (`python -m msig_de.pipeline task ...`) |
| [`msig_de/config.py`](../msig_de/config.py) | `env()` | Membaca `.env`; error `Required environment variable ... is not set` | semua modul |
| [`msig_de/schema_validation.py`](../msig_de/schema_validation.py) | `validate_columns()`, `validate_dataframe()` | Cek schema drift terhadap data contract | task `schema_validation` |
| [`msig_de/warehouse.py`](../msig_de/warehouse.py) | `commit_watermark()` | Menolak commit watermark bila publish/reconciliation belum SUCCESS | task `commit_watermark` |
| [`msig_de/quality.py`](../msig_de/quality.py) | `RULES`, `decide_gate()`, `load_extra_rules()` | Custom rules, keputusan gate, hook `MSIG_EXTRA_RULES` | task `quality_gate` |
| [`msig_de/llm.py`](../msig_de/llm.py) | `diagnose()`, `validate_output()` | Diagnosis LLM, retry, fallback ke mock | `incidents.create_incident()` |
| [`msig_de/exporter.py`](../msig_de/exporter.py) | exporter `:9108` | Metric Prometheus dari tabel monitoring | `observability.sh start` |
| [`13_Infrastructure/native/observability.sh`](../13_Infrastructure/native/observability.sh) | `start`/`stop`/`status` | Menjalankan exporter, Prometheus, Grafana secara native | operator |
| [`09_Airflow_Orchestration/airflow.sh`](../09_Airflow_Orchestration/airflow.sh) | `install`/`init`/`start`/`stop`/`status`/`cli` | Menjalankan Airflow native dengan `.venv-airflow` | operator |
| [`17_Praktikum/00_Persiapan/cek_lingkungan.py`](../17_Praktikum/00_Persiapan/cek_lingkungan.py) | — | Cek Python, library, `.env`, koneksi PostgreSQL, tool opsional (tidak mencetak password) | peserta, trainer |
| [`17_Praktikum/cek.py`](../17_Praktikum/cek.py) | — | Checker praktikum M1–M8 (LULUS/GAGAL/LEWATI) | peserta, Streamlit |

### 0.4 Prasyarat diagnosis

1. Buka terminal dan masuk ke **root repository** (folder yang berisi `Makefile`). Semua command di dokumen ini
   dijalankan dari root.
2. Environment: `.venv` (Python 3.11) untuk semua command kecuali Airflow. Airflow memakai `.venv-airflow`, tetapi
   selalu dipanggil lewat `bash 09_Airflow_Orchestration/airflow.sh ...` sehingga Anda tidak perlu mengaktifkannya.
3. Periksa bahwa `.env` ada (jangan menampilkan isinya ke layar bersama/kelas):

```bash
ls -l .env .env.example
```

Expected: kedua file ada. Bila `.env` tidak ada, lihat [S04](#s04--required-environment-variable--is-not-set).

### 0.5 Pola query diagnosis (read-only)

Semua query diagnosis memakai pola yang sama: Python dari `.venv` menjalankan `read_sql()` dengan satu `SELECT`.
Pola heredoc dipakai agar tanda kutip SQL tidak bentrok dengan shell.

```bash
.venv/bin/python - <<'PY'
from msig_de.db import read_sql
print(read_sql("""
SELECT current_database(), current_user, version()
""").to_string())
PY
```

**Penjelasan.** `read_sql()` di [`msig_de/db.py`](../msig_de/db.py) membuka koneksi memakai kredensial `.env`,
menjalankan SQL, dan mengembalikan `pandas.DataFrame`. `.to_string()` mencetak semua kolom. Tidak ada side effect
selama SQL berupa `SELECT`. **Jangan** memakai pola ini untuk `UPDATE`/`DELETE`/`DROP`. Output yang diharapkan saat
sehat (contoh nyata 2026-12-13): `current_database = msig_ai_de` dan `PostgreSQL 16.14 (Homebrew) ...`.

Pada contoh di bawah, `<RUN_ID>` harus diganti dengan Run ID yang sedang Anda selidiki. Cara mendapatkannya ada di
[S19](#s19--pipeline-exit-code-3--run-failed). Bila ingin selalu memakai run terakhir, ganti `'<RUN_ID>'` dengan
subquery `(SELECT run_id FROM monitoring.pipeline_runs ORDER BY started_at DESC LIMIT 1)`.

### 0.6 Alur triase umum

```mermaid
flowchart TD
  A[Gejala terlihat] --> B{Bisa konek ke DB?}
  B -- tidak --> S01[S01 Database connection failed]
  B -- ya --> C{Status run terakhir}
  C -- FAILED --> S19[S19 task_runs: task mana gagal]
  C -- BLOCKED --> S08[S08 Quality Gate FAIL]
  C -- RUNNING lama --> S22[S22 Run tertahan RUNNING]
  C -- SUCCESS tetapi data tidak berubah --> S06[S06 Incremental 0 rows]
  A --> D{Gejala di layanan?}
  D -- Airflow --> S12[S12 S13]
  D -- Prometheus atau Grafana --> S14[S14 S15 S16]
  D -- Streamlit --> S17[S17]
```

Lokasi bukti utama:

| Bukti | Lokasi | Isi |
|---|---|---|
| Status run | `monitoring.pipeline_runs` | `run_id`, `run_type`, `orchestrator`, `status`, `gate_decision`, `error_summary` |
| Status per task | `monitoring.task_runs` | `task_id`, `attempt`, `status`, `rows_out`, `error_message` |
| File runtime per run | `13_Infrastructure/runtime/runs/<RUN_ID>/` | `gate.json`, `schema_validation.json`, `gx_results.json`, `incident.json`, `llm_diagnosis.json`, `risk_scores.parquet`, `landing/` |
| Log pipeline | `13_Infrastructure/runtime/logs/pipeline.jsonl` | log JSON per baris (tersanitasi) |
| Log service observability | `13_Infrastructure/runtime/logs/exporter.out`, `prometheus.out`, `grafana.out` | stdout/stderr proses |
| Log Airflow | `09_Airflow_Orchestration/airflow_home/logs/` (`scheduler.out`, `webserver.out`, log per task) | log scheduler, webserver, task |
| Riwayat eksekusi Streamlit | `13_Infrastructure/runtime/app/exec_history.jsonl` | command yang dijalankan dari UI (tersanitasi) |

### 0.7 Prinsip resolusi aman

1. **Diagnosis read-only dulu.** Jangan menjalankan ulang sebelum tahu penyebabnya.
2. **Jangan** mengubah `monitoring.watermarks`, menghapus `governance.audit_log`, atau menghapus baris
   `governance.llm_interactions` untuk "membersihkan" error. Tabel itu adalah bukti.
3. **Jangan** menjalankan `make db` / `step02_create_database_schema.py --reset` untuk memperbaiki masalah biasa:
   perintah itu menghapus dan membuat ulang lima schema (destructive).
4. **Jangan** menjalankan runner Python dan DAG Airflow bersamaan pada DB yang sama (state watermark bersama).
5. Setelah perbaikan, jalankan **run baru**, bukan memaksa status run lama menjadi SUCCESS.

---

## 1. Indeks gejala

| ID | Gejala | Bagian |
|---|---|---|
| S01 | `connection refused` / `could not connect to server` | [Database](#s01--database-connection-failed) |
| S02 | `relation "..." does not exist` / tabel tidak ada | [Database](#s02--table-does-not-exist) |
| S03 | `permission denied for table ...` / `role "msig_..." does not exist` | [Database](#s03--permission-denied) |
| S04 | `Required environment variable ... is not set` / `PSEUDONYM_SALT` | [Environment](#s04--required-environment-variable--is-not-set) |
| S05 | `Schema contract violated` / `SCHEMA_DRIFT` exit code 2 | [Ingestion](#s05--schema-validation-failed--schema_drift) |
| S06 | Incremental load menghasilkan 0 rows | [Ingestion](#s06--incremental-load-menghasilkan-0-rows) |
| S07 | Watermark tidak berubah / `Refusing to commit watermark` | [Ingestion](#s07--watermark-tidak-berubah) |
| S08 | Data Quality Gate FAIL, run `BLOCKED` | [DQ](#s08--data-quality-gate-fail-run-blocked) |
| S09 | Model tidak ACTIVE / `NO_ACTIVE_MODEL` | [AI](#s09--model-tidak-active--no_active_model) |
| S10 | Anomaly score tidak tersedia | [AI](#s10--anomaly-score-tidak-tersedia) |
| S11 | LLM response invalid / `OFFLINE_MOCK_FALLBACK` | [AI](#s11--llm-response-invalid--offline_mock_fallback) |
| S12 | Airflow DAG tidak muncul | [Airflow](#s12--airflow-dag-tidak-muncul) |
| S13 | Task Airflow `queued` selamanya / webserver crash (macOS) | [Airflow](#s13--task-airflow-queued-selamanya--webserver-crash-macos) |
| S14 | Exporter tidak dapat diakses (`:9108`) | [Observability](#s14--exporter-tidak-dapat-diakses) |
| S15 | Prometheus target DOWN | [Observability](#s15--prometheus-target-down) |
| S16 | Grafana "No data" / Grafana gagal start | [Observability](#s16--grafana-no-data--gagal-start) |
| S17 | Streamlit tidak menampilkan output | [Streamlit](#s17--streamlit-tidak-menampilkan-output) |
| S18 | `cek.py` menghasilkan GAGAL | [Praktikum](#s18--cekpy-menghasilkan-gagal) |
| S19 | Pipeline exit code 3 / run `FAILED` | [Ingestion](#s19--pipeline-exit-code-3--run-failed) |
| S20 | Reconciliation `FAIL` | [Ingestion](#s20--reconciliation-fail) |
| S21 | Port 8080/9090/3000/9108/8501 sudah dipakai | [Platform](#s21--port-sudah-dipakai) |
| S22 | Run tertahan `RUNNING` di `monitoring.pipeline_runs` | [Airflow](#s22--run-tertahan-running) |
| S23 | Alert `OpenCriticalIncident` terus firing | [Observability](#s23--alert-opencriticalincident-terus-firing) |
| S24 | `pip install` gagal (`ResolutionImpossible`, `pkg_resources`) | [Instalasi](#s24--pip-install-gagal) |
| S25 | Backup retensi gagal (`pg_dump` tidak ditemukan) | [Instalasi](#s25--backup-retensi-gagal-pg_dump) |
| S26 | Dua pipeline run bersamaan memberi hasil aneh | [Airflow](#s26--dua-run-bersamaan) |

---

## 2. Database dan environment

### S01 — Database connection failed

**Gejala.** `connection refused`, `could not connect to server`, `OperationalError` saat menjalankan script apa pun;
`cek_lingkungan.py` menandai `❌ Koneksi PostgreSQL`; halaman Streamlit menampilkan pesan query gagal.

**Kemungkinan penyebab.** PostgreSQL tidak berjalan; host/port/user/password di `.env` salah; nama database
(`LOCAL_DB_NAME`, default `msig_ai_de`) belum dibuat; `DB_TARGET=SUPABASE` tetapi `SUPABASE_DB_URL` kosong.

**Diagnosis.**

1. Periksa server PostgreSQL menerima koneksi:

```bash
pg_isready -h 127.0.0.1 -p 5432
```

   Expected: `127.0.0.1:5432 - accepting connections`.

2. Jalankan pemeriksa lingkungan (read-only, tidak mencetak password):

```bash
.venv/bin/python 17_Praktikum/00_Persiapan/cek_lingkungan.py
```

   Expected (contoh nyata 2026-12-13): `✅ Koneksi PostgreSQL — server 16.14 (Homebrew)` dan
   `✅ Variabel .env wajib terisi — OK`.

3. Bila server hidup tetapi koneksi gagal, uji query minimal dengan pola [0.5](#05-pola-query-diagnosis-read-only).
   Pesan error-nya membedakan `password authentication failed` (kredensial), `database "..." does not exist` (DB
   belum dibuat), dan `connection refused` (server/port).

**Resolusi aman.**
- Server mati (macOS Homebrew): `brew services start postgresql@16`. Linux: `sudo systemctl start postgresql`.
- Kredensial salah: perbaiki `LOCAL_DB_*` di `.env` (lihat [environment_setup.md](environment_setup.md)).
- Database belum ada pada environment baru: ikuti Lifecycle B di
  [EXECUTION_LIFECYCLES.md](EXECUTION_LIFECYCLES.md#b-initial-environment-setup). **Perhatian — mengubah database:**
  `make db` menjalankan `step02 --reset` dan menghapus lima schema; hanya untuk environment baru.
- `DB_TARGET=SUPABASE`: isi `SUPABASE_DB_URL` dengan Session pooler URI. Key REST Supabase bukan kredensial Postgres.
  Target Supabase berstatus BLOCKED (tidak pernah dieksekusi, lihat [known_limitations.md](known_limitations.md)).

**Re-validation.** Ulangi langkah 2; semua baris wajib harus ✅.

### S02 — Table does not exist

**Gejala.** `relation "warehouse.fact_claim" does not exist`, `Source tables missing: [...]` (dari
`msig_de/etl.py`), Streamlit menampilkan "Query gagal / tabel belum tersedia".

**Kemungkinan penyebab.** Schema belum dibuat (`step02` belum dijalankan); data source belum dimuat (`step03`);
Anda terhubung ke database lain (misalnya `msig_ai_de_v2` dari skenario G).

**Diagnosis.**

```bash
.venv/bin/python - <<'PY'
from msig_de.db import read_sql
print(read_sql("""
SELECT table_schema, count(*) AS n_tables
FROM information_schema.tables
WHERE table_schema IN ('source','staging','warehouse','monitoring','governance')
GROUP BY 1 ORDER BY 1
""").to_string())
PY
```

Expected (DB `msig_ai_de`, 2026-12-13): `governance 5`, `monitoring 12`, `source 13`, `staging 28`, `warehouse 13`.
Catatan: `15_Execution_Evidence/03_database/schema_setup_report.json` mencatat `staging 25`, karena laporan itu
dibuat pada DB `msig_ai_de_v2`. Tiga tabel staging tambahan di DB utama adalah tabel `staging.stream_*` yang dibuat
oleh demo streaming. Bila hasilnya kosong atau ada schema yang hilang, setup belum lengkap.

**Resolusi aman.** Jalankan urutan bootstrap yang belum selesai (Lifecycle B): `make db` → `make load` →
`make full`. **Perhatian — mengubah database:** `make db` bersifat destructive. Bila hanya satu tabel yang hilang
setelah upgrade kode, minta trainer menilai apakah reset diperlukan. Jangan membuat tabel manual.

**Re-validation.** Query di atas menampilkan kelima schema; `python 17_Praktikum/cek.py M1` menampilkan
`✅ Data source dimuat`.

### S03 — Permission denied

**Gejala.** `permission denied for table ...`, `permission denied for schema ...`, `role "msig_..." does not exist`,
`must be able to SET ROLE`.

**Kemungkinan penyebab.**
1. Role belum dibuat, atau GRANT belum diterapkan ulang setelah tabel baru dibuat.
2. Perilaku yang **disengaja**: query berjalan di bawah role terbatas (misalnya `msig_analyst` tidak boleh membaca
   kolom PII atau schema `source`). Ini kontrol least privilege, bukan bug.
3. Error disuntikkan oleh skenario D atau `--inject fatal:warehouse_publish` (pesan berisi `[INJECTED]`).

**Diagnosis.**

1. Periksa role yang ada:

```bash
.venv/bin/python - <<'PY'
from msig_de.db import read_sql
print(read_sql("""
SELECT rolname, rolcanlogin FROM pg_roles WHERE rolname LIKE 'msig%' ORDER BY 1
""").to_string())
PY
```

   Expected: delapan role, yaitu `msig_analyst`, `msig_governance_reviewer`, `msig_grafana_reader` (satu-satunya
   `rolcanlogin = True`), `msig_metadata_preparer`, `msig_monitoring_viewer`, `msig_publisher`,
   `msig_source_reader`, `msig_staging_processor`.

2. Periksa GRANT pada tabel yang ditolak (contoh `monitoring.reconciliation`):

```bash
.venv/bin/python - <<'PY'
from msig_de.db import read_sql
print(read_sql("""
SELECT grantee, string_agg(privilege_type, ',' ORDER BY privilege_type) AS privileges
FROM information_schema.role_table_grants
WHERE table_schema = 'monitoring' AND table_name = 'reconciliation'
GROUP BY grantee ORDER BY 1
""").to_string())
PY
```

   Expected (2026-12-13): `msig_publisher DELETE,INSERT,SELECT,UPDATE`, `msig_monitoring_viewer SELECT`,
   `msig_governance_reviewer SELECT`, `msig_staging_processor DELETE,INSERT,SELECT,UPDATE`.

3. Bila pesan error mengandung `[INJECTED]`, itu kegagalan buatan dari skenario/latihan. Lihat `failure_injection.json`
   di `13_Infrastructure/runtime/runs/<RUN_ID>/`.

**Resolusi aman.**
- Role/grant hilang: terapkan ulang file grant. **Perhatian — mengubah database (GRANT):**
  `psql -d msig_ai_de -f 03_Database_Setup/sql/07_roles_and_grants.sql` (dijalankan oleh pemilik DB/trainer).
- Permission yang disengaja (misalnya SQL buatan AI menyentuh `source` atau kolom PII): ubah query agar memakai
  `warehouse` dan kolom non-PII. Jangan menambah GRANT untuk "melewati" kontrol.
- Error `[INJECTED]`: jalankan run baru tanpa `--inject`. Run lama tetap FAILED sebagai bukti.

**Re-validation.** Query langkah 2 menampilkan privilege yang diharapkan; untuk governance jalankan
`.venv/bin/python 10_AI_Governance_Security/step19_execute_governance_checks.py` hanya bila Anda boleh menulis audit (script
ini menulis `governance.audit_log`). Alternatif read-only: buka `10_AI_Governance_Security/outputs/governance_check_report.json`
(36/36 PASS pada 2026-12-11).

### S04 — Required environment variable ... is not set

**Gejala.** `RuntimeError: Required environment variable <NAMA> is not set (see .env.example)` (dari
[`msig_de/config.py`](../msig_de/config.py)); `PSEUDONYM_SALT` tidak diset pada demo masking; `DB_TARGET=SUPABASE but
SUPABASE_DB_URL is empty`.

**Diagnosis.** Bandingkan **nama** variabel (bukan nilainya) antara `.env` dan `.env.example`:

```bash
diff <(grep -oE '^[A-Z_]+=' .env.example | sort -u) <(grep -oE '^[A-Z_]+=' .env | sort -u)
```

Expected: tidak ada baris yang diawali `<` (artinya semua variabel contoh sudah ada di `.env`).

**Resolusi aman.** Salin variabel yang hilang dari `.env.example` ke `.env`, lalu isi nilainya sesuai
[environment_setup.md](environment_setup.md). Untuk `PSEUDONYM_SALT`, buat string acak panjang (jangan dibagikan).
Untuk password Grafana/Airflow, isi `GRAFANA_PG_PASSWORD`, `GRAFANA_ADMIN_PASSWORD`, `AIRFLOW_ADMIN_PASSWORD`.

**Re-validation.** `.venv/bin/python 17_Praktikum/00_Persiapan/cek_lingkungan.py` → `✅ Variabel .env wajib terisi — OK`.

---

## 3. Ingestion, schema, dan watermark

### S05 — Schema validation failed / SCHEMA_DRIFT

**Gejala.**
- Saat pipeline: task `schema_validation` FAILED dengan `RuntimeError: Schema contract violated: [...]`.
- Saat load source (`step03_load_source_data.py`): status `SCHEMA_DRIFT`, exit code 2, tidak ada data yang ditulis.

**Kemungkinan penyebab.** CSV/landing berasal dari versi dataset lain (V3 sengaja punya drift: `customers` kehilangan
`marital_status`; `claims` kehilangan `claimed_amount` dan menambah `claim_channel`, `claim_amount`); kolom berubah
tipe; data contract belum diperbarui.

**Diagnosis.**

1. Untuk run pipeline, buka hasil per tabel:

```bash
cat 13_Infrastructure/runtime/runs/<RUN_ID>/schema_validation.json
```

   Expected saat sehat: setiap tabel `"compatible": true`. Tabel yang bermasalah menampilkan `missing_columns`,
   `added_columns`, dan `severity`.

2. Untuk load source, bandingkan dengan evidence V3 yang memang ditolak:
   `15_Execution_Evidence/03_database/load_report_v3_small_primary.json` (`"status": "SCHEMA_DRIFT"`).

**Resolusi aman.**
- Bila Anda memuat V3 tanpa sengaja: ulangi `step01`/`step03` dengan `--version v1` (Lab M1). **Perhatian — mengubah
  database:** `step03` memuat ulang schema `source`.
- Bila drift adalah perubahan sumber yang sah: perbarui data contract ([`msig_de/contracts.py`](../msig_de/contracts.py))
  dan DDL melalui proses perubahan (Lifecycle A), lalu jalankan test. Jangan menonaktifkan task `schema_validation`.
- `schema_validation` termasuk `NO_RETRY`: retry tidak akan memperbaikinya.

**Re-validation.** Run baru: `schema_validation` berstatus `SUCCESS` di `monitoring.task_runs`.

> **Batasan yang perlu diingat.** Pemeriksaan tipe hanya pada 5000 baris pertama per tabel (`validate_dataframe(...,
> sample=5000)`). Lihat [known_limitations.md](known_limitations.md).

### S06 — Incremental load menghasilkan 0 rows

**Gejala.** Run INCREMENTAL berstatus SUCCESS tetapi `incremental_extract` `rows_out = 0`; `step05 --rerun` melaporkan
`rerun_extracted: 0`; `NO_CLAIMS` di klasifikasi risiko.

**Kemungkinan penyebab.**
1. **Perilaku yang benar:** tidak ada perubahan di source sejak watermark terakhir. Rerun idempoten memang harus 0.
2. Waktu simulasi tidak dimajukan (`--simulate N` tidak dipakai), sehingga `source` tidak berubah.
3. Perubahan di source terlalu baru dan berada di dalam *safety lag* (`pipeline.safety_lag_seconds: 5` di
   [`config.yaml`](../00_Project_Configuration/config.yaml)): batas atas = `now() - 5 detik`.

**Diagnosis.**

```bash
.venv/bin/python - <<'PY'
from msig_de.db import read_sql
print(read_sql("""
SELECT (SELECT max(updated_at) FROM source.claims) AS source_max_updated_at,
       w.last_updated_at AS watermark_claims, w.last_pk, w.committed_run_id
FROM monitoring.watermarks w WHERE w.table_name = 'claims'
""").to_string())
PY
```

Interpretasi: bila `source_max_updated_at = watermark_claims`, tidak ada perubahan baru, sehingga 0 rows adalah hasil
yang benar. Contoh nyata 2026-12-13: keduanya `2026-08-04 12:43:30+00`, jadi run incremental berikutnya tanpa simulasi
akan mengekstrak 0 baris.

Lalu periksa `rows_out` task extract pada run yang dimaksud:

```bash
.venv/bin/python - <<'PY'
from msig_de.db import read_sql
print(read_sql("""
SELECT task_id, attempt, status, rows_out FROM monitoring.task_runs
WHERE run_id = '<RUN_ID>' AND task_id IN ('incremental_extract','raw_staging','transform')
ORDER BY started_at
""").to_string())
PY
```

**Resolusi aman.** Bila Anda memang butuh data baru untuk latihan, majukan simulasi:
`.venv/bin/python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1`.
**Perhatian — mengubah database:** perintah ini menulis ke `source` (simulasi aktivitas bisnis) lalu menjalankan pipeline.
Jangan mengubah `monitoring.watermarks` secara manual untuk "memaksa" ekstraksi ulang.

**Re-validation.** Run baru: `incremental_extract.rows_out > 0`, lalu `monitoring.watermarks.last_updated_at` untuk
`claims` maju.

### S07 — Watermark tidak berubah

**Gejala.** `monitoring.watermarks.last_updated_at` tetap sama setelah run; error
`Refusing to commit watermark: publish and reconciliation must both succeed first` (dari
[`msig_de/warehouse.py`](../msig_de/warehouse.py)).

**Kemungkinan penyebab.**
1. Run BLOCKED (gate FAIL) atau FAILED sebelum `commit_watermark`. Ini **perlindungan yang disengaja**: watermark baru
   disimpan di `monitoring.watermark_pending` dan hanya dipindah ke `monitoring.watermarks` bila `warehouse_publish` dan
   `reconciliation` SUCCESS.
2. Tidak ada perubahan di source (lihat [S06](#s06--incremental-load-menghasilkan-0-rows)).

**Diagnosis.**

```bash
.venv/bin/python - <<'PY'
from msig_de.db import read_sql
print(read_sql("""
SELECT p.run_id, r.status, r.gate_decision, p.table_name, p.rows_extracted, p.new_updated_at,
       w.last_updated_at AS committed_updated_at, w.committed_run_id
FROM monitoring.watermark_pending p
JOIN monitoring.pipeline_runs r USING (run_id)
LEFT JOIN monitoring.watermarks w USING (table_name)
WHERE p.table_name = 'claims'
ORDER BY p.created_at DESC LIMIT 5
""").to_string())
PY
```

Interpretasi: run dengan `status` BLOCKED/FAILED punya baris pending, tetapi `committed_run_id` tetap menunjuk run
SUCCESS terakhir. Itu bukti watermark terlindungi.

**Resolusi aman.** Perbaiki penyebab BLOCKED ([S08](#s08--data-quality-gate-fail-run-blocked)) atau FAILED
([S19](#s19--pipeline-exit-code-3--run-failed)), lalu jalankan **run baru**. Run baru mengekstrak ulang dari watermark
lama, sehingga data yang tertahan ikut terproses. Jangan menyalin baris pending ke `monitoring.watermarks`.

**Re-validation.** `committed_run_id` di `monitoring.watermarks` sama dengan Run ID run baru yang SUCCESS.

### S19 — Pipeline exit code 3 / run FAILED

**Gejala.** `python -m msig_de.pipeline run ...` atau `step04`/`step05` keluar dengan exit code 3 (`sys.exit(0 if
status == "SUCCESS" else 3)` di `msig_de/pipeline.py`); Streamlit menampilkan run FAILED.

**Diagnosis.**

1. Temukan run terakhir dan statusnya:

```bash
.venv/bin/python - <<'PY'
from msig_de.db import read_sql
print(read_sql("""
SELECT run_id, run_type, orchestrator, status, gate_decision, started_at,
       left(error_summary, 120) AS error_summary
FROM monitoring.pipeline_runs ORDER BY started_at DESC LIMIT 5
""").to_string())
PY
```

2. Temukan task yang gagal pada run itu:

```bash
.venv/bin/python - <<'PY'
from msig_de.db import read_sql
print(read_sql("""
SELECT task_id, attempt, status, rows_out, left(error_message, 160) AS error_message
FROM monitoring.task_runs WHERE run_id = '<RUN_ID>' ORDER BY started_at
""").to_string())
PY
```

   Contoh nyata (2026-12-13): run `inc_20261211T140051_0bd3c5` FAILED di `warehouse_publish` dengan
   `RuntimeError: [INJECTED] permission denied for table warehouse.fact_claim ...` (kegagalan buatan).

3. Lihat log dan file runtime: `13_Infrastructure/runtime/logs/pipeline.jsonl` (cari Run ID) dan
   `13_Infrastructure/runtime/runs/<RUN_ID>/incident.json`, `llm_diagnosis.json`.

**Interpretasi.** Task yang gagal karena error teknis menjalankan failure path `create_incident → llm_diagnosis →
human_review → notify` (tanpa `quarantine_batch`) dan status run menjadi `FAILED`. Task `NO_RETRY`
(`quality_gate`, `warehouse_publish`, `reconciliation`, `commit_watermark`, `schema_validation`) tidak di-retry;
task lain di-retry maksimal 3 attempt (`pipeline.retry.max_attempts`).

**Resolusi aman.** Perbaiki penyebab sesuai pesan error (DB → S01, permission → S03, schema → S05). Untuk incident yang
tercatat, ikuti [runbook_incidents.md](runbook_incidents.md). Lalu jalankan run baru. Publish bersifat atomik dan watermark
tidak maju pada run yang gagal, sehingga rerun aman (dibuktikan di `15_Execution_Evidence/11_scenarios/scenario_D.json`).

**Re-validation.** Run baru `SUCCESS`, reconciliation PASS ([S20](#s20--reconciliation-fail)), watermark maju ([S07](#s07--watermark-tidak-berubah)).

### S20 — Reconciliation FAIL

**Gejala.** Task `reconciliation` FAILED; `monitoring.reconciliation.status = 'FAIL'`; alert `ReconciliationFailed`.

**Diagnosis.**

```bash
.venv/bin/python - <<'PY'
from msig_de.db import read_sql
print(read_sql("""
SELECT table_name, extracted_count, quarantined_count, deduplicated_count, published_count, status
FROM monitoring.reconciliation WHERE run_id = '<RUN_ID>' ORDER BY table_name
""").to_string())
PY
```

Expected saat sehat (run `full_20261213T043808_a3d34b`): empat tabel PASS, misalnya
`claims 18559 extracted = 346 quarantined + 152 deduplicated + 18061 published`.

**Kemungkinan penyebab.** Source berubah selama run; publish parsial akibat error; grant `DELETE` pada
`monitoring.reconciliation` hilang untuk `msig_publisher` (pernah terjadi saat build, lihat [bagian 10](#10-riwayat-masalah-nyata-saat-build)).

**Resolusi aman.** Pastikan tidak ada proses lain yang menulis `source` ([S26](#s26--dua-run-bersamaan)), lalu jalankan
run baru. `reconciliation` termasuk `NO_RETRY`. Watermark tidak akan di-commit selama reconciliation belum PASS.

**Re-validation.** Query di atas untuk run baru: semua baris PASS.

> **Batasan.** Reconciliation hanya mencakup 4 dari 11 tabel dan tidak membandingkan `source_count`. Lihat
> [known_limitations.md](known_limitations.md).

---

## 4. Data Quality dan Quality Gate

### S08 — Data Quality Gate FAIL, run BLOCKED

**Gejala.** Run berstatus `BLOCKED`, `gate_decision = 'FAIL'`; alert `QualityGateFailed`; di Airflow, task
`mark_run_blocked` berstatus failed (disengaja agar terlihat merah).

**Kemungkinan penyebab.** Ada rule berseverity yang tercantum di `data_quality.block_on` (default `[CRITICAL]`) yang
gagal; batch sengaja dirusak oleh skenario B / `--inject-source dq_failure`; file `MSIG_EXTRA_RULES` dari latihan M3
error.

**Diagnosis.**

1. Baca keputusan gate:

```bash
cat 13_Infrastructure/runtime/runs/<RUN_ID>/gate.json
```

   Field penting: `decision` (`PASS` / `PASS_WITH_WARNINGS` / `FAIL`) dan `critical_rules`.

2. Lihat rule yang gagal pada run itu:

```bash
.venv/bin/python - <<'PY'
from msig_de.db import read_sql
print(read_sql("""
SELECT rule_id, rule_engine, table_name, severity, failed_rows
FROM monitoring.dq_results
WHERE run_id = '<RUN_ID>' AND NOT passed
ORDER BY severity, failed_rows DESC
""").to_string())
PY
```

   Contoh evidence BLOCKED (skenario B, 2026-12-11): `CLM_AMOUNT_POSITIVE`, `CLM_STATUS_VALID`,
   `GX:expect_column_values_to_be_between:claimed_amount`, `GX:expect_column_values_to_be_in_set:claim_status`.

3. Lihat baris yang dikarantina:

```bash
.venv/bin/python - <<'PY'
from msig_de.db import read_sql
print(read_sql("""
SELECT table_name, rule_id, severity, count(*) AS n
FROM staging.quarantine WHERE run_id = '<RUN_ID>'
GROUP BY 1, 2, 3 ORDER BY n DESC
""").to_string())
PY
```

4. Bila `MSIG_EXTRA_RULES` aktif di `.env`, periksa file latihan dapat dikompilasi:

```bash
grep -n '^MSIG_EXTRA_RULES' .env
.venv/bin/python -m py_compile 17_Praktikum/M3_Data_Quality_Anomaly/latihan/m3_rule_baru.py
```

**Interpretasi.** Severity `ERROR` mengkarantina baris tetapi tidak memblokir (`PASS_WITH_WARNINGS`). Hanya severity di
`block_on` yang memblokir. Flag anomaly **tidak** memengaruhi gate.

**Resolusi aman.**
- Data memang rusak: perbaiki di sumber (upstream), lalu jalankan run baru. Untuk latihan M5, langkah perbaikan sumber
  ada di LAB M5 (exercise M5.4). **Perhatian — mengubah database:** perbaikan sumber menulis `source`.
- File `MSIG_EXTRA_RULES` rusak: perbaiki file, atau beri tanda komentar pada baris `MSIG_EXTRA_RULES` di `.env`.
- Jangan menurunkan `block_on` atau menghapus rule untuk "meloloskan" batch.

**Re-validation.** Run baru: `status = SUCCESS`, `gate_decision` `PASS` atau `PASS_WITH_WARNINGS`; data yang tertahan
ikut terpublikasi.

---

## 5. Model AI, anomaly, dan LLM

### S09 — Model tidak ACTIVE / NO_ACTIVE_MODEL

**Gejala.** Output task `claim_risk_classification` atau `anomaly_inference` berisi `"status": "NO_ACTIVE_MODEL"` atau
`model_version: NO_ACTIVE_MODEL`; kolom risiko di `fact_claim` kosong; `cek.py` menandai model belum ACTIVE.

**Kemungkinan penyebab.** Full load pertama memang berjalan tanpa model (urutan bootstrap: `make full` sebelum
`make train`); training dijalankan tanpa `--activate`; registry berada di DB lain.

**Diagnosis.**

```bash
.venv/bin/python - <<'PY'
from msig_de.db import read_sql
print(read_sql("""
SELECT model_name, model_version, status, activated_at
FROM governance.model_registry ORDER BY model_name, trained_at DESC
""").to_string())
PY
```

Expected: satu versi `ACTIVE` untuk `batch_anomaly_iforest` dan satu untuk `claim_risk_classifier`. Contoh nyata
2026-12-13: `v20261202064039` dan `v20261202064042` ACTIVE; versi lain `CANDIDATE`.

**Resolusi aman.** Latih dan aktifkan (Lifecycle C). **Perhatian — mengubah database dan mengganti model produksi:**
`.venv/bin/python 06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py --activate` dan
`.venv/bin/python 08_AI_Integration/step13_train_claim_risk_model.py --activate` (atau `make train`). Aktivasi model
adalah keputusan trainer/pemilik model. Tanpa `--activate`, versi baru hanya `CANDIDATE`.

**Re-validation.** Query di atas menampilkan versi ACTIVE; run berikutnya menulis `model_version` ke
`staging.enriched_claims`.

### S10 — Anomaly score tidak tersedia

**Gejala.** Tidak ada baris untuk tanggal batch tertentu di `monitoring.anomaly_results`; panel Grafana "IForest score"
kosong; halaman Streamlit "Anomali & Baseline" kosong.

**Kemungkinan penyebab.** `monitoring.batch_metrics` belum berisi tanggal tersebut (task `batch_metrics` belum jalan
atau batch tidak berisi klaim); model anomaly tidak ACTIVE ([S09](#s09--model-tidak-active--no_active_model)); file
artifact model tidak ada di `08_AI_Integration/models/batch_anomaly_iforest/<version>/`.

**Diagnosis.**

```bash
.venv/bin/python - <<'PY'
from msig_de.db import read_sql
print(read_sql("""
SELECT b.batch_date, b.claim_count, b.computed_run_id,
       a.detector, a.model_version, a.anomaly_score, a.threshold, a.is_anomaly, a.review_status
FROM monitoring.batch_metrics b
LEFT JOIN monitoring.anomaly_results a USING (batch_date)
ORDER BY b.batch_date DESC, a.detector LIMIT 6
""").to_string())
PY
```

Expected: setiap `batch_date` punya dua detector, yaitu `isolation_forest` (versi model aktif) dan `robust_seasonal`
(`rules-v1`, threshold 3.5). Contoh nyata 2026-08-04: IF score `-0.1615` vs threshold `0.0475` → tidak anomali.

**Interpretasi.** Skor Isolation Forest = `-decision_function`; makin tinggi makin anomali. Skor ini **bukan
probabilitas**, jadi nilai negatif normal.

**Resolusi aman.** Bila `batch_metrics` kosong, jalankan run pipeline (Lifecycle D). Bila model tidak aktif, ikuti S09.
Bila artifact hilang, latih ulang (S09), jangan menyalin artifact dari mesin lain tanpa mencocokkan `artifact_sha256` di
registry.

**Re-validation.** Query di atas menampilkan kedua detector untuk tanggal batch terbaru.

### S11 — LLM response invalid / OFFLINE_MOCK_FALLBACK

**Gejala.** `governance.llm_interactions.validation_status = 'INVALID'`, atau `mode = 'OFFLINE_MOCK_FALLBACK'` padahal
`LLM_MODE=REAL_API`; diagnosis lambat (REAL_API pernah tercatat 37–135 detik).

**Kemungkinan penyebab.** API key salah atau kredit habis; timeout; output terpotong (`finish_reason=length`); JSON tidak
sesuai schema `DiagnosisModel` (field wajib hilang, severity di luar `LOW/MEDIUM/HIGH/CRITICAL`).

**Diagnosis.**

```bash
.venv/bin/python - <<'PY'
from msig_de.db import read_sql
print(read_sql("""
SELECT interaction_id, run_id, mode, provider, model, validation_status,
       left(validation_errors::text, 160) AS validation_errors, attempts, latency_ms
FROM governance.llm_interactions ORDER BY created_at DESC LIMIT 5
""").to_string())
PY
```

Untuk memvalidasi ulang semua output LLM yang tersimpan dan menjalankan kasus adversarial tanpa memanggil API:

```bash
.venv/bin/python 08_AI_Integration/step18_validate_ai_output.py
```

Script ini membaca `governance.llm_interactions` (tidak menulis database) dan menulis hasilnya ke
`08_AI_Integration/outputs/ai_output_validation.json` (file tersebut ditimpa). Evidence validator: `15_Execution_Evidence/08_ai/step18_validate_ai_output.json` (kasus valid, markdown-wrapped,
malformed JSON, missing keys, bad severity, SQL destruktif, injeksi).

**Interpretasi.** `diagnose()` di [`msig_de/llm.py`](../msig_de/llm.py) mencoba REAL_API sampai
`llm.max_retries + 1` kali. Bila semua gagal, diagnosis dibuat oleh mock deterministik dan `mode` dicatat
`OFFLINE_MOCK_FALLBACK`. Pipeline tetap aman karena LLM tidak punya akses tulis dan hasilnya selalu masuk human review.

**Resolusi aman.** Untuk kelas/offline, pakai `LLM_MODE=OFFLINE_MOCK` (default). Untuk REAL_API, periksa key dan kredit
provider (`LLM_PROVIDER=openrouter|anthropic`). Jangan menghapus baris `INVALID`; baris itu adalah audit trail.

**Re-validation.** Incident berikutnya menghasilkan baris `validation_status = 'VALID'` dengan `mode` yang diharapkan.

---

## 6. Orchestration (Airflow)

### S12 — Airflow DAG tidak muncul

**Gejala.** DAG `msig_0x_...` tidak tampil di UI `http://127.0.0.1:8080`, atau ada banner import error.

**Diagnosis.**

```bash
bash 09_Airflow_Orchestration/airflow.sh status
bash 09_Airflow_Orchestration/airflow.sh cli dags list-import-errors
bash 09_Airflow_Orchestration/airflow.sh cli dags list
```

Expected (2026-12-13): `status` mengembalikan JSON health dengan `"metadatabase": {"status": "healthy"}` dan scheduler
`healthy`; `list-import-errors` → `No data found`; `dags list` menampilkan lima DAG `msig_01_basic_etl`,
`msig_02_incremental_watermark`, `msig_03_data_quality`, `msig_04_main_ai_pipeline`, `msig_05_model_training`.

**Kemungkinan penyebab.** Scheduler belum memindai folder (interval `AIRFLOW__SCHEDULER__DAG_DIR_LIST_INTERVAL=30` detik
di `airflow.sh`); syntax error di file DAG; Airflow dijalankan tanpa `airflow.sh` sehingga `AIRFLOW_HOME` menunjuk
`~/airflow`.

**Resolusi aman.** Tunggu ±30 detik; perbaiki import error yang dilaporkan (`.venv-airflow/bin/python -m py_compile
09_Airflow_Orchestration/dags/<file>.py`); selalu menjalankan Airflow lewat `bash 09_Airflow_Orchestration/airflow.sh
start`. DAG baru dalam kondisi paused (`is_paused = True`); aktifkan dari UI bila memang akan dijalankan.

**Re-validation.** `dags list` menampilkan kelima DAG; test DagBag non-integration lulus:
`.venv/bin/python -m pytest 14_Testing/tests/test_airflow_dags.py -q` (3 passed pada 2026-12-13).

### S13 — Task Airflow queued selamanya / webserver crash (macOS)

**Gejala.** Task tetap `queued`; log `'QueuedLocalWorker' object has no attribute 'wrapper'`; webserver worker
`SIGSEGV`; `Address already in use :8793`.

**Penyebab.** macOS memakai start method `spawn` (LocalExecutor butuh `fork`) dan C-extension `setproctitle` crash setelah
fork. Workaround ada di `09_Airflow_Orchestration/macos_workaround/` (`setproctitle_shim.py`, `msig_macos_fork.py`) dan
dipasang oleh `airflow.sh init` di macOS. Port 8793 adalah log-server Airflow yang tertinggal.

**Diagnosis.**

```bash
ls .venv-airflow/lib/python3.11/site-packages/ | grep -E 'msig_macos_fork|setproctitle'
tail -n 50 09_Airflow_Orchestration/airflow_home/logs/scheduler.out
lsof -iTCP:8793 -sTCP:LISTEN
```

Expected di macOS: `msig_macos_fork.pth`, `msig_macos_fork.py`, `setproctitle.py` ada.

**Resolusi aman.** `bash 09_Airflow_Orchestration/airflow.sh stop` (membersihkan port 8080 dan 8793), lalu
`bash 09_Airflow_Orchestration/airflow.sh init` (idempoten; memasang workaround) dan `bash 09_Airflow_Orchestration/airflow.sh start`.
Windows native tidak didukung untuk Airflow; gunakan WSL2 atau demo trainer.

**Re-validation.** `bash 09_Airflow_Orchestration/airflow.sh status` → scheduler `healthy`; trigger DAG uji di UI
menyelesaikan task.

### S22 — Run tertahan RUNNING

**Gejala.** Baris `monitoring.pipeline_runs` berstatus `RUNNING` jauh setelah run seharusnya selesai; Streamlit menolak
eksekusi dengan `BLOCKED "Pipeline lain masih RUNNING"` (hanya untuk RUNNING yang dimulai kurang dari 3 jam lalu,
`12_Application/learning/exec_control.py`).

**Diagnosis.**

```bash
.venv/bin/python - <<'PY'
from msig_de.db import read_sql
print(read_sql("""
SELECT run_id, orchestrator, run_type, started_at, now() - started_at AS age
FROM monitoring.pipeline_runs WHERE status = 'RUNNING'
""").to_string())
PY
```

Contoh nyata 2026-12-13: `dag2_incremental_no_changes__143516` (orchestrator `airflow`, dimulai 2026-12-02) masih
`RUNNING`. Penyebabnya keterbatasan yang diketahui. Di DAG `msig_02_incremental_watermark`, `ShortCircuitOperator`
`has_changes` men-skip semua task hilir (termasuk `finalize`) bila tidak ada perubahan, sehingga status run tidak pernah
ditutup. DAG `msig_01`–`msig_03` juga tidak punya failure path, sehingga run yang gagal di DAG tersebut tetap `RUNNING`.

**Resolusi aman.** Pastikan tidak ada proses yang benar-benar berjalan (`bash 09_Airflow_Orchestration/airflow.sh status`,
UI Airflow). Run RUNNING yang berusia lebih dari 3 jam tidak memblokir Streamlit. Jangan mengubah statusnya dengan UPDATE
manual tanpa persetujuan trainer; bila perlu ditutup, catat alasan di audit.

**Re-validation.** Query di atas tidak menampilkan run baru yang tertahan.

### S26 — Dua run bersamaan

**Gejala.** Watermark melompat, reconciliation FAIL, atau `"idempotent": false` pada rerun.

**Penyebab.** Runner Python (`step05`, `make incremental`, tombol Streamlit) dan DAG Airflow berjalan bersamaan pada DB
yang sama dan berbagi state watermark. DAG `msig_02` dan `msig_04` memakai `max_active_runs=1`, tetapi itu tidak
mencegah runner Python berjalan paralel.

**Diagnosis.** Query S22 (status RUNNING) dan `orchestrator` pada lima run terakhir (query S19 langkah 1).

**Resolusi aman.** Hentikan salah satu jalur: pause DAG di UI Airflow selama praktikum runner Python, atau sebaliknya.
Lalu jalankan run baru.

**Re-validation.** `step05 --rerun` menghasilkan `rerun_extracted: 0` dan `"idempotent": true`.

---

## 7. Observability (exporter, Prometheus, Grafana)

> **Istilah singkat.** *Exporter* = proses yang membaca tabel monitoring lalu menyajikan metric di `/metrics`.
> *Scrape* = Prometheus menarik metric secara berkala (setiap 15 detik). *Target* = alamat yang di-scrape.

### S14 — Exporter tidak dapat diakses

**Gejala.** `curl http://127.0.0.1:9108/metrics` gagal; target `msig_pipeline_exporter` DOWN; halaman Streamlit "System
Health & Tools" menunjukkan exporter DOWN.

**Diagnosis.**

```bash
bash 13_Infrastructure/native/observability.sh status
curl -s http://127.0.0.1:9108/metrics | grep -c '^# TYPE msig_'
tail -n 30 13_Infrastructure/runtime/logs/exporter.out
```

Expected (2026-12-13): `exporter: HTTP 200`, `prometheus: HTTP 200`, `grafana: HTTP 200`; jumlah metric family
`msig_*` = 31 (sama dengan `15_Execution_Evidence/07_reliability/observability_verification.json`).

**Kemungkinan penyebab.** Exporter belum di-start; DB mati (metric `msig_exporter_db_up = 0`, alert
`ExporterDatabaseDown`); port 9108 dipakai proses lain.

**Resolusi aman.** `bash 13_Infrastructure/native/observability.sh start` (Lifecycle E). Bila DB mati, selesaikan S01
dulu. Exporter hanya membaca DB.

**Re-validation.** `curl -s 'http://127.0.0.1:9090/api/v1/query?query=msig_exporter_db_up'` → nilai `"1"`.

### S15 — Prometheus target DOWN

**Diagnosis.**

```bash
curl -s http://127.0.0.1:9090/-/healthy
curl -s http://127.0.0.1:9090/api/v1/targets | .venv/bin/python -c "import json,sys; [print(t['labels']['job'], t['health'], t['scrapeUrl'], t.get('lastError','')) for t in json.load(sys.stdin)['data']['activeTargets']]"
promtool check config 13_Infrastructure/prometheus/prometheus.yml
```

Expected (2026-12-13): `msig_pipeline_exporter up http://localhost:9108/metrics` dan
`prometheus up http://localhost:9090/metrics`; `promtool` → `SUCCESS: 10 rules found` untuk `alert_rules.yml` dan
`SUCCESS: 0 rules found` untuk `praktikum_rules.yml` (kosong, menunggu latihan M4.5).

**Kemungkinan penyebab.** Exporter mati (S14); YAML rule latihan tidak valid sehingga reload gagal; Prometheus dijalankan
dengan config lain.

**Resolusi aman.** Perbaiki penyebab di S14. Bila `praktikum_rules.yml` rusak, kembalikan isinya ke `groups: []` lalu
reload: `curl -X POST http://127.0.0.1:9090/-/reload` (Prometheus dijalankan dengan `--web.enable-lifecycle`).

**Re-validation.** Kedua target `up`; `curl -s http://127.0.0.1:9090/api/v1/rules` menampilkan 10 alert rule dan
4 recording rule dengan `health: ok`.

### S16 — Grafana No data / gagal start

**Gejala.** Panel menampilkan "No data"; Grafana tidak start (`did not find expected ','` di provisioning, atau
`could not find config defaults` di Linux).

**Diagnosis.**

```bash
curl -s http://127.0.0.1:3000/api/health
curl -s 'http://127.0.0.1:9090/api/v1/query?query=msig_pipeline_runs_total'
tail -n 50 13_Infrastructure/runtime/logs/grafana.out
```

Expected: `{"database": "ok", ...}`; query Prometheus mengembalikan `"status":"success"` dengan hasil tidak kosong.

**Kemungkinan penyebab.**
1. Prometheus tidak punya data (S14/S15). Panel datasource `prometheus` kosong.
2. Panel datasource `monitoringdb` (PostgreSQL, login `msig_grafana_reader`) kosong karena tabel monitoring belum terisi
   (belum ada run) atau `GRAFANA_PG_PASSWORD` salah.
3. Rentang waktu dashboard tidak mencakup run terakhir. Dashboard refresh setiap 30 detik.
4. Gagal start: YAML provisioning memakai flow mapping `{...}` dengan `${VAR}` (sudah diperbaiki ke block style), atau di
   Linux Grafana terpasang di lokasi non-standar.

**Resolusi aman.** Selesaikan S14/S15; jalankan minimal satu run pipeline; perbesar rentang waktu dashboard. Linux:
tambahkan `GRAFANA_HOME=<folder share/grafana>` ke `.env`, lalu `observability.sh stop` dan `start`.

**Re-validation.** Dashboard "1. Pipeline Overview" menampilkan "Last run success" dan "Runs by final status".

### S23 — Alert OpenCriticalIncident terus firing

**Gejala.** `curl -s http://127.0.0.1:9090/api/v1/alerts` selalu menampilkan `OpenCriticalIncident firing`.

**Diagnosis.**

```bash
.venv/bin/python - <<'PY'
from msig_de.db import read_sql
print(read_sql("""
SELECT i.status AS incident_status, i.severity, h.item_type, h.status AS review_status, count(*)
FROM monitoring.incidents i
LEFT JOIN governance.human_review h ON h.item_type = 'INCIDENT' AND h.item_ref = i.incident_id::text
GROUP BY 1, 2, 3, 4 ORDER BY 1, 2
""").to_string())
PY
```

Contoh nyata 2026-12-13: 21 incident `IN_REVIEW`, review `PENDING`, sehingga alert tetap firing. Ini **perilaku yang
benar** selama belum ada keputusan manusia.

**Resolusi aman.** Putuskan review sesuai [runbook_incidents.md](runbook_incidents.md):
`.venv/bin/python -m msig_de.incidents review --review-id <N> --decision APPROVED --reviewer <NAMA>`
(atau halaman Streamlit "F. Monitoring & Observability → Incident & Human Review"). **Perhatian — mengubah database:**
item INCIDENT yang APPROVED menjadi `RESOLVED`, sedangkan REJECTED kembali `OPEN`; keduanya ditulis ke audit log.

**Re-validation.** Setelah semua incident CRITICAL selesai, alert berhenti firing pada evaluasi berikutnya (interval 15 detik).

---

## 8. Streamlit dan praktikum

### S17 — Streamlit tidak menampilkan output

**Gejala.** Halaman kosong, status `EVIDENCE NOT AVAILABLE`, "Query gagal / tabel belum tersedia", tombol eksekusi
abu-abu, "Trainer Mode tidak tersedia".

**Diagnosis.**

```bash
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8501/_stcore/health
.venv/bin/python -m pytest 14_Testing/tests/test_learning.py 14_Testing/tests/test_app_pages.py -q
```

Expected (2026-12-13): `200`; `97 passed` (test ini read-only terhadap DB lokal dan tidak menekan tombol tulis).

| Sub-gejala | Penyebab | Resolusi aman |
|---|---|---|
| `EVIDENCE NOT AVAILABLE` | Belum ada run/evidence untuk Run ID itu, atau service mati. Status ini **bukan** FAILED (lihat `12_Application/learning/status.py`) | Jalankan step terkait; pilih Run ID lain di "D. End-to-End Pipeline Execution → Step 5–13 per Run ID" |
| Hitungan staging 0 untuk run lama | Staging/warehouse hanya menyimpan state terkini (diberi label CURRENT STATE) | Perilaku yang diharapkan |
| "Query gagal / tabel belum tersedia" | Schema/full load belum ada | S02 |
| "System Health & Tools" menunjukkan DOWN | Observability/Airflow mati | S14, S12 |
| "Trainer Mode tidak tersedia" | `.env` tanpa `MSIG_TRAINER_LOCAL=1` atau `MSIG_TRAINER_PASSWORD_HASH`, atau server tidak di `127.0.0.1` | Trainer mengisi variabel tersebut lalu restart `make app` |
| Tombol eksekusi abu-abu + status RUNNING | Lock grup dipakai sesi lain; lock basi dibersihkan otomatis | Tunggu |
| BLOCKED "Pipeline lain masih RUNNING" | Ada RUNNING kurang dari 3 jam di `monitoring.pipeline_runs` | S22 |
| Status modul NOT RUN | Checker belum dijalankan dari Streamlit | Klik ▶ di tab Validasi halaman "E. Workshop M1–M8 → Modul M1–M8 + cek.py" |
| `PSEUDONYM_SALT belum diset` di demo masking | Variabel kosong | S04 |
| Port 8501 dipakai | Streamlit lama masih berjalan | S21 |

**Resolusi aman (restart).** `make app` menjalankan `.venv/bin/streamlit run 12_Application/app.py --server.port 8501
--server.address 127.0.0.1`. Riwayat eksekusi tombol tersimpan di `13_Infrastructure/runtime/app/exec_history.jsonl`.

**Re-validation.** Health `200`; test di atas lulus; halaman menampilkan data untuk Run ID terbaru.

### S18 — cek.py menghasilkan GAGAL

**Gejala.** `python 17_Praktikum/cek.py M<n>` menampilkan `❌` dan exit code 1.

**Diagnosis.**

```bash
.venv/bin/python 17_Praktikum/cek.py M1
.venv/bin/python 17_Praktikum/cek.py M1 --json /tmp/cek_m1.json
```

Checker hanya **membaca** database (transaksi read-only/ROLLBACK). Setiap baris GAGAL disertai `petunjuk` yang menunjuk ke
exercise ID di LAB.

**Interpretasi.** Ada dua jenis GAGAL:
1. **Prasyarat infrastruktur** (misalnya `Data source dimuat`, `Full load SUCCESS`, `Model ... ACTIVE`). Selesaikan
   gejala sistem terkait di dokumen ini (S02, S09, ...).
2. **Latihan peserta belum selesai** (file di `latihan/` masih template, masih ada kata `TODO`, kolom hasil `?column?`).
   Ini normal sebelum peserta mengerjakan. Pada 2026-12-13, `cek.py semua` terhadap folder `latihan/` yang belum diisi
   menghasilkan GAGAL di banyak item latihan, sementara item infrastruktur (data dimuat, full load, rekonsiliasi,
   incremental, watermark, skenario A–V3) LULUS.
3. `LEWATI` berarti item tidak berlaku di jalur/OS Anda (misalnya rule Prometheus latihan belum disalin, atau Airflow di
   Windows). Ini bukan kegagalan.

**Resolusi aman.** Untuk GAGAL latihan, ikuti tabel "Langkah 8 — Troubleshooting" di LAB modul terkait
(`17_Praktikum/M*/LAB.md`). Penyebab umum: terminal tidak berada di root project, file belum disimpan, SQL ditempel bersama
teks penjelasan AI, atau baris penanda `TODO` belum dihapus. Dokumen ini sengaja tidak memuat jawaban latihan.

> **TRAINER ONLY.** Untuk memverifikasi bahwa infrastruktur kelas benar, jalankan `cek.py semua --kunci`; kunci jawaban
> ada di `17_Praktikum/*/kunci/` dan panduan di `CATATAN_TRAINER.md`. Pada 2026-12-13 hasilnya 78 LULUS, 2 GAGAL, 1 LEWATI.
> Dua GAGAL bergantung pada state yang dibuat peserta (rule `MSIG_EXTRA_RULES` dievaluasi pipeline, role latihan M6.3),
> bukan kesalahan kunci.

**Re-validation.** Jalankan ulang `cek.py M<n>`; item yang diperbaiki menjadi `✅`.

---

## 9. Instalasi dan platform

### S21 — Port sudah dipakai

**Gejala.** `Address already in use` untuk 8080 (Airflow), 8793 (log-server Airflow), 9090 (Prometheus), 3000 (Grafana),
9108 (exporter), atau 8501 (Streamlit).

**Diagnosis.**

```bash
for p in 8080 8793 9090 3000 9108 8501; do echo "== $p"; lsof -iTCP:$p -sTCP:LISTEN; done
```

**Resolusi aman.** Bila prosesnya adalah instance project yang sudah berjalan, pakai instance itu (tidak perlu start ulang).
Bila proses lama/yatim: `bash 13_Infrastructure/native/observability.sh stop` atau `bash 09_Airflow_Orchestration/airflow.sh stop`.
Linux dengan Prometheus/Grafana dari apt: `sudo systemctl stop prometheus grafana-server`.

**Re-validation.** Health check service terkait (S12, S14, S15, S16, S17) mengembalikan 200.

### S24 — pip install gagal

| Gejala | Penyebab | Perbaikan (sudah diterapkan di `requirements.txt`) |
|---|---|---|
| `ResolutionImpossible` | great_expectations 1.x butuh `pandas<2.2` | `pandas>=2.1,<2.3` |
| `No module named 'pkg_resources'` (ydata-profiling) | setuptools ≥ 81 menghapus `pkg_resources` | `setuptools<81` |

**Diagnosis.** `.venv/bin/python -m pip check` dan `.venv/bin/python --version` (harus 3.11.x).
**Resolusi aman.** `.venv/bin/python -m pip install -r requirements.txt` di venv yang benar (`make setup`).
**Re-validation.** `cek_lingkungan.py` → `✅ Library terpasang — semua OK`.

### S25 — Backup retensi gagal (pg_dump)

**Gejala.** `step19b_retention_and_backup.py` melaporkan `"backup": {"status": "FAILED", ...}` atau `pg_dump` tidak ditemukan.

**Diagnosis.** `pg_dump --version` dan `which pg_dump`.

**Resolusi aman.** Tambahkan folder `bin` PostgreSQL ke `PATH` (Windows: `C:\Program Files\PostgreSQL\16\bin`), atau jalankan
dengan `--no-backup`. Sejak perbaikan 2026-12-13, script memeriksa `pg_dump`/`pg_restore` lebih dulu dan membatalkan
`--apply` bila backup gagal, sehingga purge tidak terjadi tanpa backup. **Perhatian — mengubah database:** `--apply`
menghapus baris staging/quarantine dan folder runtime milik run yang lebih tua dari 30 hari, serta detail `monitoring.metrics` yang lebih tua dari 180 hari (`retention` di `config.yaml`). Default-nya dry-run.

**Re-validation.** Jalankan dry-run (default). Laporan JSON di `15_Execution_Evidence/10_governance/retention_backup_<ts>.json`
berisi `"backup": {"status": "OK", ...}`.

---

## 10. Riwayat masalah nyata saat build

Masalah berikut benar-benar terjadi saat project dibangun (2026-12-02 s/d 2026-12-13) dan sudah diperbaiki. Tabel ini
berguna bila Anda melihat gejala yang sama di environment lain atau pada versi kode lama.

| Gejala | Penyebab | Perbaikan (file) |
|---|---|---|
| `TypeError: immutabledict is not a sequence` saat menjalankan file SQL | psycopg2 menganggap `%` di `LIKE '%@%'` sebagai placeholder | eksekusi via raw DBAPI cursor tanpa parameter ([`msig_de/db.py`](../msig_de/db.py) `run_sql_file`) |
| ydata full mode `'float' object has no attribute 'ndim'` | inkompatibilitas chi-square scipy/ydata; `NUMERIC` datang sebagai `Decimal` | konversi Decimal→float + `chi_squared_threshold: 0.0` (`06_Data_Quality_Anomaly_Detection/step08_profile_data.py`) |
| Grafana gagal start: `dashboards.yml ... did not find expected ','` | interpolasi `${VAR}` di flow mapping YAML `{...}` | block style YAML |
| Diagnosis LLM selalu `OFFLINE_MOCK_FALLBACK` | reasoning model memakai `max_tokens=2000` sehingga JSON terpotong | `max_tokens=8000`, `reasoning.effort=low`, cek `finish_reason` ([`msig_de/llm.py`](../msig_de/llm.py)) |
| `permission denied for table reconciliation` | grant `msig_publisher` kurang `DELETE` (baris ditulis ulang per run); kegagalan ditangkap jalur incident | `DELETE` pada schema monitoring untuk `msig_publisher` (`03_Database_Setup/sql/07_roles_and_grants.sql`) |
| Semua payment/person dianggap duplicate pada rerun | rule membandingkan dengan warehouse tanpa memeriksa id yang sama | duplicate = key sama **dengan id berbeda** ([`msig_de/quality.py`](../msig_de/quality.py)) |
| False positive anomali Juli–Agustus 2026 | arrival tail pasca-histori (hanya late arrival) | snapshot as-of `history_end` + simulation clock ([`msig_de/synthetic.py`](../msig_de/synthetic.py), [`msig_de/simulator.py`](../msig_de/simulator.py)) |
| `[PostHog] analytics` di log | telemetry Great Expectations | `GX_ANALYTICS_ENABLED=False` ([`msig_de/__init__.py`](../msig_de/__init__.py)) |
| `~/airflow` muncul di home | perintah Airflow tanpa `AIRFLOW_HOME` | selalu lewat `airflow.sh` |
| `--- Logging error ---`, baris log hilang (sebelum 2026-12-03) | log JSON dengan angka ≥ 10 digit | diperbaiki di [`msig_de/logging_utils.py`](../msig_de/logging_utils.py); log lama di `15_Execution_Evidence` masih memuat pesan tersebut |
| Mock LLM selalu menyalahkan Data Quality | `build_payload()` membuang `log_excerpt` sebelum mock dipanggil | mock menerima log tersanitasi + keputusan gate eksplisit (2026-12-13, [`msig_de/llm.py`](../msig_de/llm.py)) |
| Task `NO_RETRY` tetap di-retry 1x oleh Airflow | default `retries: 1` di DAG | `pipeline_task()` memberi `retries=0` untuk `NO_RETRY_TASKS` (2026-12-13, `09_Airflow_Orchestration/dags/msig_common.py`) |
| `st.dataframe(height=None)` ditolak Streamlit 1.49 | perubahan API Streamlit | diperbaiki di view Streamlit (QA 2026-12-13, `12_Application/QA_REPORT.md`) |

Gejala Airflow macOS (`SIGSEGV`, `queued`, port 8793) dibahas di [S13](#s13--task-airflow-queued-selamanya--webserver-crash-macos);
masalah instalasi di [S24](#s24--pip-install-gagal).

---

## 11. Langkah berikutnya

- Masalah sudah teridentifikasi sebagai incident yang perlu keputusan manusia → [runbook_incidents.md](runbook_incidents.md).
- Masalah ternyata keterbatasan desain → [known_limitations.md](known_limitations.md).
- Ingin membandingkan dengan hasil verifikasi resmi → [technical_validation_report.md](technical_validation_report.md).
- Perlu memahami alur lengkap sebuah task → [MASTER walkthrough Bab 7](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#7-daily-ai-enabled-pipeline),
  [Bab 11 (Observability)](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#11-monitoring-dan-observability),
  [Bab 12 (Incident)](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#12-incident-human-review-dan-safe-rerun).
- Contoh satu batch yang gagal dari awal sampai akhir → [WORKED_EXAMPLES.md](WORKED_EXAMPLES.md) (Example B dan E).
