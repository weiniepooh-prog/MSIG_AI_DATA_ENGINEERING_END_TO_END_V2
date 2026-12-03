# 09_Airflow_Orchestration (M5)

Apache Airflow 2.10.5 native (LocalExecutor, metadata DB `airflow_meta`, venv `.venv-airflow`).

| File | Isi |
|---|---|
| `dags/dag_01_basic_etl.py` … `dag_05_model_training.py` | 5 DAG (basic ETL, incremental watermark, data quality, main AI pipeline, model training) |
| `dags/msig_common.py` | BashOperator ke `.venv`, `gate_decision()` via Airflow Connection |
| `airflow.sh` | `init / start / stop / status / cli` + env (Connection `AIRFLOW_CONN_MSIG_MONITORING_DB`, macOS fixes) |
| `macos_workaround/` | `setproctitle_shim.py`, `msig_macos_fork.py` (dipasang otomatis oleh `init` di macOS) |
| `af_api.py` | REST client: discovery, trigger, evidence |
| `validate_airflow.py` | validation matrix (10 run) |

```bash
bash 09_Airflow_Orchestration/airflow.sh init
bash 09_Airflow_Orchestration/airflow.sh start          # UI http://127.0.0.1:8080 (admin / AIRFLOW_ADMIN_PASSWORD)
.venv/bin/python 09_Airflow_Orchestration/af_api.py dags
.venv/bin/python 09_Airflow_Orchestration/af_api.py trigger msig_04_main_ai_pipeline --conf '{"mode":"INCREMENTAL"}' --wait
.venv/bin/python 09_Airflow_Orchestration/validate_airflow.py
bash 09_Airflow_Orchestration/airflow.sh stop
```
**Evidence**: `15_Execution_Evidence/09_airflow/` (matrix JSON + log task tersanitasi per run), screenshot `15_Execution_Evidence/screenshots/airflow_*.png`. Hasil: 5 DAG, 0 import error, 9/10 run sesuai ekspektasi.
**Common errors**: SIGSEGV gunicorn / task stuck queued di macOS → selalu pakai `airflow.sh`. Jangan jalankan DAG dan runner Python bersamaan pada DB yang sama.
Detail & Cloud Composer: [../16_Technical_Documentation/airflow_orchestration.md](../16_Technical_Documentation/airflow_orchestration.md). Next: `10_AI_Governance_Security`.
