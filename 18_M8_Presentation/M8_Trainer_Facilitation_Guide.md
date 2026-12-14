# M8 — Presentation & Discussion · Panduan Fasilitasi Trainer (TRAINER ONLY)

> **Trainer only.** File ini berisi arah jawaban pertanyaan diskusi dan tidak ikut paket peserta
> (`17_Praktikum/buat_paket_peserta.py` mengecualikan `*Trainer*`). Speaker notes di deck **ikut** paket peserta,
> karena itu notes hanya berisi pertanyaan; jawabannya ada di §6 dokumen ini dan di
> `M8_Technical_Discussion_Question_Bank.md`.

**Sesi**
- Day 2 · M8 · 14.45–16.15 (90 menit)
- Applied AI Enterprise Training Program — AI for Data Engineering · MSIG Life × MAXY Academy

**Silabus dan output**
- Silabus resmi: *Share results and receive feedback*.
- Output resmi: **Final Presentation**.

**Batas sesi:** Wrap-up & Next Steps (16.15–17.00) adalah sesi terpisah. Jangan dipakai untuk M8.

**File yang dipakai**
- Deck trainer: `M8_Presentation_and_Discussion_MSIG.pptx` (23 slide). Speaker notes-nya sama dengan §10 dokumen ini.
- Template kelompok: `M8_Participant_Final_Presentation_Template.pptx` (13 slide: 2 slide panduan + 11 slide
  untuk 12 bagian presentasi; bagian 10 dan 11 berbagi satu slide).
- Scorecard: `M8_Participant_Evaluation_Scorecard.xlsx` (kategori dan bobot identik dengan rubrik; diperiksa otomatis
  oleh `build/build_M8.py`).
- Versi Bahasa Indonesia: `M8_Presentation_and_Discussion_MSIG_ID.pptx` (23 slide) dan
  `M8_Participant_Final_Presentation_Template_ID.pptx` (13 slide). Layout dan notes sama; teks slide diterjemahkan dari
  `build/id_translations.json` dan `build/id_translations_template.json`. Nama file, command, run_id, dan label chip
  evidence (ACTUAL EVIDENCE, dst.) sengaja tidak diterjemahkan.
- Kedua deck dibangun ulang dari baseline dengan `python3 18_M8_Presentation/build/build_M8.py`. Jangan mengedit
  `.pptx` secara manual; ubah skrip build lalu jalankan ulang.

> **Prinsip:** *Do not only show what you built. Explain why you built it, demonstrate how it works, prove what has
> been validated, and identify what must improve.*
>
> **Peringatan:**
> - Angka referensi trainer (39/39 ekspektasi skenario, 107 tes lulus pada full suite 3 Des 2026, praktikum 89/89
>   pada paket bersih macOS) **bukan** pencapaian peserta.
> - Jangan menampilkan `.env`, kredensial, data sensitif, atau folder `kunci/`.

## 1. Tujuan sesi

Peserta mampu (sama dengan LAB M8 §2 dan slide 2):
- menyusun cerita teknis dari masalah bisnis sampai rencana produksi;
- mendukung setiap klaim dengan run_id, file evidence, atau angka;
- memisahkan dengan jujur yang sudah diimplementasikan dari yang masih usulan;
- menjelaskan peran AI, batasnya, dan satu contoh AI yang keliru;
- menjawab pertanyaan teknis dan menindaklanjuti feedback.

## 2. Persiapan trainer (sebelum 14.45)

1. Pastikan setiap kelompok punya lembar kerja M7 (`17_Praktikum/M7_Workshop/latihan/m7_lembar_kerja_kelompok.md`),
   kerangka M8 (`17_Praktikum/M8_Presentasi/latihan/m8_kerangka_presentasi.md`) dan bukti skenario
   (`15_Execution_Evidence/11_scenarios/scenario_<X>.json`). Status cepat: `python 17_Praktikum/cek.py semua`
   (read-only).
2. **Pilih satu rubrik** dan umumkan di slide 14:
   - **A — rubrik usulan 8 kategori E1–E8** (deck slide 13 + scorecard Excel); atau
   - **B — rubrik 6 kriteria di `17_Praktikum/M8_Presentasi/LAB.md` M8.5** (bobot 15/25/20/20/10/10).

   Pemetaan kedua rubrik ada di slide 14 dan `M8_Technical_Assessment_Rubric.md` §6. Pengurang nilai LAB M8.5
   berlaku di kedua rubrik.
3. Konfirmasi ke MAXY apakah target ≥ 4,0 dari 5 berlaku. Target ini tidak ditemukan di materi proyek; sel
   `Weights!C16` bisa diubah.
4. Buka scorecard, isi ID kelompok, dan biarkan semua skor kosong.
5. Siapkan cadangan bukti untuk demo: `15_Execution_Evidence/screenshots/` dan `15_Execution_Evidence/12_application/screenshots/`.

## 3. Jadwal 90 menit

| Waktu | Kegiatan | Slide |
|---|---|---|
| 14.45–14.55 | Briefing, struktur presentasi & kriteria (10) | 1–14 (slide 5–6, 8, 10–11 boleh tetap tampil saat kelompok bersiap) |
| 14.55–15.35 | Presentasi & demo kelompok (40) | template kelompok |
| 15.35–15.55 | Pertanyaan teknis (20) | 15–16 |
| 15.55–16.10 | Evaluasi, feedback & jarak ke produksi (15) | 17–21 |
| 16.10–16.15 | Penutup & transisi (5) | 22 (23 = referensi opsional) |

**Opsi jadwal per jumlah kelompok** (blok presentasi + diskusi memakai 40 + 20 menit):

| Kelompok | Presentasi | Diskusi | Catatan |
|---|---|---|---|
| 4 | 10 mnt | 5 mnt | struktur 12 bagian penuh (LAB M8.4: 10 + 5) |
| 5–6 | 7 mnt | 3–5 mnt | LAB M8.4: 5–6 kelompok 7 + 3–5; gabungkan bagian 3+4 dan 7+8 |
| 7+ | lightning 5 mnt | demo terpilih (2–3 kelompok) | LAB M8.4: fokus bagian kerangka 1, 3, 13, 17; semua kelompok tetap tampil |

## 4. Instruksi presentasi kelompok (12 bagian)

Struktur wajib (slide 5–6; template kelompok satu slide per bagian):

| # | Bagian | Bukti minimal | Kerangka § |
|---|---|---|---|
| 1 | Business problem | M7 worksheet §1–2 (prediksi = EXPECTED OUTPUT) | §1–2 |
| 2 | Architecture | `m1_arsitektur.md`; label IMPLEMENTED / CONCEPTUAL / MOCK | §3 |
| 3 | Data flow | rekonsiliasi + watermark untuk satu run_id | §4–5 |
| 4 | Technical implementation | command, file, modifikasi M7.13 + bukti | §5, M7 §13 |
| 5 | Data quality | blok `gate` di `scenario_<X>.json` | §7 |
| 6 | AI integration | `cek.py M2`; `llm.mode`, `llm_diagnosis` | §6, §8, §11 |
| 7 | Monitoring | Grafana / Prometheus atau `task_runs` | §9–10 |
| 8 | Governance | `cek.py M6`; checklist M6; satu celah jujur | §12 |
| 9 | Execution evidence | `checks` di `scenario_<X>.json`; normal + gagal | §13–14 |
| 10 | Challenges | error / check gagal | §15 |
| 11 | Lessons learned | terkait tantangan | §15 |
| 12 | Production recommendations | Gap Analysis Part B; `known_limitations.md` §10–11 | §16–17 |

Aturan yang diumumkan (slide 10, 11, 14):
- Setiap angka diberi label ACTUAL EVIDENCE, EXPECTED OUTPUT, SIMULATED RESULT, atau ILLUSTRATIVE EXAMPLE dan
  dikutip dengan run_id + path file di footer slide.
- Komponen diberi label IMPLEMENTED & RUN, CONCEPTUAL ONLY, atau MOCK. Mode LLM wajib disebut.
- Satu skenario kegagalan wajib ditampilkan.
- Item PROPOSED ENHANCEMENT / PRODUCTION RECOMMENDATION (`known_limitations.md` §1) tidak boleh disajikan sebagai fitur.

## 5. Panduan demonstrasi

**Urutan demo:** skenario → perilaku yang diharapkan → input → jalankan/tunjukkan → output → makna → bukti → keterbatasan.

**Demo live hanya read-only** (LAB M8: "Semua exercise M8 tidak menulis ke database"). Resep tujuh langkah ada di slide 8:
1. VS CODE — buka `15_Execution_Evidence/11_scenarios/scenario_<X>.json`.
2. VS CODE — baca `checks[]` (expectation · passed · actual) dan run_id pada blok run.
3. TERMINAL — dari root proyek: `python 17_Praktikum/cek.py M7`.
4. STREAMLIT UI — H. Execution History & Evidence → *Run ID Traceability*, pilih run_id.
5. DATABASE CLIENT — `SELECT count(*), count(DISTINCT claim_number) FROM warehouse.fact_claim;`
6. Tafsirkan: "9/9" = skenario yang diuji berperilaku sesuai kebijakan, bukan "semua feed aman".
7. Cantumkan run_id + file di footer slide (Part 9).

Menjalankan ulang `step20_run_end_to_end.py` saat sesi **menulis** ke database (simulasi, injeksi, UPDATE
`source.claims` untuk B) dan, dengan LLM REAL_API, memakan waktu lama (skenario B tercatat 75,0 detik di
`scenario_summary.md`; latensi REAL_API 37–135 detik per diagnosis, `known_limitations.md` LL-3). Lakukan hanya bila
trainer mengizinkan dan DB kelompok memang boleh diubah.

| Langkah | Komponen | Bukti di proyek | Status referensi |
|---|---|---|---|
| Data sintetis | generator V1/V2/V3 | `02_Synthetic_Data/output/*/manifest.json` | SIMULATION (SD-1) |
| Eksekusi pipeline | `step20_run_end_to_end.py --scenarios <X>` | `scenario_<X>.json` | referensi 39/39 |
| Hasil DQ | gate, quarantine | `monitoring.dq_results`; Streamlit F → *Profiling & Data Quality* | EXECUTION VERIFIED |
| Hasil AI | anomali, skor risiko, diagnosis LLM | Streamlit F → *Anomali & Baseline*, D → *Klaim Ter-enrich AI*, F → *Incident & Human Review*; `governance.llm_interactions` | REAL_API hanya via OpenRouter (LL-2); mock berlabel |
| Monitoring | Grafana 5 dashboard, Prometheus alert rules | `15_Execution_Evidence/screenshots/` | alert hanya di UI (IN-1) |
| Aplikasi | Streamlit | `12_Application/README.md` | aksi tulis dari UI NOT TESTED (ME-8) |
| Governance | 36 pemeriksaan | `10_AI_Governance_Security/outputs/governance_check_report.json` | 36/36 |

### Rencana cadangan (kontingensi)

| Masalah | Tindakan | Catatan penilaian |
|---|---|---|
| Laptop/DB kelompok bermasalah | tampilkan `scenario_<X>.json`, screenshot, atau log | label **RECORDED** |
| API LLM tidak tersedia | sebut "OFFLINE_MOCK (rules-v1) — SIMULATED RESULT" atau "not run" | jangan dipenalti; jangan beri kredit REAL_API |
| Airflow tidak jalan (Windows) | runner Python atau screenshot DAG | catat status eksekusi |
| Waktu habis | hentikan di batas; lanjutkan di blok diskusi | komunikasi waktu masuk E8 |

## 6. Pertanyaan diskusi — arah jawaban (TRAINER ONLY)

Pertanyaan di slide 15–16 terlihat peserta; arah jawaban hanya di sini dan di
`M8_Technical_Discussion_Question_Bank.md`. Pilih 2–3 pertanyaan per kelompok, selalu tindak lanjuti dengan
"tunjukkan buktinya". Bila kelompok tidak tahu, lempar ke kelompok lain atau jadikan rekomendasi — bukan penalti berat.

### Slide 15 — data, SQL, quality, AI

| Q | Pertanyaan | Arah jawaban (bukti proyek) |
|---|---|---|
| 1 | Bagaimana tahu rerun tidak menggandakan data? | Rerun mengekstrak 0 baris baru; `fact_claim` = jumlah `claim_number` unik (skenario A: 17.641 = 17.641); rekonsiliasi PASS, difference 0; watermark hanya di-commit setelah publish + reconciliation SUCCESS. |
| 2 | Mengapa watermark di-commit setelah reconciliation? | Bila di-commit setelah extract lalu publish/rekonsiliasi gagal, run berikutnya melompati baris yang ditahan → data hilang. Bukti: skenario B dan D — watermark tidak berubah saat BLOCKED/FAILED (`checks`: "watermark NOT committed"). |
| 3 | Verifikasi grain & join SQL AI? | Nyatakan grain ("satu baris per klaim"), cek `COUNT(*)` vs `COUNT(DISTINCT key)`, bandingkan dengan rekonsiliasi, cek per grup (Streamlit E → *M2 AI-SQL Validation*) karena `cek_m2` hanya membandingkan grand total (SQ-1). Join one-to-many yang diagregasi salah menggandakan nilai. |
| 4 | Batch anomali tetap dipublikasi — benar? | Flag anomali tidak memengaruhi gate (AD-3); hanya alert WARNING + item `PENDING_REVIEW`. Lonjakan bisa nyata. Skenario C: run SUCCESS; robust seasonal menandai (13,333), IF tidak (−0,052) (AD-4). |
| 5 | Skor IF negatif artinya? | Skor = `-decision_function`; makin tinggi makin anomali; bukan probabilitas. Threshold = kuantil 0,95 skor training (0,0475 pada model aktif, AD-1). Negatif = di bawah threshold → tidak ditandai. |
| 6 | Saran LLM yang ditolak? Mode apa? | Output LLM advisory; `human_review_required` dipaksa true. Diagnosis REAL_API skenario B memuat kekeliruan (LL-4) — contoh "AI bisa salah". Mode: REAL_API (OpenRouter qwen/qwen3.8-flash) atau OFFLINE_MOCK (rules-v1, bukan LLM). |

### Slide 16 — operasi, governance, produksi

| Q | Pertanyaan | Arah jawaban (bukti proyek) |
|---|---|---|
| 1 | Task mana di-retry, mana menghentikan run? | Task NO_RETRY: `quality_gate`, `warehouse_publish`, `reconciliation`, `commit_watermark`, `schema_validation`; lainnya retry (maks 3 attempt, `pipeline.retry`). Skenario D: transient → RETRY lalu SUCCESS; fatal publish → FAILED + incident. Lihat attempt di *Run ID Traceability*. |
| 2 | Apa yang tidak boleh masuk prompt LLM? | Kredensial, NIK, email, telepon, alamat, diagnosis, rekening. Dicegah di kode: `sanitize_text`, deteksi injection berbasis regex (LL-5), batas ukuran, wrapper `<untrusted_log>`, metadata yang disetujui saja. Instruksi prompt saja bukan kontrol. Residual: nama kolom RESTRICTED masih terlihat (SE-3). |
| 3 | Kontrol governance tersulit? | Terbuka; nilai alasannya. Contoh kuat: login per service + secret manager (SE-5, SE-9), RLS, kapasitas human review (21 incident `IN_REVIEW`, LL-7). |
| 4 | Data 100× / near-real-time? | Extract belum di-chunk (SC-1), refresh mart penuh (SC-2) → chunking, partisi, mart inkremental, worker terdistribusi. Near-real-time: CDC/streaming nyata (di proyek hanya LOCAL_LOG, IN-2); LLM di luar jalur sinkron (37–135 detik). |
| 5 | Sebelum Cloud Composer? | Adaptasi DAG: secrets backend, path, dependency, IAM; failure path untuk DAG 01–03 (IN-8). Composer tidak diprovisi (IN-10, PROPOSED). |
| 6 | Komponen yang butuh HA dulu? | Warehouse DB, orkestrator + metadata DB Airflow, monitoring/alerting. LLM advisory → bukan jalur kritis. Streamlit tidak dimaksudkan untuk produksi. |

### Pertanyaan pemantik di slide lain (arah jawaban)

| Slide | Pertanyaan | Arah jawaban |
|---|---|---|
| 8 | Bila count ≠ count distinct? | Ada duplikat `claim_number` di warehouse → laporan menghitung ganda; rerun tidak idempoten. |
| 9 | Bagian mana bisa tanpa AI? | Aturan deterministik sudah menangkap masalah (klaim negatif → rule CRITICAL), data/label sedikit, keputusan harus dapat dijelaskan penuh, latensi LLM tidak dapat diterima. Baseline statistik mengalahkan IF (MP-4). |
| 10 | Prediksi M7 §2 termasuk kategori? | EXPECTED OUTPUT. |
| 12 | Bukti rerun tidak menggandakan data? | Lihat slide 15 Q1. |
| 14 | Tidak punya API key LLM? | Tulis "LLM mode: OFFLINE_MOCK (rules-v1) — SIMULATED RESULT" atau "not run"; tidak dipenalti, tanpa kredit eksekusi REAL_API. |
| 18 | Komponen SIMULATION di arsitektur? | LOCAL_LOG (pengganti Kafka), OFFLINE_MOCK (pengganti LLM), data sintetis + `simulation_clock`. |
| 20 | Siapa menyetujui baris LLM? | Privacy/compliance, vendor management, data owner, security (lihat Gap Analysis Part A, baris GenAI). |
| 21 | Di mana TIDAK memakai AI? | Keputusan yang butuh kepastian penuh, aturan bisnis jelas, data tidak tersedia atau tidak boleh dipakai. |

## 7. Proses penilaian

**Urutan penilaian per kelompok:**
1. Pahami pendekatan kelompok.
2. Bandingkan dengan kebutuhan (12 bagian, bukti minimal di §4).
3. Periksa bukti eksekusi (run_id, file, label LIVE/RECORDED).
4. Catat kekuatan dan celah.
5. Nilai penalarannya.
6. Isi skor 1–5 per kategori beserta buktinya.

**Hal yang perlu dijaga:**
- Catat pemahaman (kolom "Understanding demonstrated") **terpisah** dari status eksekusi.
- Terapkan pengurang LAB M8.5: klaim komponen konseptual sebagai berjalan; tidak menyebut mode LLM; angka LAB/kunci
  disajikan sebagai hasil sendiri.
- Jangan memberi skor tinggi karena tampilan aplikasi referensi; kode referensi yang tidak diubah atau dijalankan
  kelompok bukan kontribusi kelompok.
- Skor akhir dihitung otomatis: Σ(skor × bobot).

## 8. Proses feedback

- Empat bagian: kekuatan → celah teramati → rekomendasi → prioritas (Critical/High/Medium/Low).
- Klasifikasikan setiap poin: cacat terkonfirmasi, risiko potensial, trade-off arsitektur, atau peningkatan opsional.
- Preferensi pribadi tidak boleh disajikan sebagai cacat.
- Gunakan `M8_Project_Feedback_Template.md`. Untuk jarak ke produksi gunakan slide 18–20,
  `M8_Production_Readiness_Gap_Analysis.md`, dan `16_Technical_Documentation/known_limitations.md` §1, §10–12.

## 9. Batas modul

- M8 menilai dan mendiskusikan hasil. M8 tidak mengajarkan ulang M1–M6 dan tidak membangun aplikasi baru.
- Rencana aksi pribadi, post-assessment, dan prioritas implementasi dibahas di Wrap-up & Next Steps.

## 10. Penjelasan per slide — deck trainer (sama dengan speaker notes)

### Slide 1 — M8 — Presentation & Discussion

- **TUJUAN:** Membuka sesi M8 dan menetapkan ekspektasi.
- **PEMBUKA:** 'Selama M1–M7 kita membangun. Hari ini kita membuktikan.'
- **YANG DIJELASKAN TRAINER:** M8 bukan kuliah baru dan bukan workshop membangun aplikasi. Setiap kelompok menunjukkan apa yang dibangun di M7, menjelaskan alasannya, membuktikan hasilnya dengan bukti, lalu menerima masukan. Enam aktivitas di kanan (EXPLAIN → IMPROVE) adalah alur sesi ini.
- **INSTRUKSI FASILITASI:** Sebutkan jam selesai 16.15. Wrap-up & Next Steps (16.15–17.00) adalah sesi terpisah; refleksi pribadi dan rencana aksi tidak dibahas di M8.
- **DURASI:** 0,5 menit
- **TRANSISI:** Apa pertanyaan bisnis yang harus dijawab presentasi Anda?

### Slide 2 — Can we trust the claims report?

- **TUJUAN:** Memberi konteks bisnis dan tujuan pembelajaran M8.
- **PEMBUKA:** 'Bayangkan kepala unit klaim masuk ruangan. Ia tidak bertanya tools apa yang Anda pakai.'
- **YANG DIJELASKAN TRAINER:** Tiga pertanyaan di kiri diambil dari LAB M8 §1: apakah laporan klaim bisa dipercaya, apa yang terjadi bila ada masalah, dan apa yang masih kurang untuk produksi. Lima tujuan di kanan sama dengan LAB M8 §2. Empat tujuan di kanan meringkas LAB M8 §2 (lengkapnya: bercerita runtut, mendukung klaim dengan bukti, memisahkan implemented vs proposed, menjelaskan peran dan batas AI termasuk satu AI error, menjawab pertanyaan dan memakai feedback). Output resmi M8 adalah Final Presentation.
- **PERTANYAAN KE PESERTA:** 'Dari tiga pertanyaan ini, mana yang paling sulit dijawab kelompok Anda saat ini?'
- **MISKONSEPSI UMUM:** 'Presentasi yang bagus = banyak fitur.' Yang dinilai adalah klaim yang dapat dibuktikan.
- **DURASI:** 1 menit
- **TRANSISI:** Dari mana bukti itu berasal? Dari output M1 sampai M7.

### Slide 3 — From eight modules to one working prototype

- **TUJUAN:** Peserta melihat bahwa M8 merangkai output semua modul.
- **YANG DIJELASKAN TRAINER:** Setiap modul menghasilkan output yang sekarang menjadi bukti: arsitektur M1, SQL M2, checklist data quality M3, konsep dashboard M4, AI workflow M5, governance checklist M6, dan lembar kerja skenario M7. Kelompok tidak membuat materi baru; mereka merangkai bukti yang sudah ada.
- **CARA MEMBACA VISUAL:** Tujuh kotak atas = modul M1–M7 beserta outputnya; semuanya bermuara di Final Presentation. Kotak kuning berlabel TRAINER REFERENCE = angka implementasi referensi.
- **PANDUAN EVALUASI:** Angka 39/39 ekspektasi skenario, 107 tes lulus (full suite 3 Des 2026) dan 89/89 cek praktikum adalah hasil IMPLEMENTASI REFERENSI trainer, bukan pencapaian peserta.
- **MISKONSEPSI UMUM:** 'Karena referensi sudah 39/39, semua kelompok otomatis berhasil.' Tiap kelompok menjalankan di laptop dan database masing-masing; hanya bukti kelompok yang dinilai.
- **DURASI:** 0,5 menit
- **TRANSISI:** Bagaimana 90 menit ini dibagi?

### Slide 4 — Show it, explain it, prove it — in 90 minutes

- **TUJUAN:** Menetapkan standar presentasi (show, explain, validate) dan jadwal.
- **YANG DIJELASKAN TRAINER:** Showing = menampilkan layar. Explaining = menjelaskan arsitektur, mekanisme, dan keputusan. Validating = membuktikan dengan data bahwa sistem berperilaku sesuai harapan. Penilaian menuntut ketiganya. Bilah 90 menit: briefing 10, presentasi 40, pertanyaan 20, feedback 15, penutup 5. Tabel jadwal = opsi LAB M8.4 (4 kelompok 10+5; 5–6 kelompok 7+3–5; 7+ kelompok lightning 5 menit).
- **INSTRUKSI FASILITASI:** Tanyakan jumlah kelompok, pilih baris jadwal, tunjuk timekeeper (kartu sisa 2 menit). 7+ kelompok: lightning 5 menit dan 2–3 demo terpilih; semua kelompok tetap tampil.
- **PANDUAN EVALUASI:** Bila demo live gagal, kelompok memakai screenshot, log, atau scenario_<X>.json berlabel RECORDED. Jangan memotong nilai karena layanan opsional (API LLM) tidak tersedia, tetapi jangan memberi kredit eksekusi untuk hal yang tidak dijalankan.
- **DURASI:** 1 menit
- **TRANSISI:** Apa saja yang harus ada di presentasi kelompok?

### Slide 5 — 12-part presentation (1/2): problem to AI

- **TUJUAN:** Memberi struktur presentasi kelompok 12 bagian (bagian 1–6) dan bukti yang wajib.
- **YANG DIJELASKAN TRAINER:** Dua belas bagian ini adalah struktur wajib M8: business problem, architecture, data flow, technical implementation, data quality, AI integration, monitoring, governance, execution evidence, challenges, lessons learned, production recommendations. Sumber tiap bagian di m8_kerangka_presentasi.md (17 bagian, diperiksa cek.py M8): bagian 1 = §1–2, 2 = §3, 3 = §4–5, 4 = §5 + lembar kerja M7 §13, 5 = §7, 6 = §6, §8, §11. Template kelompok punya satu slide per bagian dan menyebut § kerangka di label section-nya.
- **CONTOH:** Bagian 3 (data flow) bukan diagram generik; tunjukkan jumlah baris extracted/published untuk SATU run_id milik kelompok.
- **PERTANYAAN KE PESERTA:** 'Untuk bagian 6, bukti apa yang Anda punya bahwa SQL buatan AI benar?'
- **MISKONSEPSI UMUM:** 'Satu bagian = satu menit bicara tentang tools.' Setiap bagian = satu klaim + satu bukti.
- **DURASI:** 1 menit
- **TRANSISI:** Enam bagian berikutnya: dari operasi sampai produksi.

### Slide 6 — 12-part presentation (2/2): operations to production

- **TUJUAN:** Menyelesaikan struktur 12 bagian (bagian 7–12).
- **YANG DIJELASKAN TRAINER:** Bagian 9 (execution evidence) adalah inti presentasi: prediksi sebelum run vs hasil aktual, satu kasus normal dan satu kasus gagal. Bagian 10 dan 11 berbagi satu slide di template. Bagian 12 memakai Gap Analysis Part B dan known_limitations.md; semua isinya USULAN. Sumber kerangka: 7 = §9–10, 8 = §12, 9 = §13–14, 10–11 = §15, 12 = §16–17.
- **INSTRUKSI FASILITASI:** Untuk slot 7 menit, gabungkan bagian 3+4 dan 7+8 (setara dengan bagian bertanda * di LAB M8.2).
- **PERTANYAAN KE PESERTA:** 'Kalau waktu Anda hanya 5 menit, bagian mana yang tidak boleh hilang?' (LAB M8.4 menyebut bagian 1, 3, 13, 17 kerangka.)
- **MISKONSEPSI UMUM:** 'Lessons learned = kesan pribadi.' Pelajaran harus terkait tantangan yang punya bukti.
- **DURASI:** 1 menit
- **TRANSISI:** Bagaimana mendemonstrasikan perilaku sistem dalam waktu singkat?

### Slide 7 — Demonstrate behaviour, not navigation

- **TUJUAN:** Demo kelompok fokus pada perilaku sistem dan maknanya.
- **YANG DIJELASKAN TRAINER:** Delapan langkah demo: skenario, perilaku yang diharapkan, input, jalankan/tunjukkan, output, makna, bukti, keterbatasan. Jangan menelusuri kode. LAB M8 menyatakan semua exercise M8 tidak menulis ke database, jadi demo live hanya langkah read-only: cek.py M7, membuka scenario JSON, atau satu halaman Streamlit. Menjalankan ulang step20 saat sesi menulis ke DB dan, dengan LLM REAL_API, skenario B tercatat 75 detik di scenario_summary.md — hanya dengan izin trainer.
- **CARA MEMBACA VISUAL:** Tiga screenshot adalah bukti REFERENSI trainer (chip TRAINER REFERENCE): graph DAG msig_04_main_ai_pipeline di Airflow, dashboard Grafana pipeline overview, dan halaman Streamlit 'Pipeline & Rekonsiliasi'. Kotak kiri = aturan demo live read-only; kotak kanan = wajib satu kasus gagal (deteksi → kebijakan → pemulihan atau review).
- **PANDUAN EVALUASI:** Kelompok yang menjelaskan perilaku saat gagal (deteksi, bukti, kebijakan, lanjut/berhenti, pemulihan) menunjukkan pemahaman lebih dalam daripada yang hanya menunjukkan run sukses.
- **MISKONSEPSI UMUM:** 'Dashboard yang menarik = sistem yang benar.' Dashboard menampilkan; validasi butuh expected vs actual.
- **DURASI:** 0,5 menit
- **TRANSISI:** Resep demo tujuh langkah yang aman (read-only).

### Slide 8 — Demo recipe: one claim, one run_id, seven steps

- **TUJUAN:** Memberi resep demo terstruktur yang bisa diikuti tanpa menebak.
- **YANG DIJELASKAN TRAINER:** Langkah 1–2 di VS Code: buka scenario_<X>.json milik kelompok, baca array checks (expectation, passed, actual) dan run_id pada blok run. Langkah 3 di terminal (root proyek): cek.py M7 hanya membaca. Langkah 4 di Streamlit: H. Execution History & Evidence → Run ID Traceability, pilih run_id. Langkah 5 di database client: query count vs count distinct claim_number. Langkah 6–7: tafsirkan dan cantumkan run_id + file di footer slide.
- **CONTOH:** Run referensi trainer: inc_20261211T072342_b14c06 (BLOCKED) dan rerun inc_20261211T072456_24fa5c (SUCCESS) di scenario_B.json, checks 9/9.
- **PERTANYAAN KE PESERTA:** 'Bila count dan count distinct berbeda, apa artinya untuk laporan klaim?'
- **MISKONSEPSI UMUM:** '9/9 berarti pipeline benar untuk semua kasus.' Artinya skenario yang diuji berperilaku sesuai kebijakan.
- **DURASI:** 1 menit
- **TRANSISI:** Bagaimana menjelaskan peran AI dengan jujur?

### Slide 9 — Why AI is there — and when it is not needed

- **TUJUAN:** Kelompok menilai AI secara jujur, bukan sebagai hiasan.
- **YANG DIJELASKAN TRAINER:** DETECT: input metrik batch (volume, missing, duplikat), model Isolation Forest + baseline statistik, output skor anomali; keputusan = investigasi, bukan menolak. Fakta proyek: pada test window baseline robust seasonal mengalahkan Isolation Forest (F1 0,889 vs 0,333; known_limitations MP-4). ENRICH = skor risiko advisory (LR, ROC-AUC 0,6738 pada data sintetis; MP-1). DIAGNOSE = LLM dari konteks tersanitasi; mode REAL_API atau OFFLINE_MOCK wajib disebut; latensi REAL_API 37–135 detik (LL-3).
- **PERTANYAAN KE PESERTA:** 'Bagian mana dari pipeline Anda yang bisa diselesaikan tanpa AI?' (arah jawaban: Trainer Guide §6 / Question Bank §4–5).
- **PANDUAN EVALUASI:** Jangan memberi nilai lebih karena lebih banyak model. Nilai lebih untuk kelompok yang tahu kapan AI tidak perlu dan menunjukkan contoh AI keliru beserta kontrolnya.
- **MISKONSEPSI UMUM:** 'Mock membuktikan integrasi LLM.' OFFLINE_MOCK adalah aturan (rules-v1), bukan LLM, dan harus diberi label.
- **DURASI:** 0,5 menit
- **TRANSISI:** Setiap angka butuh label: bukti aktual, ekspektasi, simulasi, atau contoh.

### Slide 10 — Label every number: actual, expected or example

- **TUJUAN:** Peserta membedakan ACTUAL EVIDENCE, EXPECTED OUTPUT, SIMULATED RESULT, ILLUSTRATIVE EXAMPLE dan tahu cara mengutip run_id.
- **YANG DIJELASKAN TRAINER:** ACTUAL EVIDENCE dihasilkan run yang bisa disebut namanya. EXPECTED OUTPUT adalah apa yang seharusnya terjadi (tabel LAB, prediksi M7 §2) — bukan bukti. SIMULATED RESULT adalah run nyata dengan komponen pengganti (OFFLINE_MOCK, LOCAL_LOG). ILLUSTRATIVE EXAMPLE dibuat untuk menjelaskan format. Blok kode menunjukkan pola footer: run_id + status, path file evidence, field yang dikutip, dan label LIVE/RECORDED.
- **CONTOH:** Run referensi inc_20261211T072342_b14c06: gate FAIL dengan 4 rule CRITICAL, 27 record dikarantina (scenario_B.json, blok gate).
- **PERTANYAAN KE PESERTA:** 'Prediksi Anda di lembar kerja M7 §2 termasuk kategori mana?'
- **MISKONSEPSI UMUM:** 'Angka dari LAB.md boleh dipakai sebagai hasil.' Itu EXPECTED OUTPUT dan dikenai pengurangan nilai bila disajikan sebagai hasil sendiri.
- **DURASI:** 1 menit
- **TRANSISI:** Enam cek cepat sebelum kelompok tampil.

### Slide 11 — Before you present: six-point self-check

- **TUJUAN:** Memberi checklist mandiri sebelum presentasi.
- **YANG DIJELASKAN TRAINER:** Enam butir ini merangkum LAB M8.1–M8.5: setiap angka punya run_id/file, label komponen, mode LLM, satu kasus gagal, angka milik sendiri, dan cek.py M8 lulus. cek.py M8 hanya memeriksa bahwa kerangka tidak lagi berisi TODO; kualitas dinilai dengan rubrik.
- **INSTRUKSI FASILITASI:** Biarkan slide ini tampil selama kelompok bersiap. Minta setiap kelompok mencentang sendiri.
- **PERTANYAAN KE PESERTA:** 'Butir mana yang belum bisa Anda centang sekarang?'
- **DURASI:** 0,5 menit
- **TRANSISI:** Dari klaim ke kesimpulan: peran uji dan bukti.

### Slide 12 — Claim → test → evidence → conclusion

- **TUJUAN:** Peserta membedakan klaim, uji, bukti, dan kesimpulan tervalidasi.
- **YANG DIJELASKAN TRAINER:** Klaim adalah pernyataan. Uji membandingkan dengan ekspektasi. Bukti adalah artefak yang dapat diperiksa ulang (scenario JSON, log, tabel monitoring). Kesimpulan dibatasi pada skenario yang diuji. Satu uji lulus tidak membuktikan kebenaran untuk semua kemungkinan.
- **CARA MEMBACA VISUAL:** Empat kartu = alur klaim → uji → bukti → kesimpulan. Baris referensi pada tabel adalah hasil trainer (skenario B 9/9); baris kelompok kosong dan diisi saat presentasi (template Part 9). Status yang dipakai: Passed, Failed, Partially passed, Not executed, Evidence unavailable, Not applicable.
- **PERTANYAAN KE PESERTA:** 'Apa bukti bahwa rerun Anda tidak menggandakan data?' (arah jawaban: Trainer Guide §6).
- **PANDUAN EVALUASI:** Uji gagal yang dilaporkan jujur dengan analisis penyebab layak dinilai baik (E7). 'Lulus' tanpa bukti dinilai rendah.
- **DURASI:** 0,5 menit
- **TRANSISI:** Delapan area penilaian.

### Slide 13 — Eight assessment areas, weighted score out of 5

- **TUJUAN:** Peserta tahu apa yang dinilai dan bagaimana skor dihitung.
- **YANG DIJELASKAN TRAINER:** Delapan kategori E1–E8 dan bobotnya sama persis dengan M8_Technical_Assessment_Rubric.md dan sheet Weights di scorecard Excel. Kolom 'Look for' meringkas deskriptor rubrik §3. Skor per kategori 1–5 (1 Insufficient, 2 Developing, 3 Competent, 4 Proficient, 5 Excellent); skor akhir = Σ(skor × bobot). Contoh ILLUSTRATIVE di rubrik §4 menghasilkan 4,30 dan bukan nilai peserta mana pun. Tampilan visual atau jumlah teknologi bukan kriteria.
- **INSTRUKSI FASILITASI:** Sebelum sesi, pilih satu rubrik: 8 kategori (scorecard Excel) atau 6 kriteria LAB M8.5 (15/25/20/20/10/10). Target ≥ 4,0 hanya bila dikonfirmasi silabus resmi MAXY (sel Weights!C16).
- **PANDUAN EVALUASI:** Bobot adalah usulan instruksional; NIST AI RMF dan ML Test Score hanya mendukung prinsip validasi dan akuntabilitas. Skor tetap kosong sampai kelompok tampil; catat pemahaman terpisah dari status eksekusi.
- **DURASI:** 0,5 menit
- **TRANSISI:** Apa yang selalu menurunkan nilai, di rubrik mana pun?

### Slide 14 — What lowers a score — in either rubric

- **TUJUAN:** Menjelaskan pengurang nilai yang selalu berlaku dan kesetaraan kedua rubrik.
- **YANG DIJELASKAN TRAINER:** Tiga pengurang dari LAB M8.5: mengklaim komponen konseptual (Cloud Composer) sebagai berjalan, tidak menyebut mode LLM, dan menyajikan angka LAB/referensi sebagai hasil sendiri. Kotak hijau berasal dari aturan fairness rubrik §5. Tabel kanan = pemetaan rubrik §6; detail pengurang di rubrik §7.
- **INSTRUKSI FASILITASI:** Umumkan rubrik yang dipakai, lalu mulai presentasi kelompok (blok 40 menit).
- **PERTANYAAN KE PESERTA:** 'Kelompok Anda tidak punya API key LLM. Apa yang harus Anda katakan di slide AI?'
- **MISKONSEPSI UMUM:** 'Tidak menjalankan REAL_API = nilai rendah.' Yang dinilai adalah kejujuran label dan pemahaman; kredit eksekusi hanya untuk yang benar-benar dijalankan.
- **DURASI:** 0,5 menit
- **TRANSISI:** Setelah semua kelompok tampil: pertanyaan teknis.

### Slide 15 — Discussion (1/2): data, SQL, quality and AI

- **TUJUAN:** Menguji penalaran teknis (data, SQL, quality, AI), bukan hafalan.
- **YANG DIJELASKAN TRAINER:** Enam pertanyaan ini terlihat oleh peserta (sebagian sama dengan contoh di LAB M8.4). Pilih 2–3 per kelompok sesuai skenarionya. Selalu lanjutkan dengan 'tunjukkan buktinya'.
- **INSTRUKSI FASILITASI:** Arah jawaban TIDAK ada di notes ini karena notes ikut paket peserta. Buka M8_Technical_Discussion_Question_Bank.md atau M8_Trainer_Facilitation_Guide.md §6 (trainer only).
- **PANDUAN EVALUASI:** Catat kualitas jawaban di kolom catatan scorecard pada kategori terkait (E2–E5), bukan skor terpisah. Bila kelompok tidak tahu, lempar ke kelompok lain atau jadikan rekomendasi.
- **DURASI:** 10 menit (separuh blok pertanyaan teknis 20 menit)
- **TRANSISI:** Pertanyaan operasi, governance, produksi.

### Slide 16 — Discussion (2/2): operations, governance, production

- **TUJUAN:** Menguji penalaran tentang operasi, governance, dan kesiapan produksi.
- **YANG DIJELASKAN TRAINER:** Pertanyaan 4–6 menjembatani ke slide workshop vs production. Pertanyaan 3 terbuka: tidak ada jawaban tunggal; nilai alasannya.
- **INSTRUKSI FASILITASI:** Arah jawaban di Question Bank §6–9 (trainer only). Tindak lanjut wajib: 'tunjukkan buktinya'.
- **PANDUAN EVALUASI:** Kelompok yang membedakan 'sudah ada di repo' vs 'usulan' saat menjawab pertanyaan 5–6 menunjukkan kematangan (E6/E7).
- **DURASI:** 10 menit
- **TRANSISI:** Mengubah jawaban dan temuan menjadi feedback yang bisa ditindaklanjuti.

### Slide 17 — Feedback: specific, evidenced, prioritised

- **TUJUAN:** Feedback berguna untuk perbaikan nyata.
- **YANG DIJELASKAN TRAINER:** Mulai dari kekuatan spesifik, lalu celah teramati beserta buktinya, rekomendasi konkret, dan prioritas. Bedakan cacat terkonfirmasi, risiko potensial, trade-off arsitektur, peningkatan opsional.
- **CONTOH:** Contoh ILLUSTRATIVE (bukan kelompok nyata): area AI — hipotesis LLM diterima tanpa verifikasi; bukti: lembar kerja M7 tanpa cek run history; rekomendasi: tandai fakta vs hipotesis dan verifikasi terhadap dq_results; prioritas High (potential risk). Format lengkap: M8_Project_Feedback_Template.md.
- **MISKONSEPSI UMUM:** 'Saya lebih suka dbt' bukan cacat; sebut sebagai trade-off atau opsi.
- **DURASI:** 4 menit (± 2–3 menit feedback per kelompok dalam blok 15 menit)
- **TRANSISI:** Sebelum bicara produksi: lima label untuk setiap keterbatasan.

### Slide 18 — Five labels for every limitation

- **TUJUAN:** Peserta memakai klasifikasi known_limitations.md §1 agar tidak mengklaim usulan sebagai fitur.
- **YANG DIJELASKAN TRAINER:** Lima label: EXISTING IMPLEMENTATION (ada, dengan batas), DEMONSTRATION (untuk belajar), SIMULATION (pengganti lokal), PROPOSED ENHANCEMENT (belum ada di kode), PRODUCTION RECOMMENDATION (wajib sebelum produksi, belum ada di kode). Dua baris terakhir disorot: tidak ada di repository.
- **CONTOH:** Cloud Composer (IN-10) adalah PROPOSED: tidak ada resource cloud yang diprovisi. Kafka (IN-2) adalah SIMULATION lewat LOCAL_LOG; runtime broker BLOCKED.
- **PERTANYAAN KE PESERTA:** 'Komponen mana di arsitektur Anda yang termasuk SIMULATION?'
- **MISKONSEPSI UMUM:** 'Ada file konfigurasi Docker/Kafka di repo, jadi sudah jalan.' Ada kode ≠ dieksekusi; lihat known_limitations §12 (ME-1, ME-2).
- **DURASI:** 3 menit
- **TRANSISI:** Perbandingan workshop vs production, aspek per aspek.

### Slide 19 — Workshop vs production (1/2): data and platform

- **TUJUAN:** Membandingkan implementasi workshop dengan arsitektur production-ready (data dan platform).
- **YANG DIJELASKAN TRAINER:** Kolom tengah = yang ADA di repo (ACTUAL EVIDENCE, dengan ID keterbatasan). Kolom kanan = rekomendasi produksi yang TIDAK ada di repo. Sumber: known_limitations.md §10. Kebutuhan produksi tergantung kekritisan, regulasi, risiko, dan skala — ini daftar celah, bukan sertifikasi.
- **PERTANYAAN KE PESERTA:** 'Dari lima baris ini, mana yang paling mendesak untuk use case Anda — dan mana yang tidak perlu?'
- **MISKONSEPSI UMUM:** 'Production = semua kotak kanan wajib.' Streaming nyata hanya perlu bila bisnis butuh near-real-time.
- **DURASI:** 4 menit
- **TRANSISI:** Aspek AI, operasi, dan keamanan.

### Slide 20 — Workshop vs production (2/2): AI, ops, security

- **TUJUAN:** Melanjutkan perbandingan workshop vs production (AI, operasi, keamanan).
- **YANG DIJELASKAN TRAINER:** LLM REAL_API hanya pernah dijalankan via OpenRouter (qwen/qwen3.8-flash); provider Anthropic tidak dieksekusi (LL-2). Model risiko tidak punya validation set (MP-3). Alert hanya terlihat di UI; Grafana anonim Viewer aktif (IN-1, SE-4). Secret di .env plain text (SE-9).
- **PERTANYAAN KE PESERTA:** 'Siapa di organisasi Anda yang harus menyetujui baris LLM sebelum produksi?'
- **PANDUAN EVALUASI:** Kelompok yang menyebut celah produksi spesifik (dengan ID atau bukti) menunjukkan kematangan. Gap analysis bukan sertifikasi kesiapan produksi.
- **DURASI:** 3 menit
- **TRANSISI:** Di mana peluang penerapannya — mulai dari masalah, bukan model.

### Slide 21 — Opportunities: start from the problem, not the model

- **TUJUAN:** Menghubungkan hasil pelatihan ke peluang nyata secara kritis.
- **YANG DIJELASKAN TRAINER:** Semua contoh hipotetis; kita tidak mengasumsikan sistem atau prioritas internal MSIG. Setiap ide disaring empat pertanyaan di slide, terutama 'apakah AI benar-benar perlu?'. Versi lengkap tujuh pertanyaan: masalah bisnis, ketersediaan data, perlu AI, arsitektur, risiko, bukti nilai, persetujuan & sumber daya.
- **INSTRUKSI FASILITASI:** Batasi 3–5 menit. Rencana aksi pribadi dibahas di Wrap-up & Next Steps (16.15–17.00).
- **PERTANYAAN KE PESERTA:** 'Di mana Anda TIDAK akan memakai AI?' (arah jawaban: Trainer Guide §6).
- **DURASI:** 1 menit
- **TRANSISI:** Ringkasan dan penutup.

### Slide 22 — Final Presentation delivered — what improves next

- **TUJUAN:** Menutup M8 dan menyerahkan ke sesi Wrap-up.
- **YANG DIJELASKAN TRAINER:** Rangkum: kelompok telah menjelaskan masalah, mendemonstrasikan solusi, membuktikan hasil, menerima evaluasi, mendiskusikan keputusan, dan menyusun perbaikan. Output resmi M8 — Final Presentation — terkumpul.
- **INSTRUKSI FASILITASI:** Kumpulkan file presentasi kelompok, scorecard, dan catatan feedback. Jangan memulai refleksi pribadi — itu milik Wrap-up & Next Steps pukul 16.15.
- **DURASI:** 5 menit
- **TRANSISI:** Masuk ke sesi terpisah Wrap-up & Next Steps (16.15–17.00).

### Slide 23 — References

- **TUJUAN:** Daftar rujukan (opsional).
- **YANG DIJELASKAN TRAINER:** Rujukan eksternal hanya mendukung prinsip evaluasi (validasi, kualitas, akuntabilitas). Bobot rubrik adalah usulan instruksional. Fakta proyek bersumber dari 15_Execution_Evidence dan 16_Technical_Documentation/known_limitations.md.
- **DURASI:** 0 menit (opsional)
- **TRANSISI:** Akhir deck.

## 11. Speaker notes template kelompok (participant-facing)

Notes di template kelompok adalah panduan pengisian untuk peserta; tidak berisi jawaban.

### Template slide 1 — Read first: how to fill this template

- **TUJUAN:** Slide panduan — HAPUS sebelum presentasi.
- **YANG DIJELASKAN TRAINER:** Template ini mengikuti 12 bagian presentasi M8. Isi dulu kerangka 17_Praktikum/M8_Presentasi/latihan/m8_kerangka_presentasi.md (diperiksa cek.py M8), lalu salin isinya ke slide. Ganti semua teks dalam [kurung]. Beri label setiap komponen: IMPLEMENTED & RUN, CONCEPTUAL ONLY, atau MOCK.
- **MISKONSEPSI UMUM:** cek.py M8 tidak membaca deck ini; ia hanya memastikan kerangka tidak berisi TODO.
- **DURASI:** Dibaca saat persiapan (±2 menit)

### Template slide 2 — Read first: label and cite every piece of evidence

- **TUJUAN:** Slide panduan — HAPUS sebelum presentasi.
- **YANG DIJELASKAN TRAINER:** Empat label evidence: ACTUAL EVIDENCE (dari run yang bisa disebut run_id-nya), EXPECTED OUTPUT (yang seharusnya terjadi, misalnya prediksi M7 §2 atau tabel LAB), SIMULATED RESULT (run nyata dengan pengganti seperti OFFLINE_MOCK atau LOCAL_LOG), ILLUSTRATIVE EXAMPLE (contoh format). Pola footer: run_id + status + LIVE/RECORDED, path file evidence, field yang dikutip.
- **MISKONSEPSI UMUM:** Run_id di contoh adalah pola. Pakai run_id dari scenario_<X>.json atau file 04_fundamentals/incremental_<run_id>.json milik kelompok Anda sendiri.
- **DURASI:** Dibaca saat persiapan (±2 menit)

### Template slide 3 — [Group name] — [business problem in one line]

- **TUJUAN:** Part 1 — business problem (kerangka §1–2).
- **YANG DIJELASKAN TRAINER:** Mulai dari masalah bisnis, bukan daftar tools. Kriteria keberhasilan harus bisa diperiksa (angka). Kotak 'Prediction before the run' disalin dari lembar kerja M7 §2 dan tidak diubah.
- **MISKONSEPSI UMUM:** Prediksi bukan bukti; hasil aktualnya ditampilkan di Part 9.
- **DURASI:** ±50 detik

### Template slide 4 — End-to-end architecture: [one-line summary]

- **TUJUAN:** Part 2 — architecture (kerangka §3).
- **YANG DIJELASKAN TRAINER:** Skeleton diagram dapat diedit: ganti dengan diagram dari m1_arsitektur.md. Tandai posisi DETECT, ENRICH, DIAGNOSE dan beri chip label pada setiap kotak. Cloud Composer, Kafka, Alertmanager receiver tidak dijalankan di proyek ini — beri label CONCEPTUAL bila Anda menggambarnya.
- **DURASI:** ±45 detik

### Template slide 5 — Data flow for [run_id]: source → staging → warehouse

- **TUJUAN:** Part 3 — data flow (kerangka §4–5).
- **YANG DIJELASKAN TRAINER:** Isi tabel rekonsiliasi untuk SATU run_id: extracted, quarantined, deduplicated, published, difference, status. Tunjukkan watermark sebelum dan sesudah run.
- **MISKONSEPSI UMUM:** Diagram teknologi tanpa angka bukan data flow.
- **DURASI:** ±40 detik

### Template slide 6 — How we built it: files, functions and commands we ran

- **TUJUAN:** Part 4 — technical implementation (kerangka §5, lembar kerja M7 §13).
- **YANG DIJELASKAN TRAINER:** Tulis command yang benar-benar Anda jalankan (beserta working directory), file/function yang terlibat, dan modifikasi kelompok dari M7.13 beserta buktinya.
- **MISKONSEPSI UMUM:** Kode referensi yang tidak Anda ubah atau jalankan bukan kontribusi kelompok.
- **DURASI:** ±40 detik

### Template slide 7 — Data quality: failed rules and the gate decision

- **TUJUAN:** Part 5 — data quality (kerangka §7).
- **YANG DIJELASKAN TRAINER:** Tabel rule yang gagal (rule_id, severity, failed rows, action), keputusan gate, dan nasib baris bermasalah. Sumber: blok gate di scenario_<X>.json atau halaman Profiling & Data Quality.
- **DURASI:** ±40 detik

### Template slide 8 — AI integration: value, validation and limits

- **TUJUAN:** Part 6 — AI integration (kerangka §6, §8, §11).
- **YANG DIJELASKAN TRAINER:** Isi matriks per peran AI: input, output, cara validasi, siapa yang memutuskan, dan status real/mock/not run. Sebutkan kapan AI tidak diperlukan dan satu kesalahan AI yang Anda tangkap.
- **MISKONSEPSI UMUM:** OFFLINE_MOCK bukan LLM; output-nya SIMULATED RESULT dan wajib diberi label.
- **DURASI:** ±60 detik

### Template slide 9 — Monitoring: healthy or failing — how we know

- **TUJUAN:** Part 7 — monitoring (kerangka §9–10).
- **YANG DIJELASKAN TRAINER:** Tunjukkan workflow (Airflow atau runner), 2–3 metrik/alert dan artinya, serta penanganan kegagalan: retry, safe rerun, konsistensi data. Beri label screenshot LIVE atau RECORDED.
- **DURASI:** ±45 detik

### Template slide 10 — Governance: three evidenced controls, one honest gap

- **TUJUAN:** Part 8 — governance & security (kerangka §12).
- **YANG DIJELASKAN TRAINER:** Tiga kontrol terpenting beserta buktinya (checklist M6, output cek.py M6) dan satu celah yang jujur. Jangan pernah menampilkan .env, kredensial, atau data pribadi.
- **DURASI:** ±40 detik

### Template slide 11 — Execution evidence: predicted vs actual, scenario [X]

- **TUJUAN:** Part 9 — execution evidence (kerangka §13–14).
- **YANG DIJELASKAN TRAINER:** Kolom Prediction = EXPECTED OUTPUT (dari M7 §2); kolom Actual = ACTUAL EVIDENCE (dari checks di scenario_<X>.json). Isi status dengan salah satu kategori di bawah tabel. Tampilkan satu kasus normal dan satu kasus gagal.
- **MISKONSEPSI UMUM:** Uji yang gagal tidak perlu disembunyikan; laporkan beserta penyebabnya.
- **DURASI:** ±90 detik

### Template slide 12 — Challenges we hit and what we learned

- **TUJUAN:** Part 10–11 — challenges & lessons learned (kerangka §15).
- **YANG DIJELASKAN TRAINER:** Setiap tantangan punya bukti (error, ✗ di step20, screenshot) dan tindakan yang diambil. Setiap pelajaran terkait dengan tantangan di kiri.
- **DURASI:** ±30 detik

### Template slide 13 — From workshop to production: what we would change first

- **TUJUAN:** Part 12 — production recommendations (kerangka §16–17).
- **YANG DIJELASKAN TRAINER:** Setiap baris adalah USULAN. Dasarkan pada celah nyata (Gap Analysis Part B, known_limitations.md §10–11) dan sebutkan siapa yang harus menyetujui. Cloud Composer hanya rencana adaptasi.
- **MISKONSEPSI UMUM:** Menyebut usulan sebagai fitur yang sudah ada mengurangi nilai (LAB M8.5).
- **DURASI:** ±40 detik
