# M3 — Data Quality & Anomaly Detection · Panduan Mengajar Trainer

Modul: Day 1 · M3 · 13.00–14.30 (90 menit) · Applied AI Enterprise Training Program — AI for Data Engineering · MSIG Life × MAXY Academy
Deck: `M3_Data_Quality_and_Anomaly_Detection_MSIG.pptx` (40 slide; speaker notes identik dengan bagian 10 dokumen ini). Versi Bahasa Indonesia: `M3_Data_Quality_and_Anomaly_Detection_MSIG_ID.pptx` (layout, nomor slide, dan notes sama; hanya teks slide diterjemahkan).

> Semua data, skenario, dan arsitektur adalah SINTETIS. Jangan menyebutnya sebagai lingkungan produksi atau data nasabah MSIG Life. Jangan membuka `02_Synthetic_Data/trainer_only/`, folder `kunci/`, atau file `.env` di proyektor.

## 1. Prinsip mengajar

**"Understand the data. Define what is acceptable. Detect what is unusual. Protect downstream systems."**

Jangan membuka modul dengan algoritma atau library Python. Mulai dari risiko bisnis (pipeline hijau, data salah), lalu fondasi (dimensi, level, invalid vs unusual), lalu profiling → rules → statistik → ML → training vs inference → gate. Setiap konsep penting mengikuti pola: masalah bisnis → konsep → kenapa perlu → cara kerja → input/output → posisi di pipeline → contoh asuransi → keterbatasan → implementasi di proyek.

Pesan jujur yang wajib tersampaikan: **di proyek ini detektor statistik robust (median + MAD per hari-minggu) mengungguli Isolation Forest.** AI bukan otomatis lebih baik; keputusan memakai ML harus berbasis bukti.

## 2. Alur cerita lengkap (deck 40 slide)

1. **Pembuka** (slide 1–2): pertanyaan sentral, lima tujuan belajar + posisi M3 di pipeline, rencana 90 menit (notes).
2. **Konteks bisnis** (3): pipeline hijau tetap bisa menerbitkan data salah (evidence full load V1 + masalah data yang disimulasikan).
3. **Fondasi kualitas data** (4–7): fitness for use + tujuh dimensi (level penilaian di notes); invalid ≠ unusual; **lima kontrol yang sering tertukar**; satu batch nyata (skenario B) melewati kelimanya.
4. **Checkpoint** (8): empat checkpoint; rekonsiliasi 17.191 = 374 + 151 + 16.666.
5. **Profiling** (9–10): profiling mendeskripsikan, metrik DQ; dari temuan ke rule yang disetujui (+ peran GenAI).
6. **Rule-based validation** (11–17): jenis rule (SQL vs Python vs GX di notes); **anatomi rule** (kode + data contoh); **CLM_LATE_REPORTING** (kriteria Lab M3.3; late ≠ invalid ≠ fraud); GX; **kebijakan severity + eskalasi**; **worked example B**.
7. **Statistik** (18–19): baseline + jenis anomali (grafik nyata); **z-score vs robust z (masking)**.
8. **AI / Isolation Forest** (20–26): kapan ML relevan + tujuan deteksi; fitur dan grain; **split kronologis (410 hari)**; mekanisme + parameter; **pembalikan tanda decision_function**; **threshold dari kuantil**; distribusi skor aktual.
9. **Training, inference, evaluasi** (27–30): dua fase; **worked example C**; **kinerja + keterbatasan**; kalibrasi threshold (59 / 27 / 7 hari).
10. **Gate** (31–32): **kode decide_gate()** (anomali tidak pernah masuk gate); matriks rule × anomali + quarantine (skenario A/B/C di notes).
11. **Demo** (33–35) → **knowledge check** (36) → **praktik terpandu** (37) → **checklist** (38) → **ringkasan + M4** (39) → referensi (40).

## 3. Alokasi waktu (jalur 90 menit, 40 slide)

| Bagian | Slide | Menit |
|---|---|---:|
| Introduction | 1–2 | 2,5 |
| A. Business Context | 3 | 2 |
| B. Data Quality Fundamentals | 4–7 | 8,5 |
| C. Quality Checkpoints | 8 | 2 |
| D. Data Profiling | 9–10 | 4,5 |
| E. Rule-Based Validation | 11–17 | 15 |
| F. Statistical Anomaly Detection | 18–19 | 4,5 |
| G. Ai-Based Anomaly Detection | 20 | 2 |
| H. Feature Engineering | 21–22 | 4 |
| I. Isolation Forest | 23–26 | 7,5 |
| J. Training vs Inference | 27–28 | 4,5 |
| K. Evaluation | 29–30 | 3,5 |
| L. Quality Gate & Quarantine | 31–32 | 3,5 |
| N. Demonstration | 33–35 | 0 |
| Knowledge Check | 36 | 3 |
| N. Guided Practice | 37 | 20 |
| O. Data Quality Checklist | 38 | 1,5 |
| P. Summary | 39 | 1,5 |
| References | 40 | 0 |
| **Total** | | **90** |

Slide referensi (40) = 0 menit live. Slide demo 33–35 dijalankan **di dalam** slot praktik 20 menit (slide 37), tidak menambah waktu. Menit per slide sama dengan baris DURASI di speaker notes.
Jika terlambat: ringkas slide 11 (rule types) dan 26 (histogram) menjadi satu kalimat; jadikan Demo 2 cukup membaca hasil evidence (slide 28) tanpa menjalankan step12; knowledge check (slide 36) cukup 3 pertanyaan.
Deck diringkas dari 58 menjadi 40 slide (GUIDE ADDENDUM 3, 13 Des 2026); detail slide yang digabung ada di speaker notes slide pengganti (blok 'DETAIL TAMBAHAN') dan di bagian 10 dokumen ini.

## 4. Panduan demonstrasi dan praktik (20 menit, slide 33–35 dan 37)

| Menit | Aktivitas | Siapa | Perintah / file (terverifikasi di LAB.md) | Yang ditunjukkan |
|---|---|---|---|---|
| 0–3 | Demo 1a · profiling | Trainer | `python 06_Data_Quality_Anomaly_Detection/step08_profile_data.py --mode minimal` | buka `outputs/profiling/claims_full.html`: alert imbalance, skewness, missing claim_type, kolom RESTRICTED tidak diprofil |
| 3–6 | Demo 1 · rules + gate (slide 33) | Trainer | `python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py --run-type FULL` | gate `PASS_WITH_WARNINGS`; `outputs/dq/data_quality_checklist.md`; query `monitoring.dq_results` |
| 6–15 | Latihan M3.3 · rule baru | Peserta | lengkapi `17_Praktikum/M3_Data_Quality_Anomaly/latihan/m3_rule_baru.py`; tambahkan baris `MSIG_EXTRA_RULES` ke `.env` lokal (jangan tampilkan `.env`); `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1`; `python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py` | rule CLM_LATE_REPORTING muncul di checklist (uji coba LAB.md: 11 klaim, gate tetap PASS_WITH_WARNINGS) |
| 15–18 | Demo 2 · skor anomali + review (slide 34) | Trainer | step11 `--activate` **sebelum kelas**; di kelas `python 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py` + SELECT read-only `monitoring.anomaly_results` | 27 Jul: robust 13,333 ditandai, IF −0,052 tidak; run tetap SUCCESS → PENDING_REVIEW |
| 18–20 | Demo 3 · batch diblok (slide 35) + cek | Semua | `cat 13_Infrastructure/runtime/runs/inc_20261211T072342_b14c06/gate.json`; `python 17_Praktikum/cek.py M3` | gate FAIL, 4 critical rules, 27 baris quarantine, 0 baris reconciliation; target LAB.md: 10 lulus |

Tindak lanjut: Latihan M3.4 (detektor Z-score tanpa look-ahead, `latihan/m3_detektor.py`). LAB.md dirancang ±90 menit; slot 20 menit hanya mencakup M3.3 secara hands-on. Solusi M3.3/M3.4 ada di folder `kunci/` — **hanya untuk trainer**, jangan diproyeksikan dan jangan disalin ke slide/notes.

Persiapan: Lab M1 selesai (warehouse terisi). Jalankan step11 `--activate` sekali sebelum kelas (menulis `governance.model_registry` dan mengganti model ACTIVE). Saat deck dibuat, model ACTIVE = v20261202064039 (threshold 0,047546); bila Anda melatih ulang, skor IF di slide 24–28 akan berbeda (skor robust `rules-v1` tidak berubah). Troubleshooting (LAB.md): "rule ikut dievaluasi pipeline" ❌ → baris `MSIG_EXTRA_RULES` belum ada atau incremental belum dijalankan; checklist "n/a (no rows)" → pakai `--run-type FULL` atau `--simulate 1`.

## 5. Fondasi yang perlu dikuasai trainer

### 5.1 Dimensi kualitas data
Completeness (nilai wajib ada) · Accuracy (sesuai fakta otoritatif — butuh pembanding eksternal) · Validity (format/domain/aturan) · Uniqueness (unik pada grain) · Consistency (record terkait sepakat) · Timeliness (tersedia saat dibutuhkan) · Referential integrity (rujukan valid). Klasifikasi berbeda antar standar (ISO/IEC 25012: 15 karakteristik).

### 5.2 Statistik
- Mean sensitif terhadap ekstrem; median robust. Contoh 5, 7, 8, 10, 500 → mean 106, median 8.
- z = (x − μ)/σ. Contoh 1.000 / 100 / 1.500 → z = 5. Batas: skew, masking, musiman, sampel kecil, σ = 0.
- IQR = Q3 − Q1; pagar Tukey Q1 − 1,5·IQR dan Q3 + 1,5·IQR. Proyek (581 hari): Q1 24, Q3 39, IQR 15, pagar atas 61,5.
- MAD = median |x − median|; robust z memakai 1,4826·MAD; ambang 3,5 (Iglewicz & Hoaglin).
- Proyek: skala = max(1,4826·MAD, √baseline). Skenario C (evidence 11 Des 2026): 27 Jul (116 − 36)/max(3,7; 6,0) = 13,33; 28 Jul (0 − 34,5)/max(4,45; 5,87) = −5,87 (skor tersimpan 5,874 = |z|). Z-score MA28 pada 28 Jul hanya −1,76 karena lonjakan 27 Jul ikut masuk jendela (masking).
- Catatan grafik slide 18: lonjakan ~116 dan hari nol di awal Juli (4–5 Jul) adalah injeksi skenario C dari run sebelumnya; evidence terbaru memakai 27–28 Jul.

### 5.3 Machine learning
- Supervised butuh label target; unsupervised tidak. Label anomali DQ jarang → Isolation Forest.
- Isolation Forest: potongan acak; anomali terisolasi dengan jalur pendek; ensemble 300 pohon; sub-sampel min(256, n).
- Skor scikit-learn: score_samples (lebih rendah = lebih abnormal); decision_function = score_samples − offset_ (offset −0,5 untuk contamination auto; negatif = outlier); predict −1/+1. Proyek: skor = −decision_function (lebih tinggi = lebih anomali), threshold = persentil 95 skor training.
- **Skor bukan probabilitas.**
- Training (offline, berversi, aktivasi terkontrol) ≠ inference (setiap run, fitur identik, hasil + model_version disimpan).
- Evaluasi: precision = TP/(TP+FP), recall = TP/(TP+FN), F1 = harmonik keduanya.

## 6. Glosarium

| Istilah | Penjelasan singkat |
|---|---|
| Fitness for use | Data cukup baik untuk tujuan tertentu |
| Data profiling | Observasi struktur, nilai, distribusi, relasi |
| Validation rule | Kondisi eksplisit yang harus dipenuhi data |
| Severity | INFO / WARNING / ERROR / CRITICAL — menentukan aksi |
| Quarantine | Menyimpan record gagal beserta alasannya, tidak dipublikasikan |
| Quality gate | Keputusan publikasi berbasis kebijakan |
| Expectation / Suite (GX) | Pernyataan deklaratif tentang data / kumpulan expectation |
| mostly (GX) | Proporsi minimal baris yang harus lolos |
| Batch metrics | Ringkasan per hari kedatangan (count, rates, amounts) |
| Baseline | Perilaku referensi dari histori |
| Point / contextual / collective anomaly | Satu titik / tergantung konteks / kumpulan |
| Robust statistics | Median, IQR, MAD — tahan terhadap ekstrem |
| Look-ahead | Memakai data masa depan saat menilai masa lalu (dilarang) |
| Feature grain | Arti satu baris data training (di sini: satu hari) |
| Contamination | Perkiraan proporsi outlier; 'auto' = offset −0,5 |
| Threshold calibration | Memilih batas alert berdasarkan bukti dan kapasitas |
| Precision / Recall / F1 | Ketepatan alert / cakupan anomali / keseimbangan |
| Model registry | Catatan versi model, hash, status aktif |

## 7. Miskonsepsi yang paling sering muncul

- "Job hijau berarti data benar." → Hanya berarti tidak ada error teknis.
- "Data quality = cleansing." → Cleansing satu aktivitas; koreksi otomatis bisa menyembunyikan masalah.
- "Profiling memutuskan data salah." → Profiling memberi observasi; rule yang memutuskan.
- "Outlier harus dibuang." → Diinvestigasi; klaim besar bisa sah.
- "Anomali = fraud." → Di M3 anomali adalah sinyal kualitas level batch.
- "GX success berarti tidak ada baris buruk." → Dengan mostly < 1, tidak; dan NULL tidak dinilai expectation in-set.
- "|z| > 3 berlaku universal." → Harus dikalibrasi.
- "ML selalu lebih baik dari statistik." → Bukti proyek menunjukkan sebaliknya.
- "Skor anomali = probabilitas." → Bukan.
- "Model harus dilatih ulang setiap run." → Tidak; training dan inference terpisah.
- "Skor anomali normal membatalkan pelanggaran kritis." → Tidak pernah.

## 8. Hal yang harus disampaikan dengan jujur (status proyek)

- Database yang dieksekusi: PostgreSQL 16 lokal. Target Supabase siap di kode tetapi **BLOCKED_BY_CREDENTIALS**.
- Isolation Forest lebih lemah daripada robust seasonal pada data ini (model ACTIVE v20261202064039: test F1 0,333 vs 0,889; full window 0,378 vs 0,600); test window hanya berisi 4 anomali (metrik sensitif).
- Evaluasi memakai ground truth sintetis trainer-only; tidak pernah dipakai untuk fitting atau threshold. Keberhasilan pada data sintetis ≠ kesiapan produksi.
- `outputs/anomaly/anomaly_model_evaluation.json` berasal dari retrain terakhir pada dataset v2 (model v20261211072558, threshold 0,0399) yang **tidak ada** di database ini; di sana IF test F1 0,571 vs robust 0,500. Disebut di slide 29 sebagai keterbatasan ("pemenang bisa berganti"). Grafik slide 18/20/26/30 dihitung ulang read-only dari `monitoring.batch_metrics` + model ACTIVE (`build/extract_m3_data.py`).
- Threshold di slide lama (0,0485) sudah dikoreksi ke model ACTIVE 0,0475.
- Alert cap: t_anomaly_inference hanya membuat alert untuk 20 anomali pertama; pada run C alert 27 Jul baru muncul di run berikutnya (WORKED_EXAMPLES C.6). Selalu cek `monitoring.anomaly_results`, bukan hanya alert.
- Gradual drift hampir tidak tertangkap detektor titik (≤ 6 dari 61 hari); butuh drift monitoring terpisah (konseptual).
- Quarantine: tabel menyimpan review_status dan resolved_at, tetapi **kolom owner dan alur koreksi-revalidasi per record belum diimplementasikan**. Reprocessing yang ada: level batch (watermark tidak dikomit saat gate FAIL).
- Angka per rule di slide profil/validasi berasal dari run `dag1_basic_etl__143409`; run lain menghasilkan angka sedikit berbeda.
- Ambang 5% eskalasi, 5× sum assured, dan kebijakan severity adalah **asumsi pelatihan**, bukan kebijakan MSIG.
- LOF, One-Class SVM, metode time-series: hanya konseptual.

## 9. Pertanyaan knowledge check dan jawaban (HANYA trainer)

Deck (termasuk speaker notes) ikut paket peserta, jadi jawaban hanya ada di sini.

### Knowledge check (slide 36) — Q1–Q3 (rules)
- **Q1 · Profil bilang claimed_amount 'highly skewed'. Blok batch?** Tidak. Profiling hanya mendeskripsikan; nilai klaim asuransi memang menceng (banyak klaim kecil, sedikit klaim besar). Yang memutuskan adalah rule yang disetujui (mis. amount > 0, ≤ 5× sum assured). Temuan profil adalah bahan menyusun/menyetel rule.
- **Cadangan · CLM_STATUS_VALID gagal 3 dari 200 baris?** 3/200 = 1,5% ≤ 5% dan 3 < 5 baris → tetap ERROR. Tiga baris QUARANTINED (disalin ke `staging.quarantine` dengan rule_id + reason), sisanya terbit; gate PASS_WITH_WARNINGS (bila tidak ada CRITICAL lain).
- **Q2 · CLM_STATUS_VALID gagal 30 dari 200?** 30/200 = 15% > 5% dan 30 ≥ 5 → eskalasi ke CRITICAL → gate FAIL → run BLOCKED, watermark tidak di-commit, batch ditahan (QUALITY_GATE_FAIL). Key: `data_quality.max_error_rate_before_critical` (0.05) di config.yaml; `block_on: [CRITICAL]` menentukan bahwa CRITICAL memblok; syarat ≥ 5 baris ada di kode `evaluate()`.
- **Q3 · Kenapa CLM_LATE_REPORTING WARNING + RECORD?** Terlambat melapor bisa sah (rawat inap panjang, dokumen menyusul) — itu sinyal ketepatan waktu, bukan data invalid atau bukti fraud; klaim tetap harus diproses. Data nyata: pada FULL run terbaru `full_20261213T043808_a3d34b`, 4.319 dari 18.559 klaim (23%) dilaporkan > 14 hari (pemeriksaan referensi cek.py M3, read-only). Sebagai ERROR + QUARANTINE, 23% > 5% akan naik ke CRITICAL dan **setiap** batch FULL diblok.
- **Cadangan · GX in-set 0 gagal padahal 85 claim_type kosong?** Expectation in-set GX tidak menilai NULL (NULL dihitung sebagai missing, bukan unexpected). Nilai kosong ditangkap custom rule CLM_TYPE_PRESENT (WARNING, RECORD; 85 gagal di checklist evidence) dan diterbitkan sebagai UNKNOWN.

### Knowledge check (slide 36) — Q4–Q6 (anomali & gate) + cadangan
- **Q4 · Skor IF −0,12: model salah? Hari anomali?** Tidak dan tidak. Skor proyek = −decision_function; negatif = sisi normal. Hanya skor > threshold (0,0475) yang ditandai. Skor juga bukan probabilitas.
- **Cadangan · 27 Jul robust 13,33 (flag), IF −0,052 (no flag): mana benar, batch bagaimana?** Keduanya hanya sinyal dengan skala berbeda. Robust membandingkan volume dengan median hari-sama (36) → sangat sensitif lonjakan; IF menilai 6 fitur sekaligus dan hanya log_count_ratio (1,151) yang ekstrem. Batch tetap terbit (run SUCCESS, gate PASS_WITH_WARNINGS); baris robust berstatus PENDING_REVIEW → manusia menginvestigasi (mis. kirim ulang? kampanye? kejadian massal?).
- **Cadangan · Setiap anomali harus FAIL?** Tidak. Anomali bisa sah (bencana, kampanye, libur panjang); memblok akan menunda klaim valid dan pembayaran. Precision robust di full window hanya 0,462 → banyak false positive. Karena itu anomali = review, rule = keputusan.
- **Cadangan · Threshold dari skor training, bukan label?** Label hampir tidak ada di produksi; memakai label untuk memilih threshold membuat evaluasi bias (kebocoran). Kuantil 0,95 = anggaran alert (~5% hari normal historis). Label sintetis hanya untuk evaluasi, trainer-only.
- **Q5 · 28 Jul (0 klaim) z-score MA28 hanya −1,76?** Masking: lonjakan 116 pada 27 Jul masuk jendela 28 hari sehingga MA 41,75 dan SD 23,75 (dari 18,8): (0 − 41,75)/23,75 = −1,76. Robust memakai median/MAD hari-sama (tahan satu hari ekstrem) dan selalu menandai volume 0.

### Q6 + pertanyaan ringkasan (slide 36 Q6, notes slide 39)
1. **Profiling vs validation?** Profiling mendeskripsikan kondisi data (observasi); validation mengevaluasi data terhadap aturan yang disetujui (keputusan).
2. **Klaim besar tidak selalu invalid?** Karena tidak melanggar aturan; hanya jarang (contoh klaim DEATH sebesar sum assured).
3. **Kapan threshold statistik cukup?** Indikator sedikit, pola stabil dan dipahami, histori terbatas, interpretabilitas penting — di proyek ini robust seasonal justru unggul.
4. **Q6 · Skor anomali normal membatalkan kegagalan kritis?** Tidak pernah; `decide_gate()` tidak membaca `monitoring.anomaly_results`.
5. **Kenapa skor bukan probabilitas?** Skor adalah ukuran relatif kemudahan isolasi dalam satu versi model, tidak dikalibrasi sebagai peluang.

### Contoh pilihan "tiga rule paling penting" (tugas LAB, slide 38 / Checklist B5)
1. **`CLM_POLICY_EXISTS` (ERROR, quarantine).** Klaim pada polis tak dikenal merusak laporan produk/polis dan rekonsiliasi keuangan; quarantine menyimpan bukti sambil sumber diperbaiki.
2. **`CLM_DUPLICATE_CLAIM_NUMBER` (WARNING, dedup).** Klaim terkirim ulang menggelembungkan jumlah dan nilai klaim; dedup pada business key menjaga total; baris yang dibuang tetap di quarantine untuk audit.
3. **`CLM_AMOUNT_POSITIVE` (ERROR, eskalasi ke CRITICAL).** Beberapa baris buruk = kasus terisolasi; di atas 5% masalahnya sistemik sehingga seluruh batch diblok (skenario B).

### Latihan M3.4
Solusi ada di `17_Praktikum/M3_Data_Quality_Anomaly/kunci/` — trainer-only; tidak disalin ke deck, notes, atau dokumen peserta.

---

## 10. Penjelasan per slide (sama dengan speaker notes)

### Slide 1 — M3 — Data Quality & Anomaly Detection
_Introduction · CORE · 0,5 menit_

- **TUJUAN:** Membuka M3 dan menyambungkan dengan M2.
- **KONSEP UTAMA & YANG DIJELASKAN:** M2 menunjukkan bahwa AI bisa membantu menulis, me-review, dan mengoptimasi SQL. Tetapi SQL yang benar tetap menghasilkan informasi salah jika datanya sendiri tidak lengkap, tidak valid, atau tidak konsisten. M3 menjawab pertanyaan: bagaimana kita tahu data yang mengalir di pipeline bisa dipercaya? Prinsip modul ada di empat kata pada cover: Understand the data (profiling), Define what is acceptable (rules), Detect what is unusual (statistik + AI), Protect downstream systems (quality gate).
- **KATA KUNCI YANG DITEKANKAN:** Semua data, skenario, dan arsitektur adalah SINTETIS untuk pelatihan, bukan data atau sistem produksi MSIG Life.
- **TRANSISI:** Mari lihat pertanyaan sentral dan rencana 90 menit.
- **PEMBUKA:** "Siapa di sini pernah melihat dashboard yang angkanya salah padahal job-nya hijau?"
- **TANYAKAN KE PESERTA:** minta satu contoh nyata (tanpa data rahasia).
- **DURASI:** 0,5 menit

### Slide 2 — What you will learn, and where M3 runs
_Introduction · Objectives · CORE · 2 menit_

- **TUJUAN:** Peserta tahu lima kemampuan yang diharapkan setelah M3, pertanyaan sentral modul, dan posisi M3 di pipeline.
- **PEMBUKA:** "M1 memindahkan data, M2 memastikan query benar. Sekarang: apakah data yang kita pindahkan layak dipercaya?"
- **CARA MEMBACA VISUAL:** lima tujuan di atas; alur bawah = task yang berjalan di SETIAP run: staging.stg_claims → profil + Great Expectations + custom rules → metrik batch + skor anomali → quality gate → warehouse atau quarantine. Bentuk node mengikuti legenda yang sama di semua modul.
- **TANYAKAN KE PESERTA:** "Dari lima kotak ini, mana yang boleh menghentikan publikasi?" (dibahas di slide 6 dan 31).
- **MISKONSEPSI:** "Profiling dan anomaly detection ikut memblok data" — tidak; hanya gate (berdasarkan rule) yang memutuskan.
- RENCANA 90 MENIT: konteks & fondasi ±17 menit · profiling & rules ±25 · statistik & AI ±25 · gate ±3,5 · praktik 20 (termasuk tiga demo) · penutup ±3.
- **TRANSISI:** Mulai dari risiko bisnis: pipeline hijau belum tentu data benar.
- DETAIL TAMBAHAN (dipindah dari slide yang digabung, versi 58 slide #2, #3):
- **KONSEP UTAMA & YANG DIJELASKAN:** Silabus resmi M3 hanya dua butir: data profiling dan anomaly detection with AI. Rule-based validation dan statistik dimasukkan sebagai fondasi pendukung agar peserta tahu kapan AI tepat dan bagaimana AI melengkapi kontrol konvensional. Tiga pendekatan: (1) Profiling — memahami data; (2) Rule-based validation — mendefinisikan apa yang dapat diterima; (3) Anomaly detection — mendeteksi yang tidak biasa. Ketiganya bertemu di Data Quality Gate yang memutuskan publish, quarantine, atau block. Output resmi: Data Quality Checklist.
- **ALASAN FUNDAMENTAL:** Pipeline bisa sukses dieksekusi tetapi mengirim data yang salah. Karena itu kontrol kualitas harus menjadi bagian pipeline, bukan pekerjaan manual setelahnya.
- **KATA KUNCI YANG DITEKANKAN:** Understand → Define → Detect → Protect.
- **TANYAKAN KE PESERTA:** "Dari delapan kotak di atas, mana yang paling sering dilupakan tim Anda?"
- **MISKONSEPSI:** "Data quality = cleansing" — cleansing hanya satu aktivitas.
- **KONSEP:** Bacakan lima tujuan secara singkat. Tekankan tujuan 1 (lima kontrol yang sering tertukar) dan 3 (anomali memicu review, bukan penolakan) — dua miskonsepsi paling umum.
- **TANYAKAN KE PESERTA:** "Dari lima kotak ini, mana yang menurut Anda boleh menghentikan publikasi?" (jawaban dibahas di slide 6 dan 31).
- **MISKONSEPSI:** "Profiling dan anomaly detection ikut memblok data" — tidak; hanya gate (berdasarkan rule) yang memutuskan.
- **DURASI:** 2 menit

### Slide 3 — A green pipeline can still publish wrong data
_A. Business Context · CORE · 2 menit_

- **TUJUAN:** Peserta paham bahwa status run SUCCESS (M4) dan query benar (M2) belum menjamin data benar (M3).
- **CARA MEMBACA:** kiri = evidence full load V1: run SUCCESS, tetapi 374 klaim dikarantina dan 151 duplikat dibuang sebelum 16.666 terbit. Kanan = masalah data yang disimulasikan proyek dan jumlah baris gagal pada run dag1_basic_etl__143409 (17.633 baris dievaluasi). Baris bawah = siapa yang terdampak di hilir (ilustratif).
- **TANYAKAN KE PESERTA:** "Kalau duplikat lolos, angka apa di dashboard yang salah?" (jumlah dan total nilai klaim menggelembung).
- **TRANSISI:** Lalu apa arti 'kualitas data'?
- DETAIL TAMBAHAN (dipindah dari slide yang digabung, versi 58 slide #4, #5):
- **KONSEP UTAMA & YANG DIJELASKAN:** Mulai dari M2: SQL yang benar secara logika dan efisien tetap bisa menghasilkan angka salah jika input-nya salah. Contoh: query total klaim per produk benar, tetapi ada klaim dikirim ulang dua kali; total menjadi terlalu besar. Jelaskan empat pertanyaan berbeda: (1) Apakah query benar? (M2). (2) Apakah data benar? (M3). (3) Apakah pipeline berhasil dijalankan? (M4 — status SUCCESS hanya berarti tidak ada error teknis). (4) Apakah informasi bisa dipercaya untuk keputusan bisnis? Hanya jika ketiganya terpenuhi.
- **ALASAN FUNDAMENTAL:** Database dan orchestrator hanya memeriksa sintaks, tipe, dan error teknis. Mereka tidak tahu bahwa claim_number yang sama dikirim dua kali, atau bahwa klaim merujuk ke polis yang tidak ada.
- **CONTOH ASURANSI / PROYEK:** Bukti proyek: full load V1 berstatus SUCCESS. Dari 17.191 klaim yang diekstrak, 374 dikarantina dan 151 duplikat dibuang, sehingga 16.666 dipublikasikan. Seandainya tidak ada kontrol kualitas, ratusan baris bermasalah itu akan masuk warehouse dengan status SUCCESS yang sama.
- **KATA KUNCI YANG DITEKANKAN:** A pipeline can execute successfully while delivering incorrect data.
- **MISKONSEPSI UMUM:** 'Kalau job hijau, datanya benar.' Salah: hijau hanya berarti tidak ada exception.
- **PERTANYAAN PESERTA & JAWABAN:** 'Bukankah constraint database sudah cukup?' — Constraint (NOT NULL, FK) membantu, tetapi banyak aturan bisnis (klaim ≤ 5× sum assured, tanggal kejadian ≤ tanggal pengajuan, volume harian wajar) tidak bisa atau tidak praktis diekspresikan sebagai constraint, dan data staging sengaja dibuat longgar agar bisa diperiksa dulu.
- **TANYAKAN KE PESERTA:** "Siapa yang bertanggung jawab bila dashboard salah tetapi job SUCCESS?"
- **KONSEP UTAMA & YANG DIJELASKAN:** Data sintetis proyek sengaja diinjeksi masalah kualitas yang terdokumentasi. Angka di tabel berasal dari checklist yang dihasilkan pipeline (run dag1_basic_etl__143409, 17.633 baris klaim dievaluasi). Bacakan dua atau tiga contoh saja, lalu fokus ke rantai dampak di bawah.
- **ALASAN FUNDAMENTAL:** Kesalahan di sumber menyebar: transformasi memprosesnya tanpa error, warehouse menyimpannya, dashboard menampilkannya, manajemen memutuskan berdasarkan angka itu. Semakin jauh ke hilir, semakin mahal memperbaikinya.
- **CONTOH ASURANSI / PROYEK:** Duplikat claim_number → total klaim terlalu besar di laporan klaim dan rekonsiliasi keuangan. Klaim ke polis tidak valid → join ke dim_policy hilang atau salah produk → loss ratio per produk salah. Missing batch → dashboard harian tampak 'turun' padahal datanya terlambat. Model ML yang dilatih pada data kotor mempelajari pola yang salah. Untuk pelaporan regulasi, angka harus bisa dijelaskan asal-usulnya.
- **KATA KUNCI YANG DITEKANKAN:** Masalah di tabel adalah hasil eksekusi proyek; dampak di sebelah kanan adalah konsekuensi umum (ilustratif).
- **MISKONSEPSI UMUM:** 'Masalah data itu urusan sistem sumber.' Sebagian ya, tetapi Data Engineer bertanggung jawab mendeteksi dan mencegah penyebarannya.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa angka di lab saya bisa sedikit berbeda?' — Setiap run dan versi data menghasilkan angka sedikit berbeda (misalnya LAB.md menunjukkan CLM_AMOUNT_POSITIVE 52 di run lain). Yang penting polanya.
- **TANYAKAN KE PESERTA:** "Masalah mana yang paling mahal bila lolos ke laporan regulator?"
- **DURASI:** 2 menit

### Slide 4 — Data quality = fitness for use, in 7 dimensions
_B. Data Quality Fundamentals · CORE · 2 menit_

- **TUJUAN:** Peserta memahami kualitas data sebagai 'fitness for use' dan tujuh dimensi yang diukur di proyek.
- **CARA MEMBACA TABEL:** per dimensi: contoh asuransi dan kontrol proyek yang mengukurnya. Accuracy butuh pembanding otoritatif (dokumen klaim) — tidak diotomasi di proyek; rekonsiliasi hanya membuktikan jumlah baris, bukan kebenaran nilai.
- LEVEL PENILAIAN (dipindah dari slide 'four levels'): field (claim_type kosong), record (incident_date > submission_date), dataset (duplikat claim_number, polis tak dikenal), batch (0 klaim dalam satu hari; 116 vs baseline 36).
- **TRANSISI:** Data yang tidak valid belum tentu tidak biasa — dan sebaliknya.
- DETAIL TAMBAHAN (dipindah dari slide yang digabung, versi 58 slide #6, #7, #8):
- **KONSEP UTAMA & YANG DIJELASKAN:** Kualitas data bukan sifat absolut. Data yang sama bisa cukup baik untuk satu keperluan dan tidak cukup untuk keperluan lain. Contoh: total klaim bulanan cukup untuk laporan eksekutif, tetapi tidak cukup untuk menilai risiko satu klaim karena detail per klaim hilang. Karena itu kualitas selalu diukur terhadap kebutuhan: definisi data, grain, kebutuhan ketepatan waktu, tingkat risiko, dan toleransi kesalahan.
- **ALASAN FUNDAMENTAL:** Wang & Strong (1996) menunjukkan bahwa bagi pengguna data, kualitas jauh lebih luas dari sekadar akurasi; konteks tugas menentukan apakah data cukup baik.
- **MEKANISME TEKNIS / STATISTIK:** Lima aktivitas: profiling = memahami kondisi data; validation = mengevaluasi data terhadap aturan; cleansing = mengoreksi; monitoring = mengamati terus-menerus; management = kebijakan, pemilik, proses perbaikan.
- **CONTOH ASURANSI / PROYEK:** Di proyek: synonym 'APPRVD' dipetakan ke 'APPROVED' saat transformasi (cleansing yang disetujui), tetapi klaim dengan polis tidak valid TIDAK dikoreksi otomatis — dikarantina untuk investigasi.
- **KATA KUNCI YANG DITEKANKAN:** Not every detected issue should be corrected automatically. Beberapa butuh investigasi, karantina, atau persetujuan pemilik bisnis.
- **MISKONSEPSI UMUM:** 'Data quality = data cleansing.' Cleansing hanya satu aktivitas, dan koreksi otomatis yang salah justru menyembunyikan masalah.
- **PERTANYAAN PESERTA & JAWABAN:** 'Siapa yang memutuskan data cukup baik?' — Pemilik data (business owner) bersama data governance; Data Engineer mengimplementasikan dan mengukurnya.
- **TANYAKAN KE PESERTA:** "Untuk laporan apa total klaim bulanan sudah cukup?"
- **KONSEP UTAMA & YANG DIJELASKAN:** Untuk setiap dimensi jelaskan: definisi, contoh asuransi, cara ukur, dan dampak. Completeness: claim_type kosong → laporan per jenis klaim tidak lengkap. Accuracy: apakah claimed_amount sama dengan dokumen klaim asli? Ini butuh sumber otoritatif atau rekonsiliasi; data tidak bisa membuktikan akurasinya sendiri. Validity: claim_status harus salah satu dari SUBMITTED, UNDER_ASSESSMENT, APPROVED, REJECTED, SETTLED. Uniqueness: satu claim_number satu klaim di grain klaim. Consistency: settled_amount tidak boleh lebih besar dari assessed_amount. Timeliness: data tersedia sebelum laporan pagi; proyek memakai freshness SLA 26 jam dan late_arrival_rate. Referential integrity: setiap klaim harus menunjuk polis yang ada dan valid.
- **ALASAN FUNDAMENTAL:** Dimensi memecah pertanyaan abstrak 'apakah data bagus?' menjadi pertanyaan yang bisa dihitung.
- **KATA KUNCI YANG DITEKANKAN:** Tidak ada satu klasifikasi universal. ISO/IEC 25012 punya 15 karakteristik; DAMA dan Wang & Strong mengelompokkan berbeda. Tujuh dimensi ini adalah set praktis untuk pipeline.
- **MISKONSEPSI UMUM:** 'Semua rule lulus berarti data akurat.' Akurasi hampir selalu membutuhkan pembanding eksternal.
- **PERTANYAAN PESERTA & JAWABAN:** 'Timeliness itu masalah data atau masalah pipeline?' — Keduanya; M3 mengukur dampaknya pada data (late arrival, missing batch), M4 memonitor pipeline-nya.
- **TANYAKAN KE PESERTA:** "Dimensi mana yang TIDAK bisa dibuktikan hanya dari data itu sendiri?" (accuracy).
- **KONSEP UTAMA & YANG DIJELASKAN:** Field-level memeriksa satu nilai. Record-level memeriksa hubungan antar kolom dalam satu baris. Dataset-level memeriksa hubungan antar baris atau antar tabel (duplikat, foreign key). Batch-level memeriksa perilaku keseluruhan kiriman data hari itu (volume, rate). Batch yang semua barisnya valid tetap bisa bermasalah, misalnya hanya berisi 0 klaim.
- **CONTOH ASURANSI / PROYEK:** Proyek: custom rules di quality.py bekerja di level field/record/dataset; GX memeriksa batch secara keseluruhan dengan toleransi 'mostly'; batch_metrics dan anomaly detection bekerja di level batch harian.
- **KATA KUNCI YANG DITEKANKAN:** Berbeda level → berbeda metrik → berbeda tindakan (quarantine baris vs hold batch).
- **TANYAKAN KE PESERTA:** "Bisakah semua baris valid tetapi batch tetap bermasalah?" (ya: 0 klaim atau 116 vs baseline 36).
- **CATATAN DATA:** angka batch diperbarui ke evidence skenario C terbaru (27 Juli 2026: 116 klaim vs baseline hari-sama 36).
- **DURASI:** 2 menit

### Slide 5 — Invalid is not the same as unusual
_B. Data Quality Fundamentals · CORE · 2 menit_

- **TUJUAN:** Perbedaan paling penting di modul ini.
- **KONSEP UTAMA & YANG DIJELASKAN:** Invalid = melanggar aturan yang disetujui; keputusannya deterministik (ya/tidak). Unusual = berbeda jauh dari perilaku historis; keputusannya probabilistik dan butuh investigasi. Dua hal ini independen: satu klaim dengan amount −1.000.000 mungkin tidak 'aneh' secara statistik jika banyak klaim kecil, tetapi tetap invalid. Sebaliknya klaim meninggal sebesar sum assured sangat besar dibanding klaim rawat jalan, tetapi sah.
- **ALASAN FUNDAMENTAL:** Kalau anomali diperlakukan sebagai error, kita akan menolak data sah. Kalau rule violation hanya dianggap 'anomali', kita akan mempublikasikan data yang jelas salah.
- **CONTOH ASURANSI / PROYEK:** Proyek: klaim DEATH/CRITICAL_ILLNESS sebesar sum assured membuat distribusi amount sangat miring (skewness 20,26 di profil). Itu valid. Rule CLM_AMOUNT_POSITIVE menangkap amount ≤ 0, yang invalid apa pun distribusinya.
- **KATA KUNCI YANG DITEKANKAN:** Invalid data is not always statistically unusual. Unusual data is not always invalid. Anomali bukan fraud.
- **MISKONSEPSI UMUM:** 'Anomaly detection = fraud detection.' Di M3 anomali adalah sinyal kualitas data di level batch; klasifikasi risiko klaim dibahas di M5.
- **PERTANYAAN PESERTA & JAWABAN:** 'Apakah anomali boleh memblokir publikasi?' — Di proyek ini tidak: anomali memicu review manusia (PENDING_REVIEW), tidak pernah auto-reject. Kebijakan lain mungkin, tetapi harus disetujui.
- **TRANSISI:** Di titik mana dalam pipeline kontrol-kontrol ini dijalankan?
- **PEMBUKA:** "Ini perbedaan paling penting di modul: invalid ≠ unusual."
- **TANYAKAN KE PESERTA:** "Klaim DEATH sebesar sum assured — invalid atau unusual?"
- **DURASI:** 2 menit

### Slide 6 — Five controls that are often confused
_B. Data Quality Fundamentals · CORE · 2,5 menit_

- **TUJUAN:** Peserta bisa membedakan lima kontrol yang paling sering tertukar.
- **PEMBUKA:** "Lima kata ini sering dipakai bergantian di rapat: schema check, profiling, validation, anomaly, gate. Di proyek ini masing-masing punya tugas, file, output, dan konsekuensi berbeda."
- KONSEP (baca per baris, kolom 'On failure' paling penting):
- - Schema validation: membandingkan kolom/tipe landing dengan data contract (msig_de/contracts.py). Kolom hilang atau tipe salah = breaking → task gagal dan run berhenti. Kolom tambahan = WARNING.
- - Profiling: deskripsi untuk manusia (YData). Tidak ada keputusan; alert YData bukan pelanggaran rule.
- - DQ validation: 33 custom rule per baris + 22 expectation GX per batch. Hasil di monitoring.dq_results; baris yang gagal diberi action.
- - Anomaly detection: menilai perilaku satu HARI kedatangan dibanding histori. Hasil di monitoring.anomaly_results dengan review_status PENDING_REVIEW. Tidak pernah memblok.
- - Quality gate: satu keputusan per batch dari hasil rule (custom + GX).
- **CONTOH:** Klaim bernilai negatif → DQ validation (CLM_AMOUNT_POSITIVE). Hari dengan 0 klaim → anomaly detection. Kolom claim_type hilang dari file → schema validation.
- **TANYAKAN KE PESERTA:** "Klaim meninggal sebesar sum assured, sangat besar. Kontrol mana yang bereaksi?" (profiling melihatnya sebagai outlier; rule tidak gagal bila ≤ 5× sum assured; anomaly mungkin menaikkan median harian).
- **MISKONSEPSI:** "Kalau GX success, berarti tidak ada baris buruk" — GX memakai toleransi mostly; baris buruk tetap dikarantina oleh custom rule.
- **TRANSISI:** Lihat satu batch nyata melewati kelimanya.
- **CATATAN:** kolom 'Output' dipindah ke notes: schema → laporan drift; profiling → HTML + alert; DQ → monitoring.dq_results; anomaly → monitoring.anomaly_results; gate → PASS · PASS_WITH_WARNINGS · FAIL.
- **DURASI:** 2,5 menit

### Slide 7 — One real batch through the five controls
_B. Data Quality Fundamentals · CORE · 2 menit_

- **TUJUAN:** Melihat lima kontrol bekerja pada satu batch nyata, dalam urutan task pipeline yang sebenarnya.
- **PEMBUKA:** "Ini batch skenario B, 26 Juli 2026 (simulasi): sistem upstream mengirim klaim dengan nilai negatif dan status di luar domain."
- **KONSEP:** Baca kiri ke kanan sesuai urutan task di msig_de/pipeline.py: schema_validation (task ke-4) lolos; profile (task ke-7) hanya membuat ringkasan; great_expectations (task ke-8) menemukan 13 dari 72 nilai tak terduga pada claimed_amount dan claim_status (expectation CRITICAL, mostly 0.95 → gagal); anomaly_inference (task ke-10) menulis alert WARNING abnormal_batch_detected; quality_gate menjalankan custom rules (evaluate) lalu decide_gate. Custom rule CLM_AMOUNT_POSITIVE dan CLM_STATUS_VALID gagal 13/72 = 18,06% > 5% → naik dari ERROR ke CRITICAL → FAIL.
- **HASIL:** run BLOCKED; 27 baris quarantine (satu baris per kombinasi record × rule; 14 klaim unik); satu baris penahan batch QUALITY_GATE_FAIL; watermark tidak di-commit sehingga run recovery mengekstrak ulang perubahan yang sama dan SUCCESS setelah upstream diperbaiki.
- **SUMBER:** scenario_B.json (gate, critical_rules 4, quarantined_records 27) dan WORKED_EXAMPLES.md Example B langkah 3–15.
- **TANYAKAN KE PESERTA:** "Seandainya alert anomali tidak muncul, apakah keputusan gate berubah?" (tidak — gate hanya membaca dq_results).
- **MISKONSEPSI:** "Baris yang valid di batch ini tetap terbit" — tidak; gate FAIL menahan seluruh batch, termasuk 54 baris VALID.
- **TRANSISI:** Di mana saja kontrol ini ditempatkan sepanjang pipeline M1? Empat checkpoint.
- **CATATAN:** node = task schema_validation (4), profile (7), great_expectations (8), anomaly_inference (10), quality_gate (evaluate + decide_gate). Contoh record: claim 18145, claimed_amount −250.774.000, status RECEIVED → QUARANTINED.
- **DURASI:** 2 menit

### Slide 8 — Four quality checkpoints in every run
_C. Quality Checkpoints · CORE · 2 menit_

- **TUJUAN:** Peserta tahu di mana kontrol kualitas ditempatkan.
- **KONSEP UTAMA & YANG DIJELASKAN:** Proyek punya 19 task di main pipeline. Kelompokkan ke empat checkpoint. CP1 (setelah ekstraksi): apakah sumber tersedia, tabel ada, kolom wajib ada — kolom hilang dianggap breaking dan menghentikan run. CP2 (setelah transformasi): transformasi sendiri bisa menimbulkan error (ingat fan-out di M2), jadi profiling dan validasi dijalankan pada staging. CP3 (sebelum publikasi): metrik batch, inference anomali, dan quality gate memutuskan publikasi. CP4 (setelah publikasi): rekonsiliasi membuktikan tidak ada baris yang hilang, lalu watermark baru di-commit.
- **ALASAN FUNDAMENTAL:** Validasi awal mencegah masalah struktur dan kelengkapan menyebar. Write ke database yang berhasil tidak membuktikan dataset lengkap atau benar; karena itu ada verifikasi pasca-publikasi.
- **MEKANISME TEKNIS / STATISTIK:** Persamaan rekonsiliasi: extracted = quarantined + deduplicated + published. Bukti V1 klaim: 17.191 = 374 + 151 + 16.666, selisih 0, status PASS.
- **KATA KUNCI YANG DITEKANKAN:** Pre-publication prevention vs post-publication verification. Tidak semua check harus ada di setiap checkpoint.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa watermark di-commit paling akhir?' — Jika publikasi atau rekonsiliasi gagal, watermark tidak maju sehingga data yang sama diekstrak ulang di run berikutnya (safe recovery, M1).
- **TRANSISI:** Checkpoint 2 dimulai dengan memahami data: profiling.
- **PEMBUKA:** "Empat checkpoint, bukan satu pemeriksaan besar di akhir."
- **TANYAKAN KE PESERTA:** "Kenapa watermark hanya di-commit setelah rekonsiliasi?"
- **DURASI:** 2 menit

### Slide 9 — Profiling describes; it does not decide
_D. Data Profiling · CORE · 2,5 menit_

- **TUJUAN:** Peserta membedakan metadata, profiling, dan metrik kualitas, dan tahu bahwa profiling tidak memutuskan.
- **CARA MEMBACA:** kiri = temuan profil YData pada sampel 8.000 klaim (skewness tinggi, rata-rata jauh dari tipikal, status tidak seimbang, claim_id unik); kanan = temuan yang diubah menjadi metrik DQ pada run dag1_basic_etl__143409.
- **TRANSISI:** Bagaimana temuan profil menjadi rule yang disetujui?
- DETAIL TAMBAHAN (dipindah dari slide yang digabung, versi 58 slide #13, #14, #15, #16):
- **KONSEP UTAMA & YANG DIJELASKAN:** Urutan mengajar: (1) kenapa kita perlu memahami kondisi data sebelum menulis aturan; (2) tiga jenis profiling; (3) bedakan dengan metadata dari M2. Metadata menjawab 'kolom apa, tipe apa, relasi apa' tanpa membaca isi. Profiling membaca nilai: berapa yang kosong, berapa nilai unik, bagaimana distribusinya.
- **ALASAN FUNDAMENTAL:** Kita tidak bisa menulis aturan yang masuk akal tanpa mengetahui kondisi data. Tetapi profiling hanya memberi observasi: '0,5% claim_type kosong' bukan keputusan bahwa itu salah.
- **CONTOH ASURANSI / PROYEK:** Struktural: claims punya 12 kolom yang diprofil, claim_id unik 100%. Konten: claimed_amount sangat miring. Relasi: apakah setiap policy_id di klaim ada di policies (join cardinality N:1).
- **KATA KUNCI YANG DITEKANKAN:** Metadata describes structure; profiling examines values. Profiling ≠ validation.
- **MISKONSEPSI UMUM:** 'Kalau profiling menandai outlier, berarti datanya salah.' Tidak — outlier statistik bisa sah.
- **TANYAKAN KE PESERTA:** "'0,5% claim_type kosong' — itu observasi atau keputusan?"
- **KONSEP UTAMA & YANG DIJELASKAN:** Mulai dari contoh lima klaim: 5, 7, 8, 10, dan 500 juta. Mean = (5+7+8+10+500)/5 = 106 juta; median = 8 juta. Satu klaim besar menarik mean jauh dari nilai tipikal. Itulah yang terjadi di data klaim asuransi: klaim meninggal atau penyakit kritis bernilai sebesar sum assured.
- **MEKANISME TEKNIS / STATISTIK:** Count/frequency/percentage → volume dan proporsi kategori. Min/max → batas fisik dan nilai tak mungkin. Mean → rata-rata, sensitif terhadap ekstrem. Median → nilai tengah, robust. SD → seberapa jauh sebaran dari mean (juga sensitif terhadap ekstrem). Quantile/IQR → sebaran robust (Q1, Q3). Distribution → bentuk (miring, multimodal). Correlation → dua variabel bergerak bersama; tidak membuktikan sebab-akibat (contoh: jumlah klaim dan jumlah polis aktif berkorelasi karena keduanya bergantung pada ukuran portofolio).
- **CONTOH ASURANSI / PROYEK:** Data proyek: profil YData menandai claimed_amount 'highly skewed (γ1 = 20,26)'. Rata-rata dari mean harian ≈ Rp134,3 juta, sedangkan median harian tipikal ≈ Rp9,1 juta. Detektor anomali proyek sengaja memakai median karena alasan ini.
- **KATA KUNCI YANG DITEKANKAN:** Untuk data finansial yang miring, median dan quantile lebih bisa dipercaya daripada mean dan SD.
- **MISKONSEPSI UMUM:** 'Correlation tinggi berarti satu kolom menyebabkan kolom lain.'
- **PERTANYAAN PESERTA & JAWABAN:** 'Apakah kita harus membuang outlier?' — Tidak secara otomatis. Outlier diinvestigasi; jika sah, dipertahankan.
- **TANYAKAN KE PESERTA:** "Mana yang lebih jujur menggambarkan klaim tipikal?"
- **CATATAN DATA:** statistik kedatangan harian diperbarui dari monitoring.batch_metrics (581 hari, read-only 2026-12-13).
- **KONSEP UTAMA & YANG DIJELASKAN:** Setiap metrik harus punya: definisi, rumus, unit (%), denominator (nilai yang layak dievaluasi), interpretasi, dan batasan. Missing-value rate = jumlah nilai kosong yang seharusnya terisi / total nilai yang layak × 100%. Hitung bersama: 85 / 17.633 = 0,48%.
- **MEKANISME TEKNIS / STATISTIK:** Duplicate rate: definisi duplikat harus mengikuti grain. Profil YData melaporkan 'Duplicate rows 0' karena membandingkan seluruh kolom; tetapi di grain bisnis ada 153 claim_number yang dikirim ulang (claim_id berbeda, claim_number sama). Kalau definisinya salah, metriknya menyesatkan.
- **CONTOH ASURANSI / PROYEK:** Validity rate claim_status 99,90%; referential integrity 98,74%. Rate kecil tetap berarti ratusan klaim.
- **KATA KUNCI YANG DITEKANKAN:** Denominator dan grain menentukan arti metrik.
- **MISKONSEPSI UMUM:** '0,5% itu kecil, abaikan.' Tergantung dampak: 85 klaim tanpa jenis membuat laporan per jenis klaim tidak lengkap.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa denominator 17.633 bukan 17.191?' — Run berbeda: 17.633 adalah baris yang dievaluasi pada run dag1; 17.191 adalah yang diekstrak pada full load V1 evidence. Selalu sebutkan run-nya.
- **TANYAKAN KE PESERTA:** "Duplikat menurut YData 0, menurut bisnis 153 — mana yang benar?" (tergantung grain).
- **KONSEP UTAMA & YANG DIJELASKAN:** Screenshot adalah laporan asli dari proyek (claims_full.html). Baca bersama: 8.000 baris sampel (bukan seluruh 17 ribu), 40 sel kosong (claim_type 7.960 dari 8.000 terisi), 0 duplicate rows (ingat: berbeda dengan duplikat bisnis di claim_number). Alert claim_status 'highly imbalanced' — wajar karena sebagian besar klaim sudah SETTLED; ini observasi, bukan error. claimed_amount: mean Rp123,7 juta, maksimum Rp16,7 miliar, 10 nilai nol.
- **ALASAN FUNDAMENTAL:** Kolom RESTRICTED (nama, NIK, email, telepon, alamat, rekening bank, diagnosis) dikecualikan sebelum profiling, karena laporan HTML bisa membocorkan nilai yang paling sering muncul.
- **MEKANISME TEKNIS / STATISTIK:** Mode minimal mematikan komputasi mahal (korelasi, interaksi) dan direkomendasikan untuk data besar; mode full lebih lengkap tetapi lebih berat. Proyek: minimal untuk empat tabel, full untuk claims dan policies dengan sampel 8.000. Chi-square dimatikan karena masalah kompatibilitas scipy (tercatat di PROJECT_STATUS).
- **KATA KUNCI YANG DITEKANKAN:** Kapan full, kapan sampel, kapan metrik ringan: full untuk eksplorasi awal dataset baru; sampel untuk tabel besar; metrik ringan in-pipeline (task 'profile' menghitung completeness dan null rate setiap run).
- **MISKONSEPSI UMUM:** 'Tipe data yang ditebak YData pasti benar.' claim_id ditebak 'Real number' padahal itu identifier.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa minimum claimed_amount 0, padahal ada rule amount > 0?' — Profil dibuat dari versi staging terbaru; nilai 0 tetap ada di staging dan justru ditangkap rule CLM_AMOUNT_POSITIVE lalu dikarantina. Profiling melihat, rule memutuskan.
- **TANYAKAN KE PESERTA:** "Kenapa diagnosis_code tidak ada di laporan?" (RESTRICTED dibuang sebelum profiling).
- **DURASI:** 2,5 menit

### Slide 10 — From a profiling finding to an approved rule
_D. Data Profiling · CORE · 2 menit_

- **TUJUAN:** Peserta tahu alur dari temuan profil ke rule yang disetujui, dan peran GenAI.
- **CARA MEMBACA:** lima langkah: temuan → investigasi (sumber? proses? sejak kapan?) → keputusan bisnis (wajib untuk penggunaan ini?) → rule disetujui (ID, severity, action, owner, versi) → validasi otomatis di setiap run. Dua contoh hasil keputusan berbeda.
- **GENAI:** boleh menyusun draf rule dari metadata/profil yang disetujui dan me-review kata-kata rule; tidak boleh menciptakan rule tanpa persetujuan atau menegakkannya otomatis. Hook proyek: MSIG_EXTRA_RULES memuat rule tambahan dari file lokal tepercaya; ID harus unik dan severity valid.
- **TRANSISI:** Jenis rule apa saja yang ada di katalog proyek?
- DETAIL TAMBAHAN (dipindah dari slide yang digabung, versi 58 slide #17, #21):
- **KONSEP UTAMA & YANG DIJELASKAN:** Contoh: profil menemukan claim_type kosong. Pertanyaan Data Engineer: apakah kolom ini wajib untuk proses bisnis? Jawabannya datang dari pemilik bisnis, bukan dari data. Di proyek, keputusan (asumsi pelatihan) adalah WARNING + RECORD: baris tetap dipublikasikan dengan claim_type UNKNOWN dan dicatat. Sebaliknya claim_id kosong tidak bisa diterima sama sekali.
- **ALASAN FUNDAMENTAL:** Data historis bisa sudah mengandung error. Jika kita membuat rule 'claimed_amount ≤ maksimum historis', kita mengesahkan kesalahan masa lalu dan menolak klaim sah yang lebih besar.
- **KATA KUNCI YANG DITEKANKAN:** Historical observation ≠ business rule. Rule harus disetujui, didokumentasikan, berversi.
- **PERTANYAAN PESERTA & JAWABAN:** 'Bolehkah AI mengusulkan rule dari profil?' — Boleh sebagai draft untuk direview; tidak boleh langsung di-enforce tanpa persetujuan.
- **TANYAKAN KE PESERTA:** "Siapa yang berhak memutuskan claim_type wajib atau tidak?"
- **KONSEP UTAMA & YANG DIJELASKAN:** Rule teknis bisa diturunkan dari kontrak data dan tipe kolom. Rule bisnis butuh pemilik: siapa yang memutuskan bahwa klaim boleh sampai 5× sum assured? Rule bisnis harus didefinisikan, disetujui, didokumentasikan, diberi versi, diuji, dimonitor, dan direview ketika proses klaim berubah.
- **ALASAN FUNDAMENTAL:** Rule yang salah lebih berbahaya daripada tidak ada rule, karena memberikan rasa aman palsu atau mengkarantina data sah.
- **CONTOH ASURANSI / PROYEK:** Lab M3.3: kebutuhan bisnis 'klaim dilaporkan > 14 hari setelah kejadian' → WARNING + RECORD (bukan data salah). Peserta menambahkannya lewat hook MSIG_EXTRA_RULES; pipeline memvalidasi bahwa rule_id unik dan severity sah.
- **KATA KUNCI YANG DITEKANKAN:** AI can draft; humans approve; the pipeline enforces.
- **PERTANYAAN PESERTA & JAWABAN:** 'Apa bedanya dengan M2?' — M2: AI menulis SQL dari metadata yang disetujui. M3: AI boleh membantu merumuskan rule, tetapi keputusan rule tetap milik bisnis.
- **TANYAKAN KE PESERTA:** "Bolehkah GenAI langsung menambahkan rule ke pipeline?" (tidak: AI drafts, humans approve, pipeline enforces).
- **MISKONSEPSI:** "Rule yang lebih ketat selalu lebih aman" — rule salah bisa mengkarantina data sah.
- **DURASI:** 2 menit

### Slide 11 — Rule types in the project catalog
_E. Rule-Based Validation · CORE · 1,5 menit_

- **TUJUAN:** Peserta mengenali sembilan jenis rule dan contohnya di katalog proyek.
- SQL VS PYTHON VS GX (dipindah dari slide opsional): SQL = di dalam database, terbaik untuk tabel besar dan rekonsiliasi (BATCH_METRICS_SQL, rekonsiliasi); custom Python = logika lintas tabel dan aksi (quarantine, dedup) — 33 rule + gate; Great Expectations = definisi deklaratif standar dengan hasil terstruktur — 22 expectation, mostly, meta.severity. Pipeline enterprise biasanya menggabungkan ketiganya.
- **TRANSISI:** Seperti apa satu rule di kode?
- DETAIL TAMBAHAN (dipindah dari slide yang digabung, versi 58 slide #18, #24):
- **KONSEP UTAMA & YANG DIJELASKAN:** Rule deterministik tidak butuh training: kondisi terpenuhi atau tidak. Telusuri grid: schema (kolom wajib ada), completeness, uniqueness pada grain, range, domain (himpunan nilai sah), pattern (format), cross-field (logika antar kolom), referential integrity (rujukan ke tabel lain), reconciliation (source vs target).
- **CONTOH ASURANSI / PROYEK:** CLM_AMOUNT_VS_SUM_ASSURED (klaim ≤ 5× sum assured) dan CLM_AMOUNT_ABOVE_SA_WARN (> 1,1× sum assured = WARNING) adalah ASUMSI PELATIHAN, bukan kebijakan MSIG. Referential rule di proyek berjalan berurutan parent → child sehingga cascade terdeteksi: klaim pada polis yang dikarantina ikut dikarantina.
- **KATA KUNCI YANG DITEKANKAN:** Bedakan approved business requirement dan illustrative training assumption.
- **MISKONSEPSI UMUM:** 'Range rule = outlier rule.' Range rule berasal dari aturan bisnis; outlier berasal dari statistik.
- **TANYAKAN KE PESERTA:** "CLM_LATE_REPORTING (Lab M3.3) masuk jenis yang mana?" (cross-field / timeliness).
- **KONSEP UTAMA & YANG DIJELASKAN:** SQL cocok untuk pemeriksaan set-based di database dan rekonsiliasi (tidak memindahkan data). Python cocok untuk logika bisnis kompleks dan aksi (quarantine, dedup). GX cocok untuk definisi standar yang bisa dipakai ulang dan hasil terstruktur. Pipeline enterprise biasanya memakai ketiganya.
- **ALASAN FUNDAMENTAL:** Tidak ada satu alat yang terbaik untuk semua jenis check; pilih berdasarkan lokasi data, kompleksitas logika, dan kebutuhan pelaporan.
- **TANYAKAN KE PESERTA:** "Rekonsiliasi paling murah dikerjakan di mana?" (SQL di database).
- **DURASI:** 1,5 menit

### Slide 12 — Anatomy of a rule in msig_de/quality.py
_E. Rule-Based Validation · CORE · 2 menit_

- **TUJUAN:** Peserta bisa membaca satu definisi rule dan tahu arti setiap field.
- **PEMBUKA:** "Setiap rule di proyek adalah satu objek Rule dengan enam field. Kalau Anda bisa membaca satu, Anda bisa membaca 33."
- CARA MEMBACA KODE (bertahap): (1) baris 'rule_id' = nama stabil, muncul di monitoring.dq_results, staging.quarantine, dan kolom _dq_issues di staging; (2) 'severity' = seberapa serius, menentukan konsekuensi; (3) 'action' = apa yang terjadi pada baris yang gagal; (4) 'check' = fungsi yang mengembalikan Series boolean, True pada baris yang GAGAL. Lalu tunjuk contoh CLM_AMOUNT_POSITIVE: tabel claims, ERROR, QUARANTINE, gagal bila claimed_amount kosong atau ≤ 0.
- **ISTILAH:** 'Rule fired' = check() bernilai True untuk sebuah baris; rule_id ditambahkan ke _dq_issues baris itu. Argumen d = DataFrame staging tabel tersebut untuk run ini; r = reference set dari warehouse (mis. policy_ids) ditambah baris valid batch ini (_extend_refs).
- **TANYAKAN KE PESERTA:** "Kenapa check mengembalikan True untuk baris yang gagal, bukan yang lolos?" (agar jumlah gagal = fail.sum()).
- **MISKONSEPSI:** "Severity dan action itu sama" — tidak: CLM_DUPLICATE_CLAIM_NUMBER berseverity WARNING tetapi action DEDUP.
- **TRANSISI:** Lihat apa yang terjadi pada lima baris contoh.
- **DURASI:** 2 menit

### Slide 13 — Rule anatomy on sample data: fired → gate
_E. Rule-Based Validation · CORE · 2 menit_

- **TUJUAN:** Peserta mengikuti satu batch kecil dari rule fired → severity → action → quarantine → eskalasi → keputusan gate.
- **PEMBUKA:** "Lima klaim, empat rule berbeda. Mari kita jalankan evaluate() di kepala."
- **CARA MEMBACA:** Ini CONTOH ILUSTRATIF (bukan data proyek), tetapi logikanya persis kode quality.evaluate():
- - 9001 lolos semua rule → VALID.
- - 9002 claimed_amount negatif → CLM_AMOUNT_POSITIVE (ERROR, QUARANTINE) → QUARANTINED, disalin ke staging.quarantine.
- - 9003 status PENDING tidak ada di domain {SUBMITTED, UNDER_ASSESSMENT, APPROVED, REJECTED, SETTLED} → CLM_STATUS_VALID → QUARANTINED.
- - 9004 claim_type kosong → CLM_TYPE_PRESENT (WARNING, RECORD) → status WARNING, tetap terbit (allow_warnings: true).
- - 9005 claim_number sama dengan 9001 → CLM_DUPLICATE_CLAIM_NUMBER (WARNING, DEDUP) → DUPLICATE; baris disalin ke quarantine untuk audit, yang dipertahankan claim_id terkecil.
- **ESKALASI:** 1/5 = 20% memang > 5%, tetapi syarat kedua (minimal 5 baris gagal) tidak terpenuhi, jadi tetap ERROR. Ini mencegah batch kecil diblok karena satu baris.
- **GATE:** tidak ada CRITICAL; ada ERROR dan WARNING yang gagal → PASS_WITH_WARNINGS.
- **TANYAKAN KE PESERTA:** "Berapa baris yang masuk staging.quarantine?" (3: dua QUARANTINE + satu DEDUP).
- **MISKONSEPSI:** "WARNING berarti baris ditahan" — tidak, WARNING terbit dan dicatat.
- **TRANSISI:** Siapa yang memutuskan severity sebuah rule? Itu keputusan bisnis.
- **CATATAN:** * 9005 mengirim ulang claim_number milik 9001; yang dipertahankan claim_id terkecil.
- **DURASI:** 2 menit

### Slide 14 — Lab M3.3 CLM_LATE_REPORTING: recorded, not rejected
_E. Rule-Based Validation · Lab M3.3 · CORE · 2,5 menit_

- **TUJUAN:** Peserta memahami perilaku rule CLM_LATE_REPORTING (Lab M3.3) sebelum mengerjakannya, tanpa melihat solusi kode.
- **PEMBUKA:** "Unit klaim ingin tahu klaim yang dilaporkan lebih dari 14 hari setelah kejadian. Apakah itu data salah?"
- KRITERIA (dari LAB.md M3.3): selisih hari = submission_date − incident_date; gagal (rule fired) bila > 14; tepat 14 bukan terlambat; tanggal kosong tidak dianggap gagal; rule_id, table, severity WARNING dan action RECORD sudah ditentukan di template dan tidak boleh diubah.
- CARA MEMBACA TABEL (contoh ILUSTRATIF): A dan B lolos (B tepat 14 hari = batas). C (15 hari) dan D (79 hari) fired → status WARNING, tetap terbit, tercatat di monitoring.dq_results dan checklist. E tanggal kejadian kosong → tidak gagal untuk rule ini. F: incident setelah submission → selisih negatif, rule ini tidak fired, tetapi rule lain CLM_INCIDENT_BEFORE_SUBMISSION (ERROR, QUARANTINE) yang menangkapnya. Satu baris bisa memicu beberapa rule.
- KENAPA WARNING + RECORD: keterlambatan pelaporan bisa sah (pasien dirawat lama, dokumen menyusul). Itu sinyal ketepatan waktu dan bahan analisis proses, bukan bukti data invalid dan bukan bukti fraud. Klaim tidak masuk staging.quarantine karena rule ini.
- CARA MENGAKTIFKAN (LAB.md): lengkapi TODO di latihan/m3_rule_baru.py; tambahkan baris MSIG_EXTRA_RULES di .env lokal; jalankan step05 --simulate 1 lalu step10; validasi dengan python 17_Praktikum/cek.py M3. Jangan menampilkan folder kunci/ atau .env di proyektor.
- **TANYAKAN KE PESERTA:** "Apa yang terjadi pada batch kalau rule ini diberi ERROR + QUARANTINE?" (diskusikan; jawaban dan angka nyata ada di panduan trainer).
- **MISKONSEPSI:** "Rule fired = latihan saya salah" — tidak; '❌ fail' di checklist berarti ada klaim terlambat.
- **TRANSISI:** Bagaimana framework deklaratif seperti Great Expectations menuliskan rule?
- **DURASI:** 2,5 menit

### Slide 15 — Great Expectations: declarative batch checks
_E. Rule-Based Validation · CORE · 2 menit_

- **TUJUAN:** Peserta paham konsep GX tanpa menghafal API.
- **KONSEP UTAMA & YANG DIJELASKAN:** Bedakan tiga hal: mendefinisikan expectation (pernyataan deklaratif tentang data), mengeksekusinya pada batch tertentu, dan menafsirkan hasilnya. Di proyek dipakai GX Core 1.6.4 dengan context ephemeral (tidak disimpan ke file), Data Source pandas, Data Asset dataframe, Batch Definition 'whole dataframe', satu Expectation Suite per tabel, lalu batch.validate(suite). Severity disimpan di meta.
- **MEKANISME TEKNIS / STATISTIK:** 'mostly' = proporsi minimal baris yang harus lolos. claimed_amount: 20 baris gagal dari 17.633 (0,11%) → expectation tetap success karena lebih dari 95% lolos. Ini sengaja: GX menangani masalah sistemik level batch; baris individual ditangani custom rule yang mengkarantina.
- **CONTOH ASURANSI / PROYEK:** Jebakan nyata: ExpectColumnValuesToBeInSet untuk claim_type melaporkan 0 gagal, padahal 85 nilai kosong. Expectation tipe 'column map' tidak menilai NULL; completeness harus diperiksa dengan expectation not-null atau custom rule (CLM_TYPE_PRESENT).
- **KATA KUNCI YANG DITEKANKAN:** GX adalah framework validasi deterministik, bukan algoritma AI. Jangan mencampur API GX 0.x (validator, checkpoint lama) dengan 1.x.
- **MISKONSEPSI UMUM:** 'success: true berarti tidak ada baris buruk.' Dengan mostly < 1, tidak.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa tidak semua rule ditulis di GX?' — Rule lintas tabel yang butuh data referensi warehouse (misalnya polis valid) lebih mudah di custom Python; GX dipakai untuk kontrak batch yang deklaratif.
- **TRANSISI:** Kapan memakai SQL, Python, atau GX? (slide opsional)
- **PEMBUKA:** "Great Expectations: deklaratif, per batch, dengan toleransi mostly."
- **TANYAKAN KE PESERTA:** "Kalau 20 baris di luar rentang tetapi success = true, apakah baris itu terbit?" (tidak — custom rule mengkarantinanya).
- **DURASI:** 2 menit

### Slide 16 — Severity policy and escalation to CRITICAL
_E. Rule-Based Validation · CORE · 2,5 menit_

- **TUJUAN:** Peserta memahami aturan eskalasi ERROR → CRITICAL dan dua syaratnya.
- **PEMBUKA:** "Satu klaim negatif = record buruk. Delapan belas persen klaim negatif = sistem upstream rusak. Kode harus bisa membedakan keduanya."
- **CARA MEMBACA KODE:** (1) fail = Series boolean dari check(); (2) n_fail dan rate = jumlah dan proporsi gagal; (3) severity awal = severity rule; (4) baris yang disorot: bila severity ERROR DAN rate > max_error_rate_before_critical (0,05 di config.yaml) DAN n_fail ≥ 5 → CRITICAL. Severity setelah eskalasi yang ditulis ke dq_results; severity awal disimpan di details.base_severity.
- **CONTOH:** Kartu 1 dan 2 adalah EVIDENCE run B (inc_20261211T072342_b14c06): CLM_POLICY_EXISTS 1/72 tetap ERROR; CLM_AMOUNT_POSITIVE 13/72 = 18,06% naik ke CRITICAL. Kartu 3 ILUSTRATIF: 4 dari 50 = 8%, tetapi kurang dari 5 baris → tetap ERROR.
- KENAPA ADA SYARAT 5 BARIS: tanpa itu, batch kecil (mis. 10 klaim) akan diblok hanya karena 1 baris buruk (10%).
- **TANYAKAN KE PESERTA:** "Di file mana angka 5% diatur, dan apakah berlaku untuk rule WARNING?" (config.yaml › data_quality; tidak, hanya ERROR).
- **MISKONSEPSI:** "CRITICAL hanya bisa ditulis manual di definisi rule" — CRITICAL juga bisa hasil eskalasi.
- **TRANSISI:** Lihat seluruh hasil run B dan keputusan gate-nya.
- KEBIJAKAN SEVERITY (config.yaml › data_quality, asumsi pelatihan; dipindah dari slide 'severity policy'): INFO dicatat; WARNING dicatat dan baris terbit (allow_warnings: true); ERROR baris dikarantina, naik ke CRITICAL bila > 5% dan ≥ 5 baris gagal; CRITICAL → gate FAIL, publikasi diblok. Contoh hasil validasi run dag1_basic_etl__143409: CLM_PK_NOT_NULL 0 gagal; CLM_POLICY_EXISTS 222 (1,26%) → quarantine; CLM_STATUS_VALID 18 (0,10%); CLM_DUPLICATE_CLAIM_NUMBER 153 → dedup; CLM_TYPE_PRESENT 85 → record → gate PASS_WITH_WARNINGS. Lolos semua rule hanya membuktikan data memenuhi cek yang didefinisikan, bukan bahwa data sempurna.
- **DURASI:** 2,5 menit

### Slide 17 — Worked example B: 13 of 72 fail, batch blocked
_E. Rule-Based Validation · CORE · 2,5 menit_

- **TUJUAN:** Membaca hasil validasi nyata sebuah batch yang diblok, dari rule sampai tindak lanjut.
- **PEMBUKA:** "Ini bukti, bukan ilustrasi: run inc_20261211T072342_b14c06, skenario B."
- **CARA MEMBACA TABEL:** kolom Base severity = severity di definisi rule/expectation; Final severity = setelah eskalasi. Dua custom rule ERROR gagal 13/72 = 18,06% → CRITICAL. Dua expectation GX yang memang CRITICAL juga gagal (13 nilai tak terduga; mostly 0.95 tidak terpenuhi). CLM_POLICY_EXISTS hanya 1 baris → tetap ERROR (baris dikarantina). CLM_AMOUNT_ABOVE_SA_WARN = WARNING, hanya dicatat.
- GATE (gate.json, ditulis pipeline.t_quality_gate dari return decide_gate): decision FAIL, 4 critical_rules (2 custom + 2 GX berprefix GX:), 27 quarantined_records (satu baris per record × rule; 14 klaim unik), policy = salinan blok data_quality config saat run.
- **TINDAK LANJUT:** gate_branch → quarantine_batch (penanda *batch* QUALITY_GATE_FAIL), incident + diagnosis LLM + human review (M5/M6). commit_watermark tidak dijalankan dan tidak ada baris reconciliation; run recovery memakai low watermark yang sama sehingga data tidak hilang.
- **TANYAKAN KE PESERTA:** "Kenapa 54 baris VALID di batch ini juga tidak terbit?" (gate FAIL menahan seluruh batch).
- **MISKONSEPSI:** "27 quarantined = 27 klaim" — 27 baris quarantine untuk 14 klaim unik (claim 18145 muncul dua kali karena dua rule).
- **TRANSISI:** Cek pemahaman bagian rules sebelum masuk anomali.
- **DURASI:** 2,5 menit

### Slide 18 — Baselines: what normal looks like for each day
_F. Statistical Anomaly Detection · CORE · 2 menit_

- **TUJUAN:** Peserta memahami baseline historis, threshold tetap vs dinamis, dan tiga jenis anomali.
- **PEMBUKA:** "Biasanya ~32 klaim per hari. Hari ini 116 — kirim ulang atau kejadian massal? Besok 0 — feed hilang?"
- **CARA MEMBACA CHART:** biru = kedatangan klaim harian; gelap = rata-rata 28 hari sebelumnya; abu = MA + 3 SD; oranye = median hari-sama 4 minggu. 27 Juli (116) menembus pita atas; 28 Juli (0) jatuh jauh di bawah baseline 34,5. Kartu kanan: threshold tetap ditentukan bisnis, threshold dinamis dihitung dari histori. Kotak bawah: point (satu hari ekstrem), contextual (normal di hari Senin, aneh di hari Minggu → baseline hari-sama), collective (drift +60% selama 61 hari tanpa satu hari pun ekstrem).
- **CATATAN DATA:** lonjakan (~116) dan hari nol di awal Juli (4–5 Jul) yang terlihat di chart adalah injeksi skenario C dari run SEBELUMNYA (data sintetis dijalankan ulang); evidence terbaru memakai 27–28 Juli.
- **TRANSISI:** Bagaimana mengukur 'seberapa jauh' dari normal? Z-score vs robust z.
- DETAIL TAMBAHAN (dipindah dari slide yang digabung, versi 58 slide #29, #30):
- **KONSEP UTAMA & YANG DIJELASKAN:** Chandola dkk. (2009) membedakan tiga jenis. Point: satu observasi menyimpang. Contextual: menyimpang dalam konteks tertentu (hari dalam minggu, akhir bulan). Collective: kumpulan observasi yang bersama-sama tidak biasa, walau masing-masing tampak normal.
- **CONTOH ASURANSI / PROYEK:** Proyek: lonjakan 116 klaim (point); baseline per hari-minggu (contextual) karena volume klaim punya pola mingguan; gradual drift +60% selama 61 hari (collective) yang hampir tidak tertangkap detektor titik — dokumentasi proyek menyarankan drift monitoring terpisah.
- **KATA KUNCI YANG DITEKANKAN:** Observasi yang normal di satu konteks bisa abnormal di konteks lain.
- **TANYAKAN KE PESERTA:** "Drift +60% selama 61 hari — kenapa sulit ditangkap detektor titik?"
- **CATATAN DATA:** contoh point diperbarui ke 27 Juli 2026 (116 vs baseline 36, scenario_C.json).
- **KONSEP:** Baseline = perilaku referensi dari hari-hari SEBELUMNYA (shift(1), tanpa look-ahead). Threshold tetap ditentukan bisnis (contoh proyek: rate kualitas > 10% di robust_seasonal). Threshold dinamis dihitung dari histori dan bergerak bersama data — tidak butuh ML.
- **MASKING:** setelah lonjakan, SD 28 hari ikut membesar sehingga pita atas melebar; hari ekstrem berikutnya lebih sulit ditandai. Itu alasan slide 'z-score is masked'.
- **CATATAN DATA:** nilai 19–24 Juli identik (37 klaim) karena simulator dijalankan berulang dengan seed tetap oleh test — artefak data sintetis, bukan bug pipeline (WORKED_EXAMPLES C.6).
- **TANYAKAN KE PESERTA:** "Kenapa baseline hari-sama (oranye) lebih masuk akal untuk klaim daripada rata-rata 28 hari?" (pola mingguan: Minggu sepi, Senin ramai).
- **MISKONSEPSI:** "Histori otomatis bersih" — histori bisa sudah berisi anomali dan mencemari baseline.
- **DURASI:** 2 menit

### Slide 19 — Z-score vs robust z: masking on 28 Jul
_F. Statistical Anomaly Detection · CORE · 2,5 menit_

- **TUJUAN:** Peserta melihat langsung kenapa proyek memakai baseline robust per hari-minggu, bukan z-score rata-rata bergerak.
- **PEMBUKA:** "Dua detektor, dua hari yang sama. Satu menangkap keduanya, satu melewatkan hari tanpa klaim."
- **CARA MEMBACA:** Rumus di atas sama dengan kode statistical_detectors(): moving_average_zscore = (x − MA28)/SD28 dengan MA dan SD dari 28 hari SEBELUMNYA (shift(1)); robust_seasonal = (x − median 4 hari-sama sebelumnya) / max(1,4826·MAD, √baseline).
- 27 Juli: (116 − 39.07) / 18.78 = 4,10 > 3 → keduanya menandai. 28 Juli: (0 − 41.75) / 23.75 = −1,76 → z-score TIDAK menandai, karena lonjakan sehari sebelumnya ikut masuk jendela 28 hari dan membesarkan SD (18,8 → 23,8). Ini contoh 'masking'. Robust: (0 − 34,5)/max(4,45; 5,87) = −5,87 → ditandai (dan volume 0 selalu ditandai).
- **SUMBER ANGKA:** dihitung ulang read-only pada 2026-12-13 dari monitoring.batch_metrics (sama dengan skor yang tersimpan di monitoring.anomaly_results dan scenario_C.json: robust 13,333 dan 5,874).
- **TANYAKAN KE PESERTA:** "Kalau Anda on-call dan hanya memakai z-score, apa yang terjadi besok pagi?" (feed hilang tidak terdeteksi).
- **MISKONSEPSI:** "|z| > 3 berlaku universal" — ambang harus dikalibrasi, dan baseline yang tercemar membuat ambang apa pun gagal.
- **TRANSISI:** Kapan statistik cukup, dan kapan ML bisa menambah nilai?
- Z-SCORE & ROBUST (dipindah dari slide Z-score dan robust statistics): z = (x − μ)/σ; contoh ilustratif μ 1.000, σ 100, x 1.500 → z = 5. Batas z-score: distribusi menceng, masking oleh nilai ekstrem, pola mingguan, sampel kecil, σ = 0. IQR global 581 hari: Q1 24, median 32, Q3 39, IQR 15, pagar atas 61,5 → 116 jauh di luar (proyek: rolling_iqr 28 hari sebelumnya). Robust: 27 Jul skala max(1,4826×2,5 = 3,71; √36 = 6,00) = 6,00 → (116 − 36)/6,00 = 13,33; 28 Jul skala max(4,45; 5,87) = 5,87 → (0 − 34,5)/5,87 = −5,87. Ambang 3,5 mengikuti Iglewicz & Hoaglin (modified z-score). Latihan M3.4 (detektor tanpa look-ahead): ikuti hint di LAB.md; solusi hanya untuk trainer.
- **DURASI:** 2,5 menit

### Slide 20 — When statistics are enough, and when ML helps
_G. Ai-Based Anomaly Detection · CORE · 2 menit_

- **TUJUAN:** Peserta tahu kapan statistik cukup, kapan ML menambah nilai, dan bahwa tujuan deteksi M3 adalah level batch.
- **CARA MEMBACA CHART:** setiap titik = satu hari batch (567 hari setelah warm-up), sumbu x = log_count_ratio, sumbu y = fitur kedua. Titik merah = ditandai Isolation Forest (model ACTIVE v20261202064039; 25 hari). Titik merah di tengah awan = kombinasi fitur yang aneh, bukan satu nilai ekstrem — itu nilai tambah multivariat.
- **TUJUAN DETEKSI:** record-level (klaim individual) bukan M3 (→ M5); batch-level = yang diimplementasikan; pipeline-level (durasi run, kegagalan) → M4. Data quality anomaly detection ≠ klasifikasi risiko fraud.
- **TRANSISI:** Model butuh fitur. Apa satu baris data training?
- DETAIL TAMBAHAN (dipindah dari slide yang digabung, versi 58 slide #34, #35):
- **KONSEP UTAMA & YANG DIJELASKAN:** Univariate = satu metrik, satu threshold. Multivariate = beberapa metrik dinilai bersama. Sebuah batch bisa normal di setiap metrik secara terpisah tetapi kombinasinya jarang terjadi (misalnya volume sedikit rendah DAN median amount sedikit tinggi DAN late arrival naik).
- **ALASAN FUNDAMENTAL:** ML memberi nilai saat aturan per metrik sulit ditulis. Tetapi ML butuh data representatif, fitur yang baik, kalibrasi, dan evaluasi.
- **KATA KUNCI YANG DITEKANKAN:** Not every anomaly problem needs AI. Di proyek ini, statistik robust justru lebih baik (lihat evaluasi).
- **CATATAN DATA:** scatter dihitung ulang read-only pada 2026-12-13 dengan model ACTIVE v20261202064039 (567 hari setelah warm-up; 25 hari ditandai IF).
- **TANYAKAN KE PESERTA:** "Titik merah di tengah awan — kenapa ditandai?" (kombinasi atau fitur rate yang tidak tampil di dua sumbu ini).
- **KONSEP UTAMA & YANG DIJELASKAN:** Model di proyek menilai BATCH harian, bukan klaim individual. Ia menjawab: 'apakah kiriman klaim hari ini berperilaku tidak biasa?' Bukan: 'apakah klaim ini fraud?' Klasifikasi risiko klaim (Logistic Regression vs Random Forest) adalah use case M5 dan bersifat supervised dengan label yang dikunci tanggal.
- **ALASAN FUNDAMENTAL:** Label anomali kualitas data jarang tersedia: insiden jarang terjadi, jarang dicatat rapi, dan definisinya berubah. Karena itu pendekatan unsupervised dipilih. Label sintetis (trainer-only) hanya dipakai untuk evaluasi, tidak pernah untuk training atau threshold.
- **KATA KUNCI YANG DITEKANKAN:** Data quality anomaly detection ≠ fraud risk classification.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kalau unsupervised, apakah tidak perlu evaluasi?' — Tetap perlu; tanpa evaluasi kita tidak tahu apakah skor bermakna.
- **TANYAKAN KE PESERTA:** "Apakah model M3 bisa dipakai mendeteksi fraud per klaim?" (tidak; itu tujuan lain, M5).
- **DURASI:** 2 menit

### Slide 21 — Features: one row per arrival day
_H. Feature Engineering · CORE · 2 menit_

- **TUJUAN:** Peserta paham bahwa model belajar dari metrik batch, bukan dari baris klaim.
- **KONSEP UTAMA & YANG DIJELASKAN:** Batch = semua klaim yang TIBA pada satu hari kalender (created_at, zona Asia/Jakarta). Dengan definisi kedatangan, feed yang hilang atau terlambat terlihat sebagai penurunan lalu lonjakan. Metrik dihitung dengan SQL, lalu Python membuat fitur yang sadar musiman.
- **ALASAN FUNDAMENTAL:** Grain menentukan jumlah observasi training: belasan ribu klaim hanya menjadi ~581 hari (567 setelah warm-up). Data mentah besar tidak otomatis berarti data training banyak. Dengan ~410 hari training, model harus sederhana dan evaluasi harus hati-hati.
- **MEKANISME TEKNIS / STATISTIK:** log_count_ratio = log((count + 1)/(baseline + 1)); nol berarti sama dengan baseline, positif = lebih tinggi, negatif = lebih rendah. Median dipakai, bukan mean, karena mean harian didominasi klaim besar (heavy tail). Semua baseline memakai shift(1): hari yang dinilai tidak ikut menghitung baseline-nya sendiri.
- **CONTOH ASURANSI / PROYEK:** Bayangkan 1 juta klaim selama setahun → tetap sekitar 365 observasi harian.
- **KATA KUNCI YANG DITEKANKAN:** Training data harus mewakili perilaku referensi; histori bisa terkontaminasi anomali; split kronologis, bukan acak; label ground truth tidak pernah menjadi fitur (data leakage).
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa tidak split acak?' — Split acak membiarkan model 'melihat masa depan' (leakage temporal); di produksi model selalu menilai hari yang belum pernah dilihat.
- **TRANSISI:** Sekarang algoritmanya: bagaimana Isolation Forest mengisolasi satu hari?
- **PEMBUKA:** "Model tidak melihat klaim; model melihat satu baris per hari."
- **TANYAKAN KE PESERTA:** "Berapa baris training yang tersisa dari ~18 ribu klaim?" (410 hari).
- **CATATAN DATA:** baris contoh diperbarui ke 27/28 Juli 2026, dihitung ulang read-only dengan build_features().
- **DURASI:** 2 menit

### Slide 22 — Training set: chronological split, never random
_H. Feature Engineering · CORE · 2 menit_

- **TUJUAN:** Peserta tahu persis data apa yang dipakai untuk melatih model dan kenapa split-nya kronologis.
- **PEMBUKA:** "Kalau kita mengacak hari sebelum split, model 'melihat masa depan'. Di produksi itu mustahil."
- **CARA MEMBACA TIMELINE:** batch harian mulai 2025-01-01; 14 hari pertama dibuang karena baseline belum ada (warm-up). Training = hari < train_test_split_date 2026-03-01 (config.yaml) = 410 hari. Test = Maret–April 2026 = 61 hari (hari drift dikeluarkan). Mei–Juni 2026 = gradual drift (61 hari), dilaporkan terpisah. Setelah history_end 2026-06-30 hanya ada hari skenario/inference.
- **CARA MEMBACA KODE:** train_mask memilih hari training; model.fit hanya pada baris itu (fillna(0.0): rasio log 0 = sama dengan baseline); skor dihitung untuk semua hari; threshold = kuantil 0,95 skor hari TRAINING (label tidak dipakai).
- **SUMBER:** step11_train_anomaly.json — test_period tp+fp+fn+tn = 61; full_period = 471 = 410 + 61; gradual_drift_days_flagged '…/61'.
- **TANYAKAN KE PESERTA:** "Kenapa label ground truth tidak dipakai untuk memilih threshold?" (label jarang ada di produksi; memakainya membuat evaluasi bias).
- **MISKONSEPSI:** "Data besar = training besar" — 18 ribu klaim hanya menjadi 410 baris training karena grain-nya hari.
- **TRANSISI:** Bagaimana Isolation Forest mengubah 6 fitur menjadi skor?
- **DURASI:** 2 menit

### Slide 23 — Isolation Forest: outliers are easy to isolate
_I. Isolation Forest · CORE · 2 menit_

- **TUJUAN:** Peserta memahami mekanisme isolasi dan parameter yang dipakai proyek.
- **CARA MEMBACA:** kiri = lima langkah algoritma; kanan = parameter di config.yaml › anomaly.isolation_forest.
- ALTERNATIF (dipindah dari slide opsional): LOF (kepadatan lokal), One-Class SVM (batas di ruang fitur), metode time-series (dekomposisi musiman, forecasting residual) — hanya konseptual di proyek. Isolation Forest dipilih karena tanpa label, cepat, dan tidak butuh ukuran jarak.
- **TRANSISI:** Arah skor sklearn membingungkan — proyek membalik tandanya.
- DETAIL TAMBAHAN (dipindah dari slide yang digabung, versi 58 slide #38, #42):
- **KONSEP UTAMA & YANG DIJELASKAN:** Urutan: (1) tunjukkan sekumpulan titik normal yang rapat dan satu-dua titik yang jauh; (2) pilih fitur acak dan nilai potong acak; (3) titik yang jauh cepat terpisah sendirian, biasanya setelah 1–2 potongan; (4) titik di tengah kerumunan butuh banyak potongan; (5) ulangi di banyak pohon dengan sub-sampel berbeda supaya hasil stabil; (6) rata-rata panjang jalur menjadi skor.
- **ALASAN FUNDAMENTAL:** Liu, Ting & Zhou (2008) mengusulkan mengisolasi anomali secara langsung, bukan memodelkan 'normal' lalu mengukur jarak. Hasilnya efisien (kompleksitas linear, memori kecil) dan bekerja tanpa label.
- **MEKANISME TEKNIS / STATISTIK:** Satu pohon bersifat acak dan tidak stabil; ensemble banyak pohon (proyek: 300) mengurangi varians. Panjang jalur dinormalisasi dengan rata-rata panjang jalur pohon biner untuk ukuran sampel tersebut, lalu diubah menjadi skor antara 0 dan 1 di paper asli (mendekati 1 = anomali).
- **MISKONSEPSI UMUM:** 'Isolation Forest mengukur jarak dari rata-rata.' Tidak; ia mengukur seberapa mudah titik dipisahkan oleh potongan acak.
- **PERTANYAAN PESERTA & JAWABAN:** 'Apakah IF butuh normalisasi fitur?' — Tidak secara ketat (potongan per fitur), tetapi skala dan desain fitur tetap memengaruhi hasil.
- **TANYAKAN KE PESERTA:** "Kenapa butuh banyak pohon, bukan satu?" (potongan acak → rata-rata stabil).
- **KONSEP UTAMA & YANG DIJELASKAN:** Tidak ada algoritma yang selalu terbaik. Pilih berdasarkan tujuan deteksi, karakteristik data (musiman, jumlah fitur, jumlah observasi), bukti evaluasi, dan kebutuhan operasional (penjelasan, biaya). LOF, One-Class SVM, dan metode time-series hanya dibahas konseptual; tidak diimplementasikan di proyek.
- **TANYAKAN KE PESERTA:** "Data kita punya pola mingguan kuat — metode mana yang paling eksplisit menanganinya?"
- **DURASI:** 2 menit

### Slide 24 — Why the project flips decision_function()
_I. Isolation Forest · CORE · 2 menit_

- **TUJUAN:** Peserta paham arah skor Isolation Forest di proyek dan kenapa tanda dibalik.
- **PEMBUKA:** "scikit-learn punya tiga fungsi dengan arah berbeda. Ini sumber kebingungan nomor satu."
- **CARA MEMBACA KODE:** _if_score() memanggil model.decision_function(X) lalu memberi tanda minus. NaN diisi 0,0 (rasio log 0 = sama dengan baseline).
- ARAH SKOR (scikit-learn 1.5): score_samples → makin rendah makin abnormal. decision_function = score_samples − offset_ (offset_ = −0,5 untuk contamination='auto'); negatif = outlier menurut sklearn. Proyek membalik: skor = −decision_function, sehingga makin TINGGI makin anomali — konsisten dengan robust z (makin besar makin aneh) dan mudah dibandingkan dengan threshold 'score > threshold'.
- **GARIS BILANGAN:** titik biru 27 Juli = −0,052 → di sisi normal, tidak ditandai. Titik merah 28 Juli = +0,061 > 0,0475 → ditandai (scenario_C.json). Catatan: predict() sklearn akan menyebut semua skor > 0 sebagai outlier; proyek memakai ambang yang lebih ketat (kuantil 0,95 skor training = 0,0475).
- **SKOR BUKAN PROBABILITAS:** skor adalah ukuran relatif seberapa mudah satu hari diisolasi oleh pohon acak, hanya bermakna di dalam satu versi model. −0,052 tidak berarti '5% peluang anomali', dan 0,061 tidak berarti '6% peluang fraud'.
- **TANYAKAN KE PESERTA:** "Satu hari skornya −0,12. Apakah model salah?" (jawaban di panduan trainer, Knowledge check 2).
- **MISKONSEPSI:** "Skor negatif = error/bug" — negatif justru normal.
- **TRANSISI:** Dari mana angka 0,0475 berasal? Dari kuantil skor training.
- **DURASI:** 2 menit

### Slide 25 — Threshold = quantile of training scores
_I. Isolation Forest · CORE · 2 menit_

- **TUJUAN:** Peserta bisa menjelaskan bagaimana threshold dipilih tanpa label.
- **PEMBUKA:** "Model tidak tahu mana hari yang 'benar-benar' anomali. Jadi threshold dipilih dari distribusi skor masa lalu."
- **CONTOH ILUSTRATIF:** 20 skor hari training sudah diurutkan. np.quantile dengan interpolasi linear: posisi = 0,95 × (20 − 1) = 18,05 → antara nilai ke-19 (0,05) dan ke-20 (0,13): 0,05 + 0,05 × 0,08 = 0,054. Hanya 1 dari 20 hari training (5%) di atas threshold. Hari baru dengan skor 0,061 akan ditandai; −0,052 tidak.
- **AKTUAL:** model ACTIVE v20261202064039 dilatih pada 410 hari; threshold tersimpan 0,047546 (step11_train_anomaly.json, juga tercatat di kolom threshold monitoring.anomaly_results).
- **MAKNA:** kuantil 0,95 = 'anggaran alert': secara desain sekitar 5% hari normal di masa lalu akan melewati threshold. Itu bukan target akurasi dan bukan probabilitas.
- **TANYAKAN KE PESERTA:** "Kalau tim on-call hanya sanggup 1 investigasi per minggu, kuantil berapa yang Anda pilih?" (bahas trade-off di slide kalibrasi).
- **MISKONSEPSI:** "Threshold 0,0475 berarti 4,75%" — tidak; itu nilai skor, bukan persentase.
- **TRANSISI:** Lihat distribusi skor aktual seluruh hari.
- **DURASI:** 2 menit

### Slide 26 — Actual IF scores: most days are negative
_I. Isolation Forest · CORE · 1,5 menit_

- **TUJUAN:** Peserta membaca distribusi skor aktual dan posisi threshold model ACTIVE.
- **PEMBUKA:** "Ini semua hari yang diberi skor oleh model yang sedang ACTIVE. Perhatikan: sebagian besar skor negatif."
- **CARA MEMBACA CHART:** Histogram 567 hari (setelah warm-up), skor = −decision_function dari model v20261202064039, dihitung ulang read-only pada 2026-12-13. Batang abu = jauh di bawah threshold; batang amber = bin yang memuat threshold 0,0475; batang merah = di atas threshold. 25 hari ditandai (sama dengan jumlah is_anomaly di monitoring.anomaly_results untuk detector isolation_forest).
- **PARAMETER:** n_estimators 300 = jumlah pohon; max_samples auto = min(256, n) per pohon; contamination auto = offset −0,5; random_state 42 = reproducible untuk audit; threshold_quantile 0,95.
- **TABEL ARAH SKOR:** ringkasan slide sebelumnya — score_samples rendah = abnormal; decision_function negatif = outlier; predict −1/+1 (tidak dipakai); skor proyek = −decision_function.
- **THRESHOLD MILIK VERSI MODEL:** threshold 0,0475 dihitung saat training (2 Des 2026) dari batch_metrics saat itu dan disimpan di artefak. Jika 410 hari training diberi skor ulang dengan batch_metrics hari ini, kuantil 0,95 = 0,0440 — berbeda karena metrik beberapa hari dihitung ulang setelah skenario. Threshold tidak berubah sampai model dilatih ulang dan diaktifkan.
- **TANYAKAN KE PESERTA:** "Kenapa kebanyakan hari bernilai negatif?" (kebanyakan hari normal; negatif = sisi normal).
- **MISKONSEPSI:** "Skor anomali = probabilitas" — bukan; tidak ada kalibrasi peluang.
- **TRANSISI:** Kenapa Isolation Forest dan bukan algoritma lain? (opsional) — lalu training vs inference.
- **DURASI:** 1,5 menit

### Slide 27 — Training learns history; inference scores runs
_J. Training vs Inference · CORE · 2 menit_

- **TUJUAN:** Peserta memahami dua fase yang berbeda.
- **KONSEP UTAMA & YANG DIJELASKAN:** Urutan: (1) dataset historis; (2) fitur; (3) proses training; (4) model tersimpan berversi; (5) data harian baru menjadi input model; (6) skor memicu keputusan operasional. Training dijalankan sesekali secara offline; inference dijalankan setiap kali pipeline berjalan.
- **MEKANISME TEKNIS / STATISTIK:** Inference harus menghitung fitur dengan definisi dan urutan yang sama (daftar fitur disimpan bersama model). Model version dan SHA-256 dicatat agar setiap hasil anomali bisa dilacak ke model yang menghasilkannya. Aktivasi terkontrol (--activate) mencegah model baru langsung dipakai tanpa review.
- **CONTOH ASURANSI / PROYEK:** Evidence: model batch_anomaly_iforest:v20261202064039, threshold 0,0475, sha256 tercatat. Catatan jujur: pada full load evidence, task anomaly_inference berjalan saat belum ada model aktif (NO_ACTIVE_MODEL) sehingga hanya detektor statistik yang menilai; model dilatih dan diaktifkan sesudahnya.
- **KATA KUNCI YANG DITEKANKAN:** Training learns historical reference patterns. Inference evaluates new observations. Model tidak perlu dilatih ulang setiap run.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kapan retraining?' — Saat perilaku normal berubah (drift), saat evaluasi menurun, atau terjadwal — selalu dengan evaluasi dan aktivasi terkontrol. Detail MLOps di luar M3.
- **TRANSISI:** Apakah model ini benar-benar berguna? Evaluasi.
- **PEMBUKA:** "Training sesekali, inference setiap run — dua fase yang berbeda."
- **TANYAKAN KE PESERTA:** "Kenapa model tidak dilatih ulang di setiap run?" (stabil, berversi, dapat diaudit).
- **MISKONSEPSI:** "Inference boleh menghitung fitur sedikit berbeda" — fitur harus identik dan urutannya sama (disimpan di artefak).
- **DURASI:** 2 menit

### Slide 28 — Worked example C: detectors disagree, run publishes
_J. Training vs Inference · CORE · 2,5 menit_

- **TUJUAN:** Membaca hasil anomaly detection nyata dan memahami bahwa anomali tidak memblok publikasi.
- **PEMBUKA:** "Skenario C: tanggal 27 Juli tiba 116 klaim, padahal Senin biasanya sekitar 36. Besoknya 0 klaim."
- **CARA MEMBACA TABEL:** satu baris per (hari, detektor). robust_seasonal memakai model_version 'rules-v1' dan threshold tetap 3,5; isolation_forest memakai versi model ACTIVE v20261202064039 dan threshold 0,0475. 27 Juli: robust 13,333 > 3,5 → true, PENDING_REVIEW; IF −0,052 < 0,0475 → false, NOT_REQUIRED. 28 Juli: keduanya menandai.
- **KENAPA BERBEDA:** robust sangat sensitif terhadap lonjakan volume dibanding hari-sama minggu lalu. IF menilai 6 fitur sekaligus; pada 27 Juli hanya log_count_ratio = ln(117/37) = 1,151 yang ekstrem, rate kualitas nol → titik belum cukup terisolasi. Pada 28 Juli log_count_ratio = −3,57 sangat ekstrem → IF juga menandai.
- **EFEK:** run C (inc_20261211T072457_73ef9b) SUCCESS, gate PASS_WITH_WARNINGS, klaim dipublikasikan; alert WARNING abnormal_batch_detected. Keputusan manusia disimpan dengan mengubah review_status (halaman Streamlit F → Anomali & Baseline); UPSERT inference mempertahankan keputusan manusia selama flag tidak berubah.
- TEMUAN JUJUR (WORKED_EXAMPLES C.6): t_anomaly_inference hanya membuat alert untuk 20 anomali pertama; pada run C 20 alert jatuh ke tanggal historis, sehingga alert untuk 27 Juli baru muncul di run berikutnya. Baris anomaly_results tetap benar → selalu cek halaman anomali, jangan hanya alert.
- **TANYAKAN KE PESERTA:** "Detektor mana yang benar?" (keduanya hanya sinyal; manusia yang memutuskan setelah investigasi).
- **MISKONSEPSI:** "Anomali = batch ditolak" dan "skor 13,3 lebih yakin daripada 0,061" — skala berbeda.
- **TRANSISI:** Seberapa baik kedua detektor secara keseluruhan? Lihat evaluasi.
- **DURASI:** 2,5 menit

### Slide 29 — Model performance: evidence and limits
_K. Evaluation · CORE · 2 menit_

- **TUJUAN:** Menyajikan kinerja model secara transparan, termasuk batasannya.
- **PEMBUKA:** "Manajemen bertanya: apakah AI lebih baik dari statistik? Jawabannya harus angka, bukan keyakinan."
- **CARA MEMBACA TABEL:** P = precision = TP/(TP+FP): dari semua alert, berapa yang benar. R = recall = TP/(TP+FN): dari semua anomali, berapa yang tertangkap. F1 = rata-rata harmonik. Kolom Test = 61 hari setelah split (4 anomali injeksi); Full window = 471 hari jendela evaluasi (14 anomali), sudah tanpa hari drift. Semua angka dari step11_train_anomaly.json = model yang ACTIVE di database saat ini (v20261202064039).
- **YANG DITUNJUKKAN:** robust_seasonal unggul (test F1 0,889 vs IF 0,333; full 0,600 vs 0,378). Detektor sederhana punya precision 1,0 tetapi recall rendah (menangkap sedikit). Gradual drift (Mei–Juni) hampir tidak tertangkap detektor titik mana pun — butuh drift monitoring terpisah (konseptual).
- **BATASAN:** test window hanya 4 anomali → satu hari benar/salah mengubah F1 besar; label sintetis, trainer-only, tidak pernah dipakai untuk fit/threshold. Output training terakhir di outputs/anomaly/anomaly_model_evaluation.json (dataset v2, model v20261211072558 — tidak ACTIVE di database ini) justru memberi IF test F1 0,571 vs robust 0,500 (full window: IF 0,308 vs robust 0,500). Jadi 'pemenang' bisa berganti antar dataset (sesuai pesan LAB.md M3.5). Keberhasilan di data sintetis ≠ kesiapan produksi.
- **TANYAKAN KE PESERTA:** "Dengan bukti ini, apakah Anda akan mematikan Isolation Forest?" (diskusi: bisa tetap sebagai detektor sekunder multivariat, tetapi keputusan harus berbasis evaluasi berkala).
- **MISKONSEPSI:** "Precision 1,0 = detektor terbaik" — recall-nya 0,25.
- **TRANSISI:** Threshold juga keputusan operasional: berapa alert yang sanggup kita review?
- CONFUSION MATRIX FULL WINDOW (dipindah dari slide evaluasi): robust_seasonal TP 12 · FP 14 · FN 2 · TN 443 (P 0,462 · R 0,857); isolation_forest TP 7 · FP 16 · FN 7 · TN 441 (P 0,304 · R 0,500). False positive = alert dan investigasi yang tidak perlu; false negative = masalah data lolos.
- **DURASI:** 2 menit

### Slide 30 — Threshold calibration: sensitivity vs workload
_K. Evaluation · CORE · 1,5 menit_

- **TUJUAN:** Peserta memahami trade-off threshold: sensitivitas vs beban investigasi.
- **PEMBUKA:** "Threshold bukan angka ajaib; itu keputusan operasional."
- **CARA MEMBACA CHART:** Untuk model ACTIVE, 410 skor hari training diberi skor ulang (read-only, 2026-12-13); threshold dipasang di kuantil 0,90 / 0,95 / 0,99 (0.0015 / 0.044 / 0.1106), lalu dihitung berapa dari 567 hari yang akan menjadi alert: 59 / 27 / 7. Tanpa label. Dari 59 ke 7 alert = beban investigasi berbeda ~8 kali. (Threshold tersimpan di artefak = 0,0475 → 25 hari.)
- **KONSEP:** Threshold lebih rendah → lebih sensitif, lebih banyak alarm palsu, alert fatigue. Lebih tinggi → lebih sedikit alert, lebih banyak masalah terlewat.
- **KETERBATASAN & KONTROL:** histori kotor, perilaku normal berubah, musiman, observasi sedikit, model tidak menjelaskan akar masalah, drift. Kontrol: monitoring, umpan balik manusia, review threshold, retraining terkontrol, versioning model.
- **TANYAKAN KE PESERTA:** "Berapa alert per minggu yang realistis untuk tim Anda?"
- **MISKONSEPSI:** "Ada threshold universal" — tidak ada.
- **TRANSISI:** Cek pemahaman bagian anomali.
- **DURASI:** 1,5 menit

### Slide 31 — decide_gate(): only rule results decide
_L. Quality Gate & Quarantine · CORE · 2 menit_

- **TUJUAN:** Peserta tahu tepat input dan logika keputusan gate, dan bahwa hasil anomali tidak ikut.
- **PEMBUKA:** "Semua kontrol sebelumnya menghasilkan sinyal. Hanya satu fungsi yang memutuskan publikasi."
- **CARA MEMBACA KODE:** Sebelum potongan ini, decide_gate() membaca hasil GX dari monitoring.dq_results (rule_engine 'GX') dan mengumpulkan: critical = rule custom + expectation GX yang gagal dengan severity di block_on (default [CRITICAL]; custom memakai severity SETELAH eskalasi); warnings = rule custom WARNING yang gagal; errors = rule custom ERROR yang gagal. Lalu: ada critical → FAIL; ada warning dan allow_warnings false → FAIL; ada warning/error → PASS_WITH_WARNINGS; selain itu PASS. Kegagalan GX berseverity WARNING tidak memengaruhi keputusan.
- **POHON KEPUTUSAN:** baca kiri ke kanan; 'yes' turun ke hasil, 'no' lanjut ke kanan.
- **YANG TIDAK DIBACA:** monitoring.anomaly_results. Itu sebabnya skenario C tetap SUCCESS walau ditandai, dan skenario B tetap FAIL walau skor anomalinya apa pun.
- **KONFIGURASI:** block_on, allow_warnings, max_error_rate_before_critical, quarantine_on ada di config.yaml › data_quality — asumsi pelatihan, bukan kebijakan MSIG.
- **TANYAKAN KE PESERTA:** "Perusahaan memutuskan WARNING tidak boleh lolos. Apa yang diubah?" (allow_warnings: false — pertanyaan LAB M3.2).
- **MISKONSEPSI:** "Skor anomali normal bisa membatalkan pelanggaran kritis" — tidak pernah.
- **TRANSISI:** Apa yang terjadi pada data yang gagal? Quarantine dan reprocessing.
- **DURASI:** 2 menit

### Slide 32 — Quarantine keeps evidence; reprocessing is per batch
_L. Quality Gate & Quarantine · CORE · 1,5 menit_

- **TUJUAN:** Peserta tahu apa yang terjadi pada data yang gagal, mana yang sudah diimplementasikan dan mana yang konseptual.
- **CARA MEMBACA:** kiri = matriks hasil rule × hasil anomali (di proyek: anomali tidak pernah memblok; PENDING_REVIEW). Kanan = alur quarantine: quarantine dengan evidence dan batch hold + ekstraksi ulang (watermark tidak di-commit) sudah ada; investigasi per record, owner, koreksi/approval, revalidasi per record masih konseptual (kolom owner belum ada).
- SKENARIO TERINTEGRASI (dipindah dari slide arsitektur): A (25 Jul) 87 klaim diekstrak · 0 quarantine · 87 terbit, 4/4 cek; B (26 Jul) gate FAIL → BLOCKED, 9/9 cek; C (27–28 Jul) robust 13,33 / 5,87 ditandai, IF hanya 28 Jul, run SUCCESS, 8/8 cek. Target Supabase siap di kode tetapi BLOCKED_BY_CREDENTIALS; eksekusi di PostgreSQL 16 lokal.
- **TRANSISI:** Saatnya demo.
- DETAIL TAMBAHAN (dipindah dari slide yang digabung, versi 58 slide #50, #51):
- **KONSEP UTAMA & YANG DIJELASKAN:** Gate menggabungkan hasil custom rules dan GX menjadi satu keputusan: FAIL, PASS_WITH_WARNINGS, atau PASS. Hasil anomali TIDAK ikut memblok di proyek ini; anomali mengirim batch ke review manusia (PENDING_REVIEW). Di organisasi lain kebijakan 'hold bila anomali' mungkin dipilih, tetapi harus disetujui.
- **ALASAN FUNDAMENTAL:** Data gagal tidak boleh dihapus diam-diam: audit dan investigasi membutuhkan bukti apa yang ditolak, kenapa, dan kapan.
- **MEKANISME TEKNIS / STATISTIK:** Saat gate FAIL: task quarantine_batch menulis satu baris '*batch*' dengan rule QUALITY_GATE_FAIL, run berstatus BLOCKED, incident dibuat, dan watermark tidak dikomit. Setelah masalah sumber diperbaiki, run berikutnya mengekstrak ulang perubahan yang sama (reprocessing level batch). Untuk record: tabel staging.quarantine menyimpan payload, alasan, severity, waktu, review_status, resolved_at.
- **CONTOH ASURANSI / PROYEK:** Yang belum ada di proyek (konseptual): kolom pemilik (responsible owner) dan alur koreksi-revalidasi-reprocess per record yang otomatis. Sampaikan terus terang.
- **KATA KUNCI YANG DITEKANKAN:** A normal anomaly score must not override a critical rule violation. An anomaly flag does not prove data is invalid.
- **PERTANYAAN PESERTA & JAWABAN:** 'Siapa yang me-review quarantine?' — Didefinisikan di checklist (owner, eskalasi). Di proyek, status review tersedia tetapi penugasan owner belum diimplementasikan.
- **TANYAKAN KE PESERTA:** "Kenapa data gagal tidak boleh dihapus diam-diam?" (audit dan investigasi).
- **KONSEP:** Telusuri arsitektur kiri ke kanan, lalu tiga skenario:
- A (25 Juli, run inc_20261211T072338_5d9da6): batch normal; 87 klaim diekstrak, 0 dikarantina, 87 dipublikasikan; rekonsiliasi PASS; scenario_A.json 4/4 checks.
- B (26 Juli, run inc_20261211T072342_b14c06): simulator memberi peluang ~35% tiap klaim baru menjadi negatif/status invalid (13 dari 32 klaim baru; 72 baris termasuk update); 13/72 = 18,06% > 5% → ERROR naik ke CRITICAL; + 2 expectation GX CRITICAL; gate FAIL; run BLOCKED; incident + diagnosis LLM (M5); scenario_B.json 9/9.
- C (27–28 Juli): spike 116 vs baseline 36 → robust 13,33 (IF −0,052 tidak menandai); missing batch 0 vs 34,5 → robust 5,87 dan IF 0,061 menandai; run tetap SUCCESS → PENDING_REVIEW + alert; scenario_C.json 8/8.
- **TEKNOLOGI:** PostgreSQL 16 lokal; target Supabase siap di kode tetapi BLOCKED_BY_CREDENTIALS. Orkestrasi Airflow dibahas di M5.
- **TANYAKAN KE PESERTA:** "Skenario mana yang paling berbahaya bila tidak ada kontrol?"
- **MISKONSEPSI:** "Skenario C gagal karena ada anomali" — tidak, run SUCCESS; anomali menunggu review.
- **DURASI:** 1,5 menit

### Slide 33 — Demo 1 — Rules and gate on the latest FULL run
_N. Demonstration · DEMO (dalam slot praktik) · 0 menit_

- **TUJUAN DEMO:** Membuktikan bahwa profiling hanya mendeskripsikan, sedangkan rule + gate yang memutuskan.
- **PERSIAPAN:** Lab M1 selesai (run FULL SUCCESS). Jalankan step08 --mode minimal sebelum kelas bila waktu sempit (Demo 1a di slide praktik).
- **LANGKAH:** (1) Buka msig_de/quality.py di VS Code: tunjukkan RULES (33 rule), evaluate() dan decide_gate(); buka config.yaml bagian data_quality. (2) Jelaskan alur rule fired → eskalasi → quarantine → gate; sebutkan bahwa step08 tidak men-SELECT kolom RESTRICTED. (3) Terminal di root repo: python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py --run-type FULL. PERHATIAN: perintah ini menulis ulang monitoring.dq_results, staging.quarantine, dan status _dq_* untuk run tersebut (idempotent per run); warehouse tidak berubah. (4) Baca JSON: gate PASS_WITH_WARNINGS, critical kosong, jumlah quarantined; buka checklist. (5) Validasi dengan query SQL di slide (ganti <run_id> dengan run_id dari output). (6) Streamlit F. Monitoring & Observability → Profiling & Data Quality: tabel rule yang sama. (7) Lanjut ke latihan M3.3.
- **OUTPUT YANG BENAR:** gate PASS_WITH_WARNINGS; critical = []; rule seperti CLM_POLICY_EXISTS/CLM_DUPLICATE_CLAIM_NUMBER gagal tetapi tidak CRITICAL. Angka berbeda antar laptop.
- **JIKA GAGAL:** 'n/a (no rows)' → pastikan memakai --run-type FULL; gate FAIL → ada data rusak dari skenario modul lain (wajar bila skenario M5 sudah dijalankan).
- **TANYAKAN KE PESERTA:** "Rule mana yang paling banyak gagal dan apa action-nya?"
- **DURASI:** 0 menit tambahan — dijalankan di dalam slot praktik 20 menit (slide 37), ±3 menit

### Slide 34 — Demo 2 — Anomaly scores and human review
_N. Demonstration · DEMO (dalam slot praktik) · 0 menit_

- **TUJUAN DEMO:** Menunjukkan bagaimana satu hari batch diberi skor, kenapa ditandai, dan bahwa run tidak diblok.
- **PERSIAPAN:** Model ACTIVE harus ada. step11 --activate menulis versi baru ke governance.model_registry dan mengubah model ACTIVE — jalankan SEBELUM kelas, bukan di depan peserta. Saat deck ini dibuat, model ACTIVE = v20261202064039 (threshold 0,0475). Jika Anda melatih ulang, threshold dan skor IF akan berbeda; skor robust (rules-v1) tidak berubah.
- **LANGKAH:** (1) Buka _if_score() dan infer(); tunjukkan statistical_detectors(). (2) Ulangi aturan flag. (3) Terminal: python 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py — menulis (upsert) monitoring.anomaly_results; aman diulang; keputusan review manusia dipertahankan. (4) Streamlit F. Monitoring & Observability → Anomali & Baseline, pilih 2026-07-27. (5) Jalankan query SQL di slide (read-only). (6) Interpretasi: lihat slide Worked example C. (7) Lanjut LAB M3.5–M3.6 dan cek.py M3.
- **OUTPUT YANG BENAR:** dua baris untuk 2026-07-27 — robust_seasonal 13,333 true PENDING_REVIEW; isolation_forest −0,052 false NOT_REQUIRED (dengan model v20261202064039).
- **JIKA GAGAL:** model_version NO_ACTIVE_MODEL → step11 belum dijalankan dengan --activate.
- **TANYAKAN KE PESERTA:** "Siapa di organisasi Anda yang seharusnya meninjau PENDING_REVIEW, dan dalam berapa jam?"
- **DURASI:** 0 menit tambahan — dijalankan di dalam slot praktik 20 menit (slide 37), ±3 menit

### Slide 35 — Demo 3 — Tracing a blocked batch (scenario B)
_N. Demonstration · DEMO (dalam slot praktik) · 0 menit_

- **TUJUAN DEMO:** Menelusuri batch yang diblok dari rule yang gagal sampai watermark yang tidak di-commit, hanya dengan membaca evidence (read-only).
- **PERSIAPAN:** Tidak perlu menjalankan skenario (step20 menulis ke source/staging/warehouse; jangan jalankan di kelas). Semua file dan baris database sudah ada.
- **LANGKAH:** (1) Buka scenario_B.json, tunjukkan blok gate: decision FAIL, 4 critical_rules, quarantined_records 27. (2) Tunjukkan decide_gate() dan gate_branch di pipeline.py. (3) Terminal: cat gate.json run B (isi sama dengan blok gate). (4) Query dq_results run B: CLM_AMOUNT_POSITIVE dan CLM_STATUS_VALID CRITICAL 13/72, CLM_POLICY_EXISTS ERROR 1/72, dua expectation GX CRITICAL. (5) Query reconciliation → 0 baris, bukti commit_watermark tidak dijalankan. (6) Streamlit D. End-to-End Pipeline Execution → Step 5–13 per Run ID, pilih run inc_20261211T072342_b14c06: cabang quarantine_batch. (7) Jembatan ke M4/M5.
- **OUTPUT YANG BENAR:** angka sama dengan slide Worked example B.
- **TANYAKAN KE PESERTA:** "Bagaimana kita yakin data run B tidak hilang setelah upstream diperbaiki?" (watermark tidak maju; run recovery mengekstrak ulang perubahan yang sama).
- **DURASI:** 0 menit tambahan — dijalankan di dalam slot praktik 20 menit (slide 37), ±3 menit

### Slide 36 — Knowledge check
_Knowledge Check · CORE · 3 menit_

- **TUJUAN:** Menguji pemahaman rules, eskalasi, skor anomali, dan peran gate (bukan hafalan).
- **CARA MEMANDU:** Q1–Q3 diskusi berpasangan 1 menit (minta peserta menghitung rate dan menyebut dua syarat eskalasi untuk Q2); Q4–Q6 jawab individu 1 kalimat lalu bahas bersama. Q5 menghubungkan ke slide 'masking' (slide 19).
- **JAWABAN:** tidak ditulis di notes karena deck ikut paket peserta — lihat M3_Trainer_Teaching_Guide.md §9 (trainer only).
- PERTANYAAN CADANGAN (dari knowledge check versi panjang): profiling vs validation; kenapa klaim besar tidak selalu invalid; kapan threshold statistik cukup; kenapa skor anomali bukan probabilitas; kenapa threshold diambil dari skor training, bukan label; apakah setiap anomali harus FAIL.
- **TRANSISI:** Praktik terpandu.
- **DURASI:** 3 menit

### Slide 37 — Guided practice (20 min): Lab M3.3 hands-on
_N. Guided Practice · CORE · 20 menit_

- **TUJUAN:** Praktik terpandu yang realistis untuk 20 menit; nomor demo sama dengan slide Demo 1–3.
- **PEMBUKA:** "LAB.md dirancang ±90 menit. Di slot ini trainer mendemokan langkah berat, peserta mengerjakan satu latihan inti: M3.3."
- **PEMBAGIAN WAKTU:** 0–3 Demo 1a profiling (step08 --mode minimal, buka claims_full.html); 3–6 Demo 1b rules + gate (step10 --run-type FULL, buka checklist); 6–15 peserta mengerjakan M3.3 (rule CLM_LATE_REPORTING) lalu step05 --simulate 1 + step10; 15–18 Demo 2 statistik + IF (step11 --activate sebelum kelas, step12); 18–20 Demo 3 + cek.py M3 + diskusi. M3.4 sebagai tindak lanjut.
- PERINTAH (LAB.md, terminal di root repo, venv aktif): python 06_Data_Quality_Anomaly_Detection/step08_profile_data.py --mode minimal; python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py --run-type FULL; python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1; python 06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py --activate; python 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py; python 17_Praktikum/cek.py M3. Chip di kanan tiap baris = tempat menjalankan (TERMINAL / CLI) atau membuka file (VS CODE).
- **DAMPAK DATABASE:** step10 menulis ulang dq_results/quarantine untuk run itu; step05 --simulate 1 menulis 1 hari simulasi + 1 run incremental sampai warehouse; step11 --activate mengganti model ACTIVE; step12 upsert anomaly_results.
- HASIL UJI COBA LAB.md: CLM_LATE_REPORTING gagal pada 11 klaim, gate tetap PASS_WITH_WARNINGS, klaim tetap terbit; cek.py M3: 10 lulus. Angka peserta akan berbeda.
- **KATA KUNCI:** Jangan menampilkan folder kunci/, file .env, atau 02_Synthetic_Data/trainer_only/ di proyektor. MSIG_EXTRA_RULES tetap aktif sampai baris di .env dihapus/dikomentari.
- TROUBLESHOOTING (LAB.md): 'rule ikut dievaluasi pipeline' gagal → baris MSIG_EXTRA_RULES belum ada atau incremental belum dijalankan; checklist 'n/a (no rows)' → pakai --run-type FULL atau --simulate 1.
- **TRANSISI:** Output dari semua ini: Data Quality Checklist.
- **DURASI:** 20 menit

### Slide 38 — Data Quality Checklist: requirement → control
_O. Data Quality Checklist · CORE · 1,5 menit_

- **TUJUAN:** Peserta tahu bentuk dan isi output resmi.
- **KONSEP UTAMA & YANG DIJELASKAN:** Checklist menghubungkan requirement terdokumentasi dengan kontrol yang dieksekusi pipeline. Setiap baris harus bisa dijawab: aturan apa, dimensi apa, kolom mana, threshold berapa, dijalankan dengan apa, severity apa, di checkpoint mana, tindakannya apa, dan bukti eksekusinya di mana.
- **CONTOH ASURANSI / PROYEK:** Proyek sudah menghasilkan checklist otomatis dari step10 (rule, tabel, severity, action, failed rows, hasil). Dokumen M3_Data_Quality_Checklist.md melengkapinya dengan owner, checkpoint, dan kontrol anomali. Kolom owner diisi peran (mis. 'Claims Data Owner — TBD'), bukan nama orang.
- **KATA KUNCI YANG DITEKANKAN:** Requirement → rule ID → executable check → evidence. Tanpa evidence, checklist hanya dokumen.
- **PERTANYAAN PESERTA & JAWABAN:** Tugas dari LAB.md: tandai 3 rule paling penting bagi bisnis dan jelaskan alasan severity-nya.
- **TRANSISI:** Ringkasan, knowledge check, dan jembatan ke M4.
- **PEMBUKA:** "Checklist menghubungkan requirement tertulis dengan kontrol yang benar-benar dieksekusi."
- **TANYAKAN KE PESERTA:** "Untuk tugas presentasi, tiga rule mana yang paling penting bagi bisnis menurut Anda?" (contoh pilihan ada di panduan trainer).
- **DURASI:** 1,5 menit

### Slide 39 — Key takeaways and next: M4
_P. Summary · CORE · 1,5 menit_

- **TUJUAN:** Merangkum modul dan menguji pemahaman inti.
- **PEMBUKA:** "Empat kata yang kita bawa ke M4: Understand, Define, Detect, Protect."
- **RANGKUMAN:** Understand = profiling (observasi, bukan keputusan). Define = rule-based validation (Rule ID, severity, action, eskalasi). Detect = statistik + AI (robust seasonal, Isolation Forest; skor bukan probabilitas). Protect = quality gate (hanya rule yang memutuskan; anomali → review manusia).
- **CARA MEMANDU KNOWLEDGE CHECK:** Tampilkan lima pertanyaan, beri peserta 1 menit, minta jawaban singkat dari beberapa peserta, lalu konfirmasi. Jawaban yang disarankan ada di M3_Trainer_Teaching_Guide.md §9 (tidak ditulis di notes karena deck ikut paket peserta).
- **OUTPUT RESMI:** Data Quality Checklist (slide sebelumnya; template + contoh di M3_Data_Quality_Checklist.md).
- **TRANSISI:** Kita sekarang bisa menilai kualitas data dan mendeteksi perilaku tidak biasa. Tetapi kontrol ini harus berjalan andal setiap kali pipeline dieksekusi. Pertanyaan berikutnya: bagaimana memonitor kesehatan seluruh pipeline, mengenali kegagalan, mengirim alert, dan mencegah insiden? Itulah M4 — Pipeline Reliability.
- PERTANYAAN RINGKASAN (jawaban di Trainer guide §9): profiling vs validation; klaim besar tidak selalu invalid; kapan threshold statistik cukup; skor normal tidak membatalkan CRITICAL; skor ≠ probabilitas.
- **DURASI:** 1,5 menit

### Slide 40 — References
_References · OPTIONAL_REFERENCE · 0 menit_

- **TUJUAN:** Sumber yang bisa diverifikasi.
- **KONSEP UTAMA & YANG DIJELASKAN:** Referensi eksternal diperiksa 3 Desember 2026. Standar ISO/IEC 25012 dan DAMA-DMBOK2 diverifikasi pada level katalog/abstrak (teks lengkap berbayar tidak dibaca). Tidak perlu dibacakan.
- **TRANSISI:** —
- **PEMBUKA:** tidak dibacakan; tunjukkan bahwa semua sumber bisa diverifikasi.
- **TANYAKAN KE PESERTA:** —
- **DURASI:** 0 menit (referensi; tunjukkan hanya bila ditanya)
