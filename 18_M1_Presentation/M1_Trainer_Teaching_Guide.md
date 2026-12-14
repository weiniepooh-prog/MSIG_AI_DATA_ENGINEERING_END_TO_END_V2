# M1 — Data Engineering Fundamentals · Panduan Mengajar Trainer

Modul: Day 1 · M1 Data Engineering Fundamentals · 09.00–10.30 (90 menit)
Program: Applied AI Enterprise Training Program — AI for Data Engineering · MSIG Life × MAXY Academy
Deck pendamping: `M1_Data_Engineering_Fundamentals_MSIG.pptx` (39 slide, teks slide English; speaker notes Bahasa Indonesia identik dengan bagian per-slide §7) dan `M1_Data_Engineering_Fundamentals_MSIG_ID.pptx` (urutan, layout, dan nomor slide identik; teks slide Bahasa Indonesia; notes sama). Kunci jawaban knowledge check hanya ada di §8 dokumen ini (TRAINER ONLY) — tidak di slide maupun notes. Deck diringkas dari 60 menjadi 39 slide (ADDENDUM 3); materi slide yang dihapus ada di notes sebagai paragraf "MATERI TAMBAHAN" dan di Storyboard (peta kondensasi).

> Semua data, skenario, dan arsitektur adalah SINTETIS untuk training. Jangan menyebutnya sebagai arsitektur atau data produksi MSIG Life.

## 1. Prinsip mengajar

**"Understand the work before introducing the AI."** Untuk setiap konsep gunakan pola: konsep → contoh kecil ilustratif → kode nyata (file + function + baris) → bukti eksekusi → batasan. Satu pesan utama per slide; detail ada di notes.

Urutan wajib untuk topik sulit:
- **Watermark:** full vs incremental (13) → ties (14) → composite di `etl.py` (15) → safety lag + upper bound (16) → late data/overlap/clock skew (17) → `commit_watermark()` + Scenario D (18) → upsert idempoten (19) → reconciliation (20) → demo (21).
- **Streaming:** batch vs streaming (22) → Producer → Kafka → Consumer (23) → peta ke kode (24) → offset commit (25) → bukti crash (26) → outbox (27) → CDC (28–29) → demo (30).
- **Airflow:** masalah orkestrasi (31) → DAG/task/dependency (32) → bukti nyata (33).

## 2. Alur cerita lengkap

1. **Pembuka & masalah bisnis** (slide 1–4): rencana 90 menit, satu klaim di banyak sistem, peran Data Engineering.
2. **Lifecycle & layer** (slide 5–12): lifecycle 10 tahap, source → staging → warehouse, data contract, config + SQLAlchemy, ETL vs ELT, transformasi nyata, IPO satu batch run, star schema & grain.
3. **Full vs incremental + watermark** (slide 13–21).
4. **Batch vs streaming** (slide 22–30).
5. **Orkestrasi** (slide 31–33).
6. **AI dan arsitektur end-to-end** (slide 34–35).
7. **Praktik** (slide 36) → **Knowledge check** (37) → **Takeaways + jembatan ke M2** (38). Referensi (39, opsional).

## 3. Alokasi waktu

Durasi di speaker notes berjumlah tepat **90 menit**.

| Bagian | Slide | Menit |
|---|---|---:|
| Introduction + A | 1–4 | 5 |
| B. Data Pipeline Lifecycle | 5–12 | 15 |
| C. Full/Incremental/Watermark (termasuk demo 3 menit) | 13–21 | 18 |
| D. Batch and Streaming (termasuk demo 2,5 menit) | 22–30 | 17 |
| E. Orchestration Basics | 31–33 | 7 |
| F + G. AI dan arsitektur | 34–35 | 4 |
| G. Praktik terpandu | 36 | 20 |
| H. Knowledge check + takeaways | 37–38 | 4 |
| References | 39 | 0 |
| **Total** | | **90** |

Jika terlambat: demo slide 21 dan 30 boleh dirangkum menjadi satu kalimat karena langkah yang sama dijalankan di praktik (slide 36 langkah 4–5).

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
| Reconciliation | Per tabel per run: published = staged − quarantined − duplicates dan jumlah amount sama; tidak membandingkan dengan jumlah baris source |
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
- Angka streaming berasal dari satu run LOCAL_LOG (2026-12-12): 3,818 event outbox + 65 sintetis = 3,883 baris, p50 ≈ 30 ms, p95 ≈ 59 ms, crash setelah 40 record → restart tanpa kehilangan/duplikat, replay insert 0.
- Reconciliation membuktikan tidak ada baris yang hilang SETELAH extract (staging vs warehouse); `source_count` disimpan tetapi tidak dibandingkan. Clock skew adalah batasan yang terdokumentasi di docstring `etl.py`, bukan masalah yang sudah diselesaikan.
- Parser CDC (`debezium_consumer.py`) hanya diuji pada 6 sampel buatan tangan; konektor Debezium hanya SYNTAX_CHECKED_ONLY.
- Status 'failed' di validation matrix Airflow adalah kegagalan yang memang diuji (expected).

---

## 7. Penjelasan per slide (identik dengan speaker notes)

### Slide 1 — M1 — Data Engineering Fundamentals
_ · Inti · 0,5 menit_

- **TUJUAN:** Membuka sesi dan menegaskan bahwa semua data dan arsitektur adalah simulasi sintetis.
- **PENJELASAN:** Sampaikan bahwa M1 adalah fondasi Day 1. Prinsip utama modul: 'Understand the work before introducing the AI.' Kita akan pahami dulu bagaimana data bergerak dari sistem operasional sampai siap dianalisis, baru kemudian melihat di mana AI memberi nilai. Tegaskan disclaimer: proyek training ini TIDAK merepresentasikan arsitektur, data, atau kebijakan produksi MSIG Life.
- **ISTILAH & PENEKANAN:** Synthetic data, data pipeline, fundamentals.
- **TRANSISI:** Mari lihat apa yang akan kita capai dalam 90 menit.
- **DURASI:** 0,5 menit

### Slide 2 — What we will learn in 90 minutes
_INTRODUCTION · Inti · 1 menit_

- **TUJUAN:** Peserta tahu pertanyaan sentral, tiga topik silabus, alokasi waktu, dan output resmi modul.
- **PEMBUKA:** Pertanyaan sentral M1: bagaimana data operasional menjadi informasi yang reliable, timely, dan analytics-ready?
- **PENJELASAN:** Tiga pilar silabus resmi: data pipeline lifecycle (termasuk full vs incremental dan watermark), batch vs streaming (event, Kafka, offset, outbox, CDC), dan orchestration basics (Airflow, DAG, task, dependency). Setelah fondasi kuat baru dibahas di mana AI membantu Data Engineering. Rencana 90 menit: intro 5, lifecycle & layer 15, watermark 18, streaming & CDC 17, orkestrasi 7, AI + arsitektur 4, praktik 20, wrap-up 4. Output resmi: Pipeline Architecture Overview (worksheet m1_arsitektur.md).
- **PERTANYAAN KE PESERTA:** Siapa yang pernah mendapat laporan dengan angka berbeda dari dua sumber?
- **TRANSISI:** Kita mulai dari masalah bisnis, bukan dari tool.
- **DURASI:** 1 menit

### Slide 3 — The business problem: one claim, many systems
_A. WHY DATA ENGINEERING MATTERS · Inti · 2 menit_

- **TUJUAN:** Membangun rasa 'masalah' sebelum memperkenalkan solusi.
- **PENJELASAN:** Bayangkan perusahaan asuransi jiwa hipotetis. Data nasabah ada di sistem registrasi, polis di policy administration, pembayaran premi dari payment gateway, klaim dari claims intake, keputusan dari tim assessment, dan pembayaran klaim dari settlement. Setiap sistem dibuat untuk operasi harian, bukan untuk analitik. Manajemen ingin tahu approval rate klaim per produk per bulan — jawaban itu butuh data dari banyak sistem sekaligus.
- **CONTOH ASURANSI:** Feed klaim dari pihak ketiga (rumah sakit/TPA) sering mengirim ulang data yang sama — tanpa penanganan, total klaim di dashboard akan menggelembung.
- **ISTILAH & PENEKANAN:** Fragmented data, inconsistent definitions, duplicate, orphan record, privacy risk.
- **MISKONSEPSI UMUM:** 'Data kotor adalah kesalahan sistem sumber yang harus diperbaiki di sana.' Sebagian ya, tetapi pipeline tetap harus defensif karena sumber tidak selalu bisa dikontrol.
- **PERTANYAAN PESERTA:** 'Apakah data di proyek ini disengaja kotor?' — Jawab: ya, masalah kualitas diinjeksi secara terdokumentasi (missing, duplicate, invalid status, orphan, late batch) agar pipeline bisa diuji.
- **TRANSISI:** Siapa yang menjembatani sistem operasional dan kebutuhan bisnis ini? Data Engineering.
- **DURASI:** 2 menit

### Slide 4 — Data Engineering turns raw data into trusted data
_A. WHY DATA ENGINEERING MATTERS · Inti · 1,5 menit_

- **TUJUAN:** Peserta bisa menjelaskan tanggung jawab Data Engineer dalam satu kalimat.
- **PENJELASAN:** Data Engineering adalah disiplin yang membangun dan menjaga jalur data dari sumber sampai konsumen. Hasil akhirnya bukan 'script', tetapi trusted data: data yang lengkap, konsisten, tepat waktu, aman, dan bisa diaudit. Reis & Housley menyebut kerangka ini 'data engineering lifecycle'.
- **CONTOH ASURANSI:** Data Analyst membuat dashboard klaim; Data Scientist membuat model risiko klaim; keduanya bergantung pada fact_claim yang dibangun Data Engineer.
- **ISTILAH & PENEKANAN:** Trusted data, downstream consumer, DataOps.
- **MISKONSEPSI UMUM:** 'Data Engineer = orang yang memindahkan data.' Lebih dari itu: kualitas, keandalan, keamanan, dan aksesibilitas juga tanggung jawabnya.
- **PERTANYAAN PESERTA:** 'Apa bedanya Data Engineer dengan DataOps Engineer?' — Jawab: Data Engineer fokus membangun pipeline; DataOps fokus mengoperasikan dan mengotomatisasi siklus hidup pipeline (monitoring, CI/CD, incident). Di tim kecil sering dijabat orang yang sama.
- **TRANSISI:** Pekerjaan itu mengikuti sebuah lifecycle dari data dibuat sampai dipakai.
- **DURASI:** 1,5 menit

### Slide 5 — The end-to-end data pipeline lifecycle
_B. DATA PIPELINE LIFECYCLE · Inti · 2 menit_

- **TUJUAN:** Peserta bisa menyebutkan tahapan lifecycle dan contohnya di proyek.
- **PENJELASAN:** Jelaskan tahap secara berurutan dengan pola purpose → input → process → output. (1) Generation: transaksi bisnis terjadi, misalnya klaim diajukan. (2) Collection: data dikumpulkan dari aplikasi/feed. (3) Ingestion: data diambil ke platform data — di proyek: task incremental_extract menulis landing Parquet per run. (4) Storage: disimpan di staging (raw_* bertipe TEXT). (5) Transformation: casting tipe, standardisasi, dedup → stg_*. (6) Quality validation: rules + Great Expectations + quality gate; data buruk ke quarantine. (7) Enrichment: menambah informasi, misalnya claim risk category (edukasi). (8) Serving: publish ke warehouse star schema dan data mart. (9) Consumption: dashboard, analyst, model AI. (10) Monitoring & maintenance: metrics, reconciliation, alert.
- **CONTOH ASURANSI:** Klaim CLM-20250101-000001 lahir di claims intake, masuk landing Parquet, jadi baris raw_claims, diketik ulang di stg_claims, lolos quality gate, lalu menjadi satu baris di fact_claim dan terhitung di mart_claims_monthly.
- **ISTILAH & PENEKANAN:** Ingestion, serving, enrichment, governance across the lifecycle.
- **MISKONSEPSI UMUM:** 'Monitoring dikerjakan setelah pipeline jadi.' Sebaiknya didesain sejak awal (di proyek: monitoring schema dibuat bersamaan dengan schema lain).
- **PERTANYAAN PESERTA:** 'Apakah enrichment selalu AI?' — Jawab: tidak. Enrichment bisa lookup sederhana (menambah region dari tabel agent). Di proyek, salah satu enrichment memakai model ML — itu AI-enabled pipeline, dibahas di M5.
- **MATERI TAMBAHAN:** (dari slide 'Pipeline, lifecycle, workflow, task: four different words' yang digabung ke sini) Data lifecycle = perjalanan hidup data dari lahir sampai diarsipkan atau dihapus. Data pipeline = sistem yang memindahkan dan mengubah data sepanjang perjalanan itu. Workflow = urutan langkah beserta aturannya (mana dulu, mana paralel, apa yang terjadi jika gagal). Task = satu unit kerja, misalnya 'extract claims'.
- **MATERI TAMBAHAN:** (dari slide 'Data sources: structured, semi-structured, unstructured' yang digabung ke sini) Structured: skema tetap, baris dan kolom (tabel policy, CSV pembayaran). Semi-structured: ada struktur tapi fleksibel (JSON event klaim, response API, log aplikasi). Unstructured: tidak punya skema tabel (PDF formulir klaim, foto kwitansi rumah sakit, email). Dokumen klaim (PDF/scan) adalah unstructured — mengekstrak informasinya adalah peluang AI (intelligent extraction), tetapi tidak dibangun di proyek ini.
- **TRANSISI:** Di proyek, lifecycle ini diwujudkan dalam tiga layer database.
- **DURASI:** 2 menit

### Slide 6 — Source → staging → warehouse: why three layers
_B. DATA PIPELINE LIFECYCLE · Inti · 3 menit_

- **TUJUAN:** Peserta memahami MENGAPA staging diperlukan, bukan hanya definisinya.
- **PENJELASAN:** Source layer: tempat data operasional lahir. Di proyek, schema 'source' berisi 11 tabel sintetis (customers, policies, beneficiaries, agents, products, premium_schedules, premium_payments, claims, claim_assessments, claim_settlements, claim_investigation_outcomes). Staging: area antara yang aman untuk inspeksi, cleansing, standardisasi, validasi, reprocessing, dan quarantine — tanpa menyentuh sistem sumber dan tanpa mengotori warehouse. Di proyek, staging punya alur: landing Parquet per run → raw_* (semua kolom TEXT, apa adanya) → stg_* (bertipe, bersih) → quarantine untuk baris bermasalah. Warehouse: lingkungan analitik terkurasi — star schema dengan dimensi dan fakta, plus data mart.
- **CONTOH ASURANSI:** Jika feed klaim hari ini rusak, kita bisa memproses ulang dari landing/raw tanpa meminta ulang data ke sistem klaim.
- **ISTILAH & PENEKANAN:** Landing, raw, staging, quarantine, controlled publication.
- **MISKONSEPSI UMUM:** 'Schema terpisah = keamanan terpisah.' Di proyek ditegaskan: pemisahan schema BUKAN security boundary; izin ditegakkan lewat database role least-privilege (msig_source_reader, msig_staging_processor, msig_publisher, dll.).
- **PERTANYAAN PESERTA:** 'Kenapa semua di satu database?' — Jawab: untuk training agar mudah dijalankan. Di enterprise, layer bisa berada di sistem berbeda (OLTP terpisah, data lake, BigQuery). Satu database fisik bukan selalu arsitektur terbaik. Catatan jujur: proyek dieksekusi di PostgreSQL 16 lokal; target Supabase sudah didukung kode tetapi belum dijalankan karena menunggu connection string.
- **MATERI TAMBAHAN:** (dari slide 'Operational vs analytical systems' yang digabung ke sini) OLTP melayani banyak transaksi kecil (buat klaim, update status) dan harus cepat untuk satu record. OLAP melayani query besar yang memindai jutaan baris untuk agregasi (approval rate per bulan per produk). Menjalankan query analitik berat di OLTP bisa memperlambat layanan nasabah. Data warehouse = data terstruktur terkurasi untuk analitik. Data lake = penyimpanan murah untuk data mentah dalam berbagai format. Lakehouse = menggabungkan penyimpanan ala lake dengan fitur pengelolaan tabel ala warehouse. Petugas klaim membuka satu klaim (OLTP). Manajer klaim melihat tren klaim 18 bulan (OLAP).
- **TRANSISI:** Bagaimana pipeline tahu bentuk tabel sumber yang benar? Data contract.
- **DURASI:** 3 menit

### Slide 7 — Data contract: the agreed shape of every source table
_B. DATA PIPELINE LIFECYCLE · Inti · 1,5 menit_

- **TUJUAN:** Peserta tahu apa itu data contract dan di mana pipeline memakainya.
- **PEMBUKA:** Tanya: 'Kalau tim aplikasi klaim mengganti nama kolom claimed_amount, kapan kita tahu?' Data contract membuat jawabannya: di task schema_validation, sebelum data masuk staging.
- **PENJELASAN:** Data contract = deskripsi tabel yang disepakati: kolom, tipe, nullable, primary key, business key, dan label sensitivitas. Di proyek kontrak ini adalah dict Python TABLES di msig_de/contracts.py (single source of truth). Satu kontrak dipakai berkali-kali: DDL source dibuat dari sini, task schema_validation (schema_validation.validate_dataframe) membandingkan file landing dengan kontrak — kolom hilang = CRITICAL dan run berhenti, kolom tambahan = WARNING; transform memakai column_types() untuk casting TEXT → tipe; data dictionary, klasifikasi PII, dan allowlist metadata AI (M2) juga dibaca dari sini.
- **CARA MEMBACA KODE:** Baris 3: pk claim_id dipakai sebagai kolom kedua watermark dan key upsert. Baris 7: updated_at diberi deskripsi 'watermark column' — kontrak juga mendokumentasikan kolom mana yang dipakai incremental.
- **CONTOH:** Dataset V3 sengaja punya schema drift; step03 menolak memuatnya ke V1 (exit code 2, SCHEMA_DRIFT).
- **PERTANYAAN KE PESERTA:** Mengapa kontrak ditulis sekali di kode, bukan disalin di tiap script?
- **MISKONSEPSI UMUM:** 'Data contract = dokumen Word.' Di proyek kontrak bisa dieksekusi: dipakai untuk validasi otomatis.
- **TRANSISI:** Kontrak menentukan bentuk data; config menentukan perilaku pipeline dan hak akses.
- **DURASI:** 1,5 menit

### Slide 8 — Config and SQLAlchemy: YAML settings, role-based access
_B. DATA PIPELINE LIFECYCLE · Inti · 1,5 menit_

- **TUJUAN:** Peserta membedakan configuration, secret, dan koneksi database, serta mengenal SQLAlchemy.
- **PEMBUKA:** 'Di mana angka 5 detik safety lag ditulis?' Bukan di etl.py, tetapi di config.yaml.
- **PENJELASAN:** config.yaml berisi pengaturan non-rahasia: strategi watermark (composite), overlap_minutes (10, hanya untuk strategi overlap), safety_lag_seconds (5). msig_de/config.py memuatnya sekali menjadi dict CFG. Rahasia (password database, API key) hanya ada di .env dan tidak pernah di-log. SQLAlchemy adalah library Python untuk koneksi database: get_engine() membuat Engine (pool koneksi, statement_timeout dari config, hide_parameters agar nilai PII tidak muncul di error). role_session() membuka transaksi lalu SET LOCAL ROLE ke role least-privilege; role berlaku sampai transaksi selesai.
- **CARA MEMBACA KODE:** Baca config dulu: dua baris yang disorot dipakai di slide watermark (strategi dan safety lag). Lalu db.py: role harus ada di ALLOWED_ROLES; .begin() = commit otomatis bila sukses, rollback bila error; SET LOCAL ROLE membuat task hanya punya hak role tersebut.
- **PERTANYAAN KE PESERTA:** Apa risikonya bila safety_lag_seconds ditulis langsung (hardcode) di beberapa file?
- **MISKONSEPSI UMUM:** 'Schema terpisah sudah aman.' Hak akses ditegakkan oleh role (GRANT), bukan oleh nama schema.
- **TRANSISI:** Di mana transformasi dijalankan: sebelum load atau di dalam target? ETL vs ELT.
- **DURASI:** 1,5 menit

### Slide 9 — ETL vs ELT: where does transformation happen?
_B. DATA PIPELINE LIFECYCLE · Inti · 1,5 menit_

- **TUJUAN:** Peserta memahami ETL dan ELT sebagai pilihan desain, bukan tren.
- **PENJELASAN:** ETL: Extract → Transform di mesin pemrosesan (server ETL, Python, Pentaho) → Load ke target yang sudah bersih. ELT: Extract → Load data mentah ke platform target → Transform dengan SQL di dalam target (memanfaatkan mesin database/warehouse). ELT populer karena cloud warehouse kuat dan murah untuk compute, serta data mentah tetap tersedia untuk diproses ulang. ETL tetap relevan ketika data harus dibersihkan atau dimasking SEBELUM masuk ke target (misalnya PII).
- **ISTILAH & PENEKANAN:** Processing engine, pushdown, re-processing.
- **MISKONSEPSI UMUM:** 'ELT selalu lebih modern dan lebih baik.' Tidak ada yang selalu unggul; pertimbangkan lokasi data sensitif, biaya compute, skill tim, dan tool yang ada.
- **PERTANYAAN PESERTA:** 'Pentaho itu ETL atau ELT?' — Jawab: Pentaho bisa keduanya; umumnya dipakai untuk ETL karena transformasi visualnya berjalan di engine Pentaho.
- **TRANSISI:** Seperti apa transformasi itu pada data nyata kita?
- **DURASI:** 1,5 menit

### Slide 10 — Transformation in practice: before and after
_B. DATA PIPELINE LIFECYCLE · Inti · 1,5 menit_

- **TUJUAN:** Mengubah konsep transformasi menjadi contoh yang terlihat.
- **PENJELASAN:** Semua nilai di tabel ini benar-benar ada di dataset sintetis V1. Langkah transformasi: data type conversion (teks ke NUMERIC/DATE), standardisasi (trim dan upper-case), pemetaan sinonim (APPRVD → APPROVED), validasi domain (status harus salah satu dari SUBMITTED, UNDER_ASSESSMENT, APPROVED, REJECTED, SETTLED), penanganan missing value (claim_type kosong dicatat sebagai WARNING dan dipublikasikan sebagai UNKNOWN), deduplikasi (claim_number yang dikirim ulang dibuang oleh rule CLM_DUPLICATE_CLAIM_NUMBER).
- **CONTOH ASURANSI:** 'pending' huruf kecil diubah menjadi 'PENDING', tetapi PENDING tidak ada di domain status → dikarantina, bukan ditebak. Pipeline tidak boleh mengarang makna bisnis.
- **ISTILAH & PENEKANAN:** Standardization, domain validation, quarantine, deduplication.
- **MISKONSEPSI UMUM:** 'Data buruk langsung dihapus.' Tidak — dikarantina agar bisa diinvestigasi dan diproses ulang, serta dihitung dalam rekonsiliasi.
- **PERTANYAAN PESERTA:** 'Siapa yang memutuskan APPRVD = APPROVED?' — Jawab: harus disepakati dengan pemilik data bisnis dan didokumentasikan (business definitions). Di proyek, pemetaannya eksplisit di kode.
- **TRANSISI:** Sekarang lihat satu batch run utuh: file dan function mana yang bekerja di tiap tahap.
- **DURASI:** 1,5 menit

### Slide 11 — One batch run: input → process → output, file by file
_B. DATA PIPELINE LIFECYCLE · Inti · 2 menit_

- **TUJUAN:** Peserta bisa menunjuk file dan function yang bertanggung jawab di setiap tahap batch run.
- **PEMBUKA:** 'Kalau angka di warehouse salah, file mana yang Anda buka pertama?' Diagram ini adalah peta jawabannya.
- **PENJELASAN:** Baris 1: extract() membaca source.* dengan watermark dan menulis landing Parquet per run (13_Infrastructure/runtime/runs/<run_id>/landing), load_raw() memuatnya ke staging.raw_* (semua TEXT). Baris 2: transform() melakukan casting, cleansing, dedup PK ke staging.stg_*, quality gate memutuskan PASS/FAIL (M3), publish() melakukan upsert ke warehouse dalam satu transaksi. Baris 3: reconcile() mencocokkan staging vs warehouse dan menulis monitoring.reconciliation, lalu commit_watermark() memindahkan watermark usulan ke monitoring.watermarks. config.yaml memberi parameter (strategi watermark, safety lag). Yang menjalankan: CLI step04/step05 atau Airflow DAG; keduanya memanggil function yang sama di msig_de/pipeline.py.
- **CONTOH:** Di Streamlit → D. End-to-End Pipeline Execution → Step 5–13 per Run ID, setiap kotak ini terlihat per run.
- **PERTANYAAN KE PESERTA:** Tahap mana yang menyimpan data 'apa adanya' sehingga bisa diproses ulang tanpa meminta ulang ke sumber?
- **MISKONSEPSI UMUM:** 'Airflow memindahkan data.' Airflow hanya memanggil task; data dipindahkan oleh function Python/SQL.
- **TRANSISI:** Data bersih dimodelkan menjadi star schema. Apa arti satu baris fakta?
- **DURASI:** 2 menit

### Slide 12 — Star schema, grain and data marts
_B. DATA PIPELINE LIFECYCLE · Inti · 2 menit_

- **TUJUAN:** Peserta mengerti fakta, dimensi, dan pentingnya grain.
- **PENJELASAN:** Fact table menyimpan peristiwa/ukuran bisnis yang bisa dijumlahkan (claimed_amount, settled_amount). Dimension table menyimpan konteks deskriptif (produk, nasabah, agen, tanggal). Grain = arti dari SATU baris fakta. Kimball menekankan 'declare the grain' sebelum memilih dimensi. Di proyek: fact_claim = satu klaim unik; fact_premium_payment = satu transaksi pembayaran; fact_premium_schedule = satu cicilan jatuh tempo (agar bisa menghitung yang TIDAK dibayar). Data mart = tabel agregat untuk kebutuhan tertentu, misalnya mart_claims_monthly dengan grain year_month × product_code × region.
- **CONTOH ASURANSI:** Satu klaim punya assessment dan settlement; jika di-join sembarangan ke pembayaran premi, jumlah klaim bisa terhitung berkali-kali.
- **ISTILAH & PENEKANAN:** Fact, dimension, grain, surrogate key, data mart, double counting.
- **MISKONSEPSI UMUM:** 'Mart cukup dibuat dengan join semua tabel.' Justru sumber double counting.
- **PERTANYAAN PESERTA:** 'Kenapa dimensi pakai SCD Type 1?' — Jawab: untuk training, histori perubahan atribut dimensi tidak disimpan (overwrite). Di produksi, atribut tertentu mungkin butuh SCD Type 2.
- **TRANSISI:** Berapa banyak data yang diproses setiap run? Full vs incremental.
- **DURASI:** 2 menit

### Slide 13 — Full load vs incremental load
_C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · Inti · 1,5 menit_

- **TUJUAN:** Peserta paham trade-off full vs incremental.
- **PENJELASAN:** Full load: baca semua data setiap kali. Sederhana, mudah dipulihkan, tetapi mahal untuk volume besar dan membebani sistem sumber. Incremental: hanya baca data baru atau berubah sejak proses terakhir yang sukses. Efisien, tetapi butuh mekanisme pencatat posisi (watermark) dan lebih rumit secara correctness.
- **CONTOH ASURANSI:** Rekonsiliasi premi harian cukup memproses pembayaran hari ini, bukan seluruh histori 18 bulan.
- **ISTILAH & PENEKANAN:** Full load, incremental load, change detection, source workload.
- **MISKONSEPSI UMUM:** 'Full load sudah usang.' Tidak — full load tetap dipakai untuk load awal, tabel kecil (products: 12 baris), atau pemulihan.
- **SUMBER ANGKA:** full load run full_20261202T064024_9fbede dan incremental run inc_20261202T064050_d2dacd (rerun inc_20261202T064052_8b9daa). Database Anda bisa menunjukkan angka lain bila sudah menjalankan simulasi tambahan — itu normal.
- **TRANSISI:** Incremental butuh watermark. Jebakan pertama: timestamp yang sama (ties).
- **DURASI:** 1,5 menit

### Slide 14 — Ties: a timestamp-only watermark silently loses rows
_C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · Inti · 2 menit_

- **TUJUAN:** Peserta melihat dengan contoh kecil mengapa timestamp saja tidak cukup.
- **PEMBUKA:** Tunjuk kolom keempat: dua baris hilang, dan tidak ada error sama sekali. Itulah yang membuatnya berbahaya.
- **PENJELASAN:** Lima klaim punya updated_at yang sama. Run 1 berhenti setelah klaim 102 (misalnya karena 103–104 baru commit sesaat kemudian, atau batch dibaca per halaman). Query timestamp-only 'updated_at > 10:00:00' melewati semua baris 10:00:00 — 103 dan 104 hilang selamanya. Mengganti ke '>=' membaca ulang 101–102 (duplikat). Composite watermark menyimpan pasangan (updated_at, pk): baris dengan timestamp sama tetapi pk lebih besar tetap terambil, yang sudah diambil tidak terambil lagi. PostgreSQL mendukung row-value comparison: (a, b) > (x, y) artinya a > x, atau a = x dan b > y.
- **CONTOH:** Batch job malam di sistem klaim sering meng-update ratusan baris pada detik yang sama.
- **PERTANYAAN KE PESERTA:** Mengapa '>=' juga salah, walaupun tidak ada baris yang hilang?
- **MISKONSEPSI UMUM:** 'Ties jarang terjadi, abaikan saja.' Slide berikut menunjukkan ties nyata di data proyek.
- **MATERI TAMBAHAN:** (dari slide 'Watermark: remember where the last good run stopped' yang digabung ke sini) Tabel ilustratif: run 1 membaca klaim 101–103; baris terakhir (103, 09:59:30) menjadi watermark. Run 2 hanya meminta baris setelah 09:59:30, sehingga hanya 104 dan 105 diproses. Di proyek watermark disimpan per tabel di monitoring.watermarks sebagai pasangan (last_updated_at, last_pk). Query naif di kanan bawah memakai timestamp saja — itulah yang akan kita perbaiki. Angka nyata dari proyek ada di slide berikutnya; slide ini sengaja memakai data kecil buatan.
- **TRANSISI:** Bagaimana etl.py menuliskannya, dan seberapa sering ties terjadi di data kita?
- **DURASI:** 2 menit

### Slide 15 — Composite watermark in etl.py: (updated_at, pk)
_C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · Inti · 2 menit_

- **TUJUAN:** Peserta bisa membaca implementasi composite watermark di extract() dan menghubungkannya dengan latihan M1.4.
- **PEMBUKA:** Ini kode yang benar-benar berjalan setiap incremental run. Kita baca dari atas ke bawah.
- **PENJELASAN:** extract() dipanggil task incremental_extract (msig_de/pipeline.py) dengan role msig_staging_processor. Untuk setiap tabel di config pipeline.incremental_tables: ambil watermark COMMITTED; bila mode FULL atau belum ada watermark → baca semua s.d. :upper; bila strategi overlap → baca ulang jendela (dibahas nanti); default composite → (updated_at, pk) > (:wm_ts, :wm_pk) AND updated_at <= :upper. Hasil diurutkan (updated_at, pk), ditulis ke landing Parquet sebagai teks, dan baris terakhir diusulkan sebagai watermark baru di monitoring.watermark_pending — BELUM di-commit.
- **CARA MEMBACA KODE:** Baris 7 (sorot): kondisi composite + batas atas dalam satu WHERE. Baris 8: ORDER BY kolom yang sama dengan watermark — tanpa ini 'baris terakhir' tidak bermakna. Baris 11: pasangan baru (new_ts, new_pk). Baris 8 aslinya lebih panjang (conn, params=params) dan dipotong dengan '...'.
- **CONTOH:** Bukti read-only 13 Desember 2026 (SELECT updated_at, count(*) FROM source.claims GROUP BY 1 HAVING count(*) > 1): 152 nilai updated_at dipakai bersama oleh 310 klaim; kelompok terbesar 8 klaim pada 2026-06-30 16:59:00 UTC (23:59 WIB). cek.py M1 sengaja memilih watermark di tengah kelompok ties seperti ini untuk menguji query latihan M1.4.
- **PERTANYAAN KE PESERTA:** Kalau ORDER BY hanya updated_at, mengapa watermark baru bisa salah?
- **MISKONSEPSI UMUM:** 'Composite watermark menyelesaikan semua masalah incremental.' Ia hanya menyelesaikan ties; late commit dan clock skew butuh kontrol lain.
- **TRANSISI:** Apa arti :upper? Itu batas atas dengan safety lag.
- **DURASI:** 2 menit

### Slide 16 — Safety lag: stop a few seconds before now()
_C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · Inti · 2 menit_

- **TUJUAN:** Peserta memahami mengapa extract berhenti beberapa detik sebelum 'sekarang' dan apa batasnya.
- **PEMBUKA:** Bayangkan transaksi yang sudah menulis updated_at = 10:00:06 tetapi belum commit saat kita membaca. Kita tidak melihatnya — kalau watermark melompat melewatinya, baris itu hilang.
- **PENJELASAN:** Timeline ilustratif: run mulai saat now() database = 10:00:08. upper = now() − 5 detik = 10:00:03. Baris di (W0, upper] diambil (hijau). Baris yang berubah dalam 5 detik terakhir (kuning) ditunda ke run berikutnya — tidak hilang, karena updated_at-nya lebih besar dari watermark baru. Transaksi pendek yang commit dalam 5 detik sudah terlihat saat batas atas tercapai. Batasnya: transaksi yang commit jauh lebih lambat dari 5 detik dengan updated_at lama tetap bisa tertinggal di belakang watermark (late-arriving data).
- **CONTOH:** Feed rumah sakit mengirim batch yang tertunda 48 jam dengan updated_at asli — safety lag 5 detik tidak menolong; perlu overlap re-read atau CDC.
- **PERTANYAAN KE PESERTA:** Kalau safety lag dinaikkan menjadi 1 jam, apa untung dan ruginya?
- **MISKONSEPSI UMUM:** 'Safety lag = jaminan tidak ada data terlambat.' Hanya mengurangi risiko untuk transaksi pendek.
- **MATERI TAMBAHAN:** (dari slide 'Upper bound in code: one database clock, one config value' yang digabung ke sini) upper dihitung sekali per run di dalam transaksi role_session('msig_staging_processor'). now() berasal dari database (di PostgreSQL now() = waktu mulai transaksi), jadi semua tabel dibatasi titik waktu yang sama → snapshot konsisten antar tabel. safety_lag_seconds = 5 dibaca dari config. upper dipakai di WHERE setiap tabel dan disimpan di kolom upper_bound tabel monitoring.watermark_pending untuk audit. Baris yang lebih baru dari upper diambil run berikutnya. Batas: safety lag tidak menjamin semua late-arriving data tertangkap. Baris 1: transaksi + role. Baris 2: SQL now() − interval. Baris 3: nilai lag dari CFG (config.yaml) sebagai bind parameter :s — bukan string yang digabung. Di Streamlit → D. End-to-End Pipeline Execution → Step 5–13 per Run ID, buka langkah incremental_extract untuk melihat upper_bound dan rows_extracted per tabel.
- **TRANSISI:** Safety lag tidak menangkap semua data terlambat. Apa pilihan lainnya?
- **DURASI:** 2 menit

### Slide 17 — Late data, overlap re-read and clock skew
_C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · Inti · 1,5 menit_

- **TUJUAN:** Peserta mengenal tiga sumber kehilangan data yang tidak diselesaikan composite watermark, dan pilihan mitigasinya.
- **PEMBUKA:** Docstring etl.py sendiri mencatat tiga failure mode: ties, late commits, clock skew. Ties sudah selesai; sekarang dua sisanya.
- **PENJELASAN:** Late-arriving data: baris dengan updated_at lebih tua dari watermark (transaksi panjang, feed tertunda) tidak akan pernah terbaca oleh (updated_at, pk) > watermark. Overlap re-read: strategi alternatif di kode (config pipeline.watermark_strategy: overlap) membaca ulang jendela updated_at > :wm_ts − overlap_minutes (10 menit). Baris yang terbaca ulang tidak menimbulkan dobel karena transform menyisakan versi terakhir per PK dan publish memakai upsert idempoten — biayanya membaca ulang setiap run. Default proyek tetap composite. Clock skew: bila beberapa server aplikasi menulis updated_at dengan jam berbeda beberapa detik, server berjam cepat bisa mendorong watermark melewati baris dari server berjam lambat. Proyek tidak menyelesaikan clock skew secara penuh (dicatat sebagai keterbatasan di docstring etl.py); mitigasi umum: timestamp dibuat database (satu jam), overlap window, atau CDC yang membaca urutan WAL.
- **CONTOH:** Feed klaim dari TPA tertunda 48 jam → overlap 10 menit pun tidak cukup; pilih CDC atau rekonsiliasi terhadap sumber per periode.
- **PERTANYAAN KE PESERTA:** Untuk feed yang sering terlambat beberapa menit, strategi mana yang Anda pilih dan mengapa?
- **MISKONSEPSI UMUM:** 'Rekonsiliasi akan menangkap baris yang terlewat saat extract.' Rekonsiliasi di proyek membandingkan staging vs warehouse, bukan sumber vs warehouse (lihat slide rekonsiliasi).
- **TRANSISI:** Kapan watermark baru boleh disimpan? Hanya setelah sukses.
- **DURASI:** 1,5 menit

### Slide 18 — commit_watermark(): no success, no new watermark
_C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · Inti · 2 menit_

- **TUJUAN:** Peserta melihat bahwa aturan 'commit hanya setelah sukses' ditegakkan oleh kode, bukan oleh disiplin operator.
- **PEMBUKA:** 'Siapa yang menjamin watermark tidak maju setelah publish gagal?' Bukan Airflow — function ini sendiri.
- **PENJELASAN:** commit_watermark() menghitung di monitoring.task_runs apakah warehouse_publish DAN reconciliation berstatus SUCCESS untuk run ini. Bila tidak dua-duanya → RuntimeError, watermark tetap. Bila lolos, watermark usulan dari monitoring.watermark_pending di-upsert ke monitoring.watermarks, dengan syarat pasangan baru tidak lebih kecil dari yang lama (watermark tidak pernah mundur). Task commit_watermark juga ada di daftar NO_RETRY. Scenario D membuktikannya: publish dipaksa gagal → run FAILED → watermark klaim tetap 2026-07-29 19:51:38+07 → safe rerun SUCCESS → watermark maju ke 2026-07-30 19:54:16+07.
- **CARA MEMBACA KODE:** Baris 1–4: query guard (SQL dibungkus ulang agar muat; isinya sama). Baris 5–6: tolak bila hasil ≠ 2. Baris 7: komentar ringkasan INSERT … SELECT (dihilangkan). Baris 8–9: syarat ON CONFLICT — row-value comparison lagi, kali ini untuk mencegah mundur.
- **PERTANYAAN KE PESERTA:** Mengapa guard memeriksa reconciliation juga, bukan hanya warehouse_publish?
- **MISKONSEPSI UMUM:** 'Kalau run gagal, kita perlu menghapus data setengah jadi.' Publish berjalan dalam satu transaksi; data parsial tidak pernah terlihat, dan rerun cukup mengulang dari watermark lama.
- **MATERI TAMBAHAN:** (dari slide 'Commit rule: the watermark moves only after success' yang digabung ke sini) Watermark = checkpoint yang mencatat sampai mana data sudah diproses DENGAN SUKSES. Di proyek disimpan di monitoring.watermarks per tabel sebagai pasangan (last_updated_at, last_pk). Saat extract, pipeline mengambil baris dengan (updated_at, pk) > (last_ts, last_pk) dan updated_at <= batas atas (now() − 5 detik, agar transaksi yang belum commit tidak terlewat). Watermark baru hanya DIUSULKAN (monitoring.watermark_pending). Baru setelah warehouse_publish dan reconciliation sukses, commit_watermark memindahkannya ke tabel resmi. Fungsi commit bahkan menolak jika dua task itu belum sukses. Jika watermark maju padahal publish gagal, 40-an klaim hari itu tidak akan pernah diambil lagi — laporan klaim bulanan kurang tanpa ada yang sadar.
- **TRANSISI:** Kalau run diulang setelah gagal, bagaimana warehouse tidak dobel? Upsert idempoten.
- **DURASI:** 2 menit

### Slide 19 — Upsert: insert new, update newer, ignore older
_C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · Inti · 2 menit_

- **TUJUAN:** Peserta bisa membaca upsert yang membuat publish idempoten dan melihat buktinya.
- **PEMBUKA:** Ingat tabel klaim 501 tadi. Ini SQL yang mewujudkan kolom kanan.
- **PENJELASAN:** warehouse.publish() menjalankan daftar UPSERTS dalam satu transaksi dengan role msig_publisher. Untuk fact_claim: ambil baris stg_claims milik run ini yang VALID/WARNING dan bukan duplikat; bila claim_id sudah ada → UPDATE, tetapi hanya bila source_updated_at baru ≥ yang lama (versi lama yang terlambat tidak menimpa). Tiga lapis idempotency lain: load_raw dan transform menghapus dulu baris _run_id yang sama lalu menulis ulang; transform menyisakan versi terakhir per PK dalam batch; publish atomik. Evidence incremental run inc_20261202T064050_d2dacd: 75 baris klaim diekstrak (35 klaim baru + 40 update), 1 dikarantina, 74 dipublikasikan; fact_claim 16.666 → 16.701 (+35 = hanya klaim baru). Rerun inc_20261202T064052_8b9daa: 0 baris diekstrak, fact_claim tetap 16.701, total amount sama (idempotent: true).
- **CARA MEMBACA KODE:** Baris 4: hanya baris lolos kualitas yang dipublikasikan. Baris 5 (sorot): ON CONFLICT pada grain key. Baris 6 (sorot): guard versi — inilah yang membuat urutan kedatangan tidak penting.
- **CONTOH:** Streamlit → D. End-to-End Pipeline Execution → Pipeline & Rekonsiliasi memperlihatkan run dan jumlah baris per run.
- **PERTANYAAN KE PESERTA:** Mengapa 40 update klaim tidak menambah jumlah baris fact_claim?
- **MISKONSEPSI UMUM:** 'Dedup cukup di warehouse.' Dedup terjadi di beberapa lapis: transform (per PK), DQ rule duplikat (claim_number), dan upsert.
- **MATERI TAMBAHAN:** (dari slide 'Idempotency: running twice must give the same warehouse' yang digabung ke sini) Idempotent = dijalankan berulang menghasilkan state akhir yang sama. Contoh ilustratif: INSERT biasa menambah baris setiap kali (dobel). UPSERT pada claim_id menyisipkan bila belum ada, memperbarui bila sudah ada — dan guard versi (source_updated_at) menolak salinan lama yang datang terlambat sehingga status APPROVED tidak tertimpa SUBMITTED. Grain fact_claim = satu baris per klaim; karena itu update status tidak menambah baris. Ini juga yang membuat strategi overlap aman: baris yang dibaca ulang hanya di-upsert ulang.
- **TRANSISI:** Bagaimana kita membuktikan tidak ada baris hasil extract yang hilang? Rekonsiliasi.
- **DURASI:** 2 menit

### Slide 20 — Reconciliation: every extracted row is accounted for
_C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · Inti · 2 menit_

- **TUJUAN:** Peserta bisa membaca tabel rekonsiliasi, tahu formulanya dari kode, dan tahu batasnya.
- **PEMBUKA:** Status SUCCESS hanya berarti tidak ada error. Rekonsiliasi menjawab: ke mana perginya setiap baris?
- **PENJELASAN:** warehouse.reconcile() berjalan untuk 4 tabel (customers, policies, premium_payments, claims). Per tabel: staged = jumlah baris stg_* run ini; extracted_count = distinct PK di raw_* (harus sama dengan staged); expected = staged − quarantined − duplicates; published = baris warehouse dengan loaded_run_id = run ini. PASS bila difference = 0, raw = staged, dan total amount staged valid = amount warehouse (selisih < 0,01). Hasil ditulis ke monitoring.reconciliation; ada FAIL → RuntimeError → commit_watermark tidak berjalan. Angka nyata full load run full_20261202T064024_9fbede: claims 17.191 = 16.666 published + 374 quarantined + 151 duplicates. Quarantined = gagal rule ERROR/CRITICAL (staging.quarantine); duplicates = ditandai rule dedup, misalnya claim_number yang dikirim dua kali. Batas penting: source_count disimpan untuk audit tetapi tidak dibandingkan, jadi rekonsiliasi membuktikan tidak ada yang hilang SETELAH extract; kelengkapan extract dijaga oleh watermark (dan idealnya rekonsiliasi terhadap sumber per periode).
- **CONTOH:** Incremental run inc_20261202T064050_d2dacd: claims 75 = 74 + 1 + 0, PASS. Database Anda (run lebih baru) bisa menunjukkan angka lain — bacalah dengan formula yang sama.
- **PERTANYAAN KE PESERTA:** Kalau difference = 0 tetapi amount berbeda, apa kemungkinan penyebabnya?
- **MISKONSEPSI UMUM:** 'Rekonsiliasi PASS = tidak ada data sumber yang terlewat.' Tidak — lihat kotak merah.
- **MATERI TAMBAHAN:** (dari slide 'Incremental pitfalls and the control for each (recap)' yang digabung ke sini) Ties → composite watermark (default). Late commit pendek → batas atas now() − 5 detik (mitigasi, bukan jaminan). Data lebih tua dari watermark → overlap re-read (opsional di config) atau CDC (kode ada, tidak dieksekusi karena Docker tidak tersedia). Clock skew → tidak diselesaikan penuh; keterbatasan yang didokumentasikan. Rerun/redelivery → upsert idempoten + dedup, terbukti rerun 0 baris. Batch gagal → commit setelah publish + reconcile, terbukti Scenario D. Catatan istilah: watermark di stream processing (event-time watermark, Dataflow/Flink) adalah konsep berbeda.
- **TRANSISI:** Mari lihat semua ini berjalan dalam demo incremental.
- **DURASI:** 2 menit

### Slide 21 — Demo: incremental run, rerun and watermark commit
_C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · Inti · 3 menit_

- **TUJUAN:** Mendemonstrasikan incremental, idempotency, dan commit watermark secara langsung.
- **PEMBUKA:** Kita buktikan tiga klaim dari section C dengan satu perintah.
- **PENJELASAN:** Langkah 1–2: tunjukkan docstring step05 dan baris composite/upper di etl.py. Langkah 3: jalankan dari root repo. PERHATIAN: --simulate 1 menulis 1 hari bisnis ke schema source dan memajukan source.simulation_clock (tidak bisa di-undo tanpa mengulang M1.1) — lakukan sekali sebagai demo trainer. Langkah 4: baca JSON — simulated (klaim baru, update, pembayaran), before/after fact_claim_rows, rerun_extracted harus 0, idempotent true, watermarks_after berisi committed_run_id rerun. Langkah 5: query monitoring.watermarks dan jalankan cek.py M1 (baris 'Incremental load SUCCESS', 'Rerun idempoten', 'Watermark ter-commit'). Langkah 6: Streamlit → D. End-to-End Pipeline Execution → Pipeline & Rekonsiliasi untuk tabel rekonsiliasi dan watermark. Langkah 7: lanjut ke latihan M1.4.
- **CONTOH:** Expected output (contoh dari evidence 2 Des 2026, angka Anda berbeda): before 16.666 → after 16.701 → after_rerun 16.701; rerun_extracted 0; idempotent true.
- **PERTANYAAN KE PESERTA:** Sebelum menekan Enter: tebak, berapa baris yang diekstrak oleh rerun?
- **MISKONSEPSI UMUM:** 'Angka harus sama dengan slide.' Angka bergantung pada jam simulasi database Anda; yang harus sama adalah polanya (rerun 0, idempotent true, rekonsiliasi PASS).
- **MATERI TAMBAHAN:** (dari slide 'Where does it run? A .py file is not always a CLI' yang digabung ke sini) TERMINAL / CLI: program sekali jalan (step04, step05, run_streaming_demo.py, cek.py) dari root repo dengan venv aktif (atau .venv/bin/python). VS CODE: membaca kode inti (msig_de/etl.py — referensi, jangan diedit) dan mengedit file latihan. DATABASE CLIENT: query read-only (psql, DBeaver, atau Streamlit DB Explorer). STREAMLIT UI: aplikasi Python yang menghasilkan GUI web; berjalan sebagai persistent service di 127.0.0.1:8501 (make app). AIRFLOW UI: scheduler adalah persistent service; DAG adalah scheduled task yang memanggil function pipeline yang sama. msig_de/etl.py tidak pernah dijalankan langsung — ia library yang dipanggil oleh step05, Airflow, dan Streamlit Execution Control.
- **LANGKAH LANJUTAN:** Setelah demo, peserta mengerjakan Latihan M1.4 di 17_Praktikum/M1_Fundamentals/latihan/m1_watermark.py (dicek dengan python 17_Praktikum/cek.py M1).
- **TRANSISI:** Section D: kapan data harus diproses — batch atau streaming?
- **DURASI:** 3 menit

### Slide 22 — Batch vs streaming: two processing models
_D. BATCH AND STREAMING · Inti · 2 menit_

- **TUJUAN:** Peserta melihat batch dan streaming sebagai model pemrosesan, bukan nama tool.
- **PENJELASAN:** Batch: data dikumpulkan dulu, lalu diproses pada jadwal tertentu sebagai dataset terbatas (bounded) — misalnya semua klaim hari kemarin diproses jam 01.00. Streaming: data diproses terus-menerus begitu event datang (unbounded), latensi detik atau milidetik.
- **CONTOH ASURANSI:** Batch: laporan klaim harian, rekonsiliasi premi harian, performa polis bulanan. Streaming: monitoring klaim near-real-time, monitoring transaksi, sinyal risiko fraud, dashboard operasional.
- **ISTILAH & PENEKANAN:** Bounded vs unbounded, latency, freshness, micro-batch.
- **MISKONSEPSI UMUM:** 'Real-time selalu lebih baik.' Untuk laporan bulanan ke manajemen, real-time tidak menambah nilai tetapi menambah biaya dan kompleksitas.
- **MATERI TAMBAHAN:** (dari slide 'Choose by business need, not by fashion' yang digabung ke sini) Batch: trigger jadwal, latensi menit–jam, kompleksitas rendah, recovery dengan rerun. Streaming: trigger event, latensi milidetik–detik, kompleksitas tinggi (broker, offset, schema evolution), recovery dengan replay dari offset. CDC: menangkap semua commit termasuk DELETE dari log database, latensi detik, butuh konfigurasi database khusus. Fraud signal pada klaim baru mungkin butuh menit; laporan kinerja produk cukup harian.
- **TRANSISI:** Streaming butuh broker. Mari kenali Producer → Kafka → Consumer.
- **DURASI:** 2 menit

### Slide 23 — Producer → Kafka → Consumer
_D. BATCH AND STREAMING · Inti · 2,5 menit_

- **TUJUAN:** Peserta bisa menjelaskan apa yang diterima, disimpan, dan dibaca Kafka.
- **PENJELASAN:** Urutan: Producer → Kafka → Consumer. Producer = aplikasi/connector yang menulis event. Kafka = platform event streaming yang menerima, menyimpan secara durable, dan menyediakan event. Topic = 'folder' bernama untuk event sejenis (di proyek: insurance.claims.events, 3 partition). Partition = topic dipecah agar bisa diproses paralel; event dengan key yang sama masuk partition yang sama sehingga urutannya terjaga per key. Offset = nomor urut event di dalam partition — seperti nomor halaman. Consumer group = sekelompok consumer yang berbagi pekerjaan membaca satu topic. Retention = berapa lama event disimpan; event TIDAK dihapus setelah dibaca, sehingga bisa di-replay dari offset tertentu.
- **CONTOH ASURANSI:** Event perubahan status klaim dibaca oleh consumer dashboard operasional dan sekaligus oleh consumer yang menulis ke staging.
- **ISTILAH & PENEKANAN:** Topic, partition, offset, consumer group, retention, replay, ordering per partition.
- **MISKONSEPSI UMUM:** 'Kafka adalah database' atau 'Kafka membersihkan data.' Kafka menyimpan dan mendistribusikan event; cleansing, transformasi, dan update ke database target dikerjakan consumer atau stream processor.
- **PERTANYAAN PESERTA:** 'Apakah Kafka dijalankan di proyek?' — Jawab: kode Kafka mode ada tetapi belum dieksekusi karena Docker tidak terpasang. Yang dijalankan adalah LOCAL_LOG: pengganti lokal berbasis file dengan topic/partition/offset untuk mendemokan konsepnya.
- **MATERI TAMBAHAN:** (dari slide 'Database state vs event' yang digabung ke sini) Urutan penjelasan: transaksi → event. Database state = kondisi saat ini (stok = 99). Event = catatan bahwa sesuatu terjadi (stok berubah dari 100 menjadi 99 karena penjualan, jam 10.15). State hanya menyimpan hasil akhir; event menyimpan perubahan dan konteksnya. Business event dibuat aplikasi dengan makna bisnis ('ClaimApproved'). Database change event dibuat dari log database ('UPDATE baris claims id 18002'). Event bisa membawa datanya sendiri (payload) sehingga consumer tidak perlu query balik ke database.
- **TRANSISI:** Sekarang petakan peran ini ke file nyata di proyek.
- **DURASI:** 2,5 menit

### Slide 24 — Producer → Broker → Consumer → Destination in our code
_D. BATCH AND STREAMING · Inti · 1,5 menit_

- **TUJUAN:** Peserta bisa memetakan Producer, Broker, Consumer, dan Destination ke file nyata dan tahu siapa memproses event.
- **PEMBUKA:** Empat kata yang sering dipakai tanpa definisi. Kita beri setiap kata satu file.
- **PENJELASAN:** Producer (producer.py, send/relay_outbox): menulis event ke broker dengan key = aggregate_id — key yang sama selalu masuk partition yang sama (zlib.crc32(key) % 3 di local_log.py), sehingga urutan per klaim terjaga. Broker: di demo LocalLog (local_log.py) — pengganti lokal Kafka berbasis file JSONL per partition, offset = nomor baris; Kafka asli ada di kafka_client.py tetapi tidak dijalankan (tidak ada Docker). Broker hanya menyimpan dan menyediakan event; ia tidak memproses. Consumer (consumer.py, LocalConsumer.poll): membaca mulai offset yang sudah di-commit, memvalidasi event (event_contract.py), menulis ke destination, lalu commit offset. Destination: staging.stream_claim_events (PK event_id). Offset per consumer group disimpan di staging.stream_consumer_offsets; record invalid ke file DLQ.
- **CONTOH:** Yang memproses event adalah consumer, bukan broker.
- **PERTANYAAN KE PESERTA:** Kalau dua consumer group membaca topic yang sama, apakah mereka saling mengganggu offset?
- **MISKONSEPSI UMUM:** 'Broker membersihkan atau mengubah data.' Tidak — itu pekerjaan consumer atau stream processor.
- **TRANSISI:** Kapan consumer menyimpan offset? Urutan ini menentukan hilang atau dobel.
- **DURASI:** 1,5 menit

### Slide 25 — Consumer offset: commit after writing, not before
_D. BATCH AND STREAMING · Inti · 1,5 menit_

- **TUJUAN:** Peserta memahami consumer offset dan mengapa urutan write → commit menentukan loss vs duplicate.
- **PEMBUKA:** Offset = nomor halaman terakhir yang sudah Anda baca dan catat. Kapan Anda menulis nomor itu di buku catatan: sebelum atau sesudah menyalin isinya?
- **PENJELASAN:** Consumer offset = posisi berikutnya yang akan dibaca consumer group di setiap partition. Bila offset di-commit SEBELUM data ditulis lalu crash, event yang belum ditulis tidak akan dibaca lagi → hilang (at-most-once). Kode proyek commit SETELAH semua record partition ditulis (consumer.py baris 135): crash di antaranya membuat event dikirim ulang (at-least-once), dan INSERT … ON CONFLICT (event_id) DO NOTHING membuang duplikatnya — hasil efektif sekali. Mode Kafka (kafka_client.py) sama: enable.auto.commit = False dan c.commit(asynchronous=False) setelah handle_batch menulis ke PostgreSQL; producer Kafka dikonfigurasi idempotent (enable.idempotence, acks=all).
- **CARA MEMBACA KODE:** Baris 2: sink idempoten. Baris 4–5: rowcount 0 berarti event sudah ada → dihitung duplicates_skipped. Baris 8: commit offset berikutnya = offset terakhir + 1, setelah loop write selesai.
- **PERTANYAAN KE PESERTA:** Mengapa at-least-once + sink idempoten lebih mudah dicapai daripada exactly-once murni?
- **MISKONSEPSI UMUM:** 'Event dihapus dari broker setelah dibaca.' Tidak — offset hanya posisi; event tetap ada sesuai retention, sehingga replay mungkin.
- **TRANSISI:** Apakah benar tidak hilang dan tidak dobel? Lihat bukti crash test.
- **DURASI:** 1,5 menit

### Slide 26 — Crash test: no loss, no duplicates (local log)
_D. BATCH AND STREAMING · Inti · 1,5 menit_

- **TUJUAN:** Peserta membaca bukti nyata bahwa commit-after-write + sink idempoten bekerja.
- **PEMBUKA:** Ini bukan simulasi di slide — angka dari run_streaming_demo.py yang dieksekusi 12 Desember 2026.
- **PENJELASAN:** Producer menulis 3.818 event dari outbox + 60 event v1 + 5 event v2 = 3.883 event valid unik, ditambah 1 event invalid, 1 record poison (bukan JSON), dan 3 duplikat retry producer. Consumer di-crash setelah 40 record: 40 baris sudah di tabel, offset belum di-commit (0/0/0). Restart: membaca 3.888 record dari awal, 3.843 baru disisipkan, 43 duplikat dibuang (40 redelivery + 3 retry), 2 ke DLQ; total 3.883 = ekspektasi. Replay dari earliest: 0 baris baru. Semua 8 check bernilai true dan dibaca oleh cek.py M1. Label penting: LOCAL_LOG adalah pengganti lokal Kafka, bukan Kafka.
- **CONTOH:** Latensi dari run yang sama: p50 30,2 ms, p95 59,0 ms untuk 100 event (lihat slide 'Choose by business need').
- **PERTANYAAN KE PESERTA:** Dari angka restart, bagaimana Anda tahu tidak ada event yang hilang?
- **MISKONSEPSI UMUM:** 'Duplikat di log = duplikat di tabel.' Duplikat di log wajar (at-least-once); tabel tetap unik karena PK event_id.
- **TRANSISI:** Bagaimana event masuk ke log tanpa dual write? Transactional outbox.
- **DURASI:** 1,5 menit

### Slide 27 — Transactional outbox: no dual write
_D. BATCH AND STREAMING · Inti · 2 menit_

- **TUJUAN:** Peserta bisa menjelaskan transactional outbox dari kode proyek, komponen demi komponen.
- **PEMBUKA:** Masalahnya dual write: tulis ke DB lalu kirim event — crash di tengah membuat keduanya tidak sepakat.
- **PENJELASAN:** (1) msig_de/simulator.py simulate_batch membuka satu transaksi (get_engine().begin()); setiap tulisan bisnis memanggil _outbox(conn, …) dengan koneksi yang sama sehingga baris klaim dan baris source.outbox_events commit atau rollback bersama. (2) producer.py relay_outbox membaca outbox yang sudah commit setelah progress marker dengan composite key (created_at, event_id), ORDER BY, LIMIT 500 — pola composite watermark yang sama dengan section C. (3) Relay mengirim event dengan key aggregate_id, lalu menyimpan progress di staging.stream_outbox_relay_progress (demo tidak pernah menulis ke schema source). (4) Bila relay crash setelah mengirim tetapi sebelum progress tersimpan, event dikirim ulang (at-least-once) dan consumer membuangnya via event_id. Evidence: 3.818 event dalam 8 panggilan relay, 3.818 event_id unik di sink (check outbox_relay_resumes_without_rerelay = true).
- **CONTOH:** Simulasi 1 hari bisnis 2026-07-01 menghasilkan 105 outbox event (35 klaim baru + 40 perubahan status + 30 pembayaran) — evidence incremental_inc_20261202T064050_d2dacd.json.
- **PERTANYAAN KE PESERTA:** Mengapa relay menyimpan progress di tabel sendiri, bukan meng-update kolom published_at di source?
- **MISKONSEPSI UMUM:** 'Outbox menjamin exactly-once.' Outbox menjamin tidak ada event yang HILANG; duplikat tetap mungkin dan ditangani consumer idempoten.
- **MATERI TAMBAHAN:** (dari slide 'Approach 1: application event streaming' yang digabung ke sini) Aplikasi klaim secara eksplisit mempublikasikan event bisnis, misalnya ClaimSubmitted dengan payload yang dipilih aplikasi. Kelebihan: makna bisnis jelas. Kekurangan: perlu perubahan kode aplikasi. Masalah dual write: aplikasi menulis ke database LALU publish ke Kafka. Jika crash di antaranya, database dan stream tidak konsisten. Transactional outbox: baris bisnis dan baris outbox ditulis dalam SATU transaksi; relay terpisah membaca outbox yang sudah commit dan mempublikasikannya. Consumer melakukan dedup berdasarkan event_id. Simulator proyek menulis klaim baru dan outbox_events dalam satu transaksi.
- **TRANSISI:** Bagaimana jika aplikasi tidak bisa diubah? Change Data Capture.
- **DURASI:** 2 menit

### Slide 28 — Change Data Capture with Debezium
_D. BATCH AND STREAMING · Inti · 2 menit_

- **TUJUAN:** Peserta memahami CDC sebagai mekanisme dan Debezium sebagai alatnya.
- **PENJELASAN:** CDC = Change Data Capture, cara menangkap setiap perubahan database. Debezium = salah satu tool open-source yang mengimplementasikan CDC. Alurnya: aplikasi menulis ke PostgreSQL seperti biasa → PostgreSQL mencatat perubahan di write-ahead log (WAL) → dengan logical decoding (wal_level = logical, replication slot, plugin pgoutput) Debezium membaca perubahan yang sudah commit → mengirim event ke topic Kafka (default satu topic per tabel) → consumer memprosesnya. Pertama kali, Debezium mengambil snapshot konsisten (op = 'r'), setelah itu menangkap perubahan: c = insert, u = update, d = delete.
- **CONTOH ASURANSI:** Status klaim berubah tanpa aplikasi klaim perlu diubah sedikit pun — CDC menangkapnya dari log database.
- **ISTILAH & PENEKANAN:** WAL, logical decoding, replication slot, snapshot, op codes, before/after image, REPLICA IDENTITY.
- **MISKONSEPSI UMUM:** 'Kafka dan Debezium itu sama.' Debezium menangkap perubahan (producer khusus); Kafka menyimpan dan mendistribusikan event. Kafka tidak membaca log database.
- **PERTANYAAN PESERTA:** 'Risiko operasionalnya apa?' — Jawab: replication slot yang ditinggalkan menahan WAL sehingga disk bisa penuh; mengubah wal_level butuh restart. Karena itu proyek tidak mengubah PostgreSQL bersama dan menyiapkan container postgres-cdc khusus (belum dieksekusi). Status di proyek: konfigurasi connector SYNTAX_CHECKED_ONLY; parser event diuji dengan sampel manual.
- **TRANSISI:** Bagaimana consumer CDC di proyek memproses envelope ini?
- **DURASI:** 2 menit

### Slide 29 — CDC consumer in our code: parse, then apply by LSN
_D. BATCH AND STREAMING · Inti · 1,5 menit_

- **TUJUAN:** Peserta memahami bagaimana consumer CDC mengubah envelope Debezium menjadi state tabel yang benar.
- **PEMBUKA:** Debezium mengirim before/after untuk setiap perubahan. Siapa yang memutuskan baris mana yang menang?
- **PENJELASAN:** parse_change() mengubah pesan Debezium menjadi ChangeEvent: op (c insert, u update, d delete, r snapshot read), before/after, key, dan metadata source termasuk LSN (posisi di WAL) dan txId. apply_change() menerapkan ke mirror per primary key: pesan None (tombstone setelah delete, untuk log compaction) diabaikan; bila LSN event ≤ LSN yang sudah diterapkan dan bukan snapshot → STALE_OR_DUPLICATE_SKIPPED (redelivery at-least-once atau urutan tertukar tidak merusak state); op d → hapus; selain itu upsert. Evidence: 6 sampel buatan tangan (bukan dari connector live) menghasilkan aksi seperti tabel, termasuk 04_update_redelivered yang dilewati. Status: connector config SYNTAX_CHECKED_ONLY; Kafka + Debezium BLOCKED_BY_INFRASTRUCTURE.
- **CARA MEMBACA KODE:** Kode disederhanakan untuk slide: pemeriksaan 'lsn is not None' dihilangkan. Baris 5–7 (sorot): guard LSN — padanan CDC dari guard source_updated_at di upsert warehouse. Mode Kafka (run_kafka) commit offset per pesan SETELAH apply.
- **CONTOH:** Jalankan sendiri (read-only, tanpa database): python 04_Data_Engineering_Fundamentals/streaming/cdc/debezium_consumer.py --samples
- **PERTANYAAN KE PESERTA:** Masalah watermark mana di section C yang hilang bila kita membaca WAL, bukan updated_at?
- **MISKONSEPSI UMUM:** 'Debezium = Kafka.' Debezium membaca WAL dan bertindak sebagai producer; Kafka menyimpan event.
- **MATERI TAMBAHAN:** (dari slide 'CDC vs application events, and hybrid architecture' yang digabung ke sini) Application events: membawa makna bisnis, perlu ubah aplikasi, payload dikontrol aplikasi. CDC: tidak perlu ubah aplikasi, menangkap semua perubahan termasuk DELETE, tetapi isinya adalah perubahan baris tabel (makna bisnis harus disimpulkan) dan bergantung pada struktur database sumber. Privasi: CDC bisa ikut mengalirkan kolom PII jika tidak difilter. Dashboard klaim operasional: angka hari ini dari stream (provisional), angka resmi dari batch setelah rekonsiliasi.
- **TRANSISI:** Mari lihat demo streaming yang benar-benar dieksekusi.
- **DURASI:** 1,5 menit

### Slide 30 — Demo: streaming crash, restart and replay
_D. BATCH AND STREAMING · Inti · 2,5 menit_

- **TUJUAN:** Mendemonstrasikan streaming lokal end-to-end beserta crash, restart, dan replay.
- **PEMBUKA:** Kita akan sengaja 'membunuh' consumer di tengah jalan dan melihat apakah ada data hilang atau dobel.
- **PENJELASAN:** Langkah 1–2: tunjukkan urutan skenario di docstring dan baris commit-after-write di consumer.py. Langkah 3: jalankan dari root repo. Demo mereset HANYA tabel demo staging.stream_* dan folder 13_Infrastructure/runtime/stream_log/, membaca source.outbox_events read-only, dan menulis evidence 15_Execution_Evidence/04_streaming/streaming_demo_results.json. Langkah 4: baca blok crash (offset 0/0/0), restart_after_crash (duplicates_skipped > 0), replay_from_earliest (inserted 0), streaming_latency, checks. Langkah 5: count(*) harus sama dengan count(DISTINCT event_id) untuk topic insurance.claims.events; cek.py M1 menampilkan 'Demo streaming dijalankan … 8/8 cek'. Langkah 6: interpretasi. Langkah 7 opsional: parser CDC dengan sampel.
- **CONTOH:** Expected output (contoh run 12 Des 2026): rows 3.883 = expected_valid_unique_events, 43 duplikat di-skip, replay inserted 0, p50 ≈ 30 ms. Jumlah event bergantung pada isi outbox di database Anda.
- **PERTANYAAN KE PESERTA:** Setelah demo: apa yang harus berubah di kode agar demo ini kehilangan data?
- **MISKONSEPSI UMUM:** 'Ini Kafka.' Ini LOCAL_LOG — pengganti lokal dengan konsep yang sama (topic, partition, offset).
- **LANGKAH LANJUTAN:** Opsional: python 04_Data_Engineering_Fundamentals/streaming/cdc/debezium_consumer.py --samples (parser CDC pada 6 sampel buatan tangan).
- **TRANSISI:** Section E: siapa yang mengatur urutan semua task ini? Orkestrasi.
- **DURASI:** 2,5 menit

### Slide 31 — Why do we need orchestration?
_E. ORCHESTRATION BASICS · Inti · 2 menit_

- **TUJUAN:** Peserta merasakan masalah sebelum mengenal Airflow.
- **PENJELASAN:** Urutan Airflow sesuai petunjuk: masalah orkestrasi → Task → Dependency → DAG → eksekusi & monitoring. Mulai dari skenario: seorang Data Engineer punya tujuh script. Tanyakan ke peserta: mana yang jalan dulu? mana yang bisa paralel? jika extract klaim gagal, apakah load tetap jalan? bagaimana retry? bagaimana menjalankan tiap hari? bagaimana tahu semuanya sukses?
- **CONTOH ASURANSI:** Jika extract klaim gagal tetapi refresh mart tetap jalan, dashboard pagi akan menampilkan klaim kemarin seolah lengkap.
- **ISTILAH & PENEKANAN:** Dependency, retry, schedule, visibility.
- **PERTANYAAN PESERTA:** Ajak peserta berbagi: berapa banyak job di tempat mereka masih bergantung pada cron?
- **MATERI TAMBAHAN:** (dari slide 'Orchestration coordinates; it does not process' yang digabung ke sini) Automation: satu script berjalan tanpa campur tangan manusia. Scheduling: menjalankan sesuatu pada waktu tertentu (cron). Orchestration: mengoordinasikan banyak task beserta dependensi, jadwal, kondisi eksekusi, dan mekanisme pemulihan. Data processing: pekerjaan nyata terhadap data (SQL, pandas, Spark). Airflow adalah platform orkestrasi: menjadwalkan, mengatur dependensi, paralelisme, retry, timeout, branching, backfill untuk periode historis, logging, dan monitoring. Airflow 2.x juga mendukung data-aware scheduling dengan Datasets: DAG bisa dipicu ketika task lain memperbarui dataset. Di proyek, Airflow memanggil script Python yang menjalankan SQL ke PostgreSQL. Datanya tidak melewati Airflow.
- **TRANSISI:** Airflow memodelkan urutan itu sebagai DAG.
- **DURASI:** 2 menit

### Slide 32 — DAG, task and dependency
_E. ORCHESTRATION BASICS · Inti · 2,5 menit_

- **TUJUAN:** Peserta bisa membaca DAG.
- **PENJELASAN:** Directed: setiap panah punya arah — A harus selesai sebelum B. Acyclic: tidak boleh ada putaran (B tidak boleh kembali menunggu A), karena workflow harus punya akhir. Graph: kumpulan simpul (task) dan sisi (dependency). Task = satu unit kerja. Dependency = aturan urutan. DAG run = satu kali eksekusi DAG untuk satu interval/tanggal. Task instance = satu task di dalam satu DAG run, punya status sendiri (success, failed, up_for_retry, skipped).
- **CONTOH ASURANSI:** Mengapa profil data dan Great Expectations bisa paralel? Karena keduanya hanya membaca stg_* dan tidak saling bergantung.
- **ISTILAH & PENEKANAN:** Directed, acyclic, task instance, fan-out, fan-in, branch.
- **MISKONSEPSI UMUM:** 'Task gagal = DAG berhenti total.' Tergantung trigger rule; di proyek jalur kegagalan sengaja dibuat untuk membuat incident.
- **PERTANYAAN KE PESERTA:** 'Apa beda DAG dan Task?' — ini pertanyaan knowledge check di akhir modul; minta peserta menjawab sendiri. Jawaban: M1_Trainer_Teaching_Guide.md (trainer only).
- **TRANSISI:** Bagaimana DAG ini berjalan di proyek kita? Bukti nyata dari Airflow.
- **DURASI:** 2,5 menit

### Slide 33 — Airflow in our project: real runs
_E. ORCHESTRATION BASICS · Inti · 2,5 menit_

- **TUJUAN:** Menghubungkan konsep dengan bukti eksekusi nyata.
- **PENJELASAN:** Screenshot kiri: daftar 5 DAG proyek (Airflow v2.10.5). Dua DAG untuk M1: msig_01_basic_etl (full load linear, dijalankan manual) dan msig_02_incremental_watermark (incremental tiap jam, dengan ShortCircuit jika tidak ada perubahan). Screenshot kanan: grid view DAG utama — setiap baris adalah task, setiap kolom adalah DAG run, warna = status. Kolom merah adalah run yang sengaja digagalkan untuk pengujian.
- **CONTOH ASURANSI:** Saat demo, trainer bisa membuka DAG msig_02 dan menunjukkan task has_changes yang membuat downstream SKIPPED jika tidak ada data baru.
- **ISTILAH & PENEKANAN:** Grid view, DAG run, task state, ShortCircuit.
- **PERTANYAAN PESERTA:** 'Apakah screenshot ini dari produksi?' — Jawab: bukan; dari laptop build training dengan data sintetis.
- **MATERI TAMBAHAN:** (dari slide 'How Airflow works' yang digabung ke sini) (1) Data Engineer menulis DAG dalam Python. AI coding assistant bisa membantu membuat draf DAG, tetapi tetap harus direview dan diuji. (2) File DAG disimpan di folder DAG. (3) DAG processor mem-parsing file dan menyimpannya ke metadata database (di instalasi dasar berjalan sebagai bagian scheduler). (4) Scheduler memutuskan task mana yang dijalankan dan kapan; executor adalah pengaturan di scheduler yang menentukan cara task dijalankan. (5) Worker menjalankan task. (6) Metadata database menyimpan status DAG run dan task instance. (7) Webserver menampilkan UI untuk trigger, monitor, dan membaca log.
- **MATERI TAMBAHAN:** (dari slide 'Pentaho, Airflow and managed Airflow' yang digabung ke sini) Pentaho Data Integration (PDI/Kettle) menyediakan pengembangan ETL visual. Transformation (.ktr) berisi langkah-langkah pemrosesan data; job (.kjb) mengorkestrasi transformation dan aktivitas lain. Airflow mendefinisikan workflow dengan kode Python dan fokus pada orkestrasi; pemrosesan dilakukan oleh tool lain. Keduanya bisa berdampingan: Airflow memicu job Pentaho, lalu memonitor dan mengatur dependensinya dengan sistem lain.
- **TRANSISI:** Fondasi sudah lengkap. Di mana AI masuk?
- **DURASI:** 2,5 menit

### Slide 34 — Three roles of AI in Data Engineering
_F. WHERE AI FITS · Inti · 2 menit_

- **TUJUAN:** Peserta memahami kerangka besar yang dipakai seluruh training.
- **PENJELASAN:** Role 1 — AI-Assisted Data Engineering (Build faster): AI membantu engineer SAAT DEVELOPMENT — memahami skema, membuat/mereview/mengoptimasi SQL, membuat Python dan script ETL, debugging, dokumentasi, test. Alurnya: Data Engineer → AI coding assistant → kode → human review → testing → implementasi disetujui. Pipeline akhirnya tidak harus memanggil AI saat berjalan. Dibahas di M2. Role 2 — AI-Enabled Data Pipelines (Process smarter): model AI menjadi komponen yang dieksekusi di dalam pipeline. DETECT: mendeteksi pola volume/kualitas tidak biasa. ENRICH: menambah skor risiko klaim (edukasi). M3 dan M5. Role 3 — AI-Powered DataOps (Operate better): AI membantu operasi pipeline. DIAGNOSE: LLM menganalisis bukti insiden yang sudah disanitasi dan menyarankan langkah investigasi; manusia memvalidasi. M4 dan M5.
- **CONTOH ASURANSI:** Role 1: Claude Code membantu menulis query approval rate. Role 2: model menandai batch klaim hari ini sebagai anomali volume. Role 3: LLM merangkum log kegagalan publish dan menyarankan pemeriksaan.
- **ISTILAH & PENEKANAN:** AI-assisted, AI-enabled, AI-powered DataOps, Detect / Enrich / Diagnose.
- **MISKONSEPSI UMUM:** 'Kalau pakai Claude Code, pipeline kita AI-enabled.' Tidak — itu AI-assisted development. Pipeline baru AI-enabled jika model AI berjalan di dalamnya saat runtime.
- **PERTANYAAN KE PESERTA:** 'Apa beda AI-assisted development dan AI-enabled pipeline?' — pertanyaan bonus knowledge check; petunjuk: perhatikan label waktu di tiap kolom. Jawaban: Trainer guide.
- **MATERI TAMBAHAN:** (dari slide 'AI inside the pipeline, and what is not AI' yang digabung ke sini) Detect: task anomaly_inference menerima batch metrics (jumlah klaim, total amount, missing rate, duplicate rate, dll.) → model Isolation Forest menghasilkan skor → output: flag anomali untuk direview, bukan penolakan otomatis. Enrich: task claim_risk_classification menerima fitur klaim → model klasifikasi → output: kategori risiko LOW/MEDIUM/HIGH yang bersifat advisory (tidak mengubah keputusan klaim). Diagnose: saat run gagal, bukti insiden yang sudah disanitasi dikirim ke LLM → output JSON terstruktur yang divalidasi → human review wajib.
- **MATERI TAMBAHAN:** (dari slide 'Responsible AI across all three roles' yang digabung ke sini) Enam prinsip: privasi data, kontrol akses, minimisasi data, validasi manusia, keamanan, auditabilitas. Asisten AI eksternal tidak boleh otomatis mendapat akses tak terbatas ke database produksi: cukup metadata yang sudah disetujui, bukan baris data nasabah. Kontrol nyata di proyek: role msig_metadata_preparer hanya bisa membaca katalog (row access DENIED), workspace AI terisolasi menolak membaca .env dan data mentah, payload LLM disanitasi, teks log dianggap untrusted (deteksi prompt injection), dan human review wajib. Governance checks 36/36 lulus.
- **TRANSISI:** Semua komponen digabung dalam satu arsitektur end-to-end.
- **DURASI:** 2 menit

### Slide 35 — End-to-end insurance training architecture
_G. PUTTING EVERYTHING TOGETHER · Inti · 2 menit_

- **TUJUAN:** Peserta melihat 'peta besar' yang akan dibangun selama dua hari.
- **PENJELASAN:** Jelaskan dari kiri ke kanan. Data sintetis (11 tabel) → schema source → ekstraksi incremental per batch (dan, opsional, stream event) → staging: landing, raw, stg, quality gate; data buruk ke quarantine → AI Detect & Enrich → warehouse star schema → data mart → konsumsi (Streamlit 21 halaman dalam 8 section A–H, BI). Di atas: Airflow sebagai orkestrator. Di bawah: monitoring (metrics → exporter → Prometheus → Grafana) dan governance (roles, klasifikasi PII, audit, human review).
- **ISTILAH & PENEKANAN:** Storage, movement, processing, orchestration, observability, governance.
- **MISKONSEPSI UMUM:** 'Diagram ini arsitektur produksi MSIG.' Bukan — ini simulasi edukatif.
- **MATERI TAMBAHAN:** (dari slide 'One project, eight modules' yang digabung ke sini) M1 memahami arsitektur (folder 01–04, 09). M2 menulis, mereview, mengoptimasi SQL dengan AI (05). M3 memvalidasi kualitas data dan mendeteksi anomali (06). M4 memonitor keandalan pipeline (07, 13). M5 mengintegrasikan AI ke workflow otomatis (08, 09). M6 menerapkan governance dan keamanan (10). M7 membangun solusi end-to-end dengan dataset V2 capstone (11). M8 mempresentasikan hasil (12).
- **TRANSISI:** Sekarang giliran Anda menjalankannya.
- **DURASI:** 2 menit

### Slide 36 — M1 hands-on: what you will run and observe
_G. PUTTING EVERYTHING TOGETHER · Inti · 20 menit_

- **TUJUAN:** Peserta menjalankan dan mengamati konsep M1 di proyek nyata.
- **PENJELASAN:** Alokasi 20 menit. Rekomendasi: trainer menjalankan langkah 1–4 sebagai demo (database sudah disiapkan sebelumnya), peserta mengerjakan latihan M1.4 dan lembar kerja. (1) Cek lingkungan: 17_Praktikum/00_Persiapan/cek_lingkungan.py. (2) Buat schema dan muat source: step02_create_database_schema.py lalu step03_load_source_data.py --version v1 --size medium → amati 'LOADED total_rows 130760'. (3) Full load: step04_full_load.py → amati 19 task dan tabel rekonsiliasi PASS. (4) Incremental: step05_incremental_load.py --simulate 1 --rerun → amati rerun mengekstrak 0 baris (idempotent). (5) Streaming lokal: streaming/run_streaming_demo.py → amati latensi dan tidak ada duplikat. (6) Latihan M1.4: lengkapi query_incremental() di 17_Praktikum/M1_Fundamentals/latihan/m1_watermark.py dengan composite watermark; isi m1_arsitektur.md; cek dengan python 17_Praktikum/cek.py M1.
- **CATATAN:** Solusi referensi latihan dipegang trainer dan tidak dibagikan di slide/notes. Arahkan peserta ke hint bertahap di LAB.md M1.4.
- **MISKONSEPSI UMUM:** Catatan untuk trainer: panduan lengkap ada di 17_Praktikum/M1_Fundamentals/LAB.md (pesan cek.py merujuk 'LAB M1 Langkah N'). Ikuti LAB.md untuk perintah persis; slide ini ringkasannya. Latihan M1.4 dan M1.5 diperiksa dengan python 17_Praktikum/cek.py M1.
- **PERTANYAAN PESERTA:** 'Kalau database gagal konek?' — Jawab: jalankan cek_lingkungan.py dan lihat troubleshooting.md di 16_Technical_Documentation.
- **TRANSISI:** Cek pemahaman sebelum menutup modul.
- **DURASI:** 20 menit

### Slide 37 — Knowledge check
_H. SUMMARY · Inti · 3 menit_

- **TUJUAN:** Mengecek pemahaman inti M1: watermark, commit rule, rekonsiliasi, offset, outbox, DAG vs task.
- **PEMBUKA:** Tampilkan satu per satu; minta 1–2 peserta menjawab dengan kata-kata sendiri dan menunjuk slide buktinya.
- **PENJELASAN:** Kunci jawaban dan pembahasan ada di M1_Trainer_Teaching_Guide.md bagian Knowledge check (trainer only — tidak ikut paket peserta). Pertanyaan tambahan untuk diskusi (dari versi deck yang lebih panjang) juga ada di sana.
- **PERTANYAAN KE PESERTA:** Untuk Q2 dan Q4 minta peserta menyebut angka dari evidence (Scenario D, crash test).
- **MISKONSEPSI UMUM:** Menjawab dengan definisi hafalan tanpa contoh dari proyek. Minta selalu satu contoh nyata.
- **TRANSISI:** Rangkuman dan jembatan ke M2.
- **DURASI:** 3 menit

### Slide 38 — Key takeaways and next: M2
_H. SUMMARY · Inti · 1 menit_

- **TUJUAN:** Merangkum lima pertanyaan inti pipeline dan menjembatani ke M2.
- **PEMBUKA:** Minta peserta menjawab satu pertanyaan dengan contoh dari run mereka sendiri.
- **PENJELASAN:** Lima pertanyaan yang harus dijawab setiap pipeline: dari mana data berasal (sistem operasional → schema source), bagaimana dikumpulkan dan ditransformasi (incremental extract, staging, ETL/ELT, quality gate), kapan diproses (batch atau streaming sesuai kebutuhan freshness), bagaimana task dikoordinasikan (Airflow DAG), dan di mana AI membantu (build faster, process smarter, operate better). Output resmi M1: Pipeline Architecture Overview di m1_arsitektur.md.
- **PERTANYAAN KE PESERTA:** Bagian mana dari pipeline yang menurut Anda paling sering salah di tempat kerja?
- **TRANSISI:** Referensi untuk pendalaman ada di slide terakhir dan di Reference Register.
- **DURASI:** 1 menit

### Slide 39 — References
_REFERENCES · OPTIONAL · Opsional · 0 menit_

- **TUJUAN:** Daftar sumber untuk pendalaman.
- **PEMBUKA:** Slide referensi tidak perlu dipresentasikan.
- **PENJELASAN:** Semua referensi eksternal diverifikasi (lihat M1_Reference_Register.md untuk URL, versi, dan klaim yang didukung). Angka proyek berasal dari 15_Execution_Evidence dan query read-only 13 Desember 2026.
- **PERTANYAAN KE PESERTA:** —
- **TRANSISI:** —
- **DURASI:** 0 menit

## 8. Knowledge check — kunci jawaban (TRAINER ONLY)

> File ini tidak ikut paket peserta (`buat_paket_peserta.py` mengecualikan `*Trainer*`). Jangan salin ke slide/notes.

### Knowledge check (slide 37)
1. **Timestamp-only bisa kehilangan baris** karena `updated_at > :wm_ts` membuang baris dengan timestamp SAMA dengan watermark yang belum terambil (ties). Query tetap sukses, tidak ada error — kehilangan bersifat diam-diam. `>=` mengambilnya tetapi membaca ulang baris lama (duplikat). Solusi proyek: composite `(updated_at, pk)` (slide 14–15).
2. **Gagal di warehouse_publish:** publish atomik (rollback), task reconciliation tidak SUCCESS → `commit_watermark()` menolak (RuntimeError); watermark tetap nilai lama. Run berikutnya membaca ulang perubahan yang sama; upsert idempoten mencegah dobel (Scenario D: 2026-07-29 19:51:38+07 tetap → rerun maju ke 2026-07-30 19:54:16+07).
3. **Rekonsiliasi PASS tidak membuktikan** tidak ada baris sumber yang terlewat: `reconcile()` membandingkan staging dengan warehouse; `source_count` disimpan tetapi tidak dibandingkan. Ia membuktikan setiap baris yang DIEKSTRAK tercatat (published + quarantined + duplicates). Kelengkapan extract dijaga watermark (composite + upper bound).
4. **Crash sebelum commit:** offset masih di posisi lama (0/0/0) → saat restart 40 event dibaca ulang (at-least-once) → `INSERT … ON CONFLICT (event_id) DO NOTHING` melewatinya (43 duplicates skipped = 40 + 3 retry producer) → tabel tetap 3,883 baris unik, tidak ada yang hilang.
5. **Outbox satu transaksi:** baris klaim dan event commit/rollback bersama; tanpa itu (dual write) crash di antara dua langkah menghasilkan event hilang atau event "hantu" untuk data yang di-rollback.
6. **DAG vs task:** DAG = workflow lengkap beserta dependensi dan jadwal (mis. `msig_04_main_ai_pipeline`); task = satu unit kerja di dalamnya (mis. `incremental_extract`). Satu eksekusi DAG = DAG run; satu task dalam run = task instance.

### Pertanyaan diskusi tambahan (dari versi deck sebelumnya; opsional)
- **(10:00:00, 102) — baris mana berikutnya?** updated_at = 10:00:00 dengan pk > 102 (103, 104), lalu semua updated_at > 10:00:00 (105), selama ≤ `:upper`.
- **Mengapa now() database, bukan jam laptop?** Satu jam untuk semua tabel dalam satu run, sama dengan jam yang menulis data; jam worker bisa berbeda (clock skew).
- **Mengapa update status tidak menambah baris fact_claim?** Grain = satu baris per claim_id; `ON CONFLICT (claim_id) DO UPDATE` dengan guard `source_updated_at`. Evidence: 35 baru + 40 update → +35 baris.
- **Broker vs consumer?** Consumer memproses (validasi, tulis); broker hanya menyimpan per partition dengan offset dan menyediakan untuk dibaca (retention), tidak mentransformasi.
- **Commit offset sebelum write?** Crash setelah commit dan sebelum write → event tak pernah dibaca lagi → hilang (at-most-once).
- **Masalah watermark yang dihapus CDC?** Ties, late commit, clock skew (urutan log, bukan timestamp), plus menangkap hard DELETE; tetap perlu apply idempoten (guard LSN) dan pengelolaan replication slot.
- **Replay inserted 0?** Semua event_id sudah ada di `staging.stream_claim_events` (PK) → semua duplicates_skipped.
- **Staging untuk apa?** Area terisolasi untuk inspeksi, cleansing, validasi, karantina, reprocessing; menyimpan data apa adanya.
- **Batch vs streaming?** Batch bila bisnis menerima delay dan biaya/kesederhanaan lebih penting; streaming bila butuh freshness detik.
- **Kafka vs Debezium?** Debezium menangkap perubahan dari WAL (producer CDC); Kafka menyimpan dan mendistribusikan event.
- **AI-assisted vs AI-enabled?** AI-assisted = membantu saat development (M2); AI-enabled = model berjalan di pipeline saat runtime (M3/M5).
