# M5 — AI in Data Pipeline & Workflow · Panduan Mengajar Trainer

Modul: Day 2 · M5 · 08.30–10.00 (90 menit) · Applied AI Enterprise Training Program — AI for Data Engineering · MSIG Life × MAXY Academy
Deck: `M5_AI_in_Data_Pipeline_and_Workflow_MSIG.pptx` (37 slide; speaker notes identik dengan bagian 11 dokumen ini).

> Semua data, model, skor, dan skenario berasal dari proyek pelatihan SINTETIS. Model risiko klaim bersifat edukatif dan advisory — bukan model fraud produksi, tidak pernah menyetujui/menolak klaim. Jangan membuka `.env`, API key, folder `kunci/`, atau `02_Synthetic_Data/trainer_only/` di proyektor. Cloud Composer hanya konseptual (tidak diprovisikan).

## 1. Prinsip mengajar

**"AI should not merely assist the Data Engineer. AI can become a controlled, observable, and reliable component of the data pipeline itself."**

Jangan mulai dengan kode Python atau konfigurasi Airflow. Mulai dari pipeline konvensional (tanpa AI), lalu tunjukkan di mana AI menambah nilai. Untuk setiap use case pakai pola: masalah bisnis → mengapa AI → tipe AI → input → pemrosesan → output → posisi di pipeline → validasi → kegagalan → orkestrasi & monitoring.

Selalu bedakan: konsep fundamental · contoh ilustratif · implementasi yang ada · hasil eksekusi tervalidasi · eksekusi mock · arsitektur referensi · komponen yang belum dieksekusi.

## 2. Alur cerita lengkap

1. **Pipeline konvensional → AI-enhanced** (slide 3–4): otomasi ≠ AI; AI-assisted development ≠ AI-enabled execution.
2. **Fondasi AI** (5–7): ML vs GenAI vs Agentic (DAG bukan agen); tangga keputusan rules → statistik → ML → LLM → agen; empat pola integrasi (proyek: in-process + LLM API).
3. **Lifecycle & inference** (8–9): training → artifact → registry (CANDIDATE/ACTIVE/RETIRED, SHA-256) → inference; batch vs online; artifact ≠ registry ≠ serving.
4. **DETECT** (10–12): fitur batch; Isolation Forest + statistik; output anomaly_results; model memberi skor, kebijakan memutuskan; task berulang + kebijakan kegagalan.
5. **ENRICH** (13–17): supervised vs unsupervised; fitur as-of dan leakage; LR dipilih (parsimony), performa sedang; sebelum-sesudah dan penyimpanan; kebijakan kegagalan.
6. **DIAGNOSE** (18–23): LLM vs ML inference; sanitasi di kode; prompt + skema JSON; validasi struktur vs kebenaran isi; REAL_API vs mock vs fallback; advisory.
7. **Airflow** (24–29): alasan orkestrasi + script → task; dependensi dan data passing; branching & trigger rule; DAG training vs inference + konfigurasi; DAG lengkap; bukti 10/10 run.
8. **Reliability & monitoring AI** (30–31): fail-open/closed; idempotency; traceability; metrik AI di Prometheus vs output AI di PostgreSQL.
9. **Cloud Composer** (32–33): managed Airflow (kini Managed Service for Apache Airflow); tanggung jawab bersama; pemetaan lokal → GCP (konseptual).
10. **Praktik** (34) → **AI-Enhanced Workflow** (35) → **ringkasan + knowledge check + transisi M6** (36).

## 3. Alokasi waktu

| Bagian | Slide | Menit |
|---|---|---:|
| Introduction | 1–2 | 2 |
| A. Conventional to AI-Enhanced | 3–4 | 3,5 |
| B. AI Fundamentals | 5–7 | 6,5 |
| C. Model Lifecycle & Inference | 8–9 | 4 |
| D. Use Case 1 — DETECT | 10–12 | 6,5 |
| E. Use Case 2 — ENRICH | 13–17 | 10,5 |
| F. Use Case 3 — DIAGNOSE | 18–23 | 12 |
| G. Airflow Orchestration | 24–29 | 15,5 |
| H. AI Reliability & Monitoring | 30–31 | 5 |
| I. Google Cloud Composer | 32–33 | 5 |
| J. Guided Practice | 34 | 15 |
| K. AI-Enhanced Workflow | 35 | 2,5 |
| L. Summary | 36 | 2 |
| References | 37 | 0 |
| **Total** | | **90** |

Jika terlambat: ringkas slide 7 (pola integrasi) dan 9 (inference) menjadi satu kalimat; lewati detail tabel slide 22 (cukup sebutkan tiga mode); di praktik cukup Demo ENRICH + DIAGNOSE sebagai reviewer, Latihan M5.3 jadi pekerjaan rumah.

## 4. Panduan demonstrasi (15 menit) — perintah dari LAB.md / README

| Menit | Demo | Perintah | Yang ditunjukkan | Bukti/ekspektasi |
|---|---|---|---|---|
| 0–3 | ENRICH | `python 08_AI_Integration/step13_train_claim_risk_model.py --activate`; `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1`; `python 08_AI_Integration/step14_enrich_claim_data.py` | model terpilih, distribusi kategori, kolom skor di fact_claim | LAB: selected logistic_regression; ENRICHED + category_distribution; advisory_only true |
| 3–6 | Batch diblok | `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject-source dq_failure` | status BLOCKED, baris fact_claim tidak berubah, insiden dibuat | LAB: CLM_AMOUNT_POSITIVE & CLM_STATUS_VALID CRITICAL 9,5% |
| 6–10 | DIAGNOSE | `python 08_AI_Integration/step17_analyze_incident.py` (default OFFLINE_MOCK); `python 08_AI_Integration/step18_validate_ai_output.py` | label mode; baca hipotesis sebagai reviewer; kasus validasi | REAL_API hanya bila trainer membagikan key latihan |
| 10–14 | Latihan M5.3 | `latihan/m5_validasi_llm.py` → `python 17_Praktikum/cek.py M5` | validator: terima/tolak/paksa review | 7 cek M5.3 lulus |
| 14–15 | Pemulihan | `python 17_Praktikum/jalankan_sql.py 17_Praktikum/M5_AI_Pipeline_Workflow/perbaiki_upstream.sql --tampil` lalu `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py` | perbaikan di sumber + rerun aman | atau pekerjaan rumah |
| setelah kelas | DAG sendiri (Jalur Lengkap) | `latihan/dags/m5_dag_latihan.py` (TODO A–D); `bash 09_Airflow_Orchestration/airflow.sh cli dags test msig_lab_m5_ai_pipeline` | branch, DETECT sebelum gate, ENRICH setelah gate, one_failed | LAB: 20 task SUCCESS |

Demo Airflow (opsional, bila lingkungan siap): `bash 09_Airflow_Orchestration/airflow.sh start` → UI 127.0.0.1:8080 (password dari .env — jangan ditampilkan); `python 09_Airflow_Orchestration/af_api.py trigger msig_04_main_ai_pipeline --conf '{"mode":"INCREMENTAL"}' --wait`. Jangan jalankan DAG dan runner Python bersamaan pada DB yang sama (README 09).

## 5. Fondasi yang perlu dikuasai trainer

### 5.1 Tiga use case
- **DETECT** — unsupervised, grain hari kedatangan. Fitur: log_count_ratio, log_median_ratio, missing_rate, duplicate_rate, invalid_rate, late_arrival_rate. Isolation Forest 300 pohon, threshold persentil 95 skor training; detektor robust seasonal threshold 3,5. Output `monitoring.anomaly_results` (UPSERT per batch_date, detector, model_version). Kebijakan: tidak mengubah gate; alert WARNING + PENDING_REVIEW.
- **ENRICH** — supervised, grain klaim. Label sintetis special_investigation_flag; cutoff label 2026-04-30; split kronologis 2026-01-01. Fitur as-of; daftar FORBIDDEN mencegah leakage. LR dipilih (RF hanya jika PR-AUC naik > 0,01). Test: ROC-AUC 0,6738; PR-AUC 0,2565 (base rate 0,1493); threshold 0,15 → P 0,217 / R 0,618. Kategori LOW < 0,15 ≤ MEDIUM < 0,30 ≤ HIGH.
- **DIAGNOSE** — GenAI. OpenRouter qwen/qwen3.8-flash (REAL_API tereksekusi), OFFLINE_MOCK rules-v1, OFFLINE_MOCK_FALLBACK. Timeout 90 s, 3 percobaan, temperature 0, input ≤ 12.000 karakter. Output tervalidasi pydantic; human_review_required selalu true.

### 5.2 Airflow di proyek
Airflow 2.10.5, LocalExecutor, metadata DB airflow_meta. Semua task = BashOperator menjalankan `python -m msig_de.pipeline task <id> --run-id {{ run_id }}` di .venv proyek. Branch: BranchPythonOperator `gate_branch` membaca gate_decision via Connection `msig_monitoring_db` (PostgresHook). ShortCircuitOperator `has_changes` di msig_02. Trigger rule one_failed untuk jalur kegagalan. DEFAULT_ARGS: retries 1, retry_delay 5 s, exponential, max 30 s, execution_timeout 10 menit. Tidak dipakai: TaskFlow API, Sensor, XCom untuk data.

### 5.3 Cloud Composer
Nama resmi kini **Managed Service for Apache Airflow** (sebelumnya Cloud Composer). Komponen: cluster GKE (scheduler, triggerer, worker), web server, database Airflow, bucket lingkungan (DAG, log, plugin, data), Cloud Logging/Monitoring. Gen 3 mendukung Airflow 2 dan 3. Pelanggan tetap mengelola DAG, dependensi, connection/secret, IAM, jaringan, upgrade, biaya. Di proyek: ILLUSTRATIVE_ONLY.

## 6. Glosarium

| Istilah | Penjelasan singkat |
|---|---|
| AI-assisted development | AI membantu menulis kode; pipeline berjalan tanpa model |
| AI-enabled execution | Model dipanggil di setiap run pipeline |
| Inference | Menjalankan model terlatih pada data baru |
| Model artifact | File model tersimpan (model.joblib) |
| Model registry | Catatan versi, hash, status (governance.model_registry) |
| Model serving | Layanan yang menghosting model di endpoint (tidak ada di proyek) |
| Batch / online inference | Skor banyak record terjadwal / satu record saat datang |
| Feature leakage | Fitur memuat informasi yang belum tersedia saat scoring |
| PR-AUC | Area di bawah kurva precision-recall; berguna saat positif jarang |
| Calibration | Seberapa cocok skor dengan frekuensi kejadian nyata |
| Prompt / system prompt | Instruksi + konteks yang dikirim ke LLM |
| Token | Potongan teks yang diproses model; dasar biaya dan batas |
| Structured output | Respons dalam format JSON terdefinisi |
| Prompt injection | Teks berbahaya yang mencoba mengubah perilaku LLM |
| Sanitization | Menghapus/menyamarkan secret dan PII sebelum dikirim |
| OFFLINE_MOCK | Pengganti LLM berbasis aturan, selalu diberi label |
| Fail-open / fail-closed | Lanjut tanpa komponen / berhenti saat komponen gagal |
| BranchPythonOperator | Operator yang memilih jalur berikutnya |
| Trigger rule | Syarat status upstream agar task berjalan |
| XCom | Mekanisme metadata kecil antar task |
| Cloud Composer | Airflow terkelola di Google Cloud |

## 7. Miskonsepsi yang paling sering muncul

- "Pipeline otomatis berarti pakai AI." → Otomasi dan AI berbeda.
- "DAG dengan banyak branch adalah Agentic AI." → Tidak; jalurnya ditentukan engineer.
- "Model harus dilatih ulang setiap run." → Inference memakai versi ACTIVE.
- "File model = model API." → Artifact bukan layanan.
- "Flag anomali = data salah/fraud." → Flag adalah bukti untuk investigasi.
- "Skor anomali normal bisa membatalkan rule kritis." → Tidak pernah.
- "Skor risiko = probabilitas tervalidasi." → Skor model edukatif; kategori ditentukan threshold kebijakan.
- "Akurasi tinggi = model bagus." → Dengan kelas jarang, pakai precision/recall/PR-AUC.
- "Cukup minta LLM mengabaikan data sensitif." → Sanitasi wajib di kode.
- "JSON valid = diagnosis benar." → Hanya bentuk yang benar.
- "Mock membuktikan integrasi LLM." → Tidak; hanya menguji alur.
- "LLM boleh memperbaiki pipeline sendiri." → Advisory only.
- "Semua kegagalan AI harus menghentikan pipeline" / "boleh diabaikan." → Tergantung kekritisan dan kebijakan.
- "Composer = layanan AI" / "managed = tidak ada tanggung jawab." → Keduanya salah.
- "DAG lokal bisa langsung jalan di Composer." → Perlu adaptasi.

## 8. Hal yang harus disampaikan dengan jujur (status proyek)

- **Cloud Composer tidak diprovisikan**; seluruh arsitektur cloud bersifat konseptual (deployment_topology.md: ILLUSTRATIVE_ONLY).
- **LLM REAL_API benar-benar dieksekusi** (OpenRouter qwen/qwen3.8-flash): skenario B, D, dan run Airflow quality-gate-blocked. Provider Anthropic diimplementasikan tetapi tidak dieksekusi. Mode default lab adalah OFFLINE_MOCK (diberi label).
- Tidak ada model serving API, async processing, Agentic AI, TaskFlow, Sensor, prediction-history table di warehouse, drift monitoring, atau dashboard biaya token.
- Model risiko: performa lemah-sedang (ROC-AUC ≈ 0,67), data sintetis, advisory; evaluasi tidak membuktikan kemampuan fraud produksi. Evaluasi ground-truth tersembunyi bersifat trainer-only dan tidak ditampilkan.
- fact_claim hanya menyimpan skor terbaru (COALESCE mempertahankan skor lama bila run tanpa skor).
- Ekstraksi satu task untuk semua tabel — tidak ada ekstraksi paralel per tabel.
- Skenario "inference enrichment gagal" tidak dijalankan khusus; kebijakannya dijelaskan dari kode.
- README folder 09 menyebut 9/10 run, sedangkan validation matrix dan PROJECT_STATUS menunjukkan 10/10 (percobaan awal technical_failure diulang setelah urutan matrix diperbaiki).
- Versi prompt tidak bernomor; jejaknya prompt_sha256 per interaksi.
- LAB.md ±90 menit vs slot praktik 15 menit.
- Contoh raw log di slide sanitasi adalah ilustratif (nilai palsu).

## 9. Pertanyaan knowledge check dan jawaban

1. **AI-assisted vs AI-enabled?** Assisted: AI membantu menulis kode yang kemudian berjalan tanpa AI. Enabled: model dipanggil pada setiap run dan outputnya dipakai task berikutnya — butuh versi, validasi, kebijakan kegagalan, monitoring.
2. **Mengapa training dan inference dipisah?** Training mahal, butuh evaluasi dan persetujuan; inference rutin dan harus stabil memakai versi ACTIVE yang terverifikasi hash. Pemisahan mencegah perubahan model diam-diam.
3. **DETECT vs ENRICH?** DETECT: unsupervised, per hari batch, skor anomali untuk investigasi. ENRICH: supervised, per klaim, skor risiko untuk prioritisasi analitis.
4. **Jika inference AI gagal?** Ikuti kebijakan yang disetujui: model tidak aktif → lanjut tanpa skor baru (terlihat); skor invalid/hash tidak cocok → gagal, tidak publish; LLM gagal → fallback berlabel, insiden tetap tercatat.
5. **Mengapa log disanitasi?** Log berisi kredensial, DSN, IP, PII yang akan keluar ke penyedia; injeksi prompt bisa datang dari log.
6. (Bonus) **JSON valid ≠ benar?** Validasi hanya memeriksa bentuk; contoh LAB: dua hipotesis meyakinkan tetapi salah.
7. (Bonus) **DAG = Agentic AI?** Tidak.
8. (Bonus) **Tanggung jawab yang tetap di Composer?** DAG, dependensi, secret, IAM, jaringan, biaya, keamanan data, monitoring workflow.

## 10. Pertanyaan peserta yang mungkin muncul

- *"Kenapa anomaly inference sebelum gate, risk scoring setelah gate?"* — Deteksi menjadi bukti bagi keputusan; skor risiko hanya untuk batch yang lolos agar tidak menilai data yang akan diblok.
- *"Kenapa tidak pakai Random Forest yang PR-AUC-nya lebih tinggi?"* — Selisih 0,0072 masih dalam noise; LR lebih sederhana dan mudah dijelaskan (aturan parsimony).
- *"Apakah skor dipakai untuk menolak klaim?"* — Tidak pernah; advisory, tidak mengubah claim_status.
- *"Apa risikonya memberi LLM akses tulis?"* — Saran keliru dieksekusi, injeksi prompt menjadi aksi, perubahan tak teraudit (OWASP Excessive Agency).
- *"Berapa biaya LLM?"* — Tergantung token; proyek mencatat input/output tokens bila tersedia, tetapi belum ada dashboard biaya.

---

## 11. Penjelasan per slide (sama dengan speaker notes)

### Slide 1 — M5 — AI in Data Pipeline & Workflow
_Introduction · CORE · 0,5 menit_

- **TUJUAN:** Membuka Hari 2 dan modul M5.
- **KONSEP UTAMA & YANG DIJELASKAN:** Hari 1 kita membangun, memvalidasi, dan memonitor pipeline. Hari ini AI tidak lagi hanya membantu Data Engineer menulis kode; AI menjadi task yang benar-benar dieksekusi di dalam pipeline, diorkestrasi, divalidasi, dan dimonitor. Prinsip modul: 'AI should not merely assist the Data Engineer. AI can become a controlled, observable, and reliable component of the data pipeline itself.'
- **KATA KUNCI YANG DITEKANKAN:** Semua data, model, skor, dan skenario berasal dari proyek pelatihan SINTETIS. Ini bukan arsitektur produksi MSIG Life dan model risiko klaim bukan model fraud produksi.
- **TRANSISI:** Mari sambungkan Hari 1 ke pertanyaan M5.
- **DURASI:** 0,5 menit

### Slide 2 — From Day 1 to Day 2: AI becomes a pipeline task
_Introduction · CORE · 1,5 menit_

- **TUJUAN:** Peserta tahu arah modul, kerangka berpikir, dan output resmi.
- **KONSEP UTAMA & YANG DIJELASKAN:** M1: bagaimana data mengalir. M2: AI membantu menulis, me-review, dan mengoptimasi SQL. M3: kualitas data dan anomali. M4: monitoring dan reliability. M5 menjawab: bagaimana model AI menjadi task yang dieksekusi otomatis di dalam workflow enterprise? Tiga use case: DETECT (menemukan perilaku batch yang tidak biasa), ENRICH (menambah skor risiko klaim edukatif), DIAGNOSE (LLM membantu investigasi insiden). Kerangka untuk setiap use case: input → pemrosesan AI → output → validasi → keputusan operasional → aksi downstream.
- **KATA KUNCI YANG DITEKANKAN:** Silabus resmi: integrasi AI ke orkestrasi memakai Apache Airflow dan Google Cloud Composer. Output resmi: AI-Enhanced Workflow.
- **TRANSISI:** Kita mulai dari pipeline tanpa AI.
- **DURASI:** 1,5 menit

### Slide 3 — A pipeline can be fully automated without any AI
_A. Conventional to AI-Enhanced · CORE · 2 menit_

- **TUJUAN:** Peserta melihat bahwa otomasi ≠ AI, lalu melihat di mana AI menambah nilai.
- **KONSEP UTAMA & YANG DIJELASKAN:** Pipeline konvensional bisa 100% otomatis tanpa AI: dijadwalkan, SQL dan Python, aturan validasi deterministik. Proyek bahkan punya DAG seperti ini: msig_01_basic_etl (tanpa task AI). Pipeline AI-enhanced menambah tiga kemampuan yang sulit dibuat dengan aturan tetap: mengenali pola batch yang tidak biasa (DETECT), memberi skor risiko berdasarkan pola historis (ENRICH), dan menafsirkan teks error/log untuk investigasi (DIAGNOSE).
- **CARA MEMBACA VISUAL:** Warna: teal = pemrosesan konvensional; abu = validasi deterministik; biru = ML DETECT; hijau = ML ENRICH; ungu = GenAI DIAGNOSE; navy = orkestrasi; amber = keputusan/human review.
- **KATA KUNCI YANG DITEKANKAN:** Not every automated workflow is an AI workflow. Retry, branch, dan rules adalah orkestrasi/kebijakan, bukan AI.
- **TRANSISI:** Bedakan juga AI yang membantu membangun pipeline dengan AI yang berjalan di dalam pipeline.
- **DURASI:** 2 menit

### Slide 4 — AI-assisted development is not AI-enabled execution
_A. Conventional to AI-Enhanced · CORE · 1,5 menit_

- **TUJUAN:** Peserta membedakan dua pola arsitektur.
- **KONSEP UTAMA & YANG DIJELASKAN:** Di M2 AI membantu kita menulis SQL; hasilnya kode yang di-review manusia, lalu pipeline berjalan tanpa memanggil AI. Di M5 AI menjadi bagian eksekusi: setiap run, model dipanggil dan outputnya dipakai task berikutnya. Konsekuensinya berbeda: AI-enabled execution butuh versi model, validasi input/output, timeout, kebijakan kegagalan, monitoring, dan biaya per run.
- **ALASAN FUNDAMENTAL:** Sculley dkk. (2015) menunjukkan sistem ML menanggung 'technical debt' tambahan: ketergantungan data, konfigurasi, dan perilaku yang berubah. Karena itu AI dalam eksekusi perlu kontrol rekayasa.
- **MISKONSEPSI UMUM:** 'Kami sudah pakai AI karena SQL-nya dibuat AI.' Itu AI-assisted development, bukan AI-enabled pipeline.
- **TRANSISI:** Jenis AI apa saja yang bisa berjalan di pipeline?
- **DURASI:** 1,5 menit

### Slide 5 — Traditional ML, Generative AI and Agentic AI do different jobs
_B. AI Fundamentals · CORE · 2 menit_

- **TUJUAN:** Peserta membedakan ML, GenAI, dan Agentic AI.
- **KONSEP UTAMA & YANG DIJELASKAN:** ML tradisional belajar pola dari data numerik/kategorik dan menghasilkan skor/kelas. GenAI menghasilkan teks atau objek terstruktur berdasarkan konteks yang diberikan. Agentic AI merencanakan langkah dan memanggil tools untuk mencapai tujuan — butuh batasan izin, validasi, dan pengawasan manusia.
- **CONTOH ASURANSI / PROYEK:** Proyek: DETECT dan ENRICH = ML; DIAGNOSE = GenAI (satu panggilan LLM tanpa tools, tanpa akses DB). Agentic AI tidak diimplementasikan — hanya konsep. OWASP menyebut 'Excessive Agency' sebagai risiko LLM; itu alasan desain proyek tidak memberi LLM kemampuan bertindak.
- **KATA KUNCI YANG DITEKANKAN:** Do not classify a conventional Airflow DAG as Agentic AI: jalurnya ditentukan engineer, bukan direncanakan model.
- **PERTANYAAN PESERTA & JAWABAN:** 'Apakah BranchPythonOperator itu AI?' — Bukan. Ia menjalankan aturan if/else yang ditulis engineer (gate_decision PASS/FAIL).
- **TRANSISI:** Bagaimana memilih pendekatan paling sederhana yang efektif?
- **DURASI:** 2 menit

### Slide 6 — Prefer the simplest approach that solves the problem
_B. AI Fundamentals · CORE · 2 menit_

- **TUJUAN:** Peserta memilih pendekatan berdasarkan masalah, bukan tren.
- **KONSEP UTAMA & YANG DIJELASKAN:** Tangga keputusan: mulai dari aturan deterministik; naik ke statistik bila perlu baseline historis; ke ML bila pola kompleks dan banyak fitur berinteraksi; ke LLM bila inputnya teks dan butuh pemahaman makna; agen hanya bila benar-benar perlu aksi adaptif berlapis — dan dengan kontrol ketat.
- **CONTOH ASURANSI / PROYEK:** Bukti proyek M3: detektor statistik robust (median+MAD per hari-minggu) lebih baik dari Isolation Forest pada data uji. Pelajaran: AI tidak otomatis lebih baik. Untuk risiko klaim, banyak fitur berinteraksi → ML masuk akal. Untuk log error → LLM masuk akal.
- **KATA KUNCI YANG DITEKANKAN:** The simplest effective approach should be preferred.
- **TRANSISI:** Setelah memilih AI, bagaimana menyambungkannya ke pipeline?
- **DURASI:** 2 menit

### Slide 7 — Four AI integration patterns — two are used in this project
_B. AI Fundamentals · CORE · 2,5 menit_

- **TUJUAN:** Peserta mengenal pola integrasi dan trade-off-nya.
- **KONSEP UTAMA & YANG DIJELASKAN:** P1: model dimuat langsung di proses task — sederhana, cepat, tanpa jaringan, tetapi model ikut versi kode/lingkungan task. P2: model di belakang API internal — bisa dipakai banyak aplikasi, butuh layanan yang selalu hidup. P3: LLM eksternal — kemampuan tinggi tanpa hosting model, tetapi ada latensi, biaya per token, rate limit, ketersediaan, dan risiko data keluar. P4: asinkron — cocok untuk pekerjaan lama/batch besar; butuh antrian dan mekanisme pengambilan hasil.
- **CONTOH ASURANSI / PROYEK:** Proyek memakai P1 untuk DETECT/ENRICH (file model.joblib dimuat dari registry) dan P3 untuk DIAGNOSE (REST API OpenRouter, response_format json_object). P2 dan P4 tidak ada — sampaikan sebagai alternatif enterprise.
- **KATA KUNCI YANG DITEKANKAN:** Do not claim a model serving API exists — the project loads artifacts in-process.
- **TRANSISI:** Inference butuh model yang sudah dilatih. Training dan inference adalah fase berbeda.
- **DURASI:** 2,5 menit

### Slide 8 — Training produces an artifact; inference uses the approved one
_C. Model Lifecycle & Inference · CORE · 2 menit_

- **TUJUAN:** Peserta paham bahwa training menghasilkan artifact berversi dan inference memakai versi yang disetujui.
- **KONSEP UTAMA & YANG DIJELASKAN:** Training: data historis, fitur, label (bila supervised), split train/test, evaluasi, kalibrasi threshold, serialisasi, versi. Inference: model yang sudah disetujui dijalankan pada data baru. Model tidak perlu dilatih ulang setiap run.
- **MEKANISME TEKNIS:** Registry proyek: save_and_register menyimpan joblib + metadata dan mencatat SHA-256 sebagai CANDIDATE. activate() mengubah status menjadi ACTIVE (versi lama RETIRED). load_active() hanya memuat versi ACTIVE dan menghitung ulang hash — jika berbeda, task menolak memuat model (melindungi dari artifact yang diganti diam-diam).
- **CONTOH ASURANSI / PROYEK:** Di disk ada 7 versi model anomali dan 8 versi model risiko klaim — hasil beberapa kali training. Hanya satu yang ACTIVE per model.
- **ISTILAH PENTING:** Artifact = file model tersimpan. Registry = catatan versi/hash/status. Activation = keputusan terkontrol memakai versi tertentu.
- **KATA KUNCI YANG DITEKANKAN:** Load model artifacts only from trusted, controlled sources — verify the hash.
- **TRANSISI:** Apa yang terjadi saat inference?
- **DURASI:** 2 menit

### Slide 9 — Inference = same features, approved model, recorded version
_C. Model Lifecycle & Inference · CORE · 2 menit_

- **TUJUAN:** Peserta paham syarat inference yang benar.
- **KONSEP UTAMA & YANG DIJELASKAN:** Inference yang benar memakai fitur yang dihitung dengan definisi persis sama seperti saat training, urutan kolom sama, tipe data sama, preprocessing sama. Setiap hasil disimpan bersama versi model dan waktu inference agar bisa diaudit.
- **MEKANISME TEKNIS:** Model risiko proyek adalah scikit-learn Pipeline: ColumnTransformer (StandardScaler untuk numerik, OneHotEncoder handle_unknown='ignore' untuk kategorik) + classifier. Karena preprocessing ikut tersimpan di artifact, inference tidak bisa 'lupa' menskalakan fitur.
- **CONTOH ASURANSI / PROYEK:** Batch: setiap run harian, semua klaim baru yang valid diberi skor. Online (konsep): skor dihitung saat klaim masuk di sistem operasional — butuh endpoint, SLO latensi, dan ketersediaan tinggi. Proyek hanya batch.
- **MISKONSEPSI UMUM:** 'Model artifact = model API.' File joblib bukan layanan; tidak ada endpoint serving di proyek.
- **TRANSISI:** Use case pertama: DETECT.
- **DURASI:** 2 menit

### Slide 10 — DETECT: score each claim batch against its own history
_D. Use Case 1 — DETECT · CORE · 2 menit_

- **TUJUAN:** Peserta bisa mendefinisikan task DETECT secara lengkap.
- **KONSEP UTAMA & YANG DIJELASKAN:** M3 sudah mengajarkan cara kerja Isolation Forest dan detektor statistik. Fokus M5: bagaimana model terlatih menjadi task berulang. Inputnya bukan record nasabah, tetapi metrik level batch (satu baris per hari kedatangan). Fitur dinyatakan sebagai rasio terhadap baseline hari yang sama di minggu-minggu sebelumnya, sehingga pola musiman (Senin vs Minggu) tidak dianggap anomali.
- **MEKANISME TEKNIS:** Tanggal 'warm-up' yang belum punya baseline tidak diberi skor Isolation Forest. Skor IF dibandingkan threshold yang dikalibrasi dari persentil 95 skor training. Penulisan hasil memakai UPSERT dengan kunci (batch_date, detector, model_version), sehingga rerun tidak menggandakan hasil.
- **KATA KUNCI YANG DITEKANKAN:** Output = score + flag + model_version + timestamp + review_status. An anomaly flag is evidence, not proof of invalid data or fraud.
- **TRANSISI:** Di mana DETECT berjalan dan apa yang diputuskan outputnya?
- **DURASI:** 2 menit

### Slide 11 — The model scores; the policy decides
_D. Use Case 1 — DETECT · CORE · 2,5 menit_

- **TUJUAN:** Peserta membedakan output model dan keputusan operasional.
- **KONSEP UTAMA & YANG DIJELASKAN:** Model memberi skor dan bukti; kebijakan (deterministik) memutuskan aksi. Di proyek, gate publikasi hanya ditentukan oleh rule (CRITICAL → FAIL). Anomali memicu investigasi: alert WARNING, status PENDING_REVIEW, dan alert Prometheus AbnormalBatchVolume — tidak otomatis menahan batch.
- **ALASAN FUNDAMENTAL:** Anomali bisa sah (lonjakan klaim karena banjir atau wabah). Menahan otomatis berarti risiko menunda data yang benar; mengabaikan berarti risiko kehilangan sinyal. Kebijakan proyek: tetap publish, wajib review. Organisasi lain bisa memilih 'hold' — itu keputusan bisnis.
- **CONTOH ASURANSI / PROYEK:** Skenario C (M3): lonjakan 116 klaim vs baseline 22 dan hari kosong 0 vs 17 ditandai detektor robust seasonal, padahal rule lolos. Skenario A: batch normal, PASS, dipublikasikan.
- **KATA KUNCI YANG DITEKANKAN:** Critical deterministic rule failures cannot be overridden by a normal anomaly score.
- **TRANSISI:** Bagaimana ini menjadi task Airflow yang berulang?
- **DURASI:** 2,5 menit

### Slide 12 — DETECT in the DAG: a recurring task, not a notebook
_D. Use Case 1 — DETECT · CORE · 2 menit_

- **TUJUAN:** Peserta melihat DETECT sebagai task terjadwal dengan kebijakan kegagalan.
- **KONSEP UTAMA & YANG DIJELASKAN:** Notebook dijalankan manual dan mudah lupa; task Airflow berjalan setiap run, tercatat, di-retry, dan dimonitor. Dependensinya eksplisit: anomaly_inference baru jalan setelah batch_metrics selesai, dan quality_gate menunggu profile, great_expectations, dan anomaly_inference.
- **MEKANISME TEKNIS:** Kebijakan kegagalan proyek: jika tidak ada model ACTIVE, detektor statistik tetap berjalan (fail-open untuk komponen ML, karena deteksi bersifat pendukung). Jika artifact tidak cocok hash atau terjadi exception, task gagal dan jalur kegagalan (trigger_rule one_failed) membuat insiden — tidak ada publikasi pada run itu (fail-closed).
- **CONTOH ASURANSI / PROYEK:** Log Airflow tersanitasi run dag4_main_success__143537: anomaly_inference SUCCESS dengan model v20261202064039.
- **TRANSISI:** Use case kedua: ENRICH.
- **DURASI:** 2 menit

### Slide 13 — ENRICH adds an analytical field — supervised, not unsupervised
_E. Use Case 2 — ENRICH · CORE · 2 menit_

- **TUJUAN:** Peserta paham enrichment AI dan beda supervised vs unsupervised.
- **KONSEP UTAMA & YANG DIJELASKAN:** Enrichment = menambah informasi berguna ke dataset. AI enrichment menambah kolom hasil prediksi. Record bisnis asli tidak diubah: skor tidak pernah mengubah claim_status atau keputusan klaim (evidence skenario E: 'Advisory only').
- **ALASAN FUNDAMENTAL:** Supervised learning butuh label masa lalu. Proyek memakai label sintetis special_investigation_flag yang baru diketahui beberapa minggu setelah klaim. DETECT tidak punya label anomali, jadi memakai metode unsupervised.
- **KATA KUNCI YANG DITEKANKAN:** This is an educational, synthetic, advisory-only model — not a validated production fraud model; it must not approve or reject claims.
- **TRANSISI:** Bagaimana record klaim mentah menjadi input model?
- **DURASI:** 2 menit

### Slide 14 — Features must be known at scoring time — no leakage
_E. Use Case 2 — ENRICH · CORE · 2,5 menit_

- **TUJUAN:** Peserta paham feature engineering dan target leakage.
- **KONSEP UTAMA & YANG DIJELASKAN:** Model hanya boleh memakai informasi yang tersedia saat skor dihitung. Fitur dihitung 'as-of' tanggal pengajuan klaim dengan event yang lebih awal (strictly earlier). Contoh: prior_claim_count hanya menghitung klaim polis yang sama sebelum tanggal itu.
- **ALASAN FUNDAMENTAL:** Target leakage: jika fitur seperti settled_amount atau claim_status ikut, model terlihat sangat akurat di training tetapi tidak berguna saat dipakai, karena informasi itu baru ada SETELAH investigasi. Proyek memasang 'pagar' di kode: assert_no_leakage menolak fitur terlarang.
- **MEKANISME TEKNIS:** Fungsi build_features yang sama dipakai di training dan inference, sehingga definisi fitur konsisten. Fitur kategorik yang kosong diisi 'UNKNOWN'.
- **KATA KUNCI YANG DITEKANKAN:** Only information available at scoring time may be used.
- **TRANSISI:** Algoritma apa, dan seberapa baik sebenarnya?
- **DURASI:** 2,5 menit

### Slide 15 — Logistic Regression was chosen — and its performance is modest
_E. Use Case 2 — ENRICH · CORE · 2 menit_

- **TUJUAN:** Peserta membaca metrik dengan jujur.
- **KONSEP UTAMA & YANG DIJELASKAN:** Logistic Regression menghitung kombinasi linear fitur lalu mengubahnya ke 0–1 lewat fungsi logistik; mudah dijelaskan (koefisien). Random Forest = banyak pohon keputusan; menangkap interaksi, lebih sulit dijelaskan. Aturan parsimony proyek: model kompleks hanya dipilih jika PR-AUC naik lebih dari 0,01.
- **MEKANISME TEKNIS:** Saat kelas positif jarang (base rate 14,9%), akurasi menyesatkan. PR-AUC lebih informatif: model acak mendapat ≈ base rate (0,149); LR 0,2565. ROC-AUC 0,67 = lemah-sedang. Pada threshold 0,15 model menangkap 62% kasus investigasi tetapi hanya 22% flag yang benar. Brier score mengecek kalibrasi; dokumentasi scikit-learn mencatat LogisticRegression cenderung terkalibrasi baik — tetapi di proyek ini skor tetap disebut 'score', bukan probabilitas tervalidasi.
- **CONTOH ASURANSI / PROYEK:** Angka dari evidence step13 (model v20261202064042). Training ulang terakhir (v20261202074955) memberi ROC-AUC 0,6698 dan PR-AUC 0,2537 — konsisten.
- **KATA KUNCI YANG DITEKANKAN:** Synthetic evaluation does not demonstrate production fraud-detection capability.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa tidak pakai akurasi?' — Dengan 85% kasus negatif, model yang selalu menjawab 'tidak' sudah 85% akurat tetapi tidak berguna.
- **TRANSISI:** Apa output task enrichment dan di mana disimpan?
- **DURASI:** 2 menit

### Slide 16 — Before and after: original fields stay, AI fields are added
_E. Use Case 2 — ENRICH · CORE · 2 menit_

- **TUJUAN:** Peserta melihat hasil enrichment dan desain penyimpanannya.
- **KONSEP UTAMA & YANG DIJELASKAN:** Tabel sebelum-sesudah ilustratif: kolom asli tetap; kolom AI ditambahkan beserta versi model dan waktu inference. Kategori ditentukan threshold konfigurasi (0,15 dan 0,30), bukan oleh model — threshold adalah keputusan kebijakan.
- **ALASAN FUNDAMENTAL:** Enrichment ditempatkan setelah quality gate karena record invalid/duplikat bisa menghasilkan skor menyesatkan, dan kita tidak ingin memberi skor pada batch yang akan diblok.
- **MEKANISME TEKNIS:** Hasil per run disimpan di staging.enriched_claims (dihapus lalu ditulis ulang per run_id → idempotent). Saat publish, fact_claim di-UPSERT; jika run ini tidak punya skor, COALESCE mempertahankan skor lama. Konsekuensinya fact_claim menyimpan skor TERBARU, bukan histori. Untuk audit histori penuh, desain enterprise bisa menambah tabel prediction history (grain claim × model_version × waktu).
- **CONTOH ASURANSI / PROYEK:** Evidence Airflow dag4_main_success: 147 klaim diberi skor (mean 0,1508) → LOW 81, MEDIUM 53, HIGH 13, model v20261202064042.
- **TRANSISI:** Apa yang terjadi bila enrichment gagal?
- **DURASI:** 2 menit

### Slide 17 — ENRICH failure policy: never publish misleading AI fields
_E. Use Case 2 — ENRICH · CORE · 2 menit_

- **TUJUAN:** Peserta paham kebijakan kegagalan enrichment yang sebenarnya.
- **KONSEP UTAMA & YANG DIJELASKAN:** Proyek membedakan 'tidak ada skor' (boleh lanjut, kolom AI kosong secara eksplisit) dan 'skor salah' (harus berhenti). Model tidak aktif → pipeline tetap mempublikasikan data bisnis tanpa skor baru (fail-open yang terlihat). Skor di luar 0–1 → task gagal dan tidak ada publikasi (fail-closed).
- **ALASAN FUNDAMENTAL:** Enrichment bersifat analitis (bukan wajib untuk laporan klaim), jadi ketiadaannya tidak boleh menghentikan pipeline; tetapi data AI yang salah lebih berbahaya daripada data AI yang kosong.
- **CONTOH ASURANSI / PROYEK:** Evidence skenario E: versi model yang memberi skor sama dengan versi ACTIVE di registry (v20261202064042, logistic_regression).
- **MISKONSEPSI UMUM:** 'Kalau AI gagal, semua harus berhenti' atau 'kalau AI gagal, abaikan saja' — keduanya salah; kebijakan tergantung kekritisan.
- **TRANSISI:** Use case ketiga: DIAGNOSE dengan Generative AI.
- **DURASI:** 2 menit

### Slide 18 — DIAGNOSE: an LLM turns sanitized evidence into hypotheses
_F. Use Case 3 — DIAGNOSE · CORE · 2 menit_

- **TUJUAN:** Peserta paham mengapa LLM cocok untuk investigasi dan bagaimana inferensinya bekerja.
- **KONSEP UTAMA & YANG DIJELASKAN:** Insiden pipeline melibatkan banyak teks: pesan error, log, nama rule DQ, metadata skema. LLM unggul menafsirkan teks dan menghubungkan observasi. Tetapi LLM hanya melihat konteks yang kita berikan; ia menghasilkan hipotesis, bukan akar masalah terkonfirmasi.
- **MEKANISME TEKNIS:** Prompt = instruksi sistem (peran, aturan, format output) + konteks (bukti). Token = potongan teks yang diproses model; biaya dan batas input dihitung per token. Proyek membatasi input maksimal 12.000 karakter dan temperature 0.
- **ISTILAH PENTING:** System prompt, context, token, API request/response, structured output.
- **KATA KUNCI YANG DITEKANKAN:** An LLM produces interpretations and hypotheses — not confirmed root causes.
- **TRANSISI:** Informasi apa yang boleh dan tidak boleh dikirim ke LLM?
- **DURASI:** 2 menit

### Slide 19 — Sanitize in code before the prompt — not by asking the LLM
_F. Use Case 3 — DIAGNOSE · CORE · 2,5 menit_

- **TUJUAN:** Peserta paham sanitasi sebagai kontrol programatik.
- **KONSEP UTAMA & YANG DIJELASKAN:** Log operasional sering berisi data sensitif walaupun bukan data nasabah: connection string, IP, password di pesan error, email. Proyek membersihkan input dengan regex SEBELUM membangun prompt, lalu mendeteksi dan menetralkan kalimat injeksi seperti 'ignore previous instructions' atau 'override the gate'.
- **ALASAN FUNDAMENTAL:** Instruksi 'abaikan data sensitif' di prompt tidak cukup — data sudah terkirim ke penyedia. Prompt injection (OWASP LLM01) bisa datang dari isi log itu sendiri; karena itu log dibungkus sebagai data tidak terpercaya.
- **CONTOH ASURANSI / PROYEK:** Evidence step18: payload contoh menjadi 'ERROR x. [FILTERED_INSTRUCTION] and [FILTERED_INSTRUCTION]; password=[REDACTED] contact [REDACTED_EMAIL] [REDACTED_PHONE]'. Skenario D: dua pola injeksi di log terdeteksi dan dinetralkan.
- **KATA KUNCI YANG DITEKANKAN:** Sanitization must be enforced programmatically. Detail kontrol keamanan dibahas di M6.
- **TRANSISI:** Bagaimana prompt dirancang?
- **DURASI:** 2,5 menit

### Slide 20 — The prompt defines role, rules and an exact JSON contract
_F. Use Case 3 — DIAGNOSE · CORE · 2,5 menit_

- **TUJUAN:** Peserta memahami desain prompt untuk investigasi insiden.
- **KONSEP UTAMA & YANG DIJELASKAN:** Prompt proyek menetapkan peran, bukti yang tersedia, larangan, pemisahan fakta vs hipotesis, dan kontrak output JSON yang persis. Request OpenRouter juga memakai response_format json_object agar model mengembalikan JSON.
- **ALASAN FUNDAMENTAL:** Output terstruktur bisa di-parse program, divalidasi skema, disimpan di database (governance.llm_interactions), ditampilkan di dashboard, dan diaudit. Paragraf bebas tidak bisa diproses andal oleh pipeline.
- **MEKANISME TEKNIS:** Versi prompt: proyek tidak memberi nomor versi template, tetapi menyimpan prompt_sha256 (hash system prompt + input) untuk setiap interaksi — cukup untuk melacak perubahan prompt.
- **KATA KUNCI YANG DITEKANKAN:** Observed facts ≠ possible explanations ≠ recommended investigation ≠ remediation.
- **TRANSISI:** JSON yang valid tetap belum tentu diagnosis yang benar.
- **DURASI:** 2,5 menit

### Slide 21 — Validate the structure in code; validate the content with a human
_F. Use Case 3 — DIAGNOSE · CORE · 2 menit_

- **TUJUAN:** Peserta membedakan validasi teknis dan kebenaran isi.
- **KONSEP UTAMA & YANG DIJELASKAN:** Validasi kode memastikan bentuk: JSON bisa di-parse, field wajib ada, nilai severity sah, human_review_required = true. Saran SQL destruktif ditandai dan disimpan untuk reviewer, tidak pernah dieksekusi. Tetapi validasi bentuk tidak menjamin isi benar.
- **CONTOH ASURANSI / PROYEK:** Uji coba LAB dengan REAL_API: LLM memberi tiga hipotesis; satu benar, dua keliru tetapi terdengar meyakinkan (salah membaca 159 baris total vs 74 baris klaim; menuduh status gate salah). Ini bahan diskusi kuat: itulah alasan human review wajib.
- **KATA KUNCI YANG DITEKANKAN:** A valid JSON response does not guarantee factual correctness.
- **TRANSISI:** Bagaimana API dipanggil dan bagaimana jika tidak tersedia?
- **DURASI:** 2 menit

### Slide 22 — REAL_API, OFFLINE_MOCK and labelled fallback
_F. Use Case 3 — DIAGNOSE · CORE · 2 menit_

- **TUJUAN:** Peserta paham integrasi API dan beda mode nyata vs mock.
- **KONSEP UTAMA & YANG DIJELASKAN:** Kredensial diambil dari environment, tidak pernah di kode/DAG. Setiap panggilan punya timeout 90 detik; error jaringan/provider atau output tidak valid di-retry sampai 3 percobaan, lalu fallback ke mock berlabel OFFLINE_MOCK_FALLBACK. Insiden tetap tercatat — layanan LLM bersifat pendukung, bukan syarat.
- **ALASAN FUNDAMENTAL:** Mode mock diperlukan untuk pelatihan dan pengujian infrastruktur tanpa biaya/kunci API, tetapi tidak membuktikan kemampuan reasoning LLM. Karena itu setiap output mock diberi label '[OFFLINE_MOCK]'.
- **CONTOH ASURANSI / PROYEK:** Evidence nyata: skenario D (REAL_API, VALID, 50,9 detik, injeksi dinetralkan), run Airflow quality-gate-blocked (REAL_API, 45,1 detik, VALID). Token usage dicatat bila provider mengembalikannya.
- **KATA KUNCI YANG DITEKANKAN:** Do not claim real AI integration based on mock output.
- **TRANSISI:** Di mana DIAGNOSE di Airflow, dan apa yang tidak boleh dilakukannya?
- **DURASI:** 2 menit

### Slide 23 — DIAGNOSE is advisory: it recommends, humans decide
_F. Use Case 3 — DIAGNOSE · CORE · 1 menit_

- **TUJUAN:** Peserta paham batas DIAGNOSE.
- **KONSEP UTAMA & YANG DIJELASKAN:** Diagnosis dipicu dua cara: jalur blocked (gate FAIL) dan jalur failure (task teknis gagal, trigger_rule one_failed). Keduanya berakhir dengan human review dan notifikasi lokal; task mark_run_* sengaja exit 1 agar run tetap FAILED.
- **KATA KUNCI YANG DITEKANKAN:** Preserve the advisory approach. Governance dan human oversight lengkap dibahas di M6.
- **TRANSISI:** Sekarang lapisan orkestrasi yang menyatukan ketiga use case.
- **DURASI:** 1 menit

### Slide 24 — Why AI needs orchestration — and how a script becomes a task
_G. Airflow Orchestration · CORE · 3,5 menit_

- **TUJUAN:** Peserta paham alasan orkestrasi dan cara script menjadi task.
- **KONSEP UTAMA & YANG DIJELASKAN:** Task AI hampir tidak pernah berdiri sendiri: model risiko butuh data yang sudah divalidasi; model anomali butuh batch_metrics; diagnosis butuh insiden. Airflow membuat dependensi ini eksplisit, menjadwalkan, mencatat log, me-retry, dan menyediakan jalur kegagalan.
- **MEKANISME TEKNIS:** Proyek memakai BashOperator yang menjalankan modul Python di virtualenv proyek (.venv). Alasannya (docstring msig_common.py): dependensi pipeline (pandas, scikit-learn, GX) terisolasi dari dependensi Airflow, dan logika task identik antara Airflow dan runner Python lokal. Operator = template; task = instance operator di DAG; task instance = satu eksekusi task pada satu DAG run.
- **KATA KUNCI YANG DITEKANKAN:** Do not hide a complex pipeline inside one undocumented task — 19 main tasks are separately visible.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa tidak TaskFlow (@task)?' — Bisa, tetapi proyek memilih BashOperator agar dependensi terisolasi. TaskFlow dan Sensor tidak dipakai di proyek.
- **TRANSISI:** Bagaimana task-task dihubungkan?
- **DURASI:** 3,5 menit

### Slide 25 — Dependencies decide order; data travels through the database
_G. Airflow Orchestration · CORE · 2,5 menit_

- **TUJUAN:** Peserta paham dependensi dan cara data berpindah.
- **KONSEP UTAMA & YANG DIJELASKAN:** Task paralel hanya boleh bila tidak saling bergantung: profile, great_expectations, dan batch_metrics sama-sama membaca hasil transform. anomaly_inference wajib setelah batch_metrics. claim_risk_classification wajib setelah gate, dan enrich (validasi skor) wajib sebelum warehouse_publish.
- **MEKANISME TEKNIS:** XCom disimpan di metadata DB Airflow dan dirancang untuk nilai kecil; dokumentasi Airflow melarang memakai XCom untuk DataFrame besar. Proyek tidak memakai XCom untuk data: semua task membaca/menulis PostgreSQL dan folder run berdasarkan run_id ({{ run_id }}). Satu-satunya XCom implisit adalah keputusan BranchPythonOperator.
- **CONTOH ASURANSI / PROYEK:** Master prompt mencontohkan Extract Customers ‖ Policies ‖ Claims; di proyek, satu task incremental_extract menangani semua tabel. Jangan mengklaim paralelisme yang tidak ada.
- **TRANSISI:** Bagaimana pipeline memilih jalur?
- **DURASI:** 2,5 menit

### Slide 26 — Branching and trigger rules keep the final status honest
_G. Airflow Orchestration · CORE · 3 menit_

- **TUJUAN:** Peserta paham percabangan dan status akhir yang jujur.
- **KONSEP UTAMA & YANG DIJELASKAN:** Branching memilih satu jalur berdasarkan kondisi; jalur lain berstatus skipped. Keputusan branch di proyek deterministik (membaca gate_decision) — branching bukan AI. Jika keputusan tidak diketahui (None), jalur aman dipilih: quarantine.
- **MEKANISME TEKNIS:** Trigger rule all_success (default) hanya jalan bila semua upstream sukses; one_failed jalan segera saat ada satu upstream gagal. Masalah umum: task notifikasi terakhir sukses sehingga DAG terlihat hijau padahal publish gagal. Proyek mencegahnya: mark_run_* sengaja exit 1.
- **CONTOH ASURANSI / PROYEK:** Evidence matrix: dag4_quality_gate_blocked → publish/reconciliation/commit_watermark skipped, llm_diagnosis success, mark_run_blocked failed → DAG FAILED (sesuai harapan). dag4_technical_failure → reconciliation failed (try 2), commit_watermark upstream_failed, mark_run_failed failed → DAG FAILED.
- **KATA KUNCI YANG DITEKANKAN:** The decision policy stays controlled and deterministic.
- **TRANSISI:** Training butuh DAG tersendiri.
- **DURASI:** 3 menit

### Slide 27 — Separate training DAG, configuration-driven AI tasks
_G. Airflow Orchestration · CORE · 2,5 menit_

- **TUJUAN:** Peserta paham pemisahan training dan inference serta konfigurasi.
- **KONSEP UTAMA & YANG DIJELASKAN:** Training mahal, jarang, dan butuh persetujuan; inference murah, rutin, dan harus stabil. Memisahkan keduanya mencegah model berubah diam-diam di tengah operasi harian.
- **ALASAN FUNDAMENTAL:** Konfigurasi di file berversi membuat threshold dan parameter bisa di-review dan diaudit. Kredensial tidak boleh ada di DAG; proyek memakai .env dan env var AIRFLOW_CONN_* (manajemen secret lengkap di M6).
- **MEKANISME TEKNIS:** DAG training melatih dua kandidat paralel, mengevaluasi gerbang penerimaan, lalu hanya mengaktifkan bila conf activate=true. Evidence matrix: dag5_model_training sukses dengan activate=false → kandidat tetap CANDIDATE (train_risk_candidate try 2).
- **TRANSISI:** Gabungkan semuanya: DAG AI-enhanced lengkap.
- **DURASI:** 2,5 menit

### Slide 28 — The complete AI-enhanced DAG: msig_04_main_ai_pipeline
_G. Airflow Orchestration · CORE · 2,5 menit_

- **TUJUAN:** Peserta melihat workflow lengkap dan bisa mengklasifikasikan setiap task.
- **KONSEP UTAMA & YANG DIJELASKAN:** Jelaskan bertahap: (1) jalur konvensional; (2) DETECT dan gate; (3) ENRICH; (4) publikasi dan rekonsiliasi; (5) DIAGNOSE pada dua jalur kegagalan. Diagram adalah gambar orisinal yang dibuat dari kode DAG — bukan screenshot.
- **CARA MEMBACA VISUAL:** Warna: teal konvensional, abu validasi deterministik, biru ML DETECT, hijau ML ENRICH, ungu GenAI, amber keputusan kebijakan/human review, navy publikasi/monitoring, merah status gagal yang disengaja.
- **KATA KUNCI YANG DITEKANKAN:** Watermark commit sits strictly after reconciliation; AI enrichment happens only after the gate.
- **TRANSISI:** Apakah benar-benar dijalankan? Validation matrix.
- **DURASI:** 2,5 menit

### Slide 29 — Executed in real Airflow: 10 of 10 runs behaved as expected
_G. Airflow Orchestration · CORE · 1,5 menit_

- **TUJUAN:** Peserta melihat bukti eksekusi nyata.
- **KONSEP UTAMA & YANG DIJELASKAN:** Semua run di validation matrix memenuhi ekspektasi (10/10; PROJECT_STATUS juga 10/10; README folder 09 masih menulis 9/10 — catatan dokumentasi). Run 'failed' yang diharapkan adalah bukti bahwa kegagalan tidak disembunyikan.
- **CARA MEMBACA VISUAL:** Screenshot grid Airflow: kolom = run, baris = task; hijau sukses, merah gagal, merah muda skipped.
- **CONTOH ASURANSI / PROYEK:** Run blocked memakai REAL_API OpenRouter qwen/qwen3.8-flash, 45,1 detik, output VALID. Skenario 'enrichment inference gagal' tidak dijalankan khusus; jelaskan kebijakannya dari kode (slide ENRICH).
- **TRANSISI:** Task AI menambah cara gagal baru. Bagaimana tetap andal?
- **DURASI:** 1,5 menit

### Slide 30 — AI failures need explicit policies: fail-open or fail-closed
_H. AI Reliability & Monitoring · CORE · 3 menit_

- **TUJUAN:** Peserta paham kebijakan kegagalan AI dan ketertelusuran.
- **KONSEP UTAMA & YANG DIJELASKAN:** Tidak semua kegagalan AI harus menghentikan pipeline, dan tidak semua boleh diabaikan. Keputusan tergantung kekritisan: komponen pendukung boleh fail-open asalkan terlihat; output yang salah harus fail-closed.
- **MEKANISME TEKNIS:** Rerun inference ML dengan input dan versi model sama menghasilkan skor sama (deterministik). Rerun LLM bisa memberi jawaban berbeda dan biaya lagi; karena itu setiap interaksi disimpan sebagai catatan baru di governance.llm_interactions untuk audit.
- **CONTOH ASURANSI / PROYEK:** Hash mismatch → model ditolak dimuat → task gagal: melindungi dari artifact yang diganti tanpa registrasi.
- **KATA KUNCI YANG DITEKANKAN:** Do not assume every AI failure should block — and do not assume every AI failure can be ignored.
- **TRANSISI:** Semua ini harus terlihat: monitoring eksekusi AI.
- **DURASI:** 3 menit

### Slide 31 — Monitor AI execution in Prometheus; keep AI outputs in PostgreSQL
_H. AI Reliability & Monitoring · CORE · 2 menit_

- **TUJUAN:** Peserta tahu apa yang dimonitor dan di mana disimpan.
- **KONSEP UTAMA & YANG DIJELASKAN:** Lanjutan M4: metrik numerik eksekusi AI masuk Prometheus lewat exporter; hasil AI (skor, diagnosis) disimpan di PostgreSQL untuk analisis dan review. Label Prometheus tidak boleh berisi ID klaim atau teks LLM.
- **CONTOH ASURANSI / PROYEK:** Screenshot dashboard AI & Incident (saat capture): request LLM real 5, mock 9, latensi terakhir ±1,3 menit, 14 insiden terbuka, 35 human review pending.
- **KATA KUNCI YANG DITEKANKAN:** A model may return predictions successfully while producing poor analytical results — model quality needs labelled outcomes and drift monitoring (not implemented).
- **TRANSISI:** DAG yang sama, infrastruktur terkelola: Google Cloud Composer.
- **DURASI:** 2 menit

### Slide 32 — Cloud Composer is managed Airflow — not an AI service
_I. Google Cloud Composer · CORE · 2,5 menit_

- **TUJUAN:** Peserta paham Composer dan tanggung jawab yang tetap ada.
- **KONSEP UTAMA & YANG DIJELASKAN:** Mulai dari apa yang dilakukan Airflow: menjadwalkan dan menjalankan task. Mengoperasikan Airflow sendiri berarti mengurus scheduler, database metadata, web server, worker, upgrade, scaling, dan keamanan. Cloud Composer — kini bernama Managed Service for Apache Airflow — menyediakan lingkungan Airflow terkelola di Google Cloud.
- **ALASAN FUNDAMENTAL:** Dokumentasi Google: komponen lingkungan meliputi cluster GKE (scheduler, triggerer, worker), web server, database Airflow, dan bucket Cloud Storage untuk DAG, log, plugin, data. Pelanggan tetap mengelola DAG, opsi konfigurasi (sebagian diblokir), connection, dependensi Python, IAM, jaringan, dan upgrade.
- **KATA KUNCI YANG DITEKANKAN:** Conceptual Cloud Deployment Reference — Not Executed in the Workshop Environment.
- **MISKONSEPSI UMUM:** 'Composer adalah layanan AI.' Bukan; ia orkestrator. 'Managed = tidak ada tanggung jawab keamanan.' Salah.
- **TRANSISI:** Bagaimana workshop lokal dipetakan ke Google Cloud?
- **DURASI:** 2,5 menit

### Slide 33 — From local workshop to Google Cloud: a mapping, not a copy
_I. Google Cloud Composer · CORE · 2,5 menit_

- **TUJUAN:** Peserta bisa memetakan arsitektur lokal ke cloud secara realistis.
- **KONSEP UTAMA & YANG DIJELASKAN:** Pemetaan ini konseptual — dokumen proyek menandai Cloud Composer sebagai ILLUSTRATIVE_ONLY; tidak ada resource berbayar yang diprovisikan. DAG lokal tidak bisa dipindah begitu saja: BashOperator di proyek memanggil path .venv lokal; di Composer dependensi harus dipasang di lingkungan atau dikemas sebagai image (misalnya KubernetesPodOperator). SQL ON CONFLICT PostgreSQL perlu diganti MERGE bila warehouse pindah ke BigQuery.
- **CONTOH ASURANSI / PROYEK:** Rencana adaptasi di dokumentasi proyek: DAG ke bucket Composer, Connection/secret via Secret Manager backend (CloudSecretManagerBackend), Cloud SQL untuk operasional, BigQuery untuk warehouse, service account least privilege, Cloud Monitoring untuk metrik/alert.
- **KATA KUNCI YANG DITEKANKAN:** Do not claim every local DAG can run unchanged. Peserta tidak membutuhkan akun Google Cloud berbayar untuk praktik inti.
- **TRANSISI:** Sekarang praktik terpandu.
- **DURASI:** 2,5 menit

### Slide 34 — Guided practice (15 minutes): enrich, block, diagnose, validate
_J. Guided Practice · CORE · 15 menit_

- **TUJUAN:** Praktik terpandu realistis dalam 15 menit.
- **KONSEP UTAMA & YANG DIJELASKAN:** LAB.md dirancang ±90 menit; slot hanya 15 menit. Prioritas: lihat enrichment, lihat batch diblok, baca diagnosis sebagai reviewer, kerjakan Latihan M5.3 (validator output LLM). Langkah 5 (perbaikan upstream) dan Langkah 6 (DAG sendiri) menjadi pekerjaan rumah atau demo trainer.
- **MEKANISME TEKNIS:** Perintah terverifikasi dari LAB.md: python 08_AI_Integration/step13_train_claim_risk_model.py --activate; python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1; python 08_AI_Integration/step14_enrich_claim_data.py; python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject-source dq_failure; python 08_AI_Integration/step17_analyze_incident.py; python 08_AI_Integration/step18_validate_ai_output.py; python 17_Praktikum/cek.py M5; python 17_Praktikum/jalankan_sql.py 17_Praktikum/M5_AI_Pipeline_Workflow/perbaiki_upstream.sql --tampil.
- **KATA KUNCI YANG DITEKANKAN:** Jangan tampilkan .env, API key, atau folder kunci/. Mode REAL_API hanya bila trainer membagikan key latihan; selalu sebutkan mode yang dipakai.
- **PERTANYAAN PESERTA & JAWABAN:** Diskusi LAB: (1) Mengapa anomaly inference sebelum gate tetapi risk scoring setelah gate? — Deteksi menjadi bukti untuk keputusan gate; skor risiko hanya untuk batch yang lolos. (2) Risiko memberi LLM akses tulis? — Perubahan tak terkontrol, eksekusi saran keliru, injeksi prompt menjadi aksi. (3) Composer: apa yang berubah? — infrastruktur, secret, IAM, deployment; logika DAG dan kebijakan tetap.
- **TRANSISI:** Output resmi: AI-Enhanced Workflow.
- **DURASI:** 15 menit

### Slide 35 — AI-Enhanced Workflow: the design matrix for your own pipeline
_K. AI-Enhanced Workflow · CORE · 2,5 menit_

- **TUJUAN:** Peserta mengenali output resmi dan bisa mengadaptasinya.
- **KONSEP UTAMA & YANG DIJELASKAN:** AI-Enhanced Workflow didokumentasikan lengkap di M5_AI_Enhanced_Workflow.md: arsitektur, inventaris task DAG aktual, titik integrasi AI, workflow training, inference, dan investigasi LLM, gate, branching, kebijakan kegagalan, monitoring, human review, pemetaan lokal-ke-cloud, dan kriteria validasi. Katalog use case ada di M5_AI_Use_Case_Catalog.md.
- **KATA KUNCI YANG DITEKANKAN:** Untuk setiap task AI tulis: tujuan bisnis, tipe AI, input, output, penyimpanan, validasi, keputusan, kegagalan, monitoring, pemilik.
- **TRANSISI:** Ringkasan, knowledge check, dan jembatan ke M6.
- **DURASI:** 2,5 menit

### Slide 36 — DETECT. ENRICH. DIAGNOSE. Orchestrated and controlled.
_L. Summary · CORE · 2 menit_

- **TUJUAN:** Merangkum dan menguji pemahaman.
- **KONSEP UTAMA & YANG DIJELASKAN:** Jawaban yang disarankan: (1) AI-assisted development membantu menulis kode yang kemudian berjalan tanpa AI; AI-enabled execution menjalankan model di setiap run pipeline. (2) Training mahal, butuh evaluasi dan persetujuan; inference rutin dan harus stabil dengan versi yang disetujui — memisahkan keduanya mencegah perubahan model diam-diam. (3) DETECT menilai perilaku batch (unsupervised, grain hari) untuk investigasi; ENRICH menambah skor risiko per klaim (supervised) untuk analitik. (4) Ikuti kebijakan yang disetujui sesuai kekritisan: di proyek, model tidak aktif → lanjut tanpa skor baru yang terlihat; skor invalid atau hash tidak cocok → gagal dan tidak publish; LLM gagal → fallback berlabel, insiden tetap tercatat. (5) Log bisa berisi kredensial, IP, dan data pribadi yang akan terkirim ke penyedia eksternal; injeksi prompt juga bisa datang dari log. Bonus: (6) JSON valid hanya membuktikan bentuk, bukan kebenaran isi — contoh LAB menunjukkan hipotesis meyakinkan yang salah. (7) Tidak; DAG mengikuti jalur yang ditentukan engineer. (8) DAG, dependensi, secret, IAM, jaringan, biaya, keamanan data, monitoring workflow tetap tanggung jawab organisasi.
- **TRANSISI:** Kita sudah bisa mengintegrasikan ML dan GenAI ke pipeline otomatis. Tetapi integrasi AI membawa risiko baru: data sensitif, izin, output model, layanan eksternal, dan keputusan otomatis. Pertanyaan berikutnya: bagaimana memastikan pipeline AI-enhanced tetap aman, terkendali, dapat diaudit, dan bertanggung jawab? → M6 — AI Governance & Security.
- **DURASI:** 2 menit

### Slide 37 — References
_References · OPTIONAL_REFERENCE · 0 menit_

- **TUJUAN:** Sumber yang dapat diverifikasi.
- **KONSEP UTAMA & YANG DIJELASKAN:** Referensi eksternal diperiksa 3 Desember 2026. Tidak perlu dibacakan.
- **TRANSISI:** —
- **DURASI:** 0 menit
