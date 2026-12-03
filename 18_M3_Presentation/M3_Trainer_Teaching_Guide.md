# M3 — Data Quality & Anomaly Detection · Panduan Mengajar Trainer

Modul: Day 1 · M3 · 13.00–14.30 (90 menit) · Applied AI Enterprise Training Program — AI for Data Engineering · MSIG Life × MAXY Academy
Deck: `M3_Data_Quality_and_Anomaly_Detection_MSIG.pptx` (38 slide; speaker notes identik dengan bagian 10 dokumen ini).

> Semua data, skenario, dan arsitektur adalah SINTETIS. Jangan menyebutnya sebagai lingkungan produksi atau data nasabah MSIG Life. Jangan membuka `02_Synthetic_Data/trainer_only/`, folder `kunci/`, atau file `.env` di proyektor.

## 1. Prinsip mengajar

**"Understand the data. Define what is acceptable. Detect what is unusual. Protect downstream systems."**

Jangan membuka modul dengan algoritma atau library Python. Mulai dari risiko bisnis (pipeline hijau, data salah), lalu fondasi (dimensi, level, invalid vs unusual), lalu profiling → rules → statistik → ML → training vs inference → gate. Setiap konsep penting mengikuti pola: masalah bisnis → konsep → kenapa perlu → cara kerja → input/output → posisi di pipeline → contoh asuransi → keterbatasan → implementasi di proyek.

Pesan jujur yang wajib tersampaikan: **di proyek ini detektor statistik robust (median + MAD per hari-minggu) mengungguli Isolation Forest.** AI bukan otomatis lebih baik; keputusan memakai ML harus berbasis bukti.

## 2. Alur cerita lengkap

1. **Konteks bisnis** (slide 3–4): SQL benar + data salah = informasi salah; masalah data yang disimulasikan proyek dan rantai dampaknya.
2. **Fondasi kualitas data** (5–8): fitness for use; lima aktivitas; tujuh dimensi; empat level; invalid ≠ unusual.
3. **Checkpoint** (9): empat checkpoint di 19 task pipeline; rekonsiliasi 17.191 = 374 + 151 + 16.666.
4. **Profiling** (10–14): metadata vs profiling; statistik (mean vs median, skewness 20,26); metrik kualitas; laporan YData nyata; dari temuan ke rule yang disetujui.
5. **Rule-based validation** (15–19): sembilan jenis rule di katalog 33 rule + 22 expectation; rule teknis vs bisnis dan peran GenAI; GX Core 1.6.4; (opsional) SQL vs Python vs GX; hasil validasi + kebijakan severity.
6. **Statistik** (20–23): jenis anomali; baseline dan threshold dinamis (grafik data nyata); Z-score; statistik robust dengan perhitungan skenario C (20,04 dan −4,12).
7. **AI / Isolation Forest** (24–29): kapan ML relevan (scatter nyata); tujuan deteksi level batch; fitur dan grain; mekanisme isolasi; parameter dan arah skor; (opsional) perbandingan algoritma.
8. **Training, inference, evaluasi** (30–32): dua fase dengan artefak berversi; evaluasi jujur (robust 0,889 vs IF 0,333 pada test); kalibrasi threshold (59 / 25 / 7 alert).
9. **Gate dan integrasi** (33–34): matriks rule × anomali, quarantine & reprocessing; arsitektur + skenario A/B/C.
10. **Praktik terpandu** (35) → **Checklist** (36) → **ringkasan + knowledge check + jembatan ke M4** (37).

## 3. Alokasi waktu

| Bagian | Slide | Menit |
|---|---|---:|
| Introduction | 1–2 | 2 |
| A. Business Context | 3–4 | 4 |
| B. Data Quality Fundamentals | 5–8 | 6,5 |
| C. Quality Checkpoints | 9 | 2,5 |
| D. Data Profiling | 10–14 | 10 |
| E. Rule-Based Validation | 15–19 | 10 |
| F. Statistical Anomaly Detection | 20–23 | 10 |
| G. AI-Based Anomaly Detection | 24–25 | 3,5 |
| H. Feature Engineering | 26 | 2 |
| I. Isolation Forest | 27–29 | 4,5 |
| J. Training vs Inference | 30 | 2,5 |
| K. Evaluation | 31–32 | 3,5 |
| L. Quality Gate & Quarantine | 33 | 2,5 |
| M. Integrated Case | 34 | 1,5 |
| N. Guided Practice | 35 | 20 |
| O. Data Quality Checklist | 36 | 2 |
| P. Summary | 37 | 3 |
| References | 38 | 0 |
| **Total** | | **90** |

Slide opsional (OPTIONAL_REFERENCE, 0 menit live): 18, 29. Jika terlambat: ringkas slide 7 (levels) dan 25 (objective) menjadi satu kalimat, dan jadikan Demo 3–5 di praktik cukup membaca hasil evidence (tanpa menjalankan step11).

## 4. Panduan demonstrasi dan praktik (20 menit)

| Menit | Aktivitas | Siapa | Perintah / file (terverifikasi di LAB.md) | Yang ditunjukkan |
|---|---|---|---|---|
| 0–3 | Demo 1 · profiling | Trainer | `python 06_Data_Quality_Anomaly_Detection/step08_profile_data.py --mode minimal` | buka `outputs/profiling/claims_full.html`: alert imbalance, skewness, missing claim_type, kolom RESTRICTED tidak diprofil |
| 3–6 | Demo 2 · rules + gate | Trainer | `python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py --run-type FULL` | gate `PASS_WITH_WARNINGS`; buka `outputs/dq/data_quality_checklist.md` |
| 6–15 | Latihan M3.3 · rule baru | Peserta | lengkapi `17_Praktikum/M3_Data_Quality_Anomaly/latihan/m3_rule_baru.py`; tambahkan `MSIG_EXTRA_RULES=17_Praktikum/M3_Data_Quality_Anomaly/latihan/m3_rule_baru.py` ke `.env` lokal; `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1`; `python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py` | rule CLM_LATE_REPORTING muncul di checklist (uji coba LAB.md: 11 klaim, gate tetap PASS_WITH_WARNINGS) |
| 15–18 | Demo 3–5 · statistik + IF | Trainer | `python 06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py --activate`; `python 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py` | tabel evaluasi (robust > IF); hasil inference berstatus PENDING_REVIEW |
| 18–20 | Demo 6 · gate + cek | Semua | `python 17_Praktikum/cek.py M3`; tunjukkan `15_Execution_Evidence/11_scenarios/scenario_B.json` | target LAB.md: 10 lulus; skenario B: gate FAIL → BLOCKED |

Tindak lanjut: Latihan M3.4 (detektor Z-score tanpa look-ahead, `latihan/m3_detektor.py`). LAB.md dirancang ±90 menit; slot 20 menit hanya mencakup M3.3 secara hands-on.

Persiapan: Lab M1 selesai (warehouse terisi). Jalankan step11 sekali sebelum kelas agar model aktif tersedia. Troubleshooting (LAB.md): "rule ikut dievaluasi pipeline" ❌ → baris `MSIG_EXTRA_RULES` belum ada atau incremental belum dijalankan; checklist "n/a (no rows)" → pakai `--run-type FULL` atau `--simulate 1`.

## 5. Fondasi yang perlu dikuasai trainer

### 5.1 Dimensi kualitas data
Completeness (nilai wajib ada) · Accuracy (sesuai fakta otoritatif — butuh pembanding eksternal) · Validity (format/domain/aturan) · Uniqueness (unik pada grain) · Consistency (record terkait sepakat) · Timeliness (tersedia saat dibutuhkan) · Referential integrity (rujukan valid). Klasifikasi berbeda antar standar (ISO/IEC 25012: 15 karakteristik).

### 5.2 Statistik
- Mean sensitif terhadap ekstrem; median robust. Contoh 5, 7, 8, 10, 500 → mean 106, median 8.
- z = (x − μ)/σ. Contoh 1.000 / 100 / 1.500 → z = 5. Batas: skew, masking, musiman, sampel kecil, σ = 0.
- IQR = Q3 − Q1; pagar Tukey Q1 − 1,5·IQR dan Q3 + 1,5·IQR.
- MAD = median |x − median|; robust z memakai 1,4826·MAD; ambang 3,5 (Iglewicz & Hoaglin).
- Proyek: skala = max(1,4826·MAD, √baseline). 4 Jul: (116 − 22)/√22 = 20,04; 5 Jul: (0 − 17)/√17 = −4,12.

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
- Isolation Forest lebih lemah daripada robust seasonal pada data ini; test window hanya berisi 4 anomali (metrik sensitif).
- Evaluasi memakai ground truth sintetis trainer-only; tidak pernah dipakai untuk fitting atau threshold. Keberhasilan pada data sintetis ≠ kesiapan produksi.
- `outputs/anomaly/anomaly_model_evaluation.json` dan `anomaly_training_scores.csv` mencerminkan training terakhir (v20261202074956, threshold 0,0485); angka evaluasi di slide 31 berasal dari evidence `15_Execution_Evidence/06_dq_anomaly/step11_train_anomaly.json` (v20261202064039, threshold 0,0475). Pada training terakhir, F1 test IF = 0,40.
- Pada full load evidence, task anomaly_inference berjalan tanpa model aktif (NO_ACTIVE_MODEL); model dilatih sesudahnya.
- Gradual drift hampir tidak tertangkap detektor titik; butuh drift monitoring terpisah (konseptual).
- Quarantine: tabel menyimpan review_status dan resolved_at, tetapi **kolom owner dan alur koreksi-revalidasi per record belum diimplementasikan**. Reprocessing yang ada: level batch (watermark tidak dikomit saat gate FAIL).
- Angka per rule di slide berasal dari run `dag1_basic_etl__143409`; run lain (LAB.md) menghasilkan angka sedikit berbeda.
- Ambang 5% eskalasi, 5× sum assured, dan kebijakan severity adalah **asumsi pelatihan**, bukan kebijakan MSIG.
- LOF, One-Class SVM, metode time-series: hanya konseptual.

## 9. Pertanyaan knowledge check dan jawaban

1. **Profiling vs validation?** Profiling mendeskripsikan kondisi data (observasi); validation mengevaluasi data terhadap aturan yang disetujui (keputusan).
2. **Klaim besar tidak selalu invalid?** Karena tidak melanggar aturan; hanya jarang (contoh klaim meninggal sebesar sum assured).
3. **Kapan statistik cukup?** Indikator sedikit, pola stabil dan dipahami, histori terbatas, interpretabilitas penting.
4. **Kenapa training dan inference dipisah?** Model stabil, berversi, bisa diaudit; inference murah dan konsisten; retraining terkontrol.
5. **Skor normal membatalkan kegagalan kritis?** Tidak.
6. **Di mana checkpoint?** Setelah ingestion, setelah transformasi, sebelum publikasi, setelah publikasi.
7. **Kenapa skor bukan probabilitas?** Skor adalah ukuran relatif kemudahan isolasi, tidak dikalibrasi sebagai peluang.

---

## 10. Penjelasan per slide (sama dengan speaker notes)

### Slide 1 — M3 — Data Quality & Anomaly Detection
_Introduction · CORE · 0,5 menit_

- **TUJUAN:** Membuka M3 dan menyambungkan dengan M2.
- **KONSEP UTAMA & YANG DIJELASKAN:** M2 menunjukkan bahwa AI bisa membantu menulis, me-review, dan mengoptimasi SQL. Tetapi SQL yang benar tetap menghasilkan informasi salah jika datanya sendiri tidak lengkap, tidak valid, atau tidak konsisten. M3 menjawab pertanyaan: bagaimana kita tahu data yang mengalir di pipeline bisa dipercaya? Prinsip modul ada di empat kata pada cover: Understand the data (profiling), Define what is acceptable (rules), Detect what is unusual (statistik + AI), Protect downstream systems (quality gate).
- **KATA KUNCI YANG DITEKANKAN:** Semua data, skenario, dan arsitektur adalah SINTETIS untuk pelatihan, bukan data atau sistem produksi MSIG Life.
- **TRANSISI:** Mari lihat pertanyaan sentral dan rencana 90 menit.
- **DURASI:** 0,5 menit

### Slide 2 — Can we trust the data that flows through our pipeline?
_Introduction · CORE · 1,5 menit_

- **TUJUAN:** Peserta paham arah modul, tiga pendekatan, dan output resmi.
- **KONSEP UTAMA & YANG DIJELASKAN:** Silabus resmi M3 hanya dua butir: data profiling dan anomaly detection with AI. Rule-based validation dan statistik dimasukkan sebagai fondasi pendukung agar peserta tahu kapan AI tepat dan bagaimana AI melengkapi kontrol konvensional. Tiga pendekatan: (1) Profiling — memahami data; (2) Rule-based validation — mendefinisikan apa yang dapat diterima; (3) Anomaly detection — mendeteksi yang tidak biasa. Ketiganya bertemu di Data Quality Gate yang memutuskan publish, quarantine, atau block. Output resmi: Data Quality Checklist.
- **ALASAN FUNDAMENTAL:** Pipeline bisa sukses dieksekusi tetapi mengirim data yang salah. Karena itu kontrol kualitas harus menjadi bagian pipeline, bukan pekerjaan manual setelahnya.
- **CARA MEMBACA VISUAL:** Time bar: konsep 65 menit, praktik terpandu 20 menit, ringkasan 5 menit. Slide berlabel OPTIONAL bisa dilewati bila waktu kurang.
- **KATA KUNCI YANG DITEKANKAN:** Understand → Define → Detect → Protect.
- **TRANSISI:** Kita mulai dari contoh: SQL benar, data salah.
- **DURASI:** 1,5 menit

### Slide 3 — Correct SQL + incorrect data = incorrect business information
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

### Slide 4 — Insurance case: where bad data comes from and what it breaks
_A. Business Context · CORE · 2 menit_

- **TUJUAN:** Menghubungkan masalah data nyata di proyek dengan dampak bisnis.
- **KONSEP UTAMA & YANG DIJELASKAN:** Data sintetis proyek sengaja diinjeksi masalah kualitas yang terdokumentasi. Angka di tabel berasal dari checklist yang dihasilkan pipeline (run dag1_basic_etl__143409, 17.633 baris klaim dievaluasi). Bacakan dua atau tiga contoh saja, lalu fokus ke rantai dampak di bawah.
- **ALASAN FUNDAMENTAL:** Kesalahan di sumber menyebar: transformasi memprosesnya tanpa error, warehouse menyimpannya, dashboard menampilkannya, manajemen memutuskan berdasarkan angka itu. Semakin jauh ke hilir, semakin mahal memperbaikinya.
- **CONTOH ASURANSI / PROYEK:** Duplikat claim_number → total klaim terlalu besar di laporan klaim dan rekonsiliasi keuangan. Klaim ke polis tidak valid → join ke dim_policy hilang atau salah produk → loss ratio per produk salah. Missing batch → dashboard harian tampak 'turun' padahal datanya terlambat. Model ML yang dilatih pada data kotor mempelajari pola yang salah. Untuk pelaporan regulasi, angka harus bisa dijelaskan asal-usulnya.
- **KATA KUNCI YANG DITEKANKAN:** Masalah di tabel adalah hasil eksekusi proyek; dampak di sebelah kanan adalah konsekuensi umum (ilustratif).
- **MISKONSEPSI UMUM:** 'Masalah data itu urusan sistem sumber.' Sebagian ya, tetapi Data Engineer bertanggung jawab mendeteksi dan mencegah penyebarannya.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa angka di lab saya bisa sedikit berbeda?' — Setiap run dan versi data menghasilkan angka sedikit berbeda (misalnya LAB.md menunjukkan CLM_AMOUNT_POSITIVE 52 di run lain). Yang penting polanya.
- **TRANSISI:** Sebelum memperbaiki, kita perlu definisi: apa arti 'kualitas data'?
- **DURASI:** 2 menit

### Slide 5 — Data quality means fitness for an intended use
_B. Data Quality Fundamentals · CORE · 1,5 menit_

- **TUJUAN:** Peserta memahami 'fitness for use' dan lima aktivitas yang sering dicampur.
- **KONSEP UTAMA & YANG DIJELASKAN:** Kualitas data bukan sifat absolut. Data yang sama bisa cukup baik untuk satu keperluan dan tidak cukup untuk keperluan lain. Contoh: total klaim bulanan cukup untuk laporan eksekutif, tetapi tidak cukup untuk menilai risiko satu klaim karena detail per klaim hilang. Karena itu kualitas selalu diukur terhadap kebutuhan: definisi data, grain, kebutuhan ketepatan waktu, tingkat risiko, dan toleransi kesalahan.
- **ALASAN FUNDAMENTAL:** Wang & Strong (1996) menunjukkan bahwa bagi pengguna data, kualitas jauh lebih luas dari sekadar akurasi; konteks tugas menentukan apakah data cukup baik.
- **MEKANISME TEKNIS / STATISTIK:** Lima aktivitas: profiling = memahami kondisi data; validation = mengevaluasi data terhadap aturan; cleansing = mengoreksi; monitoring = mengamati terus-menerus; management = kebijakan, pemilik, proses perbaikan.
- **CONTOH ASURANSI / PROYEK:** Di proyek: synonym 'APPRVD' dipetakan ke 'APPROVED' saat transformasi (cleansing yang disetujui), tetapi klaim dengan polis tidak valid TIDAK dikoreksi otomatis — dikarantina untuk investigasi.
- **KATA KUNCI YANG DITEKANKAN:** Not every detected issue should be corrected automatically. Beberapa butuh investigasi, karantina, atau persetujuan pemilik bisnis.
- **MISKONSEPSI UMUM:** 'Data quality = data cleansing.' Cleansing hanya satu aktivitas, dan koreksi otomatis yang salah justru menyembunyikan masalah.
- **PERTANYAAN PESERTA & JAWABAN:** 'Siapa yang memutuskan data cukup baik?' — Pemilik data (business owner) bersama data governance; Data Engineer mengimplementasikan dan mengukurnya.
- **TRANSISI:** Bagaimana mengurai 'kualitas' menjadi bagian yang bisa diukur? Dengan dimensi.
- **DURASI:** 1,5 menit

### Slide 6 — Seven data quality dimensions, measured on insurance data
_B. Data Quality Fundamentals · CORE · 2 menit_

- **TUJUAN:** Peserta bisa mendefinisikan dan mengukur tujuh dimensi.
- **KONSEP UTAMA & YANG DIJELASKAN:** Untuk setiap dimensi jelaskan: definisi, contoh asuransi, cara ukur, dan dampak. Completeness: claim_type kosong → laporan per jenis klaim tidak lengkap. Accuracy: apakah claimed_amount sama dengan dokumen klaim asli? Ini butuh sumber otoritatif atau rekonsiliasi; data tidak bisa membuktikan akurasinya sendiri. Validity: claim_status harus salah satu dari SUBMITTED, UNDER_ASSESSMENT, APPROVED, REJECTED, SETTLED. Uniqueness: satu claim_number satu klaim di grain klaim. Consistency: settled_amount tidak boleh lebih besar dari assessed_amount. Timeliness: data tersedia sebelum laporan pagi; proyek memakai freshness SLA 26 jam dan late_arrival_rate. Referential integrity: setiap klaim harus menunjuk polis yang ada dan valid.
- **ALASAN FUNDAMENTAL:** Dimensi memecah pertanyaan abstrak 'apakah data bagus?' menjadi pertanyaan yang bisa dihitung.
- **KATA KUNCI YANG DITEKANKAN:** Tidak ada satu klasifikasi universal. ISO/IEC 25012 punya 15 karakteristik; DAMA dan Wang & Strong mengelompokkan berbeda. Tujuh dimensi ini adalah set praktis untuk pipeline.
- **MISKONSEPSI UMUM:** 'Semua rule lulus berarti data akurat.' Akurasi hampir selalu membutuhkan pembanding eksternal.
- **PERTANYAAN PESERTA & JAWABAN:** 'Timeliness itu masalah data atau masalah pipeline?' — Keduanya; M3 mengukur dampaknya pada data (late arrival, missing batch), M4 memonitor pipeline-nya.
- **TRANSISI:** Dimensi memberi tahu APA yang diperiksa; level memberi tahu di cakupan MANA.
- **DURASI:** 2 menit

### Slide 7 — Quality is assessed at four levels: field, record, dataset, batch
_B. Data Quality Fundamentals · CORE · 1 menit_

- **TUJUAN:** Peserta melihat bahwa satu jenis check tidak cukup.
- **KONSEP UTAMA & YANG DIJELASKAN:** Field-level memeriksa satu nilai. Record-level memeriksa hubungan antar kolom dalam satu baris. Dataset-level memeriksa hubungan antar baris atau antar tabel (duplikat, foreign key). Batch-level memeriksa perilaku keseluruhan kiriman data hari itu (volume, rate). Batch yang semua barisnya valid tetap bisa bermasalah, misalnya hanya berisi 0 klaim.
- **CONTOH ASURANSI / PROYEK:** Proyek: custom rules di quality.py bekerja di level field/record/dataset; GX memeriksa batch secara keseluruhan dengan toleransi 'mostly'; batch_metrics dan anomaly detection bekerja di level batch harian.
- **KATA KUNCI YANG DITEKANKAN:** Berbeda level → berbeda metrik → berbeda tindakan (quarantine baris vs hold batch).
- **TRANSISI:** Satu perbedaan kritis lagi: data tidak valid vs data tidak biasa.
- **DURASI:** 1 menit

### Slide 8 — Invalid is not the same as unusual
_B. Data Quality Fundamentals · CORE · 2 menit_

- **TUJUAN:** Perbedaan paling penting di modul ini.
- **KONSEP UTAMA & YANG DIJELASKAN:** Invalid = melanggar aturan yang disetujui; keputusannya deterministik (ya/tidak). Unusual = berbeda jauh dari perilaku historis; keputusannya probabilistik dan butuh investigasi. Dua hal ini independen: satu klaim dengan amount −1.000.000 mungkin tidak 'aneh' secara statistik jika banyak klaim kecil, tetapi tetap invalid. Sebaliknya klaim meninggal sebesar sum assured sangat besar dibanding klaim rawat jalan, tetapi sah.
- **ALASAN FUNDAMENTAL:** Kalau anomali diperlakukan sebagai error, kita akan menolak data sah. Kalau rule violation hanya dianggap 'anomali', kita akan mempublikasikan data yang jelas salah.
- **CONTOH ASURANSI / PROYEK:** Proyek: klaim DEATH/CRITICAL_ILLNESS sebesar sum assured membuat distribusi amount sangat miring (skewness 20,26 di profil). Itu valid. Rule CLM_AMOUNT_POSITIVE menangkap amount ≤ 0, yang invalid apa pun distribusinya.
- **KATA KUNCI YANG DITEKANKAN:** Invalid data is not always statistically unusual. Unusual data is not always invalid. Anomali bukan fraud.
- **MISKONSEPSI UMUM:** 'Anomaly detection = fraud detection.' Di M3 anomali adalah sinyal kualitas data di level batch; klasifikasi risiko klaim dibahas di M5.
- **PERTANYAAN PESERTA & JAWABAN:** 'Apakah anomali boleh memblokir publikasi?' — Di proyek ini tidak: anomali memicu review manusia (PENDING_REVIEW), tidak pernah auto-reject. Kebijakan lain mungkin, tetapi harus disetujui.
- **TRANSISI:** Di titik mana dalam pipeline kontrol-kontrol ini dijalankan?
- **DURASI:** 2 menit

### Slide 9 — Quality checkpoints across the M1 pipeline
_C. Quality Checkpoints · CORE · 2,5 menit_

- **TUJUAN:** Peserta tahu di mana kontrol kualitas ditempatkan.
- **KONSEP UTAMA & YANG DIJELASKAN:** Proyek punya 19 task di main pipeline. Kelompokkan ke empat checkpoint. CP1 (setelah ekstraksi): apakah sumber tersedia, tabel ada, kolom wajib ada — kolom hilang dianggap breaking dan menghentikan run. CP2 (setelah transformasi): transformasi sendiri bisa menimbulkan error (ingat fan-out di M2), jadi profiling dan validasi dijalankan pada staging. CP3 (sebelum publikasi): metrik batch, inference anomali, dan quality gate memutuskan publikasi. CP4 (setelah publikasi): rekonsiliasi membuktikan tidak ada baris yang hilang, lalu watermark baru di-commit.
- **ALASAN FUNDAMENTAL:** Validasi awal mencegah masalah struktur dan kelengkapan menyebar. Write ke database yang berhasil tidak membuktikan dataset lengkap atau benar; karena itu ada verifikasi pasca-publikasi.
- **MEKANISME TEKNIS / STATISTIK:** Persamaan rekonsiliasi: extracted = quarantined + deduplicated + published. Bukti V1 klaim: 17.191 = 374 + 151 + 16.666, selisih 0, status PASS.
- **KATA KUNCI YANG DITEKANKAN:** Pre-publication prevention vs post-publication verification. Tidak semua check harus ada di setiap checkpoint.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa watermark di-commit paling akhir?' — Jika publikasi atau rekonsiliasi gagal, watermark tidak maju sehingga data yang sama diekstrak ulang di run berikutnya (safe recovery, M1).
- **TRANSISI:** Checkpoint 2 dimulai dengan memahami data: profiling.
- **DURASI:** 2,5 menit

### Slide 10 — Profiling describes the data; it does not decide what is acceptable
_D. Data Profiling · CORE · 2 menit_

- **TUJUAN:** Peserta paham apa yang dihasilkan profiling dan batasannya.
- **KONSEP UTAMA & YANG DIJELASKAN:** Urutan mengajar: (1) kenapa kita perlu memahami kondisi data sebelum menulis aturan; (2) tiga jenis profiling; (3) bedakan dengan metadata dari M2. Metadata menjawab 'kolom apa, tipe apa, relasi apa' tanpa membaca isi. Profiling membaca nilai: berapa yang kosong, berapa nilai unik, bagaimana distribusinya.
- **ALASAN FUNDAMENTAL:** Kita tidak bisa menulis aturan yang masuk akal tanpa mengetahui kondisi data. Tetapi profiling hanya memberi observasi: '0,5% claim_type kosong' bukan keputusan bahwa itu salah.
- **CONTOH ASURANSI / PROYEK:** Struktural: claims punya 12 kolom yang diprofil, claim_id unik 100%. Konten: claimed_amount sangat miring. Relasi: apakah setiap policy_id di klaim ada di policies (join cardinality N:1).
- **KATA KUNCI YANG DITEKANKAN:** Metadata describes structure; profiling examines values. Profiling ≠ validation.
- **MISKONSEPSI UMUM:** 'Kalau profiling menandai outlier, berarti datanya salah.' Tidak — outlier statistik bisa sah.
- **TRANSISI:** Untuk membaca profil, kita perlu beberapa statistik dasar, terutama mean vs median.
- **DURASI:** 2 menit

### Slide 11 — What profiling statistics tell a Data Engineer
_D. Data Profiling · CORE · 2,5 menit_

- **TUJUAN:** Statistik dasar menjadi alat baca, bukan definisi hafalan.
- **KONSEP UTAMA & YANG DIJELASKAN:** Mulai dari contoh lima klaim: 5, 7, 8, 10, dan 500 juta. Mean = (5+7+8+10+500)/5 = 106 juta; median = 8 juta. Satu klaim besar menarik mean jauh dari nilai tipikal. Itulah yang terjadi di data klaim asuransi: klaim meninggal atau penyakit kritis bernilai sebesar sum assured.
- **MEKANISME TEKNIS / STATISTIK:** Count/frequency/percentage → volume dan proporsi kategori. Min/max → batas fisik dan nilai tak mungkin. Mean → rata-rata, sensitif terhadap ekstrem. Median → nilai tengah, robust. SD → seberapa jauh sebaran dari mean (juga sensitif terhadap ekstrem). Quantile/IQR → sebaran robust (Q1, Q3). Distribution → bentuk (miring, multimodal). Correlation → dua variabel bergerak bersama; tidak membuktikan sebab-akibat (contoh: jumlah klaim dan jumlah polis aktif berkorelasi karena keduanya bergantung pada ukuran portofolio).
- **CONTOH ASURANSI / PROYEK:** Data proyek: profil YData menandai claimed_amount 'highly skewed (γ1 = 20,26)'. Rata-rata dari mean harian ≈ Rp132,5 juta, sedangkan median harian tipikal ≈ Rp9,0 juta. Detektor anomali proyek sengaja memakai median karena alasan ini.
- **KATA KUNCI YANG DITEKANKAN:** Untuk data finansial yang miring, median dan quantile lebih bisa dipercaya daripada mean dan SD.
- **MISKONSEPSI UMUM:** 'Correlation tinggi berarti satu kolom menyebabkan kolom lain.'
- **PERTANYAAN PESERTA & JAWABAN:** 'Apakah kita harus membuang outlier?' — Tidak secara otomatis. Outlier diinvestigasi; jika sah, dipertahankan.
- **TRANSISI:** Sekarang ubah observasi menjadi metrik kualitas yang terukur.
- **DURASI:** 2,5 menit

### Slide 12 — From observations to data quality metrics
_D. Data Profiling · CORE · 2,5 menit_

- **TUJUAN:** Peserta bisa menghitung dan menafsirkan metrik kualitas.
- **KONSEP UTAMA & YANG DIJELASKAN:** Setiap metrik harus punya: definisi, rumus, unit (%), denominator (nilai yang layak dievaluasi), interpretasi, dan batasan. Missing-value rate = jumlah nilai kosong yang seharusnya terisi / total nilai yang layak × 100%. Hitung bersama: 85 / 17.633 = 0,48%.
- **MEKANISME TEKNIS / STATISTIK:** Duplicate rate: definisi duplikat harus mengikuti grain. Profil YData melaporkan 'Duplicate rows 0' karena membandingkan seluruh kolom; tetapi di grain bisnis ada 153 claim_number yang dikirim ulang (claim_id berbeda, claim_number sama). Kalau definisinya salah, metriknya menyesatkan.
- **CONTOH ASURANSI / PROYEK:** Validity rate claim_status 99,90%; referential integrity 98,74%. Rate kecil tetap berarti ratusan klaim.
- **KATA KUNCI YANG DITEKANKAN:** Denominator dan grain menentukan arti metrik.
- **MISKONSEPSI UMUM:** '0,5% itu kecil, abaikan.' Tergantung dampak: 85 klaim tanpa jenis membuat laporan per jenis klaim tidak lengkap.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa denominator 17.633 bukan 17.191?' — Run berbeda: 17.633 adalah baris yang dievaluasi pada run dag1; 17.191 adalah yang diekstrak pada full load V1 evidence. Selalu sebutkan run-nya.
- **TRANSISI:** Siapa yang menghitung profil lengkap secara otomatis? YData Profiling.
- **DURASI:** 2,5 menit

### Slide 13 — YData Profiling in the project: report, findings, limits
_D. Data Profiling · CORE · 1,5 menit_

- **TUJUAN:** Peserta bisa membaca laporan YData, bukan sekadar menjalankannya.
- **KONSEP UTAMA & YANG DIJELASKAN:** Screenshot adalah laporan asli dari proyek (claims_full.html). Baca bersama: 8.000 baris sampel (bukan seluruh 17 ribu), 40 sel kosong (claim_type 7.960 dari 8.000 terisi), 0 duplicate rows (ingat: berbeda dengan duplikat bisnis di claim_number). Alert claim_status 'highly imbalanced' — wajar karena sebagian besar klaim sudah SETTLED; ini observasi, bukan error. claimed_amount: mean Rp123,7 juta, maksimum Rp16,7 miliar, 10 nilai nol.
- **ALASAN FUNDAMENTAL:** Kolom RESTRICTED (nama, NIK, email, telepon, alamat, rekening bank, diagnosis) dikecualikan sebelum profiling, karena laporan HTML bisa membocorkan nilai yang paling sering muncul.
- **MEKANISME TEKNIS / STATISTIK:** Mode minimal mematikan komputasi mahal (korelasi, interaksi) dan direkomendasikan untuk data besar; mode full lebih lengkap tetapi lebih berat. Proyek: minimal untuk empat tabel, full untuk claims dan policies dengan sampel 8.000. Chi-square dimatikan karena masalah kompatibilitas scipy (tercatat di PROJECT_STATUS).
- **KATA KUNCI YANG DITEKANKAN:** Kapan full, kapan sampel, kapan metrik ringan: full untuk eksplorasi awal dataset baru; sampel untuk tabel besar; metrik ringan in-pipeline (task 'profile' menghitung completeness dan null rate setiap run).
- **MISKONSEPSI UMUM:** 'Tipe data yang ditebak YData pasti benar.' claim_id ditebak 'Real number' padahal itu identifier.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa minimum claimed_amount 0, padahal ada rule amount > 0?' — Profil dibuat dari versi staging terbaru; nilai 0 tetap ada di staging dan justru ditangkap rule CLM_AMOUNT_POSITIVE lalu dikarantina. Profiling melihat, rule memutuskan.
- **TRANSISI:** Temuan profiling belum menjadi aturan. Bagaimana prosesnya?
- **DURASI:** 1,5 menit

### Slide 14 — From profiling findings to approved quality rules
_D. Data Profiling · CORE · 1,5 menit_

- **TUJUAN:** Peserta tidak langsung mengubah temuan menjadi rule.
- **KONSEP UTAMA & YANG DIJELASKAN:** Contoh: profil menemukan claim_type kosong. Pertanyaan Data Engineer: apakah kolom ini wajib untuk proses bisnis? Jawabannya datang dari pemilik bisnis, bukan dari data. Di proyek, keputusan (asumsi pelatihan) adalah WARNING + RECORD: baris tetap dipublikasikan dengan claim_type UNKNOWN dan dicatat. Sebaliknya claim_id kosong tidak bisa diterima sama sekali.
- **ALASAN FUNDAMENTAL:** Data historis bisa sudah mengandung error. Jika kita membuat rule 'claimed_amount ≤ maksimum historis', kita mengesahkan kesalahan masa lalu dan menolak klaim sah yang lebih besar.
- **KATA KUNCI YANG DITEKANKAN:** Historical observation ≠ business rule. Rule harus disetujui, didokumentasikan, berversi.
- **PERTANYAAN PESERTA & JAWABAN:** 'Bolehkah AI mengusulkan rule dari profil?' — Boleh sebagai draft untuk direview; tidak boleh langsung di-enforce tanpa persetujuan.
- **TRANSISI:** Sekarang kita menulis rule. Jenis rule apa saja?
- **DURASI:** 1,5 menit

### Slide 15 — Nine rule types, mapped to the project's rule catalog
_E. Rule-Based Validation · CORE · 2,5 menit_

- **TUJUAN:** Peserta mengenali jenis rule dan contohnya di proyek.
- **KONSEP UTAMA & YANG DIJELASKAN:** Rule deterministik tidak butuh training: kondisi terpenuhi atau tidak. Telusuri grid: schema (kolom wajib ada), completeness, uniqueness pada grain, range, domain (himpunan nilai sah), pattern (format), cross-field (logika antar kolom), referential integrity (rujukan ke tabel lain), reconciliation (source vs target).
- **CONTOH ASURANSI / PROYEK:** CLM_AMOUNT_VS_SUM_ASSURED (klaim ≤ 5× sum assured) dan CLM_AMOUNT_ABOVE_SA_WARN (> 1,1× sum assured = WARNING) adalah ASUMSI PELATIHAN, bukan kebijakan MSIG. Referential rule di proyek berjalan berurutan parent → child sehingga cascade terdeteksi: klaim pada polis yang dikarantina ikut dikarantina.
- **KATA KUNCI YANG DITEKANKAN:** Bedakan approved business requirement dan illustrative training assumption.
- **MISKONSEPSI UMUM:** 'Range rule = outlier rule.' Range rule berasal dari aturan bisnis; outlier berasal dari statistik.
- **TRANSISI:** Sebagian rule bersifat teknis, sebagian adalah keputusan bisnis.
- **DURASI:** 2,5 menit

### Slide 16 — Technical rules vs business rules — and where GenAI fits
_E. Rule-Based Validation · CORE · 2 menit_

- **TUJUAN:** Peserta paham bahwa rule bisnis adalah keputusan yang harus dikelola.
- **KONSEP UTAMA & YANG DIJELASKAN:** Rule teknis bisa diturunkan dari kontrak data dan tipe kolom. Rule bisnis butuh pemilik: siapa yang memutuskan bahwa klaim boleh sampai 5× sum assured? Rule bisnis harus didefinisikan, disetujui, didokumentasikan, diberi versi, diuji, dimonitor, dan direview ketika proses klaim berubah.
- **ALASAN FUNDAMENTAL:** Rule yang salah lebih berbahaya daripada tidak ada rule, karena memberikan rasa aman palsu atau mengkarantina data sah.
- **CONTOH ASURANSI / PROYEK:** Lab M3.3: kebutuhan bisnis 'klaim dilaporkan > 14 hari setelah kejadian' → WARNING + RECORD (bukan data salah). Peserta menambahkannya lewat hook MSIG_EXTRA_RULES; pipeline memvalidasi bahwa rule_id unik dan severity sah.
- **KATA KUNCI YANG DITEKANKAN:** AI can draft; humans approve; the pipeline enforces.
- **PERTANYAAN PESERTA & JAWABAN:** 'Apa bedanya dengan M2?' — M2: AI menulis SQL dari metadata yang disetujui. M3: AI boleh membantu merumuskan rule, tetapi keputusan rule tetap milik bisnis.
- **TRANSISI:** Bagaimana framework seperti Great Expectations menuliskan rule?
- **DURASI:** 2 menit

### Slide 17 — Great Expectations: define, execute, interpret
_E. Rule-Based Validation · CORE · 2,5 menit_

- **TUJUAN:** Peserta paham konsep GX tanpa menghafal API.
- **KONSEP UTAMA & YANG DIJELASKAN:** Bedakan tiga hal: mendefinisikan expectation (pernyataan deklaratif tentang data), mengeksekusinya pada batch tertentu, dan menafsirkan hasilnya. Di proyek dipakai GX Core 1.6.4 dengan context ephemeral (tidak disimpan ke file), Data Source pandas, Data Asset dataframe, Batch Definition 'whole dataframe', satu Expectation Suite per tabel, lalu batch.validate(suite). Severity disimpan di meta.
- **MEKANISME TEKNIS / STATISTIK:** 'mostly' = proporsi minimal baris yang harus lolos. claimed_amount: 20 baris gagal dari 17.633 (0,11%) → expectation tetap success karena lebih dari 95% lolos. Ini sengaja: GX menangani masalah sistemik level batch; baris individual ditangani custom rule yang mengkarantina.
- **CONTOH ASURANSI / PROYEK:** Jebakan nyata: ExpectColumnValuesToBeInSet untuk claim_type melaporkan 0 gagal, padahal 85 nilai kosong. Expectation tipe 'column map' tidak menilai NULL; completeness harus diperiksa dengan expectation not-null atau custom rule (CLM_TYPE_PRESENT).
- **KATA KUNCI YANG DITEKANKAN:** GX adalah framework validasi deterministik, bukan algoritma AI. Jangan mencampur API GX 0.x (validator, checkpoint lama) dengan 1.x.
- **MISKONSEPSI UMUM:** 'success: true berarti tidak ada baris buruk.' Dengan mostly < 1, tidak.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa tidak semua rule ditulis di GX?' — Rule lintas tabel yang butuh data referensi warehouse (misalnya polis valid) lebih mudah di custom Python; GX dipakai untuk kontrak batch yang deklaratif.
- **TRANSISI:** Kapan memakai SQL, Python, atau GX? (slide opsional)
- **DURASI:** 2,5 menit

### Slide 18 — SQL, custom Python or Great Expectations?
_E. Rule-Based Validation · OPTIONAL_REFERENCE · 0 menit_

- **TUJUAN:** Slide referensi; lewati bila waktu kurang.
- **KONSEP UTAMA & YANG DIJELASKAN:** SQL cocok untuk pemeriksaan set-based di database dan rekonsiliasi (tidak memindahkan data). Python cocok untuk logika bisnis kompleks dan aksi (quarantine, dedup). GX cocok untuk definisi standar yang bisa dipakai ulang dan hasil terstruktur. Pipeline enterprise biasanya memakai ketiganya.
- **ALASAN FUNDAMENTAL:** Tidak ada satu alat yang terbaik untuk semua jenis check; pilih berdasarkan lokasi data, kompleksitas logika, dan kebutuhan pelaporan.
- **TRANSISI:** Kembali ke inti: hasil validasi dan keputusan.
- **DURASI:** 0 menit (opsional, ±1,5 menit jika dibahas)

### Slide 19 — Reading validation results and applying a severity policy
_E. Rule-Based Validation · CORE · 3 menit_

- **TUJUAN:** Peserta bisa membaca hasil validasi dan memahami kebijakan severity.
- **KONSEP UTAMA & YANG DIJELASKAN:** Kolom hasil: rule ID, deskripsi, evaluated rows, failed rows, failure rate, severity, status, action. Baca baris demi baris. Banyak rule gagal, tetapi gate tetap PASS_WITH_WARNINGS karena tidak ada CRITICAL: baris ERROR dikarantina satu per satu, sisanya dipublikasikan.
- **MEKANISME TEKNIS / STATISTIK:** Eskalasi: jika rule ERROR gagal di lebih dari 5% baris dan minimal 5 baris, severity naik menjadi CRITICAL karena itu masalah sistemik, bukan beberapa baris rusak. Ini terjadi di skenario B (35% klaim negatif/status invalid → CLM_AMOUNT_POSITIVE dan CLM_STATUS_VALID menjadi CRITICAL → gate FAIL → run BLOCKED).
- **CONTOH ASURANSI / PROYEK:** Contoh kebijakan umum (ilustratif): optional field kosong → warning; record invalid → quarantine; perubahan schema kritis → block; batch harian tidak lengkap → hold & investigate. Severity dan aksi harus ditetapkan berdasarkan dampak bisnis dan kebijakan operasional yang disetujui — angka 5% di proyek adalah asumsi pelatihan, bukan kebijakan MSIG.
- **KATA KUNCI YANG DITEKANKAN:** Passing all implemented rules only proves the data satisfies the defined checks — not that it is perfect.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa WARNING boleh lolos?' — Karena kebijakan eksplisit allow_warnings: true. Jika false, WARNING pun membuat gate FAIL.
- **TRANSISI:** Rule mendefinisikan yang dapat diterima. Berikutnya: mendeteksi yang tidak biasa, dimulai dari statistik.
- **DURASI:** 3 menit

### Slide 20 — What is an anomaly? Point, contextual and collective
_F. Statistical Anomaly Detection · CORE · 1,5 menit_

- **TUJUAN:** Peserta bisa mengklasifikasikan anomali.
- **KONSEP UTAMA & YANG DIJELASKAN:** Chandola dkk. (2009) membedakan tiga jenis. Point: satu observasi menyimpang. Contextual: menyimpang dalam konteks tertentu (hari dalam minggu, akhir bulan). Collective: kumpulan observasi yang bersama-sama tidak biasa, walau masing-masing tampak normal.
- **CONTOH ASURANSI / PROYEK:** Proyek: lonjakan 116 klaim (point); baseline per hari-minggu (contextual) karena volume klaim punya pola mingguan; gradual drift +60% selama 61 hari (collective) yang hampir tidak tertangkap detektor titik — dokumentasi proyek menyarankan drift monitoring terpisah.
- **KATA KUNCI YANG DITEKANKAN:** Observasi yang normal di satu konteks bisa abnormal di konteks lain.
- **TRANSISI:** Semua bergantung pada acuan: baseline historis.
- **DURASI:** 1,5 menit

### Slide 21 — Historical baselines and dynamic expected ranges
_F. Statistical Anomaly Detection · CORE · 3 menit_

- **TUJUAN:** Peserta memahami baseline dan threshold dinamis.
- **KONSEP UTAMA & YANG DIJELASKAN:** Mulai dari contoh ilustratif: biasanya ~1.000 klaim per hari. Hari ini 100 → mungkin feed terlambat atau hilang. Hari lain 10.000 → mungkin data dikirim ulang atau kejadian massal. Keduanya perlu investigasi. Lalu tunjukkan grafik nyata: garis biru = kedatangan harian; garis putus-putus = rata-rata 28 hari sebelumnya; area = rata-rata ± 3 SD; garis oranye = median hari-minggu yang sama.
- **ALASAN FUNDAMENTAL:** Histori tidak otomatis bersih: jika histori berisi lonjakan, rata-rata dan SD ikut membesar sehingga lonjakan berikutnya tampak 'normal'. Bisnis juga berubah (produk baru, kampanye).
- **MEKANISME TEKNIS / STATISTIK:** Rolling window: hanya memakai hari-hari SEBELUMNYA (shift(1)) supaya tidak ada look-ahead. Expected range = MA ± k·SD. Fixed threshold: batas dari aturan bisnis/operasional (proyek: missing/duplicate/invalid rate > 10% selalu ditandai). Dynamic threshold: batas yang dihitung dari histori dan ikut bergerak. Threshold dinamis tidak butuh ML.
- **CARA MEMBACA VISUAL:** Perhatikan 4 Juli (116) melampaui pita atas dan 5 Juli (0) di bawah pita bawah. Hari-hari ini adalah injeksi skenario C pada data sintetis.
- **KATA KUNCI YANG DITEKANKAN:** Expected behaviour = baseline + variability + context (weekday, month-end, season).
- **TRANSISI:** Seberapa jauh dianggap 'terlalu jauh'? Z-score mengukurnya.
- **DURASI:** 3 menit

### Slide 22 — The Z-score: distance from normal in units of variability
_F. Statistical Anomaly Detection · CORE · 2,5 menit_

- **TUJUAN:** Peserta bisa menghitung dan menafsirkan Z-score.
- **KONSEP UTAMA & YANG DIJELASKAN:** Hitung bersama: (1.500 − 1.000) / 100 = 5. Artinya hari ini lima simpangan baku di atas rata-rata referensi. Untuk distribusi normal, nilai sejauh itu sangat jarang, tetapi data klaim jarang normal.
- **ALASAN FUNDAMENTAL:** Keterbatasan: mean dan SD sensitif terhadap ekstrem (outlier membesar-kan σ sehingga menyembunyikan dirinya sendiri — masking); tidak mengerti pola mingguan; sampel kecil tidak stabil; σ = 0 membuat pembagian tidak terdefinisi.
- **MEKANISME TEKNIS / STATISTIK:** μ dan σ harus dihitung dari periode referensi (sebelum hari yang dinilai). Global Z-score memakai seluruh periode training; moving-average Z-score memakai 28 hari sebelumnya. Keduanya memakai threshold 3,0 di config proyek.
- **CONTOH ASURANSI / PROYEK:** Lab M3.4: peserta memperbaiki detektor Z-score yang memakai seluruh data (look-ahead) menjadi shift(1).rolling(window) dan mengganti std 0 dengan NaN.
- **KATA KUNCI YANG DITEKANKAN:** Jangan menyajikan |z| > 3 sebagai aturan universal.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa 3?' — Konvensi umum untuk distribusi mendekati normal; harus dikalibrasi terhadap alert yang bisa ditangani tim.
- **TRANSISI:** Data asuransi miring; kita butuh statistik robust.
- **DURASI:** 2,5 menit

### Slide 23 — Robust statistics: median, IQR and MAD — a worked project example
_F. Statistical Anomaly Detection · CORE · 3 menit_

- **TUJUAN:** Peserta paham statistik robust dan bisa mengikuti perhitungan proyek.
- **KONSEP UTAMA & YANG DIJELASKAN:** Median dan quartile tidak terpengaruh oleh beberapa nilai ekstrem. IQR mengukur sebaran 50% data tengah. MAD adalah median dari selisih absolut terhadap median; dikalikan 1,4826 agar sebanding dengan SD pada data normal. Robust z di atas 3,5 adalah rekomendasi Iglewicz & Hoaglin.
- **MEKANISME TEKNIS / STATISTIK:** Detektor robust_seasonal proyek: baseline = median volume pada hari-minggu yang sama selama 4 minggu sebelumnya. Skala = maksimum dari 1,4826·MAD dan √baseline (lantai agar hari bervolume kecil tidak menghasilkan pembagian dengan angka ~0). Hitung 4 Juli: baseline 22, MAD 1,5 → 1,4826×1,5 = 2,22 < √22 = 4,69, jadi skala 4,69. (116 − 22)/4,69 = 20,04 > 3,5 → ditandai. 5 Juli: (0 − 17)/√17 = −4,12 → |4,12| > 3,5 → ditandai; hari tanpa kedatangan juga selalu ditandai.
- **CONTOH ASURANSI / PROYEK:** Bukti skenario C: robust_seasonal skor 20,041 (spike) dan 4,123 (missing batch), status PENDING_REVIEW, run tetap SUCCESS (investigasi, bukan penolakan).
- **KATA KUNCI YANG DITEKANKAN:** Outlier di level record (satu klaim besar) berbeda dengan anomali di level batch (volume hari itu).
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa skala memakai √baseline?' — Untuk hitungan (count) kecil, variasi alami sekitar akar dari rata-ratanya (sifat distribusi Poisson); lantai ini mencegah false positive saat MAD kebetulan sangat kecil. Ini pilihan desain proyek.
- **TRANSISI:** Kapan statistik cukup, dan kapan ML memberi nilai tambah?
- **DURASI:** 3 menit

### Slide 24 — When statistics are enough — and when ML may add value
_G. AI-Based Anomaly Detection · CORE · 2 menit_

- **TUJUAN:** Peserta tahu kapan ML relevan.
- **KONSEP UTAMA & YANG DIJELASKAN:** Univariate = satu metrik, satu threshold. Multivariate = beberapa metrik dinilai bersama. Sebuah batch bisa normal di setiap metrik secara terpisah tetapi kombinasinya jarang terjadi (misalnya volume sedikit rendah DAN median amount sedikit tinggi DAN late arrival naik).
- **ALASAN FUNDAMENTAL:** ML memberi nilai saat aturan per metrik sulit ditulis. Tetapi ML butuh data representatif, fitur yang baik, kalibrasi, dan evaluasi.
- **CARA MEMBACA VISUAL:** Setiap titik = satu hari kedatangan. Sumbu X = log rasio volume terhadap baseline hari-minggu; sumbu Y = log rasio median amount terhadap baseline 28 hari. Titik merah = ditandai Isolation Forest (model latihan terakhir). Pita = batas univariate ilustratif. Beberapa titik merah berada di dalam pita (ditangkap karena kombinasi atau fitur lain seperti quality rate), beberapa titik di luar pita tidak merah.
- **KATA KUNCI YANG DITEKANKAN:** Not every anomaly problem needs AI. Di proyek ini, statistik robust justru lebih baik (lihat evaluasi).
- **TRANSISI:** Sebelum memilih model: apa sebenarnya yang kita deteksi?
- **DURASI:** 2 menit

### Slide 25 — Define the detection objective before choosing an algorithm
_G. AI-Based Anomaly Detection · CORE · 1,5 menit_

- **TUJUAN:** Peserta tidak mencampur tujuan deteksi.
- **KONSEP UTAMA & YANG DIJELASKAN:** Model di proyek menilai BATCH harian, bukan klaim individual. Ia menjawab: 'apakah kiriman klaim hari ini berperilaku tidak biasa?' Bukan: 'apakah klaim ini fraud?' Klasifikasi risiko klaim (Logistic Regression vs Random Forest) adalah use case M5 dan bersifat supervised dengan label yang dikunci tanggal.
- **ALASAN FUNDAMENTAL:** Label anomali kualitas data jarang tersedia: insiden jarang terjadi, jarang dicatat rapi, dan definisinya berubah. Karena itu pendekatan unsupervised dipilih. Label sintetis (trainer-only) hanya dipakai untuk evaluasi, tidak pernah untuk training atau threshold.
- **KATA KUNCI YANG DITEKANKAN:** Data quality anomaly detection ≠ fraud risk classification.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kalau unsupervised, apakah tidak perlu evaluasi?' — Tetap perlu; tanpa evaluasi kita tidak tahu apakah skor bermakna.
- **TRANSISI:** Bagaimana data klaim mentah menjadi fitur model?
- **DURASI:** 1,5 menit

### Slide 26 — From raw claims to monitoring features: grain changes everything
_H. Feature Engineering · CORE · 2 menit_

- **TUJUAN:** Peserta paham bahwa model belajar dari metrik batch, bukan dari baris klaim.
- **KONSEP UTAMA & YANG DIJELASKAN:** Batch = semua klaim yang TIBA pada satu hari kalender (created_at, zona Asia/Jakarta). Dengan definisi kedatangan, feed yang hilang atau terlambat terlihat sebagai penurunan lalu lonjakan. Metrik dihitung dengan SQL, lalu Python membuat fitur yang sadar musiman.
- **ALASAN FUNDAMENTAL:** Grain menentukan jumlah observasi training: belasan ribu klaim hanya menjadi ~554 hari. Data mentah besar tidak otomatis berarti data training banyak. Dengan ~410 hari training, model harus sederhana dan evaluasi harus hati-hati.
- **MEKANISME TEKNIS / STATISTIK:** log_count_ratio = log((count + 1)/(baseline + 1)); nol berarti sama dengan baseline, positif = lebih tinggi, negatif = lebih rendah. Median dipakai, bukan mean, karena mean harian didominasi klaim besar (heavy tail). Semua baseline memakai shift(1): hari yang dinilai tidak ikut menghitung baseline-nya sendiri.
- **CONTOH ASURANSI / PROYEK:** Bayangkan 1 juta klaim selama setahun → tetap sekitar 365 observasi harian.
- **KATA KUNCI YANG DITEKANKAN:** Training data harus mewakili perilaku referensi; histori bisa terkontaminasi anomali; split kronologis, bukan acak; label ground truth tidak pernah menjadi fitur (data leakage).
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa tidak split acak?' — Split acak membiarkan model 'melihat masa depan' (leakage temporal); di produksi model selalu menilai hari yang belum pernah dilihat.
- **TRANSISI:** Sekarang algoritmanya: bagaimana Isolation Forest mengisolasi satu hari?
- **DURASI:** 2 menit

### Slide 27 — Isolation Forest: unusual points are easier to isolate
_I. Isolation Forest · CORE · 2,5 menit_

- **TUJUAN:** Peserta bisa menjelaskan Isolation Forest tanpa rumus berat.
- **KONSEP UTAMA & YANG DIJELASKAN:** Urutan: (1) tunjukkan sekumpulan titik normal yang rapat dan satu-dua titik yang jauh; (2) pilih fitur acak dan nilai potong acak; (3) titik yang jauh cepat terpisah sendirian, biasanya setelah 1–2 potongan; (4) titik di tengah kerumunan butuh banyak potongan; (5) ulangi di banyak pohon dengan sub-sampel berbeda supaya hasil stabil; (6) rata-rata panjang jalur menjadi skor.
- **ALASAN FUNDAMENTAL:** Liu, Ting & Zhou (2008) mengusulkan mengisolasi anomali secara langsung, bukan memodelkan 'normal' lalu mengukur jarak. Hasilnya efisien (kompleksitas linear, memori kecil) dan bekerja tanpa label.
- **MEKANISME TEKNIS / STATISTIK:** Satu pohon bersifat acak dan tidak stabil; ensemble banyak pohon (proyek: 300) mengurangi varians. Panjang jalur dinormalisasi dengan rata-rata panjang jalur pohon biner untuk ukuran sampel tersebut, lalu diubah menjadi skor antara 0 dan 1 di paper asli (mendekati 1 = anomali).
- **CARA MEMBACA VISUAL:** Data pada panel adalah ILUSTRATIF, bukan data proyek.
- **MISKONSEPSI UMUM:** 'Isolation Forest mengukur jarak dari rata-rata.' Tidak; ia mengukur seberapa mudah titik dipisahkan oleh potongan acak.
- **PERTANYAAN PESERTA & JAWABAN:** 'Apakah IF butuh normalisasi fitur?' — Tidak secara ketat (potongan per fitur), tetapi skala dan desain fitur tetap memengaruhi hasil.
- **TRANSISI:** Bagaimana proyek mengkonfigurasi model dan membaca skornya?
- **DURASI:** 2,5 menit

### Slide 28 — Parameters and scores: what the number really means
_I. Isolation Forest · CORE · 2 menit_

- **TUJUAN:** Peserta membaca skor dengan benar.
- **KONSEP UTAMA & YANG DIJELASKAN:** n_estimators 300 = jumlah pohon; max_samples auto = setiap pohon memakai min(256, jumlah sampel) observasi; contamination auto = offset −0,5 seperti paper; random_state 42 = hasil bisa direproduksi (penting untuk audit).
- **MEKANISME TEKNIS / STATISTIK:** Arah skor berbeda antar fungsi. score_samples: makin rendah makin abnormal. decision_function = score_samples − offset_; negatif = outlier. predict: −1 outlier, +1 inlier. Proyek membalik tanda: skor = −decision_function, sehingga makin TINGGI makin anomali, dan tidak memakai predict. Threshold dipilih sebagai persentil ke-95 skor hari-hari TRAINING, artinya kira-kira 5% hari training akan melewati threshold — tanpa memakai label.
- **CARA MEMBACA VISUAL:** Histogram skor 554 hari (output training terakhir). Garis merah = threshold 0,0485. Sebagian besar hari berada di sekitar −0,16 sampai −0,06.
- **KATA KUNCI YANG DITEKANKAN:** An anomaly score is not a probability. Skor 0,05 tidak berarti 5% kemungkinan error, dan tidak berarti probabilitas fraud.
- **MISKONSEPSI UMUM:** 'Threshold 95% berarti model 95% akurat.' Tidak; itu hanya menentukan proporsi alert di data training.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa threshold di evidence 0,0475 dan di output 0,0485?' — Model dilatih ulang setelah skenario menambah hari; data berubah sedikit, threshold berubah sedikit. Karena itu model diberi versi.
- **TRANSISI:** Opsional: perbandingan dengan metode lain.
- **DURASI:** 2 menit

### Slide 29 — Why Isolation Forest — and what else exists
_I. Isolation Forest · OPTIONAL_REFERENCE · 0 menit_

- **TUJUAN:** Referensi; lewati bila waktu kurang.
- **KONSEP UTAMA & YANG DIJELASKAN:** Tidak ada algoritma yang selalu terbaik. Pilih berdasarkan tujuan deteksi, karakteristik data (musiman, jumlah fitur, jumlah observasi), bukti evaluasi, dan kebutuhan operasional (penjelasan, biaya). LOF, One-Class SVM, dan metode time-series hanya dibahas konseptual; tidak diimplementasikan di proyek.
- **TRANSISI:** Kembali ke inti: training berbeda dengan inference.
- **DURASI:** 0 menit (opsional, ±1,5 menit jika dibahas)

### Slide 30 — Training learns history; inference evaluates new batches
_J. Training vs Inference · CORE · 2,5 menit_

- **TUJUAN:** Peserta memahami dua fase yang berbeda.
- **KONSEP UTAMA & YANG DIJELASKAN:** Urutan: (1) dataset historis; (2) fitur; (3) proses training; (4) model tersimpan berversi; (5) data harian baru menjadi input model; (6) skor memicu keputusan operasional. Training dijalankan sesekali secara offline; inference dijalankan setiap kali pipeline berjalan.
- **MEKANISME TEKNIS / STATISTIK:** Inference harus menghitung fitur dengan definisi dan urutan yang sama (daftar fitur disimpan bersama model). Model version dan SHA-256 dicatat agar setiap hasil anomali bisa dilacak ke model yang menghasilkannya. Aktivasi terkontrol (--activate) mencegah model baru langsung dipakai tanpa review.
- **CONTOH ASURANSI / PROYEK:** Evidence: model batch_anomaly_iforest:v20261202064039, threshold 0,0475, sha256 tercatat. Catatan jujur: pada full load evidence, task anomaly_inference berjalan saat belum ada model aktif (NO_ACTIVE_MODEL) sehingga hanya detektor statistik yang menilai; model dilatih dan diaktifkan sesudahnya.
- **KATA KUNCI YANG DITEKANKAN:** Training learns historical reference patterns. Inference evaluates new observations. Model tidak perlu dilatih ulang setiap run.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kapan retraining?' — Saat perilaku normal berubah (drift), saat evaluasi menurun, atau terjadwal — selalu dengan evaluasi dan aktivasi terkontrol. Detail MLOps di luar M3.
- **TRANSISI:** Apakah model ini benar-benar berguna? Evaluasi.
- **DURASI:** 2,5 menit

### Slide 31 — Evaluation: in this project, robust statistics beat Isolation Forest
_K. Evaluation · CORE · 2 menit_

- **TUJUAN:** Peserta menafsirkan metrik dan menerima hasil yang jujur.
- **KONSEP UTAMA & YANG DIJELASKAN:** TP = anomali nyata yang ditandai; FP = hari normal yang ditandai (alarm palsu); FN = anomali yang terlewat; TN = hari normal yang tidak ditandai. Precision = TP/(TP+FP): dari semua alert, berapa yang benar. Recall = TP/(TP+FN): dari semua anomali, berapa yang tertangkap. F1 = rata-rata harmonik keduanya.
- **ALASAN FUNDAMENTAL:** Evaluasi unsupervised sulit karena label jarang. Proyek memakai ground truth sintetis (injeksi) yang hanya dipegang trainer dan tidak pernah dipakai untuk fitting atau threshold. Alternatif di dunia nyata: catatan insiden historis, anomali yang sudah direview manusia, backtesting, dan perbandingan dengan baseline statistik.
- **CONTOH ASURANSI / PROYEK:** Hasil jujur: robust seasonal (median + MAD per hari-minggu) mengungguli Isolation Forest. Di skenario C, spike 116 vs baseline 22 dan missing batch 0 vs 17 ditangkap robust seasonal (skor 20,04 dan 4,12) tetapi tidak oleh IF. Kemungkinan penyebab (hipotesis, belum diverifikasi): histori training sudah berisi lonjakan serupa sehingga tidak 'jarang'; fitur rate yang hampir selalu nol mendominasi partisi. Test window hanya 4 anomali — metrik sangat sensitif, pakai full window untuk perbandingan.
- **KATA KUNCI YANG DITEKANKAN:** ML tidak otomatis lebih baik. Synthetic evaluation ≠ production readiness.
- **PERTANYAAN PESERTA & JAWABAN:** 'Lalu kenapa IF tetap dipakai?' — Sebagai detektor kedua yang melengkapi (kombinasi metrik), dan sebagai bahan belajar mengevaluasi ML secara jujur. Keputusan memakai ML harus berbasis bukti.
- **TRANSISI:** Semua angka ini bergantung pada threshold.
- **DURASI:** 2 menit

### Slide 32 — Threshold calibration: sensitivity versus alert workload
_K. Evaluation · CORE · 1,5 menit_

- **TUJUAN:** Peserta memahami trade-off threshold.
- **KONSEP UTAMA & YANG DIJELASKAN:** Angka dihitung dari skor model training terakhir, tanpa label: berapa hari yang akan menjadi alert jika threshold dipasang di persentil 90, 95, atau 99 skor training. Dari 59 alert ke 7 alert — beban investigasi berbeda delapan kali lipat.
- **ALASAN FUNDAMENTAL:** Threshold adalah keputusan operasional: berapa alert yang sanggup direview tim per minggu, dan berapa risiko masalah terlewat yang bisa diterima.
- **KATA KUNCI YANG DITEKANKAN:** Model mendeteksi 'tidak biasa' tetapi tidak menjelaskan penyebab. Root cause tetap investigasi manusia (M5 memakai LLM untuk membantu diagnosis insiden).
- **MISKONSEPSI UMUM:** 'Turunkan threshold supaya tidak ada yang terlewat.' Hasilnya alert fatigue: tim berhenti membaca alert.
- **TRANSISI:** Bagaimana hasil rule dan hasil anomali digabung menjadi satu keputusan?
- **DURASI:** 1,5 menit

### Slide 33 — The quality gate decides; quarantine keeps evidence
_L. Quality Gate & Quarantine · CORE · 2,5 menit_

- **TUJUAN:** Peserta memahami bagaimana keputusan publikasi dibuat dan dilacak.
- **KONSEP UTAMA & YANG DIJELASKAN:** Gate menggabungkan hasil custom rules dan GX menjadi satu keputusan: FAIL, PASS_WITH_WARNINGS, atau PASS. Hasil anomali TIDAK ikut memblok di proyek ini; anomali mengirim batch ke review manusia (PENDING_REVIEW). Di organisasi lain kebijakan 'hold bila anomali' mungkin dipilih, tetapi harus disetujui.
- **ALASAN FUNDAMENTAL:** Data gagal tidak boleh dihapus diam-diam: audit dan investigasi membutuhkan bukti apa yang ditolak, kenapa, dan kapan.
- **MEKANISME TEKNIS / STATISTIK:** Saat gate FAIL: task quarantine_batch menulis satu baris '*batch*' dengan rule QUALITY_GATE_FAIL, run berstatus BLOCKED, incident dibuat, dan watermark tidak dikomit. Setelah masalah sumber diperbaiki, run berikutnya mengekstrak ulang perubahan yang sama (reprocessing level batch). Untuk record: tabel staging.quarantine menyimpan payload, alasan, severity, waktu, review_status, resolved_at.
- **CONTOH ASURANSI / PROYEK:** Yang belum ada di proyek (konseptual): kolom pemilik (responsible owner) dan alur koreksi-revalidasi-reprocess per record yang otomatis. Sampaikan terus terang.
- **KATA KUNCI YANG DITEKANKAN:** A normal anomaly score must not override a critical rule violation. An anomaly flag does not prove data is invalid.
- **PERTANYAAN PESERTA & JAWABAN:** 'Siapa yang me-review quarantine?' — Didefinisikan di checklist (owner, eskalasi). Di proyek, status review tersedia tetapi penugasan owner belum diimplementasikan.
- **TRANSISI:** Gabungkan semuanya: satu arsitektur, tiga skenario.
- **DURASI:** 2,5 menit

### Slide 34 — Integrated architecture and three tested scenarios
_M. Integrated Case · CORE · 1,5 menit_

- **TUJUAN:** Peserta melihat semua komponen bekerja bersama dengan bukti.
- **KONSEP UTAMA & YANG DIJELASKAN:** Telusuri arsitektur dari kiri ke kanan, lalu tiga skenario. A: batch normal, aturan lolos, data dipublikasikan, rekonsiliasi PASS. B: kegagalan deterministik — 35% klaim diinjeksi negatif/status invalid; failure rate 18,1% > 5% sehingga ERROR naik menjadi CRITICAL; gate FAIL; run BLOCKED; incident dan diagnosis LLM (M5). C: rules lolos, tetapi perilaku batch tidak biasa; robust seasonal menandai; run tetap SUCCESS; anomali menunggu review.
- **CONTOH ASURANSI / PROYEK:** Teknologi: PostgreSQL 16 lokal dieksekusi; target Supabase siap di kode tetapi BLOCKED_BY_CREDENTIALS. Airflow mengorkestrasi DAG (detail M5).
- **KATA KUNCI YANG DITEKANKAN:** Setiap angka di kartu skenario berasal dari file evidence.
- **TRANSISI:** Sekarang Anda menjalankannya sendiri.
- **DURASI:** 1,5 menit

### Slide 35 — Guided practice (20 minutes): from profile to checklist
_N. Guided Practice · CORE · 20 menit_

- **TUJUAN:** Praktik terpandu yang realistis untuk 20 menit.
- **KONSEP UTAMA & YANG DIJELASKAN:** LAB.md ditulis untuk ±90 menit; di slot 20 menit trainer mendemokan langkah berat dan peserta mengerjakan satu latihan inti. Pembagian waktu: 0–3 menit demo profiling dan buka claims_full.html; 3–6 menit demo step10 dan buka checklist; 6–15 menit peserta mengerjakan M3.3 (rule baru) dan menjalankan incremental + step10; 15–18 menit demo step11/step12 dan baca hasil evaluasi; 18–20 menit cek.py M3 dan diskusi. M3.4 sebagai tindak lanjut.
- **MEKANISME TEKNIS / STATISTIK:** Perintah terverifikasi (LAB.md): python 06_Data_Quality_Anomaly_Detection/step08_profile_data.py --mode minimal; python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py --run-type FULL; python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1; python 06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py --activate; python 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py; python 17_Praktikum/cek.py M3. Untuk M3.3 peserta menambahkan baris MSIG_EXTRA_RULES=17_Praktikum/M3_Data_Quality_Anomaly/latihan/m3_rule_baru.py di file .env lokal mereka sendiri.
- **CONTOH ASURANSI / PROYEK:** Hasil uji coba di LAB.md: rule CLM_LATE_REPORTING gagal pada 11 klaim, gate tetap PASS_WITH_WARNINGS, ke-11 klaim tetap masuk warehouse. cek.py M3: 10 lulus.
- **KATA KUNCI YANG DITEKANKAN:** Jangan menampilkan isi folder kunci/ di layar. Jangan menampilkan file .env di proyektor. Jangan membuka 02_Synthetic_Data/trainer_only/ (ground truth).
- **PERTANYAAN PESERTA & JAWABAN:** Troubleshooting dari LAB.md: 'rule ikut dievaluasi pipeline' gagal → baris MSIG_EXTRA_RULES belum ada atau incremental belum dijalankan; checklist 'n/a (no rows)' → pakai --run-type FULL atau --simulate 1.
- **TRANSISI:** Output dari semua ini: Data Quality Checklist.
- **DURASI:** 20 menit

### Slide 36 — The Data Quality Checklist: from requirement to executable control
_O. Data Quality Checklist · CORE · 2 menit_

- **TUJUAN:** Peserta tahu bentuk dan isi output resmi.
- **KONSEP UTAMA & YANG DIJELASKAN:** Checklist menghubungkan requirement terdokumentasi dengan kontrol yang dieksekusi pipeline. Setiap baris harus bisa dijawab: aturan apa, dimensi apa, kolom mana, threshold berapa, dijalankan dengan apa, severity apa, di checkpoint mana, tindakannya apa, dan bukti eksekusinya di mana.
- **CONTOH ASURANSI / PROYEK:** Proyek sudah menghasilkan checklist otomatis dari step10 (rule, tabel, severity, action, failed rows, hasil). Dokumen M3_Data_Quality_Checklist.md melengkapinya dengan owner, checkpoint, dan kontrol anomali. Kolom owner diisi peran (mis. 'Claims Data Owner — TBD'), bukan nama orang.
- **KATA KUNCI YANG DITEKANKAN:** Requirement → rule ID → executable check → evidence. Tanpa evidence, checklist hanya dokumen.
- **PERTANYAAN PESERTA & JAWABAN:** Tugas dari LAB.md: tandai 3 rule paling penting bagi bisnis dan jelaskan alasan severity-nya.
- **TRANSISI:** Ringkasan, knowledge check, dan jembatan ke M4.
- **DURASI:** 2 menit

### Slide 37 — Understand. Define. Detect. Protect.
_P. Summary · CORE · 3 menit_

- **TUJUAN:** Merangkum dan menguji pemahaman.
- **KONSEP UTAMA & YANG DIJELASKAN:** Jawaban yang disarankan: (1) Profiling mendeskripsikan kondisi data (observasi); validation mengevaluasi data terhadap aturan yang disetujui (keputusan). (2) Karena klaim besar bisa sah — contohnya klaim meninggal sebesar sum assured; tidak melanggar aturan, hanya jarang. (3) Saat indikatornya sedikit, pola stabil dan dipahami, histori terbatas, dan interpretabilitas penting — di proyek ini robust seasonal bahkan lebih baik dari IF. (4) Tidak. Pelanggaran kritis tetap memblokir; skor normal tidak membuktikan data valid. (5) Skor IF adalah ukuran relatif seberapa mudah observasi diisolasi; tidak dikalibrasi sebagai peluang dan tidak berarti peluang error atau fraud. Bonus: (6) training dipisah dari inference agar model stabil, berversi, dan dapat diaudit; (7) checkpoint di setelah ingestion, setelah transformasi, sebelum publikasi, dan setelah publikasi.
- **CARA MEMBACA VISUAL:** Tampilkan pertanyaan, beri peserta 1 menit, lalu konfirmasi jawaban.
- **TRANSISI:** Kita sekarang bisa menilai kualitas data dan mendeteksi perilaku tidak biasa. Tetapi kontrol ini harus berjalan andal setiap kali pipeline dieksekusi. Pertanyaan berikutnya: bagaimana memonitor kesehatan seluruh pipeline, mengenali kegagalan, mengirim alert, dan mencegah insiden? Itulah M4 — Pipeline Reliability.
- **DURASI:** 3 menit

### Slide 38 — References
_References · OPTIONAL_REFERENCE · 0 menit_

- **TUJUAN:** Sumber yang bisa diverifikasi.
- **KONSEP UTAMA & YANG DIJELASKAN:** Referensi eksternal diperiksa 3 Desember 2026. Standar ISO/IEC 25012 dan DAMA-DMBOK2 diverifikasi pada level katalog/abstrak (teks lengkap berbayar tidak dibaca). Tidak perlu dibacakan.
- **TRANSISI:** —
- **DURASI:** 0 menit
