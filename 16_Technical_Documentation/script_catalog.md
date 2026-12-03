# Script Catalog

Semua perintah dijalankan dari **root project** dengan interpreter `.venv/bin/python` (setelah `pip install -e .`). Setiap script memiliki docstring header berisi Objective / Context / Input / Config / Logic / Output / Logging / Errors / Command.

## Stage scripts (urutan dependensi)

| # | Script | Module | Objective | Input → Output | Command |
|---|---|---|---|---|---|
| 01 | `02_Synthetic_Data/step01_generate_synthetic_data.py` | M1/M3/M7 | Generate dataset V1/V2/V3 × small/medium/large (seeded) | `config.yaml` → `02_Synthetic_Data/output/<v>/<size>/source/*.csv`, `manifest.json`; ground truth `trainer_only/` | `--all` atau `--version v1 --size medium` |
| 02 | `03_Database_Setup/step02_create_database_schema.py` | M1/M6 | Buat DB, 5 schema, tabel, role & grants | `03_Database_Setup/sql/*.sql` → DB objects, `15_Execution_Evidence/03_database/schema_setup_report.json` | `--reset --bench` |
| 03 | `03_Database_Setup/step03_load_source_data.py` | M1/M6 | COPY CSV ke `source.*` + classification registry; tolak schema drift (exit 2) | CSV → `source.*`, `governance.column_classification` | `--version v1 --size medium [--db bench]` |
| 04 | `04_Data_Engineering_Fundamentals/step04_full_load.py` | M1 | FULL load (19 task pipeline) | `source.*` → staging/warehouse/monitoring | (tanpa argumen) |
| 05 | `04_Data_Engineering_Fundamentals/step05_incremental_load.py` | M1/M4 | Incremental + watermark + idempotency + failure injection | perubahan source → warehouse; evidence `15_Execution_Evidence/04_fundamentals/incremental_*.json` | `--simulate 1 --rerun`; `--inject fatal:warehouse_publish`; `--strategy overlap` |
| 06 | `05_AI_Assisted_SQL/step06_extract_metadata.py` | M2/M6 | Metadata via SQLAlchemy Inspector (role metadata-only) | catalog → `05_AI_Assisted_SQL/outputs/internal/`, `ai_workspace/approved_metadata/` | — |
| 06b | `05_AI_Assisted_SQL/step06b_validate_sql_pairs.py` | M2 | Wrong vs corrected SQL | warehouse (read-only) → evidence `15_Execution_Evidence/05_sql/` | — |
| 06c | `05_AI_Assisted_SQL/step06c_benchmark_sql.py` | M2 | Benchmark baseline vs optimized (EXPLAIN ANALYZE) | `msig_ai_de_bench` → `benchmark_results.json/.md`, `plans/` | `--runs 5` |
| 06d | `05_AI_Assisted_SQL/step06d_run_dialect_examples.py` | M2 | Jalankan contoh dialect PostgreSQL | `dialects/postgresql_examples.sql` → `dialect_examples_postgresql.json` | — |
| 07 | `05_AI_Assisted_SQL/step07_sample_data.py` | M2/M6 | Sampling internal (masking, exclusion) | warehouse → `outputs/internal/samples/` | `--rows 200 [--synthetic]` |
| 07b | `05_AI_Assisted_SQL/step07b_profile_for_ai.py` | M2/M3/M6 | Profil internal + ringkasan sanitized untuk AI | → `data_profile_internal.json`, `approved_metadata/data_profile_ai_approved.json` | — |
| 08 | `06_Data_Quality_Anomaly_Detection/step08_profile_data.py` | M3 | YData Profiling HTML (kolom RESTRICTED dikecualikan) | `staging.stg_*` → `outputs/profiling/*.html` | `--mode minimal` / `--mode full --tables claims` |
| 09 | `06_Data_Quality_Anomaly_Detection/step09_transform_data.py` | M1/M3 | Transform raw → typed untuk satu run | `staging.raw_*` → `staging.stg_*` | `--run-id RUN_ID` |
| 10 | `06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py` | M3 | GX + custom rules + quarantine + gate + checklist | `stg_*` → `monitoring.dq_results`, `outputs/dq/data_quality_checklist.md` | `[--run-id RUN_ID]` |
| 11 | `06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py` | M3/M5 | Train + evaluasi Isolation Forest vs detector statistik | `monitoring.batch_metrics` → `08_AI_Integration/models/batch_anomaly_iforest/<ver>/`, `outputs/anomaly/` | `--activate` |
| 12 | `06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py` | M5 Detect | Inference rutin | → `monitoring.anomaly_results` | `--dates 2026-07-03` |
| 13 | `08_AI_Integration/step13_train_claim_risk_model.py` | M5 Enrich | Train LR vs RF (leakage-safe) | warehouse + labels → `models/claim_risk_classifier/<ver>/`, `outputs/claim_risk/` | `--activate` |
| 14 | `08_AI_Integration/step14_enrich_claim_data.py` | M5 Enrich | Skor klaim satu run | → `staging.enriched_claims` | `[--run-id RUN_ID]` |
| 15 | `07_Pipeline_Reliability/step15_collect_pipeline_metrics.py` | M4 | Verifikasi stack observability live + koleksi evidence metrik | exporter/Prometheus/Grafana → evidence | — |
| 16 | `04_Data_Engineering_Fundamentals/step16_publish_warehouse.py` | M1 | Publish + marts + reconcile untuk satu run | `stg_*` → warehouse | `[--run-id RUN_ID]` |
| 17 | `08_AI_Integration/step17_analyze_incident.py` | M5 Diagnose | Diagnosis LLM tersanitasi | incident evidence → `governance.llm_interactions` | `--run-id RUN_ID [--mode OFFLINE_MOCK]` |
| 18 | `08_AI_Integration/step18_validate_ai_output.py` | M5/M6 | Validasi ulang output LLM + kasus adversarial | → `08_AI_Integration/outputs/ai_output_validation.json` | — |
| 19 | `10_AI_Governance_Security/step19_execute_governance_checks.py` | M6 | Uji allow/deny, masking, payload AI, secrets, logs, model integrity | → `10_AI_Governance_Security/outputs/governance_check_report.json` | — |
| 19b | `10_AI_Governance_Security/step19b_retention_and_backup.py` | M6 | Retensi (dry-run/--apply) + backup `pg_dump` + verifikasi arsip | config `retention` → `15_Execution_Evidence/10_governance/retention_backup_*.json`, `13_Infrastructure/runtime/backups/` | `--apply` |
| 20 | `11_End_To_End_Workshop/step20_run_end_to_end.py` | M7 | Skenario A–G + V3 | → `15_Execution_Evidence/11_scenarios/` | `--scenarios A B C D E F G V3` |

## Orchestration, observability, streaming, app

| Script | Fungsi | Command |
|---|---|---|
| `09_Airflow_Orchestration/airflow.sh` | init/start/stop/status Airflow native (metadata DB `airflow_meta`) | `bash 09_Airflow_Orchestration/airflow.sh init` lalu `start` |
| `09_Airflow_Orchestration/af_api.py` | Klien REST Airflow: discovery, trigger, evidence | `dags`; `trigger msig_04_main_ai_pipeline --conf '{"mode":"INCREMENTAL"}' --wait` |
| `09_Airflow_Orchestration/validate_airflow.py` | Matrix validasi Airflow (10 run) | (Airflow harus jalan) |
| `msig_de/pipeline.py` | Runner + CLI per task | `python -m msig_de.pipeline run --mode INCREMENTAL`; `python -m msig_de.pipeline task <task_id> --run-id <id>` |
| `msig_de/training_tasks.py` | Task DAG training | `python -m msig_de.training_tasks prepare_history --run-id X` |
| `msig_de/exporter.py` | Prometheus exporter persisten | `python -m msig_de.exporter` |
| `13_Infrastructure/native/observability.sh` | exporter + Prometheus + Grafana | `bash 13_Infrastructure/native/observability.sh start|status|stop` |
| `13_Infrastructure/native/create_readonly_logins.py` | Login read-only Grafana | — |
| `13_Infrastructure/grafana/build_dashboards.py` | Dashboards-as-code (5 dashboard) | — |
| `04_Data_Engineering_Fundamentals/streaming/run_streaming_demo.py` | Demo streaming LOCAL_LOG lengkap | — |
| `04_Data_Engineering_Fundamentals/streaming/cdc/debezium_consumer.py` | Parser Debezium (sample) | `--samples` |
| `12_Application/app.py` | Streamlit demo | `.venv/bin/streamlit run 12_Application/app.py --server.port 8501 --server.address 127.0.0.1` |
| `12_Application/capture_screenshots.py` | Screenshot headless Chrome | — |

## Shared library `msig_de/` (folder bernomor bukan identifier Python yang valid → logika bersama di package)

| Module | Tanggung jawab |
|---|---|
| `config.py` | `config.yaml` + `.env` (secrets hanya dari env); `PATHS`, `dataset_selection()` |
| `db.py` | Engine SQLAlchemy (LOCAL/SUPABASE), `role_session()` (SET LOCAL ROLE), `copy_dataframe()` (COPY), `run_sql_file()` |
| `contracts.py` | Data contract source (tipe, nullable, classification, FK), generator DDL |
| `synthetic.py` | Generator data + injeksi DQ + anomali + ground truth |
| `schema_validation.py` | Deteksi schema drift (missing = CRITICAL, added = WARNING, type violation) |
| `etl.py` | Extract composite watermark, raw staging, cast + cleanse |
| `quality.py` | 33 custom rules, quarantine, escalation, gate |
| `gx_suite.py` | Great Expectations suites (claims, policies, customers, premium_payments) |
| `warehouse.py` | Upsert star schema, marts, reconciliation, guarded watermark commit |
| `anomaly.py`, `anomaly_model.py` | Batch metrics, fitur seasonal, detector statistik, Isolation Forest train/infer |
| `risk.py` | Fitur as-of, LR vs RF, enrichment advisory |
| `llm.py`, `incidents.py` | LLM provider-independent, validasi JSON, incident → diagnosis → review → notify |
| `model_registry.py` | Registry + aktivasi terkontrol + verifikasi SHA-256 artifact |
| `runtime.py` | Run/task registry, retry backoff (transient saja), timeout, metrics, alerts |
| `security.py`, `logging_utils.py` | Redaksi secrets/PII, masking, pseudonymization, injection filter; log JSON tersanitasi |
| `simulator.py` | Aktivitas operasional sintetis + transactional outbox + simulation clock |
| `exporter.py` | Prometheus collector (label low-cardinality) |

## Praktikum (`17_Praktikum/`)

| Script | Fungsi |
|---|---|
| `17_Praktikum/cek.py` | Pemeriksa otomatis per modul (`M1`…`M8`, `semua`, `--kunci`); read-only/ROLLBACK |
| `17_Praktikum/jalankan_sql.py` | Menjalankan file `.sql` ke DB praktikum (pengganti `psql`, lintas OS) |
| `17_Praktikum/00_Persiapan/cek_lingkungan.py` | Cek kesiapan laptop peserta (Python, library, `.env`, PostgreSQL, tool opsional) |
| `17_Praktikum/M2_AI_Assisted_SQL/buat_prompt.py` | Menyusun prompt AI dari metadata yang disetujui (data minimization + leak check) |
| `17_Praktikum/buat_paket_peserta.py` | Membangun ZIP peserta/trainer tanpa secrets, data hasil generate, evidence, dan kunci |
| `msig_de/quality.py › load_extra_rules` | Hook `MSIG_EXTRA_RULES` untuk rule DQ buatan peserta |
| `step10_validate_data_quality.py --run-type FULL` | Checklist DQ dari full load terakhir |
| `09_Airflow_Orchestration/airflow.sh install` | Memasang `.venv-airflow` dengan constraints resmi |
