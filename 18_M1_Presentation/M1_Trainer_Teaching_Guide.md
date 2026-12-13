# M1 — Data Engineering Fundamentals · Panduan Mengajar Trainer

Modul: Day 1 · M1 Data Engineering Fundamentals · 09.00–10.30 (90 menit)
Program: Applied AI Enterprise Training Program — AI for Data Engineering · MSIG Life × MAXY Academy
Deck pendamping: `M1_Data_Engineering_Fundamentals_MSIG.pptx` (60 slide, teks slide English; speaker notes Bahasa Indonesia identik dengan bagian per-slide §7) dan `M1_Data_Engineering_Fundamentals_MSIG_ID.pptx` (layout dan nomor slide identik, teks slide Bahasa Indonesia, notes sama). Kunci jawaban knowledge check hanya ada di §8 dokumen ini (TRAINER ONLY) — tidak di slide maupun notes.

> Semua data, skenario, dan arsitektur adalah SINTETIS untuk training. Jangan menyebutnya sebagai arsitektur atau data produksi MSIG Life.

## 1. Prinsip mengajar

**"Understand the work before introducing the AI."** Peserta harus memahami MENGAPA setiap komponen dibutuhkan sebelum melihat di mana AI masuk. Untuk setiap konsep penting gunakan pola: konsep → contoh kecil ilustratif → kode nyata (file + function + baris) → bukti eksekusi → batasan.

Urutan wajib untuk topik sulit:
- **Watermark:** konsep (17) → ties (18) → composite di `etl.py` (19) → safety lag (20) → upper bound di kode (21) → late data/overlap/clock skew (22) → commit rule (23–24) → idempotency/upsert (25–26) → reconciliation (27) → rekap (28).
- **Streaming:** state vs event (34) → Producer → Kafka → Consumer (35) → peta ke kode (36) → offset commit (37) → bukti crash (38) → outbox (39–40) → CDC (41–42).
- **Airflow:** masalah orkestrasi → Task → Dependency → DAG → eksekusi & monitoring (46–51).

## 2. Alur cerita lengkap

1. **Masalah bisnis** (slide 3): data klaim tersebar di banyak sistem dan kotor.
2. **Data Engineering** (slide 4).
3. **Lifecycle & layer** (slide 5–15): istilah, lifecycle, sumber, source → staging → warehouse, data contract (`contracts.py`), config + SQLAlchemy (`config.yaml`, `db.py`), OLTP vs OLAP, ETL vs ELT, transformasi nyata, IPO satu batch run (file per tahap), star schema & grain.
4. **Full vs incremental + watermark** (slide 16–31): urutan watermark di atas, konteks eksekusi CLI/GUI (29), demo (30), knowledge check (31).
5. **Batch vs streaming** (slide 32–45): model, pemilihan, state vs event, Kafka, kode producer/broker/consumer, offset, crash evidence, outbox, CDC Debezium + consumer, hybrid (opsional), demo (44), knowledge check (45).
6. **Orkestrasi** (slide 46–51).
7. **AI** (slide 52–54).
8. **Arsitektur end-to-end & modul** (slide 55–56).
9. **Praktik** (slide 57) → **Ringkasan & knowledge check** (58–59) → transisi ke M2. Referensi (60).

## 3. Alokasi waktu

Jujur: jumlah durasi di speaker notes semua 60 slide ≈ **136 menit** (deck lengkap = versi pendalaman). Slot M1 adalah **90 menit**, jadi gunakan **jalur 90 menit** di bawah. Slide di luar jalur inti tetap ada untuk pendalaman, self-study, atau sesi tambahan.

| Bagian | Slide | Deck lengkap (menit) | Jalur 90 menit (menit) | Cara memadatkan |
|---|---|---:|---:|---|
| Introduction + A | 1–4 | 5 | 5 | — |
| B. Data Pipeline Lifecycle | 5–15 | 19,5 | 12 | Lewati 5, 7, 11 (opsional); 9–10 cukup 1 menit masing-masing |
| C. Full/Incremental/Watermark | 16–31 | 30 | 15 | 17–24 inti (± 1 menit/slide); 25–28 ringkas; demo 30 digabung dengan praktik langkah 4; KC 31 → 2 pertanyaan di wrap-up |
| D. Batch and Streaming | 32–45 | 32 | 15 | 32–33, 35–38, 40 inti; 34, 39, 41–42 ringkas; lewati 43; demo 44 digabung dengan praktik langkah 5; KC 45 → wrap-up |
| E. Orchestration Basics | 46–51 | 15 | 10 | Lewati 51; 50 tanpa demo UI |
| F + G arsitektur | 52–56 | 10 | 5 | 52 + 55 inti; 53–54, 56 satu kalimat |
| G. Praktik terpandu | 57 | 20 | 20 | — |
| H. Summary + KC | 58–60 | 5 | 8 | Pilih 3–4 pertanyaan dari slide 31/45/59 |
| **Total** | | **≈ 136** | **90** | |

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
- **TRANSISI:** Mari kita lihat apa yang akan kita capai dalam 90 menit ini.
- **DURASI:** 0,5 menit

### Slide 2 — What we will learn in 90 minutes
_INTRODUCTION · Inti · 1 menit_

- **TUJUAN:** Peserta tahu pertanyaan sentral, tiga topik silabus, dan alokasi waktu.
- **PENJELASAN:** Pertanyaan sentral: bagaimana mengubah data operasional menjadi informasi yang reliable, timely, dan analytics-ready? Tiga pilar silabus resmi: data pipeline lifecycle, batch vs streaming, orchestration basics. Pertanyaan kedua (setelah fondasi kuat): di mana AI bisa memperbaiki Data Engineering? Output resmi modul: Pipeline Architecture Overview — peserta akan mengisi lembar kerja arsitektur di sesi praktik.
- **VISUAL:** Timeline di bawah (versi enhancement): 5 intro · 12 lifecycle & layers · 15 incremental & watermark · 15 streaming & CDC · 10 orkestrasi · 5 AI + arsitektur · 20 praktik terpandu · 8 penutup (demo + knowledge check). Slide opsional ditandai OPTIONAL; lewati bila waktu mepet. Sampaikan bahwa praktik bukan tambahan waktu — sudah termasuk dalam 90 menit.
- **ISTILAH & PENEKANAN:** Reliable, timely, analytics-ready.
- **PERTANYAAN PESERTA:** 'Apakah kita akan coding?' — Jawab: menjalankan script yang sudah ada, membaca kode inti (etl.py, warehouse.py, consumer.py), dan satu latihan kecil SQL watermark (M1.4).
- **TRANSISI:** Kita mulai dari masalah bisnis di perusahaan asuransi jiwa hipotetis.
- **DURASI:** 1 menit

### Slide 3 — The business problem: one claim, many systems
_A. WHY DATA ENGINEERING MATTERS · Inti · 2 menit_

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
_A. WHY DATA ENGINEERING MATTERS · Inti · 1,5 menit_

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
_B. DATA PIPELINE LIFECYCLE   ·   OPTIONAL · Opsional · 1,5 menit (opsional — bisa dilewati jika waktu terbatas)_

- **TUJUAN:** Menyamakan bahasa sebelum masuk detail.
- **PENJELASAN:** Data lifecycle = perjalanan hidup data dari lahir sampai diarsipkan atau dihapus. Data pipeline = sistem yang memindahkan dan mengubah data sepanjang perjalanan itu. Workflow = urutan langkah beserta aturannya (mana dulu, mana paralel, apa yang terjadi jika gagal). Task = satu unit kerja, misalnya 'extract claims'.
- **VISUAL:** Kotak bersarang dari besar ke kecil. Contoh pada tiap level berasal dari proyek: task 'incremental_extract', workflow 'msig_02_incremental_watermark', pipeline harian klaim, lifecycle data klaim dari submission sampai mart bulanan.
- **ISTILAH & PENEKANAN:** Lifecycle, pipeline, workflow, task.
- **MISKONSEPSI UMUM:** Menganggap pipeline dan workflow sama. Pipeline bicara tentang data; workflow bicara tentang urutan dan kontrol eksekusi.
- **TRANSISI:** Sekarang kita buka lifecycle menjadi sepuluh tahap.
- **DURASI:** 1,5 menit (opsional — bisa dilewati jika waktu terbatas)

### Slide 6 — The end-to-end data pipeline lifecycle
_B. DATA PIPELINE LIFECYCLE · Inti · 2,5 menit_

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
_B. DATA PIPELINE LIFECYCLE   ·   OPTIONAL · Opsional · 1 menit (opsional)_

- **TUJUAN:** Peserta mengenali jenis sumber dan implikasinya terhadap pipeline.
- **PENJELASAN:** Structured: skema tetap, baris dan kolom (tabel policy, CSV pembayaran). Semi-structured: ada struktur tapi fleksibel (JSON event klaim, response API, log aplikasi). Unstructured: tidak punya skema tabel (PDF formulir klaim, foto kwitansi rumah sakit, email).
- **VISUAL:** Badge 'used in project' menandai yang benar-benar dipakai: generator menulis 11 CSV, dimuat ke schema source PostgreSQL; demo streaming memakai event JSON; pipeline menulis log terstruktur.
- **CONTOH ASURANSI:** Dokumen klaim (PDF/scan) adalah unstructured — mengekstrak informasinya adalah peluang AI (intelligent extraction), tetapi tidak dibangun di proyek ini.
- **ISTILAH & PENEKANAN:** Schema-on-write vs schema-on-read (sebutkan singkat saja).
- **TRANSISI:** Setelah data diambil, data melewati tiga lapisan arsitektur.
- **DURASI:** 1 menit (opsional)

### Slide 8 — Source → Staging → Warehouse: why three layers
_B. DATA PIPELINE LIFECYCLE · Inti · 2,5 menit_

- **TUJUAN:** Peserta memahami MENGAPA staging diperlukan, bukan hanya definisinya.
- **PENJELASAN:** Source layer: tempat data operasional lahir. Di proyek, schema 'source' berisi 11 tabel sintetis (customers, policies, beneficiaries, agents, products, premium_schedules, premium_payments, claims, claim_assessments, claim_settlements, claim_investigation_outcomes). Staging: area antara yang aman untuk inspeksi, cleansing, standardisasi, validasi, reprocessing, dan quarantine — tanpa menyentuh sistem sumber dan tanpa mengotori warehouse. Di proyek, staging punya alur: landing Parquet per run → raw_* (semua kolom TEXT, apa adanya) → stg_* (bertipe, bersih) → quarantine untuk baris bermasalah. Warehouse: lingkungan analitik terkurasi — star schema dengan dimensi dan fakta, plus data mart.
- **VISUAL:** Angka objek per schema diambil dari bukti eksekusi: source 13, staging 25, warehouse 13, monitoring 12, governance 5. Kotak monitoring dan governance menunjukkan bahwa telemetry dan audit juga punya tempatnya sendiri.
- **CONTOH ASURANSI:** Jika feed klaim hari ini rusak, kita bisa memproses ulang dari landing/raw tanpa meminta ulang data ke sistem klaim.
- **ISTILAH & PENEKANAN:** Landing, raw, staging, quarantine, controlled publication.
- **MISKONSEPSI UMUM:** 'Schema terpisah = keamanan terpisah.' Di proyek ditegaskan: pemisahan schema BUKAN security boundary; izin ditegakkan lewat database role least-privilege (msig_source_reader, msig_staging_processor, msig_publisher, dll.).
- **PERTANYAAN PESERTA:** 'Kenapa semua di satu database?' — Jawab: untuk training agar mudah dijalankan. Di enterprise, layer bisa berada di sistem berbeda (OLTP terpisah, data lake, BigQuery). Satu database fisik bukan selalu arsitektur terbaik. Catatan jujur: proyek dieksekusi di PostgreSQL 16 lokal; target Supabase sudah didukung kode tetapi belum dijalankan karena menunggu connection string.
- **TRANSISI:** Dari mana pipeline tahu kolom dan tipe yang benar di setiap layer? Dari data contract.
- **DURASI:** 2,5 menit

### Slide 9 — Data contract: the agreed shape of every source table
_B. DATA PIPELINE LIFECYCLE · Inti · 1,5 menit_

- **TUJUAN:** Peserta tahu apa itu data contract dan di mana pipeline memakainya.
- **PEMBUKA:** Tanya: 'Kalau tim aplikasi klaim mengganti nama kolom claimed_amount, kapan kita tahu?' Data contract membuat jawabannya: di task schema_validation, sebelum data masuk staging.
- **PENJELASAN:** Data contract = deskripsi tabel yang disepakati: kolom, tipe, nullable, primary key, business key, dan label sensitivitas. Di proyek kontrak ini adalah dict Python TABLES di msig_de/contracts.py (single source of truth). Satu kontrak dipakai berkali-kali: DDL source dibuat dari sini, task schema_validation (schema_validation.validate_dataframe) membandingkan file landing dengan kontrak — kolom hilang = CRITICAL dan run berhenti, kolom tambahan = WARNING; transform memakai column_types() untuk casting TEXT → tipe; data dictionary, klasifikasi PII, dan allowlist metadata AI (M2) juga dibaca dari sini.
- **CARA MEMBACA KODE:** Baris 3: pk claim_id dipakai sebagai kolom kedua watermark dan key upsert. Baris 7: updated_at diberi deskripsi 'watermark column' — kontrak juga mendokumentasikan kolom mana yang dipakai incremental.
- **CONTOH:** Dataset V3 sengaja punya schema drift; step03 menolak memuatnya ke V1 (exit code 2, SCHEMA_DRIFT).
- **PERTANYAAN KE PESERTA:** Mengapa kontrak ditulis sekali di kode, bukan disalin di tiap script?
- **MISKONSEPSI UMUM:** 'Data contract = dokumen Word.' Di proyek kontrak bisa dieksekusi: dipakai untuk validasi otomatis.
- **TRANSISI:** Selain kontrak, kode juga membaca konfigurasi dan terhubung ke database. Mari lihat keduanya.
- **DURASI:** 1,5 menit

### Slide 10 — Config and SQLAlchemy: YAML settings, role-based access
_B. DATA PIPELINE LIFECYCLE · Inti · 1,5 menit_

- **TUJUAN:** Peserta membedakan configuration, secret, dan koneksi database, serta mengenal SQLAlchemy.
- **PEMBUKA:** 'Di mana angka 5 detik safety lag ditulis?' Bukan di etl.py, tetapi di config.yaml.
- **PENJELASAN:** config.yaml berisi pengaturan non-rahasia: strategi watermark (composite), overlap_minutes (10, hanya untuk strategi overlap), safety_lag_seconds (5). msig_de/config.py memuatnya sekali menjadi dict CFG. Rahasia (password database, API key) hanya ada di .env dan tidak pernah di-log. SQLAlchemy adalah library Python untuk koneksi database: get_engine() membuat Engine (pool koneksi, statement_timeout dari config, hide_parameters agar nilai PII tidak muncul di error). role_session() membuka transaksi lalu SET LOCAL ROLE ke role least-privilege; role berlaku sampai transaksi selesai.
- **CARA MEMBACA KODE:** Baca config dulu: dua baris yang disorot dipakai di slide watermark (strategi dan safety lag). Lalu db.py: role harus ada di ALLOWED_ROLES; .begin() = commit otomatis bila sukses, rollback bila error; SET LOCAL ROLE membuat task hanya punya hak role tersebut.
- **PERTANYAAN KE PESERTA:** Apa risikonya bila safety_lag_seconds ditulis langsung (hardcode) di beberapa file?
- **MISKONSEPSI UMUM:** 'Schema terpisah sudah aman.' Hak akses ditegakkan oleh role (GRANT), bukan oleh nama schema.
- **TRANSISI:** Kembali ke konsep: sistem operasional vs analitik, lalu ETL vs ELT.
- **DURASI:** 1,5 menit

### Slide 11 — Operational vs analytical systems
_B. DATA PIPELINE LIFECYCLE   ·   OPTIONAL · Opsional · 1 menit (opsional)_

- **TUJUAN:** Peserta paham mengapa query analitik tidak sebaiknya dijalankan langsung di sistem operasional.
- **PENJELASAN:** OLTP melayani banyak transaksi kecil (buat klaim, update status) dan harus cepat untuk satu record. OLAP melayani query besar yang memindai jutaan baris untuk agregasi (approval rate per bulan per produk). Menjalankan query analitik berat di OLTP bisa memperlambat layanan nasabah. Data warehouse = data terstruktur terkurasi untuk analitik. Data lake = penyimpanan murah untuk data mentah dalam berbagai format. Lakehouse = menggabungkan penyimpanan ala lake dengan fitur pengelolaan tabel ala warehouse.
- **CONTOH ASURANSI:** Petugas klaim membuka satu klaim (OLTP). Manajer klaim melihat tren klaim 18 bulan (OLAP).
- **MISKONSEPSI UMUM:** 'Lakehouse menggantikan semuanya.' Pilihan arsitektur tergantung kebutuhan, skala, dan kemampuan tim.
- **TRANSISI:** Untuk memindahkan data dari OLTP ke OLAP kita perlu transformasi. Di mana transformasi dilakukan?
- **DURASI:** 1 menit (opsional)

### Slide 12 — ETL vs ELT: where does transformation happen?
_B. DATA PIPELINE LIFECYCLE · Inti · 2 menit_

- **TUJUAN:** Peserta memahami ETL dan ELT sebagai pilihan desain, bukan tren.
- **PENJELASAN:** ETL: Extract → Transform di mesin pemrosesan (server ETL, Python, Pentaho) → Load ke target yang sudah bersih. ELT: Extract → Load data mentah ke platform target → Transform dengan SQL di dalam target (memanfaatkan mesin database/warehouse). ELT populer karena cloud warehouse kuat dan murah untuk compute, serta data mentah tetap tersedia untuk diproses ulang. ETL tetap relevan ketika data harus dibersihkan atau dimasking SEBELUM masuk ke target (misalnya PII).
- **VISUAL:** Di proyek, keduanya dipakai: msig_de/etl.py melakukan casting, standardisasi, dedup dengan pandas (gaya ETL), sedangkan 3 data mart dibangun dengan SQL langsung di PostgreSQL lewat refresh_data_marts.sql (ELT).
- **ISTILAH & PENEKANAN:** Processing engine, pushdown, re-processing.
- **MISKONSEPSI UMUM:** 'ELT selalu lebih modern dan lebih baik.' Tidak ada yang selalu unggul; pertimbangkan lokasi data sensitif, biaya compute, skill tim, dan tool yang ada.
- **PERTANYAAN PESERTA:** 'Pentaho itu ETL atau ELT?' — Jawab: Pentaho bisa keduanya; umumnya dipakai untuk ETL karena transformasi visualnya berjalan di engine Pentaho.
- **TRANSISI:** Mari lihat transformasi nyata pada data klaim kita.
- **DURASI:** 2 menit

### Slide 13 — Transformation in practice: before and after
_B. DATA PIPELINE LIFECYCLE · Inti · 1,5 menit_

- **TUJUAN:** Mengubah konsep transformasi menjadi contoh yang terlihat.
- **PENJELASAN:** Semua nilai di tabel ini benar-benar ada di dataset sintetis V1. Langkah transformasi: data type conversion (teks ke NUMERIC/DATE), standardisasi (trim dan upper-case), pemetaan sinonim (APPRVD → APPROVED), validasi domain (status harus salah satu dari SUBMITTED, UNDER_ASSESSMENT, APPROVED, REJECTED, SETTLED), penanganan missing value (claim_type kosong dicatat sebagai WARNING dan dipublikasikan sebagai UNKNOWN), deduplikasi (claim_number yang dikirim ulang dibuang oleh rule CLM_DUPLICATE_CLAIM_NUMBER).
- **VISUAL:** Kolom 'Action' berwarna: hijau = diperbaiki otomatis, kuning = dicatat tapi lolos, merah = dikarantina. Ini mengikuti kebijakan severity di config.yaml: CRITICAL memblokir publikasi; ERROR dikarantina; WARNING diizinkan tetapi dicatat.
- **CONTOH ASURANSI:** 'pending' huruf kecil diubah menjadi 'PENDING', tetapi PENDING tidak ada di domain status → dikarantina, bukan ditebak. Pipeline tidak boleh mengarang makna bisnis.
- **ISTILAH & PENEKANAN:** Standardization, domain validation, quarantine, deduplication.
- **MISKONSEPSI UMUM:** 'Data buruk langsung dihapus.' Tidak — dikarantina agar bisa diinvestigasi dan diproses ulang, serta dihitung dalam rekonsiliasi.
- **PERTANYAAN PESERTA:** 'Siapa yang memutuskan APPRVD = APPROVED?' — Jawab: harus disepakati dengan pemilik data bisnis dan didokumentasikan (business definitions). Di proyek, pemetaannya eksplisit di kode.
- **TRANSISI:** Mari rangkai semua langkah ini menjadi satu alur Input → Process → Output per file.
- **DURASI:** 1,5 menit

### Slide 14 — One batch run: input → process → output, file by file
_B. DATA PIPELINE LIFECYCLE · Inti · 2 menit_

- **TUJUAN:** Peserta bisa menunjuk file dan function yang bertanggung jawab di setiap tahap batch run.
- **PEMBUKA:** 'Kalau angka di warehouse salah, file mana yang Anda buka pertama?' Diagram ini adalah peta jawabannya.
- **PENJELASAN:** Baris 1: extract() membaca source.* dengan watermark dan menulis landing Parquet per run (13_Infrastructure/runtime/runs/<run_id>/landing), load_raw() memuatnya ke staging.raw_* (semua TEXT). Baris 2: transform() melakukan casting, cleansing, dedup PK ke staging.stg_*, quality gate memutuskan PASS/FAIL (M3), publish() melakukan upsert ke warehouse dalam satu transaksi. Baris 3: reconcile() mencocokkan staging vs warehouse dan menulis monitoring.reconciliation, lalu commit_watermark() memindahkan watermark usulan ke monitoring.watermarks. config.yaml memberi parameter (strategi watermark, safety lag). Yang menjalankan: CLI step04/step05 atau Airflow DAG; keduanya memanggil function yang sama di msig_de/pipeline.py.
- **CONTOH:** Di Streamlit → D. End-to-End Pipeline Execution → Step 5–13 per Run ID, setiap kotak ini terlihat per run.
- **PERTANYAAN KE PESERTA:** Tahap mana yang menyimpan data 'apa adanya' sehingga bisa diproses ulang tanpa meminta ulang ke sumber?
- **MISKONSEPSI UMUM:** 'Airflow memindahkan data.' Airflow hanya memanggil task; data dipindahkan oleh function Python/SQL.
- **TRANSISI:** Data yang sudah bersih dimodelkan menjadi star schema. Apa arti satu baris fakta?
- **DURASI:** 2 menit

### Slide 15 — Star schema, grain and data marts
_B. DATA PIPELINE LIFECYCLE · Inti · 2,5 menit_

- **TUJUAN:** Peserta mengerti fakta, dimensi, dan pentingnya grain.
- **PENJELASAN:** Fact table menyimpan peristiwa/ukuran bisnis yang bisa dijumlahkan (claimed_amount, settled_amount). Dimension table menyimpan konteks deskriptif (produk, nasabah, agen, tanggal). Grain = arti dari SATU baris fakta. Kimball menekankan 'declare the grain' sebelum memilih dimensi. Di proyek: fact_claim = satu klaim unik; fact_premium_payment = satu transaksi pembayaran; fact_premium_schedule = satu cicilan jatuh tempo (agar bisa menghitung yang TIDAK dibayar). Data mart = tabel agregat untuk kebutuhan tertentu, misalnya mart_claims_monthly dengan grain year_month × product_code × region.
- **VISUAL:** Bintang di tengah adalah fact_claim. Kartu grain menjelaskan perlindungan dari double counting: business key unik, tidak ada join fakta-ke-fakta, dan rekonsiliasi per run. Bukti di proyek: query yang salah (fan-out many-to-many) menggelembungkan angka +552,8% — detail SQL-nya dibahas di M2.
- **CONTOH ASURANSI:** Satu klaim punya assessment dan settlement; jika di-join sembarangan ke pembayaran premi, jumlah klaim bisa terhitung berkali-kali.
- **ISTILAH & PENEKANAN:** Fact, dimension, grain, surrogate key, data mart, double counting.
- **MISKONSEPSI UMUM:** 'Mart cukup dibuat dengan join semua tabel.' Justru sumber double counting.
- **PERTANYAAN PESERTA:** 'Kenapa dimensi pakai SCD Type 1?' — Jawab: untuk training, histori perubahan atribut dimensi tidak disimpan (overwrite). Di produksi, atribut tertentu mungkin butuh SCD Type 2.
- **TRANSISI:** Grain menentukan key upsert nanti (claim_id). Warehouse harus selalu diperbarui — apakah kita salin semuanya setiap hari?
- **DURASI:** 2,5 menit

### Slide 16 — Full load vs incremental load
_C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · Inti · 1,5 menit_

- **TUJUAN:** Peserta paham trade-off full vs incremental.
- **PENJELASAN:** Full load: baca semua data setiap kali. Sederhana, mudah dipulihkan, tetapi mahal untuk volume besar dan membebani sistem sumber. Incremental: hanya baca data baru atau berubah sejak proses terakhir yang sukses. Efisien, tetapi butuh mekanisme pencatat posisi (watermark) dan lebih rumit secara correctness.
- **VISUAL:** Contoh ilustratif: 1 juta baris, hanya 10 berubah. Full load memproses 1 juta; incremental memproses 10. Angka proyek nyata: full load awal V1 medium (130.760 baris di 11 tabel, 19 task SUCCESS). Lalu satu hari bisnis disimulasikan (2026-07-01): 35 klaim baru, 40 update klaim, 30 pembayaran baru — hanya itu yang diproses. fact_claim naik dari 16.666 ke 16.701.
- **CONTOH ASURANSI:** Rekonsiliasi premi harian cukup memproses pembayaran hari ini, bukan seluruh histori 18 bulan.
- **ISTILAH & PENEKANAN:** Full load, incremental load, change detection, source workload.
- **MISKONSEPSI UMUM:** 'Full load sudah usang.' Tidak — full load tetap dipakai untuk load awal, tabel kecil (products: 12 baris), atau pemulihan.
- **SUMBER ANGKA:** full load run full_20261202T064024_9fbede dan incremental run inc_20261202T064050_d2dacd (rerun inc_20261202T064052_8b9daa). Database Anda bisa menunjukkan angka lain bila sudah menjalankan simulasi tambahan — itu normal.
- **TRANSISI:** Bagaimana pipeline tahu data mana yang 'baru'? Dengan watermark. Kita bahas langkah demi langkah: konsep, ties, kode, safety lag, commit, idempotency, rekonsiliasi.
- **DURASI:** 1,5 menit

### Slide 17 — Watermark: remember where the last good run stopped
_C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · Inti · 1 menit_

- **TUJUAN:** Peserta memahami watermark sebagai bookmark posisi data, sebelum masuk ke jebakannya.
- **PEMBUKA:** Analogi: pembatas buku. Besok Anda lanjut membaca dari halaman setelah pembatas, bukan dari jam terakhir Anda membaca.
- **PENJELASAN:** Tabel ilustratif: run 1 membaca klaim 101–103; baris terakhir (103, 09:59:30) menjadi watermark. Run 2 hanya meminta baris setelah 09:59:30, sehingga hanya 104 dan 105 diproses. Di proyek watermark disimpan per tabel di monitoring.watermarks sebagai pasangan (last_updated_at, last_pk). Query naif di kanan bawah memakai timestamp saja — itulah yang akan kita perbaiki.
- **CONTOH:** Angka nyata dari proyek ada di slide berikutnya; slide ini sengaja memakai data kecil buatan.
- **PERTANYAAN KE PESERTA:** Kalau watermark adalah 'jam job terakhir berjalan', apa yang terjadi pada baris yang dibuat saat job sedang berjalan?
- **MISKONSEPSI UMUM:** 'Watermark = waktu eksekusi job.' Salah — watermark adalah posisi DATA terakhir yang terverifikasi.
- **TRANSISI:** Masalah pertama: banyak baris dengan updated_at yang sama persis (ties).
- **DURASI:** 1 menit

### Slide 18 — Ties: a timestamp-only watermark silently loses rows
_C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · Inti · 2 menit_

- **TUJUAN:** Peserta melihat dengan contoh kecil mengapa timestamp saja tidak cukup.
- **PEMBUKA:** Tunjuk kolom keempat: dua baris hilang, dan tidak ada error sama sekali. Itulah yang membuatnya berbahaya.
- **PENJELASAN:** Lima klaim punya updated_at yang sama. Run 1 berhenti setelah klaim 102 (misalnya karena 103–104 baru commit sesaat kemudian, atau batch dibaca per halaman). Query timestamp-only 'updated_at > 10:00:00' melewati semua baris 10:00:00 — 103 dan 104 hilang selamanya. Mengganti ke '>=' membaca ulang 101–102 (duplikat). Composite watermark menyimpan pasangan (updated_at, pk): baris dengan timestamp sama tetapi pk lebih besar tetap terambil, yang sudah diambil tidak terambil lagi. PostgreSQL mendukung row-value comparison: (a, b) > (x, y) artinya a > x, atau a = x dan b > y.
- **CONTOH:** Batch job malam di sistem klaim sering meng-update ratusan baris pada detik yang sama.
- **PERTANYAAN KE PESERTA:** Mengapa '>=' juga salah, walaupun tidak ada baris yang hilang?
- **MISKONSEPSI UMUM:** 'Ties jarang terjadi, abaikan saja.' Slide berikut menunjukkan ties nyata di data proyek.
- **TRANSISI:** Bagaimana etl.py menuliskannya, dan seberapa sering ties terjadi di data kita?
- **DURASI:** 2 menit

### Slide 19 — Composite watermark in etl.py: (updated_at, pk)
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

### Slide 20 — Safety lag: stop a few seconds before now()
_C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · Inti · 1,5 menit_

- **TUJUAN:** Peserta memahami mengapa extract berhenti beberapa detik sebelum 'sekarang' dan apa batasnya.
- **PEMBUKA:** Bayangkan transaksi yang sudah menulis updated_at = 10:00:06 tetapi belum commit saat kita membaca. Kita tidak melihatnya — kalau watermark melompat melewatinya, baris itu hilang.
- **PENJELASAN:** Timeline ilustratif: run mulai saat now() database = 10:00:08. upper = now() − 5 detik = 10:00:03. Baris di (W0, upper] diambil (hijau). Baris yang berubah dalam 5 detik terakhir (kuning) ditunda ke run berikutnya — tidak hilang, karena updated_at-nya lebih besar dari watermark baru. Transaksi pendek yang commit dalam 5 detik sudah terlihat saat batas atas tercapai. Batasnya: transaksi yang commit jauh lebih lambat dari 5 detik dengan updated_at lama tetap bisa tertinggal di belakang watermark (late-arriving data).
- **CONTOH:** Feed rumah sakit mengirim batch yang tertunda 48 jam dengan updated_at asli — safety lag 5 detik tidak menolong; perlu overlap re-read atau CDC.
- **PERTANYAAN KE PESERTA:** Kalau safety lag dinaikkan menjadi 1 jam, apa untung dan ruginya?
- **MISKONSEPSI UMUM:** 'Safety lag = jaminan tidak ada data terlambat.' Hanya mengurangi risiko untuk transaksi pendek.
- **TRANSISI:** Bagaimana upper dihitung di kode? Satu baris SQL dan satu nilai config.
- **DURASI:** 1,5 menit

### Slide 21 — Upper bound in code: one database clock, one config value
_C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · Inti · 1,5 menit_

- **TUJUAN:** Peserta bisa menjelaskan asal setiap komponen batas atas dan batasnya.
- **PEMBUKA:** Tiga baris kode, lima hal yang perlu dipahami.
- **PENJELASAN:** upper dihitung sekali per run di dalam transaksi role_session('msig_staging_processor'). now() berasal dari database (di PostgreSQL now() = waktu mulai transaksi), jadi semua tabel dibatasi titik waktu yang sama → snapshot konsisten antar tabel. safety_lag_seconds = 5 dibaca dari config. upper dipakai di WHERE setiap tabel dan disimpan di kolom upper_bound tabel monitoring.watermark_pending untuk audit. Baris yang lebih baru dari upper diambil run berikutnya. Batas: safety lag tidak menjamin semua late-arriving data tertangkap.
- **CARA MEMBACA KODE:** Baris 1: transaksi + role. Baris 2: SQL now() − interval. Baris 3: nilai lag dari CFG (config.yaml) sebagai bind parameter :s — bukan string yang digabung.
- **CONTOH:** Di Streamlit → D. End-to-End Pipeline Execution → Step 5–13 per Run ID, buka langkah incremental_extract untuk melihat upper_bound dan rows_extracted per tabel.
- **PERTANYAAN KE PESERTA:** Mengapa memakai jam database, bukan datetime.now() di Python?
- **MISKONSEPSI UMUM:** 'upper = waktu run selesai.' upper dihitung di awal extract dan sengaja mundur 5 detik.
- **TRANSISI:** Masalah yang tersisa: data yang benar-benar terlambat dan jam yang tidak sinkron.
- **DURASI:** 1,5 menit

### Slide 22 — Late data, overlap re-read and clock skew
_C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · Inti · 2 menit_

- **TUJUAN:** Peserta mengenal tiga sumber kehilangan data yang tidak diselesaikan composite watermark, dan pilihan mitigasinya.
- **PEMBUKA:** Docstring etl.py sendiri mencatat tiga failure mode: ties, late commits, clock skew. Ties sudah selesai; sekarang dua sisanya.
- **PENJELASAN:** Late-arriving data: baris dengan updated_at lebih tua dari watermark (transaksi panjang, feed tertunda) tidak akan pernah terbaca oleh (updated_at, pk) > watermark. Overlap re-read: strategi alternatif di kode (config pipeline.watermark_strategy: overlap) membaca ulang jendela updated_at > :wm_ts − overlap_minutes (10 menit). Baris yang terbaca ulang tidak menimbulkan dobel karena transform menyisakan versi terakhir per PK dan publish memakai upsert idempoten — biayanya membaca ulang setiap run. Default proyek tetap composite. Clock skew: bila beberapa server aplikasi menulis updated_at dengan jam berbeda beberapa detik, server berjam cepat bisa mendorong watermark melewati baris dari server berjam lambat. Proyek tidak menyelesaikan clock skew secara penuh (dicatat sebagai keterbatasan di docstring etl.py); mitigasi umum: timestamp dibuat database (satu jam), overlap window, atau CDC yang membaca urutan WAL.
- **CONTOH:** Feed klaim dari TPA tertunda 48 jam → overlap 10 menit pun tidak cukup; pilih CDC atau rekonsiliasi terhadap sumber per periode.
- **PERTANYAAN KE PESERTA:** Untuk feed yang sering terlambat beberapa menit, strategi mana yang Anda pilih dan mengapa?
- **MISKONSEPSI UMUM:** 'Rekonsiliasi akan menangkap baris yang terlewat saat extract.' Rekonsiliasi di proyek membandingkan staging vs warehouse, bukan sumber vs warehouse (lihat slide rekonsiliasi).
- **TRANSISI:** Setelah extract, kapan watermark baru boleh disimpan? Hanya setelah sukses.
- **DURASI:** 2 menit

### Slide 23 — Commit rule: the watermark moves only after success
_C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · Inti · 2,5 menit_

- **TUJUAN:** Peserta bisa menjelaskan watermark dan aturan commit-nya.
- **PENJELASAN:** Watermark = checkpoint yang mencatat sampai mana data sudah diproses DENGAN SUKSES. Di proyek disimpan di monitoring.watermarks per tabel sebagai pasangan (last_updated_at, last_pk). Saat extract, pipeline mengambil baris dengan (updated_at, pk) > (last_ts, last_pk) dan updated_at <= batas atas (now() − 5 detik, agar transaksi yang belum commit tidak terlewat). Watermark baru hanya DIUSULKAN (monitoring.watermark_pending). Baru setelah warehouse_publish dan reconciliation sukses, commit_watermark memindahkannya ke tabel resmi. Fungsi commit bahkan menolak jika dua task itu belum sukses.
- **VISUAL:** Lajur atas: jalur sukses. Lajur bawah: jalur gagal. Bukti nyata Scenario D: publish dipaksa gagal → run FAILED → watermark klaim tetap 2026-07-29 19:51:38+07 → tidak ada data setengah terpublikasi → safe rerun sukses → watermark maju ke 2026-07-30 19:54:16+07 dan fact_claim tetap tanpa duplikat (17.820 → 17.862 baris, semuanya claim_number unik). Evidence: 15_Execution_Evidence/11_scenarios/scenario_D.json (run gagal inc_20261211T072500_d59574, rerun inc_20261211T072539_be011c).
- **CONTOH ASURANSI:** Jika watermark maju padahal publish gagal, 40-an klaim hari itu tidak akan pernah diambil lagi — laporan klaim bulanan kurang tanpa ada yang sadar.
- **ISTILAH & PENEKANAN:** Checkpoint, proposed vs committed watermark, safety lag, safe rerun.
- **MISKONSEPSI UMUM:** 'Watermark = waktu terakhir job berjalan.' Salah — watermark adalah posisi DATA terakhir yang terverifikasi, bukan jam eksekusi.
- **PERTANYAAN KE PESERTA:** 'Apa yang terjadi pada run berikutnya bila watermark tetap W0?' Biarkan peserta menjawab dengan istilah 'extract ulang' dan 'upsert'.
- **TRANSISI:** Aturan ini ditegakkan oleh kode — slide berikut menunjukkan commit_watermark().
- **DURASI:** 2,5 menit

### Slide 24 — commit_watermark(): no success, no new watermark
_C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · Inti · 1,5 menit_

- **TUJUAN:** Peserta melihat bahwa aturan 'commit hanya setelah sukses' ditegakkan oleh kode, bukan oleh disiplin operator.
- **PEMBUKA:** 'Siapa yang menjamin watermark tidak maju setelah publish gagal?' Bukan Airflow — function ini sendiri.
- **PENJELASAN:** commit_watermark() menghitung di monitoring.task_runs apakah warehouse_publish DAN reconciliation berstatus SUCCESS untuk run ini. Bila tidak dua-duanya → RuntimeError, watermark tetap. Bila lolos, watermark usulan dari monitoring.watermark_pending di-upsert ke monitoring.watermarks, dengan syarat pasangan baru tidak lebih kecil dari yang lama (watermark tidak pernah mundur). Task commit_watermark juga ada di daftar NO_RETRY. Scenario D membuktikannya: publish dipaksa gagal → run FAILED → watermark klaim tetap 2026-07-29 19:51:38+07 → safe rerun SUCCESS → watermark maju ke 2026-07-30 19:54:16+07.
- **CARA MEMBACA KODE:** Baris 1–4: query guard (SQL dibungkus ulang agar muat; isinya sama). Baris 5–6: tolak bila hasil ≠ 2. Baris 7: komentar ringkasan INSERT … SELECT (dihilangkan). Baris 8–9: syarat ON CONFLICT — row-value comparison lagi, kali ini untuk mencegah mundur.
- **PERTANYAAN KE PESERTA:** Mengapa guard memeriksa reconciliation juga, bukan hanya warehouse_publish?
- **MISKONSEPSI UMUM:** 'Kalau run gagal, kita perlu menghapus data setengah jadi.' Publish berjalan dalam satu transaksi; data parsial tidak pernah terlihat, dan rerun cukup mengulang dari watermark lama.
- **TRANSISI:** Rerun mengulang batch yang sama. Mengapa tidak menimbulkan dobel? Idempotency.
- **DURASI:** 1,5 menit

### Slide 25 — Idempotency: running twice must give the same warehouse
_C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · Inti · 1,5 menit_

- **TUJUAN:** Peserta memahami idempotency dengan contoh, sebelum melihat SQL upsert.
- **PEMBUKA:** Tanya: 'Airflow me-retry task publish. Berapa kali klaim 501 muncul di laporan?'
- **PENJELASAN:** Idempotent = dijalankan berulang menghasilkan state akhir yang sama. Contoh ilustratif: INSERT biasa menambah baris setiap kali (dobel). UPSERT pada claim_id menyisipkan bila belum ada, memperbarui bila sudah ada — dan guard versi (source_updated_at) menolak salinan lama yang datang terlambat sehingga status APPROVED tidak tertimpa SUBMITTED. Grain fact_claim = satu baris per klaim; karena itu update status tidak menambah baris.
- **CONTOH:** Ini juga yang membuat strategi overlap aman: baris yang dibaca ulang hanya di-upsert ulang.
- **PERTANYAAN KE PESERTA:** Apa yang terjadi pada laporan klaim bulanan bila publish tidak idempoten dan Airflow me-retry 3 kali?
- **MISKONSEPSI UMUM:** 'Idempotent = exactly-once delivery.' Idempotency adalah sifat penulisan (sink); pesan boleh datang lebih dari sekali, hasilnya tetap sekali.
- **TRANSISI:** Lihat SQL upsert yang sebenarnya di warehouse.py dan buktinya.
- **DURASI:** 1,5 menit

### Slide 26 — Upsert: insert new, update newer, ignore older
_C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · Inti · 2 menit_

- **TUJUAN:** Peserta bisa membaca upsert yang membuat publish idempoten dan melihat buktinya.
- **PEMBUKA:** Ingat tabel klaim 501 tadi. Ini SQL yang mewujudkan kolom kanan.
- **PENJELASAN:** warehouse.publish() menjalankan daftar UPSERTS dalam satu transaksi dengan role msig_publisher. Untuk fact_claim: ambil baris stg_claims milik run ini yang VALID/WARNING dan bukan duplikat; bila claim_id sudah ada → UPDATE, tetapi hanya bila source_updated_at baru ≥ yang lama (versi lama yang terlambat tidak menimpa). Tiga lapis idempotency lain: load_raw dan transform menghapus dulu baris _run_id yang sama lalu menulis ulang; transform menyisakan versi terakhir per PK dalam batch; publish atomik. Evidence incremental run inc_20261202T064050_d2dacd: 75 baris klaim diekstrak (35 klaim baru + 40 update), 1 dikarantina, 74 dipublikasikan; fact_claim 16.666 → 16.701 (+35 = hanya klaim baru). Rerun inc_20261202T064052_8b9daa: 0 baris diekstrak, fact_claim tetap 16.701, total amount sama (idempotent: true).
- **CARA MEMBACA KODE:** Baris 4: hanya baris lolos kualitas yang dipublikasikan. Baris 5 (sorot): ON CONFLICT pada grain key. Baris 6 (sorot): guard versi — inilah yang membuat urutan kedatangan tidak penting.
- **CONTOH:** Streamlit → D. End-to-End Pipeline Execution → Pipeline & Rekonsiliasi memperlihatkan run dan jumlah baris per run.
- **PERTANYAAN KE PESERTA:** Mengapa 40 update klaim tidak menambah jumlah baris fact_claim?
- **MISKONSEPSI UMUM:** 'Dedup cukup di warehouse.' Dedup terjadi di beberapa lapis: transform (per PK), DQ rule duplikat (claim_number), dan upsert.
- **TRANSISI:** Idempotent saja belum cukup: kita juga harus membuktikan tidak ada baris yang hilang di perjalanan.
- **DURASI:** 2 menit

### Slide 27 — Reconciliation: every extracted row is accounted for
_C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · Inti · 2 menit_

- **TUJUAN:** Peserta bisa membaca tabel rekonsiliasi, tahu formulanya dari kode, dan tahu batasnya.
- **PEMBUKA:** Status SUCCESS hanya berarti tidak ada error. Rekonsiliasi menjawab: ke mana perginya setiap baris?
- **PENJELASAN:** warehouse.reconcile() berjalan untuk 4 tabel (customers, policies, premium_payments, claims). Per tabel: staged = jumlah baris stg_* run ini; extracted_count = distinct PK di raw_* (harus sama dengan staged); expected = staged − quarantined − duplicates; published = baris warehouse dengan loaded_run_id = run ini. PASS bila difference = 0, raw = staged, dan total amount staged valid = amount warehouse (selisih < 0,01). Hasil ditulis ke monitoring.reconciliation; ada FAIL → RuntimeError → commit_watermark tidak berjalan. Angka nyata full load run full_20261202T064024_9fbede: claims 17.191 = 16.666 published + 374 quarantined + 151 duplicates. Quarantined = gagal rule ERROR/CRITICAL (staging.quarantine); duplicates = ditandai rule dedup, misalnya claim_number yang dikirim dua kali. Batas penting: source_count disimpan untuk audit tetapi tidak dibandingkan, jadi rekonsiliasi membuktikan tidak ada yang hilang SETELAH extract; kelengkapan extract dijaga oleh watermark (dan idealnya rekonsiliasi terhadap sumber per periode).
- **CONTOH:** Incremental run inc_20261202T064050_d2dacd: claims 75 = 74 + 1 + 0, PASS. Database Anda (run lebih baru) bisa menunjukkan angka lain — bacalah dengan formula yang sama.
- **PERTANYAAN KE PESERTA:** Kalau difference = 0 tetapi amount berbeda, apa kemungkinan penyebabnya?
- **MISKONSEPSI UMUM:** 'Rekonsiliasi PASS = tidak ada data sumber yang terlewat.' Tidak — lihat kotak merah.
- **TRANSISI:** Mari rangkum semua jebakan incremental dan kontrolnya dalam satu tabel.
- **DURASI:** 2 menit

### Slide 28 — Incremental pitfalls and the control for each (recap)
_C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · Inti · 1 menit_

- **TUJUAN:** Merangkum section C dalam satu tabel masalah → kontrol → lokasi kode → status.
- **PEMBUKA:** Minta peserta menutup kolom 'Control' dan menebaknya dari kolom 'Problem'.
- **PENJELASAN:** Ties → composite watermark (default). Late commit pendek → batas atas now() − 5 detik (mitigasi, bukan jaminan). Data lebih tua dari watermark → overlap re-read (opsional di config) atau CDC (kode ada, tidak dieksekusi karena Docker tidak tersedia). Clock skew → tidak diselesaikan penuh; keterbatasan yang didokumentasikan. Rerun/redelivery → upsert idempoten + dedup, terbukti rerun 0 baris. Batch gagal → commit setelah publish + reconcile, terbukti Scenario D. Catatan istilah: watermark di stream processing (event-time watermark, Dataflow/Flink) adalah konsep berbeda.
- **PERTANYAAN KE PESERTA:** Kontrol mana yang menurut Anda paling sering dilupakan di pipeline buatan sendiri?
- **MISKONSEPSI UMUM:** 'Satu kontrol cukup.' Setiap kontrol menutup satu kelas masalah; mereka saling melengkapi.
- **TRANSISI:** Sebelum demo, pastikan kita tahu DI MANA setiap perintah dijalankan.
- **DURASI:** 1 menit

### Slide 29 — Where does it run? A .py file is not always a CLI
_C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · Inti · 1 menit_

- **TUJUAN:** Peserta tahu di mana setiap perintah dijalankan dan di mana output diperiksa.
- **PEMBUKA:** 'Semua file ini .py — apakah semuanya dijalankan dari terminal?' Tidak.
- **PENJELASAN:** TERMINAL / CLI: program sekali jalan (step04, step05, run_streaming_demo.py, cek.py) dari root repo dengan venv aktif (atau .venv/bin/python). VS CODE: membaca kode inti (msig_de/etl.py — referensi, jangan diedit) dan mengedit file latihan. DATABASE CLIENT: query read-only (psql, DBeaver, atau Streamlit DB Explorer). STREAMLIT UI: aplikasi Python yang menghasilkan GUI web; berjalan sebagai persistent service di 127.0.0.1:8501 (make app). AIRFLOW UI: scheduler adalah persistent service; DAG adalah scheduled task yang memanggil function pipeline yang sama.
- **CONTOH:** msig_de/etl.py tidak pernah dijalankan langsung — ia library yang dipanggil oleh step05, Airflow, dan Streamlit Execution Control.
- **PERTANYAAN KE PESERTA:** Kalau Streamlit mati, apakah pipeline Airflow ikut berhenti? Mengapa?
- **MISKONSEPSI UMUM:** 'Streamlit = backend pipeline.' Streamlit hanya membaca monitoring tables dan menjalankan perintah allowlist; pipeline tetap msig_de.pipeline.
- **TRANSISI:** Sekarang demo: incremental run, rerun, dan watermark.
- **DURASI:** 1 menit

### Slide 30 — Demo: incremental run, rerun and watermark commit
_C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · Inti · 4 menit (demo trainer)_

- **TUJUAN:** Mendemonstrasikan incremental, idempotency, dan commit watermark secara langsung.
- **PEMBUKA:** Kita buktikan tiga klaim dari section C dengan satu perintah.
- **PENJELASAN:** Langkah 1–2: tunjukkan docstring step05 dan baris composite/upper di etl.py. Langkah 3: jalankan dari root repo. PERHATIAN: --simulate 1 menulis 1 hari bisnis ke schema source dan memajukan source.simulation_clock (tidak bisa di-undo tanpa mengulang M1.1) — lakukan sekali sebagai demo trainer. Langkah 4: baca JSON — simulated (klaim baru, update, pembayaran), before/after fact_claim_rows, rerun_extracted harus 0, idempotent true, watermarks_after berisi committed_run_id rerun. Langkah 5: query monitoring.watermarks dan jalankan cek.py M1 (baris 'Incremental load SUCCESS', 'Rerun idempoten', 'Watermark ter-commit'). Langkah 6: Streamlit → D. End-to-End Pipeline Execution → Pipeline & Rekonsiliasi untuk tabel rekonsiliasi dan watermark. Langkah 7: lanjut ke latihan M1.4.
- **CONTOH:** Expected output (contoh dari evidence 2 Des 2026, angka Anda berbeda): before 16.666 → after 16.701 → after_rerun 16.701; rerun_extracted 0; idempotent true.
- **PERTANYAAN KE PESERTA:** Sebelum menekan Enter: tebak, berapa baris yang diekstrak oleh rerun?
- **MISKONSEPSI UMUM:** 'Angka harus sama dengan slide.' Angka bergantung pada jam simulasi database Anda; yang harus sama adalah polanya (rerun 0, idempotent true, rekonsiliasi PASS).
- **TRANSISI:** Uji pemahaman section C.
- **DURASI:** 4 menit (demo trainer)

### Slide 31 — Knowledge check: incremental load and watermark
_C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · Inti · 3 menit_

- **TUJUAN:** Mengecek pemahaman section C (watermark, safety lag, idempotency, rekonsiliasi).
- **PEMBUKA:** Diskusi berpasangan 2 menit, lalu minta jawaban dari beberapa pasangan.
- **PENJELASAN:** Pertanyaan menguji pemahaman, bukan hafalan. Kunci jawaban dan pembahasan ada di M1_Trainer_Teaching_Guide.md bagian Knowledge check (trainer only).
- **PERTANYAAN KE PESERTA:** Minta peserta menunjuk slide/kode yang mendukung jawabannya.
- **TRANSISI:** Section D: batch vs streaming.
- **DURASI:** 3 menit

### Slide 32 — Batch vs streaming: two processing models
_D. BATCH AND STREAMING · Inti · 2 menit_

- **TUJUAN:** Peserta melihat batch dan streaming sebagai model pemrosesan, bukan nama tool.
- **PENJELASAN:** Batch: data dikumpulkan dulu, lalu diproses pada jadwal tertentu sebagai dataset terbatas (bounded) — misalnya semua klaim hari kemarin diproses jam 01.00. Streaming: data diproses terus-menerus begitu event datang (unbounded), latensi detik atau milidetik.
- **VISUAL:** Timeline atas: titik-titik event menumpuk dalam ember, lalu diproses sekali. Timeline bawah: setiap titik langsung diproses.
- **CONTOH ASURANSI:** Batch: laporan klaim harian, rekonsiliasi premi harian, performa polis bulanan. Streaming: monitoring klaim near-real-time, monitoring transaksi, sinyal risiko fraud, dashboard operasional.
- **ISTILAH & PENEKANAN:** Bounded vs unbounded, latency, freshness, micro-batch.
- **MISKONSEPSI UMUM:** 'Real-time selalu lebih baik.' Untuk laporan bulanan ke manajemen, real-time tidak menambah nilai tetapi menambah biaya dan kompleksitas.
- **TRANSISI:** Mari bandingkan secara sistematis, termasuk angka dari proyek.
- **DURASI:** 2 menit

### Slide 33 — Choose by business need, not by fashion
_D. BATCH AND STREAMING · Inti · 2 menit_

- **TUJUAN:** Peserta mampu memilih model pemrosesan berdasarkan kebutuhan.
- **PENJELASAN:** Batch: trigger jadwal, latensi menit–jam, kompleksitas rendah, recovery dengan rerun. Streaming: trigger event, latensi milidetik–detik, kompleksitas tinggi (broker, offset, schema evolution), recovery dengan replay dari offset. CDC: menangkap semua commit termasuk DELETE dari log database, latensi detik, butuh konfigurasi database khusus.
- **VISUAL:** Angka nyata dari demo LOCAL_LOG (15_Execution_Evidence/04_streaming/streaming_demo_results.json, run 2026-12-12): p50 ≈ 30 ms, p95 ≈ 59 ms untuk 100 event (25 event/detik, consumer poll 50 ms). Batch pipeline incremental: durasi run p50 ≈ 1,2 detik (58 run incremental SUCCESS), tetapi freshness ditentukan jadwal: hourly ≈ 3.601 detik, daily ≈ 86.401 detik (interval + durasi run). Tekankan: demo ini memakai log lokal sebagai pengganti Kafka, bukan Kafka sungguhan, dan angka berasal dari satu run di mesin build.
- **CONTOH ASURANSI:** Fraud signal pada klaim baru mungkin butuh menit; laporan kinerja produk cukup harian.
- **ISTILAH & PENEKANAN:** Freshness, latency, operational complexity, total cost of ownership.
- **MISKONSEPSI UMUM:** 'Batch berarti lambat memproses.' Batch bisa cepat diproses; yang lambat adalah freshness karena menunggu jadwal.
- **PERTANYAAN PESERTA:** 'Kapan memilih streaming?' — Jawab: ketika nilai bisnis turun drastis jika data terlambat (fraud, operasional), dan tim siap mengoperasikan kompleksitasnya.
- **TRANSISI:** Streaming bekerja dengan event. Apa bedanya event dengan data di tabel?
- **DURASI:** 2 menit

### Slide 34 — Database state vs event
_D. BATCH AND STREAMING · Inti · 1,5 menit_

- **TUJUAN:** Membangun intuisi event sebelum masuk Kafka.
- **PENJELASAN:** Urutan penjelasan: transaksi → event. Database state = kondisi saat ini (stok = 99). Event = catatan bahwa sesuatu terjadi (stok berubah dari 100 menjadi 99 karena penjualan, jam 10.15). State hanya menyimpan hasil akhir; event menyimpan perubahan dan konteksnya. Business event dibuat aplikasi dengan makna bisnis ('ClaimApproved'). Database change event dibuat dari log database ('UPDATE baris claims id 18002').
- **VISUAL:** Contoh asuransi diambil dari sampel pesan CDC di proyek (ditulis manual, bukan dari connector live): klaim 18002 berubah dari SUBMITTED ke UNDER_ASSESSMENT, op = 'u'.
- **CONTOH ASURANSI:** Event bisa membawa datanya sendiri (payload) sehingga consumer tidak perlu query balik ke database.
- **ISTILAH & PENEKANAN:** State, event, payload, before/after image.
- **MISKONSEPSI UMUM:** 'Event = log teks.' Event adalah record terstruktur dengan key, value, timestamp.
- **TRANSISI:** Siapa yang mengirim, menyimpan, dan membaca event? Producer, Kafka, Consumer.
- **DURASI:** 1,5 menit

### Slide 35 — Producer → Kafka → Consumer
_D. BATCH AND STREAMING · Inti · 2,5 menit_

- **TUJUAN:** Peserta bisa menjelaskan apa yang diterima, disimpan, dan dibaca Kafka.
- **PENJELASAN:** Urutan: Producer → Kafka → Consumer. Producer = aplikasi/connector yang menulis event. Kafka = platform event streaming yang menerima, menyimpan secara durable, dan menyediakan event. Topic = 'folder' bernama untuk event sejenis (di proyek: insurance.claims.events, 3 partition). Partition = topic dipecah agar bisa diproses paralel; event dengan key yang sama masuk partition yang sama sehingga urutannya terjaga per key. Offset = nomor urut event di dalam partition — seperti nomor halaman. Consumer group = sekelompok consumer yang berbagi pekerjaan membaca satu topic. Retention = berapa lama event disimpan; event TIDAK dihapus setelah dibaca, sehingga bisa di-replay dari offset tertentu.
- **VISUAL:** Analogi: Kafka seperti buku log bernomor halaman, bukan kotak surat yang kosong setelah dibaca. Dua consumer group membaca topic yang sama secara independen (misalnya tim monitoring dan tim data warehouse).
- **CONTOH ASURANSI:** Event perubahan status klaim dibaca oleh consumer dashboard operasional dan sekaligus oleh consumer yang menulis ke staging.
- **ISTILAH & PENEKANAN:** Topic, partition, offset, consumer group, retention, replay, ordering per partition.
- **MISKONSEPSI UMUM:** 'Kafka adalah database' atau 'Kafka membersihkan data.' Kafka menyimpan dan mendistribusikan event; cleansing, transformasi, dan update ke database target dikerjakan consumer atau stream processor.
- **PERTANYAAN PESERTA:** 'Apakah Kafka dijalankan di proyek?' — Jawab: kode Kafka mode ada tetapi belum dieksekusi karena Docker tidak terpasang. Yang dijalankan adalah LOCAL_LOG: pengganti lokal berbasis file dengan topic/partition/offset untuk mendemokan konsepnya.
- **TRANSISI:** Sekarang petakan empat peran ini ke file nyata di proyek.
- **DURASI:** 2,5 menit

### Slide 36 — Producer → Broker → Consumer → Destination in our code
_D. BATCH AND STREAMING · Inti · 2 menit_

- **TUJUAN:** Peserta bisa memetakan Producer, Broker, Consumer, dan Destination ke file nyata dan tahu siapa memproses event.
- **PEMBUKA:** Empat kata yang sering dipakai tanpa definisi. Kita beri setiap kata satu file.
- **PENJELASAN:** Producer (producer.py, send/relay_outbox): menulis event ke broker dengan key = aggregate_id — key yang sama selalu masuk partition yang sama (zlib.crc32(key) % 3 di local_log.py), sehingga urutan per klaim terjaga. Broker: di demo LocalLog (local_log.py) — pengganti lokal Kafka berbasis file JSONL per partition, offset = nomor baris; Kafka asli ada di kafka_client.py tetapi tidak dijalankan (tidak ada Docker). Broker hanya menyimpan dan menyediakan event; ia tidak memproses. Consumer (consumer.py, LocalConsumer.poll): membaca mulai offset yang sudah di-commit, memvalidasi event (event_contract.py), menulis ke destination, lalu commit offset. Destination: staging.stream_claim_events (PK event_id). Offset per consumer group disimpan di staging.stream_consumer_offsets; record invalid ke file DLQ.
- **CONTOH:** Yang memproses event adalah consumer, bukan broker.
- **PERTANYAAN KE PESERTA:** Kalau dua consumer group membaca topic yang sama, apakah mereka saling mengganggu offset?
- **MISKONSEPSI UMUM:** 'Broker membersihkan atau mengubah data.' Tidak — itu pekerjaan consumer atau stream processor.
- **TRANSISI:** Kapan tepatnya consumer commit offset? Itu menentukan apa akibat crash.
- **DURASI:** 2 menit

### Slide 37 — Consumer offset: commit after writing, not before
_D. BATCH AND STREAMING · Inti · 2 menit_

- **TUJUAN:** Peserta memahami consumer offset dan mengapa urutan write → commit menentukan loss vs duplicate.
- **PEMBUKA:** Offset = nomor halaman terakhir yang sudah Anda baca dan catat. Kapan Anda menulis nomor itu di buku catatan: sebelum atau sesudah menyalin isinya?
- **PENJELASAN:** Consumer offset = posisi berikutnya yang akan dibaca consumer group di setiap partition. Bila offset di-commit SEBELUM data ditulis lalu crash, event yang belum ditulis tidak akan dibaca lagi → hilang (at-most-once). Kode proyek commit SETELAH semua record partition ditulis (consumer.py baris 135): crash di antaranya membuat event dikirim ulang (at-least-once), dan INSERT … ON CONFLICT (event_id) DO NOTHING membuang duplikatnya — hasil efektif sekali. Mode Kafka (kafka_client.py) sama: enable.auto.commit = False dan c.commit(asynchronous=False) setelah handle_batch menulis ke PostgreSQL; producer Kafka dikonfigurasi idempotent (enable.idempotence, acks=all).
- **CARA MEMBACA KODE:** Baris 2: sink idempoten. Baris 4–5: rowcount 0 berarti event sudah ada → dihitung duplicates_skipped. Baris 8: commit offset berikutnya = offset terakhir + 1, setelah loop write selesai.
- **PERTANYAAN KE PESERTA:** Mengapa at-least-once + sink idempoten lebih mudah dicapai daripada exactly-once murni?
- **MISKONSEPSI UMUM:** 'Event dihapus dari broker setelah dibaca.' Tidak — offset hanya posisi; event tetap ada sesuai retention, sehingga replay mungkin.
- **TRANSISI:** Apakah ini benar-benar bekerja? Lihat hasil crash test yang dieksekusi.
- **DURASI:** 2 menit

### Slide 38 — Crash test evidence: no loss, no duplicates (local log)
_D. BATCH AND STREAMING · Inti · 2 menit_

- **TUJUAN:** Peserta membaca bukti nyata bahwa commit-after-write + sink idempoten bekerja.
- **PEMBUKA:** Ini bukan simulasi di slide — angka dari run_streaming_demo.py yang dieksekusi 12 Desember 2026.
- **PENJELASAN:** Producer menulis 3.818 event dari outbox + 60 event v1 + 5 event v2 = 3.883 event valid unik, ditambah 1 event invalid, 1 record poison (bukan JSON), dan 3 duplikat retry producer. Consumer di-crash setelah 40 record: 40 baris sudah di tabel, offset belum di-commit (0/0/0). Restart: membaca 3.888 record dari awal, 3.843 baru disisipkan, 43 duplikat dibuang (40 redelivery + 3 retry), 2 ke DLQ; total 3.883 = ekspektasi. Replay dari earliest: 0 baris baru. Semua 8 check bernilai true dan dibaca oleh cek.py M1. Label penting: LOCAL_LOG adalah pengganti lokal Kafka, bukan Kafka.
- **CONTOH:** Latensi dari run yang sama: p50 30,2 ms, p95 59,0 ms untuk 100 event (lihat slide 'Choose by business need').
- **PERTANYAAN KE PESERTA:** Dari angka restart, bagaimana Anda tahu tidak ada event yang hilang?
- **MISKONSEPSI UMUM:** 'Duplikat di log = duplikat di tabel.' Duplikat di log wajar (at-least-once); tabel tetap unik karena PK event_id.
- **TRANSISI:** Dari mana event outbox itu berasal? Pola transactional outbox.
- **DURASI:** 2 menit

### Slide 39 — Approach 1: application event streaming
_D. BATCH AND STREAMING · Inti · 2 menit_

- **TUJUAN:** Peserta memahami cara aplikasi menghasilkan event dan risiko konsistensinya.
- **PENJELASAN:** Aplikasi klaim secara eksplisit mempublikasikan event bisnis, misalnya ClaimSubmitted dengan payload yang dipilih aplikasi. Kelebihan: makna bisnis jelas. Kekurangan: perlu perubahan kode aplikasi. Masalah dual write: aplikasi menulis ke database LALU publish ke Kafka. Jika crash di antaranya, database dan stream tidak konsisten. Transactional outbox: baris bisnis dan baris outbox ditulis dalam SATU transaksi; relay terpisah membaca outbox yang sudah commit dan mempublikasikannya. Consumer melakukan dedup berdasarkan event_id.
- **VISUAL:** Bukti proyek (LOCAL_LOG, bukan Kafka): relay outbox mengirim 3.818 event (8 panggilan: 7 × 500 + 318); ditambah 60 + 5 event sintetis = 3.883 event valid unik. Consumer di-crash setelah 40 record, restart → 43 duplikat di-skip (40 redelivery + 3 retry producer), 2 masuk DLQ (1 invalid schema, 1 tidak bisa di-parse), total 3.883 baris sesuai ekspektasi — tidak ada yang hilang, tidak ada duplikat.
- **CONTOH ASURANSI:** Simulator proyek menulis klaim baru dan outbox_events dalam satu transaksi.
- **ISTILAH & PENEKANAN:** Dual write, transactional outbox, relay, at-least-once, idempotent consumer, DLQ.
- **MISKONSEPSI UMUM:** 'Kirim ke Kafka setelah commit sudah aman.' Crash di antara dua langkah tetap bisa menghilangkan event.
- **TRANSISI:** Mari bedah outbox ini komponen per komponen di kode proyek.
- **DURASI:** 2 menit

### Slide 40 — Transactional outbox in our code, component by component
_D. BATCH AND STREAMING · Inti · 2 menit_

- **TUJUAN:** Peserta bisa menjelaskan transactional outbox dari kode proyek, komponen demi komponen.
- **PEMBUKA:** Masalahnya dual write: tulis ke DB lalu kirim event — crash di tengah membuat keduanya tidak sepakat.
- **PENJELASAN:** (1) msig_de/simulator.py simulate_batch membuka satu transaksi (get_engine().begin()); setiap tulisan bisnis memanggil _outbox(conn, …) dengan koneksi yang sama sehingga baris klaim dan baris source.outbox_events commit atau rollback bersama. (2) producer.py relay_outbox membaca outbox yang sudah commit setelah progress marker dengan composite key (created_at, event_id), ORDER BY, LIMIT 500 — pola composite watermark yang sama dengan section C. (3) Relay mengirim event dengan key aggregate_id, lalu menyimpan progress di staging.stream_outbox_relay_progress (demo tidak pernah menulis ke schema source). (4) Bila relay crash setelah mengirim tetapi sebelum progress tersimpan, event dikirim ulang (at-least-once) dan consumer membuangnya via event_id. Evidence: 3.818 event dalam 8 panggilan relay, 3.818 event_id unik di sink (check outbox_relay_resumes_without_rerelay = true).
- **CONTOH:** Simulasi 1 hari bisnis 2026-07-01 menghasilkan 105 outbox event (35 klaim baru + 40 perubahan status + 30 pembayaran) — evidence incremental_inc_20261202T064050_d2dacd.json.
- **PERTANYAAN KE PESERTA:** Mengapa relay menyimpan progress di tabel sendiri, bukan meng-update kolom published_at di source?
- **MISKONSEPSI UMUM:** 'Outbox menjamin exactly-once.' Outbox menjamin tidak ada event yang HILANG; duplikat tetap mungkin dan ditangani consumer idempoten.
- **TRANSISI:** Bagaimana bila aplikasi tidak bisa diubah sama sekali? Change Data Capture.
- **DURASI:** 2 menit

### Slide 41 — Approach 2: Change Data Capture with Debezium
_D. BATCH AND STREAMING · Inti · 3 menit_

- **TUJUAN:** Peserta memahami CDC sebagai mekanisme dan Debezium sebagai alatnya.
- **PENJELASAN:** CDC = Change Data Capture, cara menangkap setiap perubahan database. Debezium = salah satu tool open-source yang mengimplementasikan CDC. Alurnya: aplikasi menulis ke PostgreSQL seperti biasa → PostgreSQL mencatat perubahan di write-ahead log (WAL) → dengan logical decoding (wal_level = logical, replication slot, plugin pgoutput) Debezium membaca perubahan yang sudah commit → mengirim event ke topic Kafka (default satu topic per tabel) → consumer memprosesnya. Pertama kali, Debezium mengambil snapshot konsisten (op = 'r'), setelah itu menangkap perubahan: c = insert, u = update, d = delete.
- **VISUAL:** JSON berisi before dan after. Before lengkap hanya jika tabel diset REPLICA IDENTITY FULL; dengan DEFAULT, before hanya berisi primary key. Ini contoh yang ditulis manual di proyek (03_update.json), bukan hasil connector live.
- **CONTOH ASURANSI:** Status klaim berubah tanpa aplikasi klaim perlu diubah sedikit pun — CDC menangkapnya dari log database.
- **ISTILAH & PENEKANAN:** WAL, logical decoding, replication slot, snapshot, op codes, before/after image, REPLICA IDENTITY.
- **MISKONSEPSI UMUM:** 'Kafka dan Debezium itu sama.' Debezium menangkap perubahan (producer khusus); Kafka menyimpan dan mendistribusikan event. Kafka tidak membaca log database.
- **PERTANYAAN PESERTA:** 'Risiko operasionalnya apa?' — Jawab: replication slot yang ditinggalkan menahan WAL sehingga disk bisa penuh; mengubah wal_level butuh restart. Karena itu proyek tidak mengubah PostgreSQL bersama dan menyiapkan container postgres-cdc khusus (belum dieksekusi). Status di proyek: konfigurasi connector SYNTAX_CHECKED_ONLY; parser event diuji dengan sampel manual.
- **TRANSISI:** Bagaimana consumer CDC di proyek memproses envelope ini? Lihat debezium_consumer.py.
- **DURASI:** 3 menit

### Slide 42 — CDC consumer in our code: parse, then apply by LSN
_D. BATCH AND STREAMING · Inti · 2 menit_

- **TUJUAN:** Peserta memahami bagaimana consumer CDC mengubah envelope Debezium menjadi state tabel yang benar.
- **PEMBUKA:** Debezium mengirim before/after untuk setiap perubahan. Siapa yang memutuskan baris mana yang menang?
- **PENJELASAN:** parse_change() mengubah pesan Debezium menjadi ChangeEvent: op (c insert, u update, d delete, r snapshot read), before/after, key, dan metadata source termasuk LSN (posisi di WAL) dan txId. apply_change() menerapkan ke mirror per primary key: pesan None (tombstone setelah delete, untuk log compaction) diabaikan; bila LSN event ≤ LSN yang sudah diterapkan dan bukan snapshot → STALE_OR_DUPLICATE_SKIPPED (redelivery at-least-once atau urutan tertukar tidak merusak state); op d → hapus; selain itu upsert. Evidence: 6 sampel buatan tangan (bukan dari connector live) menghasilkan aksi seperti tabel, termasuk 04_update_redelivered yang dilewati. Status: connector config SYNTAX_CHECKED_ONLY; Kafka + Debezium BLOCKED_BY_INFRASTRUCTURE.
- **CARA MEMBACA KODE:** Kode disederhanakan untuk slide: pemeriksaan 'lsn is not None' dihilangkan. Baris 5–7 (sorot): guard LSN — padanan CDC dari guard source_updated_at di upsert warehouse. Mode Kafka (run_kafka) commit offset per pesan SETELAH apply.
- **CONTOH:** Jalankan sendiri (read-only, tanpa database): python 04_Data_Engineering_Fundamentals/streaming/cdc/debezium_consumer.py --samples
- **PERTANYAAN KE PESERTA:** Masalah watermark mana di section C yang hilang bila kita membaca WAL, bukan updated_at?
- **MISKONSEPSI UMUM:** 'Debezium = Kafka.' Debezium membaca WAL dan bertindak sebagai producer; Kafka menyimpan event.
- **TRANSISI:** Bandingkan CDC dengan application events, dan arsitektur hibrida.
- **DURASI:** 2 menit

### Slide 43 — CDC vs application events, and hybrid architecture
_D. BATCH AND STREAMING   ·   OPTIONAL · Opsional · 2 menit (opsional)_

- **TUJUAN:** Peserta bisa memilih pendekatan integrasi dan memahami arsitektur hibrida.
- **PENJELASAN:** Application events: membawa makna bisnis, perlu ubah aplikasi, payload dikontrol aplikasi. CDC: tidak perlu ubah aplikasi, menangkap semua perubahan termasuk DELETE, tetapi isinya adalah perubahan baris tabel (makna bisnis harus disimpulkan) dan bergantung pada struktur database sumber. Privasi: CDC bisa ikut mengalirkan kolom PII jika tidak difilter.
- **VISUAL:** Timeline hibrida (ilustratif): data historis tiba lewat batch dengan delay 48 jam; data terbaru tiba lewat stream. Titik serah terima ditentukan watermark: stream mengisi sejak watermark terakhir, batch kemudian merekonsiliasi dan menggantikan versi sementara. Dedup berbasis key mencegah double counting.
- **CONTOH ASURANSI:** Dashboard klaim operasional: angka hari ini dari stream (provisional), angka resmi dari batch setelah rekonsiliasi.
- **ISTILAH & PENEKANAN:** Hybrid architecture, provisional vs reconciled numbers.
- **TRANSISI:** Mari lihat demo streaming yang benar-benar dieksekusi, lalu uji pemahaman.
- **DURASI:** 2 menit (opsional)

### Slide 44 — Demo: streaming crash, restart and replay
_D. BATCH AND STREAMING · Inti · 4 menit (demo trainer)_

- **TUJUAN:** Mendemonstrasikan streaming lokal end-to-end beserta crash, restart, dan replay.
- **PEMBUKA:** Kita akan sengaja 'membunuh' consumer di tengah jalan dan melihat apakah ada data hilang atau dobel.
- **PENJELASAN:** Langkah 1–2: tunjukkan urutan skenario di docstring dan baris commit-after-write di consumer.py. Langkah 3: jalankan dari root repo. Demo mereset HANYA tabel demo staging.stream_* dan folder 13_Infrastructure/runtime/stream_log/, membaca source.outbox_events read-only, dan menulis evidence 15_Execution_Evidence/04_streaming/streaming_demo_results.json. Langkah 4: baca blok crash (offset 0/0/0), restart_after_crash (duplicates_skipped > 0), replay_from_earliest (inserted 0), streaming_latency, checks. Langkah 5: count(*) harus sama dengan count(DISTINCT event_id) untuk topic insurance.claims.events; cek.py M1 menampilkan 'Demo streaming dijalankan … 8/8 cek'. Langkah 6: interpretasi. Langkah 7 opsional: parser CDC dengan sampel.
- **CONTOH:** Expected output (contoh run 12 Des 2026): rows 3.883 = expected_valid_unique_events, 43 duplikat di-skip, replay inserted 0, p50 ≈ 30 ms. Jumlah event bergantung pada isi outbox di database Anda.
- **PERTANYAAN KE PESERTA:** Setelah demo: apa yang harus berubah di kode agar demo ini kehilangan data?
- **MISKONSEPSI UMUM:** 'Ini Kafka.' Ini LOCAL_LOG — pengganti lokal dengan konsep yang sama (topic, partition, offset).
- **TRANSISI:** Uji pemahaman section D.
- **DURASI:** 4 menit (demo trainer)

### Slide 45 — Knowledge check: streaming, offsets, outbox and CDC
_D. BATCH AND STREAMING · Inti · 3 menit_

- **TUJUAN:** Mengecek pemahaman producer/broker/consumer, offset, outbox, dan CDC.
- **PEMBUKA:** Gunakan diagram slide 'Producer → Broker → Consumer → Destination' sebagai alat bantu menjawab.
- **PENJELASAN:** Kunci jawaban dan pembahasan ada di M1_Trainer_Teaching_Guide.md bagian Knowledge check (trainer only).
- **PERTANYAAN KE PESERTA:** Untuk Q2, minta peserta menyebut angka dari slide crash test.
- **TRANSISI:** Section E: orkestrasi — siapa yang menjalankan semua task ini sesuai urutan dan jadwal?
- **DURASI:** 3 menit

### Slide 46 — Why do we need orchestration?
_E. ORCHESTRATION BASICS · Inti · 2 menit_

- **TUJUAN:** Peserta merasakan masalah sebelum mengenal Airflow.
- **PENJELASAN:** Urutan Airflow sesuai petunjuk: masalah orkestrasi → Task → Dependency → DAG → eksekusi & monitoring. Mulai dari skenario: seorang Data Engineer punya tujuh script. Tanyakan ke peserta: mana yang jalan dulu? mana yang bisa paralel? jika extract klaim gagal, apakah load tetap jalan? bagaimana retry? bagaimana menjalankan tiap hari? bagaimana tahu semuanya sukses?
- **VISUAL:** Kiri: cara manual — cron, urutan di kepala engineer, cek log satu-satu. Kanan: orkestrasi — urutan eksplisit, paralel jika aman, berhenti jika upstream gagal, retry otomatis, status terlihat.
- **CONTOH ASURANSI:** Jika extract klaim gagal tetapi refresh mart tetap jalan, dashboard pagi akan menampilkan klaim kemarin seolah lengkap.
- **ISTILAH & PENEKANAN:** Dependency, retry, schedule, visibility.
- **PERTANYAAN PESERTA:** Ajak peserta berbagi: berapa banyak job di tempat mereka masih bergantung pada cron?
- **TRANSISI:** Mari bedakan automation, scheduling, dan orchestration.
- **DURASI:** 2 menit

### Slide 47 — Orchestration coordinates; it does not process
_E. ORCHESTRATION BASICS · Inti · 2,5 menit_

- **TUJUAN:** Peserta tahu batas peran Airflow.
- **PENJELASAN:** Automation: satu script berjalan tanpa campur tangan manusia. Scheduling: menjalankan sesuatu pada waktu tertentu (cron). Orchestration: mengoordinasikan banyak task beserta dependensi, jadwal, kondisi eksekusi, dan mekanisme pemulihan. Data processing: pekerjaan nyata terhadap data (SQL, pandas, Spark). Airflow adalah platform orkestrasi: menjadwalkan, mengatur dependensi, paralelisme, retry, timeout, branching, backfill untuk periode historis, logging, dan monitoring. Airflow 2.x juga mendukung data-aware scheduling dengan Datasets: DAG bisa dipicu ketika task lain memperbarui dataset.
- **VISUAL:** Strip merah 'Airflow is NOT': bukan model AI, bukan database, bukan engine transformasi, bukan stream processor. Airflow memanggil tool yang melakukan pekerjaan itu.
- **CONTOH ASURANSI:** Di proyek, Airflow memanggil script Python yang menjalankan SQL ke PostgreSQL. Datanya tidak melewati Airflow.
- **ISTILAH & PENEKANAN:** Orchestration, backfill, catchup, branching, data-aware scheduling.
- **MISKONSEPSI UMUM:** 'Airflow bisa dipakai untuk streaming per event.' Proyek menegaskan: Airflow is not a streaming engine — ia mengorkestrasi batch/micro-batch; event kontinu diproses consumer/stream processor.
- **PERTANYAAN PESERTA:** 'Apakah Airflow scheduling itu AI?' — Jawab: tidak. Penjadwalan, dependensi, retry, branching adalah otomasi deterministik.
- **TRANSISI:** Airflow menuliskan workflow sebagai DAG. Mari bongkar istilahnya.
- **DURASI:** 2,5 menit

### Slide 48 — DAG, task and dependency
_E. ORCHESTRATION BASICS · Inti · 3 menit_

- **TUJUAN:** Peserta bisa membaca DAG.
- **PENJELASAN:** Directed: setiap panah punya arah — A harus selesai sebelum B. Acyclic: tidak boleh ada putaran (B tidak boleh kembali menunggu A), karena workflow harus punya akhir. Graph: kumpulan simpul (task) dan sisi (dependency). Task = satu unit kerja. Dependency = aturan urutan. DAG run = satu kali eksekusi DAG untuk satu interval/tanggal. Task instance = satu task di dalam satu DAG run, punya status sendiri (success, failed, up_for_retry, skipped).
- **VISUAL:** Gambar ini menyederhanakan DAG utama proyek. Sequential: initialize → source_availability → incremental_extract → schema_validation → raw_staging → transform. Paralel: profile, great_expectations, dan batch_metrics berjalan bersamaan (fan-out), anomaly_inference menunggu batch_metrics, lalu semuanya bertemu di quality_gate (fan-in). gate_branch memilih jalur: publish atau quarantine → incident → diagnosis → human review. Watermark dikomit setelah reconciliation.
- **CONTOH ASURANSI:** Mengapa profil data dan Great Expectations bisa paralel? Karena keduanya hanya membaca stg_* dan tidak saling bergantung.
- **ISTILAH & PENEKANAN:** Directed, acyclic, task instance, fan-out, fan-in, branch.
- **MISKONSEPSI UMUM:** 'Task gagal = DAG berhenti total.' Tergantung trigger rule; di proyek jalur kegagalan sengaja dibuat untuk membuat incident.
- **PERTANYAAN KE PESERTA:** 'Apa beda DAG dan Task?' — ini pertanyaan knowledge check di akhir modul; minta peserta menjawab sendiri. Jawaban: M1_Trainer_Teaching_Guide.md (trainer only).
- **TRANSISI:** Siapa yang membaca DAG ini dan menjalankan task-nya?
- **DURASI:** 3 menit

### Slide 49 — How Airflow works
_E. ORCHESTRATION BASICS · Inti · 2,5 menit_

- **TUJUAN:** Peserta paham komponen Airflow tanpa harus menghafal sintaks.
- **PENJELASAN:** (1) Data Engineer menulis DAG dalam Python. AI coding assistant bisa membantu membuat draf DAG, tetapi tetap harus direview dan diuji. (2) File DAG disimpan di folder DAG. (3) DAG processor mem-parsing file dan menyimpannya ke metadata database (di instalasi dasar berjalan sebagai bagian scheduler). (4) Scheduler memutuskan task mana yang dijalankan dan kapan; executor adalah pengaturan di scheduler yang menentukan cara task dijalankan. (5) Worker menjalankan task. (6) Metadata database menyimpan status DAG run dan task instance. (7) Webserver menampilkan UI untuk trigger, monitor, dan membaca log.
- **VISUAL:** Di proyek: Airflow 2.10.5 dengan LocalExecutor, metadata disimpan di database terpisah airflow_meta (bukan database bisnis). Ada tiga workaround khusus macOS yang terdokumentasi.
- **ISTILAH & PENEKANAN:** Scheduler, executor, worker, metadata database, webserver, DAG processor.
- **MISKONSEPSI UMUM:** 'Metadata DB Airflow boleh sama dengan database bisnis.' Sebaiknya dipisah — proyek memisahkannya.
- **PERTANYAAN PESERTA:** 'Apakah perlu bisa Python?' — Jawab: untuk menulis DAG, ya, dasar Python. Untuk memonitor dan menginvestigasi, cukup UI.
- **TRANSISI:** Mari lihat tampilan Airflow yang benar-benar berjalan di proyek.
- **DURASI:** 2,5 menit

### Slide 50 — Airflow in our project: real screenshots, real runs
_E. ORCHESTRATION BASICS · Inti · 3 menit (termasuk demo singkat UI jika tersedia)_

- **TUJUAN:** Menghubungkan konsep dengan bukti eksekusi nyata.
- **PENJELASAN:** Screenshot kiri: daftar 5 DAG proyek (Airflow v2.10.5). Dua DAG untuk M1: msig_01_basic_etl (full load linear, dijalankan manual) dan msig_02_incremental_watermark (incremental tiap jam, dengan ShortCircuit jika tidak ada perubahan). Screenshot kanan: grid view DAG utama — setiap baris adalah task, setiap kolom adalah DAG run, warna = status. Kolom merah adalah run yang sengaja digagalkan untuk pengujian.
- **VISUAL:** Validation matrix 10/10 lulus: DAG1 sukses; DAG2 dengan perubahan dan tanpa perubahan; DAG3 data quality; DAG4 sukses, retry, quality gate memblokir (expected failed), technical failure (expected failed), safe rerun; DAG5 training. Penting: status 'failed' di sini memang yang diharapkan pengujian — bukan kegagalan yang disembunyikan.
- **CONTOH ASURANSI:** Saat demo, trainer bisa membuka DAG msig_02 dan menunjukkan task has_changes yang membuat downstream SKIPPED jika tidak ada data baru.
- **ISTILAH & PENEKANAN:** Grid view, DAG run, task state, ShortCircuit.
- **PERTANYAAN PESERTA:** 'Apakah screenshot ini dari produksi?' — Jawab: bukan; dari laptop build training dengan data sintetis.
- **TRANSISI:** Banyak tim sudah memakai Pentaho. Bagaimana posisinya dibanding Airflow?
- **DURASI:** 3 menit (termasuk demo singkat UI jika tersedia)

### Slide 51 — Pentaho, Airflow and managed Airflow
_E. ORCHESTRATION BASICS   ·   OPTIONAL · Opsional · 2 menit (opsional)_

- **TUJUAN:** Menghindari kesan bahwa Airflow wajib menggantikan Pentaho.
- **PENJELASAN:** Pentaho Data Integration (PDI/Kettle) menyediakan pengembangan ETL visual. Transformation (.ktr) berisi langkah-langkah pemrosesan data; job (.kjb) mengorkestrasi transformation dan aktivitas lain. Airflow mendefinisikan workflow dengan kode Python dan fokus pada orkestrasi; pemrosesan dilakukan oleh tool lain. Keduanya bisa berdampingan: Airflow memicu job Pentaho, lalu memonitor dan mengatur dependensinya dengan sistem lain.
- **VISUAL:** Self-managed Airflow: tim sendiri yang memasang, memperbarui, dan mengamankan scheduler, worker, database. Managed: Google Cloud menyediakannya sebagai layanan. Catatan penamaan: halaman produk Google Cloud saat ini menampilkan nama 'Managed Service for Apache Airflow (formerly Cloud Composer)'. Konsep DAG, task, dan scheduler tetap sama. Adaptasi detail dan integrasi AI di Composer dibahas di M5.
- **ISTILAH & PENEKANAN:** Visual ETL, code-based orchestration, managed service.
- **MISKONSEPSI UMUM:** 'Pindah ke Airflow berarti buang Pentaho.' Tidak wajib — pilih berdasarkan kebutuhan, skill tim, dan investasi yang ada.
- **PERTANYAAN PESERTA:** 'Mana yang lebih baik?' — Jawab: pertanyaan yang lebih tepat adalah 'untuk apa'. Pentaho kuat untuk transformasi visual; Airflow kuat untuk orkestrasi lintas sistem berbasis kode dan version control.
- **TRANSISI:** Kita sudah memahami pekerjaan Data Engineering. Sekarang pertanyaan kedua: di mana AI memberi nilai?
- **DURASI:** 2 menit (opsional)

### Slide 52 — Three roles of AI in Data Engineering
_F. WHERE AI FITS · Inti · 2,5 menit_

- **TUJUAN:** Peserta memahami kerangka besar yang dipakai seluruh training.
- **PENJELASAN:** Role 1 — AI-Assisted Data Engineering (Build faster): AI membantu engineer SAAT DEVELOPMENT — memahami skema, membuat/mereview/mengoptimasi SQL, membuat Python dan script ETL, debugging, dokumentasi, test. Alurnya: Data Engineer → AI coding assistant → kode → human review → testing → implementasi disetujui. Pipeline akhirnya tidak harus memanggil AI saat berjalan. Dibahas di M2. Role 2 — AI-Enabled Data Pipelines (Process smarter): model AI menjadi komponen yang dieksekusi di dalam pipeline. DETECT: mendeteksi pola volume/kualitas tidak biasa. ENRICH: menambah skor risiko klaim (edukasi). M3 dan M5. Role 3 — AI-Powered DataOps (Operate better): AI membantu operasi pipeline. DIAGNOSE: LLM menganalisis bukti insiden yang sudah disanitasi dan menyarankan langkah investigasi; manusia memvalidasi. M4 dan M5.
- **VISUAL:** Label waktu di tiap kolom: development / runtime / operations. Ini cara termudah membedakan ketiganya.
- **CONTOH ASURANSI:** Role 1: Claude Code membantu menulis query approval rate. Role 2: model menandai batch klaim hari ini sebagai anomali volume. Role 3: LLM merangkum log kegagalan publish dan menyarankan pemeriksaan.
- **ISTILAH & PENEKANAN:** AI-assisted, AI-enabled, AI-powered DataOps, Detect / Enrich / Diagnose.
- **MISKONSEPSI UMUM:** 'Kalau pakai Claude Code, pipeline kita AI-enabled.' Tidak — itu AI-assisted development. Pipeline baru AI-enabled jika model AI berjalan di dalamnya saat runtime.
- **PERTANYAAN KE PESERTA:** 'Apa beda AI-assisted development dan AI-enabled pipeline?' — pertanyaan bonus knowledge check; petunjuk: perhatikan label waktu di tiap kolom. Jawaban: Trainer guide.
- **TRANSISI:** Di mana posisi tepatnya di pipeline, dan apa yang BUKAN AI?
- **DURASI:** 2,5 menit

### Slide 53 — AI inside the pipeline, and what is not AI
_F. WHERE AI FITS · Inti · 2 menit_

- **TUJUAN:** Peserta tidak melabeli semua otomasi sebagai AI.
- **PENJELASAN:** Detect: task anomaly_inference menerima batch metrics (jumlah klaim, total amount, missing rate, duplicate rate, dll.) → model Isolation Forest menghasilkan skor → output: flag anomali untuk direview, bukan penolakan otomatis. Enrich: task claim_risk_classification menerima fitur klaim → model klasifikasi → output: kategori risiko LOW/MEDIUM/HIGH yang bersifat advisory (tidak mengubah keputusan klaim). Diagnose: saat run gagal, bukti insiden yang sudah disanitasi dikirim ke LLM → output JSON terstruktur yang divalidasi → human review wajib.
- **VISUAL:** Tabel kanan diambil langsung dari dokumen arsitektur proyek. Catatan jujur dari proyek: detector statistik robust seasonal justru lebih baik dari Isolation Forest pada data uji (F1 0,889 vs 0,333) — dilaporkan apa adanya. Statistik klasik tetap disebut statistical detector, bukan AI.
- **ISTILAH & PENEKANAN:** Inference, advisory output, Traditional AI (ML prediktif), Generative AI (LLM membuat teks/kode), Agentic AI (AI yang merencanakan dan menjalankan langkah dengan tool, harus dikontrol).
- **MISKONSEPSI UMUM:** 'Quality gate dengan aturan adalah AI.' Itu rules deterministik.
- **TRANSISI:** AI memberi kemampuan baru sekaligus risiko baru. Mari lihat prinsip penggunaan yang bertanggung jawab.
- **DURASI:** 2 menit

### Slide 54 — Responsible AI across all three roles
_F. WHERE AI FITS · Inti · 1,5 menit_

- **TUJUAN:** Menanamkan kesadaran risiko sejak M1, tanpa mendahului detail M6.
- **PENJELASAN:** Enam prinsip: privasi data, kontrol akses, minimisasi data, validasi manusia, keamanan, auditabilitas. Asisten AI eksternal tidak boleh otomatis mendapat akses tak terbatas ke database produksi: cukup metadata yang sudah disetujui, bukan baris data nasabah.
- **VISUAL:** Alur tengah menjelaskan miskonsepsi penting: VS Code terpasang di laptop, tetapi Claude Code mengirim prompt dan konteks ke layanan model di cloud untuk inference. Jadi 'lokal' di layar belum tentu 'lokal' secara data.
- **CONTOH ASURANSI:** Kontrol nyata di proyek: role msig_metadata_preparer hanya bisa membaca katalog (row access DENIED), workspace AI terisolasi menolak membaca .env dan data mentah, payload LLM disanitasi, teks log dianggap untrusted (deteksi prompt injection), dan human review wajib. Governance checks 36/36 lulus.
- **ISTILAH & PENEKANAN:** Data minimization, least privilege, human-in-the-loop, auditability.
- **MISKONSEPSI UMUM:** 'Data aman karena tool-nya diinstal lokal.'
- **PERTANYAAN PESERTA:** 'Bolehkah pakai data produksi untuk mencoba AI?' — Jawab: ikuti kebijakan perusahaan; prinsip umumnya gunakan data sintetis/tersanitasi dan metadata yang disetujui. Detailnya di M6.
- **TRANSISI:** Kita sudah punya semua komponen. Mari rangkai menjadi satu arsitektur end-to-end.
- **DURASI:** 1,5 menit

### Slide 55 — End-to-end insurance training architecture
_G. PUTTING EVERYTHING TOGETHER · Inti · 2,5 menit_

- **TUJUAN:** Peserta melihat 'peta besar' yang akan dibangun selama dua hari.
- **PENJELASAN:** Jelaskan dari kiri ke kanan. Data sintetis (11 tabel) → schema source → ekstraksi incremental per batch (dan, opsional, stream event) → staging: landing, raw, stg, quality gate; data buruk ke quarantine → AI Detect & Enrich → warehouse star schema → data mart → konsumsi (Streamlit 21 halaman dalam 8 section A–H, BI). Di atas: Airflow sebagai orkestrator. Di bawah: monitoring (metrics → exporter → Prometheus → Grafana) dan governance (roles, klasifikasi PII, audit, human review).
- **VISUAL:** Legenda warna konsisten: biru = penyimpanan, panah abu = perpindahan data, teal = pemrosesan, ungu = AI, navy = orkestrasi, kuning = monitoring, merah = kontrol keamanan. Badge status jujur: batch pipeline, Airflow, Prometheus/Grafana dieksekusi; streaming dengan Kafka/Debezium tidak dieksekusi (hanya LOCAL_LOG); Supabase belum dijalankan (PostgreSQL 16 lokal yang dipakai).
- **ISTILAH & PENEKANAN:** Storage, movement, processing, orchestration, observability, governance.
- **MISKONSEPSI UMUM:** 'Diagram ini arsitektur produksi MSIG.' Bukan — ini simulasi edukatif.
- **TRANSISI:** Setiap modul training membangun satu bagian dari arsitektur ini.
- **DURASI:** 2,5 menit

### Slide 56 — One project, eight modules
_G. PUTTING EVERYTHING TOGETHER · Inti · 1,5 menit_

- **TUJUAN:** Peserta melihat kesinambungan dua hari.
- **PENJELASAN:** M1 memahami arsitektur (folder 01–04, 09). M2 menulis, mereview, mengoptimasi SQL dengan AI (05). M3 memvalidasi kualitas data dan mendeteksi anomali (06). M4 memonitor keandalan pipeline (07, 13). M5 mengintegrasikan AI ke workflow otomatis (08, 09). M6 menerapkan governance dan keamanan (10). M7 membangun solusi end-to-end dengan dataset V2 capstone (11). M8 mempresentasikan hasil (12).
- **VISUAL:** Badge nomor modul ditempatkan di bagian arsitektur yang dibangun modul tersebut.
- **TRANSISI:** Sekarang kita masuk ke praktik M1.
- **DURASI:** 1,5 menit

### Slide 57 — M1 hands-on: what you will run and observe
_G. PUTTING EVERYTHING TOGETHER · Inti · 20 menit (praktik terpandu)_

- **TUJUAN:** Peserta menjalankan dan mengamati konsep M1 di proyek nyata.
- **PENJELASAN:** Alokasi 20 menit. Rekomendasi: trainer menjalankan langkah 1–4 sebagai demo (database sudah disiapkan sebelumnya), peserta mengerjakan latihan M1.4 dan lembar kerja. (1) Cek lingkungan: 17_Praktikum/00_Persiapan/cek_lingkungan.py. (2) Buat schema dan muat source: step02_create_database_schema.py lalu step03_load_source_data.py --version v1 --size medium → amati 'LOADED total_rows 130760'. (3) Full load: step04_full_load.py → amati 19 task dan tabel rekonsiliasi PASS. (4) Incremental: step05_incremental_load.py --simulate 1 --rerun → amati rerun mengekstrak 0 baris (idempotent). (5) Streaming lokal: streaming/run_streaming_demo.py → amati latensi dan tidak ada duplikat. (6) Latihan M1.4: lengkapi query_incremental() di 17_Praktikum/M1_Fundamentals/latihan/m1_watermark.py dengan composite watermark; isi m1_arsitektur.md; cek dengan python 17_Praktikum/cek.py M1.
- **VISUAL:** Chip perintah di slide adalah perintah yang ada di README proyek. Semua dijalankan dari root proyek dengan .venv/bin/python.
- **CATATAN:** Solusi referensi latihan dipegang trainer dan tidak dibagikan di slide/notes. Arahkan peserta ke hint bertahap di LAB.md M1.4.
- **MISKONSEPSI UMUM:** Catatan untuk trainer: panduan lengkap ada di 17_Praktikum/M1_Fundamentals/LAB.md (pesan cek.py merujuk 'LAB M1 Langkah N'). Ikuti LAB.md untuk perintah persis; slide ini ringkasannya. Latihan M1.4 dan M1.5 diperiksa dengan python 17_Praktikum/cek.py M1.
- **PERTANYAAN PESERTA:** 'Kalau database gagal konek?' — Jawab: jalankan cek_lingkungan.py dan lihat troubleshooting.md di 16_Technical_Documentation.
- **TRANSISI:** Mari rangkum dengan lima pertanyaan fundamental.
- **DURASI:** 20 menit (praktik terpandu)

### Slide 58 — Five questions every pipeline must answer
_H. SUMMARY · Inti · 2 menit_

- **TUJUAN:** Merangkum dan menegaskan output resmi.
- **PENJELASAN:** Jawab kelima pertanyaan bersama peserta: (1) Sistem operasional — schema source. (2) Ingestion incremental dengan watermark, staging, transformasi, quality gate. (3) Batch atau streaming sesuai kebutuhan freshness. (4) Orkestrasi dengan Airflow DAG. (5) AI di tiga peran: development, runtime, operations — dengan kontrol. Output resmi: Pipeline Architecture Overview, yaitu lembar kerja m1_arsitektur.md yang diisi dengan angka dari run masing-masing.
- **TRANSISI:** Kita uji pemahaman dengan beberapa pertanyaan.
- **DURASI:** 2 menit

### Slide 59 — Knowledge check and bridge to M2
_H. SUMMARY · Inti · 3 menit_

- **TUJUAN:** Memastikan konsep kunci dipahami dan menjembatani ke M2.
- **PEMBUKA:** Tampilkan pertanyaan satu per satu; minta 1–2 peserta menjawab dengan kata-kata sendiri.
- **PENJELASAN:** Pertanyaan merangkum staging, batch vs streaming, Kafka vs Debezium, aturan commit watermark, DAG vs task, dan AI-assisted vs AI-enabled. Kunci jawaban dan pembahasan ada di M1_Trainer_Teaching_Guide.md bagian Knowledge check (trainer only — tidak ikut paket peserta).
- **PERTANYAAN KE PESERTA:** Untuk Q4, minta peserta menunjuk slide commit rule dan Scenario D sebagai bukti.
- **MISKONSEPSI UMUM:** Menjawab dengan definisi hafalan tanpa contoh dari proyek. Minta selalu satu contoh nyata.
- **TRANSISI:** Sekarang kita paham cara kerja pipeline. Langkah berikutnya: bagaimana AI membantu Data Engineer menulis, mereview, dan mengoptimasi SQL yang dipakai di pipeline tersebut — itu M2.
- **DURASI:** 3 menit

### Slide 60 — References
_REFERENCES   ·   OPTIONAL · Opsional · 0 menit_

- **TUJUAN:** Memberikan sumber yang bisa diverifikasi peserta.
- **PENJELASAN:** Semua referensi eksternal sudah diverifikasi tautannya pada 3 Desember 2026. Angka proyek berasal dari folder 15_Execution_Evidence dan query read-only (13 Desember 2026). Kode yang dikutip: msig_de/etl.py, warehouse.py, contracts.py, db.py, config.yaml, 04_Data_Engineering_Fundamentals/streaming/*. Tidak perlu dibacakan.
- **TRANSISI:** —
- **DURASI:** 0 menit

## 8. Knowledge check — kunci jawaban (TRAINER ONLY)

> File ini tidak ikut paket peserta (`buat_paket_peserta.py` mengecualikan `*Trainer*`). Jangan salin ke slide/notes.

### Knowledge check: incremental load and watermark (slide 31)
1. **Timestamp-only bisa kehilangan baris** karena `updated_at > :wm_ts` membuang baris dengan timestamp SAMA dengan watermark yang belum terambil (ties). Query tetap sukses, tidak ada error — kehilangan bersifat diam-diam. `>=` mengambilnya tetapi membaca ulang baris lama (duplikat).
2. **(10:00:00, 102):** baris dengan updated_at = 10:00:00 dan pk > 102 (103, 104), lalu semua baris dengan updated_at > 10:00:00 (105), selama ≤ `:upper`. 101 dan 102 tidak diambil lagi.
3. **now() database:** satu jam untuk semua tabel dalam satu run (snapshot konsisten), sama dengan jam yang menulis/memvalidasi data di database; jam laptop/worker bisa berbeda (clock skew) dan berbeda antar mesin Airflow.
4. **Rekonsiliasi PASS tidak membuktikan** tidak ada baris sumber yang terlewat: `reconcile()` membandingkan staging (raw/stg) dengan warehouse; `source_count` disimpan tetapi tidak dibandingkan. Ia membuktikan setiap baris yang DIEKSTRAK tercatat (published + quarantined + duplicates). Kelengkapan extract dijaga watermark (composite + upper bound), idealnya ditambah rekonsiliasi sumber per periode.
5. **Gagal di warehouse_publish:** publish atomik (rollback), task reconciliation/commit_watermark tidak sukses → `commit_watermark()` menolak; watermark tetap nilai lama. Run berikutnya membaca ulang perubahan yang sama dari watermark lama; upsert idempoten mencegah dobel (Scenario D: 2026-07-29 19:51:38+07 tetap → rerun maju ke 2026-07-30 19:54:16+07).
6. **Update status tidak menambah baris** karena grain fact_claim = satu baris per claim_id dan publish memakai `ON CONFLICT (claim_id) DO UPDATE` (dengan guard `source_updated_at`). Evidence: 35 klaim baru + 40 update → fact_claim +35.

### Knowledge check: streaming, offsets, outbox and CDC (slide 45)
1. **Consumer** memproses event (validasi, tulis ke tabel). Broker (LocalLog/Kafka) hanya menerima, menyimpan durable per partition dengan offset, dan menyediakan event untuk dibaca; tidak menghapus setelah dibaca (retention), tidak mentransformasi.
2. **Crash sebelum commit:** offset masih di posisi lama (0/0/0) → saat restart 40 event dikirim ulang (at-least-once) → `INSERT … ON CONFLICT (event_id) DO NOTHING` melewatinya (duplicates_skipped) → tabel tetap 3.883 baris unik, tidak ada yang hilang.
3. **Commit sebelum write:** bila crash setelah commit dan sebelum write, event yang belum ditulis tidak akan dibaca lagi → data hilang (at-most-once).
4. **Outbox satu transaksi:** agar baris klaim dan event commit/rollback bersama; tanpa itu (dual write) crash di antara dua langkah menghasilkan event hilang atau event "hantu" untuk data yang di-rollback.
5. **CDC (WAL)** menghilangkan masalah ties, late commit (urutan commit di log, bukan timestamp), clock skew (tidak bergantung jam aplikasi), dan menangkap hard DELETE. Masih perlu: idempotent apply (guard LSN), pengelolaan replication slot.
6. **Replay inserted 0** karena semua event_id sudah ada di `staging.stream_claim_events` (PK event_id) → semua dihitung duplicates_skipped; sink idempoten.

### Knowledge check and bridge to M2 (slide 59)
- **Q1 Staging:** area terisolasi untuk inspeksi, cleansing, validasi, karantina, dan reprocessing tanpa mengganggu sumber atau mengotori warehouse; menyimpan data apa adanya (landing/raw) untuk diproses ulang.
- **Q2 Batch vs streaming:** ketika bisnis menerima delay (laporan harian/bulanan, rekonsiliasi), dan kesederhanaan/biaya lebih penting daripada latensi.
- **Q3 Kafka vs Debezium:** Debezium menangkap perubahan dari WAL (CDC) dan bertindak sebagai producer; Kafka menyimpan dan mendistribusikan event ke consumer.
- **Q4 Watermark tidak boleh maju setelah batch gagal:** data batch itu belum terpublikasi; jika watermark maju, perubahan itu tidak akan pernah diambil lagi (hilang diam-diam). Ditegakkan `warehouse.commit_watermark()`.
- **Q5 DAG vs task:** DAG = workflow lengkap beserta dependensi dan jadwal; task = satu unit kerja di dalamnya (mis. incremental_extract).
- **Bonus:** AI-assisted = AI membantu saat menulis kode (development time, M2); AI-enabled = model AI berjalan di dalam pipeline saat runtime (anomaly_inference, claim_risk_classification, M3/M5).
