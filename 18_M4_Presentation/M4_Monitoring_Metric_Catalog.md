# M4 — Monitoring Metric Catalog (claims_ai_pipeline, synthetic training project)

Scope: every metric family the project's exporter actually exposes (`msig_de/exporter.py`, served by `python -m msig_de.exporter` at `127.0.0.1:9108/metrics`), plus the 4 recording rules. The list matches `15_Execution_Evidence/07_reliability/observability_verification.json` (31 families, `high_cardinality_labels: []`).

> Synthetic training project, not MSIG production. Thresholds are taken from `config.yaml › pipeline` and `13_Infrastructure/prometheus/alert_rules.yml`, which are **training configuration, not MSIG SLAs**. "Exporter-derived" means the exporter computes the value from PostgreSQL `monitoring.*` at scrape time (role `msig_monitoring_viewer`, read-only). Prometheus scrapes every 15 s (`prometheus.yml`). Grafana dashboards refresh every 30 s.

**Validation status legend**
- **VERIFIED-VALUE**: a PromQL value is recorded in `observability_verification.json`.
- **VERIFIED-PANEL**: the metric feeds a Grafana panel that returned data (all 40 Prometheus panels returned series).
- **EXPORTED**: the family is in the verified exporter list, but no specific value is recorded in evidence.
- **ALERT-FIRED**: an alert on this metric fired (`alert_firing_history.json`).

**Column notes**
- *Interpretation* tells you how to read the value. *Source* names the data the value comes from.
- For families marked "monitoring schema — see exporter.py", the exact source table was not re-verified for this catalog. Confirm it in `msig_de/exporter.py` before you rely on it.

## 1. Execution

| Metric | Type · unit | Labels | Purpose / definition / calculation | Source | Threshold / alert | Dashboard panel | Interpretation | Status |
|---|---|---|---|---|---|---|---|---|
| `msig_pipeline_runs_total` | counter · runs | pipeline, status | Purpose: total runs by final status. Calculation: count of rows in `monitoring.pipeline_runs` grouped by status. | monitoring.pipeline_runs | Used by the success-ratio recording rule | 1 · Runs by final status (timeseries) | Use `increase()` over a window. The value can drop if retention deletes rows (PromQL treats the drop as a reset). | VERIFIED-VALUE (SUCCESS 37, RUNNING 1, BLOCKED 7, FAILED 8) |
| `msig_pipeline_last_run_success` | gauge · 0/1 | pipeline | 1 if the latest finished run is SUCCESS, else 0. | monitoring.pipeline_runs | `== 0` → **PipelineRunFailed** (critical) | 1 · Last run success (stat; red < 1) | 0 means open `task_runs` and the logs, then rerun after the fix. | VERIFIED-VALUE (1) · ALERT-FIRED |
| `msig_pipeline_last_run_duration_seconds` | gauge · s | pipeline | Duration of the latest run. | monitoring.pipeline_runs.duration_seconds | — (see SLA flag) | 1 · Last run duration | Watch the trend; a steady rise is a leading indicator. | VERIFIED-PANEL |
| `msig_pipeline_last_success_timestamp_seconds` | gauge · epoch s | pipeline | End time of the latest SUCCESS run. | monitoring.pipeline_runs | via `msig:hours_since_last_success` | 1 · Hours since last success | Rising toward 24–26 h means a freshness risk. | VERIFIED-PANEL |
| `msig_pipeline_duration_sla_violation` | gauge · 0/1 | pipeline | 1 if the last duration > `duration_sla_seconds` (300). | pipeline_runs + config | `== 1` → **PipelineDurationSLAViolated** (warning) | 1 · Duration SLA violated | 1 means check the slowest task bars. Not triggered in evidence (runs take about 1 s). | VERIFIED-PANEL |
| `msig_pipeline_running_runs` | gauge · runs | pipeline | Runs currently in status RUNNING. | monitoring.pipeline_runs | — (proposed: > 0 for longer than the timeout) | 1 · Runs in progress | 1 that never returns to 0 means a stuck or orphaned run. One RUNNING row was present at capture. | VERIFIED-VALUE (RUNNING 1) |
| `msig_task_last_duration_seconds` | gauge · s | task | Duration of the latest successful attempt per task. | monitoring.task_runs | — | 1 · Task duration — latest successful attempt (bargauge, 24 series) | Compare tasks and find the bottleneck. | VERIFIED-PANEL |
| `msig_task_failures_total` | counter · attempts | task | Task attempts with status FAILED. | monitoring.task_runs | via `msig:task_failures:increase1h` | 4 · Task failures (total), Failures by task | Values include deliberate test failures. | VERIFIED-VALUE (warehouse_publish 7, reconciliation 2, transform 1) |
| `msig_task_retries_total` | counter · attempts | task | Task attempts with status RETRY. | monitoring.task_runs | — (proposed: `increase(...[1d]) > n`) | 4 · Task retries (total), Retries by task | A rising retry rate is a leading indicator of source instability. | VERIFIED-VALUE (2) |
| `msig_quality_gate_last_decision` | gauge · 0/1 | decision | 1 for the decision of the latest run (PASS / PASS_WITH_WARNINGS / FAIL). | monitoring.pipeline_runs.gate_decision | `{decision="FAIL"} == 1` → **QualityGateFailed** (critical) | 2 · Gate FAIL | FAIL means the run is BLOCKED and the batch is quarantined. | VERIFIED-PANEL · ALERT-FIRED |

## 2. Volume (per run / per batch)

| Metric | Type · unit | Labels | Purpose / definition | Source | Threshold / alert | Panel | Interpretation | Status |
|---|---|---|---|---|---|---|---|---|
| `msig_run_metric{metric="rows_extracted_total"}` | gauge · rows | metric | Rows extracted in the latest run (written by `update_metrics`). | monitoring.metrics | — | (catalog) | Used in reconciliation. | EXPORTED |
| `msig_run_metric{metric="rows_published_total"}` | gauge · rows | metric | Rows published to the warehouse. | monitoring.metrics | — | (catalog) | Expected to equal extracted − quarantined − deduplicated. | EXPORTED |
| `msig_run_metric{metric="rows_quarantined_total"}` | gauge · rows | metric | Rows quarantined. | monitoring.metrics | — | 2 · Quarantined (latest run) | A sudden rise means a source-quality issue. | VERIFIED-PANEL |
| `msig_run_metric{metric="duplicates_removed_total"}` | gauge · rows | metric | Duplicates removed. | monitoring.metrics | — | 2 · Duplicates removed | Compare with the batch duplicate rate. | VERIFIED-PANEL |
| `msig_batch_metric{metric="claim_count"}` | gauge · claims | metric | Claims in the latest arrival batch. | monitoring.batch_metrics | `== 0` → **MissingClaimBatch** (critical) | 3 · Latest batch claim count | Compare with the same-weekday baseline. | VERIFIED-VALUE (37) |
| `msig_batch_metric{metric=…}` (others) | gauge · ratio / amount / epoch | metric ∈ mean/median_claimed_amount, duplicate/invalid/missing/late_arrival_rate, batch_date_epoch | Batch profile used by the M3 detectors. | monitoring.batch_metrics | `duplicate_rate > 0.1` → **HighDuplicateRate** (warning), via `msig:batch_duplicate_rate` | 2 · Batch duplicate rate, Batch invalid rate | Rates are fractions (0–1). | VERIFIED-PANEL |
| `msig_risk_category_claims_last_run` | gauge · claims | category | Claims per risk category in the latest enrichment. | monitoring schema — see exporter.py | — | 5 · Claim risk distribution | A shift in mix may mean drift; review with the model owner. | VERIFIED-VALUE (3 categories: 6 / 45 / 25) |

## 3. Data quality and reconciliation

| Metric | Type · unit | Labels | Purpose / definition | Source | Threshold / alert | Panel | Interpretation | Status |
|---|---|---|---|---|---|---|---|---|
| `msig_run_metric{metric="quality_score"}` | gauge · ratio | metric | Share of DQ rules passed in the latest run. | monitoring.metrics | — (proposed: below baseline) | 2 · Quality score (rules passed) | A decline is a leading indicator. | VERIFIED-VALUE (0.9091) |
| `msig_dq_failed_rows_last_run` | gauge · rows | table, severity, engine | Failed rows per table and severity in the latest run. | monitoring.dq_results | — | 2 · Failed rows by table / severity (12 series) | CRITICAL rows block the run; ERROR rows are quarantined. | VERIFIED-PANEL |
| `msig_table_completeness_ratio` | gauge · ratio | table | Completeness ratio per table. | monitoring schema — see exporter.py | — | 2 · Completeness by table (4 series) | Values below 1 identify which table is incomplete. | VERIFIED-PANEL |
| `msig_quarantine_records` | gauge · records | table, review_status | Quarantined records by review status. | quarantine tables | — | 2 · Quarantine (SQL table for detail) | A growing PENDING count is a review backlog. | EXPORTED |
| `msig_reconciliation_last_status` | gauge · 0/1 | table | 1 if extracted = quarantined + deduplicated + published. | monitoring.reconciliation | `== 0` → **ReconciliationFailed** (critical) | 4 · Reconciliation (all tables PASS) = `min(...)` | 0 means do not commit the watermark; investigate. | VERIFIED-PANEL |

## 4. Freshness

| Metric | Type · unit | Labels | Purpose / definition | Source | Threshold / alert | Panel | Interpretation | Status |
|---|---|---|---|---|---|---|---|---|
| `msig_watermark_source_lag_seconds` | gauge · s | table | Source max(updated_at) minus committed watermark. | monitoring.watermarks + source | `> 93600` (26 h) → **FreshnessLag** (warning) | 4 · Watermark lag vs source; Freshness SLA violations | 0 means fully caught up. | VERIFIED-VALUE (0 for 4 tables) |
| `msig_watermark_age_seconds` | gauge · s | table | now − watermark committed_at. | monitoring.watermarks | Lab: `> 26*3600, for 10m` → StaleWarehouseData (praktikum) | 4 · Time since watermark commit (11 series) | The panel has no threshold set, so small values show red — fix the panel design. | VERIFIED-PANEL |
| `msig:hours_since_last_success` | recording rule · h | pipeline | `(time() − last_success_timestamp)/3600` | Prometheus | — | 1 · Hours since last success | Compare with the 26 h freshness threshold. | VERIFIED-PANEL |

## 5. Health of the monitoring path (infrastructure, partial)

| Metric | Type · unit | Labels | Purpose / definition | Source | Threshold / alert | Panel | Interpretation | Status |
|---|---|---|---|---|---|---|---|---|
| `msig_exporter_db_up` | gauge · 0/1 | — | 1 if the exporter can read the monitoring DB on this scrape. | exporter | `== 0 or absent(...)`, `for: 1m` → **ExporterDatabaseDown** (critical) | 4 · Exporter DB up | 0 means monitoring is blind — restore it first. | VERIFIED-PANEL |
| `msig_exporter_scrape_duration_seconds` | gauge · s | — | Time the exporter needed to build the scrape. | exporter | — | — | Rising values mean DB queries are slowing down. | EXPORTED |
| `msig_exporter_scrape_errors_total` | counter · errors | — | Failed scrape builds. | exporter | — | — | Any increase means checking the exporter log. | EXPORTED |
| `up{job="msig_pipeline_exporter"}` | Prometheus built-in · 0/1 | job, instance | Target reachable. | Prometheus | (concept: `up == 0`) | Prometheus /targets | Evidence: health up, scrape 0.041 s. | VERIFIED-VALUE |
| CPU / memory / disk | — | — | **Not implemented** (no node exporter). | — | — | — | Concept for enterprise rollout. | CONCEPT ONLY |

## 6. AI operations, incidents and reviews

| Metric | Type · unit | Labels | Purpose / definition | Source | Threshold / alert | Panel | Interpretation | Status |
|---|---|---|---|---|---|---|---|---|
| `msig_anomaly_latest_flag` | gauge · 0/1 | detector ∈ robust_seasonal, isolation_forest | 1 if the latest batch is flagged by the detector. | monitoring.anomaly_results | either `== 1` → **AbnormalBatchVolume** (warning) | 3 · Robust seasonal flag, Isolation Forest flag | Investigate; do not auto-reject. | VERIFIED-VALUE (0, 0) · ALERT-FIRED |
| `msig_anomaly_latest_score` | gauge · score | detector | Latest anomaly score. It is **not a probability**. | monitoring.anomaly_results | — | 3 · IForest score (latest) | A higher score is more anomalous (project convention). | VERIFIED-PANEL |
| `msig_anomalies_pending_review` | gauge · batches | detector | Flagged batches still awaiting review. | monitoring.anomaly_results | — (proposed: backlog > n) | 3 · Anomalies pending review | 61 at capture means a review backlog / alert-fatigue risk. | VERIFIED-PANEL |
| `msig_inference_last_duration_seconds` | gauge · s | task | Duration of the latest inference task. | monitoring.task_runs | — | 5 · Risk inference duration | Use for capacity planning. | VERIFIED-PANEL |
| `msig_llm_requests_total` | counter · requests | mode, status | LLM diagnosis requests by mode (REAL_API / OFFLINE_MOCK / OFFLINE_MOCK_FALLBACK) and validation status. | LLM interaction log — see exporter.py | — | 5 · LLM requests (real / mock), by mode | A rising FALLBACK count means the API is unavailable. | VERIFIED-VALUE (REAL_API 5, OFFLINE_MOCK 8, FALLBACK 2; all VALID) |
| `msig_llm_last_duration_seconds` | gauge · s | mode | Latency of the latest LLM call. | see exporter.py | — | 5 · Last LLM latency | Scenario D: 50.96 s. | VERIFIED-PANEL |
| `msig_incidents` | gauge · incidents | status, severity | Incidents by status and severity. | monitoring.incidents | `sum(status=~"OPEN\|IN_REVIEW", severity="CRITICAL") > 0` → **OpenCriticalIncident** (warning) | 5 · Open/in-review incidents; Incidents by status/severity | Many open incidents means a closure backlog. | VERIFIED-VALUE (open 15) · ALERT-FIRED (firing at verification) |
| `msig_human_reviews` | gauge · items | status, item_type | Governance review queue. | governance.human_review | — | 5 · Human reviews pending; Human review queue | 35 pending at capture. | VERIFIED-PANEL |
| `msig_alerts_firing` | gauge · alerts | alert, severity | Application alerts in `monitoring.alerts` with status FIRING. | monitoring.alerts | — | (catalog) | These differ from Prometheus alert states. | EXPORTED |

## 7. Recording rules (`recording_rules.yml`)

| Rule | Expression | Used by |
|---|---|---|
| `msig:pipeline_runs:success_ratio` | `sum(msig_pipeline_runs_total{status="SUCCESS"}) / clamp_min(sum(msig_pipeline_runs_total), 1)` | 1 · Success ratio (all runs). Evidence: 0.698. The value includes deliberate test failures. |
| `msig:task_failures:increase1h` | `sum by (task)(increase(msig_task_failures_total[1h]))` | analysis |
| `msig:hours_since_last_success` | `(time() - msig_pipeline_last_success_timestamp_seconds) / 3600` | 1 · Hours since last success |
| `msig:batch_duplicate_rate` | `msig_batch_metric{metric="duplicate_rate"}` | HighDuplicateRate |

## 8. Ownership and actions (training assumption)

The rule file does not store owners. Owners and first actions come from `16_Technical_Documentation/runbook_incidents.md`. The escalation chain is: on-call data engineer → data/feed owner → governance reviewer.

| Category | First owner | Standard action |
|---|---|---|
| Execution / freshness | On-call data engineer | Check `monitoring.task_runs` and the JSON logs, fix the cause, run a new run. **Never commit the watermark manually.** |
| Volume / quality | Data / feed owner | Check the quarantine and DQ report, then confirm the source behaviour. |
| Reconciliation | On-call data engineer | Hold the watermark and compare the counts. |
| AI / incidents | Governance reviewer | Review the LLM hypothesis and record the decision in `governance.human_review`. |
| Monitoring health | On-call data engineer | Restore exporter/DB connectivity before trusting the other panels. |
