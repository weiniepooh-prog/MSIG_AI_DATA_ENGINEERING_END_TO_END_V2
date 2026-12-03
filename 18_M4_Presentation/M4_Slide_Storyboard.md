# M4 — Pipeline Reliability · Slide Storyboard

Deck: `M4_Pipeline_Reliability_MSIG.pptx` · 38 slides · 16:9 · planned delivery 135 minutes (incl. 32-minute guided practice).
Storyline: Business Impact → Pipeline Failure → Define Reliability → What to Monitor → Generate Metrics → Collect & Store → Visualize → Detect → Alert → Prevent → Recover → Improve.
Capabilities: MONITOR · DETECT · ALERT · PREVENT · RECOVER (+ continuous improvement). Official syllabus: monitoring · alerting · incident prevention. Official output: **Monitoring Dashboard Concept**.

Teaching order enforced: business impact before tools · metrics before Prometheus · Prometheus before Grafana · monitoring before alerting · AI last.

Status legend: **CORE** = must teach · **OPTIONAL_REFERENCE** = 0 live minutes (slide 38).
Content-status badges on slides: IMPLEMENTED / EXECUTED (project evidence) · PARTIAL · CONCEPT ONLY · ILLUSTRATIVE (invented numbers for teaching).

| # | Title | Section | Status | Min |
|---|---|---|---|---|
| 1 | M4 — Pipeline Reliability | Introduction | CORE | 0,5 |
| 2 | How do we keep a pipeline reliable — and prove it? | Introduction | CORE | 1 |
| 3 | Trustworthy data is not enough — it must arrive reliably | A. Business Context | CORE | 1,5 |
| 4 | Insurance scenario: the morning claims mart is stale | A. Business Context | CORE | 2 |
| 5 | Reliability = expected data, on time, within requirements | B. Reliability Fundamentals | CORE | 1,5 |
| 6 | Five failure categories — and each needs a different response | B. Reliability Fundamentals | CORE | 1,5 |
| 7 | SLI, SLO, SLA — measure, target, commit | B. Reliability Fundamentals | CORE | 2 |
| 8 | Monitoring tracks the known; observability explains the unknown | C. Monitoring & Observability | CORE | 3 |
| 9 | Metrics, logs and traces answer different questions | C. Monitoring & Observability | CORE | 3,5 |
| 10 | Infrastructure monitoring, pipeline monitoring, data observability | C. Monitoring & Observability | CORE | 3,5 |
| 11 | Start from requirements; monitor numbers about the data | D. What to Monitor | CORE | 4 |
| 12 | Six metric categories — mapped to the 31 exported metric families | D. What to Monitor | CORE | 4 |
| 13 | A metric needs a definition — reconciliation as the worked example | D. What to Monitor | CORE | 3,5 |
| 14 | Monitoring checkpoints at task level and pipeline level | D. What to Monitor | CORE | 3,5 |
| 15 | Time-series data: the history that makes trends visible | E. Time Series & Prometheus | CORE | 3,5 |
| 16 | How pipeline metrics reach Prometheus: a persistent exporter | E. Time Series & Prometheus | CORE | 4 |
| 17 | Metric anatomy, metric types and the cardinality rule | E. Time Series & Prometheus | CORE | 4 |
| 18 | Prometheus in the project: scrape, store, query, evaluate | E. Time Series & Prometheus | CORE | 3,5 |
| 19 | Tool roles: orchestrate, process, store, collect, visualise | F. Grafana & Dashboards | CORE | 2,5 |
| 20 | From query to panel to dashboard — choose the right visual | F. Grafana & Dashboards | CORE | 2,5 |
| 21 | Five implemented dashboards answer five operational questions | F. Grafana & Dashboards | CORE | 2 |
| 22 | Reading the actual Pipeline Overview and Freshness dashboards | F. Grafana & Dashboards | CORE | 3 |
| 23 | Monitoring observes, alerting calls someone: rule anatomy | G. Alerting | CORE | 3 |
| 24 | Six kinds of alert conditions — all present in the project | G. Alerting | CORE | 2,5 |
| 25 | Alert lifecycle — and what is (not) deployed for notification | G. Alerting | CORE | 2,5 |
| 26 | Alert fatigue, routing and escalation | G. Alerting | CORE | 2 |
| 27 | From reactive to proactive: watch leading indicators | H. Incident Prevention & Recovery | CORE | 2,5 |
| 28 | Preventive engineering controls built into the project | H. Incident Prevention & Recovery | CORE | 2 |
| 29 | Retry only what is retryable — and make reruns idempotent | H. Incident Prevention & Recovery | CORE | 3 |
| 30 | Failure, preserved watermark, safe rerun — proven in scenario D | H. Incident Prevention & Recovery | CORE | 3 |
| 31 | Dependencies isolate failures — the final status must tell the truth | H. Incident Prevention & Recovery | CORE | 2 |
| 32 | Incident lifecycle, root cause analysis and safe recovery | H. Incident Prevention & Recovery | CORE | 2,5 |
| 33 | AI helps detect and investigate; controls remain essential | I. AI for Reliability | CORE | 5 |
| 34 | Integrated observability architecture and tested scenarios | K. Integrated Case | CORE | 3 |
| 35 | Guided practice (32 minutes): query, alert, fail, recover | L. Guided Practice | CORE | 32 |
| 36 | Monitoring Dashboard Concept: questions, metrics, layout, alerts | M. Monitoring Dashboard Concept | CORE | 4 |
| 37 | Monitor. Detect. Alert. Prevent. Recover. | N. Summary | CORE | 6 |
| 38 | References | References | OPTIONAL_REFERENCE | 0 |
| | **Total** | | | **135** |

---

## Slide 1 — M4 — Pipeline Reliability

- **Section:** Introduction · **Status:** CORE · **Estimated duration:** 0,5 min
- **Learning objective:** Open M4 and connect it to M3.
- **Key content:** Title, Day 1 14.45–17.00 (135 min), synthetic disclaimer, motif MONITOR · DETECT · ALERT · PREVENT · RECOVER.
- **Visual concept:** Dark cover with five stacked capability blocks.
- **Citation / evidence:** —
- **Transition:** From the title to the central question and the plan.

## Slide 2 — How do we keep a pipeline reliable — and prove it?

- **Section:** Introduction · **Status:** CORE · **Estimated duration:** 1 min
- **Learning objective:** Show the central question, the five capabilities, the storyline and the time plan.
- **Key content:** Central question; five capabilities MONITOR → DETECT → ALERT → PREVENT → RECOVER + continuous improvement; storyline Business impact → … → Improve reliability; official output Monitoring Dashboard Concept; 135-minute bar with 35-minute guided practice.
- **Visual concept:** Capability ring, storyline strip, time bar.
- **Citation / evidence:** Official M4 syllabus (MSIG × MAXY): monitoring; alerting; incident prevention
- **Transition:** Start with the difference between data quality and reliability.

## Slide 3 — Trustworthy data is not enough — it must arrive reliably

- **Section:** A. Business Context · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Separate data quality (M3) from pipeline reliability (M4) and show why both are needed.
- **Key content:** Data quality: is the data trustworthy? Pipeline reliability: is the process delivering trustworthy data consistently and on time? Three cases: (1) run succeeds but publishes wrong data; (2) data valid but delivered too late; (3) pipeline fails although source data is correct (project: scenario D, warehouse_publish failed with permission denied while the quality gate passed).
- **Visual concept:** Two pillars (M3 / M4) + three case cards.
- **Citation / evidence:** Project: 15_Execution_Evidence/11_scenarios/scenario_D.json
- **Transition:** What does a failure look like for the business?

## Slide 4 — Insurance scenario: the morning claims mart is stale

- **Section:** A. Business Context · **Status:** CORE · **Estimated duration:** 2 min
- **Learning objective:** Show a realistic failure chain, its business impact and the seven reliability questions.
- **Key content:** Illustrative chain: source DB temporarily unavailable → extraction fails → staging incomplete → warehouse not updated → claims dashboard shows yesterday's data. Impact: delayed claims reporting, wrong management decisions, incomplete financial reconciliation, more investigation work, missed deadlines. Seven questions: healthy? failed? which task? complete? who is notified? prevent recurrence? recover without duplicates or gaps? Project evidence: a fatal publish failure left fact_claim unchanged (17,069 rows before and after) and the watermark unmoved.
- **Visual concept:** Five-step failure chain with a stale-dashboard tile; question grid mapped to Monitor/Detect/Alert/Prevent/Recover.
- **Citation / evidence:** Illustrative scenario; project evidence: 15_Execution_Evidence/11_scenarios/scenario_D.json
- **Transition:** What exactly does 'reliable' mean?

## Slide 5 — Reliability = expected data, on time, within requirements

- **Section:** B. Reliability Fundamentals · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Define pipeline reliability and distinguish availability, resilience, recoverability and fault tolerance.
- **Key content:** Definition: ability to consistently deliver expected outputs within defined operational and quality requirements. Dimensions: availability, successful execution, timeliness, completeness, correctness, recoverability, consistency, predictability. Related terms: availability (can run), reliability (delivers correctly and on time), resilience (absorbs disruption), recoverability (returns to a correct state), fault tolerance (continues despite a fault). Example: available but repeatedly failing; transient failure recovered by retry without missing the deadline (scenario D attempt 1 RETRY → attempt 2 SUCCESS).
- **Visual concept:** Eight-dimension wheel + five-term comparison table with one-line examples.
- **Citation / evidence:** Beyer et al. (2016) Site Reliability Engineering; project: scenario_D.json
- **Transition:** Why do pipelines fail?

## Slide 6 — Five failure categories — and each needs a different response

- **Section:** B. Reliability Fundamentals · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Classify failure causes with project examples and the response they need.
- **Key content:** Source (DB unavailable, timeout, wrong credentials, schema change), processing (SQL error, exception, type error, wrong logic, resources), data quality (missing, duplicates, invalid refs, incomplete batch, gate FAIL), infrastructure (memory, CPU, disk, network, service down), dependency (upstream task, missing model artefact, external service, configuration). Project examples: transient extract error → retry; missing column → schema_validation breaking, no retry; gate FAIL → BLOCKED (scenario B); permission denied on publish → FAILED (scenario D); exporter cannot read DB → ExporterDatabaseDown; no active model → inference ran with statistical detector only (NO_ACTIVE_MODEL).
- **Visual concept:** Five category columns with project example and response chip (retry / block / escalate).
- **Citation / evidence:** Project: msig_de/runtime.py (_is_transient), msig_de/pipeline.py, scenario_B.json, scenario_D.json, 13_Infrastructure/prometheus/alert_rules.yml
- **Transition:** To manage reliability we must measure it: SLI, SLO, SLA.

## Slide 7 — SLI, SLO, SLA — measure, target, commit

- **Section:** B. Reliability Fundamentals · **Status:** CORE · **Estimated duration:** 2 min
- **Learning objective:** Define SLI, SLO, SLA and reliability indicators including MTTD and MTTR.
- **Key content:** SLI = measurable indicator (illustrative: % of daily runs publishing complete data before 08.00). SLO = internal target for an SLI (illustrative: ≥ 99% over a quarter). SLA = formal commitment with consequences. Indicators: success rate, freshness, latency, task duration, completeness, error rate, retry rate, incident frequency, recovery duration. MTTD = mean(detection time − start of failure); MTTR = mean(restore time − detection or start), definition must be agreed. Project thresholds (training config, not MSIG commitments): duration_sla_seconds 300; freshness_sla_hours 26. MTTD/MTTR not computed in the project (concept).
- **Visual concept:** SLI→SLO→SLA ladder; illustrative 10-day bar chart of publish time vs 08.00 deadline; MTTD/MTTR timeline.
- **Citation / evidence:** Beyer et al. (2016) SRE, ch. 4 Service Level Objectives; Beyer et al. (2018) The Site Reliability Workbook, ch. 2; project: config.yaml › pipeline
- **Transition:** How do we observe all this? Monitoring and observability.

## Slide 8 — Monitoring tracks the known; observability explains the unknown

- **Section:** C. Monitoring & Observability · **Status:** CORE · **Estimated duration:** 3 min
- **Learning objective:** Define monitoring and observability and show the reliability feedback loop.
- **Key content:** Monitoring: systematic collection and evaluation of information on predefined conditions (is it running, did it succeed, how long, how much, complete, current, any validation failed). Periodic / continuous / event-driven. Observability: ability to understand internal state from outputs and telemetry, including unexpected conditions. Dashboards help but do not guarantee observability. Feedback loop: Execution → Telemetry → Monitoring → Detection → Alerting → Investigation → Recovery → Improvement. Actionable information beats many metrics.
- **Visual concept:** Two-column comparison + circular feedback loop with eight stages.
- **Citation / evidence:** Beyer et al. (2018) SRE Workbook, ch. 4 Monitoring; OpenTelemetry docs — Signals
- **Transition:** What evidence do we have? Metrics, logs and traces.

## Slide 9 — Metrics, logs and traces answer different questions

- **Section:** C. Monitoring & Observability · **Status:** CORE · **Estimated duration:** 3,5 min
- **Learning objective:** Compare the three telemetry types and show what the project actually implements.
- **Key content:** Metrics: numbers over time (duration, record count, error count, missing rate) → project: monitoring.metrics + exporter → Prometheus. Logs: detailed event records (task started, SQL failed, DB timeout, rule failed) → project: JSON lines (timestamp, severity, run_id, task_id, stage, status, message), sanitized, in 13_Infrastructure/runtime/logs/*.jsonl. Traces: path of a request across components → NOT implemented (no OpenTelemetry/tracing); investigation uses run_id correlation, monitoring.task_runs attempts and Airflow task dependencies. Example: metric 'task failures +1' · log 'permission denied for warehouse.fact_claim' · incident record 'publish failed, requires review'.
- **Visual concept:** Three columns (question answered, example, project store, status badge) + one actual sanitized log line.
- **Citation / evidence:** OpenTelemetry docs — Signals; project: msig_de/logging_utils.py, msig_de/runtime.py, 15_Execution_Evidence/04_fundamentals/step04_full_load.log
- **Transition:** Infrastructure, pipeline and data: three layers of monitoring.

## Slide 10 — Infrastructure monitoring, pipeline monitoring, data observability

- **Section:** C. Monitoring & Observability · **Status:** CORE · **Estimated duration:** 3,5 min
- **Learning objective:** Show the three monitoring layers and what the project covers in each.
- **Key content:** Infrastructure: CPU, memory, disk, network, service health → project: only exporter/DB health (msig_exporter_db_up, Prometheus target up); no host exporter (concept). Pipeline: job/task status, duration, throughput, retries, failures → msig_pipeline_last_run_success, msig_task_last_duration_seconds, msig_task_retries_total, msig_task_failures_total. Data observability: freshness, volume, schema, distribution, quality, lineage → msig_watermark_source_lag_seconds, msig_batch_metric, msig_dq_failed_rows_last_run, msig_anomaly_latest_flag; lineage not implemented. CPU normal yet data incomplete; run SUCCESS yet warehouse stale.
- **Visual concept:** Three stacked layers with project metric chips and coverage badges (implemented / partial / concept).
- **Citation / evidence:** Project: msig_de/exporter.py; 16_Technical_Documentation/reliability_and_observability.md
- **Transition:** Before any tool: what should we monitor?

## Slide 11 — Start from requirements; monitor numbers about the data

- **Section:** D. What to Monitor · **Status:** CORE · **Estimated duration:** 4 min
- **Learning objective:** Derive monitoring requirements from business questions and separate raw data, operational metadata and metrics.
- **Key content:** Requirement questions: what must arrive, when, how much, which quality, how long, which failures are critical, who investigates. Raw business data: claim_id, policy_id, claimed_amount, claim_status, customer data, submission_date (stays in source/warehouse). Operational metadata: run_id, task attempt, status, error message (monitoring.pipeline_runs, task_runs). Monitoring metrics: claims processed, missing rate, duplicates, duration, freshness, validation failures, status (monitoring.metrics, batch_metrics → Prometheus). Metric ≠ event ≠ incident record ≠ validation report.
- **Visual concept:** Requirement funnel → three columns (raw data / operational metadata / monitoring metric) with real column names; four-type strip (metric, log, incident record, validation report).
- **Citation / evidence:** Project: 03_Database_Setup/sql/05_monitoring_tables.sql; msig_de/exporter.py
- **Transition:** Which metric categories do we need?

## Slide 12 — Six metric categories — mapped to the 31 exported metric families

- **Section:** D. What to Monitor · **Status:** CORE · **Estimated duration:** 4 min
- **Learning objective:** Organise metrics into categories using actual project metric names.
- **Key content:** Execution: msig_pipeline_last_run_success, msig_pipeline_runs_total{status}, msig_pipeline_last_run_duration_seconds, msig_task_last_duration_seconds, msig_task_retries_total, msig_task_failures_total. Volume: msig_run_metric{metric=rows_extracted_total|rows_published_total|rows_quarantined_total|duplicates_removed_total}, msig_batch_metric{metric=claim_count}. Quality: msig_run_metric{quality_score}, msig_dq_failed_rows_last_run, msig_table_completeness_ratio, msig_quarantine_records, msig_quality_gate_last_decision. Freshness: msig_watermark_age_seconds, msig_watermark_source_lag_seconds, msig_pipeline_last_success_timestamp_seconds. Infrastructure/health: msig_exporter_db_up, msig_exporter_scrape_errors_total, msig_exporter_scrape_duration_seconds. AI operations: msig_anomaly_latest_score/flag, msig_anomalies_pending_review, msig_inference_last_duration_seconds, msig_llm_requests_total, msig_llm_last_duration_seconds, msig_risk_category_claims_last_run. Plus incidents/reviews/alerts gauges. Evidence: 31 families, 0 high-cardinality labels.
- **Visual concept:** Six category cards with actual metric names.
- **Citation / evidence:** Project: msig_de/exporter.py; 15_Execution_Evidence/07_reliability/observability_verification.json
- **Transition:** Every metric needs a definition — and reconciliation is the key one.

## Slide 13 — A metric needs a definition — reconciliation as the worked example

- **Section:** D. What to Monitor · **Status:** CORE · **Estimated duration:** 3,5 min
- **Learning objective:** Show the fields of a metric definition and a reconciliation calculation.
- **Key content:** Definition fields: name, purpose, calculation, unit, source, frequency, expected behaviour, threshold/SLO, owner, action. Illustrative: extracted 100,000; loaded 98,000; rejected 2,000 → 98,000 + 2,000 = 100,000 → difference 0. Project rule: extracted = quarantined + deduplicated + published. Actual V1 claims: 17,191 = 374 + 151 + 16,666 → difference 0 → PASS (msig_reconciliation_last_status = 1). Rejected/quarantined records must be included per pipeline policy.
- **Visual concept:** Metric definition card (msig_reconciliation_last_status) + two stacked-bar reconciliation visuals (illustrative and actual).
- **Citation / evidence:** Project: msig_de/warehouse.py (reconcile) via pipeline.py; 15_Execution_Evidence/04_fundamentals/step04_full_load_stdout.json
- **Transition:** Where do we measure? Monitoring checkpoints.

## Slide 14 — Monitoring checkpoints at task level and pipeline level

- **Section:** D. What to Monitor · **Status:** CORE · **Estimated duration:** 3,5 min
- **Learning objective:** Place metrics along the actual 19-task pipeline.
- **Key content:** Source → Extraction → Staging → Transformation → Validation → AI inference → Warehouse → Data mart. After extraction: source_availability (source_freshness_hours), rows extracted, task duration, watermark_pending. After staging: rows loaded, load duration. After transformation: duration, failures. After validation: dq_results, quarantine, gate decision, batch_metrics. After AI inference: anomaly_results, inference duration. After publication: reconciliation, rows published, watermark commit, end-to-end duration, update_metrics (quality_score, watermark_lag_hours). Every task: monitoring.task_runs (attempt, status, duration, rows_in/out, sanitized error).
- **Visual concept:** Pipeline strip with checkpoint pins and metric chips; task-level vs pipeline-level band.
- **Citation / evidence:** Project: msig_de/pipeline.py (MAIN_TASKS, t_update_metrics); msig_de/runtime.py (run_task)
- **Transition:** Now the mechanism: time-series data and Prometheus.

## Slide 15 — Time-series data: the history that makes trends visible

- **Section:** E. Time Series & Prometheus · **Status:** CORE · **Estimated duration:** 3,5 min
- **Learning objective:** Explain time-series data and why a TSDB complements the operational database.
- **Key content:** Time series = measurements with timestamps. Illustrative: Day 1 10 min / 100,000 / 0.5%; Day 2 12 / 102,000 / 0.6%; Day 3 15 / 98,000 / 0.4%; Day 4 25 / 101,000 / 0.7%. History shows trends, variability, spikes, drops, gradual degradation. Operational DB (customers, policies, payments, claims) vs time-series DB (durations, counts, errors, freshness). Prometheus does not replace the warehouse or the monitoring schema; it is numeric, not a transaction store, not a log store, not for 100% accuracy (billing).
- **Visual concept:** Native line chart of illustrative duration + table; two-column OLTP vs TSDB comparison with limitations strip.
- **Citation / evidence:** Prometheus docs — Overview
- **Transition:** How do pipeline metrics actually reach Prometheus?

## Slide 16 — How pipeline metrics reach Prometheus: a persistent exporter

- **Section:** E. Time Series & Prometheus · **Status:** CORE · **Estimated duration:** 4 min
- **Learning objective:** Explain the actual metrics path and why short-lived tasks cannot be scraped.
- **Key content:** 1 Python task (or Airflow BashOperator → Python) executes. 2 run_task / update_metrics write to PostgreSQL monitoring.* (task_runs, metrics, batch_metrics, dq_results, reconciliation, watermarks, anomaly_results, incidents). 3 Long-running exporter (python -m msig_de.exporter, 127.0.0.1:9108/metrics, role msig_monitoring_viewer) reads the latest state on every scrape. 4 Prometheus scrapes every 15 s (job msig_pipeline_exporter). 5 Prometheus stores samples and evaluates rules. 6 Grafana queries Prometheus (and PostgreSQL for detail tables). A finished task cannot be scraped (pull model). Pushgateway: alternative for service-level batch jobs, but never forgets series and loses 'up' — not used here.
- **Visual concept:** Six-step left-to-right flow with a 'short-lived task ✗ scrape' callout and a Pushgateway side note.
- **Citation / evidence:** Prometheus docs — Overview; When to use the Pushgateway; project: msig_de/exporter.py; 13_Infrastructure/prometheus/prometheus.yml
- **Transition:** What does one metric look like inside Prometheus?

## Slide 17 — Metric anatomy, metric types and the cardinality rule

- **Section:** E. Time Series & Prometheus · **Status:** CORE · **Estimated duration:** 4 min
- **Learning objective:** Explain metric name, labels, value, timestamp; counter, gauge, histogram, summary; high cardinality.
- **Key content:** Actual: msig_pipeline_last_run_duration_seconds{pipeline="claims_ai_pipeline"} → name, label, label value, value (seconds), timestamp added at scrape. Labels create separate series. Counter (only up, resets on restart): msig_pipeline_runs_total, msig_task_failures_total, msig_task_retries_total, msig_llm_requests_total. Gauge (up and down): last-run success, durations, watermark lag, batch metrics, incidents. Histogram / summary: distributions and quantiles — not used in the project (concept). Cardinality: each label combination = one series; never claim/customer/policy IDs or run_id as labels; project test checks bounded labels.
- **Visual concept:** Annotated metric line; three metric-type cards with mini sketches; cardinality explosion illustration.
- **Citation / evidence:** Prometheus docs — Metric types; Metric and label naming; project: 14_Testing/tests/test_integration_pipeline.py::test_exporter_metrics_have_bounded_labels
- **Transition:** How Prometheus is configured and queried in the project.

## Slide 18 — Prometheus in the project: scrape, store, query, evaluate

- **Section:** E. Time Series & Prometheus · **Status:** CORE · **Estimated duration:** 3,5 min
- **Learning objective:** Show the actual architecture, configuration, rules and basic PromQL.
- **Key content:** prometheus.yml: scrape_interval 15s, evaluation_interval 15s, jobs msig_pipeline_exporter (localhost:9108) and prometheus; rule files recording_rules.yml (4), alert_rules.yml (10), praktikum_rules.yml (lab). Recording: msig:pipeline_runs:success_ratio, msig:task_failures:increase1h, msig:hours_since_last_success, msig:batch_duplicate_rate. No Alertmanager. PromQL: select msig_batch_metric{metric="claim_count"}; filter by label; aggregate sum by (status)(msig_pipeline_runs_total); counter rate increase(msig_task_retries_total[1h]) — rate/increase for counters only; threshold msig_watermark_source_lag_seconds > 93600. Evidence: 2/2 targets UP, 14/14 rules healthy (Prometheus 3.16 native).
- **Visual concept:** Architecture diagram + actual screenshots (targets, query) + PromQL cards.
- **Citation / evidence:** Prometheus docs — Overview; Understanding metric types (rate on counters); project: 13_Infrastructure/prometheus/*.yml; 15_Execution_Evidence/screenshots/prometheus_targets.png, prometheus_query.png
- **Transition:** Prometheus stores and evaluates. Grafana presents. What is the difference?

## Slide 19 — Tool roles: orchestrate, process, store, collect, visualise

- **Section:** F. Grafana & Dashboards · **Status:** CORE · **Estimated duration:** 2,5 min
- **Learning objective:** Distinguish Prometheus from Grafana and place every tool's responsibility.
- **Key content:** Prometheus: collects, stores, queries numeric time series; evaluates rules; basic UI. Grafana: queries and visualizes connected data sources; dashboards; also alerting. Comparison: purpose, collection, storage, query, visualization, alerting, data sources. Roles: Airflow orchestrates (DAG msig_04_main_ai_pipeline); Python/SQL process and calculate metrics; PostgreSQL monitoring schema stores run history, reconciliation, incidents; Prometheus stores metrics; Grafana presents (data sources Prometheus + MonitoringDB). Analogy and its limits.
- **Visual concept:** Comparison table + five role tiles.
- **Citation / evidence:** Prometheus docs — Overview; Grafana docs — Dashboards overview, Alerting fundamentals; project: 13_Infrastructure/grafana/provisioning/datasources/datasources.yml
- **Transition:** How does a query become a panel?

## Slide 20 — From query to panel to dashboard — choose the right visual

- **Section:** F. Grafana & Dashboards · **Status:** CORE · **Estimated duration:** 2,5 min
- **Learning objective:** Explain data source → query → panel → dashboard, and visualization choice.
- **Key content:** Data source (provisioned: Prometheus uid prometheus; MonitoringDB uid monitoringdb, read-only login) → query (PromQL or SQL) → panel (visualization + unit + thresholds) → dashboard (time range, refresh 30s). Actual panel: 'Last run success' = stat, msig_pipeline_last_run_success{pipeline="claims_ai_pipeline"}, thresholds red <1, green ≥1. Visualization choice: stat (latest status), time series (duration, volume over time), bar gauge (per task/table), table (run history, incidents), state timeline (status changes — not used in project).
- **Visual concept:** Four-step flow with an annotated panel JSON excerpt; visualization choice grid.
- **Citation / evidence:** Grafana docs — Dashboards overview; project: 13_Infrastructure/grafana/dashboards/01_pipeline_overview.json; build_dashboards.py
- **Transition:** The five dashboards in the project and how to design one.

## Slide 21 — Five implemented dashboards answer five operational questions

- **Section:** F. Grafana & Dashboards · **Status:** CORE · **Estimated duration:** 2 min
- **Learning objective:** Present the actual dashboards and dashboard design principles.
- **Key content:** 1 Pipeline Overview (msig-pipeline-overview): healthy? last success? duration? 9 panels. 2 Data Quality (msig-data-quality): quality score, quarantine, gate FAIL, completeness, failed rows. 3 Anomaly Detection (msig-anomalies): volume vs baseline, IF score, flags, investigation queue. 4 Freshness & Reliability (msig-freshness-reliability): reconciliation, retries/failures, watermark lag/age. 5 AI & Incident Monitoring (msig-ai-incidents): LLM requests by mode, latency, incidents, human reviews. Principles: hierarchy (status first), units, meaningful time ranges, history, thresholds visible, drill-down to PostgreSQL tables, actionable. Evidence: 49 panels (40 Prometheus + 9 PostgreSQL); all 40 Prometheus panels returned data.
- **Visual concept:** Five dashboard thumbnails (actual screenshots) with the question each answers; principle checklist.
- **Citation / evidence:** Project: 13_Infrastructure/grafana/dashboards/*.json; 15_Execution_Evidence/screenshots/grafana_0*.png; observability_verification.json
- **Transition:** Let us read one dashboard properly.

## Slide 22 — Reading the actual Pipeline Overview and Freshness dashboards

- **Section:** F. Grafana & Dashboards · **Status:** CORE · **Estimated duration:** 3 min
- **Learning objective:** Interpret real panels: normal, abnormal, action — and spot design weaknesses.
- **Key content:** Screenshot (capture time): Last run success 1; success ratio 69.4% (all runs incl. test scenarios); last run duration 1.25 s; hours since last success 0.05; runs in progress 1; duration SLA violated 0; runs by final status (counter, rising); task duration bars; run history table (PostgreSQL). Freshness: reconciliation 1; retries 2; failures 9 (warehouse_publish 6, reconciliation 2, transform 1); watermark lag 0 s; time since commit 3.78 min shown in red although healthy (no threshold configured — design issue). Abnormal: success = 0, hours since success rising, lag > 26 h, reconciliation 0.
- **Visual concept:** Two cropped screenshots with numbered callouts and a normal / abnormal / action table.
- **Citation / evidence:** Project: 15_Execution_Evidence/screenshots/grafana_01_pipeline_overview.png, grafana_04_freshness_reliability.png
- **Transition:** Dashboards need someone watching. Alerts do not.

## Slide 23 — Monitoring observes, alerting calls someone: rule anatomy

- **Section:** G. Alerting · **Status:** CORE · **Estimated duration:** 3 min
- **Learning objective:** Distinguish monitoring and alerting and break down an alert rule.
- **Key content:** Monitoring records behaviour; alerting notifies when a defined condition needs attention — nobody should stare at dashboards. Rule anatomy: metric, condition, threshold, evaluation interval, evaluation duration (for), severity, destination, owner, investigation instructions. Actual: alert PipelineRunFailed · expr msig_pipeline_last_run_success == 0 · severity critical · annotation summary + runbook 16_Technical_Documentation/runbook_incidents.md · evaluation every 15 s · no 'for' · no receiver configured. Lab example: StaleWarehouseData · msig_watermark_age_seconds > 26 * 3600 · for: 10m · warning.
- **Visual concept:** Rule card with labelled parts (present / missing) + lab rule card.
- **Citation / evidence:** Prometheus docs — Alerting rules; project: 13_Infrastructure/prometheus/alert_rules.yml; 17_Praktikum/M4_Pipeline_Reliability/LAB.md
- **Transition:** Which kinds of conditions do we alert on?

## Slide 24 — Six kinds of alert conditions — all present in the project

- **Section:** G. Alerting · **Status:** CORE · **Estimated duration:** 2,5 min
- **Learning objective:** Map alert types to the 10 actual rules and compare static vs dynamic thresholds.
- **Key content:** Failure: PipelineRunFailed, ReconciliationFailed. Threshold: PipelineDurationSLAViolated (> 300 s), HighDuplicateRate (> 0.1). Freshness: FreshnessLag (> 93,600 s = 26 h). Anomaly: AbnormalBatchVolume (robust_seasonal or isolation_forest flag = 1). Missing metric / data: ExporterDatabaseDown (db_up == 0 or absent, for 1m), MissingClaimBatch (claim_count == 0). Quality: QualityGateFailed. Plus OpenCriticalIncident. Static vs dynamic (M3): normal 10–15 min, today 40 min (illustrative) — a fixed threshold catches it; a historical model may catch unusual combinations. AI is not required for simple thresholds.
- **Visual concept:** Six-type grid with rule names, expressions and severities; static vs dynamic mini illustration.
- **Citation / evidence:** Project: 13_Infrastructure/prometheus/alert_rules.yml; 16_Technical_Documentation/reliability_and_observability.md §4
- **Transition:** What happens after a condition becomes true?

## Slide 25 — Alert lifecycle — and what is (not) deployed for notification

- **Section:** G. Alerting · **Status:** CORE · **Estimated duration:** 2,5 min
- **Learning objective:** Explain alert states, notification and acknowledgment, and the project's alerting approach.
- **Key content:** Lifecycle: Normal → condition detected → Pending (if 'for') → Firing → Notification → Acknowledgment → Investigation → Resolved. Prometheus states: inactive / pending / firing. Evaluation state ≠ notification delivery ≠ human acknowledgment ≠ incident resolution. Prometheus evaluates rules and can send to Alertmanager (grouping, routing, deduplication, inhibition, silences). Grafana Alerting: rules, contact points, notification policies, grouping, silences. Project: no Alertmanager, no Grafana alert rules, no external channels; alerts visible in Prometheus /alerts and API; application alerts in monitoring.alerts; local notification files (LOCAL_FILE). Evidence: QualityGateFailed, AbnormalBatchVolume, PipelineRunFailed, OpenCriticalIncident actually fired.
- **Visual concept:** State-machine strip + actual Prometheus Alerts screenshot (FIRING 1 / INACTIVE 9) + deployed vs not-deployed table.
- **Citation / evidence:** Prometheus docs — Alerting rules; Grafana docs — Alerting fundamentals (v13.3); project: alert_rules.yml; 15_Execution_Evidence/07_reliability/alert_firing_history.json; screenshots/prometheus_alerts.png
- **Transition:** Too many alerts are as dangerous as too few.

## Slide 26 — Alert fatigue, routing and escalation

- **Section:** G. Alerting · **Status:** CORE · **Estimated duration:** 2 min
- **Learning objective:** Explain alert fatigue and controls; show notification and escalation path.
- **Key content:** Causes: duplicates, temporary fluctuations, poor thresholds, missing severity, unclear owner, alerts without action, repeated notifications. Controls: evaluation windows ('for'), grouping, deduplication, severity routing, suppression/silences, maintenance windows, threshold review. Project signal: 61 anomalies pending review on the Anomaly dashboard (capture time) — a review backlog is an early fatigue warning. Channels (concept): email, Teams, Slack, incident platform. Escalation (runbook): on-call data engineer → data/feed owner → governance reviewer (release/waiver decision recorded in governance.human_review).
- **Visual concept:** Noise funnel (many signals → few actionable alerts) + escalation ladder.
- **Citation / evidence:** Beyer et al. (2018) SRE Workbook, ch. 5 Alerting on SLOs; project: 16_Technical_Documentation/runbook_incidents.md; screenshots/grafana_03_anomalies.png
- **Transition:** Alerts react. Can we act earlier? Incident prevention.

## Slide 27 — From reactive to proactive: watch leading indicators

- **Section:** H. Incident Prevention & Recovery · **Status:** CORE · **Estimated duration:** 2,5 min
- **Learning objective:** Distinguish reactive/proactive operations and leading/lagging indicators.
- **Key content:** Reactive: pipeline fails, alert fires, team responds. Proactive: duration creeps up for days; team investigates before the deadline is missed. Lagging: failed run, missed SLO, incomplete publication. Leading: increasing duration, watermark lag, retry frequency, memory use, declining quality. Illustrative chart: duration rising from 10 to 24 minutes over 14 days against a 30-minute limit. Prevention reduces risk; it cannot guarantee zero failures.
- **Visual concept:** Native line chart (illustrative) with warning and limit lines; leading vs lagging two-column list.
- **Citation / evidence:** Beyer et al. (2016) SRE, ch. 6 Monitoring Distributed Systems; illustrative data
- **Transition:** Which engineering controls prevent incidents?

## Slide 28 — Preventive engineering controls built into the project

- **Section:** H. Incident Prevention & Recovery · **Status:** CORE · **Estimated duration:** 2 min
- **Learning objective:** Map preventive controls to failure, mechanism, location and limitation.
- **Key content:** Source availability check (source tables present, freshness) · schema validation (missing column breaks run) · quality gate + quarantine (CRITICAL blocks, ERROR quarantined) · timeout (SIGALRM 600 s per task; Airflow execution_timeout 10 min) · retry with exponential backoff + jitter (transient only) · dependency management (Airflow DAG, branch on gate) · idempotent staging (delete-then-insert per run_id) + UPSERT guarded by source_updated_at · atomic publish (one transaction, role msig_publisher) · watermark commit only after publish + reconciliation · reconciliation · version-controlled config (config.yaml, rules as code). Concept only: capacity planning, resource monitoring, backpressure.
- **Visual concept:** Control matrix: control · failure addressed · where · limitation · implemented/concept badge.
- **Citation / evidence:** Project: 16_Technical_Documentation/reliability_and_observability.md §1; msig_de/runtime.py; config.yaml › pipeline
- **Transition:** Retry is powerful — and dangerous without idempotency.

## Slide 29 — Retry only what is retryable — and make reruns idempotent

- **Section:** H. Incident Prevention & Recovery · **Status:** CORE · **Estimated duration:** 3 min
- **Learning objective:** Explain retry parameters, error classification and idempotency.
- **Key content:** Retryable (transient): network blip, temporary DB unavailability, timeouts, overload → project: TransientError, TaskTimeout, OperationalError, invalidated connection. Not retryable: wrong credentials, missing columns, wrong SQL logic, critical rule violations (QualityGateBlocked), persistent config errors. Project parameters: max_attempts 3, base_delay 1 s, max_delay 8 s, exponential × jitter (0.5–1.5); Airflow retries=1, retry_delay 5 s, exponential, max 30 s. Evidence: incremental_extract attempt 1 RETRY → attempt 2 SUCCESS. Idempotency: rerun without side effects — unique keys, UPSERT, transactions, batch IDs, checkpoints, dedup, reconciliation. Illustrative: 10,000 rows, failure after partial write, naive rerun inserts duplicates.
- **Visual concept:** Decision tree Failure → classify → retryable? → retry with backoff / escalate; idempotent vs non-idempotent rerun comparison.
- **Citation / evidence:** Airflow 2.10.5 docs — Tasks (retries, execution_timeout); project: msig_de/runtime.py (run_task, _is_transient); 09_Airflow_Orchestration/dags/msig_common.py; scenario_D.json
- **Transition:** The watermark decides what is processed next — keep it safe.

## Slide 30 — Failure, preserved watermark, safe rerun — proven in scenario D

- **Section:** H. Incident Prevention & Recovery · **Status:** CORE · **Estimated duration:** 3 min
- **Learning objective:** Show watermark handling across failure and recovery with actual evidence.
- **Key content:** Timeline: previous watermark → extract proposes watermark_pending → publish FAILS → watermark preserved → fix/rerun → publish + reconciliation SUCCESS → commit watermark. Actual scenario D: fatal warehouse_publish → run FAILED; watermark 2026-07-10 19:51:38+07:00 before and after; fact_claim 17,069 rows before and after (no partial publish); incident + LLM diagnosis + human review created; rerun SUCCESS; reconciliation claims 83 = 1 quarantined + 82 published (PASS). Tests: test_failed_publish_keeps_watermark_and_rerun_recovers, test_watermark_commit_refused_without_reconciliation. What if extraction succeeds but transform/publish/reconciliation fails? Watermark must not advance.
- **Visual concept:** Horizontal timeline with evidence callouts at each step.
- **Citation / evidence:** Project: 15_Execution_Evidence/11_scenarios/scenario_D.json; 14_Testing/tests/test_integration_pipeline.py; 16_Technical_Documentation/reliability_and_observability.md
- **Transition:** Dependencies decide what runs after a failure.

## Slide 31 — Dependencies isolate failures — the final status must tell the truth

- **Section:** H. Incident Prevention & Recovery · **Status:** CORE · **Estimated duration:** 2 min
- **Learning objective:** Show how the Airflow DAG blocks publication and keeps the DAG status honest.
- **Key content:** DAG msig_04_main_ai_pipeline (Airflow 2.10.5): extract → transform → [profile | great_expectations | batch_metrics → anomaly_inference] → quality_gate → gate_branch. PASS → publish path; FAIL → quarantine_batch → create_incident → llm_diagnosis → human_review → notify → mark_run_blocked. Any main task failed → trigger_rule one_failed failure path → mark_run_failed. mark_run_* exits non-zero so the DAG run is FAILED, not 'success'. Watermark commit strictly after reconciliation. Screenshot: grid of a technical-failure run.
- **Visual concept:** Simplified DAG diagram with branch + actual Airflow grid screenshot.
- **Citation / evidence:** Project: 09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py; 15_Execution_Evidence/screenshots/airflow_main_dag_graph.png; Airflow docs — Tasks
- **Transition:** When something does go wrong: incident management and safe recovery.

## Slide 32 — Incident lifecycle, root cause analysis and safe recovery

- **Section:** H. Incident Prevention & Recovery · **Status:** CORE · **Estimated duration:** 2,5 min
- **Learning objective:** Explain incident vs alert, the lifecycle, RCA levels, the recovery checklist and the incident record.
- **Key content:** Event → warning → alert → confirmed incident → root cause (not every alert is an incident). Lifecycle: Detect → Alert → Triage → Investigate → Contain → Recover → Validate → Close → Improve. RCA: symptom (dashboard stale) → immediate failure (publish did not complete) → contributing factor (upstream timeout) → possible root cause (to verify). Methods: timeline, dependency analysis, Five Whys, hypothesis testing. Recovery: failed stage, partial writes?, last checkpoint, fix, controlled rerun, record counts, financial totals, quality, freshness, update incident. Project record (monitoring.incidents): incident_id, run_id, task_id, severity, title, sanitized_evidence, status, llm_interaction_id, created_at, resolved_at; owner/business impact/preventive action not stored (concept).
- **Visual concept:** Lifecycle strip + RCA ladder + recovery checklist + incident table fields with implemented/concept marks.
- **Citation / evidence:** Beyer et al. (2018) SRE Workbook, ch. 9 Incident Response, ch. 10 Postmortem Culture; project: 03_Database_Setup/sql/05_monitoring_tables.sql; runbook_incidents.md
- **Transition:** Where does AI help — and where must it not decide?

## Slide 33 — AI helps detect and investigate; controls remain essential

- **Section:** I. AI for Reliability · **Status:** CORE · **Estimated duration:** 5 min
- **Learning objective:** Compare conventional and AI-enhanced monitoring; separate implemented from conceptual AI.
- **Key content:** Conventional: explicit metrics, fixed thresholds, deterministic rules, known failures, predefined responses. AI-enhanced: learn history, multivariate anomalies, unusual behaviour, early warning, investigation support. Implemented: batch-level data anomaly detection (robust seasonal + Isolation Forest, M3) → msig_anomaly_latest_flag → alert AbnormalBatchVolume; LLM incident diagnosis on sanitized evidence (REAL_API qwen/qwen3.8-flash in scenarios B/D, validated JSON, prompt-injection patterns neutralized), human review required, no automatic remediation. Not implemented: operational anomaly model on run durations/retries; failure prediction. Detecting unusual ≠ predicting failure ≠ estimating risk. Limits: history ≠ future, false alarms, misses, wrong hypotheses, hallucination, sensitive data.
- **Visual concept:** Two-column comparison; implemented vs conceptual pipeline (training → inference → score → alert policy); LLM input/output box with 'hypothesis' badge.
- **Citation / evidence:** Liu et al. (2008); Chandola et al. (2009); project: msig_de/anomaly_model.py, msig_de/incidents.py, scenario_D.json; PROJECT_STATUS.md
- **Transition:** Everything together: the integrated architecture and four scenarios.

## Slide 34 — Integrated observability architecture and tested scenarios

- **Section:** K. Integrated Case · **Status:** CORE · **Estimated duration:** 3 min
- **Learning objective:** Show business, orchestration, metrics, alert and investigation flows and the actual scenarios.
- **Key content:** Flows: business data (source → staging → warehouse → marts); orchestration (Airflow DAG / Python runner); metrics (task_runs/metrics → exporter → Prometheus → Grafana); alerts (rules → /alerts; monitoring.alerts → local notification); investigation (incidents → LLM diagnosis → human review). Scenarios: A normal (87 claims, 1 quarantined, 86 published, PASS); B DQ failure (gate FAIL, BLOCKED, alert QualityGateFailed); C anomaly (spike 116 vs 22, missing batch 0 vs 17; robust_seasonal flagged; run SUCCESS; alerts raised); D transient + fatal + rerun (RETRY → SUCCESS; FAILED with watermark preserved; rerun SUCCESS). Abnormal duration scenario: not executed (concept; rule PipelineDurationSLAViolated exists).
- **Visual concept:** Layered architecture with five coloured flow lines; scenario cards with detection, alert, recovery and evidence.
- **Citation / evidence:** Project: 15_Execution_Evidence/11_scenarios/scenario_A–D.json, scenario_summary.md; alert_firing_history.json
- **Transition:** Now you run it: guided practice.

## Slide 35 — Guided practice (32 minutes): query, alert, fail, recover

- **Section:** L. Guided Practice · **Status:** CORE · **Estimated duration:** 32 min
- **Learning objective:** Connect concepts to Lab M4 within the slot.
- **Key content:** 0–8 Demo 1 + Exercise M4.2: three monitoring SQL queries (success rate, top DQ rules, freshness) → jalankan_sql.py. 8–14 Exercise M4.3: alert rule StaleWarehouseData (msig_watermark_age_seconds > 26*3600, for 10m) → cek.py M4. 14–20 Demo 2–4 [full path]: observability.sh start/status, exporter /metrics (31 families), Prometheus targets + query, Grafana dashboards, load rule + reload. 20–28 Demo 5 (all): --inject fatal:warehouse_publish → FAILED, warehouse unchanged, watermark preserved, PipelineRunFailed firing [full]; rerun → SUCCESS exactly once. 28–32 Exercise M4.4 starts: m4_dashboard_konsep.md (finish as homework) + discussion. Demo 6 (AI): anomaly flags on dashboard 3.
- **Visual concept:** Timeline with who/what, commands and expected outputs; core vs full-path badges.
- **Citation / evidence:** Project: 17_Praktikum/M4_Pipeline_Reliability/LAB.md; latihan/*; 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py; 13_Infrastructure/native/observability.sh
- **Transition:** The official output: the Monitoring Dashboard Concept.

## Slide 36 — Monitoring Dashboard Concept: questions, metrics, layout, alerts

- **Section:** M. Monitoring Dashboard Concept · **Status:** CORE · **Estimated duration:** 4 min
- **Learning objective:** Present the official output framework with a completed example from the project.
- **Key content:** Objectives: on-call data engineering team; claims_ai_pipeline; questions answered in < 30 s. Layout: Area 1 health (last run success, success ratio, hours since success, SLO status) · Area 2 performance (run duration, task durations, retries) · Area 3 processing & quality (rows extracted/published/quarantined, quality score, failed rows by severity) · Area 4 freshness & anomalies (watermark lag/age, claim_count vs baseline, anomaly flags) · Area 5 alerts & incidents (firing alerts, open incidents, human review queue, incident table). Alert matrix columns: alert · metric · condition · threshold · severity · window · owner · action. Architecture: instrumentation → monitoring DB → exporter → Prometheus → Grafana → alert evaluation → incident management. Adapt to your pipelines.
- **Visual concept:** Five-area wireframe with actual metric names + alert matrix excerpt.
- **Citation / evidence:** Project: 13_Infrastructure/grafana/dashboards/*.json; alert_rules.yml; M4_Monitoring_Dashboard_Concept.md; 17_Praktikum/M4_Pipeline_Reliability/latihan/m4_dashboard_konsep.md
- **Transition:** Summary, knowledge check and the close of Day 1.

## Slide 37 — Monitor. Detect. Alert. Prevent. Recover.

- **Section:** N. Summary · **Status:** CORE · **Estimated duration:** 6 min
- **Learning objective:** Summarise the five capabilities and tool roles, check understanding, close Day 1 and bridge to M5.
- **Key content:** Monitor: collect operational information. Detect: failures and unusual behaviour. Alert: notify the responsible party. Prevent: engineering controls and early warning. Recover: restore processing and validate integrity. Airflow orchestrates; Prometheus collects and stores metrics; Grafana visualizes; AI finds unusual patterns and supports investigation. Knowledge check (5): raw data vs metrics; why monitor when DQ rules pass; Prometheus vs Grafana; why retry can duplicate; why watermark must not advance after a failed batch. Day 1: M1 data flow · M2 AI-assisted SQL · M3 data quality · M4 reliability. Next: M5 — how can AI become an executable component of an automated enterprise workflow?
- **Visual concept:** Five capability tiles + tool role strip + question cards + Day 1 journey + M5 banner.
- **Citation / evidence:** —
- **Transition:** Day 2: M5 — AI in Data Pipeline & Workflow.

## Slide 38 — References

- **Section:** References · **Status:** OPTIONAL_REFERENCE · **Estimated duration:** 0 min
- **Learning objective:** Verified sources.
- **Key content:** Official docs, SRE literature, research, project evidence.
- **Visual concept:** Two-column list.
- **Citation / evidence:** See M4_Reference_Register.md
- **Transition:** —
