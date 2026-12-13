# 09 — Airflow Orchestration (Modul M5)

## Tujuan
Menjalankan pipeline yang sama dengan folder 04–08 sebagai **DAG Apache Airflow** sungguhan: dependensi antar task, retry, branching berdasarkan quality gate, jalur kegagalan (incident → diagnosis LLM → human review), dan scheduling. Apache Airflow 2.10.5 native (LocalExecutor, metadata DB terpisah `airflow_meta`, venv terpisah `.venv-airflow`).

## Prasyarat
- Bootstrap V1 selesai (`make bootstrap`, atau step02 → step03 → step04 → step11 `--activate` → step13 `--activate`). DAG memanggil kode pipeline lewat `.venv/bin/python`, jadi `.venv` proyek harus ada.
- PostgreSQL lokal hidup; user DB boleh membuat database (`airflow_meta` dibuat otomatis oleh `init`).
- `.env` berisi `AIRFLOW_ADMIN_PASSWORD` (password user `admin` UI/REST API) serta `GRAFANA_PG_USER` / `GRAFANA_PG_PASSWORD` (dipakai sebagai Airflow Connection read-only `msig_monitoring_db`). Generate lokal, jangan di-commit, jangan dicetak.
- Python 3.11 (`brew install python@3.11`). Port **8080** (webserver) dan 8793 (log server) bebas.

## Isi folder
| File | Isi |
|---|---|
| `dags/dag_01_basic_etl.py` … `dag_05_model_training.py` | 5 DAG (basic ETL, incremental watermark, data quality, main AI pipeline, model training) |
| `dags/msig_common.py` | helper bersama (bukan DAG): `pipeline_task()` = BashOperator ke `.venv` yang menjalankan `python -m msig_de.pipeline task <task_id>`; `init_task()`; `gate_decision()` via Airflow Connection; `DEFAULT_ARGS` (retry, backoff, timeout) |
| `airflow.sh` | `install / init / start / stop / status / cli` + env (Connection `AIRFLOW_CONN_MSIG_MONITORING_DB`, macOS fixes) |
| `macos_workaround/` | `setproctitle_shim.py`, `msig_macos_fork.py` (dipasang otomatis oleh `init` di macOS) |
| `af_api.py` | REST client: discovery (`dags`), `trigger` (otomatis unpause; `--conf`, `--run-id`, `--wait`), `evidence` |
| `validate_airflow.py` | validation matrix (10 run nyata; `--only <label…>` untuk subset) |
| `airflow_home/` | `AIRFLOW_HOME` runtime: `airflow.cfg`, log task per DAG/run, pid |

| DAG | Isi |
|---|---|
| `msig_01_basic_etl` | FULL load linear tanpa AI (manual) |
| `msig_02_incremental_watermark` | simulasi aktivitas source → incremental sejak watermark → `ShortCircuitOperator` (skip bila tidak ada perubahan) → publish → commit watermark (tiap jam bila di-unpause) |
| `msig_03_data_quality` | profiling & Great Expectations paralel → rules → gate → checklist; **tidak** publish & tidak commit watermark |
| `msig_04_main_ai_pipeline` | pipeline utama AI (detect / enrich / diagnose) + `BranchPythonOperator` gate + jalur blocked + jalur failure `one_failed` (harian bila di-unpause) |
| `msig_05_model_training` | train/evaluate/register model; aktivasi hanya bila `conf {"activate": true}`, selain itu tetap CANDIDATE menunggu persetujuan (`@weekly` bila di-unpause) |

## Cara menjalankan
Dari root project:
```bash
bash 09_Airflow_Orchestration/airflow.sh install   # sekali saja: membuat .venv-airflow + Airflow 2.10.5 (constraints resmi)
bash 09_Airflow_Orchestration/airflow.sh init      # make airflow-init: buat DB airflow_meta, db migrate, user admin, workaround macOS
bash 09_Airflow_Orchestration/airflow.sh start     # make airflow-start — UI http://127.0.0.1:8080 (admin / AIRFLOW_ADMIN_PASSWORD)
bash 09_Airflow_Orchestration/airflow.sh status    # health check webserver
.venv/bin/python 09_Airflow_Orchestration/af_api.py dags
.venv/bin/python 09_Airflow_Orchestration/af_api.py trigger msig_04_main_ai_pipeline --conf '{"mode":"INCREMENTAL"}' --wait
.venv/bin/python 09_Airflow_Orchestration/validate_airflow.py      # make airflow-validate (±beberapa menit, menulis data sintetis)
bash 09_Airflow_Orchestration/airflow.sh stop      # make airflow-stop
```
`init` membuat user `admin` dengan password dari `AIRFLOW_ADMIN_PASSWORD` di `.env` (hanya bila user belum ada).

### Memproses data baru lewat Airflow
1. Simulasikan satu hari bisnis di source (pilih salah satu):
   ```bash
   .venv/bin/python -c "from msig_de.simulator import simulate_batch; print(simulate_batch())"
   ```
   atau Streamlit halaman **2. Operasi Asuransi** → *simulate business day*.
2. Trigger `msig_04_main_ai_pipeline` (via `af_api.py trigger …` di atas, UI, atau CLI di bawah).

**Jangan** menjalankan `msig_02_incremental_watermark` dan `msig_04_main_ai_pipeline` berturut-turut untuk batch yang sama: keduanya memajukan (commit) watermark, sehingga DAG kedua tidak menemukan perubahan. Jangan juga menjalankan DAG dan runner Python (step04/step05) bersamaan pada DB yang sama.

## Cara membuat DAG sendiri
- DAG = satu file `.py` di `09_Airflow_Orchestration/dags/` (folder ini adalah `AIRFLOW__CORE__DAGS_FOLDER`; scheduler memindai ulang tiap 30 detik).
- Logika bisnis **tidak** ditulis di DAG; ia tinggal di `msig_de/pipeline.py` (daftar task: `MAIN_TASKS` + `FAILURE_TASKS`). DAG cukup membungkusnya dengan `pipeline_task("<task_id>")` dari `dags/msig_common.py`.
- Dependensi ditulis dengan operator `>>` (kiri dijalankan dulu); list `[a, b] >> c` = paralel lalu gabung.

Contoh minimal (validasi saja, tanpa publish/watermark):
```python
# 09_Airflow_Orchestration/dags/dag_99_latihan.py
from datetime import datetime
from airflow import DAG
from msig_common import DEFAULT_ARGS, init_task, pipeline_task

with DAG("msig_99_latihan", start_date=datetime(2026, 1, 1), schedule=None, catchup=False,
         default_args=DEFAULT_ARGS, tags=["msig", "latihan"]) as dag:
    init = init_task("INCREMENTAL", "latihan")
    extract, raw, transform, gate, finalize = (pipeline_task(t) for t in (
        "incremental_extract", "raw_staging", "transform", "quality_gate", "finalize"))
    init >> extract >> raw >> transform >> gate >> finalize
```

Perintah CLI (semua lewat `airflow.sh cli` agar env & koneksi benar):
```bash
bash 09_Airflow_Orchestration/airflow.sh cli dags list-import-errors           # cek error parsing DAG
bash 09_Airflow_Orchestration/airflow.sh cli dags list
bash 09_Airflow_Orchestration/airflow.sh cli dags unpause <dag_id>             # DAG baru selalu mulai PAUSED
bash 09_Airflow_Orchestration/airflow.sh cli dags trigger <dag_id> --conf '{"mode":"INCREMENTAL"}'
bash 09_Airflow_Orchestration/airflow.sh cli dags test <dag_id>                # jalankan 1 run in-process tanpa scheduler (task BENAR-BENAR dieksekusi)
```
DAG baru dibuat dalam keadaan **paused** (`DAGS_ARE_PAUSED_AT_CREATION=True`): run hasil trigger CLI baru jalan setelah di-unpause (`af_api.py trigger` melakukan unpause otomatis).

## Output yang diharapkan
- `af_api.py dags`: 5 DAG `msig_01` … `msig_05`, 0 import error.
- `trigger … --wait`: state akhir run (`success`, atau `failed` bila gate FAIL/kegagalan teknis — itu disengaja agar kegagalan tidak tersamarkan).
- `validate_airflow.py`: satu baris per label matrix (`state=… expected=… tasks_ok=…`), file `15_Execution_Evidence/09_airflow/airflow_validation_matrix.json`; exit code 7 bila ada yang FAIL.

**Evidence**: `15_Execution_Evidence/09_airflow/` (matrix JSON + log task tersanitasi per run), screenshot `15_Execution_Evidence/screenshots/airflow_*.png`. Hasil: 5 DAG, 0 import error, **10/10 run sesuai ekspektasi** (success, incremental + no-change, data quality, retry, branch blocked, `one_failed`, safe rerun, training). Run dengan state `failed` yang memang diharapkan (blocked & technical failure) dihitung lulus.

## Istilah penting
| Istilah | Penjelasan |
|---|---|
| **DAG** | Directed Acyclic Graph: kumpulan task + urutan dependensinya, ditulis sebagai file Python |
| **Operator / task** | satu langkah di DAG; di sini hampir semua `BashOperator` yang memanggil `.venv/bin/python -m msig_de.pipeline task …` |
| **LocalExecutor** | task dijalankan sebagai proses paralel di mesin yang sama (tanpa Celery/Kubernetes) |
| **Metadata DB** | database milik Airflow sendiri (`airflow_meta`), terpisah dari data pipeline |
| **`dag_run.conf`** | parameter JSON saat trigger, mis. `{"mode":"INCREMENTAL"}`, `{"inject":"fatal:reconciliation"}` |
| **BranchPythonOperator** | memilih jalur berikutnya; `gate_branch` → `claim_risk_classification` bila gate PASS, atau `quarantine_batch` bila FAIL |
| **ShortCircuitOperator** | menghentikan DAG (task hilir SKIPPED, run tetap success) bila tidak ada data baru |
| **trigger_rule `one_failed`** | task jalan bila **minimal satu** upstream gagal — dipakai `incident_on_failure` untuk jalur kegagalan teknis |
| **Watermark** | penanda posisi data terakhir yang sudah diproses; di-commit hanya setelah publish + rekonsiliasi sukses |
| **Paused / unpause** | DAG paused tidak dijadwalkan dan tidak mengeksekusi run |
| **Airflow Connection** | kredensial disimpan di env `AIRFLOW_CONN_*`, bukan di kode DAG |
| **Human-in-the-loop** | jalur blocked/failure selalu berakhir di `human_review` sebelum tindakan |

## Troubleshooting
| Gejala | Penyebab / solusi |
|---|---|
| SIGSEGV gunicorn / task stuck `queued` di macOS | selalu pakai `airflow.sh` (env & workaround macOS); jalankan ulang `init` setelah reinstall |
| `.venv-airflow/bin/airflow: No such file` | jalankan `bash 09_Airflow_Orchestration/airflow.sh install` dulu |
| Run tidak jalan setelah trigger CLI | DAG masih paused → `airflow.sh cli dags unpause <dag_id>` |
| DAG baru tidak muncul | tunggu ±30 detik, lalu `airflow.sh cli dags list-import-errors` |
| DAG 4 tidak memproses apa pun | belum ada data baru → simulasikan hari bisnis dulu |

Jangan jalankan DAG dan runner Python bersamaan pada DB yang sama.
Detail & Cloud Composer: [../16_Technical_Documentation/airflow_orchestration.md](../16_Technical_Documentation/airflow_orchestration.md).

## Selanjutnya → `10_AI_Governance_Security`
