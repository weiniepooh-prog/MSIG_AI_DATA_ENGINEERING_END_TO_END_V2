# Technical Validation Report

Tanggal eksekusi: 2026-12-02 (macOS arm64, PostgreSQL 16.14). Semua angka diambil dari file evidence; tidak ada output yang dikarang. Data **sintetis**.

## Ringkasan

| Area | Hasil | Evidence |
|---|---|---|
| Automated tests | **95 passed** (12 file: unit, integration, SQL, streaming, Docker static, Airflow DagBag, Streamlit) | `15_Execution_Evidence/14_testing/pytest_full_suite.log`, `pytest_per_file.txt` |
| Synthetic data | v1 small 13,026 · medium 130,760 · large 1,308,338; v2 medium 127,602; v3 medium 130,638 baris | `02_Synthetic_Data/output/*/*/manifest.json` |
| DB setup | 5 schema (source 13, staging 25, warehouse 13, monitoring 12, governance 5 objek), 7 role | `15_Execution_Evidence/03_database/schema_setup_report.json` |
| Full load V1 | SUCCESS; reconciliation PASS 4/4 tabel (claims 17,191 → 16,666 published, 374 quarantined, 151 dedup) | `15_Execution_Evidence/04_fundamentals/step04_full_load_stdout.json` |
| Incremental | SUCCESS; rerun 0 baris extracted, warehouse tidak berubah (idempotent) | `04_fundamentals/incremental_inc_20261202T064050_d2dacd.json` |
| Schema drift V3 | ditolak (`SCHEMA_DRIFT`, exit 2): customers missing `marital_status`; claims missing `claimed_amount`, added `claim_channel`, `claim_amount` | `03_database/load_report_v3_*`, `11_scenarios/scenario_V3.json` |
| M2 SQL | 7/7 wrong-vs-correct terbukti; benchmark 33.7×/137×/9.1×/2.9×/198×/1.03× (equivalent results) | `15_Execution_Evidence/05_sql/` |
| Data quality | 33 custom rules + 22 GX expectations; dedup 113/113 payment, 16/16 duplicate person | `06_Data_Quality_Anomaly_Detection/outputs/` |
| Anomaly | robust seasonal F1 test 0.889 / full 0.600; Isolation Forest 0.333 / 0.378 | `15_Execution_Evidence/06_dq_anomaly/step11_train_anomaly.json` |
| Risk model | LR terpilih, test ROC-AUC 0.674, PR-AUC 0.257 (base rate 0.149) | `15_Execution_Evidence/08_ai/step13_train_claim_risk.json` |
| LLM Diagnose | 5 call REAL_API (OpenRouter `qwen/qwen3.8-flash`) semua VALID; injeksi terdeteksi | `governance.llm_interactions`, `11_scenarios/scenario_B.json`, `scenario_D.json` |
| Observability | exporter 31 metric family, 0 label high-cardinality; 2 target Prometheus UP; 10 alert + 4 recording rule health OK; 2 datasource Grafana OK; 5 dashboard / 48 panel Prometheus memberi data | `15_Execution_Evidence/07_reliability/observability_verification.json` |
| Alert behaviour | alert benar-benar firing: PipelineRunFailed, QualityGateFailed, AbnormalBatchVolume (robust_seasonal & isolation_forest), OpenCriticalIncident | `07_reliability/alert_firing_history.json` |
| Airflow | 5 DAG, 0 import error; 10/10 run matrix sesuai ekspektasi (technical failure diulang setelah urutan matrix diperbaiki) | `15_Execution_Evidence/09_airflow/airflow_validation_matrix.json` |
| Governance | 36/36 checks PASS | `10_AI_Governance_Security/outputs/governance_check_report.json` |
| End-to-end | A 4/4, B 9/9, C 8/8, D 10/10, E 2/2, F 3/3, G 2/2, V3 1/1 | `15_Execution_Evidence/11_scenarios/scenario_*.json` |
| Streaming (LOCAL_LOG) | 682 outbox event di-relay; crash setelah 40 record → restart 707 insert + 43 duplicate diskip + 2 DLQ; replay 0 insert / 750 diskip; total 747; latency p50 31 ms, p95 56 ms | `15_Execution_Evidence/04_streaming/streaming_demo_results.json` |
| Streamlit | 12 halaman render; 27 test; 5 screenshot | `15_Execution_Evidence/12_application/` |
| Screenshots | Airflow (DAG list, graph, grid), Grafana (5 dashboard), Prometheus (alerts, query, targets) | `15_Execution_Evidence/screenshots/` |

## Skenario end-to-end (detail)

| Skenario | Yang dibuktikan |
|---|---|
| A normal | run SUCCESS, watermark maju, reconciliation PASS, `claim_number` unik |
| B DQ failure | BLOCKED, gate FAIL (CLM_AMOUNT_POSITIVE, CLM_STATUS_VALID + 2 GX CRITICAL), tidak ada publikasi, watermark tetap, diagnosis REAL_API valid, human review; setelah upstream fix rerun SUCCESS & klaim tertahan terpublikasi |
| C anomali | spike 116 klaim vs baseline 22 dan missing batch 0 vs 17 → flag robust seasonal, alert, PENDING_REVIEW, run tetap SUCCESS |
| D failure | transient error → retry → SUCCESS; fatal publish → FAILED, publish atomik (tidak ada perubahan parsial), watermark tetap, injeksi terdeteksi, diagnosis valid, rerun aman tanpa duplikat |
| E enrichment | skor/kategori/versi/timestamp di `fact_claim`; versi = ACTIVE registry |
| F security | 36/36 governance checks, ≥10 operasi ditolak, audit tertulis |
| G V2 capstone | DB terpisah `msig_ai_de_v2`: setup → load (127,602) → full load → train → incremental, semua exit 0 & SUCCESS |
| V3 | drift terdeteksi & load ditolak |

## Catatan / temuan terbuka
- `dag4_technical_failure`: percobaan pertama berakhir di blocked path (cacat dq_failure run sebelumnya belum diperbaiki); setelah urutan matrix diperbaiki, run ulang memvalidasi jalur `one_failed` (PASS). Matrix final 10/10.
- `scenario_summary.md` kini dibangun ulang dari semua `scenario_*.json` (A–G + V3, semua ekspektasi terpenuhi).
- Output evaluasi model kini disimpan per dataset (`*_v1_medium.json`, `*_v2_medium.json`) selain salinan `latest`; angka resmi V1 bootstrap tetap diambil dari `15_Execution_Evidence/`.

## Klasifikasi komponen

| Komponen | Status |
|---|---|
| Synthetic data V1/V2/V3, DB setup, full/incremental load, ETL+ELT marts, star schema | IMPLEMENTED_AND_TESTED |
| Secure metadata / sampling / profiling for AI, SQL pairs, benchmark, PostgreSQL dialect | IMPLEMENTED_AND_TESTED |
| Oracle / BigQuery dialect, prompts AI (tanpa sesi AI nyata) | ILLUSTRATIVE_ONLY |
| YData profiling, GX, custom rules, quarantine, gate | IMPLEMENTED_AND_EXECUTED |
| Statistical + Isolation Forest anomaly, risk classifier | IMPLEMENTED_AND_TESTED |
| LLM diagnosis REAL_API (OpenRouter) | IMPLEMENTED_AND_EXECUTED |
| LLM OFFLINE_MOCK | MOCK_EXECUTION |
| Anthropic provider | IMPLEMENTED_NOT_EXECUTED (BLOCKED_BY_CREDENTIALS) |
| Prometheus, Grafana, exporter, alerts (native) | IMPLEMENTED_AND_EXECUTED |
| Airflow 5 DAG (native) | IMPLEMENTED_AND_EXECUTED (1 run matrix perlu diulang) |
| Governance checks, roles, masking | IMPLEMENTED_AND_TESTED |
| Streaming LOCAL_LOG | IMPLEMENTED_AND_EXECUTED |
| Kafka producer/consumer, Debezium CDC, Docker Compose | SYNTAX_CHECKED_ONLY / BLOCKED_BY_INFRASTRUCTURE |
| Supabase target | BLOCKED_BY_CREDENTIALS |
| Streamlit read paths | IMPLEMENTED_AND_TESTED; write actions IMPLEMENTED_NOT_EXECUTED (oleh fork app) |
| Retention/purge, DB backup | NOT_IMPLEMENTED |
