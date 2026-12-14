# M8 — Presentation & Discussion · Slide Storyboard

> Dokumen pendukung (ikut paket peserta). Lebih rinci daripada slide. Arah jawaban pertanyaan diskusi **tidak** ada di
> sini — lihat `M8_Trainer_Facilitation_Guide.md` §6 dan `M8_Technical_Discussion_Question_Bank.md` (trainer only).

- **Deck trainer:** `M8_Presentation_and_Discussion_MSIG.pptx` — 23 slide (baseline 15; 24 sebelum pemadatan tipografi 13 Des 2026).
- **Template kelompok:** `M8_Participant_Final_Presentation_Template.pptx` — 13 slide (sebelumnya 8).
- **Versi Bahasa Indonesia:** `M8_Presentation_and_Discussion_MSIG_ID.pptx` (23) dan `M8_Participant_Final_Presentation_Template_ID.pptx` (13), dengan urutan slide yang sama.
- **Generator:** `python3 18_M8_Presentation/build/build_M8.py` membangun kedua deck dari `build/baseline/`.
- **Storyline:** business question → struktur presentasi 12 bagian → demo berbasis bukti → label evidence → kriteria
  penilaian → diskusi → feedback → workshop vs production → peluang → penutup.
- **Sesi 90 menit:** briefing 10 (slide 1–14) · presentasi kelompok 40 (template) · pertanyaan teknis 20 (15–16) ·
  feedback & produksi 15 (17–21) · penutup 5 (22). Slide 23 = referensi opsional.
- **Tipografi (ADDENDUM 3):** judul 30 pt satu baris, body 18–20 pt, tabel/kode ≥ 16 pt, chip/label/footer ≤ 12 pt;
  detail yang dipangkas dari slide ada di speaker notes dan dokumen ini.

| # | Judul | Section | Menit |
|---|---|---|---|
| 1 | M8 — Presentation & Discussion | Opening | 0,5 |
| 2 | Can we trust the claims report? | Opening | 1 |
| 3 | From eight modules to one working prototype | Opening | 0,5 |
| 4 | Show it, explain it, prove it — in 90 minutes | Opening | 1 |
| 5 | 12-part presentation (1/2): problem to AI | Participant presentation | 1 |
| 6 | 12-part presentation (2/2): operations to production | Participant presentation | 1 |
| 7 | Demonstrate behaviour, not navigation | Participant presentation | 0,5 |
| 8 | Demo recipe: one claim, one run_id, seven steps | Participant presentation | 1 |
| 9 | Why AI is there — and when it is not needed | Participant presentation | 0,5 |
| 10 | Label every number: actual, expected or example | Participant presentation | 1 |
| 11 | Before you present: six-point self-check | Participant presentation | 0,5 |
| 12 | Claim → test → evidence → conclusion | Validation & evaluation | 0,5 |
| 13 | Eight assessment areas, weighted score out of 5 | Validation & evaluation | 0,5 |
| 14 | What lowers a score — in either rubric | Validation & evaluation | 0,5 |
| — | *Presentasi & demo kelompok (template kelompok)* | Aktivitas peserta | 40 |
| 15 | Discussion (1/2): data, SQL, quality and AI | Discussion | 10 |
| 16 | Discussion (2/2): operations, governance, production | Discussion | 10 |
| 17 | Feedback: specific, evidenced, prioritised | Feedback & production | 4 |
| 18 | Five labels for every limitation | Feedback & production | 3 |
| 19 | Workshop vs production (1/2): data and platform | Feedback & production | 4 |
| 20 | Workshop vs production (2/2): AI, ops, security | Feedback & production | 3 |
| 21 | Opportunities: start from the problem, not the model | Feedback & production | 1 |
| 22 | Final Presentation delivered — what improves next | Close | 5 |
| 23 | References | Optional | 0 |
| | **Total** | | **90** |

---

## Slide 1 — M8 — Presentation & Discussion
- **Learning objective:** memahami tujuan M8: menjelaskan, mendemonstrasikan, membuktikan, mengevaluasi, mendiskusikan, memperbaiki.
- **Penjelasan:** M8 bukan materi baru. Kelompok menyajikan hasil M7 dengan bukti. Jam selesai 16.15; Wrap-up adalah sesi terpisah.
- **Sumber:** jadwal Day 2 (cover baseline).
- **Referensi:** `17_Praktikum/M8_Presentasi/LAB.md` §1.

## Slide 2 — Can we trust the claims report?
- **Learning objective:** memahami pertanyaan bisnis di balik presentasi dan lima tujuan pembelajaran M8.
- **Penjelasan:** tiga pertanyaan manajemen (LAB §1): apakah laporan klaim bisa dipercaya, apa yang terjadi bila ada masalah, apa yang kurang untuk produksi. Lima tujuan (LAB §2): satu cerita dari masalah ke rencana produksi; setiap klaim punya run_id/file/angka; implemented vs proposed; peran dan batas AI; menjawab pertanyaan dan memakai feedback.
- **Contoh:** "rerun tidak menggandakan data: `fact_claim` = jumlah `claim_number` unik" adalah klaim berbasis bukti; "pipeline kami aman" bukan.
- **Expected output:** kelompok bisa menyebut pertanyaan mana yang paling sulit dijawab dengan bukti mereka.
- **Referensi:** LAB M8 §1–3.

## Slide 3 — From eight modules to one working prototype
- **Learning objective:** menghubungkan output M1–M7 dengan bagian presentasi.
- **Penjelasan:** arsitektur M1, SQL M2, DQ checklist M3, dashboard concept M4, AI workflow M5, governance checklist M6, lembar kerja M7. Angka implementasi referensi trainer (39/39 ekspektasi skenario, 107 tes lulus pada full suite 3 Des 2026, praktikum 89/89 paket bersih macOS) **bukan** hasil peserta.
- **Sumber:** `PROJECT_STATUS.md`, `15_Execution_Evidence/11_scenarios/scenario_summary.md`. Catatan: suite test saat ini 185 test; integration test yang menulis DB belum dijalankan ulang pada 2026-12-13 (`known_limitations.md` ME-9).
- **Referensi:** LAB M8.1 (checklist bukti per modul).

## Slide 4 — Show it, explain it, prove it — in 90 minutes
- **Learning objective:** membedakan showing, explaining, validating; memahami jadwal.
- **Penjelasan:** jadwal 10/40/20/15/5. Tabel = opsi LAB M8.4 (4 kelompok 10 + 5 · 5–6 kelompok 7 + 3–5 · 7+ kelompok lightning 5 menit + demo terpilih). Demo yang gagal diganti bukti berlabel RECORDED (dijelaskan di notes).
- **Referensi:** LAB M8.4.

## Slide 5 — 12-part presentation (1/2): problem to AI
- **Learning objective:** mengetahui enam bagian pertama dan bukti minimal masing-masing.
- **Penjelasan:** 1 Business problem (M7 §1–2) · 2 Architecture (`m1_arsitektur.md`, label IMPLEMENTED/CONCEPTUAL/MOCK) · 3 Data flow (rekonsiliasi satu run_id) · 4 Technical implementation (command, file, modifikasi M7.13) · 5 Data quality (blok `gate` di scenario JSON) · 6 AI integration (`cek.py M2`, `llm.mode`). Pemetaan ke 17 bagian `m8_kerangka_presentasi.md` (diperiksa `cek.py M8`) ada di notes dan di label section tiap slide template: 1 §1–2, 2 §3, 3 §4–5, 4 §5 + M7 §13, 5 §7, 6 §6/§8/§11.
- **Contoh:** Part 3 bukan diagram teknologi, tetapi angka extracted/quarantined/published untuk satu run.
- **Common question:** "Apakah 17 bagian kerangka harus 17 slide?" — Tidak; LAB M8.2 menyatakan 17 bagian bisa dipadatkan; template memakai 12 bagian.
- **Referensi:** LAB M8.2; template slide 3–8.

## Slide 6 — 12-part presentation (2/2): operations to production
- **Learning objective:** mengetahui enam bagian terakhir.
- **Penjelasan:** 7 Monitoring · 8 Governance (3 kontrol + 1 celah) · 9 Execution evidence (prediksi vs aktual; normal + gagal) · 10 Challenges · 11 Lessons learned · 12 Production recommendations (Gap Analysis Part B). Slot 7 menit: gabungkan 3+4 dan 7+8; bagian 10 dan 11 berbagi satu slide.
- **Referensi:** LAB M8.2–M8.3; `M8_Production_Readiness_Gap_Analysis.md`; `16_Technical_Documentation/known_limitations.md`.

## Slide 7 — Demonstrate behaviour, not navigation
- **Learning objective:** mendemokan perilaku sistem dan maknanya, termasuk satu kegagalan.
- **Penjelasan:** delapan langkah demo (dulu di slide, kini di notes): skenario, perilaku yang diharapkan, input, jalankan/tunjukkan, output, makna, bukti, keterbatasan. Demo live hanya langkah read-only (cek.py M7, scenario JSON, satu halaman Streamlit) karena LAB M8 tidak menulis ke database. Tiga screenshot adalah bukti referensi trainer (Airflow `msig_04_main_ai_pipeline`, Grafana pipeline overview, Streamlit *Pipeline & Rekonsiliasi*).
- **Sumber:** `15_Execution_Evidence/screenshots/airflow_main_dag_graph.png`, `grafana_01_pipeline_overview.png`, `15_Execution_Evidence/12_application/screenshots/pipeline_reconciliation.png`.

## Slide 8 — Demo recipe: one claim, one run_id, seven steps
- **Learning objective:** menjalankan demo yang dapat diikuti tanpa menebak (format demo 7 langkah).
- **Demo instruction:**
  1. VS CODE — buka `15_Execution_Evidence/11_scenarios/scenario_<X>.json`.
  2. VS CODE — baca `checks[]` (expectation, passed, actual) dan run_id di blok run (`run`, `blocked_run`, `rerun`, …).
  3. TERMINAL — dari root proyek: `python 17_Praktikum/cek.py M7` (read-only).
  4. STREAMLIT UI — H. Execution History & Evidence → *Run ID Traceability*, pilih run_id.
  5. DATABASE CLIENT — `SELECT count(*), count(DISTINCT claim_number) FROM warehouse.fact_claim;`
  6. Tafsirkan: "9/9" = skenario yang diuji berperilaku sesuai kebijakan.
  7. Cantumkan run_id + file di footer slide Part 9.
- **Expected output:** `cek.py M7` menampilkan `✅ scenario_<X>: ekspektasi terpenuhi — n/n`; count = count distinct.
- **Contoh (trainer reference, ACTUAL EVIDENCE):** `scenario_B.json` — run BLOCKED `inc_20261211T072342_b14c06`, rerun SUCCESS `inc_20261211T072456_24fa5c`, checks 9/9.
- **Referensi:** LAB M7.12, M7.14; `12_Application/views/20_run_trace.py`.

## Slide 9 — Why AI is there — and when it is not needed
- **Learning objective:** menilai DETECT, ENRICH, DIAGNOSE secara jujur.
- **Penjelasan:** DETECT (Isolation Forest + baseline statistik; robust seasonal F1 0,889 vs IF 0,333 pada test window, MP-4) · ENRICH (logistic regression, ROC-AUC 0,6738, advisory, MP-1) · DIAGNOSE (LLM REAL_API atau OFFLINE_MOCK; latensi REAL_API 37–135 detik, LL-3; bisa salah, LL-4).
- **Common question:** "Apakah OFFLINE_MOCK membuktikan integrasi LLM?" — Tidak; OFFLINE_MOCK adalah aturan deterministik `rules-v1` (LL-1) dan harus diberi label.
- **Referensi:** `16_Technical_Documentation/known_limitations.md` §3, §6.

## Slide 10 — Label every number: actual, expected or example
- **Learning objective:** membedakan empat label evidence dan mengutip run_id.
- **Penjelasan:** ACTUAL EVIDENCE (dari run yang bisa disebut) · EXPECTED OUTPUT (tabel LAB, prediksi — bukan bukti) · SIMULATED RESULT (run nyata dengan pengganti: OFFLINE_MOCK, LOCAL_LOG) · ILLUSTRATIVE EXAMPLE (contoh format, mis. skor rubrik 4,30).
- **Contoh footer:** `Source: run inc_20261211T072342_b14c06 (BLOCKED) · RECORDED · 15_Execution_Evidence/11_scenarios/scenario_B.json → checks 9/9 · gate.decision FAIL` (slide; `gate.quarantined_records` 27 bisa ditambahkan).
- **Referensi:** template slide 2.

## Slide 11 — Before you present: six-point self-check
- **Learning objective:** memeriksa kesiapan presentasi secara mandiri.
- **Checklist:** run_id/file di footer · label komponen · mode LLM · satu kasus gagal · angka milik sendiri · `python 17_Praktikum/cek.py M8` lulus.
- **Expected output:** `✅ Kerangka presentasi (m8_kerangka_presentasi.md) — terisi`. `cek.py M8` hanya memeriksa kelengkapan (tidak ada TODO).
- **Referensi:** LAB M8.1–M8.5; `17_Praktikum/cek.py` (`cek_m8`).

## Slide 12 — Claim → test → evidence → conclusion
- **Learning objective:** membedakan klaim, uji, bukti, dan kesimpulan.
- **Contoh:** klaim "pipeline memblokir feed klaim rusak" → uji `step20 --scenarios B` → bukti `scenario_B.json` 9/9 → kesimpulan terbatas pada skenario yang diuji.
- **Referensi:** template slide 11 (Part 9).

## Slide 13 — Eight assessment areas, weighted score out of 5
- **Learning objective:** mengetahui delapan kategori E1–E8, bobotnya, dan cara menghitung skor.
- **Penjelasan:** tabel identik dengan `M8_Technical_Assessment_Rubric.md` §1/§3 dan sheet Weights di scorecard (slide gabungan dari dua slide lama "Eight areas" dan "Weighted score"). Skor akhir = Σ(skor 1–5 × bobot); contoh perhitungan 4,30 (ILLUSTRATIVE) ada di rubrik §4. Target ≥ 4,0 hanya bila dikonfirmasi silabus resmi.

## Slide 14 — What lowers a score — in either rubric
- **Learning objective:** mengetahui pengurang nilai yang selalu berlaku dan pemetaan dua rubrik.
- **Penjelasan:** pengurang LAB M8.5: komponen konseptual diklaim berjalan; mode LLM tidak disebut; angka LAB/referensi disajikan sebagai hasil sendiri. Tidak dipenalti: layanan opsional tidak tersedia — tetapi tanpa kredit eksekusi. Pemetaan LAB ↔ E1–E8 dari rubrik §6.

## Slide 15 — Discussion (1/2): data, SQL, quality and AI
- **Learning objective:** melatih penalaran teknis dengan bukti.
- **Pertanyaan:** rerun tanpa duplikat · watermark setelah reconciliation · grain/join SQL AI · anomali tetap dipublikasi · skor IF negatif · saran LLM yang ditolak + mode.
- **Suggested answer:** lihat Trainer guide §6 (trainer only). Siapkan bukti dari run Anda sendiri.
- **Referensi:** LAB M8.4 (contoh pertanyaan trainer).

## Slide 16 — Discussion (2/2): operations, governance, production
- **Pertanyaan:** retry vs stop · data yang tidak boleh masuk prompt · kontrol tersulit · 100× / near-real-time · syarat Cloud Composer · komponen yang butuh HA.
- **Suggested answer:** lihat Trainer guide §6 (trainer only).

## Slide 17 — Feedback: specific, evidenced, prioritised
- **Learning objective:** memberi dan menerima feedback yang dapat ditindaklanjuti.
- **Penjelasan:** kekuatan → celah → rekomendasi → prioritas; klasifikasi cacat / risiko / trade-off / opsional. Contoh feedback ILLUSTRATIVE ada di notes.
- **Referensi:** `M8_Project_Feedback_Template.md`.

## Slide 18 — Five labels for every limitation
- **Learning objective:** memakai klasifikasi `known_limitations.md` §1.
- **Penjelasan:** EXISTING IMPLEMENTATION (rekonsiliasi 4 dari 11 tabel, SC-4) · DEMONSTRATION (tombol Streamlit sinkron, SC-8) · SIMULATION (LOCAL_LOG, IN-2; OFFLINE_MOCK, LL-1) · PROPOSED ENHANCEMENT (drift monitoring MI-10; Cloud Composer IN-10) · PRODUCTION RECOMMENDATION (Alertmanager receiver, TLS, secret manager; MI-11/13/14). Dua label terakhir = **tidak ada di repository**.
- **Common question:** "Ada folder Docker/Kafka di repo, berarti sudah jalan?" — Tidak; ada kode ≠ dieksekusi (ME-1, ME-2 BLOCKED).

## Slide 19 — Workshop vs production (1/2): data and platform
- **Learning objective:** membandingkan implementasi workshop dengan arsitektur production-ready.
- **Penjelasan:** baris Data, Database, Orchestration, Streaming, Backup dari `known_limitations.md` §10. Kolom tengah = ada di repo (ACTUAL EVIDENCE); kolom kanan = rekomendasi, tidak ada di repo.

## Slide 20 — Workshop vs production (2/2): AI, ops, security
- **Penjelasan:** baris LLM (REAL_API hanya via OpenRouter, LL-2), Models (tanpa validation set, MP-3), Observability (alert hanya di UI, Grafana anonim Viewer; IN-1, SE-4), Security (`.env`, guard SQL berbasis teks; SE-9, SQ-3), UI.

## Slide 21 — Opportunities: start from the problem, not the model
- **Learning objective:** menyaring ide penerapan AI dengan empat pertanyaan di slide (versi lengkap tujuh di notes). Semua contoh hipotetis.

## Slide 22 — Final Presentation delivered — what improves next
- **Learning objective:** menutup M8; mengumpulkan presentasi, scorecard, feedback.

## Slide 23 — References
- Rujukan eksternal hanya mendukung prinsip evaluasi. Lihat `M8_Reference_Register.md`.

---

# Template kelompok — `M8_Participant_Final_Presentation_Template.pptx` (13 slide)

Setiap slide bagian memuat: label section `Part n · <nama> · Kerangka §x`, judul placeholder, kotak prompt dalam
[kurung], pita **EVIDENCE REQUIRED** dengan tag evidence, dan footer `Source: [run_id · evidence file path]`.

| # | Slide | Bagian | Tag evidence | Bukti yang diminta |
|---|---|---|---|---|
| 1 | Read first: how to fill this template | panduan (hapus) | — | lima langkah; label IMPLEMENTED / CONCEPTUAL / MOCK |
| 2 | Read first: label and cite every piece of evidence | panduan (hapus) | empat tag | pola footer run_id + file + field |
| 3 | [Group name] — [business problem in one line] | Part 1 | EXPECTED OUTPUT | M7 worksheet §1–2 (prediksi) |
| 4 | End-to-end architecture | Part 2 | ACTUAL EVIDENCE | run_id per kotak IMPLEMENTED; skeleton diagram yang bisa diedit |
| 5 | Data flow for run [run_id] | Part 3 | ACTUAL EVIDENCE | tabel rekonsiliasi + watermark sebelum/sesudah |
| 6 | How we built it | Part 4 | ACTUAL EVIDENCE | command + file + modifikasi M7.13 dan buktinya |
| 7 | Data quality | Part 5 | ACTUAL EVIDENCE | rule gagal, severity, keputusan gate |
| 8 | AI integration | Part 6 | ACTUAL EVIDENCE | matriks AI-assisted SQL / DETECT / ENRICH / DIAGNOSE; mode |
| 9 | Monitoring | Part 7 | ACTUAL EVIDENCE | screenshot LIVE/RECORDED; attempt task |
| 10 | Governance | Part 8 | ACTUAL EVIDENCE | 3 kontrol + 1 celah; `cek.py M6` |
| 11 | Execution evidence | Part 9 | EXPECTED vs ACTUAL | `checks` scenario JSON; normal + gagal |
| 12 | Challenges & lessons learned | Part 10–11 | ACTUAL EVIDENCE | error / check gagal per tantangan |
| 13 | From workshop to production | Part 12 | PROPOSED ONLY | celah nyata (Gap Analysis Part B, `known_limitations.md` §10–11) |
