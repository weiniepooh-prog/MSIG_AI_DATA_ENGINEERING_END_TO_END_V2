# M4 — Monitoring Dashboard Concept (official module output)

Template + completed example for `claims_ai_pipeline` in the synthetic training project.

> **Status labels in this document**
> - **[IMPLEMENTED]** exists in the project.
> - **[EXECUTED]** has execution evidence.
> - **[PROPOSED]** is a design recommendation, not built.
> - **[ILLUSTRATIVE]** uses invented numbers for teaching.
>
> Thresholds come from training configuration (`config.yaml`, `alert_rules.yml`) and are not MSIG SLAs. This is not MSIG Life's production monitoring design.

Participants adapt this to their own pipelines. The Lab worksheet is `17_Praktikum/M4_Pipeline_Reliability/latihan/m4_dashboard_konsep.md` (checked by `python 17_Praktikum/cek.py M4`).

---

## 1. Dashboard objectives

| Item | Template question | Completed example |
|---|---|---|
| Users | Who looks at it, and when? | On-call data engineering team (daily, before the business opens the claims mart). Data/feed owner and governance reviewer for drill-down. |
| Monitored pipeline | Which pipeline and output? | `claims_ai_pipeline` (Airflow DAG `msig_04_main_ai_pipeline` or the Python runner) → warehouse `fact_claim` and data marts. |
| Operational questions | What must be answerable in under 30 s? | Healthy? When was the last success? Is the data fresh? How much was processed? Did any task fail or retry? Is quality degrading? Any anomaly? Is action required? |
| Decisions supported | What does the viewer decide? | Rerun or not. Escalate to the feed owner. Hold the watermark. Release or keep a blocked batch (governance). |
| Non-goals | What is out of scope? | Business KPIs (claim amounts by product). Customer-level detail. Model quality evaluation (M3). |

## 2. Monitoring architecture

```
Airflow DAG / Python runner
   └─ run_task / update_metrics  ──►  PostgreSQL monitoring.* (task_runs, pipeline_runs, metrics, batch_metrics,
                                       dq_results, reconciliation, watermarks, anomaly_results, incidents, alerts)
                                            │  read-only role msig_monitoring_viewer
                                            ▼
                         persistent exporter  python -m msig_de.exporter  (127.0.0.1:9108/metrics)
                                            │  scrape every 15 s (pull)
                                            ▼
                         Prometheus 3.16 — TSDB · recording rules (4) · alerting rules (10)
                                            │                                   │
                                            ▼                                   ▼
             Grafana 13.3 — 5 dashboards (Prometheus + MonitoringDB)    /alerts UI + API  [no Alertmanager]
                                                                                │
                      monitoring.alerts → incident → LLM diagnosis → human review → local notification file
```

| Component | Status |
|---|---|
| Exporter, Prometheus, rules, Grafana dashboards | [IMPLEMENTED] [EXECUTED] — 2/2 targets UP, 14/14 rules healthy, all 40 Prometheus panels returned data |
| Alertmanager, Grafana Alerting, email/Teams/Slack/paging | [PROPOSED] — not deployed |
| Host metrics (CPU/memory/disk), tracing/OpenTelemetry | [PROPOSED] |

Why an exporter and not direct scraping: pipeline tasks are short-lived. Prometheus pulls, so a task that has already exited cannot be scraped. Tasks write state to PostgreSQL, and the long-running exporter serves the latest state. The Pushgateway is not used.

## 3. Metric categories and definitions

The full definitions are in `M4_Monitoring_Metric_Catalog.md`. The dashboard uses only metric names that exist in the exporter.

| Category | Key metrics | Unit |
|---|---|---|
| Execution | `msig_pipeline_last_run_success`, `msig:pipeline_runs:success_ratio`, `msig_pipeline_last_run_duration_seconds`, `msig_pipeline_running_runs`, `msig_task_last_duration_seconds`, `msig_task_retries_total`, `msig_task_failures_total` | 0/1, ratio, s, runs, attempts |
| Volume | `msig_run_metric{metric=rows_extracted_total\|rows_published_total\|rows_quarantined_total\|duplicates_removed_total}`, `msig_batch_metric{metric="claim_count"}` | rows, claims |
| Quality | `msig_run_metric{metric="quality_score"}`, `msig_dq_failed_rows_last_run`, `msig_quality_gate_last_decision`, `msig_reconciliation_last_status` | ratio, rows, 0/1 |
| Freshness | `msig_watermark_source_lag_seconds`, `msig_watermark_age_seconds`, `msig:hours_since_last_success` | s, h |
| Anomaly (AI) | `msig_anomaly_latest_flag`, `msig_anomaly_latest_score`, `msig_anomalies_pending_review` | 0/1, score, batches |
| Incidents & health | `msig_incidents`, `msig_human_reviews`, `msig_exporter_db_up` | count, 0/1 |

## 4. Dashboard layout (five areas, top to bottom = urgency)

| Area | Panel | Visualization | Query (PromQL unless stated) | Normal | Abnormal → action |
|---|---|---|---|---|---|
| **1 Health** | Last run success | stat (red < 1, green ≥ 1) | `msig_pipeline_last_run_success{pipeline="claims_ai_pipeline"}` | 1 | 0 → task_runs + logs, fix, rerun |
| | Hours since last success | stat (h; amber ≥ 20, red ≥ 26 [PROPOSED]) | `msig:hours_since_last_success` | < 24 | rising → check the scheduler and source |
| | Success ratio (7 d) [PROPOSED change] | stat (%) | `sum(increase(msig_pipeline_runs_total{status="SUCCESS"}[7d])) / sum(increase(msig_pipeline_runs_total[7d]))` | per SLO | below target → review failure causes |
| | Duration SLA violated | stat | `msig_pipeline_duration_sla_violation` | 0 | 1 → check the slowest task |
| **2 Performance** | Run duration trend [PROPOSED] | time series (s) | `msig_pipeline_last_run_duration_seconds` | stable | upward trend → investigate before the limit |
| | Task duration — latest | bar gauge (s) | `msig_task_last_duration_seconds` | — | one task dominates → bottleneck |
| | Retries by task | bar gauge | `msig_task_retries_total` | ~0 | rising → source instability |
| **3 Processing & quality** | Rows extracted / published / quarantined | stat ×3 | `msig_run_metric{metric="rows_extracted_total"}` … | per batch | quarantined spike → feed owner |
| | Quality score | stat (%) | `msig_run_metric{metric="quality_score"}` | stable (evidence 0.9091) | decline → DQ report |
| | Failed rows by table / severity | bar gauge | `msig_dq_failed_rows_last_run` | no CRITICAL | CRITICAL → run BLOCKED |
| | Reconciliation | stat | `min(msig_reconciliation_last_status)` | 1 | 0 → hold watermark |
| **4 Freshness & anomalies** | Watermark lag vs source | bar gauge (s; red > 93600) | `msig_watermark_source_lag_seconds` | 0 | > 26 h → FreshnessLag |
| | Time since watermark commit | bar gauge (**add threshold**, e.g. amber > 20 h) | `msig_watermark_age_seconds` | recent | stale → investigate schedule |
| | Claim count vs same-weekday baseline | time series (SQL) | MonitoringDB: `monitoring.batch_metrics` + baseline | within band | spike/drop → AbnormalBatchVolume |
| | Anomaly flags / pending review | stat | `msig_anomaly_latest_flag`, `msig_anomalies_pending_review` | 0 / small | backlog → review capacity |
| **5 Alerts & incidents** | Firing alerts | table (Prometheus `ALERTS{alertstate="firing"}`) [PROPOSED panel] | `ALERTS{alertstate="firing"}` | none | follow the runbook |
| | Open / in-review incidents | stat | `sum(msig_incidents{status=~"OPEN\|IN_REVIEW"})` | 0 | > 0 → triage |
| | Human review queue | bar gauge | `msig_human_reviews` | low | backlog → governance |
| | Incidents (sanitized) | table (SQL) | MonitoringDB: `monitoring.incidents` | — | drill-down |

Design principles: status first, detail below. Always show units. Default time range 6 h for operations and 7 d for trends. Every colour has a threshold with meaning. Use PostgreSQL tables for drill-down. Each panel maps to an action.

### Wireframe

```
┌──────────────────────────── 1 HEALTH ─────────────────────────────┐
│ Last run ✔ │ Hours since success │ Success ratio 7d │ Duration SLA │
├──────── 2 PERFORMANCE ────────┬──── 3 PROCESSING & QUALITY ───────┤
│ duration trend · task bars ·  │ rows ext/pub/quar · quality score │
│ retries by task               │ failed rows by severity · recon   │
├──── 4 FRESHNESS & ANOMALIES ──┼──── 5 ALERTS & INCIDENTS ─────────┤
│ watermark lag/age · claim     │ firing alerts · open incidents ·  │
│ count vs baseline · flags     │ review queue · incident table     │
└───────────────────────────────┴───────────────────────────────────┘
```

## 5. Alerting requirements (alert matrix)

| Alert | Metric | Condition | Threshold source | Severity | Window (`for`) | Owner | First action | Status |
|---|---|---|---|---|---|---|---|---|
| PipelineRunFailed | `msig_pipeline_last_run_success` | `== 0` | rule | critical | none → [PROPOSED] keep (status of last run) | On-call DE | task_runs, logs, LLM hypothesis; rerun after fix | [IMPLEMENTED] fired |
| PipelineDurationSLAViolated | `msig_pipeline_duration_sla_violation` | `== 1` | config 300 s | warning | none → [PROPOSED] 5m | On-call DE | slowest task | [IMPLEMENTED] |
| QualityGateFailed | `msig_quality_gate_last_decision{decision="FAIL"}` | `== 1` | rule | critical | none | Feed owner | DQ report, quarantine | [IMPLEMENTED] fired |
| MissingClaimBatch | `msig_batch_metric{metric="claim_count"}` | `== 0` | rule | critical | none | Feed owner | confirm source delivery | [IMPLEMENTED] |
| AbnormalBatchVolume | `msig_anomaly_latest_flag` | either detector `== 1` | M3 detectors | warning | none | Feed owner | investigate, do not auto-reject | [IMPLEMENTED] fired |
| HighDuplicateRate | `msig:batch_duplicate_rate` | `> 0.1` | rule | warning | none | Feed owner | source duplicates | [IMPLEMENTED] |
| ReconciliationFailed | `msig_reconciliation_last_status` | `== 0` | rule | critical | none | On-call DE | hold watermark, compare counts | [IMPLEMENTED] |
| FreshnessLag | `msig_watermark_source_lag_seconds` | `> 93600` | config 26 h | warning | none → [PROPOSED] 15m | On-call DE | scheduler / source | [IMPLEMENTED] |
| OpenCriticalIncident | `msig_incidents` | critical open > 0 | rule | warning | none | Governance | close or escalate | [IMPLEMENTED] firing at verification |
| ExporterDatabaseDown | `msig_exporter_db_up` | `== 0 or absent` | rule | critical | 1m | On-call DE | restore monitoring | [IMPLEMENTED] |
| StaleWarehouseData (lab) | `msig_watermark_age_seconds` | `> 26*3600` | lab | warning | 10m | On-call DE | check schedule | Lab M4.3 |
| StuckRun | `msig_pipeline_running_runs` | `> 0` for longer than the task timeout | proposed | warning | 15m | On-call DE | mark orphaned run | [PROPOSED] |
| RetrySpike | `msig_task_retries_total` | `increase(...[1d]) > 5` [ILLUSTRATIVE threshold] | proposed | warning | — | On-call DE | source stability | [PROPOSED] |

Routing requirements [PROPOSED]:
- Deploy Alertmanager or configure Grafana Alerting.
- Group alerts by pipeline and severity.
- Route critical alerts to on-call paging and warnings to a team channel during business hours.
- Silence alerts during maintenance windows.
- Review thresholds monthly against alert history.

## 6. Interpretation guidance (worked reading, at screenshot capture time)

- **Last run success 1**, hours since success 0.05, duration SLA 0 → healthy.
- **Success ratio 69.4%** looks bad, but it covers *all* runs, including deliberate failure tests (pytest_fatal, scenarios B/D). **Action:** filter test scenarios or use a 7-day window.
- **Runs in progress = 1** → check for an orphaned RUNNING row (proposed StuckRun alert).
- **Freshness dashboard:** reconciliation 1, retries 2, failures 9 (warehouse_publish 6, reconciliation 2, transform 1), lag 0 s → healthy. The failures are test-induced.
- **"Time since watermark commit" shows red at 3.78 min** because the panel has no threshold. **Action:** add thresholds (design fix).
- **61 anomalies pending review** → backlog. Review capacity or detector calibration (M3) is needed, otherwise alert fatigue follows.

## 7. Owners and actions

| Role | Responsibility on this dashboard |
|---|---|
| On-call data engineer | Areas 1, 2, 4 (freshness) and monitoring health. First response to all critical alerts. Never commits the watermark manually. |
| Data / feed owner | Areas 3, 4 (volume, anomalies). Confirms source behaviour. |
| Governance reviewer | Area 5. Release/waiver decisions in `governance.human_review`. Reviews LLM hypotheses. |
| Dashboard owner (platform) | Thresholds, units, panel hygiene. Monthly review. |

## 8. Completed example — how the concept handles scenario D [EXECUTED evidence: `15_Execution_Evidence/11_scenarios/scenario_D.json`]

1. **Transient extract error** → attempt 1 RETRY, attempt 2 SUCCESS. `msig_task_retries_total` +1 (Area 2), and the run stays SUCCESS.
2. **Fatal publish failure** ("permission denied for warehouse.fact_claim").
   - Last run success → 0 (Area 1).
   - PipelineRunFailed evaluates true.
   - Failures by task shows warehouse_publish (Area 2).
   - fact_claim stays at 17,069 rows, so nothing partial was published.
   - The watermark is unchanged.
   - Incident + LLM diagnosis (hypothesis: access/configuration) + human review appear in Area 5.
3. **Rerun SUCCESS** → reconciliation PASS (83 = 1 quarantined + 82 published).
   - The watermark commits.
   - Last run success → 1 and the alert clears.

## 9. Gaps and next steps [PROPOSED]

1. Alertmanager or Grafana Alerting with real channels.
2. Thresholds on every coloured panel.
3. A 7-day success ratio that excludes test runs.
4. A duration trend panel and a StuckRun alert.
5. A host exporter for CPU/memory/disk.
6. MTTD/MTTR from `monitoring.incidents.created_at/resolved_at`.
7. Owner and business-impact fields in incidents.
8. Retention-aware counters.
