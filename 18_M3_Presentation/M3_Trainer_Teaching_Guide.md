# M3 — Data Quality & Anomaly Detection · Panduan Mengajar Trainer

Modul: Day 1 · M3 · 13.00–14.30 (90 menit) · Applied AI Enterprise Training Program — AI for Data Engineering · MSIG Life × MAXY Academy
Deck: `M3_Data_Quality_and_Anomaly_Detection_MSIG.pptx` (58 slide; speaker notes identik dengan bagian 10 dokumen ini). Versi Bahasa Indonesia: `M3_Data_Quality_and_Anomaly_Detection_MSIG_ID.pptx` (layout, nomor slide, dan notes sama; hanya teks slide diterjemahkan).

> Semua data, skenario, dan arsitektur adalah SINTETIS. Jangan menyebutnya sebagai lingkungan produksi atau data nasabah MSIG Life. Jangan membuka `02_Synthetic_Data/trainer_only/`, folder `kunci/`, atau file `.env` di proyektor.

## 1. Prinsip mengajar

**"Understand the data. Define what is acceptable. Detect what is unusual. Protect downstream systems."**

Jangan membuka modul dengan algoritma atau library Python. Mulai dari risiko bisnis (pipeline hijau, data salah), lalu fondasi (dimensi, level, invalid vs unusual), lalu profiling → rules → statistik → ML → training vs inference → gate. Setiap konsep penting mengikuti pola: masalah bisnis → konsep → kenapa perlu → cara kerja → input/output → posisi di pipeline → contoh asuransi → keterbatasan → implementasi di proyek.

Pesan jujur yang wajib tersampaikan: **di proyek ini detektor statistik robust (median + MAD per hari-minggu) mengungguli Isolation Forest.** AI bukan otomatis lebih baik; keputusan memakai ML harus berbasis bukti.

## 2. Alur cerita lengkap (nomor slide deck 58 slide)

1. **Pembuka** (slide 1–3): pertanyaan sentral, rencana 90 menit, lima tujuan belajar + posisi M3 di pipeline.
2. **Konteks bisnis** (4–5): SQL benar + data salah = informasi salah; masalah data yang disimulasikan dan rantai dampaknya.
3. **Fondasi kualitas data** (6–11): fitness for use; tujuh dimensi; empat level; invalid ≠ unusual; **lima kontrol yang sering tertukar** (schema validation, profiling, DQ validation, anomaly detection, quality gate) dan satu batch nyata (skenario B) melewati kelimanya.
4. **Checkpoint** (12): empat checkpoint; rekonsiliasi 17.191 = 374 + 151 + 16.666.
5. **Profiling** (13–17): metadata vs profiling; statistik; metrik kualitas; laporan YData nyata; dari temuan ke rule.
6. **Rule-based validation** (18–28): katalog 33 rule + 22 expectation; **anatomi rule** (kode + data contoh); rule teknis vs bisnis; **CLM_LATE_REPORTING** (kriteria Lab M3.3, contoh ilustratif; late ≠ invalid ≠ fraud); GX; (opsional) SQL vs Python vs GX; kebijakan severity; **eskalasi**; **worked example B**; knowledge check 1.
7. **Statistik** (29–33): jenis anomali; baseline (grafik data nyata); Z-score; statistik robust (skenario C: 13,33 dan −5,87); **z-score vs robust (masking)**.
8. **AI / Isolation Forest** (34–42): kapan ML relevan; tujuan deteksi; fitur dan grain; **split kronologis (410 hari training)**; mekanisme isolasi; **pembalikan tanda decision_function**; **threshold dari kuantil**; distribusi skor aktual; (opsional) alternatif algoritma.
9. **Training, inference, evaluasi** (43–48): dua fase; **worked example C**; evaluasi (robust 0,889 vs IF 0,333); **kinerja + keterbatasan**; kalibrasi threshold (59 / 27 / 7 hari); knowledge check 2.
10. **Gate dan integrasi** (49–51): **kode decide_gate()** (anomali tidak pernah masuk gate); matriks rule × anomali + quarantine; skenario A/B/C.
11. **Demo** (52–54) → **praktik terpandu** (55) → **checklist** (56) → **ringkasan + jembatan ke M4** (57) → referensi (58).

## 3. Alokasi waktu (jalur 90 menit, 58 slide)

| Bagian | Slide | Menit |
|---|---|---:|
| Introduction | 1–3 | 3 |
| A. Business Context | 4–5 | 3 |
| B. Data Quality Fundamentals | 6–11 | 7,5 |
| C. Quality Checkpoints | 12 | 2 |
| D. Data Profiling | 13–17 | 5,5 |
| E. Rule-Based Validation | 18–28 | 17 |
| F. Statistical Anomaly Detection | 29–33 | 7 |
| G. Ai-Based Anomaly Detection | 34–35 | 1,5 |
| H. Feature Engineering | 36–37 | 2 |
| I. Isolation Forest | 38–42 | 5,5 |
| J. Training vs Inference | 43–44 | 3 |
| K. Evaluation | 45–48 | 5,5 |
| L. Quality Gate & Quarantine | 49–50 | 3 |
| M. Integrated Case | 51 | 1 |
| N. Demonstration | 52–54 | 0 |
| N. Guided Practice | 55 | 20 |
| O. Data Quality Checklist | 56 | 1 |
| P. Summary | 57 | 2,5 |
| References | 58 | 0 |
| **Total** | | **90** |

Slide opsional (0 menit live): 24, 42, 58. Slide demo 52–54 dijalankan **di dalam** slot praktik 20 menit (slide 55), tidak menambah waktu. Menit per slide sama dengan baris DURASI di speaker notes.
Jika terlambat: ringkas slide 8 (levels), 35 (objective) dan 41 (histogram) menjadi satu kalimat; jadikan Demo 2 cukup membaca hasil evidence (slide 44) tanpa menjalankan step12; knowledge check 1/2 cukup 2 pertanyaan.

## 4. Panduan demonstrasi dan praktik (20 menit, slide 52–55)

| Menit | Aktivitas | Siapa | Perintah / file (terverifikasi di LAB.md) | Yang ditunjukkan |
|---|---|---|---|---|
| 0–3 | Demo 1a · profiling | Trainer | `python 06_Data_Quality_Anomaly_Detection/step08_profile_data.py --mode minimal` | buka `outputs/profiling/claims_full.html`: alert imbalance, skewness, missing claim_type, kolom RESTRICTED tidak diprofil |
| 3–6 | Demo 1b · rules + gate (slide 52) | Trainer | `python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py --run-type FULL` | gate `PASS_WITH_WARNINGS`; `outputs/dq/data_quality_checklist.md`; query `monitoring.dq_results` |
| 6–15 | Latihan M3.3 · rule baru | Peserta | lengkapi `17_Praktikum/M3_Data_Quality_Anomaly/latihan/m3_rule_baru.py`; tambahkan baris `MSIG_EXTRA_RULES` ke `.env` lokal (jangan tampilkan `.env`); `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1`; `python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py` | rule CLM_LATE_REPORTING muncul di checklist (uji coba LAB.md: 11 klaim, gate tetap PASS_WITH_WARNINGS) |
| 15–18 | Demo 2 · skor anomali + review (slide 53) | Trainer | step11 `--activate` **sebelum kelas**; di kelas `python 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py` + SELECT read-only `monitoring.anomaly_results` | 27 Jul: robust 13,333 ditandai, IF −0,052 tidak; run tetap SUCCESS → PENDING_REVIEW |
| 18–20 | Demo 3 · batch diblok (slide 54) + cek | Semua | `cat 13_Infrastructure/runtime/runs/inc_20261211T072342_b14c06/gate.json`; `python 17_Praktikum/cek.py M3` | gate FAIL, 4 critical rules, 27 baris quarantine, 0 baris reconciliation; target LAB.md: 10 lulus |

Tindak lanjut: Latihan M3.4 (detektor Z-score tanpa look-ahead, `latihan/m3_detektor.py`). LAB.md dirancang ±90 menit; slot 20 menit hanya mencakup M3.3 secara hands-on. Solusi M3.3/M3.4 ada di folder `kunci/` — **hanya untuk trainer**, jangan diproyeksikan dan jangan disalin ke slide/notes.

Persiapan: Lab M1 selesai (warehouse terisi). Jalankan step11 `--activate` sekali sebelum kelas (menulis `governance.model_registry` dan mengganti model ACTIVE). Saat deck dibuat, model ACTIVE = v20261202064039 (threshold 0,047546); bila Anda melatih ulang, skor IF di slide 39–44 akan berbeda (skor robust `rules-v1` tidak berubah). Troubleshooting (LAB.md): "rule ikut dievaluasi pipeline" ❌ → baris `MSIG_EXTRA_RULES` belum ada atau incremental belum dijalankan; checklist "n/a (no rows)" → pakai `--run-type FULL` atau `--simulate 1`.

## 5. Fondasi yang perlu dikuasai trainer

### 5.1 Dimensi kualitas data
Completeness (nilai wajib ada) · Accuracy (sesuai fakta otoritatif — butuh pembanding eksternal) · Validity (format/domain/aturan) · Uniqueness (unik pada grain) · Consistency (record terkait sepakat) · Timeliness (tersedia saat dibutuhkan) · Referential integrity (rujukan valid). Klasifikasi berbeda antar standar (ISO/IEC 25012: 15 karakteristik).

### 5.2 Statistik
- Mean sensitif terhadap ekstrem; median robust. Contoh 5, 7, 8, 10, 500 → mean 106, median 8.
- z = (x − μ)/σ. Contoh 1.000 / 100 / 1.500 → z = 5. Batas: skew, masking, musiman, sampel kecil, σ = 0.
- IQR = Q3 − Q1; pagar Tukey Q1 − 1,5·IQR dan Q3 + 1,5·IQR. Proyek (581 hari): Q1 24, Q3 39, IQR 15, pagar atas 61,5.
- MAD = median |x − median|; robust z memakai 1,4826·MAD; ambang 3,5 (Iglewicz & Hoaglin).
- Proyek: skala = max(1,4826·MAD, √baseline). Skenario C (evidence 11 Des 2026): 27 Jul (116 − 36)/max(3,7; 6,0) = 13,33; 28 Jul (0 − 34,5)/max(4,45; 5,87) = −5,87 (skor tersimpan 5,874 = |z|). Z-score MA28 pada 28 Jul hanya −1,76 karena lonjakan 27 Jul ikut masuk jendela (masking).
- Catatan grafik slide 30: lonjakan ~116 dan hari nol di awal Juli (4–5 Jul) adalah injeksi skenario C dari run sebelumnya; evidence terbaru memakai 27–28 Jul.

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
- `outputs/anomaly/anomaly_model_evaluation.json` berasal dari retrain terakhir pada dataset v2 (model v20261211072558, threshold 0,0399) yang **tidak ada** di database ini; di sana IF test F1 0,571 vs robust 0,500. Disebut di slide 46 sebagai keterbatasan ("pemenang bisa berganti"). Grafik slide 30/34/41/47 dihitung ulang read-only dari `monitoring.batch_metrics` + model ACTIVE (`build/extract_m3_data.py`).
- Threshold di slide lama (0,0485) sudah dikoreksi ke model ACTIVE 0,0475.
- Alert cap: t_anomaly_inference hanya membuat alert untuk 20 anomali pertama; pada run C alert 27 Jul baru muncul di run berikutnya (WORKED_EXAMPLES C.6). Selalu cek `monitoring.anomaly_results`, bukan hanya alert.
- Gradual drift hampir tidak tertangkap detektor titik (≤ 6 dari 61 hari); butuh drift monitoring terpisah (konseptual).
- Quarantine: tabel menyimpan review_status dan resolved_at, tetapi **kolom owner dan alur koreksi-revalidasi per record belum diimplementasikan**. Reprocessing yang ada: level batch (watermark tidak dikomit saat gate FAIL).
- Angka per rule di slide profil/validasi berasal dari run `dag1_basic_etl__143409`; run lain menghasilkan angka sedikit berbeda.
- Ambang 5% eskalasi, 5× sum assured, dan kebijakan severity adalah **asumsi pelatihan**, bukan kebijakan MSIG.
- LOF, One-Class SVM, metode time-series: hanya konseptual.

## 9. Pertanyaan knowledge check dan jawaban (HANYA trainer)

Deck (termasuk speaker notes) ikut paket peserta, jadi jawaban hanya ada di sini.

### Knowledge check 1 (slide 28)
1. **Profil bilang claimed_amount 'highly skewed'. Blok batch?** Tidak. Profiling hanya mendeskripsikan; nilai klaim asuransi memang menceng (banyak klaim kecil, sedikit klaim besar). Yang memutuskan adalah rule yang disetujui (mis. amount > 0, ≤ 5× sum assured). Temuan profil adalah bahan menyusun/menyetel rule.
2. **CLM_STATUS_VALID gagal 3 dari 200 baris?** 3/200 = 1,5% ≤ 5% dan 3 < 5 baris → tetap ERROR. Tiga baris QUARANTINED (disalin ke `staging.quarantine` dengan rule_id + reason), sisanya terbit; gate PASS_WITH_WARNINGS (bila tidak ada CRITICAL lain).
3. **Rule sama gagal 30 dari 200?** 30/200 = 15% > 5% dan 30 ≥ 5 → eskalasi ke CRITICAL → gate FAIL → run BLOCKED, watermark tidak di-commit, batch ditahan (QUALITY_GATE_FAIL). Key: `data_quality.max_error_rate_before_critical` (0.05) di config.yaml; `block_on: [CRITICAL]` menentukan bahwa CRITICAL memblok; syarat ≥ 5 baris ada di kode `evaluate()`.
4. **Kenapa CLM_LATE_REPORTING WARNING + RECORD?** Terlambat melapor bisa sah (rawat inap panjang, dokumen menyusul) — itu sinyal ketepatan waktu, bukan data invalid atau bukti fraud; klaim tetap harus diproses. Data nyata: pada FULL run terbaru `full_20261213T043808_a3d34b`, 4.319 dari 18.559 klaim (23%) dilaporkan > 14 hari (pemeriksaan referensi cek.py M3, read-only). Sebagai ERROR + QUARANTINE, 23% > 5% akan naik ke CRITICAL dan **setiap** batch FULL diblok.
5. **GX in-set 0 gagal padahal 85 claim_type kosong?** Expectation in-set GX tidak menilai NULL (NULL dihitung sebagai missing, bukan unexpected). Nilai kosong ditangkap custom rule CLM_TYPE_PRESENT (WARNING, RECORD; 85 gagal di checklist evidence) dan diterbitkan sebagai UNKNOWN.

### Knowledge check 2 (slide 48)
1. **Skor IF −0,12: model salah? Hari anomali?** Tidak dan tidak. Skor proyek = −decision_function; negatif = sisi normal. Hanya skor > threshold (0,0475) yang ditandai. Skor juga bukan probabilitas.
2. **27 Jul robust 13,33 (flag), IF −0,052 (no flag): mana benar, batch bagaimana?** Keduanya hanya sinyal dengan skala berbeda. Robust membandingkan volume dengan median hari-sama (36) → sangat sensitif lonjakan; IF menilai 6 fitur sekaligus dan hanya log_count_ratio (1,151) yang ekstrem. Batch tetap terbit (run SUCCESS, gate PASS_WITH_WARNINGS); baris robust berstatus PENDING_REVIEW → manusia menginvestigasi (mis. kirim ulang? kampanye? kejadian massal?).
3. **Setiap anomali harus FAIL?** Tidak. Anomali bisa sah (bencana, kampanye, libur panjang); memblok akan menunda klaim valid dan pembayaran. Precision robust di full window hanya 0,462 → banyak false positive. Karena itu anomali = review, rule = keputusan.
4. **Threshold dari skor training, bukan label?** Label hampir tidak ada di produksi; memakai label untuk memilih threshold membuat evaluasi bias (kebocoran). Kuantil 0,95 = anggaran alert (~5% hari normal historis). Label sintetis hanya untuk evaluasi, trainer-only.
5. **28 Jul (0 klaim) z-score MA28 hanya −1,76?** Masking: lonjakan 116 pada 27 Jul masuk jendela 28 hari sehingga MA 41,75 dan SD 23,75 (dari 18,8): (0 − 41,75)/23,75 = −1,76. Robust memakai median/MAD hari-sama (tahan satu hari ekstrem) dan selalu menandai volume 0.

### Knowledge check ringkasan (slide 57)
1. **Profiling vs validation?** Profiling mendeskripsikan kondisi data (observasi); validation mengevaluasi data terhadap aturan yang disetujui (keputusan).
2. **Klaim besar tidak selalu invalid?** Karena tidak melanggar aturan; hanya jarang (contoh klaim DEATH sebesar sum assured).
3. **Kapan threshold statistik cukup?** Indikator sedikit, pola stabil dan dipahami, histori terbatas, interpretabilitas penting — di proyek ini robust seasonal justru unggul.
4. **Skor anomali normal membatalkan kegagalan kritis?** Tidak pernah; `decide_gate()` tidak membaca `monitoring.anomaly_results`.
5. **Kenapa skor bukan probabilitas?** Skor adalah ukuran relatif kemudahan isolasi dalam satu versi model, tidak dikalibrasi sebagai peluang.

### Contoh pilihan "tiga rule paling penting" (tugas LAB, slide 56 / Checklist B5)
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
- **DURASI:** 0,5 menit
- **PEMBUKA:** "Siapa di sini pernah melihat dashboard yang angkanya salah padahal job-nya hijau?"
- **TANYAKAN KE PESERTA:** minta satu contoh nyata (tanpa data rahasia).

### Slide 2 — Can we trust the data that flows through our pipeline?
_Introduction · CORE · 1,5 menit_

- **TUJUAN:** Peserta paham arah modul, tiga pendekatan, dan output resmi.
- **KONSEP UTAMA & YANG DIJELASKAN:** Silabus resmi M3 hanya dua butir: data profiling dan anomaly detection with AI. Rule-based validation dan statistik dimasukkan sebagai fondasi pendukung agar peserta tahu kapan AI tepat dan bagaimana AI melengkapi kontrol konvensional. Tiga pendekatan: (1) Profiling — memahami data; (2) Rule-based validation — mendefinisikan apa yang dapat diterima; (3) Anomaly detection — mendeteksi yang tidak biasa. Ketiganya bertemu di Data Quality Gate yang memutuskan publish, quarantine, atau block. Output resmi: Data Quality Checklist.
- **ALASAN FUNDAMENTAL:** Pipeline bisa sukses dieksekusi tetapi mengirim data yang salah. Karena itu kontrol kualitas harus menjadi bagian pipeline, bukan pekerjaan manual setelahnya.
- **CARA MEMBACA VISUAL:** Time bar: konsep 65 menit, praktik terpandu 20 menit, ringkasan 5 menit. Slide berlabel OPTIONAL bisa dilewati bila waktu kurang.
- **KATA KUNCI YANG DITEKANKAN:** Understand → Define → Detect → Protect.
- **TRANSISI:** Kita mulai dari contoh: SQL benar, data salah.
- **DURASI:** 1,5 menit
- **PEMBUKA:** "Pipeline kita sudah jalan (M1) dan SQL kita sudah benar (M2). Apakah itu cukup?"
- **TANYAKAN KE PESERTA:** "Dari delapan kotak di atas, mana yang paling sering dilupakan tim Anda?"
- **MISKONSEPSI:** "Data quality = cleansing" — cleansing hanya satu aktivitas.

### Slide 3 — What you will be able to do after M3
_Introduction · Learning Objectives · CORE · 1 menit_

- **TUJUAN:** Peserta tahu lima kemampuan yang diharapkan setelah M3 dan posisi M3 di pipeline.
- **PEMBUKA:** "M1 memindahkan data, M2 memastikan query benar. Sekarang pertanyaannya: apakah data yang kita pindahkan layak dipercaya?"
- **KONSEP:** Bacakan lima tujuan secara singkat. Tekankan tujuan 1 (lima kontrol yang sering tertukar) dan 3 (anomali memicu review, bukan penolakan) — dua miskonsepsi paling umum.
- **CARA MEMBACA VISUAL:** Alur bawah = task yang berjalan di SETIAP run pipeline: staging.stg_claims (database, hasil transform M1) → profil + Great Expectations + custom rules (script) → metrik batch + skor anomali (model) → quality gate (script) → warehouse atau quarantine (database). Bentuk node mengikuti legenda yang sama di semua modul.
- **TANYAKAN KE PESERTA:** "Dari lima kotak ini, mana yang menurut Anda boleh menghentikan publikasi?" (jawaban dibahas di slide 10 dan 49).
- **MISKONSEPSI:** "Profiling dan anomaly detection ikut memblok data" — tidak; hanya gate (berdasarkan rule) yang memutuskan.
- **TRANSISI:** Mulai dari risiko bisnis: kenapa pipeline hijau belum tentu data benar.
- **DURASI:** 1 menit

### Slide 4 — Correct SQL + incorrect data = incorrect business information
_A. Business Context · CORE · 2 menit_

- **TUJUAN:** Peserta membedakan empat jenis 'benar'.
- **KONSEP UTAMA & YANG DIJELASKAN:** Mulai dari M2: SQL yang benar secara logika dan efisien tetap bisa menghasilkan angka salah jika input-nya salah. Contoh: query total klaim per produk benar, tetapi ada klaim dikirim ulang dua kali; total menjadi terlalu besar. Jelaskan empat pertanyaan berbeda: (1) Apakah query benar? (M2). (2) Apakah data benar? (M3). (3) Apakah pipeline berhasil dijalankan? (M4 — status SUCCESS hanya berarti tidak ada error teknis). (4) Apakah informasi bisa dipercaya untuk keputusan bisnis? Hanya jika ketiganya terpenuhi.
- **ALASAN FUNDAMENTAL:** Database dan orchestrator hanya memeriksa sintaks, tipe, dan error teknis. Mereka tidak tahu bahwa claim_number yang sama dikirim dua kali, atau bahwa klaim merujuk ke polis yang tidak ada.
- **CONTOH ASURANSI / PROYEK:** Bukti proyek: full load V1 berstatus SUCCESS. Dari 17.191 klaim yang diekstrak, 374 dikarantina dan 151 duplikat dibuang, sehingga 16.666 dipublikasikan. Seandainya tidak ada kontrol kualitas, ratusan baris bermasalah itu akan masuk warehouse dengan status SUCCESS yang sama.
- **KATA KUNCI YANG DITEKANKAN:** A pipeline can execute successfully while delivering incorrect data.
- **MISKONSEPSI UMUM:** 'Kalau job hijau, datanya benar.' Salah: hijau hanya berarti tidak ada exception.
- **PERTANYAAN PESERTA & JAWABAN:** 'Bukankah constraint database sudah cukup?' — Constraint (NOT NULL, FK) membantu, tetapi banyak aturan bisnis (klaim ≤ 5× sum assured, tanggal kejadian ≤ tanggal pengajuan, volume harian wajar) tidak bisa atau tidak praktis diekspresikan sebagai constraint, dan data staging sengaja dibuat longgar agar bisa diperiksa dulu.
- **TRANSISI:** Masalah apa saja yang disimulasikan di proyek, dan apa dampaknya?
- **DURASI:** 2 menit
- **PEMBUKA:** "Query benar + data salah = angka salah, dengan status hijau."
- **TANYAKAN KE PESERTA:** "Siapa yang bertanggung jawab bila dashboard salah tetapi job SUCCESS?"

### Slide 5 — Insurance case: where bad data comes from and what it breaks
_A. Business Context · CORE · 1 menit_

- **TUJUAN:** Menghubungkan masalah data nyata di proyek dengan dampak bisnis.
- **KONSEP UTAMA & YANG DIJELASKAN:** Data sintetis proyek sengaja diinjeksi masalah kualitas yang terdokumentasi. Angka di tabel berasal dari checklist yang dihasilkan pipeline (run dag1_basic_etl__143409, 17.633 baris klaim dievaluasi). Bacakan dua atau tiga contoh saja, lalu fokus ke rantai dampak di bawah.
- **ALASAN FUNDAMENTAL:** Kesalahan di sumber menyebar: transformasi memprosesnya tanpa error, warehouse menyimpannya, dashboard menampilkannya, manajemen memutuskan berdasarkan angka itu. Semakin jauh ke hilir, semakin mahal memperbaikinya.
- **CONTOH ASURANSI / PROYEK:** Duplikat claim_number → total klaim terlalu besar di laporan klaim dan rekonsiliasi keuangan. Klaim ke polis tidak valid → join ke dim_policy hilang atau salah produk → loss ratio per produk salah. Missing batch → dashboard harian tampak 'turun' padahal datanya terlambat. Model ML yang dilatih pada data kotor mempelajari pola yang salah. Untuk pelaporan regulasi, angka harus bisa dijelaskan asal-usulnya.
- **KATA KUNCI YANG DITEKANKAN:** Masalah di tabel adalah hasil eksekusi proyek; dampak di sebelah kanan adalah konsekuensi umum (ilustratif).
- **MISKONSEPSI UMUM:** 'Masalah data itu urusan sistem sumber.' Sebagian ya, tetapi Data Engineer bertanggung jawab mendeteksi dan mencegah penyebarannya.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa angka di lab saya bisa sedikit berbeda?' — Setiap run dan versi data menghasilkan angka sedikit berbeda (misalnya LAB.md menunjukkan CLM_AMOUNT_POSITIVE 52 di run lain). Yang penting polanya.
- **TRANSISI:** Sebelum memperbaiki, kita perlu definisi: apa arti 'kualitas data'?
- **DURASI:** 1 menit
- **PEMBUKA:** "Data sintetis proyek sengaja diberi masalah yang terdokumentasi — mari lihat jumlahnya."
- **TANYAKAN KE PESERTA:** "Masalah mana yang paling mahal bila lolos ke laporan regulator?"

### Slide 6 — Data quality means fitness for an intended use
_B. Data Quality Fundamentals · CORE · 1 menit_

- **TUJUAN:** Peserta memahami 'fitness for use' dan lima aktivitas yang sering dicampur.
- **KONSEP UTAMA & YANG DIJELASKAN:** Kualitas data bukan sifat absolut. Data yang sama bisa cukup baik untuk satu keperluan dan tidak cukup untuk keperluan lain. Contoh: total klaim bulanan cukup untuk laporan eksekutif, tetapi tidak cukup untuk menilai risiko satu klaim karena detail per klaim hilang. Karena itu kualitas selalu diukur terhadap kebutuhan: definisi data, grain, kebutuhan ketepatan waktu, tingkat risiko, dan toleransi kesalahan.
- **ALASAN FUNDAMENTAL:** Wang & Strong (1996) menunjukkan bahwa bagi pengguna data, kualitas jauh lebih luas dari sekadar akurasi; konteks tugas menentukan apakah data cukup baik.
- **MEKANISME TEKNIS / STATISTIK:** Lima aktivitas: profiling = memahami kondisi data; validation = mengevaluasi data terhadap aturan; cleansing = mengoreksi; monitoring = mengamati terus-menerus; management = kebijakan, pemilik, proses perbaikan.
- **CONTOH ASURANSI / PROYEK:** Di proyek: synonym 'APPRVD' dipetakan ke 'APPROVED' saat transformasi (cleansing yang disetujui), tetapi klaim dengan polis tidak valid TIDAK dikoreksi otomatis — dikarantina untuk investigasi.
- **KATA KUNCI YANG DITEKANKAN:** Not every detected issue should be corrected automatically. Beberapa butuh investigasi, karantina, atau persetujuan pemilik bisnis.
- **MISKONSEPSI UMUM:** 'Data quality = data cleansing.' Cleansing hanya satu aktivitas, dan koreksi otomatis yang salah justru menyembunyikan masalah.
- **PERTANYAAN PESERTA & JAWABAN:** 'Siapa yang memutuskan data cukup baik?' — Pemilik data (business owner) bersama data governance; Data Engineer mengimplementasikan dan mengukurnya.
- **TRANSISI:** Bagaimana mengurai 'kualitas' menjadi bagian yang bisa diukur? Dengan dimensi.
- **DURASI:** 1 menit
- **PEMBUKA:** "Data yang sama bisa 'bagus' untuk satu laporan dan 'buruk' untuk keputusan lain."
- **TANYAKAN KE PESERTA:** "Untuk laporan apa total klaim bulanan sudah cukup?"

### Slide 7 — Seven data quality dimensions, measured on insurance data
_B. Data Quality Fundamentals · CORE · 1 menit_

- **TUJUAN:** Peserta bisa mendefinisikan dan mengukur tujuh dimensi.
- **KONSEP UTAMA & YANG DIJELASKAN:** Untuk setiap dimensi jelaskan: definisi, contoh asuransi, cara ukur, dan dampak. Completeness: claim_type kosong → laporan per jenis klaim tidak lengkap. Accuracy: apakah claimed_amount sama dengan dokumen klaim asli? Ini butuh sumber otoritatif atau rekonsiliasi; data tidak bisa membuktikan akurasinya sendiri. Validity: claim_status harus salah satu dari SUBMITTED, UNDER_ASSESSMENT, APPROVED, REJECTED, SETTLED. Uniqueness: satu claim_number satu klaim di grain klaim. Consistency: settled_amount tidak boleh lebih besar dari assessed_amount. Timeliness: data tersedia sebelum laporan pagi; proyek memakai freshness SLA 26 jam dan late_arrival_rate. Referential integrity: setiap klaim harus menunjuk polis yang ada dan valid.
- **ALASAN FUNDAMENTAL:** Dimensi memecah pertanyaan abstrak 'apakah data bagus?' menjadi pertanyaan yang bisa dihitung.
- **KATA KUNCI YANG DITEKANKAN:** Tidak ada satu klasifikasi universal. ISO/IEC 25012 punya 15 karakteristik; DAMA dan Wang & Strong mengelompokkan berbeda. Tujuh dimensi ini adalah set praktis untuk pipeline.
- **MISKONSEPSI UMUM:** 'Semua rule lulus berarti data akurat.' Akurasi hampir selalu membutuhkan pembanding eksternal.
- **PERTANYAAN PESERTA & JAWABAN:** 'Timeliness itu masalah data atau masalah pipeline?' — Keduanya; M3 mengukur dampaknya pada data (late arrival, missing batch), M4 memonitor pipeline-nya.
- **TRANSISI:** Dimensi memberi tahu APA yang diperiksa; level memberi tahu di cakupan MANA.
- **DURASI:** 1 menit
- **PEMBUKA:** "Tujuh dimensi, masing-masing dengan cara ukur dan kontrol proyek."
- **TANYAKAN KE PESERTA:** "Dimensi mana yang TIDAK bisa dibuktikan hanya dari data itu sendiri?" (accuracy).

### Slide 8 — Quality is assessed at four levels: field, record, dataset, batch
_B. Data Quality Fundamentals · CORE · 0,5 menit_

- **TUJUAN:** Peserta melihat bahwa satu jenis check tidak cukup.
- **KONSEP UTAMA & YANG DIJELASKAN:** Field-level memeriksa satu nilai. Record-level memeriksa hubungan antar kolom dalam satu baris. Dataset-level memeriksa hubungan antar baris atau antar tabel (duplikat, foreign key). Batch-level memeriksa perilaku keseluruhan kiriman data hari itu (volume, rate). Batch yang semua barisnya valid tetap bisa bermasalah, misalnya hanya berisi 0 klaim.
- **CONTOH ASURANSI / PROYEK:** Proyek: custom rules di quality.py bekerja di level field/record/dataset; GX memeriksa batch secara keseluruhan dengan toleransi 'mostly'; batch_metrics dan anomaly detection bekerja di level batch harian.
- **KATA KUNCI YANG DITEKANKAN:** Berbeda level → berbeda metrik → berbeda tindakan (quarantine baris vs hold batch).
- **TRANSISI:** Satu perbedaan kritis lagi: data tidak valid vs data tidak biasa.
- **DURASI:** 0,5 menit
- **PEMBUKA:** "Satu nilai, satu baris, satu tabel, satu hari kiriman — empat level berbeda."
- **TANYAKAN KE PESERTA:** "Bisakah semua baris valid tetapi batch tetap bermasalah?" (ya: 0 klaim atau 116 vs baseline 36).
- **CATATAN DATA:** angka batch diperbarui ke evidence skenario C terbaru (27 Juli 2026: 116 klaim vs baseline hari-sama 36).

### Slide 9 — Invalid is not the same as unusual
_B. Data Quality Fundamentals · CORE · 1,5 menit_

- **TUJUAN:** Perbedaan paling penting di modul ini.
- **KONSEP UTAMA & YANG DIJELASKAN:** Invalid = melanggar aturan yang disetujui; keputusannya deterministik (ya/tidak). Unusual = berbeda jauh dari perilaku historis; keputusannya probabilistik dan butuh investigasi. Dua hal ini independen: satu klaim dengan amount −1.000.000 mungkin tidak 'aneh' secara statistik jika banyak klaim kecil, tetapi tetap invalid. Sebaliknya klaim meninggal sebesar sum assured sangat besar dibanding klaim rawat jalan, tetapi sah.
- **ALASAN FUNDAMENTAL:** Kalau anomali diperlakukan sebagai error, kita akan menolak data sah. Kalau rule violation hanya dianggap 'anomali', kita akan mempublikasikan data yang jelas salah.
- **CONTOH ASURANSI / PROYEK:** Proyek: klaim DEATH/CRITICAL_ILLNESS sebesar sum assured membuat distribusi amount sangat miring (skewness 20,26 di profil). Itu valid. Rule CLM_AMOUNT_POSITIVE menangkap amount ≤ 0, yang invalid apa pun distribusinya.
- **KATA KUNCI YANG DITEKANKAN:** Invalid data is not always statistically unusual. Unusual data is not always invalid. Anomali bukan fraud.
- **MISKONSEPSI UMUM:** 'Anomaly detection = fraud detection.' Di M3 anomali adalah sinyal kualitas data di level batch; klasifikasi risiko klaim dibahas di M5.
- **PERTANYAAN PESERTA & JAWABAN:** 'Apakah anomali boleh memblokir publikasi?' — Di proyek ini tidak: anomali memicu review manusia (PENDING_REVIEW), tidak pernah auto-reject. Kebijakan lain mungkin, tetapi harus disetujui.
- **TRANSISI:** Di titik mana dalam pipeline kontrol-kontrol ini dijalankan?
- **DURASI:** 1,5 menit
- **PEMBUKA:** "Ini perbedaan paling penting di modul: invalid ≠ unusual."
- **TANYAKAN KE PESERTA:** "Klaim DEATH sebesar sum assured — invalid atau unusual?"

### Slide 10 — Five controls that are often confused
_B. Data Quality Fundamentals · CORE · 2 menit_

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
- **DURASI:** 2 menit

### Slide 11 — One real batch through the five controls (scenario B)
_B. Data Quality Fundamentals · CORE · 1,5 menit_

- **TUJUAN:** Melihat lima kontrol bekerja pada satu batch nyata, dalam urutan task pipeline yang sebenarnya.
- **PEMBUKA:** "Ini batch skenario B, 26 Juli 2026 (simulasi): sistem upstream mengirim klaim dengan nilai negatif dan status di luar domain."
- **KONSEP:** Baca kiri ke kanan sesuai urutan task di msig_de/pipeline.py: schema_validation (task ke-4) lolos; profile (task ke-7) hanya membuat ringkasan; great_expectations (task ke-8) menemukan 13 dari 72 nilai tak terduga pada claimed_amount dan claim_status (expectation CRITICAL, mostly 0.95 → gagal); anomaly_inference (task ke-10) menulis alert WARNING abnormal_batch_detected; quality_gate menjalankan custom rules (evaluate) lalu decide_gate. Custom rule CLM_AMOUNT_POSITIVE dan CLM_STATUS_VALID gagal 13/72 = 18,06% > 5% → naik dari ERROR ke CRITICAL → FAIL.
- **HASIL:** run BLOCKED; 27 baris quarantine (satu baris per kombinasi record × rule; 14 klaim unik); satu baris penahan batch QUALITY_GATE_FAIL; watermark tidak di-commit sehingga run recovery mengekstrak ulang perubahan yang sama dan SUCCESS setelah upstream diperbaiki.
- **SUMBER:** scenario_B.json (gate, critical_rules 4, quarantined_records 27) dan WORKED_EXAMPLES.md Example B langkah 3–15.
- **TANYAKAN KE PESERTA:** "Seandainya alert anomali tidak muncul, apakah keputusan gate berubah?" (tidak — gate hanya membaca dq_results).
- **MISKONSEPSI:** "Baris yang valid di batch ini tetap terbit" — tidak; gate FAIL menahan seluruh batch, termasuk 54 baris VALID.
- **TRANSISI:** Di mana saja kontrol ini ditempatkan sepanjang pipeline M1? Empat checkpoint.
- **DURASI:** 1,5 menit

### Slide 12 — Quality checkpoints across the M1 pipeline
_C. Quality Checkpoints · CORE · 2 menit_

- **TUJUAN:** Peserta tahu di mana kontrol kualitas ditempatkan.
- **KONSEP UTAMA & YANG DIJELASKAN:** Proyek punya 19 task di main pipeline. Kelompokkan ke empat checkpoint. CP1 (setelah ekstraksi): apakah sumber tersedia, tabel ada, kolom wajib ada — kolom hilang dianggap breaking dan menghentikan run. CP2 (setelah transformasi): transformasi sendiri bisa menimbulkan error (ingat fan-out di M2), jadi profiling dan validasi dijalankan pada staging. CP3 (sebelum publikasi): metrik batch, inference anomali, dan quality gate memutuskan publikasi. CP4 (setelah publikasi): rekonsiliasi membuktikan tidak ada baris yang hilang, lalu watermark baru di-commit.
- **ALASAN FUNDAMENTAL:** Validasi awal mencegah masalah struktur dan kelengkapan menyebar. Write ke database yang berhasil tidak membuktikan dataset lengkap atau benar; karena itu ada verifikasi pasca-publikasi.
- **MEKANISME TEKNIS / STATISTIK:** Persamaan rekonsiliasi: extracted = quarantined + deduplicated + published. Bukti V1 klaim: 17.191 = 374 + 151 + 16.666, selisih 0, status PASS.
- **KATA KUNCI YANG DITEKANKAN:** Pre-publication prevention vs post-publication verification. Tidak semua check harus ada di setiap checkpoint.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa watermark di-commit paling akhir?' — Jika publikasi atau rekonsiliasi gagal, watermark tidak maju sehingga data yang sama diekstrak ulang di run berikutnya (safe recovery, M1).
- **TRANSISI:** Checkpoint 2 dimulai dengan memahami data: profiling.
- **DURASI:** 2 menit
- **PEMBUKA:** "Empat checkpoint, bukan satu pemeriksaan besar di akhir."
- **TANYAKAN KE PESERTA:** "Kenapa watermark hanya di-commit setelah rekonsiliasi?"

### Slide 13 — Profiling describes the data; it does not decide what is acceptable
_D. Data Profiling · CORE · 1 menit_

- **TUJUAN:** Peserta paham apa yang dihasilkan profiling dan batasannya.
- **KONSEP UTAMA & YANG DIJELASKAN:** Urutan mengajar: (1) kenapa kita perlu memahami kondisi data sebelum menulis aturan; (2) tiga jenis profiling; (3) bedakan dengan metadata dari M2. Metadata menjawab 'kolom apa, tipe apa, relasi apa' tanpa membaca isi. Profiling membaca nilai: berapa yang kosong, berapa nilai unik, bagaimana distribusinya.
- **ALASAN FUNDAMENTAL:** Kita tidak bisa menulis aturan yang masuk akal tanpa mengetahui kondisi data. Tetapi profiling hanya memberi observasi: '0,5% claim_type kosong' bukan keputusan bahwa itu salah.
- **CONTOH ASURANSI / PROYEK:** Struktural: claims punya 12 kolom yang diprofil, claim_id unik 100%. Konten: claimed_amount sangat miring. Relasi: apakah setiap policy_id di klaim ada di policies (join cardinality N:1).
- **KATA KUNCI YANG DITEKANKAN:** Metadata describes structure; profiling examines values. Profiling ≠ validation.
- **MISKONSEPSI UMUM:** 'Kalau profiling menandai outlier, berarti datanya salah.' Tidak — outlier statistik bisa sah.
- **TRANSISI:** Untuk membaca profil, kita perlu beberapa statistik dasar, terutama mean vs median.
- **DURASI:** 1 menit
- **PEMBUKA:** "Sebelum menulis rule, kenali datanya — tetapi profil tidak memutuskan apa pun."
- **TANYAKAN KE PESERTA:** "'0,5% claim_type kosong' — itu observasi atau keputusan?"

### Slide 14 — What profiling statistics tell a Data Engineer
_D. Data Profiling · CORE · 1,5 menit_

- **TUJUAN:** Statistik dasar menjadi alat baca, bukan definisi hafalan.
- **KONSEP UTAMA & YANG DIJELASKAN:** Mulai dari contoh lima klaim: 5, 7, 8, 10, dan 500 juta. Mean = (5+7+8+10+500)/5 = 106 juta; median = 8 juta. Satu klaim besar menarik mean jauh dari nilai tipikal. Itulah yang terjadi di data klaim asuransi: klaim meninggal atau penyakit kritis bernilai sebesar sum assured.
- **MEKANISME TEKNIS / STATISTIK:** Count/frequency/percentage → volume dan proporsi kategori. Min/max → batas fisik dan nilai tak mungkin. Mean → rata-rata, sensitif terhadap ekstrem. Median → nilai tengah, robust. SD → seberapa jauh sebaran dari mean (juga sensitif terhadap ekstrem). Quantile/IQR → sebaran robust (Q1, Q3). Distribution → bentuk (miring, multimodal). Correlation → dua variabel bergerak bersama; tidak membuktikan sebab-akibat (contoh: jumlah klaim dan jumlah polis aktif berkorelasi karena keduanya bergantung pada ukuran portofolio).
- **CONTOH ASURANSI / PROYEK:** Data proyek: profil YData menandai claimed_amount 'highly skewed (γ1 = 20,26)'. Rata-rata dari mean harian ≈ Rp134,3 juta, sedangkan median harian tipikal ≈ Rp9,1 juta. Detektor anomali proyek sengaja memakai median karena alasan ini.
- **KATA KUNCI YANG DITEKANKAN:** Untuk data finansial yang miring, median dan quantile lebih bisa dipercaya daripada mean dan SD.
- **MISKONSEPSI UMUM:** 'Correlation tinggi berarti satu kolom menyebabkan kolom lain.'
- **PERTANYAAN PESERTA & JAWABAN:** 'Apakah kita harus membuang outlier?' — Tidak secara otomatis. Outlier diinvestigasi; jika sah, dipertahankan.
- **TRANSISI:** Sekarang ubah observasi menjadi metrik kualitas yang terukur.
- **DURASI:** 1,5 menit
- **PEMBUKA:** "Lima klaim: 5, 7, 8, 10, 500 juta. Berapa rata-ratanya? Berapa mediannya?"
- **TANYAKAN KE PESERTA:** "Mana yang lebih jujur menggambarkan klaim tipikal?"
- **CATATAN DATA:** statistik kedatangan harian diperbarui dari monitoring.batch_metrics (581 hari, read-only 2026-12-13).

### Slide 15 — From observations to data quality metrics
_D. Data Profiling · CORE · 1 menit_

- **TUJUAN:** Peserta bisa menghitung dan menafsirkan metrik kualitas.
- **KONSEP UTAMA & YANG DIJELASKAN:** Setiap metrik harus punya: definisi, rumus, unit (%), denominator (nilai yang layak dievaluasi), interpretasi, dan batasan. Missing-value rate = jumlah nilai kosong yang seharusnya terisi / total nilai yang layak × 100%. Hitung bersama: 85 / 17.633 = 0,48%.
- **MEKANISME TEKNIS / STATISTIK:** Duplicate rate: definisi duplikat harus mengikuti grain. Profil YData melaporkan 'Duplicate rows 0' karena membandingkan seluruh kolom; tetapi di grain bisnis ada 153 claim_number yang dikirim ulang (claim_id berbeda, claim_number sama). Kalau definisinya salah, metriknya menyesatkan.
- **CONTOH ASURANSI / PROYEK:** Validity rate claim_status 99,90%; referential integrity 98,74%. Rate kecil tetap berarti ratusan klaim.
- **KATA KUNCI YANG DITEKANKAN:** Denominator dan grain menentukan arti metrik.
- **MISKONSEPSI UMUM:** '0,5% itu kecil, abaikan.' Tergantung dampak: 85 klaim tanpa jenis membuat laporan per jenis klaim tidak lengkap.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa denominator 17.633 bukan 17.191?' — Run berbeda: 17.633 adalah baris yang dievaluasi pada run dag1; 17.191 adalah yang diekstrak pada full load V1 evidence. Selalu sebutkan run-nya.
- **TRANSISI:** Siapa yang menghitung profil lengkap secara otomatis? YData Profiling.
- **DURASI:** 1 menit
- **PEMBUKA:** "Setiap metrik butuh definisi, rumus, satuan, dan denominator."
- **TANYAKAN KE PESERTA:** "Duplikat menurut YData 0, menurut bisnis 153 — mana yang benar?" (tergantung grain).

### Slide 16 — YData Profiling in the project: report, findings, limits
_D. Data Profiling · CORE · 1 menit_

- **TUJUAN:** Peserta bisa membaca laporan YData, bukan sekadar menjalankannya.
- **KONSEP UTAMA & YANG DIJELASKAN:** Screenshot adalah laporan asli dari proyek (claims_full.html). Baca bersama: 8.000 baris sampel (bukan seluruh 17 ribu), 40 sel kosong (claim_type 7.960 dari 8.000 terisi), 0 duplicate rows (ingat: berbeda dengan duplikat bisnis di claim_number). Alert claim_status 'highly imbalanced' — wajar karena sebagian besar klaim sudah SETTLED; ini observasi, bukan error. claimed_amount: mean Rp123,7 juta, maksimum Rp16,7 miliar, 10 nilai nol.
- **ALASAN FUNDAMENTAL:** Kolom RESTRICTED (nama, NIK, email, telepon, alamat, rekening bank, diagnosis) dikecualikan sebelum profiling, karena laporan HTML bisa membocorkan nilai yang paling sering muncul.
- **MEKANISME TEKNIS / STATISTIK:** Mode minimal mematikan komputasi mahal (korelasi, interaksi) dan direkomendasikan untuk data besar; mode full lebih lengkap tetapi lebih berat. Proyek: minimal untuk empat tabel, full untuk claims dan policies dengan sampel 8.000. Chi-square dimatikan karena masalah kompatibilitas scipy (tercatat di PROJECT_STATUS).
- **KATA KUNCI YANG DITEKANKAN:** Kapan full, kapan sampel, kapan metrik ringan: full untuk eksplorasi awal dataset baru; sampel untuk tabel besar; metrik ringan in-pipeline (task 'profile' menghitung completeness dan null rate setiap run).
- **MISKONSEPSI UMUM:** 'Tipe data yang ditebak YData pasti benar.' claim_id ditebak 'Real number' padahal itu identifier.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa minimum claimed_amount 0, padahal ada rule amount > 0?' — Profil dibuat dari versi staging terbaru; nilai 0 tetap ada di staging dan justru ditangkap rule CLM_AMOUNT_POSITIVE lalu dikarantina. Profiling melihat, rule memutuskan.
- **TRANSISI:** Temuan profiling belum menjadi aturan. Bagaimana prosesnya?
- **DURASI:** 1 menit
- **PEMBUKA:** "Ini laporan YData asli dari proyek. Kita belajar membacanya, bukan sekadar menjalankannya."
- **TANYAKAN KE PESERTA:** "Kenapa diagnosis_code tidak ada di laporan?" (RESTRICTED dibuang sebelum profiling).

### Slide 17 — From profiling findings to approved quality rules
_D. Data Profiling · CORE · 1 menit_

- **TUJUAN:** Peserta tidak langsung mengubah temuan menjadi rule.
- **KONSEP UTAMA & YANG DIJELASKAN:** Contoh: profil menemukan claim_type kosong. Pertanyaan Data Engineer: apakah kolom ini wajib untuk proses bisnis? Jawabannya datang dari pemilik bisnis, bukan dari data. Di proyek, keputusan (asumsi pelatihan) adalah WARNING + RECORD: baris tetap dipublikasikan dengan claim_type UNKNOWN dan dicatat. Sebaliknya claim_id kosong tidak bisa diterima sama sekali.
- **ALASAN FUNDAMENTAL:** Data historis bisa sudah mengandung error. Jika kita membuat rule 'claimed_amount ≤ maksimum historis', kita mengesahkan kesalahan masa lalu dan menolak klaim sah yang lebih besar.
- **KATA KUNCI YANG DITEKANKAN:** Historical observation ≠ business rule. Rule harus disetujui, didokumentasikan, berversi.
- **PERTANYAAN PESERTA & JAWABAN:** 'Bolehkah AI mengusulkan rule dari profil?' — Boleh sebagai draft untuk direview; tidak boleh langsung di-enforce tanpa persetujuan.
- **TRANSISI:** Sekarang kita menulis rule. Jenis rule apa saja?
- **DURASI:** 1 menit
- **PEMBUKA:** "Temuan profil bukan rule. Rule butuh investigasi, diskusi bisnis, dan persetujuan."
- **TANYAKAN KE PESERTA:** "Siapa yang berhak memutuskan claim_type wajib atau tidak?"

### Slide 18 — Nine rule types, mapped to the project's rule catalog
_E. Rule-Based Validation · CORE · 1,5 menit_

- **TUJUAN:** Peserta mengenali jenis rule dan contohnya di proyek.
- **KONSEP UTAMA & YANG DIJELASKAN:** Rule deterministik tidak butuh training: kondisi terpenuhi atau tidak. Telusuri grid: schema (kolom wajib ada), completeness, uniqueness pada grain, range, domain (himpunan nilai sah), pattern (format), cross-field (logika antar kolom), referential integrity (rujukan ke tabel lain), reconciliation (source vs target).
- **CONTOH ASURANSI / PROYEK:** CLM_AMOUNT_VS_SUM_ASSURED (klaim ≤ 5× sum assured) dan CLM_AMOUNT_ABOVE_SA_WARN (> 1,1× sum assured = WARNING) adalah ASUMSI PELATIHAN, bukan kebijakan MSIG. Referential rule di proyek berjalan berurutan parent → child sehingga cascade terdeteksi: klaim pada polis yang dikarantina ikut dikarantina.
- **KATA KUNCI YANG DITEKANKAN:** Bedakan approved business requirement dan illustrative training assumption.
- **MISKONSEPSI UMUM:** 'Range rule = outlier rule.' Range rule berasal dari aturan bisnis; outlier berasal dari statistik.
- **TRANSISI:** Sebagian rule bersifat teknis, sebagian adalah keputusan bisnis.
- **DURASI:** 1,5 menit
- **PEMBUKA:** "Sembilan jenis rule, semuanya ada contohnya di katalog proyek."
- **TANYAKAN KE PESERTA:** "CLM_LATE_REPORTING (Lab M3.3) masuk jenis yang mana?" (cross-field / timeliness).

### Slide 19 — Anatomy of a rule in msig_de/quality.py
_E. Rule-Based Validation · CORE · 1,5 menit_

- **TUJUAN:** Peserta bisa membaca satu definisi rule dan tahu arti setiap field.
- **PEMBUKA:** "Setiap rule di proyek adalah satu objek Rule dengan enam field. Kalau Anda bisa membaca satu, Anda bisa membaca 33."
- CARA MEMBACA KODE (bertahap): (1) baris 'rule_id' = nama stabil, muncul di monitoring.dq_results, staging.quarantine, dan kolom _dq_issues di staging; (2) 'severity' = seberapa serius, menentukan konsekuensi; (3) 'action' = apa yang terjadi pada baris yang gagal; (4) 'check' = fungsi yang mengembalikan Series boolean, True pada baris yang GAGAL. Lalu tunjuk contoh CLM_AMOUNT_POSITIVE: tabel claims, ERROR, QUARANTINE, gagal bila claimed_amount kosong atau ≤ 0.
- **ISTILAH:** 'Rule fired' = check() bernilai True untuk sebuah baris; rule_id ditambahkan ke _dq_issues baris itu. Argumen d = DataFrame staging tabel tersebut untuk run ini; r = reference set dari warehouse (mis. policy_ids) ditambah baris valid batch ini (_extend_refs).
- **TANYAKAN KE PESERTA:** "Kenapa check mengembalikan True untuk baris yang gagal, bukan yang lolos?" (agar jumlah gagal = fail.sum()).
- **MISKONSEPSI:** "Severity dan action itu sama" — tidak: CLM_DUPLICATE_CLAIM_NUMBER berseverity WARNING tetapi action DEDUP.
- **TRANSISI:** Lihat apa yang terjadi pada lima baris contoh.
- **DURASI:** 1,5 menit

### Slide 20 — Rule anatomy on sample data: from rule fired to gate
_E. Rule-Based Validation · CORE · 2,5 menit_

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
- **DURASI:** 2,5 menit

### Slide 21 — Technical rules vs business rules — and where GenAI fits
_E. Rule-Based Validation · CORE · 1 menit_

- **TUJUAN:** Peserta paham bahwa rule bisnis adalah keputusan yang harus dikelola.
- **KONSEP UTAMA & YANG DIJELASKAN:** Rule teknis bisa diturunkan dari kontrak data dan tipe kolom. Rule bisnis butuh pemilik: siapa yang memutuskan bahwa klaim boleh sampai 5× sum assured? Rule bisnis harus didefinisikan, disetujui, didokumentasikan, diberi versi, diuji, dimonitor, dan direview ketika proses klaim berubah.
- **ALASAN FUNDAMENTAL:** Rule yang salah lebih berbahaya daripada tidak ada rule, karena memberikan rasa aman palsu atau mengkarantina data sah.
- **CONTOH ASURANSI / PROYEK:** Lab M3.3: kebutuhan bisnis 'klaim dilaporkan > 14 hari setelah kejadian' → WARNING + RECORD (bukan data salah). Peserta menambahkannya lewat hook MSIG_EXTRA_RULES; pipeline memvalidasi bahwa rule_id unik dan severity sah.
- **KATA KUNCI YANG DITEKANKAN:** AI can draft; humans approve; the pipeline enforces.
- **PERTANYAAN PESERTA & JAWABAN:** 'Apa bedanya dengan M2?' — M2: AI menulis SQL dari metadata yang disetujui. M3: AI boleh membantu merumuskan rule, tetapi keputusan rule tetap milik bisnis.
- **TRANSISI:** Bagaimana framework seperti Great Expectations menuliskan rule?
- **DURASI:** 1 menit
- **PEMBUKA:** "Rule teknis bisa diturunkan dari contract; rule bisnis butuh pemilik."
- **TANYAKAN KE PESERTA:** "Bolehkah GenAI langsung menambahkan rule ke pipeline?" (tidak: AI drafts, humans approve, pipeline enforces).
- **MISKONSEPSI:** "Rule yang lebih ketat selalu lebih aman" — rule salah bisa mengkarantina data sah.

### Slide 22 — Lab M3.3 rule CLM_LATE_REPORTING: late is recorded, not rejected
_E. Rule-Based Validation · Lab M3.3 · CORE · 2 menit_

- **TUJUAN:** Peserta memahami perilaku rule CLM_LATE_REPORTING (Lab M3.3) sebelum mengerjakannya, tanpa melihat solusi kode.
- **PEMBUKA:** "Unit klaim ingin tahu klaim yang dilaporkan lebih dari 14 hari setelah kejadian. Apakah itu data salah?"
- KRITERIA (dari LAB.md M3.3): selisih hari = submission_date − incident_date; gagal (rule fired) bila > 14; tepat 14 bukan terlambat; tanggal kosong tidak dianggap gagal; rule_id, table, severity WARNING dan action RECORD sudah ditentukan di template dan tidak boleh diubah.
- CARA MEMBACA TABEL (contoh ILUSTRATIF): A dan B lolos (B tepat 14 hari = batas). C (15 hari) dan D (79 hari) fired → status WARNING, tetap terbit, tercatat di monitoring.dq_results dan checklist. E tanggal kejadian kosong → tidak gagal untuk rule ini. F: incident setelah submission → selisih negatif, rule ini tidak fired, tetapi rule lain CLM_INCIDENT_BEFORE_SUBMISSION (ERROR, QUARANTINE) yang menangkapnya. Satu baris bisa memicu beberapa rule.
- KENAPA WARNING + RECORD: keterlambatan pelaporan bisa sah (pasien dirawat lama, dokumen menyusul). Itu sinyal ketepatan waktu dan bahan analisis proses, bukan bukti data invalid dan bukan bukti fraud. Klaim tidak masuk staging.quarantine karena rule ini.
- CARA MENGAKTIFKAN (LAB.md): lengkapi TODO di latihan/m3_rule_baru.py; tambahkan baris MSIG_EXTRA_RULES di .env lokal; jalankan step05 --simulate 1 lalu step10; validasi dengan python 17_Praktikum/cek.py M3. Jangan menampilkan folder kunci/ atau .env di proyektor.
- **TANYAKAN KE PESERTA:** "Apa yang terjadi pada batch kalau rule ini diberi ERROR + QUARANTINE?" (diskusikan; jawaban dan angka nyata ada di panduan trainer).
- **MISKONSEPSI:** "Rule fired = latihan saya salah" — tidak; '❌ fail' di checklist berarti ada klaim terlambat.
- **TRANSISI:** Bagaimana framework deklaratif seperti Great Expectations menuliskan rule?
- **DURASI:** 2 menit

### Slide 23 — Great Expectations: define, execute, interpret
_E. Rule-Based Validation · CORE · 1,5 menit_

- **TUJUAN:** Peserta paham konsep GX tanpa menghafal API.
- **KONSEP UTAMA & YANG DIJELASKAN:** Bedakan tiga hal: mendefinisikan expectation (pernyataan deklaratif tentang data), mengeksekusinya pada batch tertentu, dan menafsirkan hasilnya. Di proyek dipakai GX Core 1.6.4 dengan context ephemeral (tidak disimpan ke file), Data Source pandas, Data Asset dataframe, Batch Definition 'whole dataframe', satu Expectation Suite per tabel, lalu batch.validate(suite). Severity disimpan di meta.
- **MEKANISME TEKNIS / STATISTIK:** 'mostly' = proporsi minimal baris yang harus lolos. claimed_amount: 20 baris gagal dari 17.633 (0,11%) → expectation tetap success karena lebih dari 95% lolos. Ini sengaja: GX menangani masalah sistemik level batch; baris individual ditangani custom rule yang mengkarantina.
- **CONTOH ASURANSI / PROYEK:** Jebakan nyata: ExpectColumnValuesToBeInSet untuk claim_type melaporkan 0 gagal, padahal 85 nilai kosong. Expectation tipe 'column map' tidak menilai NULL; completeness harus diperiksa dengan expectation not-null atau custom rule (CLM_TYPE_PRESENT).
- **KATA KUNCI YANG DITEKANKAN:** GX adalah framework validasi deterministik, bukan algoritma AI. Jangan mencampur API GX 0.x (validator, checkpoint lama) dengan 1.x.
- **MISKONSEPSI UMUM:** 'success: true berarti tidak ada baris buruk.' Dengan mostly < 1, tidak.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa tidak semua rule ditulis di GX?' — Rule lintas tabel yang butuh data referensi warehouse (misalnya polis valid) lebih mudah di custom Python; GX dipakai untuk kontrak batch yang deklaratif.
- **TRANSISI:** Kapan memakai SQL, Python, atau GX? (slide opsional)
- **DURASI:** 1,5 menit
- **PEMBUKA:** "Great Expectations: deklaratif, per batch, dengan toleransi mostly."
- **TANYAKAN KE PESERTA:** "Kalau 20 baris di luar rentang tetapi success = true, apakah baris itu terbit?" (tidak — custom rule mengkarantinanya).

### Slide 24 — SQL, custom Python or Great Expectations?
_E. Rule-Based Validation · OPTIONAL_REFERENCE · 0 menit_

- **TUJUAN:** Slide referensi; lewati bila waktu kurang.
- **KONSEP UTAMA & YANG DIJELASKAN:** SQL cocok untuk pemeriksaan set-based di database dan rekonsiliasi (tidak memindahkan data). Python cocok untuk logika bisnis kompleks dan aksi (quarantine, dedup). GX cocok untuk definisi standar yang bisa dipakai ulang dan hasil terstruktur. Pipeline enterprise biasanya memakai ketiganya.
- **ALASAN FUNDAMENTAL:** Tidak ada satu alat yang terbaik untuk semua jenis check; pilih berdasarkan lokasi data, kompleksitas logika, dan kebutuhan pelaporan.
- **TRANSISI:** Kembali ke inti: hasil validasi dan keputusan.
- **DURASI:** 0 menit (opsional; ±1,5 menit hanya jika waktu tersisa)
- **PEMBUKA:** "Slide referensi — pilih alat berdasarkan lokasi data, kompleksitas, dan pelaporan."
- **TANYAKAN KE PESERTA:** "Rekonsiliasi paling murah dikerjakan di mana?" (SQL di database).

### Slide 25 — Reading validation results and applying a severity policy
_E. Rule-Based Validation · CORE · 2 menit_

- **TUJUAN:** Peserta bisa membaca hasil validasi dan memahami kebijakan severity.
- **KONSEP UTAMA & YANG DIJELASKAN:** Kolom hasil: rule ID, deskripsi, evaluated rows, failed rows, failure rate, severity, status, action. Baca baris demi baris. Banyak rule gagal, tetapi gate tetap PASS_WITH_WARNINGS karena tidak ada CRITICAL: baris ERROR dikarantina satu per satu, sisanya dipublikasikan.
- **MEKANISME TEKNIS / STATISTIK:** Eskalasi: jika rule ERROR gagal di lebih dari 5% baris dan minimal 5 baris, severity naik menjadi CRITICAL karena itu masalah sistemik, bukan beberapa baris rusak. Ini terjadi di skenario B (35% klaim negatif/status invalid → CLM_AMOUNT_POSITIVE dan CLM_STATUS_VALID menjadi CRITICAL → gate FAIL → run BLOCKED).
- **CONTOH ASURANSI / PROYEK:** Contoh kebijakan umum (ilustratif): optional field kosong → warning; record invalid → quarantine; perubahan schema kritis → block; batch harian tidak lengkap → hold & investigate. Severity dan aksi harus ditetapkan berdasarkan dampak bisnis dan kebijakan operasional yang disetujui — angka 5% di proyek adalah asumsi pelatihan, bukan kebijakan MSIG.
- **KATA KUNCI YANG DITEKANKAN:** Passing all implemented rules only proves the data satisfies the defined checks — not that it is perfect.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa WARNING boleh lolos?' — Karena kebijakan eksplisit allow_warnings: true. Jika false, WARNING pun membuat gate FAIL.
- **TRANSISI:** Rule mendefinisikan yang dapat diterima. Berikutnya: mendeteksi yang tidak biasa, dimulai dari statistik.
- **DURASI:** 2 menit
- **PEMBUKA:** "Banyak rule gagal, tetapi gate PASS_WITH_WARNINGS. Kenapa?"
- **TANYAKAN KE PESERTA:** "Apa yang membuat ERROR menjadi CRITICAL?" (> 5% DAN ≥ 5 baris — dibahas detail dua slide lagi).

### Slide 26 — Escalation: an ERROR becomes CRITICAL when it is systemic
_E. Rule-Based Validation · CORE · 1,5 menit_

- **TUJUAN:** Peserta memahami aturan eskalasi ERROR → CRITICAL dan dua syaratnya.
- **PEMBUKA:** "Satu klaim negatif = record buruk. Delapan belas persen klaim negatif = sistem upstream rusak. Kode harus bisa membedakan keduanya."
- **CARA MEMBACA KODE:** (1) fail = Series boolean dari check(); (2) n_fail dan rate = jumlah dan proporsi gagal; (3) severity awal = severity rule; (4) baris yang disorot: bila severity ERROR DAN rate > max_error_rate_before_critical (0,05 di config.yaml) DAN n_fail ≥ 5 → CRITICAL. Severity setelah eskalasi yang ditulis ke dq_results; severity awal disimpan di details.base_severity.
- **CONTOH:** Kartu 1 dan 2 adalah EVIDENCE run B (inc_20261211T072342_b14c06): CLM_POLICY_EXISTS 1/72 tetap ERROR; CLM_AMOUNT_POSITIVE 13/72 = 18,06% naik ke CRITICAL. Kartu 3 ILUSTRATIF: 4 dari 50 = 8%, tetapi kurang dari 5 baris → tetap ERROR.
- KENAPA ADA SYARAT 5 BARIS: tanpa itu, batch kecil (mis. 10 klaim) akan diblok hanya karena 1 baris buruk (10%).
- **TANYAKAN KE PESERTA:** "Di file mana angka 5% diatur, dan apakah berlaku untuk rule WARNING?" (config.yaml › data_quality; tidak, hanya ERROR).
- **MISKONSEPSI:** "CRITICAL hanya bisa ditulis manual di definisi rule" — CRITICAL juga bisa hasil eskalasi.
- **TRANSISI:** Lihat seluruh hasil run B dan keputusan gate-nya.
- **DURASI:** 1,5 menit

### Slide 27 — Worked example B: 13 of 72 claims fail and the batch is blocked
_E. Rule-Based Validation · CORE · 1,5 menit_

- **TUJUAN:** Membaca hasil validasi nyata sebuah batch yang diblok, dari rule sampai tindak lanjut.
- **PEMBUKA:** "Ini bukti, bukan ilustrasi: run inc_20261211T072342_b14c06, skenario B."
- **CARA MEMBACA TABEL:** kolom Base severity = severity di definisi rule/expectation; Final severity = setelah eskalasi. Dua custom rule ERROR gagal 13/72 = 18,06% → CRITICAL. Dua expectation GX yang memang CRITICAL juga gagal (13 nilai tak terduga; mostly 0.95 tidak terpenuhi). CLM_POLICY_EXISTS hanya 1 baris → tetap ERROR (baris dikarantina). CLM_AMOUNT_ABOVE_SA_WARN = WARNING, hanya dicatat.
- GATE (gate.json, ditulis pipeline.t_quality_gate dari return decide_gate): decision FAIL, 4 critical_rules (2 custom + 2 GX berprefix GX:), 27 quarantined_records (satu baris per record × rule; 14 klaim unik), policy = salinan blok data_quality config saat run.
- **TINDAK LANJUT:** gate_branch → quarantine_batch (penanda *batch* QUALITY_GATE_FAIL), incident + diagnosis LLM + human review (M5/M6). commit_watermark tidak dijalankan dan tidak ada baris reconciliation; run recovery memakai low watermark yang sama sehingga data tidak hilang.
- **TANYAKAN KE PESERTA:** "Kenapa 54 baris VALID di batch ini juga tidak terbit?" (gate FAIL menahan seluruh batch).
- **MISKONSEPSI:** "27 quarantined = 27 klaim" — 27 baris quarantine untuk 14 klaim unik (claim 18145 muncul dua kali karena dua rule).
- **TRANSISI:** Cek pemahaman bagian rules sebelum masuk anomali.
- **DURASI:** 1,5 menit

### Slide 28 — Knowledge check 1: profiling, rules and escalation
_E. Rule-Based Validation · CORE · 2 menit_

- **TUJUAN:** Menguji pemahaman bagian profiling + rules (bukan hafalan).
- **CARA MEMANDU:** Tampilkan semua pertanyaan, beri 2 menit diskusi berpasangan, lalu minta 2–3 pasangan menjawab. Untuk Q2/Q3 minta peserta menghitung rate dan menyebut kedua syarat eskalasi. Untuk Q5 arahkan ke slide Great Expectations (NULL tidak dinilai expectation in-set).
- **JAWABAN:** tidak ditulis di notes karena deck ikut paket peserta — lihat M3_Trainer_Teaching_Guide.md §9 (Knowledge check 1).
- **TRANSISI:** Rule menjawab 'valid atau tidak'. Pertanyaan berikutnya: apakah perilaku batch hari ini normal? Itu anomaly detection.
- **DURASI:** 2 menit

### Slide 29 — What is an anomaly? Point, contextual and collective
_F. Statistical Anomaly Detection · CORE · 1 menit_

- **TUJUAN:** Peserta bisa mengklasifikasikan anomali.
- **KONSEP UTAMA & YANG DIJELASKAN:** Chandola dkk. (2009) membedakan tiga jenis. Point: satu observasi menyimpang. Contextual: menyimpang dalam konteks tertentu (hari dalam minggu, akhir bulan). Collective: kumpulan observasi yang bersama-sama tidak biasa, walau masing-masing tampak normal.
- **CONTOH ASURANSI / PROYEK:** Proyek: lonjakan 116 klaim (point); baseline per hari-minggu (contextual) karena volume klaim punya pola mingguan; gradual drift +60% selama 61 hari (collective) yang hampir tidak tertangkap detektor titik — dokumentasi proyek menyarankan drift monitoring terpisah.
- **KATA KUNCI YANG DITEKANKAN:** Observasi yang normal di satu konteks bisa abnormal di konteks lain.
- **TRANSISI:** Semua bergantung pada acuan: baseline historis.
- **DURASI:** 1 menit
- **PEMBUKA:** "Anomali bukan satu jenis: point, contextual, collective."
- **TANYAKAN KE PESERTA:** "Drift +60% selama 61 hari — kenapa sulit ditangkap detektor titik?"
- **CATATAN DATA:** contoh point diperbarui ke 27 Juli 2026 (116 vs baseline 36, scenario_C.json).

### Slide 30 — Historical baselines and dynamic expected ranges
_F. Statistical Anomaly Detection · CORE · 2 menit_

- **TUJUAN:** Peserta memahami baseline historis dan rentang harapan dinamis.
- **PEMBUKA:** "Biasanya ~1.000 klaim per hari (ilustrasi). Hari ini 100 — feed terlambat? Besok 10.000 — kirim ulang atau kejadian massal? Keduanya perlu dicek."
- **KONSEP:** Baseline = perilaku referensi dari hari-hari SEBELUMNYA (shift(1), tanpa look-ahead). Threshold tetap ditentukan bisnis (contoh proyek: rate kualitas > 10% di robust_seasonal). Threshold dinamis dihitung dari histori dan bergerak bersama data — tidak butuh ML.
- CARA MEMBACA CHART (data nyata, dihitung ulang read-only 2026-12-13 dari monitoring.batch_metrics): garis biru = kedatangan klaim harian; garis gelap = rata-rata 28 hari sebelumnya; garis abu = MA + 3 SD; garis oranye = median hari-sama 4 minggu. 27 Juli (116 klaim) melampaui pita atas; 28 Juli (0 klaim) jatuh jauh di bawah baseline hari-sama (34,5). Keduanya injeksi skenario C. Lonjakan (~116) dan hari nol yang terlihat di awal Juli (4–5 Jul) adalah injeksi skenario C dari run SEBELUMNYA (data sintetis yang dijalankan ulang); evidence terbaru memakai 27–28 Juli.
- **MASKING:** setelah lonjakan, SD 28 hari ikut membesar sehingga pita atas melebar; hari ekstrem berikutnya lebih sulit ditandai. Itu alasan slide 'z-score is masked'.
- **CATATAN DATA:** nilai 19–24 Juli identik (37 klaim) karena simulator dijalankan berulang dengan seed tetap oleh test — artefak data sintetis, bukan bug pipeline (WORKED_EXAMPLES C.6).
- **TANYAKAN KE PESERTA:** "Kenapa baseline hari-sama (oranye) lebih masuk akal untuk klaim daripada rata-rata 28 hari?" (pola mingguan: Minggu sepi, Senin ramai).
- **MISKONSEPSI:** "Histori otomatis bersih" — histori bisa sudah berisi anomali dan mencemari baseline.
- **TRANSISI:** Bagaimana mengukur 'seberapa jauh' dari normal? Z-score.
- **DURASI:** 2 menit

### Slide 31 — The Z-score: distance from normal in units of variability
_F. Statistical Anomaly Detection · CORE · 1 menit_

- **TUJUAN:** Peserta bisa menghitung dan menafsirkan Z-score.
- **KONSEP UTAMA & YANG DIJELASKAN:** Hitung bersama: (1.500 − 1.000) / 100 = 5. Artinya hari ini lima simpangan baku di atas rata-rata referensi. Untuk distribusi normal, nilai sejauh itu sangat jarang, tetapi data klaim jarang normal.
- **ALASAN FUNDAMENTAL:** Keterbatasan: mean dan SD sensitif terhadap ekstrem (outlier membesar-kan σ sehingga menyembunyikan dirinya sendiri — masking); tidak mengerti pola mingguan; sampel kecil tidak stabil; σ = 0 membuat pembagian tidak terdefinisi.
- **MEKANISME TEKNIS / STATISTIK:** μ dan σ harus dihitung dari periode referensi (sebelum hari yang dinilai). Global Z-score memakai seluruh periode training; moving-average Z-score memakai 28 hari sebelumnya. Keduanya memakai threshold 3,0 di config proyek.
- **CONTOH ASURANSI / PROYEK:** Lab M3.4: peserta memperbaiki detektor Z-score yang memakai seluruh data (look-ahead) sehingga baseline hanya memakai hari-hari sebelumnya (ikuti hint di LAB.md; solusi hanya di panduan trainer).
- **KATA KUNCI YANG DITEKANKAN:** Jangan menyajikan |z| > 3 sebagai aturan universal.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa 3?' — Konvensi umum untuk distribusi mendekati normal; harus dikalibrasi terhadap alert yang bisa ditangani tim.
- **TRANSISI:** Data asuransi miring; kita butuh statistik robust.
- **DURASI:** 1 menit
- **PEMBUKA:** "Z-score = jarak dari normal dalam satuan simpangan baku."
- **TANYAKAN KE PESERTA:** "Apa yang terjadi pada σ bila ada satu hari ekstrem di jendela?" (membesar → masking).

### Slide 32 — Robust statistics: median, IQR and MAD — a worked project example
_F. Statistical Anomaly Detection · CORE · 1,5 menit_

- **TUJUAN:** Peserta paham statistik robust dan bisa mengikuti perhitungan proyek pada evidence terbaru.
- **PEMBUKA:** "Median dan kuartil tidak terpengaruh beberapa nilai ekstrem. Mari hitung skor robust untuk dua hari skenario C."
- **KONSEP:** IQR = Q3 − Q1 (sebaran 50% data tengah); pagar Tukey Q1 − 1,5·IQR dan Q3 + 1,5·IQR. MAD = median |x − median|; dikalikan 1,4826 agar sebanding dengan SD pada data normal. Ambang robust z 3,5 mengikuti rekomendasi Iglewicz & Hoaglin.
- IQR (kiri, global, ilustratif): seluruh 581 hari: Q1 24, median 32, Q3 39, IQR 15, pagar atas 61,5 → 116 jauh di luar. Proyek sendiri (rolling_iqr) memakai 28 hari sebelumnya saja.
- ROBUST SEASONAL (kanan, evidence scenario_C.json): baseline = median volume hari-sama 4 minggu sebelumnya; skala = max(1,4826·MAD, √baseline) — lantai √baseline mencegah pembagian dengan angka ~0 pada hari bervolume kecil.
- 27 Juli: 4 Senin sebelumnya 41, 32, 35, 37 → baseline 36, MAD 2,5 → 1,4826×2,5 = 3,71 < √36 = 6 → skala 6 → (116 − 36)/6 = 13,33 > 3,5 → ditandai, PENDING_REVIEW.
- 28 Juli: baseline 34,5, MAD 3,0 → 4,45 < √34,5 = 5,87 → (0 − 34,5)/5,87 = −5,87 → |z| > 3,5 → ditandai (hari tanpa kedatangan juga selalu ditandai).
- **SUMBER:** scenario_C.json (robust 13,333 dan 5,874; run tetap SUCCESS) dan WORKED_EXAMPLES.md Example C.5.
- **TANYAKAN KE PESERTA:** "Kenapa skala tidak memakai MAD saja?" (MAD bisa sangat kecil → skor meledak; lantai √baseline menstabilkan).
- **MISKONSEPSI:** "Skor 13,33 artinya 13 kali lebih anomali" — itu jarak dalam satuan skala robust, bukan rasio.
- **TRANSISI:** Bandingkan langsung z-score biasa dan robust pada dua hari yang sama.
- **DURASI:** 1,5 menit

### Slide 33 — Same days, two detectors: the z-score is masked, robust is not
_F. Statistical Anomaly Detection · CORE · 1,5 menit_

- **TUJUAN:** Peserta melihat langsung kenapa proyek memakai baseline robust per hari-minggu, bukan z-score rata-rata bergerak.
- **PEMBUKA:** "Dua detektor, dua hari yang sama. Satu menangkap keduanya, satu melewatkan hari tanpa klaim."
- **CARA MEMBACA:** Rumus di atas sama dengan kode statistical_detectors(): moving_average_zscore = (x − MA28)/SD28 dengan MA dan SD dari 28 hari SEBELUMNYA (shift(1)); robust_seasonal = (x − median 4 hari-sama sebelumnya) / max(1,4826·MAD, √baseline).
- 27 Juli: (116 − 39.07) / 18.78 = 4,10 > 3 → keduanya menandai. 28 Juli: (0 − 41.75) / 23.75 = −1,76 → z-score TIDAK menandai, karena lonjakan sehari sebelumnya ikut masuk jendela 28 hari dan membesarkan SD (18,8 → 23,8). Ini contoh 'masking'. Robust: (0 − 34,5)/max(4,45; 5,87) = −5,87 → ditandai (dan volume 0 selalu ditandai).
- **SUMBER ANGKA:** dihitung ulang read-only pada 2026-12-13 dari monitoring.batch_metrics (sama dengan skor yang tersimpan di monitoring.anomaly_results dan scenario_C.json: robust 13,333 dan 5,874).
- **TANYAKAN KE PESERTA:** "Kalau Anda on-call dan hanya memakai z-score, apa yang terjadi besok pagi?" (feed hilang tidak terdeteksi).
- **MISKONSEPSI:** "|z| > 3 berlaku universal" — ambang harus dikalibrasi, dan baseline yang tercemar membuat ambang apa pun gagal.
- **TRANSISI:** Kapan statistik cukup, dan kapan ML bisa menambah nilai?
- **DURASI:** 1,5 menit

### Slide 34 — When statistics are enough — and when ML may add value
_G. Ai-Based Anomaly Detection · CORE · 1 menit_

- **TUJUAN:** Peserta tahu kapan ML relevan.
- **KONSEP UTAMA & YANG DIJELASKAN:** Univariate = satu metrik, satu threshold. Multivariate = beberapa metrik dinilai bersama. Sebuah batch bisa normal di setiap metrik secara terpisah tetapi kombinasinya jarang terjadi (misalnya volume sedikit rendah DAN median amount sedikit tinggi DAN late arrival naik).
- **ALASAN FUNDAMENTAL:** ML memberi nilai saat aturan per metrik sulit ditulis. Tetapi ML butuh data representatif, fitur yang baik, kalibrasi, dan evaluasi.
- **CARA MEMBACA VISUAL:** Setiap titik = satu hari kedatangan. Sumbu X = log rasio volume terhadap baseline hari-minggu; sumbu Y = log rasio median amount terhadap baseline 28 hari. Titik merah = ditandai Isolation Forest (model latihan terakhir). Pita = batas univariate ilustratif. Beberapa titik merah berada di dalam pita (ditangkap karena kombinasi atau fitur lain seperti quality rate), beberapa titik di luar pita tidak merah.
- **KATA KUNCI YANG DITEKANKAN:** Not every anomaly problem needs AI. Di proyek ini, statistik robust justru lebih baik (lihat evaluasi).
- **TRANSISI:** Sebelum memilih model: apa sebenarnya yang kita deteksi?
- **DURASI:** 1 menit
- **CATATAN DATA:** scatter dihitung ulang read-only pada 2026-12-13 dengan model ACTIVE v20261202064039 (567 hari setelah warm-up; 25 hari ditandai IF).
- **PEMBUKA:** "Statistik sering cukup. ML berguna bila kombinasi metrik yang aneh."
- **TANYAKAN KE PESERTA:** "Titik merah di tengah awan — kenapa ditandai?" (kombinasi atau fitur rate yang tidak tampil di dua sumbu ini).

### Slide 35 — Define the detection objective before choosing an algorithm
_G. Ai-Based Anomaly Detection · CORE · 0,5 menit_

- **TUJUAN:** Peserta tidak mencampur tujuan deteksi.
- **KONSEP UTAMA & YANG DIJELASKAN:** Model di proyek menilai BATCH harian, bukan klaim individual. Ia menjawab: 'apakah kiriman klaim hari ini berperilaku tidak biasa?' Bukan: 'apakah klaim ini fraud?' Klasifikasi risiko klaim (Logistic Regression vs Random Forest) adalah use case M5 dan bersifat supervised dengan label yang dikunci tanggal.
- **ALASAN FUNDAMENTAL:** Label anomali kualitas data jarang tersedia: insiden jarang terjadi, jarang dicatat rapi, dan definisinya berubah. Karena itu pendekatan unsupervised dipilih. Label sintetis (trainer-only) hanya dipakai untuk evaluasi, tidak pernah untuk training atau threshold.
- **KATA KUNCI YANG DITEKANKAN:** Data quality anomaly detection ≠ fraud risk classification.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kalau unsupervised, apakah tidak perlu evaluasi?' — Tetap perlu; tanpa evaluasi kita tidak tahu apakah skor bermakna.
- **TRANSISI:** Bagaimana data klaim mentah menjadi fitur model?
- **DURASI:** 0,5 menit
- **PEMBUKA:** "Tentukan dulu pertanyaannya: klaim aneh, batch aneh, atau pipeline aneh?"
- **TANYAKAN KE PESERTA:** "Apakah model M3 bisa dipakai mendeteksi fraud per klaim?" (tidak; itu tujuan lain, M5).

### Slide 36 — From raw claims to monitoring features: grain changes everything
_H. Feature Engineering · CORE · 1 menit_

- **TUJUAN:** Peserta paham bahwa model belajar dari metrik batch, bukan dari baris klaim.
- **KONSEP UTAMA & YANG DIJELASKAN:** Batch = semua klaim yang TIBA pada satu hari kalender (created_at, zona Asia/Jakarta). Dengan definisi kedatangan, feed yang hilang atau terlambat terlihat sebagai penurunan lalu lonjakan. Metrik dihitung dengan SQL, lalu Python membuat fitur yang sadar musiman.
- **ALASAN FUNDAMENTAL:** Grain menentukan jumlah observasi training: belasan ribu klaim hanya menjadi ~581 hari (567 setelah warm-up). Data mentah besar tidak otomatis berarti data training banyak. Dengan ~410 hari training, model harus sederhana dan evaluasi harus hati-hati.
- **MEKANISME TEKNIS / STATISTIK:** log_count_ratio = log((count + 1)/(baseline + 1)); nol berarti sama dengan baseline, positif = lebih tinggi, negatif = lebih rendah. Median dipakai, bukan mean, karena mean harian didominasi klaim besar (heavy tail). Semua baseline memakai shift(1): hari yang dinilai tidak ikut menghitung baseline-nya sendiri.
- **CONTOH ASURANSI / PROYEK:** Bayangkan 1 juta klaim selama setahun → tetap sekitar 365 observasi harian.
- **KATA KUNCI YANG DITEKANKAN:** Training data harus mewakili perilaku referensi; histori bisa terkontaminasi anomali; split kronologis, bukan acak; label ground truth tidak pernah menjadi fitur (data leakage).
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa tidak split acak?' — Split acak membiarkan model 'melihat masa depan' (leakage temporal); di produksi model selalu menilai hari yang belum pernah dilihat.
- **TRANSISI:** Sekarang algoritmanya: bagaimana Isolation Forest mengisolasi satu hari?
- **DURASI:** 1 menit
- **PEMBUKA:** "Model tidak melihat klaim; model melihat satu baris per hari."
- **TANYAKAN KE PESERTA:** "Berapa baris training yang tersisa dari ~18 ribu klaim?" (410 hari).
- **CATATAN DATA:** baris contoh diperbarui ke 27/28 Juli 2026, dihitung ulang read-only dengan build_features().

### Slide 37 — Training set: a chronological split, never a random one
_H. Feature Engineering · CORE · 1 menit_

- **TUJUAN:** Peserta tahu persis data apa yang dipakai untuk melatih model dan kenapa split-nya kronologis.
- **PEMBUKA:** "Kalau kita mengacak hari sebelum split, model 'melihat masa depan'. Di produksi itu mustahil."
- **CARA MEMBACA TIMELINE:** batch harian mulai 2025-01-01; 14 hari pertama dibuang karena baseline belum ada (warm-up). Training = hari < train_test_split_date 2026-03-01 (config.yaml) = 410 hari. Test = Maret–April 2026 = 61 hari (hari drift dikeluarkan). Mei–Juni 2026 = gradual drift (61 hari), dilaporkan terpisah. Setelah history_end 2026-06-30 hanya ada hari skenario/inference.
- **CARA MEMBACA KODE:** train_mask memilih hari training; model.fit hanya pada baris itu (fillna(0.0): rasio log 0 = sama dengan baseline); skor dihitung untuk semua hari; threshold = kuantil 0,95 skor hari TRAINING (label tidak dipakai).
- **SUMBER:** step11_train_anomaly.json — test_period tp+fp+fn+tn = 61; full_period = 471 = 410 + 61; gradual_drift_days_flagged '…/61'.
- **TANYAKAN KE PESERTA:** "Kenapa label ground truth tidak dipakai untuk memilih threshold?" (label jarang ada di produksi; memakainya membuat evaluasi bias).
- **MISKONSEPSI:** "Data besar = training besar" — 18 ribu klaim hanya menjadi 410 baris training karena grain-nya hari.
- **TRANSISI:** Bagaimana Isolation Forest mengubah 6 fitur menjadi skor?
- **DURASI:** 1 menit

### Slide 38 — Isolation Forest: unusual points are easier to isolate
_I. Isolation Forest · CORE · 1,5 menit_

- **TUJUAN:** Peserta bisa menjelaskan Isolation Forest tanpa rumus berat.
- **KONSEP UTAMA & YANG DIJELASKAN:** Urutan: (1) tunjukkan sekumpulan titik normal yang rapat dan satu-dua titik yang jauh; (2) pilih fitur acak dan nilai potong acak; (3) titik yang jauh cepat terpisah sendirian, biasanya setelah 1–2 potongan; (4) titik di tengah kerumunan butuh banyak potongan; (5) ulangi di banyak pohon dengan sub-sampel berbeda supaya hasil stabil; (6) rata-rata panjang jalur menjadi skor.
- **ALASAN FUNDAMENTAL:** Liu, Ting & Zhou (2008) mengusulkan mengisolasi anomali secara langsung, bukan memodelkan 'normal' lalu mengukur jarak. Hasilnya efisien (kompleksitas linear, memori kecil) dan bekerja tanpa label.
- **MEKANISME TEKNIS / STATISTIK:** Satu pohon bersifat acak dan tidak stabil; ensemble banyak pohon (proyek: 300) mengurangi varians. Panjang jalur dinormalisasi dengan rata-rata panjang jalur pohon biner untuk ukuran sampel tersebut, lalu diubah menjadi skor antara 0 dan 1 di paper asli (mendekati 1 = anomali).
- **CARA MEMBACA VISUAL:** Data pada panel adalah ILUSTRATIF, bukan data proyek.
- **MISKONSEPSI UMUM:** 'Isolation Forest mengukur jarak dari rata-rata.' Tidak; ia mengukur seberapa mudah titik dipisahkan oleh potongan acak.
- **PERTANYAAN PESERTA & JAWABAN:** 'Apakah IF butuh normalisasi fitur?' — Tidak secara ketat (potongan per fitur), tetapi skala dan desain fitur tetap memengaruhi hasil.
- **TRANSISI:** Bagaimana proyek mengkonfigurasi model dan membaca skornya?
- **DURASI:** 1,5 menit
- **PEMBUKA:** "Titik yang aneh cepat terpisah sendirian oleh potongan acak."
- **TANYAKAN KE PESERTA:** "Kenapa butuh banyak pohon, bukan satu?" (potongan acak → rata-rata stabil).

### Slide 39 — Why the project flips the sign of decision_function()
_I. Isolation Forest · CORE · 1,5 menit_

- **TUJUAN:** Peserta paham arah skor Isolation Forest di proyek dan kenapa tanda dibalik.
- **PEMBUKA:** "scikit-learn punya tiga fungsi dengan arah berbeda. Ini sumber kebingungan nomor satu."
- **CARA MEMBACA KODE:** _if_score() memanggil model.decision_function(X) lalu memberi tanda minus. NaN diisi 0,0 (rasio log 0 = sama dengan baseline).
- ARAH SKOR (scikit-learn 1.5): score_samples → makin rendah makin abnormal. decision_function = score_samples − offset_ (offset_ = −0,5 untuk contamination='auto'); negatif = outlier menurut sklearn. Proyek membalik: skor = −decision_function, sehingga makin TINGGI makin anomali — konsisten dengan robust z (makin besar makin aneh) dan mudah dibandingkan dengan threshold 'score > threshold'.
- **GARIS BILANGAN:** titik biru 27 Juli = −0,052 → di sisi normal, tidak ditandai. Titik merah 28 Juli = +0,061 > 0,0475 → ditandai (scenario_C.json). Catatan: predict() sklearn akan menyebut semua skor > 0 sebagai outlier; proyek memakai ambang yang lebih ketat (kuantil 0,95 skor training = 0,0475).
- **SKOR BUKAN PROBABILITAS:** skor adalah ukuran relatif seberapa mudah satu hari diisolasi oleh pohon acak, hanya bermakna di dalam satu versi model. −0,052 tidak berarti '5% peluang anomali', dan 0,061 tidak berarti '6% peluang fraud'.
- **TANYAKAN KE PESERTA:** "Satu hari skornya −0,12. Apakah model salah?" (jawaban di panduan trainer, Knowledge check 2).
- **MISKONSEPSI:** "Skor negatif = error/bug" — negatif justru normal.
- **TRANSISI:** Dari mana angka 0,0475 berasal? Dari kuantil skor training.
- **DURASI:** 1,5 menit

### Slide 40 — How the threshold is computed from training scores
_I. Isolation Forest · CORE · 1,5 menit_

- **TUJUAN:** Peserta bisa menjelaskan bagaimana threshold dipilih tanpa label.
- **PEMBUKA:** "Model tidak tahu mana hari yang 'benar-benar' anomali. Jadi threshold dipilih dari distribusi skor masa lalu."
- **CONTOH ILUSTRATIF:** 20 skor hari training sudah diurutkan. np.quantile dengan interpolasi linear: posisi = 0,95 × (20 − 1) = 18,05 → antara nilai ke-19 (0,05) dan ke-20 (0,13): 0,05 + 0,05 × 0,08 = 0,054. Hanya 1 dari 20 hari training (5%) di atas threshold. Hari baru dengan skor 0,061 akan ditandai; −0,052 tidak.
- **AKTUAL:** model ACTIVE v20261202064039 dilatih pada 410 hari; threshold tersimpan 0,047546 (step11_train_anomaly.json, juga tercatat di kolom threshold monitoring.anomaly_results).
- **MAKNA:** kuantil 0,95 = 'anggaran alert': secara desain sekitar 5% hari normal di masa lalu akan melewati threshold. Itu bukan target akurasi dan bukan probabilitas.
- **TANYAKAN KE PESERTA:** "Kalau tim on-call hanya sanggup 1 investigasi per minggu, kuantil berapa yang Anda pilih?" (bahas trade-off di slide kalibrasi).
- **MISKONSEPSI:** "Threshold 0,0475 berarti 4,75%" — tidak; itu nilai skor, bukan persentase.
- **TRANSISI:** Lihat distribusi skor aktual seluruh hari.
- **DURASI:** 1,5 menit

### Slide 41 — Actual IF scores: most days are negative; threshold 0.0475
_I. Isolation Forest · CORE · 1 menit_

- **TUJUAN:** Peserta membaca distribusi skor aktual dan posisi threshold model ACTIVE.
- **PEMBUKA:** "Ini semua hari yang diberi skor oleh model yang sedang ACTIVE. Perhatikan: sebagian besar skor negatif."
- **CARA MEMBACA CHART:** Histogram 567 hari (setelah warm-up), skor = −decision_function dari model v20261202064039, dihitung ulang read-only pada 2026-12-13. Batang abu = jauh di bawah threshold; batang amber = bin yang memuat threshold 0,0475; batang merah = di atas threshold. 25 hari ditandai (sama dengan jumlah is_anomaly di monitoring.anomaly_results untuk detector isolation_forest).
- **PARAMETER:** n_estimators 300 = jumlah pohon; max_samples auto = min(256, n) per pohon; contamination auto = offset −0,5; random_state 42 = reproducible untuk audit; threshold_quantile 0,95.
- **TABEL ARAH SKOR:** ringkasan slide sebelumnya — score_samples rendah = abnormal; decision_function negatif = outlier; predict −1/+1 (tidak dipakai); skor proyek = −decision_function.
- **THRESHOLD MILIK VERSI MODEL:** threshold 0,0475 dihitung saat training (2 Des 2026) dari batch_metrics saat itu dan disimpan di artefak. Jika 410 hari training diberi skor ulang dengan batch_metrics hari ini, kuantil 0,95 = 0,0440 — berbeda karena metrik beberapa hari dihitung ulang setelah skenario. Threshold tidak berubah sampai model dilatih ulang dan diaktifkan.
- **TANYAKAN KE PESERTA:** "Kenapa kebanyakan hari bernilai negatif?" (kebanyakan hari normal; negatif = sisi normal).
- **MISKONSEPSI:** "Skor anomali = probabilitas" — bukan; tidak ada kalibrasi peluang.
- **TRANSISI:** Kenapa Isolation Forest dan bukan algoritma lain? (opsional) — lalu training vs inference.
- **DURASI:** 1 menit

### Slide 42 — Why Isolation Forest — and what else exists
_I. Isolation Forest · OPTIONAL_REFERENCE · 0 menit_

- **TUJUAN:** Referensi; lewati bila waktu kurang.
- **KONSEP UTAMA & YANG DIJELASKAN:** Tidak ada algoritma yang selalu terbaik. Pilih berdasarkan tujuan deteksi, karakteristik data (musiman, jumlah fitur, jumlah observasi), bukti evaluasi, dan kebutuhan operasional (penjelasan, biaya). LOF, One-Class SVM, dan metode time-series hanya dibahas konseptual; tidak diimplementasikan di proyek.
- **TRANSISI:** Kembali ke inti: training berbeda dengan inference.
- **DURASI:** 0 menit (opsional; ±1,5 menit hanya jika waktu tersisa)
- **PEMBUKA:** "Slide opsional: tidak ada algoritma yang selalu terbaik."
- **TANYAKAN KE PESERTA:** "Data kita punya pola mingguan kuat — metode mana yang paling eksplisit menanganinya?"

### Slide 43 — Training learns history; inference evaluates new batches
_J. Training vs Inference · CORE · 1 menit_

- **TUJUAN:** Peserta memahami dua fase yang berbeda.
- **KONSEP UTAMA & YANG DIJELASKAN:** Urutan: (1) dataset historis; (2) fitur; (3) proses training; (4) model tersimpan berversi; (5) data harian baru menjadi input model; (6) skor memicu keputusan operasional. Training dijalankan sesekali secara offline; inference dijalankan setiap kali pipeline berjalan.
- **MEKANISME TEKNIS / STATISTIK:** Inference harus menghitung fitur dengan definisi dan urutan yang sama (daftar fitur disimpan bersama model). Model version dan SHA-256 dicatat agar setiap hasil anomali bisa dilacak ke model yang menghasilkannya. Aktivasi terkontrol (--activate) mencegah model baru langsung dipakai tanpa review.
- **CONTOH ASURANSI / PROYEK:** Evidence: model batch_anomaly_iforest:v20261202064039, threshold 0,0475, sha256 tercatat. Catatan jujur: pada full load evidence, task anomaly_inference berjalan saat belum ada model aktif (NO_ACTIVE_MODEL) sehingga hanya detektor statistik yang menilai; model dilatih dan diaktifkan sesudahnya.
- **KATA KUNCI YANG DITEKANKAN:** Training learns historical reference patterns. Inference evaluates new observations. Model tidak perlu dilatih ulang setiap run.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kapan retraining?' — Saat perilaku normal berubah (drift), saat evaluasi menurun, atau terjadwal — selalu dengan evaluasi dan aktivasi terkontrol. Detail MLOps di luar M3.
- **TRANSISI:** Apakah model ini benar-benar berguna? Evaluasi.
- **DURASI:** 1 menit
- **PEMBUKA:** "Training sesekali, inference setiap run — dua fase yang berbeda."
- **TANYAKAN KE PESERTA:** "Kenapa model tidak dilatih ulang di setiap run?" (stabil, berversi, dapat diaudit).
- **MISKONSEPSI:** "Inference boleh menghitung fitur sedikit berbeda" — fitur harus identik dan urutannya sama (disimpan di artefak).

### Slide 44 — Worked example C: detectors disagree, the run still publishes
_J. Training vs Inference · CORE · 2 menit_

- **TUJUAN:** Membaca hasil anomaly detection nyata dan memahami bahwa anomali tidak memblok publikasi.
- **PEMBUKA:** "Skenario C: tanggal 27 Juli tiba 116 klaim, padahal Senin biasanya sekitar 36. Besoknya 0 klaim."
- **CARA MEMBACA TABEL:** satu baris per (hari, detektor). robust_seasonal memakai model_version 'rules-v1' dan threshold tetap 3,5; isolation_forest memakai versi model ACTIVE v20261202064039 dan threshold 0,0475. 27 Juli: robust 13,333 > 3,5 → true, PENDING_REVIEW; IF −0,052 < 0,0475 → false, NOT_REQUIRED. 28 Juli: keduanya menandai.
- **KENAPA BERBEDA:** robust sangat sensitif terhadap lonjakan volume dibanding hari-sama minggu lalu. IF menilai 6 fitur sekaligus; pada 27 Juli hanya log_count_ratio = ln(117/37) = 1,151 yang ekstrem, rate kualitas nol → titik belum cukup terisolasi. Pada 28 Juli log_count_ratio = −3,57 sangat ekstrem → IF juga menandai.
- **EFEK:** run C (inc_20261211T072457_73ef9b) SUCCESS, gate PASS_WITH_WARNINGS, klaim dipublikasikan; alert WARNING abnormal_batch_detected. Keputusan manusia disimpan dengan mengubah review_status (halaman Streamlit F → Anomali & Baseline); UPSERT inference mempertahankan keputusan manusia selama flag tidak berubah.
- TEMUAN JUJUR (WORKED_EXAMPLES C.6): t_anomaly_inference hanya membuat alert untuk 20 anomali pertama; pada run C 20 alert jatuh ke tanggal historis, sehingga alert untuk 27 Juli baru muncul di run berikutnya. Baris anomaly_results tetap benar → selalu cek halaman anomali, jangan hanya alert.
- **TANYAKAN KE PESERTA:** "Detektor mana yang benar?" (keduanya hanya sinyal; manusia yang memutuskan setelah investigasi).
- **MISKONSEPSI:** "Anomali = batch ditolak" dan "skor 13,3 lebih yakin daripada 0,061" — skala berbeda.
- **TRANSISI:** Seberapa baik kedua detektor secara keseluruhan? Lihat evaluasi.
- **DURASI:** 2 menit

### Slide 45 — Evaluation: in this project, robust statistics beat Isolation Forest
_K. Evaluation · CORE · 1 menit_

- **TUJUAN:** Peserta menafsirkan metrik dan menerima hasil yang jujur.
- **KONSEP UTAMA & YANG DIJELASKAN:** TP = anomali nyata yang ditandai; FP = hari normal yang ditandai (alarm palsu); FN = anomali yang terlewat; TN = hari normal yang tidak ditandai. Precision = TP/(TP+FP): dari semua alert, berapa yang benar. Recall = TP/(TP+FN): dari semua anomali, berapa yang tertangkap. F1 = rata-rata harmonik keduanya.
- **ALASAN FUNDAMENTAL:** Evaluasi unsupervised sulit karena label jarang. Proyek memakai ground truth sintetis (injeksi) yang hanya dipegang trainer dan tidak pernah dipakai untuk fitting atau threshold. Alternatif di dunia nyata: catatan insiden historis, anomali yang sudah direview manusia, backtesting, dan perbandingan dengan baseline statistik.
- **CONTOH ASURANSI / PROYEK:** Hasil jujur: robust seasonal (median + MAD per hari-minggu) mengungguli Isolation Forest. Di skenario C (evidence 11 Des 2026), spike 27 Juli 116 vs baseline 36 ditangkap robust seasonal (13,33) tetapi tidak oleh IF (−0,052 < 0,0475); missing batch 28 Juli (0 vs 34,5) ditangkap keduanya (robust 5,87; IF 0,061). Kemungkinan penyebab (hipotesis, belum diverifikasi): histori training sudah berisi lonjakan serupa sehingga tidak 'jarang'; fitur rate yang hampir selalu nol mendominasi partisi. Test window hanya 4 anomali — metrik sangat sensitif, pakai full window untuk perbandingan.
- **KATA KUNCI YANG DITEKANKAN:** ML tidak otomatis lebih baik. Synthetic evaluation ≠ production readiness.
- **PERTANYAAN PESERTA & JAWABAN:** 'Lalu kenapa IF tetap dipakai?' — Sebagai detektor kedua yang melengkapi (kombinasi metrik), dan sebagai bahan belajar mengevaluasi ML secara jujur. Keputusan memakai ML harus berbasis bukti.
- **TRANSISI:** Semua angka ini bergantung pada threshold.
- **DURASI:** 1 menit
- **PEMBUKA:** "Hasil jujur: di proyek ini statistik robust mengalahkan Isolation Forest."
- **TANYAKAN KE PESERTA:** "Kenapa F1 test (4 anomali) tidak boleh disimpulkan berlebihan?"
- **CATATAN DATA:** kalimat skenario C diperbarui ke evidence 11 Des 2026 (27/28 Juli).

### Slide 46 — Model performance: what the evidence proves and its limits
_K. Evaluation · CORE · 1,5 menit_

- **TUJUAN:** Menyajikan kinerja model secara transparan, termasuk batasannya.
- **PEMBUKA:** "Manajemen bertanya: apakah AI lebih baik dari statistik? Jawabannya harus angka, bukan keyakinan."
- **CARA MEMBACA TABEL:** P = precision = TP/(TP+FP): dari semua alert, berapa yang benar. R = recall = TP/(TP+FN): dari semua anomali, berapa yang tertangkap. F1 = rata-rata harmonik. Kolom Test = 61 hari setelah split (4 anomali injeksi); Full window = 471 hari jendela evaluasi (14 anomali), sudah tanpa hari drift. Semua angka dari step11_train_anomaly.json = model yang ACTIVE di database saat ini (v20261202064039).
- **YANG DITUNJUKKAN:** robust_seasonal unggul (test F1 0,889 vs IF 0,333; full 0,600 vs 0,378). Detektor sederhana punya precision 1,0 tetapi recall rendah (menangkap sedikit). Gradual drift (Mei–Juni) hampir tidak tertangkap detektor titik mana pun — butuh drift monitoring terpisah (konseptual).
- **BATASAN:** test window hanya 4 anomali → satu hari benar/salah mengubah F1 besar; label sintetis, trainer-only, tidak pernah dipakai untuk fit/threshold. Output training terakhir di outputs/anomaly/anomaly_model_evaluation.json (dataset v2, model v20261211072558 — tidak ACTIVE di database ini) justru memberi IF test F1 0,571 vs robust 0,500 (full window: IF 0,308 vs robust 0,500). Jadi 'pemenang' bisa berganti antar dataset (sesuai pesan LAB.md M3.5). Keberhasilan di data sintetis ≠ kesiapan produksi.
- **TANYAKAN KE PESERTA:** "Dengan bukti ini, apakah Anda akan mematikan Isolation Forest?" (diskusi: bisa tetap sebagai detektor sekunder multivariat, tetapi keputusan harus berbasis evaluasi berkala).
- **MISKONSEPSI:** "Precision 1,0 = detektor terbaik" — recall-nya 0,25.
- **TRANSISI:** Threshold juga keputusan operasional: berapa alert yang sanggup kita review?
- **DURASI:** 1,5 menit

### Slide 47 — Threshold calibration: sensitivity versus alert workload
_K. Evaluation · CORE · 1 menit_

- **TUJUAN:** Peserta memahami trade-off threshold: sensitivitas vs beban investigasi.
- **PEMBUKA:** "Threshold bukan angka ajaib; itu keputusan operasional."
- **CARA MEMBACA CHART:** Untuk model ACTIVE, 410 skor hari training diberi skor ulang (read-only, 2026-12-13); threshold dipasang di kuantil 0,90 / 0,95 / 0,99 (0.0015 / 0.044 / 0.1106), lalu dihitung berapa dari 567 hari yang akan menjadi alert: 59 / 27 / 7. Tanpa label. Dari 59 ke 7 alert = beban investigasi berbeda ~8 kali. (Threshold tersimpan di artefak = 0,0475 → 25 hari.)
- **KONSEP:** Threshold lebih rendah → lebih sensitif, lebih banyak alarm palsu, alert fatigue. Lebih tinggi → lebih sedikit alert, lebih banyak masalah terlewat.
- **KETERBATASAN & KONTROL:** histori kotor, perilaku normal berubah, musiman, observasi sedikit, model tidak menjelaskan akar masalah, drift. Kontrol: monitoring, umpan balik manusia, review threshold, retraining terkontrol, versioning model.
- **TANYAKAN KE PESERTA:** "Berapa alert per minggu yang realistis untuk tim Anda?"
- **MISKONSEPSI:** "Ada threshold universal" — tidak ada.
- **TRANSISI:** Cek pemahaman bagian anomali.
- **DURASI:** 1 menit

### Slide 48 — Knowledge check 2: anomaly scores and decisions
_K. Evaluation · CORE · 2 menit_

- **TUJUAN:** Menguji pemahaman arah skor, threshold, dan peran anomali terhadap gate.
- **CARA MEMANDU:** Minta peserta menjawab Q1 dan Q2 secara individu (tulis 1 kalimat), lalu diskusikan Q3–Q5 bersama. Q5 menghubungkan kembali ke slide 'z-score is masked'.
- **JAWABAN:** tidak ditulis di notes (deck ikut paket peserta) — lihat M3_Trainer_Teaching_Guide.md §9 (Knowledge check 2).
- **TRANSISI:** Kita sudah punya hasil rule dan hasil anomali. Siapa yang memutuskan batch terbit? decide_gate().
- **DURASI:** 2 menit

### Slide 49 — decide_gate(): only rule results decide whether a batch publishes
_L. Quality Gate & Quarantine · CORE · 1,5 menit_

- **TUJUAN:** Peserta tahu tepat input dan logika keputusan gate, dan bahwa hasil anomali tidak ikut.
- **PEMBUKA:** "Semua kontrol sebelumnya menghasilkan sinyal. Hanya satu fungsi yang memutuskan publikasi."
- **CARA MEMBACA KODE:** Sebelum potongan ini, decide_gate() membaca hasil GX dari monitoring.dq_results (rule_engine 'GX') dan mengumpulkan: critical = rule custom + expectation GX yang gagal dengan severity di block_on (default [CRITICAL]; custom memakai severity SETELAH eskalasi); warnings = rule custom WARNING yang gagal; errors = rule custom ERROR yang gagal. Lalu: ada critical → FAIL; ada warning dan allow_warnings false → FAIL; ada warning/error → PASS_WITH_WARNINGS; selain itu PASS. Kegagalan GX berseverity WARNING tidak memengaruhi keputusan.
- **POHON KEPUTUSAN:** baca kiri ke kanan; 'yes' turun ke hasil, 'no' lanjut ke kanan.
- **YANG TIDAK DIBACA:** monitoring.anomaly_results. Itu sebabnya skenario C tetap SUCCESS walau ditandai, dan skenario B tetap FAIL walau skor anomalinya apa pun.
- **KONFIGURASI:** block_on, allow_warnings, max_error_rate_before_critical, quarantine_on ada di config.yaml › data_quality — asumsi pelatihan, bukan kebijakan MSIG.
- **TANYAKAN KE PESERTA:** "Perusahaan memutuskan WARNING tidak boleh lolos. Apa yang diubah?" (allow_warnings: false — pertanyaan LAB M3.2).
- **MISKONSEPSI:** "Skor anomali normal bisa membatalkan pelanggaran kritis" — tidak pernah.
- **TRANSISI:** Apa yang terjadi pada data yang gagal? Quarantine dan reprocessing.
- **DURASI:** 1,5 menit

### Slide 50 — The quality gate decides; quarantine keeps evidence
_L. Quality Gate & Quarantine · CORE · 1,5 menit_

- **TUJUAN:** Peserta memahami bagaimana keputusan publikasi dibuat dan dilacak.
- **KONSEP UTAMA & YANG DIJELASKAN:** Gate menggabungkan hasil custom rules dan GX menjadi satu keputusan: FAIL, PASS_WITH_WARNINGS, atau PASS. Hasil anomali TIDAK ikut memblok di proyek ini; anomali mengirim batch ke review manusia (PENDING_REVIEW). Di organisasi lain kebijakan 'hold bila anomali' mungkin dipilih, tetapi harus disetujui.
- **ALASAN FUNDAMENTAL:** Data gagal tidak boleh dihapus diam-diam: audit dan investigasi membutuhkan bukti apa yang ditolak, kenapa, dan kapan.
- **MEKANISME TEKNIS / STATISTIK:** Saat gate FAIL: task quarantine_batch menulis satu baris '*batch*' dengan rule QUALITY_GATE_FAIL, run berstatus BLOCKED, incident dibuat, dan watermark tidak dikomit. Setelah masalah sumber diperbaiki, run berikutnya mengekstrak ulang perubahan yang sama (reprocessing level batch). Untuk record: tabel staging.quarantine menyimpan payload, alasan, severity, waktu, review_status, resolved_at.
- **CONTOH ASURANSI / PROYEK:** Yang belum ada di proyek (konseptual): kolom pemilik (responsible owner) dan alur koreksi-revalidasi-reprocess per record yang otomatis. Sampaikan terus terang.
- **KATA KUNCI YANG DITEKANKAN:** A normal anomaly score must not override a critical rule violation. An anomaly flag does not prove data is invalid.
- **PERTANYAAN PESERTA & JAWABAN:** 'Siapa yang me-review quarantine?' — Didefinisikan di checklist (owner, eskalasi). Di proyek, status review tersedia tetapi penugasan owner belum diimplementasikan.
- **TRANSISI:** Gabungkan semuanya: satu arsitektur, tiga skenario.
- **DURASI:** 1,5 menit
- **PEMBUKA:** "Gate memutuskan; quarantine menyimpan bukti."
- **TANYAKAN KE PESERTA:** "Kenapa data gagal tidak boleh dihapus diam-diam?" (audit dan investigasi).

### Slide 51 — Integrated architecture and three tested scenarios
_M. Integrated Case · CORE · 1 menit_

- **TUJUAN:** Peserta melihat semua komponen bekerja bersama, dengan bukti eksekusi terbaru (11 Des 2026).
- **PEMBUKA:** "Tiga hari bisnis simulasi, tiga perilaku berbeda, satu pipeline yang sama."
- **KONSEP:** Telusuri arsitektur kiri ke kanan, lalu tiga skenario:
- A (25 Juli, run inc_20261211T072338_5d9da6): batch normal; 87 klaim diekstrak, 0 dikarantina, 87 dipublikasikan; rekonsiliasi PASS; scenario_A.json 4/4 checks.
- B (26 Juli, run inc_20261211T072342_b14c06): simulator memberi peluang ~35% tiap klaim baru menjadi negatif/status invalid (13 dari 32 klaim baru; 72 baris termasuk update); 13/72 = 18,06% > 5% → ERROR naik ke CRITICAL; + 2 expectation GX CRITICAL; gate FAIL; run BLOCKED; incident + diagnosis LLM (M5); scenario_B.json 9/9.
- C (27–28 Juli): spike 116 vs baseline 36 → robust 13,33 (IF −0,052 tidak menandai); missing batch 0 vs 34,5 → robust 5,87 dan IF 0,061 menandai; run tetap SUCCESS → PENDING_REVIEW + alert; scenario_C.json 8/8.
- **TEKNOLOGI:** PostgreSQL 16 lokal; target Supabase siap di kode tetapi BLOCKED_BY_CREDENTIALS. Orkestrasi Airflow dibahas di M5.
- **TANYAKAN KE PESERTA:** "Skenario mana yang paling berbahaya bila tidak ada kontrol?"
- **MISKONSEPSI:** "Skenario C gagal karena ada anomali" — tidak, run SUCCESS; anomali menunggu review.
- **TRANSISI:** Saatnya demonstrasi dan praktik.
- **DURASI:** 1 menit

### Slide 52 — Demo 1 — Profiling and rule validation on the latest FULL run
_N. Demonstration · DEMO (dalam slot praktik) · 0 menit_

- **TUJUAN DEMO:** Membuktikan bahwa profiling hanya mendeskripsikan, sedangkan rule + gate yang memutuskan.
- **PERSIAPAN:** Lab M1 selesai (run FULL SUCCESS). Jalankan step08 --mode minimal sebelum kelas bila waktu sempit (Demo 1a di slide praktik).
- **LANGKAH:** (1) Buka msig_de/quality.py di VS Code: tunjukkan RULES (33 rule), evaluate() dan decide_gate(); buka config.yaml bagian data_quality. (2) Jelaskan alur rule fired → eskalasi → quarantine → gate; sebutkan bahwa step08 tidak men-SELECT kolom RESTRICTED. (3) Terminal di root repo: python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py --run-type FULL. PERHATIAN: perintah ini menulis ulang monitoring.dq_results, staging.quarantine, dan status _dq_* untuk run tersebut (idempotent per run); warehouse tidak berubah. (4) Baca JSON: gate PASS_WITH_WARNINGS, critical kosong, jumlah quarantined; buka checklist. (5) Validasi dengan query SQL di slide (ganti <run_id> dengan run_id dari output). (6) Streamlit F. Monitoring & Observability → Profiling & Data Quality: tabel rule yang sama. (7) Lanjut ke latihan M3.3.
- **OUTPUT YANG BENAR:** gate PASS_WITH_WARNINGS; critical = []; rule seperti CLM_POLICY_EXISTS/CLM_DUPLICATE_CLAIM_NUMBER gagal tetapi tidak CRITICAL. Angka berbeda antar laptop.
- **JIKA GAGAL:** 'n/a (no rows)' → pastikan memakai --run-type FULL; gate FAIL → ada data rusak dari skenario modul lain (wajar bila skenario M5 sudah dijalankan).
- **TANYAKAN KE PESERTA:** "Rule mana yang paling banyak gagal dan apa action-nya?"
- **DURASI:** 0 menit tambahan — dijalankan di dalam slot praktik 20 menit (slide 55), ±3 menit

### Slide 53 — Demo 2 — Anomaly scores, threshold and human review
_N. Demonstration · DEMO (dalam slot praktik) · 0 menit_

- **TUJUAN DEMO:** Menunjukkan bagaimana satu hari batch diberi skor, kenapa ditandai, dan bahwa run tidak diblok.
- **PERSIAPAN:** Model ACTIVE harus ada. step11 --activate menulis versi baru ke governance.model_registry dan mengubah model ACTIVE — jalankan SEBELUM kelas, bukan di depan peserta. Saat deck ini dibuat, model ACTIVE = v20261202064039 (threshold 0,0475). Jika Anda melatih ulang, threshold dan skor IF akan berbeda; skor robust (rules-v1) tidak berubah.
- **LANGKAH:** (1) Buka _if_score() dan infer(); tunjukkan statistical_detectors(). (2) Ulangi aturan flag. (3) Terminal: python 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py — menulis (upsert) monitoring.anomaly_results; aman diulang; keputusan review manusia dipertahankan. (4) Streamlit F. Monitoring & Observability → Anomali & Baseline, pilih 2026-07-27. (5) Jalankan query SQL di slide (read-only). (6) Interpretasi: lihat slide Worked example C. (7) Lanjut LAB M3.5–M3.6 dan cek.py M3.
- **OUTPUT YANG BENAR:** dua baris untuk 2026-07-27 — robust_seasonal 13,333 true PENDING_REVIEW; isolation_forest −0,052 false NOT_REQUIRED (dengan model v20261202064039).
- **JIKA GAGAL:** model_version NO_ACTIVE_MODEL → step11 belum dijalankan dengan --activate.
- **TANYAKAN KE PESERTA:** "Siapa di organisasi Anda yang seharusnya meninjau PENDING_REVIEW, dan dalam berapa jam?"
- **DURASI:** 0 menit tambahan — dijalankan di dalam slot praktik 20 menit (slide 55), ±3 menit

### Slide 54 — Demo 3 — A blocked batch: tracing gate FAIL in the evidence
_N. Demonstration · DEMO (dalam slot praktik) · 0 menit_

- **TUJUAN DEMO:** Menelusuri batch yang diblok dari rule yang gagal sampai watermark yang tidak di-commit, hanya dengan membaca evidence (read-only).
- **PERSIAPAN:** Tidak perlu menjalankan skenario (step20 menulis ke source/staging/warehouse; jangan jalankan di kelas). Semua file dan baris database sudah ada.
- **LANGKAH:** (1) Buka scenario_B.json, tunjukkan blok gate: decision FAIL, 4 critical_rules, quarantined_records 27. (2) Tunjukkan decide_gate() dan gate_branch di pipeline.py. (3) Terminal: cat gate.json run B (isi sama dengan blok gate). (4) Query dq_results run B: CLM_AMOUNT_POSITIVE dan CLM_STATUS_VALID CRITICAL 13/72, CLM_POLICY_EXISTS ERROR 1/72, dua expectation GX CRITICAL. (5) Query reconciliation → 0 baris, bukti commit_watermark tidak dijalankan. (6) Streamlit D. End-to-End Pipeline Execution → Step 5–13 per Run ID, pilih run inc_20261211T072342_b14c06: cabang quarantine_batch. (7) Jembatan ke M4/M5.
- **OUTPUT YANG BENAR:** angka sama dengan slide Worked example B.
- **TANYAKAN KE PESERTA:** "Bagaimana kita yakin data run B tidak hilang setelah upstream diperbaiki?" (watermark tidak maju; run recovery mengekstrak ulang perubahan yang sama).
- **DURASI:** 0 menit tambahan — dijalankan di dalam slot praktik 20 menit (slide 55), ±3 menit

### Slide 55 — Guided practice (20 minutes): from profile to checklist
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

### Slide 56 — The Data Quality Checklist: from requirement to executable control
_O. Data Quality Checklist · CORE · 1 menit_

- **TUJUAN:** Peserta tahu bentuk dan isi output resmi.
- **KONSEP UTAMA & YANG DIJELASKAN:** Checklist menghubungkan requirement terdokumentasi dengan kontrol yang dieksekusi pipeline. Setiap baris harus bisa dijawab: aturan apa, dimensi apa, kolom mana, threshold berapa, dijalankan dengan apa, severity apa, di checkpoint mana, tindakannya apa, dan bukti eksekusinya di mana.
- **CONTOH ASURANSI / PROYEK:** Proyek sudah menghasilkan checklist otomatis dari step10 (rule, tabel, severity, action, failed rows, hasil). Dokumen M3_Data_Quality_Checklist.md melengkapinya dengan owner, checkpoint, dan kontrol anomali. Kolom owner diisi peran (mis. 'Claims Data Owner — TBD'), bukan nama orang.
- **KATA KUNCI YANG DITEKANKAN:** Requirement → rule ID → executable check → evidence. Tanpa evidence, checklist hanya dokumen.
- **PERTANYAAN PESERTA & JAWABAN:** Tugas dari LAB.md: tandai 3 rule paling penting bagi bisnis dan jelaskan alasan severity-nya.
- **TRANSISI:** Ringkasan, knowledge check, dan jembatan ke M4.
- **DURASI:** 1 menit
- **PEMBUKA:** "Checklist menghubungkan requirement tertulis dengan kontrol yang benar-benar dieksekusi."
- **TANYAKAN KE PESERTA:** "Untuk tugas presentasi, tiga rule mana yang paling penting bagi bisnis menurut Anda?" (contoh pilihan ada di panduan trainer).

### Slide 57 — Understand. Define. Detect. Protect.
_P. Summary · CORE · 2,5 menit_

- **TUJUAN:** Merangkum modul dan menguji pemahaman inti.
- **PEMBUKA:** "Empat kata yang kita bawa ke M4: Understand, Define, Detect, Protect."
- **RANGKUMAN:** Understand = profiling (observasi, bukan keputusan). Define = rule-based validation (Rule ID, severity, action, eskalasi). Detect = statistik + AI (robust seasonal, Isolation Forest; skor bukan probabilitas). Protect = quality gate (hanya rule yang memutuskan; anomali → review manusia).
- **CARA MEMANDU KNOWLEDGE CHECK:** Tampilkan lima pertanyaan, beri peserta 1 menit, minta jawaban singkat dari beberapa peserta, lalu konfirmasi. Jawaban yang disarankan ada di M3_Trainer_Teaching_Guide.md §9 (tidak ditulis di notes karena deck ikut paket peserta).
- **OUTPUT RESMI:** Data Quality Checklist (slide sebelumnya; template + contoh di M3_Data_Quality_Checklist.md).
- **TRANSISI:** Kita sekarang bisa menilai kualitas data dan mendeteksi perilaku tidak biasa. Tetapi kontrol ini harus berjalan andal setiap kali pipeline dieksekusi. Pertanyaan berikutnya: bagaimana memonitor kesehatan seluruh pipeline, mengenali kegagalan, mengirim alert, dan mencegah insiden? Itulah M4 — Pipeline Reliability.
- **DURASI:** 2,5 menit

### Slide 58 — References
_References · OPTIONAL_REFERENCE · 0 menit_

- **TUJUAN:** Sumber yang bisa diverifikasi.
- **KONSEP UTAMA & YANG DIJELASKAN:** Referensi eksternal diperiksa 3 Desember 2026. Standar ISO/IEC 25012 dan DAMA-DMBOK2 diverifikasi pada level katalog/abstrak (teks lengkap berbayar tidak dibaca). Tidak perlu dibacakan.
- **TRANSISI:** —
- **DURASI:** 0 menit (opsional; ±1,5 menit hanya jika waktu tersisa)
- **PEMBUKA:** tidak dibacakan; tunjukkan bahwa semua sumber bisa diverifikasi.
- **TANYAKAN KE PESERTA:** —
