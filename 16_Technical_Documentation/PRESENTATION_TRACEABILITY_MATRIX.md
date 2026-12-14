# Presentation Traceability Matrix — M1–M8

Peta setiap slide/topik ke kode, dokumen teknis, latihan praktikum, halaman Streamlit, dan evidence. Disusun dari tracing 8 agent; nomor slide mengacu ke deck final. Versi `_ID` memakai nomor slide yang sama.

- **Audience:** trainer, maintainer materi.
- **Prerequisites:** [PRESENTATION_AUDIT_REPORT.md](PRESENTATION_AUDIT_REPORT.md).
- **Last verified:** 2026-12-13.

| Module | Slide Number | Topic | Source File | Function | Technical Document | Lab Exercise | Streamlit Page | Evidence |
|---|---|---|---|---|---|---|---|---|
| M1 | 1 | M1 — Data Engineering Fundamentals | — | — | — | — | — | — |
| M1 | 2 | What we will learn in 90 minutes | — | — | curriculum_mapping.md | M1.1–M1.5 | — | — |
| M1 | 3 | The business problem: one claim, many systems | 01_Architecture/erd.md; 02_Synthetic_Data/ | — | MASTER §0 | M1.1 | B. Initial Setup → Database Explorer & ERD | manifest.json |
| M1 | 4 | Data Engineering turns raw data into trusted data | — | — | MASTER §0 | — | — | — |
| M1 | 5 | The end-to-end data pipeline lifecycle | msig_de/pipeline.py | MAIN_TASKS | MASTER §2 | M1.1–M1.2 | D. End-to-End Pipeline Execution | — |
| M1 | 6 | Source → staging → warehouse: why three layers | 03_Database_Setup/sql/*.sql | — | data_dictionary.md | M1.1 | B. Initial Setup → Database Explorer & ERD | schema_setup_report.json; load_report_v1_medium_primary.json |
| M1 | 7 | Data contract: the agreed shape of every source table | msig_de/contracts.py | TABLES; schema_validation.validate_dataframe | data_dictionary.md | M1.1 | B. Initial Setup → Database Explorer & ERD | schema_setup_report.json |
| M1 | 8 | Config and SQLAlchemy: YAML settings, role-based access | 00_Project_Configuration/config.yaml; msig_de/db.py | CFG; get_engine; role_session | configuration_reference.md | M1.2 | B. Initial Setup → Step 1–4 | — |
| M1 | 9 | ETL vs ELT: where does transformation happen? | msig_de/etl.py; sql/refresh_data_marts.sql | transform | MASTER §4 | M1.2 | — | — |
| M1 | 10 | Transformation in practice: before and after | msig_de/etl.py; msig_de/quality.py | STATUS_SYNONYMS; CLM_* rules | MASTER §4 | M1.2 | — | V1 synthetic values |
| M1 | 11 | One batch run: input → process → output, file by file | msig_de/pipeline.py, etl.py, quality.py, warehouse.py | extract … commit_watermark | MASTER §4 | M1.2 | D. End-to-End Pipeline Execution → Step 5–13 | full_load_full_20261202T064024_9fbede.json |
| M1 | 12 | Star schema, grain and data marts | 01_Architecture/star_schema.md | — | MASTER §9 | M1.2 | — | 05_sql wrong_error_pct 552.79 |
| M1 | 13 | Full load vs incremental load | step04_full_load.py; step05_incremental_load.py | — | step_by_step_execution.md | M1.2 | Pipeline & Rekonsiliasi | full_load_*.json; incremental_inc_*.json |
| M1 | 14 | Ties: a timestamp-only watermark silently loses rows | msig_de/etl.py (docstring) | extract | MASTER §4 | M1.4 | — | ILLUSTRATIVE |
| M1 | 15 | Composite watermark in etl.py: (updated_at, pk) | msig_de/etl.py l.79–95 | extract; get_watermark | MASTER §4 | M1.4 (cek.py) | — | read-only SELECT source.claims 13-12-2026 |
| M1 | 16 | Safety lag: stop a few seconds before now() | msig_de/etl.py l.72–74; config.yaml l.31 | extract | configuration_reference.md | M1.4 | — | ILLUSTRATIVE |
| M1 | 17 | Late data, overlap re-read and clock skew | msig_de/etl.py | extract (overlap branch) | known_limitations.md | M1.4 | — | — |
| M1 | 18 | commit_watermark(): no success, no new watermark | msig_de/warehouse.py | commit_watermark | MASTER §9 | M1.2 | Pipeline & Rekonsiliasi | scenario_D.json |
| M1 | 19 | Upsert: insert new, update newer, ignore older | msig_de/warehouse.py l.117–140 | UPSERTS[fact_claim]; publish | MASTER §9 | M1.2 | Pipeline & Rekonsiliasi | incremental_inc_20261202T064050_d2dacd.json |
| M1 | 20 | Reconciliation: every extracted row is accounted for | msig_de/warehouse.py l.208–254 | reconcile | MASTER §9 | M1.2 | Pipeline & Rekonsiliasi | full_load_full_20261202T064024_9fbede.json |
| M1 | 21 | Demo: incremental run, rerun and watermark commit | 04_Data_Engineering_Fundamentals/step05_incremental_load.py | main | step_by_step_execution.md | M1.2–M1.4 | Pipeline & Rekonsiliasi | incremental_inc_*.json |
| M1 | 22 | Batch vs streaming: two processing models | streaming/README.md | — | streaming/README.md | M1.3 | — (CLI only) | streaming_demo_results.json |
| M1 | 23 | Producer → Kafka → Consumer | streaming/event_contract.py; local_log.py | — | streaming/README.md | M1.3 | — | — |
| M1 | 24 | Producer → Broker → Consumer → Destination in our code | streaming/producer.py, local_log.py, consumer.py | send; poll | streaming/README.md | M1.3 | — (CLI only) | streaming_demo_results.json |
| M1 | 25 | Consumer offset: commit after writing, not before | streaming/consumer.py l.32–38,124–136 | LocalConsumer.poll; commit | streaming/README.md | M1.3 | — | ILLUSTRATIVE + code |
| M1 | 26 | Crash test: no loss, no duplicates (local log) | streaming/run_streaming_demo.py | main | streaming/README.md | M1.3 | — | streaming_demo_results.json |
| M1 | 27 | Transactional outbox: no dual write | msig_de/simulator.py; streaming/producer.py | _outbox; simulate_batch; relay_outbox | streaming/README.md | M1.3 | — | streaming_demo_results.json |
| M1 | 28 | Change Data Capture with Debezium | streaming/cdc/samples/03_update.json; debezium_postgres_connector.json | — | known_limitations.md | M1.3 (optional) | — | SYNTAX_CHECKED_ONLY |
| M1 | 29 | CDC consumer in our code: parse, then apply by LSN | streaming/cdc/debezium_consumer.py | parse_change; apply_change | known_limitations.md | M1.3 (optional) | — | debezium_parser_samples_run.json |
| M1 | 30 | Demo: streaming crash, restart and replay | streaming/run_streaming_demo.py | main | streaming/README.md | M1.3 | — | streaming_demo_results.json |
| M1 | 31 | Why do we need orchestration? | 09_Airflow_Orchestration/dags/ | — | airflow_orchestration.md | — | — | — |
| M1 | 32 | DAG, task and dependency | dags/dag_04_main_ai_pipeline.py | DAG tasks | airflow_orchestration.md | — | — | — |
| M1 | 33 | Airflow in our project: real runs | 09_Airflow_Orchestration/ | — | airflow_orchestration.md | — | H. Execution History & Evidence | airflow_validation_matrix.json; screenshots |
| M1 | 34 | Three roles of AI in Data Engineering | 01_Architecture/architecture_overview.md | anomaly_inference; claim_risk_classification; llm_diagnosis | ai_runtime_use_cases.md | — | — | governance 36/36 |
| M1 | 35 | End-to-end insurance training architecture | 01_Architecture/; 12_Application/app.py | — | curriculum_mapping.md | — | all 21 pages | PROJECT_STATUS.md |
| M1 | 36 | M1 hands-on: what you will run and observe | 17_Praktikum/M1_Fundamentals/LAB.md; cek.py | cek_m1 | step_by_step_execution.md | M1.1–M1.5 | E. Workshop M1–M8 | cek.py M1 (7/4) |
| M1 | 37 | Knowledge check | — | — | Trainer guide §8 | M1.3–M1.4 | — | — |
| M1 | 38 | Key takeaways and next: M2 | latihan/m1_arsitektur.md | — | curriculum_mapping.md | M1.5 | E. Workshop M1–M8 | — |
| M1 | 39 | References | M1_Reference_Register.md | — | — | — | — | — |
| M2 | 3 | SQL in every pipeline stage; claims mart | 01_Architecture/architecture_overview.md; 04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql | — | architecture_overview.md | — | — | — |
| M2 | 4 | AI drafts SQL; engineer accountable | 05_AI_Assisted_SQL/README.md | — | Spider/BIRD (Register R14–R15) | — | — | — |
| M2 | 5–6 | Spec from business question; keys, cardinality, grain (+552.79 %) | prompts/01_claims_by_product_region.md; approved_metadata/table_relationships.json | — | WORKED_EXAMPLES.md | M2.2 | — | sql_pairs_validation.md pair 02 |
| M2 | 7 | Context, not access | ai_workspace/.claude/settings.json, .claudeignore | — | PROJECT_STATUS.md (ILLUSTRATIVE_ONLY) | — | — | config only |
| M2 | 8 | Metadata vs records; profile k = 10 | step07_sample_data.py, step07b_profile_for_ai.py | — | data_profile_ai_approved.json | LAB Langkah 1 | — | profile_summary.json |
| M2 | 9–11, 35 | Metadata pipeline IPO, Inspector DENIED ×2, sanitization 24/299/28, 11 comments, 4 cols, CLEAN | 05_AI_Assisted_SQL/step06_extract_metadata.py; msig_de/security.py | extract(), denied_row_access(), sanitize(), leak_check(), redact_secrets() | metadata_extraction_report.json | LAB Langkah 1 / Demo 1 | — | 15_Execution_Evidence/05_sql/metadata_extraction_report.json |
| M2 | 12 | Restricted execution: role, READ ONLY, timeout 120 000 / 15 000 ms, rejections | 17_Praktikum/cek.py; 12_Application/learning/sqlcheck.py; msig_de/db.py; config.yaml | jalankan_readonly(), guard(), run_readonly(), get_engine() | WORKED_EXAMPLES.md D.5 | — | M2 AI-SQL Validation | read-only runs 2026-12-13 |
| M2 | 13–14 | Prompt anatomy, weak vs structured | prompts/_common_context.md, 01–06; M2_AI_Assisted_SQL/buat_prompt.py | — | 05_AI_Assisted_SQL/README.md | M2.2 | — | — |
| M2 | 15 | Worked example: executes ≠ correct (6,847 vs 7,176 FAIL) | sqlcheck.py | m22_basic() | WORKED_EXAMPLES.md D.5 | M2.2 | M2 AI-SQL Validation | read-only run 2026-12-13 (ILLUSTRATIVE SQL) |
| M2 | 16–23 | Seven ILLUSTRATIVE cases (5-step pattern) | sql/wrong_vs_correct/*.sql, pairs.yaml; 03_Database_Setup/sql/07_roles_and_grants.sql | step06b_validate_sql_pairs.py | sql_pairs_validation.md | M2.3 | — | pairs 01–07 (−24.38 %, +552.79 %, −7.76 %, +192.15 %, −2.73 %, −7.75 %, DENIED) |
| M2 | 24 | Seven patterns measured; pytest 23 passed | step06b_validate_sql_pairs.py; 14_Testing/tests/test_sql_*.py | — | sql_pairs_validation.md | M2.3 | — | sql_pairs_validation.md; pytest_sql.log |
| M2 | 25 | cek.py M2 PASS/FAIL flow + code | 17_Praktikum/cek.py | cek_m2(), jalankan_readonly(), kolom(), dekat() | LAB.md M2 | M2.2–M2.4 | — | — |
| M2 | 26 | cek.py M2 output (3 lulus / 5 gagal) | 17_Praktikum/cek.py | cek_m2() | LAB.md M2 | M2.2–M2.4 | — | `python 17_Praktikum/cek.py M2` 2026-12-13 |
| M2 | 27 | Limitation: product_code grain passes totals, fails per group | cek.py; sqlcheck.py | cek_m2(), m22_basic(), m22_enhanced() | WORKED_EXAMPLES.md D.6 | M2.2 | M2 AI-SQL Validation | read-only runs 2026-12-13 |
| M2 | 28, 37 | Streamlit per-group validation | 12_Application/views/18_m2_sql_validation.py; learning/sqlcheck.py | m22_enhanced(), run_readonly() | app.py section E | M2.2 | E. Workshop M1–M8 → M2 AI-SQL Validation | read-only runs 2026-12-13 |
| M2 | 29 | Knowledge check (answers Trainer §9 only) | — | — | M2_Trainer_Teaching_Guide.md §9 | — | — | — |
| M2 | 30–31 | Execution plan B2; benchmarks B1–B5 | 05_AI_Assisted_SQL/step06c_benchmark_sql.py | — | benchmark_results.md | M2.4 | — | benchmark_results.md/.json; plans/*.json |
| M2 | 32–33 | AI plan analysis as hypothesis; Optimized SQL Patterns | plans/B2_*.json | — | M2_Optimized_SQL_Patterns.md | M2.4 | — | benchmark_results.md; sql_pairs_validation.md |
| M2 | 34 | Dialects (PostgreSQL 9/9 PASS; Oracle/BigQuery reference) | 05_AI_Assisted_SQL/dialects/*; step06d_run_dialect_examples.py | — | dialects/README | — | — | dialect_examples_postgresql.json |
| M2 | 36 | Demo 2: prompt → AI SQL → cek.py | buat_prompt.py; 17_Praktikum/jalankan_sql.py; cek.py | cek_m2() | LAB.md M2.2 | M2.2 | — | — |
| M2 | 38 | Hands-on map | 17_Praktikum/M2_AI_Assisted_SQL/LAB.md, latihan/*.sql | — | LAB.md | M2.2, M2.3, M2.4 | M2 AI-SQL Validation | target 9 lulus |
| M2 | 39–40 | Takeaways + M3 bridge; references | — | — | M2_Reference_Register.md | — | — | — |
| Slide (40) | Claim | Source |
| 3 | 17,191 = 374 + 151 + 16,666, run SUCCESS | 15_Execution_Evidence/04_fundamentals/step04_full_load_stdout.json |
| 3, 4, 9, 16 | 153 / 222 / 51 / 85 / 20 / 18 failed of 17,633 | outputs/dq/dq_report_dag1_basic_etl__143409.json |
| 6, 11 | 33 custom rules, 22 GX expectations | msig_de/quality.py RULES; msig_de/gx_suite.py |
| 7, 17, 35 | 13/72 = 18.06%, 4 critical rules, 27 quarantine rows (14 claims), BLOCKED, 0 reconciliation | scenario_B.json; runs/inc_20261211T072342_b14c06/gate.json; WORKED_EXAMPLES B |
| 9 | γ1 20.26, mean 123.7 m, max 16.7 bn, 67.1% | outputs/profiling/profile_summary_minimal.json, claims_full.html |
| 12, 13, 16 | Rule dataclass, evaluate escalation (> 0.05 and ≥ 5) | msig_de/quality.py; config.yaml data_quality |
| 14 | > 14 days, = 14 not late, null passes, WARNING/RECORD | 17_Praktikum/M3_Data_Quality_Anomaly/LAB.md M3.3 |
| 15 | mostly 0.95, 20 of 17,633, NULL skip | gx_suite.py; dq_report |
| 18–21, 26, 30 | chart data, 581/567/410 days, q0.90/0.95/0.99 → 59/27/7, MA/SD, feature rows | build/extract_m3_data.py → build/data/m3_chart_data.json (read-only, monitoring.batch_metrics + ACTIVE model) |
| 19, 28 | robust 13.333 / 5.874; IF −0.052 / 0.061; PENDING_REVIEW | scenario_C.json; monitoring.anomaly_results (read-only) |
| 22, 25 | split 2026-03-01, threshold_quantile 0.95, threshold 0.047546, 410 days | config.yaml; anomaly_model.py train(); step11_train_anomaly.json |
| 23 | n_estimators 300, max_samples auto, contamination auto, random_state 42 | config.yaml anomaly.isolation_forest |
| 24 | score = −decision_function | anomaly_model.py _if_score |
| 29 | P/R/F1 table; v2 IF 0.571 vs robust 0.500 | step11_train_anomaly.json; outputs/anomaly/anomaly_model_evaluation.json |
| 31 | decide_gate logic, reads dq_results only | msig_de/quality.py decide_gate |
| 32 | quarantine columns; owner/correction not implemented | 03_staging_tables.sql; pipeline.py t_quarantine_batch |
| 37 | 11 claims, PASS_WITH_WARNINGS, cek 10 passed | LAB.md trial |
| Trainer §9 | 4,319 of 18,559 claims > 14 days (full_20261213T043808_a3d34b) | python 17_Praktikum/cek.py M3 (read-only reference check) |
| M4 | 1 | M4 — Pipeline Reliability | — | — | — | — | — | — |
| M4 | 2 | What you will learn in M4 — and why it matters | Official M4 syllabus (MSIG × MAXY); 17_Praktikum/M4_Pipeline_Reliability/LAB.md §2; msig_de/pipeline.py | pipeline.py | 16_Technical_Documentation/reliability_and_observability.md §1–2 | LAB.md §2 | — | — |
| M4 | 3 | Reliable data must also arrive — complete and on time | Illustrative scenario | — | reliability_and_observability.md §3.A | LAB.md §1 | — | project evidence: 15_Execution_Evidence/11_scenarios/scenario_D.json |
| M4 | 4 | Reliability: the expected data, on time, every run | Beyer et al. (2016) SRE; project: msig_de/runtime.py (_is_transient), pipeline.py, scenario_B.json, scenario_D.json, alert_rules.yml | runtime._is_transient | reliability_and_observability.md §2 | LAB.md §3 | — | — |
| M4 | 5 | SLI, SLO, SLA — measure, target, commit | Beyer et al. (2016) SRE ch. 4; Beyer et al. (2018) SRE Workbook ch. 2; project: config.yaml › pipeline | config.yaml pipeline.* | reliability_and_observability.md §3.G.3 (SLA) | LAB.md §3 | — | — |
| M4 | 6 | Reliability vocabulary — and where it lives in code | msig_de/runtime.py; logging_utils.py; warehouse.py (reconcile); exporter.py; config.yaml › pipeline; 13_Infrastructure/prometheus/alert_rule | runtime.run_task; warehouse.reconcile | reliability_and_observability.md §2, §3.G | LAB.md §3 | — | — |
| M4 | 7 | Duration SLA vs timeout: one measures, one stops | config.yaml › pipeline.task_timeout_seconds 600, duration_sla_seconds 300; msig_de/runtime.py (time_limit); msig_de/exporter.py; alert_rules | runtime.time_limit | reliability_and_observability.md §3.G.2–G.3 | — | — | — |
| M4 | 8 | Freshness vs duration: old data ≠ slow run | msig_de/exporter.py (watermark_source_lag_seconds, pipeline_last_run_duration_seconds); config.yaml › freshness_sla_hours 26; alert_rules.ym | exporter (watermark_source_lag_seconds) | reliability_and_observability.md §3.G.3 | LAB.md §3.3, M4.2 q3 | — | — |
| M4 | 9 | Monitoring, observability and the three signals | OpenTelemetry docs — Signals; project: msig_de/exporter.py, logging_utils.py; Airflow task history | exporter; logging_utils.log_event | reliability_and_observability.md §2, §3.G.1 | LAB.md §3.1 | 19_monitoring_steps | — |
| M4 | 10 | One structured log line, read field by field | msig_de/logging_utils.py (JsonFormatter.format, log_event) | logging_utils.JsonFormatter.format, log_event | reliability_and_observability.md §3.G.1 (logging terstruktur) | — | 20_run_trace | 15_Execution_Evidence/11_scenarios_run1.log (run inc_20261202T072747_326287) |
| M4 | 11 | What to monitor: start from the question | msig_de/exporter.py | exporter metric families | M4_Monitoring_Metric_Catalog.md | LAB.md M4.2 (SQL monitoring) | 11_health | 15_Execution_Evidence/07_reliability/observability_verification.json (31 families) |
| M4 | 12 | Reconciliation: every staged row accounted for | msig_de/warehouse.py (reconcile, commit_watermark) | warehouse.reconcile, commit_watermark | reliability_and_observability.md §3.G.5 (Reconciliation) | LAB.md M4.6 | 04_pipeline (Pipeline & Rekonsiliasi) | 15_Execution_Evidence/04_fundamentals/step04_full_load_stdout.json (run full_20261202T064024_9fbede) |
| M4 | 13 | Is it healthy? Know it without watching the terminal | msig_de/runtime.py; pipeline.py (t_update_metrics); exporter.py; 13_Infrastructure/prometheus/prometheus.yml, alert_rules.yml; 13_Infrastruc | pipeline.t_update_metrics; exporter | 16_Technical_Documentation/EXECUTION_LIFECYCLES.md §E | LAB.md §3.2 | 19_monitoring_steps | — |
| M4 | 14 | When does a failed run become visible? | 13_Infrastructure/prometheus/prometheus.yml (scrape_interval 15s, evaluation_interval 15s); 13_Infrastructure/grafana/dashboards/*.json (ref | prometheus.yml intervals | M4_Monitoring_Metric_Catalog.md (timing) | LAB.md M4.6 Langkah 5 (±30 detik) | — | — |
| M4 | 15 | Services run all day; the pipeline runs per batch | 16_Technical_Documentation/EXECUTION_LIFECYCLES.md §D Operational Pipeline, §E Persistent Services; 13_Infrastructure/native/observability.s | exporter (persistent service) | 16_Technical_Documentation/EXECUTION_LIFECYCLES.md §E (Persistent Services) vs §D | LAB.md M4.5 Langkah 4 | 11_health | — |
| M4 | 16 | Time series, metric types and the label rule | Prometheus docs — Metric types; Metric and label naming; project: msig_de/exporter.py; 14_Testing/tests/test_integration_pipeline.py::test_e | exporter (Counter/Gauge) | M4_Monitoring_Metric_Catalog.md | LAB.md §3.2 | — | — |
| M4 | 17 | Demo 2 — Read the exporter's /metrics | msig_de/exporter.py; live check 2026-12-13 | exporter /metrics | EXECUTION_LIFECYCLES.md §E | LAB.md M4.5 Langkah 5 | 11_health | 15_Execution_Evidence/07_reliability/observability_verification.json |
| M4 | 18 | Prometheus in the project: scrape, store, query | 13_Infrastructure/prometheus/prometheus.yml, recording_rules.yml, alert_rules.yml; observability_verification.json | prometheus.yml, recording/alert rules | M4_Monitoring_Metric_Catalog.md | LAB.md M4.5 | — | 15_Execution_Evidence/screenshots/prometheus_targets.png |
| M4 | 19 | Demo 3 — Query Prometheus: series, targets, rules | 13_Infrastructure/prometheus/*.yml; observability_verification.json; screenshots/prometheus_query.png | PromQL | M4_Monitoring_Metric_Catalog.md | LAB.md M4.5 Langkah 5 | — | — |
| M4 | 20 | Grafana: data source → query → panel → dashboard | Grafana docs — Dashboards overview; project: 13_Infrastructure/grafana/provisioning/datasources/datasources.yml; build_dashboards.py; dashbo | datasources.yml | M4_Monitoring_Dashboard_Concept.md | LAB.md M4.5 Langkah 5; M4.4 | — | — |
| M4 | 21 | Five dashboards, one operational question each | 13_Infrastructure/grafana/dashboards/*.json; observability_verification.json | grafana/dashboards/*.json | M4_Monitoring_Dashboard_Concept.md | LAB.md M4.5 Langkah 5 | 19_monitoring_steps | 15_Execution_Evidence/screenshots/grafana_01_pipeline_overview.png |
| M4 | 22 | Demo 4 — Trace a Grafana panel to its query | 13_Infrastructure/grafana/dashboards/01_pipeline_overview.json; screenshots/grafana_01_pipeline_overview.png | 01_pipeline_overview.json | M4_Monitoring_Dashboard_Concept.md | LAB.md M4.5 Langkah 5 | — | — |
| M4 | 23 | Metric vs alert: a number vs a rule that calls | msig_de/exporter.py; 13_Infrastructure/prometheus/alert_rules.yml (PipelineRunFailed, ExporterDatabaseDown); prometheus.yml evaluation_inter | alert_rules.yml PipelineRunFailed | M4_Monitoring_Dashboard_Concept.md (alert matrix) | LAB.md M4.3 | — | — |
| M4 | 24 | Alert rules: anatomy and the ten project rules | Prometheus docs — Alerting rules; project: 13_Infrastructure/prometheus/alert_rules.yml; 16_Technical_Documentation/runbook_incidents.md | alert_rules.yml (10 rules) | 16_Technical_Documentation/runbook_incidents.md | LAB.md M4.3 (participants write their own rule) | — | — |
| M4 | 25 | Alert lifecycle, notification and alert fatigue | Prometheus docs — Alerting; project: alert_rules.yml; msig_de/incidents.py; runbook_incidents.md | incidents.py; alert_rules.yml | runbook_incidents.md | LAB.md M4.6 Langkah 5 | 09_incidents | 15_Execution_Evidence/07_reliability/alert_firing_history.json |
| M4 | 26 | Prevention: leading signals and built-in controls | Beyer et al. (2016) SRE ch. 6; project: 16_Technical_Documentation/reliability_and_observability.md §1; msig_de/runtime.py; config.yaml › pi | runtime; warehouse | reliability_and_observability.md §1, §3.G.2–G.6 | LAB.md M4.6 | — | — |
| M4 | 27 | Retry backoff with real values: 3 attempts | msig_de/runtime.py (run_task, _is_transient); config.yaml › pipeline.retry; msig_common.py (DEFAULT_ARGS) | runtime.run_task, _is_transient | reliability_and_observability.md §3.G.2 (retry dan timeout) | — | 16_pipeline_steps | 15_Execution_Evidence/11_scenarios_run1.log |
| M4 | 28 | NO_RETRY: five tasks get exactly one attempt | msig_de/pipeline.py (NO_RETRY); 09_Airflow_Orchestration/dags/msig_common.py (NO_RETRY_TASKS); 14_Testing/tests/test_airflow_dags.py::test_n | pipeline.NO_RETRY; msig_common.NO_RETRY_TASKS | reliability_and_observability.md §3.G.2 | LAB.md M4.6 Langkah 2 | — | — |
| M4 | 29 | Retry vs rerun: same run vs a new run after a fix | msig_de/warehouse.py; 04_Data_Engineering_Fundamentals/step05_incremental_load.py | warehouse (idempotent MERGE) | reliability_and_observability.md §3.G.4 (Idempotency) | LAB.md M4.6 | 20_run_trace | 15_Execution_Evidence/11_scenarios/scenario_D.json (transient_run, fatal_run, rerun) |
| M4 | 30 | Failure, kept watermark, safe rerun — scenario D | 14_Testing/tests/test_integration_pipeline.py; 16_Technical_Documentation/reliability_and_observability.md | warehouse.commit_watermark | reliability_and_observability.md §3.G.6 (Watermark) | LAB.md M4.6 | 20_run_trace; 12_scenarios | 15_Execution_Evidence/11_scenarios/scenario_D.json (10/10 checks) |
| M4 | 31 | Failure path and safe recovery | 09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py; 03_Database_Setup/sql/05_monitoring_tables.sql; runbook_incidents.md; Beyer et al. | dag_04_main_ai_pipeline | runbook_incidents.md | LAB.md M4.6 | 16_pipeline_steps | — |
| M4 | 32 | AI helps investigate; controls stay essential | Liu et al. (2008); Chandola et al. (2009); project: msig_de/anomaly_model.py, msig_de/incidents.py, scenario_D.json; PROJECT_STATUS.md | anomaly_model; incidents | PROJECT_STATUS.md; reliability_and_observability.md §3.G.7 | — (M3/M5) | 07_anomalies; 09_incidents | — |
| M4 | 33 | Four tested scenarios, end to end | — | scenario A–D | 15_Execution_Evidence/11_scenarios/scenario_summary.md | LAB.md M4.6 | 12_scenarios | 15_Execution_Evidence/11_scenarios/scenario_A–D.json, scenario_summary.md; 15_Execution_Evidence/07_reliability/alert_firing_history.json |
| M4 | 34 | Knowledge check — six questions | Answers and discussion: M4_Trainer_Teaching_Guide.md §9 (trainer only) | — | M4_Trainer_Teaching_Guide.md §9 (trainer only) | LAB.md M4.2–M4.6 Pertanyaan Pemahaman | — | — |
| M4 | 35 | Guided practice (26 min): query, alert, fail, recover | 17_Praktikum/M4_Pipeline_Reliability/LAB.md; latihan/*; 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py; 13_Infrastructure/native | step15_collect_pipeline_metrics.py | 17_Praktikum/M4_Pipeline_Reliability/LAB.md | LAB.md §7 (M4.2, M4.3, M4.5, M4.6, M4.4) | 17_workshop (cek.py) | — |
| M4 | 36 | Monitoring Dashboard Concept: the module output | 13_Infrastructure/grafana/dashboards/*.json; alert_rules.yml; M4_Monitoring_Dashboard_Concept.md; 17_Praktikum/M4_Pipeline_Reliability/latih | grafana dashboards | M4_Monitoring_Dashboard_Concept.md; M4_Monitoring_Metric_Catalog.md | LAB.md M4.4 | 19_monitoring_steps | — |
| M4 | 37 | Monitor. Detect. Alert. Prevent. Recover. | — | — | M4_Trainer_Teaching_Guide.md | LAB.md completion checklist | — | — |
| M4 | 38 | References | See M4_Reference_Register.md | — | M4_Reference_Register.md | — | — | — |
| M5 | 1 | M5 — AI in Data Pipeline & Workflow | — | — | — |
| M5 | 2 | M5 goal: place, run and verify AI in a pipeline | 17_Praktikum/M5_AI_Pipeline_Workflow/LAB.md §2 (learning objectives); official M5 syllabus (MSIG × MAXY) | §2 | — |
| M5 | 3 | Automation is not AI; AI-assisted is not AI-enabled | 09_Airflow_Orchestration/dags/dag_01_basic_etl.py (no AI) and dag_04_main_ai_pipeline.py; Sculley et al. (2015) | intro | — |
| M5 | 4 | Choose the simplest AI that solves the problem | M3 evaluation 15_Execution_Evidence/06_dq_anomaly/step11_train_anomaly.json; msig_de/risk.py; msig_de/llm.py; NIST AI 100-1; OWASP LLM06 Excessive Agency | — | — |
| M5 | 5 | Training builds an artifact; inference uses it | msig_de/model_registry.py (save_and_register, activate, load_active); 08_AI_Integration/models/; dag_05_model_training.py; dag_04_main_ai_pipeline.py | M5.1 | C. Training, Registry & Activation |
| M5 | 6 | DETECT: is today's claim batch unusual? | msig_de/anomaly.py (build_features, statistical_detectors); msig_de/anomaly_model.py (infer); config.yaml › anomaly | (M3 prerequisite) | F. Anomali & Baseline |
| M5 | 7 | Worked example C: one detector flags, one does not | 16_Technical_Documentation/WORKED_EXAMPLES.md (Example C); 15_Execution_Evidence/11_scenarios/scenario_C.json (run inc_20261211T072457_73ef9b) | — | — |
| M5 | 8 | DETECT in the DAG: the model scores, policy decides | msig_de/pipeline.py (t_anomaly_inference, t_quality_gate); msig_de/quality.py; 15_Execution_Evidence/09_airflow/msig_04_main_ai_pipeline/dag4_main_success__143537/ | M5.2 | F. Anomali & Baseline |
| M5 | 9 | ENRICH: which valid claims to review first? | msig_de/risk.py (build_features, score_run, write_enrichment, categorize); msig_de/warehouse.py; config.yaml › risk_model | M5.1–M5.2 | D. Klaim Ter-enrich AI |
| M5 | 10 | Claim risk: train once, score every run | msig_de/risk.py (train, score_run, load_reference); msig_de/model_registry.py; dag_05_model_training.py; dag_04_main_ai_pipeline.py | M5.1 | — |
| M5 | 11 | Target and label: what the model learns | msig_de/risk.py (train); config.yaml › risk_model; 15_Execution_Evidence/08_ai/step13_train_claim_risk.json (v20261202064042, ACTIVE) | M5.1 | — |
| M5 | 12 | Nine as-of features for one real claim | msig_de/risk.py (build_features); read-only SQL on source.claims/policies/premium_payments and staging.enriched_claims (claim 18127, run inc_20261211T072338_5d9da6) | M5.1 | D. Klaim Ter-enrich AI |
| M5 | 13 | Leakage: use only what is known at submission | msig_de/risk.py (FORBIDDEN, assert_no_leakage, build_features); config.yaml › risk_model.label_cutoff_date | M5.1 | — |
| M5 | 14 | Evaluation: Logistic Regression, modest but honest | 15_Execution_Evidence/08_ai/step13_train_claim_risk.json (v20261202064042); msig_de/risk.py (selection rule); scikit-learn docs — Probability calibration | M5.1 | — |
| M5 | 15 | Score → threshold → category: policy sets labels | msig_de/risk.py (score_run, write_enrichment, categorize); config.yaml › risk_model.thresholds; read-only SQL staging.enriched_claims (run inc_20261211T072338_5d9da6) | M5.2 | D. Klaim Ter-enrich AI |
| M5 | 16 | Registry: CANDIDATE → ACTIVE only on approval | msig_de/model_registry.py (activate, load_active); msig_de/training_tasks.py (ACCEPTANCE); dag_05_model_training.py; read-only SQL governance.model_registry (2026-12-13) | M5.1 | C. Training, Registry & Activation |
| M5 | 17 | DIAGNOSE: why did this run fail, what to check? | msig_de/incidents.py (_evidence, create_incident, request_human_review); msig_de/llm.py (build_payload, diagnose, validate_output); msig_de/security.py | M5.4 | F. Incident & Human Review |
| M5 | 18 | Incident → evidence → sanitize → LLM → review | msig_de/incidents.py; msig_de/llm.py; msig_de/security.py; config.yaml › llm; 16_Technical_Documentation/WORKED_EXAMPLES.md (Example E) | M5.4 | F. Incident & Human Review |
| M5 | 19 | Sanitize in code before the prompt | msig_de/security.py (SECRET_PATTERNS, PII_PATTERNS, INJECTION_PATTERNS); msig_de/incidents.py (_evidence); 15_Execution_Evidence/08_ai/step18_validate_ai_output.json | M5.4 | — |
| M5 | 20 | Prompt contract in, validated JSON out | msig_de/llm.py (SYSTEM_PROMPT, DiagnosisModel, validate_output); 15_Execution_Evidence/08_ai/step18_validate_ai_output.json; 17_Praktikum/M5_AI_Pipeline_Workflow/LAB.md (M5.3, M5.4) | M5.3 | — |
| M5 | 21 | REAL_API, OFFLINE_MOCK and labelled fallback | msig_de/llm.py (diagnose, _call_openrouter); config.yaml › llm; scenario_D.json; step18_validate_ai_output.json; read-only SQL governance.llm_interactions | M5.4 | — |
| M5 | 22 | Worked example E: injection blocked, human decides | 16_Technical_Documentation/WORKED_EXAMPLES.md (Example E); 15_Execution_Evidence/11_scenarios/scenario_D.json; read-only SQL governance.llm_interactions (interaction 18) | M5.4 | F. Incident & Human Review |
| M5 | 23 | Why orchestrate: from script to Airflow task | Apache Airflow 2.10.5 docs — Core Concepts; 09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py; 09_Airflow_Orchestration/dags/msig_common.py | M5.5 | — |
| M5 | 24 | DAG vs pipeline: same task code, two runners | msig_de/pipeline.py (MAIN_TASKS, run_pipeline); 09_Airflow_Orchestration/dags/msig_common.py (pipeline_task, NO_RETRY_TASKS); dag4_main_success__143537/anomaly_inference__try1.log | M5.5 | H. Kontrol Eksekusi (allowlist) |
| M5 | 25 | Actual DAG 04: from initialize to finalize | 09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py (dependency lines); 15_Execution_Evidence/09_airflow/airflow_validation_matrix.json (dag4_main_success) | M5.5 | — |
| M5 | 26 | Gate branch and ONE_FAILED: two failure paths | dag_04_main_ai_pipeline.py (_branch, blocked list, incident_on_failure); msig_common.py (gate_decision); airflow_validation_matrix.json (dag4_quality_gate_blocked, dag4_technical_failure) | M5.4/M5.5 | — |
| M5 | 27 | Training DAG 05 and 10 of 10 real Airflow runs | dag_05_model_training.py; 00_Project_Configuration/config.yaml; 15_Execution_Evidence/09_airflow/airflow_validation_matrix.json, dag_discovery.json | M5.5 | — |
| M5 | 28 | AI failure policy: fail-open or fail-closed | msig_de/{anomaly_model,risk,model_registry,llm,incidents}.py; scenario_E.json; Breck et al. (2017) | discussion | — |
| M5 | 29 | Monitor AI runs in Prometheus, outputs in Postgres | msig_de/exporter.py; 13_Infrastructure/grafana/dashboards/05 (AI & Incident Monitoring); 15_Execution_Evidence/screenshots/grafana_05_ai_incidents.png | (M4) | — |
| M5 | 30 | Cloud Composer: managed Airflow, not AI service | Google Cloud docs — Managed Service for Apache Airflow (Cloud Composer) concepts, accessed 3 Dec 2026; 01_Architecture/deployment_topology.md; 16_Technical_Documentation/airflow_orchestration.md | discussion Q3 | — |
| M5 | 31 | Demo 1 — ENRICH: score a day, trace the version | 17_Praktikum/M5_AI_Pipeline_Workflow/LAB.md (M5.1, M5.2); 08_AI_Integration/README.md | M5.1–M5.2 | D. Klaim Ter-enrich AI |
| M5 | 32 | Demo 2 — DIAGNOSE: block, diagnose, review | 17_Praktikum/M5_AI_Pipeline_Workflow/LAB.md (M5.4); 08_AI_Integration/step17_analyze_incident.py | M5.4 | F. Incident & Human Review |
| M5 | 33 | Demo 3 — Airflow: match DAG 04 to the code | 17_Praktikum/M5_AI_Pipeline_Workflow/LAB.md (M5.5); 09_Airflow_Orchestration/airflow.sh; 15_Execution_Evidence/09_airflow/ | M5.5 | — |
| M5 | 34 | Guided practice (15 min): enrich, block, diagnose | 17_Praktikum/M5_AI_Pipeline_Workflow/LAB.md; 08_AI_Integration/README.md | M5.1–M5.5 | — |
| M5 | 35 | Knowledge check | — | — | — |
| M5 | 36 | AI-Enhanced Workflow: your design matrix | M5_AI_Enhanced_Workflow.md; M5_AI_Use_Case_Catalog.md; dag_04_main_ai_pipeline.py | M5.5 | — |
| M5 | 37 | Summary: orchestrated, validated, human-decided | — | — | — |
| M5 | 38 | References | See M5_Reference_Register.md | — | — |
| M6 | 1 | M6 — AI Governance & Security | — | — | 10_AI_Governance_Security/README.md | — | — | — |
| M6 | 2 | From AI pipeline to governed AI pipeline | Official M6 syllabus (MSIG × MAXY): data privacy, access control, mitigation strategy · 17_Praktikum/M6_Governance_Security/LAB.md | — | 10_AI_Governance_Security/README.md | — | — | — |
| M6 | 3 | Every pipeline stage creates a new exposure | 01_Architecture/data_flow_and_security_boundaries.md · 09_Airflow_Orchestration · 10_AI_Governance_Security | — | 01_Architecture/data_flow_and_security_boundaries.md | — | — | — |
| M6 | 4 | Four jobs, one risk chain | NIST AI 100-1 (AI RMF 1.0) · ISO/IEC 27001:2022 · ISO/IEC 42001:2023 | — | 10_AI_Governance_Security/README.md | — | — | — |
| M6 | 5 | Four classification levels, as in contracts.py | msig_de/contracts.py (C/I/P/R constants, TABLES) · governance.column_classification (read-only query, 13 Dec 2026) | contracts.py constants / register_classification() | 10_AI_Governance_Security/README.md | M6.4 | Governance & Audit › Column classification | ACTUAL EVIDENCE (read-only 13 Des 2026) |
| M6 | 6 | Personal vs sensitive: two tags on the level | msig_de/contracts.py · governance.column_classification (read-only query, 13 Dec 2026) · UU 27/2022 (data pribadi spesifik — verify with Leg | register_classification() | 10_AI_Governance_Security/README.md | M6.4 | › Column classification | ACTUAL EVIDENCE (read-only 13 Des 2026) |
| M6 | 7 | register_classification(): labels → rules | 03_Database_Setup/step03_load_source_data.py · register_classification() · governance.column_classification (read-only query, 13 Dec 2026) | register_classification() | 10_AI_Governance_Security/README.md | M6.4 | › Column classification | ACTUAL EVIDENCE (read-only 13 Des 2026) |
| M6 | 8 | Masking, redaction, pseudonymization | msig_de/security.py (mask_email, mask_phone, sanitize_text, pseudonymize) · token from 10_AI_Governance_Security/outputs/governance_check_re | mask_email, mask_phone, sanitize_text, pseudonymize | 10_AI_Governance_Security/README.md | M6.4 | › Masking demo | ACTUAL EVIDENCE (read-only 13 Des 2026) |
| M6 | 9 | Metadata sanitization before AI sees a schema | 05_AI_Assisted_SQL/step06_extract_metadata.py (sanitize, leak_check) · 15_Execution_Evidence/05_sql/metadata_extraction_report.json | step06 sanitize(), leak_check() | 10_AI_Governance_Security/README.md | M6.4 | — | ACTUAL EVIDENCE (read-only 13 Des 2026) |
| M6 | 10 | What may reach an AI — and what never may | step03 register_classification() (ai_* flags) · msig_de/llm.py build_payload() · step06_extract_metadata.py · .env.example | build_payload(), register_classification() | 10_AI_Governance_Security/README.md | M6.4 | — | — |
| M6 | 11 | Sanitize in code before text reaches an LLM | msig_de/security.py (sanitize_text, neutralize_injection) · msig_de/llm.py build_payload() · config.yaml llm.max_input_chars | sanitize_text(), neutralize_injection(), build_payload() | 10_AI_Governance_Security/README.md | M6.4 | — | — |
| M6 | 12 | Seven NOLOGIN roles, one per pipeline task | 03_Database_Setup/sql/07_roles_and_grants.sql · msig_de/db.py ALLOWED_ROLES · 13_Infrastructure/native/create_readonly_logins.py | ALLOWED_ROLES, 07_roles_and_grants.sql | 10_AI_Governance_Security/README.md | M6.3 | › Role matrix | — |
| M6 | 13 | Actual role → schema permissions (catalog) | has_table_privilege / has_schema_privilege / has_column_privilege (read-only query, 13 Dec 2026) · 07_roles_and_grants.sql | has_table_privilege (catalog) | 10_AI_Governance_Security/README.md | M6.3 | › Role matrix | ACTUAL EVIDENCE (read-only 13 Des 2026) |
| M6 | 14 | Column grant: analyst sees 11 of 20 columns | 07_roles_and_grants.sql (section 4, v_customer_masked) · has_column_privilege (read-only query, 13 Dec 2026) | GRANT SELECT (cols) · v_customer_masked | 10_AI_Governance_Security/README.md | M6.3 | › Role matrix / Masking demo | ACTUAL EVIDENCE (read-only 13 Des 2026) |
| M6 | 15 | role_session(): one task role per transaction | msig_de/db.py · role_session() (lines 84–96) · ALLOWED_ROLES (lines 25–28) | role_session() | 10_AI_Governance_Security/README.md | M6.3 | — | — |
| M6 | 16 | Least privilege proven: 23 of 23 tests | 10_AI_Governance_Security/outputs/governance_check_report.json (PRIVILEGE_TESTS) · 15_Execution_Evidence/11_scenarios/scenario_F.json | run_privilege_tests() | 10_AI_Governance_Security/README.md | M6.1 | › Audit log | ACTUAL EVIDENCE (read-only 13 Des 2026) |
| M6 | 17 | Demo B — prove one role's access | LAB.md §3 (psql examples) · 07_roles_and_grants.sql · 12_Application/views/10_governance.py | SET LOCAL ROLE · has_column_privilege | 10_AI_Governance_Security/README.md | M6.3 | › Role matrix | — |
| M6 | 18 | Read-only has three layers — and is not private | 12_Application/learning/sqlcheck.py (guard, run_readonly) · 05_AI_Assisted_SQL step06b, step07 (READ ONLY) · PostgreSQL docs — Row Security  | guard(), run_readonly() | 10_AI_Governance_Security/README.md | M6.3 | — | — |
| M6 | 19 | SQL the guard must reject | 12_Application/learning/sqlcheck.py guard() run locally on these strings (no DB) · 07_roles_and_grants.sql | guard() | 10_AI_Governance_Security/README.md | M6.3 | — | — |
| M6 | 20 | Secrets belong at runtime, not in code or Git | .env.example (names only) · Apache Airflow docs — Secrets backend · Google Cloud Secret Manager docs · HashiCorp Vault docs | .env.example | 16_Technical_Documentation/governance_and_security.md | — | — | — |
| M6 | 21 | AI adds risks traditional controls miss | NIST AI 100-1 · NIST AI 600-1 · ISO/IEC 23894:2023 · Deliverable: M6_AI_Risk_Register.md | — | 10_AI_Governance_Security/README.md | — | — | — |
| M6 | 22 | Treat logs as untrusted data, not instructions | OWASP Top 10 for LLM Applications 2025 — LLM01 · NIST AI 600-1 · msig_de/security.py · 15_Execution_Evidence/11_scenarios/scenario_D.json | neutralize_injection(), build_payload() | 10_AI_Governance_Security/README.md | — | — | ACTUAL EVIDENCE (read-only 13 Des 2026) |
| M6 | 23 | LLM outputs the validator rejects | 15_Execution_Evidence/08_ai/step18_validate_ai_output.json · msig_de/llm.py validate_output() · governance.llm_interactions (read-only query | validate_output(), DiagnosisModel | 10_AI_Governance_Security/README.md | — | Incident & Human Review | ACTUAL EVIDENCE (read-only 13 Des 2026) |
| M6 | 24 | Demo C — sanitizer, guard and validator | msig_de/security.py · msig_de/llm.py · step18 evidence · 12_Application/views/09_incidents.py | sanitize_text(), validate_output() | 10_AI_Governance_Security/README.md | — | Incident & Human Review | ACTUAL EVIDENCE (read-only 13 Des 2026) |
| M6 | 25 | Only approved, hash-verified models may run | msig_de/model_registry.py · 03_Database_Setup/sql/06_governance_tables.sql · joblib docs — persistence security warning | model_registry.activate(), hash check | 10_AI_Governance_Security/README.md | — | › Model registry | — |
| M6 | 26 | AI recommends; a policy or a person decides | NIST AI 100-1 (human oversight, fairness) · governance.human_review · msig_de/pipeline.py · msig_de/risk.py | pipeline gate, apply_review_decision() | 10_AI_Governance_Security/README.md | — | Incident & Human Review | — |
| M6 | 27 | What the audit trail holds today | governance.audit_log · governance.human_review (read-only query, 13 Dec 2026) · step19 audit() · model_registry.activate() | audit(), audit_log | 10_AI_Governance_Security/README.md | M6.1/M6.2 | › Audit log | ACTUAL EVIDENCE (read-only 13 Des 2026) |
| M6 | 28 | Not boundaries: folders, UI hiding, prompts | 05_AI_Assisted_SQL/ai_workspace/.claude/settings.json · 12_Application/learning/auth.py · msig_de/llm.py SYSTEM_PROMPT · 17_Praktikum/buat_p | auth.py, SYSTEM_PROMPT, settings.json | 10_AI_Governance_Security/README.md | — | Trainer mode / Participant Preview | — |
| M6 | 29 | Known limits: owner login + SET LOCAL ROLE | msig_de/db.py · msig_de/{model_registry,runtime,incidents,simulator}.py (get_engine) · 12_Application/learning/sqlcheck.py · pg_roles (read- | get_engine(), role_session() | 10_AI_Governance_Security/README.md | M6.1 | — | ACTUAL EVIDENCE (read-only 13 Des 2026) |
| M6 | 30 | Regulations map onto controls you know | JDIH: UU 27/2022 · ojk.go.id: POJK 4/POJK.05/2021, SEOJK 22/SEOJK.05/2021, POJK 22/2023 · NIST AI 100-1, AI 600-1 · ISO/IEC 27001, 42001 · O | — | 10_AI_Governance_Security/README.md | — | — | — |
| M6 | 31 | Seven scenarios: trigger, control, evidence | 15_Execution_Evidence/11_scenarios/*.json · 08_AI_Integration/step18_validate_ai_output.py · governance_check_report.json · 01_Architecture/ | — | 01_Architecture/data_flow_and_security_boundaries.md | — | — | ACTUAL EVIDENCE (read-only 13 Des 2026) |
| M6 | 32 | Knowledge check — privacy, access, AI | — | — | 10_AI_Governance_Security/README.md | — | — | — |
| M6 | 33 | Demo A — run the 36 governance checks | 17_Praktikum/M6_Governance_Security/LAB.md (M6.1) · step19_execute_governance_checks.py · 17_Praktikum/cek.py | step19 main() | 10_AI_Governance_Security/README.md | M6.1 | › Audit log | — |
| M6 | 34 | Guided practice: a least-privilege auditor role | 17_Praktikum/M6_Governance_Security/LAB.md (M6.3) · latihan/m6_role_auditor.sql · latihan/m6_governance_checklist.md | cek_m6() | 10_AI_Governance_Security/README.md | M6.3 | — | — |
| M6 | 35 | Governance Checklist: test, evidence, status | Deliverable: M6_Governance_Checklist.md · 10_AI_Governance_Security/governance_checklist.yaml | — | 10_AI_Governance_Security/README.md | M6.5 | — | — |
| M6 | 36 | Takeaways — and next: M7 workshop | — | — | 10_AI_Governance_Security/README.md | — | — | — |
| M6 | 37 | References | — | — | 10_AI_Governance_Security/README.md | — | — | — |
| M7 | 1 | Cover | — | — | — | — | — | — |
| M7 | 2 | Why: trusted claims data | 03_Database_Setup/sql/02_source_tables.sql; msig_de/simulator.py | simulate_batch | LAB.md §7 | M7.1 | — | — |
| M7 | 3 | Goal + output | 17_Praktikum/M7_Workshop/LAB.md | — | EXECUTION_LIFECYCLES.md (F) | M7.1–M7.14 | — | — |
| M7 | 4 | M1–M6 recap | msig_de/pipeline.py, runtime.py, db.py | MAIN_TASKS, run_task, role_session | — | — | — | — |
| M7 | 5 | Journey overview (10 stages = 19 tasks) | msig_de/pipeline.py; dag_04_main_ai_pipeline.py | MAIN_TASKS, gate_branch, FAILURE_TASKS | WORKED_EXAMPLES.md A | — | D → Step 5–13 per Run ID | — |
| M7 | 6–8 | Journey claim 18127 (run A) | msig_de/etl.py, quality.py, anomaly_model.py, risk.py, warehouse.py | extract, evaluate, infer, score_run, reconcile, commit_watermark | WORKED_EXAMPLES.md A | M7.3 | D → Step 5–13 per Run ID | scenario_A.json; SQL read-only 2026-12-13 |
| M7 | 9 | run_pipeline outcomes | msig_de/pipeline.py | run_pipeline | — | M7.7 | — | — |
| M7 | 10 | Demo 1 (read-only) | 12_Application/views/16_pipeline_steps.py, 20_run_trace.py | — | WORKED_EXAMPLES.md A.3 | — | D Step 5–13; H Run ID Traceability | scenario_A.json |
| M7 | 11 | Execution contexts (+ readiness in notes) | cek_lingkungan.py; cek.py | cek_m7 | PERSIAPAN.md | M7.2 | Kontrol Skenario Aman | — |
| M7 | 12 | LAB roadmap | LAB.md §7 | — | — | M7.1–M7.14 | — | — |
| M7 | 13 | Scenario matrix | step20_run_end_to_end.py; simulator.py | scenario_A–G, maybe_inject | scenario_summary.md | M7.4 | — | scenario_*.json |
| M7 | 14–15 | Scenario 1 successful run | step05_incremental_load.py | run_pipeline | WORKED_EXAMPLES.md A | M7.3 | D → Pipeline & Rekonsiliasi | scenario_A.json |
| M7 | 16–17 | Scenario 2 DQ failure | simulator.py; quality.py | simulate_batch(dq_failure), evaluate | WORKED_EXAMPLES.md B | M7.4–M7.5 | F → Profiling & Data Quality | scenario_B.json; gate.json |
| M7 | 18–19 | Scenario 3 late data | simulator.py; anomaly.py; refresh_data_marts.sql | BATCH_SQL (is_late) | — | M7.4 (variant C) | F → Anomali & Baseline | SQL read-only (18104, 18116) |
| M7 | 20–21 | Scenario 4 batch anomaly | anomaly.py; anomaly_model.py; alert_rules.yml | infer | — | M7.4, M7.6 | F → Anomali & Baseline | scenario_C.json |
| M7 | 22–23 | Scenario 5 technical failure | pipeline.py; runtime.py; config.yaml | maybe_inject, NO_RETRY, run_task | — | M7.4, M7.7 | D → Pipeline & Rekonsiliasi | scenario_D.json |
| M7 | 24–25 | Scenario 6 LLM diagnosis | llm.py; security.py; incidents.py; step17_analyze_incident.py | validate_output, DiagnosisModel | WORKED_EXAMPLES.md E | M7.9–M7.10 | F → Incident & Human Review; G → Governance & Audit | scenario_D.json; llm_interactions 18 |
| M7 | 26–27 | Scenario 7 safe rerun | perbaiki_upstream.sql; jalankan_sql.py; warehouse.py | commit_watermark | WORKED_EXAMPLES.md B.4 | M7.11–M7.12 | D → Pipeline & Rekonsiliasi; H | scenario_B.json, scenario_D.json |
| M7 | 28 | Demo 2 (trainer-authorised) | step05_incremental_load.py; quality.py | evaluate | WORKED_EXAMPLES.md B | M7.4–M7.12 | F pages | scenario_B.json |
| M7 | 29 | Four module lenses | step06b_validate_sql_pairs.py; airflow.sh; observability.sh; step19_execute_governance_checks.py | — | 09_Airflow README | M7.7, M7.8, M7.13 | G → Governance & Audit; System Health & Tools | airflow_main_dag_graph.png; grafana_*.png; scenario_F.json |
| M7 | 30 | Streamlit map | 12_Application/app.py | SECTIONS | STREAMLIT_END_TO_END_TRACEABILITY.md | M7.2–M7.14 | 7 pages listed | — |
| M7 | 31 | Knowledge check | — | — | M7_Trainer_Workshop_Guide.md §10 | — | — | — |
| M7 | 32 | Acceptance | M7_Working_Prototype_Acceptance_Checklist.md | — | M1 LAB (AC-REF) | M7.14 | — | — |
| M7 | 33 | Hand-over M8 | m7_lembar_kerja_kelompok.md; cek.py | cek_m7 | M7_Participant_Deliverable_Template.md | M7.14 | — | scenario_<X>.json |
| M7 | 34 | Troubleshooting | LAB.md Troubleshooting; troubleshooting.md | — | M7_Workshop_Troubleshooting_Guide.md | all | — | — |
| M7 | 35 | Takeaways + M8 | — | — | M8 template | — | — | — |
| M7 | 36 | References | — | — | M7_Reference_Register.md | — | — | — |
| # | Slide | Main sources |
| 1 | Cover | — |
| 2 | Management question | PROJECT_STATUS.md (39/39; 107 tests 3 Dec 2026) |
| 3 | Eight modules → prototype | LAB M7; known_limitations |
| 4 | 90 minutes | LAB M8.4 |
| 5–6 | 12 parts | m8_kerangka_presentasi.md; rubric §3 |
| 7 | Demonstrate behaviour | screenshots 15_Execution_Evidence (TRAINER REFERENCE) |
| 8 | Demo recipe | scenario_B.json, scenario_A.json; views/20_run_trace.py; cek.py M7 |
| 9 | Why AI | known_limitations MP-1, MP-4, LL-1–LL-4 |
| 10 | Evidence labels | known_limitations §1; scenario_B.json |
| 11 | Self-check | cek.py cek_m8; LAB M8.2 |
| 12 | Claim → test → evidence | scenario_B.json 9/9; ISO/IEC 25010 |
| 13 | Rubric areas + weights (merged) | M8_Technical_Assessment_Rubric.md §1, §3; scorecard; NIST AI 100-1; Breck 2017 |
| 14 | Deductions | LAB M8.5; rubric §5–§7 |
| 15–16 | Discussion questions | Question Bank §10; Trainer Guide §6 (answers, trainer only) |
| 17 | Feedback | M8_Project_Feedback_Template.md |
| 18 | Five labels | known_limitations §1, SC-4, SC-8, IN-2, LL-1, IN-10, MI-10/11/13/14 |
| 19–20 | Workshop vs production | known_limitations §10, SD/SE/IN/ME/LL/MP/SQ IDs; Gap Analysis Part A |
| 21 | Opportunities | NIST AI RMF MAP; M5 catalog |
| 22 | Close | LAB M8 |
| 23 | References | Reference Register A |
| T-1–T-2 | Read first | LAB M8.2; kerangka; scenario_B.json (format only); known_limitations §1 |
| T-3–T-13 | Parts 1–12 | see M8_Concept_to_Practicum_Mapping.md §2 |
