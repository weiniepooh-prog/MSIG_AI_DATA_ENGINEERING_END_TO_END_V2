# M7 — Workshop Execution Map

Peta ini menghubungkan setiap langkah workshop dengan modul sebelumnya, file yang **sudah ada** di proyek, dan perintah yang sudah terverifikasi di dokumentasi/LAB proyek. Tidak ada file, perintah, atau tabel baru yang dibuat untuk M7.

Root kerja: folder proyek `MSIG_AI_DATA_ENGINEERING_END_TO_END_V2` (aktifkan `.venv` dulu). Jangan menampilkan isi `.env`.

## A. Persiapan (dilakukan fasilitator sebelum sesi)

| Step | Previous Module | Activity | Existing File | Execution Command | Input | Output | Validation |
|---|---|---|---|---|---|---|---|
| P0 | — | Cek lingkungan | `17_Praktikum/00_Persiapan/cek_lingkungan.py` | `python 17_Praktikum/00_Persiapan/cek_lingkungan.py` | venv, PostgreSQL, `.env` (tidak ditampilkan) | daftar ✅/❌ | semua ✅ |
| P1 | M1 | Generate data sintetis | `02_Synthetic_Data/step01_generate_synthetic_data.py` | `python 02_Synthetic_Data/step01_generate_synthetic_data.py --version v1 --size medium` | parameter versi/ukuran | file dataset V1 | exit 0 |
| P2 | M1 | Skema database | `03_Database_Setup/step02_create_database_schema.py` | `python 03_Database_Setup/step02_create_database_schema.py --reset --bench` | SQL `03_Database_Setup/sql/` | skema source/staging/warehouse/monitoring/governance + role | exit 0 |
| P3 | M6 | Login read-only | `13_Infrastructure/native/create_readonly_logins.py` | `python 13_Infrastructure/native/create_readonly_logins.py` | role | login read-only | exit 0 |
| P4 | M1 | Muat data sumber | `03_Database_Setup/step03_load_source_data.py` | `python 03_Database_Setup/step03_load_source_data.py --version v1 --size medium` | dataset V1 | tabel `source.*` terisi | exit 0 |
| P5 | M1 | Full load | `04_Data_Engineering_Fundamentals/step04_full_load.py` | `python 04_Data_Engineering_Fundamentals/step04_full_load.py` | `source.*` | `warehouse.*` + rekonsiliasi | referensi LAB: claims 17191 = 16666 + 374 + 151 |
| P6 | M3 | Model anomali aktif | `06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py` | `python 06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py --activate` | `monitoring.batch_metrics` | model ACTIVE di `governance.model_registry` | `cek.py semua` (M3) |
| P7 | M5 | Model risiko klaim aktif | `08_AI_Integration/step13_train_claim_risk_model.py` | `python 08_AI_Integration/step13_train_claim_risk_model.py --activate` | fitur klaim | `08_AI_Integration/models/<model>/<version>/model.joblib` ACTIVE | `cek.py semua` (M5) |
| P8 | semua | Cek kesiapan modul | `17_Praktikum/cek.py` | `python 17_Praktikum/cek.py semua` | DB | status per modul | hijau untuk M1, M3, M5 |

## B. Langkah workshop (slide 10–24)

| Step | Previous Module | Activity | Existing File | Execution Command | Input | Output | Validation |
|---|---|---|---|---|---|---|---|
| 1 | M1 | Ingest satu hari bisnis inkremental + rerun | `04_Data_Engineering_Fundamentals/step05_incremental_load.py` | `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --rerun` | 1 hari simulasi di `source.*` | `fact_claim` bertambah; watermark maju | `rerun_extracted 0`, `idempotent true`, rekonsiliasi PASS (referensi LAB: 39 baru, 40 update, 16666 → 16705) |
| 2 | M2 | Validasi SQL & grain | `05_AI_Assisted_SQL/step06b_validate_sql_pairs.py`, `04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql` | `python 05_AI_Assisted_SQL/step06b_validate_sql_pairs.py` | metadata (`step06_extract_metadata.py`, `step07b_profile_for_ai.py`) | hasil pasangan SQL salah vs benar | grain dinyatakan; `COUNT(*) = COUNT(DISTINCT key)`; total = rekonsiliasi |
| 3 | M3 | Data quality & gate | `06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py` | `python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py --run-type FULL` | batch staging | `monitoring.dq_results`, keputusan gate, `staging.quarantine` | keputusan sesuai kebijakan (CRITICAL block, ERROR quarantine, WARNING allowed, error rate > 0,05 → CRITICAL) |
| 4A | M3 · M5 | DETECT anomali batch | `06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py` | `python 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py` | `monitoring.batch_metrics` | `monitoring.anomaly_results` (detector, anomaly_score, is_anomaly, review_status) | model ACTIVE dipakai; flag → PENDING_REVIEW; run tidak diblokir |
| 4B | M5 | ENRICH skor risiko | `08_AI_Integration/step14_enrich_claim_data.py` | `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1` lalu `python 08_AI_Integration/step14_enrich_claim_data.py` | klaim valid dari batch yang lolos | `warehouse.fact_claim`: claim_risk_score, claim_risk_category, risk_model_version, risk_inference_timestamp | versi = ACTIVE; `claim_status` tidak berubah |
| 4C | M5 · M6 | DIAGNOSE insiden | `08_AI_Integration/step17_analyze_incident.py`, `step18_validate_ai_output.py` | `python 08_AI_Integration/step17_analyze_incident.py` · `python 08_AI_Integration/step18_validate_ai_output.py` (pemicu insiden DQ: `step05_incremental_load.py --simulate 1 --inject-source dq_failure`) | insiden + konteks tersanitasi | JSON diagnosis → `governance.llm_interactions`, `governance.human_review` | VALID; mode tercatat (default OFFLINE_MOCK); human_review_required |
| 5 | M5 | Orkestrasi (full track) | `09_Airflow_Orchestration/airflow.sh`, `af_api.py`, `dags/dag_04_main_ai_pipeline.py` | `bash 09_Airflow_Orchestration/airflow.sh start` · `.venv/bin/python 09_Airflow_Orchestration/af_api.py trigger msig_04_main_ai_pipeline --conf '{"mode":"INCREMENTAL"}' --wait` | DAG `msig_04_main_ai_pipeline` | status run + task di UI 127.0.0.1:8080 | jalur PASS / blocked / one_failed sesuai skenario |
| 5′ | M5 | Orkestrasi (core track) | `11_End_To_End_Workshop/step20_run_end_to_end.py` | `python 11_End_To_End_Workshop/step20_run_end_to_end.py --scenarios <X>` | skenario A–G, V3 | `15_Execution_Evidence/11_scenarios/scenario_<X>.json`, `scenario_summary.md` | semua expectation `passed`; exit 6 bila ada yang gagal |
| 6 | M4 | Monitoring | `13_Infrastructure/native/observability.sh`, `07_Pipeline_Reliability/step15_collect_pipeline_metrics.py` | `bash 13_Infrastructure/native/observability.sh start` · `python 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py` | `monitoring.*` | metrik exporter (9108), Prometheus (9090), Grafana (3000) | 6 pertanyaan reliabilitas terjawab dengan angka/screenshot |
| 7 | M6 | Governance | `10_AI_Governance_Security/step19_execute_governance_checks.py` | `python 10_AI_Governance_Security/step19_execute_governance_checks.py` | role, klasifikasi, registry, audit | hasil cek governance | referensi skenario F: 36/36, 13 operasi ditolak, 72 baris audit |
| 8 | M4–M6 | Aplikasi | `12_Application/app.py` | `streamlit run 12_Application/app.py --server.port 8501 --server.address 127.0.0.1` | DB | 12 halaman | halaman relevan menampilkan hasil skenario |
| 9 | — | Cek akhir M7 | `17_Praktikum/cek.py` | `python 17_Praktikum/cek.py M7` | DB + bukti | status M7 | hijau atau celah tercatat |
| 10 | — | Lembar kerja & handover M8 | `17_Praktikum/M7_Workshop/latihan/m7_lembar_kerja_kelompok.md` | — | bukti langkah 1–9 | lembar kerja terisi | status hanya berdasarkan bukti |

## C. Catatan
- Langkah 5 dan 5′ menjalankan task yang sama; jangan jalankan keduanya bersamaan di DB yang sama.
- Mode LLM `REAL_API` hanya dengan kunci trainer; di luar itu `OFFLINE_MOCK` dan dilabeli.
- Kunci jawaban di `17_Praktikum/M7_Workshop/kunci/` hanya untuk trainer — tidak ditampilkan.
