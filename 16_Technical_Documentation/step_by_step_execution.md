# Step-by-Step Execution Runbook

Runbook ini adalah urutan eksekusi lengkap dari **environment yang baru di-install** sampai seluruh sistem berjalan:
data sintetis dan database (Lifecycle B), full load pertama, training model (Lifecycle C), incremental load
(Lifecycle D), Airflow, monitoring dan Streamlit (Lifecycle E), serta eksekusi workshop M1–M8 (Lifecycle F). Setiap
langkah memakai format yang sama sehingga bisa diikuti satu per satu, termasuk perintah yang persis, call chain,
output, query verifikasi, dan kriteria sukses.

**Audience:** Data Engineer baru, trainer, tim operasional/handover.

**Prerequisites:** [environment_setup.md](environment_setup.md) selesai sampai §8 (Python 3.11, `.venv`, `.env`
terisi, PostgreSQL menerima koneksi). Untuk bagian Airflow/monitoring: §9–§10 dokumen tersebut.

**Last verified:** 2026-12-13

> **Status verifikasi.** Semua perintah diturunkan dari `Makefile` (diverifikasi dengan `make -n <target>`) dan dari
> argparse setiap skrip (dibaca dari kode). Output "aktual" diambil dari evidence di `15_Execution_Evidence/` atau
> query read-only ke database mesin build pada 2026-12-13. Perintah yang mengubah state (**generate, db, load, full,
> train, incremental, scenarios, governance, retention, Airflow trigger**) **tidak** dijalankan ulang saat penyusunan
> dokumen ini; hasilnya berasal dari evidence eksekusi sebelumnya (EXECUTION VERIFIED oleh evidence, bukan dijalankan
> ulang). Angka row count dapat sedikit berbeda antar run (timestamp, simulasi).

---

## Daftar Isi

0. [Konvensi, istilah, dan peta eksekusi](#0-konvensi-istilah-dan-peta-eksekusi)
1. [Bagian B — Initial Environment Setup](#1-bagian-b--initial-environment-setup)
2. [Bagian D1 — Full load pertama](#2-bagian-d1--full-load-pertama)
3. [Bagian C — Model Development and Training](#3-bagian-c--model-development-and-training)
4. [Bagian D — Operational Pipeline: incremental dan failure](#4-bagian-d--operational-pipeline-incremental-dan-failure)
5. [Bagian E1 — Airflow](#5-bagian-e1--airflow)
6. [Bagian E2 — Monitoring](#6-bagian-e2--monitoring)
7. [Bagian E3 — Streamlit](#7-bagian-e3--streamlit)
8. [Bagian F — Workshop execution M1–M8](#8-bagian-f--workshop-execution-m1m8)
9. [Shutdown, rerun, dan reset](#9-shutdown-rerun-dan-reset)
10. [Checklist akhir](#10-checklist-akhir)

---

## 0. Konvensi, istilah, dan peta eksekusi

### 0.1 Konvensi

- **Working directory**: semua perintah dijalankan dari **root proyek** `MSIG_AI_DATA_ENGINEERING_END_TO_END_V2/`.
- **Environment**: `.venv` = interpreter `.venv/bin/python` (pipeline, training, test, Streamlit). `.venv-airflow` hanya
  dipanggil lewat `bash 09_Airflow_Orchestration/airflow.sh`. Perintah ditulis dengan path eksplisit, jadi tidak perlu
  `source .venv/bin/activate`.
- **OS**: blok `bash` berlaku untuk macOS, Linux, dan WSL2. Windows native (PowerShell) tidak punya `make`/`bash`:
  jalankan baris Python yang ditampilkan di bawah "Apa yang terjadi" dengan `.venv\Scripts\python`. Bagian Airflow
  dan monitoring tidak didukung di Windows native.
- **Query verifikasi read-only**: semua query di runbook dijalankan dengan helper berikut (aman, hanya SELECT, tanpa
  perlu `psql`). Ganti teks SQL di argumen terakhir:

```bash
.venv/bin/python -c "import sys; from msig_de.db import read_sql; print(read_sql(sys.argv[1]).to_string())" "SELECT 1 AS ok"
```

### 0.2 Istilah

| Istilah | Definisi singkat |
|---|---|
| **Run ID** | Identitas satu eksekusi pipeline, mis. `full_20261213T043808_a3d34b` (FULL) atau `inc_...` (INCREMENTAL). Dibuat `msig_de.runtime.new_run_id`, dicatat di `monitoring.pipeline_runs`. |
| **Full load** | Memproses seluruh data source tanpa melihat watermark lama, lalu meng-commit watermark baru. |
| **Incremental load** | Memproses hanya perubahan sejak watermark yang sudah di-commit. |
| **Watermark** | Penanda posisi terakhir yang sudah diproses per tabel: pasangan komposit (`updated_at`, primary key) di `monitoring.watermarks`. |
| **Quality gate** | Keputusan PASS / PASS_WITH_WARNINGS / FAIL setelah data quality check; FAIL memblokir publikasi ke warehouse. |
| **Model registry** | Tabel `governance.model_registry` yang mencatat versi model, hash artefak, dan status CANDIDATE / ACTIVE / RETIRED. |
| **Idempotent** | Menjalankan ulang tanpa data baru tidak mengubah hasil (0 baris diekstrak, warehouse sama). |
| **Destruktif** | Perintah yang menghapus data (DROP/TRUNCATE). Ditandai ⚠️ di runbook ini. |

### 0.3 Peta eksekusi

Urutan runtime **berbeda** dari urutan nomor skrip (`stepNN`) dan dari urutan modul workshop. Nomor skrip mengikuti
alur cerita; folder mengikuti modul. Definisi lifecycle A–F: [EXECUTION_LIFECYCLES.md](EXECUTION_LIFECYCLES.md).

```mermaid
flowchart TD
  B1[B1 cek_lingkungan] --> B2[B2 make setup]
  B2 --> B3[B3 make data · step01]
  B3 --> B4[B4 make db - DESTRUKTIF · step02 + create_readonly_logins]
  B4 --> B5[B5 make load · step03 - TRUNCATE source]
  B5 --> D1[D1 make full · step04, model belum ada]
  D1 --> C1[C1 train anomaly · step11 --activate]
  D1 --> C2[C2 train risk · step13 --activate]
  C1 --> D2[D2 make incremental · step05]
  C2 --> D2
  D2 --> E[E1 Airflow / E2 Monitoring / E3 Streamlit]
  D2 --> F[F Workshop M1-M8 · cek.py, step06..step20]
```

Mengapa full load dijalankan **sebelum** training: model anomali dilatih dari `monitoring.batch_metrics` dan model
risiko dari `warehouse.fact_*` + `staging.stg_claim_investigation_outcomes`; keduanya baru terisi setelah full load.
Akibatnya full load pertama berjalan tanpa model aktif: task `anomaly_inference` dan `claim_risk_classification` tetap
SUCCESS dengan status `NO_ACTIVE_MODEL` (`msig_de/anomaly_model.py::infer`, `msig_de/risk.py::score_run`).

### 0.4 Apa yang dijalankan setiap target Makefile

Diverifikasi dengan `make -n <target>` (2026-12-13). `PY := .venv/bin/python`, default `VERSION=v1`, `SIZE=medium`.

| Target | Perintah aktual | Lifecycle | Mengubah state? |
|---|---|---|---|
| `setup` | `python3.11 -m venv .venv && .venv/bin/python -m pip install -U pip && ... -r requirements.txt && ... -e .`; `test -f .env \|\| cp .env.example .env` | B | file lokal |
| `data` | `.venv/bin/python 02_Synthetic_Data/step01_generate_synthetic_data.py --all` | B | file CSV |
| `data-large` | `... step01_generate_synthetic_data.py --version v1 --size large` | B/F (M2) | file CSV |
| `db` ⚠️ | `... 03_Database_Setup/step02_create_database_schema.py --reset --bench`; `... 13_Infrastructure/native/create_readonly_logins.py` | B | **DROP SCHEMA CASCADE** |
| `load` ⚠️ | `... 03_Database_Setup/step03_load_source_data.py --version $(VERSION) --size $(SIZE)` | B | **TRUNCATE source.*** |
| `full` | `... 04_Data_Engineering_Fundamentals/step04_full_load.py` | D | staging/warehouse/monitoring |
| `train` | `... 06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py --activate`; `... 08_AI_Integration/step13_train_claim_risk_model.py --activate` | C | registry + **aktivasi model** |
| `bootstrap` ⚠️ | `data db load full train` berurutan (tidak termasuk `setup`) | B+D+C | semua di atas |
| `incremental` | `... step05_incremental_load.py --simulate 1 --rerun` | D | source (simulasi) + pipeline |
| `profile` | `... step08_profile_data.py --mode minimal`; `... --mode full --tables claims --sample 8000` | F (M3) | file HTML |
| `dq` | `... step10_validate_data_quality.py` | F (M3) | menjalankan ulang GX + gate untuk run terakhir |
| `detect` | `... step12_detect_anomaly.py` | F (M3/M5) | `monitoring.anomaly_results` |
| `enrich` | `... step14_enrich_claim_data.py` | F (M5) | `staging.enriched_claims` run terakhir |
| `diagnose` | `... step17_analyze_incident.py` | F (M5) | incident + `governance.llm_interactions` |
| `validate-ai` | `... step18_validate_ai_output.py` | F (M5/M6) | file JSON |
| `governance` | `... step19_execute_governance_checks.py` | F (M6) | `governance.audit_log` |
| `retention` | `... step19b_retention_and_backup.py $(ARGS)` | F (M6) | backup + audit log; `ARGS=--apply` ⚠️ purge |
| `scenarios` | `... step20_run_end_to_end.py` | F (M7) | banyak run + DB `msig_ai_de_v2` |
| `streaming` | `... streaming/run_streaming_demo.py` | F (M1) | tabel `staging.stream_*` |
| `dashboards` | `... 13_Infrastructure/grafana/build_dashboards.py` | E | file JSON |
| `obs-start` / `obs-stop` / `obs-status` | `bash 13_Infrastructure/native/observability.sh start\|stop\|status` | E | proses |
| `obs-verify` | `... 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py` | E (M4) | file evidence |
| `airflow-init` / `airflow-start` / `airflow-stop` | `bash 09_Airflow_Orchestration/airflow.sh init\|start\|stop` | E | DB `airflow_meta`, proses |
| `airflow-validate` | `... 09_Airflow_Orchestration/validate_airflow.py` | E (M5) | 10 DAG run nyata |
| `app` | `.venv/bin/streamlit run 12_Application/app.py --server.port 8501 --server.address 127.0.0.1` | E | — |
| `test-unit` | `... -m pytest 14_Testing/tests -q -m "not integration" -p no:cacheprovider` | A | — |
| `test` | `... -m pytest 14_Testing/tests -q -p no:cacheprovider` | A | integration test menulis data sintetis |
| `clean-runtime` ⚠️ | `rm -rf 13_Infrastructure/runtime/runs 13_Infrastructure/runtime/logs` | — | hapus folder runtime |

Peta lengkap setiap skrip (input/output/frekuensi): [script_catalog.md](script_catalog.md).

---

## 1. Bagian B — Initial Environment Setup

### B1 — Cek kesiapan laptop

- **Tujuan:** memastikan Python, library, `.env`, dan PostgreSQL siap sebelum menyentuh database.
- **Prerequisite:** `.venv` sudah ada (bila belum, jalankan B2 dulu lalu kembali ke sini), `.env` terisi.
- **Working directory:** root proyek.
- **Environment:** `.venv`.
- **File yang perlu dipelajari:** `17_Praktikum/00_Persiapan/cek_lingkungan.py`, `17_Praktikum/00_Persiapan/PERSIAPAN.md`.
- **Exact execution command:**

```bash
.venv/bin/python 17_Praktikum/00_Persiapan/cek_lingkungan.py
```

- **Apa yang terjadi ketika command dijalankan:** skrip memanggil fungsi `cek()` untuk setiap pemeriksaan: versi
  Python = 3.11, berjalan dari `.venv`, import library inti, `.env` ada dan `LOCAL_DB_NAME`/`PSEUDONYM_SALT`/
  `GRAFANA_PG_PASSWORD` terisi, koneksi PostgreSQL (`SHOW server_version`), user punya `rolsuper OR rolcreaterole`,
  ruang disk ≥ 3 GB, lalu tool opsional (prometheus, grafana, `.venv-airflow`, pg_dump). Read-only.
- **Function call chain:** `cek_lingkungan.py` (top-level) → `cek()` × N → `msig_de.db.get_engine()` → `SHOW server_version`.
- **Input:** `.env`, environment Python.
- **Output:** laporan di terminal; exit code 1 bila ada pemeriksaan wajib gagal.
- **Destination:** terminal saja.
- **Expected terminal output:** (aktual 2026-12-13, diringkas)

```text
== Wajib (Jalur Inti) ==
✅ Python 3.11.x — 3.11.15
✅ Menjalankan dari virtualenv proyek — …/.venv
✅ Library terpasang — semua OK
✅ File .env ada — .env
✅ Variabel .env wajib terisi — OK
✅ Koneksi PostgreSQL — server 16.14 (Homebrew)
✅ PostgreSQL versi 14+ — 16.14 (Homebrew)
✅ User DB boleh membuat role (untuk least-privilege lab)
✅ Ruang disk ≥ 3 GB — 70.6 GB bebas
== Opsional (Jalur Lengkap: M4 Prometheus/Grafana, M5 Airflow — macOS/Linux/WSL2) ==
✅ prometheus — /opt/homebrew/bin/prometheus
✅ grafana — /opt/homebrew/bin/grafana
✅ Airflow (.venv-airflow) — .venv-airflow/bin/airflow
```

- **Database verification query:** tidak ada (belum ada schema).
- **Success criteria:** semua baris di bagian "Wajib" bertanda ✅ dan exit code 0. Baris opsional boleh ❌ bila
  hanya menjalankan jalur inti.
- **Troubleshooting:** setiap baris ❌ menampilkan petunjuk perbaikan; lihat
  [environment_setup.md §15](environment_setup.md#15-common-installation-errors). Pesan `DeprecationWarning` /
  `Upgrade to ydata-sdk` normal.
- **Next step:** B2 (bila belum) atau B3.

### B2 — make setup: virtual environment dan dependency

- **Tujuan:** membuat `.venv` berisi library terkunci dan package `msig_de`.
- **Prerequisite:** `python3.11` di PATH; internet.
- **Working directory:** root proyek.
- **Environment:** Python sistem 3.11 (venv belum ada).
- **File yang perlu dipelajari:** `Makefile` (target `setup`), `requirements.txt`, `requirements.lock.txt`, `pyproject.toml`.
- **Exact execution command:**

```bash
make setup
```

- **Apa yang terjadi ketika command dijalankan:** (1) `python3.11 -m venv .venv`; (2) `pip install -U pip`;
  (3) `pip install -r requirements.txt`; (4) `pip install -e .` (package `msig_de`); (5) bila `.env` belum ada,
  `cp .env.example .env` dan cetak `Created .env from .env.example — fill it locally`. Rincian dan alternatif dengan
  `-c requirements.lock.txt`: [environment_setup.md §6](environment_setup.md#6-proses-e2--python-virtual-environment-venv).
- **Function call chain:** `make setup` → `venv` → `pip` (tidak ada kode proyek yang dieksekusi).
- **Input:** `requirements.txt`, `pyproject.toml`, `.env.example`.
- **Output:** `.venv/`, `msig_de.egg-info/`, `.env` (bila belum ada).
- **Destination:** filesystem proyek.
- **Expected terminal output:** log pip diakhiri `Successfully installed ...` dan `Successfully installed msig-de-2.0.0`.
- **Database verification query:** tidak ada.
- **Success criteria:** `.venv/bin/python -c "import msig_de; print('ok')"` mencetak `ok`.
- **Troubleshooting:** `ResolutionImpossible` → pakai lock file; `No module named 'pkg_resources'` →
  `setuptools<81`. Bila `.env` baru dibuat, **isi dulu** sesuai
  [environment_setup.md §7](environment_setup.md#7-proses-e3--environment-variables-env) sebelum lanjut.
- **Next step:** B3.

### B3 — make data: generate synthetic data

- **Tujuan:** membuat dataset asuransi sintetis yang reproducible (seed tetap) untuk source system simulasi.
- **Prerequisite:** B2 selesai.
- **Working directory:** root proyek.
- **Environment:** `.venv`.
- **File yang perlu dipelajari:** `02_Synthetic_Data/step01_generate_synthetic_data.py`, `msig_de/synthetic.py` (class
  `Generator`), `00_Project_Configuration/config.yaml` bagian `dataset`.
- **Exact execution command:**

```bash
make data
# opsional, hanya untuk benchmark SQL M2 (~1,3 juta baris):
make data-large
```

- **Apa yang terjadi ketika command dijalankan:** `make data` = `.venv/bin/python
  02_Synthetic_Data/step01_generate_synthetic_data.py --all` → membuat v1/v2/v3 × small/medium (ukuran `large` hanya
  bila diminta eksplisit). `make data-large` = `... --version v1 --size large`. Argumen yang tersedia: `--version
  v1|v2|v3`, `--size small|medium|large`, `--all`.
- **Function call chain:** `step01 main()` → `msig_de.config.dataset_selection()` → `msig_de.synthetic.Generator(...)`
  → tulis CSV + `manifest.json`.
- **Input:** `config.yaml › dataset` (seed, ukuran, jendela histori).
- **Output:** `02_Synthetic_Data/output/<version>/<size>/source/*.csv`, `manifest.json`; ground truth
  `02_Synthetic_Data/trainer_only/<version>/<size>/*.csv` (khusus trainer, tidak ikut paket peserta); log
  `13_Infrastructure/runtime/logs/step01.jsonl`.
- **Destination:** filesystem (belum ke database).
- **Expected terminal output:** satu baris per dataset `<v>/<s>: total_rows=<n>` diikuti jumlah baris per tabel.
  Nilai aktual dari `manifest.json`: v1/small 13026, v1/medium 130760, v1/large 1308338 (seed 42); v2/small 12908,
  v2/medium 127602 (seed 2025); v3/small 12971, v3/medium 130638 (seed 7).
- **Database verification query:** tidak ada. Cek file:

```bash
ls 02_Synthetic_Data/output/v1/medium/source/
.venv/bin/python -c "import json; print(json.load(open('02_Synthetic_Data/output/v1/medium/manifest.json'))['total_rows'])"
```

- **Success criteria:** `manifest.json` v1/medium berisi `total_rows` 130760.
- **Troubleshooting:** `ValueError` versi/ukuran → gunakan nilai yang ada di `config.yaml › dataset.versions/sizes`.
  Disk penuh → hapus `output/v1/large`.
- **Next step:** B4.

### B4 — make db: buat database, schema, role (DESTRUKTIF)

> ⚠️ **PERINGATAN — DESTRUKTIF.** `make db` menjalankan `step02_create_database_schema.py --reset`, yang
> menjalankan `DROP SCHEMA IF EXISTS <schema> CASCADE` untuk `source`, `staging`, `warehouse`, `monitoring`,
> `governance`. **Semua data proyek, histori run, watermark, model registry, dan audit log hilang.** Jalankan hanya
> pada database latihan milik sendiri, pada setup pertama atau saat reset yang **disetujui trainer/pemilik
> environment**. Jangan jalankan pada database bersama tanpa otorisasi tertulis. Untuk environment yang sudah
> berjalan dan hanya butuh object baru, jalankan tanpa `--reset` (semua DDL memakai `IF NOT EXISTS`):
> `.venv/bin/python 03_Database_Setup/step02_create_database_schema.py`.

- **Tujuan:** membuat database `msig_ai_de` (LOCAL), lima schema, tabel, 7 role NOLOGIN `msig_*` + grant, database
  benchmark `msig_ai_de_bench`, dan login read-only Grafana `msig_grafana_reader`.
- **Prerequisite:** PostgreSQL berjalan; user `.env` punya `CREATEDB` + `CREATEROLE`; `.env` berisi
  `GRAFANA_PG_PASSWORD`; otorisasi untuk reset.
- **Working directory:** root proyek.
- **Environment:** `.venv`.
- **File yang perlu dipelajari:** `03_Database_Setup/step02_create_database_schema.py` (`create_database_if_missing`,
  `render_staging_ddl`, `apply_schema`), `03_Database_Setup/sql/01_create_schemas.sql` …
  `07_roles_and_grants.sql`, `msig_de/contracts.py` (generator DDL source), `13_Infrastructure/native/create_readonly_logins.py`.
- **Exact execution command:**

```bash
make db
```

- **Apa yang terjadi ketika command dijalankan:**
  1. `.venv/bin/python 03_Database_Setup/step02_create_database_schema.py --reset --bench`:
     `create_database_if_missing` (LOCAL saja, via DB `postgres`, autocommit) → `apply_schema(reset=True)` menulis
     ulang `sql/02_source_tables.sql` dan `sql/03_staging_tables.sql` dari data contract, lalu dalam **satu
     transaksi**: DROP lima schema, jalankan file SQL 01–07 berurutan (`msig_de.db.run_sql_file`), hitung object per
     schema. `--bench` membuat `msig_ai_de_bench` berisi schema + tabel source saja. Report ditulis ke
     `15_Execution_Evidence/03_database/schema_setup_report.json`.
  2. `.venv/bin/python 13_Infrastructure/native/create_readonly_logins.py`: `CREATE` (atau `ALTER` bila sudah ada)
     `ROLE msig_grafana_reader LOGIN PASSWORD <GRAFANA_PG_PASSWORD> CONNECTION LIMIT 5` dan `GRANT
     msig_monitoring_viewer TO msig_grafana_reader`. Password tidak dicetak.
- **Function call chain:** `step02 main()` → `create_database_if_missing()` → `apply_schema()` →
  `msig_de.contracts.generate_source_ddl()` + `render_staging_ddl()` → `msig_de.db.run_sql_file()` × 7.
- **Input:** `msig_de/contracts.py`, `03_Database_Setup/sql/*.sql`, `.env`.
- **Output:** database dan object; report JSON; log `13_Infrastructure/runtime/logs/`.
- **Destination:** PostgreSQL `msig_ai_de`, `msig_ai_de_bench`; role cluster-wide `msig_*`.
- **Expected terminal output:** JSON report; baris terakhir `msig_grafana_reader ready (member of msig_monitoring_viewer)`.
- **Database verification query:**

```sql
SELECT table_schema, count(*) FROM information_schema.tables
WHERE table_schema IN ('source','staging','warehouse','monitoring','governance') GROUP BY 1 ORDER BY 1;
SELECT rolname, rolcanlogin FROM pg_roles WHERE rolname LIKE 'msig%' ORDER BY 1;
```

- **Success criteria:** governance 5, monitoring 12, source 13, staging 25, warehouse 13 (evidence
  `schema_setup_report.json`; staging menjadi 28 setelah demo streaming menambah tiga tabel `staging.stream_*`).
  Delapan role: `msig_analyst`, `msig_governance_reviewer`, `msig_metadata_preparer`, `msig_monitoring_viewer`,
  `msig_publisher`, `msig_source_reader`, `msig_staging_processor` (rolcanlogin False) + `msig_grafana_reader` (True).
- **Troubleshooting:** `permission denied to create role/database` → hak user kurang. `Required environment variable
  GRAFANA_PG_PASSWORD is not set` → isi `.env`. Error SQL → seluruh transaksi di-rollback; perbaiki lalu jalankan
  ulang. Setelah menambah tabel baru secara manual, grant harus diterapkan ulang (jalankan step02 tanpa `--reset`).
- **Next step:** B5.

### B5 — make load: muat data ke schema source

> ⚠️ **Mengubah data:** `step03` menjalankan `TRUNCATE` semua tabel `source.*` (termasuk `source.outbox_events` dan
> `source.simulation_clock`) sebelum `COPY`. Hanya untuk data sintetis.

- **Tujuan:** mengisi "sistem operasional" simulasi (`source.*`) dan registry klasifikasi kolom governance.
- **Prerequisite:** B3 (CSV v1/medium) dan B4 selesai.
- **Working directory:** root proyek.
- **Environment:** `.venv`.
- **File yang perlu dipelajari:** `03_Database_Setup/step03_load_source_data.py`, `msig_de/schema_validation.py`,
  `msig_de/db.py::copy_dataframe`.
- **Exact execution command:**

```bash
make load                          # = VERSION=v1 SIZE=medium
# eksplisit:
.venv/bin/python 03_Database_Setup/step03_load_source_data.py --version v1 --size medium
```

- **Apa yang terjadi ketika command dijalankan:** (1) setiap CSV dicek terhadap data contract (kolom hilang =
  CRITICAL, kolom tambahan = WARNING, pelanggaran tipe); bila drift → report `SCHEMA_DRIFT` dan **exit code 2**
  tanpa menyentuh DB; (2) `TRUNCATE` source; (3) `COPY` dalam urutan aman FK; (4) isi
  `governance.column_classification`. Argumen: `--version`, `--size`, `--db primary|bench` (default `primary`).
- **Function call chain:** `step03 main()` → `load(version, size, db_name)` → `msig_de.schema_validation.validate_columns()`
  per CSV → `TRUNCATE` → `msig_de.db.copy_dataframe()` → `register_classification()`.
- **Input:** `02_Synthetic_Data/output/v1/medium/source/*.csv`.
- **Output:** baris `source.*`, `governance.column_classification`, evidence
  `15_Execution_Evidence/03_database/load_report_v1_medium_primary.json`.
- **Destination:** schema `source`, `governance`.
- **Expected terminal output:** report JSON dengan `"status": "LOADED"`, `"total_rows": 130760`,
  `"classified_columns": 117` (evidence aktual, ±1,2 detik).
- **Database verification query:**

```sql
SELECT 'claims' t, count(*) FROM source.claims
UNION ALL SELECT 'policies', count(*) FROM source.policies
UNION ALL SELECT 'customers', count(*) FROM source.customers;
SELECT count(*) FROM governance.column_classification;
```

- **Success criteria:** sesaat setelah load v1/medium: claims 17191, policies 4200, customers 3316 (evidence
  `load_report_v1_medium_primary.json`). Setelah incremental berjalan, `source.claims` bertambah (2026-12-13: 18559).
- **Troubleshooting:** `FileNotFoundError` → jalankan B3. Exit 2 `SCHEMA_DRIFT` pada v3 = **perilaku yang diharapkan**
  (V3 adalah dataset eksplorasi drift). `relation source.* does not exist` → B4 belum.
- **Next step:** D1.

---

## 2. Bagian D1 — Full load pertama

### D1 — make full: full load 19 task

- **Tujuan:** membangun staging, warehouse (star schema + mart), monitoring, dan watermark pertama dari seluruh source.
- **Prerequisite:** B5 selesai; belum perlu model aktif.
- **Working directory:** root proyek.
- **Environment:** `.venv`.
- **File yang perlu dipelajari:** `04_Data_Engineering_Fundamentals/step04_full_load.py`, `msig_de/pipeline.py`
  (`MAIN_TASKS`, `run_pipeline`, `run_single_task`), `msig_de/runtime.py` (`run_task`), `msig_de/etl.py`,
  `msig_de/quality.py`, `msig_de/warehouse.py`. Penjelasan per task:
  [MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md Bab 7](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#7-daily-ai-enabled-pipeline).
- **Exact execution command:**

```bash
make full
# setara:
.venv/bin/python 04_Data_Engineering_Fundamentals/step04_full_load.py
```

- **Apa yang terjadi ketika command dijalankan:** `main()` memanggil `run_pipeline(mode="FULL",
  scenario="full_load")`, yang menjalankan 19 task berurutan: `initialize`, `source_availability`,
  `incremental_extract`, `schema_validation`, `raw_staging`, `transform`, `profile`, `great_expectations`,
  `batch_metrics`, `anomaly_inference`, `quality_gate`, `claim_risk_classification`, `enrich`, `warehouse_publish`,
  `refresh_data_marts`, `reconciliation`, `commit_watermark`, `update_metrics`, `finalize`. Mode FULL mengabaikan
  watermark lama. Setiap task dibungkus `runtime.run_task` (catat `monitoring.task_runs`, retry transient maks 3
  attempt kecuali task NO_RETRY `quality_gate`, `warehouse_publish`, `reconciliation`, `commit_watermark`,
  `schema_validation`). Bila gate FAIL → failure path `quarantine_batch` → `create_incident` → `llm_diagnosis` →
  `human_review` → `notify`, status BLOCKED. Exception lain → failure path tanpa `quarantine_batch`, status FAILED.
  Setelah itu skrip membaca `monitoring.reconciliation` dan menulis evidence.
- **Function call chain:** `step04 main()` → `msig_de.pipeline.run_pipeline("FULL")` → `run_single_task(t)` ×19 →
  `msig_de.runtime.run_task` → `t_<task>()` → modul `etl` / `quality` / `gx_suite` / `anomaly` / `risk` / `warehouse`.
- **Input:** `source.*`; config `pipeline.*`, `data_quality.*`.
- **Output:** `staging.raw_*`, `staging.stg_*`, `staging.quarantine`, `warehouse.dim_*`/`fact_*`/`mart_*`,
  `monitoring.pipeline_runs`, `task_runs`, `dq_results`, `batch_metrics`, `reconciliation`, `watermarks`; gate file
  `13_Infrastructure/runtime/runs/<run_id>/gate.json`; evidence
  `15_Execution_Evidence/04_fundamentals/full_load_<run_id>.json`; log `13_Infrastructure/runtime/logs/pipeline.jsonl`.
- **Destination:** schema `staging`, `warehouse`, `monitoring`.
- **Expected terminal output:** JSON `{"run_id": "full_...", "status": "SUCCESS", "tasks": [19 task], "reconciliation": [...]}`;
  exit code 0 (3 bila tidak SUCCESS).
- **Database verification query:**

```sql
SELECT run_id, run_type, status, gate_decision FROM monitoring.pipeline_runs
WHERE run_type = 'FULL' ORDER BY started_at DESC LIMIT 1;
SELECT table_name, extracted_count, quarantined_count, deduplicated_count, published_count, difference, status
FROM monitoring.reconciliation
WHERE run_id = (SELECT run_id FROM monitoring.pipeline_runs WHERE run_type='FULL' ORDER BY started_at DESC LIMIT 1);
SELECT table_name, last_updated_at, last_pk, committed_run_id FROM monitoring.watermarks ORDER BY 1;
```

- **Success criteria:** status `SUCCESS`, `gate_decision` `PASS` atau `PASS_WITH_WARNINGS`, semua baris
  reconciliation `PASS` dengan `difference` 0, `committed_run_id` watermark = run ini. Contoh aktual run
  `full_20261213T043808_a3d34b` (PASS_WITH_WARNINGS): customers 3316→3306 (10 quarantined), policies 4200→4151 (49),
  premium_payments 23777→23321 (343 quarantined, 113 dedup), claims 18559→18061 (346 quarantined, 152 dedup). Pada
  full load pertama setelah B5 angkanya lebih kecil karena source belum berisi data simulasi (lihat evidence
  `full_load_*.json`).
- **Troubleshooting:** status FAILED → baca `monitoring.task_runs.error_message` untuk run tersebut dan
  `monitoring.incidents`; panduan: [runbook_incidents.md](runbook_incidents.md). `Refusing to commit watermark` →
  publish/reconciliation belum SUCCESS (watermark lama aman; jalankan ulang setelah diperbaiki).
- **Next step:** C1 dan C2.

---

## 3. Bagian C — Model Development and Training

Detail algoritma, fitur, split, threshold, dan evaluasi: [MASTER Bab 6](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#6-ai-model-training)
dan [data_quality_and_anomaly.md](data_quality_and_anomaly.md), [ai_runtime_use_cases.md](ai_runtime_use_cases.md).

> **Otorisasi:** `--activate` langsung menjadikan versi baru ACTIVE dan dipakai pipeline berikutnya. Pada setup
> pertama hal ini diharapkan. Pada environment yang sudah berjalan, latih tanpa `--activate` (status CANDIDATE) dan
> aktifkan hanya setelah review dan persetujuan.

### C1 — Train batch anomaly model (Isolation Forest)

- **Tujuan:** melatih detector anomali batch harian dan mendaftarkannya ke registry.
- **Prerequisite:** D1 SUCCESS (`monitoring.batch_metrics` terisi).
- **Working directory:** root proyek.
- **Environment:** `.venv`.
- **File yang perlu dipelajari:** `06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py`,
  `msig_de/anomaly_model.py::train`, `msig_de/anomaly.py`, `msig_de/model_registry.py` (`save_and_register`,
  `activate`), `config.yaml › anomaly`.
- **Exact execution command:**

```bash
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py --activate
```

- **Apa yang terjadi ketika command dijalankan:** `train(activate_model=True)` membaca `monitoring.batch_metrics`,
  membangun fitur `log_count_ratio`, `log_median_ratio`, `missing_rate`, `duplicate_rate`, `invalid_rate`,
  `late_arrival_rate`, split kronologis di `anomaly.train_test_split_date` (2026-03-01), fit Isolation Forest
  (seed tetap), threshold = kuantil 0.95 skor training (skor = −`decision_function`, makin tinggi makin anomali,
  bukan probabilitas), bandingkan dengan detector statistik `robust_seasonal` memakai ground truth trainer-only,
  simpan artefak + SHA-256, daftarkan dan aktifkan.
- **Function call chain:** `step11` → `msig_de.anomaly_model.train()` → `model_registry.save_and_register()` →
  `model_registry.activate()`.
- **Input:** `monitoring.batch_metrics`; `02_Synthetic_Data/trainer_only/` (evaluasi saja).
- **Output:** `08_AI_Integration/models/batch_anomaly_iforest/<version>/model.joblib` + `metadata.json`;
  `06_Data_Quality_Anomaly_Detection/outputs/anomaly/anomaly_model_evaluation.json`, `anomaly_training_scores.csv`,
  `anomaly_detection_plot.png`.
- **Destination:** `governance.model_registry` (model_name `batch_anomaly_iforest`), filesystem.
- **Expected terminal output:** JSON `{"model": {...model_version...}, "threshold": <angka>, "evaluation": {...}}`.
- **Database verification query:**

```sql
SELECT model_name, model_version, status, activated_at FROM governance.model_registry
WHERE model_name = 'batch_anomaly_iforest' ORDER BY trained_at DESC LIMIT 3;
```

- **Success criteria:** tepat satu baris `ACTIVE` untuk `batch_anomaly_iforest`; versi lama menjadi RETIRED/CANDIDATE.
  Aktual 2026-12-13: ACTIVE `v20261202064039`.
- **Troubleshooting:** error data kosong → D1 belum SUCCESS. Hash artefak tidak cocok saat inference → artefak
  diubah manual; latih ulang.
- **Next step:** C2.

### C2 — Train claim risk classifier (LR vs RF)

- **Tujuan:** melatih model risiko klaim edukatif (advisory, tidak pernah menyetujui/menolak klaim).
- **Prerequisite:** D1 SUCCESS (warehouse dan `staging.stg_claim_investigation_outcomes` terisi).
- **Working directory:** root proyek.
- **Environment:** `.venv`.
- **File yang perlu dipelajari:** `08_AI_Integration/step13_train_claim_risk_model.py`, `msig_de/risk.py`
  (`train`, `build_features`, `assert_no_leakage`), `config.yaml › risk_model`.
- **Exact execution command:**

```bash
.venv/bin/python 08_AI_Integration/step13_train_claim_risk_model.py --activate
```

- **Apa yang terjadi ketika command dijalankan:** `risk.train(activate_model=True)` di bawah role
  `msig_staging_processor`: label `special_investigation_flag` (hanya `outcome_date <= label_cutoff_date`
  2026-04-30), fitur as-of dari warehouse, split kronologis `train_test_split_date` 2026-01-01, latih Logistic
  Regression dan Random Forest, pilih dengan aturan parsimony pada test PR-AUC, simpan artefak, daftarkan, aktifkan.
  Kategori: LOW < 0.15 ≤ MEDIUM < 0.30 ≤ HIGH.
- **Function call chain:** `step13` → `msig_de.risk.train()` → `load_reference()` → `build_features()` →
  `model_registry.save_and_register()` → `model_registry.activate()`.
- **Input:** `warehouse.fact_claim`, `fact_premium_payment`, `fact_premium_schedule`, `dim_policy`,
  `staging.stg_claim_investigation_outcomes`.
- **Output:** `08_AI_Integration/models/claim_risk_classifier/<version>/`,
  `08_AI_Integration/outputs/claim_risk/claim_risk_model_evaluation.json`.
- **Destination:** `governance.model_registry` (model_name `claim_risk_classifier`).
- **Expected terminal output:** JSON dengan key `registry`, `selected`, `comparison`, `trainer_only_eval`,
  `train_rows`, `test_rows`, `label_cutoff`. Evidence aktual: `selected` = `logistic_regression`.
- **Database verification query:**

```sql
SELECT model_name, model_version, status FROM governance.model_registry WHERE status = 'ACTIVE' ORDER BY 1;
```

- **Success criteria:** dua baris ACTIVE (`batch_anomaly_iforest`, `claim_risk_classifier`). Aktual 2026-12-13:
  `v20261202064039` dan `v20261202064042`.
- **Troubleshooting:** `assert_no_leakage` gagal → fitur memakai informasi setelah submission; jangan mengubah daftar
  fitur tanpa review. Label terlalu sedikit → cek `label_cutoff_date`.
- **Next step:** D2. (Alternatif terjadwal: DAG `msig_05_model_training` di E6 — hanya membuat CANDIDATE.)

---

## 4. Bagian D — Operational Pipeline: incremental dan failure

### D2 — make incremental: simulasi 1 hari + incremental + bukti idempotensi

- **Tujuan:** membuktikan incremental load hanya memproses perubahan sejak watermark ter-commit dan rerun tanpa data
  baru tidak mengubah warehouse.
- **Prerequisite:** D1, C1, C2 selesai (agar risk scoring dan anomaly inference memakai model ACTIVE).
- **Working directory:** root proyek.
- **Environment:** `.venv`.
- **File yang perlu dipelajari:** `04_Data_Engineering_Fundamentals/step05_incremental_load.py`,
  `msig_de/simulator.py::simulate_batch`, `msig_de/etl.py` (extract watermark komposit), `msig_de/warehouse.py::commit_watermark`.
- **Exact execution command:**

```bash
make incremental
# setara:
.venv/bin/python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --rerun
```

- **Apa yang terjadi ketika command dijalankan:** (1) `--simulate 1`: `simulate_batch()` menulis aktivitas 1 hari
  bisnis ke `source.*` + `source.outbox_events` dalam satu transaksi; (2) snapshot warehouse + watermark sebelum;
  (3) `run_pipeline("INCREMENTAL", scenario="incremental_load")`: extract baris dengan (`updated_at`, pk) > watermark
  (safety lag 5 detik), batas atas dicatat di `monitoring.watermark_pending`, watermark di-commit ke
  `monitoring.watermarks` hanya setelah publish + reconciliation SUCCESS; (4) `--rerun`: pipeline dijalankan lagi
  tanpa perubahan (`scenario="idempotency_rerun"`), lalu dihitung `rerun_extracted` dan `idempotent`. Argumen lain:
  `--inject-source dq_failure|volume_spike|missing_batch|duplicate_surge|late_batch`, `--inject transient:TASK|fatal:TASK`,
  `--strategy composite|overlap`.
- **Function call chain:** `step05 main()` → `simulator.simulate_batch()` → `pipeline.run_pipeline("INCREMENTAL")` →
  (19 task) → `pipeline.run_pipeline("INCREMENTAL")` (rerun) → `read_sql(monitoring.watermark_pending)`.
- **Input:** perubahan `source.*` sejak watermark.
- **Output:** run baru di `monitoring.pipeline_runs`, data warehouse ter-update, evidence
  `15_Execution_Evidence/04_fundamentals/incremental_<run_id>.json`.
- **Destination:** `source` (simulasi), `staging`, `warehouse`, `monitoring`.
- **Expected terminal output:** JSON berisi `simulated` (mis. `new_claims` 35, `claim_updates` 40, `new_payments` 30),
  `before`, `run.status` `SUCCESS`, `after`, `rerun`, `rerun_extracted: 0`, `idempotent: true`, `reconciliation`.
  Contoh evidence `incremental_inc_20261202T064050_d2dacd.json`: claims 75 extracted → 74 published, `PASS`,
  `rerun_extracted` 0, `idempotent` true. Skrip tidak mengatur exit code khusus.
- **Database verification query:**

```sql
SELECT run_id, run_type, status, gate_decision, scenario FROM monitoring.pipeline_runs
ORDER BY started_at DESC LIMIT 2;
SELECT run_id, table_name, rows_extracted FROM monitoring.watermark_pending
WHERE run_id = (SELECT run_id FROM monitoring.pipeline_runs ORDER BY started_at DESC LIMIT 1);
```

- **Success criteria:** run `incremental_load` SUCCESS dengan baris ter-extract > 0; run `idempotency_rerun` SUCCESS
  dengan total `rows_extracted` 0; `idempotent` true.
- **Troubleshooting:** run BLOCKED → gate FAIL karena cacat data; lihat `staging.quarantine` dan
  `monitoring.dq_results`. Jangan menjalankan step05 bersamaan dengan DAG Airflow.
- **Next step:** D3 (opsional) atau E.

### D3 — Failure injection dan safe rerun (opsional, M4/M5)

- **Tujuan:** melihat jalur kegagalan teknis: incident, diagnosis LLM (OFFLINE_MOCK), human review, watermark tidak
  bergerak, lalu rerun aman.
- **Prerequisite:** D2 selesai; `LLM_MODE=OFFLINE_MOCK` (default).
- **Working directory:** root proyek.
- **Environment:** `.venv`.
- **File yang perlu dipelajari:** `msig_de/pipeline.py::maybe_inject`, `msig_de/incidents.py`, `msig_de/llm.py`.
  Contoh lengkap satu kegagalan: [WORKED_EXAMPLES.md](WORKED_EXAMPLES.md) dan [runbook_incidents.md](runbook_incidents.md).
- **Exact execution command:**

```bash
.venv/bin/python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject fatal:warehouse_publish
# setelah memeriksa incident, rerun tanpa injeksi (perubahan yang tertahan diproses ulang):
.venv/bin/python 04_Data_Engineering_Fundamentals/step05_incremental_load.py
# keputusan human review (ganti angka review_id sesuai hasil query di bawah):
.venv/bin/python -m msig_de.incidents review --review-id 1 --decision APPROVED --reviewer trainer
```

- **Apa yang terjadi ketika command dijalankan:** `maybe_inject` melempar error fatal di `warehouse_publish` (task
  NO_RETRY, 1 attempt) → `run_pipeline` menjalankan `create_incident` → `llm_diagnosis` → `human_review` → `notify`,
  status FAILED, watermark **tidak** di-commit. Rerun mengekstrak ulang perubahan yang sama tanpa duplikat (upsert).
  `incidents review` memanggil `apply_review_decision` (`--decision APPROVED|REJECTED`, `--reviewer`, opsional `--notes`).
- **Function call chain:** `run_pipeline` → `maybe_inject` → exception → `t_create_incident` →
  `incidents.create_incident` → `t_llm_diagnosis` → `llm.diagnose` → `t_human_review` → `incidents.request_human_review` → `t_notify`.
- **Input:** run INCREMENTAL dengan injeksi.
- **Output:** `monitoring.incidents`, `governance.llm_interactions`, `governance.human_review`, notifikasi lokal di
  `13_Infrastructure/runtime/notifications/`.
- **Destination:** `monitoring`, `governance`.
- **Expected terminal output:** JSON run dengan `"status": "FAILED"`, lalu rerun `"status": "SUCCESS"`.
- **Database verification query:**

```sql
SELECT incident_id, run_id, task_id, severity, status FROM monitoring.incidents ORDER BY created_at DESC LIMIT 3;
SELECT interaction_id, run_id, mode, validation_status FROM governance.llm_interactions ORDER BY created_at DESC LIMIT 3;
SELECT review_id, item_type, run_id, status, reviewer FROM governance.human_review ORDER BY requested_at DESC LIMIT 3;
```

- **Success criteria:** incident untuk run FAILED dengan `task_id` `warehouse_publish`; interaksi LLM `mode`
  `OFFLINE_MOCK` tervalidasi; review PENDING lalu berubah setelah keputusan; rerun SUCCESS.
- **Troubleshooting:** `mode` `OFFLINE_MOCK_FALLBACK` saat REAL_API → panggilan API gagal/tidak valid; lihat
  [ai_runtime_use_cases.md](ai_runtime_use_cases.md).
- **Next step:** E atau F.

### D4 — Menjalankan satu stage secara terpisah (debugging, opsional)

Skrip berikut menjalankan ulang satu atau beberapa task untuk **run yang sudah ada** lewat
`msig_de.pipeline.run_single_task`. Tanpa `--run-id`, semuanya memakai run terbaru di `monitoring.pipeline_runs`
(kecuali step12 dan step17, lihat tabel). Semuanya menulis ke database.

| Perintah | Task yang dijalankan | Catatan |
|---|---|---|
| `.venv/bin/python 06_Data_Quality_Anomaly_Detection/step09_transform_data.py --run-id <RUN_ID>` | `transform` | butuh `staging.raw_*` run tersebut |
| `.venv/bin/python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py --run-type FULL` | `great_expectations`, `quality_gate` + checklist | `--run-id` atau `--run-type FULL\|INCREMENTAL` |
| `.venv/bin/python 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py --dates 2026-07-03` | `anomaly_model.infer` | tanpa `--dates` = semua batch; run id baru `detect_...` bila `--run-id` kosong |
| `.venv/bin/python 08_AI_Integration/step14_enrich_claim_data.py --run-id <RUN_ID>` | `claim_risk_classification`, `enrich` | |
| `.venv/bin/python 04_Data_Engineering_Fundamentals/step16_publish_warehouse.py --run-id <RUN_ID>` | `warehouse_publish`, `refresh_data_marts`, `reconciliation` | gate harus lolos |
| `.venv/bin/python 08_AI_Integration/step17_analyze_incident.py --mode OFFLINE_MOCK` | `create_incident` (bila belum ada), `llm_diagnosis` | default run = FAILED/BLOCKED terbaru |
| `.venv/bin/python -m msig_de.pipeline run --mode INCREMENTAL` | seluruh pipeline | `--scenario`, `--inject`, `--run-id`; exit 3 bila tidak SUCCESS |

`<RUN_ID>` diperoleh dari: `SELECT run_id, run_type, status FROM monitoring.pipeline_runs ORDER BY started_at DESC LIMIT 5;`

---

## 5. Bagian E1 — Airflow

Instalasi dan konfigurasi: [environment_setup.md §9](environment_setup.md#9-proses-e5--airflow-environment-venv-airflow).
Struktur DAG: [airflow_orchestration.md](airflow_orchestration.md).

### E1 — Install .venv-airflow

- **Tujuan:** memasang Airflow 2.10.5 di venv terpisah.
- **Prerequisite:** `python3.11`; internet. macOS/Linux/WSL2 saja.
- **Working directory:** root proyek.
- **Environment:** Python sistem → `.venv-airflow`.
- **File yang perlu dipelajari:** `09_Airflow_Orchestration/airflow.sh` (case `install`), `requirements-airflow.txt`.
- **Exact execution command:**

```bash
bash 09_Airflow_Orchestration/airflow.sh install
```

- **Apa yang terjadi ketika command dijalankan:** `python3.11 -m venv .venv-airflow` (atau `$PYTHON`), upgrade pip,
  `pip install "apache-airflow[postgres]==2.10.5" --constraint .../constraints-2.10.5/constraints-3.11.txt`.
  Catatan: skrip juga me-`source .env` di awal, jadi `.env` harus sudah ada.
- **Function call chain:** `airflow.sh install` → `venv` → `pip`.
- **Input:** constraint file resmi Airflow.
- **Output:** `.venv-airflow/`.
- **Destination:** filesystem.
- **Expected terminal output:** `installed .venv-airflow`.
- **Database verification query:** tidak ada.
- **Success criteria:** `.venv-airflow/bin/pip show apache-airflow` → `Version: 2.10.5`.
- **Troubleshooting:** konflik dependency → jangan memasang Airflow ke `.venv`.
- **Next step:** E2.

### E2 — make airflow-init

- **Tujuan:** membuat metadata DB `airflow_meta`, migrasi schema Airflow, user `admin`, dan workaround macOS.
- **Prerequisite:** E1; `.env` berisi `AIRFLOW_ADMIN_PASSWORD`, `GRAFANA_PG_USER`, `GRAFANA_PG_PASSWORD`; `psql` dan
  `createdb` di PATH.
- **Working directory:** root proyek.
- **Environment:** `.venv-airflow` (dipanggil oleh skrip).
- **File yang perlu dipelajari:** `airflow.sh` (case `init`), `09_Airflow_Orchestration/macos_workaround/`.
- **Exact execution command:**

```bash
make airflow-init
```

- **Apa yang terjadi ketika command dijalankan:** `bash 09_Airflow_Orchestration/airflow.sh init`: (Darwin) uninstall
  `setproctitle`, salin `setproctitle_shim.py` → `setproctitle.py` dan `msig_macos_fork.py` + `.pth`; `createdb
  airflow_meta` bila belum ada; `airflow db migrate`; `airflow users create --username admin --role Admin ...` bila
  belum ada.
- **Function call chain:** `airflow.sh init` → `psql`/`createdb` → `airflow db migrate` → `airflow users create`.
- **Input:** `.env`.
- **Output:** DB `airflow_meta`, `09_Airflow_Orchestration/airflow_home/`.
- **Destination:** PostgreSQL `airflow_meta` (bukan DB bisnis).
- **Expected terminal output:** log migrasi Airflow; tidak ada error.
- **Database verification query:**

```sql
SELECT datname FROM pg_database WHERE datname = 'airflow_meta';
```

- **Success criteria:** satu baris `airflow_meta`.
- **Troubleshooting:** `createdb: command not found` → tambahkan bin PostgreSQL ke PATH.
- **Next step:** E3.

### E3 — make airflow-start

- **Tujuan:** menjalankan scheduler + webserver (persistent service).
- **Prerequisite:** E2.
- **Working directory:** root proyek.
- **Environment:** `.venv-airflow`.
- **File yang perlu dipelajari:** `airflow.sh` (case `start`, `status`, `stop`).
- **Exact execution command:**

```bash
make airflow-start
bash 09_Airflow_Orchestration/airflow.sh status
```

- **Apa yang terjadi ketika command dijalankan:** `nohup airflow scheduler` dan `nohup airflow webserver` di
  background, PID di `09_Airflow_Orchestration/airflow_home/pids/`.
- **Function call chain:** `airflow.sh start` → `airflow scheduler` + `airflow webserver`.
- **Input:** DAG di `09_Airflow_Orchestration/dags/` (`dag_01_basic_etl.py` … `dag_05_model_training.py`).
- **Output:** UI `http://127.0.0.1:8080`.
- **Destination:** proses OS; metadata `airflow_meta`.
- **Expected terminal output:** `scheduler + webserver started (http://127.0.0.1:8080)`; `status` → JSON health dengan
  `"metadatabase": {"status": "healthy"}` dan scheduler `healthy` (aktual 2026-12-13).
- **Database verification query:** tidak ada (gunakan `status`).
- **Success criteria:** health scheduler `healthy`; UI menampilkan 5 DAG `msig_01_basic_etl`,
  `msig_02_incremental_watermark`, `msig_03_data_quality`, `msig_04_main_ai_pipeline`, `msig_05_model_training`,
  0 import error. DAG paused saat dibuat (`DAGS_ARE_PAUSED_AT_CREATION=True`).
- **Troubleshooting:** lihat [environment_setup.md §9 K](environment_setup.md#9-proses-e5--airflow-environment-venv-airflow).
- **Next step:** E4.

### E4 — Trigger DAG utama lewat REST API

- **Tujuan:** menjalankan pipeline 19 task sebagai DAG Airflow (orchestrator `airflow`).
- **Prerequisite:** E3; D1 + C selesai; tidak ada runner Python yang sedang berjalan.
- **Working directory:** root proyek.
- **Environment:** `.venv` (klien REST); task DAG berjalan dengan `.venv/bin/python` lewat BashOperator.
- **File yang perlu dipelajari:** `09_Airflow_Orchestration/af_api.py`, `09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py`,
  `09_Airflow_Orchestration/dags/msig_common.py`.
- **Exact execution command:**

```bash
.venv/bin/python 09_Airflow_Orchestration/af_api.py dags
.venv/bin/python 09_Airflow_Orchestration/af_api.py trigger msig_04_main_ai_pipeline --conf '{"mode":"INCREMENTAL"}' --wait
```

- **Apa yang terjadi ketika command dijalankan:** `dags` → GET `/dags` + `/importErrors`, tulis
  `15_Execution_Evidence/09_airflow/dag_discovery.json`. `trigger` → PATCH unpause DAG, POST `dagRuns` dengan
  `conf`; `--wait` polling sampai selesai (timeout 900 detik), lalu `evidence()` menyimpan state + log task ke
  `15_Execution_Evidence/09_airflow/<dag_id>/...`; exit code 4 bila run tidak `success`. Setiap task DAG menjalankan
  `python -m msig_de.pipeline task <task_id> --run-id <id>`. Kredensial: user `admin` + `AIRFLOW_ADMIN_PASSWORD`.
- **Function call chain:** `af_api.main()` → `trigger()` → `wait()` → `evidence()`; di sisi Airflow:
  BashOperator → `msig_de.pipeline.main()` (subcommand `task`) → `run_single_task()`.
- **Input:** `conf` `{"mode": "INCREMENTAL"|"FULL", "inject": ...}`.
- **Output:** DAG run, run pipeline baru dengan `orchestrator = 'airflow'`, evidence JSON.
- **Destination:** `airflow_meta`, `monitoring.*`, `warehouse.*`, `15_Execution_Evidence/09_airflow/`.
- **Expected terminal output:** JSON berisi `final_state: "success"` dan daftar task instance.
- **Database verification query:**

```sql
SELECT run_id, orchestrator, status, gate_decision FROM monitoring.pipeline_runs
WHERE orchestrator = 'airflow' ORDER BY started_at DESC LIMIT 3;
```

- **Success criteria:** `final_state` `success`; run dengan `orchestrator` `airflow` berstatus SUCCESS.
- **Troubleshooting:** 401 → `AIRFLOW_ADMIN_PASSWORD` salah; task gagal → lihat log di UI atau
  `09_Airflow_Orchestration/airflow_home/logs/`.
- **Next step:** E5 (opsional) atau E2-monitoring.

### E5 — make airflow-validate: matrix validasi (opsional, trainer)

- **Tujuan:** menjalankan 10 skenario DAG nyata sebagai bukti (discovery, DAG1–DAG5, retry, gate BLOCKED, technical
  failure, safe rerun, training).
- **Prerequisite:** E3; waktu ±puluhan menit; database boleh berubah.
- **Working directory:** root proyek.
- **Environment:** `.venv`.
- **File yang perlu dipelajari:** `09_Airflow_Orchestration/validate_airflow.py` (argumen `--only <case...>`).
- **Exact execution command:**

```bash
make airflow-validate
```

- **Apa yang terjadi ketika command dijalankan:** `.venv/bin/python 09_Airflow_Orchestration/validate_airflow.py` memicu
  DAG berurutan lewat REST API dan membandingkan state dengan ekspektasi.
- **Function call chain:** `validate_airflow.py` → `af_api.trigger()` / `wait()` / `evidence()`.
- **Input:** Airflow berjalan.
- **Output:** `15_Execution_Evidence/09_airflow/airflow_validation_matrix.json`.
- **Destination:** evidence + DB.
- **Expected terminal output / evidence aktual:** `dag1_basic_etl` success, `dag2_incremental_with_changes` success,
  `dag2_incremental_no_changes` success, `dag3_data_quality` success, `dag4_main_success` success,
  `dag4_airflow_retry` success, `dag4_quality_gate_blocked` **failed** (diharapkan), `dag4_technical_failure`
  **failed** (diharapkan), `dag4_safe_rerun` success, `dag5_model_training` success.
- **Database verification query:** sama dengan E4.
- **Success criteria:** state setiap kasus sesuai ekspektasi di atas.
- **Troubleshooting:** jalankan satu kasus dengan `--only`.
- **Next step:** E2-monitoring.

### E6 — DAG training terjadwal (opsional)

DAG `msig_05_model_training` (`@weekly`) menjalankan `python -m msig_de.training_tasks <task> --run-id <id>` untuk
`prepare_history` → `train_anomaly` / `train_risk` → `evaluate` → `activate`. Aktivasi hanya terjadi bila
`--activate true`; default `false`, sehingga DAG menghasilkan **CANDIDATE** saja. Trigger manual:

```bash
.venv/bin/python 09_Airflow_Orchestration/af_api.py trigger msig_05_model_training --wait
```

Verifikasi: `SELECT model_name, model_version, status FROM governance.model_registry ORDER BY trained_at DESC LIMIT 4;`

---

## 6. Bagian E2 — Monitoring

### M1 — Generate dashboard (opsional)

- **Tujuan:** membangun ulang 5 dashboard Grafana dari kode (hanya bila dashboard diubah).
- **Prerequisite:** `.venv`.
- **Working directory:** root proyek.
- **Environment:** `.venv`.
- **File yang perlu dipelajari:** `13_Infrastructure/grafana/build_dashboards.py`.
- **Exact execution command:** `make dashboards`
- **Apa yang terjadi ketika command dijalankan:** menulis JSON dashboard (datasource `prometheus` dan `monitoringdb`).
- **Function call chain:** `build_dashboards.py` (top-level) → tulis file.
- **Input:** definisi panel di skrip.
- **Output:** `13_Infrastructure/grafana/dashboards/*.json`.
- **Destination:** filesystem (di-provision Grafana saat start).
- **Expected terminal output:** daftar file dashboard yang ditulis.
- **Database verification query:** tidak ada.
- **Success criteria:** 5 file JSON di `13_Infrastructure/grafana/dashboards/`.
- **Troubleshooting:** setelah regenerate, restart Grafana (`make obs-stop` lalu `make obs-start`).
- **Next step:** M2.

### M2 — make obs-start

- **Tujuan:** menjalankan exporter, Prometheus, Grafana.
- **Prerequisite:** B4 (role `msig_grafana_reader`), binary `prometheus` + `grafana`, `.env` berisi `GRAFANA_ADMIN_PASSWORD`.
- **Working directory:** root proyek.
- **Environment:** `.venv` (exporter) + binary sistem.
- **File yang perlu dipelajari:** `13_Infrastructure/native/observability.sh`, `msig_de/exporter.py`,
  `13_Infrastructure/prometheus/prometheus.yml`.
- **Exact execution command:**

```bash
make obs-start
make obs-status
```

- **Apa yang terjadi ketika command dijalankan:** lihat [environment_setup.md §10 G](environment_setup.md#10-proses-e6--prometheus-grafana-dan-metrics-exporter).
- **Function call chain:** `observability.sh start` → `start_one exporter` (`python -m msig_de.exporter` →
  `exporter.main()` → `start_http_server(9108, addr="127.0.0.1")`) → `start_one prometheus` → `start_one grafana`.
- **Input:** `monitoring.*` (dibaca exporter tiap scrape 15 detik).
- **Output:** 3 proses, PID di `13_Infrastructure/runtime/pids/`.
- **Destination:** port 9108 / 9090 / 3000.
- **Expected terminal output:** `started exporter (pid N)`, `started prometheus (pid N)`, `started grafana (pid N)`;
  `obs-status` → tiga baris `HTTP 200` (aktual 2026-12-13).
- **Database verification query:** tidak ada.
- **Success criteria:** tiga HTTP 200.
- **Troubleshooting:** baca `13_Infrastructure/runtime/logs/<nama>.out`.
- **Next step:** M3.

### M3 — make obs-verify

- **Tujuan:** membuktikan metric ter-scrape, rule dievaluasi, alert, datasource dan dashboard berisi data.
- **Prerequisite:** M2; minimal satu pipeline run.
- **Working directory:** root proyek.
- **Environment:** `.venv`.
- **File yang perlu dipelajari:** `07_Pipeline_Reliability/step15_collect_pipeline_metrics.py`, `alert_rules.yml`,
  `recording_rules.yml`.
- **Exact execution command:** `make obs-verify`
- **Apa yang terjadi ketika command dijalankan:** `.venv/bin/python 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py`
  memanggil exporter `/metrics`, API Prometheus (targets, PromQL contoh, rules, alerts), dan API Grafana (health,
  datasource, 5 dashboard; setiap panel Prometheus dieksekusi).
- **Function call chain:** `step15` → HTTP ke `127.0.0.1:9108/9090/3000` (Grafana auth `admin` + `GRAFANA_ADMIN_PASSWORD`).
- **Input:** stack berjalan.
- **Output:** `15_Execution_Evidence/07_reliability/observability_verification.json`.
- **Destination:** evidence.
- **Expected terminal output:** ringkasan per bagian; evidence berisi key `exporter`, `prometheus_targets`, `promql`,
  `rules`, `alerts`, `grafana_health`, `grafana_datasources`, `dashboards`.
- **Database verification query:** tidak ada.
- **Success criteria:** target Prometheus UP, datasource health OK, dashboard mengembalikan data.
- **Troubleshooting:** [reliability_and_observability.md](reliability_and_observability.md).
- **Next step:** E3-Streamlit.

---

## 7. Bagian E3 — Streamlit

### S1 — make app

- **Tujuan:** membuka UI belajar.
- **Prerequisite:** B2; idealnya D1–D2 sudah berjalan.
- **Working directory:** root proyek.
- **Environment:** `.venv`.
- **File yang perlu dipelajari:** `12_Application/app.py`, `12_Application/learning/auth.py`.
- **Exact execution command:**

```bash
make app
```

- **Apa yang terjadi ketika command dijalankan:** `.venv/bin/streamlit run 12_Application/app.py --server.port 8501
  --server.address 127.0.0.1`; berjalan di foreground sampai `Ctrl+C`.
- **Function call chain:** `streamlit` → `app.py` → `st.navigation(SECTIONS)` → halaman `12_Application/views/*.py`.
- **Input:** DB (read), evidence, docs.
- **Output:** UI `http://127.0.0.1:8501`.
- **Destination:** browser.
- **Expected terminal output:** `You can now view your Streamlit app in your browser.` + URL.
- **Database verification query:** tidak ada; cek `curl -s http://127.0.0.1:8501/_stcore/health` → `ok`.
- **Success criteria:** sidebar menampilkan A. System Overview, B. Initial Setup, C. Model Development & Training,
  D. End-to-End Pipeline Execution, E. Workshop M1–M8, F. Monitoring & Observability, G. Governance & Security,
  H. Execution History & Evidence.
- **Troubleshooting:** port terpakai → hentikan instance lama.
- **Next step:** gunakan halaman sesuai langkah (tabel di bawah).

| Langkah runbook | Halaman Streamlit |
|---|---|
| B3–B5 | Streamlit → B. Initial Setup → Step 1–4: Config → Source Loading; Database Explorer & ERD |
| C1–C2 | Streamlit → C. Model Development & Training → Training, Registry & Activation |
| D1–D4 | Streamlit → D. End-to-End Pipeline Execution → Step 5–13 per Run ID; Pipeline & Rekonsiliasi |
| D3 | Streamlit → F. Monitoring & Observability → Incident & Human Review |
| M2–M3 | Streamlit → F. Monitoring & Observability → Step 14–15: Incident & Observability; System Health & Tools |
| F | Streamlit → E. Workshop M1–M8 → Modul M1–M8 + cek.py |

Langkah destruktif `step02 --reset` sengaja tidak disediakan sebagai tombol di Streamlit (docstring
`12_Application/views/14_setup_steps.py`). Detail: [STREAMLIT_END_TO_END_TRACEABILITY.md](STREAMLIT_END_TO_END_TRACEABILITY.md).

---

## 8. Bagian F — Workshop execution M1–M8

Urutan belajar (M1 → M8) **tidak sama** dengan urutan runtime pipeline. Setiap modul punya `LAB.md` di
`17_Praktikum/M*/` dan diperiksa otomatis oleh `17_Praktikum/cek.py`. Pemetaan kurikulum:
[curriculum_mapping.md](curriculum_mapping.md).

### F0 — Paket peserta (TRAINER ONLY)

Trainer membangun ZIP peserta (tanpa `.env`, venv, data hasil generate, evidence, `kunci/`, dan bahan trainer):

```bash
.venv/bin/python 17_Praktikum/buat_paket_peserta.py            # paket peserta
.venv/bin/python 17_Praktikum/buat_paket_peserta.py --dengan-kunci --out <path_zip>   # paket trainer
```

Panduan trainer: `17_Praktikum/CATATAN_TRAINER.md` (tidak ikut paket peserta).

### F1 — Checker praktikum cek.py

- **Tujuan:** memvalidasi hasil lab peserta per modul secara otomatis.
- **Prerequisite:** langkah lab modul terkait sudah dijalankan.
- **Working directory:** root proyek.
- **Environment:** `.venv`.
- **File yang perlu dipelajari:** `17_Praktikum/cek.py` (`CEK = {"M1": cek_m1, ..., "M8": cek_m8}`), `17_Praktikum/_labkit.py`.
- **Exact execution command:**

```bash
.venv/bin/python 17_Praktikum/cek.py M1
.venv/bin/python 17_Praktikum/cek.py semua --json 15_Execution_Evidence/14_testing/cek_semua.json
```

- **Apa yang terjadi ketika command dijalankan:** menjalankan pemeriksaan modul (read-only atau di dalam transaksi
  yang di-ROLLBACK). Contoh M1: `source.claims` > 0, full load terakhir SUCCESS, reconciliation PASS semua tabel,
  ada run incremental dengan data baru dan rerun 0 baris, watermark ter-commit, plus latihan watermark peserta.
  Argumen: `modul` (`M1`…`M8` atau `semua`), `--kunci` (trainer: memeriksa folder kunci), `--json FILE`.
- **Function call chain:** `cek.py main()` → `CEK[modul](folder)` → `Laporan.cek()` → `ringkas()`.
- **Input:** DB + file latihan peserta di `17_Praktikum/M*/latihan/`.
- **Output:** status per pemeriksaan `LULUS` / `GAGAL` / `LEWATI`; JSON opsional.
- **Destination:** terminal / file `--json`.
- **Expected terminal output:** daftar pemeriksaan dengan status; exit code 1 bila ada pemeriksaan wajib GAGAL.
- **Database verification query:** tidak perlu (checker sudah meng-query).
- **Success criteria:** semua pemeriksaan wajib LULUS.
- **Troubleshooting:** setiap GAGAL menampilkan petunjuk exercise yang perlu diulang.
- **Next step:** modul berikutnya.

### F2 — Peta perintah per modul

| Modul | Prerequisite runtime | Perintah inti (root proyek, `.venv`) | Mengubah state? | Checker |
|---|---|---|---|---|
| M1 Fundamentals | B, D1 | `make load`, `make full`, `make incremental`, `make streaming` | Ya | `cek.py M1` |
| M2 AI-Assisted SQL | D1; `make data-large` | `.venv/bin/python 03_Database_Setup/step03_load_source_data.py --version v1 --size large --db bench`; `.venv/bin/python 05_AI_Assisted_SQL/step06_extract_metadata.py`; `.venv/bin/python 05_AI_Assisted_SQL/step07_sample_data.py --rows 200`; `.venv/bin/python 05_AI_Assisted_SQL/step07b_profile_for_ai.py`; `.venv/bin/python 05_AI_Assisted_SQL/step06b_validate_sql_pairs.py`; `.venv/bin/python 05_AI_Assisted_SQL/step06c_benchmark_sql.py --runs 5`; `.venv/bin/python 05_AI_Assisted_SQL/step06d_run_dialect_examples.py`; `.venv/bin/python 17_Praktikum/M2_AI_Assisted_SQL/buat_prompt.py` | bench DB (TRUNCATE source bench); file output | `cek.py M2` |
| M3 DQ & Anomaly | D1, C1 | `make profile`, `make dq`, `make detect` | Ya (dq/detect) | `cek.py M3` |
| M4 Reliability | D2; opsional M2–M3 monitoring | `make obs-start`, `make obs-verify`, D3 failure injection | Ya | `cek.py M4` |
| M5 AI Pipeline | C, D2; opsional E1 | `make enrich`, `make diagnose`, `make validate-ai`, E4 trigger DAG | Ya | `cek.py M5` |
| M6 Governance | B4, D1 | `make governance`, `make retention` (dry-run + backup) | audit log, backup | `cek.py M6` |
| M7 Workshop | B–D lengkap | `make scenarios` atau `.venv/bin/python 11_End_To_End_Workshop/step20_run_end_to_end.py --scenarios A B` | Ya (+ DB `msig_ai_de_v2`) | `cek.py M7` |
| M8 Presentasi | M7 | — (presentasi berbasis evidence) | Tidak | `cek.py M8` |

Bagian ini sengaja tidak memuat jawaban latihan; kunci hanya untuk trainer di `17_Praktikum/*/kunci/`.

### F3 — make governance dan make retention (M6)

- **Tujuan:** membuktikan least privilege, masking, payload AI tersanitasi, kebersihan secret/log, integritas model;
  lalu retensi dry-run + backup terverifikasi.
- **Prerequisite:** B4, D1; `pg_dump`/`pg_restore` di PATH untuk retention.
- **Working directory:** root proyek.
- **Environment:** `.venv`.
- **File yang perlu dipelajari:** `10_AI_Governance_Security/step19_execute_governance_checks.py`,
  `10_AI_Governance_Security/step19b_retention_and_backup.py`, `config.yaml › retention`.
- **Exact execution command:**

```bash
make governance
make retention          # DRY-RUN + backup
```

> ⚠️ `make retention ARGS=--apply` benar-benar menghapus baris `raw_*`/`stg_*`/quarantine/enriched untuk run lebih
> tua dari `staging_run_days` (30) dan folder runtime lebih tua dari `runtime_run_folder_days` (30). Warehouse,
> watermark, audit log, dan model registry tidak pernah dihapus. Jalankan `--apply` hanya dengan persetujuan; bila
> backup gagal, purge dibatalkan. `--no-backup` melewati backup.

- **Apa yang terjadi ketika command dijalankan:** step19 menjalankan tiap check dalam transaksi yang di-ROLLBACK,
  mencatat ALLOWED/DENIED vs expected, menulis satu baris per check ke `governance.audit_log`; exit 5 bila ada FAIL.
  step19b: backup `pg_dump` (custom format) lebih dulu → verifikasi `pg_restore --list` → daftar kandidat purge
  (dry-run) → simpan ≤ `keep_backups` (5) arsip.
- **Function call chain:** `step19 main()` → check × 36 → `governance.audit_log`; `step19b main()` → `pg_dump` →
  `pg_restore --list` → query kandidat retensi.
- **Input:** DB, file repo, log runtime.
- **Output:** `10_AI_Governance_Security/outputs/governance_check_report.json` + `governance_checklist_results.md`;
  `15_Execution_Evidence/10_governance/retention_backup_<ts>.json`; arsip di `13_Infrastructure/runtime/backups/`.
- **Destination:** `governance.audit_log`, filesystem.
- **Expected terminal output:** evidence aktual `governance_check_report.json`: `summary` total 36, passed 36, failed [].
- **Database verification query:**

```sql
SELECT action, outcome, count(*) FROM governance.audit_log GROUP BY 1,2 ORDER BY 1,2;
```

- **Success criteria:** 36/36 passed; file backup terverifikasi.
- **Troubleshooting:** `pg_dump: command not found` → tambahkan bin PostgreSQL ke PATH.
- **Next step:** F4.

### F4 — make scenarios (M7)

- **Tujuan:** menjalankan skenario end-to-end A–G + V3 dengan ekspektasi vs aktual.
- **Prerequisite:** B–D lengkap (step02 → step03 → step04 → step11 → step13).
- **Working directory:** root proyek.
- **Environment:** `.venv`.
- **File yang perlu dipelajari:** `11_End_To_End_Workshop/step20_run_end_to_end.py` (`SCENARIOS`), [WORKED_EXAMPLES.md](WORKED_EXAMPLES.md).
- **Exact execution command:**

```bash
make scenarios
# atau sebagian:
.venv/bin/python 11_End_To_End_Workshop/step20_run_end_to_end.py --scenarios A B C D E F G V3
```

- **Apa yang terjadi ketika command dijalankan:** A batch normal; B kegagalan DQ sistemik → BLOCKED + incident +
  rerun aman; C anomali volume spike dan missing batch; D transient retry dan fatal publish → FAILED + safe rerun;
  E risk enrichment ke warehouse; F security (step19); G dataset V2 di DB terpisah `msig_ai_de_v2`; V3 schema drift
  ditolak. Exception di satu skenario dicatat lalu lanjut; exit code 6 bila ada ekspektasi tidak terpenuhi.
  ⚠️ Skenario G menjalankan `step02_create_database_schema.py --reset` dengan `LOCAL_DB_NAME=msig_ai_de_v2`, jadi
  database V2 dikosongkan setiap kali (database V1 tidak tersentuh).
- **Function call chain:** `step20 main()` → `scenario_X()` → `simulate_batch` / `run_pipeline` / subprocess step03/step19.
- **Input:** DB V1 hasil bootstrap.
- **Output:** `15_Execution_Evidence/11_scenarios/scenario_<X>.json`, `scenario_summary.md`.
- **Destination:** DB utama, `msig_ai_de_v2`, evidence.
- **Expected terminal output (evidence aktual `scenario_summary.md`):** A 4/4, B 9/9, C 8/8, D 10/10, E 2/2, F 3/3,
  G 2/2, V3 1/1.
- **Database verification query:**

```sql
SELECT scenario, status, count(*) FROM monitoring.pipeline_runs WHERE scenario IS NOT NULL GROUP BY 1,2 ORDER BY 1,2;
```

- **Success criteria:** semua skenario memenuhi ekspektasi; exit code 0.
- **Troubleshooting:** baca `scenario_<X>.json` bagian `checks`.
- **Next step:** M8 presentasi berbasis evidence.

### F5 — Test suite

```bash
make test-unit     # tidak menulis DB; aktual 2026-12-13: 95 passed, 90 deselected
make test          # termasuk integration test: MENULIS data sintetis ke DB, LLM dipaksa OFFLINE_MOCK
```

Jalankan `make test` hanya pada database latihan.

---

## 9. Shutdown, rerun, dan reset

**Shutdown service** (root proyek):

```bash
make airflow-stop
make obs-stop
# Streamlit: Ctrl+C di terminalnya
```

**Rerun aman.** Full load dan incremental bersifat idempotent (upsert). Rerun setelah run FAILED/BLOCKED memproses
ulang perubahan yang belum ter-commit karena watermark tidak bergerak. Tidak perlu reset database.

**Reset penuh** ⚠️ (hanya dengan otorisasi; menghapus seluruh data proyek):

```bash
make db && make load && make full && make train
```

**Bersihkan folder runtime** ⚠️ (`rm -rf 13_Infrastructure/runtime/runs 13_Infrastructure/runtime/logs`; evidence
tetap): `make clean-runtime`. Gate file `runs/<run_id>/gate.json` run lama ikut hilang.

## 10. Checklist akhir

- [ ] B1 `cek_lingkungan.py` semua wajib ✅
- [ ] B4 schema: source 13, staging ≥25, warehouse 13, monitoring 12, governance 5; 8 role `msig_*`
- [ ] B5 `source.claims` > 0
- [ ] D1 run FULL SUCCESS, reconciliation PASS, watermark ter-commit
- [ ] C dua model ACTIVE
- [ ] D2 incremental SUCCESS, `idempotent: true`
- [ ] E1 Airflow health `healthy`, 5 DAG, 0 import error (opsional)
- [ ] E2 `obs-status` 3× HTTP 200, `obs-verify` evidence ada (opsional)
- [ ] E3 Streamlit `ok`
- [ ] F `cek.py semua` tanpa GAGAL wajib
