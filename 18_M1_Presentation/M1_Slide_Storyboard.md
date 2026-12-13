# M1 — Data Engineering Fundamentals · Slide Storyboard

Deck: `M1_Data_Engineering_Fundamentals_MSIG.pptx` (English) dan `M1_Data_Engineering_Fundamentals_MSIG_ID.pptx` (Bahasa Indonesia, layout & nomor slide identik) · **60 slide** · 16:9 · 90 menit (termasuk 20 menit praktik). Dibangun ulang oleh `build/build_M1.py` dari `build/baseline/` — jangan edit PPTX manual. File ini digenerate oleh `build/gen_md_M1.py` dari `build/slide_manifest.json` (selalu sinkron dengan deck).

Audience: trainer dan peserta (participant-safe: tidak berisi kunci jawaban). Last verified: 2026-12-13.

Storyline: WHY (masalah bisnis) → WHAT (lifecycle, layers, contract) → HOW (watermark step by step, idempotency, reconciliation; streaming producer → broker → consumer → destination, offset, outbox, CDC) → IMPLEMENTATION (kode etl.py / warehouse.py / consumer.py) → OUTPUT (evidence) → VALIDATION (cek.py) → HANDS-ON (LAB M1).

| # | Title | Section | Status | Duration |
|---|---|---|---|---|
| 1 | M1 — Data Engineering Fundamentals |  | Core | 0,5 menit |
| 2 | What we will learn in 90 minutes | INTRODUCTION | Core | 1 menit |
| 3 | The business problem: one claim, many systems | A. WHY DATA ENGINEERING MATTERS | Core | 2 menit |
| 4 | Data Engineering turns operational data into trusted data | A. WHY DATA ENGINEERING MATTERS | Core | 1,5 menit |
| 5 | Pipeline, lifecycle, workflow, task: four different words | B. DATA PIPELINE LIFECYCLE | Optional | 1,5 menit (opsional — bisa dilewati jika waktu terbatas) |
| 6 | The end-to-end data pipeline lifecycle | B. DATA PIPELINE LIFECYCLE | Core | 2,5 menit |
| 7 | Data sources: structured, semi-structured, unstructured | B. DATA PIPELINE LIFECYCLE | Optional | 1 menit (opsional) |
| 8 | Source → Staging → Warehouse: why three layers | B. DATA PIPELINE LIFECYCLE | Core | 2,5 menit |
| 9 | Data contract: the agreed shape of every source table | B. DATA PIPELINE LIFECYCLE | Core | 1,5 menit |
| 10 | Config and SQLAlchemy: YAML settings, role-based access | B. DATA PIPELINE LIFECYCLE | Core | 1,5 menit |
| 11 | Operational vs analytical systems | B. DATA PIPELINE LIFECYCLE | Optional | 1 menit (opsional) |
| 12 | ETL vs ELT: where does transformation happen? | B. DATA PIPELINE LIFECYCLE | Core | 2 menit |
| 13 | Transformation in practice: before and after | B. DATA PIPELINE LIFECYCLE | Core | 1,5 menit |
| 14 | One batch run: input → process → output, file by file | B. DATA PIPELINE LIFECYCLE | Core | 2 menit |
| 15 | Star schema, grain and data marts | B. DATA PIPELINE LIFECYCLE | Core | 2,5 menit |
| 16 | Full load vs incremental load | C. FULL LOAD, INCREMENTAL LOAD, WATERMARK | Core | 1,5 menit |
| 17 | Watermark: remember where the last good run stopped | C. FULL LOAD, INCREMENTAL LOAD, WATERMARK | Core | 1 menit |
| 18 | Ties: a timestamp-only watermark silently loses rows | C. FULL LOAD, INCREMENTAL LOAD, WATERMARK | Core | 2 menit |
| 19 | Composite watermark in etl.py: (updated_at, pk) | C. FULL LOAD, INCREMENTAL LOAD, WATERMARK | Core | 2 menit |
| 20 | Safety lag: stop a few seconds before now() | C. FULL LOAD, INCREMENTAL LOAD, WATERMARK | Core | 1,5 menit |
| 21 | Upper bound in code: one database clock, one config value | C. FULL LOAD, INCREMENTAL LOAD, WATERMARK | Core | 1,5 menit |
| 22 | Late data, overlap re-read and clock skew | C. FULL LOAD, INCREMENTAL LOAD, WATERMARK | Core | 2 menit |
| 23 | Commit rule: the watermark moves only after success | C. FULL LOAD, INCREMENTAL LOAD, WATERMARK | Core | 2,5 menit |
| 24 | commit_watermark(): no success, no new watermark | C. FULL LOAD, INCREMENTAL LOAD, WATERMARK | Core | 1,5 menit |
| 25 | Idempotency: running twice must give the same warehouse | C. FULL LOAD, INCREMENTAL LOAD, WATERMARK | Core | 1,5 menit |
| 26 | Upsert: insert new, update newer, ignore older | C. FULL LOAD, INCREMENTAL LOAD, WATERMARK | Core | 2 menit |
| 27 | Reconciliation: every extracted row is accounted for | C. FULL LOAD, INCREMENTAL LOAD, WATERMARK | Core | 2 menit |
| 28 | Incremental pitfalls and the control for each (recap) | C. FULL LOAD, INCREMENTAL LOAD, WATERMARK | Core | 1 menit |
| 29 | Where does it run? A .py file is not always a CLI | C. FULL LOAD, INCREMENTAL LOAD, WATERMARK | Core | 1 menit |
| 30 | Demo: incremental run, rerun and watermark commit | C. FULL LOAD, INCREMENTAL LOAD, WATERMARK | Core | 4 menit (demo trainer) |
| 31 | Knowledge check: incremental load and watermark | C. FULL LOAD, INCREMENTAL LOAD, WATERMARK | Core | 3 menit |
| 32 | Batch vs streaming: two processing models | D. BATCH AND STREAMING | Core | 2 menit |
| 33 | Choose by business need, not by fashion | D. BATCH AND STREAMING | Core | 2 menit |
| 34 | Database state vs event | D. BATCH AND STREAMING | Core | 1,5 menit |
| 35 | Producer → Kafka → Consumer | D. BATCH AND STREAMING | Core | 2,5 menit |
| 36 | Producer → Broker → Consumer → Destination in our code | D. BATCH AND STREAMING | Core | 2 menit |
| 37 | Consumer offset: commit after writing, not before | D. BATCH AND STREAMING | Core | 2 menit |
| 38 | Crash test evidence: no loss, no duplicates (local log) | D. BATCH AND STREAMING | Core | 2 menit |
| 39 | Approach 1: application event streaming | D. BATCH AND STREAMING | Core | 2 menit |
| 40 | Transactional outbox in our code, component by component | D. BATCH AND STREAMING | Core | 2 menit |
| 41 | Approach 2: Change Data Capture with Debezium | D. BATCH AND STREAMING | Core | 3 menit |
| 42 | CDC consumer in our code: parse, then apply by LSN | D. BATCH AND STREAMING | Core | 2 menit |
| 43 | CDC vs application events, and hybrid architecture | D. BATCH AND STREAMING | Optional | 2 menit (opsional) |
| 44 | Demo: streaming crash, restart and replay | D. BATCH AND STREAMING | Core | 4 menit (demo trainer) |
| 45 | Knowledge check: streaming, offsets, outbox and CDC | D. BATCH AND STREAMING | Core | 3 menit |
| 46 | Why do we need orchestration? | E. ORCHESTRATION BASICS | Core | 2 menit |
| 47 | Orchestration coordinates; it does not process | E. ORCHESTRATION BASICS | Core | 2,5 menit |
| 48 | DAG, task and dependency | E. ORCHESTRATION BASICS | Core | 3 menit |
| 49 | How Airflow works | E. ORCHESTRATION BASICS | Core | 2,5 menit |
| 50 | Airflow in our project: real screenshots, real runs | E. ORCHESTRATION BASICS | Core | 3 menit (termasuk demo singkat UI jika tersedia) |
| 51 | Pentaho, Airflow and managed Airflow | E. ORCHESTRATION BASICS | Optional | 2 menit (opsional) |
| 52 | Three roles of AI in Data Engineering | F. WHERE AI FITS | Core | 2,5 menit |
| 53 | AI inside the pipeline, and what is not AI | F. WHERE AI FITS | Core | 2 menit |
| 54 | Responsible AI across all three roles | F. WHERE AI FITS | Core | 1,5 menit |
| 55 | End-to-end insurance training architecture | G. PUTTING EVERYTHING TOGETHER | Core | 2,5 menit |
| 56 | One project, eight modules | G. PUTTING EVERYTHING TOGETHER | Core | 1,5 menit |
| 57 | M1 hands-on: what you will run and observe | G. PUTTING EVERYTHING TOGETHER | Core | 20 menit (praktik terpandu) |
| 58 | Five questions every pipeline must answer | H. SUMMARY | Core | 2 menit |
| 59 | Knowledge check and bridge to M2 | H. SUMMARY | Core | 3 menit |
| 60 | References | REFERENCES | Optional | 0 menit |

## Slide 1 — M1 — Data Engineering Fundamentals

- **Section:**  · **Status:** Core · **Duration:** 0,5 menit
- **Learning objective:** Membuka sesi dan menegaskan bahwa semua data dan arsitektur adalah simulasi sintetis.
- **Detailed explanation:** Sampaikan bahwa M1 adalah fondasi Day 1. Prinsip utama modul: 'Understand the work before introducing the AI.' Kita akan pahami dulu bagaimana data bergerak dari sistem operasional sampai siap dianalisis, baru kemudian melihat di mana AI memberi nilai. Tegaskan disclaimer: proyek training ini TIDAK merepresentasikan arsitektur, data, atau kebijakan produksi MSIG Life.
- **Relevant source:** —
- **Common participant question:** —
- **Technical docs:** —
- **Lab:** — · **Streamlit:** —

## Slide 2 — What we will learn in 90 minutes

- **Section:** INTRODUCTION · **Status:** Core · **Duration:** 1 menit
- **Learning objective:** Peserta tahu pertanyaan sentral, tiga topik silabus, dan alokasi waktu.
- **Detailed explanation:** Pertanyaan sentral: bagaimana mengubah data operasional menjadi informasi yang reliable, timely, dan analytics-ready? Tiga pilar silabus resmi: data pipeline lifecycle, batch vs streaming, orchestration basics. Pertanyaan kedua (setelah fondasi kuat): di mana AI bisa memperbaiki Data Engineering? Output resmi modul: Pipeline Architecture Overview — peserta akan mengisi lembar kerja arsitektur di sesi praktik.
- **Relevant source:** Official M1 syllabus (MSIG × MAXY)
- **Common participant question:** 'Apakah kita akan coding?' — diskusikan; jawaban konsep di speaker notes / Trainer guide.
- **Technical docs:** —
- **Lab:** — · **Streamlit:** —

## Slide 3 — The business problem: one claim, many systems

- **Section:** A. WHY DATA ENGINEERING MATTERS · **Status:** Core · **Duration:** 2 menit
- **Learning objective:** Membangun rasa 'masalah' sebelum memperkenalkan solusi.
- **Detailed explanation:** Bayangkan perusahaan asuransi jiwa hipotetis. Data nasabah ada di sistem registrasi, polis di policy administration, pembayaran premi dari payment gateway, klaim dari claims intake, keputusan dari tim assessment, dan pembayaran klaim dari settlement. Setiap sistem dibuat untuk operasi harian, bukan untuk analitik. Manajemen ingin tahu approval rate klaim per produk per bulan — jawaban itu butuh data dari banyak sistem sekaligus.
- **Example:** Feed klaim dari pihak ketiga (rumah sakit/TPA) sering mengirim ulang data yang sama — tanpa penanganan, total klaim di dashboard akan menggelembung.
- **Relevant source:** Project: 01_Architecture/erd.md; 02_Synthetic_Data/README.md
- **Common participant question:** 'Apakah data di proyek ini disengaja kotor?' — diskusikan; jawaban konsep di speaker notes / Trainer guide.
- **Technical docs:** [MASTER walkthrough §0](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md)
- **Lab:** — · **Streamlit:** —

## Slide 4 — Data Engineering turns operational data into trusted data

- **Section:** A. WHY DATA ENGINEERING MATTERS · **Status:** Core · **Duration:** 1,5 menit
- **Learning objective:** Peserta bisa menjelaskan tanggung jawab Data Engineer dalam satu kalimat.
- **Detailed explanation:** Data Engineering adalah disiplin yang membangun dan menjaga jalur data dari sumber sampai konsumen. Hasil akhirnya bukan 'script', tetapi trusted data: data yang lengkap, konsisten, tepat waktu, aman, dan bisa diaudit. Reis & Housley menyebut kerangka ini 'data engineering lifecycle'.
- **Example:** Data Analyst membuat dashboard klaim; Data Scientist membuat model risiko klaim; keduanya bergantung pada fact_claim yang dibangun Data Engineer.
- **Relevant source:** Reis & Housley (2022), ch. 1–2
- **Common participant question:** 'Apa bedanya Data Engineer dengan DataOps Engineer?' — diskusikan; jawaban konsep di speaker notes / Trainer guide.
- **Technical docs:** [MASTER walkthrough §0](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md)
- **Lab:** — · **Streamlit:** —

## Slide 5 — Pipeline, lifecycle, workflow, task: four different words

- **Section:** B. DATA PIPELINE LIFECYCLE   ·   OPTIONAL · **Status:** Optional · **Duration:** 1,5 menit (opsional — bisa dilewati jika waktu terbatas)
- **Learning objective:** Menyamakan bahasa sebelum masuk detail.
- **Detailed explanation:** Data lifecycle = perjalanan hidup data dari lahir sampai diarsipkan atau dihapus. Data pipeline = sistem yang memindahkan dan mengubah data sepanjang perjalanan itu. Workflow = urutan langkah beserta aturannya (mana dulu, mana paralel, apa yang terjadi jika gagal). Task = satu unit kerja, misalnya 'extract claims'.
- **Relevant source:** Reis & Housley (2022); Apache Airflow 2.10.5 docs — Core concepts
- **Common participant question:** —
- **Technical docs:** [MASTER walkthrough §2 & §4](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [data_dictionary.md](../16_Technical_Documentation/data_dictionary.md) · [configuration_reference.md](../16_Technical_Documentation/configuration_reference.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.1–M1.2 · **Streamlit:** B. Initial Setup → Step 1–4: Config → Source Loading; Database Explorer & ERD

## Slide 6 — The end-to-end data pipeline lifecycle

- **Section:** B. DATA PIPELINE LIFECYCLE · **Status:** Core · **Duration:** 2,5 menit
- **Learning objective:** Peserta bisa menyebutkan tahapan lifecycle dan contohnya di proyek.
- **Detailed explanation:** Jelaskan tahap secara berurutan dengan pola purpose → input → process → output. (1) Generation: transaksi bisnis terjadi, misalnya klaim diajukan. (2) Collection: data dikumpulkan dari aplikasi/feed. (3) Ingestion: data diambil ke platform data — di proyek: task incremental_extract menulis landing Parquet per run. (4) Storage: disimpan di staging (raw_* bertipe TEXT). (5) Transformation: casting tipe, standardisasi, dedup → stg_*. (6) Quality validation: rules + Great Expectations + quality gate; data buruk ke quarantine. (7) Enrichment: menambah informasi, misalnya claim risk category (edukasi). (8) Serving: publish ke warehouse star schema dan data mart. (9) Consumption: dashboard, analyst, model AI. (10) Monitoring & maintenance: metrics, reconciliation, alert.
- **Example:** Klaim CLM-20250101-000001 lahir di claims intake, masuk landing Parquet, jadi baris raw_claims, diketik ulang di stg_claims, lolos quality gate, lalu menjadi satu baris di fact_claim dan terhitung di mart_claims_monthly.
- **Relevant source:** Reis & Housley (2022), ch. 2 'The Data Engineering Lifecycle'
- **Common participant question:** 'Apakah enrichment selalu AI?' — diskusikan; jawaban konsep di speaker notes / Trainer guide.
- **Technical docs:** [MASTER walkthrough §2 & §4](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [data_dictionary.md](../16_Technical_Documentation/data_dictionary.md) · [configuration_reference.md](../16_Technical_Documentation/configuration_reference.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.1–M1.2 · **Streamlit:** B. Initial Setup → Step 1–4: Config → Source Loading; Database Explorer & ERD

## Slide 7 — Data sources: structured, semi-structured, unstructured

- **Section:** B. DATA PIPELINE LIFECYCLE   ·   OPTIONAL · **Status:** Optional · **Duration:** 1 menit (opsional)
- **Learning objective:** Peserta mengenali jenis sumber dan implikasinya terhadap pipeline.
- **Detailed explanation:** Structured: skema tetap, baris dan kolom (tabel policy, CSV pembayaran). Semi-structured: ada struktur tapi fleksibel (JSON event klaim, response API, log aplikasi). Unstructured: tidak punya skema tabel (PDF formulir klaim, foto kwitansi rumah sakit, email).
- **Example:** Dokumen klaim (PDF/scan) adalah unstructured — mengekstrak informasinya adalah peluang AI (intelligent extraction), tetapi tidak dibangun di proyek ini.
- **Relevant source:** Reis & Housley (2022), ch. 5
- **Common participant question:** —
- **Technical docs:** [MASTER walkthrough §2 & §4](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [data_dictionary.md](../16_Technical_Documentation/data_dictionary.md) · [configuration_reference.md](../16_Technical_Documentation/configuration_reference.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.1–M1.2 · **Streamlit:** B. Initial Setup → Step 1–4: Config → Source Loading; Database Explorer & ERD

## Slide 8 — Source → Staging → Warehouse: why three layers

- **Section:** B. DATA PIPELINE LIFECYCLE · **Status:** Core · **Duration:** 2,5 menit
- **Learning objective:** Peserta memahami MENGAPA staging diperlukan, bukan hanya definisinya.
- **Detailed explanation:** Source layer: tempat data operasional lahir. Di proyek, schema 'source' berisi 11 tabel sintetis (customers, policies, beneficiaries, agents, products, premium_schedules, premium_payments, claims, claim_assessments, claim_settlements, claim_investigation_outcomes). Staging: area antara yang aman untuk inspeksi, cleansing, standardisasi, validasi, reprocessing, dan quarantine — tanpa menyentuh sistem sumber dan tanpa mengotori warehouse. Di proyek, staging punya alur: landing Parquet per run → raw_* (semua kolom TEXT, apa adanya) → stg_* (bertipe, bersih) → quarantine untuk baris bermasalah. Warehouse: lingkungan analitik terkurasi — star schema dengan dimensi dan fakta, plus data mart.
- **Example:** Jika feed klaim hari ini rusak, kita bisa memproses ulang dari landing/raw tanpa meminta ulang data ke sistem klaim.
- **Relevant source:** Project: 01_Architecture/architecture_overview.md; 03_Database_Setup/sql/*.sql; 15_Execution_Evidence/03_database/schema_setup_report.json
- **Common participant question:** 'Kenapa semua di satu database?' — diskusikan; jawaban konsep di speaker notes / Trainer guide.
- **Technical docs:** [MASTER walkthrough §2 & §4](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [data_dictionary.md](../16_Technical_Documentation/data_dictionary.md) · [configuration_reference.md](../16_Technical_Documentation/configuration_reference.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.1–M1.2 · **Streamlit:** B. Initial Setup → Step 1–4: Config → Source Loading; Database Explorer & ERD

## Slide 9 — Data contract: the agreed shape of every source table

- **Section:** B. DATA PIPELINE LIFECYCLE · **Status:** Core · **Duration:** 1,5 menit · **New in enhancement**
- **Learning objective:** Peserta tahu apa itu data contract dan di mana pipeline memakainya.
- **Detailed explanation:** Data contract = deskripsi tabel yang disepakati: kolom, tipe, nullable, primary key, business key, dan label sensitivitas. Di proyek kontrak ini adalah dict Python TABLES di msig_de/contracts.py (single source of truth). Satu kontrak dipakai berkali-kali: DDL source dibuat dari sini, task schema_validation (schema_validation.validate_dataframe) membandingkan file landing dengan kontrak — kolom hilang = CRITICAL dan run berhenti, kolom tambahan = WARNING; transform memakai column_types() untuk casting TEXT → tipe; data dictionary, klasifikasi PII, dan allowlist metadata AI (M2) juga dibaca dari sini.
- **How to read the code:** Baris 3: pk claim_id dipakai sebagai kolom kedua watermark dan key upsert. Baris 7: updated_at diberi deskripsi 'watermark column' — kontrak juga mendokumentasikan kolom mana yang dipakai incremental.
- **Example:** Dataset V3 sengaja punya schema drift; step03 menolak memuatnya ke V1 (exit code 2, SCHEMA_DRIFT).
- **Relevant source:** msig_de/contracts.py (TABLES, column_names, column_types); msig_de/schema_validation.py; msig_de/etl.py::_cast
- **Common participant question:** Mengapa kontrak ditulis sekali di kode, bukan disalin di tiap script?
- **Technical docs:** [MASTER walkthrough §2 & §4](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [data_dictionary.md](../16_Technical_Documentation/data_dictionary.md) · [configuration_reference.md](../16_Technical_Documentation/configuration_reference.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.1–M1.2 · **Streamlit:** B. Initial Setup → Step 1–4: Config → Source Loading; Database Explorer & ERD

## Slide 10 — Config and SQLAlchemy: YAML settings, role-based access

- **Section:** B. DATA PIPELINE LIFECYCLE · **Status:** Core · **Duration:** 1,5 menit · **New in enhancement**
- **Learning objective:** Peserta membedakan configuration, secret, dan koneksi database, serta mengenal SQLAlchemy.
- **Detailed explanation:** config.yaml berisi pengaturan non-rahasia: strategi watermark (composite), overlap_minutes (10, hanya untuk strategi overlap), safety_lag_seconds (5). msig_de/config.py memuatnya sekali menjadi dict CFG. Rahasia (password database, API key) hanya ada di .env dan tidak pernah di-log. SQLAlchemy adalah library Python untuk koneksi database: get_engine() membuat Engine (pool koneksi, statement_timeout dari config, hide_parameters agar nilai PII tidak muncul di error). role_session() membuka transaksi lalu SET LOCAL ROLE ke role least-privilege; role berlaku sampai transaksi selesai.
- **How to read the code:** Baca config dulu: dua baris yang disorot dipakai di slide watermark (strategi dan safety lag). Lalu db.py: role harus ada di ALLOWED_ROLES; .begin() = commit otomatis bila sukses, rollback bila error; SET LOCAL ROLE membuat task hanya punya hak role tersebut.
- **Relevant source:** 00_Project_Configuration/config.yaml (pipeline); msig_de/config.py (CFG); msig_de/db.py (get_engine, role_session)
- **Common participant question:** Apa risikonya bila safety_lag_seconds ditulis langsung (hardcode) di beberapa file?
- **Technical docs:** [MASTER walkthrough §2 & §4](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [data_dictionary.md](../16_Technical_Documentation/data_dictionary.md) · [configuration_reference.md](../16_Technical_Documentation/configuration_reference.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.1–M1.2 · **Streamlit:** B. Initial Setup → Step 1–4: Config → Source Loading; Database Explorer & ERD

## Slide 11 — Operational vs analytical systems

- **Section:** B. DATA PIPELINE LIFECYCLE   ·   OPTIONAL · **Status:** Optional · **Duration:** 1 menit (opsional)
- **Learning objective:** Peserta paham mengapa query analitik tidak sebaiknya dijalankan langsung di sistem operasional.
- **Detailed explanation:** OLTP melayani banyak transaksi kecil (buat klaim, update status) dan harus cepat untuk satu record. OLAP melayani query besar yang memindai jutaan baris untuk agregasi (approval rate per bulan per produk). Menjalankan query analitik berat di OLTP bisa memperlambat layanan nasabah. Data warehouse = data terstruktur terkurasi untuk analitik. Data lake = penyimpanan murah untuk data mentah dalam berbagai format. Lakehouse = menggabungkan penyimpanan ala lake dengan fitur pengelolaan tabel ala warehouse.
- **Example:** Petugas klaim membuka satu klaim (OLTP). Manajer klaim melihat tren klaim 18 bulan (OLAP).
- **Relevant source:** Kleppmann & Riccomini (2026), DDIA 2nd ed.; Kimball & Ross (2013)
- **Common participant question:** —
- **Technical docs:** [MASTER walkthrough §2 & §4](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [data_dictionary.md](../16_Technical_Documentation/data_dictionary.md) · [configuration_reference.md](../16_Technical_Documentation/configuration_reference.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.1–M1.2 · **Streamlit:** B. Initial Setup → Step 1–4: Config → Source Loading; Database Explorer & ERD

## Slide 12 — ETL vs ELT: where does transformation happen?

- **Section:** B. DATA PIPELINE LIFECYCLE · **Status:** Core · **Duration:** 2 menit
- **Learning objective:** Peserta memahami ETL dan ELT sebagai pilihan desain, bukan tren.
- **Detailed explanation:** ETL: Extract → Transform di mesin pemrosesan (server ETL, Python, Pentaho) → Load ke target yang sudah bersih. ELT: Extract → Load data mentah ke platform target → Transform dengan SQL di dalam target (memanfaatkan mesin database/warehouse). ELT populer karena cloud warehouse kuat dan murah untuk compute, serta data mentah tetap tersedia untuk diproses ulang. ETL tetap relevan ketika data harus dibersihkan atau dimasking SEBELUM masuk ke target (misalnya PII).
- **Relevant source:** Reis & Housley (2022); Kimball & Ross (2013), ch. 19; Project: 04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql
- **Common participant question:** 'Pentaho itu ETL atau ELT?' — diskusikan; jawaban konsep di speaker notes / Trainer guide.
- **Technical docs:** [MASTER walkthrough §2 & §4](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [data_dictionary.md](../16_Technical_Documentation/data_dictionary.md) · [configuration_reference.md](../16_Technical_Documentation/configuration_reference.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.1–M1.2 · **Streamlit:** B. Initial Setup → Step 1–4: Config → Source Loading; Database Explorer & ERD

## Slide 13 — Transformation in practice: before and after

- **Section:** B. DATA PIPELINE LIFECYCLE · **Status:** Core · **Duration:** 1,5 menit
- **Learning objective:** Mengubah konsep transformasi menjadi contoh yang terlihat.
- **Detailed explanation:** Semua nilai di tabel ini benar-benar ada di dataset sintetis V1. Langkah transformasi: data type conversion (teks ke NUMERIC/DATE), standardisasi (trim dan upper-case), pemetaan sinonim (APPRVD → APPROVED), validasi domain (status harus salah satu dari SUBMITTED, UNDER_ASSESSMENT, APPROVED, REJECTED, SETTLED), penanganan missing value (claim_type kosong dicatat sebagai WARNING dan dipublikasikan sebagai UNKNOWN), deduplikasi (claim_number yang dikirim ulang dibuang oleh rule CLM_DUPLICATE_CLAIM_NUMBER).
- **Example:** 'pending' huruf kecil diubah menjadi 'PENDING', tetapi PENDING tidak ada di domain status → dikarantina, bukan ditebak. Pipeline tidak boleh mengarang makna bisnis.
- **Relevant source:** Project: msig_de/etl.py (STATUS_SYNONYMS), msig_de/quality.py (CLM_* rules)
- **Common participant question:** 'Siapa yang memutuskan APPRVD = APPROVED?' — diskusikan; jawaban konsep di speaker notes / Trainer guide.
- **Technical docs:** [MASTER walkthrough §2 & §4](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [data_dictionary.md](../16_Technical_Documentation/data_dictionary.md) · [configuration_reference.md](../16_Technical_Documentation/configuration_reference.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.1–M1.2 · **Streamlit:** B. Initial Setup → Step 1–4: Config → Source Loading; Database Explorer & ERD

## Slide 14 — One batch run: input → process → output, file by file

- **Section:** B. DATA PIPELINE LIFECYCLE · **Status:** Core · **Duration:** 2 menit · **New in enhancement**
- **Learning objective:** Peserta bisa menunjuk file dan function yang bertanggung jawab di setiap tahap batch run.
- **Detailed explanation:** Baris 1: extract() membaca source.* dengan watermark dan menulis landing Parquet per run (13_Infrastructure/runtime/runs/<run_id>/landing), load_raw() memuatnya ke staging.raw_* (semua TEXT). Baris 2: transform() melakukan casting, cleansing, dedup PK ke staging.stg_*, quality gate memutuskan PASS/FAIL (M3), publish() melakukan upsert ke warehouse dalam satu transaksi. Baris 3: reconcile() mencocokkan staging vs warehouse dan menulis monitoring.reconciliation, lalu commit_watermark() memindahkan watermark usulan ke monitoring.watermarks. config.yaml memberi parameter (strategi watermark, safety lag). Yang menjalankan: CLI step04/step05 atau Airflow DAG; keduanya memanggil function yang sama di msig_de/pipeline.py.
- **Example:** Di Streamlit → D. End-to-End Pipeline Execution → Step 5–13 per Run ID, setiap kotak ini terlihat per run.
- **Relevant source:** msig_de/pipeline.py (MAIN_TASKS); msig_de/etl.py; msig_de/quality.py; msig_de/warehouse.py
- **Common participant question:** Tahap mana yang menyimpan data 'apa adanya' sehingga bisa diproses ulang tanpa meminta ulang ke sumber?
- **Technical docs:** [MASTER walkthrough §2 & §4](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [data_dictionary.md](../16_Technical_Documentation/data_dictionary.md) · [configuration_reference.md](../16_Technical_Documentation/configuration_reference.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.1–M1.2 · **Streamlit:** B. Initial Setup → Step 1–4: Config → Source Loading; Database Explorer & ERD

## Slide 15 — Star schema, grain and data marts

- **Section:** B. DATA PIPELINE LIFECYCLE · **Status:** Core · **Duration:** 2,5 menit
- **Learning objective:** Peserta mengerti fakta, dimensi, dan pentingnya grain.
- **Detailed explanation:** Fact table menyimpan peristiwa/ukuran bisnis yang bisa dijumlahkan (claimed_amount, settled_amount). Dimension table menyimpan konteks deskriptif (produk, nasabah, agen, tanggal). Grain = arti dari SATU baris fakta. Kimball menekankan 'declare the grain' sebelum memilih dimensi. Di proyek: fact_claim = satu klaim unik; fact_premium_payment = satu transaksi pembayaran; fact_premium_schedule = satu cicilan jatuh tempo (agar bisa menghitung yang TIDAK dibayar). Data mart = tabel agregat untuk kebutuhan tertentu, misalnya mart_claims_monthly dengan grain year_month × product_code × region.
- **Example:** Satu klaim punya assessment dan settlement; jika di-join sembarangan ke pembayaran premi, jumlah klaim bisa terhitung berkali-kali.
- **Relevant source:** Kimball & Ross (2013), 'declare the grain'; Project: 01_Architecture/star_schema.md
- **Common participant question:** 'Kenapa dimensi pakai SCD Type 1?' — diskusikan; jawaban konsep di speaker notes / Trainer guide.
- **Technical docs:** [MASTER walkthrough §2 & §4](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [data_dictionary.md](../16_Technical_Documentation/data_dictionary.md) · [configuration_reference.md](../16_Technical_Documentation/configuration_reference.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.1–M1.2 · **Streamlit:** B. Initial Setup → Step 1–4: Config → Source Loading; Database Explorer & ERD

## Slide 16 — Full load vs incremental load

- **Section:** C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · **Status:** Core · **Duration:** 1,5 menit
- **Learning objective:** Peserta paham trade-off full vs incremental.
- **Detailed explanation:** Full load: baca semua data setiap kali. Sederhana, mudah dipulihkan, tetapi mahal untuk volume besar dan membebani sistem sumber. Incremental: hanya baca data baru atau berubah sejak proses terakhir yang sukses. Efisien, tetapi butuh mekanisme pencatat posisi (watermark) dan lebih rumit secara correctness.
- **Example:** Rekonsiliasi premi harian cukup memproses pembayaran hari ini, bukan seluruh histori 18 bulan.
- **Relevant source:** 15_Execution_Evidence/04_fundamentals/full_load_full_20261202T064024_9fbede.json; incremental_inc_20261202T064050_d2dacd.json (runs of 2 Dec 2026)
- **Common participant question:** —
- **Technical docs:** [MASTER walkthrough §4 Data Ingestion dan ETL, §9 Warehouse](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [step_by_step_execution.md](../16_Technical_Documentation/step_by_step_execution.md) · [WORKED_EXAMPLES.md](../16_Technical_Documentation/WORKED_EXAMPLES.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.2–M1.4 · **Streamlit:** D. End-to-End Pipeline Execution → Step 5–13 per Run ID; Pipeline & Rekonsiliasi

## Slide 17 — Watermark: remember where the last good run stopped

- **Section:** C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · **Status:** Core · **Duration:** 1 menit · **New in enhancement**
- **Learning objective:** Peserta memahami watermark sebagai bookmark posisi data, sebelum masuk ke jebakannya.
- **Detailed explanation:** Tabel ilustratif: run 1 membaca klaim 101–103; baris terakhir (103, 09:59:30) menjadi watermark. Run 2 hanya meminta baris setelah 09:59:30, sehingga hanya 104 dan 105 diproses. Di proyek watermark disimpan per tabel di monitoring.watermarks sebagai pasangan (last_updated_at, last_pk). Query naif di kanan bawah memakai timestamp saja — itulah yang akan kita perbaiki.
- **Example:** Angka nyata dari proyek ada di slide berikutnya; slide ini sengaja memakai data kecil buatan.
- **Relevant source:** Illustrative example; storage: monitoring.watermarks (03_Database_Setup/sql/05_monitoring_tables.sql)
- **Common participant question:** Kalau watermark adalah 'jam job terakhir berjalan', apa yang terjadi pada baris yang dibuat saat job sedang berjalan?
- **Technical docs:** [MASTER walkthrough §4 Data Ingestion dan ETL, §9 Warehouse](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [step_by_step_execution.md](../16_Technical_Documentation/step_by_step_execution.md) · [WORKED_EXAMPLES.md](../16_Technical_Documentation/WORKED_EXAMPLES.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.2–M1.4 · **Streamlit:** D. End-to-End Pipeline Execution → Step 5–13 per Run ID; Pipeline & Rekonsiliasi

## Slide 18 — Ties: a timestamp-only watermark silently loses rows

- **Section:** C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · **Status:** Core · **Duration:** 2 menit · **New in enhancement**
- **Learning objective:** Peserta melihat dengan contoh kecil mengapa timestamp saja tidak cukup.
- **Detailed explanation:** Lima klaim punya updated_at yang sama. Run 1 berhenti setelah klaim 102 (misalnya karena 103–104 baru commit sesaat kemudian, atau batch dibaca per halaman). Query timestamp-only 'updated_at > 10:00:00' melewati semua baris 10:00:00 — 103 dan 104 hilang selamanya. Mengganti ke '>=' membaca ulang 101–102 (duplikat). Composite watermark menyimpan pasangan (updated_at, pk): baris dengan timestamp sama tetapi pk lebih besar tetap terambil, yang sudah diambil tidak terambil lagi. PostgreSQL mendukung row-value comparison: (a, b) > (x, y) artinya a > x, atau a = x dan b > y.
- **Example:** Batch job malam di sistem klaim sering meng-update ratusan baris pada detik yang sama.
- **Relevant source:** Illustrative example; logic as in msig_de/etl.py docstring (failure mode 1: ties)
- **Common participant question:** Mengapa '>=' juga salah, walaupun tidak ada baris yang hilang?
- **Technical docs:** [MASTER walkthrough §4 Data Ingestion dan ETL, §9 Warehouse](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [step_by_step_execution.md](../16_Technical_Documentation/step_by_step_execution.md) · [WORKED_EXAMPLES.md](../16_Technical_Documentation/WORKED_EXAMPLES.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.2–M1.4 · **Streamlit:** D. End-to-End Pipeline Execution → Step 5–13 per Run ID; Pipeline & Rekonsiliasi

## Slide 19 — Composite watermark in etl.py: (updated_at, pk)

- **Section:** C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · **Status:** Core · **Duration:** 2 menit · **New in enhancement**
- **Learning objective:** Peserta bisa membaca implementasi composite watermark di extract() dan menghubungkannya dengan latihan M1.4.
- **Detailed explanation:** extract() dipanggil task incremental_extract (msig_de/pipeline.py) dengan role msig_staging_processor. Untuk setiap tabel di config pipeline.incremental_tables: ambil watermark COMMITTED; bila mode FULL atau belum ada watermark → baca semua s.d. :upper; bila strategi overlap → baca ulang jendela (dibahas nanti); default composite → (updated_at, pk) > (:wm_ts, :wm_pk) AND updated_at <= :upper. Hasil diurutkan (updated_at, pk), ditulis ke landing Parquet sebagai teks, dan baris terakhir diusulkan sebagai watermark baru di monitoring.watermark_pending — BELUM di-commit.
- **How to read the code:** Baris 7 (sorot): kondisi composite + batas atas dalam satu WHERE. Baris 8: ORDER BY kolom yang sama dengan watermark — tanpa ini 'baris terakhir' tidak bermakna. Baris 11: pasangan baru (new_ts, new_pk). Baris 8 aslinya lebih panjang (conn, params=params) dan dipotong dengan '...'.
- **Example:** Bukti read-only 13 Desember 2026 (SELECT updated_at, count(*) FROM source.claims GROUP BY 1 HAVING count(*) > 1): 152 nilai updated_at dipakai bersama oleh 310 klaim; kelompok terbesar 8 klaim pada 2026-06-30 16:59:00 UTC (23:59 WIB). cek.py M1 sengaja memilih watermark di tengah kelompok ties seperti ini untuk menguji query latihan M1.4.
- **Relevant source:** msig_de/etl.py lines 79–95; read-only SQL on source.claims (13 Dec 2026); 17_Praktikum/cek.py (cek_m1)
- **Common participant question:** Kalau ORDER BY hanya updated_at, mengapa watermark baru bisa salah?
- **Technical docs:** [MASTER walkthrough §4 Data Ingestion dan ETL, §9 Warehouse](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [step_by_step_execution.md](../16_Technical_Documentation/step_by_step_execution.md) · [WORKED_EXAMPLES.md](../16_Technical_Documentation/WORKED_EXAMPLES.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.2–M1.4 · **Streamlit:** D. End-to-End Pipeline Execution → Step 5–13 per Run ID; Pipeline & Rekonsiliasi

## Slide 20 — Safety lag: stop a few seconds before now()

- **Section:** C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · **Status:** Core · **Duration:** 1,5 menit · **New in enhancement**
- **Learning objective:** Peserta memahami mengapa extract berhenti beberapa detik sebelum 'sekarang' dan apa batasnya.
- **Detailed explanation:** Timeline ilustratif: run mulai saat now() database = 10:00:08. upper = now() − 5 detik = 10:00:03. Baris di (W0, upper] diambil (hijau). Baris yang berubah dalam 5 detik terakhir (kuning) ditunda ke run berikutnya — tidak hilang, karena updated_at-nya lebih besar dari watermark baru. Transaksi pendek yang commit dalam 5 detik sudah terlihat saat batas atas tercapai. Batasnya: transaksi yang commit jauh lebih lambat dari 5 detik dengan updated_at lama tetap bisa tertinggal di belakang watermark (late-arriving data).
- **Example:** Feed rumah sakit mengirim batch yang tertunda 48 jam dengan updated_at asli — safety lag 5 detik tidak menolong; perlu overlap re-read atau CDC.
- **Relevant source:** Illustrative timeline; values from 00_Project_Configuration/config.yaml (safety_lag_seconds: 5)
- **Common participant question:** Kalau safety lag dinaikkan menjadi 1 jam, apa untung dan ruginya?
- **Technical docs:** [MASTER walkthrough §4 Data Ingestion dan ETL, §9 Warehouse](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [step_by_step_execution.md](../16_Technical_Documentation/step_by_step_execution.md) · [WORKED_EXAMPLES.md](../16_Technical_Documentation/WORKED_EXAMPLES.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.2–M1.4 · **Streamlit:** D. End-to-End Pipeline Execution → Step 5–13 per Run ID; Pipeline & Rekonsiliasi

## Slide 21 — Upper bound in code: one database clock, one config value

- **Section:** C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · **Status:** Core · **Duration:** 1,5 menit · **New in enhancement**
- **Learning objective:** Peserta bisa menjelaskan asal setiap komponen batas atas dan batasnya.
- **Detailed explanation:** upper dihitung sekali per run di dalam transaksi role_session('msig_staging_processor'). now() berasal dari database (di PostgreSQL now() = waktu mulai transaksi), jadi semua tabel dibatasi titik waktu yang sama → snapshot konsisten antar tabel. safety_lag_seconds = 5 dibaca dari config. upper dipakai di WHERE setiap tabel dan disimpan di kolom upper_bound tabel monitoring.watermark_pending untuk audit. Baris yang lebih baru dari upper diambil run berikutnya. Batas: safety lag tidak menjamin semua late-arriving data tertangkap.
- **How to read the code:** Baris 1: transaksi + role. Baris 2: SQL now() − interval. Baris 3: nilai lag dari CFG (config.yaml) sebagai bind parameter :s — bukan string yang digabung.
- **Example:** Di Streamlit → D. End-to-End Pipeline Execution → Step 5–13 per Run ID, buka langkah incremental_extract untuk melihat upper_bound dan rows_extracted per tabel.
- **Relevant source:** msig_de/etl.py lines 72–74, 87, 100–104; 00_Project_Configuration/config.yaml line 31
- **Common participant question:** Mengapa memakai jam database, bukan datetime.now() di Python?
- **Technical docs:** [MASTER walkthrough §4 Data Ingestion dan ETL, §9 Warehouse](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [step_by_step_execution.md](../16_Technical_Documentation/step_by_step_execution.md) · [WORKED_EXAMPLES.md](../16_Technical_Documentation/WORKED_EXAMPLES.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.2–M1.4 · **Streamlit:** D. End-to-End Pipeline Execution → Step 5–13 per Run ID; Pipeline & Rekonsiliasi

## Slide 22 — Late data, overlap re-read and clock skew

- **Section:** C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · **Status:** Core · **Duration:** 2 menit · **New in enhancement**
- **Learning objective:** Peserta mengenal tiga sumber kehilangan data yang tidak diselesaikan composite watermark, dan pilihan mitigasinya.
- **Detailed explanation:** Late-arriving data: baris dengan updated_at lebih tua dari watermark (transaksi panjang, feed tertunda) tidak akan pernah terbaca oleh (updated_at, pk) > watermark. Overlap re-read: strategi alternatif di kode (config pipeline.watermark_strategy: overlap) membaca ulang jendela updated_at > :wm_ts − overlap_minutes (10 menit). Baris yang terbaca ulang tidak menimbulkan dobel karena transform menyisakan versi terakhir per PK dan publish memakai upsert idempoten — biayanya membaca ulang setiap run. Default proyek tetap composite. Clock skew: bila beberapa server aplikasi menulis updated_at dengan jam berbeda beberapa detik, server berjam cepat bisa mendorong watermark melewati baris dari server berjam lambat. Proyek tidak menyelesaikan clock skew secara penuh (dicatat sebagai keterbatasan di docstring etl.py); mitigasi umum: timestamp dibuat database (satu jam), overlap window, atau CDC yang membaca urutan WAL.
- **Example:** Feed klaim dari TPA tertunda 48 jam → overlap 10 menit pun tidak cukup; pilih CDC atau rekonsiliasi terhadap sumber per periode.
- **Relevant source:** msig_de/etl.py docstring + line 84; 00_Project_Configuration/config.yaml (watermark_strategy, overlap_minutes)
- **Common participant question:** Untuk feed yang sering terlambat beberapa menit, strategi mana yang Anda pilih dan mengapa?
- **Technical docs:** [MASTER walkthrough §4 Data Ingestion dan ETL, §9 Warehouse](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [step_by_step_execution.md](../16_Technical_Documentation/step_by_step_execution.md) · [WORKED_EXAMPLES.md](../16_Technical_Documentation/WORKED_EXAMPLES.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.2–M1.4 · **Streamlit:** D. End-to-End Pipeline Execution → Step 5–13 per Run ID; Pipeline & Rekonsiliasi

## Slide 23 — Commit rule: the watermark moves only after success

- **Section:** C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · **Status:** Core · **Duration:** 2,5 menit
- **Learning objective:** Peserta bisa menjelaskan watermark dan aturan commit-nya.
- **Detailed explanation:** Watermark = checkpoint yang mencatat sampai mana data sudah diproses DENGAN SUKSES. Di proyek disimpan di monitoring.watermarks per tabel sebagai pasangan (last_updated_at, last_pk). Saat extract, pipeline mengambil baris dengan (updated_at, pk) > (last_ts, last_pk) dan updated_at <= batas atas (now() − 5 detik, agar transaksi yang belum commit tidak terlewat). Watermark baru hanya DIUSULKAN (monitoring.watermark_pending). Baru setelah warehouse_publish dan reconciliation sukses, commit_watermark memindahkannya ke tabel resmi. Fungsi commit bahkan menolak jika dua task itu belum sukses.
- **Example:** Jika watermark maju padahal publish gagal, 40-an klaim hari itu tidak akan pernah diambil lagi — laporan klaim bulanan kurang tanpa ada yang sadar.
- **Relevant source:** Project: msig_de/etl.py, msig_de/warehouse.py::commit_watermark; 15_Execution_Evidence/11_scenarios/scenario_D.json
- **Common participant question:** 'Apa yang terjadi pada run berikutnya bila watermark tetap W0?' Biarkan peserta menjawab dengan istilah 'extract ulang' dan 'upsert'.
- **Technical docs:** [MASTER walkthrough §4 Data Ingestion dan ETL, §9 Warehouse](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [step_by_step_execution.md](../16_Technical_Documentation/step_by_step_execution.md) · [WORKED_EXAMPLES.md](../16_Technical_Documentation/WORKED_EXAMPLES.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.2–M1.4 · **Streamlit:** D. End-to-End Pipeline Execution → Step 5–13 per Run ID; Pipeline & Rekonsiliasi

## Slide 24 — commit_watermark(): no success, no new watermark

- **Section:** C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · **Status:** Core · **Duration:** 1,5 menit · **New in enhancement**
- **Learning objective:** Peserta melihat bahwa aturan 'commit hanya setelah sukses' ditegakkan oleh kode, bukan oleh disiplin operator.
- **Detailed explanation:** commit_watermark() menghitung di monitoring.task_runs apakah warehouse_publish DAN reconciliation berstatus SUCCESS untuk run ini. Bila tidak dua-duanya → RuntimeError, watermark tetap. Bila lolos, watermark usulan dari monitoring.watermark_pending di-upsert ke monitoring.watermarks, dengan syarat pasangan baru tidak lebih kecil dari yang lama (watermark tidak pernah mundur). Task commit_watermark juga ada di daftar NO_RETRY. Scenario D membuktikannya: publish dipaksa gagal → run FAILED → watermark klaim tetap 2026-07-29 19:51:38+07 → safe rerun SUCCESS → watermark maju ke 2026-07-30 19:54:16+07.
- **How to read the code:** Baris 1–4: query guard (SQL dibungkus ulang agar muat; isinya sama). Baris 5–6: tolak bila hasil ≠ 2. Baris 7: komentar ringkasan INSERT … SELECT (dihilangkan). Baris 8–9: syarat ON CONFLICT — row-value comparison lagi, kali ini untuk mencegah mundur.
- **Relevant source:** msig_de/warehouse.py::commit_watermark lines 264–279; 15_Execution_Evidence/11_scenarios/scenario_D.json
- **Common participant question:** Mengapa guard memeriksa reconciliation juga, bukan hanya warehouse_publish?
- **Technical docs:** [MASTER walkthrough §4 Data Ingestion dan ETL, §9 Warehouse](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [step_by_step_execution.md](../16_Technical_Documentation/step_by_step_execution.md) · [WORKED_EXAMPLES.md](../16_Technical_Documentation/WORKED_EXAMPLES.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.2–M1.4 · **Streamlit:** D. End-to-End Pipeline Execution → Step 5–13 per Run ID; Pipeline & Rekonsiliasi

## Slide 25 — Idempotency: running twice must give the same warehouse

- **Section:** C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · **Status:** Core · **Duration:** 1,5 menit · **New in enhancement**
- **Learning objective:** Peserta memahami idempotency dengan contoh, sebelum melihat SQL upsert.
- **Detailed explanation:** Idempotent = dijalankan berulang menghasilkan state akhir yang sama. Contoh ilustratif: INSERT biasa menambah baris setiap kali (dobel). UPSERT pada claim_id menyisipkan bila belum ada, memperbarui bila sudah ada — dan guard versi (source_updated_at) menolak salinan lama yang datang terlambat sehingga status APPROVED tidak tertimpa SUBMITTED. Grain fact_claim = satu baris per klaim; karena itu update status tidak menambah baris.
- **Example:** Ini juga yang membuat strategi overlap aman: baris yang dibaca ulang hanya di-upsert ulang.
- **Relevant source:** Illustrative example; grain of fact_claim = one row per claim_id (01_Architecture/star_schema.md)
- **Common participant question:** Apa yang terjadi pada laporan klaim bulanan bila publish tidak idempoten dan Airflow me-retry 3 kali?
- **Technical docs:** [MASTER walkthrough §4 Data Ingestion dan ETL, §9 Warehouse](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [step_by_step_execution.md](../16_Technical_Documentation/step_by_step_execution.md) · [WORKED_EXAMPLES.md](../16_Technical_Documentation/WORKED_EXAMPLES.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.2–M1.4 · **Streamlit:** D. End-to-End Pipeline Execution → Step 5–13 per Run ID; Pipeline & Rekonsiliasi

## Slide 26 — Upsert: insert new, update newer, ignore older

- **Section:** C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · **Status:** Core · **Duration:** 2 menit · **New in enhancement**
- **Learning objective:** Peserta bisa membaca upsert yang membuat publish idempoten dan melihat buktinya.
- **Detailed explanation:** warehouse.publish() menjalankan daftar UPSERTS dalam satu transaksi dengan role msig_publisher. Untuk fact_claim: ambil baris stg_claims milik run ini yang VALID/WARNING dan bukan duplikat; bila claim_id sudah ada → UPDATE, tetapi hanya bila source_updated_at baru ≥ yang lama (versi lama yang terlambat tidak menimpa). Tiga lapis idempotency lain: load_raw dan transform menghapus dulu baris _run_id yang sama lalu menulis ulang; transform menyisakan versi terakhir per PK dalam batch; publish atomik. Evidence incremental run inc_20261202T064050_d2dacd: 75 baris klaim diekstrak (35 klaim baru + 40 update), 1 dikarantina, 74 dipublikasikan; fact_claim 16.666 → 16.701 (+35 = hanya klaim baru). Rerun inc_20261202T064052_8b9daa: 0 baris diekstrak, fact_claim tetap 16.701, total amount sama (idempotent: true).
- **How to read the code:** Baris 4: hanya baris lolos kualitas yang dipublikasikan. Baris 5 (sorot): ON CONFLICT pada grain key. Baris 6 (sorot): guard versi — inilah yang membuat urutan kedatangan tidak penting.
- **Example:** Streamlit → D. End-to-End Pipeline Execution → Pipeline & Rekonsiliasi memperlihatkan run dan jumlah baris per run.
- **Relevant source:** msig_de/warehouse.py UPSERTS['fact_claim'] lines 117–140; etl.py load_raw/transform; 15_Execution_Evidence/04_fundamentals/incremental_inc_20261202T064050_d2dacd.json
- **Common participant question:** Mengapa 40 update klaim tidak menambah jumlah baris fact_claim?
- **Technical docs:** [MASTER walkthrough §4 Data Ingestion dan ETL, §9 Warehouse](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [step_by_step_execution.md](../16_Technical_Documentation/step_by_step_execution.md) · [WORKED_EXAMPLES.md](../16_Technical_Documentation/WORKED_EXAMPLES.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.2–M1.4 · **Streamlit:** D. End-to-End Pipeline Execution → Step 5–13 per Run ID; Pipeline & Rekonsiliasi

## Slide 27 — Reconciliation: every extracted row is accounted for

- **Section:** C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · **Status:** Core · **Duration:** 2 menit · **New in enhancement**
- **Learning objective:** Peserta bisa membaca tabel rekonsiliasi, tahu formulanya dari kode, dan tahu batasnya.
- **Detailed explanation:** warehouse.reconcile() berjalan untuk 4 tabel (customers, policies, premium_payments, claims). Per tabel: staged = jumlah baris stg_* run ini; extracted_count = distinct PK di raw_* (harus sama dengan staged); expected = staged − quarantined − duplicates; published = baris warehouse dengan loaded_run_id = run ini. PASS bila difference = 0, raw = staged, dan total amount staged valid = amount warehouse (selisih < 0,01). Hasil ditulis ke monitoring.reconciliation; ada FAIL → RuntimeError → commit_watermark tidak berjalan. Angka nyata full load run full_20261202T064024_9fbede: claims 17.191 = 16.666 published + 374 quarantined + 151 duplicates. Quarantined = gagal rule ERROR/CRITICAL (staging.quarantine); duplicates = ditandai rule dedup, misalnya claim_number yang dikirim dua kali. Batas penting: source_count disimpan untuk audit tetapi tidak dibandingkan, jadi rekonsiliasi membuktikan tidak ada yang hilang SETELAH extract; kelengkapan extract dijaga oleh watermark (dan idealnya rekonsiliasi terhadap sumber per periode).
- **Example:** Incremental run inc_20261202T064050_d2dacd: claims 75 = 74 + 1 + 0, PASS. Database Anda (run lebih baru) bisa menunjukkan angka lain — bacalah dengan formula yang sama.
- **Relevant source:** msig_de/warehouse.py::reconcile lines 208–254; 15_Execution_Evidence/04_fundamentals/full_load_full_20261202T064024_9fbede.json
- **Common participant question:** Kalau difference = 0 tetapi amount berbeda, apa kemungkinan penyebabnya?
- **Technical docs:** [MASTER walkthrough §4 Data Ingestion dan ETL, §9 Warehouse](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [step_by_step_execution.md](../16_Technical_Documentation/step_by_step_execution.md) · [WORKED_EXAMPLES.md](../16_Technical_Documentation/WORKED_EXAMPLES.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.2–M1.4 · **Streamlit:** D. End-to-End Pipeline Execution → Step 5–13 per Run ID; Pipeline & Rekonsiliasi

## Slide 28 — Incremental pitfalls and the control for each (recap)

- **Section:** C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · **Status:** Core · **Duration:** 1 menit · **New in enhancement**
- **Learning objective:** Merangkum section C dalam satu tabel masalah → kontrol → lokasi kode → status.
- **Detailed explanation:** Ties → composite watermark (default). Late commit pendek → batas atas now() − 5 detik (mitigasi, bukan jaminan). Data lebih tua dari watermark → overlap re-read (opsional di config) atau CDC (kode ada, tidak dieksekusi karena Docker tidak tersedia). Clock skew → tidak diselesaikan penuh; keterbatasan yang didokumentasikan. Rerun/redelivery → upsert idempoten + dedup, terbukti rerun 0 baris. Batch gagal → commit setelah publish + reconcile, terbukti Scenario D. Catatan istilah: watermark di stream processing (event-time watermark, Dataflow/Flink) adalah konsep berbeda.
- **Relevant source:** msig_de/etl.py; msig_de/warehouse.py; 00_Project_Configuration/config.yaml; Akidau et al. (2015) for event-time watermark
- **Common participant question:** Kontrol mana yang menurut Anda paling sering dilupakan di pipeline buatan sendiri?
- **Technical docs:** [MASTER walkthrough §4 Data Ingestion dan ETL, §9 Warehouse](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [step_by_step_execution.md](../16_Technical_Documentation/step_by_step_execution.md) · [WORKED_EXAMPLES.md](../16_Technical_Documentation/WORKED_EXAMPLES.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.2–M1.4 · **Streamlit:** D. End-to-End Pipeline Execution → Step 5–13 per Run ID; Pipeline & Rekonsiliasi

## Slide 29 — Where does it run? A .py file is not always a CLI

- **Section:** C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · **Status:** Core · **Duration:** 1 menit · **New in enhancement**
- **Learning objective:** Peserta tahu di mana setiap perintah dijalankan dan di mana output diperiksa.
- **Detailed explanation:** TERMINAL / CLI: program sekali jalan (step04, step05, run_streaming_demo.py, cek.py) dari root repo dengan venv aktif (atau .venv/bin/python). VS CODE: membaca kode inti (msig_de/etl.py — referensi, jangan diedit) dan mengedit file latihan. DATABASE CLIENT: query read-only (psql, DBeaver, atau Streamlit DB Explorer). STREAMLIT UI: aplikasi Python yang menghasilkan GUI web; berjalan sebagai persistent service di 127.0.0.1:8501 (make app). AIRFLOW UI: scheduler adalah persistent service; DAG adalah scheduled task yang memanggil function pipeline yang sama.
- **Example:** msig_de/etl.py tidak pernah dijalankan langsung — ia library yang dipanggil oleh step05, Airflow, dan Streamlit Execution Control.
- **Relevant source:** 12_Application/app.py; 09_Airflow_Orchestration/dags/dag_02_incremental_watermark.py; 17_Praktikum/M1_Fundamentals/LAB.md
- **Common participant question:** Kalau Streamlit mati, apakah pipeline Airflow ikut berhenti? Mengapa?
- **Technical docs:** [MASTER walkthrough §4 Data Ingestion dan ETL, §9 Warehouse](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [step_by_step_execution.md](../16_Technical_Documentation/step_by_step_execution.md) · [WORKED_EXAMPLES.md](../16_Technical_Documentation/WORKED_EXAMPLES.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.2–M1.4 · **Streamlit:** D. End-to-End Pipeline Execution → Step 5–13 per Run ID; Pipeline & Rekonsiliasi

## Slide 30 — Demo: incremental run, rerun and watermark commit

- **Section:** C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · **Status:** Core · **Duration:** 4 menit (demo trainer) · **New in enhancement**
- **Learning objective:** Mendemonstrasikan incremental, idempotency, dan commit watermark secara langsung.
- **Detailed explanation:** Langkah 1–2: tunjukkan docstring step05 dan baris composite/upper di etl.py. Langkah 3: jalankan dari root repo. PERHATIAN: --simulate 1 menulis 1 hari bisnis ke schema source dan memajukan source.simulation_clock (tidak bisa di-undo tanpa mengulang M1.1) — lakukan sekali sebagai demo trainer. Langkah 4: baca JSON — simulated (klaim baru, update, pembayaran), before/after fact_claim_rows, rerun_extracted harus 0, idempotent true, watermarks_after berisi committed_run_id rerun. Langkah 5: query monitoring.watermarks dan jalankan cek.py M1 (baris 'Incremental load SUCCESS', 'Rerun idempoten', 'Watermark ter-commit'). Langkah 6: Streamlit → D. End-to-End Pipeline Execution → Pipeline & Rekonsiliasi untuk tabel rekonsiliasi dan watermark. Langkah 7: lanjut ke latihan M1.4.
- **Example:** Expected output (contoh dari evidence 2 Des 2026, angka Anda berbeda): before 16.666 → after 16.701 → after_rerun 16.701; rerun_extracted 0; idempotent true.
- **Relevant source:** 17_Praktikum/M1_Fundamentals/LAB.md (M1.3); 04_Data_Engineering_Fundamentals/step05_incremental_load.py
- **Demo instruction (as on slide):** Demo: incremental run, rerun and watermark commit C. FULL LOAD, INCREMENTAL LOAD, WATERMARK Demo objective: Only changes are read, a rerun reads nothing, the watermark moves only after success. Prerequisite: M1.1–M1.2 done (full load SUCCESS); PostgreSQL up; repo root; venv active. Step 1 — Open file VS CODE 04_Data_Engineering_Fundamentals/step05_incremental_load.py (docstring) and msig_de/etl.py → extract() Step 2 — Review logic VS CODE composite WHERE + upper (etl.py lines 72–89); guard in warehouse.commit_watermark() Step 3 — Execute TERMINAL / CLI python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --rerun Step 4 — Inspect output TERMINAL / CLI JSON keys: simulated, before, after, rerun_extracted, idempotent, watermarks_after Step 5 — Validate DATABASE CLIENT SELECT table_name, last_updated_at, last_pk, committed_run_id FROM monitoring.watermarks; then python 17_Praktikum/cek.py M1 Step 6 — Interpret STREAMLIT UI Pipeline & Rekonsiliasi: fact_claim grows by new claims only; rerun = 0 rows; PASS Step 7 — Next VS CODE Exercise M1.4: 17_Praktikum/M1_Fundamentals/latihan/m1_watermark.py
- **Common participant question:** Sebelum menekan Enter: tebak, berapa baris yang diekstrak oleh rerun?
- **Technical docs:** [MASTER walkthrough §4 Data Ingestion dan ETL, §9 Warehouse](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [step_by_step_execution.md](../16_Technical_Documentation/step_by_step_execution.md) · [WORKED_EXAMPLES.md](../16_Technical_Documentation/WORKED_EXAMPLES.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.2–M1.4 · **Streamlit:** D. End-to-End Pipeline Execution → Step 5–13 per Run ID; Pipeline & Rekonsiliasi

## Slide 31 — Knowledge check: incremental load and watermark

- **Section:** C. FULL LOAD, INCREMENTAL LOAD, WATERMARK · **Status:** Core · **Duration:** 3 menit · **New in enhancement**
- **Learning objective:** Mengecek pemahaman section C (watermark, safety lag, idempotency, rekonsiliasi).
- **Detailed explanation:** Pertanyaan menguji pemahaman, bukan hafalan. Kunci jawaban dan pembahasan ada di M1_Trainer_Teaching_Guide.md bagian Knowledge check (trainer only).
- **Relevant source:** —
- **Common participant question:** Minta peserta menunjuk slide/kode yang mendukung jawabannya.
- **Technical docs:** [MASTER walkthrough §4 Data Ingestion dan ETL, §9 Warehouse](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [step_by_step_execution.md](../16_Technical_Documentation/step_by_step_execution.md) · [WORKED_EXAMPLES.md](../16_Technical_Documentation/WORKED_EXAMPLES.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.2–M1.4 · **Streamlit:** D. End-to-End Pipeline Execution → Step 5–13 per Run ID; Pipeline & Rekonsiliasi

## Slide 32 — Batch vs streaming: two processing models

- **Section:** D. BATCH AND STREAMING · **Status:** Core · **Duration:** 2 menit
- **Learning objective:** Peserta melihat batch dan streaming sebagai model pemrosesan, bukan nama tool.
- **Detailed explanation:** Batch: data dikumpulkan dulu, lalu diproses pada jadwal tertentu sebagai dataset terbatas (bounded) — misalnya semua klaim hari kemarin diproses jam 01.00. Streaming: data diproses terus-menerus begitu event datang (unbounded), latensi detik atau milidetik.
- **Example:** Batch: laporan klaim harian, rekonsiliasi premi harian, performa polis bulanan. Streaming: monitoring klaim near-real-time, monitoring transaksi, sinyal risiko fraud, dashboard operasional.
- **Relevant source:** Kleppmann & Riccomini (2026); Akidau et al. (2015)
- **Common participant question:** —
- **Technical docs:** [04_Data_Engineering_Fundamentals/streaming/README.md](../04_Data_Engineering_Fundamentals/streaming/README.md) · [known_limitations.md](../16_Technical_Documentation/known_limitations.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.3 · **Streamlit:** — (streaming demo is CLI-only; no Streamlit page)

## Slide 33 — Choose by business need, not by fashion

- **Section:** D. BATCH AND STREAMING · **Status:** Core · **Duration:** 2 menit
- **Learning objective:** Peserta mampu memilih model pemrosesan berdasarkan kebutuhan.
- **Detailed explanation:** Batch: trigger jadwal, latensi menit–jam, kompleksitas rendah, recovery dengan rerun. Streaming: trigger event, latensi milidetik–detik, kompleksitas tinggi (broker, offset, schema evolution), recovery dengan replay dari offset. CDC: menangkap semua commit termasuk DELETE dari log database, latensi detik, butuh konfigurasi database khusus.
- **Example:** Fraud signal pada klaim baru mungkin butuh menit; laporan kinerja produk cukup harian.
- **Relevant source:** Project: 04_Data_Engineering_Fundamentals/streaming/README.md; 15_Execution_Evidence/04_streaming/streaming_demo_results.json
- **Common participant question:** 'Kapan memilih streaming?' — diskusikan; jawaban konsep di speaker notes / Trainer guide.
- **Technical docs:** [04_Data_Engineering_Fundamentals/streaming/README.md](../04_Data_Engineering_Fundamentals/streaming/README.md) · [known_limitations.md](../16_Technical_Documentation/known_limitations.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.3 · **Streamlit:** — (streaming demo is CLI-only; no Streamlit page)

## Slide 34 — Database state vs event

- **Section:** D. BATCH AND STREAMING · **Status:** Core · **Duration:** 1,5 menit
- **Learning objective:** Membangun intuisi event sebelum masuk Kafka.
- **Detailed explanation:** Urutan penjelasan: transaksi → event. Database state = kondisi saat ini (stok = 99). Event = catatan bahwa sesuatu terjadi (stok berubah dari 100 menjadi 99 karena penjualan, jam 10.15). State hanya menyimpan hasil akhir; event menyimpan perubahan dan konteksnya. Business event dibuat aplikasi dengan makna bisnis ('ClaimApproved'). Database change event dibuat dari log database ('UPDATE baris claims id 18002').
- **Example:** Event bisa membawa datanya sendiri (payload) sehingga consumer tidak perlu query balik ke database.
- **Relevant source:** Kafka documentation — Introduction; Project: streaming/cdc/samples/03_update.json (hand-written sample)
- **Common participant question:** —
- **Technical docs:** [04_Data_Engineering_Fundamentals/streaming/README.md](../04_Data_Engineering_Fundamentals/streaming/README.md) · [known_limitations.md](../16_Technical_Documentation/known_limitations.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.3 · **Streamlit:** — (streaming demo is CLI-only; no Streamlit page)

## Slide 35 — Producer → Kafka → Consumer

- **Section:** D. BATCH AND STREAMING · **Status:** Core · **Duration:** 2,5 menit
- **Learning objective:** Peserta bisa menjelaskan apa yang diterima, disimpan, dan dibaca Kafka.
- **Detailed explanation:** Urutan: Producer → Kafka → Consumer. Producer = aplikasi/connector yang menulis event. Kafka = platform event streaming yang menerima, menyimpan secara durable, dan menyediakan event. Topic = 'folder' bernama untuk event sejenis (di proyek: insurance.claims.events, 3 partition). Partition = topic dipecah agar bisa diproses paralel; event dengan key yang sama masuk partition yang sama sehingga urutannya terjaga per key. Offset = nomor urut event di dalam partition — seperti nomor halaman. Consumer group = sekelompok consumer yang berbagi pekerjaan membaca satu topic. Retention = berapa lama event disimpan; event TIDAK dihapus setelah dibaca, sehingga bisa di-replay dari offset tertentu.
- **Example:** Event perubahan status klaim dibaca oleh consumer dashboard operasional dan sekaligus oleh consumer yang menulis ke staging.
- **Relevant source:** Apache Kafka documentation — Introduction (kafka.apache.org/intro)
- **Common participant question:** 'Apakah Kafka dijalankan di proyek?' — diskusikan; jawaban konsep di speaker notes / Trainer guide.
- **Technical docs:** [04_Data_Engineering_Fundamentals/streaming/README.md](../04_Data_Engineering_Fundamentals/streaming/README.md) · [known_limitations.md](../16_Technical_Documentation/known_limitations.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.3 · **Streamlit:** — (streaming demo is CLI-only; no Streamlit page)

## Slide 36 — Producer → Broker → Consumer → Destination in our code

- **Section:** D. BATCH AND STREAMING · **Status:** Core · **Duration:** 2 menit · **New in enhancement**
- **Learning objective:** Peserta bisa memetakan Producer, Broker, Consumer, dan Destination ke file nyata dan tahu siapa memproses event.
- **Detailed explanation:** Producer (producer.py, send/relay_outbox): menulis event ke broker dengan key = aggregate_id — key yang sama selalu masuk partition yang sama (zlib.crc32(key) % 3 di local_log.py), sehingga urutan per klaim terjaga. Broker: di demo LocalLog (local_log.py) — pengganti lokal Kafka berbasis file JSONL per partition, offset = nomor baris; Kafka asli ada di kafka_client.py tetapi tidak dijalankan (tidak ada Docker). Broker hanya menyimpan dan menyediakan event; ia tidak memproses. Consumer (consumer.py, LocalConsumer.poll): membaca mulai offset yang sudah di-commit, memvalidasi event (event_contract.py), menulis ke destination, lalu commit offset. Destination: staging.stream_claim_events (PK event_id). Offset per consumer group disimpan di staging.stream_consumer_offsets; record invalid ke file DLQ.
- **Example:** Yang memproses event adalah consumer, bukan broker.
- **Relevant source:** 04_Data_Engineering_Fundamentals/streaming/producer.py, local_log.py, kafka_client.py, consumer.py, sql/01_stream_tables.sql
- **Common participant question:** Kalau dua consumer group membaca topic yang sama, apakah mereka saling mengganggu offset?
- **Technical docs:** [04_Data_Engineering_Fundamentals/streaming/README.md](../04_Data_Engineering_Fundamentals/streaming/README.md) · [known_limitations.md](../16_Technical_Documentation/known_limitations.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.3 · **Streamlit:** — (streaming demo is CLI-only; no Streamlit page)

## Slide 37 — Consumer offset: commit after writing, not before

- **Section:** D. BATCH AND STREAMING · **Status:** Core · **Duration:** 2 menit · **New in enhancement**
- **Learning objective:** Peserta memahami consumer offset dan mengapa urutan write → commit menentukan loss vs duplicate.
- **Detailed explanation:** Consumer offset = posisi berikutnya yang akan dibaca consumer group di setiap partition. Bila offset di-commit SEBELUM data ditulis lalu crash, event yang belum ditulis tidak akan dibaca lagi → hilang (at-most-once). Kode proyek commit SETELAH semua record partition ditulis (consumer.py baris 135): crash di antaranya membuat event dikirim ulang (at-least-once), dan INSERT … ON CONFLICT (event_id) DO NOTHING membuang duplikatnya — hasil efektif sekali. Mode Kafka (kafka_client.py) sama: enable.auto.commit = False dan c.commit(asynchronous=False) setelah handle_batch menulis ke PostgreSQL; producer Kafka dikonfigurasi idempotent (enable.idempotence, acks=all).
- **How to read the code:** Baris 2: sink idempoten. Baris 4–5: rowcount 0 berarti event sudah ada → dihitung duplicates_skipped. Baris 8: commit offset berikutnya = offset terakhir + 1, setelah loop write selesai.
- **Relevant source:** 04_Data_Engineering_Fundamentals/streaming/consumer.py lines 32–38, 124–136; kafka_client.py (run)
- **Common participant question:** Mengapa at-least-once + sink idempoten lebih mudah dicapai daripada exactly-once murni?
- **Technical docs:** [04_Data_Engineering_Fundamentals/streaming/README.md](../04_Data_Engineering_Fundamentals/streaming/README.md) · [known_limitations.md](../16_Technical_Documentation/known_limitations.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.3 · **Streamlit:** — (streaming demo is CLI-only; no Streamlit page)

## Slide 38 — Crash test evidence: no loss, no duplicates (local log)

- **Section:** D. BATCH AND STREAMING · **Status:** Core · **Duration:** 2 menit · **New in enhancement**
- **Learning objective:** Peserta membaca bukti nyata bahwa commit-after-write + sink idempoten bekerja.
- **Detailed explanation:** Producer menulis 3.818 event dari outbox + 60 event v1 + 5 event v2 = 3.883 event valid unik, ditambah 1 event invalid, 1 record poison (bukan JSON), dan 3 duplikat retry producer. Consumer di-crash setelah 40 record: 40 baris sudah di tabel, offset belum di-commit (0/0/0). Restart: membaca 3.888 record dari awal, 3.843 baru disisipkan, 43 duplikat dibuang (40 redelivery + 3 retry), 2 ke DLQ; total 3.883 = ekspektasi. Replay dari earliest: 0 baris baru. Semua 8 check bernilai true dan dibaca oleh cek.py M1. Label penting: LOCAL_LOG adalah pengganti lokal Kafka, bukan Kafka.
- **Example:** Latensi dari run yang sama: p50 30,2 ms, p95 59,0 ms untuk 100 event (lihat slide 'Choose by business need').
- **Relevant source:** 15_Execution_Evidence/04_streaming/streaming_demo_results.json (run 2026-12-12 01:56 UTC; LOCAL_LOG mode, not Kafka)
- **Common participant question:** Dari angka restart, bagaimana Anda tahu tidak ada event yang hilang?
- **Technical docs:** [04_Data_Engineering_Fundamentals/streaming/README.md](../04_Data_Engineering_Fundamentals/streaming/README.md) · [known_limitations.md](../16_Technical_Documentation/known_limitations.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.3 · **Streamlit:** — (streaming demo is CLI-only; no Streamlit page)

## Slide 39 — Approach 1: application event streaming

- **Section:** D. BATCH AND STREAMING · **Status:** Core · **Duration:** 2 menit
- **Learning objective:** Peserta memahami cara aplikasi menghasilkan event dan risiko konsistensinya.
- **Detailed explanation:** Aplikasi klaim secara eksplisit mempublikasikan event bisnis, misalnya ClaimSubmitted dengan payload yang dipilih aplikasi. Kelebihan: makna bisnis jelas. Kekurangan: perlu perubahan kode aplikasi. Masalah dual write: aplikasi menulis ke database LALU publish ke Kafka. Jika crash di antaranya, database dan stream tidak konsisten. Transactional outbox: baris bisnis dan baris outbox ditulis dalam SATU transaksi; relay terpisah membaca outbox yang sudah commit dan mempublikasikannya. Consumer melakukan dedup berdasarkan event_id.
- **Example:** Simulator proyek menulis klaim baru dan outbox_events dalam satu transaksi.
- **Relevant source:** Richardson, Transactional Outbox pattern (microservices.io); Project: streaming/README.md; streaming_demo_results.json
- **Common participant question:** —
- **Technical docs:** [04_Data_Engineering_Fundamentals/streaming/README.md](../04_Data_Engineering_Fundamentals/streaming/README.md) · [known_limitations.md](../16_Technical_Documentation/known_limitations.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.3 · **Streamlit:** — (streaming demo is CLI-only; no Streamlit page)

## Slide 40 — Transactional outbox in our code, component by component

- **Section:** D. BATCH AND STREAMING · **Status:** Core · **Duration:** 2 menit · **New in enhancement**
- **Learning objective:** Peserta bisa menjelaskan transactional outbox dari kode proyek, komponen demi komponen.
- **Detailed explanation:** (1) msig_de/simulator.py simulate_batch membuka satu transaksi (get_engine().begin()); setiap tulisan bisnis memanggil _outbox(conn, …) dengan koneksi yang sama sehingga baris klaim dan baris source.outbox_events commit atau rollback bersama. (2) producer.py relay_outbox membaca outbox yang sudah commit setelah progress marker dengan composite key (created_at, event_id), ORDER BY, LIMIT 500 — pola composite watermark yang sama dengan section C. (3) Relay mengirim event dengan key aggregate_id, lalu menyimpan progress di staging.stream_outbox_relay_progress (demo tidak pernah menulis ke schema source). (4) Bila relay crash setelah mengirim tetapi sebelum progress tersimpan, event dikirim ulang (at-least-once) dan consumer membuangnya via event_id. Evidence: 3.818 event dalam 8 panggilan relay, 3.818 event_id unik di sink (check outbox_relay_resumes_without_rerelay = true).
- **Example:** Simulasi 1 hari bisnis 2026-07-01 menghasilkan 105 outbox event (35 klaim baru + 40 perubahan status + 30 pembayaran) — evidence incremental_inc_20261202T064050_d2dacd.json.
- **Relevant source:** msig_de/simulator.py (_outbox, simulate_batch); streaming/producer.py::relay_outbox; streaming/sql/01_stream_tables.sql
- **Common participant question:** Mengapa relay menyimpan progress di tabel sendiri, bukan meng-update kolom published_at di source?
- **Technical docs:** [04_Data_Engineering_Fundamentals/streaming/README.md](../04_Data_Engineering_Fundamentals/streaming/README.md) · [known_limitations.md](../16_Technical_Documentation/known_limitations.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.3 · **Streamlit:** — (streaming demo is CLI-only; no Streamlit page)

## Slide 41 — Approach 2: Change Data Capture with Debezium

- **Section:** D. BATCH AND STREAMING · **Status:** Core · **Duration:** 3 menit
- **Learning objective:** Peserta memahami CDC sebagai mekanisme dan Debezium sebagai alatnya.
- **Detailed explanation:** CDC = Change Data Capture, cara menangkap setiap perubahan database. Debezium = salah satu tool open-source yang mengimplementasikan CDC. Alurnya: aplikasi menulis ke PostgreSQL seperti biasa → PostgreSQL mencatat perubahan di write-ahead log (WAL) → dengan logical decoding (wal_level = logical, replication slot, plugin pgoutput) Debezium membaca perubahan yang sudah commit → mengirim event ke topic Kafka (default satu topic per tabel) → consumer memprosesnya. Pertama kali, Debezium mengambil snapshot konsisten (op = 'r'), setelah itu menangkap perubahan: c = insert, u = update, d = delete.
- **Example:** Status klaim berubah tanpa aplikasi klaim perlu diubah sedikit pun — CDC menangkapnya dari log database.
- **Relevant source:** Debezium PostgreSQL connector docs (3.7); PostgreSQL docs — Logical Decoding; Project: streaming/cdc/
- **Common participant question:** 'Risiko operasionalnya apa?' — diskusikan; jawaban konsep di speaker notes / Trainer guide.
- **Technical docs:** [04_Data_Engineering_Fundamentals/streaming/README.md](../04_Data_Engineering_Fundamentals/streaming/README.md) · [known_limitations.md](../16_Technical_Documentation/known_limitations.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.3 · **Streamlit:** — (streaming demo is CLI-only; no Streamlit page)

## Slide 42 — CDC consumer in our code: parse, then apply by LSN

- **Section:** D. BATCH AND STREAMING · **Status:** Core · **Duration:** 2 menit · **New in enhancement**
- **Learning objective:** Peserta memahami bagaimana consumer CDC mengubah envelope Debezium menjadi state tabel yang benar.
- **Detailed explanation:** parse_change() mengubah pesan Debezium menjadi ChangeEvent: op (c insert, u update, d delete, r snapshot read), before/after, key, dan metadata source termasuk LSN (posisi di WAL) dan txId. apply_change() menerapkan ke mirror per primary key: pesan None (tombstone setelah delete, untuk log compaction) diabaikan; bila LSN event ≤ LSN yang sudah diterapkan dan bukan snapshot → STALE_OR_DUPLICATE_SKIPPED (redelivery at-least-once atau urutan tertukar tidak merusak state); op d → hapus; selain itu upsert. Evidence: 6 sampel buatan tangan (bukan dari connector live) menghasilkan aksi seperti tabel, termasuk 04_update_redelivered yang dilewati. Status: connector config SYNTAX_CHECKED_ONLY; Kafka + Debezium BLOCKED_BY_INFRASTRUCTURE.
- **How to read the code:** Kode disederhanakan untuk slide: pemeriksaan 'lsn is not None' dihilangkan. Baris 5–7 (sorot): guard LSN — padanan CDC dari guard source_updated_at di upsert warehouse. Mode Kafka (run_kafka) commit offset per pesan SETELAH apply.
- **Example:** Jalankan sendiri (read-only, tanpa database): python 04_Data_Engineering_Fundamentals/streaming/cdc/debezium_consumer.py --samples
- **Relevant source:** 04_Data_Engineering_Fundamentals/streaming/cdc/debezium_consumer.py; 15_Execution_Evidence/04_streaming/debezium_parser_samples_run.json (hand-written samples)
- **Common participant question:** Masalah watermark mana di section C yang hilang bila kita membaca WAL, bukan updated_at?
- **Technical docs:** [04_Data_Engineering_Fundamentals/streaming/README.md](../04_Data_Engineering_Fundamentals/streaming/README.md) · [known_limitations.md](../16_Technical_Documentation/known_limitations.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.3 · **Streamlit:** — (streaming demo is CLI-only; no Streamlit page)

## Slide 43 — CDC vs application events, and hybrid architecture

- **Section:** D. BATCH AND STREAMING   ·   OPTIONAL · **Status:** Optional · **Duration:** 2 menit (opsional)
- **Learning objective:** Peserta bisa memilih pendekatan integrasi dan memahami arsitektur hibrida.
- **Detailed explanation:** Application events: membawa makna bisnis, perlu ubah aplikasi, payload dikontrol aplikasi. CDC: tidak perlu ubah aplikasi, menangkap semua perubahan termasuk DELETE, tetapi isinya adalah perubahan baris tabel (makna bisnis harus disimpulkan) dan bergantung pada struktur database sumber. Privasi: CDC bisa ikut mengalirkan kolom PII jika tidak difilter.
- **Example:** Dashboard klaim operasional: angka hari ini dari stream (provisional), angka resmi dari batch setelah rekonsiliasi.
- **Relevant source:** Debezium docs; Kleppmann & Riccomini (2026); illustrative 48-hour scenario
- **Common participant question:** —
- **Technical docs:** [04_Data_Engineering_Fundamentals/streaming/README.md](../04_Data_Engineering_Fundamentals/streaming/README.md) · [known_limitations.md](../16_Technical_Documentation/known_limitations.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.3 · **Streamlit:** — (streaming demo is CLI-only; no Streamlit page)

## Slide 44 — Demo: streaming crash, restart and replay

- **Section:** D. BATCH AND STREAMING · **Status:** Core · **Duration:** 4 menit (demo trainer) · **New in enhancement**
- **Learning objective:** Mendemonstrasikan streaming lokal end-to-end beserta crash, restart, dan replay.
- **Detailed explanation:** Langkah 1–2: tunjukkan urutan skenario di docstring dan baris commit-after-write di consumer.py. Langkah 3: jalankan dari root repo. Demo mereset HANYA tabel demo staging.stream_* dan folder 13_Infrastructure/runtime/stream_log/, membaca source.outbox_events read-only, dan menulis evidence 15_Execution_Evidence/04_streaming/streaming_demo_results.json. Langkah 4: baca blok crash (offset 0/0/0), restart_after_crash (duplicates_skipped > 0), replay_from_earliest (inserted 0), streaming_latency, checks. Langkah 5: count(*) harus sama dengan count(DISTINCT event_id) untuk topic insurance.claims.events; cek.py M1 menampilkan 'Demo streaming dijalankan … 8/8 cek'. Langkah 6: interpretasi. Langkah 7 opsional: parser CDC dengan sampel.
- **Example:** Expected output (contoh run 12 Des 2026): rows 3.883 = expected_valid_unique_events, 43 duplikat di-skip, replay inserted 0, p50 ≈ 30 ms. Jumlah event bergantung pada isi outbox di database Anda.
- **Relevant source:** 17_Praktikum/M1_Fundamentals/LAB.md (M1.3); 04_Data_Engineering_Fundamentals/streaming/README.md
- **Demo instruction (as on slide):** Demo: streaming crash, restart and replay D. BATCH AND STREAMING Demo objective: Producer → log → consumer → table survives a crash and a replay without loss or duplicates. Prerequisite: PostgreSQL up; source.outbox_events filled by M1.3 simulation; repo root; venv active. Step 1 — Open file VS CODE 04_Data_Engineering_Fundamentals/streaming/run_streaming_demo.py → docstring steps 1–8 Step 2 — Review logic VS CODE consumer.py → poll(): INSERT … ON CONFLICT (event_id), then self.commit(p, offset + 1) Step 3 — Execute TERMINAL / CLI python 04_Data_Engineering_Fundamentals/streaming/run_streaming_demo.py Step 4 — Inspect output TERMINAL / CLI JSON: crash, restart_after_crash, replay_from_earliest, streaming_latency, checks Step 5 — Validate DATABASE CLIENT SELECT count(*), count(DISTINCT event_id) FROM staging.stream_claim_events; + python 17_Praktikum/cek.py M1 Step 6 — Interpret TERMINAL / CLI rows = expected_valid_unique_events; duplicates skipped after crash; replay inserted 0 Step 7 — Next TERMINAL / CLI optional: python 04_Data_Engineering_Fundamentals/streaming/cdc/debezium_consumer.py --samples
- **Common participant question:** Setelah demo: apa yang harus berubah di kode agar demo ini kehilangan data?
- **Technical docs:** [04_Data_Engineering_Fundamentals/streaming/README.md](../04_Data_Engineering_Fundamentals/streaming/README.md) · [known_limitations.md](../16_Technical_Documentation/known_limitations.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.3 · **Streamlit:** — (streaming demo is CLI-only; no Streamlit page)

## Slide 45 — Knowledge check: streaming, offsets, outbox and CDC

- **Section:** D. BATCH AND STREAMING · **Status:** Core · **Duration:** 3 menit · **New in enhancement**
- **Learning objective:** Mengecek pemahaman producer/broker/consumer, offset, outbox, dan CDC.
- **Detailed explanation:** Kunci jawaban dan pembahasan ada di M1_Trainer_Teaching_Guide.md bagian Knowledge check (trainer only).
- **Relevant source:** —
- **Common participant question:** Untuk Q2, minta peserta menyebut angka dari slide crash test.
- **Technical docs:** [04_Data_Engineering_Fundamentals/streaming/README.md](../04_Data_Engineering_Fundamentals/streaming/README.md) · [known_limitations.md](../16_Technical_Documentation/known_limitations.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.3 · **Streamlit:** — (streaming demo is CLI-only; no Streamlit page)

## Slide 46 — Why do we need orchestration?

- **Section:** E. ORCHESTRATION BASICS · **Status:** Core · **Duration:** 2 menit
- **Learning objective:** Peserta merasakan masalah sebelum mengenal Airflow.
- **Detailed explanation:** Urutan Airflow sesuai petunjuk: masalah orkestrasi → Task → Dependency → DAG → eksekusi & monitoring. Mulai dari skenario: seorang Data Engineer punya tujuh script. Tanyakan ke peserta: mana yang jalan dulu? mana yang bisa paralel? jika extract klaim gagal, apakah load tetap jalan? bagaimana retry? bagaimana menjalankan tiap hari? bagaimana tahu semuanya sukses?
- **Example:** Jika extract klaim gagal tetapi refresh mart tetap jalan, dashboard pagi akan menampilkan klaim kemarin seolah lengkap.
- **Relevant source:** Apache Airflow 2.10.5 docs — Core concepts
- **Common participant question:** Ajak peserta berbagi: berapa banyak job di tempat mereka masih bergantung pada cron?
- **Technical docs:** [airflow_orchestration.md](../16_Technical_Documentation/airflow_orchestration.md)
- **Lab:** — · **Streamlit:** H. Execution History & Evidence → Run ID Traceability

## Slide 47 — Orchestration coordinates; it does not process

- **Section:** E. ORCHESTRATION BASICS · **Status:** Core · **Duration:** 2,5 menit
- **Learning objective:** Peserta tahu batas peran Airflow.
- **Detailed explanation:** Automation: satu script berjalan tanpa campur tangan manusia. Scheduling: menjalankan sesuatu pada waktu tertentu (cron). Orchestration: mengoordinasikan banyak task beserta dependensi, jadwal, kondisi eksekusi, dan mekanisme pemulihan. Data processing: pekerjaan nyata terhadap data (SQL, pandas, Spark). Airflow adalah platform orkestrasi: menjadwalkan, mengatur dependensi, paralelisme, retry, timeout, branching, backfill untuk periode historis, logging, dan monitoring. Airflow 2.x juga mendukung data-aware scheduling dengan Datasets: DAG bisa dipicu ketika task lain memperbarui dataset.
- **Example:** Di proyek, Airflow memanggil script Python yang menjalankan SQL ke PostgreSQL. Datanya tidak melewati Airflow.
- **Relevant source:** Apache Airflow 2.10.5 docs — Core concepts; DAG Runs (catchup/backfill); Data-aware scheduling
- **Common participant question:** 'Apakah Airflow scheduling itu AI?' — diskusikan; jawaban konsep di speaker notes / Trainer guide.
- **Technical docs:** [airflow_orchestration.md](../16_Technical_Documentation/airflow_orchestration.md)
- **Lab:** — · **Streamlit:** H. Execution History & Evidence → Run ID Traceability

## Slide 48 — DAG, task and dependency

- **Section:** E. ORCHESTRATION BASICS · **Status:** Core · **Duration:** 3 menit
- **Learning objective:** Peserta bisa membaca DAG.
- **Detailed explanation:** Directed: setiap panah punya arah — A harus selesai sebelum B. Acyclic: tidak boleh ada putaran (B tidak boleh kembali menunggu A), karena workflow harus punya akhir. Graph: kumpulan simpul (task) dan sisi (dependency). Task = satu unit kerja. Dependency = aturan urutan. DAG run = satu kali eksekusi DAG untuk satu interval/tanggal. Task instance = satu task di dalam satu DAG run, punya status sendiri (success, failed, up_for_retry, skipped).
- **Example:** Mengapa profil data dan Great Expectations bisa paralel? Karena keduanya hanya membaca stg_* dan tidak saling bergantung.
- **Relevant source:** Apache Airflow 2.10.5 docs — Core concepts, DAG Runs; Project: 09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py
- **Common participant question:** 'Apa beda DAG dan Task?' — ini pertanyaan knowledge check di akhir modul; minta peserta menjawab sendiri. Jawaban: M1_Trainer_Teaching_Guide.md (trainer only).
- **Technical docs:** [airflow_orchestration.md](../16_Technical_Documentation/airflow_orchestration.md)
- **Lab:** — · **Streamlit:** H. Execution History & Evidence → Run ID Traceability

## Slide 49 — How Airflow works

- **Section:** E. ORCHESTRATION BASICS · **Status:** Core · **Duration:** 2,5 menit
- **Learning objective:** Peserta paham komponen Airflow tanpa harus menghafal sintaks.
- **Detailed explanation:** (1) Data Engineer menulis DAG dalam Python. AI coding assistant bisa membantu membuat draf DAG, tetapi tetap harus direview dan diuji. (2) File DAG disimpan di folder DAG. (3) DAG processor mem-parsing file dan menyimpannya ke metadata database (di instalasi dasar berjalan sebagai bagian scheduler). (4) Scheduler memutuskan task mana yang dijalankan dan kapan; executor adalah pengaturan di scheduler yang menentukan cara task dijalankan. (5) Worker menjalankan task. (6) Metadata database menyimpan status DAG run dan task instance. (7) Webserver menampilkan UI untuk trigger, monitor, dan membaca log.
- **Relevant source:** Apache Airflow 2.10.5 docs — Architecture overview; Project: 01_Architecture/deployment_topology.md
- **Common participant question:** 'Apakah perlu bisa Python?' — diskusikan; jawaban konsep di speaker notes / Trainer guide.
- **Technical docs:** [airflow_orchestration.md](../16_Technical_Documentation/airflow_orchestration.md)
- **Lab:** — · **Streamlit:** H. Execution History & Evidence → Run ID Traceability

## Slide 50 — Airflow in our project: real screenshots, real runs

- **Section:** E. ORCHESTRATION BASICS · **Status:** Core · **Duration:** 3 menit (termasuk demo singkat UI jika tersedia)
- **Learning objective:** Menghubungkan konsep dengan bukti eksekusi nyata.
- **Detailed explanation:** Screenshot kiri: daftar 5 DAG proyek (Airflow v2.10.5). Dua DAG untuk M1: msig_01_basic_etl (full load linear, dijalankan manual) dan msig_02_incremental_watermark (incremental tiap jam, dengan ShortCircuit jika tidak ada perubahan). Screenshot kanan: grid view DAG utama — setiap baris adalah task, setiap kolom adalah DAG run, warna = status. Kolom merah adalah run yang sengaja digagalkan untuk pengujian.
- **Example:** Saat demo, trainer bisa membuka DAG msig_02 dan menunjukkan task has_changes yang membuat downstream SKIPPED jika tidak ada data baru.
- **Relevant source:** Project: 15_Execution_Evidence/screenshots/airflow_*.png; 15_Execution_Evidence/09_airflow/airflow_validation_matrix.json
- **Common participant question:** 'Apakah screenshot ini dari produksi?' — diskusikan; jawaban konsep di speaker notes / Trainer guide.
- **Technical docs:** [airflow_orchestration.md](../16_Technical_Documentation/airflow_orchestration.md)
- **Lab:** — · **Streamlit:** H. Execution History & Evidence → Run ID Traceability

## Slide 51 — Pentaho, Airflow and managed Airflow

- **Section:** E. ORCHESTRATION BASICS   ·   OPTIONAL · **Status:** Optional · **Duration:** 2 menit (opsional)
- **Learning objective:** Menghindari kesan bahwa Airflow wajib menggantikan Pentaho.
- **Detailed explanation:** Pentaho Data Integration (PDI/Kettle) menyediakan pengembangan ETL visual. Transformation (.ktr) berisi langkah-langkah pemrosesan data; job (.kjb) mengorkestrasi transformation dan aktivitas lain. Airflow mendefinisikan workflow dengan kode Python dan fokus pada orkestrasi; pemrosesan dilakukan oleh tool lain. Keduanya bisa berdampingan: Airflow memicu job Pentaho, lalu memonitor dan mengatur dependensinya dengan sistem lain.
- **Relevant source:** Pentaho docs — Transformations (.ktr), Jobs (.kjb); Google Cloud — Managed Service for Apache Airflow (formerly Cloud Composer)
- **Common participant question:** 'Mana yang lebih baik?' — diskusikan; jawaban konsep di speaker notes / Trainer guide.
- **Technical docs:** [airflow_orchestration.md](../16_Technical_Documentation/airflow_orchestration.md)
- **Lab:** — · **Streamlit:** H. Execution History & Evidence → Run ID Traceability

## Slide 52 — Three roles of AI in Data Engineering

- **Section:** F. WHERE AI FITS · **Status:** Core · **Duration:** 2,5 menit
- **Learning objective:** Peserta memahami kerangka besar yang dipakai seluruh training.
- **Detailed explanation:** Role 1 — AI-Assisted Data Engineering (Build faster): AI membantu engineer SAAT DEVELOPMENT — memahami skema, membuat/mereview/mengoptimasi SQL, membuat Python dan script ETL, debugging, dokumentasi, test. Alurnya: Data Engineer → AI coding assistant → kode → human review → testing → implementasi disetujui. Pipeline akhirnya tidak harus memanggil AI saat berjalan. Dibahas di M2. Role 2 — AI-Enabled Data Pipelines (Process smarter): model AI menjadi komponen yang dieksekusi di dalam pipeline. DETECT: mendeteksi pola volume/kualitas tidak biasa. ENRICH: menambah skor risiko klaim (edukasi). M3 dan M5. Role 3 — AI-Powered DataOps (Operate better): AI membantu operasi pipeline. DIAGNOSE: LLM menganalisis bukti insiden yang sudah disanitasi dan menyarankan langkah investigasi; manusia memvalidasi. M4 dan M5.
- **Example:** Role 1: Claude Code membantu menulis query approval rate. Role 2: model menandai batch klaim hari ini sebagai anomali volume. Role 3: LLM merangkum log kegagalan publish dan menyarankan pemeriksaan.
- **Relevant source:** Project: README.md; 01_Architecture/architecture_overview.md
- **Common participant question:** 'Apa beda AI-assisted development dan AI-enabled pipeline?' — pertanyaan bonus knowledge check; petunjuk: perhatikan label waktu di tiap kolom. Jawaban: Trainer guide.
- **Technical docs:** [ai_runtime_use_cases.md](../16_Technical_Documentation/ai_runtime_use_cases.md) · [governance_and_security.md](../16_Technical_Documentation/governance_and_security.md)
- **Lab:** — · **Streamlit:** —

## Slide 53 — AI inside the pipeline, and what is not AI

- **Section:** F. WHERE AI FITS · **Status:** Core · **Duration:** 2 menit
- **Learning objective:** Peserta tidak melabeli semua otomasi sebagai AI.
- **Detailed explanation:** Detect: task anomaly_inference menerima batch metrics (jumlah klaim, total amount, missing rate, duplicate rate, dll.) → model Isolation Forest menghasilkan skor → output: flag anomali untuk direview, bukan penolakan otomatis. Enrich: task claim_risk_classification menerima fitur klaim → model klasifikasi → output: kategori risiko LOW/MEDIUM/HIGH yang bersifat advisory (tidak mengubah keputusan klaim). Diagnose: saat run gagal, bukti insiden yang sudah disanitasi dikirim ke LLM → output JSON terstruktur yang divalidasi → human review wajib.
- **Relevant source:** Project: 01_Architecture/architecture_overview.md §3
- **Common participant question:** —
- **Technical docs:** [ai_runtime_use_cases.md](../16_Technical_Documentation/ai_runtime_use_cases.md) · [governance_and_security.md](../16_Technical_Documentation/governance_and_security.md)
- **Lab:** — · **Streamlit:** —

## Slide 54 — Responsible AI across all three roles

- **Section:** F. WHERE AI FITS · **Status:** Core · **Duration:** 1,5 menit
- **Learning objective:** Menanamkan kesadaran risiko sejak M1, tanpa mendahului detail M6.
- **Detailed explanation:** Enam prinsip: privasi data, kontrol akses, minimisasi data, validasi manusia, keamanan, auditabilitas. Asisten AI eksternal tidak boleh otomatis mendapat akses tak terbatas ke database produksi: cukup metadata yang sudah disetujui, bukan baris data nasabah.
- **Example:** Kontrol nyata di proyek: role msig_metadata_preparer hanya bisa membaca katalog (row access DENIED), workspace AI terisolasi menolak membaca .env dan data mentah, payload LLM disanitasi, teks log dianggap untrusted (deteksi prompt injection), dan human review wajib. Governance checks 36/36 lulus.
- **Relevant source:** Project: 01_Architecture/data_flow_and_security_boundaries.md
- **Common participant question:** 'Bolehkah pakai data produksi untuk mencoba AI?' — diskusikan; jawaban konsep di speaker notes / Trainer guide.
- **Technical docs:** [ai_runtime_use_cases.md](../16_Technical_Documentation/ai_runtime_use_cases.md) · [governance_and_security.md](../16_Technical_Documentation/governance_and_security.md)
- **Lab:** — · **Streamlit:** —

## Slide 55 — End-to-end insurance training architecture

- **Section:** G. PUTTING EVERYTHING TOGETHER · **Status:** Core · **Duration:** 2,5 menit
- **Learning objective:** Peserta melihat 'peta besar' yang akan dibangun selama dua hari.
- **Detailed explanation:** Jelaskan dari kiri ke kanan. Data sintetis (11 tabel) → schema source → ekstraksi incremental per batch (dan, opsional, stream event) → staging: landing, raw, stg, quality gate; data buruk ke quarantine → AI Detect & Enrich → warehouse star schema → data mart → konsumsi (Streamlit 21 halaman dalam 8 section A–H, BI). Di atas: Airflow sebagai orkestrator. Di bawah: monitoring (metrics → exporter → Prometheus → Grafana) dan governance (roles, klasifikasi PII, audit, human review).
- **Relevant source:** Project: 01_Architecture/architecture_overview.md; deployment_topology.md; PROJECT_STATUS.md
- **Common participant question:** —
- **Technical docs:** [MASTER walkthrough §0](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [curriculum_mapping.md](../16_Technical_Documentation/curriculum_mapping.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.1–M1.5 · **Streamlit:** E. Workshop M1–M8 → Modul M1–M8 + cek.py

## Slide 56 — One project, eight modules

- **Section:** G. PUTTING EVERYTHING TOGETHER · **Status:** Core · **Duration:** 1,5 menit
- **Learning objective:** Peserta melihat kesinambungan dua hari.
- **Detailed explanation:** M1 memahami arsitektur (folder 01–04, 09). M2 menulis, mereview, mengoptimasi SQL dengan AI (05). M3 memvalidasi kualitas data dan mendeteksi anomali (06). M4 memonitor keandalan pipeline (07, 13). M5 mengintegrasikan AI ke workflow otomatis (08, 09). M6 menerapkan governance dan keamanan (10). M7 membangun solusi end-to-end dengan dataset V2 capstone (11). M8 mempresentasikan hasil (12).
- **Relevant source:** Project: 16_Technical_Documentation/curriculum_mapping.md; README.md folder map
- **Common participant question:** —
- **Technical docs:** [MASTER walkthrough §0](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [curriculum_mapping.md](../16_Technical_Documentation/curriculum_mapping.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.1–M1.5 · **Streamlit:** E. Workshop M1–M8 → Modul M1–M8 + cek.py

## Slide 57 — M1 hands-on: what you will run and observe

- **Section:** G. PUTTING EVERYTHING TOGETHER · **Status:** Core · **Duration:** 20 menit (praktik terpandu)
- **Learning objective:** Peserta menjalankan dan mengamati konsep M1 di proyek nyata.
- **Detailed explanation:** Alokasi 20 menit. Rekomendasi: trainer menjalankan langkah 1–4 sebagai demo (database sudah disiapkan sebelumnya), peserta mengerjakan latihan M1.4 dan lembar kerja. (1) Cek lingkungan: 17_Praktikum/00_Persiapan/cek_lingkungan.py. (2) Buat schema dan muat source: step02_create_database_schema.py lalu step03_load_source_data.py --version v1 --size medium → amati 'LOADED total_rows 130760'. (3) Full load: step04_full_load.py → amati 19 task dan tabel rekonsiliasi PASS. (4) Incremental: step05_incremental_load.py --simulate 1 --rerun → amati rerun mengekstrak 0 baris (idempotent). (5) Streaming lokal: streaming/run_streaming_demo.py → amati latensi dan tidak ada duplikat. (6) Latihan M1.4: lengkapi query_incremental() di 17_Praktikum/M1_Fundamentals/latihan/m1_watermark.py dengan composite watermark; isi m1_arsitektur.md; cek dengan python 17_Praktikum/cek.py M1.
- **Relevant source:** Project: 17_Praktikum/ (cek.py, M1_Fundamentals/latihan/*); 03_Database_Setup; 04_Data_Engineering_Fundamentals
- **Common participant question:** 'Kalau database gagal konek?' — diskusikan; jawaban konsep di speaker notes / Trainer guide.
- **Technical docs:** [MASTER walkthrough §0](../16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [curriculum_mapping.md](../16_Technical_Documentation/curriculum_mapping.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.1–M1.5 · **Streamlit:** E. Workshop M1–M8 → Modul M1–M8 + cek.py

## Slide 58 — Five questions every pipeline must answer

- **Section:** H. SUMMARY · **Status:** Core · **Duration:** 2 menit
- **Learning objective:** Merangkum dan menegaskan output resmi.
- **Detailed explanation:** Jawab kelima pertanyaan bersama peserta: (1) Sistem operasional — schema source. (2) Ingestion incremental dengan watermark, staging, transformasi, quality gate. (3) Batch atau streaming sesuai kebutuhan freshness. (4) Orkestrasi dengan Airflow DAG. (5) AI di tiga peran: development, runtime, operations — dengan kontrol. Output resmi: Pipeline Architecture Overview, yaitu lembar kerja m1_arsitektur.md yang diisi dengan angka dari run masing-masing.
- **Relevant source:** —
- **Common participant question:** —
- **Technical docs:** [curriculum_mapping.md](../16_Technical_Documentation/curriculum_mapping.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.5 · **Streamlit:** —

## Slide 59 — Knowledge check and bridge to M2

- **Section:** H. SUMMARY · **Status:** Core · **Duration:** 3 menit
- **Learning objective:** Memastikan konsep kunci dipahami dan menjembatani ke M2.
- **Detailed explanation:** Pertanyaan merangkum staging, batch vs streaming, Kafka vs Debezium, aturan commit watermark, DAG vs task, dan AI-assisted vs AI-enabled. Kunci jawaban dan pembahasan ada di M1_Trainer_Teaching_Guide.md bagian Knowledge check (trainer only — tidak ikut paket peserta).
- **Relevant source:** —
- **Common participant question:** Untuk Q4, minta peserta menunjuk slide commit rule dan Scenario D sebagai bukti.
- **Technical docs:** [curriculum_mapping.md](../16_Technical_Documentation/curriculum_mapping.md)
- **Lab:** [LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md) M1.5 · **Streamlit:** —

## Slide 60 — References

- **Section:** REFERENCES   ·   OPTIONAL · **Status:** Optional · **Duration:** 0 menit
- **Learning objective:** Memberikan sumber yang bisa diverifikasi peserta.
- **Detailed explanation:** Semua referensi eksternal sudah diverifikasi tautannya pada 3 Desember 2026. Angka proyek berasal dari folder 15_Execution_Evidence dan query read-only (13 Desember 2026). Kode yang dikutip: msig_de/etl.py, warehouse.py, contracts.py, db.py, config.yaml, 04_Data_Engineering_Fundamentals/streaming/*. Tidak perlu dibacakan.
- **Relevant source:** See M1_Reference_Register.md
- **Common participant question:** —
- **Technical docs:** [M1_Reference_Register.md](M1_Reference_Register.md)
- **Lab:** — · **Streamlit:** —
