# Execution Lifecycles A–F

Dokumen ini memisahkan **enam siklus eksekusi** di project ini. Tujuannya agar pembaca tidak tertukar antara
pekerjaan yang hanya dilakukan sekali (setup), yang diulang sesekali (training), yang berjalan rutin (pipeline),
dan yang berjalan terus-menerus (service). Setiap dokumen lain di folder ini merujuk ke lifecycle di sini
alih-alih menjelaskan ulang.

- **Audience:** trainer, peserta, engineer yang menerima handover, tim operasional.
- **Prerequisites:** sudah membaca [README.md](README.md). Untuk instalasi lihat [environment_setup.md](environment_setup.md).
- **Last verified:** 2026-12-13. Isi `Makefile` diverifikasi dengan `make -n`; jadwal DAG dibaca dari `09_Airflow_Orchestration/dags/*.py`.

> **Istilah singkat.** *Lifecycle* = rangkaian langkah yang punya pemicu (trigger), frekuensi, dan output sendiri.
> *Idempotent* = aman dijalankan ulang; hasilnya sama bila input sama. *Destructive* = menghapus/menimpa data.

## Ringkasan

| Lifecycle | Kapan dijalankan | Frekuensi | Siapa | Menulis DB? | Destructive? |
|---|---|---|---|---|---|
| A. System Development | saat mengubah kode | sesuai kebutuhan | developer | tidak (kecuali integration test) | tidak |
| B. Initial Environment Setup | environment baru / reset kelas | sekali | trainer / engineer | ya | **ya** (`make db`) |
| C. Model Development and Training | sebelum pipeline pakai AI; retraining | sekali + berkala (DAG mingguan) | trainer / data scientist | ya (`governance.model_registry`) | tidak, tapi aktivasi model butuh otorisasi |
| D. Operational Pipeline | tiap batch | harian (DAG 04), per jam (DAG 02), atau manual | scheduler / trainer | ya | tidak (idempotent) |
| E. Persistent Services | selama kelas berlangsung | terus berjalan | trainer / ops | exporter & Grafana hanya baca | tidak |
| F. Workshop Execution | sesi praktikum | per modul M1–M8 | peserta | sebagian latihan (lihat LAB.md) | tidak |

```mermaid
flowchart LR
  A[A. System Development] --> B[B. Initial Environment Setup]
  B --> C[C. Model Development and Training]
  B --> D0[D. First FULL run - NO_ACTIVE_MODEL]
  D0 --> C
  C --> D[D. Operational Pipeline - INCREMENTAL]
  E[E. Persistent Services] -. observe .-> D
  D --> F[F. Workshop Execution]
  E -. UI .-> F
```

Diagram ini menunjukkan urutan logis. Perhatikan bahwa run FULL pertama (D0) terjadi **sebelum** training, karena
data history di `staging`/`warehouse` dibutuhkan untuk melatih model. Run itu berjalan dengan status model
`NO_ACTIVE_MODEL`: task AI dilewati dengan aman, dan data tetap dipublikasikan.

---

## A. System Development

**Business context.** Kode pipeline, checker praktikum, dan aplikasi Streamlit dikembangkan dan diuji sebelum
dipakai di kelas. Perubahan pada tahap ini tidak boleh merusak data training.

| Aspek | Isi |
|---|---|
| Trigger | developer mengubah file di `msig_de/`, `0x_*/step*.py`, `12_Application/`, `17_Praktikum/` |
| File utama | [msig_de/](../msig_de/) (library inti), [14_Testing/tests/](../14_Testing/tests/), [pyproject.toml](../pyproject.toml) |
| Perintah | `make test-unit` (tanpa tulis DB) · `make test` (integration, **menulis data sintetis**) |
| Output | hasil pytest; evidence di `15_Execution_Evidence/` hanya bila sengaja disimpan |
| Validasi | semua unit test lulus; `make -n <target>` untuk memeriksa perintah tanpa menjalankannya |
| Next | B (bila environment baru) atau D (bila hanya perubahan logika pipeline) |

```bash
# working dir: repo root, environment: .venv
make test-unit
```

Perintah ini menjalankan pytest dengan marker `not integration`, sehingga tidak ada tulisan ke database. Pakai ini
sebagai pemeriksaan pertama setelah mengubah kode. `make test` hanya dijalankan bila Anda siap database training
diisi data uji.

---

## B. Initial Environment Setup

**Business context.** Menyiapkan environment kosong sampai siap menerima pipeline: virtualenv, data sintetis,
schema database, role, dan data source.

| Urutan | Target | Perintah sebenarnya (`make -n`) | Output |
|---|---|---|---|
| 1 | `make setup` | `python3.11 -m venv .venv` + `pip install -r requirements.txt` + `pip install -e .`; menyalin `.env.example` → `.env` bila belum ada | `.venv/`, `.env` |
| 2 | `make data` | `02_Synthetic_Data/step01_generate_synthetic_data.py --all` | dataset v1/v2/v3 × small/medium |
| 3 | `make db` ⚠️ | `03_Database_Setup/step02_create_database_schema.py --reset --bench` lalu `13_Infrastructure/native/create_readonly_logins.py` | schema `source`, `staging`, `warehouse`, `monitoring`, `governance`, role, GRANT |
| 4 | `make load` ⚠️ | `03_Database_Setup/step03_load_source_data.py --version v1 --size medium` (validasi contract, lalu **TRUNCATE** semua tabel `source` dan COPY ulang) | tabel `source.*` terisi |
| 5 (opsional) | `make airflow-init` | `airflow.sh install`/`init` (lihat Makefile) | `.venv-airflow`, metadata DB Airflow, user admin |

> ⚠️ **`make load`** mengosongkan tabel `source` sebelum memuat ulang, termasuk perubahan hasil simulasi incremental. Jalankan hanya saat setup awal.
>
> ⚠️ **DESTRUCTIVE — `make db`.** Flag `--reset` menghapus dan membuat ulang semua schema project. Seluruh hasil
> run, model registry, dan audit log hilang. Jalankan **hanya** pada environment training baru, dengan persetujuan
> trainer. Jangan pernah dijalankan pada environment yang sedang dipakai peserta.

`make bootstrap` = `data db load full train`. Target ini menggabungkan B, run FULL pertama (D), dan C dalam satu
perintah. Karena mengandung `make db`, peringatan destruktif di atas juga berlaku.

Detail per langkah, termasuk expected output dan troubleshooting: [step_by_step_execution.md](step_by_step_execution.md).

---

## C. Model Development and Training

**Business context.** Dua model ML dilatih dari data history. *Batch anomaly* mendeteksi batch harian yang
janggal; *claim risk* memberi skor risiko per klaim. Model baru tidak boleh langsung dipakai tanpa persetujuan.

| Aspek | Isi |
|---|---|
| Prasyarat | B selesai **dan** minimal satu run FULL sukses (D), karena training membaca data history |
| Perintah | `make train` = `step11_train_anomaly_model.py --activate` + `step13_train_claim_risk_model.py --activate` |
| Terjadwal | DAG `msig_05_model_training`, `schedule="@weekly"`: `prepare_history` → (`train_anomaly_candidate` ∥ `train_risk_candidate`) → `evaluate_candidates` → `activate_models` |
| Output | artefak model + baris `governance.model_registry` (status `CANDIDATE` → `ACTIVE` → `RETIRED`) |
| Kontrol | DAG 05 hanya mengaktifkan model bila `dag_run.conf.activate == true`; tanpa itu model tetap `CANDIDATE` |
| Validasi | Streamlit → C. Model Development & Training → *Training, Registry & Activation*; query `SELECT model_name, status FROM governance.model_registry` |

> **Otorisasi.** `make train` memakai `--activate`, jadi model langsung menjadi `ACTIVE` dan mengganti model
> sebelumnya. Di environment kelas yang sedang berjalan, aktivasi model baru harus disetujui trainer.

Penjelasan fitur, split, threshold, dan metrik: [data_quality_and_anomaly.md](data_quality_and_anomaly.md),
[ai_runtime_use_cases.md](ai_runtime_use_cases.md), dan
[Bab 6 walkthrough](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#6-ai-model-training).

---

## D. Operational Pipeline

**Business context.** Ini pekerjaan rutin data engineering: mengambil perubahan data source, memvalidasi,
memperkaya dengan AI, mempublikasikan ke warehouse, lalu mencatat bukti. Pipeline ini idempotent: watermark
hanya maju setelah publish dan reconciliation sukses.

| Mode | Perintah | Pemicu |
|---|---|---|
| FULL (pertama kali) | `make full` = `04_Data_Engineering_Fundamentals/step04_full_load.py` | manual, setelah B |
| INCREMENTAL | `make incremental` = `step05_incremental_load.py --simulate 1 --rerun` (mensimulasikan 1 hari bisnis, lalu membuktikan idempotency) | manual |
| CLI langsung | `.venv/bin/python -m msig_de.pipeline run --mode FULL\|INCREMENTAL [--inject transient:TASK\|fatal:TASK]` | manual |
| Airflow harian | DAG `msig_04_main_ai_pipeline`, `schedule=timedelta(days=1)`, `max_active_runs=1` | scheduler |
| Airflow per jam | DAG `msig_02_incremental_watermark`, `schedule=timedelta(hours=1)` | scheduler |
| Manual DAG | `msig_01_basic_etl`, `msig_03_data_quality` (`schedule=None`) | trigger dari Airflow UI |

Alur 19 task utama: `initialize` → `source_availability` → `incremental_extract` → `schema_validation` →
`raw_staging` → `transform` → (`profile` ∥ `great_expectations` ∥ `batch_metrics` → `anomaly_inference`) →
`quality_gate` → `claim_risk_classification` → `enrich` → `warehouse_publish` → `refresh_data_marts` →
`reconciliation` → `commit_watermark` → `update_metrics` → `finalize`.

Bila quality gate `FAIL`, run berstatus `BLOCKED` dan jalur kegagalan berjalan: `quarantine_batch` →
`create_incident` → `llm_diagnosis` → `human_review` → `notify`. Bila terjadi exception teknis, run berstatus
`FAILED` dan jalur yang sama berjalan tanpa `quarantine_batch`. Watermark tidak maju di kedua kasus.

| Output | Lokasi |
|---|---|
| Status run & task | `monitoring.pipeline_runs`, `monitoring.task_runs` |
| Data | `staging.*` → `warehouse.fact_*`, `warehouse.dim_*`, data mart |
| Bukti per run | `13_Infrastructure/runtime/runs/<run_id>/*.json` (mis. `gate.json`) |
| DQ / anomaly | `monitoring.dq_results`, `monitoring.anomaly_results`, `staging.quarantine` |
| Watermark | `monitoring.watermark_pending` → `monitoring.watermarks` |

Validasi: Streamlit → D. End-to-End Pipeline Execution → *Step 5–13 per Run ID*, dan H. Execution History & Evidence → *Run ID Traceability*.
Detail: [airflow_orchestration.md](airflow_orchestration.md),
[reliability_and_observability.md](reliability_and_observability.md),
[runbook_incidents.md](runbook_incidents.md).

---

## E. Persistent Services

**Business context.** Service yang berjalan terus selama kelas untuk observasi dan UI. Service ini tidak
mengubah data bisnis.

| Service | Port (127.0.0.1) | Start / Stop | Health check |
|---|---|---|---|
| PostgreSQL | 5432 (default `LOCAL_DB_PORT`) | dikelola OS (mis. Homebrew/systemd) | `pg_isready` |
| Exporter (`msig_de.exporter`) | 9108 | `bash 13_Infrastructure/native/observability.sh start\|stop\|status` (= `make obs-start` / `obs-stop` / `obs-status`) | `curl -s 127.0.0.1:9108/metrics \| head` |
| Prometheus | 9090 | sama (observability.sh) | `curl -s 127.0.0.1:9090/-/ready` |
| Grafana | 3000 | sama (observability.sh) | `curl -s 127.0.0.1:3000/api/health` |
| Airflow scheduler + webserver | 8080 | `bash 09_Airflow_Orchestration/airflow.sh start\|stop\|status` (`make airflow-start` / `airflow-stop`) | `curl -s 127.0.0.1:8080/health` |
| Streamlit | 8501 | `make app` (Ctrl+C untuk berhenti) | `curl -s 127.0.0.1:8501/_stcore/health` |

Health check di atas hanya membaca, jadi aman dijalankan kapan saja. Interval berbeda dan sering tertukar:
Prometheus scrape setiap 15 s, aturan alert dievaluasi setiap 15 s, dashboard Grafana refresh setiap 30 s, sedangkan
pipeline berjalan harian/per jam. Artinya metrik baru terlihat paling cepat sekitar 15–45 detik setelah run selesai.

Mode Docker (`13_Infrastructure/docker/`) tersedia, tetapi pada mesin build berstatus **BLOCKED** karena Docker daemon tidak berjalan di mesin build (CLI 29.8.0 terpasang per 2026-12-13, tetapi `docker info` gagal). Jalur yang dieksekusi dan diverifikasi adalah mode native di atas.

---

## F. Workshop Execution

**Business context.** Peserta mempraktikkan modul M1–M8 di `17_Praktikum/` tanpa merusak pipeline utama.

| Aspek | Isi |
|---|---|
| Prasyarat | B, C, dan minimal satu run D selesai; service E berjalan untuk modul monitoring |
| Materi | `17_Praktikum/Mx_*/LAB.md`, file kerja di `latihan/` |
| Checker | `.venv/bin/python 17_Praktikum/cek.py M1..M8\|semua [--json FILE]`; status `LULUS` / `GAGAL` / `LEWATI` |
| UI | Streamlit → E. Workshop M1–M8 (*Modul M1–M8 + cek.py*, *M2 AI-SQL Validation*, *SQL Engineering & Plans*) |
| Output | file di `latihan/` milik peserta; hasil checker JSON di `13_Infrastructure/runtime/app/` (bila dijalankan dari Streamlit) |
| Next | modul berikutnya; urutan dan alasannya di [curriculum_mapping.md](curriculum_mapping.md) |

```bash
# working dir: repo root, environment: .venv
.venv/bin/python 17_Praktikum/cek.py M3
```

Checker hanya membaca file latihan dan database, lalu mencetak status per latihan. Hasil `LEWATI` berarti
prasyarat latihan belum ada (mis. file belum dibuat), bukan gagal.

> **TRAINER ONLY.** Opsi `--kunci` menjalankan checker terhadap folder `kunci/`, dan `CATATAN_TRAINER.md` berisi
> panduan fasilitasi. Keduanya tidak termasuk di paket peserta (`17_Praktikum/buat_paket_peserta.py`).
