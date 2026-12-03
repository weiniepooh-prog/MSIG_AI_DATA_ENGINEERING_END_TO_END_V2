# M4 — Reference Register

External sources were checked online on 3 December 2026 during deck preparation. Project sources come from the training repository `MSIG_AI_DATA_ENGINEERING_END_TO_END_V2`. Everything in it is synthetic and none of it is MSIG production.

## A. External references

| ID | Reference | Used for (slides) | Verification |
|---|---|---|---|
| R1 | Beyer, B., Jones, C., Petoff, J. & Murphy, N. R. (eds.) (2016). *Site Reliability Engineering: How Google Runs Production Systems*. O'Reilly. Ch. 4 "Service Level Objectives" (Jones, Wilkes, Murphy, Smith); ch. 6 "Monitoring Distributed Systems". https://sre.google/sre-book/service-level-objectives/ | SLI/SLO/SLA definitions (7); reliability framing (5); leading/lagging, monitoring (27) | Online text checked (ch. 4 definitions of SLI, SLO, SLA) |
| R2 | Beyer, B., Murphy, N. R., Rensin, D. K., Kawahara, K. & Thorne, S. (eds.) (2018). *The Site Reliability Workbook*. O'Reilly. ISBN 9781492029502. Ch. 2 Implementing SLOs; ch. 4 Monitoring; ch. 5 Alerting on SLOs; ch. 9 Incident Response; ch. 10 Postmortem Culture; ch. 13 Data Processing Pipelines. https://sre.google/workbook/table-of-contents/ | Monitoring (8); alert fatigue (26); incident lifecycle, RCA (32) | Table of contents checked |
| R3 | Prometheus documentation — Overview (pull model; "not a good choice if you need 100% accuracy"). https://prometheus.io/docs/introduction/overview/ | Time series, limits (15); architecture (16, 18, 19) | Checked |
| R4 | Prometheus documentation — Metric types (counter, gauge, histogram, summary). https://prometheus.io/docs/concepts/metric_types/ | Metric types (17) | Checked |
| R5 | Prometheus documentation — Metric and label naming (base units; avoid unbounded label values). https://prometheus.io/docs/practices/naming/ | Naming, cardinality (17) | Checked |
| R6 | Prometheus documentation — Alerting rules (`expr`, `for`, pending/firing, Alertmanager). https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/ | Rule anatomy (23); lifecycle (25) | Checked |
| R7 | Prometheus documentation — When to use the Pushgateway (service-level batch jobs; never forgets series; loses `up`). https://prometheus.io/docs/practices/pushing/ | Exporter vs Pushgateway (16) | Checked |
| R8 | Prometheus documentation — Tutorial: Understanding metric types (rate is applicable on counter values only). https://prometheus.io/docs/tutorials/understanding_metric_types/ | PromQL rate/increase on counters (17, 18) | Checked |
| R9 | Grafana documentation — Dashboards overview (data source, query, transformation, panel, dashboard). https://grafana.com/docs/grafana/latest/dashboards/ | Query → panel → dashboard (20) | Checked |
| R10 | Grafana documentation — Alerting fundamentals, v13.3 (alert rules, evaluation, pending period, contact points, notification policies, grouping, silences). https://grafana.com/docs/grafana/latest/alerting/fundamentals/ | Grafana Alerting (19, 25) | Checked |
| R11 | OpenTelemetry documentation — Signals (traces, metrics, logs, baggage). https://opentelemetry.io/docs/concepts/signals/ | Metrics/logs/traces (9) | Checked |
| R12 | Apache Airflow 2.10.5 documentation — Tasks (retries, `up_for_retry`, `execution_timeout`, trigger rules, `upstream_failed`). https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/tasks.html | Retry, timeout (29); DAG failure path (31) | Checked |
| R13 | Liu, F. T., Ting, K. M. & Zhou, Z.-H. (2008). Isolation Forest. *IEEE ICDM*, 413–422. doi:10.1109/ICDM.2008.17 | AI detection recap (33) | Verified in M3 |
| R14 | Chandola, V., Banerjee, A. & Kumar, V. (2009). Anomaly Detection: A Survey. *ACM Computing Surveys* 41(3), Art. 15. doi:10.1145/1541880.1541882 | AI detection recap (33) | Verified in M3 |

Not used: Reis & Housley (2022) *Fundamentals of Data Engineering* and Kleppmann (2017) *Designing Data-Intensive Applications*. They were considered but not cited; no claim on the slides depends on them.

## B. Project sources (implementation and evidence)

| ID | Path | Used for (slides) |
|---|---|---|
| P1 | `msig_de/exporter.py` — persistent exporter, 31 families, bounded labels, `msig_exporter_db_up` | 10, 12, 16, 17 |
| P2 | `msig_de/runtime.py` — `run_task`, `_is_transient`, retry/backoff, SIGALRM timeout, `raise_alert` | 6, 14, 28, 29 |
| P3 | `msig_de/pipeline.py` — task sequence, `update_metrics`, watermark commit after reconciliation | 13, 14, 30 |
| P4 | `msig_de/logging_utils.py` — structured, sanitized JSON logs | 9 |
| P5 | `msig_de/incidents.py` — incident, LLM diagnosis, local notification (LOCAL_FILE) | 25, 32, 33 |
| P6 | `config.yaml › pipeline` — duration 300 s, freshness 26 h, timeout 600 s, retry 3/1/8, ports | 7, 24, 28, 29 |
| P7 | `03_Database_Setup/sql/05_monitoring_tables.sql` — monitoring schema DDL | 11, 32 |
| P8 | `13_Infrastructure/prometheus/prometheus.yml`, `recording_rules.yml`, `alert_rules.yml`, `praktikum_rules.yml` | 16, 18, 23, 24, 25 |
| P9 | `13_Infrastructure/grafana/dashboards/*.json`, `build_dashboards.py`, `provisioning/datasources/datasources.yml` | 19–22, 36 |
| P10 | `09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py`, `msig_common.py` | 29, 31 |
| P11 | `16_Technical_Documentation/reliability_and_observability.md`, `runbook_incidents.md` | 10, 24, 26, 28, 32 |
| P12 | `14_Testing/tests/test_integration_pipeline.py` — idempotent rerun, watermark kept, commit refused without reconciliation, bounded labels | 17, 29, 30 |
| P13 | `15_Execution_Evidence/07_reliability/observability_verification.json` | 12, 18, 21, catalog |
| P14 | `15_Execution_Evidence/07_reliability/alert_firing_history.json` | 25 |
| P15 | `15_Execution_Evidence/11_scenarios/scenario_A–D.json`, `scenario_summary.md` | 3, 4, 5, 6, 30, 33, 34 |
| P16 | `15_Execution_Evidence/04_fundamentals/step04_full_load*.{log,json}` — log line, reconciliation 17,191 = 374 + 151 + 16,666 | 9, 13 |
| P17 | `15_Execution_Evidence/screenshots/` — grafana_01…05, prometheus_targets/query/alerts, airflow_main_dag_grid/graph (actual captures, cropped only) | 18, 21, 22, 25, 31 |
| P18 | `17_Praktikum/M4_Pipeline_Reliability/LAB.md`, `latihan/*` | 23, 35, 36 |
| P19 | `07_Pipeline_Reliability/README.md`, `step15_collect_pipeline_metrics.py`; `PROJECT_STATUS.md`; `README.md` | 18, 25, 33, 35 |

## C. Illustrative content (no source — invented for teaching, marked ILLUSTRATIVE on slides)

| Slide | Content |
|---|---|
| 4 | Morning claims-mart failure chain |
| 7 | 10-day publish-time chart (9/10 = 90%); SLI/SLO example values |
| 13 | Reconciliation 100,000 = 98,000 + 2,000 |
| 15 | 4-day duration / record / missing-rate table |
| 24 | Normal 10–15 min vs 40 min, fixed 30-min limit |
| 27 | 14-day duration trend with 20/30-min lines |
| 29 | 10,000-row naive vs idempotent rerun |
