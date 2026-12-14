# M4 — Register Referensi

Berlaku untuk kedua deck: `M4_Pipeline_Reliability_MSIG.pptx` (teks slide English) dan `M4_Pipeline_Reliability_MSIG_ID.pptx` (teks slide Bahasa Indonesia; layout, urutan, dan nomor slide identik; dibangun dari kamus `build/id_translations.json`). Keduanya dihasilkan oleh `build/build_M4.py` (38 slide). Nomor slide di bawah mengikuti versi 38 slide ini.

Sumber eksternal diperiksa online pada 3 Desember 2026 saat persiapan deck. Sumber proyek berasal dari repositori pelatihan; semuanya sintetis, bukan produksi MSIG.

## A. Referensi eksternal

| ID | Referensi | Dipakai untuk (slide) | Verifikasi |
|---|---|---|---|
| R1 | Beyer, B., Jones, C., Petoff, J. & Murphy, N. R. (eds.) (2016). *Site Reliability Engineering*. O'Reilly. Bab 4 "Service Level Objectives"; bab 6 "Monitoring Distributed Systems". https://sre.google/sre-book/service-level-objectives/ | definisi reliability (4); SLI/SLO/SLA (5); leading/lagging (26) | teks online diperiksa |
| R2 | Beyer, B., Murphy, N. R., Rensin, D. K., Kawahara, K. & Thorne, S. (eds.) (2018). *The Site Reliability Workbook*. O'Reilly. Bab 2, 4, 5, 9, 10, 13. https://sre.google/workbook/table-of-contents/ | SLO (5); alert fatigue (25); insiden dan pemulihan (31) | daftar isi diperiksa |
| R3 | Prometheus docs — Overview (model pull; batas akurasi). https://prometheus.io/docs/introduction/overview/ | arsitektur (13, 15, 18) | diperiksa |
| R4 | Prometheus docs — Metric types. https://prometheus.io/docs/concepts/metric_types/ | tipe metrik (16) | diperiksa |
| R5 | Prometheus docs — Metric and label naming. https://prometheus.io/docs/practices/naming/ | aturan label / kardinalitas (16) | diperiksa |
| R6 | Prometheus docs — Alerting rules (`expr`, `for`, pending/firing). https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/ | metric vs alert (23); anatomi rule (24); siklus alert (25) | diperiksa |
| R7 | Prometheus docs — When to use the Pushgateway. https://prometheus.io/docs/practices/pushing/ | exporter vs Pushgateway (15) | diperiksa |
| R8 | Prometheus docs — Tutorial: Understanding metric types (rate hanya untuk counter). https://prometheus.io/docs/tutorials/understanding_metric_types/ | PromQL `increase()` (16, 18) | diperiksa |
| R9 | Grafana docs — Dashboards overview. https://grafana.com/docs/grafana/latest/dashboards/ | data source → query → panel → dashboard (20) | diperiksa |
| R10 | Grafana docs — Alerting fundamentals (v13.3). https://grafana.com/docs/grafana/latest/alerting/fundamentals/ | Grafana Alerting tidak dikonfigurasi (20, 25) | diperiksa |
| R11 | OpenTelemetry docs — Signals. https://opentelemetry.io/docs/concepts/signals/ | metrics/logs/traces (9) | diperiksa |
| R12 | Apache Airflow 2.10.5 docs — Tasks (retries, `execution_timeout`, trigger rules). https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/tasks.html | retry/timeout (7, 27, 28); jalur kegagalan DAG (31) | diperiksa |
| R13 | Liu, F. T., Ting, K. M. & Zhou, Z.-H. (2008). Isolation Forest. *IEEE ICDM*, 413–422. doi:10.1109/ICDM.2008.17 | AI (32) | diverifikasi di M3 |
| R14 | Chandola, V., Banerjee, A. & Kumar, V. (2009). Anomaly Detection: A Survey. *ACM Computing Surveys* 41(3). doi:10.1145/1541880.1541882 | AI (32) | diverifikasi di M3 |

Tidak dipakai: Reis & Housley (2022) dan Kleppmann (2017) — dipertimbangkan, tidak dikutip.

## B. Sumber proyek (implementasi dan bukti)

| ID | Path | Dipakai untuk (slide) |
|---|---|---|
| P1 | `msig_de/exporter.py` — exporter persisten, 31 family, label terbatas, `msig_exporter_db_up`, flag duration SLA | 6, 8, 11, 13, 15–17 |
| P2 | `msig_de/runtime.py` — `run_task`, `_is_transient`, retry/backoff, `time_limit` (SIGALRM) | 4, 6, 7, 27, 29 |
| P3 | `msig_de/pipeline.py` — `NO_RETRY`, `run_single_task`, `t_update_metrics`, watermark setelah rekonsiliasi | 2, 13, 28 |
| P4 | `msig_de/logging_utils.py` — log JSON tersanitasi (`JsonFormatter`, `log_event`) | 6, 10 |
| P5 | `msig_de/warehouse.py` — `reconcile()`, `commit_watermark()` | 6, 12, 29 |
| P6 | `msig_de/incidents.py` — insiden, diagnosis LLM, notifikasi lokal (LOCAL_FILE) | 25, 32 |
| P7 | `00_Project_Configuration/config.yaml › pipeline` — duration 300 s, freshness 26 h, timeout 600 s, retry 3 / 1 s / 8 s | 5–8, 27 |
| P8 | `03_Database_Setup/sql/05_monitoring_tables.sql` | 31 |
| P9 | `13_Infrastructure/prometheus/prometheus.yml`, `recording_rules.yml`, `alert_rules.yml`, `praktikum_rules.yml` | 13, 14, 18, 19, 23–25 |
| P10 | `13_Infrastructure/grafana/dashboards/*.json`, `build_dashboards.py`, `provisioning/datasources/datasources.yml` | 14, 20–22, 36 |
| P11 | `09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py`, `msig_common.py` (DEFAULT_ARGS, NO_RETRY_TASKS) | 27, 28, 31 |
| P12 | `16_Technical_Documentation/EXECUTION_LIFECYCLES.md` §D, §E; `reliability_and_observability.md`; `runbook_incidents.md` | 15, 24–26, 30, 31 |
| P13 | `14_Testing/tests/test_integration_pipeline.py`, `test_airflow_dags.py` — rerun idempotent, commit watermark ditolak tanpa rekonsiliasi, label terbatas, set NO_RETRY sinkron | 16, 28, 30 |
| P14 | `15_Execution_Evidence/07_reliability/observability_verification.json` | 11, 17–19, 21 |
| P15 | `15_Execution_Evidence/07_reliability/alert_firing_history.json` | 25, 33 |
| P16 | `15_Execution_Evidence/11_scenarios/scenario_A–D.json`, `scenario_summary.md` (evidence 2026-12-11) | 3, 29, 30, 33 |
| P17 | `15_Execution_Evidence/04_fundamentals/step04_full_load_stdout.json` — rekonsiliasi run `full_20261202T064024_9fbede` | 12 |
| P18 | `15_Execution_Evidence/11_scenarios_run1.log` — baris RETRY, jeda 1,11 s | 10, 27 |
| P19 | `15_Execution_Evidence/screenshots/` — prometheus_targets.png, grafana_01_pipeline_overview.png (capture asli, hanya di-crop) | 18, 21 |
| P20 | `17_Praktikum/M4_Pipeline_Reliability/LAB.md`, `latihan/*` | 2, 14, 35, 36 |
| P21 | `07_Pipeline_Reliability/step15_collect_pipeline_metrics.py`; `13_Infrastructure/native/observability.sh`; `PROJECT_STATUS.md` | 15, 32, 35 |

## C. Konten ilustratif (tanpa sumber — dibuat untuk pengajaran, ditandai ILLUSTRATIVE EXAMPLE di slide)

| Slide | Konten |
|---|---|
| 3 | Rantai kegagalan claims mart pagi hari |
| 5 | Contoh nilai SLI/SLO (08:00, ≥ 99%) |
| 7 | Run 420 s dengan empat task (garis 300 s / 600 s memakai nilai config nyata) |
| 8 | Minggu ilustratif dengan satu run terlewat (ambang 26 h nyata) |
| 23 | Deret sampel metric/alert per 15 s |
