# Step-by-Step Execution Guide (VS Code terminal)

Jalankan semua perintah dari root `MSIG_AI_DATA_ENGINEERING_END_TO_END_V2/`. "Expected" diambil dari evidence nyata di `15_Execution_Evidence/` (angka bisa sedikit berbeda karena timestamp/run).

## 0. Setup (sekali)
```bash
python3.11 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/pip install -e .
cp .env.example .env   # isi PSEUDONYM_SALT, LLM_*, password lokal (lihat environment_setup.md)
```

## 1. Synthetic data (M1/M3)
```bash
.venv/bin/python 02_Synthetic_Data/step01_generate_synthetic_data.py --all                      # v1/v2/v3 × small/medium
.venv/bin/python 02_Synthetic_Data/step01_generate_synthetic_data.py --version v1 --size large  # untuk benchmark SQL
```
Expected: `v1/small 13026`, `v1/medium 130760`, `v2/medium 127602`, `v3/medium 130638`, `v1/large 1308338` baris; output `02_Synthetic_Data/output/<v>/<size>/source/*.csv` + ground truth trainer-only `02_Synthetic_Data/trainer_only/`.

## 2. Database (M1/M6)
```bash
.venv/bin/python 03_Database_Setup/step02_create_database_schema.py --reset --bench
.venv/bin/python 03_Database_Setup/step03_load_source_data.py --version v1 --size medium
```
Expected: objects per schema `source 13, staging 25, warehouse 13, monitoring 12, governance 5`; 7 role `msig_*`; load `LOADED total_rows 130760` (±1.2 s). V3 → `SCHEMA_DRIFT` exit 2 (sengaja).

## 3. Bootstrap pipeline + model (M1/M3/M5)
```bash
.venv/bin/python 04_Data_Engineering_Fundamentals/step04_full_load.py
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py --activate
.venv/bin/python 08_AI_Integration/step13_train_claim_risk_model.py --activate
```
Expected full load: `SUCCESS`; reconciliation PASS — customers 3316→3306 (10 quarantined), policies 4200→4151 (49), premium_payments 22727→22279 (335 quarantined, 113 duplicate), claims 17191→16666 (374 quarantined, 151 duplicate). Model: robust_seasonal test F1 0.889, Isolation Forest 0.333; risk model terpilih `logistic_regression` (test ROC-AUC 0.674).

## 4. Incremental + idempotency (M1)
```bash
.venv/bin/python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --rerun
```
Expected: simulasi 1 hari (≈35 klaim baru, 40 update, 30 payment), run `SUCCESS`, claims 75 extracted → 74 published (1 quarantined), rerun `rerun_extracted 0`, `idempotent true`.

## 5. AI-assisted SQL (M2)
```bash
.venv/bin/python 03_Database_Setup/step03_load_source_data.py --version v1 --size large --db bench
.venv/bin/python 05_AI_Assisted_SQL/step06_extract_metadata.py
.venv/bin/python 05_AI_Assisted_SQL/step07_sample_data.py --rows 200
.venv/bin/python 05_AI_Assisted_SQL/step07b_profile_for_ai.py
.venv/bin/python 05_AI_Assisted_SQL/step06b_validate_sql_pairs.py
.venv/bin/python 05_AI_Assisted_SQL/step06c_benchmark_sql.py --runs 5
.venv/bin/python 05_AI_Assisted_SQL/step06d_run_dialect_examples.py
```
Expected: 7/7 pasangan SQL terbukti; benchmark speed-up 33.7× (index), 137× (sargable), 9.1×, 2.9×, 198× (pre-agg), 1.03× (tanpa gain — dilaporkan jujur). Detail: `05_AI_Assisted_SQL/README.md`.

## 6. Data quality & anomaly (M3)
```bash
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step08_profile_data.py --mode minimal
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step08_profile_data.py --mode full --tables claims policies --sample 8000
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py
```
Expected: HTML di `06_Data_Quality_Anomaly_Detection/outputs/profiling/`; checklist `outputs/dq/data_quality_checklist.md`; anomaly results di `monitoring.anomaly_results`.

## 7. AI runtime (M5)
```bash
.venv/bin/python 08_AI_Integration/step14_enrich_claim_data.py
.venv/bin/python 08_AI_Integration/step17_analyze_incident.py --mode OFFLINE_MOCK     # atau tanpa --mode (pakai .env)
.venv/bin/python 08_AI_Integration/step18_validate_ai_output.py
```

## 8. Observability (M4)
```bash
.venv/bin/python 13_Infrastructure/native/create_readonly_logins.py
.venv/bin/python 13_Infrastructure/grafana/build_dashboards.py
bash 13_Infrastructure/native/observability.sh start
bash 13_Infrastructure/native/observability.sh status
.venv/bin/python 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py
```
Expected status: exporter/prometheus/grafana HTTP 200. Grafana http://127.0.0.1:3000 → folder "MSIG AI Data Engineering (synthetic)" berisi 5 dashboard. Prometheus alerts: http://127.0.0.1:9090/alerts.

## 9. Airflow (M5)
```bash
bash 09_Airflow_Orchestration/airflow.sh init
bash 09_Airflow_Orchestration/airflow.sh start
.venv/bin/python 09_Airflow_Orchestration/af_api.py dags
.venv/bin/python 09_Airflow_Orchestration/af_api.py trigger msig_04_main_ai_pipeline --conf '{"mode":"INCREMENTAL"}' --wait
.venv/bin/python 09_Airflow_Orchestration/validate_airflow.py
```
UI: http://127.0.0.1:8080 (user `admin`, password `AIRFLOW_ADMIN_PASSWORD`). Expected: 5 DAG, 0 import error; hasil matrix di [airflow_orchestration.md](airflow_orchestration.md).

## 10. Governance (M6) & end-to-end (M7)
```bash
.venv/bin/python 10_AI_Governance_Security/step19_execute_governance_checks.py
.venv/bin/python 11_End_To_End_Workshop/step20_run_end_to_end.py --scenarios A B C D E F G V3
```
Expected: governance `36/36`; skenario A 4/4, B 9/9, C 8/8, D 10/10, E 2/2, F 3/3, G 2/2, V3 1/1.

## 11. Streaming (opsional M1)
```bash
.venv/bin/python 04_Data_Engineering_Fundamentals/streaming/run_streaming_demo.py
```

## 12. Streamlit & tests
```bash
.venv/bin/streamlit run 12_Application/app.py --server.port 8501 --server.address 127.0.0.1
.venv/bin/python -m pytest 14_Testing/tests -q
```

## Stop
```bash
bash 09_Airflow_Orchestration/airflow.sh stop
bash 13_Infrastructure/native/observability.sh stop
```
