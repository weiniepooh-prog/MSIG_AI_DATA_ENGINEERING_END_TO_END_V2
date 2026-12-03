# 15_Execution_Evidence — Indeks

Evidence **asli** dari eksekusi pada 2026-12-02 (macOS arm64, PostgreSQL 16.14, data sintetis). Log tersanitasi (tanpa secret/PII). Ringkasan: [../16_Technical_Documentation/technical_validation_report.md](../16_Technical_Documentation/technical_validation_report.md).

| Folder / file | Isi |
|---|---|
| `03_database/schema_setup_report.json` | objek per schema & role setelah step02 |
| `03_database/load_report_*.json` | load V1 medium (130,760), V2 medium (127,602), V1 large ke bench (1,308,338), V3 → SCHEMA_DRIFT |
| `04_fundamentals/full_load_*.json`, `step04_full_load_stdout.json`, `step04_full_load.log` | full load + reconciliation |
| `04_fundamentals/incremental_*.json` | incremental + idempotency rerun, watermark sebelum/sesudah |
| `04_streaming/` | demo LOCAL_LOG (relay, crash/restart, replay, dedup, DLQ, latency), sample Debezium, pytest log |
| `05_sql/` | metadata extraction report, profil, SQL pairs, benchmark (`benchmark_results.md/json`, `plans/` EXPLAIN ANALYZE), dialect PostgreSQL, pytest log |
| `06_dq_anomaly/step11_train_anomaly.json` | evaluasi detector V1 (model aktif) |
| `07_reliability/observability_verification.json` | exporter families, target Prometheus, PromQL, rules, alerts, datasource & panel Grafana |
| `07_reliability/alert_firing_history.json` | alert yang benar-benar firing |
| `08_ai/step13_train_claim_risk.json` | evaluasi risk model V1 (model aktif) |
| `09_airflow/dag_discovery.json`, `airflow_validation_matrix.json` | discovery 5 DAG + 10 run matrix |
| `09_airflow/<dag_id>/<run_id>/` | `run_summary.json` + log per task/try (tersanitasi) |
| `09_airflow_validation_stdout.log` / `_stderr.log` | output validate_airflow.py |
| `11_scenarios/scenario_{A..G,V3}.json`, `scenario_summary.md`, `11_scenarios_run*.log` | skenario end-to-end (summary hanya invocation terakhir) |
| `12_application/` | pytest AppTest, smoke log, `screenshots/` Streamlit (5) |
| `14_testing/` | `pytest_full_suite.log`, `pytest_per_file.txt`, `pytest_summary.txt` (95 passed) |
| `screenshots/` | Airflow (DAG list, graph, grid), Grafana (5 dashboard), Prometheus (alerts, query, targets) |

Evidence lain di luar folder ini: `06_Data_Quality_Anomaly_Detection/outputs/` (HTML profiling, DQ checklist, plot anomali), `10_AI_Governance_Security/outputs/` (36/36), tabel DB `monitoring.*` dan `governance.*`.
