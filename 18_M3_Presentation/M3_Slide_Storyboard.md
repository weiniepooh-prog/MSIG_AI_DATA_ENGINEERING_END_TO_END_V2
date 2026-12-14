# M3 — Data Quality & Anomaly Detection · Slide Storyboard

Deck: `M3_Data_Quality_and_Anomaly_Detection_MSIG.pptx` · **40 slide** · 16:9 · 90 menit (termasuk praktik terpandu 20 menit). Versi Bahasa Indonesia: `M3_Data_Quality_and_Anomaly_Detection_MSIG_ID.pptx` (urutan, layout, dan notes identik).
Diringkas dari 58 slide (13 Des 2026, GUIDE ADDENDUM 3: maks. 40 slide, judul 30 pt satu baris, body 18 pt, tabel/kode ≥ 16 pt). Kolom *Slide v58* menunjukkan slide versi sebelumnya yang digabung; detailnya dipindah ke speaker notes (blok 'DETAIL TAMBAHAN') dan Trainer guide §10.
Alur: WHY (1–3) → WHAT (4–8) → HOW profiling & rules (9–17) → statistik & AI (18–26) → training/inference/evaluasi (27–30) → gate (31–32) → demo (33–35) → cek (36) → praktik (37) → output (38–40).

| # | Judul (EN) | Judul (ID) | Bagian | Menit | Slide v58 |
|---|---|---|---|---:|---|
| 1 | M3 — Data Quality & Anomaly Detection | M3 — Data Quality & Anomaly Detection | Cover | 0,5 | 1 |
| 2 | What you will learn, and where M3 runs | Yang Anda pelajari, dan posisi M3 | Introduction · Objectives | 2 | 2, 3 |
| 3 | A green pipeline can still publish wrong data | Pipeline hijau pun bisa menerbitkan data salah | A. Business Context | 2 | 4, 5 |
| 4 | Data quality = fitness for use, in 7 dimensions | Data quality = kelayakan pakai, dalam 7 dimensi | B. Data Quality Fundamentals | 2 | 6, 7, 8 |
| 5 | Invalid is not the same as unusual | Tidak valid tidak sama dengan tidak biasa | B. Data Quality Fundamentals | 2 | 9 |
| 6 | Five controls that are often confused | Lima kontrol yang sering tertukar | B. Data Quality Fundamentals | 2,5 | 10 |
| 7 | One real batch through the five controls | Satu batch nyata melalui lima kontrol | B. Data Quality Fundamentals | 2 | 11 |
| 8 | Four quality checkpoints in every run | Empat quality checkpoint di setiap run | C. Quality Checkpoints | 2 | 12 |
| 9 | Profiling describes; it does not decide | Profiling menggambarkan, bukan memutuskan | D. Data Profiling | 2,5 | 13, 14, 15, 16 |
| 10 | From a profiling finding to an approved rule | Dari temuan profiling ke rule yang disetujui | D. Data Profiling | 2 | 17, 21 |
| 11 | Rule types in the project catalog | Jenis rule dalam katalog proyek | E. Rule-Based Validation | 1,5 | 18, 24 |
| 12 | Anatomy of a rule in msig_de/quality.py | Anatomi rule di msig_de/quality.py | E. Rule-Based Validation | 2 | 19 |
| 13 | Rule anatomy on sample data: fired → gate | Anatomi rule pada data sampel: fired → gate | E. Rule-Based Validation | 2 | 20 |
| 14 | Lab M3.3 CLM_LATE_REPORTING: recorded, not rejected | Lab M3.3 CLM_LATE_REPORTING: dicatat, bukan ditolak | E. Rule-Based Validation · Lab M3.3 | 2,5 | 22 |
| 15 | Great Expectations: declarative batch checks | Great Expectations: cek batch deklaratif | E. Rule-Based Validation | 2 | 23 |
| 16 | Severity policy and escalation to CRITICAL | Kebijakan severity dan eskalasi ke CRITICAL | E. Rule-Based Validation | 2,5 | 25, 26 |
| 17 | Worked example B: 13 of 72 fail, batch blocked | Contoh B: 13 dari 72 gagal, batch diblokir | E. Rule-Based Validation | 2,5 | 27 |
| 18 | Baselines: what normal looks like for each day | Baseline: seperti apa kondisi normal tiap hari | F. Statistical Anomaly Detection | 2 | 29, 30 |
| 19 | Z-score vs robust z: masking on 28 Jul | Z-score vs robust z: masking pada 28 Jul | F. Statistical Anomaly Detection | 2,5 | 31, 32, 33 |
| 20 | When statistics are enough, and when ML helps | Kapan statistik cukup, dan kapan ML membantu | G. Ai-Based Anomaly Detection | 2 | 34, 35 |
| 21 | Features: one row per arrival day | Feature: satu baris per hari tiba | H. Feature Engineering | 2 | 36 |
| 22 | Training set: chronological split, never random | Training set: split kronologis, bukan acak | H. Feature Engineering | 2 | 37 |
| 23 | Isolation Forest: outliers are easy to isolate | Isolation Forest: outlier mudah diisolasi | I. Isolation Forest | 2 | 38, 42 |
| 24 | Why the project flips decision_function() | Mengapa proyek membalik decision_function() | I. Isolation Forest | 2 | 39 |
| 25 | Threshold = quantile of training scores | Threshold = quantile score training | I. Isolation Forest | 2 | 40 |
| 26 | Actual IF scores: most days are negative | Score IF aktual: mayoritas hari negatif | I. Isolation Forest | 1,5 | 41 |
| 27 | Training learns history; inference scores runs | Training belajar histori; inference menilai run | J. Training Vs Inference | 2 | 43 |
| 28 | Worked example C: detectors disagree, run publishes | Contoh C: detector tak sepakat, run tetap publish | J. Training Vs Inference | 2,5 | 44 |
| 29 | Model performance: evidence and limits | Performa model: bukti dan batasan | K. Evaluation | 2 | 45, 46 |
| 30 | Threshold calibration: sensitivity vs workload | Kalibrasi threshold: sensitivitas vs beban kerja | K. Evaluation | 1,5 | 47 |
| 31 | decide_gate(): only rule results decide | decide_gate(): hanya hasil rule memutuskan | L. Quality Gate & Quarantine | 2 | 49 |
| 32 | Quarantine keeps evidence; reprocessing is per batch | Quarantine menyimpan bukti; reprocessing per batch | L. Quality Gate & Quarantine | 1,5 | 50, 51 |
| 33 | Demo 1 — Rules and gate on the latest FULL run | Demo 1 — Rules dan gate pada FULL run terbaru | N. Demonstration | 0 (demo di slot praktik) | 52 |
| 34 | Demo 2 — Anomaly scores and human review | Demo 2 — Anomaly score dan review manusia | N. Demonstration | 0 (demo di slot praktik) | 53 |
| 35 | Demo 3 — Tracing a blocked batch (scenario B) | Demo 3 — Telusuri batch terblokir (skenario B) | N. Demonstration | 0 (demo di slot praktik) | 54 |
| 36 | Knowledge check | Knowledge check | Knowledge Check | 3 | 28, 48, 57 (Q) |
| 37 | Guided practice (20 min): Lab M3.3 hands-on | Praktik terpandu (20 menit): Lab M3.3 hands-on | N. Guided Practice | 20 | 55 |
| 38 | Data Quality Checklist: requirement → control | Data Quality Checklist: kebutuhan → kontrol | O. Data Quality Checklist | 1,5 | 56 |
| 39 | Key takeaways and next: M4 | Poin kunci & berikutnya: M4 | P. Summary | 1,5 | 57 |
| 40 | References | Referensi | References | 0 | 58 |

---

## Slide 1 — M3 — Data Quality & Anomaly Detection

- **Bagian:** Cover · **Durasi:** 0,5 menit · **Slide v58:** 1
- **Tujuan belajar:** Membuka M3 dan menyambungkan dengan M2.
- **Visual:** teks/diagram
- **Sumber:** —
- **Transisi:** Mari lihat pertanyaan sentral dan rencana 90 menit.

## Slide 2 — What you will learn, and where M3 runs

- **Bagian:** Introduction · Objectives · **Durasi:** 2 menit · **Slide v58:** 2, 3
- **Tujuan belajar:** Peserta tahu lima kemampuan yang diharapkan setelah M3, pertanyaan sentral modul, dan posisi M3 di pipeline.
- **Visual:** teks/diagram
- **Sumber:** 17_Praktikum/M3_Data_Quality_Anomaly/LAB.md; msig_de/pipeline.py (MAIN_TASKS)
- **Transisi:** Mulai dari risiko bisnis: pipeline hijau belum tentu data benar.

## Slide 3 — A green pipeline can still publish wrong data

- **Bagian:** A. Business Context · **Durasi:** 2 menit · **Slide v58:** 4, 5
- **Tujuan belajar:** Peserta paham bahwa status run SUCCESS (M4) dan query benar (M2) belum menjamin data benar (M3).
- **Visual:** tabel; chip: ACTUAL EVIDENCE
- **Sumber:** 15_Execution_Evidence/04_fundamentals/step04_full_load_stdout.json; outputs/dq/dq_report_dag1_basic_etl__143409.json (17,633 claim rows evaluated)
- **Transisi:** Lalu apa arti 'kualitas data'?

## Slide 4 — Data quality = fitness for use, in 7 dimensions

- **Bagian:** B. Data Quality Fundamentals · **Durasi:** 2 menit · **Slide v58:** 6, 7, 8
- **Tujuan belajar:** Peserta memahami kualitas data sebagai 'fitness for use' dan tujuh dimensi yang diukur di proyek.
- **Visual:** tabel
- **Sumber:** Wang & Strong (1996); ISO/IEC 25012:2008; DAMA-DMBOK2 (2017); 16_Technical_Documentation/data_quality_and_anomaly.md
- **Transisi:** Data yang tidak valid belum tentu tidak biasa — dan sebaliknya.

## Slide 5 — Invalid is not the same as unusual

- **Bagian:** B. Data Quality Fundamentals · **Durasi:** 2 menit · **Slide v58:** 9
- **Tujuan belajar:** Perbedaan paling penting di modul ini.
- **Visual:** teks/diagram
- **Sumber:** Chandola et al. (2009); 16_Technical_Documentation/data_quality_and_anomaly.md
- **Transisi:** Di titik mana dalam pipeline kontrol-kontrol ini dijalankan?

## Slide 6 — Five controls that are often confused

- **Bagian:** B. Data Quality Fundamentals · **Durasi:** 2,5 menit · **Slide v58:** 10
- **Tujuan belajar:** Peserta bisa membedakan lima kontrol yang paling sering tertukar.
- **Visual:** tabel
- **Sumber:** msig_de/schema_validation.py; step08_profile_data.py; msig_de/quality.py; msig_de/gx_suite.py; msig_de/anomaly_model.py
- **Transisi:** Lihat satu batch nyata melewati kelimanya.

## Slide 7 — One real batch through the five controls

- **Bagian:** B. Data Quality Fundamentals · **Durasi:** 2 menit · **Slide v58:** 11
- **Tujuan belajar:** Melihat lima kontrol bekerja pada satu batch nyata, dalam urutan task pipeline yang sebenarnya.
- **Visual:** teks/diagram; chip: ACTUAL EVIDENCE
- **Sumber:** 15_Execution_Evidence/11_scenarios/scenario_B.json; WORKED_EXAMPLES.md Example B (run inc_20261211T072342_b14c06)
- **Transisi:** Di mana saja kontrol ini ditempatkan sepanjang pipeline M1? Empat checkpoint.

## Slide 8 — Four quality checkpoints in every run

- **Bagian:** C. Quality Checkpoints · **Durasi:** 2 menit · **Slide v58:** 12
- **Tujuan belajar:** Peserta tahu di mana kontrol kualitas ditempatkan.
- **Visual:** teks/diagram
- **Sumber:** msig_de/pipeline.py (MAIN_TASKS); 15_Execution_Evidence/04_fundamentals/step04_full_load_stdout.json
- **Transisi:** Checkpoint 2 dimulai dengan memahami data: profiling.

## Slide 9 — Profiling describes; it does not decide

- **Bagian:** D. Data Profiling · **Durasi:** 2,5 menit · **Slide v58:** 13, 14, 15, 16
- **Tujuan belajar:** Peserta membedakan metadata, profiling, dan metrik kualitas, dan tahu bahwa profiling tidak memutuskan.
- **Visual:** tabel; chip: ACTUAL EVIDENCE
- **Sumber:** step08_profile_data.py; outputs/profiling/claims_full.html (ydata-profiling 4.16.1); outputs/dq/dq_report_dag1_basic_etl__143409.json
- **Transisi:** Bagaimana temuan profil menjadi rule yang disetujui?

## Slide 10 — From a profiling finding to an approved rule

- **Bagian:** D. Data Profiling · **Durasi:** 2 menit · **Slide v58:** 17, 21
- **Tujuan belajar:** Peserta tahu alur dari temuan profil ke rule yang disetujui, dan peran GenAI.
- **Visual:** teks/diagram
- **Sumber:** DAMA-DMBOK2 (2017); NIST AI RMF 1.0; msig_de/quality.py (load_extra_rules)
- **Transisi:** Jenis rule apa saja yang ada di katalog proyek?

## Slide 11 — Rule types in the project catalog

- **Bagian:** E. Rule-Based Validation · **Durasi:** 1,5 menit · **Slide v58:** 18, 24
- **Tujuan belajar:** Peserta mengenali sembilan jenis rule dan contohnya di katalog proyek.
- **Visual:** tabel
- **Sumber:** 16_Technical_Documentation/data_quality_and_anomaly.md §3–4; msig_de/quality.py; msig_de/gx_suite.py
- **Transisi:** Seperti apa satu rule di kode?

## Slide 12 — Anatomy of a rule in msig_de/quality.py

- **Bagian:** E. Rule-Based Validation · **Durasi:** 2 menit · **Slide v58:** 19
- **Tujuan belajar:** Peserta bisa membaca satu definisi rule dan tahu arti setiap field.
- **Visual:** kode/Menlo; chip: VS CODE
- **Sumber:** msig_de/quality.py (class Rule, RULES, evaluate)
- **Transisi:** Lihat apa yang terjadi pada lima baris contoh.

## Slide 13 — Rule anatomy on sample data: fired → gate

- **Bagian:** E. Rule-Based Validation · **Durasi:** 2 menit · **Slide v58:** 20
- **Tujuan belajar:** Peserta mengikuti satu batch kecil dari rule fired → severity → action → quarantine → eskalasi → keputusan gate.
- **Visual:** tabel; chip: ILLUSTRATIVE EXAMPLE
- **Sumber:** msig_de/quality.py (evaluate, decide_gate); config.yaml › data_quality; sample rows are illustrative
- **Transisi:** Siapa yang memutuskan severity sebuah rule? Itu keputusan bisnis.

## Slide 14 — Lab M3.3 CLM_LATE_REPORTING: recorded, not rejected

- **Bagian:** E. Rule-Based Validation · Lab M3.3 · **Durasi:** 2,5 menit · **Slide v58:** 22
- **Tujuan belajar:** Peserta memahami perilaku rule CLM_LATE_REPORTING (Lab M3.3) sebelum mengerjakannya, tanpa melihat solusi kode.
- **Visual:** tabel; chip: ILLUSTRATIVE EXAMPLE
- **Sumber:** 17_Praktikum/M3_Data_Quality_Anomaly/LAB.md M3.3 (criteria); msig_de/quality.py (load_extra_rules); sample rows are illustrative
- **Transisi:** Bagaimana framework deklaratif seperti Great Expectations menuliskan rule?

## Slide 15 — Great Expectations: declarative batch checks

- **Bagian:** E. Rule-Based Validation · **Durasi:** 2 menit · **Slide v58:** 23
- **Tujuan belajar:** Peserta paham konsep GX tanpa menghafal API.
- **Visual:** teks/diagram
- **Sumber:** Great Expectations GX Core docs; msig_de/gx_suite.py; requirements.lock.txt (great_expectations==1.6.4); outputs/dq/dq_report_dag1_basic_etl__143409.json
- **Transisi:** Kapan memakai SQL, Python, atau GX? (slide opsional)

## Slide 16 — Severity policy and escalation to CRITICAL

- **Bagian:** E. Rule-Based Validation · **Durasi:** 2,5 menit · **Slide v58:** 25, 26
- **Tujuan belajar:** Peserta memahami aturan eskalasi ERROR → CRITICAL dan dua syaratnya.
- **Visual:** kode/Menlo; chip: VS CODE
- **Sumber:** msig_de/quality.py (evaluate); config.yaml › data_quality; scenario_B.json
- **Transisi:** Lihat seluruh hasil run B dan keputusan gate-nya.

## Slide 17 — Worked example B: 13 of 72 fail, batch blocked

- **Bagian:** E. Rule-Based Validation · **Durasi:** 2,5 menit · **Slide v58:** 27
- **Tujuan belajar:** Membaca hasil validasi nyata sebuah batch yang diblok, dari rule sampai tindak lanjut.
- **Visual:** tabel; chip: ACTUAL EVIDENCE
- **Sumber:** 15_Execution_Evidence/11_scenarios/scenario_B.json; 13_Infrastructure/runtime/runs/inc_20261211T072342_b14c06/gate.json; WORKED_EXAMPLES.md Example B
- **Transisi:** Cek pemahaman bagian rules sebelum masuk anomali.

## Slide 18 — Baselines: what normal looks like for each day

- **Bagian:** F. Statistical Anomaly Detection · **Durasi:** 2 menit · **Slide v58:** 29, 30
- **Tujuan belajar:** Peserta memahami baseline historis, threshold tetap vs dinamis, dan tiga jenis anomali.
- **Visual:** chart native (data snapshot)
- **Sumber:** Project: monitoring.batch_metrics + ACTIVE model v20261202064039, recomputed read-only (build/extract_m3_data.py); msig_de/anomaly.py; config.yaml (rolling_window_days 28, zscore_threshold 3.0)
- **Transisi:** Bagaimana mengukur 'seberapa jauh' dari normal? Z-score vs robust z.

## Slide 19 — Z-score vs robust z: masking on 28 Jul

- **Bagian:** F. Statistical Anomaly Detection · **Durasi:** 2,5 menit · **Slide v58:** 31, 32, 33
- **Tujuan belajar:** Peserta melihat langsung kenapa proyek memakai baseline robust per hari-minggu, bukan z-score rata-rata bergerak.
- **Visual:** tabel, kode/Menlo; chip: ACTUAL EVIDENCE
- **Sumber:** msig_de/anomaly.py (build_features, statistical_detectors); monitoring.batch_metrics + ACTIVE model v20261202064039, recomputed read-only (build/extract_m3_data.py)
- **Transisi:** Kapan statistik cukup, dan kapan ML bisa menambah nilai?

## Slide 20 — When statistics are enough, and when ML helps

- **Bagian:** G. Ai-Based Anomaly Detection · **Durasi:** 2 menit · **Slide v58:** 34, 35
- **Tujuan belajar:** Peserta tahu kapan statistik cukup, kapan ML menambah nilai, dan bahwa tujuan deteksi M3 adalah level batch.
- **Visual:** chart native (data snapshot)
- **Sumber:** Chandola et al. (2009); project: monitoring.batch_metrics + ACTIVE model v20261202064039, recomputed read-only (build/extract_m3_data.py)
- **Transisi:** Model butuh fitur. Apa satu baris data training?

## Slide 21 — Features: one row per arrival day

- **Bagian:** H. Feature Engineering · **Durasi:** 2 menit · **Slide v58:** 36
- **Tujuan belajar:** Peserta paham bahwa model belajar dari metrik batch, bukan dari baris klaim.
- **Visual:** tabel; chip: ACTUAL EVIDENCE
- **Sumber:** msig_de/anomaly.py (BATCH_METRICS_SQL, IF_FEATURES, build_features); config.yaml anomaly.*; monitoring.batch_metrics (read-only)
- **Transisi:** Sekarang algoritmanya: bagaimana Isolation Forest mengisolasi satu hari?

## Slide 22 — Training set: chronological split, never random

- **Bagian:** H. Feature Engineering · **Durasi:** 2 menit · **Slide v58:** 37
- **Tujuan belajar:** Peserta tahu persis data apa yang dipakai untuk melatih model dan kenapa split-nya kronologis.
- **Visual:** kode/Menlo; chip: ACTUAL EVIDENCE
- **Sumber:** msig_de/anomaly_model.py (train); config.yaml › anomaly.train_test_split_date, dataset.history_end; 15_Execution_Evidence/06_dq_anomaly/step11_train_anomaly.json
- **Transisi:** Bagaimana Isolation Forest mengubah 6 fitur menjadi skor?

## Slide 23 — Isolation Forest: outliers are easy to isolate

- **Bagian:** I. Isolation Forest · **Durasi:** 2 menit · **Slide v58:** 38, 42
- **Tujuan belajar:** Peserta memahami mekanisme isolasi dan parameter yang dipakai proyek.
- **Visual:** tabel
- **Sumber:** Liu, Ting & Zhou (2008, 2012); scikit-learn 1.5 IsolationForest docs; config.yaml › anomaly.isolation_forest
- **Transisi:** Arah skor sklearn membingungkan — proyek membalik tandanya.

## Slide 24 — Why the project flips decision_function()

- **Bagian:** I. Isolation Forest · **Durasi:** 2 menit · **Slide v58:** 39
- **Tujuan belajar:** Peserta paham arah skor Isolation Forest di proyek dan kenapa tanda dibalik.
- **Visual:** kode/Menlo; chip: VS CODE
- **Sumber:** msig_de/anomaly_model.py (_if_score, infer); scikit-learn 1.5 IsolationForest API; scenario_C.json
- **Transisi:** Dari mana angka 0,0475 berasal? Dari kuantil skor training.

## Slide 25 — Threshold = quantile of training scores

- **Bagian:** I. Isolation Forest · **Durasi:** 2 menit · **Slide v58:** 40
- **Tujuan belajar:** Peserta bisa menjelaskan bagaimana threshold dipilih tanpa label.
- **Visual:** kode/Menlo; chip: ILLUSTRATIVE EXAMPLE
- **Sumber:** msig_de/anomaly_model.py (train: np.quantile); config.yaml › threshold_quantile 0.95; step11_train_anomaly.json (threshold 0.047546)
- **Transisi:** Lihat distribusi skor aktual seluruh hari.

## Slide 26 — Actual IF scores: most days are negative

- **Bagian:** I. Isolation Forest · **Durasi:** 1,5 menit · **Slide v58:** 41
- **Tujuan belajar:** Peserta membaca distribusi skor aktual dan posisi threshold model ACTIVE.
- **Visual:** chart native (data snapshot)
- **Sumber:** scikit-learn 1.5 IsolationForest API; project: msig_de/anomaly_model.py (_if_score, train); config.yaml; 15_Execution_Evidence/06_dq_anomaly/step11_train_anomaly.json; batch_metrics re-scored read-only
- **Transisi:** Kenapa Isolation Forest dan bukan algoritma lain? (opsional) — lalu training vs inference.

## Slide 27 — Training learns history; inference scores runs

- **Bagian:** J. Training Vs Inference · **Durasi:** 2 menit · **Slide v58:** 43
- **Tujuan belajar:** Peserta memahami dua fase yang berbeda.
- **Visual:** teks/diagram
- **Sumber:** msig_de/anomaly_model.py; step11_train_anomaly_model.py; step12_detect_anomaly.py; 15_Execution_Evidence/06_dq_anomaly/step11_train_anomaly.json
- **Transisi:** Apakah model ini benar-benar berguna? Evaluasi.

## Slide 28 — Worked example C: detectors disagree, run publishes

- **Bagian:** J. Training Vs Inference · **Durasi:** 2,5 menit · **Slide v58:** 44
- **Tujuan belajar:** Membaca hasil anomaly detection nyata dan memahami bahwa anomali tidak memblok publikasi.
- **Visual:** tabel; chip: ACTUAL EVIDENCE
- **Sumber:** 15_Execution_Evidence/11_scenarios/scenario_C.json; monitoring.anomaly_results (read-only); WORKED_EXAMPLES.md Example C
- **Transisi:** Seberapa baik kedua detektor secara keseluruhan? Lihat evaluasi.

## Slide 29 — Model performance: evidence and limits

- **Bagian:** K. Evaluation · **Durasi:** 2 menit · **Slide v58:** 45, 46
- **Tujuan belajar:** Menyajikan kinerja model secara transparan, termasuk batasannya.
- **Visual:** tabel; chip: ACTUAL EVIDENCE
- **Sumber:** 15_Execution_Evidence/06_dq_anomaly/step11_train_anomaly.json (ACTIVE v20261202064039); 06_Data_Quality_Anomaly_Detection/outputs/anomaly/anomaly_model_evaluation.json
- **Transisi:** Threshold juga keputusan operasional: berapa alert yang sanggup kita review?

## Slide 30 — Threshold calibration: sensitivity vs workload

- **Bagian:** K. Evaluation · **Durasi:** 1,5 menit · **Slide v58:** 47
- **Tujuan belajar:** Peserta memahami trade-off threshold: sensitivitas vs beban investigasi.
- **Visual:** chart native (data snapshot)
- **Sumber:** Project: monitoring.batch_metrics + ACTIVE model v20261202064039, recomputed read-only (build/extract_m3_data.py); config.yaml (threshold_quantile 0.95)
- **Transisi:** Cek pemahaman bagian anomali.

## Slide 31 — decide_gate(): only rule results decide

- **Bagian:** L. Quality Gate & Quarantine · **Durasi:** 2 menit · **Slide v58:** 49
- **Tujuan belajar:** Peserta tahu tepat input dan logika keputusan gate, dan bahwa hasil anomali tidak ikut.
- **Visual:** kode/Menlo; chip: VS CODE
- **Sumber:** msig_de/quality.py (decide_gate); config.yaml › data_quality
- **Transisi:** Apa yang terjadi pada data yang gagal? Quarantine dan reprocessing.

## Slide 32 — Quarantine keeps evidence; reprocessing is per batch

- **Bagian:** L. Quality Gate & Quarantine · **Durasi:** 1,5 menit · **Slide v58:** 50, 51
- **Tujuan belajar:** Peserta tahu apa yang terjadi pada data yang gagal, mana yang sudah diimplementasikan dan mana yang konseptual.
- **Visual:** tabel
- **Sumber:** msig_de/quality.py (decide_gate); msig_de/pipeline.py (t_quarantine_batch); 03_Database_Setup/sql/03_staging_tables.sql (staging.quarantine)
- **Transisi:** Saatnya demo.

## Slide 33 — Demo 1 — Rules and gate on the latest FULL run

- **Bagian:** N. Demonstration · **Durasi:** 0 (demo di slot praktik) menit · **Slide v58:** 52
- **Tujuan belajar:** Membuktikan bahwa profiling hanya mendeskripsikan, sedangkan rule + gate yang memutuskan.
- **Visual:** teks/diagram; chip: DATABASE CLIENT, STREAMLIT UI, TERMINAL / CLI, VS CODE
- **Sumber:** 17_Praktikum/M3_Data_Quality_Anomaly/LAB.md M3.1–M3.2; 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py
- **Transisi:** —

## Slide 34 — Demo 2 — Anomaly scores and human review

- **Bagian:** N. Demonstration · **Durasi:** 0 (demo di slot praktik) menit · **Slide v58:** 53
- **Tujuan belajar:** Menunjukkan bagaimana satu hari batch diberi skor, kenapa ditandai, dan bahwa run tidak diblok.
- **Visual:** teks/diagram; chip: DATABASE CLIENT, STREAMLIT UI, TERMINAL / CLI, VS CODE
- **Sumber:** 17_Praktikum/M3_Data_Quality_Anomaly/LAB.md M3.5–M3.6; WORKED_EXAMPLES.md Example C; 12_Application/views/07_anomalies.py
- **Transisi:** —

## Slide 35 — Demo 3 — Tracing a blocked batch (scenario B)

- **Bagian:** N. Demonstration · **Durasi:** 0 (demo di slot praktik) menit · **Slide v58:** 54
- **Tujuan belajar:** Menelusuri batch yang diblok dari rule yang gagal sampai watermark yang tidak di-commit, hanya dengan membaca evidence (read-only).
- **Visual:** teks/diagram; chip: DATABASE CLIENT, STREAMLIT UI, TERMINAL / CLI, VS CODE
- **Sumber:** WORKED_EXAMPLES.md Example B; 15_Execution_Evidence/11_scenarios/scenario_B.json; msig_de/quality.py; msig_de/pipeline.py
- **Transisi:** —

## Slide 36 — Knowledge check

- **Bagian:** Knowledge Check · **Durasi:** 3 menit · **Slide v58:** 28, 48, 57 (Q)
- **Tujuan belajar:** Menguji pemahaman rules, eskalasi, skor anomali, dan peran gate (bukan hafalan).
- **Visual:** teks/diagram
- **Sumber:** Answers and discussion: M3_Trainer_Teaching_Guide.md §9 (trainer only)
- **Transisi:** Praktik terpandu.

## Slide 37 — Guided practice (20 min): Lab M3.3 hands-on

- **Bagian:** N. Guided Practice · **Durasi:** 20 menit · **Slide v58:** 55
- **Tujuan belajar:** Praktik terpandu yang realistis untuk 20 menit; nomor demo sama dengan slide Demo 1–3.
- **Visual:** tabel; chip: TERMINAL / CLI
- **Sumber:** 17_Praktikum/M3_Data_Quality_Anomaly/LAB.md; latihan/*.py; 17_Praktikum/cek.py
- **Transisi:** Output dari semua ini: Data Quality Checklist.

## Slide 38 — Data Quality Checklist: requirement → control

- **Bagian:** O. Data Quality Checklist · **Durasi:** 1,5 menit · **Slide v58:** 56
- **Tujuan belajar:** Peserta tahu bentuk dan isi output resmi.
- **Visual:** tabel
- **Sumber:** outputs/dq/data_quality_checklist.md; config.yaml; M3_Data_Quality_Checklist.md
- **Transisi:** Ringkasan, knowledge check, dan jembatan ke M4.

## Slide 39 — Key takeaways and next: M4

- **Bagian:** P. Summary · **Durasi:** 1,5 menit · **Slide v58:** 57
- **Tujuan belajar:** Merangkum modul dan menguji pemahaman inti.
- **Visual:** teks/diagram
- **Sumber:** —
- **Transisi:** Kita sekarang bisa menilai kualitas data dan mendeteksi perilaku tidak biasa. Tetapi kontrol ini harus berjalan andal setiap kali pipeline dieksekusi. Pertanyaan berikutnya: bagaimana memonitor kesehatan seluruh pipeline, mengenali kegagalan, mengirim alert, dan mencegah insiden? Itulah M4 — Pipeline Reliability.

## Slide 40 — References

- **Bagian:** References · **Durasi:** 0 menit · **Slide v58:** 58
- **Tujuan belajar:** Sumber yang bisa diverifikasi.
- **Visual:** teks/diagram
- **Sumber:** Full details and DOIs: M3_Reference_Register.md
- **Transisi:** —
