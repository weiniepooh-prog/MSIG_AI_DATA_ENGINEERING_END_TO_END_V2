# Pipeline Reliability & Observability (M4)

## 1. Desain reliability

| Mekanisme | Implementasi |
|---|---|
| Instrumentasi task | `msig_de/runtime.py::run_task` → `monitoring.task_runs` (attempt, status RUNNING/RETRY/SUCCESS/FAILED, durasi, rows in/out, error tersanitasi) + metric `task_duration_seconds` |
| Retry dengan backoff | hanya error **transient** (`OperationalError`, connection invalidated, `TransientError`, timeout): 3 attempt, exponential 1→8 s + jitter. Error deterministik (DQ, logika) **tidak** di-retry. Airflow menambah retry level task (`retries=1`, exponential backoff) |
| Timeout | SIGALRM per task 600 s; Airflow `execution_timeout` 10 menit |
| Idempotency | delete-then-insert per `run_id` di staging; UPSERT bergaris `source_updated_at` di warehouse |
| Atomic publish | satu transaksi, role `msig_publisher` |
| Quality gate & quarantine | CRITICAL → blokir; ERROR → quarantine |
| Watermark recovery | watermark diusulkan saat extract (`watermark_pending`), **dikomit hanya** jika `warehouse_publish` dan `reconciliation` SUCCESS untuk run tersebut → run gagal/terblokir otomatis diproses ulang pada rerun |
| Reconciliation | per run: extracted = published + quarantined + duplicates, plus jumlah nominal klaim/pembayaran |
| Structured logs | JSON (`timestamp, severity, run_id, task_id, stage, status, message`) di `13_Infrastructure/runtime/logs/*.jsonl`, melewati `sanitize_text` (governance check: 0 email/NIK/API key di log) |
| Escalation | alert DB (`monitoring.alerts`) → incident → LLM diagnosis → `governance.human_review` → notifikasi lokal (`13_Infrastructure/runtime/notifications/*.json`); kanal eksternal sengaja tidak dikonfigurasi |

Dibuktikan oleh skenario D (`15_Execution_Evidence/11_scenarios/scenario_D.json`): `incremental_extract` attempt 1 `RETRY` → attempt 2 `SUCCESS`; fatal publish → run FAILED, fakta tidak berubah, watermark tidak bergerak; safe rerun SUCCESS tanpa duplikat.

## 2. Kenapa exporter persisten
Task pipeline berumur pendek; Prometheus melakukan *pull*. Proses yang sudah selesai tidak bisa di-scrape. Task menulis histori ke PostgreSQL, exporter (`python -m msig_de.exporter`, role `msig_monitoring_viewer`) mengubah state terakhir menjadi metric di setiap scrape. Prometheus menyimpan time-series operasional saja — **tanpa** raw claims atau label berkardinalitas tinggi (claim/customer/policy id); diuji di `test_integration_pipeline.py::test_exporter_metrics_have_bounded_labels`.

## 3. Metric catalog (`msig_de/exporter.py`)

| Metric | Type | Labels | Unit / arti |
|---|---|---|---|
| `msig_pipeline_runs_total` | counter | pipeline, status | jumlah run per status akhir |
| `msig_pipeline_last_run_success` | gauge | pipeline | 1 sukses / 0 FAILED/BLOCKED |
| `msig_pipeline_last_run_duration_seconds` | gauge | pipeline | detik |
| `msig_pipeline_last_success_timestamp_seconds` | gauge | pipeline | unix time |
| `msig_pipeline_duration_sla_violation` | gauge | pipeline | 1 jika > 300 s |
| `msig_pipeline_running_runs` | gauge | — | run RUNNING |
| `msig_quality_gate_last_decision` | gauge | decision | 1 = keputusan terakhir |
| `msig_task_last_duration_seconds` | gauge | task | detik |
| `msig_task_failures_total`, `msig_task_retries_total` | counter | task | attempt |
| `msig_run_metric` | gauge | metric ∈ rows_extracted/published/quarantined, duplicates_removed, quality_score, watermark_lag_hours | baris / rasio / jam |
| `msig_table_completeness_ratio` | gauge | table | rasio 0–1 |
| `msig_dq_failed_rows_last_run` | gauge | table, severity, engine | baris |
| `msig_quarantine_records` | gauge | table, review_status | baris (via view agregat) |
| `msig_reconciliation_last_status` | gauge | table | 1 PASS / 0 FAIL |
| `msig_watermark_age_seconds` | gauge | table | detik sejak commit |
| `msig_watermark_source_lag_seconds` | gauge | table | max(source.updated_at) − watermark |
| `msig_batch_metric` | gauge | metric ∈ claim_count, mean/median amount, duplicate/invalid/missing/late rate, batch_date_epoch | batch terakhir |
| `msig_anomaly_latest_score`, `msig_anomaly_latest_flag` | gauge | detector | skor / 0-1 |
| `msig_anomalies_pending_review` | gauge | detector | jumlah |
| `msig_risk_category_claims_last_run` | gauge | category | klaim |
| `msig_inference_last_duration_seconds` | gauge | task | detik |
| `msig_llm_requests_total` | counter | mode, status | request |
| `msig_llm_last_duration_seconds` | gauge | mode | detik |
| `msig_incidents` | gauge | status, severity | jumlah |
| `msig_human_reviews` | gauge | status, item_type | jumlah |
| `msig_alerts_firing` | gauge | alert, severity | alert aplikasi |
| `msig_exporter_db_up`, `msig_exporter_scrape_errors_total`, `msig_exporter_scrape_duration_seconds` | gauge/counter | — | kesehatan exporter |

## 4. Recording & alert rules (`13_Infrastructure/prometheus/`, divalidasi `promtool`: 4 recording + 10 alert rules)

Recording: `msig:pipeline_runs:success_ratio`, `msig:task_failures:increase1h`, `msig:hours_since_last_success`, `msig:batch_duplicate_rate`.

| Alert | Ekspresi | Severity |
|---|---|---|
| PipelineRunFailed | `msig_pipeline_last_run_success == 0` | critical |
| PipelineDurationSLAViolated | `msig_pipeline_duration_sla_violation == 1` | warning |
| QualityGateFailed | `msig_quality_gate_last_decision{decision="FAIL"} == 1` | critical |
| MissingClaimBatch | `msig_batch_metric{metric="claim_count"} == 0` | critical |
| AbnormalBatchVolume | flag robust_seasonal atau isolation_forest = 1 | warning |
| HighDuplicateRate | `msig:batch_duplicate_rate > 0.1` | warning |
| ReconciliationFailed | `msig_reconciliation_last_status == 0` | critical |
| FreshnessLag | `msig_watermark_source_lag_seconds > 93600` (26 jam) | warning |
| OpenCriticalIncident | incident CRITICAL OPEN/IN_REVIEW > 0 | warning |
| ExporterDatabaseDown | `msig_exporter_db_up == 0 or absent(...)` for 1m | critical |

Tidak ada Alertmanager receiver: alert terlihat di http://127.0.0.1:9090/alerts dan `/api/v1/alerts` (demo lokal, tanpa pesan keluar).

## 5. Contoh PromQL
```promql
msig_pipeline_last_run_success{pipeline="claims_ai_pipeline"}
sum by (status) (msig_pipeline_runs_total)
msig:hours_since_last_success
topk(5, msig_task_last_duration_seconds)
msig_dq_failed_rows_last_run{severity="CRITICAL"}
msig_batch_metric{metric="claim_count"}
msig_anomaly_latest_flag == 1
increase(msig_task_retries_total[1h])
sum(msig_incidents{status=~"OPEN|IN_REVIEW"})
```

## 6. Grafana dashboards (provisioned, `13_Infrastructure/grafana/build_dashboards.py`)

| UID | Dashboard | Panel utama |
|---|---|---|
| `msig-pipeline-overview` | 1. Pipeline Overview | last run success, success ratio, durasi, jam sejak sukses, runs by status, durasi task, tabel run terbaru (PostgreSQL) |
| `msig-data-quality` | 2. Data Quality | quality score, quarantine, duplicates, gate FAIL, completeness per tabel, failed rows per severity, tren missing/duplicate/invalid |
| `msig-anomalies` | 3. Anomaly Detection | volume vs baseline, skor IForest per batch, flag terbaru, antrean investigasi |
| `msig-freshness-reliability` | 4. Freshness & Reliability | reconciliation, retries/failures per task, watermark lag/age, histori reconciliation |
| `msig-ai-incidents` | 5. AI & Incident Monitoring | LLM requests by mode/status, latency, distribusi risk, incidents, human review queue |

Datasource: Prometheus (uid `prometheus`) dan `MonitoringDB` (uid `monitoringdb`, login read-only `msig_grafana_reader`). Verifikasi end-to-end (scrape, rules, datasource health, query panel): `07_Pipeline_Reliability/step15_collect_pipeline_metrics.py` → `15_Execution_Evidence/07_reliability/observability_verification.json`.
