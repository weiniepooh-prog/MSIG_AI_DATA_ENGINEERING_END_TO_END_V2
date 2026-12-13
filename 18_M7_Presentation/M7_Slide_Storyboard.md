# M7 — End-to-End Project (Workshop) · Slide Storyboard

Deck: `M7_End_To_End_Project_Workshop_MSIG.pptx` — **46 slide** (45 CORE + 1 referensi opsional). Versi Bahasa Indonesia: `M7_End_To_End_Project_Workshop_MSIG_ID.pptx` (layout & nomor slide identik; storyboard ini berlaku untuk keduanya).
Hari 2 · 13.00–14.30 · 90 menit · Output: **Working Prototype**. Teks slide English; notes & dokumen ini Bahasa Indonesia.
Dibangun oleh `build/build_M7.py` dari `build/baseline/` (25 slide). Last verified: 2026-12-13.

> Semua data dan hasil berasal dari proyek pelatihan sintetis. Angka acuan = run trainer (`15_Execution_Evidence/`, SQL read-only 2026-12-13), bukan hasil peserta. Tag: **ACTUAL EVIDENCE** = angka dari bukti terekam; **EXPECTED OUTPUT** = perilaku yang diharapkan dari kode/LAB.

**Catatan waktu:** total menit slide ≈ 95; slide skenario 21–34 dipakai sebagai rujukan *selama* kerja kelompok LAB M7.3–M7.12 (tidak dipresentasikan berurutan penuh). Lihat rencana 90 menit di `M7_Trainer_Workshop_Guide.md` §4.

## Ringkasan

| # | Judul | Section | Chip konteks | Tag bukti | Menit | Core/Opsional |
|---|---|---|---|---|---|---|
| 1 | M7 — End-to-End Project (Workshop) | — | — | — | 0,5 menit | CORE |
| 2 | Today's output: a working, governed prototype | UNDERSTAND | — | — | 1,5 menit | CORE |
| 3 | A life insurer needs trusted claims data — fast, observable and safe | UNDERSTAND | — | — | 1,5 menit | CORE |
| 4 | M7 goal: run one incident from healthy run to safe recovery | UNDERSTAND | — | — | 1 menit | CORE |
| 5 | Integration recap: every module is a task in the same run | UNDERSTAND | — | — | 2 menit | CORE |
| 6 | Every business need maps to a capability that already exists | UNDERSTAND | — | — | 1,5 menit | CORE |
| 7 | One pipeline: data flow, quality gate, three AI roles, controls around it | DESIGN | — | — | 3 menit | CORE |
| 8 | Technology stack and where each module shows up | DESIGN | — | — | 1,5 menit | CORE |
| 9 | Five schemas and the folders you will touch | DESIGN | — | — | 1,5 menit | CORE |
| 10 | One claim's journey: 10 stages = 19 tasks, in code order | CLAIM JOURNEY | — | — | 2 menit | CORE |
| 11 | Journey 1/3 — Source → Ingestion → Staging | CLAIM JOURNEY · ACTUAL EVIDENCE | — | ACTUAL EVIDENCE | 2 menit | CORE |
| 12 | Journey 2/3 — Validation → Anomaly → Quality Gate | CLAIM JOURNEY · ACTUAL EVIDENCE | — | ACTUAL EVIDENCE | 2 menit | CORE |
| 13 | Journey 3/3 — Risk → Warehouse → Reconcile → Monitoring | CLAIM JOURNEY · ACTUAL EVIDENCE | — | ACTUAL EVIDENCE | 2 menit | CORE |
| 14 | How run_pipeline() ends: SUCCESS, BLOCKED or FAILED | CLAIM JOURNEY · CODE | — | — | 2 menit | CORE |
| 15 | Demo 1 — Trace claim 18127 through run A (read-only) | DEMONSTRATION | VS CODE · STREAMLIT UI · DATABASE CLIENT | — | 5 menit | CORE |
| 16 | Knowledge check 1 — the journey | CHECK YOUR UNDERSTANDING | — | — | 4 menit | CORE |
| 17 | Readiness check: green before you start | PREPARE | — | — | 2 menit | CORE |
| 18 | Where each action runs — and which ones write to the lab DB | PREPARE | TERMINAL / CLI · VS CODE · STREAMLIT UI · AIRFLOW UI · GRAFANA UI | — | 2 menit | CORE |
| 19 | Workshop roadmap: LAB M7.1–M7.14 as one incident loop | PREPARE | — | — | 3 menit | CORE |
| 20 | Seven scenarios: trigger and recorded evidence | SCENARIOS | — | ACTUAL EVIDENCE · EXPECTED OUTPUT | 2 menit | CORE |
| 21 | Scenario 1 — Successful run: a normal business day | SCENARIO 1/7 · SUCCESSFUL RUN · SETUP | TERMINAL / CLI · VS CODE · WRITES LAB DB · TRAINER-AUTHORISED | EXPECTED OUTPUT | 1,5 menit | CORE |
| 22 | Scenario 1 — Result: published, reconciled, checkpointed | SCENARIO 1/7 · SUCCESSFUL RUN · RESULT | — | ACTUAL EVIDENCE | 1,5 menit | CORE |
| 23 | Scenario 2 — Data-quality failure: a corrupted claims feed | SCENARIO 2/7 · DQ FAILURE · SETUP | TERMINAL / CLI · VS CODE · WRITES LAB DB · TRAINER-AUTHORISED | EXPECTED OUTPUT | 1,5 menit | CORE |
| 24 | Scenario 2 — Result: batch held, nothing published | SCENARIO 2/7 · DQ FAILURE · RESULT | — | ACTUAL EVIDENCE | 2 menit | CORE |
| 25 | Scenario 3 — Late-arriving data: claims submitted weeks ago | SCENARIO 3/7 · LATE-ARRIVING DATA · SETUP | TERMINAL / CLI · VS CODE · WRITES LAB DB · TRAINER-AUTHORISED | EXPECTED OUTPUT | 1,5 menit | CORE |
| 26 | Scenario 3 — Result: late claims captured in run A | SCENARIO 3/7 · LATE-ARRIVING DATA · RESULT | — | ACTUAL EVIDENCE | 2 menit | CORE |
| 27 | Scenario 4 — Batch anomaly: volume ×4 or an empty day | SCENARIO 4/7 · BATCH ANOMALY · SETUP | TERMINAL / CLI · VS CODE · WRITES LAB DB · TRAINER-AUTHORISED | EXPECTED OUTPUT | 1,5 menit | CORE |
| 28 | Scenario 4 — Result: flagged for review, still published | SCENARIO 4/7 · BATCH ANOMALY · RESULT | — | ACTUAL EVIDENCE | 2 menit | CORE |
| 29 | Scenario 5 — Technical failure: retry, or stop safely | SCENARIO 5/7 · TECHNICAL FAILURE · SETUP | TERMINAL / CLI · VS CODE · WRITES LAB DB · TRAINER-AUTHORISED | EXPECTED OUTPUT | 1,5 menit | CORE |
| 30 | Scenario 5 — Result: retried once, or failed atomically | SCENARIO 5/7 · TECHNICAL FAILURE · RESULT | — | ACTUAL EVIDENCE | 2 menit | CORE |
| 31 | Scenario 6 — LLM diagnosis: a draft for the on-call engineer | SCENARIO 6/7 · LLM DIAGNOSIS · SETUP | TERMINAL / CLI · VS CODE · WRITES LAB DB · TRAINER-AUTHORISED | EXPECTED OUTPUT | 1,5 menit | CORE |
| 32 | Scenario 6 — Result: valid draft, injection filtered | SCENARIO 6/7 · LLM DIAGNOSIS · RESULT | — | ACTUAL EVIDENCE | 2 menit | CORE |
| 33 | Scenario 7 — Safe rerun: publish held data exactly once | SCENARIO 7/7 · SAFE RERUN · SETUP | TERMINAL / CLI · VS CODE · WRITES LAB DB · TRAINER-AUTHORISED | EXPECTED OUTPUT | 1,5 menit | CORE |
| 34 | Scenario 7 — Result: held changes published once | SCENARIO 7/7 · SAFE RERUN · RESULT | — | ACTUAL EVIDENCE | 2 menit | CORE |
| 35 | Demo 2 — Scenario 2 live: block, diagnose, recover | DEMONSTRATION | TERMINAL / CLI · VS CODE · STREAMLIT UI | — | 6 menit | CORE |
| 36 | M2 lens — check SQL: grain, then joins, then numbers | INVESTIGATE · MODULE LENS | — | — | 2 menit | CORE |
| 37 | Orchestration lens — Airflow runs the same 19 tasks | INVESTIGATE · MODULE LENS | WRITES LAB DB · TRAINER-AUTHORISED | — | 2 menit | CORE |
| 38 | Observability lens — did it run, is data fresh, act? | INVESTIGATE · MODULE LENS | STARTS SERVICES · TRAINER · TRAINER REFERENCE | — | 2 menit | CORE |
| 39 | Governance lens — verify controls, not just list them | INVESTIGATE · MODULE LENS | WRITES LAB DB · TRAINER-AUTHORISED · TRAINER REFERENCE | — | 2 menit | CORE |
| 40 | Streamlit pages for M7 — results, not the pipeline | INVESTIGATE | STREAMLIT UI | — | 1,5 menit | CORE |
| 41 | Knowledge check 2 — the scenarios | CHECK YOUR UNDERSTANDING | — | — | 5 menit | CORE |
| 42 | Acceptance: never 'passed' without evidence | DEMONSTRATE | — | — | 3 menit | CORE |
| 43 | Hand-over for M8: six short evidence blocks | DEMONSTRATE | — | — | 2 menit | CORE |
| 44 | When something breaks: diagnose safely, fall back honestly | DEMONSTRATE | — | — | 1 menit (rujukan selama workshop) | CORE |
| 45 | What you built and validated — and what M8 will ask | DEMONSTRATE | — | — | 3 menit | CORE |
| 46 | References | REFERENCES   ·   OPTIONAL | — | — | 0 menit (opsional) | OPSIONAL |

## Slide 1 — M7 — End-to-End Project (Workshop)

| Field | Isi |
|---|---|
| Section | — |
| Tujuan | Membuka workshop M7. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | — |
| Sumber (footer) | — |
| Durasi | 0,5 menit |
| Core / Opsional | CORE |
| Transisi | Apa output resmi hari ini. |

## Slide 2 — Today's output: a working, governed prototype

| Field | Isi |
|---|---|
| Section | UNDERSTAND |
| Tujuan | Peserta paham apa yang harus dihasilkan dalam 90 menit. |
| Aktivitas peserta | bentuk kelompok 3–5 orang; tentukan laptop runner. |
| Chip konteks eksekusi | — |
| Tag bukti | — |
| Sumber (footer) | Project: 17_Praktikum/M7_Workshop/LAB.md · 11_End_To_End_Workshop/README.md |
| Durasi | 1,5 menit |
| Core / Opsional | CORE |
| Transisi | Skenario bisnisnya. |

## Slide 3 — A life insurer needs trusted claims data — fast, observable and safe

| Field | Isi |
|---|---|
| Section | UNDERSTAND |
| Tujuan | Mulai dari masalah bisnis, bukan dari teknologi. |
| Aktivitas peserta | pilih skenario utama (rekomendasi LAB: kelompok 1–2 → B, 3–4 → D, 5 → C, cepat → G). |
| Chip konteks eksekusi | — |
| Tag bukti | — |
| Sumber (footer) | Project: 03_Database_Setup/sql/02_source_tables.sql · 17_Praktikum/M7_Workshop/LAB.md (scenarios A–G) · msig_de/simulator.py |
| Durasi | 1,5 menit |
| Core / Opsional | CORE |
| Transisi | Tujuan belajar M7. |

## Slide 4 — M7 goal: run one incident from healthy run to safe recovery

| Field | Isi |
|---|---|
| Section | UNDERSTAND |
| Tujuan | Menyepakati lima tujuan belajar M7 (LAB §2). |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | — |
| Sumber (footer) | 17_Praktikum/M7_Workshop/LAB.md §1–§2 · 16_Technical_Documentation/EXECUTION_LIFECYCLES.md (Lifecycle F) |
| Durasi | 1 menit |
| Core / Opsional | CORE |
| Transisi | Bagaimana M1–M6 menyatu dalam satu run. |

## Slide 5 — Integration recap: every module is a task in the same run

| Field | Isi |
|---|---|
| Section | UNDERSTAND |
| Tujuan | Menghubungkan setiap modul sebelumnya dengan task nyata di pipeline. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | — |
| Sumber (footer) | msig_de/pipeline.py (MAIN_TASKS, FAILURE_TASKS) · msig_de/runtime.py (run_task) · msig_de/db.py (role_session) |
| Durasi | 2 menit |
| Core / Opsional | CORE |
| Transisi | Kebutuhan bisnis → kemampuan teknis. |

## Slide 6 — Every business need maps to a capability that already exists

| Field | Isi |
|---|---|
| Section | UNDERSTAND |
| Tujuan | Menunjukkan bahwa setiap kebutuhan bisnis sudah punya komponen. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | — |
| Sumber (footer) | Project: PROJECT_STATUS.md (component status) |
| Durasi | 1,5 menit |
| Core / Opsional | CORE |
| Transisi | Arsitektur lengkap. |

## Slide 7 — One pipeline: data flow, quality gate, three AI roles, controls around it

| Field | Isi |
|---|---|
| Section | DESIGN |
| Tujuan | Peserta memahami arsitektur sebelum menelusuri satu klaim. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | — |
| Sumber (footer) | Project: 09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py · msig_de/pipeline.py |
| Durasi | 3 menit |
| Core / Opsional | CORE |
| Transisi | Teknologi yang benar-benar dipakai. |

## Slide 8 — Technology stack and where each module shows up

| Field | Isi |
|---|---|
| Section | DESIGN |
| Tujuan | Peserta tahu teknologi yang benar-benar dipakai dan statusnya. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | — |
| Sumber (footer) | Project: PROJECT_STATUS.md · requirements.txt · 12_Application/app.py |
| Durasi | 1,5 menit |
| Core / Opsional | CORE |
| Transisi | Schema dan folder. |

## Slide 9 — Five schemas and the folders you will touch

| Field | Isi |
|---|---|
| Section | DESIGN |
| Tujuan | Peserta tahu di mana data dan file berada. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | — |
| Sumber (footer) | Project: 03_Database_Setup/sql/01–06 · 08_AI_Integration/models/<model>/<version>/model.joblib |
| Durasi | 1,5 menit |
| Core / Opsional | CORE |
| Transisi | Perjalanan satu klaim. |

## Slide 10 — One claim's journey: 10 stages = 19 tasks, in code order

| Field | Isi |
|---|---|
| Section | CLAIM JOURNEY |
| Tujuan | Menunjukkan urutan nyata 19 task sebagai 10 tahap bisnis. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | — |
| Sumber (footer) | msig_de/pipeline.py MAIN_TASKS (19) + gate_branch · 09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py |
| Durasi | 2 menit |
| Core / Opsional | CORE |
| Transisi | Detail tahap 1–4 dengan nilai nyata klaim 18127. |

## Slide 11 — Journey 1/3 — Source → Ingestion → Staging

| Field | Isi |
|---|---|
| Section | CLAIM JOURNEY · ACTUAL EVIDENCE |
| Tujuan | Menelusuri klaim 18127 dari source sampai staging dengan nilai nyata. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | ACTUAL EVIDENCE |
| Sumber (footer) | 16_Technical_Documentation/WORKED_EXAMPLES.md Example A · monitoring.task_runs / watermark_pending / dq_results (read-only SQL 2026-12-13) · run inc_20261211T072338_5d9da6 |
| Durasi | 2 menit |
| Core / Opsional | CORE |
| Transisi | Validasi, anomali, dan gate. |

## Slide 12 — Journey 2/3 — Validation → Anomaly → Quality Gate

| Field | Isi |
|---|---|
| Section | CLAIM JOURNEY · ACTUAL EVIDENCE |
| Tujuan | Menunjukkan keputusan kualitas untuk klaim yang sama. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | ACTUAL EVIDENCE |
| Sumber (footer) | 16_Technical_Documentation/WORKED_EXAMPLES.md Example A · monitoring.task_runs / watermark_pending / dq_results (read-only SQL 2026-12-13) · run inc_20261211T072338_5d9da6 |
| Durasi | 2 menit |
| Core / Opsional | CORE |
| Transisi | Risk, warehouse, rekonsiliasi, monitoring. |

## Slide 13 — Journey 3/3 — Risk → Warehouse → Reconcile → Monitoring

| Field | Isi |
|---|---|
| Section | CLAIM JOURNEY · ACTUAL EVIDENCE |
| Tujuan | Menyelesaikan perjalanan: skor, publish, rekonsiliasi, checkpoint. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | ACTUAL EVIDENCE |
| Sumber (footer) | 16_Technical_Documentation/WORKED_EXAMPLES.md Example A · monitoring.task_runs / watermark_pending / dq_results (read-only SQL 2026-12-13) · run inc_20261211T072338_5d9da6 |
| Durasi | 2 menit |
| Core / Opsional | CORE |
| Transisi | Bagaimana kode memutuskan SUCCESS / BLOCKED / FAILED. |

## Slide 14 — How run_pipeline() ends: SUCCESS, BLOCKED or FAILED

| Field | Isi |
|---|---|
| Section | CLAIM JOURNEY · CODE |
| Tujuan | Membaca kode run_pipeline secara bertahap. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | — |
| Sumber (footer) | msig_de/pipeline.py · run_pipeline() (simplified excerpt, logging and try/except of failure-path tasks omitted) |
| Durasi | 2 menit |
| Core / Opsional | CORE |
| Transisi | Demo penelusuran read-only. |

## Slide 15 — Demo 1 — Trace claim 18127 through run A (read-only)

| Field | Isi |
|---|---|
| Section | DEMONSTRATION |
| Tujuan | Mendemonstrasikan penelusuran satu run tanpa menulis apa pun. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | VS CODE · STREAMLIT UI · DATABASE CLIENT |
| Tag bukti | — |
| Sumber (footer) | WORKED_EXAMPLES.md Example A · 12_Application/views/16_pipeline_steps.py, 20_run_trace.py |
| Durasi | 5 menit |
| Core / Opsional | CORE |
| Transisi | Knowledge check 1. |

## Slide 16 — Knowledge check 1 — the journey

| Field | Isi |
|---|---|
| Section | CHECK YOUR UNDERSTANDING |
| Tujuan | Menguji pemahaman alur sebelum praktik. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | — |
| Sumber (footer) | — |
| Durasi | 4 menit |
| Core / Opsional | CORE |
| Transisi | Cek kesiapan lingkungan. |

## Slide 17 — Readiness check: green before you start

| Field | Isi |
|---|---|
| Section | PREPARE |
| Tujuan | Tidak ada kelompok yang mulai dengan lingkungan rusak. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | — |
| Sumber (footer) | Project: 17_Praktikum/00_Persiapan/PERSIAPAN.md · 17_Praktikum/M1_Fundamentals/LAB.md |
| Durasi | 2 menit |
| Core / Opsional | CORE |
| Transisi | Di mana setiap aksi dijalankan. |

## Slide 18 — Where each action runs — and which ones write to the lab DB

| Field | Isi |
|---|---|
| Section | PREPARE |
| Tujuan | Membedakan konteks eksekusi dan menandai aksi yang menulis database. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | TERMINAL / CLI · VS CODE · STREAMLIT UI · AIRFLOW UI · GRAFANA UI |
| Tag bukti | — |
| Sumber (footer) | 17_Praktikum/M7_Workshop/LAB.md (Database impact per exercise) · 12_Application/views/12_scenarios.py · 09_Airflow_Orchestration/airflow.sh · 13_Infrastructure/native/observability.sh |
| Durasi | 2 menit |
| Core / Opsional | CORE |
| Transisi | Roadmap workshop. |

## Slide 19 — Workshop roadmap: LAB M7.1–M7.14 as one incident loop

| Field | Isi |
|---|---|
| Section | PREPARE |
| Tujuan | Peserta tahu urutan LAB M7.1–M7.14 dan pembagian peran. |
| Aktivitas peserta | isi bagian 1–2 lembar kerja (prediksi) — 5 menit. |
| Chip konteks eksekusi | — |
| Tag bukti | — |
| Sumber (footer) | 17_Praktikum/M7_Workshop/LAB.md §7 (exercise table, minutes, database impact) |
| Durasi | 3 menit |
| Core / Opsional | CORE |
| Transisi | Matriks tujuh skenario. |

## Slide 20 — Seven scenarios: trigger and recorded evidence

| Field | Isi |
|---|---|
| Section | SCENARIOS |
| Tujuan | Memberi peta tujuh skenario dan bukti yang tersedia. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | ACTUAL EVIDENCE · EXPECTED OUTPUT |
| Sumber (footer) | 11_End_To_End_Workshop/step20_run_end_to_end.py · msig_de/simulator.py (5 injections) · msig_de/pipeline.py maybe_inject · 15_Execution_Evidence/11_scenarios/scenario_summary.md |
| Durasi | 2 menit |
| Core / Opsional | CORE |
| Transisi | Scenario 1 — run sehat. |

## Slide 21 — Scenario 1 — Successful run: a normal business day

| Field | Isi |
|---|---|
| Section | SCENARIO 1/7 · SUCCESSFUL RUN · SETUP |
| Tujuan | Menjalankan baseline sehat (LAB M7.3). |
| Aktivitas peserta | — |
| Chip konteks eksekusi | TERMINAL / CLI · VS CODE · WRITES LAB DB · TRAINER-AUTHORISED |
| Tag bukti | EXPECTED OUTPUT |
| Sumber (footer) | 17_Praktikum/M7_Workshop/LAB.md M7.3 · 04_Data_Engineering_Fundamentals/step05_incremental_load.py · step20 scenario_A() |
| Durasi | 1,5 menit |
| Core / Opsional | CORE |
| Transisi | Hasil aktual run A. |

## Slide 22 — Scenario 1 — Result: published, reconciled, checkpointed

| Field | Isi |
|---|---|
| Section | SCENARIO 1/7 · SUCCESSFUL RUN · RESULT |
| Tujuan | Membaca bukti run sehat. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | ACTUAL EVIDENCE |
| Sumber (footer) | 15_Execution_Evidence/11_scenarios/scenario_A.json · WORKED_EXAMPLES.md Example A |
| Durasi | 1,5 menit |
| Core / Opsional | CORE |
| Transisi | Scenario 2 — feed rusak. |

## Slide 23 — Scenario 2 — Data-quality failure: a corrupted claims feed

| Field | Isi |
|---|---|
| Section | SCENARIO 2/7 · DQ FAILURE · SETUP |
| Tujuan | Menyuntikkan kegagalan kualitas data (LAB M7.4 B, M7.5). |
| Aktivitas peserta | — |
| Chip konteks eksekusi | TERMINAL / CLI · VS CODE · WRITES LAB DB · TRAINER-AUTHORISED |
| Tag bukti | EXPECTED OUTPUT |
| Sumber (footer) | 17_Praktikum/M7_Workshop/LAB.md M7.4–M7.5 · msig_de/simulator.py · msig_de/quality.py |
| Durasi | 1,5 menit |
| Core / Opsional | CORE |
| Transisi | Hasil aktual skenario B. |

## Slide 24 — Scenario 2 — Result: batch held, nothing published

| Field | Isi |
|---|---|
| Section | SCENARIO 2/7 · DQ FAILURE · RESULT |
| Tujuan | Menjelaskan keputusan gate dengan rule dan angka. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | ACTUAL EVIDENCE |
| Sumber (footer) | 15_Execution_Evidence/11_scenarios/scenario_B.json · WORKED_EXAMPLES.md Example B · runs/inc_20261211T072342_b14c06/gate.json |
| Durasi | 2 menit |
| Core / Opsional | CORE |
| Transisi | Scenario 3 — data terlambat. |

## Slide 25 — Scenario 3 — Late-arriving data: claims submitted weeks ago

| Field | Isi |
|---|---|
| Section | SCENARIO 3/7 · LATE-ARRIVING DATA · SETUP |
| Tujuan | Membahas data yang datang terlambat (late-arriving). |
| Aktivitas peserta | — |
| Chip konteks eksekusi | TERMINAL / CLI · VS CODE · WRITES LAB DB · TRAINER-AUTHORISED |
| Tag bukti | EXPECTED OUTPUT |
| Sumber (footer) | msig_de/simulator.py simulate_batch(inject='late_batch') · msig_de/anomaly.py BATCH_SQL (is_late = arrival − submission > 3 d) · no step20 scenario records late_batch |
| Durasi | 1,5 menit |
| Core / Opsional | CORE |
| Transisi | Bukti aktual dari run A. |

## Slide 26 — Scenario 3 — Result: late claims captured in run A

| Field | Isi |
|---|---|
| Section | SCENARIO 3/7 · LATE-ARRIVING DATA · RESULT |
| Tujuan | Membuktikan data terlambat tertangkap, dengan bukti nyata. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | ACTUAL EVIDENCE |
| Sumber (footer) | read-only SQL on staging.stg_claims, warehouse.fact_claim, monitoring.batch_metrics (2026-12-13) · 04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql |
| Durasi | 2 menit |
| Core / Opsional | CORE |
| Transisi | Scenario 4 — anomali batch. |

## Slide 27 — Scenario 4 — Batch anomaly: volume ×4 or an empty day

| Field | Isi |
|---|---|
| Section | SCENARIO 4/7 · BATCH ANOMALY · SETUP |
| Tujuan | Menyuntikkan anomali volume (LAB M7.4 C1/C2, M7.6). |
| Aktivitas peserta | — |
| Chip konteks eksekusi | TERMINAL / CLI · VS CODE · WRITES LAB DB · TRAINER-AUTHORISED |
| Tag bukti | EXPECTED OUTPUT |
| Sumber (footer) | 17_Praktikum/M7_Workshop/LAB.md M7.4, M7.6 · msig_de/anomaly_model.py infer() · 13_Infrastructure/prometheus/alert_rules.yml |
| Durasi | 1,5 menit |
| Core / Opsional | CORE |
| Transisi | Hasil aktual skenario C. |

## Slide 28 — Scenario 4 — Result: flagged for review, still published

| Field | Isi |
|---|---|
| Section | SCENARIO 4/7 · BATCH ANOMALY · RESULT |
| Tujuan | Membaca dua detektor yang tidak sepakat. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | ACTUAL EVIDENCE |
| Sumber (footer) | 15_Execution_Evidence/11_scenarios/scenario_C.json · thresholds from monitoring.anomaly_results (read-only SQL 2026-12-13) |
| Durasi | 2 menit |
| Core / Opsional | CORE |
| Transisi | Scenario 5 — kegagalan teknis. |

## Slide 29 — Scenario 5 — Technical failure: retry, or stop safely

| Field | Isi |
|---|---|
| Section | SCENARIO 5/7 · TECHNICAL FAILURE · SETUP |
| Tujuan | Menyuntikkan kegagalan teknis (LAB M7.4 D1/D2, M7.7). |
| Aktivitas peserta | — |
| Chip konteks eksekusi | TERMINAL / CLI · VS CODE · WRITES LAB DB · TRAINER-AUTHORISED |
| Tag bukti | EXPECTED OUTPUT |
| Sumber (footer) | 17_Praktikum/M7_Workshop/LAB.md M7.4, M7.7 · msig_de/pipeline.py (maybe_inject, NO_RETRY) · config.yaml pipeline.retry |
| Durasi | 1,5 menit |
| Core / Opsional | CORE |
| Transisi | Hasil aktual skenario D. |

## Slide 30 — Scenario 5 — Result: retried once, or failed atomically

| Field | Isi |
|---|---|
| Section | SCENARIO 5/7 · TECHNICAL FAILURE · RESULT |
| Tujuan | Membaca timeline task dan bukti atomik. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | ACTUAL EVIDENCE |
| Sumber (footer) | 15_Execution_Evidence/11_scenarios/scenario_D.json · msig_de/pipeline.py NO_RETRY · 00_Project_Configuration/config.yaml |
| Durasi | 2 menit |
| Core / Opsional | CORE |
| Transisi | Scenario 6 — diagnosis LLM. |

## Slide 31 — Scenario 6 — LLM diagnosis: a draft for the on-call engineer

| Field | Isi |
|---|---|
| Section | SCENARIO 6/7 · LLM DIAGNOSIS · SETUP |
| Tujuan | Membaca diagnosis LLM sebagai asisten investigasi (LAB M7.9). |
| Aktivitas peserta | — |
| Chip konteks eksekusi | TERMINAL / CLI · VS CODE · WRITES LAB DB · TRAINER-AUTHORISED |
| Tag bukti | EXPECTED OUTPUT |
| Sumber (footer) | 17_Praktikum/M7_Workshop/LAB.md M7.9 · msig_de/llm.py (DiagnosisModel) · msig_de/security.py |
| Durasi | 1,5 menit |
| Core / Opsional | CORE |
| Transisi | Hasil aktual diagnosis. |

## Slide 32 — Scenario 6 — Result: valid draft, injection filtered

| Field | Isi |
|---|---|
| Section | SCENARIO 6/7 · LLM DIAGNOSIS · RESULT |
| Tujuan | Membuktikan sanitasi, netralisasi injeksi, dan validasi output. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | ACTUAL EVIDENCE |
| Sumber (footer) | WORKED_EXAMPLES.md Example E · 15_Execution_Evidence/11_scenarios/scenario_D.json (llm, llm_diagnosis) |
| Durasi | 2 menit |
| Core / Opsional | CORE |
| Transisi | Scenario 7 — safe rerun. |

## Slide 33 — Scenario 7 — Safe rerun: publish held data exactly once

| Field | Isi |
|---|---|
| Section | SCENARIO 7/7 · SAFE RERUN · SETUP |
| Tujuan | Memulihkan dengan mekanisme yang ada (LAB M7.11–M7.12). |
| Aktivitas peserta | — |
| Chip konteks eksekusi | TERMINAL / CLI · VS CODE · WRITES LAB DB · TRAINER-AUTHORISED |
| Tag bukti | EXPECTED OUTPUT |
| Sumber (footer) | 17_Praktikum/M7_Workshop/LAB.md M7.11–M7.12 · msig_de/warehouse.py commit_watermark · step05_incremental_load.py --rerun |
| Durasi | 1,5 menit |
| Core / Opsional | CORE |
| Transisi | Hasil aktual pemulihan. |

## Slide 34 — Scenario 7 — Result: held changes published once

| Field | Isi |
|---|---|
| Section | SCENARIO 7/7 · SAFE RERUN · RESULT |
| Tujuan | Membuktikan pemulihan aman dengan angka. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | ACTUAL EVIDENCE |
| Sumber (footer) | 15_Execution_Evidence/11_scenarios/scenario_B.json, scenario_D.json · WORKED_EXAMPLES.md B.4 (watermark_pending) |
| Durasi | 2 menit |
| Core / Opsional | CORE |
| Transisi | Demo langsung skenario 2. |

## Slide 35 — Demo 2 — Scenario 2 live: block, diagnose, recover

| Field | Isi |
|---|---|
| Section | DEMONSTRATION |
| Tujuan | Demo trainer: blokir, diagnosis, pulihkan. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | TERMINAL / CLI · VS CODE · STREAMLIT UI |
| Tag bukti | — |
| Sumber (footer) | 17_Praktikum/M7_Workshop/LAB.md M7.4–M7.12 · 04_Data_Engineering_Fundamentals/step05_incremental_load.py |
| Durasi | 6 menit |
| Core / Opsional | CORE |
| Transisi | Lensa per modul untuk investigasi. |

## Slide 36 — M2 lens — check SQL: grain, then joins, then numbers

| Field | Isi |
|---|---|
| Section | INVESTIGATE · MODULE LENS |
| Tujuan | Lensa M2: memeriksa SQL sebelum memercayai angka. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | — |
| Sumber (footer) | Project: 05_AI_Assisted_SQL/ · 04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql · 14_Testing/tests/test_sql_correctness.py |
| Durasi | 2 menit |
| Core / Opsional | CORE |
| Transisi | Lensa orkestrasi. |

## Slide 37 — Orchestration lens — Airflow runs the same 19 tasks

| Field | Isi |
|---|---|
| Section | INVESTIGATE · MODULE LENS |
| Tujuan | Lensa orkestrasi: DAG menjalankan 19 task yang sama. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | WRITES LAB DB · TRAINER-AUTHORISED |
| Tag bukti | — |
| Sumber (footer) | Project: 09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py · 09_Airflow_Orchestration/README.md · 15_Execution_Evidence/screenshots/airflow_main_dag_graph.png · Apache Airflow docs (DAGs, trigger rules) |
| Durasi | 2 menit |
| Core / Opsional | CORE |
| Transisi | Lensa observability. |

## Slide 38 — Observability lens — did it run, is data fresh, act?

| Field | Isi |
|---|---|
| Section | INVESTIGATE · MODULE LENS |
| Tujuan | Lensa observability: monitoring untuk keputusan. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | STARTS SERVICES · TRAINER · TRAINER REFERENCE |
| Tag bukti | — |
| Sumber (footer) | Project: 13_Infrastructure/native/observability.sh · 07_Pipeline_Reliability/ · 15_Execution_Evidence/screenshots/grafana_01_pipeline_overview.png, grafana_05_ai_incidents.png · Prometheus & Grafana docs |
| Durasi | 2 menit |
| Core / Opsional | CORE |
| Transisi | Lensa governance. |

## Slide 39 — Governance lens — verify controls, not just list them

| Field | Isi |
|---|---|
| Section | INVESTIGATE · MODULE LENS |
| Tujuan | Lensa governance: memverifikasi kontrol, bukan sekadar mendaftar. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | WRITES LAB DB · TRAINER-AUTHORISED · TRAINER REFERENCE |
| Tag bukti | — |
| Sumber (footer) | Project: 10_AI_Governance_Security/ · 15_Execution_Evidence/11_scenarios/scenario_F.json · 15_Execution_Evidence/12_application/screenshots/governance_audit.png · M6_Governance_Checklist.md |
| Durasi | 2 menit |
| Core / Opsional | CORE |
| Transisi | Peta halaman Streamlit. |

## Slide 40 — Streamlit pages for M7 — results, not the pipeline

| Field | Isi |
|---|---|
| Section | INVESTIGATE |
| Tujuan | Peserta memakai halaman Streamlit yang tepat untuk setiap langkah. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | STREAMLIT UI |
| Tag bukti | — |
| Sumber (footer) | 12_Application/app.py (SECTIONS) · 12_Application/views/12_scenarios.py · 16_Technical_Documentation/STREAMLIT_END_TO_END_TRACEABILITY.md |
| Durasi | 1,5 menit |
| Core / Opsional | CORE |
| Transisi | Knowledge check 2. |

## Slide 41 — Knowledge check 2 — the scenarios

| Field | Isi |
|---|---|
| Section | CHECK YOUR UNDERSTANDING |
| Tujuan | Menguji pemahaman skenario. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | — |
| Sumber (footer) | — |
| Durasi | 5 menit |
| Core / Opsional | CORE |
| Transisi | Kriteria penerimaan. |

## Slide 42 — Acceptance: never 'passed' without evidence

| Field | Isi |
|---|---|
| Section | DEMONSTRATE |
| Tujuan | Penerimaan prototipe berbasis bukti. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | — |
| Sumber (footer) | Deliverable: M7_Working_Prototype_Acceptance_Checklist.md |
| Durasi | 3 menit |
| Core / Opsional | CORE |
| Transisi | Serah terima ke M8. |

## Slide 43 — Hand-over for M8: six short evidence blocks

| Field | Isi |
|---|---|
| Section | DEMONSTRATE |
| Tujuan | Kelompok siap untuk M8 tanpa dokumentasi berlebihan. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | — |
| Sumber (footer) | Deliverable: M7_Participant_Deliverable_Template.md · Project: 17_Praktikum/M7_Workshop/latihan/m7_lembar_kerja_kelompok.md · M8_Participant_Final_Presentation_Template.pptx |
| Durasi | 2 menit |
| Core / Opsional | CORE |
| Transisi | Troubleshooting. |

## Slide 44 — When something breaks: diagnose safely, fall back honestly

| Field | Isi |
|---|---|
| Section | DEMONSTRATE |
| Tujuan | Workshop tetap berjalan saat lingkungan bermasalah. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | — |
| Sumber (footer) | Project: 16_Technical_Documentation/troubleshooting.md · 17_Praktikum/00_Persiapan/PERSIAPAN.md · Deliverable: M7_Workshop_Troubleshooting_Guide.md |
| Durasi | 1 menit (rujukan selama workshop) |
| Core / Opsional | CORE |
| Transisi | Ringkasan dan M8. |

## Slide 45 — What you built and validated — and what M8 will ask

| Field | Isi |
|---|---|
| Section | DEMONSTRATE |
| Tujuan | Menutup M7 dan menyiapkan M8. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | — |
| Sumber (footer) | Next: M8_Participant_Final_Presentation_Template.pptx |
| Durasi | 3 menit |
| Core / Opsional | CORE |
| Transisi | Istirahat, lalu M8 — Presentation & Discussion. |

## Slide 46 — References

| Field | Isi |
|---|---|
| Section | REFERENCES   ·   OPTIONAL |
| Tujuan | Daftar rujukan. |
| Aktivitas peserta | — |
| Chip konteks eksekusi | — |
| Tag bukti | — |
| Sumber (footer) | — |
| Durasi | 0 menit (opsional) |
| Core / Opsional | OPSIONAL |
| Transisi | Akhir deck. |
