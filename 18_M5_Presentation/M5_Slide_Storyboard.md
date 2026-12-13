# M5 — AI in Data Pipeline & Workflow · Slide Storyboard

Deck: `M5_AI_in_Data_Pipeline_and_Workflow_MSIG.pptx` (English) dan `M5_AI_in_Data_Pipeline_and_Workflow_MSIG_ID.pptx`
(Bahasa Indonesia, layout dan nomor slide identik; notes sama) · 58 slide · 16:9 · rencana 90 menit
(termasuk slot praktik 15 menit). Bagian per-slide di bawah dihasilkan oleh `build/gen_docs_M5.py` dari deck + speaker notes.

Alur: pipeline konvensional → fondasi AI → siklus hidup model → tiga use case (DETECT · ENRICH · DIAGNOSE, masing-masing
dengan use-case card: masalah, pendekatan, input, model, pemrosesan, output, tabel tujuan, keterlibatan manusia,
keterbatasan, diagram IPO) → orkestrasi Airflow (DAG 04 aktual) → reliabilitas & monitoring → Cloud Composer (konsep)
→ demo dan praktik terpandu → AI-Enhanced Workflow → ringkasan.

Status: **CORE** = wajib diajarkan · **OPTIONAL** = bila waktu cukup · **OPTIONAL_REFERENCE** = 0 menit live.
Chip konteks di slide: ACTUAL EVIDENCE · ILLUSTRATIVE · VS CODE · TERMINAL / CLI · STREAMLIT UI · AIRFLOW UI.
Knowledge check (slide 27, 37, 47): jawaban hanya di `M5_Trainer_Teaching_Guide.md` §9.

| # | Judul | Section | Status | Menit |
|---|---|---|---|---|
| 1 | M5 — AI in Data Pipeline & Workflow | INTRODUCTION | CORE | 0,5 |
| 2 | From Day 1 to Day 2: AI becomes a pipeline task | INTRODUCTION | CORE | 1,5 |
| 3 | After M5 you can place, run and verify AI inside a pipeline | INTRODUCTION | CORE | 1 |
| 4 | A pipeline can be fully automated without any AI | A. CONVENTIONAL TO AI-ENHANCED | CORE | 1,5 |
| 5 | AI-assisted development is not AI-enabled execution | A. CONVENTIONAL TO AI-ENHANCED | CORE | 1,5 |
| 6 | Traditional ML, Generative AI and Agentic AI do different jobs | B. AI FUNDAMENTALS | CORE | 2 |
| 7 | Prefer the simplest approach that solves the problem | B. AI FUNDAMENTALS | CORE | 1,5 |
| 8 | Four AI integration patterns — two are used in this project | B. AI FUNDAMENTALS | CORE | 1,5 |
| 9 | Training produces an artifact; inference uses the approved one | C. MODEL LIFECYCLE & INFERENCE | CORE | 1,5 |
| 10 | Inference = same features, approved model, recorded version | C. MODEL LIFECYCLE & INFERENCE | CORE | 1 |
| 11 | DETECT use case: is today's claim batch unusual? | D. USE CASE 1 — DETECT | CORE | 2 |
| 12 | Worked example C: one detector flags 2026-07-27, one does not | D. USE CASE 1 — DETECT | CORE | 2 |
| 13 | The model scores; the policy decides | D. USE CASE 1 — DETECT | CORE | 1,5 |
| 14 | DETECT in the DAG: a recurring task, not a notebook | D. USE CASE 1 — DETECT | CORE | 1 |
| 15 | ENRICH use case: which valid claims should be reviewed first? | E. USE CASE 2 — ENRICH | CORE | 1,5 |
| 16 | ENRICH adds an analytical field — supervised, not unsupervised | E. USE CASE 2 — ENRICH | CORE | 1 |
| 17 | Claim risk: training learns once, inference scores every run | E. USE CASE 2 — ENRICH | CORE | 1,5 |
| 18 | Target and label: what the claim risk model learns | E. USE CASE 2 — ENRICH | CORE | 1,5 |
| 19 | Nine features, one real claim: how build_features() computes them | E. USE CASE 2 — ENRICH | CORE | 2 |
| 20 | Reading build_features(): 'strictly earlier' prevents peeking | E. USE CASE 2 — ENRICH | CORE | 1,5 |
| 21 | Leakage: use only what is known when the claim arrives | E. USE CASE 2 — ENRICH | CORE | 1,5 |
| 22 | Logistic Regression was chosen — and its performance is modest | E. USE CASE 2 — ENRICH | CORE | 2 |
| 23 | Score → threshold → category: the policy turns numbers into labels | E. USE CASE 2 — ENRICH | CORE | 1,5 |
| 24 | Before and after: original fields stay, AI fields are added | E. USE CASE 2 — ENRICH | CORE | 1 |
| 25 | Registry and controlled activation: CANDIDATE → ACTIVE | E. USE CASE 2 — ENRICH | CORE | 1,5 |
| 26 | ENRICH failure policy: never publish misleading AI fields | E. USE CASE 2 — ENRICH | CORE | 1 |
| 27 | Knowledge check 1 — DETECT and ENRICH | E. USE CASE 2 — ENRICH | CORE | 2 |
| 28 | DIAGNOSE use case: why did this run fail, and what to check? | F. USE CASE 3 — DIAGNOSE | CORE | 1,5 |
| 29 | DIAGNOSE: an LLM turns sanitized evidence into hypotheses | F. USE CASE 3 — DIAGNOSE | CORE | 1 |
| 30 | Incident → evidence → sanitize → LLM → validate → human review | F. USE CASE 3 — DIAGNOSE | CORE | 1,5 |
| 31 | Sanitize in code before the prompt — not by asking the LLM | F. USE CASE 3 — DIAGNOSE | CORE | 1,5 |
| 32 | The prompt defines role, rules and an exact JSON contract | F. USE CASE 3 — DIAGNOSE | CORE | 1 |
| 33 | Validate the structure in code; validate the content with a human | F. USE CASE 3 — DIAGNOSE | CORE | 1,5 |
| 34 | REAL_API, OFFLINE_MOCK and labelled fallback | F. USE CASE 3 — DIAGNOSE | CORE | 1,5 |
| 35 | Worked example E: injection neutralized, a human still decides | F. USE CASE 3 — DIAGNOSE | CORE | 1,5 |
| 36 | DIAGNOSE is advisory: it recommends, humans decide | F. USE CASE 3 — DIAGNOSE | CORE | 1 |
| 37 | Knowledge check 2 — DIAGNOSE | F. USE CASE 3 — DIAGNOSE | CORE | 2 |
| 38 | Why AI needs orchestration — and how a script becomes a task | G. AIRFLOW ORCHESTRATION | CORE | 1 |
| 39 | Airflow vocabulary: DAG, task, operator, scheduler, branch | G. AIRFLOW ORCHESTRATION | CORE | 2 |
| 40 | DAG vs pipeline: same task code, two ways to run it | G. AIRFLOW ORCHESTRATION | CORE | 1,5 |
| 41 | How Airflow calls the project: pipeline_task() builds a BashOperator | G. AIRFLOW ORCHESTRATION | CORE | 1,5 |
| 42 | Dependencies decide order; data travels through the database | G. AIRFLOW ORCHESTRATION | CORE | 1 |
| 43 | Actual DAG 04 flow: from initialize to finalize | G. AIRFLOW ORCHESTRATION | CORE | 1,5 |
| 44 | Gate branch and ONE_FAILED: the two failure paths of DAG 04 | G. AIRFLOW ORCHESTRATION | CORE | 1,5 |
| 45 | Separate training DAG, configuration-driven AI tasks | G. AIRFLOW ORCHESTRATION | CORE | 1 |
| 46 | Executed in real Airflow: 10 of 10 runs behaved as expected | G. AIRFLOW ORCHESTRATION | CORE | 1 |
| 47 | Knowledge check 3 — Airflow orchestration | G. AIRFLOW ORCHESTRATION | CORE | 2 |
| 48 | AI failures need explicit policies: fail-open or fail-closed | H. AI RELIABILITY & MONITORING | CORE | 1,5 |
| 49 | Monitor AI execution in Prometheus; keep AI outputs in PostgreSQL | H. AI RELIABILITY & MONITORING | CORE | 1 |
| 50 | Cloud Composer is managed Airflow — not an AI service | I. GOOGLE CLOUD COMPOSER | CORE | 1,5 |
| 51 | From local workshop to Google Cloud: a mapping, not a copy | I. GOOGLE CLOUD COMPOSER | CORE | 1 |
| 52 | Demo 1 — ENRICH: score a business day and trace the model version | J. DEMONSTRATION | CORE | 3 (bagian slot praktik) |
| 53 | Demo 2 — DIAGNOSE: block a bad batch, review the diagnosis | J. DEMONSTRATION | CORE | 4 (bagian slot praktik) |
| 54 | Demo 3 — Airflow: read DAG 04 and match it to the code | J. DEMONSTRATION | OPTIONAL | 0–3 (opsional; bisa sesudah kelas) |
| 55 | Guided practice (15 minutes): enrich, block, diagnose, validate | J. GUIDED PRACTICE | CORE | 8 (sisa slot praktik setelah Demo 1–2) |
| 56 | AI-Enhanced Workflow: the design matrix for your own pipeline | K. AI-ENHANCED WORKFLOW | CORE | 1,5 |
| 57 | DETECT. ENRICH. DIAGNOSE. Orchestrated and controlled. | L. SUMMARY | CORE | 1 |
| 58 | References | REFERENCES   ·   OPTIONAL | OPTIONAL_REFERENCE | 0 |
| | **Total CORE** | | | **90** |

---

## Slide 1 — M5 — AI in Data Pipeline & Workflow

- **Section:** INTRODUCTION · **Status:** CORE · **Durasi:** 0,5 menit
- **Tujuan pembelajaran:** Membuka Hari 2 dan modul M5.
- **Penjelasan:** Tiga use case: DETECT (anomali batch), ENRICH (skor risiko klaim), DIAGNOSE (diagnosis insiden oleh LLM), semuanya diorkestrasi Airflow. Tekankan disclaimer: semua data dan model sintetis, model risiko edukatif dan advisory.
- **Contoh:** Pipeline klaim MSIG sintetis dari M1–M4 adalah 'pasien' yang sama sepanjang modul.
- **Sumber:** —
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Siapa yang pernah menjalankan model ML di dalam job terjadwal, bukan di notebook?"
- **Transisi:** Kita lihat dulu peta perjalanan Hari 1 ke Hari 2.

## Slide 2 — From Day 1 to Day 2: AI becomes a pipeline task

- **Section:** INTRODUCTION · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta tahu arah modul dan output resmi (AI-Enhanced Workflow).
- **Penjelasan:** Kerangka berpikir yang dipakai untuk setiap use case: Input → AI processing → Output → Validation → Operational decision → Downstream action. Pembagian waktu di baris bawah adalah rencana kasar 90 menit.
- **Contoh:** DETECT memberi bukti untuk investigasi; ENRICH menambah kolom analitis; DIAGNOSE menyusun hipotesis untuk manusia.
- **Sumber:** Official M5 syllabus (MSIG × MAXY): integrate AI into orchestration using Apache Airflow and Google Cloud Composer
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Dari tiga use case ini, mana yang menurut Anda paling berisiko bila salah?"
- **Transisi:** Apa yang bisa Anda lakukan setelah modul ini?

## Slide 3 — After M5 you can place, run and verify AI inside a pipeline

- **Section:** INTRODUCTION · **Status:** CORE · **Durasi:** 1 menit
- **Tujuan pembelajaran:** Menyampaikan lima learning objective dan posisi M5 dalam rangkaian M1–M6.
- **Penjelasan:** Lima objective diambil dari LAB.md §2. Rantai di kanan: M1 (aliran data, watermark) → M3 (gate DQ dan model anomali yang sudah dilatih) → M4 (retry, monitoring) → M5 (AI sebagai task) → M6 (governance & security). Praktikum M5.1–M5.5 dan checker `python 17_Praktikum/cek.py M5` memverifikasi objective ini.
- **Contoh:** Objective 2 akan dibuktikan dengan klaim nyata 18127: skor 0,3154, versi model v20261202064042.
- **Sumber:** 17_Praktikum/M5_AI_Pipeline_Workflow/LAB.md §2 (learning objectives)
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Objective mana yang paling relevan untuk pekerjaan Anda sekarang?"
- **Transisi:** Mulai dari pertanyaan dasar: apakah otomasi sama dengan AI?

## Slide 4 — A pipeline can be fully automated without any AI

- **Section:** A. CONVENTIONAL TO AI-ENHANCED · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta melihat bahwa otomasi ≠ AI, lalu di mana AI menambah nilai.
- **Penjelasan:** Pipeline konvensional bisa 100% otomatis tanpa model: terjadwal, SQL dan Python, aturan validasi deterministik. Proyek bahkan punya DAG seperti itu: msig_01_basic_etl. DAG msig_04_main_ai_pipeline menambah tiga kemampuan yang sulit dibuat dengan aturan tetap: pola batch tidak biasa (DETECT), pola risiko yang dipelajari (ENRICH), dan membaca teks error (DIAGNOSE).
- **Contoh:** Baris kedua diagram: AI DETECT sebelum quality gate, AI ENRICH sesudahnya; DIAGNOSE hanya muncul di jalur kegagalan.
- **Sumber:** Project: 09_Airflow_Orchestration/dags/dag_01_basic_etl.py (no AI) and dag_04_main_ai_pipeline.py
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Aturan apa di pipeline Anda yang sebenarnya sulit ditulis sebagai if/else?"
- **Transisi:** Bedakan juga AI yang membantu menulis kode dengan AI yang dieksekusi.

## Slide 5 — AI-assisted development is not AI-enabled execution

- **Section:** A. CONVENTIONAL TO AI-ENHANCED · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta membedakan dua pola arsitektur dan konsekuensinya.
- **Penjelasan:** AI-assisted: AI membantu membuat kode, manusia me-review, pipeline berjalan tanpa model. AI-enabled: setiap run memanggil model dan output-nya dipakai task berikutnya. Tabel kanan: konsekuensi operasional AI-enabled — versi model, validasi input/output setiap run, kebijakan timeout & kegagalan, monitoring runtime, biaya per run, dan eksposur data saat runtime.
- **Contoh:** SQL dari M2 setelah di-review bekerja sama seperti SQL buatan manusia; model risiko M5 harus dimuat, diverifikasi hash-nya, dan dicatat versinya setiap run.
- **Sumber:** Sculley et al. (2015) Hidden Technical Debt in ML Systems, NeurIPS
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Dari baris tabel, mana yang belum Anda punya di pipeline sekarang?"
- **Transisi:** Jenis AI apa yang dipakai di proyek?

## Slide 6 — Traditional ML, Generative AI and Agentic AI do different jobs

- **Section:** B. AI FUNDAMENTALS · **Status:** CORE · **Durasi:** 2 menit
- **Tujuan pembelajaran:** Peserta membedakan ML tradisional, GenAI, dan Agentic AI serta status implementasinya.
- **Penjelasan:** ML belajar pola dari data numerik/kategorik → skor atau kelas (Isolation Forest, Logistic Regression). GenAI menghasilkan teks/objek terstruktur dari konteks (diagnosis insiden). Agentic AI merencanakan langkah dan memakai tools — TIDAK diimplementasikan di proyek. Callout bawah: DAG dengan banyak branch bukan agen, jalurnya ditentukan engineer.
- **Contoh:** OWASP LLM06 'Excessive Agency' adalah alasan LLM proyek tidak diberi tools maupun akses tulis.
- **Sumber:** NIST AI 100-1 (2023) AI RMF 1.0; OWASP Top 10 for LLM Applications 2025 (LLM06 Excessive Agency)
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Apakah gate_branch yang memilih jalur berdasarkan keputusan gate termasuk AI?" (bahas singkat, kembali di knowledge check 3)
- **Transisi:** Bagaimana memilih pendekatan yang tepat?

## Slide 7 — Prefer the simplest approach that solves the problem

- **Section:** B. AI FUNDAMENTALS · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta memilih pendekatan berdasarkan masalah, bukan tren.
- **Penjelasan:** Tangga keputusan: rules → statistik → ML → LLM → agen terkontrol; tiap anak tangga menambah kompleksitas, biaya, dan risiko. Kotak kanan: pertanyaan yang diajukan sebelum memilih (rule jelas? label andal? input teks? biaya salah? perlu dijelaskan ke auditor? bisa dimonitor dan di-rollback?).
- **Contoh:** Di M3 detektor statistik robust_seasonal justru lebih baik daripada Isolation Forest di data test — itu sebabnya keduanya tetap dijalankan.
- **Sumber:** Project: M3 evaluation (15_Execution_Evidence/06_dq_anomaly/step11_train_anomaly.json); Sculley et al. (2015)
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Untuk masalah duplikat klaim, anak tangga mana yang cukup?"
- **Transisi:** Setelah memilih, bagaimana model diintegrasikan secara teknis?

## Slide 8 — Four AI integration patterns — two are used in this project

- **Section:** B. AI FUNDAMENTALS · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta mengenal pola integrasi dan trade-off-nya (bagian ini bisa diringkas bila waktu sempit).
- **Penjelasan:** Proyek memakai P1 (in-process: model joblib dimuat di task Python) dan P3 (LLM API eksternal OpenRouter). P2 dan P4 hanya konsep. Tabel bawah: kompleksitas, latensi, ketersediaan, keamanan, biaya.
- **Contoh:** P3: data keluar boundary organisasi → wajib sanitasi (akan dibahas di DIAGNOSE).
- **Sumber:** Project: msig_de/model_registry.py, msig_de/risk.py, msig_de/llm.py; OpenRouter API reference
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Kapan P2 (model serving API) masuk akal untuk MSIG?"
- **Transisi:** Bagaimana artefak model dibuat dan disetujui?

## Slide 9 — Training produces an artifact; inference uses the approved one

- **Section:** C. MODEL LIFECYCLE & INFERENCE · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta memahami lifecycle: training → artefak berversi → registry → inference memakai versi ACTIVE.
- **Penjelasan:** Training (DAG msig_05_model_training atau step13) menghasilkan folder 08_AI_Integration/models/<model>/<version>/ berisi model.joblib dan metadata.json, lalu baris CANDIDATE di governance.model_registry. Hanya satu versi ACTIVE per model. Setiap load memeriksa SHA-256 artefak terhadap registry; hash berbeda → task menolak memuat model.
- **Contoh:** Kotak kanan: jumlah folder versi di disk (8 dan 9) lebih banyak daripada baris registry di DB saat ini (masing-masing 1 ACTIVE + 3 CANDIDATE) karena database pernah di-reset; yang dipakai inference hanyalah versi ACTIVE di registry.
- **Sumber:** Project: msig_de/model_registry.py; 08_AI_Integration/models/; Breck et al. (2017) ML Test Score, IEEE Big Data
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Apa yang terjadi bila seseorang mengganti model.joblib secara manual?"
- **Transisi:** Apa syarat inference yang benar?

## Slide 10 — Inference = same features, approved model, recorded version

- **Section:** C. MODEL LIFECYCLE & INFERENCE · **Status:** CORE · **Durasi:** 1 menit
- **Tujuan pembelajaran:** Peserta paham syarat inference yang benar (ringkas bila waktu sempit).
- **Penjelasan:** Inference harus memakai definisi fitur, urutan kolom, tipe data, dan preprocessing yang sama dengan training. Model risiko proyek adalah scikit-learn Pipeline (StandardScaler + OneHotEncoder(handle_unknown='ignore') + classifier) yang tersimpan utuh di artefak. Hasil disimpan bersama model_version dan timestamp. Proyek memakai batch inference; online inference hanya konsep.
- **Contoh:** Tabel kanan membedakan saved model file, registry, serving service (tidak ada), inference API (tidak ada), dan pipeline inference task (anomaly_inference, claim_risk_classification).
- **Sumber:** scikit-learn docs — Pipelines and composite estimators; Project: msig_de/risk.py (_pipe, score_run)
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Kenapa preprocessing disimpan di dalam artefak, bukan ditulis ulang di task?"
- **Transisi:** Masuk ke use case pertama: DETECT.

## Slide 11 — DETECT use case: is today's claim batch unusual?

- **Section:** D. USE CASE 1 — DETECT · **Status:** CORE · **Durasi:** 2 menit
- **Tujuan pembelajaran:** Peserta bisa mendefinisikan use case DETECT secara lengkap: masalah, input, model, proses, output, tujuan, peran manusia, keterbatasan.
- **Penjelasan:** Baca diagram kiri ke kanan: input satu baris per hari kedatangan di monitoring.batch_metrics → anomaly.build_features menghitung 6 rasio terhadap baseline (log_count_ratio, log_median_ratio, missing_rate, duplicate_rate, invalid_rate, late_arrival_rate) → anomaly_model.infer menjalankan Isolation Forest ACTIVE dan detektor robust_seasonal → UPSERT ke monitoring.anomaly_results → bila flag, review_status PENDING_REVIEW dan alert WARNING abnormal_batch_detected. Tiga kartu bawah: model, peran manusia, keterbatasan.
- **Contoh:** Contoh nyata di slide berikut: batch 2026-07-27.
- **Sumber:** msig_de/anomaly.py (build_features, statistical_detectors); msig_de/anomaly_model.py (infer); config.yaml › anomaly; msig_de/pipeline.py (t_anomaly_inference)
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Kenapa input-nya data agregat harian, bukan klaim per baris?"
- **Transisi:** Kita lihat angka nyatanya.

## Slide 12 — Worked example C: one detector flags 2026-07-27, one does not

- **Section:** D. USE CASE 1 — DETECT · **Status:** CORE · **Durasi:** 2 menit
- **Tujuan pembelajaran:** Peserta membaca skor anomali nyata dan mengerti bahwa skor bukan probabilitas.
- **Penjelasan:** Baca tabel per baris: baseline = median 4 hari Senin sebelumnya (41, 32, 35, 37 → 36), MAD 2,5. log_count_ratio = ln(117/37) = 1,151. robust_seasonal: (116 − 36) / max(1,4826 × 2,5; √36) = 80/6 = 13,33, jauh di atas threshold 3,5 → flag. Isolation Forest melihat 6 fitur sekaligus; skor −0,052 di bawah threshold 0,048 (kuantil 0,95 skor training) → tidak flag. Hasil: PENDING_REVIEW + alert WARNING, gate PASS_WITH_WARNINGS, 116 klaim tetap dipublikasikan.
- **Contoh:** Hari berikutnya (0 klaim) kedua detektor menandai. Sumber: WORKED_EXAMPLES.md Example C dan scenario_C.json.
- **Sumber:** 16_Technical_Documentation/WORKED_EXAMPLES.md (Example C); 15_Execution_Evidence/11_scenarios/scenario_C.json (run inc_20261211T072457_73ef9b)
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Skor IF negatif — apakah modelnya rusak?" Biarkan peserta menebak; jawaban dibahas di knowledge check 1.
- **Transisi:** Siapa yang memutuskan tindakan setelah flag?

## Slide 13 — The model scores; the policy decides

- **Section:** D. USE CASE 1 — DETECT · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta membedakan output model dan keputusan operasional.
- **Penjelasan:** Gate publikasi hanya ditentukan rule deterministik (CRITICAL → FAIL). Matriks keputusan: rule gagal kritis → FAIL apa pun hasil anomali; rule lolos + flag → publish + alert WARNING + PENDING_REVIEW + alert Prometheus AbnormalBatchVolume; rule lolos + normal → publish. Skor anomali normal tidak pernah membatalkan kegagalan rule kritis.
- **Contoh:** Skenario A: 87 klaim diekstrak, 0 dikarantina, 87 dipublikasikan, rekonsiliasi PASS. Skenario C: 2026-07-27 116 vs baseline 36, 2026-07-28 0 vs 34,5 → flag robust_seasonal saat rule lolos → investigasi, bukan penolakan otomatis.
- **Sumber:** Project: msig_de/pipeline.py (t_anomaly_inference, t_quality_gate); msig_de/quality.py; 15_Execution_Evidence/11_scenarios/scenario_A.json, scenario_C.json
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Kapan Anda akan mengizinkan anomali memblokir publikasi? Apa risikonya?"
- **Transisi:** Bagaimana DETECT dijalankan sebagai task Airflow?

## Slide 14 — DETECT in the DAG: a recurring task, not a notebook

- **Section:** D. USE CASE 1 — DETECT · **Status:** CORE · **Durasi:** 1 menit
- **Tujuan pembelajaran:** Peserta melihat DETECT sebagai task terjadwal dengan kebijakan kegagalan.
- **Penjelasan:** Urutan: transform → batch_metrics → anomaly_inference → UPSERT anomaly_results → quality_gate → gate_branch. Perintah task: `"{PY}" -m msig_de.pipeline task anomaly_inference --run-id "{{ run_id }}"`. Kebijakan kegagalan: tidak ada model IF ACTIVE → robust_seasonal tetap jalan (fail-open); hash artefak tidak cocok atau exception → task FAILED → jalur ONE_FAILED (fail-closed).
- **Contoh:** Evidence run Airflow dag4_main_success__143537: anomaly_inference SUCCESS dengan model v20261202064039.
- **Sumber:** Project: 09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py; 15_Execution_Evidence/09_airflow/msig_04_main_ai_pipeline/dag4_main_success__143537/
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Kenapa hash mismatch dibuat fail-closed, sedangkan model tidak aktif fail-open?"
- **Transisi:** Use case kedua: ENRICH.

## Slide 15 — ENRICH use case: which valid claims should be reviewed first?

- **Section:** E. USE CASE 2 — ENRICH · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta bisa mendefinisikan use case ENRICH secara lengkap.
- **Penjelasan:** Diagram: klaim VALID run ini (staging.stg_claims) + histori warehouse → risk.build_features (9 fitur as-of) → Logistic Regression ACTIVE di risk.score_run (skor 0–1, disimpan ke risk_scores.parquet) → risk.write_enrichment (cek rentang [0,1], kategori LOW/MEDIUM/HIGH) → staging.enriched_claims → warehouse.fact_claim saat warehouse_publish. Tiga kartu: model, peran manusia (advisory), keterbatasan.
- **Contoh:** Klaim 18127 akan kita ikuti dari fitur sampai kategori.
- **Sumber:** msig_de/risk.py (build_features, score_run, write_enrichment, categorize); msig_de/warehouse.py; config.yaml › risk_model
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Kenapa ENRICH hanya berjalan bila gate PASS?"
- **Transisi:** Apa beda supervised dan unsupervised di sini?

## Slide 16 — ENRICH adds an analytical field — supervised, not unsupervised

- **Section:** E. USE CASE 2 — ENRICH · **Status:** CORE · **Durasi:** 1 menit
- **Tujuan pembelajaran:** Peserta paham enrichment AI dan beda supervised (ENRICH) vs unsupervised (DETECT).
- **Penjelasan:** Supervised learning butuh label masa lalu: special_investigation_flag (sintetis, diketahui berminggu-minggu setelah submission). Tabel: DETECT unsupervised per hari batch; ENRICH supervised per klaim; output skor 0–1 → LOW/MEDIUM/HIGH; dipakai untuk prioritas review (advisory).
- **Contoh:** Evidence skenario E: 'Advisory only: scores never change claim_status or decisions.'
- **Sumber:** Project: msig_de/risk.py (module docstring); 15_Execution_Evidence/11_scenarios/scenario_E.json ('Advisory only')
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Dari mana label bisa didapat di organisasi Anda, dan seberapa terlambat datangnya?"
- **Transisi:** Bedakan dulu training dan inference untuk model ini.

## Slide 17 — Claim risk: training learns once, inference scores every run

- **Section:** E. USE CASE 2 — ENRICH · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta membedakan alur training (risk.train) dan inference (risk.score_run) secara konkret.
- **Penjelasan:** Training: baca histori warehouse, pakai hanya label yang diketahui sampai 2026-04-30, build_features as-of, split kronologis 2026-01-01, latih LR dan RF, bandingkan PR-AUC test, save_and_register → CANDIDATE. Inference (setiap run DAG 04): load_active + cek SHA-256, tambahkan baris staging VALID run ini, build_features yang SAMA, predict_proba → claim_risk_score → risk_scores.parquet → write_enrichment. Tidak ada label, tidak ada fitting, tidak ada versi baru.
- **Contoh:** Penghubung keduanya: file model.joblib versi ACTIVE.
- **Sumber:** msig_de/risk.py (train, score_run, load_reference); msig_de/model_registry.py (save_and_register, load_active); dag_05_model_training.py; dag_04_main_ai_pipeline.py
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Apa yang terjadi kalau inference memakai definisi fitur versi berbeda dari training?"
- **Transisi:** Apa persisnya yang dipelajari model?

## Slide 18 — Target and label: what the claim risk model learns

- **Section:** E. USE CASE 2 — ENRICH · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta paham target, label, cutoff label, dan split kronologis.
- **Penjelasan:** Target: apakah klaim akan dikirim ke special investigation. Label: special_investigation_flag 0/1 (versi terbaru per klaim) dari staging.stg_claim_investigation_outcomes. claim_status bukan label maupun fitur karena diputuskan setelah/akibat investigasi. Timeline: train = submission < 2026-01-01 (10.863 klaim, base rate 12,4%), test = 2026-01-01 s.d. cutoff 2026-04-30 (2.331 klaim, base rate 14,9%). Outcome setelah cutoff dianggap belum diketahui.
- **Contoh:** Angka dari 15_Execution_Evidence/08_ai/step13_train_claim_risk.json (model ACTIVE v20261202064042). Retrain di LAB.md memberi angka sedikit berbeda (mis. 11.028/1.938) — wajar.
- **Sumber:** msig_de/risk.py (train); config.yaml › risk_model; 15_Execution_Evidence/08_ai/step13_train_claim_risk.json (v20261202064042, ACTIVE)
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Kenapa split acak berbahaya untuk data klaim?" (dibahas di LAB M5.1 Langkah 9)
- **Transisi:** Lalu fitur apa yang dipakai model, dan bagaimana menghitungnya?

## Slide 19 — Nine features, one real claim: how build_features() computes them

- **Section:** E. USE CASE 2 — ENRICH · **Status:** CORE · **Durasi:** 2 menit
- **Tujuan pembelajaran:** Peserta memahami arti setiap fitur lewat perhitungan nyata satu klaim.
- **Penjelasan:** Baca baris per baris. log_claimed_amount = ln(1 + 2.365.216.000) = 21,58 (log meredam nilai ekstrem). coverage_ratio = klaim ÷ uang pertanggungan = 0,804. policy_tenure_days = 2026-07-25 − 2024-03-17 = 860 hari. prior_claim_count = 5 klaim lebih awal pada polis yang sama. claims_last_365d = 1: hanya klaim 2026-07-03; klaim 2025-07-24 berjarak 366 hari sehingga tidak dihitung. late_payment_ratio = 0 dari 3 pembayaran terlambat > 7 hari. missed_payment_count = 0. Kategori: CRITICAL_ILLNESS.
- **Contoh:** Hasil: skor 0,3154 → HIGH (≥ 0,30), model v20261202064042, claim_status tetap SUBMITTED. Nilai dari query read-only staging.enriched_claims dan source.*.
- **Sumber:** msig_de/risk.py (build_features); read-only SQL on source.claims/policies/premium_payments and staging.enriched_claims (claim 18127, run inc_20261211T072338_5d9da6)
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Fitur mana yang menurut Anda paling mudah salah hitung bila tidak 'as-of'?"
- **Transisi:** Bagaimana kode memastikan hanya kejadian lebih awal yang dihitung?

## Slide 20 — Reading build_features(): 'strictly earlier' prevents peeking

- **Section:** E. USE CASE 2 — ENRICH · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta bisa membaca potongan build_features() dan menemukan baris anti-leakage.
- **Penjelasan:** Baris 1: h = histori klaim. Untuk prior_claim_count: join klaim dengan histori pada policy_id, lalu baris bertanda ▶ menyaring submission_date_h < submission_date (strictly earlier), lalu hitung per claim_id. Untuk claims_last_365d: join pada customer_id dan dua syarat — lebih awal DAN dalam 365 hari terakhir. `c[[...]]` di slide adalah singkatan kolom claim_id/policy_id/submission_date dari kode asli (risk.py baris 123–132). Kartu bawah: input, logika, output.
- **Contoh:** Untuk klaim 18127, klaim 2025-07-24 lolos syarat pertama tetapi gagal syarat 365 hari.
- **Sumber:** msig_de/risk.py · build_features() lines 123–132
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Apa yang berubah bila tanda < diganti <=?"
- **Transisi:** Kolom apa yang sama sekali dilarang?

## Slide 21 — Leakage: use only what is known when the claim arrives

- **Section:** E. USE CASE 2 — ENRICH · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta paham target leakage dan pagar kode assert_no_leakage().
- **Penjelasan:** Garis waktu: kiri (masa lalu) boleh dipakai; tengah = waktu scoring (submission); kanan (assessment, settlement, keputusan, investigasi) dilarang. Daftar FORBIDDEN di risk.py diperiksa assert_no_leakage() di akhir build_features — fitur terlarang langsung ValueError. Label hanya dipakai bila outcome_date ≤ label_cutoff_date.
- **Contoh:** settled_amount hanya ada setelah klaim selesai; di produksi nilainya kosong saat klaim baru masuk.
- **Sumber:** msig_de/risk.py (FORBIDDEN, assert_no_leakage, build_features); config.yaml › risk_model.label_cutoff_date
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Sebutkan satu kolom di tabel kerja Anda yang berbahaya sebagai fitur."
- **Transisi:** Dengan fitur bersih, seberapa baik modelnya?

## Slide 22 — Logistic Regression was chosen — and its performance is modest

- **Section:** E. USE CASE 2 — ENRICH · **Status:** CORE · **Durasi:** 2 menit
- **Tujuan pembelajaran:** Peserta membaca metrik dengan jujur.
- **Penjelasan:** LR: kombinasi linear fitur → fungsi logistik 0–1, mudah dijelaskan lewat koefisien. RF: banyak pohon, menangkap interaksi, sulit dijelaskan. Aturan parsimony: RF dipilih hanya bila PR-AUC test naik > 0,01; selisih +0,0072 → LR. Confusion matrix pada threshold 0,15: TN 1.205, FP 778, FN 133, TP 215 → precision 0,217, recall 0,618. ROC-AUC 0,67; PR-AUC 0,257 vs base rate 0,149; Brier 0,1215.
- **Contoh:** Semua angka dari step13_train_claim_risk.json (v20261202064042, model ACTIVE).
- **Sumber:** Project: 15_Execution_Evidence/08_ai/step13_train_claim_risk.json (v20261202064042); scikit-learn docs — Probability calibration
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Kenapa accuracy tidak dipakai di sini?"
- **Transisi:** Bagaimana skor menjadi kategori?

## Slide 23 — Score → threshold → category: the policy turns numbers into labels

- **Section:** E. USE CASE 2 — ENRICH · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta memahami alur skor → threshold → kategori dan bahwa threshold adalah kebijakan.
- **Penjelasan:** Pita di atas: LOW < 0,15 ≤ MEDIUM < 0,30 ≤ HIGH (config risk_model.thresholds). Penanda: rata-rata per kategori run A (0,069 / 0,206 / 0,385) dan klaim 18127 (0,3154 → HIGH). Kode categorize(): np.where bertingkat. Sebelum kategorisasi, write_enrichment menolak skor di luar [0,1] (task FAILED). Tabel kanan: run A 87 klaim → LOW 58, MEDIUM 25, HIGH 4 (query read-only staging.enriched_claims).
- **Contoh:** Menurunkan threshold MEDIUM menaikkan recall tetapi menambah false positive (lihat confusion matrix slide sebelumnya).
- **Sumber:** msig_de/risk.py (score_run, write_enrichment, categorize); config.yaml › risk_model.thresholds; read-only SQL staging.enriched_claims (run inc_20261211T072338_5d9da6)
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Siapa di organisasi Anda yang seharusnya memutuskan angka 0,15?"
- **Transisi:** Di mana kolom baru ini disimpan?

## Slide 24 — Before and after: original fields stay, AI fields are added

- **Section:** E. USE CASE 2 — ENRICH · **Status:** CORE · **Durasi:** 1 menit
- **Tujuan pembelajaran:** Peserta melihat hasil enrichment dan desain penyimpanannya.
- **Penjelasan:** Tabel atas ilustratif (CL001/CL002). Penyimpanan aktual: staging.enriched_claims (delete-then-insert per run_id) lalu warehouse.fact_claim (UPSERT; COALESCE mempertahankan skor sebelumnya bila run tidak memberi skor; tidak ada tabel histori skor). Penempatan: setelah gate, sebelum publish.
- **Contoh:** Evidence Airflow dag4_main_success: 147 klaim diskor (rata-rata 0,1508) → LOW 81, MEDIUM 53, HIGH 13, model v20261202064042.
- **Sumber:** Project: msig_de/risk.py (write_enrichment, categorize); msig_de/warehouse.py (fact_claim upsert); config.yaml › risk_model.thresholds
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Apa gunanya risk_model_version di setiap baris fakta?" (pertanyaan LAB M5.2)
- **Transisi:** Bagaimana versi model baru menjadi ACTIVE?

## Slide 25 — Registry and controlled activation: CANDIDATE → ACTIVE

- **Section:** E. USE CASE 2 — ENRICH · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta memahami registry, status model, dan aktivasi terkontrol di DAG 05.
- **Penjelasan:** Status: CANDIDATE (terlatih & dievaluasi) → ACTIVE (aktivasi eksplisit) → RETIRED (digantikan). activate() dalam satu transaksi: cek versi terdaftar, ACTIVE lama → RETIRED, versi ini → ACTIVE (activated_at/by), audit_log MODEL_ACTIVATE. DAG 05: prepare_history → train_anomaly_candidate | train_risk_candidate → evaluate_candidates (ROC-AUC ≥ 0,60, Brier ≤ 0,15, recall anomali ≥ 0,40; gagal → task error) → activate_models hanya bila dag_run.conf.activate == true. Jalur manual: step13 --activate (LAB M5.1).
- **Contoh:** Evidence: query read-only 2026-12-13 — masing-masing model 1 ACTIVE + 3 CANDIDATE; run Airflow dag5_model_training dengan activate=false → kandidat tetap CANDIDATE.
- **Sumber:** msig_de/model_registry.py (save_and_register, activate, load_active); msig_de/training_tasks.py (ACCEPTANCE, evaluate, activate); dag_05_model_training.py; read-only SQL governance.model_registry
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Kenapa evaluasi lulus saja belum cukup untuk aktivasi?"
- **Transisi:** Apa yang terjadi bila ENRICH gagal?

## Slide 26 — ENRICH failure policy: never publish misleading AI fields

- **Section:** E. USE CASE 2 — ENRICH · **Status:** CORE · **Durasi:** 1 menit
- **Tujuan pembelajaran:** Peserta paham kebijakan kegagalan enrichment yang sebenarnya.
- **Penjelasan:** Tabel: tidak ada model ACTIVE → status NO_ACTIVE_MODEL, publish tetap jalan, baris baru tanpa skor (fail-open terlihat); tidak ada klaim → NO_CLAIMS; skor di luar [0,1] → write_enrichment menolak, task FAILED, tidak ada publish (fail-closed); hash mismatch/fitur tidak kompatibel → exception → jalur kegagalan.
- **Contoh:** Evidence skenario E: versi yang menskor = versi ACTIVE di registry (v20261202064042).
- **Sumber:** Project: msig_de/risk.py (score_run, write_enrichment); msig_de/model_registry.py (load_active); scenario_E.json
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Kenapa NO_ACTIVE_MODEL tidak menghentikan pipeline?"
- **Transisi:** Cek pemahaman DETECT dan ENRICH.

## Slide 27 — Knowledge check 1 — DETECT and ENRICH

- **Section:** E. USE CASE 2 — ENRICH · **Status:** CORE · **Durasi:** 2 menit
- **Tujuan pembelajaran:** Menguji pemahaman (bukan hafalan) DETECT dan ENRICH sebelum masuk DIAGNOSE.
- **Penjelasan:** Jawaban yang diharapkan dan poin diskusi ada di M5_Trainer_Teaching_Guide.md §9 (dokumen trainer, tidak ikut paket peserta). Arahkan peserta kembali ke slide contoh C, fitur klaim 18127, dan slide threshold bila jawaban kurang tepat.
- **Contoh:** Gunakan angka nyata: skor IF −0,052, skor risiko 0,29 dekat batas 0,30.
- **Sumber:** —
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** Pertanyaan ada di slide.
- **Transisi:** Use case ketiga: DIAGNOSE dengan LLM.

## Slide 28 — DIAGNOSE use case: why did this run fail, and what to check?

- **Section:** F. USE CASE 3 — DIAGNOSE · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta bisa mendefinisikan use case DIAGNOSE secara lengkap.
- **Penjelasan:** Diagram: evidence insiden (monitoring.task_runs, dq_results, anomaly_results, gate.json) → llm.build_payload (sanitasi + batas ukuran + netralisasi injection) → llm.diagnose (REAL_API atau mock berlabel) → llm.validate_output (pydantic DiagnosisModel) → governance.llm_interactions → governance.human_review. Kartu: model/mode, peran manusia, keterbatasan.
- **Contoh:** Output JSON memuat suggested_remediation — itu saran teks, bukan aksi.
- **Sumber:** msig_de/incidents.py (_evidence, create_incident, diagnose_latest_incident, request_human_review); msig_de/llm.py (build_payload, diagnose, validate_output); msig_de/security.py
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Data apa dari insiden yang TIDAK boleh dikirim ke LLM eksternal?"
- **Transisi:** Apa beda inferensi LLM dengan inferensi ML yang tadi?

## Slide 29 — DIAGNOSE: an LLM turns sanitized evidence into hypotheses

- **Section:** F. USE CASE 3 — DIAGNOSE · **Status:** CORE · **Durasi:** 1 menit
- **Tujuan pembelajaran:** Peserta paham mengapa LLM cocok untuk investigasi dan bedanya dengan inferensi ML.
- **Penjelasan:** LLM inference: aplikasi menyusun prompt (instruksi + konteks) → API → teks → parse + validasi → simpan. ML inference: vektor fitur → model → skor → cek rentang. Tabel: input token vs fitur tetap; output teks vs skor; input sama bisa memberi output berbeda; biaya per token dan latensi detik–menit.
- **Contoh:** LLM bisa merangkum dan menghubungkan observasi, tetapi tidak tahu penyebab sebenarnya di luar konteks yang dikirim.
- **Sumber:** Project: msig_de/llm.py, msig_de/incidents.py; OWASP Top 10 for LLM Applications 2025
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Kalau input sama bisa memberi jawaban berbeda, bagaimana kita mengauditnya?" (petunjuk: prompt_sha256 dan raw_output disimpan)
- **Transisi:** Kita lihat rantai lengkapnya dengan fungsi dan tabel nyata.

## Slide 30 — Incident → evidence → sanitize → LLM → validate → human review

- **Section:** F. USE CASE 3 — DIAGNOSE · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta bisa menelusuri rantai DIAGNOSE dengan fungsi dan tabel yang sebenarnya.
- **Penjelasan:** Baris atas = fungsi; baris bawah = tabel/konfigurasi yang dibaca atau ditulis. 1 create_incident() menulis monitoring.incidents (severity CRITICAL bila gate FAIL, selain itu HIGH). 2 _evidence() membaca task_runs, dq_results (≤25 rule gagal), anomaly_results (≤10), gate.json, metadata kolom nama:tipe. 3 build_payload() menyanitasi dengan pola security.py, log ≤ 4.000 karakter dibungkus <untrusted_log>, total ≤ 12.000. 4 diagnose(): REAL_API (timeout 90 s, 3 percobaan) atau mock. 5 validate_output(). 6 request_human_review() membuat item INCIDENT, LLM_DIAGNOSIS, dan QUARANTINE_BATCH (bila gate FAIL). Kartu bawah: pemicu, apa yang diterima LLM, apa yang terjadi berikutnya.
- **Contoh:** Keputusan manusia: `python -m msig_de.incidents review --review-id N --decision APPROVED|REJECTED --reviewer NAMA` atau tombol di Streamlit (Trainer Mode).
- **Sumber:** msig_de/incidents.py; msig_de/llm.py; msig_de/security.py; config.yaml › llm; 16_Technical_Documentation/WORKED_EXAMPLES.md (Example E)
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Di langkah mana prompt injection dinetralkan?"
- **Transisi:** Detail langkah 3: sanitasi.

## Slide 31 — Sanitize in code before the prompt — not by asking the LLM

- **Section:** F. USE CASE 3 — DIAGNOSE · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta paham sanitasi sebagai kontrol programatik.
- **Penjelasan:** Log operasional bisa berisi connection string, IP, password di pesan error, email. Pola SECRET_PATTERNS dan PII_PATTERNS (security.py) mengganti nilai dengan token [REDACTED_*] sebelum prompt dibangun; INJECTION_PATTERNS mendeteksi dan mengganti frasa seperti 'ignore previous instructions' dengan [FILTERED_INSTRUCTION]; ukuran dibatasi.
- **Contoh:** Contoh raw log di slide ILLUSTRATIVE (nilai palsu). Evidence step18: payload_contains_secret = false, payload_contains_email = false. Skenario D: 2 pola injection di log nyata terdeteksi dan dinetralkan.
- **Sumber:** Project: msig_de/security.py (SECRET_PATTERNS, PII_PATTERNS, INJECTION_PATTERNS); msig_de/incidents.py (_evidence); 15_Execution_Evidence/08_ai/step18_validate_ai_output.json
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Pola apa yang mungkin belum tertangkap regex ini?"
- **Transisi:** Bagaimana prompt-nya disusun?

## Slide 32 — The prompt defines role, rules and an exact JSON contract

- **Section:** F. USE CASE 3 — DIAGNOSE · **Status:** CORE · **Durasi:** 1 menit
- **Tujuan pembelajaran:** Peserta memahami desain prompt untuk investigasi insiden.
- **Penjelasan:** SYSTEM_PROMPT di llm.py: peran analis insiden untuk platform SINTETIS, isi <untrusted_log> diperlakukan sebagai data, larangan (tidak bisa query, mengubah data, membaca kredensial, override gate, remediasi), pemisahan fakta vs hipotesis, dan kontrak JSON 8 key. Request OpenRouter memakai response_format json_object. Setiap panggilan menyimpan prompt_sha256.
- **Contoh:** DiagnosisModel memaksa severity ∈ LOW/MEDIUM/HIGH/CRITICAL dan list tidak kosong.
- **Sumber:** Project: msig_de/llm.py (SYSTEM_PROMPT, DiagnosisModel); OpenRouter API reference — response_format
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Kenapa output terstruktur lebih mudah diaudit daripada teks bebas?"
- **Transisi:** Setelah output datang, bagaimana divalidasi?

## Slide 33 — Validate the structure in code; validate the content with a human

- **Section:** F. USE CASE 3 — DIAGNOSE · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta membedakan validasi bentuk (kode) dan kebenaran isi (manusia).
- **Penjelasan:** validate_output: ekstrak JSON (termasuk yang dibungkus ```json), validasi skema pydantic, cek kebijakan (SQL destruktif ditandai dan disimpan untuk reviewer, tidak pernah dieksekusi), human_review_required dipaksa true. Tabel kiri: 7 kasus uji step18 dan hasilnya.
- **Contoh:** Uji coba REAL_API di LAB M5.4: 6 hipotesis untuk batch yang diblok; yang pertama benar (nilai sumber tidak valid), tetapi ada yang keliru, misalnya 'hanya 72 dari 149 baris dievaluasi' (149 = semua tabel, 72 = klaim) dan 'gate tercatat SUCCESS padahal FAIL' (task gate memang sukses membuat keputusan FAIL).
- **Sumber:** Project: msig_de/llm.py (validate_output); 15_Execution_Evidence/08_ai/step18_validate_ai_output.json; 17_Praktikum/M5_AI_Pipeline_Workflow/LAB.md (M5.3, M5.4)
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Bagaimana reviewer membuktikan hipotesis keliru dari evidence?" (pertanyaan LAB M5.4)
- **Transisi:** Mode nyata, mock, dan fallback.

## Slide 34 — REAL_API, OFFLINE_MOCK and labelled fallback

- **Section:** F. USE CASE 3 — DIAGNOSE · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta membedakan pemanggilan LLM nyata, mock, dan fallback.
- **Penjelasan:** LLM_MODE dari environment (default OFFLINE_MOCK). REAL_API: OpenRouter qwen/qwen3.8-flash, timeout 90 s, max_retries 2 (3 percobaan), backoff min(2ⁿ, 8) s, temperature 0, input ≤ 12.000 karakter, key hanya dari environment. OFFLINE_MOCK: aturan keyword 'rules-v1', selalu berlabel [OFFLINE_MOCK], menguji alur bukan reasoning. OFFLINE_MOCK_FALLBACK: panggilan nyata gagal 3× atau output tidak valid → jawaban mock berlabel; insiden tetap tercatat.
- **Contoh:** Evidence: skenario D REAL_API VALID 38,0 s dengan 2 pola injection dinetralkan; run Airflow quality_gate_blocked REAL_API VALID 45,1 s. Re-validasi step18 atas 14 interaksi tersimpan: 13 OK, interaksi #8 gagal parse (raw output lama terpotong sebelum perbaikan penyimpanan). Database saat ini: 7 REAL_API, 12 OFFLINE_MOCK, 2 OFFLINE_MOCK_FALLBACK. Provider Anthropic diimplementasikan tetapi tidak dieksekusi.
- **Sumber:** Project: msig_de/llm.py (diagnose, _call_openrouter); config.yaml › llm; scenario_D.json; step18_validate_ai_output.json; OpenRouter API reference
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Kapan mode mock justru lebih tepat daripada REAL_API?"
- **Transisi:** Contoh lengkap satu insiden nyata.

## Slide 35 — Worked example E: injection neutralized, a human still decides

- **Section:** F. USE CASE 3 — DIAGNOSE · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta menelusuri satu interaksi LLM nyata dari kegagalan sampai antrean review.
- **Penjelasan:** Baca tabel: warehouse_publish gagal (injeksi skenario D) → incident 18 severity HIGH (aturan kode) → build_payload mendeteksi 2 pola dan menggantinya dengan [FILTERED_INSTRUCTION] → REAL_API qwen/qwen3.8-flash, 1 percobaan, 37,97 s, token 2.936/4.152 → VALID tanpa error → llm_interactions #18, insiden IN_REVIEW → item review 43 dan 44 PENDING.
- **Contoh:** Model sendiri menulis di field uncertainty bahwa detail permission-denied berasal dari log tidak tepercaya. Sumber: WORKED_EXAMPLES.md Example E, scenario_D.json.
- **Sumber:** 16_Technical_Documentation/WORKED_EXAMPLES.md (Example E); 15_Execution_Evidence/11_scenarios/scenario_D.json; read-only SQL governance.llm_interactions (interaction 18)
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Severity HIGH muncul dua kali — dari code dan dari LLM. Mana yang dipakai sistem?" (knowledge check 2)
- **Transisi:** Batas wewenang DIAGNOSE.

## Slide 36 — DIAGNOSE is advisory: it recommends, humans decide

- **Section:** F. USE CASE 3 — DIAGNOSE · **Status:** CORE · **Durasi:** 1 menit
- **Tujuan pembelajaran:** Peserta paham batas DIAGNOSE: diagnosis dan rekomendasi saja, tanpa remediasi otomatis.
- **Penjelasan:** Dua pemicu: jalur blocked (gate FAIL) dan jalur failure (task teknis gagal, trigger_rule one_failed). Keduanya berakhir di human review dan notifikasi lokal; mark_run_* sengaja exit 1. Kotak kanan: hal yang tidak pernah boleh dilakukan LLM. Controlled autonomy hanya konsep.
- **Contoh:** Remediasi di proyek selalu manual, mis. perbaiki_upstream.sql di sumber lalu rerun aman (LAB M5.4 4c).
- **Sumber:** Project: dag_04_main_ai_pipeline.py; msig_de/incidents.py (request_human_review, notify)
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Apa risikonya bila LLM diberi akses tulis untuk 'memperbaiki sendiri'?" (pertanyaan LAB M5.4)
- **Transisi:** Cek pemahaman DIAGNOSE.

## Slide 37 — Knowledge check 2 — DIAGNOSE

- **Section:** F. USE CASE 3 — DIAGNOSE · **Status:** CORE · **Durasi:** 2 menit
- **Tujuan pembelajaran:** Menguji pemahaman sanitasi, validasi, mode, dan batas wewenang LLM.
- **Penjelasan:** Jawaban dan poin diskusi ada di M5_Trainer_Teaching_Guide.md §9 (dokumen trainer). Kaitkan jawaban ke contoh E dan tabel mode.
- **Contoh:** Interaksi #18 (REAL_API) dan interaksi fallback #1–#2 bisa dipakai sebagai bahan diskusi.
- **Sumber:** —
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** Pertanyaan ada di slide.
- **Transisi:** Masuk ke orkestrasi: Airflow.

## Slide 38 — Why AI needs orchestration — and how a script becomes a task

- **Section:** G. AIRFLOW ORCHESTRATION · **Status:** CORE · **Durasi:** 1 menit
- **Tujuan pembelajaran:** Peserta paham alasan orkestrasi dan cara script menjadi task.
- **Penjelasan:** Model risiko butuh data yang sudah divalidasi; model anomali butuh batch_metrics; diagnosis butuh insiden. Tabel kiri: script manual vs workflow terorkestrasi (dependensi, jadwal, retry & timeout, log & histori, jalur kegagalan). Kanan: fungsi Python t_<task> → CLI msig_de.pipeline task → BashOperator di venv proyek (isolasi dependensi dari Airflow). Tidak dipakai: TaskFlow API, Sensor.
- **Contoh:** Airflow 2.10.5, LocalExecutor, metadata DB airflow_meta.
- **Sumber:** Apache Airflow 2.10.5 docs — Core Concepts (DAGs, Tasks); Project: 09_Airflow_Orchestration/dags/msig_common.py
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Kenapa tidak semua tahap digabung jadi satu script besar?"
- **Transisi:** Kosakata Airflow yang perlu dikuasai.

## Slide 39 — Airflow vocabulary: DAG, task, operator, scheduler, branch

- **Section:** G. AIRFLOW ORCHESTRATION · **Status:** CORE · **Durasi:** 2 menit
- **Tujuan pembelajaran:** Peserta menguasai enam istilah inti Airflow dengan contoh proyek.
- **Penjelasan:** DAG = graf berarah tanpa siklus berisi task dan urutannya (msig_04_main_ai_pipeline, harian, max_active_runs 1). Task = satu langkah yang bisa dijalankan, di-retry, dan dicatat. Operator = template cara task berjalan (BashOperator, BranchPythonOperator; ShortCircuitOperator di DAG 02). Scheduler = service yang terus hidup, membuat DAG run yang jatuh tempo dan mengantrekan task siap. Dependency = `a >> b`. Branching = memilih satu jalur saat runtime; sisanya skipped. Bawah: task instance dan trigger rule.
- **Contoh:** Contoh dependency nyata: batch_metrics >> anomaly_inference >> quality_gate.
- **Sumber:** Apache Airflow 2.10.5 docs — Core Concepts; 09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py; 09_Airflow_Orchestration/dags/msig_common.py
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Apa beda task dan task instance?"
- **Transisi:** Lalu apa beda DAG dan pipeline?

## Slide 40 — DAG vs pipeline: same task code, two ways to run it

- **Section:** G. AIRFLOW ORCHESTRATION · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta membedakan DAG (orkestrasi) dan pipeline (logika bisnis) serta konteks eksekusinya.
- **Penjelasan:** Kiri: msig_de/pipeline.py berisi 19 fungsi task; dijalankan lokal dengan `python -m msig_de.pipeline run --mode INCREMENTAL` (TERMINAL / CLI). Kanan: dag_04 hanya mengatur urutan, jadwal, retry, branch, trigger rule; setiap task menjalankan `python -m msig_de.pipeline task <id> --run-id ...` (dilihat di AIRFLOW UI). Tabel: siapa yang memulai, format run ID, cara jalur kegagalan dijalankan. Catatan bawah: file .py tidak selalu CLI — Streamlit juga Python tetapi GUI.
- **Contoh:** Run A memakai runner Python (inc_20261211T072338_5d9da6); run Airflow memakai run_id Airflow (dag4_main_success__143537); keduanya tercatat di monitoring.pipeline_runs dengan kolom orchestrator.
- **Sumber:** msig_de/pipeline.py (MAIN_TASKS, run_pipeline, main); 09_Airflow_Orchestration/dags/msig_common.py (pipeline_task); 17_Praktikum/M5_AI_Pipeline_Workflow/LAB.md §3
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Kalau hasilnya sama, kenapa perlu Airflow?"
- **Transisi:** Bagaimana persisnya Airflow memanggil kode proyek?

## Slide 41 — How Airflow calls the project: pipeline_task() builds a BashOperator

- **Section:** G. AIRFLOW ORCHESTRATION · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta bisa membaca pipeline_task() dan perintah yang benar-benar dijalankan Airflow.
- **Penjelasan:** Baca kode: PY menunjuk venv proyek (bukan venv Airflow); RUN adalah template Jinja '{{ run_id }}'. Baris ▶: task di NO_RETRY_TASKS mendapat retries=0; cmd menyusun `cd <repo> && <PY> -m msig_de.pipeline task <id> --run-id <run_id>`; BashOperator menjalankan cmd. Kotak tengah: perintah nyata dari log Airflow (path repo disingkat <repo>). Exit code 0 = success; non-zero = failed → retry atau jalur kegagalan.
- **Contoh:** Lima task tanpa retry mengubah state penting: quality_gate, warehouse_publish, reconciliation, commit_watermark, schema_validation.
- **Sumber:** 09_Airflow_Orchestration/dags/msig_common.py (pipeline_task, NO_RETRY_TASKS); 15_Execution_Evidence/09_airflow/msig_04_main_ai_pipeline/dag4_main_success__143537/anomaly_inference__try1.log
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Kenapa task yang mengubah state penting tidak boleh di-retry membabi buta?"
- **Transisi:** Urutan task ditentukan dependency.

## Slide 42 — Dependencies decide order; data travels through the database

- **Section:** G. AIRFLOW ORCHESTRATION · **Status:** CORE · **Durasi:** 1 menit
- **Tujuan pembelajaran:** Peserta paham dependency dan cara data berpindah antar task.
- **Penjelasan:** profile, great_expectations, dan batch_metrics sama-sama hanya butuh transform → paralel. anomaly_inference wajib setelah batch_metrics. claim_risk_classification setelah gate; enrich sebelum warehouse_publish. Satu task incremental_extract untuk semua tabel sumber. Data besar lewat PostgreSQL dan folder run (risk_scores.parquet, gate.json) dengan kunci run_id; metadata kecil lewat template run_id dan XCom.
- **Contoh:** Dokumentasi Airflow: XCom untuk data kecil, bukan DataFrame.
- **Sumber:** Apache Airflow 2.10.5 docs — XComs; Project: dag_04_main_ai_pipeline.py; msig_de/runtime.py (run_dir)
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Apa risikonya mengirim DataFrame lewat XCom?"
- **Transisi:** Kita gambar alur DAG 04 yang sebenarnya.

## Slide 43 — Actual DAG 04 flow: from initialize to finalize

- **Section:** G. AIRFLOW ORCHESTRATION · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta membaca alur jalur utama DAG 04 persis seperti dependency di kode.
- **Penjelasan:** Baris 1: initialize → source_availability → incremental_extract → schema_validation → raw_staging → transform. Baris 2 (baca dari kanan): tiga task paralel setelah transform; batch_metrics → anomaly_inference (AI DETECT); profile, great_expectations, anomaly_inference → quality_gate → gate_branch. PASS/PASS_WITH_WARNINGS → baris 3: claim_risk_classification → enrich (AI ENRICH) → warehouse_publish → refresh_data_marts → baris 4 (ular, kanan ke kiri): reconciliation → commit_watermark → update_metrics → finalize. Warna: teal konvensional, abu validasi/gate, ungu AI, hijau publish/watermark.
- **Contoh:** Run dag4_main_success: semua task jalur utama success; jalur blocked dan failure skipped.
- **Sumber:** 09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py (dependency lines); 15_Execution_Evidence/09_airflow/airflow_validation_matrix.json (dag4_main_success)
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Kenapa commit_watermark diletakkan setelah reconciliation, bukan setelah publish?"
- **Transisi:** Bagaimana dengan jalur FAIL dan task yang crash?

## Slide 44 — Gate branch and ONE_FAILED: the two failure paths of DAG 04

- **Section:** G. AIRFLOW ORCHESTRATION · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta memahami branching gate dan jalur kegagalan teknis (ONE_FAILED) beserta bukti task state nyata.
- **Penjelasan:** gate_branch (BranchPythonOperator) membaca gate_decision lewat Connection msig_monitoring_db: PASS/PASS_WITH_WARNINGS → claim_risk_classification; FAIL atau None → quarantine_batch (jalur aman). Path 1: quarantine_batch → create_incident → llm_diagnosis → human_review → notify → mark_run_blocked (exit 1). Path 2: incident_on_failure dengan trigger_rule ONE_FAILED (upstream: initialize + semua task utama) → llm_diagnosis_on_failure → human_review_on_failure → notify_on_failure → mark_run_failed (exit 1). Tabel: state nyata dua run Airflow.
- **Contoh:** dag4_technical_failure: reconciliation failed → commit_watermark upstream_failed (watermark tidak maju) → incident_on_failure success → mark_run_failed failed → DAG run failed, sesuai ekspektasi.
- **Sumber:** dag_04_main_ai_pipeline.py (_branch, blocked list, incident_on_failure, _finish); msig_common.py (gate_decision); airflow_validation_matrix.json (dag4_quality_gate_blocked, dag4_technical_failure)
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Kenapa run yang kegagalannya sudah ditangani tetap harus FAILED?" (knowledge check 3)
- **Transisi:** Training punya DAG sendiri.

## Slide 45 — Separate training DAG, configuration-driven AI tasks

- **Section:** G. AIRFLOW ORCHESTRATION · **Status:** CORE · **Durasi:** 1 menit
- **Tujuan pembelajaran:** Peserta paham pemisahan DAG training dan inference serta konfigurasi berversi.
- **Penjelasan:** msig_05_model_training @weekly: prepare_history → dua kandidat paralel → evaluate_candidates → activate_models (hanya bila conf.activate == true). Tabel: perbedaan jadwal, resource, kapan gagal, dan hasil. Kanan: parameter AI di config.yaml (n_estimators 300, threshold_quantile 0,95, label_cutoff_date, thresholds 0,15/0,30, timeout 90, max_retries 2, temperature 0). Secret tidak pernah di config atau DAG: LLM_MODE, LLM_PROVIDER, LLM_MODEL, API key dari environment; koneksi Airflow dari AIRFLOW_CONN_*.
- **Contoh:** Evidence: dag5_model_training sukses dengan activate=false → kandidat tetap CANDIDATE.
- **Sumber:** Project: 09_Airflow_Orchestration/dags/dag_05_model_training.py; 00_Project_Configuration/config.yaml; airflow_validation_matrix.json (dag5_model_training)
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Siapa yang boleh mengubah threshold di config.yaml, dan bagaimana perubahan itu di-review?"
- **Transisi:** Bukti eksekusi semua DAG.

## Slide 46 — Executed in real Airflow: 10 of 10 runs behaved as expected

- **Section:** G. AIRFLOW ORCHESTRATION · **Status:** CORE · **Durasi:** 1 menit
- **Tujuan pembelajaran:** Peserta melihat bukti eksekusi nyata di Airflow.
- **Penjelasan:** Validation matrix: 5 DAG ditemukan tanpa import error; 10 dari 10 run sesuai ekspektasi. Tabel: main_success, airflow_retry, quality_gate_blocked (REAL_API 45,1 s VALID), technical_failure, safe_rerun, model_training. Screenshot grid: kolom = run, baris = task; hijau sukses, merah gagal, merah muda skipped.
- **Contoh:** Skenario 'inference enrichment gagal' tidak dijalankan sebagai run khusus; kebijakannya dijelaskan dari kode.
- **Sumber:** Project: 15_Execution_Evidence/09_airflow/airflow_validation_matrix.json, dag_discovery.json, msig_04_main_ai_pipeline/*/; screenshots/airflow_main_dag_grid.png
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Di grid, bagaimana Anda mengenali run yang diblok gate dibanding run yang crash?"
- **Transisi:** Cek pemahaman Airflow.

## Slide 47 — Knowledge check 3 — Airflow orchestration

- **Section:** G. AIRFLOW ORCHESTRATION · **Status:** CORE · **Durasi:** 2 menit
- **Tujuan pembelajaran:** Menguji pemahaman DAG vs pipeline, branching, trigger rule, dan retry.
- **Penjelasan:** Jawaban dan poin diskusi ada di M5_Trainer_Teaching_Guide.md §9 (dokumen trainer). Bila waktu tersisa, buka dag_04_main_ai_pipeline.py dan tunjukkan baris yang menjawab tiap pertanyaan.
- **Contoh:** Gunakan task state nyata dag4_quality_gate_blocked dan dag4_technical_failure.
- **Sumber:** —
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** Pertanyaan ada di slide.
- **Transisi:** Reliability dan monitoring AI.

## Slide 48 — AI failures need explicit policies: fail-open or fail-closed

- **Section:** H. AI RELIABILITY & MONITORING · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta paham kebijakan kegagalan AI, idempotency, dan traceability.
- **Penjelasan:** Tabel: model tidak aktif (DETECT → statistik tetap jalan; ENRICH → publish tanpa skor baru) = fail-open; hash mismatch dan skor di luar [0,1] = fail-closed; error/timeout/JSON tidak valid pada DIAGNOSE = 3 percobaan → fallback mock berlabel (fail-safe). Kanan: rerun idempoten (UPSERT anomaly_results, delete-then-insert enriched_claims, UPSERT fact_claim; panggilan LLM selalu interaksi baru) dan jejak (model_version, SHA-256, run_id, prompt_sha256, mode, tokens, attempts).
- **Contoh:** Kebijakan ditentukan oleh kekritisan bisnis, ditulis, dan diuji.
- **Sumber:** Project: msig_de/{anomaly_model,risk,model_registry,llm,incidents}.py; Breck et al. (2017)
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Untuk pipeline Anda, komponen AI mana yang boleh fail-open?"
- **Transisi:** Bagaimana memantau eksekusi AI?

## Slide 49 — Monitor AI execution in Prometheus; keep AI outputs in PostgreSQL

- **Section:** H. AI RELIABILITY & MONITORING · **Status:** CORE · **Durasi:** 1 menit
- **Tujuan pembelajaran:** Peserta tahu apa yang dimonitor dan di mana disimpan.
- **Penjelasan:** Exporter (msig_de/exporter.py, port 9108) mengekspos metrik numerik dengan label terbatas (anomaly score/flag, durasi inference, kategori risiko run terakhir, jumlah request LLM per mode/status, durasi LLM, insiden, review). Output AI disimpan di anomaly_results, enriched_claims, kolom risk di fact_claim, model_registry, llm_interactions, incidents, human_review. Label tidak boleh berisi ID klaim, data pribadi, atau teks LLM. Belum dimonitor: biaya token, drift, kualitas model pada outcome baru.
- **Contoh:** Screenshot Grafana 'AI & Incident Monitoring' saat capture (angka pada saat itu, bukan kondisi sekarang).
- **Sumber:** Project: msig_de/exporter.py; 13_Infrastructure/grafana/dashboards/05 (AI & Incident Monitoring); 15_Execution_Evidence/screenshots/grafana_05_ai_incidents.png
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Kenapa teks LLM tidak boleh jadi label Prometheus?"
- **Transisi:** Bagaimana semua ini dipindah ke cloud?

## Slide 50 — Cloud Composer is managed Airflow — not an AI service

- **Section:** I. GOOGLE CLOUD COMPOSER · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta paham Cloud Composer dan tanggung jawab yang tetap ada.
- **Penjelasan:** Cloud Composer, kini bernama Managed Service for Apache Airflow, menyediakan lingkungan Airflow terkelola (cluster GKE untuk scheduler/triggerer/worker, web server, database metadata, bucket lingkungan, Cloud Logging/Monitoring). Tabel: yang dikelola Google vs yang tetap tanggung jawab tim (DAG, dependensi, connection/secret, IAM, jaringan, biaya, monitoring workflow).
- **Contoh:** Status proyek: konseptual, tidak diprovisikan (ILLUSTRATIVE_ONLY).
- **Sumber:** Google Cloud docs — Managed Service for Apache Airflow (Cloud Composer) overview / concepts (docs.cloud.google.com/composer/docs/concepts), accessed 3 Dec 2026
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Apa yang tetap tanggung jawab tim Anda bila memakai Composer?" (pertanyaan LAB M5.5)
- **Transisi:** Pemetaan komponen lokal ke Google Cloud.

## Slide 51 — From local workshop to Google Cloud: a mapping, not a copy

- **Section:** I. GOOGLE CLOUD COMPOSER · **Status:** CORE · **Durasi:** 1 menit
- **Tujuan pembelajaran:** Peserta bisa memetakan arsitektur lokal ke cloud secara realistis.
- **Penjelasan:** Tabel: pemetaan komponen (Airflow → Composer, PostgreSQL → Cloud SQL, file run → Cloud Storage, warehouse → BigQuery dengan MERGE, inference .venv → image/KubernetesPodOperator atau Vertex AI, OpenRouter → endpoint LLM yang disetujui, .env → Secret Manager, role DB → service account + IAM, Prometheus/Grafana → Cloud Monitoring). Kanan: 8 langkah adaptasi. BashOperator proyek memanggil path .venv lokal dan mengasumsikan LocalExecutor.
- **Contoh:** Semua opsi, bukan pengganti satu-satu; tidak ada resource yang diprovisikan.
- **Sumber:** Project: 01_Architecture/deployment_topology.md; 16_Technical_Documentation/airflow_orchestration.md; Google Cloud docs — Composer, BigQuery, Secret Manager, Vertex AI, IAM
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Langkah adaptasi mana yang paling lama di organisasi Anda?"
- **Transisi:** Saatnya demonstrasi.

## Slide 52 — Demo 1 — ENRICH: score a business day and trace the model version

- **Section:** J. DEMONSTRATION · **Status:** CORE · **Durasi:** 3 menit (bagian slot praktik)
- **Tujuan pembelajaran:** Mendemonstrasikan ENRICH end-to-end dan membuktikan versi model tercatat.
- **Penjelasan:** Working directory: root repo, venv proyek aktif. Langkah 3 menulis DB: `python 08_AI_Integration/step13_train_claim_risk_model.py --activate`, `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1`, `python 08_AI_Integration/step14_enrich_claim_data.py`. Expected output (LAB M5.2, angka akan berbeda): classification SCORED, enrichment ENRICHED + category_distribution, advisory_only true. Validasi: `python 17_Praktikum/cek.py M5` → baris model ACTIVE dan klaim punya skor. Query opsional (DATABASE CLIENT, read-only): SELECT claim_risk_category, count(*) FROM staging.enriched_claims WHERE run_id = '<run_id>' GROUP BY 1.
- **Contoh:** Di Streamlit: D. End-to-End Pipeline Execution → Klaim Ter-enrich AI.
- **Sumber:** 17_Praktikum/M5_AI_Pipeline_Workflow/LAB.md (M5.1, M5.2); 08_AI_Integration/README.md
- **Demo:** Langkah 1–7 di slide (1 Open file · 2 Review logic · 3 Execute (writes) · 4 Inspect · 5 Validate · 6 Interpret · 7 Next)
- **Output yang diharapkan:** lihat baris '5 Validate' dan '6 Interpret' di slide; checker `python 17_Praktikum/cek.py M5`
- **Pertanyaan ke peserta:** "Model versi berapa yang memberi skor pada klaim teratas?"
- **Transisi:** Demo 2: batch rusak dan diagnosis.

## Slide 53 — Demo 2 — DIAGNOSE: block a bad batch, review the diagnosis

- **Section:** J. DEMONSTRATION · **Status:** CORE · **Durasi:** 4 menit (bagian slot praktik)
- **Tujuan pembelajaran:** Mendemonstrasikan jalur blocked → insiden → diagnosis → human review tanpa remediasi otomatis.
- **Penjelasan:** Langkah 3 menulis DB: `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject-source dq_failure` → run BLOCKED, fact_claim tidak berubah; lalu `python 08_AI_Integration/step17_analyze_incident.py` (default OFFLINE_MOCK, label terlihat). REAL_API hanya bila trainer membagikan key latihan (`--mode REAL_API`, ±1 menit). Inspect di Streamlit F → Incident & Human Review. Validasi `python 17_Praktikum/cek.py M5` → insiden, diagnosis VALID, human review. Jangan tampilkan .env atau key.
- **Contoh:** Expected (LAB M5.4): rule CRITICAL CLM_AMOUNT_POSITIVE, CLM_STATUS_VALID + dua rule GX; diagnosis mock severity CRITICAL dengan saran 'Fix the upstream feed and re-run'.
- **Sumber:** 17_Praktikum/M5_AI_Pipeline_Workflow/LAB.md (M5.4); 08_AI_Integration/step17_analyze_incident.py
- **Demo:** Langkah 1–7 di slide (1 Open file · 2 Review logic · 3 Execute (writes) · 4 Inspect · 5 Validate · 6 Interpret · 7 Next)
- **Output yang diharapkan:** lihat baris '5 Validate' dan '6 Interpret' di slide; checker `python 17_Praktikum/cek.py M5`
- **Pertanyaan ke peserta:** "Hipotesis mana yang didukung evidence, dan mana yang tidak?"
- **Transisi:** Demo 3 (opsional): membaca DAG di Airflow.

## Slide 54 — Demo 3 — Airflow: read DAG 04 and match it to the code

- **Section:** J. DEMONSTRATION · **Status:** OPTIONAL · **Durasi:** 0–3 menit (opsional; bisa sesudah kelas)
- **Tujuan pembelajaran:** Mendemonstrasikan cara membaca DAG 04 di Airflow UI dan mencocokkannya dengan kode (opsional, bila lingkungan Airflow siap).
- **Penjelasan:** Buka dag_04_main_ai_pipeline.py dan msig_common.py di VS Code. `bash 09_Airflow_Orchestration/airflow.sh start`, lalu http://127.0.0.1:8080 (password dari .env — jangan ditampilkan). Buka run yang sudah ada (mis. run blocked) di Graph/Grid; tunjukkan task skipped dan mark_run_blocked merah. Tanpa UI: `bash 09_Airflow_Orchestration/airflow.sh cli dags list-import-errors`. Validasi struktur DAG latihan: `python 17_Praktikum/cek.py M5` (DagBag read-only). Jangan memicu DAG bersamaan dengan runner Python pada DB yang sama.
- **Contoh:** Evidence screenshot grid: 15_Execution_Evidence/screenshots/airflow_main_dag_grid.png.
- **Sumber:** 17_Praktikum/M5_AI_Pipeline_Workflow/LAB.md (M5.5); 09_Airflow_Orchestration/airflow.sh; 15_Execution_Evidence/09_airflow/
- **Demo:** Langkah 1–7 di slide (1 Open file · 2 Review logic · 3 Execute · 4 Inspect · 5 Validate · 6 Interpret · 7 Next)
- **Output yang diharapkan:** lihat baris '5 Validate' dan '6 Interpret' di slide; checker `python 17_Praktikum/cek.py M5`
- **Pertanyaan ke peserta:** "Task mana di grid yang memanggil model AI?"
- **Transisi:** Praktik terpandu.

## Slide 55 — Guided practice (15 minutes): enrich, block, diagnose, validate

- **Section:** J. GUIDED PRACTICE · **Status:** CORE · **Durasi:** 8 menit (sisa slot praktik setelah Demo 1–2)
- **Tujuan pembelajaran:** Praktik terpandu realistis dalam slot 15 menit.
- **Penjelasan:** Prioritas: demo ENRICH (Demo 1), demo blocked + DIAGNOSE (Demo 2), Latihan M5.3 (validator output LLM, `17_Praktikum/M5_AI_Pipeline_Workflow/latihan/m5_validasi_llm.py`, cek dengan `python 17_Praktikum/cek.py M5`). M5.4 langkah 4c (perbaikan upstream + rerun aman) dan M5.5 (DAG sendiri, Jalur Lengkap) menjadi pekerjaan rumah atau demo trainer.
- **Contoh:** Bila peserta buntu di M5.3, arahkan ke hint di LAB.md; solusi referensi hanya ditunjukkan trainer.
- **Sumber:** Project: 17_Praktikum/M5_AI_Pipeline_Workflow/LAB.md; 08_AI_Integration/README.md
- **Demo:** tabel 0–15 menit di slide (perintah dari LAB.md)
- **Output yang diharapkan:** kolom 'Look for' di slide
- **Pertanyaan ke peserta:** "Kasus mana dari 7 kasus M5.3 yang paling sulit, dan kenapa?"
- **Transisi:** Output resmi: AI-Enhanced Workflow.

## Slide 56 — AI-Enhanced Workflow: the design matrix for your own pipeline

- **Section:** K. AI-ENHANCED WORKFLOW · **Status:** CORE · **Durasi:** 1,5 menit
- **Tujuan pembelajaran:** Peserta mengenali output resmi dan bisa mengadaptasinya.
- **Penjelasan:** Kolom DETECT/ENRICH/DIAGNOSE; baris: tipe AI, input, output, penempatan, validasi, keputusan, kegagalan. Kanan: checklist validasi workflow. Dokumen lengkap: M5_AI_Enhanced_Workflow.md dan M5_AI_Use_Case_Catalog.md di folder presentasi.
- **Contoh:** Isi satu kolom untuk use case di tim Anda sebagai latihan refleksi.
- **Sumber:** Project: M5_AI_Enhanced_Workflow.md; M5_AI_Use_Case_Catalog.md; dag_04_main_ai_pipeline.py
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Baris mana yang paling sulit Anda isi untuk use case sendiri?"
- **Transisi:** Ringkasan modul.

## Slide 57 — DETECT. ENRICH. DIAGNOSE. Orchestrated and controlled.

- **Section:** L. SUMMARY · **Status:** CORE · **Durasi:** 1 menit
- **Tujuan pembelajaran:** Merangkum modul dan menjembatani ke M6.
- **Penjelasan:** Rangkum tiga kotak atas dan enam prinsip. Lima pertanyaan di kiri bawah adalah refleksi akhir; minta peserta menjawab satu secara singkat. Jawaban yang disarankan ada di Trainer Teaching Guide §9.
- **Contoh:** Klaim 18127 (skor 0,3154, HIGH, versi tercatat) dan incident 18 (injection dinetralkan, review PENDING) adalah dua contoh yang bisa diingat.
- **Sumber:** —
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** "Satu hal apa yang akan Anda ubah di pipeline Anda setelah modul ini?"
- **Transisi:** M6 — AI Governance & Security: bagaimana memastikan pipeline AI-enhanced aman, terkendali, dan dapat diaudit.

## Slide 58 — References

- **Section:** REFERENCES   ·   OPTIONAL · **Status:** OPTIONAL_REFERENCE · **Durasi:** 0 menit
- **Tujuan pembelajaran:** Menyediakan sumber yang dapat diverifikasi.
- **Penjelasan:** Referensi eksternal diperiksa 3 Desember 2026. Daftar lengkap dan sumber proyek ada di M5_Reference_Register.md.
- **Contoh:** Untuk penelusuran per slide gunakan M5_Slide_Storyboard.md.
- **Sumber:** See M5_Reference_Register.md
- **Demo:** —
- **Output yang diharapkan:** —
- **Pertanyaan ke peserta:** —
- **Transisi:** —
