# Airflow Orchestration (Modul M5)

Dokumen ini menjelaskan bagaimana pipeline klaim asuransi MSIG (sintetis) dijalankan sebagai **DAG Apache Airflow**: konsep dasar orkestrasi untuk pemula, lalu implementasi aktual di repository — kelima DAG di [`09_Airflow_Orchestration/dags/`](../09_Airflow_Orchestration/dags/), task per task, dependency, branching quality gate, retry, failure path, incident creation, watermark commit, cara menjalankan (manual dan terjadwal), Airflow UI, dan inspeksi log. Semua nama task, function, path, dan command di dokumen ini diambil dari source code dan evidence.

**Audience:** peserta workshop (data engineer pemula–menengah), trainer, dan engineer yang akan memelihara DAG.

**Prerequisites:** bootstrap Lifecycle B dan C selesai (database terisi, `make full` dan `make train` pernah dijalankan — lihat [EXECUTION_LIFECYCLES.md](EXECUTION_LIFECYCLES.md)); `.venv` proyek ada; PostgreSQL lokal hidup; Python 3.11 tersedia untuk `.venv-airflow`.

**Last verified:** 2026-12-13

---

## Daftar Isi

1. [Status verifikasi](#1-status-verifikasi)
2. [Konsep dasar orkestrasi](#2-konsep-dasar-orkestrasi)
3. [Proses: orkestrasi pipeline dengan Airflow (A–L)](#3-proses-orkestrasi-pipeline-dengan-airflow-al)
4. [Implementasi per DAG](#4-implementasi-per-dag)
5. [Perilaku penting: sequential, parallel, branching, retry, failure, watermark](#5-perilaku-penting-sequential-parallel-branching-retry-failure-watermark)
6. [Deployment dan eksekusi step-by-step](#6-deployment-dan-eksekusi-step-by-step)
7. [Airflow UI dan inspeksi log](#7-airflow-ui-dan-inspeksi-log)
8. [Validation matrix (evidence)](#8-validation-matrix-evidence)
9. [Troubleshooting](#9-troubleshooting)
10. [Keterbatasan yang diketahui](#10-keterbatasan-yang-diketahui)
11. [Cloud Composer (adaptasi, tidak diprovisikan)](#11-cloud-composer-adaptasi-tidak-diprovisikan)

---

## 1. Status verifikasi

| Item | Status | Bukti |
|---|---|---|
| Struktur 5 DAG, 0 import error, dependency DAG 4, `NO_RETRY_TASKS` sinkron dengan `pipeline.NO_RETRY` | **EXECUTION VERIFIED** (2026-12-13) | `.venv/bin/python -m pytest 14_Testing/tests/test_airflow_dags.py -q` → 3 passed |
| Airflow webserver/scheduler hidup di :8080 | **EXECUTION VERIFIED** (2026-12-13) | `curl -s http://127.0.0.1:8080/health` → `metadatabase: healthy`, `scheduler: healthy` |
| 10 run nyata (success, no-change, DQ, retry, blocked, technical failure, safe rerun, training) | **EXECUTION VERIFIED** (2026-12-02) | [`15_Execution_Evidence/09_airflow/airflow_validation_matrix.json`](../15_Execution_Evidence/09_airflow/airflow_validation_matrix.json) |
| `retries=0` otomatis untuk task di `NO_RETRY_TASKS` | **STATIC VERIFIED** | Ditambahkan ke [`msig_common.py`](../09_Airflow_Orchestration/dags/msig_common.py) **setelah** matrix 2026-12-02 dibuat; matrix belum diulang (lihat [§5.4](#54-retry-dua-lapis)) |
| Trigger DAG pada sesi verifikasi dokumentasi ini | **NOT TESTED** (sengaja) | Trigger DAG menulis ke database; dilarang pada audit dokumentasi |

---

## 2. Konsep dasar orkestrasi

Bagian ini untuk pembaca yang belum pernah memakai Airflow. Setiap istilah dijelaskan dengan contoh dari repository ini.

| Istilah | Definisi sederhana | Contoh di repository |
|---|---|---|
| **Pipeline** | Rangkaian langkah pemrosesan data yang berurutan, dari sumber sampai tujuan. | 19 task di `MAIN_TASKS` ([`msig_de/pipeline.py`](../msig_de/pipeline.py)): `initialize` → … → `finalize`. |
| **Orchestrator** | Program yang menentukan *kapan* dan *dalam urutan apa* langkah dijalankan, lalu mencatat statusnya. Orchestrator tidak memproses data sendiri. | Apache Airflow 2.10.5. Logika data tetap di paket `msig_de`. |
| **DAG** (Directed Acyclic Graph) | Graf berarah tanpa siklus: kumpulan task beserta panah dependency. "Tanpa siklus" berarti tidak ada task yang menunggu dirinya sendiri. Di Airflow, satu DAG = satu file Python. | `dag_04_main_ai_pipeline.py` mendefinisikan DAG `msig_04_main_ai_pipeline`. |
| **Task** | Satu node dalam DAG = satu unit kerja yang bisa sukses, gagal, di-skip, atau di-retry secara independen. | Task `quality_gate`, task `warehouse_publish`. |
| **Operator** | "Template" yang menentukan *jenis* pekerjaan sebuah task. Task = instance operator. | `BashOperator` (menjalankan perintah shell), `BranchPythonOperator` (memilih cabang), `ShortCircuitOperator` (menghentikan cabang bila kondisi False). |
| **Scheduler** | Proses Airflow yang memindai folder DAG, membuat *DAG run* sesuai jadwal, dan mengantrekan task yang dependency-nya sudah terpenuhi. | `airflow scheduler`, dijalankan `bash 09_Airflow_Orchestration/airflow.sh start`. |
| **Executor** | Komponen yang benar-benar menjalankan task yang sudah diantrekan. | `LocalExecutor`: task berjalan sebagai proses paralel di mesin yang sama (`AIRFLOW__CORE__PARALLELISM=8`). |
| **DAG run** | Satu eksekusi DAG, punya `run_id` unik. | `run_id` Airflow dinormalisasi `safe_run_id()` lalu menjadi `monitoring.pipeline_runs.run_id`. |
| **Dependency** | Aturan "task B baru boleh jalan setelah task A". Ditulis dengan operator `>>`. `[a, b] >> c` = a dan b paralel, c menunggu keduanya. | `transform >> [profile, great_expectations, batch_metrics]`. |
| **Trigger rule** | Syarat status upstream agar task boleh jalan. Default `all_success` (semua upstream sukses). | `incident_on_failure` memakai `one_failed`: jalan bila **minimal satu** upstream gagal. |
| **Branching** | Memilih *satu* jalur dari beberapa jalur hilir berdasarkan kondisi saat runtime; jalur yang tidak dipilih menjadi `skipped`. | `gate_branch` memilih `claim_risk_classification` (gate PASS) atau `quarantine_batch` (gate FAIL). |
| **Short-circuit** | Menghentikan seluruh hilir (status `skipped`) bila kondisi False, tanpa menganggap run gagal. | `has_changes` di DAG 2: tidak ada baris baru → hilir di-skip. |
| **Retry** | Menjalankan ulang task yang gagal secara otomatis. | `DEFAULT_ARGS["retries"] = 1` (lapis Airflow) dan `pipeline.retry.max_attempts = 3` (lapis runtime). |
| **XCom** | Mekanisme Airflow untuk mengoper nilai kecil antar task. `BashOperator` mendorong baris stdout terakhir ke XCom. | `has_changes` membaca XCom `incremental_extract` → `rows_out`. |
| **`dag_run.conf`** | Parameter JSON yang diberikan saat trigger. | `{"mode": "FULL"}`, `{"inject": "fatal:reconciliation"}`, `{"activate": true}`. |
| **Metadata DB** | Database milik Airflow sendiri untuk status DAG run/task instance. Terpisah dari data bisnis. | Database `airflow_meta` (dibuat `airflow.sh init`). |
| **Airflow Connection** | Kredensial koneksi yang dikelola Airflow, bukan ditulis di kode DAG. | `msig_monitoring_db`, didefinisikan env `AIRFLOW_CONN_MSIG_MONITORING_DB` di `airflow.sh` (login read-only). |
| **Paused / unpaused** | DAG paused tidak dijadwalkan dan run hasil trigger tidak dieksekusi. | `AIRFLOW__CORE__DAGS_ARE_PAUSED_AT_CREATION=True`: DAG baru selalu mulai paused. |

---

## 3. Proses: orkestrasi pipeline dengan Airflow (A–L)

### A. Business Context

- **Mengapa diperlukan?** Klaim asuransi baru dan perubahan status klaim/premi terjadi setiap hari. Pipeline harus berjalan otomatis setiap hari, berurutan dengan benar (misalnya publish ke warehouse hanya setelah quality gate lulus), dan meninggalkan jejak status yang bisa diaudit.
- **Masalah yang diselesaikan:** tanpa orchestrator, operator harus menjalankan 19 langkah secara manual, mengingat urutannya, dan menangani kegagalan sendiri. Airflow memberi penjadwalan, dependency eksplisit, retry, branching, jalur kegagalan, dan UI status.
- **Dampak bila tidak dilakukan:** data warehouse klaim basi (laporan klaim dan premi tidak terbarui), batch bermasalah bisa terpublikasi bila urutan dilanggar, dan kegagalan tidak memicu incident/review.
- **Hubungan dengan use case MSIG:** DAG 4 adalah pipeline harian AI-enabled: DETECT (anomali volume klaim), ENRICH (skor risiko klaim), DIAGNOSE (diagnosis incident oleh LLM dengan human review).

### B. Technical Objective

Menjalankan task yang sama dengan runner Python lokal (`python -m msig_de.pipeline run`) sebagai task Airflow terpisah, sehingga:

1. setiap task punya status, log, dan retry sendiri di Airflow;
2. task independen berjalan paralel (`profile`, `great_expectations`, `batch_metrics`);
3. keputusan quality gate menentukan cabang (publish vs quarantine);
4. kegagalan teknis memicu rantai incident → diagnosis LLM → human review → notifikasi;
5. watermark hanya dikomit setelah publish dan reconciliation sukses;
6. status akhir run tercatat di `monitoring.pipeline_runs` (dibaca exporter Prometheus dan Streamlit).

### C. Position in End-to-End Flow

| Aspek | Nilai |
|---|---|
| Proses sebelumnya | Lifecycle B (setup DB, load data awal) dan C (training + aktivasi model). Untuk data baru: simulasi hari bisnis (`msig_de.simulator.simulate_batch`). |
| Proses saat ini | Lifecycle D (Operational Pipeline) dijalankan oleh Airflow; Airflow sendiri adalah layanan Lifecycle E (Persistent Services). |
| Proses berikutnya | Observability (exporter → Prometheus → Grafana, lihat [reliability_and_observability.md](reliability_and_observability.md)); review incident ([runbook_incidents.md](runbook_incidents.md)). |
| Dependency | `.venv` proyek (kode `msig_de`), PostgreSQL (`msig_ai_de` + `airflow_meta`), `.env` (password admin Airflow + login read-only Grafana untuk Connection). |
| Mandatory/optional | **Optional.** Runner Python lokal (`make full`, `make incremental`) menghasilkan output yang sama. Airflow adalah jalur orkestrasi produksi-like untuk Modul M5. |
| Frekuensi | DAG 2: tiap jam; DAG 4: harian; DAG 5: mingguan — **hanya bila DAG di-unpause**. DAG 1 dan 3: manual. |

### D. Relevant Files

| File Path | Function/Class | Purpose | Called By |
|---|---|---|---|
| [`09_Airflow_Orchestration/airflow.sh`](../09_Airflow_Orchestration/airflow.sh) | subcommand `install`, `init`, `start`, `stop`, `status`, `cli` | Menyiapkan `.venv-airflow`, `airflow_meta`, env Airflow, Connection, start/stop scheduler+webserver | Operator (manual), `make airflow-init/-start/-stop` |
| [`09_Airflow_Orchestration/dags/msig_common.py`](../09_Airflow_Orchestration/dags/msig_common.py) | `DEFAULT_ARGS`, `NO_RETRY_TASKS`, `pipeline_task()`, `training_task()`, `gate_decision()`, `init_task()` | Helper bersama: membuat `BashOperator` yang memanggil `.venv/bin/python -m msig_de.pipeline task …` | Semua file DAG |
| [`09_Airflow_Orchestration/dags/dag_01_basic_etl.py`](../09_Airflow_Orchestration/dags/dag_01_basic_etl.py) | DAG `msig_01_basic_etl` | FULL load linear tanpa AI | Scheduler (manual trigger) |
| [`09_Airflow_Orchestration/dags/dag_02_incremental_watermark.py`](../09_Airflow_Orchestration/dags/dag_02_incremental_watermark.py) | DAG `msig_02_incremental_watermark`, `_has_changes()` | Incremental + ShortCircuit + watermark commit | Scheduler (tiap jam) |
| [`09_Airflow_Orchestration/dags/dag_03_data_quality.py`](../09_Airflow_Orchestration/dags/dag_03_data_quality.py) | DAG `msig_03_data_quality` | Validasi DQ saja (tanpa publish/watermark) | Scheduler (manual trigger) |
| [`09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py`](../09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py) | DAG `msig_04_main_ai_pipeline`, `MAIN`, `_branch()`, `_finish()` | Pipeline utama AI + branching + failure path | Scheduler (harian) |
| [`09_Airflow_Orchestration/dags/dag_05_model_training.py`](../09_Airflow_Orchestration/dags/dag_05_model_training.py) | DAG `msig_05_model_training` | Train/evaluate/activate model terkontrol | Scheduler (`@weekly`) |
| [`msig_de/pipeline.py`](../msig_de/pipeline.py) | `main()`, `run_single_task()`, `TASK_FUNCS`, `NO_RETRY`, `t_<task>()`, `gate_branch()`, `maybe_inject()` | Implementasi setiap task; CLI `task <task_id> --run-id` | `BashOperator` setiap task |
| [`msig_de/training_tasks.py`](../msig_de/training_tasks.py) | `prepare_history()`, `train_anomaly()`, `train_risk()`, `evaluate()`, `activate()`, `ACCEPTANCE` | Task DAG 5 | `training_task()` |
| [`msig_de/runtime.py`](../msig_de/runtime.py) | `run_task()`, `safe_run_id()`, `start_run()`, `finish_run()` | Instrumentasi, retry runtime, timeout, status run | `run_single_task()`, `_finish()` |
| [`09_Airflow_Orchestration/af_api.py`](../09_Airflow_Orchestration/af_api.py) | `dags()`, `trigger()`, `wait()`, `evidence()` | REST client: discovery, trigger (auto-unpause), tunggu, ambil log tersanitasi | Operator, `validate_airflow.py` |
| [`09_Airflow_Orchestration/validate_airflow.py`](../09_Airflow_Orchestration/validate_airflow.py) | matrix 10 run | Validasi end-to-end dengan run nyata (menulis data) | `make airflow-validate` |
| [`14_Testing/tests/test_airflow_dags.py`](../14_Testing/tests/test_airflow_dags.py) | `test_no_import_errors_and_five_dags`, `test_main_dag_structure`, `test_no_retry_sets_in_sync` | Uji struktur DAG (read-only) | pytest |

### E. Prerequisites

| Prerequisite | Cara memeriksa (working directory: repo root) | Hasil yang diharapkan |
|---|---|---|
| `.venv` proyek berisi `msig_de` | `.venv/bin/python -c "import msig_de.pipeline; print('ok')"` | `ok` |
| `.venv-airflow` terpasang | `ls .venv-airflow/bin/airflow` | path tercetak (bila tidak ada: `bash 09_Airflow_Orchestration/airflow.sh install`) |
| PostgreSQL hidup dan model aktif | `.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql(\"SELECT model_name, model_version FROM governance.model_registry WHERE status='ACTIVE'\"))"` | 2 baris: `batch_anomaly_iforest`, `claim_risk_classifier` (tanpa model aktif, task AI selesai dengan `NO_ACTIVE_MODEL`) |
| Watermark awal ada (setelah `make full`) | `.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql('SELECT count(*) FROM monitoring.watermarks'))"` | `count` > 0 |
| `.env` memuat `AIRFLOW_ADMIN_PASSWORD`, `GRAFANA_PG_USER`, `GRAFANA_PG_PASSWORD` | `grep -c -E '^(AIRFLOW_ADMIN_PASSWORD\|GRAFANA_PG_USER\|GRAFANA_PG_PASSWORD)=' .env` (hanya menghitung, tidak mencetak nilai) | `3` |
| Port 8080 dan 8793 bebas (sebelum start) | `lsof -iTCP:8080 -sTCP:LISTEN` | kosong sebelum start; setelah start, proses `airflow` |
| Airflow hidup | `bash 09_Airflow_Orchestration/airflow.sh status` | JSON health dengan `"scheduler": {... "status": "healthy"}` |

> **Penting:** jangan mencetak isi `.env`. `airflow.sh` membacanya sendiri (`set -a; source "$ROOT/.env"`).

### F. Input

| Input | Sumber | Dipakai oleh |
|---|---|---|
| `dag_run.conf` | JSON saat trigger. DAG 1/3/4: `mode` (`INCREMENTAL`/`FULL`, hanya DAG 4 membaca `mode` dari conf), `inject` (`transient:TASK`, `fatal:TASK`, `airflow_retry:TASK`). DAG 2: `simulate_days` (default 1), `inject_source`. DAG 5: `activate` (default `false`). | `init_task()`, task `initialize`, `simulate_source_activity`, `activate_models` |
| `{{ run_id }}` | Dibuat Airflow (`manual__…`, `scheduled__…`, atau `--run-id` custom) | Diteruskan ke setiap task sebagai `--run-id`; dinormalisasi `safe_run_id()` (karakter selain `A-Za-z0-9_-` → `_`, maks. 80) |
| Tabel `source.*` | PostgreSQL schema `source` (11 tabel di `pipeline.incremental_tables`, [`config.yaml`](../00_Project_Configuration/config.yaml)) | `incremental_extract` |
| `monitoring.watermarks` | Watermark committed sebelumnya | `incremental_extract` (batas bawah extract) |
| Model aktif di `governance.model_registry` | Hasil Lifecycle C | `anomaly_inference`, `claim_risk_classification` |
| Konfigurasi | [`00_Project_Configuration/config.yaml`](../00_Project_Configuration/config.yaml): `pipeline.retry`, `pipeline.task_timeout_seconds`, `data_quality.*` | Runtime dan task |

### G. Processing Logic

**Pola inti: Airflow hanya memanggil CLI.** Logika bisnis tidak ditulis di DAG. Setiap task adalah `BashOperator` yang menjalankan modul `msig_de` di `.venv` proyek.

```python
# 09_Airflow_Orchestration/dags/msig_common.py
PROJECT = Path(os.environ.get("MSIG_PROJECT_ROOT", Path(__file__).resolve().parents[2]))
PY = PROJECT / ".venv" / "bin" / "python"
RUN = '"{{ run_id }}"'

NO_RETRY_TASKS = {"quality_gate", "warehouse_publish", "reconciliation", "commit_watermark", "schema_validation"}

def pipeline_task(task_id: str, extra: str = "", **kwargs) -> BashOperator:
    if task_id in NO_RETRY_TASKS:
        kwargs.setdefault("retries", 0)
    cmd = f'cd "{PROJECT}" && "{PY}" -m msig_de.pipeline task {task_id} --run-id {RUN} {extra}'
    return BashOperator(task_id=task_id, bash_command=cmd, **kwargs)
```

Penjelasan:

- **Fungsi:** membuat satu task Airflow untuk satu `task_id` pipeline.
- **Mengapa perlu:** Airflow berjalan di `.venv-airflow` dengan dependency yang di-pin sendiri (constraints resmi Airflow). Pipeline butuh pandas, scikit-learn, Great Expectations. Dengan memanggil `.venv/bin/python` lewat shell, kedua set dependency tidak bentrok, dan logika task **identik** dengan runner Python lokal.
- **Parameter:** `task_id` (harus salah satu `TASK_FUNCS` di `pipeline.py`), `extra` (argumen CLI tambahan, mis. `--mode FULL`), `**kwargs` (diteruskan ke `BashOperator`, mis. `trigger_rule`, `retries`).
- **`PROJECT`:** root repo, dari env `MSIG_PROJECT_ROOT` (diekspor `airflow.sh`) atau dua folder di atas file DAG.
- **`RUN`:** template Jinja `{{ run_id }}`, dirender Airflow saat task dijalankan.
- **`NO_RETRY_TASKS`:** salinan `pipeline.NO_RETRY`. Task yang mengubah state kritis (gate, publish, reconciliation, watermark, schema contract) mendapat `retries=0` kecuali pemanggil mengisi `retries` secara eksplisit. Kesamaan kedua set diuji `test_no_retry_sets_in_sync`.
- **Return value:** objek `BashOperator`. **Side effect:** tidak ada saat parsing DAG; side effect terjadi saat task dieksekusi (menulis DB/file oleh `msig_de`).

**Apa yang terjadi saat satu task dieksekusi** (contoh `quality_gate`):

1. Scheduler melihat semua upstream `quality_gate` sukses → task instance diantrekan.
2. `LocalExecutor` mem-fork proses worker; `BashOperator` merender `{{ run_id }}` lalu menjalankan `cd "<PROJECT>" && "<PROJECT>/.venv/bin/python" -m msig_de.pipeline task quality_gate --run-id "<run_id>"`.
3. `msig_de.pipeline.main()` menormalisasi run_id (`safe_run_id`), lalu `run_single_task("quality_gate", run_id)`.
4. `run_single_task()` memanggil `runtime.run_task()` dengan `retries=1` (artinya **maksimum 1 attempt** untuk task NO_RETRY). `run_task()` menulis `monitoring.task_runs` (RUNNING → SUCCESS/FAILED), menerapkan timeout 600 s, dan mencatat `task_duration_seconds` di `monitoring.metrics`.
5. `t_quality_gate()` menjalankan `quality.evaluate()`, menulis `gate.json` di `13_Infrastructure/runtime/runs/<run_id>/`, meng-update `monitoring.pipeline_runs.gate_decision`, dan bila FAIL menulis alert CRITICAL ke `monitoring.alerts`. Task tetap **sukses** walau gate FAIL; percabangan dilakukan `gate_branch`.
6. Baris stdout terakhir (JSON ringkas ≤ 4000 karakter) didorong Airflow ke XCom. Exit code 0 → task `success` di `airflow_meta`; exit code ≠ 0 → `failed` atau `up_for_retry`.

**State antar task** tidak lewat Airflow. Task berikutnya adalah proses lain yang membaca hasil task sebelumnya dari PostgreSQL atau folder run `13_Infrastructure/runtime/runs/<run_id>/` (mis. `landing/*.parquet`, `gate.json`, `risk_scores.parquet`). Yang kembali ke Airflow hanya exit code dan XCom.

**Default args** (berlaku untuk semua task kecuali di-override):

```python
DEFAULT_ARGS = {
    "owner": "data-engineering-training",
    "retries": 1,                              # Airflow-level retry (task process failure)
    "retry_delay": timedelta(seconds=5),
    "retry_exponential_backoff": True,
    "max_retry_delay": timedelta(seconds=30),
    "execution_timeout": timedelta(minutes=10),
}
```

Penjelasan: setiap proses task yang exit ≠ 0 di-retry **sekali** oleh Airflow (jeda awal 5 s, eksponensial, maks. 30 s), kecuali task NO_RETRY dan task yang diberi `retries=0` eksplisit (failure path, `mark_run_*`, `evaluate_candidates`, `activate_models`). `execution_timeout` 10 menit membunuh proses task yang lebih lama.

### H. Execution Instructions

Langkah lengkap ada di [§6 Deployment dan eksekusi step-by-step](#6-deployment-dan-eksekusi-step-by-step). Ringkasnya (terminal, working directory = repo root):

```bash
bash 09_Airflow_Orchestration/airflow.sh install    # sekali: buat .venv-airflow
bash 09_Airflow_Orchestration/airflow.sh init       # sekali: airflow_meta, migrate, user admin
bash 09_Airflow_Orchestration/airflow.sh start      # scheduler + webserver
bash 09_Airflow_Orchestration/airflow.sh status     # health
.venv/bin/python 09_Airflow_Orchestration/af_api.py dags
.venv/bin/python 09_Airflow_Orchestration/af_api.py trigger msig_04_main_ai_pipeline --conf '{"mode":"INCREMENTAL"}' --wait
```

### I. Output

| Output | Lokasi | Ditulis oleh |
|---|---|---|
| Status DAG run / task instance | Metadata DB `airflow_meta` (tampil di UI) | Airflow |
| Status run pipeline | `monitoring.pipeline_runs` (`status` RUNNING/SUCCESS/BLOCKED/FAILED, `orchestrator='airflow'`, `gate_decision`) | `start_run()`, `t_quality_gate()`, `finish_run()` |
| Status per attempt task | `monitoring.task_runs` (`attempt`, `status` RUNNING/RETRY/SUCCESS/FAILED, `duration_seconds`, `rows_in/out`, `error_message` tersanitasi) | `runtime.run_task()` |
| Metric | `monitoring.metrics` | `record_metric()` |
| Data | `staging.*`, `warehouse.*`, `monitoring.*`, `governance.*` sesuai task | task `msig_de` |
| Log task Airflow | `09_Airflow_Orchestration/airflow_home/logs/dag_id=<dag>/run_id=<run>/task_id=<task>/attempt=<n>.log` | Airflow |
| Log aplikasi JSON | `13_Infrastructure/runtime/logs/pipeline.jsonl` | `msig_de.logging_utils` |
| Notifikasi lokal (failure path) | `13_Infrastructure/runtime/notifications/<run_id>.json` | `incidents.notify()` |

### J. Validation

1. Struktur DAG (read-only):

   ```bash
   .venv/bin/python -m pytest 14_Testing/tests/test_airflow_dags.py -q
   ```

   Expected: `3 passed`.

2. Status run terakhir dari Airflow (read-only SQL):

   ```bash
   .venv/bin/python -c "from msig_de.db import read_sql; print(read_sql(\"SELECT run_id, status, gate_decision, started_at, round(duration_seconds,1) AS dur FROM monitoring.pipeline_runs WHERE orchestrator='airflow' ORDER BY started_at DESC LIMIT 5\"))"
   ```

   Interpretasi: `SUCCESS` = jalur utama selesai; `BLOCKED` = gate FAIL (jalur blocked); `FAILED` = kegagalan teknis (jalur `one_failed`); `RUNNING` yang lama = run yang tidak pernah ditutup (lihat [§10](#10-keterbatasan-yang-diketahui)).

3. Watermark hanya maju bila publish + reconciliation sukses:

   ```bash
   .venv/bin/python -c "from msig_de.db import read_sql; print(read_sql('SELECT table_name, last_updated_at, committed_run_id, committed_at FROM monitoring.watermarks ORDER BY committed_at DESC LIMIT 5'))"
   ```

   Expected: `committed_run_id` = run_id run SUCCESS terakhir; tidak pernah run BLOCKED/FAILED.

4. Streamlit: **F. Monitoring & Observability → System Health & Tools** (bagian "Airflow DAGs") dan **H. Execution History & Evidence → Run ID Traceability**.

### K. Troubleshooting

Lihat [§9 Troubleshooting](#9-troubleshooting).

### L. Next Step

Setelah DAG 4 selesai: (1) bila `SUCCESS`, buka Grafana dashboard **1. Pipeline Overview** (exporter membaca `monitoring.pipeline_runs`/`task_runs`/`metrics` yang baru ditulis — [reliability_and_observability.md](reliability_and_observability.md)); (2) bila `BLOCKED`/`FAILED`, tinjau incident di `monitoring.incidents` dan item `governance.human_review` lewat [runbook_incidents.md](runbook_incidents.md) atau Streamlit **F. Monitoring & Observability → Incident & Human Review**, perbaiki penyebab, lalu trigger ulang DAG 4 (safe rerun: watermark lama belum maju, sehingga data yang sama diekstrak ulang).

---

## 4. Implementasi per DAG

Ringkasan:

| DAG ID | File | Schedule | `max_active_runs` | Tujuan | Modul |
|---|---|---|---|---|---|
| `msig_01_basic_etl` | `dag_01_basic_etl.py` | `None` (manual) | default | FULL load linear tanpa AI | M1/M5 |
| `msig_02_incremental_watermark` | `dag_02_incremental_watermark.py` | `timedelta(hours=1)` | 1 | Incremental + ShortCircuit + watermark | M1 |
| `msig_03_data_quality` | `dag_03_data_quality.py` | `None` (manual) | default | Validasi DQ saja | M3 |
| `msig_04_main_ai_pipeline` | `dag_04_main_ai_pipeline.py` | `timedelta(days=1)` | 1 | Pipeline utama AI + branching + failure path | M5/M7 |
| `msig_05_model_training` | `dag_05_model_training.py` | `"@weekly"` | default | Train/evaluate/activate model | M5 |

Semua DAG: `start_date=datetime(2026, 1, 1)`, `catchup=False` (Airflow tidak membuat run mundur untuk interval yang terlewat), `default_args=DEFAULT_ARGS`.

**Notasi kolom:** "Called Function/Script" untuk `BashOperator` pipeline = `python -m msig_de.pipeline task <task_id>` → function `t_<task_id>()` di [`msig_de/pipeline.py`](../msig_de/pipeline.py). "Retries" mengikuti [§5.4](#54-retry-dua-lapis). `runs/<run_id>` = `13_Infrastructure/runtime/runs/<run_id>/`.

### 4.1 DAG 1 — `msig_01_basic_etl`

FULL load linear tanpa task AI, tanpa `source_availability`, tanpa profiling/GX, tanpa `update_metrics`. Dipakai untuk memperkenalkan dependency, log, dan retry.

| Task ID | Operator | Called Function/Script | Upstream | Downstream | Input | Output |
|---|---|---|---|---|---|---|
| `initialize` | BashOperator | `pipeline task initialize --mode FULL --scenario airflow_basic_etl --orchestrator airflow [--inject …]` → `t_initialize()` | — | `incremental_extract` | `dag_run.conf.inject` | `monitoring.pipeline_runs` (RUNNING, `run_type=FULL`), `runs/<run_id>/context.json`, `failure_injection.json` (bila inject) |
| `incremental_extract` | BashOperator | `t_incremental_extract()` → `etl.extract()` | `initialize` | `schema_validation` | `source.*` (mode FULL: semua baris) | `runs/<run_id>/landing/<table>.parquet`, `monitoring.watermark_pending`, metric `rows_extracted` |
| `schema_validation` | BashOperator (retries 0) | `t_schema_validation()` → `validate_dataframe()` | `incremental_extract` | `raw_staging` | landing Parquet + data contract | `runs/<run_id>/schema_validation.json`; gagal bila tabel tidak `compatible` |
| `raw_staging` | BashOperator | `t_raw_staging()` → `etl.load_raw()` | `schema_validation` | `transform` | landing Parquet | `staging.raw_*` (kolom TEXT) |
| `transform` | BashOperator | `t_transform()` → `etl.transform()` | `raw_staging` | `quality_gate` | `staging.raw_*` | `staging.stg_*` (typed, cleansed, dedup PK) |
| `quality_gate` | BashOperator (retries 0) | `t_quality_gate()` → `quality.evaluate()` | `transform` | `warehouse_publish` | `staging.stg_*`, `quality.RULES` | `monitoring.dq_results` (CUSTOM), `staging.quarantine`, `runs/<run_id>/gate.json`, `pipeline_runs.gate_decision` |
| `warehouse_publish` | BashOperator (retries 0) | `t_warehouse_publish()` → `warehouse.publish()` | `quality_gate` | `refresh_data_marts` | `staging.stg_*`, `gate.json` | `warehouse.dim_*`, `warehouse.fact_*` (satu transaksi); `QualityGateBlocked` bila gate FAIL → task gagal |
| `refresh_data_marts` | BashOperator | `t_refresh_data_marts()` → `warehouse.refresh_marts()` | `warehouse_publish` | `reconciliation` | star schema `warehouse` | `warehouse.mart_claims_monthly`, `mart_premium_collection_monthly`, `mart_policy_performance` |
| `reconciliation` | BashOperator (retries 0) | `t_reconciliation()` → `warehouse.reconcile()` | `refresh_data_marts` | `commit_watermark` | `staging.raw_*`, `staging.stg_*`, `staging.quarantine`, `warehouse.*` | `monitoring.reconciliation`; gagal bila ada FAIL |
| `commit_watermark` | BashOperator (retries 0) | `t_commit_watermark()` → `warehouse.commit_watermark()` | `reconciliation` | `finalize` | `monitoring.task_runs`, `monitoring.watermark_pending` | `monitoring.watermarks` |
| `finalize` | BashOperator | `t_finalize()` → `finish_run(run_id, "SUCCESS")` | `commit_watermark` | — | — | `monitoring.pipeline_runs.status = SUCCESS` |

```mermaid
flowchart LR
  init[initialize] --> ex[incremental_extract] --> sv[schema_validation] --> raw[raw_staging] --> tr[transform]
  tr --> qg[quality_gate] --> pub[warehouse_publish] --> mart[refresh_data_marts] --> rec[reconciliation] --> wm[commit_watermark] --> fin[finalize]
```

Failure path: **tidak ada**. Bila satu task gagal, hilirnya `upstream_failed`, DAG run `failed`, dan baris `monitoring.pipeline_runs` tetap `RUNNING` (tidak ada task yang memanggil `finish_run` untuk kegagalan).

### 4.2 DAG 2 — `msig_02_incremental_watermark`

Mensimulasikan aktivitas source, lalu memproses hanya perubahan sejak watermark **committed**. Bila tidak ada perubahan, `ShortCircuitOperator` men-skip seluruh hilir.

| Task ID | Operator | Called Function/Script | Upstream | Downstream | Input | Output |
|---|---|---|---|---|---|---|
| `simulate_source_activity` | BashOperator | `.venv/bin/python -c "… simulate_batch(inject=…) for _ in range(simulate_days)"` → `msig_de.simulator.simulate_batch()` | — | `initialize` | `dag_run.conf.simulate_days` (default 1), `dag_run.conf.inject_source` | Baris baru/berubah di `source.*` (satu transaksi per hari simulasi) |
| `initialize` | BashOperator | `pipeline task initialize --mode INCREMENTAL --scenario airflow_incremental --orchestrator airflow [--inject …]` | `simulate_source_activity` | `incremental_extract` | `dag_run.conf.inject` | `monitoring.pipeline_runs` RUNNING, `context.json` |
| `incremental_extract` | BashOperator | `t_incremental_extract()` | `initialize` | `has_changes` | `source.*` dengan `(updated_at, pk)` > watermark committed | landing Parquet, `monitoring.watermark_pending`; XCom JSON berisi `rows_out` |
| `has_changes` | ShortCircuitOperator | `_has_changes(ti)` (di file DAG) | `incremental_extract` | `schema_validation` | XCom `incremental_extract` | `True` bila `rows_out > 0`; `False` → semua hilir `skipped`, run tetap `success` |
| `schema_validation` | BashOperator (retries 0) | `t_schema_validation()` | `has_changes` | `raw_staging` | landing Parquet | `schema_validation.json` |
| `raw_staging` | BashOperator | `t_raw_staging()` | `schema_validation` | `transform` | landing Parquet | `staging.raw_*` |
| `transform` | BashOperator | `t_transform()` | `raw_staging` | `quality_gate` | `staging.raw_*` | `staging.stg_*` |
| `quality_gate` | BashOperator (retries 0) | `t_quality_gate()` | `transform` | `warehouse_publish` | `staging.stg_*` | `dq_results`, `quarantine`, `gate.json`, `gate_decision` |
| `warehouse_publish` | BashOperator (retries 0) | `t_warehouse_publish()` | `quality_gate` | `refresh_data_marts` | `staging.stg_*`, `gate.json` | `warehouse.dim_*`, `fact_*` |
| `refresh_data_marts` | BashOperator | `t_refresh_data_marts()` | `warehouse_publish` | `reconciliation` | `warehouse.*` | `warehouse.mart_*` |
| `reconciliation` | BashOperator (retries 0) | `t_reconciliation()` | `refresh_data_marts` | `commit_watermark` | staging + warehouse | `monitoring.reconciliation` |
| `commit_watermark` | BashOperator (retries 0) | `t_commit_watermark()` | `reconciliation` | `update_metrics` | `task_runs`, `watermark_pending` | `monitoring.watermarks` |
| `update_metrics` | BashOperator | `t_update_metrics()` | `commit_watermark` | `finalize` | `watermark_pending`, `quarantine`, `dq_results`, `watermarks`, `reconciliation`, `enriched_claims`, `source.*` | `monitoring.metrics` (`rows_*_total`, `quality_score`, `watermark_lag_hours`, `watermark_source_lag_seconds`, `risk_category_count`) |
| `finalize` | BashOperator | `t_finalize()` | `update_metrics` | — | — | `pipeline_runs.status = SUCCESS` |

```python
def _has_changes(ti=None):
    import json
    out = ti.xcom_pull(task_ids="incremental_extract") or "{}"
    return json.loads(out).get("rows_out", 0) > 0
```

Penjelasan: Airflow menyuntikkan `ti` (TaskInstance). `xcom_pull` mengambil baris stdout terakhir `incremental_extract` (JSON ringkas yang dicetak `pipeline.main()`), lalu mengembalikan `True` hanya bila `rows_out > 0`. Return `False` membuat `ShortCircuitOperator` men-skip semua task hilir. Tidak ada side effect ke database.

```mermaid
flowchart LR
  sim[simulate_source_activity] --> init[initialize] --> ex[incremental_extract] --> hc{has_changes}
  hc -->|rows_out lebih dari 0| sv[schema_validation] --> raw[raw_staging] --> tr[transform] --> qg[quality_gate] --> pub[warehouse_publish] --> mart[refresh_data_marts] --> rec[reconciliation] --> wm[commit_watermark] --> um[update_metrics] --> fin[finalize]
  hc -.->|rows_out = 0| skip[semua hilir skipped]
```

Failure path: tidak ada. Pada short-circuit, `finalize` ikut di-skip sehingga baris `monitoring.pipeline_runs` tetap `RUNNING` — terverifikasi read-only 2026-12-13: run `dag2_incremental_no_changes__143516` masih `RUNNING` (lihat [§10](#10-keterbatasan-yang-diketahui)).

### 4.3 DAG 3 — `msig_03_data_quality`

Validasi saja: profiling, Great Expectations, dan batch metrics paralel, lalu gate dan checklist. **Tidak** publish, **tidak** commit watermark (watermark usulan di `watermark_pending` dibiarkan).

| Task ID | Operator | Called Function/Script | Upstream | Downstream | Input | Output |
|---|---|---|---|---|---|---|
| `initialize` | BashOperator | `pipeline task initialize --mode INCREMENTAL --scenario airflow_dq_only --orchestrator airflow [--inject …]` | — | `incremental_extract` | `dag_run.conf.inject` | `pipeline_runs` RUNNING, `context.json` |
| `incremental_extract` | BashOperator | `t_incremental_extract()` | `initialize` | `raw_staging` | `source.*` sejak watermark | landing Parquet, `watermark_pending` |
| `raw_staging` | BashOperator | `t_raw_staging()` | `incremental_extract` | `transform` | landing Parquet | `staging.raw_*` |
| `transform` | BashOperator | `t_transform()` | `raw_staging` | `profile`, `great_expectations`, `batch_metrics` | `staging.raw_*` | `staging.stg_*` |
| `profile` | BashOperator | `t_profile()` | `transform` | `quality_gate` | `staging.stg_claims/policies/customers/premium_payments` | `runs/<run_id>/profile.json`, metric `completeness_ratio` per tabel |
| `great_expectations` | BashOperator | `t_great_expectations()` → `gx_suite.run_gx()` | `transform` | `quality_gate` | `staging.stg_*` | `runs/<run_id>/gx_results.json`, `monitoring.dq_results` (GX) |
| `batch_metrics` | BashOperator | `t_batch_metrics()` → `anomaly.compute_batch_metrics()` | `transform` | `quality_gate` | `staging.stg_claims` | `monitoring.batch_metrics` |
| `quality_gate` | BashOperator (retries 0) | `t_quality_gate()` | `profile`, `great_expectations`, `batch_metrics` | `dq_checklist_report` | `staging.stg_*` | `dq_results`, `quarantine`, `gate.json`, `gate_decision` |
| `dq_checklist_report` | BashOperator | `.venv/bin/python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py --run-id "<run_id>" \| tail -c 2000` | `quality_gate` | `finalize` | run_id Airflow mentah | `06_Data_Quality_Anomaly_Detection/outputs/dq/dq_report_<run_id>.json`, `outputs/dq/data_quality_checklist.md` (script ini menjalankan ulang `great_expectations` dan `quality_gate`) |
| `finalize` | BashOperator | `t_finalize()` | `dq_checklist_report` | — | — | `pipeline_runs.status = SUCCESS` |

```mermaid
flowchart LR
  init[initialize] --> ex[incremental_extract] --> raw[raw_staging] --> tr[transform]
  tr --> pr[profile] & gx[great_expectations] & bm[batch_metrics]
  pr & gx & bm --> qg[quality_gate] --> ck[dq_checklist_report] --> fin[finalize]
```

> **Perhatian (STATIC VERIFIED):** `dq_checklist_report` meneruskan `{{ run_id }}` **tanpa** normalisasi `safe_run_id()`. Run ID dari UI/scheduler (`manual__2026-…T…+00:00`) mengandung `:` dan `+`, sehingga step10 akan memvalidasi run_id yang berbeda dari run_id yang dipakai task lain. Validation matrix memakai run_id custom tanpa karakter tersebut (`dag3_data_quality__143521`), jadi lolos. Gunakan `af_api.py trigger` (run_id default `manual__YYYYmmddTHHMMSS`, aman) untuk DAG 3.

### 4.4 DAG 4 — `msig_04_main_ai_pipeline`

Pipeline utama AI-enabled. Tiga jalur: **utama** (gate PASS), **blocked** (gate FAIL), dan **technical failure** (task gagal).

`initialize` dibuat dengan `pipeline_task("initialize", "--mode {{ dag_run.conf.get('mode', 'INCREMENTAL') }} --scenario airflow_main --orchestrator airflow [--inject …]")`; 18 task lain di list `MAIN` dibuat dengan `pipeline_task(name)`.

**Jalur utama**

| Task ID | Operator | Called Function/Script | Upstream | Downstream | Input | Output |
|---|---|---|---|---|---|---|
| `initialize` | BashOperator | `t_initialize()` | — | `source_availability`, `incident_on_failure` | `dag_run.conf.mode`, `.inject` | `pipeline_runs` RUNNING (`scenario=airflow_main`), `context.json`, `failure_injection.json` |
| `source_availability` | BashOperator | `t_source_availability()` → `etl.source_availability()` | `initialize` | `incremental_extract`, `incident_on_failure` | schema `source` (role `msig_source_reader`) | XCom: `tables_present`, `source_freshness_hours`, `freshness_sla_breached` (hanya dilaporkan, tidak menggagalkan task) |
| `incremental_extract` | BashOperator | `t_incremental_extract()` | `source_availability` | `schema_validation`, `incident_on_failure` | `source.*` sejak watermark | landing Parquet, `watermark_pending`, metric `rows_extracted` |
| `schema_validation` | BashOperator (retries 0) | `t_schema_validation()` | `incremental_extract` | `raw_staging`, `incident_on_failure` | landing Parquet | `schema_validation.json` |
| `raw_staging` | BashOperator | `t_raw_staging()` | `schema_validation` | `transform`, `incident_on_failure` | landing Parquet | `staging.raw_*` |
| `transform` | BashOperator | `t_transform()` | `raw_staging` | `profile`, `great_expectations`, `batch_metrics`, `incident_on_failure` | `staging.raw_*` | `staging.stg_*` |
| `profile` | BashOperator | `t_profile()` | `transform` | `quality_gate`, `incident_on_failure` | `staging.stg_*` (4 tabel) | `profile.json`, metric `completeness_ratio` |
| `great_expectations` | BashOperator | `t_great_expectations()` | `transform` | `quality_gate`, `incident_on_failure` | `staging.stg_*` | `gx_results.json`, `dq_results` (GX) |
| `batch_metrics` | BashOperator | `t_batch_metrics()` | `transform` | `anomaly_inference`, `incident_on_failure` | `staging.stg_claims`, `monitoring.batch_metrics` (tanggal terakhir) | `monitoring.batch_metrics` |
| `anomaly_inference` | BashOperator | `t_anomaly_inference()` → `anomaly_model.infer()` | `batch_metrics` | `quality_gate`, `incident_on_failure` | `monitoring.batch_metrics`, model aktif `batch_anomaly_iforest` | `monitoring.anomaly_results`, `monitoring.alerts` (`abnormal_batch_detected`, WARNING, maks. 20). Tidak memengaruhi gate |
| `quality_gate` | BashOperator (retries 0) | `t_quality_gate()` | `profile`, `great_expectations`, `anomaly_inference` | `gate_branch`, `incident_on_failure` | `staging.stg_*` | `dq_results`, `quarantine`, `gate.json`, `gate_decision`, alert `quality_gate_failed` (CRITICAL) bila FAIL |
| `gate_branch` | BranchPythonOperator | `_branch(run_id)` → `msig_common.gate_decision()` | `quality_gate` | `claim_risk_classification` **atau** `quarantine_batch` | `monitoring.pipeline_runs.gate_decision` via Connection `msig_monitoring_db` | task_id cabang terpilih; cabang lain `skipped` |
| `claim_risk_classification` | BashOperator | `t_claim_risk_classification()` → `risk.score_run()` | `gate_branch` | `enrich`, `incident_on_failure` | `staging.stg_claims`, model aktif `claim_risk_classifier` | `runs/<run_id>/risk_scores.parquet` (atau status `NO_ACTIVE_MODEL`) |
| `enrich` | BashOperator | `t_enrich()` → `risk.write_enrichment()` | `claim_risk_classification` | `warehouse_publish`, `incident_on_failure` | `risk_scores.parquet` | `staging.enriched_claims` |
| `warehouse_publish` | BashOperator (retries 0) | `t_warehouse_publish()` | `enrich` | `refresh_data_marts`, `incident_on_failure` | `staging.stg_*`, `staging.enriched_claims`, `gate.json` | `warehouse.dim_*`, `warehouse.fact_*` (role `msig_publisher`, satu transaksi) |
| `refresh_data_marts` | BashOperator | `t_refresh_data_marts()` | `warehouse_publish` | `reconciliation`, `incident_on_failure` | `warehouse.*` | `warehouse.mart_*` |
| `reconciliation` | BashOperator (retries 0) | `t_reconciliation()` | `refresh_data_marts` | `commit_watermark`, `incident_on_failure` | staging + warehouse | `monitoring.reconciliation` |
| `commit_watermark` | BashOperator (retries 0) | `t_commit_watermark()` | `reconciliation` | `update_metrics`, `incident_on_failure` | `task_runs`, `watermark_pending` | `monitoring.watermarks` |
| `update_metrics` | BashOperator | `t_update_metrics()` | `commit_watermark` | `finalize`, `incident_on_failure` | lihat DAG 2 | `monitoring.metrics` |
| `finalize` | BashOperator | `t_finalize()` | `update_metrics` | `incident_on_failure` | — | `pipeline_runs.status = SUCCESS` |

**Jalur blocked (gate FAIL)** — semua `pipeline_task` dengan trigger rule default `all_success`:

| Task ID | Operator | Called Function/Script | Upstream | Downstream | Input | Output |
|---|---|---|---|---|---|---|
| `quarantine_batch` | BashOperator | `t_quarantine_batch()` | `gate_branch` | `create_incident` | `gate.json` | 1 baris penanda di `staging.quarantine` (`table_name='*batch*'`, `rule_id='QUALITY_GATE_FAIL'`, CRITICAL; guard `NOT EXISTS`) |
| `create_incident` | BashOperator | `t_create_incident()` → `incidents.create_incident()` | `quarantine_batch` | `llm_diagnosis` | `task_runs`, `dq_results`, `anomaly_results`, `gate.json`, data contract, log tersanitasi | `monitoring.incidents` |
| `llm_diagnosis` | BashOperator | `t_llm_diagnosis()` → `incidents.diagnose_latest_incident()` | `create_incident` | `human_review` | incident terakhir run ini | `governance.llm_interactions`; incident → `IN_REVIEW` |
| `human_review` | BashOperator | `t_human_review()` → `incidents.request_human_review()` | `llm_diagnosis` | `notify` | incident + diagnosis | `governance.human_review` |
| `notify` | BashOperator | `t_notify()` → `incidents.notify()` | `human_review` | `mark_run_blocked` | incident + review | `13_Infrastructure/runtime/notifications/<run_id>.json`, `monitoring.alerts` (`incident_notification`) |
| `mark_run_blocked` | BashOperator (retries 0, `all_success`) | `_finish("BLOCKED")`: `finish_run(safe_run_id(run_id), 'BLOCKED', 'Handled by failure branch')` lalu `exit 1` | `notify` | — | — | `pipeline_runs.status = BLOCKED`; task sengaja `failed` → DAG run `failed` |

**Jalur technical failure** — `[initialize, *18 task MAIN] >> incident_on_failure`:

| Task ID | Operator | Called Function/Script | Upstream | Downstream | Input | Output |
|---|---|---|---|---|---|---|
| `incident_on_failure` | BashOperator (retries 0, **`one_failed`**) | `pipeline task create_incident --run-id … --error "Airflow task failure (see task logs)"` | `initialize` + 18 task `MAIN` | `llm_diagnosis_on_failure` | evidence run (task_runs dsb.) | `monitoring.incidents` |
| `llm_diagnosis_on_failure` | BashOperator (retries 0) | `pipeline task llm_diagnosis` | `incident_on_failure` | `human_review_on_failure` | incident | `governance.llm_interactions` |
| `human_review_on_failure` | BashOperator (retries 0) | `pipeline task human_review` | `llm_diagnosis_on_failure` | `notify_on_failure` | incident + diagnosis | `governance.human_review` |
| `notify_on_failure` | BashOperator (retries 0) | `pipeline task notify` | `human_review_on_failure` | `mark_run_failed` | incident | file notifikasi + `monitoring.alerts` |
| `mark_run_failed` | BashOperator (retries 0, `all_success`) | `_finish("FAILED")` → `finish_run(..., 'FAILED', ...)` lalu `exit 1` | `notify_on_failure` | — | — | `pipeline_runs.status = FAILED`; DAG run `failed` |

Catatan: `quarantine_batch`, `create_incident`, `llm_diagnosis`, `human_review`, `notify` (jalur blocked) **tidak** termasuk upstream `incident_on_failure`; begitu pula `gate_branch`. Bila salah satunya gagal, rantai `one_failed` tidak terpicu.

```mermaid
flowchart LR
  init[initialize] --> sa[source_availability] --> ex[incremental_extract] --> sv[schema_validation] --> raw[raw_staging] --> tr[transform]
  tr --> pr[profile] & gx[great_expectations] & bm[batch_metrics]
  bm --> an[anomaly_inference]
  pr & gx & an --> qg[quality_gate] --> br{gate_branch}
  br -->|PASS atau PASS_WITH_WARNINGS| rc[claim_risk_classification] --> en[enrich] --> pub[warehouse_publish] --> mart[refresh_data_marts] --> rec[reconciliation] --> wm[commit_watermark] --> um[update_metrics] --> fin[finalize]
  br -->|FAIL atau NULL| qb[quarantine_batch] --> ci[create_incident] --> ld[llm_diagnosis] --> hr[human_review] --> nt[notify] --> mb[mark_run_blocked exit 1]
  ALL[initialize dan 18 task MAIN] -.->|one_failed| iof[incident_on_failure] --> ldf[llm_diagnosis_on_failure] --> hrf[human_review_on_failure] --> ntf[notify_on_failure] --> mf[mark_run_failed exit 1]
```

**Kode branching dan status akhir:**

```python
def _branch(run_id=None, **_):
    d = gate_decision(run_id)
    return "claim_risk_classification" if d in ("PASS", "PASS_WITH_WARNINGS") else "quarantine_batch"

def gate_decision(run_id: str) -> str | None:   # msig_common.py
    rid = re.sub(r"[^A-Za-z0-9_\\-]", "_", run_id)[:80]
    row = PostgresHook(postgres_conn_id="msig_monitoring_db").get_first(
        "SELECT gate_decision FROM monitoring.pipeline_runs WHERE run_id = %s", parameters=(rid,))
    return row[0] if row else None
```

Penjelasan:

- `_branch` dipanggil `BranchPythonOperator` dengan `op_kwargs={"run_id": "{{ run_id }}"}`. Ia mengembalikan **task_id** cabang yang dijalankan; cabang lain otomatis `skipped`.
- `gate_decision` berjalan **di dalam proses Airflow** (`.venv-airflow`, tanpa `msig_de`), sehingga run_id dinormalisasi ulang dengan regex yang setara `safe_run_id()`. Ia membaca `monitoring.pipeline_runs.gate_decision` lewat `PostgresHook` dengan Connection `msig_monitoring_db` (login read-only; kredensial dari env `AIRFLOW_CONN_MSIG_MONITORING_DB`, tidak di kode).
- Bila gate belum tercatat (`None`), hasilnya `quarantine_batch` (fail-safe: tidak publish). Runner Python memakai `pipeline.gate_branch()` yang membaca `gate.json`; keduanya ditulis oleh `t_quality_gate()`.
- `_finish(status)` membuat `mark_run_blocked`/`mark_run_failed`: menutup run di DB lalu `exit 1` dengan sengaja. Tujuannya agar DAG run yang kegagalannya sudah "ditangani" tetap berstatus `failed` di Airflow — tidak ada leaf `all_done` yang menyamarkan kegagalan menjadi success (diuji `test_main_dag_structure`).

### 4.5 DAG 5 — `msig_05_model_training`

Training terpisah dari inference harian. Task memanggil `python -m msig_de.training_tasks <cli_task> --run-id "<run_id>"` (helper `training_task()`); state antar task di `13_Infrastructure/runtime/training/<run_id>.json`.

| Task ID | Operator | Called Function/Script | Upstream | Downstream | Input | Output |
|---|---|---|---|---|---|---|
| `prepare_history` | BashOperator | `training_tasks prepare_history` → `prepare_history()` | — | `train_anomaly_candidate`, `train_risk_candidate` | `staging.stg_claims`, `staging.stg_claim_investigation_outcomes` | `monitoring.batch_metrics` (`compute_batch_metrics`), state `prepare_history` |
| `train_anomaly_candidate` | BashOperator | `training_tasks train_anomaly` → `anomaly_model.train(activate_model=False)` | `prepare_history` | `evaluate_candidates` | `monitoring.batch_metrics` | `governance.model_registry` versi CANDIDATE, state `anomaly` |
| `train_risk_candidate` | BashOperator | `training_tasks train_risk` → `risk.train(activate_model=False)` | `prepare_history` | `evaluate_candidates` | data klaim + label | `governance.model_registry` versi CANDIDATE, state `risk` |
| `evaluate_candidates` | BashOperator (retries 0) | `training_tasks evaluate` → `evaluate()` | `train_anomaly_candidate`, `train_risk_candidate` | `activate_models` | state run | state `evaluation`; gagal bila `ACCEPTANCE` tidak terpenuhi (risk ROC AUC test ≥ 0.60, Brier ≤ 0.15; recall anomali terbaik ≥ 0.40) |
| `activate_models` | BashOperator (retries 0) | `training_tasks activate --activate {{ dag_run.conf.get('activate', 'false') }}` → `activate()` | `evaluate_candidates` | — | state run, `dag_run.conf.activate` | `activate=true`: `model_registry.activate()` untuk kedua model (actor `airflow:<run_id>`); selain itu `{"activated": false}`, kandidat tetap CANDIDATE |

```mermaid
flowchart LR
  prep[prepare_history] --> an[train_anomaly_candidate] & rk[train_risk_candidate]
  an & rk --> ev[evaluate_candidates] --> act[activate_models]
```

> **Penting:** jangan trigger DAG 5 dengan `{"activate": true}` tanpa persetujuan trainer: model ACTIVE langsung dipakai DAG 4 berikutnya. Detail lifecycle model: [ai_runtime_use_cases.md](ai_runtime_use_cases.md).

---

## 5. Perilaku penting: sequential, parallel, branching, retry, failure, watermark

### 5.1 Sequential execution

Panah `a >> b` berarti `b` menunggu `a` sukses (trigger rule default `all_success`). DAG 1 seluruhnya sequential (loop `prev >> s`). DAG 2 memakai `zip(chain, chain[1:])` untuk merangkai task berurutan.

### 5.2 Parallel execution

`transform >> [profile, great_expectations, batch_metrics]` (DAG 3 dan 4): ketiganya bisa berjalan bersamaan karena tidak saling bergantung. Di DAG 4, `anomaly_inference` menunggu `batch_metrics`, lalu `quality_gate` menunggu `profile`, `great_expectations`, dan `anomaly_inference` (fan-in). DAG 5: `train_anomaly_candidate` dan `train_risk_candidate` paralel. Paralelisme nyata dibatasi `AIRFLOW__CORE__PARALLELISM=8` dan `LocalExecutor`.

### 5.3 Quality Gate branching

1. `quality_gate` menulis keputusan `PASS` / `PASS_WITH_WARNINGS` / `FAIL` (kebijakan `data_quality.block_on: [CRITICAL]`, `allow_warnings: true` — lihat [data_quality_and_anomaly.md](data_quality_and_anomaly.md)).
2. `gate_branch` membaca keputusan dari DB dan memilih cabang.
3. FAIL → jalur blocked: batch ditahan, incident dibuat, LLM mendiagnosis, item human review dibuat, notifikasi lokal ditulis, run ditandai `BLOCKED`, DAG run `failed`.
4. `warehouse_publish` juga punya guard sendiri: `warehouse.publish()` melempar `QualityGateBlocked` bila gate bukan PASS. Di DAG 1 dan 2 (tanpa `gate_branch`) guard inilah yang mencegah publish batch FAIL; task `warehouse_publish` gagal dan hilirnya `upstream_failed`.
5. Hasil anomaly detection **tidak** memengaruhi gate.

### 5.4 Retry dua lapis

| Lapis | Konfigurasi | Apa yang di-retry | Dicatat di |
|---|---|---|---|
| Runtime `msig_de` | `pipeline.retry.max_attempts: 3`, `base_delay_seconds: 1.0`, `max_delay_seconds: 8.0`, `task_timeout_seconds: 600` ([`config.yaml`](../00_Project_Configuration/config.yaml)); `runtime.run_task()` | Hanya error transient (`TransientError`, `TaskTimeout`, `OperationalError`, `DBAPIError` dengan koneksi invalid), di dalam satu proses | `monitoring.task_runs` (status `RETRY`), metric `task_retries_total` |
| Airflow | `DEFAULT_ARGS`: `retries=1`, `retry_delay=5s`, exponential, `max_retry_delay=30s`, `execution_timeout=10 min` | Proses task apa pun yang exit ≠ 0 | `airflow_meta` (try_number), log `attempt=<n>.log` |

Task tanpa retry di **kedua** lapis: `quality_gate`, `warehouse_publish`, `reconciliation`, `commit_watermark`, `schema_validation` (runtime: `run_single_task` memberi `retries=1` = 1 attempt; Airflow: `pipeline_task` memberi `retries=0`). Juga `retries=0` eksplisit: semua task `*_on_failure`, `mark_run_blocked`, `mark_run_failed`, `evaluate_candidates`, `activate_models`.

> **Perubahan setelah evidence:** `NO_RETRY_TASKS` di `msig_common.py` adalah perubahan yang belum ada saat validation matrix 2026-12-02 dibuat. Karena itu matrix mencatat `dag4_technical_failure` → `"tries": {"reconciliation": 2}` (file `reconciliation__try2.log`): saat itu Airflow masih me-retry `reconciliation`. Dengan kode saat ini, `reconciliation` hanya dieksekusi sekali. Bab [10.8 MASTER walkthrough](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#108-retry-dan-timeout-level-airflow-vs-level-runtime) masih menggambarkan perilaku lama. Status: STATIC VERIFIED (pytest), belum EXECUTION VERIFIED ulang di Airflow.

Interaksi timeout: `execution_timeout` Airflow (600 s per proses) sama dengan `task_timeout_seconds` runtime (600 s per attempt). Bila satu attempt runtime mencapai timeout, Airflow sudah membunuh proses sebelum retry runtime berikutnya sempat berjalan; retry runtime di Airflow efektif hanya untuk error transient cepat.

Demo retry level Airflow: `{"inject": "airflow_retry:transform"}` → `maybe_inject()` melempar `RuntimeError` (bukan transient) hanya pada percobaan pertama; runtime tidak me-retry, proses exit 1, Airflow me-retry, percobaan kedua sukses (matrix: `"tries": {"transform": 2}`). Jangan memakai `airflow_retry` pada task NO_RETRY: dengan `retries=0` task akan langsung gagal.

### 5.5 Failure handling

| Kondisi | DAG 1 / 2 / 3 | DAG 4 |
|---|---|---|
| Gate FAIL | DAG 1/2: `warehouse_publish` gagal (`QualityGateBlocked`), hilir `upstream_failed`, run DB tetap `RUNNING`. DAG 3: gate FAIL tidak menggagalkan task; `finalize` menandai `SUCCESS` (DAG validasi saja). | Jalur blocked → `BLOCKED`, DAG run `failed` |
| Task teknis gagal | Hilir `upstream_failed`, DAG run `failed`, run DB tetap `RUNNING`, tanpa incident | `incident_on_failure` (`one_failed`) → LLM → review → notify → `mark_run_failed` → `FAILED`, DAG run `failed` |

### 5.6 Incident creation

Di DAG 4 incident dibuat oleh dua task berbeda: `create_incident` (jalur blocked, tanpa argumen `--error`) dan `incident_on_failure` (jalur teknis, `--error "Airflow task failure (see task logs)"`, tanpa `--failed-task`). Keduanya memanggil `incidents.create_incident()` yang mengumpulkan evidence tersanitasi (task_runs, dq_results ≤ 25, anomaly_results ≤ 10, gate.json, kontrak kolom, potongan log) lalu menulis `monitoring.incidents`. Detail rantai LLM dan human review: [ai_runtime_use_cases.md](ai_runtime_use_cases.md) dan [runbook_incidents.md](runbook_incidents.md). Contoh lengkap satu incident: [WORKED_EXAMPLES.md → Example E](WORKED_EXAMPLES.md#example-e--llm-incident-diagnosis).

### 5.7 Watermark commit

1. `incremental_extract` hanya **mengusulkan** watermark baru ke `monitoring.watermark_pending` (composite `(updated_at, pk)`, `safety_lag_seconds: 5`).
2. `commit_watermark` hanya ada di hilir `reconciliation` (diuji: `down["reconciliation"] == ["commit_watermark", "incident_on_failure"]`).
3. Di dalam task, `warehouse.commit_watermark()` memeriksa ulang `monitoring.task_runs`: harus ada `SUCCESS` untuk `warehouse_publish` **dan** `reconciliation` pada run yang sama; bila tidak → `RuntimeError("Refusing to commit watermark: …")`.
4. Upsert ke `monitoring.watermarks` hanya bila `(last_updated_at, last_pk)` tidak mundur.
5. Akibatnya run BLOCKED/FAILED tidak memajukan watermark, sehingga rerun mengekstrak ulang data yang sama (safe rerun, matrix `dag4_safe_rerun`).

> **Jangan** menjalankan DAG 2 dan DAG 4 berturut-turut untuk batch yang sama: keduanya mengomit watermark, sehingga DAG kedua tidak menemukan perubahan. Jangan juga menjalankan DAG dan runner Python (`make incremental`) bersamaan pada database yang sama.

---

## 6. Deployment dan eksekusi step-by-step

Environment yang didukung dan dieksekusi: **native** (macOS, Linux; Windows via WSL2) dengan `airflow.sh`. Mode Docker di `13_Infrastructure/docker` tidak dieksekusi di mesin build (Docker daemon tidak berjalan) — status BLOCKED.

### Langkah 1 — Persiapan

Terminal baru, working directory repo root:

```bash
cd /path/ke/MSIG_AI_DATA_ENGINEERING_END_TO_END_V2
ls .venv/bin/python 00_Project_Configuration/config.yaml
```

Pastikan prerequisite di [§3.E](#e-prerequisites) terpenuhi.

### Langkah 2 — Install Airflow (sekali)

```bash
bash 09_Airflow_Orchestration/airflow.sh install
```

Membuat `.venv-airflow` dengan `python3.11` (override: env `PYTHON`), lalu `pip install "apache-airflow[postgres]==2.10.5"` dengan constraints resmi `constraints-2.10.5/constraints-3.11.txt`. Butuh koneksi internet. Expected: `installed .venv-airflow`.

`.venv-airflow` terpisah dari `.venv` karena Airflow mem-pin ratusan dependency sendiri; DAG tidak meng-import `msig_de` (kecuali lewat `.venv/bin/python` di shell).

### Langkah 3 — Inisialisasi (sekali, atau setelah reinstall)

```bash
bash 09_Airflow_Orchestration/airflow.sh init    # = make airflow-init
```

Yang dilakukan: (macOS) memasang `macos_workaround/setproctitle_shim.py` dan `msig_macos_fork.py` ke `.venv-airflow`; membuat database `airflow_meta` bila belum ada; `airflow db migrate`; membuat user `admin` (password dari `AIRFLOW_ADMIN_PASSWORD` di `.env`) bila belum ada.

### Langkah 4 — Start layanan

```bash
bash 09_Airflow_Orchestration/airflow.sh start   # = make airflow-start
bash 09_Airflow_Orchestration/airflow.sh status
```

`start` menjalankan `airflow scheduler` dan `airflow webserver` di background (`nohup`), PID di `09_Airflow_Orchestration/airflow_home/pids/`, output di `airflow_home/logs/scheduler.out` dan `webserver.out`. Env penting yang di-set `airflow.sh`: `AIRFLOW_HOME=09_Airflow_Orchestration/airflow_home`, `AIRFLOW__CORE__DAGS_FOLDER=09_Airflow_Orchestration/dags`, `AIRFLOW__CORE__EXECUTOR=LocalExecutor`, `AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=…/airflow_meta`, `AIRFLOW__WEBSERVER__WEB_SERVER_HOST=127.0.0.1`, port 8080, `AIRFLOW__SCHEDULER__DAG_DIR_LIST_INTERVAL=30`, `AIRFLOW__API__AUTH_BACKENDS=basic_auth,session`, `AIRFLOW_CONN_MSIG_MONITORING_DB`.

Expected `status` (contoh nyata 2026-12-13):

```json
{"metadatabase": {"status": "healthy"}, "scheduler": {"latest_scheduler_heartbeat": "2026-12-13T09:01:55.670802+00:00", "status": "healthy"}, "...": "..."}
```

### Langkah 5 — Discovery DAG

```bash
.venv/bin/python 09_Airflow_Orchestration/af_api.py dags
bash 09_Airflow_Orchestration/airflow.sh cli dags list-import-errors
```

Expected: 5 DAG `msig_01_basic_etl` … `msig_05_model_training`, 0 import error. DAG baru muncul paling lambat ±30 detik setelah file disimpan.

### Langkah 6 — Siapkan data baru (untuk DAG 4)

DAG 4 tidak mensimulasikan source sendiri. Buat satu hari bisnis:

```bash
.venv/bin/python -c "from msig_de.simulator import simulate_batch; print(simulate_batch())"
```

atau Streamlit **D. End-to-End Pipeline Execution → Operasi Asuransi (simulasi)**.

### Langkah 7 — Manual trigger

Pilihan A (disarankan, auto-unpause + tunggu):

```bash
.venv/bin/python 09_Airflow_Orchestration/af_api.py trigger msig_04_main_ai_pipeline --conf '{"mode":"INCREMENTAL"}' --wait
```

Pilihan B (CLI Airflow; DAG harus di-unpause dulu):

```bash
bash 09_Airflow_Orchestration/airflow.sh cli dags unpause msig_04_main_ai_pipeline
bash 09_Airflow_Orchestration/airflow.sh cli dags trigger msig_04_main_ai_pipeline --conf '{"mode":"INCREMENTAL"}'
```

Pilihan C: Airflow UI → DAG → tombol **Trigger DAG** (run_id `manual__<ISO timestamp>`; jangan untuk DAG 3, lihat [§4.3](#43-dag-3--msig_03_data_quality)).

Contoh `conf` latihan: `{"inject": "fatal:reconciliation"}` (jalur `one_failed`), `{"inject": "airflow_retry:transform"}` (retry Airflow), DAG 2: `{"simulate_days": 0}` (skenario tanpa perubahan), DAG 5: `{"activate": false}`.

### Langkah 8 — Scheduled execution

DAG terjadwal (`msig_02` tiap jam, `msig_04` harian, `msig_05` mingguan) hanya berjalan bila **unpaused** dan scheduler hidup. Dengan `catchup=False`, scheduler hanya membuat run untuk interval terakhir, bukan seluruh interval sejak `start_date`. `max_active_runs=1` (DAG 2 dan 4) mencegah dua run tumpang tindih. Untuk menghentikan jadwal:

```bash
bash 09_Airflow_Orchestration/airflow.sh cli dags pause msig_04_main_ai_pipeline
```

> **Catatan:** `af_api.py trigger` meng-unpause DAG secara otomatis. Evidence discovery 2026-12-02 mencatat kelima DAG `is_paused: false`. Setelah latihan, pause DAG terjadwal bila tidak ingin run otomatis menulis data.

### Langkah 9 — Periksa output dan validasi

Gunakan query di [§3.J](#j-validation) dan log di [§7](#7-airflow-ui-dan-inspeksi-log). Ambil log tersanitasi satu run:

```bash
.venv/bin/python 09_Airflow_Orchestration/af_api.py evidence msig_04_main_ai_pipeline <run_id_dari_UI>
```

Output: `15_Execution_Evidence/09_airflow/msig_04_main_ai_pipeline/<run_id>/<task>__try<n>.log` + `run_summary.json`.

### Langkah 10 — Stop layanan

```bash
bash 09_Airflow_Orchestration/airflow.sh stop    # = make airflow-stop
```

Membunuh scheduler/webserver dari PID file, proses yang mendengarkan port 8080 dan 8793, dan proses `.venv-airflow/bin/airflow` lain.

### Ringkasan subcommand `airflow.sh`

| Subcommand | Fungsi | Make target |
|---|---|---|
| `install` | Buat `.venv-airflow` + Airflow 2.10.5 | — |
| `init` | Workaround macOS, DB `airflow_meta`, migrate, user admin | `make airflow-init` |
| `start` | Scheduler + webserver background | `make airflow-start` |
| `stop` | Hentikan semua proses Airflow | `make airflow-stop` |
| `status` (default) | `curl http://127.0.0.1:8080/health` | — |
| `cli <args>` | Jalankan `airflow <args>` dengan env yang benar | — |

---

## 7. Airflow UI dan inspeksi log

**Airflow UI:** buka http://127.0.0.1:8080, login `admin` / nilai `AIRFLOW_ADMIN_PASSWORD`.

| View | Kegunaan |
|---|---|
| DAGs (beranda) | Daftar DAG, status paused, jadwal, run terakhir |
| Grid | Matriks run × task; warna status (success, failed, skipped, upstream_failed, up_for_retry) |
| Graph | Dependency aktual (cocokkan dengan diagram Mermaid di [§4](#4-implementasi-per-dag)) |
| Task instance → Log | Log per attempt (`attempt=1`, `attempt=2`) |
| Task instance → XCom | Nilai `return_value` (JSON ringkas stdout terakhir) |
| Trigger DAG (w/ config) | Manual trigger dengan `dag_run.conf` |

**Tiga jenis log:**

| Log | Lokasi | Isi |
|---|---|---|
| Log task Airflow | `09_Airflow_Orchestration/airflow_home/logs/dag_id=<dag>/run_id=<run>/task_id=<task>/attempt=<n>.log` | Header Airflow, perintah bash, seluruh stdout/stderr subprocess (termasuk JSON log aplikasi), exit code, `UP_FOR_RETRY`/`FAILED` |
| Log aplikasi | `13_Infrastructure/runtime/logs/pipeline.jsonl` | JSON per baris: `timestamp`, `severity`, `logger`, `run_id`, `task_id`, `stage`, `status`, `message` (tersanitasi) |
| Log proses Airflow | `09_Airflow_Orchestration/airflow_home/logs/scheduler.out`, `webserver.out`, folder `scheduler/`, `dag_processor_manager/` | Error parsing DAG, crash scheduler/webserver |

Contoh perintah (repo root):

```bash
ls 09_Airflow_Orchestration/airflow_home/logs/dag_id=msig_04_main_ai_pipeline/
tail -n 50 "09_Airflow_Orchestration/airflow_home/logs/dag_id=msig_04_main_ai_pipeline/run_id=dag4_technical_failure__144104/task_id=reconciliation/attempt=1.log"
grep '"run_id": "dag4_technical_failure__144104"' 13_Infrastructure/runtime/logs/pipeline.jsonl | tail -n 5
tail -n 50 09_Airflow_Orchestration/airflow_home/logs/scheduler.out
```

Status per attempt juga bisa dibaca dari database (read-only):

```bash
.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql(\"SELECT task_id, attempt, status, round(duration_seconds,2) AS dur, left(error_message,80) AS err FROM monitoring.task_runs WHERE run_id='dag4_technical_failure__144104' ORDER BY started_at\"))"
```

Streamlit: **F. Monitoring & Observability → System Health & Tools** (status DAG) dan **H. Execution History & Evidence → Run ID Traceability** (task_runs per run).

---

## 8. Validation matrix (evidence)

Sumber: [`15_Execution_Evidence/09_airflow/airflow_validation_matrix.json`](../15_Execution_Evidence/09_airflow/airflow_validation_matrix.json) (dibuat `validate_airflow.py`, 2026-12-02). Discovery: 5 DAG, `import_errors: []`.

| Label | DAG | conf | State | Expected | Catatan |
|---|---|---|---|---|---|
| `dag1_basic_etl` | msig_01 | `{}` | success | success | 11 task success |
| `dag2_incremental_with_changes` | msig_02 | `{"simulate_days": 1}` | success | success | |
| `dag2_incremental_no_changes` | msig_02 | `{"simulate_days": 0}` | success | success | `has_changes` False → 10 task skipped |
| `dag3_data_quality` | msig_03 | `{}` | success | success | profile/GX/batch_metrics paralel |
| `dag4_main_success` | msig_04 | `{"mode": "INCREMENTAL"}` | success | success | jalur blocked & failure skipped |
| `dag4_airflow_retry` | msig_04 | `{"inject": "airflow_retry:transform"}` | success | success | `transform` try 2 |
| `dag4_quality_gate_blocked` | msig_04 | `{}` (pre_action: `inject: dq_failure` di source) | failed | failed | publish/reconciliation/commit_watermark skipped; blocked chain success; `mark_run_blocked` failed |
| `dag4_technical_failure` | msig_04 | `{"inject": "fatal:reconciliation"}` | failed | failed | `reconciliation` failed (try 2 — sebelum `NO_RETRY_TASKS`), `commit_watermark`/`update_metrics`/`finalize` upstream_failed, rantai `one_failed` success, `mark_run_failed` failed |
| `dag4_safe_rerun` | msig_04 | `{}` | success | success | setelah perbaikan upstream |
| `dag5_model_training` | msig_05 | `{"activate": false}` | success | success | `train_risk_candidate` try 2; kandidat tetap CANDIDATE |

Log tersanitasi per run: `15_Execution_Evidence/09_airflow/<dag_id>/<run_id>/<task>__try<n>.log`. Menjalankan ulang matrix (`make airflow-validate`) **menulis data sintetis** dan memakan beberapa menit; lakukan hanya di lingkungan latihan.

---

## 9. Troubleshooting

| Gejala | Root cause | Cara memeriksa | Perbaikan | Re-validasi |
|---|---|---|---|---|
| `.venv-airflow/bin/airflow: No such file` | Airflow belum di-install | `ls .venv-airflow/bin/airflow` | `bash 09_Airflow_Orchestration/airflow.sh install` | `bash 09_Airflow_Orchestration/airflow.sh status` |
| `status` → `webserver not reachable` | Layanan belum start / crash | `tail -n 50 09_Airflow_Orchestration/airflow_home/logs/webserver.out` | `bash 09_Airflow_Orchestration/airflow.sh stop` lalu `start` | `status` → `healthy` |
| SIGSEGV gunicorn / task macet `queued` (macOS) | Fork-safety ObjC / proxy lookup | `grep -i sigsegv 09_Airflow_Orchestration/airflow_home/logs/*.out` | Selalu jalankan lewat `airflow.sh` (env `OBJC_DISABLE_INITIALIZE_FORK_SAFETY`, `MP_START_METHOD=fork`); ulangi `init` setelah reinstall | Trigger DAG 1 |
| DAG baru tidak muncul | Belum dipindai (30 s) atau import error | `bash 09_Airflow_Orchestration/airflow.sh cli dags list-import-errors` | Perbaiki error Python di file DAG | `af_api.py dags` |
| Run tidak jalan setelah trigger CLI | DAG paused | UI: toggle DAG abu-abu | `airflow.sh cli dags unpause <dag_id>` | Run berpindah ke `running` |
| DAG 4 sukses tetapi tidak memproses apa pun | Tidak ada perubahan sejak watermark | XCom `incremental_extract` → `rows_out: 0` | Simulasikan hari bisnis ([Langkah 6](#langkah-6--siapkan-data-baru-untuk-dag-4)) | Trigger ulang |
| `gate_branch` gagal: connection `msig_monitoring_db` | `GRAFANA_PG_USER/PASSWORD` kosong di `.env` atau login read-only belum dibuat | Log `gate_branch` attempt 1 | Buat login read-only: `.venv/bin/python 13_Infrastructure/native/create_readonly_logins.py` (juga dijalankan oleh `make db`); restart Airflow | Trigger ulang |
| DAG run `failed` dengan `mark_run_blocked` failed | **Perilaku yang disengaja**: gate FAIL | `SELECT status, gate_decision FROM monitoring.pipeline_runs WHERE run_id=…` → `BLOCKED`, `FAIL` | Tinjau incident + human review ([runbook_incidents.md](runbook_incidents.md)), perbaiki data source | Safe rerun DAG 4 |
| `commit_watermark` gagal "Refusing to commit watermark" | `warehouse_publish` atau `reconciliation` tidak SUCCESS di run yang sama | `SELECT task_id, status FROM monitoring.task_runs WHERE run_id=… AND task_id IN ('warehouse_publish','reconciliation')` | Perbaiki penyebab, trigger run baru (jangan clear task `commit_watermark` saja) | `monitoring.watermarks.committed_run_id` |
| Baris `pipeline_runs` macet `RUNNING` | DAG 1/2/3 gagal atau DAG 2 short-circuit (tidak ada `finish_run`) | `SELECT run_id, started_at FROM monitoring.pipeline_runs WHERE status='RUNNING'` | Tidak ada perbaikan otomatis; abaikan untuk latihan atau pahami dampaknya pada metric `msig_pipeline_running_runs` | — |

---

## 10. Keterbatasan yang diketahui

1. **Run DB tidak ditutup di DAG 1/2/3.** Hanya DAG 4 yang memanggil `finish_run()` pada kegagalan. DAG 2 tanpa perubahan (short-circuit) juga meninggalkan `RUNNING`. Terverifikasi read-only 2026-12-13: `dag2_incremental_no_changes__143516` berstatus `RUNNING`; exporter melaporkan `msig_pipeline_running_runs 1` dan `msig_pipeline_runs_total{status="RUNNING"} 1`.
2. **DAG 3 `dq_checklist_report` tidak menormalisasi run_id** (lihat [§4.3](#43-dag-3--msig_03_data_quality)); juga menjalankan ulang `great_expectations` dan `quality_gate` (idempoten per run, tetapi kerja ganda).
3. **Evidence Airflow mendahului `NO_RETRY_TASKS`** (lihat [§5.4](#54-retry-dua-lapis)).
4. `incident_on_failure` tidak meneruskan `--failed-task`; nama task yang gagal harus dilihat di Airflow UI atau `monitoring.task_runs`.
5. Kegagalan task di jalur blocked tidak memicu `one_failed` (bukan upstream `incident_on_failure`).
6. Docker/Composer tidak dieksekusi (BLOCKED / desain saja).

---

## 11. Cloud Composer (adaptasi, tidak diprovisikan)

Rancangan adaptasi (tidak dieksekusi): DAG diunggah ke bucket GCS Composer; image atau `KubernetesPodOperator` berisi paket `msig_de` menggantikan `.venv/bin/python`; Connection/secret lewat Secret Manager backend; warehouse BigQuery (MERGE) dan Cloud SQL untuk operasional; service account least-privilege; Cloud Monitoring untuk metric/alert. Lihat [`01_Architecture/deployment_topology.md`](../01_Architecture/deployment_topology.md).

---

**Referensi silang:** [MASTER walkthrough Bab 10](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#10-airflow-orchestration) · [reliability_and_observability.md](reliability_and_observability.md) · [runbook_incidents.md](runbook_incidents.md) · [EXECUTION_LIFECYCLES.md](EXECUTION_LIFECYCLES.md) · [WORKED_EXAMPLES.md](WORKED_EXAMPLES.md) · Lab: `17_Praktikum/M5_AI_Pipeline_Workflow/LAB.md` (M5.4 siklus insiden, M5.5 DAG buatan sendiri).
