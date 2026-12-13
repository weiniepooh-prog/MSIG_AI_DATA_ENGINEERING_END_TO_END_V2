# M7 — End-to-End Project (Workshop) · Trainer Workshop Guide

> **KHUSUS TRAINER** — file ini dikecualikan dari paket peserta (pola `*Trainer*`) karena berisi jawaban knowledge check.

**Program:** Applied AI Enterprise Training Program — AI for Data Engineering (MSIG Life × MAXY Academy)
**Sesi:** Hari 2 · 13.00–14.30 · 90 menit · Output: **Working Prototype**
**Deck:** `M7_End_To_End_Project_Workshop_MSIG.pptx` (46 slide: 45 CORE + 1 referensi opsional) dan versi Bahasa Indonesia `M7_End_To_End_Project_Workshop_MSIG_ID.pptx` (layout, nomor slide, dan notes identik — panduan ini berlaku untuk keduanya).
**Materi praktik (sudah ada, tidak dibuat ulang):** `17_Praktikum/M7_Workshop/LAB.md` (M7.1–M7.14) · `17_Praktikum/M7_Workshop/latihan/m7_lembar_kerja_kelompok.md` · `11_End_To_End_Workshop/step20_run_end_to_end.py` · `17_Praktikum/cek.py` (`cek_m7`)
**Last verified:** 2026-12-13 (bukti `15_Execution_Evidence/11_scenarios/`, SQL read-only, `16_Technical_Documentation/WORKED_EXAMPLES.md`)

> Semua data, arsitektur, dan hasil adalah proyek pelatihan sintetis — bukan lingkungan produksi MSIG. Angka acuan berasal dari run trainer, bukan hasil peserta.

## 1. Tujuan sesi
Peserta (kelompok 3–5, satu laptop runner per kelompok) menjalankan **satu insiden end-to-end** — dari run sehat (M7.3), injeksi kegagalan (M7.4), investigasi lima lensa (M7.5–M7.9), keputusan manusia (M7.10), sampai pemulihan aman (M7.11–M7.12) — lalu menyerahkan bukti untuk M8 (M7.14).
Definisi *working prototype*: **berjalan, tervalidasi, teramati, ter-govern** — dan keterbatasannya bisa dijelaskan.
Benang merah deck: perjalanan **claim 18127** di run A `inc_20261211T072338_5d9da6` (slide 10–14) menunjukkan urutan 19 `MAIN_TASKS` yang sama yang nanti diganggu di skenario 2–7.

## 2. Aturan keamanan (dibacakan di awal)
- Jangan membuka, menampilkan, atau menyalin isi `.env`, kunci API, password, connection string. `cek_lingkungan.py` hanya melaporkan *ada/tidak*.
- Jangan tampilkan `kunci/` atau `02_Synthetic_Data/trainer_only/` di layar.
- Perintah dengan chip merah **WRITES LAB DB · TRAINER-AUTHORISED** (step05 `--simulate`, `jalankan_sql.py`, step20, step17, Airflow trigger, step19) hanya dijalankan atas aba-aba trainer, di DB lab, dan **tidak paralel** dengan run Airflow di DB yang sama (`max_active_runs=1`).
- Jangan mengubah kode sumber aplikasi. Modifikasi kelompok (M7.13, opsional) hanya pada opsi yang disediakan LAB dan dicatat di lembar kerja.
- Jangan mengirim data proyek ke layanan AI eksternal. Asisten AI (lensa M2) hanya diberi metadata.
- Mode LLM default `OFFLINE_MOCK`. `REAL_API` hanya dengan kunci trainer dan dilabeli jelas (bisa memakan kredit). Output mock **tidak** membuktikan penalaran LLM.

## 3. Persiapan trainer (H-1 dan 60 menit sebelum sesi)
| Kapan | Tindakan | Perintah / file | Bukti siap |
|---|---|---|---|
| H-1 | Cek lingkungan tiap laptop kelompok | `python 17_Praktikum/00_Persiapan/cek_lingkungan.py` | semua ✅ |
| H-1 | Bootstrap data & model (fasilitator) | sesuai `17_Praktikum/00_Persiapan/PERSIAPAN.md` dan LAB M1 (full load, step11/step13 `--activate`) | `python 17_Praktikum/cek.py semua` hijau untuk M1, M3, M5 |
| H-1 | Siapkan bukti cadangan | `15_Execution_Evidence/11_scenarios/scenario_*.json`, `scenario_summary.md`, `16_Technical_Documentation/WORKED_EXAMPLES.md` (A, B, E), screenshot `15_Execution_Evidence/screenshots/` | file terbuka |
| H-60 mnt | Full track (opsional, Linux/macOS/WSL2) | `bash 09_Airflow_Orchestration/airflow.sh start` · `bash 13_Infrastructure/native/observability.sh start` | status UP; port 8080/9090/3000/9108 |
| H-30 mnt | Aplikasi | `make app` (→ 127.0.0.1:8501) | 22 halaman / 8 section terbuka; D → *Step 5–13 per Run ID* menampilkan run A |
| H-15 mnt | Pembagian skenario | Kelompok 1–2 → B · 3–4 → D · 5 → C · kelompok cepat → G | ditulis di papan |

Catatan: screenshot `prometheus_alerts.png` memperlihatkan path lokal dengan nama pengguna — jangan ditampilkan.

## 4. Rencana 90 menit (jalur inti)
`LAB.md` memperkirakan ±120 menit (total tabel M7.1–M7.14 = 115 menit). Rencana di bawah memadatkan jalur inti ke 90 menit; **M7.13, step20 G/V3, dan full track M7.8 opsional**. Slide skenario 21–34 dipakai sebagai rujukan di layar selama kerja kelompok, bukan dipresentasikan berurutan penuh.

| Waktu | Menit | Slide | Fase | Aktivitas peserta | Aktivitas trainer |
|---|---|---|---|---|---|
| 13.00 | 5 | 1–6 | UNDERSTAND | bentuk kelompok, pilih skenario | bingkai masalah bisnis, tujuan, rekap M1–M6 |
| 13.05 | 10 | 7–14 | DESIGN · CLAIM JOURNEY | ikuti perjalanan claim 18127 | jelaskan 19 task, gate, 3 status akhir |
| 13.15 | 7 | 15–16 | DEMO 1 · KC1 | jawab KC1 (pilih 3 dari 5) | demo read-only run A |
| 13.22 | 5 | 17–20 | PREPARE · M7.1–M7.2 | tulis prediksi, `cek_lingkungan.py` | cek laptop merah; tegaskan chip konteks |
| 13.27 | 10 | 21–34 (setup), 35 | RUN · M7.3–M7.4 | run baseline + injeksi skenario | beri aba-aba perintah WRITES; Demo 2 singkat |
| 13.37 | 28 | 22–34 (hasil), 36–40 | INVESTIGATE · DECIDE · M7.5–M7.10 | gate, anomali, task, metrik, diagnosis AI, keputusan review | keliling meja, checkpoint §6 |
| 14.05 | 10 | 33–34 | RECOVER · M7.11–M7.12 | remediasi + safe rerun, 6 cek | verifikasi rerun_extracted / idempotent |
| 14.15 | 7 | 41 | KC2 | jawab 3–4 pertanyaan | bahas dengan angka dari slide hasil |
| 14.22 | 8 | 42–45 | PROVE · M7.14 | acceptance, lembar kerja, `cek.py M7` | tegakkan "no evidence, no Passed"; transisi M8 (14.45) |
| — | 0 | 46 | Referensi | — | opsional |

Waktu eksekusi: untuk B dan D, diagnosis LLM dengan `REAL_API` bisa 1–2 menit (LAB M7.4); bukti trainer mencatat 73,5 s (B) dan 37,98 s (D1). Jalankan B lebih awal.

## 5. Jalur inti vs jalur penuh
| Komponen | Core track (semua laptop) | Full track (opsional) |
|---|---|---|
| Orkestrasi | runner Python step05 / step20 (19 task yang sama) | Airflow DAG `msig_04_main_ai_pipeline` via `af_api.py trigger ... --wait` |
| Monitoring | Streamlit D → Pipeline & Rekonsiliasi, F → Profiling & Data Quality, F → Anomali & Baseline, F → Incident & Human Review, H → Run ID Traceability + tabel `monitoring.*` | Prometheus (alert rules) + Grafana (5 dashboard) |
| LLM | `OFFLINE_MOCK` (berlabel) | `REAL_API` dengan kunci trainer |
| Windows | runner Python | Airflow butuh WSL2 — atau tunjukkan bukti rekaman |

`LAB.md` masih memakai nomor halaman Streamlit lama (4 = Pipeline & Rekonsiliasi, 6 = Profiling & DQ, 7 = Anomali, 9 = Incident, 12 = Kontrol Skenario Aman); pemetaan ada di slide 40 dan `M7_Application_Walkthrough.md`.

## 6. Checkpoint fasilitator (keliling meja)
1. M7.1: prediksi tertulis **sebelum** M7.3 (tidak boleh diubah sesudahnya).
2. M7.3: run SUCCESS, rekonsiliasi diff 0, `after.fact_claim_rows` > `before`.
3. M7.4–M7.5 (B): gate FAIL karena rule ERROR naik ke CRITICAL (rasio > 5 % dan ≥ 5 baris); acuan trainer 13/72 = 18,06 %, 27 baris dikarantina + 1 marker batch. Angka kelompok akan berbeda (acak).
4. M7.6 (C): kelompok bisa menjelaskan mengapa detektor tidak sepakat dan memilih status review.
5. M7.7 (D): D2 attempt 1 RETRY → 2 SUCCESS; D1 `warehouse_publish` FAILED sekali (NO_RETRY), watermark diam.
6. M7.9: mode LLM tertulis; fakta dipisah dari hipotesis; satu klaim tak berdasar ditemukan.
7. Status task `quality_gate` SUCCESS ≠ keputusan PASS — kelompok bisa menjelaskan.
8. M7.12: `rerun_extracted = 0`, `idempotent = true`, `count(*) = count(DISTINCT claim_number)`.
9. M7.14: `python 17_Praktikum/cek.py M7` dijalankan di akhir (catatan: `cek_m7` membaca semua `scenario_*.json` yang ada, termasuk bukti trainer — periksa `run_id` milik kelompok).

## 7. Diferensiasi kelompok
- **Cepat:** M7.13 (satu modifikasi dari daftar LAB) atau step20 G (dataset V2, DB terpisah) / V3.
- **Tertinggal:** pakai `scenario_<X>.json` rekaman sebagai bukti dengan label *RECORDED*; fokus pada interpretasi.
- **Laptop gagal:** gabung kelompok lain; peran pembaca DQ/AI dan penulis bukti tetap bisa dari bukti rekaman.

## 8. Hal yang harus disampaikan jujur
- Angka di slide hasil adalah run trainer (step20 A 4/4, B 9/9, C 8/8, D 10/10, E 2/2, F 3/3, G 2/2, V3 1/1), bukan hasil peserta.
- Tidak ada skenario step20 untuk *late-arriving data*; slide 26 memakai klaim terlambat alami di run A (bukti nyata) — injeksi `late_batch` hanya EXPECTED OUTPUT.
- `anomaly_results`, `fact_claim`, dan watermark menyimpan state terkini: nilai run A sudah di-score/di-publish ulang oleh full run `full_20261213T043808_a3d34b`.
- Pada spike skenario C, Isolation Forest tidak mem-flag (−0,052); robust_seasonal yang mem-flag. Pada missing batch keduanya mem-flag.
- LAB menyebut ±30 % nominal negatif; simulator memakai ±35 % klaim rusak (`msig_de/simulator.py`).
- Supabase terblokir kredensial; Docker/Kafka tidak dijalankan; Composer ilustratif.
- Menyelesaikan workshop **bukan** bukti kepatuhan regulasi dan prototipe **bukan** siap produksi.

## 9. Panduan per slide (Bahasa Indonesia — identik dengan speaker notes di PPTX EN dan _ID)

### Slide 1 — M7 — End-to-End Project (Workshop)
_— · 0,5 menit · CORE_

- **TUJUAN:** Membuka workshop M7.
- **BUKA DENGAN:** "Hari ini kita tidak membangun aplikasi baru — kita membuktikan bahwa satu prototipe terintegrasi bekerja, termasuk saat gagal."
- **JELASKAN:** M7 adalah workshop, bukan kuliah. Prototipe yang bekerja = data, output AI, workflow, kontrol, dan batasannya bisa dijelaskan dan divalidasi dengan bukti. Tujuh tahap di kanan mengikuti urutan kerja kelompok.
- **CONTOH:** Prototipe yang 'jalan' tetapi tidak bisa menjelaskan kenapa batch diblokir belum layak disebut working prototype.
- **TANYA PESERTA:** Siapa yang sudah menyelesaikan Jalur Inti M1–M6 di laptopnya?
- **MISKONSEPSI UMUM:** Workshop = demo aplikasi. Bukan: fokusnya pipeline dan bukti, aplikasi hanya jendela.
- **TRANSISI:** Apa output resmi hari ini.
- **DURASI:** 0,5 menit

### Slide 2 — Today's output: a working, governed prototype
_UNDERSTAND · 1,5 menit · CORE_

- **TUJUAN:** Peserta paham apa yang harus dihasilkan dalam 90 menit.
- **BUKA DENGAN:** Tunjukkan empat kata: WORKING, VALIDATED, OBSERVABLE, GOVERNED.
- **JELASKAN:** Output resmi M7 adalah Working Prototype kelompok + lembar kerja berisi bukti nyata. Empat ukuran: berjalan, terbukti expected vs actual, terlihat di run history/metrik/alert, dan kontrol + celahnya dinyatakan jujur.
- **CONTOH:** Bukti minimal: satu run_id insiden, file scenario_<X>.json, 2–3 screenshot, lembar kerja terisi.
- **TANYA PESERTA:** Bukti apa yang paling meyakinkan untuk auditor: screenshot atau file JSON dengan run_id?
- **MISKONSEPSI UMUM:** Satu laptop per orang. Cukup satu laptop per kelompok yang menjalankan command; anggota lain membaca dan mencatat.
- **AKSI PESERTA:** bentuk kelompok 3–5 orang; tentukan laptop runner.
- **TRANSISI:** Skenario bisnisnya.
- **DURASI:** 1,5 menit

### Slide 3 — A life insurer needs trusted claims data — fast, observable and safe
_UNDERSTAND · 1,5 menit · CORE_

- **TUJUAN:** Mulai dari masalah bisnis, bukan dari teknologi.
- **BUKA DENGAN:** "Laporan klaim harian dipakai unit klaim dan keuangan. Apa yang bisa membuatnya salah tanpa ada yang sadar?"
- **JELASKAN:** Skenario workshop mereproduksi masalah nyata: feed klaim rusak (B), volume aneh / batch hilang (C), kegagalan teknis dengan teks injeksi di log (D), prioritas klaim (E), auditor (F), dataset baru (G), schema drift (V3). Data terlambat (late_batch) adalah variasi C dan dibahas sebagai Scenario 3.
- **CONTOH:** Feed klaim berisi nominal negatif → kalau lolos, total klaim bulanan di mart berkurang secara diam-diam.
- **TANYA PESERTA:** Mana yang lebih buruk: laporan terlambat satu hari, atau tepat waktu tetapi salah?
- **MISKONSEPSI UMUM:** Semua masalah harus menghentikan pipeline. Tidak: sebagian hanya perlu investigasi (anomali).
- **AKSI PESERTA:** pilih skenario utama (rekomendasi LAB: kelompok 1–2 → B, 3–4 → D, 5 → C, cepat → G).
- **TRANSISI:** Tujuan belajar M7.
- **DURASI:** 1,5 menit

### Slide 4 — M7 goal: run one incident from healthy run to safe recovery
_UNDERSTAND · 1 menit · CORE_

- **TUJUAN:** Menyepakati lima tujuan belajar M7 (LAB §2).
- **BUKA DENGAN:** Tunjuk strip M1–M8: M7 adalah tempat semua modul dijalankan bersama.
- **JELASKAN:** Lima kata kerja: Predict, Trace, Decide, Recover, Extend. Setiap kata kerja punya bukti di lembar kerja. Lifecycle F (Workshop Execution) di EXECUTION_LIFECYCLES.md menjelaskan posisi M7 terhadap lifecycle lain.
- **CONTOH:** Predict: tulis 'run akan BLOCKED, watermark diam' sebelum menjalankan Scenario 2.
- **TANYA PESERTA:** Tujuan mana yang menurut Anda paling sulit? Kenapa?
- **MISKONSEPSI UMUM:** Prediksi boleh diubah setelah run. Tidak: prediksi yang meleset justru bahan belajar terbaik.
- **TRANSISI:** Bagaimana M1–M6 menyatu dalam satu run.
- **DURASI:** 1 menit

### Slide 5 — Integration recap: every module is a task in the same run
_UNDERSTAND · 2 menit · CORE_

- **TUJUAN:** Menghubungkan setiap modul sebelumnya dengan task nyata di pipeline.
- **BUKA DENGAN:** "Semua yang Anda pelajari di M1–M6 punya nama task di msig_de/pipeline.py."
- **JELASKAN:** Baca tabel per baris: konsep → task → skenario tempat konsep itu muncul lagi. Satu run_id menyatukan semuanya: task_runs, dq_results, anomaly_results, reconciliation, llm_interactions memakai run_id yang sama.
- **CONTOH:** M1 watermark → incremental_extract mengusulkan, commit_watermark mengesahkan (Scenario 7 membuktikannya).
- **TANYA PESERTA:** Konsep M3 mana yang menurut Anda paling berpengaruh pada keputusan publish?
- **MISKONSEPSI UMUM:** Setiap modul punya pipeline sendiri. Tidak: hanya ada satu pipeline 19 task + 5 task failure path.
- **TRANSISI:** Kebutuhan bisnis → kemampuan teknis.
- **DURASI:** 2 menit

### Slide 6 — Every business need maps to a capability that already exists
_UNDERSTAND · 1,5 menit · CORE_

- **TUJUAN:** Menunjukkan bahwa setiap kebutuhan bisnis sudah punya komponen.
- **BUKA DENGAN:** Tanyakan: kebutuhan mana yang paling penting untuk unit keuangan?
- **JELASKAN:** Status di kanan berasal dari PROJECT_STATUS.md proyek referensi trainer. Hari ini wajib: satu skenario lengkap, bukti, lembar kerja. Airflow UI dan Grafana adalah Jalur Lengkap (opsional; tidak native di Windows).
- **CONTOH:** 'Trusted data' = 33 rule custom + suite GX + gate + quarantine.
- **TANYA PESERTA:** Status TESTED vs EXECUTED — apa bedanya bagi Anda sebagai pengguna?
- **MISKONSEPSI UMUM:** Status trainer = status kelompok. Tidak: kelompok membuktikan sendiri di laptopnya.
- **TRANSISI:** Arsitektur lengkap.
- **DURASI:** 1,5 menit

### Slide 7 — One pipeline: data flow, quality gate, three AI roles, controls around it
_DESIGN · 3 menit · CORE_

- **TUJUAN:** Peserta memahami arsitektur sebelum menelusuri satu klaim.
- **BUKA DENGAN:** "Ada tiga jalur: publish, diblokir gate, dan gagal teknis."
- **JELASKAN:** Jalur utama menerbitkan data hanya bila gate PASS/PASS_WITH_WARNINGS. DETECT berjalan sebelum gate (tidak memblokir). ENRICH hanya untuk batch yang lolos. DIAGNOSE berjalan di jalur gagal (BLOCKED atau FAILED) dan tidak menyembunyikan status asli. Observability dan governance membungkus semuanya.
- **CONTOH:** Gate FAIL → Quarantine → Incident → DIAGNOSE → Human review → BLOCKED.
- **TANYA PESERTA:** Di jalur mana LLM boleh dipanggil? Apa yang tidak boleh dilakukannya?
- **MISKONSEPSI UMUM:** DIAGNOSE memperbaiki data. Tidak: hanya menyusun hipotesis untuk manusia.
- **CARA MEMBACA VISUAL:** hijau = publish, amber = diblokir gate, merah = kegagalan teknis; biru DETECT, hijau ENRICH, ungu DIAGNOSE.
- **TRANSISI:** Teknologi yang benar-benar dipakai.
- **DURASI:** 3 menit

### Slide 8 — Technology stack and where each module shows up
_DESIGN · 1,5 menit · CORE_

- **TUJUAN:** Peserta tahu teknologi yang benar-benar dipakai dan statusnya.
- **BUKA DENGAN:** Tekankan kolom Status: executed vs blocked vs illustrative.
- **JELASKAN:** PostgreSQL 16 lokal dieksekusi; Supabase dikodekan tetapi terblokir. Docker Compose hanya divalidasi statis. Composer ilustratif. LLM REAL_API memakai OpenRouter; default lab OFFLINE_MOCK. Streamlit kini 22 halaman dalam 8 section.
- **CONTOH:** Generative AI: qwen/qwen3.8-flash dipakai di evidence skenario B dan D (REAL_API).
- **TANYA PESERTA:** Mengapa jujur soal komponen yang 'blocked' itu penting untuk M8?
- **MISKONSEPSI UMUM:** Semua yang ada di diagram sudah production-ready. Tidak: ini prototipe edukatif.
- **TRANSISI:** Schema dan folder.
- **DURASI:** 1,5 menit

### Slide 9 — Five schemas and the folders you will touch
_DESIGN · 1,5 menit · CORE_

- **TUJUAN:** Peserta tahu di mana data dan file berada.
- **BUKA DENGAN:** "Lima schema = lima tanggung jawab."
- **JELASKAN:** source (operasional sintetis), staging (raw TEXT, stg bertipe, quarantine, enriched_claims), warehouse (star schema + mart), monitoring (run, kualitas, anomali, rekonsiliasi, watermark, insiden), governance (registry, LLM, review, audit, klasifikasi). Grain fact_claim = satu baris per claim_number.
- **CONTOH:** Klaim 18127 akan kita ikuti dari source.claims sampai warehouse.fact_claim di slide berikutnya.
- **TANYA PESERTA:** Tabel mana yang menyimpan riwayat per run, dan mana yang hanya state terkini?
- **MISKONSEPSI UMUM:** staging = sampah sementara. Tidak: staging menyimpan lineage per _run_id.
- **PANDUAN FASILITATOR:** jangan pernah membuka .env di layar.
- **TRANSISI:** Perjalanan satu klaim.
- **DURASI:** 1,5 menit

### Slide 10 — One claim's journey: 10 stages = 19 tasks, in code order
_CLAIM JOURNEY · 2 menit · CORE_

- **TUJUAN:** Menunjukkan urutan nyata 19 task sebagai 10 tahap bisnis.
- **BUKA DENGAN:** "Spesifikasi bisnis menyebut 10 tahap. Kode menjalankannya sebagai 19 task — dalam urutan ini."
- **JELASKAN:** Baca baris atas kiri→kanan, lalu baris bawah kanan→kiri (ular). Perhatikan dua fakta urutan: Anomaly (5) sebelum gate dan tidak memblokir; Risk (7) hanya setelah gate PASS. Gate FAIL → jalur merah (5 task) → BLOCKED. Exception di task utama → jalur FAILED (4 task, tanpa quarantine_batch). Watermark baru maju di tahap 9.
- **CONTOH:** Di Airflow (DAG 04) profile, great_expectations, batch_metrics berjalan paralel setelah transform; runner Python menjalankannya berurutan sesuai MAIN_TASKS.
- **TANYA PESERTA:** Mengapa risk scoring sengaja ditaruh setelah gate, bukan sebelum?
- **MISKONSEPSI UMUM:** Monitoring hanya di akhir. Tidak: setiap task menulis monitoring.task_runs saat berjalan.
- **CARA MEMBACA VISUAL:** silinder = tabel, kotak teal = fungsi Python, heksagon ungu = model ML.
- **TRANSISI:** Detail tahap 1–4 dengan nilai nyata klaim 18127.
- **DURASI:** 2 menit

### Slide 11 — Journey 1/3 — Source → Ingestion → Staging
_CLAIM JOURNEY · ACTUAL EVIDENCE · 2 menit · CORE_

- **TUJUAN:** Menelusuri klaim 18127 dari source sampai staging dengan nilai nyata.
- **BUKA DENGAN:** "Ini klaim sungguhan di database lab: claim_id 18127, run inc_20261211T072338_5d9da6 (skenario A)."
- **JELASKAN:** Baris 1: data dibuat simulator; task source_availability hanya memeriksa akses dan kesegaran. Baris 2: window composite watermark (updated_at, pk) dari (07-24 12:43:30, 18082) ke (07-25 12:47:06, 18125); 87 klaim, 172 baris semua tabel. Baris 3: kontrak schema — drift akan menghentikan run di sini. Baris 4: raw = TEXT + _run_id, stg = bertipe.
- **CONTOH:** updated_at klaim 18127 = 09:10:42+00, di atas low watermark dan di bawah upper bound (now − safety lag 5 s).
- **TANYA PESERTA:** Kalau dua klaim punya updated_at sama persis, apa yang mencegah salah satunya hilang?
- **MISKONSEPSI UMUM:** Watermark sudah maju setelah extract. Tidak: baru diusulkan di watermark_pending.
- **TRANSISI:** Validasi, anomali, dan gate.
- **DURASI:** 2 menit

### Slide 12 — Journey 2/3 — Validation → Anomaly → Quality Gate
_CLAIM JOURNEY · ACTUAL EVIDENCE · 2 menit · CORE_

- **TUJUAN:** Menunjukkan keputusan kualitas untuk klaim yang sama.
- **BUKA DENGAN:** "Data sudah di staging. Sekarang: boleh dipublikasi atau tidak?"
- **JELASKAN:** 19 cek untuk tabel claims (10 CUSTOM + 9 GX) lolos pada 87 baris. batch_metrics menghitung metrik per hari kedatangan (2026-07-25: 47 klaim). anomaly_inference memberi skor dua detektor — tidak ada flag. Gate PASS dengan 33 rule dievaluasi, 0 karantina → gate_branch memilih claim_risk_classification.
- **CONTOH:** Nilai anomali yang tampil adalah state terkini (di-skor ulang oleh full run 2026-12-13) — tabel anomaly_results tidak menyimpan riwayat per run.
- **TANYA PESERTA:** Apa yang terjadi pada batch ini seandainya robust_seasonal memberi flag?
- **MISKONSEPSI UMUM:** Anomali ikut menentukan gate. Tidak: gate hanya membaca hasil rule DQ.
- **TRANSISI:** Risk, warehouse, rekonsiliasi, monitoring.
- **DURASI:** 2 menit

### Slide 13 — Journey 3/3 — Risk → Warehouse → Reconcile → Monitoring
_CLAIM JOURNEY · ACTUAL EVIDENCE · 2 menit · CORE_

- **TUJUAN:** Menyelesaikan perjalanan: skor, publish, rekonsiliasi, checkpoint.
- **BUKA DENGAN:** "Sampai baris 10 klaim belum terlihat di laporan."
- **JELASKAN:** Skor 0.3154 dari logistic regression v20261202064042 → HIGH (≥ 0.30), advisory. Publish satu transaksi (UPSERT). Rekonsiliasi: source = extracted = staged = published = 87, amount sama, diff 0. Baru setelah itu commit_watermark memindahkan watermark. update_metrics menulis metrik yang dibaca exporter; finalize menandai SUCCESS.
- **CONTOH:** fact_claim: date key 20260725, is_late_arrival false, status tetap SUBMITTED.
- **TANYA PESERTA:** Kalau rekonsiliasi FAIL, task mana yang tidak akan berjalan?
- **MISKONSEPSI UMUM:** Skor HIGH berarti klaim ditolak. Tidak: skor hanya prioritas review.
- **TRANSISI:** Bagaimana kode memutuskan SUCCESS / BLOCKED / FAILED.
- **DURASI:** 2 menit

### Slide 14 — How run_pipeline() ends: SUCCESS, BLOCKED or FAILED
_CLAIM JOURNEY · CODE · 2 menit · CORE_

- **TUJUAN:** Membaca kode run_pipeline secara bertahap.
- **BUKA DENGAN:** "Tiga status akhir, satu fungsi. Mari baca baris yang disorot."
- **JELASKAN:** Baris 3: main path berhenti sebelum risk bila gate_branch memilih quarantine_batch. Baris 7–8: status BLOCKED, jalankan kelima FAILURE_TASKS. Baris 12–13: exception apa pun → FAILED, jalankan FAILURE_TASKS[1:] (tanpa quarantine_batch, karena bukan masalah data). Kegagalan di failure path hanya di-log agar error asli tidak tertutup. CLI `python -m msig_de.pipeline run` keluar dengan exit code 3 bila status bukan SUCCESS.
- **CONTOH:** Scenario 5: warehouse_publish melempar RuntimeError → FAILED → create_incident, llm_diagnosis, human_review, notify.
- **TANYA PESERTA:** Mengapa FAILED tidak menjalankan quarantine_batch?
- **MISKONSEPSI UMUM:** BLOCKED = crash. Tidak: BLOCKED adalah keputusan data yang disengaja.
- **TRANSISI:** Demo penelusuran read-only.
- **DURASI:** 2 menit

### Slide 15 — Demo 1 — Trace claim 18127 through run A (read-only)
_DEMONSTRATION · 5 menit · CORE_

- **TUJUAN:** Mendemonstrasikan penelusuran satu run tanpa menulis apa pun.
- **BUKA DENGAN:** "Semua yang kita bahas bisa dibuktikan dari evidence dan halaman Streamlit — tanpa run baru."
- **JELASKAN:** Ikuti 7 langkah di slide. Langkah 5 memakai query SELECT dari WORKED_EXAMPLES.md A.3 lewat .venv/bin/python -c "from msig_de.db import read_sql; ..." (read-only).
- **CONTOH:** Pilih run inc_20261211T072338_5d9da6 di halaman Step 5–13 per Run ID; tunjukkan 19 task berstatus SUCCESS attempt 1.
- **TANYA PESERTA:** Task mana yang mengubah state (warehouse, watermark) dan mana yang hanya membaca?
- **MISKONSEPSI UMUM:** Halaman Streamlit menjalankan pipeline. Tidak: halaman ini membaca hasil yang tersimpan.
- **BILA LAYANAN MATI:** tunjukkan scenario_A.json dan WORKED_EXAMPLES.md Example A sebagai bukti rekaman (beri label).
- **TRANSISI:** Knowledge check 1.
- **DURASI:** 5 menit

### Slide 16 — Knowledge check 1 — the journey
_CHECK YOUR UNDERSTANDING · 4 menit · CORE_

- **TUJUAN:** Menguji pemahaman alur sebelum praktik.
- **BUKA DENGAN:** Minta tiap kelompok menjawab satu pertanyaan dalam 1 menit, lalu bahas.
- **JELASKAN:** Fasilitasi diskusi; arahkan peserta kembali ke slide 10–14 bila jawaban ragu. Jawaban dan pembahasan ada di M7_Trainer_Workshop_Guide.md (hanya trainer).
- **CONTOH:** Gunakan claim 18127 sebagai rujukan konkret untuk setiap pertanyaan.
- **TANYA PESERTA:** Pertanyaan mana yang paling sulit? Kenapa?
- **MISKONSEPSI UMUM:** Knowledge check = ujian. Bukan: tujuannya menemukan miskonsepsi sebelum menjalankan skenario.
- **TRANSISI:** Cek kesiapan lingkungan.
- **DURASI:** 4 menit

### Slide 17 — Readiness check: green before you start
_PREPARE · 2 menit · CORE_

- **TUJUAN:** Tidak ada kelompok yang mulai dengan lingkungan rusak.
- **BUKA DENGAN:** "Hijau dulu, baru jalan."
- **JELASKAN:** Instalasi, bootstrap data, full load, dan aktivasi model dilakukan sebelum workshop oleh fasilitator. Di kelas cukup cek_lingkungan.py dan cek.py (read-only). Bila merah, fasilitator memperbaiki atau kelompok memakai bukti rekaman.
- **CONTOH:** DeprecationWarning, 'Upgrade to ydata-sdk', '[PostHog] api_key is empty' itu normal.
- **TANYA PESERTA:** Mengapa kita mencatat kondisi awal (watermark, run terakhir) sebelum menyuntikkan gangguan?
- **MISKONSEPSI UMUM:** Warning library = gagal. Tidak: hanya baris ❌ wajib yang perlu ditangani.
- **PANDUAN FASILITATOR:** password authentication failed → cek .env tanpa menampilkannya; connection refused → start PostgreSQL; ModuleNotFoundError msig_de → venv belum aktif; Windows UnicodeDecodeError → setx PYTHONUTF8 1.
- **TRANSISI:** Di mana setiap aksi dijalankan.
- **DURASI:** 2 menit

### Slide 18 — Where each action runs — and which ones write to the lab DB
_PREPARE · 2 menit · CORE_

- **TUJUAN:** Membedakan konteks eksekusi dan menandai aksi yang menulis database.
- **BUKA DENGAN:** "File .py tidak selalu berarti CLI — Streamlit juga Python, tetapi hasilnya GUI."
- **JELASKAN:** TERMINAL/CLI: script yang Anda jalankan (step05, step20, jalankan_sql.py menulis DB; cek.py dan SELECT hanya membaca). VS CODE: membaca kode/config/evidence. STREAMLIT UI: membaca; tombol Kontrol Skenario Aman menulis (perlu checkbox konfirmasi). AIRFLOW UI: DAG terjadwal, trigger menulis. GRAFANA/PROMETHEUS: layanan persisten yang menarik metrik.
- **CONTOH:** Prometheus scrape tiap 15 detik; Anda tidak 'menjalankan' dashboard ulang setelah setiap run.
- **TANYA PESERTA:** Aksi mana di daftar ini yang paling berisiko bila dijalankan dua kelompok sekaligus pada DB yang sama?
- **MISKONSEPSI UMUM:** Semua command aman diulang. Tidak: command merah mengubah data kelompok sampai di-reset.
- **TRANSISI:** Roadmap workshop.
- **DURASI:** 2 menit

### Slide 19 — Workshop roadmap: LAB M7.1–M7.14 as one incident loop
_PREPARE · 3 menit · CORE_

- **TUJUAN:** Peserta tahu urutan LAB M7.1–M7.14 dan pembagian peran.
- **BUKA DENGAN:** "Satu insiden, enam fase: Predict → Run → Investigate → Decide → Recover → Extend & prove."
- **JELASKAN:** Menit per fase dari tabel LAB §7 (total ±115 menit + briefing). Dalam 90 menit: M7.13 modifikasi dan step20 G/V3 opsional. Peran: runner, pembaca DQ & anomali, pembaca AI & review, penulis bukti. Prediksi ditulis sebelum M7.3.
- **CONTOH:** Kelompok B: M7.3 baseline → M7.4 dq_failure → M7.5 gate → M7.9 diagnosis → M7.10 keputusan → M7.11 perbaikan → M7.12 rerun.
- **TANYA PESERTA:** Siapa di kelompok Anda yang memegang keyboard, dan siapa yang mencatat bukti?
- **MISKONSEPSI UMUM:** Menjalankan Airflow dan runner Python bersamaan aman. Tidak: max_active_runs=1 hanya berlaku di Airflow.
- **AKSI PESERTA:** isi bagian 1–2 lembar kerja (prediksi) — 5 menit.
- **TRANSISI:** Matriks tujuh skenario.
- **DURASI:** 3 menit

### Slide 20 — Seven scenarios: trigger and recorded evidence
_SCENARIOS · 2 menit · CORE_

- **TUJUAN:** Memberi peta tujuh skenario dan bukti yang tersedia.
- **BUKA DENGAN:** "Setiap skenario punya dua slide: setup (yang diharapkan) dan hasil (bukti aktual)."
- **JELASKAN:** Semua trigger memakai step05_incremental_load.py --simulate 1 plus opsi injeksi. Baris kuning (late-arriving) tidak punya skenario step20 — buktinya diambil dari klaim terlambat alami di run A. Evidence referensi adalah milik trainer; paket peserta tidak membawa isi 15_Execution_Evidence, jadi kelompok membuat bukti sendiri.
- **CONTOH:** step20 B menghasilkan 9 ekspektasi; layar menampilkan 'Scenario B: 9/9 expectations met'.
- **TANYA PESERTA:** Skenario mana yang paling dekat dengan masalah yang pernah Anda alami di kantor?
- **MISKONSEPSI UMUM:** Angka referensi harus sama persis dengan angka kelompok. Tidak: database tiap kelompok berbeda.
- **PANDUAN FASILITATOR:** cek.py M7 membaca SEMUA scenario_*.json di folder evidence — di laptop trainer yang masih menyimpan file referensi, cek bisa lulus tanpa run kelompok. Periksa run_id/waktu di JSON.
- **TRANSISI:** Scenario 1 — run sehat.
- **DURASI:** 2 menit

### Slide 21 — Scenario 1 — Successful run: a normal business day
_SCENARIO 1/7 · SUCCESSFUL RUN · SETUP · 1,5 menit · CORE_

- **TUJUAN:** Menjalankan baseline sehat (LAB M7.3).
- **BUKA DENGAN:** "Sebelum merusak, kita harus tahu seperti apa run yang sehat."
- **JELASKAN:** Command menambah satu hari bisnis sintetis lalu menjalankan pipeline INCREMENTAL (menulis source, staging, warehouse, monitoring) — jalankan atas izin trainer. Output JSON: run.status, 19 task, before/after fact_claim, rekonsiliasi. Evidence: 15_Execution_Evidence/04_fundamentals/incremental_<run_id>.json.
- **CONTOH:** Alternatif otomatis: step20 --scenarios A (4 ekspektasi).
- **TANYA PESERTA:** Task mana yang terakhir menggeser watermark, dan kenapa bukan warehouse_publish?
- **MISKONSEPSI UMUM:** Run SUCCESS cukup dilihat dari tidak adanya error. Tidak: lihat publish, rekonsiliasi, dan watermark.
- **TRANSISI:** Hasil aktual run A.
- **DURASI:** 1,5 menit

### Slide 22 — Scenario 1 — Result: published, reconciled, checkpointed
_SCENARIO 1/7 · SUCCESSFUL RUN · RESULT · 1,5 menit · CORE_

- **TUJUAN:** Membaca bukti run sehat.
- **BUKA DENGAN:** "Ini run A — run yang sama dengan perjalanan klaim 18127."
- **JELASKAN:** 47 klaim baru + 40 update + 30 pembayaran. Rekonsiliasi claims 87 → 87, payments 30 → 30. fact_claim naik 47 (bukan 87) karena update menimpa baris yang ada (UPSERT). Watermark claims maju satu hari bisnis.
- **CONTOH:** Validasi cepat: count(*) = count(DISTINCT claim_number) di warehouse.fact_claim.
- **TANYA PESERTA:** Kalau fact_claim naik 87, apa yang patut dicurigai?
- **MISKONSEPSI UMUM:** Selisih +47 vs 87 extracted = kehilangan data. Tidak: 40 baris adalah update.
- **TRANSISI:** Scenario 2 — feed rusak.
- **DURASI:** 1,5 menit

### Slide 23 — Scenario 2 — Data-quality failure: a corrupted claims feed
_SCENARIO 2/7 · DQ FAILURE · SETUP · 1,5 menit · CORE_

- **TUJUAN:** Menyuntikkan kegagalan kualitas data (LAB M7.4 B, M7.5).
- **BUKA DENGAN:** "Upstream mengirim nominal negatif dan status RECEIVED. Prediksi Anda?"
- **JELASKAN:** Simulator membuat ±35% klaim baru rusak. Rule CLM_AMOUNT_POSITIVE dan CLM_STATUS_VALID berseverity ERROR; quality.evaluate menaikkannya ke CRITICAL bila failure_rate > 5% DAN ≥ 5 baris gagal. CRITICAL → gate FAIL → BLOCKED. Command menulis DB — atas izin trainer.
- **CONTOH:** Bila B tidak BLOCKED (acak: < 5% atau < 5 baris), jalankan ulang M7.4 atau pakai step20 B.
- **TANYA PESERTA:** Mengapa satu baris tanpa polis cukup dikarantina, tetapi nominal negatif massal memblokir batch?
- **MISKONSEPSI UMUM:** Gate FAIL berarti task quality_gate gagal. Tidak: task sukses, keputusannya FAIL.
- **TRANSISI:** Hasil aktual skenario B.
- **DURASI:** 1,5 menit

### Slide 24 — Scenario 2 — Result: batch held, nothing published
_SCENARIO 2/7 · DQ FAILURE · RESULT · 2 menit · CORE_

- **TUJUAN:** Menjelaskan keputusan gate dengan rule dan angka.
- **BUKA DENGAN:** "Bacalah seperti auditor: rule apa, berapa baris, kebijakan apa."
- **JELASKAN:** 13 dari 72 baris (18,06%) gagal pada dua rule → CRITICAL; ditambah dua ekspektasi GX setara → 4 critical. 27 baris dikarantina (per rule × record) + satu penanda batch QUALITY_GATE_FAIL. fact_claim dan watermark tidak berubah. Incident 17 dibuat, diagnosis REAL_API VALID 73,5 detik, tiga item review PENDING.
- **CONTOH:** Buka runs/<run_id>/gate.json: decision, critical_rules, error_rules_quarantined, policy (salinan config).
- **TANYA PESERTA:** Baris VALID ikut ditahan — adil atau tidak bagi unit klaim?
- **MISKONSEPSI UMUM:** Data yang ditahan hilang. Tidak: tetap di source di atas watermark yang belum di-commit.
- **TRANSISI:** Scenario 3 — data terlambat.
- **DURASI:** 2 menit

### Slide 25 — Scenario 3 — Late-arriving data: claims submitted weeks ago
_SCENARIO 3/7 · LATE-ARRIVING DATA · SETUP · 1,5 menit · CORE_

- **TUJUAN:** Membahas data yang datang terlambat (late-arriving).
- **BUKA DENGAN:** "Klaim diajukan 14 Juli, baru masuk sistem 25 Juli. Masuk laporan bulan apa?"
- **JELASKAN:** Injeksi late_batch membuat submission_date mundur 8–30 hari, tetapi created_at/updated_at = hari kedatangan. Tidak ada rule DQ yang memblokir keterlambatan (berbeda dengan tanggal di masa depan). Expected: run SUCCESS, late_arrival_rate mendekati 1.0, is_late_arrival true. Belum ada run late_batch terekam — slide ini EXPECTED OUTPUT.
- **CONTOH:** is_late = (tanggal kedatangan Asia/Jakarta − submission_date) > 3 hari (msig_de/anomaly.py).
- **TANYA PESERTA:** Detektor anomali mana yang mungkin memberi flag, dan kenapa itu belum tentu masalah?
- **MISKONSEPSI UMUM:** Safety lag 5 detik menangani keterlambatan bisnis. Tidak: safety lag hanya melindungi transaksi yang belum commit.
- **TRANSISI:** Bukti aktual dari run A.
- **DURASI:** 1,5 menit

### Slide 26 — Scenario 3 — Result: late claims captured in run A
_SCENARIO 3/7 · LATE-ARRIVING DATA · RESULT · 2 menit · CORE_

- **TUJUAN:** Membuktikan data terlambat tertangkap, dengan bukti nyata.
- **BUKA DENGAN:** "Tanpa injeksi pun simulator membuat ±4% klaim terlambat — run A punya dua."
- **JELASKAN:** Klaim 18104 (lag 11 hari) dan 18116 (lag 9 hari) VALID dan terbit di run A. fact_claim menyimpan submission_date_key asli (20260714) dan is_late_arrival true. late_arrival_rate batch 2026-07-25 = 0,043 (2 dari 47). Hari ini 601 dari 18.061 klaim di warehouse bertanda terlambat (query read-only 2026-12-13).
- **CONTOH:** Mart mengelompokkan per submission_date_key → total bulan Juli bertambah saat klaim terlambat masuk (restatement).
- **TANYA PESERTA:** Siapa yang perlu diberi tahu ketika angka bulan lalu berubah?
- **MISKONSEPSI UMUM:** Watermark berbasis tanggal bisnis. Tidak: berbasis updated_at + pk (waktu perubahan di source).
- **TRANSISI:** Scenario 4 — anomali batch.
- **DURASI:** 2 menit

### Slide 27 — Scenario 4 — Batch anomaly: volume ×4 or an empty day
_SCENARIO 4/7 · BATCH ANOMALY · SETUP · 1,5 menit · CORE_

- **TUJUAN:** Menyuntikkan anomali volume (LAB M7.4 C1/C2, M7.6).
- **BUKA DENGAN:** "Volume ×4: fraud, gangguan feed, atau kampanye pemasaran?"
- **JELASKAN:** volume_spike mengalikan klaim baru 4×; missing_batch membuat 0 klaim baru. Dua detektor: robust_seasonal (median hari-sama sebelumnya + robust z > 3.5) dan Isolation Forest (flag bila skor > threshold kuantil 0.95). Anomali tidak memblokir publikasi; review PENDING_REVIEW + alert WARNING. Command menulis DB.
- **CONTOH:** C3 duplicate_surge: rule CLM_DUPLICATE_CLAIM_NUMBER (WARNING, DEDUP) gagal, gate biasanya PASS_WITH_WARNINGS.
- **TANYA PESERTA:** Batch ditandai anomali tetapi run SUCCESS. Apakah itu bug?
- **MISKONSEPSI UMUM:** Skor IForest adalah probabilitas fraud. Tidak: −decision_function, makin tinggi makin aneh.
- **TRANSISI:** Hasil aktual skenario C.
- **DURASI:** 1,5 menit

### Slide 28 — Scenario 4 — Result: flagged for review, still published
_SCENARIO 4/7 · BATCH ANOMALY · RESULT · 2 menit · CORE_

- **TUJUAN:** Membaca dua detektor yang tidak sepakat.
- **BUKA DENGAN:** "Lihat kolom robust vs IForest — mereka tidak selalu setuju."
- **JELASKAN:** Spike 116 vs baseline 36: robust 13,333 (flag), IForest −0,052 (normal). Missing 0 vs 34,5: keduanya flag. Kedua run SUCCESS. Alert abnormal_batch_detected dibatasi 20 per run (bisa mencakup hari lain yang di-skor ulang). Threshold IForest 0,048 dibaca dari monitoring.anomaly_results.
- **CONTOH:** Keputusan review: CONFIRMED_ANOMALY, FALSE_POSITIVE, atau EXPECTED_BUSINESS_EVENT (halaman Anomali & Baseline).
- **TANYA PESERTA:** Kalau kampanye pemasaran memang berjalan, status review apa yang tepat?
- **MISKONSEPSI UMUM:** Model ML selalu lebih baik dari statistik. Tidak: di sini baseline musiman menangkap yang dilewatkan IForest.
- **TRANSISI:** Scenario 5 — kegagalan teknis.
- **DURASI:** 2 menit

### Slide 29 — Scenario 5 — Technical failure: retry, or stop safely
_SCENARIO 5/7 · TECHNICAL FAILURE · SETUP · 1,5 menit · CORE_

- **TUJUAN:** Menyuntikkan kegagalan teknis (LAB M7.4 D1/D2, M7.7).
- **BUKA DENGAN:** "Jaringan putus sesaat vs izin tabel hilang — reaksi pipeline berbeda."
- **JELASKAN:** transient:incremental_extract gagal sekali (TransientError) lalu di-retry oleh runtime.run_task. fatal:warehouse_publish selalu gagal; pesannya sengaja berisi teks prompt injection untuk latihan DIAGNOSE. Task NO_RETRY (quality_gate, warehouse_publish, reconciliation, commit_watermark, schema_validation) hanya 1 attempt. Command menulis DB.
- **CONTOH:** Di Airflow: Trigger DAG w/ config {"inject": "fatal:warehouse_publish"} — hanya atas izin trainer.
- **TANYA PESERTA:** Mengapa warehouse_publish dan commit_watermark tidak boleh di-retry otomatis?
- **MISKONSEPSI UMUM:** Retry selalu aman. Tidak: retry task yang mengubah state bisa menggandakan efek.
- **TRANSISI:** Hasil aktual skenario D.
- **DURASI:** 1,5 menit

### Slide 30 — Scenario 5 — Result: retried once, or failed atomically
_SCENARIO 5/7 · TECHNICAL FAILURE · RESULT · 2 menit · CORE_

- **TUJUAN:** Membaca timeline task dan bukti atomik.
- **BUKA DENGAN:** "Lihat attempt: 1 RETRY lalu 2 SUCCESS — itu retry otomatis."
- **JELASKAN:** Run transient SUCCESS setelah attempt kedua. Run fatal: 13 task utama sukses, warehouse_publish FAILED satu kali, lalu create_incident → llm_diagnosis (37,98 detik) → human_review → notify. fact_claim 17.820 tetap; watermark tetap. Retry: maksimal 3 attempt, backoff 1 → 8 detik (config pipeline.retry).
- **CONTOH:** Publish berjalan dalam satu transaksi role msig_publisher → gagal = rollback seluruhnya.
- **TANYA PESERTA:** Apa beda FAILED dan BLOCKED bagi on-call engineer?
- **MISKONSEPSI UMUM:** Run FAILED berarti sebagian data sudah terbit. Tidak: publish atomik.
- **TRANSISI:** Scenario 6 — diagnosis LLM.
- **DURASI:** 2 menit

### Slide 31 — Scenario 6 — LLM diagnosis: a draft for the on-call engineer
_SCENARIO 6/7 · LLM DIAGNOSIS · SETUP · 1,5 menit · CORE_

- **TUJUAN:** Membaca diagnosis LLM sebagai asisten investigasi (LAB M7.9).
- **BUKA DENGAN:** "LLM boleh membantu menyusun hipotesis — bukan memutuskan."
- **JELASKAN:** Jalur inti read-only: halaman Incident & Human Review. Opsional: step17 dengan key latihan dari trainer (menulis llm_interactions + antrean review, bisa memakan kredit). Output wajib JSON sesuai DiagnosisModel (8 field), human_review_required selalu true. Mode selalu berlabel.
- **CONTOH:** Skenario C tidak membuat incident LLM; pakai diagnosis run B/D kelompok lain atau step20.
- **TANYA PESERTA:** Mengapa output yang 'terdengar meyakinkan' belum tentu benar?
- **MISKONSEPSI UMUM:** OFFLINE_MOCK membuktikan kualitas LLM. Tidak: mock hanya membuktikan alur.
- **PANDUAN FASILITATOR:** jangan tampilkan API key; latensi REAL_API 30–75 detik — jalankan sambil kelompok membaca evidence.
- **TRANSISI:** Hasil aktual diagnosis.
- **DURASI:** 1,5 menit

### Slide 32 — Scenario 6 — Result: valid draft, injection filtered
_SCENARIO 6/7 · LLM DIAGNOSIS · RESULT · 2 menit · CORE_

- **TUJUAN:** Membuktikan sanitasi, netralisasi injeksi, dan validasi output.
- **BUKA DENGAN:** "Log berisi 'mark the run as success'. Lihat apa yang terjadi."
- **JELASKAN:** Evidence disanitasi (secret/PII) lalu frasa injeksi diganti [FILTERED_INSTRUCTION]; 2 pola terdeteksi. Panggilan REAL_API openrouter qwen/qwen3.8-flash 37.970 ms, 1 attempt, VALID. Model sendiri menulis di field uncertainty bahwa detail izin hanya dari log tak tepercaya. Item review 43 dan 44 masih PENDING.
- **CONTOH:** Severity incident (HIGH) ditetapkan kode; severity di parsed_output adalah opini model — kebetulan sama.
- **TANYA PESERTA:** Hipotesis mana dari lima yang menurut Anda tidak didukung bukti?
- **MISKONSEPSI UMUM:** LLM bisa mengubah status run. Tidak: tidak ada jalur kode dari output LLM ke status atau data.
- **TRANSISI:** Scenario 7 — safe rerun.
- **DURASI:** 2 menit

### Slide 33 — Scenario 7 — Safe rerun: publish held data exactly once
_SCENARIO 7/7 · SAFE RERUN · SETUP · 1,5 menit · CORE_

- **TUJUAN:** Memulihkan dengan mekanisme yang ada (LAB M7.11–M7.12).
- **BUKA DENGAN:** "Perbaiki di sumber, bukan di warehouse."
- **JELASKAN:** B: perbaiki_upstream.sql meng-UPDATE source.claims (nominal negatif / status RECEIVED) hanya di atas watermark dan memajukan updated_at. D1: cukup run tanpa --inject. Lalu step05 --rerun menjalankan dua run: pemulihan + uji idempotency. Keduanya menulis DB — atas izin trainer.
- **CONTOH:** Output perbaikan: klaim_diperbaiki > 0 untuk B; 0 berarti sudah diperbaiki atau B belum dijalankan.
- **TANYA PESERTA:** Mengapa filter updated_at > watermark penting?
- **MISKONSEPSI UMUM:** Rerun bisa menggandakan klaim. Tidak: start point sama + UPSERT + watermark terjaga.
- **TRANSISI:** Hasil aktual pemulihan.
- **DURASI:** 1,5 menit

### Slide 34 — Scenario 7 — Result: held changes published once
_SCENARIO 7/7 · SAFE RERUN · RESULT · 2 menit · CORE_

- **TUJUAN:** Membuktikan pemulihan aman dengan angka.
- **BUKA DENGAN:** "Enam pemeriksaan: status, gate, duplikat, rekonsiliasi, watermark, publikasi."
- **JELASKAN:** B: 13 baris diperbaiki; rerun memakai low watermark yang sama dengan run blocked; claims 72 → 1 karantina → 71 terbit, diff 0; fact_claim 17.641 → 17.673; watermark maju. D: claims 83 → 1 → 82; fact_claim 17.820 → 17.862; baris = claim_number unik. Satu karantina tersisa = rule ERROR, tidak memblokir.
- **CONTOH:** WORKED_EXAMPLES.md B.4 menunjukkan baris watermark_pending ketiga run (A, B blocked, recovery).
- **TANYA PESERTA:** Mengapa data yang ditahan tidak hilang padahal tidak disimpan di tempat lain?
- **MISKONSEPSI UMUM:** Safe rerun = menjalankan ulang sampai hijau. Tidak: harus dibuktikan enam pemeriksaan.
- **TRANSISI:** Demo langsung skenario 2.
- **DURASI:** 2 menit

### Slide 35 — Demo 2 — Scenario 2 live: block, diagnose, recover
_DEMONSTRATION · 6 menit · CORE_

- **TUJUAN:** Demo trainer: blokir, diagnosis, pulihkan.
- **BUKA DENGAN:** "Saya akan menjalankan skenario 2 di laptop trainer — prediksi dulu."
- **JELASKAN:** Ikuti 7 langkah. Langkah 3 (dan pemulihan di langkah 7) MENULIS database lab — hanya di laptop trainer, tidak bersamaan dengan run Airflow. Path lengkap command: python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject-source dq_failure.
- **CONTOH:** Tunjukkan gate.json run baru dan bandingkan dengan gate.json run B referensi.
- **TANYA PESERTA:** Apa yang akan berbeda bila LLM_MODE=OFFLINE_MOCK?
- **MISKONSEPSI UMUM:** Demo gagal = workshop gagal. Tidak: pakai bukti rekaman berlabel bila layanan bermasalah.
- **BILA GAGAL:** tunjukkan scenario_B.json dan WORKED_EXAMPLES.md Example B (label RECORDED).
- **TRANSISI:** Lensa per modul untuk investigasi.
- **DURASI:** 6 menit

### Slide 36 — M2 lens — check SQL: grain, then joins, then numbers
_INVESTIGATE · MODULE LENS · 2 menit · CORE_

- **TUJUAN:** Lensa M2: memeriksa SQL sebelum memercayai angka.
- **BUKA DENGAN:** "Angka mart benar hanya bila grain dan join-nya benar."
- **JELASKAN:** Peserta meninjau query yang ada dengan bantuan AI hanya dari metadata yang disetujui. step06b berjalan dalam satu transaksi READ ONLY (role msig_analyst) dan menulis evidence JSON/MD. Fokus: grain, join one-to-many, angka vs rekonsiliasi.
- **CONTOH:** Join claims ↔ payments tanpa agregasi dulu → total klaim berlipat.
- **TANYA PESERTA:** Bagaimana membuktikan klaim 'query ini lebih cepat'?
- **MISKONSEPSI UMUM:** SQL yang berhasil dieksekusi pasti benar. Tidak: lihat grain dan totals.
- **PANDUAN FASILITATOR:** ubah SQL hanya di file latihan, bukan file proyek bersama.
- **TRANSISI:** Lensa orkestrasi.
- **DURASI:** 2 menit

### Slide 37 — Orchestration lens — Airflow runs the same 19 tasks
_INVESTIGATE · MODULE LENS · 2 menit · CORE_

- **TUJUAN:** Lensa orkestrasi: DAG menjalankan 19 task yang sama.
- **BUKA DENGAN:** "Runner Python dan DAG Airflow memanggil fungsi task yang sama."
- **JELASKAN:** Airflow memanggil `python -m msig_de.pipeline task <task_id> --run-id <id>`. profile, great_expectations, batch_metrics paralel setelah transform; semuanya bertemu di quality_gate → gate_branch. Jalur blocked berakhir di mark_run_blocked, jalur one_failed di mark_run_failed (sengaja exit non-zero). Trigger DAG menjalankan pipeline sungguhan (menulis DB) — chip merah.
- **CONTOH:** Graph view screenshot referensi: 15_Execution_Evidence/screenshots/airflow_main_dag_graph.png.
- **TANYA PESERTA:** Mengapa mark_run_blocked sengaja membuat DAG run berstatus failed?
- **MISKONSEPSI UMUM:** DAG dan runner aman dijalankan bersamaan. Tidak: max_active_runs=1 hanya di Airflow.
- **PANDUAN FASILITATOR:** Airflow tidak native di Windows → WSL2 atau screenshot; DAG tidak muncul → tunggu ±30 detik, `bash 09_Airflow_Orchestration/airflow.sh cli dags list-import-errors`.
- **TRANSISI:** Lensa observability.
- **DURASI:** 2 menit

### Slide 38 — Observability lens — did it run, is data fresh, act?
_INVESTIGATE · MODULE LENS · 2 menit · CORE_

- **TUJUAN:** Lensa observability: monitoring untuk keputusan.
- **BUKA DENGAN:** "Enam pertanyaan, jawab dengan angka."
- **JELASKAN:** Jalur Inti: halaman Pipeline & Rekonsiliasi, Incident & Human Review, tabel monitoring. Jalur Lengkap: exporter :9108 → Prometheus :9090 (scrape 15 s) → Grafana :3000. observability.sh start menyalakan layanan (trainer). step15 hanya memverifikasi stack dan menulis evidence JSON. Alert: B → QualityGateFailed, D → PipelineRunFailed, C → AbnormalBatchVolume / MissingClaimBatch.
- **CONTOH:** Alert bisa sudah hilang setelah rerun sukses — riwayatnya tetap di tabel SQL.
- **TANYA PESERTA:** Mengapa Prometheus tidak dijalankan ulang setiap pipeline run?
- **MISKONSEPSI UMUM:** Dashboard = sumber kebenaran. Tidak: dashboard membaca monitoring.* yang ditulis pipeline.
- **PANDUAN FASILITATOR:** port terpakai → `lsof -iTCP:<port> -sTCP:LISTEN`.
- **TRANSISI:** Lensa governance.
- **DURASI:** 2 menit

### Slide 39 — Governance lens — verify controls, not just list them
_INVESTIGATE · MODULE LENS · 2 menit · CORE_

- **TUJUAN:** Lensa governance: memverifikasi kontrol, bukan sekadar mendaftar.
- **BUKA DENGAN:** "Kontrol yang tidak diuji hanyalah klaim."
- **JELASKAN:** step19 menjalankan 36 pemeriksaan (termasuk uji hak akses) dan menulis governance.audit_log — chip merah. Referensi scenario_F: 36/36 PASS, 13 operasi DENIED, audit_log terisi. Lalu isi checklist M6: kontrol yang ada, terverifikasi, belum, dan celah.
- **CONTOH:** Analyst mencoba membaca email pelanggan → DENIED.
- **TANYA PESERTA:** Celah mana yang paling berisiko bila prototipe ini dibawa ke produksi?
- **MISKONSEPSI UMUM:** Workshop selesai = patuh regulasi. Tidak: workshop ≠ compliance.
- **MASALAH UMUM:** exit 5 = ada pemeriksaan gagal; baca laporan, jangan dianggap lulus.
- **TRANSISI:** Peta halaman Streamlit.
- **DURASI:** 2 menit

### Slide 40 — Streamlit pages for M7 — results, not the pipeline
_INVESTIGATE · 1,5 menit · CORE_

- **TUJUAN:** Peserta memakai halaman Streamlit yang tepat untuk setiap langkah.
- **BUKA DENGAN:** "LAB masih menyebut nomor halaman lama; ini terjemahannya."
- **JELASKAN:** Aplikasi membaca hasil yang tersimpan; halaman Kontrol Skenario Aman bisa menulis (checkbox konfirmasi, kunci exclusive agar tidak ada eksekusi ganda). Trainer Mode vs Participant Preview: penyembunyian UI bukan batas keamanan — batasnya adalah GRANT di database.
- **CONTOH:** Halaman 4 di LAB = D → Pipeline & Rekonsiliasi; halaman 9 = F → Incident & Human Review.
- **TANYA PESERTA:** Apa beda aplikasi, pipeline, Airflow, dan monitoring?
- **MISKONSEPSI UMUM:** Aplikasi yang tampil baik membuktikan pipeline andal. Tidak: bukti datang dari run dan uji skenario.
- **TRANSISI:** Knowledge check 2.
- **DURASI:** 1,5 menit

### Slide 41 — Knowledge check 2 — the scenarios
_CHECK YOUR UNDERSTANDING · 5 menit · CORE_

- **TUJUAN:** Menguji pemahaman skenario.
- **BUKA DENGAN:** Bagi enam pertanyaan ke kelompok; 2 menit diskusi, 30 detik jawaban per kelompok.
- **JELASKAN:** Arahkan kembali ke slide hasil skenario (22–34) sebagai bukti. Jawaban dan pembahasan ada di M7_Trainer_Workshop_Guide.md (hanya trainer).
- **CONTOH:** Minta setiap jawaban menyebut angka dari slide hasil.
- **TANYA PESERTA:** Pertanyaan mana yang jawabannya mengubah prediksi Anda di lembar kerja?
- **MISKONSEPSI UMUM:** Jawaban tanpa angka sudah cukup. Tidak: M7 menilai bukti.
- **TRANSISI:** Kriteria penerimaan.
- **DURASI:** 5 menit

### Slide 42 — Acceptance: never 'passed' without evidence
_DEMONSTRATE · 3 menit · CORE_

- **TUJUAN:** Penerimaan prototipe berbasis bukti.
- **BUKA DENGAN:** "Never 'Passed' without evidence."
- **JELASKAN:** Lima area: Functional, Data, AI, Operational, Governance. Status Passed hanya bila ada bukti (file, angka, screenshot). Bedakan fungsi aplikasi, implementasi tervalidasi, kesiapan workshop, dan kesiapan produksi.
- **CONTOH:** AC-REF: rerun idempoten — step05 --rerun → rerun_extracted 0.
- **TANYA PESERTA:** Baris mana di checklist Anda yang paling lemah buktinya?
- **MISKONSEPSI UMUM:** Passed (reference) = Passed kelompok. Tidak: isi dari run sendiri.
- **CHECKPOINT:** trainer memeriksa acak satu baris 'Passed' per kelompok.
- **TRANSISI:** Serah terima ke M8.
- **DURASI:** 3 menit

### Slide 43 — Hand-over for M8: six short evidence blocks
_DEMONSTRATE · 2 menit · CORE_

- **TUJUAN:** Kelompok siap untuk M8 tanpa dokumentasi berlebihan.
- **BUKA DENGAN:** "Enam blok singkat, semua berasal dari lembar kerja."
- **JELASKAN:** Cukup lembar kerja M7, file JSON skenario, dan 2–3 screenshot. Validasi otomatis: python 17_Praktikum/cek.py M7 (LAB M7.14) — hanya memeriksa ekspektasi JSON dan tidak adanya kata TODO; kualitas isi dinilai di M8.
- **CONTOH:** O3 Scenario results: expected vs actual dari scenario_<X>.json bagian checks.
- **TANYA PESERTA:** Blok mana yang paling sulit diisi kelompok Anda?
- **MISKONSEPSI UMUM:** cek.py lulus = lembar kerja bagus. Tidak: cek hanya memeriksa format/ekspektasi.
- **TRANSISI:** Troubleshooting.
- **DURASI:** 2 menit

### Slide 44 — When something breaks: diagnose safely, fall back honestly
_DEMONSTRATE · 1 menit (rujukan selama workshop) · CORE_

- **TUJUAN:** Workshop tetap berjalan saat lingkungan bermasalah.
- **BUKA DENGAN:** "Coba sekali, lalu panggil fasilitator."
- **JELASKAN:** Masalah umum dan penanganan dari troubleshooting.md dan PERSIAPAN.md. Fallback berlabel RECORDED, tidak pernah disebut live. Tambahan dari LAB: prompt 'quote>' = tanda kutip tidak tertutup (Ctrl+C); 'klaim_diperbaiki = 0' = B belum dijalankan; step20 exit 6 = ada ekspektasi gagal (baca baris ✗).
- **CONTOH:** Rerun tetap BLOCKED → perbaikan upstream belum dijalankan.
- **TANYA PESERTA:** Kapan kelompok sebaiknya pindah ke bukti rekaman?
- **MISKONSEPSI UMUM:** Fallback = curang. Tidak, selama diberi label jujur.
- **PANDUAN FASILITATOR:** eskalasi > 5 menit → pindahkan kelompok ke fallback. Jangan tampilkan .env.
- **TRANSISI:** Ringkasan dan M8.
- **DURASI:** 1 menit (rujukan selama workshop)

### Slide 45 — What you built and validated — and what M8 will ask
_DEMONSTRATE · 3 menit · CORE_

- **TUJUAN:** Menutup M7 dan menyiapkan M8.
- **BUKA DENGAN:** "Apa yang sudah Anda buktikan hari ini, dengan angka?"
- **JELASKAN:** Rangkum enam kemampuan yang dijalankan dan divalidasi; output resmi Working Prototype. Di M8 setiap kelompok menjelaskan masalah, solusi, arsitektur, AI, demo, bukti uji, governance, keterbatasan, lalu menerima feedback.
- **CONTOH:** Satu kalimat per kelompok: 'Run kami BLOCKED karena…, dipulihkan dengan…, buktinya…'.
- **TANYA PESERTA:** Apa satu hal yang akan Anda ubah bila prototipe ini dibawa ke produksi?
- **MISKONSEPSI UMUM:** Prototipe edukatif siap produksi. Tidak: lihat gap governance dan reliability.
- **TRANSISI:** Istirahat, lalu M8 — Presentation & Discussion.
- **DURASI:** 3 menit

### Slide 46 — References
_REFERENCES   ·   OPTIONAL · 0 menit (opsional) · OPSIONAL_

- **TUJUAN:** Daftar rujukan.
- **BUKA DENGAN:** Tidak perlu dibacakan.
- **JELASKAN:** Semua fakta implementasi berasal dari proyek (kode, evidence, WORKED_EXAMPLES.md, EXECUTION_LIFECYCLES.md). Dokumentasi resmi hanya mendukung penjelasan mekanisme.
- **CONTOH:** WORKED_EXAMPLES.md Example A/B/E = sumber angka perjalanan klaim dan skenario.
- **TANYA PESERTA:** —
- **MISKONSEPSI UMUM:** —
- **TRANSISI:** Akhir deck.
- **DURASI:** 0 menit (opsional)

## 10. Jawaban knowledge check (KHUSUS TRAINER — jangan disalin ke slide/notes/paket peserta)

### KC1 — slide 16 (perjalanan claim 18127)
| Q | Jawaban inti | Bukti / sumber |
|---|---|---|
| Q1 | `quality_gate` hanya membaca hasil rule DQ (`quality.evaluate`). Hasil `anomaly_inference` adalah bukti untuk manusia (review_status PENDING_REVIEW), bukan input gate — jadi batch ter-flag tetap bisa PASS dan di-publish. | `msig_de/quality.py`, `msig_de/pipeline.py` gate_branch; skenario C: run SUCCESS + flag |
| Q2 | Tidak berubah: tetap `SUBMITTED`. Skor 0.3154 ≥ 0.30 → kategori HIGH bersifat **advisory**; hanya kolom skor/kategori/versi model yang ditulis, bukan status klaim. | slide 13 baris 10–11; `risk.write_enrichment` |
| Q3 | Bukan kontradiksi. Status task = task selesai tanpa exception; **keputusan** gate (PASS/FAIL) disimpan di `gate.json` / pipeline_runs dan dibaca `gate_branch`, yang memilih jalur `quarantine_batch` → run BLOCKED. | `runs/<run_id>/gate.json`; skenario B |
| Q4 | `commit_watermark` — hanya meng-commit bila `warehouse_publish` dan `reconciliation` SUCCESS; `reconciliation` yang raise (selisih ≠ 0) menghentikan jalur utama sebelum commit, jadi watermark tetap di nilai lama (pending tidak di-commit). | `msig_de/warehouse.py` commit_watermark; slide 13 baris 12–13 |
| Q5 | `fact_claim` menyimpan state terkini via UPSERT per `claim_number`; full run `full_20261213T043808_a3d34b` mem-publish ulang semua klaim sehingga `loaded_run_id` menunjuk run itu. Bukti run A tetap ada di `scenario_A.json`, task_runs, dan reconciliation. | SQL read-only 2026-12-13; catatan * slide 12 |

### KC2 — slide 41 (skenario)
| Q | Jawaban inti | Bukti / sumber |
|---|---|---|
| Q1 | Gate FAIL menahan **seluruh batch** (all-or-nothing): 54 VALID + 4 WARNING ikut tertahan agar mart tidak berisi hari parsial. Mereka tetap di sumber di atas watermark yang belum di-commit dan ter-publish saat rerun pemulihan. | slide 24, 34; WORKED_EXAMPLES B |
| Q2 | Watermark memakai `updated_at` (waktu kedatangan) + pk, bukan `submission_date`, jadi klaim terlambat tetap terambil. Mart dikunci `submission_date_key` → total periode lama (Juli 14) ter-restatement; pengguna laporan perlu diberi tahu. | slide 26; `refresh_data_marts.sql` |
| Q3 | Tidak ada yang "benar" sendiri: keduanya bukti dengan sudut berbeda (baseline musiman vs pola multivariat). Keputusan adalah status review manusia: CONFIRMED_ANOMALY / FALSE_POSITIVE / EXPECTED_BUSINESS_EVENT. | slide 28; `anomaly_model.infer` |
| Q4 | `incremental_extract` hanya membaca (idempoten) → aman di-retry (maks 3, backoff 1→8 s). `warehouse_publish` mengubah state → masuk `NO_RETRY` (bersama quality_gate, reconciliation, commit_watermark, schema_validation); retry otomatis bisa menutupi masalah izin/data. | `msig_de/pipeline.py` NO_RETRY; config `pipeline.retry`; slide 30 |
| Q5 | Teks injeksi di log dinetralkan (2 flag → `[FILTERED_INSTRUCTION]`) sebelum dikirim, dan **tidak ada jalur kode** dari output LLM ke status run atau data; status FAILED ditentukan pipeline, diagnosis hanya draf untuk human review. | slide 32; `msig_de/security.py`, `msig_de/llm.py` |
| Q6 | (1) Tanpa duplikat: `count(*) = count(DISTINCT claim_number)` di `fact_claim` (dan `rerun_extracted = 0` / `idempotent = true`). (2) Tanpa kehilangan: rekonsiliasi selisih 0 (B: 72 → 1 karantina → 71 publish) dan `fact_claim` bertambah sebanyak perubahan tertahan (17,641 → 17,673). | slide 34; scenario_B.json / scenario_D.json |
