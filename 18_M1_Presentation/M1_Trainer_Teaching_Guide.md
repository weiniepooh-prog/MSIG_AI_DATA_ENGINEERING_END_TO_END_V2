# M1 — Data Engineering Fundamentals · Panduan Mengajar Trainer

Modul: Day 1 · M1 Data Engineering Fundamentals · 09.00–10.30 (90 menit)
Program: Applied AI Enterprise Training Program — AI for Data Engineering · MSIG Life × MAXY Academy
Deck pendamping: `M1_Data_Engineering_Fundamentals_MSIG.pptx` (37 slide; speaker notes identik dengan bagian per-slide di dokumen ini).

> Semua data, skenario, dan arsitektur adalah SINTETIS untuk training. Jangan menyebutnya sebagai arsitektur atau data produksi MSIG Life.

## 1. Prinsip mengajar

**"Understand the work before introducing the AI."** Peserta harus memahami MENGAPA setiap komponen dibutuhkan sebelum melihat di mana AI masuk. Untuk setiap konsep penting gunakan pola: masalah bisnis → konsep → mengapa perlu → cara kerja → posisi di arsitektur → contoh nyata → trade-off → kaitan dengan proyek.

Urutan wajib untuk topik sulit:
- **Streaming:** transaksi → event → Producer → Kafka → Consumer → CDC & Debezium.
- **Airflow:** masalah orkestrasi → Task → Dependency → DAG → eksekusi & monitoring.

## 2. Alur cerita lengkap

1. **Masalah bisnis** (slide 3): data klaim tersebar di banyak sistem dan kotor — contoh nyata dari dataset sintetis ('APPRVD', 'pending', claim_type kosong, duplikat, orphan).
2. **Data Engineering** (slide 4): disiplin yang mengubah data operasional menjadi trusted data.
3. **Lifecycle** (slide 5–7): istilah, 10 tahap, jenis sumber.
4. **Arsitektur pemrosesan** (slide 8–12): source → staging → warehouse, OLTP vs OLAP, ETL vs ELT, transformasi nyata, star schema & grain.
5. **Full vs incremental + watermark** (slide 13–15): kapan memproses apa, checkpoint yang terverifikasi, ties/late data/duplikat, rekonsiliasi.
6. **Batch vs streaming** (slide 16–22): model pemrosesan, event, Kafka, application events + outbox, CDC Debezium, hybrid.
7. **Orkestrasi** (slide 23–28): mengapa, definisi, DAG, arsitektur Airflow, bukti nyata, Pentaho & managed Airflow.
8. **AI** (slide 29–31): tiga peran, posisi di pipeline, apa yang bukan AI, Responsible AI.
9. **Arsitektur end-to-end & modul** (slide 32–33).
10. **Praktik** (slide 34) → **Ringkasan & knowledge check** (slide 35–36) → transisi ke M2.

## 3. Alokasi waktu

| Aktivitas | Slide | Menit |
|---|---|---:|
| Introduction | 1–2 | 1,5 |
| A. Why Data Engineering Matters | 3–4 | 3,5 |
| B. Data Pipeline Lifecycle | 5–12 | 14,5 |
| C. Full Load, Incremental Load, Watermark | 13–15 | 5,5 |
| D. Batch and Streaming | 16–22 | 15 |
| E. Orchestration Basics | 23–28 | 15 |
| F. Where AI Fits | 29–31 | 6 |
| G. Putting Everything Together | 32–34 | 24 |
| H. Summary | 35–36 | 5 |
| References | 37–37 | 0 |
| **Total** | | **90** |

Catatan: slide 34 (praktik) memakan 20 menit. Jika terlambat, lewati slide opsional: 5, 7, 9, 22, 28 (hemat sekitar 7,5 menit) dan rangkum isinya dalam satu kalimat.

## 4. Glosarium istilah kunci

| Istilah | Penjelasan singkat |
|---|---|
| Data pipeline | Sistem yang memindahkan dan mengubah data dari sumber ke konsumen |
| Staging | Area antara untuk inspeksi, cleansing, validasi, karantina, reprocessing |
| Quarantine | Tempat baris yang gagal aturan kualitas; disimpan untuk investigasi, bukan dihapus |
| ETL / ELT | Transformasi sebelum load (di engine) vs setelah load (SQL di target) |
| Fact / Dimension | Ukuran peristiwa bisnis / konteks deskriptif |
| Grain | Arti dari satu baris fact table |
| Full load / Incremental load | Memproses semua data / hanya data baru atau berubah |
| Watermark | Checkpoint progres data yang sudah terverifikasi (bukan jam eksekusi) |
| Composite watermark | Pasangan (updated_at, pk) agar baris dengan timestamp sama tidak hilang |
| Idempotent | Dijalankan berulang menghasilkan state akhir yang sama |
| Reconciliation | Bukti extracted = published + quarantined + duplicates |
| Batch / Streaming | Data terbatas diproses terjadwal / event diproses terus-menerus |
| Event | Catatan bahwa sesuatu terjadi (key, value, timestamp) |
| Producer / Consumer | Penulis event / pembaca dan pemroses event |
| Topic / Partition / Offset | Aliran event bernama / pecahan untuk paralelisme / posisi event |
| Consumer group | Sekelompok consumer yang berbagi pekerjaan membaca topic |
| Retention / Replay | Lama event disimpan / membaca ulang dari offset lama |
| Transactional outbox | Baris bisnis + baris outbox dalam satu transaksi untuk menghindari dual write |
| CDC / Debezium | Mekanisme menangkap perubahan database / tool yang mengimplementasikannya |
| WAL / logical decoding | Log transaksi PostgreSQL / cara membaca perubahan logis dari log |
| Orchestration | Koordinasi task, dependensi, jadwal, kondisi, dan pemulihan |
| DAG / Task / Dependency | Workflow tanpa siklus / unit kerja / aturan urutan |
| DAG run / Task instance | Satu eksekusi DAG / satu task dalam satu run |
| Detect / Enrich / Diagnose | Peran AI runtime & DataOps di proyek |

## 5. Miskonsepsi yang paling sering muncul

- "Schema terpisah = keamanan." → Keamanan ditegakkan oleh role, bukan schema.
- "ELT selalu lebih baik." → Tergantung sensitivitas data, biaya, skill.
- "Watermark = waktu job terakhir." → Watermark = posisi data terakhir yang terverifikasi.
- "Streaming selalu lebih baik." → Pilih berdasarkan kebutuhan freshness.
- "Kafka membersihkan/mentransformasi data." → Itu tugas consumer/stream processor.
- "Kafka = Debezium." → Debezium menangkap perubahan; Kafka menyimpan & mendistribusikan.
- "Airflow memproses data / bisa untuk streaming per event." → Airflow mengoordinasikan.
- "Pakai Claude Code berarti pipeline AI-enabled." → Itu AI-assisted development.
- "VS Code lokal berarti AI lokal." → Inference terjadi di cloud API.

## 6. Hal yang harus disampaikan dengan jujur (status proyek)

- Database yang benar-benar dipakai: **PostgreSQL 16 lokal**. Target Supabase sudah didukung kode tetapi **BLOCKED_BY_CREDENTIALS** (belum dijalankan).
- Kafka dan Debezium: kode ada, **tidak dieksekusi** (Docker tidak terpasang). Demo streaming memakai **LOCAL_LOG**, pengganti lokal berbasis file — bukan Kafka.
- Contoh pesan CDC adalah sampel yang ditulis manual.
- Angka latensi streaming berasal dari satu run di mesin build.
- Status 'failed' di validation matrix Airflow adalah kegagalan yang memang diuji (expected).

---

## 7. Penjelasan per slide (sama dengan speaker notes)

### Slide 1 — M1 — Data Engineering Fundamentals
_Introduction · Core · 0.5 menit_

- **TUJUAN:** Membuka sesi dan menegaskan bahwa semua data dan arsitektur adalah simulasi sintetis.
- **PENJELASAN:** Sampaikan bahwa M1 adalah fondasi Day 1. Prinsip utama modul: 'Understand the work before introducing the AI.' Kita akan pahami dulu bagaimana data bergerak dari sistem operasional sampai siap dianalisis, baru kemudian melihat di mana AI memberi nilai. Tegaskan disclaimer: proyek training ini TIDAK merepresentasikan arsitektur, data, atau kebijakan produksi MSIG Life.
- **ISTILAH & PENEKANAN:** Synthetic data, data pipeline, fundamentals.
- **TRANSISI:** Mari kita lihat apa yang akan kita capai dalam 90 menit ini.
- **DURASI:** 0,5 menit

### Slide 2 — What we will learn in 90 minutes
_Introduction · Core · 1 menit_

- **TUJUAN:** Peserta tahu pertanyaan sentral, tiga topik silabus, dan alokasi waktu.
- **PENJELASAN:** Pertanyaan sentral: bagaimana mengubah data operasional menjadi informasi yang reliable, timely, dan analytics-ready? Tiga pilar silabus resmi: data pipeline lifecycle, batch vs streaming, orchestration basics. Pertanyaan kedua (setelah fondasi kuat): di mana AI bisa memperbaiki Data Engineering? Output resmi modul: Pipeline Architecture Overview — peserta akan mengisi lembar kerja arsitektur di sesi praktik.
- **VISUAL:** Timeline di bawah menunjukkan 20 menit praktik terpandu. Sampaikan bahwa praktik bukan tambahan waktu — sudah termasuk dalam 90 menit.
- **ISTILAH & PENEKANAN:** Reliable, timely, analytics-ready.
- **PERTANYAAN PESERTA:** 'Apakah kita akan coding?' — Jawab: hanya menjalankan script yang sudah ada dan satu latihan kecil SQL watermark; fokusnya memahami konsep.
- **TRANSISI:** Kita mulai dari masalah bisnis di perusahaan asuransi jiwa hipotetis.
- **DURASI:** 1 menit

### Slide 3 — The business problem: one claim, many systems
_A. Why Data Engineering Matters · Core · 2 menit_

- **TUJUAN:** Membangun rasa 'masalah' sebelum memperkenalkan solusi.
- **PENJELASAN:** Bayangkan perusahaan asuransi jiwa hipotetis. Data nasabah ada di sistem registrasi, polis di policy administration, pembayaran premi dari payment gateway, klaim dari claims intake, keputusan dari tim assessment, dan pembayaran klaim dari settlement. Setiap sistem dibuat untuk operasi harian, bukan untuk analitik. Manajemen ingin tahu approval rate klaim per produk per bulan — jawaban itu butuh data dari banyak sistem sekaligus.
- **VISUAL:** Kiri: sistem sumber (sesuai 11 tabel source di proyek). Kanan: kebutuhan bisnis. Tengah: tantangan — semuanya nyata di data sintetis kita. Contoh nilai kotor yang benar-benar ada di dataset V1: status 'APPRVD', 'pending', claim_type kosong, klaim yang dikirim ulang (duplicate claim_number), dan claim yang menunjuk policy yang tidak ada (orphan) karena feed klaim sengaja tanpa foreign key.
- **CONTOH ASURANSI:** Feed klaim dari pihak ketiga (rumah sakit/TPA) sering mengirim ulang data yang sama — tanpa penanganan, total klaim di dashboard akan menggelembung.
- **ISTILAH & PENEKANAN:** Fragmented data, inconsistent definitions, duplicate, orphan record, privacy risk.
- **MISKONSEPSI UMUM:** 'Data kotor adalah kesalahan sistem sumber yang harus diperbaiki di sana.' Sebagian ya, tetapi pipeline tetap harus defensif karena sumber tidak selalu bisa dikontrol.
- **PERTANYAAN PESERTA:** 'Apakah data di proyek ini disengaja kotor?' — Jawab: ya, masalah kualitas diinjeksi secara terdokumentasi (missing, duplicate, invalid status, orphan, late batch) agar pipeline bisa diuji.
- **TRANSISI:** Siapa yang bertugas menjembatani sistem operasional dengan keputusan bisnis?
- **DURASI:** 2 menit

### Slide 4 — Data Engineering turns operational data into trusted data
_A. Why Data Engineering Matters · Core · 1.5 menit_

- **TUJUAN:** Peserta bisa menjelaskan tanggung jawab Data Engineer dalam satu kalimat.
- **PENJELASAN:** Data Engineering adalah disiplin yang membangun dan menjaga jalur data dari sumber sampai konsumen. Hasil akhirnya bukan 'script', tetapi trusted data: data yang lengkap, konsisten, tepat waktu, aman, dan bisa diaudit. Reis & Housley menyebut kerangka ini 'data engineering lifecycle'.
- **VISUAL:** Rantai lima langkah di atas. Di bawahnya sembilan tanggung jawab. Strip peran hanya sekilas karena pemetaan peran sudah dibahas di sesi pembukaan.
- **CONTOH ASURANSI:** Data Analyst membuat dashboard klaim; Data Scientist membuat model risiko klaim; keduanya bergantung pada fact_claim yang dibangun Data Engineer.
- **ISTILAH & PENEKANAN:** Trusted data, downstream consumer, DataOps.
- **MISKONSEPSI UMUM:** 'Data Engineer = orang yang memindahkan data.' Lebih dari itu: kualitas, keandalan, keamanan, dan aksesibilitas juga tanggung jawabnya.
- **PERTANYAAN PESERTA:** 'Apa bedanya Data Engineer dengan DataOps Engineer?' — Jawab: Data Engineer fokus membangun pipeline; DataOps fokus mengoperasikan dan mengotomatisasi siklus hidup pipeline (monitoring, CI/CD, incident). Di tim kecil sering dijabat orang yang sama.
- **TRANSISI:** Semua tanggung jawab ini terjadi di dalam data pipeline. Mari definisikan istilahnya dengan tepat.
- **DURASI:** 1,5 menit

### Slide 5 — Pipeline, lifecycle, workflow, task: four different words
_B. Data Pipeline Lifecycle · Opsional · 1.5 menit_

- **TUJUAN:** Menyamakan bahasa sebelum masuk detail.
- **PENJELASAN:** Data lifecycle = perjalanan hidup data dari lahir sampai diarsipkan atau dihapus. Data pipeline = sistem yang memindahkan dan mengubah data sepanjang perjalanan itu. Workflow = urutan langkah beserta aturannya (mana dulu, mana paralel, apa yang terjadi jika gagal). Task = satu unit kerja, misalnya 'extract claims'.
- **VISUAL:** Kotak bersarang dari besar ke kecil. Contoh pada tiap level berasal dari proyek: task 'incremental_extract', workflow 'msig_02_incremental_watermark', pipeline harian klaim, lifecycle data klaim dari submission sampai mart bulanan.
- **ISTILAH & PENEKANAN:** Lifecycle, pipeline, workflow, task.
- **MISKONSEPSI UMUM:** Menganggap pipeline dan workflow sama. Pipeline bicara tentang data; workflow bicara tentang urutan dan kontrol eksekusi.
- **TRANSISI:** Sekarang kita buka lifecycle menjadi sepuluh tahap.
- **DURASI:** 1,5 menit (opsional — bisa dilewati jika waktu terbatas)

### Slide 6 — The end-to-end data pipeline lifecycle
_B. Data Pipeline Lifecycle · Core · 2.5 menit_

- **TUJUAN:** Peserta bisa menyebutkan tahapan lifecycle dan contohnya di proyek.
- **PENJELASAN:** Jelaskan tahap secara berurutan dengan pola purpose → input → process → output. (1) Generation: transaksi bisnis terjadi, misalnya klaim diajukan. (2) Collection: data dikumpulkan dari aplikasi/feed. (3) Ingestion: data diambil ke platform data — di proyek: task incremental_extract menulis landing Parquet per run. (4) Storage: disimpan di staging (raw_* bertipe TEXT). (5) Transformation: casting tipe, standardisasi, dedup → stg_*. (6) Quality validation: rules + Great Expectations + quality gate; data buruk ke quarantine. (7) Enrichment: menambah informasi, misalnya claim risk category (edukasi). (8) Serving: publish ke warehouse star schema dan data mart. (9) Consumption: dashboard, analyst, model AI. (10) Monitoring & maintenance: metrics, reconciliation, alert.
- **VISUAL:** Pita bawah 'Governance & Security' sengaja melintang di semua tahap: role least-privilege, klasifikasi kolom PII, masking, audit log. Ini bukan tahap terakhir, tetapi kontrol yang berlaku sejak awal.
- **CONTOH ASURANSI:** Klaim CLM-20250101-000001 lahir di claims intake, masuk landing Parquet, jadi baris raw_claims, diketik ulang di stg_claims, lolos quality gate, lalu menjadi satu baris di fact_claim dan terhitung di mart_claims_monthly.
- **ISTILAH & PENEKANAN:** Ingestion, serving, enrichment, governance across the lifecycle.
- **MISKONSEPSI UMUM:** 'Monitoring dikerjakan setelah pipeline jadi.' Sebaiknya didesain sejak awal (di proyek: monitoring schema dibuat bersamaan dengan schema lain).
- **PERTANYAAN PESERTA:** 'Apakah enrichment selalu AI?' — Jawab: tidak. Enrichment bisa lookup sederhana (menambah region dari tabel agent). Di proyek, salah satu enrichment memakai model ML — itu AI-enabled pipeline, dibahas di M5.
- **TRANSISI:** Tiga tahap pertama berhubungan dengan sumber data. Jenis sumbernya beragam.
- **DURASI:** 2,5 menit

### Slide 7 — Data sources: structured, semi-structured, unstructured
_B. Data Pipeline Lifecycle · Opsional · 1 menit_

- **TUJUAN:** Peserta mengenali jenis sumber dan implikasinya terhadap pipeline.
- **PENJELASAN:** Structured: skema tetap, baris dan kolom (tabel policy, CSV pembayaran). Semi-structured: ada struktur tapi fleksibel (JSON event klaim, response API, log aplikasi). Unstructured: tidak punya skema tabel (PDF formulir klaim, foto kwitansi rumah sakit, email).
- **VISUAL:** Badge 'used in project' menandai yang benar-benar dipakai: generator menulis 11 CSV, dimuat ke schema source PostgreSQL; demo streaming memakai event JSON; pipeline menulis log terstruktur.
- **CONTOH ASURANSI:** Dokumen klaim (PDF/scan) adalah unstructured — mengekstrak informasinya adalah peluang AI (intelligent extraction), tetapi tidak dibangun di proyek ini.
- **ISTILAH & PENEKANAN:** Schema-on-write vs schema-on-read (sebutkan singkat saja).
- **TRANSISI:** Setelah data diambil, data melewati tiga lapisan arsitektur.
- **DURASI:** 1 menit (opsional)

### Slide 8 — Source → Staging → Warehouse: why three layers
_B. Data Pipeline Lifecycle · Core · 2.5 menit_

- **TUJUAN:** Peserta memahami MENGAPA staging diperlukan, bukan hanya definisinya.
- **PENJELASAN:** Source layer: tempat data operasional lahir. Di proyek, schema 'source' berisi 11 tabel sintetis (customers, policies, beneficiaries, agents, products, premium_schedules, premium_payments, claims, claim_assessments, claim_settlements, claim_investigation_outcomes). Staging: area antara yang aman untuk inspeksi, cleansing, standardisasi, validasi, reprocessing, dan quarantine — tanpa menyentuh sistem sumber dan tanpa mengotori warehouse. Di proyek, staging punya alur: landing Parquet per run → raw_* (semua kolom TEXT, apa adanya) → stg_* (bertipe, bersih) → quarantine untuk baris bermasalah. Warehouse: lingkungan analitik terkurasi — star schema dengan dimensi dan fakta, plus data mart.
- **VISUAL:** Angka objek per schema diambil dari bukti eksekusi: source 13, staging 25, warehouse 13, monitoring 12, governance 5. Kotak monitoring dan governance menunjukkan bahwa telemetry dan audit juga punya tempatnya sendiri.
- **CONTOH ASURANSI:** Jika feed klaim hari ini rusak, kita bisa memproses ulang dari landing/raw tanpa meminta ulang data ke sistem klaim.
- **ISTILAH & PENEKANAN:** Landing, raw, staging, quarantine, controlled publication.
- **MISKONSEPSI UMUM:** 'Schema terpisah = keamanan terpisah.' Di proyek ditegaskan: pemisahan schema BUKAN security boundary; izin ditegakkan lewat database role least-privilege (msig_source_reader, msig_staging_processor, msig_publisher, dll.).
- **PERTANYAAN PESERTA:** 'Kenapa semua di satu database?' — Jawab: untuk training agar mudah dijalankan. Di enterprise, layer bisa berada di sistem berbeda (OLTP terpisah, data lake, BigQuery). Satu database fisik bukan selalu arsitektur terbaik. Catatan jujur: proyek dieksekusi di PostgreSQL 16 lokal; target Supabase sudah didukung kode tetapi belum dijalankan karena menunggu connection string.
- **TRANSISI:** Sistem sumber dan warehouse dibuat untuk pekerjaan berbeda: OLTP vs OLAP.
- **DURASI:** 2,5 menit

### Slide 9 — Operational vs analytical systems
_B. Data Pipeline Lifecycle · Opsional · 1 menit_

- **TUJUAN:** Peserta paham mengapa query analitik tidak sebaiknya dijalankan langsung di sistem operasional.
- **PENJELASAN:** OLTP melayani banyak transaksi kecil (buat klaim, update status) dan harus cepat untuk satu record. OLAP melayani query besar yang memindai jutaan baris untuk agregasi (approval rate per bulan per produk). Menjalankan query analitik berat di OLTP bisa memperlambat layanan nasabah. Data warehouse = data terstruktur terkurasi untuk analitik. Data lake = penyimpanan murah untuk data mentah dalam berbagai format. Lakehouse = menggabungkan penyimpanan ala lake dengan fitur pengelolaan tabel ala warehouse.
- **CONTOH ASURANSI:** Petugas klaim membuka satu klaim (OLTP). Manajer klaim melihat tren klaim 18 bulan (OLAP).
- **MISKONSEPSI UMUM:** 'Lakehouse menggantikan semuanya.' Pilihan arsitektur tergantung kebutuhan, skala, dan kemampuan tim.
- **TRANSISI:** Untuk memindahkan data dari OLTP ke OLAP kita perlu transformasi. Di mana transformasi dilakukan?
- **DURASI:** 1 menit (opsional)

### Slide 10 — ETL vs ELT: where does transformation happen?
_B. Data Pipeline Lifecycle · Core · 2 menit_

- **TUJUAN:** Peserta memahami ETL dan ELT sebagai pilihan desain, bukan tren.
- **PENJELASAN:** ETL: Extract → Transform di mesin pemrosesan (server ETL, Python, Pentaho) → Load ke target yang sudah bersih. ELT: Extract → Load data mentah ke platform target → Transform dengan SQL di dalam target (memanfaatkan mesin database/warehouse). ELT populer karena cloud warehouse kuat dan murah untuk compute, serta data mentah tetap tersedia untuk diproses ulang. ETL tetap relevan ketika data harus dibersihkan atau dimasking SEBELUM masuk ke target (misalnya PII).
- **VISUAL:** Di proyek, keduanya dipakai: msig_de/etl.py melakukan casting, standardisasi, dedup dengan pandas (gaya ETL), sedangkan 3 data mart dibangun dengan SQL langsung di PostgreSQL lewat refresh_data_marts.sql (ELT).
- **ISTILAH & PENEKANAN:** Processing engine, pushdown, re-processing.
- **MISKONSEPSI UMUM:** 'ELT selalu lebih modern dan lebih baik.' Tidak ada yang selalu unggul; pertimbangkan lokasi data sensitif, biaya compute, skill tim, dan tool yang ada.
- **PERTANYAAN PESERTA:** 'Pentaho itu ETL atau ELT?' — Jawab: Pentaho bisa keduanya; umumnya dipakai untuk ETL karena transformasi visualnya berjalan di engine Pentaho.
- **TRANSISI:** Mari lihat transformasi nyata pada data klaim kita.
- **DURASI:** 2 menit

### Slide 11 — Transformation in practice: before and after
_B. Data Pipeline Lifecycle · Core · 1.5 menit_

- **TUJUAN:** Mengubah konsep transformasi menjadi contoh yang terlihat.
- **PENJELASAN:** Semua nilai di tabel ini benar-benar ada di dataset sintetis V1. Langkah transformasi: data type conversion (teks ke NUMERIC/DATE), standardisasi (trim dan upper-case), pemetaan sinonim (APPRVD → APPROVED), validasi domain (status harus salah satu dari SUBMITTED, UNDER_ASSESSMENT, APPROVED, REJECTED, SETTLED), penanganan missing value (claim_type kosong dicatat sebagai WARNING dan dipublikasikan sebagai UNKNOWN), deduplikasi (claim_number yang dikirim ulang dibuang oleh rule CLM_DUPLICATE_CLAIM_NUMBER).
- **VISUAL:** Kolom 'Action' berwarna: hijau = diperbaiki otomatis, kuning = dicatat tapi lolos, merah = dikarantina. Ini mengikuti kebijakan severity di config.yaml: CRITICAL memblokir publikasi; ERROR dikarantina; WARNING diizinkan tetapi dicatat.
- **CONTOH ASURANSI:** 'pending' huruf kecil diubah menjadi 'PENDING', tetapi PENDING tidak ada di domain status → dikarantina, bukan ditebak. Pipeline tidak boleh mengarang makna bisnis.
- **ISTILAH & PENEKANAN:** Standardization, domain validation, quarantine, deduplication.
- **MISKONSEPSI UMUM:** 'Data buruk langsung dihapus.' Tidak — dikarantina agar bisa diinvestigasi dan diproses ulang, serta dihitung dalam rekonsiliasi.
- **PERTANYAAN PESERTA:** 'Siapa yang memutuskan APPRVD = APPROVED?' — Jawab: harus disepakati dengan pemilik data bisnis dan didokumentasikan (business definitions). Di proyek, pemetaannya eksplisit di kode.
- **TRANSISI:** Baris yang sudah bersih dimodelkan menjadi star schema.
- **DURASI:** 1,5 menit

### Slide 12 — Star schema, grain and data marts
_B. Data Pipeline Lifecycle · Core · 2.5 menit_

- **TUJUAN:** Peserta mengerti fakta, dimensi, dan pentingnya grain.
- **PENJELASAN:** Fact table menyimpan peristiwa/ukuran bisnis yang bisa dijumlahkan (claimed_amount, settled_amount). Dimension table menyimpan konteks deskriptif (produk, nasabah, agen, tanggal). Grain = arti dari SATU baris fakta. Kimball menekankan 'declare the grain' sebelum memilih dimensi. Di proyek: fact_claim = satu klaim unik; fact_premium_payment = satu transaksi pembayaran; fact_premium_schedule = satu cicilan jatuh tempo (agar bisa menghitung yang TIDAK dibayar). Data mart = tabel agregat untuk kebutuhan tertentu, misalnya mart_claims_monthly dengan grain year_month × product_code × region.
- **VISUAL:** Bintang di tengah adalah fact_claim. Kartu grain menjelaskan perlindungan dari double counting: business key unik, tidak ada join fakta-ke-fakta, dan rekonsiliasi per run. Bukti di proyek: query yang salah (fan-out many-to-many) menggelembungkan angka +552,8% — detail SQL-nya dibahas di M2.
- **CONTOH ASURANSI:** Satu klaim punya assessment dan settlement; jika di-join sembarangan ke pembayaran premi, jumlah klaim bisa terhitung berkali-kali.
- **ISTILAH & PENEKANAN:** Fact, dimension, grain, surrogate key, data mart, double counting.
- **MISKONSEPSI UMUM:** 'Mart cukup dibuat dengan join semua tabel.' Justru sumber double counting.
- **PERTANYAAN PESERTA:** 'Kenapa dimensi pakai SCD Type 1?' — Jawab: untuk training, histori perubahan atribut dimensi tidak disimpan (overwrite). Di produksi, atribut tertentu mungkin butuh SCD Type 2.
- **TRANSISI:** Warehouse harus selalu diperbarui. Apakah kita salin semuanya setiap hari?
- **DURASI:** 2,5 menit

### Slide 13 — Full load vs incremental load
_C. Full Load, Incremental Load, Watermark · Core · 1.5 menit_

- **TUJUAN:** Peserta paham trade-off full vs incremental.
- **PENJELASAN:** Full load: baca semua data setiap kali. Sederhana, mudah dipulihkan, tetapi mahal untuk volume besar dan membebani sistem sumber. Incremental: hanya baca data baru atau berubah sejak proses terakhir yang sukses. Efisien, tetapi butuh mekanisme pencatat posisi (watermark) dan lebih rumit secara correctness.
- **VISUAL:** Contoh ilustratif: 1 juta baris, hanya 10 berubah. Full load memproses 1 juta; incremental memproses 10. Angka proyek nyata: full load awal V1 medium (130.760 baris di 11 tabel, 19 task SUCCESS). Lalu satu hari bisnis disimulasikan (2026-07-01): 35 klaim baru, 40 update klaim, 30 pembayaran baru — hanya itu yang diproses. fact_claim naik dari 16.666 ke 16.701.
- **CONTOH ASURANSI:** Rekonsiliasi premi harian cukup memproses pembayaran hari ini, bukan seluruh histori 18 bulan.
- **ISTILAH & PENEKANAN:** Full load, incremental load, change detection, source workload.
- **MISKONSEPSI UMUM:** 'Full load sudah usang.' Tidak — full load tetap dipakai untuk load awal, tabel kecil (products: 12 baris), atau pemulihan.
- **TRANSISI:** Bagaimana pipeline tahu data mana yang 'baru'? Dengan watermark.
- **DURASI:** 1,5 menit

### Slide 14 — Watermark: the checkpoint of verified progress
_C. Full Load, Incremental Load, Watermark · Core · 2.5 menit_

- **TUJUAN:** Peserta bisa menjelaskan watermark dan aturan commit-nya.
- **PENJELASAN:** Watermark = checkpoint yang mencatat sampai mana data sudah diproses DENGAN SUKSES. Di proyek disimpan di monitoring.watermarks per tabel sebagai pasangan (last_updated_at, last_pk). Saat extract, pipeline mengambil baris dengan (updated_at, pk) > (last_ts, last_pk) dan updated_at <= batas atas (now() − 5 detik, agar transaksi yang belum commit tidak terlewat). Watermark baru hanya DIUSULKAN (monitoring.watermark_pending). Baru setelah warehouse_publish dan reconciliation sukses, commit_watermark memindahkannya ke tabel resmi. Fungsi commit bahkan menolak jika dua task itu belum sukses.
- **VISUAL:** Lajur atas: jalur sukses. Lajur bawah: jalur gagal. Bukti nyata Scenario D: publish dipaksa gagal → run FAILED → watermark klaim tetap 2026-07-10 19:51:38 → tidak ada data setengah terpublikasi → safe rerun sukses → watermark maju ke 2026-07-11 dan fact_claim tetap tanpa duplikat.
- **CONTOH ASURANSI:** Jika watermark maju padahal publish gagal, 40-an klaim hari itu tidak akan pernah diambil lagi — laporan klaim bulanan kurang tanpa ada yang sadar.
- **ISTILAH & PENEKANAN:** Checkpoint, proposed vs committed watermark, safety lag, safe rerun.
- **MISKONSEPSI UMUM:** 'Watermark = waktu terakhir job berjalan.' Salah — watermark adalah posisi DATA terakhir yang terverifikasi, bukan jam eksekusi.
- **PERTANYAAN PESERTA:** 'Kenapa butuh pk, bukan hanya timestamp?' — Jawab: lihat slide berikutnya (ties).
- **TRANSISI:** Watermark timestamp-only punya beberapa jebakan. Mari kita lihat.
- **DURASI:** 2,5 menit

### Slide 15 — Getting incremental right: ties, late data, duplicates
_C. Full Load, Incremental Load, Watermark · Core · 1.5 menit_

- **TUJUAN:** Peserta menyadari jebakan incremental dan kontrol yang menanganinya.
- **PENJELASAN:** Ties: jika watermark = 10:00:00 dan query memakai 'updated_at > 10:00:00', baris lain dengan timestamp persis 10:00:00 yang belum terambil akan hilang. Composite (updated_at, pk) menyelesaikan ini — ini juga latihan M1.4 di praktikum. Late-arriving data: transaksi yang commit terlambat atau batch yang datang 48 jam kemudian bisa punya timestamp di belakang watermark; solusinya safety lag, strategi overlap (baca ulang 10 menit terakhir + dedup), atau CDC. Duplikat: rerun atau redelivery bisa memproses baris yang sama dua kali; solusinya idempotent upsert (hasil sama walaupun dijalankan berulang). Rekonsiliasi membuktikan tidak ada baris yang hilang: extracted = published + quarantined + duplicates.
- **VISUAL:** Angka rekonsiliasi nyata dari full load: claims 17.191 diekstrak = 16.666 dipublikasikan + 374 dikarantina + 151 duplikat. Status PASS. Bukti idempotensi: rerun tanpa perubahan mengekstrak 0 baris, warehouse identik.
- **CONTOH ASURANSI:** Feed rumah sakit terlambat 48 jam: klaim dengan submission tanggal kemarin lusa baru muncul hari ini. Pipeline harus tetap menangkapnya.
- **ISTILAH & PENEKANAN:** Idempotency, reconciliation, late-arriving data, event time vs processing time.
- **MISKONSEPSI UMUM:** Watermark di stream processing (event-time watermark, misalnya di Dataflow/Flink) BERBEDA: ia adalah perkiraan sejauh mana event berdasarkan waktu kejadian sudah lengkap, untuk menutup window. Cukup disebut singkat.
- **PERTANYAAN PESERTA:** 'Apakah idempotent sama dengan exactly-once?' — Jawab: tidak persis. Idempotent sink membuat hasil efektif sekali walaupun pesan dikirim lebih dari sekali.
- **TRANSISI:** Sejauh ini kita memproses data per batch. Kapan kita butuh streaming?
- **DURASI:** 1,5 menit

### Slide 16 — Batch vs streaming: two processing models
_D. Batch and Streaming · Core · 2 menit_

- **TUJUAN:** Peserta melihat batch dan streaming sebagai model pemrosesan, bukan nama tool.
- **PENJELASAN:** Batch: data dikumpulkan dulu, lalu diproses pada jadwal tertentu sebagai dataset terbatas (bounded) — misalnya semua klaim hari kemarin diproses jam 01.00. Streaming: data diproses terus-menerus begitu event datang (unbounded), latensi detik atau milidetik.
- **VISUAL:** Timeline atas: titik-titik event menumpuk dalam ember, lalu diproses sekali. Timeline bawah: setiap titik langsung diproses.
- **CONTOH ASURANSI:** Batch: laporan klaim harian, rekonsiliasi premi harian, performa polis bulanan. Streaming: monitoring klaim near-real-time, monitoring transaksi, sinyal risiko fraud, dashboard operasional.
- **ISTILAH & PENEKANAN:** Bounded vs unbounded, latency, freshness, micro-batch.
- **MISKONSEPSI UMUM:** 'Real-time selalu lebih baik.' Untuk laporan bulanan ke manajemen, real-time tidak menambah nilai tetapi menambah biaya dan kompleksitas.
- **TRANSISI:** Mari bandingkan secara sistematis, termasuk angka dari proyek.
- **DURASI:** 2 menit

### Slide 17 — Choose by business need, not by fashion
_D. Batch and Streaming · Core · 2 menit_

- **TUJUAN:** Peserta mampu memilih model pemrosesan berdasarkan kebutuhan.
- **PENJELASAN:** Batch: trigger jadwal, latensi menit–jam, kompleksitas rendah, recovery dengan rerun. Streaming: trigger event, latensi milidetik–detik, kompleksitas tinggi (broker, offset, schema evolution), recovery dengan replay dari offset. CDC: menangkap semua commit termasuk DELETE dari log database, latensi detik, butuh konfigurasi database khusus.
- **VISUAL:** Angka nyata dari demo LOCAL_LOG di proyek: p50 ≈ 31 ms, p95 ≈ 56 ms untuk 100 event. Sedangkan batch pipeline incremental berjalan sekitar 2,5 detik, tetapi freshness ditentukan jadwal: hourly ≈ 3.600 detik, daily ≈ 86.400 detik. Tekankan: demo ini memakai log lokal sebagai pengganti Kafka, bukan Kafka sungguhan, dan angka berasal dari satu run di mesin build.
- **CONTOH ASURANSI:** Fraud signal pada klaim baru mungkin butuh menit; laporan kinerja produk cukup harian.
- **ISTILAH & PENEKANAN:** Freshness, latency, operational complexity, total cost of ownership.
- **MISKONSEPSI UMUM:** 'Batch berarti lambat memproses.' Batch bisa cepat diproses; yang lambat adalah freshness karena menunggu jadwal.
- **PERTANYAAN PESERTA:** 'Kapan memilih streaming?' — Jawab: ketika nilai bisnis turun drastis jika data terlambat (fraud, operasional), dan tim siap mengoperasikan kompleksitasnya.
- **TRANSISI:** Streaming bekerja dengan event. Apa bedanya event dengan data di tabel?
- **DURASI:** 2 menit

### Slide 18 — Database state vs event
_D. Batch and Streaming · Core · 1.5 menit_

- **TUJUAN:** Membangun intuisi event sebelum masuk Kafka.
- **PENJELASAN:** Urutan penjelasan: transaksi → event. Database state = kondisi saat ini (stok = 99). Event = catatan bahwa sesuatu terjadi (stok berubah dari 100 menjadi 99 karena penjualan, jam 10.15). State hanya menyimpan hasil akhir; event menyimpan perubahan dan konteksnya. Business event dibuat aplikasi dengan makna bisnis ('ClaimApproved'). Database change event dibuat dari log database ('UPDATE baris claims id 18002').
- **VISUAL:** Contoh asuransi diambil dari sampel pesan CDC di proyek (ditulis manual, bukan dari connector live): klaim 18002 berubah dari SUBMITTED ke UNDER_ASSESSMENT, op = 'u'.
- **CONTOH ASURANSI:** Event bisa membawa datanya sendiri (payload) sehingga consumer tidak perlu query balik ke database.
- **ISTILAH & PENEKANAN:** State, event, payload, before/after image.
- **MISKONSEPSI UMUM:** 'Event = log teks.' Event adalah record terstruktur dengan key, value, timestamp.
- **TRANSISI:** Siapa yang mengirim, menyimpan, dan membaca event? Producer, Kafka, Consumer.
- **DURASI:** 1,5 menit

### Slide 19 — Producer → Kafka → Consumer
_D. Batch and Streaming · Core · 2.5 menit_

- **TUJUAN:** Peserta bisa menjelaskan apa yang diterima, disimpan, dan dibaca Kafka.
- **PENJELASAN:** Urutan: Producer → Kafka → Consumer. Producer = aplikasi/connector yang menulis event. Kafka = platform event streaming yang menerima, menyimpan secara durable, dan menyediakan event. Topic = 'folder' bernama untuk event sejenis (di proyek: insurance.claims.events, 3 partition). Partition = topic dipecah agar bisa diproses paralel; event dengan key yang sama masuk partition yang sama sehingga urutannya terjaga per key. Offset = nomor urut event di dalam partition — seperti nomor halaman. Consumer group = sekelompok consumer yang berbagi pekerjaan membaca satu topic. Retention = berapa lama event disimpan; event TIDAK dihapus setelah dibaca, sehingga bisa di-replay dari offset tertentu.
- **VISUAL:** Analogi: Kafka seperti buku log bernomor halaman, bukan kotak surat yang kosong setelah dibaca. Dua consumer group membaca topic yang sama secara independen (misalnya tim monitoring dan tim data warehouse).
- **CONTOH ASURANSI:** Event perubahan status klaim dibaca oleh consumer dashboard operasional dan sekaligus oleh consumer yang menulis ke staging.
- **ISTILAH & PENEKANAN:** Topic, partition, offset, consumer group, retention, replay, ordering per partition.
- **MISKONSEPSI UMUM:** 'Kafka adalah database' atau 'Kafka membersihkan data.' Kafka menyimpan dan mendistribusikan event; cleansing, transformasi, dan update ke database target dikerjakan consumer atau stream processor.
- **PERTANYAAN PESERTA:** 'Apakah Kafka dijalankan di proyek?' — Jawab: kode Kafka mode ada tetapi belum dieksekusi karena Docker tidak terpasang. Yang dijalankan adalah LOCAL_LOG: pengganti lokal berbasis file dengan topic/partition/offset untuk mendemokan konsepnya.
- **TRANSISI:** Event masuk ke Kafka lewat dua pendekatan integrasi.
- **DURASI:** 2,5 menit

### Slide 20 — Approach 1: application event streaming
_D. Batch and Streaming · Core · 2 menit_

- **TUJUAN:** Peserta memahami cara aplikasi menghasilkan event dan risiko konsistensinya.
- **PENJELASAN:** Aplikasi klaim secara eksplisit mempublikasikan event bisnis, misalnya ClaimSubmitted dengan payload yang dipilih aplikasi. Kelebihan: makna bisnis jelas. Kekurangan: perlu perubahan kode aplikasi. Masalah dual write: aplikasi menulis ke database LALU publish ke Kafka. Jika crash di antaranya, database dan stream tidak konsisten. Transactional outbox: baris bisnis dan baris outbox ditulis dalam SATU transaksi; relay terpisah membaca outbox yang sudah commit dan mempublikasikannya. Consumer melakukan dedup berdasarkan event_id.
- **VISUAL:** Bukti proyek (LOCAL_LOG, bukan Kafka): relay outbox mengirim 682 event; consumer di-crash setelah 40 record, restart → 43 duplikat di-skip (40 redelivery + 3 retry producer), 2 masuk DLQ, total 747 sesuai ekspektasi — tidak ada yang hilang, tidak ada duplikat.
- **CONTOH ASURANSI:** Simulator proyek menulis klaim baru dan outbox_events dalam satu transaksi.
- **ISTILAH & PENEKANAN:** Dual write, transactional outbox, relay, at-least-once, idempotent consumer, DLQ.
- **MISKONSEPSI UMUM:** 'Kirim ke Kafka setelah commit sudah aman.' Crash di antara dua langkah tetap bisa menghilangkan event.
- **TRANSISI:** Bagaimana jika aplikasi tidak bisa diubah? Gunakan CDC.
- **DURASI:** 2 menit

### Slide 21 — Approach 2: Change Data Capture with Debezium
_D. Batch and Streaming · Core · 3 menit_

- **TUJUAN:** Peserta memahami CDC sebagai mekanisme dan Debezium sebagai alatnya.
- **PENJELASAN:** CDC = Change Data Capture, cara menangkap setiap perubahan database. Debezium = salah satu tool open-source yang mengimplementasikan CDC. Alurnya: aplikasi menulis ke PostgreSQL seperti biasa → PostgreSQL mencatat perubahan di write-ahead log (WAL) → dengan logical decoding (wal_level = logical, replication slot, plugin pgoutput) Debezium membaca perubahan yang sudah commit → mengirim event ke topic Kafka (default satu topic per tabel) → consumer memprosesnya. Pertama kali, Debezium mengambil snapshot konsisten (op = 'r'), setelah itu menangkap perubahan: c = insert, u = update, d = delete.
- **VISUAL:** JSON berisi before dan after. Before lengkap hanya jika tabel diset REPLICA IDENTITY FULL; dengan DEFAULT, before hanya berisi primary key. Ini contoh yang ditulis manual di proyek (03_update.json), bukan hasil connector live.
- **CONTOH ASURANSI:** Status klaim berubah tanpa aplikasi klaim perlu diubah sedikit pun — CDC menangkapnya dari log database.
- **ISTILAH & PENEKANAN:** WAL, logical decoding, replication slot, snapshot, op codes, before/after image, REPLICA IDENTITY.
- **MISKONSEPSI UMUM:** 'Kafka dan Debezium itu sama.' Debezium menangkap perubahan (producer khusus); Kafka menyimpan dan mendistribusikan event. Kafka tidak membaca log database.
- **PERTANYAAN PESERTA:** 'Risiko operasionalnya apa?' — Jawab: replication slot yang ditinggalkan menahan WAL sehingga disk bisa penuh; mengubah wal_level butuh restart. Karena itu proyek tidak mengubah PostgreSQL bersama dan menyiapkan container postgres-cdc khusus (belum dieksekusi). Status di proyek: konfigurasi connector SYNTAX_CHECKED_ONLY; parser event diuji dengan sampel manual.
- **TRANSISI:** Mari bandingkan kedua pendekatan, lalu lihat bagaimana batch dan streaming bisa digabung.
- **DURASI:** 3 menit

### Slide 22 — CDC vs application events, and hybrid architecture
_D. Batch and Streaming · Opsional · 2 menit_

- **TUJUAN:** Peserta bisa memilih pendekatan integrasi dan memahami arsitektur hibrida.
- **PENJELASAN:** Application events: membawa makna bisnis, perlu ubah aplikasi, payload dikontrol aplikasi. CDC: tidak perlu ubah aplikasi, menangkap semua perubahan termasuk DELETE, tetapi isinya adalah perubahan baris tabel (makna bisnis harus disimpulkan) dan bergantung pada struktur database sumber. Privasi: CDC bisa ikut mengalirkan kolom PII jika tidak difilter.
- **VISUAL:** Timeline hibrida (ilustratif): data historis tiba lewat batch dengan delay 48 jam; data terbaru tiba lewat stream. Titik serah terima ditentukan watermark: stream mengisi sejak watermark terakhir, batch kemudian merekonsiliasi dan menggantikan versi sementara. Dedup berbasis key mencegah double counting.
- **CONTOH ASURANSI:** Dashboard klaim operasional: angka hari ini dari stream (provisional), angka resmi dari batch setelah rekonsiliasi.
- **ISTILAH & PENEKANAN:** Hybrid architecture, provisional vs reconciled numbers.
- **TRANSISI:** Kita sekarang punya banyak task. Siapa yang mengatur urutannya? Orkestrasi.
- **DURASI:** 2 menit (opsional)

### Slide 23 — Why do we need orchestration?
_E. Orchestration Basics · Core · 2 menit_

- **TUJUAN:** Peserta merasakan masalah sebelum mengenal Airflow.
- **PENJELASAN:** Urutan Airflow sesuai petunjuk: masalah orkestrasi → Task → Dependency → DAG → eksekusi & monitoring. Mulai dari skenario: seorang Data Engineer punya tujuh script. Tanyakan ke peserta: mana yang jalan dulu? mana yang bisa paralel? jika extract klaim gagal, apakah load tetap jalan? bagaimana retry? bagaimana menjalankan tiap hari? bagaimana tahu semuanya sukses?
- **VISUAL:** Kiri: cara manual — cron, urutan di kepala engineer, cek log satu-satu. Kanan: orkestrasi — urutan eksplisit, paralel jika aman, berhenti jika upstream gagal, retry otomatis, status terlihat.
- **CONTOH ASURANSI:** Jika extract klaim gagal tetapi refresh mart tetap jalan, dashboard pagi akan menampilkan klaim kemarin seolah lengkap.
- **ISTILAH & PENEKANAN:** Dependency, retry, schedule, visibility.
- **PERTANYAAN PESERTA:** Ajak peserta berbagi: berapa banyak job di tempat mereka masih bergantung pada cron?
- **TRANSISI:** Mari bedakan automation, scheduling, dan orchestration.
- **DURASI:** 2 menit

### Slide 24 — Orchestration coordinates; it does not process
_E. Orchestration Basics · Core · 2.5 menit_

- **TUJUAN:** Peserta tahu batas peran Airflow.
- **PENJELASAN:** Automation: satu script berjalan tanpa campur tangan manusia. Scheduling: menjalankan sesuatu pada waktu tertentu (cron). Orchestration: mengoordinasikan banyak task beserta dependensi, jadwal, kondisi eksekusi, dan mekanisme pemulihan. Data processing: pekerjaan nyata terhadap data (SQL, pandas, Spark). Airflow adalah platform orkestrasi: menjadwalkan, mengatur dependensi, paralelisme, retry, timeout, branching, backfill untuk periode historis, logging, dan monitoring. Airflow 2.x juga mendukung data-aware scheduling dengan Datasets: DAG bisa dipicu ketika task lain memperbarui dataset.
- **VISUAL:** Strip merah 'Airflow is NOT': bukan model AI, bukan database, bukan engine transformasi, bukan stream processor. Airflow memanggil tool yang melakukan pekerjaan itu.
- **CONTOH ASURANSI:** Di proyek, Airflow memanggil script Python yang menjalankan SQL ke PostgreSQL. Datanya tidak melewati Airflow.
- **ISTILAH & PENEKANAN:** Orchestration, backfill, catchup, branching, data-aware scheduling.
- **MISKONSEPSI UMUM:** 'Airflow bisa dipakai untuk streaming per event.' Proyek menegaskan: Airflow is not a streaming engine — ia mengorkestrasi batch/micro-batch; event kontinu diproses consumer/stream processor.
- **PERTANYAAN PESERTA:** 'Apakah Airflow scheduling itu AI?' — Jawab: tidak. Penjadwalan, dependensi, retry, branching adalah otomasi deterministik.
- **TRANSISI:** Airflow menuliskan workflow sebagai DAG. Mari bongkar istilahnya.
- **DURASI:** 2,5 menit

### Slide 25 — DAG, task and dependency
_E. Orchestration Basics · Core · 3 menit_

- **TUJUAN:** Peserta bisa membaca DAG.
- **PENJELASAN:** Directed: setiap panah punya arah — A harus selesai sebelum B. Acyclic: tidak boleh ada putaran (B tidak boleh kembali menunggu A), karena workflow harus punya akhir. Graph: kumpulan simpul (task) dan sisi (dependency). Task = satu unit kerja. Dependency = aturan urutan. DAG run = satu kali eksekusi DAG untuk satu interval/tanggal. Task instance = satu task di dalam satu DAG run, punya status sendiri (success, failed, up_for_retry, skipped).
- **VISUAL:** Gambar ini menyederhanakan DAG utama proyek. Sequential: initialize → source_availability → incremental_extract → schema_validation → raw_staging → transform. Paralel: profile, great_expectations, dan batch_metrics berjalan bersamaan (fan-out), anomaly_inference menunggu batch_metrics, lalu semuanya bertemu di quality_gate (fan-in). gate_branch memilih jalur: publish atau quarantine → incident → diagnosis → human review. Watermark dikomit setelah reconciliation.
- **CONTOH ASURANSI:** Mengapa profil data dan Great Expectations bisa paralel? Karena keduanya hanya membaca stg_* dan tidak saling bergantung.
- **ISTILAH & PENEKANAN:** Directed, acyclic, task instance, fan-out, fan-in, branch.
- **MISKONSEPSI UMUM:** 'Task gagal = DAG berhenti total.' Tergantung trigger rule; di proyek jalur kegagalan sengaja dibuat untuk membuat incident.
- **PERTANYAAN PESERTA:** 'Apa beda DAG dan Task?' — Jawab: DAG adalah resep/workflow lengkap; Task adalah satu langkah dalam resep. Ini salah satu pertanyaan knowledge check.
- **TRANSISI:** Siapa yang membaca DAG ini dan menjalankan task-nya?
- **DURASI:** 3 menit

### Slide 26 — How Airflow works
_E. Orchestration Basics · Core · 2.5 menit_

- **TUJUAN:** Peserta paham komponen Airflow tanpa harus menghafal sintaks.
- **PENJELASAN:** (1) Data Engineer menulis DAG dalam Python. AI coding assistant bisa membantu membuat draf DAG, tetapi tetap harus direview dan diuji. (2) File DAG disimpan di folder DAG. (3) DAG processor mem-parsing file dan menyimpannya ke metadata database (di instalasi dasar berjalan sebagai bagian scheduler). (4) Scheduler memutuskan task mana yang dijalankan dan kapan; executor adalah pengaturan di scheduler yang menentukan cara task dijalankan. (5) Worker menjalankan task. (6) Metadata database menyimpan status DAG run dan task instance. (7) Webserver menampilkan UI untuk trigger, monitor, dan membaca log.
- **VISUAL:** Di proyek: Airflow 2.10.5 dengan LocalExecutor, metadata disimpan di database terpisah airflow_meta (bukan database bisnis). Ada tiga workaround khusus macOS yang terdokumentasi.
- **ISTILAH & PENEKANAN:** Scheduler, executor, worker, metadata database, webserver, DAG processor.
- **MISKONSEPSI UMUM:** 'Metadata DB Airflow boleh sama dengan database bisnis.' Sebaiknya dipisah — proyek memisahkannya.
- **PERTANYAAN PESERTA:** 'Apakah perlu bisa Python?' — Jawab: untuk menulis DAG, ya, dasar Python. Untuk memonitor dan menginvestigasi, cukup UI.
- **TRANSISI:** Mari lihat tampilan Airflow yang benar-benar berjalan di proyek.
- **DURASI:** 2,5 menit

### Slide 27 — Airflow in our project: real screenshots, real runs
_E. Orchestration Basics · Core · 3 menit_

- **TUJUAN:** Menghubungkan konsep dengan bukti eksekusi nyata.
- **PENJELASAN:** Screenshot kiri: daftar 5 DAG proyek (Airflow v2.10.5). Dua DAG untuk M1: msig_01_basic_etl (full load linear, dijalankan manual) dan msig_02_incremental_watermark (incremental tiap jam, dengan ShortCircuit jika tidak ada perubahan). Screenshot kanan: grid view DAG utama — setiap baris adalah task, setiap kolom adalah DAG run, warna = status. Kolom merah adalah run yang sengaja digagalkan untuk pengujian.
- **VISUAL:** Validation matrix 10/10 lulus: DAG1 sukses; DAG2 dengan perubahan dan tanpa perubahan; DAG3 data quality; DAG4 sukses, retry, quality gate memblokir (expected failed), technical failure (expected failed), safe rerun; DAG5 training. Penting: status 'failed' di sini memang yang diharapkan pengujian — bukan kegagalan yang disembunyikan.
- **CONTOH ASURANSI:** Saat demo, trainer bisa membuka DAG msig_02 dan menunjukkan task has_changes yang membuat downstream SKIPPED jika tidak ada data baru.
- **ISTILAH & PENEKANAN:** Grid view, DAG run, task state, ShortCircuit.
- **PERTANYAAN PESERTA:** 'Apakah screenshot ini dari produksi?' — Jawab: bukan; dari laptop build training dengan data sintetis.
- **TRANSISI:** Banyak tim sudah memakai Pentaho. Bagaimana posisinya dibanding Airflow?
- **DURASI:** 3 menit (termasuk demo singkat UI jika tersedia)

### Slide 28 — Pentaho, Airflow and managed Airflow
_E. Orchestration Basics · Opsional · 2 menit_

- **TUJUAN:** Menghindari kesan bahwa Airflow wajib menggantikan Pentaho.
- **PENJELASAN:** Pentaho Data Integration (PDI/Kettle) menyediakan pengembangan ETL visual. Transformation (.ktr) berisi langkah-langkah pemrosesan data; job (.kjb) mengorkestrasi transformation dan aktivitas lain. Airflow mendefinisikan workflow dengan kode Python dan fokus pada orkestrasi; pemrosesan dilakukan oleh tool lain. Keduanya bisa berdampingan: Airflow memicu job Pentaho, lalu memonitor dan mengatur dependensinya dengan sistem lain.
- **VISUAL:** Self-managed Airflow: tim sendiri yang memasang, memperbarui, dan mengamankan scheduler, worker, database. Managed: Google Cloud menyediakannya sebagai layanan. Catatan penamaan: halaman produk Google Cloud saat ini menampilkan nama 'Managed Service for Apache Airflow (formerly Cloud Composer)'. Konsep DAG, task, dan scheduler tetap sama. Adaptasi detail dan integrasi AI di Composer dibahas di M5.
- **ISTILAH & PENEKANAN:** Visual ETL, code-based orchestration, managed service.
- **MISKONSEPSI UMUM:** 'Pindah ke Airflow berarti buang Pentaho.' Tidak wajib — pilih berdasarkan kebutuhan, skill tim, dan investasi yang ada.
- **PERTANYAAN PESERTA:** 'Mana yang lebih baik?' — Jawab: pertanyaan yang lebih tepat adalah 'untuk apa'. Pentaho kuat untuk transformasi visual; Airflow kuat untuk orkestrasi lintas sistem berbasis kode dan version control.
- **TRANSISI:** Kita sudah memahami pekerjaan Data Engineering. Sekarang pertanyaan kedua: di mana AI memberi nilai?
- **DURASI:** 2 menit (opsional)

### Slide 29 — Three roles of AI in Data Engineering
_F. Where AI Fits · Core · 2.5 menit_

- **TUJUAN:** Peserta memahami kerangka besar yang dipakai seluruh training.
- **PENJELASAN:** Role 1 — AI-Assisted Data Engineering (Build faster): AI membantu engineer SAAT DEVELOPMENT — memahami skema, membuat/mereview/mengoptimasi SQL, membuat Python dan script ETL, debugging, dokumentasi, test. Alurnya: Data Engineer → AI coding assistant → kode → human review → testing → implementasi disetujui. Pipeline akhirnya tidak harus memanggil AI saat berjalan. Dibahas di M2. Role 2 — AI-Enabled Data Pipelines (Process smarter): model AI menjadi komponen yang dieksekusi di dalam pipeline. DETECT: mendeteksi pola volume/kualitas tidak biasa. ENRICH: menambah skor risiko klaim (edukasi). M3 dan M5. Role 3 — AI-Powered DataOps (Operate better): AI membantu operasi pipeline. DIAGNOSE: LLM menganalisis bukti insiden yang sudah disanitasi dan menyarankan langkah investigasi; manusia memvalidasi. M4 dan M5.
- **VISUAL:** Label waktu di tiap kolom: development / runtime / operations. Ini cara termudah membedakan ketiganya.
- **CONTOH ASURANSI:** Role 1: Claude Code membantu menulis query approval rate. Role 2: model menandai batch klaim hari ini sebagai anomali volume. Role 3: LLM merangkum log kegagalan publish dan menyarankan pemeriksaan.
- **ISTILAH & PENEKANAN:** AI-assisted, AI-enabled, AI-powered DataOps, Detect / Enrich / Diagnose.
- **MISKONSEPSI UMUM:** 'Kalau pakai Claude Code, pipeline kita AI-enabled.' Tidak — itu AI-assisted development. Pipeline baru AI-enabled jika model AI berjalan di dalamnya saat runtime.
- **PERTANYAAN PESERTA:** 'Apa beda AI-assisted development dan AI-enabled pipeline?' — Jawab: kapan AI dipakai — saat menulis kode vs saat pipeline berjalan. Ini pertanyaan knowledge check.
- **TRANSISI:** Di mana posisi tepatnya di pipeline, dan apa yang BUKAN AI?
- **DURASI:** 2,5 menit

### Slide 30 — AI inside the pipeline, and what is not AI
_F. Where AI Fits · Core · 2 menit_

- **TUJUAN:** Peserta tidak melabeli semua otomasi sebagai AI.
- **PENJELASAN:** Detect: task anomaly_inference menerima batch metrics (jumlah klaim, total amount, missing rate, duplicate rate, dll.) → model Isolation Forest menghasilkan skor → output: flag anomali untuk direview, bukan penolakan otomatis. Enrich: task claim_risk_classification menerima fitur klaim → model klasifikasi → output: kategori risiko LOW/MEDIUM/HIGH yang bersifat advisory (tidak mengubah keputusan klaim). Diagnose: saat run gagal, bukti insiden yang sudah disanitasi dikirim ke LLM → output JSON terstruktur yang divalidasi → human review wajib.
- **VISUAL:** Tabel kanan diambil langsung dari dokumen arsitektur proyek. Catatan jujur dari proyek: detector statistik robust seasonal justru lebih baik dari Isolation Forest pada data uji (F1 0,889 vs 0,333) — dilaporkan apa adanya. Statistik klasik tetap disebut statistical detector, bukan AI.
- **ISTILAH & PENEKANAN:** Inference, advisory output, Traditional AI (ML prediktif), Generative AI (LLM membuat teks/kode), Agentic AI (AI yang merencanakan dan menjalankan langkah dengan tool, harus dikontrol).
- **MISKONSEPSI UMUM:** 'Quality gate dengan aturan adalah AI.' Itu rules deterministik.
- **TRANSISI:** AI memberi kemampuan baru sekaligus risiko baru. Mari lihat prinsip penggunaan yang bertanggung jawab.
- **DURASI:** 2 menit

### Slide 31 — Responsible AI across all three roles
_F. Where AI Fits · Core · 1.5 menit_

- **TUJUAN:** Menanamkan kesadaran risiko sejak M1, tanpa mendahului detail M6.
- **PENJELASAN:** Enam prinsip: privasi data, kontrol akses, minimisasi data, validasi manusia, keamanan, auditabilitas. Asisten AI eksternal tidak boleh otomatis mendapat akses tak terbatas ke database produksi: cukup metadata yang sudah disetujui, bukan baris data nasabah.
- **VISUAL:** Alur tengah menjelaskan miskonsepsi penting: VS Code terpasang di laptop, tetapi Claude Code mengirim prompt dan konteks ke layanan model di cloud untuk inference. Jadi 'lokal' di layar belum tentu 'lokal' secara data.
- **CONTOH ASURANSI:** Kontrol nyata di proyek: role msig_metadata_preparer hanya bisa membaca katalog (row access DENIED), workspace AI terisolasi menolak membaca .env dan data mentah, payload LLM disanitasi, teks log dianggap untrusted (deteksi prompt injection), dan human review wajib. Governance checks 36/36 lulus.
- **ISTILAH & PENEKANAN:** Data minimization, least privilege, human-in-the-loop, auditability.
- **MISKONSEPSI UMUM:** 'Data aman karena tool-nya diinstal lokal.'
- **PERTANYAAN PESERTA:** 'Bolehkah pakai data produksi untuk mencoba AI?' — Jawab: ikuti kebijakan perusahaan; prinsip umumnya gunakan data sintetis/tersanitasi dan metadata yang disetujui. Detailnya di M6.
- **TRANSISI:** Kita sudah punya semua komponen. Mari rangkai menjadi satu arsitektur end-to-end.
- **DURASI:** 1,5 menit

### Slide 32 — End-to-end insurance training architecture
_G. Putting Everything Together · Core · 2.5 menit_

- **TUJUAN:** Peserta melihat 'peta besar' yang akan dibangun selama dua hari.
- **PENJELASAN:** Jelaskan dari kiri ke kanan. Data sintetis (11 tabel) → schema source → ekstraksi incremental per batch (dan, opsional, stream event) → staging: landing, raw, stg, quality gate; data buruk ke quarantine → AI Detect & Enrich → warehouse star schema → data mart → konsumsi (Streamlit 12 halaman, BI). Di atas: Airflow sebagai orkestrator. Di bawah: monitoring (metrics → exporter → Prometheus → Grafana) dan governance (roles, klasifikasi PII, audit, human review).
- **VISUAL:** Legenda warna konsisten: biru = penyimpanan, panah abu = perpindahan data, teal = pemrosesan, ungu = AI, navy = orkestrasi, kuning = monitoring, merah = kontrol keamanan. Badge status jujur: batch pipeline, Airflow, Prometheus/Grafana dieksekusi; streaming dengan Kafka/Debezium tidak dieksekusi (hanya LOCAL_LOG); Supabase belum dijalankan (PostgreSQL 16 lokal yang dipakai).
- **ISTILAH & PENEKANAN:** Storage, movement, processing, orchestration, observability, governance.
- **MISKONSEPSI UMUM:** 'Diagram ini arsitektur produksi MSIG.' Bukan — ini simulasi edukatif.
- **TRANSISI:** Setiap modul training membangun satu bagian dari arsitektur ini.
- **DURASI:** 2,5 menit

### Slide 33 — One project, eight modules
_G. Putting Everything Together · Core · 1.5 menit_

- **TUJUAN:** Peserta melihat kesinambungan dua hari.
- **PENJELASAN:** M1 memahami arsitektur (folder 01–04, 09). M2 menulis, mereview, mengoptimasi SQL dengan AI (05). M3 memvalidasi kualitas data dan mendeteksi anomali (06). M4 memonitor keandalan pipeline (07, 13). M5 mengintegrasikan AI ke workflow otomatis (08, 09). M6 menerapkan governance dan keamanan (10). M7 membangun solusi end-to-end dengan dataset V2 capstone (11). M8 mempresentasikan hasil (12).
- **VISUAL:** Badge nomor modul ditempatkan di bagian arsitektur yang dibangun modul tersebut.
- **TRANSISI:** Sekarang kita masuk ke praktik M1.
- **DURASI:** 1,5 menit

### Slide 34 — M1 hands-on: what you will run and observe
_G. Putting Everything Together · Core · 20 menit_

- **TUJUAN:** Peserta menjalankan dan mengamati konsep M1 di proyek nyata.
- **PENJELASAN:** Alokasi 20 menit. Rekomendasi: trainer menjalankan langkah 1–4 sebagai demo (database sudah disiapkan sebelumnya), peserta mengerjakan latihan M1.4 dan lembar kerja. (1) Cek lingkungan: 17_Praktikum/00_Persiapan/cek_lingkungan.py. (2) Buat schema dan muat source: step02_create_database_schema.py lalu step03_load_source_data.py --version v1 --size medium → amati 'LOADED total_rows 130760'. (3) Full load: step04_full_load.py → amati 19 task dan tabel rekonsiliasi PASS. (4) Incremental: step05_incremental_load.py --simulate 1 --rerun → amati rerun mengekstrak 0 baris (idempotent). (5) Streaming lokal: streaming/run_streaming_demo.py → amati latensi dan tidak ada duplikat. (6) Latihan M1.4: lengkapi query_incremental() di 17_Praktikum/M1_Fundamentals/latihan/m1_watermark.py dengan composite watermark; isi m1_arsitektur.md; cek dengan python 17_Praktikum/cek.py M1.
- **VISUAL:** Chip perintah di slide adalah perintah yang ada di README proyek. Semua dijalankan dari root proyek dengan .venv/bin/python.
- **CONTOH ASURANSI:** Kunci latihan M1.4 tersedia untuk trainer di folder kunci/.
- **MISKONSEPSI UMUM:** Catatan untuk trainer: panduan lengkap ada di 17_Praktikum/M1_Fundamentals/LAB.md (pesan cek.py merujuk 'LAB M1 Langkah N'). Ikuti LAB.md untuk perintah persis; slide ini ringkasannya. Latihan M1.4 dan M1.5 diperiksa dengan python 17_Praktikum/cek.py M1.
- **PERTANYAAN PESERTA:** 'Kalau database gagal konek?' — Jawab: jalankan cek_lingkungan.py dan lihat troubleshooting.md di 16_Technical_Documentation.
- **TRANSISI:** Mari rangkum dengan lima pertanyaan fundamental.
- **DURASI:** 20 menit (praktik terpandu)

### Slide 35 — Five questions every pipeline must answer
_H. Summary · Core · 2 menit_

- **TUJUAN:** Merangkum dan menegaskan output resmi.
- **PENJELASAN:** Jawab kelima pertanyaan bersama peserta: (1) Sistem operasional — schema source. (2) Ingestion incremental dengan watermark, staging, transformasi, quality gate. (3) Batch atau streaming sesuai kebutuhan freshness. (4) Orkestrasi dengan Airflow DAG. (5) AI di tiga peran: development, runtime, operations — dengan kontrol. Output resmi: Pipeline Architecture Overview, yaitu lembar kerja m1_arsitektur.md yang diisi dengan angka dari run masing-masing.
- **TRANSISI:** Kita uji pemahaman dengan beberapa pertanyaan.
- **DURASI:** 2 menit

### Slide 36 — Knowledge check and bridge to M2
_H. Summary · Core · 3 menit_

- **TUJUAN:** Memastikan konsep kunci dipahami.
- **PENJELASAN:** Jawaban singkat: Q1 — area terisolasi untuk inspeksi, cleansing, validasi, karantina, dan reprocessing tanpa mengganggu sumber atau mengotori warehouse. Q2 — ketika kebutuhan bisnis menerima delay (laporan harian/bulanan) dan kesederhanaan serta biaya lebih penting dari latensi. Q3 — Debezium menangkap perubahan dari log database (CDC); Kafka menyimpan dan mendistribusikan event ke consumer. Q4 — karena data batch itu belum terpublikasi; jika watermark maju, data itu tidak akan pernah diambil lagi (data hilang diam-diam). Q5 — DAG adalah workflow lengkap dengan dependensi; Task adalah satu unit kerja di dalamnya. Bonus — AI-assisted: AI membantu saat menulis kode; AI-enabled: model AI berjalan di dalam pipeline saat runtime.
- **VISUAL:** Tampilkan pertanyaan dulu, minta 1–2 peserta menjawab, baru konfirmasi.
- **TRANSISI:** Sekarang kita paham cara kerja pipeline. Langkah berikutnya: bagaimana AI membantu Data Engineer menulis, mereview, dan mengoptimasi SQL yang dipakai di pipeline tersebut — itu M2.
- **DURASI:** 3 menit

### Slide 37 — References
_References · Opsional · 0 menit_

- **TUJUAN:** Memberikan sumber yang bisa diverifikasi peserta.
- **PENJELASAN:** Semua referensi eksternal sudah diverifikasi tautannya pada 3 Desember 2026. Angka proyek berasal dari folder 15_Execution_Evidence. Tidak perlu dibacakan.
- **TRANSISI:** —
- **DURASI:** 0 menit
