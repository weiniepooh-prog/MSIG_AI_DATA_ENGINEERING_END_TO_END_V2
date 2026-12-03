# M4 — Concept to Practicum Mapping

The practicum is `17_Praktikum/M4_Pipeline_Reliability/LAB.md`, designed for 60–75 min. The slot in M4 is 32 min (slide 35).
- **Core track** (all OS): Steps 1, 2, 5.
- **Full track** (native exporter / Prometheus / Grafana): Steps 3, 4, 6.

Commands are taken from LAB.md and from the `07_Pipeline_Reliability/README.md`.

> Synthetic training project. Do not open `.env`, `kunci/` or `02_Synthetic_Data/trainer_only/` on the projector. Answer keys stay trainer-only.

## 1. Concept → slide → practicum → evidence

| Concept | Slide(s) | Practicum activity | File / command | Expected observation | Evidence |
|---|---|---|---|---|---|
| Monitoring metadata vs raw data | 11 | Step 1 · Exercise M4.2 | `latihan/m4_q1_success_rate.sql` via `python 17_Praktikum/jalankan_sql.py … --tampil` | success rate computed from `monitoring.pipeline_runs` | LAB.md |
| Quality metrics / DQ rules | 12–13 | Step 1 · M4.2 | `latihan/m4_q2_top_dq_rules.sql` | top failing rules are referential integrity (ASM_CLAIM_EXISTS 357, …) | LAB.md test run |
| Freshness | 7, 12 | Step 1 · M4.2 | `latihan/m4_q3_freshness.sql` | watermark age per table | LAB.md |
| Alert rule anatomy (`expr`, `for`, severity) | 23–24 | Step 2 · Exercise M4.3 | rule `StaleWarehouseData`: `msig_watermark_age_seconds > 26 * 3600`, `for: 10m`, severity warning; `python 17_Praktikum/cek.py M4` | checker passes | LAB.md |
| Exporter path (short-lived tasks, pull model) | 16 | Step 3 (full) | `.venv/bin/python 13_Infrastructure/native/create_readonly_logins.py`; `bash 13_Infrastructure/native/observability.sh start` / `status`; `127.0.0.1:9108/metrics` | 31 metric families, bounded labels | observability_verification.json |
| Prometheus scrape, PromQL, rules | 17–18 | Step 3 (full) | `python 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py` | 2/2 targets UP, 14/14 rules OK, PromQL values | observability_verification.json; screenshots prometheus_targets/query |
| Grafana panels and dashboards | 19–22 | Step 3 (full) | Grafana `127.0.0.1:3000` (anonymous viewer) — dashboards 1 and 4 | panels with data; interpret normal/abnormal | screenshots grafana_01, grafana_04 |
| Loading a rule into Prometheus | 23, 25 | Step 4 (full) | copy the rule to `13_Infrastructure/prometheus/praktikum_rules.yml`; `curl -X POST http://127.0.0.1:9090/-/reload` | rule visible in /alerts (inactive/pending) | LAB.md |
| Failure detection, atomic publish, watermark safety | 29–31 | Step 5 (core) | `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject fatal:warehouse_publish` | run FAILED; fact_claim unchanged (LAB.md test: 16,743); watermark not advanced | LAB.md; scenario_D.json |
| Alert lifecycle | 25 | Step 5 (full) | Prometheus /alerts | PipelineRunFailed firing about 30–40 s after the failure | LAB.md; alert_firing_history.json |
| Safe recovery / idempotent rerun | 29–30, 32 | Step 5 (core) | `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py` | SUCCESS, 16,743 → 16,774, exactly once; alert clears | LAB.md |
| AI-assisted detection | 33 | Step 6 (full) / Demo 6 | dashboard 3 Anomaly Detection | flags and pending-review queue | screenshot grafana_03 |
| Monitoring Dashboard Concept | 36 | Exercise M4.4 (starts in class, finished afterwards) | `latihan/m4_dashboard_konsep.md` | 5-panel concept, alert vs dashboard, prevention | `M4_Monitoring_Dashboard_Concept.md` (trainer example) |

## 2. Concepts taught without hands-on (demonstration or explanation only)

| Concept | Slide | Why not hands-on | What to show instead |
|---|---|---|---|
| SLI/SLO/SLA, MTTD/MTTR | 7 | not computed in the project | illustrative chart; derivation idea from `monitoring.incidents` |
| Logs and observability | 8–9 | time | one actual JSON log line; `13_Infrastructure/runtime/logs/*.jsonl` |
| Retry with backoff | 29 | already evidenced | scenario D: attempt 1 RETRY → attempt 2 SUCCESS |
| Airflow failure path | 31 | Airflow lab is M5 | Airflow grid screenshot (`dag4_technical_failure`) |
| Incident + LLM diagnosis | 32–33 | detailed in M5 | scenario D incident and hypothesis |
| Alertmanager, notification channels, tracing, Pushgateway, histograms | 16, 17, 25 | not implemented | concept only — say so explicitly |

## 3. Timing inside the 32-minute slot

| Min | Block | Track |
|---|---|---|
| 0–8 | Demo 1 + Exercise M4.2 | core |
| 8–14 | Exercise M4.3 | core |
| 14–20 | Demo 2–4 (exporter, Prometheus, Grafana, reload) | full (trainer demo) |
| 20–28 | Demo 5 fail and recover | core (+ alert view in full) |
| 28–32 | Exercise M4.4 start + Demo 6 | core |

## 4. Learning-outcome check

| Outcome (from master prompt) | Where verified |
|---|---|
| Explain reliability, SLI/SLO/SLA | slides 5–7; KC Q2 |
| Distinguish raw data / metrics / logs / incidents | slides 9, 11; KC Q1 |
| Explain how metrics reach Prometheus | slide 16; Step 3 |
| Distinguish Prometheus and Grafana | slide 19; KC Q3 |
| Write an alert rule | Exercise M4.3 |
| Explain retry, idempotency, watermark safety | slides 29–30; Step 5; KC Q4–Q5 |
| Design a Monitoring Dashboard Concept | slide 36; Exercise M4.4 |
