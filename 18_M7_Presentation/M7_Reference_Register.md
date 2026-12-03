# M7 — Reference Register

Prinsip: fakta implementasi (perintah, tabel, kolom, DAG, angka) hanya dari artefak proyek. Dokumentasi resmi pihak ketiga hanya mendukung **mekanisme** (cara kerja trigger rule, alert, ekspektasi GX, dll.), bukan hasil.

## A. Artefak proyek — prasyarat & praktik
| ID | Artefak | Dipakai untuk | Slide |
|---|---|---|---|
| P-01 | `17_Praktikum/M7_Workshop/LAB.md` | durasi ±120 menit, kelompok 3–5, pembagian skenario, langkah prediksi, opsi modifikasi | 2, 3, 9, 20 |
| P-02 | `17_Praktikum/M7_Workshop/latihan/m7_lembar_kerja_kelompok.md` | lembar kerja kelompok (6 bagian) | 22 |
| P-03 | `17_Praktikum/00_Persiapan/cek_lingkungan.py`, `PERSIAPAN.md` | cek kesiapan, masalah umum | 8, 23 |
| P-04 | `17_Praktikum/cek.py` | `cek.py semua`, `cek.py M7` | 8, 22 |
| P-05 | `17_Praktikum/M1_Fundamentals/LAB.md` | angka referensi incremental (39/40, 16666 → 16705, rerun 0) dan full load | 10 |
| P-06 | `PROJECT_STATUS.md` | status komponen (107 tes, praktikum 89/89, Supabase blocked, Docker/Kafka, Composer ilustratif) | 4, 6 |

## B. Artefak proyek — kode & konfigurasi
| ID | Artefak | Dipakai untuk | Slide |
|---|---|---|---|
| C-01 | `11_End_To_End_Workshop/step20_run_end_to_end.py`, `README.md` | runner skenario, exit 6, output JSON | 16, 20 |
| C-02 | `04_Data_Engineering_Fundamentals/step04_full_load.py`, `step05_incremental_load.py` | ingest, `--simulate`, `--rerun`, `--inject-source dq_failure` | 10, 14, 15 |
| C-03 | `04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql` | mart ELT | 11 |
| C-04 | `05_AI_Assisted_SQL/step06_extract_metadata.py`, `step07b_profile_for_ai.py`, `step06b_validate_sql_pairs.py` | SQL dengan bantuan AI (metadata saja) | 11 |
| C-05 | `06_Data_Quality_Anomaly_Detection/step08_profile_data.py`, `step10_validate_data_quality.py`, `step11_train_anomaly_model.py`, `step12_detect_anomaly.py` | DQ, gate, DETECT | 12, 13 |
| C-06 | `08_AI_Integration/step13_train_claim_risk_model.py`, `step14_enrich_claim_data.py`, `step17_analyze_incident.py`, `step18_validate_ai_output.py`, `models/` | ENRICH, DIAGNOSE, registry | 14, 15 |
| C-07 | `09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py`, `airflow.sh`, `af_api.py`, `README.md` | DAG `msig_04_main_ai_pipeline` (task, branch, trigger rule, max_active_runs=1) | 5, 16 |
| C-08 | `13_Infrastructure/native/observability.sh`, `07_Pipeline_Reliability/step15_collect_pipeline_metrics.py`, aturan Prometheus | 10 aturan alert, 5 dashboard Grafana, port | 17 |
| C-09 | `10_AI_Governance_Security/step19_execute_governance_checks.py` | 36 cek governance | 18 |
| C-10 | `12_Application/app.py`, `README.md` | 12 halaman, kontrol keamanan aplikasi | 19 |
| C-11 | `03_Database_Setup/sql/` (mis. `05_monitoring_tables.sql`, `02_source_tables.sql`) | skema & kolom (`anomaly_results`, kolom risiko `fact_claim`) | 7, 13, 14 |
| C-12 | `msig_de/` (`pipeline.py`, `quality.py`, `warehouse.py`, `llm.py`, `simulator.py`) | kebijakan gate, commit watermark, sanitasi LLM | 5, 10, 12, 15 |

## C. Bukti eksekusi (referensi trainer, bukan hasil peserta)
| ID | Artefak | Isi | Slide |
|---|---|---|---|
| E-01 | `15_Execution_Evidence/11_scenarios/scenario_A.json` … `scenario_V3.json`, `scenario_summary.md` | 39/39 expectation, waktu run | 12–15, 20, 21 |
| E-02 | `15_Execution_Evidence/screenshots/airflow_main_dag_graph.png`, `grafana_01_pipeline_overview.png`, `grafana_02_data_quality.png`, `grafana_05_ai_incidents.png` | Airflow & Grafana | 16 (notes), 17 |
| E-03 | `15_Execution_Evidence/12_application/screenshots/` (`anomalies_baseline.png`, `ai_claims.png`, `governance_audit.png`, `overview_architecture.png`, `pipeline_reconciliation.png`) | Streamlit | 13, 18, 19 |
| E-04 | `15_Execution_Evidence/12_application/` (log pytest) | 27 tes render app | 19 |
| E-05 | `16_Technical_Documentation/troubleshooting.md`, `known_limitations.md` | troubleshooting, keterbatasan (mis. Isolation Forest) | 13, 23 |

## D. Dokumentasi resmi (mekanisme)
| ID | Sumber | Mendukung |
|---|---|---|
| R-01 | Apache Airflow 2.10 documentation — DAGs, branching (BranchPythonOperator), trigger rules (`one_failed`), `max_active_runs` — airflow.apache.org/docs | jalur PASS / blocked / one_failed |
| R-02 | PostgreSQL 16 documentation — roles & privileges (GRANT) — postgresql.org/docs | role tugas, penolakan akses |
| R-03 | Great Expectations (GX Core) documentation — Expectations — docs.greatexpectations.io | ekspektasi GX di gate |
| R-04 | YData Profiling documentation — docs.profiling.ydata.ai | profiling |
| R-05 | scikit-learn documentation — IsolationForest, LogisticRegression, model persistence — scikit-learn.org | DETECT, ENRICH |
| R-06 | Prometheus documentation — alerting rules — prometheus.io/docs; Grafana documentation — grafana.com/docs | alert & dashboard |
| R-07 | Streamlit documentation — docs.streamlit.io | aplikasi |
| R-08 | OpenRouter API documentation — openrouter.ai/docs | mode REAL_API |
| R-09 | NIST AI 100-1, *AI Risk Management Framework 1.0* (2023) | human oversight, dokumentasi risiko |
| R-10 | OWASP Top 10 for LLM Applications (2025) — prompt injection, sensitive information disclosure | sanitasi, injeksi di log (skenario D) |

## E. Tidak dipakai / sengaja dihindari
- `17_Praktikum/M7_Workshop/kunci/` dan `02_Synthetic_Data/trainer_only/` — trainer-only, tidak dikutip di slide.
- `.env` dan file kredensial — tidak dibuka.
- `prometheus_alerts.png` — memuat path lokal dengan nama pengguna.
- Klaim kepatuhan regulasi — workshop tidak membuktikan kepatuhan.
