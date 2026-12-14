# M7 — Reference Register

Berlaku untuk `M7_End_To_End_Project_Workshop_MSIG.pptx` (EN) **dan** `M7_End_To_End_Project_Workshop_MSIG_ID.pptx` (Bahasa Indonesia; dibangun dari deck EN oleh `build/build_M7.py` → `translate_deck.build_id` dengan kamus `build/id_translations.json`; nomor slide identik; 36 slide setelah pemadatan 2026-12-13). Last verified: 2026-12-13.

Prinsip: fakta implementasi (perintah, tabel, kolom, task, angka) hanya dari artefak proyek. Dokumentasi resmi pihak ketiga hanya mendukung **mekanisme**, bukan hasil. Tag di slide: **ACTUAL EVIDENCE** (angka dari bukti terekam / SQL read-only) vs **EXPECTED OUTPUT** (perilaku menurut kode/LAB).

## A. Artefak proyek — praktik & panduan
| ID | Artefak | Dipakai untuk | Slide |
|---|---|---|---|
| P-01 | `17_Praktikum/M7_Workshop/LAB.md` | M7.1–M7.14, menit, dampak DB, pembagian skenario, troubleshooting | 2–3, 11–12, 14–28, 34 |
| P-02 | `17_Praktikum/M7_Workshop/latihan/m7_lembar_kerja_kelompok.md` | lembar kerja kelompok (bagian 1–14 = M7.1–M7.14) | 33 |
| P-03 | `17_Praktikum/00_Persiapan/cek_lingkungan.py`, `PERSIAPAN.md` | cek kesiapan, masalah umum | 11, 34 |
| P-04 | `17_Praktikum/cek.py` (`cek_m7`) | `cek.py semua`, `cek.py M7` (membaca semua `scenario_*.json`) | 11, 33 |
| P-05 | `17_Praktikum/M1_Fundamentals/LAB.md` | acuan rerun idempoten (AC-REF) | 11, 32 |
| P-06 | `17_Praktikum/M5_AI_Pipeline_Workflow/perbaiki_upstream.sql`, `17_Praktikum/jalankan_sql.py` | remediasi skenario B | 26 |
| P-07 | `16_Technical_Documentation/WORKED_EXAMPLES.md` (A, B, E) | perjalanan claim 18127 (run A), BLOCKED + pemulihan (B), diagnosis LLM (E) | 6–10, 15, 17, 25, 27 |
| P-08 | `16_Technical_Documentation/EXECUTION_LIFECYCLES.md` (Lifecycle F) | alur insiden → pemulihan | 3 |
| P-09 | `16_Technical_Documentation/STREAMLIT_END_TO_END_TRACEABILITY.md` | pemetaan halaman | 30 |
| P-10 | `PROJECT_STATUS.md` | status komponen (Supabase blocked, Composer ilustratif, dll.) | 2, 4 |

## B. Artefak proyek — kode & konfigurasi
| ID | Artefak | Dipakai untuk | Slide |
|---|---|---|---|
| C-01 | `msig_de/pipeline.py` (`MAIN_TASKS`, `FAILURE_TASKS`, `run_pipeline`, `gate_branch`, `maybe_inject`, `NO_RETRY`) | urutan 19 task, 3 status akhir, injeksi, retry | 4–5, 9, 13, 22–23 |
| C-02 | `msig_de/runtime.py` (`run_task`), `00_Project_Configuration/config.yaml` (`pipeline.retry`, `data_quality`, `anomaly`) | retry maks 3, backoff 1→8 s, eskalasi DQ, threshold | 16, 20, 22–23 |
| C-03 | `msig_de/simulator.py` (dq_failure ±35 %, volume_spike ×4, missing_batch, duplicate_surge, late_batch 8–30 h) | pemicu skenario | 13, 16, 18, 20, 28 |
| C-04 | `msig_de/quality.py` (`evaluate`), `msig_de/anomaly.py` (BATCH_SQL, is_late), `msig_de/anomaly_model.py` (`infer`) | gate, keterlambatan, detektor | 7, 16–21 |
| C-05 | `msig_de/warehouse.py` (`commit_watermark`, `reconcile`), `msig_de/etl.py`, `msig_de/risk.py` | publish, rekonsiliasi, watermark, enrichment | 6–8, 26–27 |
| C-06 | `msig_de/llm.py` (DiagnosisModel, `validate_output`), `msig_de/security.py`, `msig_de/incidents.py` | diagnosis, sanitasi, injeksi | 24–25 |
| C-07 | `04_Data_Engineering_Fundamentals/step05_incremental_load.py` (`--simulate`, `--inject-source`, `--inject`, `--rerun`), `sql/refresh_data_marts.sql` | perintah skenario, mart | 14–29 |
| C-08 | `11_End_To_End_Workshop/step20_run_end_to_end.py`, `README.md` (skenario A–G, V3) | runner skenario | 13–14 |
| C-09 | `08_AI_Integration/step17_analyze_incident.py` | re-diagnosis opsional | 24 |
| C-10 | `09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py`, `airflow.sh`, `af_api.py` | lensa orkestrasi | 4–5, 29 |
| C-11 | `13_Infrastructure/native/observability.sh`, `13_Infrastructure/prometheus/alert_rules.yml`, `07_Pipeline_Reliability/` | lensa observability, alert | 20, 29 |
| C-12 | `10_AI_Governance_Security/step19_execute_governance_checks.py` | 36 cek governance | 29 |
| C-13 | `12_Application/app.py` (8 section, 22 halaman), `views/12_scenarios.py`, `views/16_pipeline_steps.py`, `views/20_run_trace.py` | halaman Streamlit | 10–11, 30 |
| C-14 | `03_Database_Setup/sql/` | schema & kolom | 4 |
| C-15 | `05_AI_Assisted_SQL/`, `14_Testing/tests/test_sql_correctness.py` | lensa M2 | 29 |

## C. Bukti eksekusi (referensi trainer, bukan hasil peserta)
| ID | Artefak | Isi | Slide |
|---|---|---|---|
| E-01 | `15_Execution_Evidence/11_scenarios/scenario_A.json` | run `inc_20261211T072338_5d9da6`: 47/40/30, recon 87→87, fact_claim 17,594→17,641, 4/4 | 6–8, 15 |
| E-02 | `scenario_B.json` | run `inc_20261211T072342_b14c06`: 13/72 = 18,06 %, 27 karantina, BLOCKED, LLM 73,5 s; pemulihan …24fa5c → 17,673; 9/9 | 17, 27 |
| E-03 | `scenario_C.json` | spike 116 vs 36,0 (robust 13,333; IF −0,052); missing 0 vs 34,5 (5,874; 0,061); 8/8 | 21 |
| E-04 | `scenario_D.json` | transient …e72dc5; fatal …d59574; LLM 37,98 s; rerun …be011c 17,820→17,862; 10/10 | 23, 25, 27 |
| E-05 | `scenario_E.json`, `scenario_F.json`, `scenario_G.json`, `scenario_V3.json`, `scenario_summary.md` | E 2/2, F 3/3, G 2/2, V3 1/1 | 13 |
| E-06 | SQL read-only (`msig_de.db.read_sql`) 2026-12-13 pada `monitoring.task_runs`, `watermark_pending`, `dq_results`, `batch_metrics`, `anomaly_results`, `staging.stg_claims`, `warehouse.fact_claim` | nilai claim 18127, klaim terlambat 18104/18116, 601/18,061 terlambat, threshold detektor | 6–8, 19, 21 |
| E-07 | `15_Execution_Evidence/screenshots/airflow_main_dag_graph.png`, `grafana_01_pipeline_overview.png`, `grafana_05_ai_incidents.png` | Airflow & Grafana | 29 |
| E-08 | `15_Execution_Evidence/12_application/screenshots/governance_audit.png` | Streamlit governance | 29 |

## D. Dokumentasi resmi (mekanisme)
| ID | Sumber | Mendukung |
|---|---|---|
| R-01 | Apache Airflow 2.10 documentation — DAGs, branching, trigger rules (`one_failed`), `max_active_runs` — airflow.apache.org/docs | lensa orkestrasi |
| R-02 | PostgreSQL 16 documentation — roles & privileges — postgresql.org/docs | role, penolakan akses |
| R-03 | Great Expectations (GX Core) documentation — docs.greatexpectations.io | ekspektasi GX di gate |
| R-04 | YData Profiling documentation — docs.profiling.ydata.ai | profiling |
| R-05 | scikit-learn documentation — IsolationForest (`decision_function`), LogisticRegression — scikit-learn.org | detektor, skor risiko |
| R-06 | Prometheus documentation — alerting rules; Grafana documentation | alert & dashboard |
| R-07 | Streamlit documentation — docs.streamlit.io | aplikasi |
| R-08 | OpenRouter API documentation — openrouter.ai/docs | mode REAL_API |
| R-09 | NIST AI 100-1, *AI RMF 1.0* (2023) | human oversight |
| R-10 | OWASP Top 10 for LLM Applications (2025) — prompt injection | sanitasi log (skenario 5/6) |

## E. Tidak dipakai / sengaja dihindari
- `17_Praktikum/M7_Workshop/kunci/` dan `02_Synthetic_Data/trainer_only/` — trainer-only.
- `.env` dan `13_Infrastructure/docker/secrets/*` — tidak dibuka.
- `prometheus_alerts.png` — memuat path lokal dengan nama pengguna.
- Klaim kepatuhan regulasi — workshop tidak membuktikan kepatuhan.
