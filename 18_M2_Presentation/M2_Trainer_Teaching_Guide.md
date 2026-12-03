# M2 — AI-Assisted SQL Engineering · Panduan Mengajar Trainer

Modul: Day 1 · M2 · 10.45–12.00 (75 menit) · Applied AI Enterprise Training Program — AI for Data Engineering · MSIG Life × MAXY Academy
Deck: `M2_AI_Assisted_SQL_Engineering_MSIG.pptx` (38 slide; speaker notes identik dengan bagian 8 dokumen ini).

> Semua data, skenario, dan arsitektur adalah SINTETIS. Jangan menyebutnya sebagai lingkungan produksi MSIG Life.

## 1. Prinsip mengajar

**"AI can generate SQL, but Data Engineers remain responsible for correctness, performance, security, and business meaning."**

Jangan membuka modul dengan Claude Code atau teknik prompt. Mulai dari masalah bisnis, lalu fondasi SQL (grain, kardinalitas), lalu konteks aman, baru AI. Empat prinsip yang diulang di setiap bagian: **Correct · Efficient · Secure · Reliable**.

Urutan wajib untuk topik sulit:
- **Metadata:** isi database → beda struktur vs record → SQLAlchemy Inspector mengekstrak struktur → metadata yang disetujui menjadi konteks AI → credential dan record sensitif tetap di lingkungan internal.
- **Optimasi:** cara database mengeksekusi query → fungsi execution plan → mengenali bottleneck → rekomendasi AI sebagai hipotesis → mengukur performa dan membuktikan hasil tetap sama.

## 2. Alur cerita lengkap

1. **Konteks bisnis** (slide 3–5): SQL ada di setiap tahap pipeline M1; kasus Claims Analysis Data Mart dari 6 prompt nyata; alur tradisional dan peran AI.
2. **Fondasi SQL** (6–9): deklaratif; spesifikasi dari pertanyaan bisnis; key dan kardinalitas; grain (+552,79% dari fan-out).
3. **Generative AI** (10–12): mekanisme LLM; VS Code, Claude Code, database, engineer, dan lima tingkat izin; masalah khas SQL dari AI.
4. **Pemahaman database yang aman** (13–17): metadata vs data; SQLAlchemy Inspector dengan role metadata-only; JSON yang disetujui; profil agregat; arsitektur batas keamanan.
5. **WRITE** (18–22): workflow 10 langkah; anatomi prompt; prompt lemah vs terstruktur; contoh nyata SQL dari AI yang terverifikasi; transformasi yang bisa dipakai ulang.
6. **REVIEW** (23–26): enam jenis kebenaran; tujuh kesalahan terukur; perbaikan fan-out; validasi independen.
7. **OPTIMIZE** (27–32): eksekusi query; membaca plan nyata (B2); bottleneck dan index (B1); hasil benchmark; analisis plan dengan AI dan loop benchmark; Optimized SQL Patterns.
8. **Dialek** (33–34): PostgreSQL (dieksekusi) vs Oracle dan BigQuery (referensi).
9. **Workflow terintegrasi** (35) → **praktik** (36) → **ringkasan + knowledge check + jembatan ke M3** (37).

## 3. Alokasi waktu

| Bagian | Slide | Menit |
|---|---|---:|
| Introduction | 1–2 | 1,5 |
| A. Business Context | 3–5 | 3 |
| B. SQL Engineering Fundamentals | 6–9 | 5 |
| C. Generative AI for SQL | 10–12 | 4 |
| D. Secure Database Understanding | 13–17 | 8 |
| E. WRITE — Generate SQL | 18–22 | 7,5 |
| F. REVIEW — Validate SQL | 23–26 | 7 |
| G. OPTIMIZE — Improve with Evidence | 27–32 | 10,5 |
| H. PostgreSQL, Oracle, BigQuery | 33–34 | 2 |
| I. Integrated Case Study | 35 | 1,5 |
| J. Practical Bridge | 36 | 20 |
| K. Summary | 37 | 5 |
| References | 38 | 0 |
| **Total** | | **75** |

Slide opsional (OPTIONAL_REFERENCE): 6, 12, 22, 34 — hemat sekitar 2,5 menit. Jika masih terlambat, ringkas slide 22 dan 34, dan pindahkan Latihan M2.4 menjadi demo singkat trainer.

## 4. Panduan demonstrasi (20 menit)

| Menit | Aktivitas | Siapa | Perintah / file | Yang ditunjukkan |
|---|---|---|---|---|
| 0–4 | Ekstraksi metadata aman | Trainer | `python 05_AI_Assisted_SQL/step06_extract_metadata.py` | `row_access_check` DENIED, `post_export_leak_check` CLEAN; buka `ai_workspace/approved_metadata/database_schema.json` |
| 4–12 | M2.2 SQL dari AI | Peserta | `python 17_Praktikum/M2_AI_Assisted_SQL/buat_prompt.py` → tempel ke asisten AI → simpan ke `latihan/m2_sql_dari_ai.sql` → `python 17_Praktikum/cek.py M2` | hasil AI = referensi independen |
| 12–15 | Tujuh kesalahan SQL | Trainer | `python 05_AI_Assisted_SQL/step06b_validate_sql_pairs.py` | kolom "Wrong error", fan-out ±+553% tanpa error |
| 15–19 | M2.3 perbaiki satu SQL | Peserta | `latihan/m2_perbaiki_02_fanout.sql` | cek.py ❌ → ✅ |
| 19–20 | M2.4 (opsional) | Trainer | `latihan/m2_optimasi.sql` | hasil sama + index dipakai (EXPLAIN ANALYZE) |

Persiapan sebelum sesi: database dan warehouse sudah terisi (Lab M1 selesai); untuk benchmark, DB `msig_ai_de_bench` sudah dimuat v1/large (opsional, step06c memerlukan waktu). Siapkan kunci di `17_Praktikum/M2_AI_Assisted_SQL/kunci/`.

Catatan: LAB.md M2 dirancang ±90 menit. Di kelas hanya sebagian yang realistis; sisanya pekerjaan lanjutan.

## 5. Glosarium istilah kunci

| Istilah | Penjelasan singkat |
|---|---|
| Declarative | SQL menyatakan hasil, planner menentukan cara |
| Business definition | Aturan bisnis yang tidak bisa disimpulkan dari nama kolom (mis. approval rate) |
| Primary / foreign / business key | Identitas baris / referensi ke induk / identitas bisnis (claim_number) |
| Cardinality | 1:1, 1:N, N:M — menentukan apakah join memperbanyak baris |
| Grain | Arti satu baris |
| Fan-out | Baris berlipat akibat join ke sisi "banyak" |
| Pre-aggregation | Agregasi tiap fakta ke grain bersama sebelum join |
| Metadata | Struktur: tabel, kolom, tipe, key, index |
| SQLAlchemy Inspector | Objek Python yang membaca struktur database dari katalog |
| Approved metadata | Metadata yang sudah disanitasi dan boleh dibaca AI |
| Profiling | Statistik agregat data (distribusi, null rate) |
| Rare-value suppression | Kategori dengan jumlah < k disembunyikan |
| Least privilege | Hak akses minimum yang dibutuhkan |
| Sargable | Predikat yang bisa memakai index (tanpa fungsi pada kolom) |
| Half-open range | `>= awal AND < awal_berikutnya` |
| EXPLAIN / EXPLAIN ANALYZE | Rencana perkiraan / rencana + eksekusi nyata |
| Seq Scan / Index Scan | Baca seluruh tabel / cari lewat index |
| Selectivity | Proporsi baris yang lolos filter |
| Logical equivalence | Dua query menghasilkan hasil identik |
| Optimization hypothesis | Dugaan perbaikan yang belum diukur |

## 6. Miskonsepsi yang paling sering muncul

- "AI tahu skema database kita." → AI hanya tahu konteks yang diberikan.
- "Prompt yang bagus menjamin SQL benar." → Tetap perlu review dan validasi independen.
- "Read-only berarti aman." → Mencegah perubahan, bukan kebocoran.
- "VS Code lokal berarti AI lokal." → Inference di layanan model melalui jaringan.
- "Cukup tulis di prompt: jangan baca data sensitif." → Prompt bukan kontrol keamanan; permission adalah kontrol.
- "Tambahkan DISTINCT untuk menghapus duplikat." → Bisa membuang nilai sah (−7,76%).
- "Seq Scan selalu buruk." → Tidak untuk tabel kecil atau query yang membaca sebagian besar baris.
- "Index semua kolom." → Biaya storage dan penulisan.
- "Rewrite yang lebih rapi pasti lebih cepat." → B3: 1,03×.
- "Saran optimasi PostgreSQL berlaku di BigQuery." → Model biaya berbeda.

## 7. Hal yang harus disampaikan dengan jujur (status proyek)

- Sesi Claude Code nyata di `ai_workspace/` **belum dijalankan** dalam proyek (PROJECT_STATUS: ILLUSTRATIVE_ONLY); `generated_sql/` masih kosong. Satu-satunya SQL hasil AI yang tercatat adalah uji coba di LAB.md (model qwen/qwen3.8-flash via OpenRouter), yang lolos verifikasi independen.
- Kontrol isolasi Claude Code (`.claude/settings.json`) dikonfigurasi dan diuji statis.
- Oracle dan BigQuery: contoh referensi, **tidak dieksekusi**.
- Angka benchmark spesifik untuk satu mesin (Mac arm64, PostgreSQL 16.14); bandingkan rasio.
- Angka di LAB.md bisa sedikit berbeda dengan bukti eksekusi karena berasal dari run lain.
- Proyek tidak mengukur produktivitas developer; jangan mengklaim persentase percepatan.

---

## 8. Penjelasan per slide (sama dengan speaker notes)

### Slide 1 — M2 — AI-Assisted SQL Engineering
_Introduction · CORE · 0,5 menit_

- **TUJUAN:** Membuka M2 dan menyambungkan dengan M1.
- **KONSEP UTAMA & PENJELASAN:** M1 menjelaskan bagaimana data mengalir dari source ke warehouse. M2 fokus pada alat implementasi paling sering dipakai di sepanjang pipeline itu: SQL. Prinsip modul: 'AI can generate SQL, but Data Engineers remain responsible for correctness, performance, security, and business meaning.' Tegaskan lagi: semua data sintetis, bukan data atau sistem produksi MSIG Life.
- **TRANSISI:** Mari lihat pertanyaan sentral dan rencana 75 menit.
- **DURASI:** 0,5 menit

### Slide 2 — What we will learn in 75 minutes
_Introduction · CORE · 1 menit_

- **TUJUAN:** Peserta tahu arah modul dan output resmi.
- **KONSEP UTAMA & PENJELASAN:** Pertanyaan sentral: bagaimana Data Engineer memakai AI untuk mengembangkan SQL lebih cepat tanpa mengorbankan kebenaran, performa, keamanan, dan privasi data? Tiga kemampuan silabus resmi: WRITE (menulis SQL dengan AI), REVIEW (me-review SQL), OPTIMIZE (mengoptimasi SQL). Empat prinsip yang akan diulang di setiap bagian: Correct (hasil bisnis benar), Efficient (sumber daya wajar), Secure (data sensitif terlindungi), Reliable (bisa diuji, dipelihara, dipakai ulang). Output resmi: Optimized SQL Patterns.
- **VISUAL:** Time bar: 20 menit untuk praktik terpandu sudah termasuk di dalam 75 menit.
- **ISTILAH & PENEKANAN:** AI-assisted SQL engineering workflow — bukan sekadar teknik prompt.
- **TRANSISI:** Kita mulai dari posisi SQL di arsitektur M1.
- **DURASI:** 1 menit

### Slide 3 — SQL is everywhere in the data pipeline
_A. Business Context · CORE · 1 menit_

- **TUJUAN:** Peserta melihat SQL sebagai alat implementasi fundamental di pipeline, bukan hanya alat laporan.
- **KONSEP UTAMA & PENJELASAN:** Di setiap tahap M1 ada SQL: extract incremental memakai predikat watermark, staging membersihkan dan menstandarkan, quality gate memakai query validasi, warehouse_publish melakukan upsert, data mart dibangun dengan ELT SQL (refresh_data_marts.sql), rekonsiliasi menghitung extracted = published + quarantined + duplicates. Feature engineering untuk model risiko juga diturunkan dengan query agregasi.
- **VISUAL:** Chip SQL di bawah tiap tahap. Tekankan bahwa SQL yang salah di tahap awal menyebar ke semua tahap berikutnya.
- **CONTOH ASURANSI / PROYEK:** Satu kesalahan join di mart klaim langsung mengubah approval rate di dashboard manajemen.
- **TRANSISI:** Pertanyaan bisnis apa yang ingin kita jawab dengan SQL?
- **DURASI:** 1 menit

### Slide 4 — Our business case: a claims analysis data mart
_A. Business Context · CORE · 1 menit_

- **TUJUAN:** Menetapkan satu kasus bisnis yang dipakai sepanjang modul.
- **KONSEP UTAMA & PENJELASAN:** Kasus utama: Claims Analysis Data Mart. Proyek sudah menyediakan enam prompt nyata di folder prompts/. Prompt 01: per bulan 2026, product line, dan region — jumlah klaim, total claimed, total settled, approval rate. Prompt 03: premi jatuh tempo vs premi terkumpul. Prompt 05: agregasi per nasabah yang aman privasi. Prompt 06: membangun mart_claims_monthly. Semua informasi ini menggabungkan beberapa tabel: fakta klaim dengan dimensi tanggal, produk, dan nasabah.
- **VISUAL:** Kartu kiri = kebutuhan bisnis. Bintang kanan = tabel di schema warehouse. Garis menunjukkan tabel yang dibutuhkan.
- **CONTOH ASURANSI / PROYEK:** Approval rate tidak bisa dihitung dari satu kolom saja — butuh definisi bisnis status mana yang masuk pembilang dan penyebut.
- **TRANSISI:** Bagaimana SQL seperti ini biasanya dibuat, dan di mana masalahnya?
- **DURASI:** 1 menit

### Slide 5 — Traditional SQL development, and where AI can help
_A. Business Context · CORE · 1 menit_

- **TUJUAN:** Peserta melihat peluang AI tanpa melepas tanggung jawab.
- **KONSEP UTAMA & PENJELASAN:** Alur tradisional panjang dan banyak pekerjaan berulang: menelusuri skema, menebak relasi, menulis join, menguji, mendokumentasikan. Masalah klasik: dokumentasi tidak lengkap, definisi bisnis ambigu, join salah, duplikasi, query lambat. AI bisa mempercepat investigasi, draf SQL, review, penjelasan plan, dan dokumentasi. Tetapi AI tidak menanggung akibat jika laporan klaim salah — Data Engineer yang bertanggung jawab.
- **MISKONSEPSI UMUM:** 'AI menggantikan Data Engineer.' Yang berubah adalah kecepatan menulis draf; verifikasi dan keputusan tetap manusia.
- **PERTANYAAN PESERTA:** 'Berapa persen lebih cepat dengan AI?' — Jawab: proyek ini tidak mengukur produktivitas, jadi kita tidak mengklaim angka. Yang diukur di proyek adalah kebenaran hasil dan performa query.
- **TRANSISI:** Sebelum AI, kita segarkan fondasi SQL engineering yang wajib dipahami.
- **DURASI:** 1 menit

### Slide 6 — SQL says WHAT; the database decides HOW
_B. SQL Engineering Fundamentals · OPTIONAL_REFERENCE · 0,5 menit_

- **TUJUAN:** Peserta memahami mengapa memahami engine tetap penting walau AI menulis query.
- **KONSEP UTAMA & PENJELASAN:** Dalam bahasa prosedural kita menulis langkah: buka file, loop, cek kondisi. Dalam SQL kita menulis hasil yang diinginkan; planner database memilih cara eksekusinya. Dua query yang secara logika sama bisa punya biaya sangat berbeda. Contoh nyata dari benchmark proyek (B2): memfilter tanggal dengan to_char(submission_date, ...) BETWEEN ... memaksa Seq Scan (24,08 ms), sedangkan range predicate submission_date >= ... AND < ... memakai index (0,088 ms). Hasil sama.
- **ISTILAH & PENEKANAN:** Declarative, planner, sargable.
- **TRANSISI:** Kalau SQL hanya mendeskripsikan hasil, deskripsi itu harus tepat. Bagaimana menerjemahkan pertanyaan bisnis?
- **DURASI:** 0,5 menit (opsional)

### Slide 7 — From business question to SQL specification
_B. SQL Engineering Fundamentals · CORE · 1,5 menit_

- **TUJUAN:** Peserta mampu menulis spesifikasi sebelum menulis atau meminta SQL.
- **KONSEP UTAMA & PENJELASAN:** Pertanyaan bisnis harus dipecah menjadi: tabel yang dibutuhkan, kolom, definisi bisnis, relasi join, filter, agregasi, grain hasil, dan output yang diharapkan beserta cek validasinya. Prompt 01 di proyek adalah contoh spesifikasi lengkap. Bagian paling penting adalah definisi bisnis: approval rate tidak memasukkan klaim yang masih SUBMITTED atau UNDER_ASSESSMENT ke penyebut. Nama kolom claim_status tidak menjelaskan aturan itu — AI tidak bisa menebaknya dengan andal.
- **CONTOH ASURANSI / PROYEK:** Jika definisi approval rate tidak diberikan, AI mungkin membagi dengan semua klaim, sehingga rate terlihat lebih rendah dari definisi bisnis.
- **ISTILAH & PENEKANAN:** Business definition, grain of result, expected check.
- **MISKONSEPSI UMUM:** 'Nama kolom sudah cukup jelas.' Nama kolom menjelaskan isi, bukan aturan bisnis.
- **TRANSISI:** Join memerlukan relasi yang benar. Seperti apa relasi di database kita?
- **DURASI:** 1,5 menit

### Slide 8 — Keys and cardinality decide whether a JOIN is safe
_B. SQL Engineering Fundamentals · CORE · 1 menit_

- **TUJUAN:** Peserta memeriksa kardinalitas sebelum menulis JOIN.
- **KONSEP UTAMA & PENJELASAN:** Primary key mengidentifikasi satu baris unik. Foreign key menghubungkan ke tabel lain dan, jika enforced, menjamin referensinya ada (referential integrity). Business key adalah identitas bisnis, misalnya claim_number. Kardinalitas: 1:1, 1:N (satu policy banyak klaim), N:M (banyak klaim dan banyak pembayaran per policy). Join dari sisi 'satu' ke sisi 'banyak' memperbanyak baris sisi satu. Join dua tabel 'banyak' melalui kunci yang sama menghasilkan perkalian.
- **VISUAL:** Garis putus-putus = relasi logis yang tidak enforced. Di proyek, feed transaksional sengaja tanpa FK untuk mensimulasikan feed pihak ketiga — jadi orphan dan duplikat bisa terjadi.
- **CONTOH ASURANSI / PROYEK:** Satu klaim bisa punya beberapa claim_assessments. Join langsung ke assessment lalu SUM(claimed_amount) akan menghitung klaim yang sama berkali-kali.
- **ISTILAH & PENEKANAN:** PK, FK, business key, cardinality, referential integrity.
- **TRANSISI:** Dari kardinalitas kita masuk ke konsep yang paling penting: grain.
- **DURASI:** 1 menit

### Slide 9 — Grain: valid SQL can still return the wrong number
_B. SQL Engineering Fundamentals · CORE · 2 menit_

- **TUJUAN:** Menanamkan kalimat kunci: syntactically correct SQL does not guarantee a correct business result.
- **KONSEP UTAMA & PENJELASAN:** Grain = arti satu baris. fact_claim satu baris per klaim; claim_assessments bisa beberapa baris per klaim. Contoh ilustratif: klaim Rp10 juta punya tiga assessment. Join menghasilkan tiga baris dengan claimed_amount yang sama; SUM menjadi Rp30 juta. Query tetap berjalan tanpa error. Bukti nyata di proyek: pasangan SQL 02 menggabungkan fact_claim dengan fact_premium_payment lewat policy_key; total claimed melonjak +552,79% dibanding referensi independen. Solusi: tentukan grain hasil, agregasi setiap fakta ke grain bersama dulu, baru join.
- **VISUAL:** Kiri: ilustrasi 1 baris menjadi 3 (diberi label ilustratif). Kanan: angka nyata dari bukti eksekusi.
- **ISTILAH & PENEKANAN:** Grain, fan-out, pre-aggregation.
- **MISKONSEPSI UMUM:** 'Tambahkan DISTINCT saja.' DISTINCT pada measure justru bisa membuang nilai sah yang kebetulan sama (lihat pasangan 06, −7,76%).
- **PERTANYAAN PESERTA:** 'Kenapa database tidak memberi peringatan?' — Jawab: karena secara SQL tidak ada yang salah; database tidak tahu makna bisnis.
- **TRANSISI:** Dengan fondasi ini, sekarang kita lihat bagaimana Generative AI membantu.
- **DURASI:** 2 menit

### Slide 10 — How an LLM turns context into a SQL proposal
_C. Generative AI for SQL · CORE · 1,5 menit_

- **TUJUAN:** Peserta paham AI menghasilkan usulan berdasarkan konteks, bukan pengetahuan tentang database perusahaan.
- **KONSEP UTAMA & PENJELASAN:** LLM belajar pola bahasa dan kode, termasuk pola SQL umum. Saat diminta, LLM menghasilkan teks token demi token secara probabilistik berdasarkan instruksi dan konteks yang diberikan. LLM tidak tahu nama tabel, relasi, atau definisi bisnis perusahaan kecuali kita memberikannya. Riset Text-to-SQL menunjukkan hal ini: benchmark BIRD menekankan bahwa pemahaman nilai data dan pengetahuan eksternal penting untuk SQL yang akurat di database besar. Hasilnya adalah usulan (proposal) yang harus diverifikasi. Setelah divalidasi, SQL menjadi komponen deterministik pipeline — pipeline tidak memanggil AI saat berjalan (ini AI-assisted, bukan AI-enabled, sesuai kerangka M1).
- **ISTILAH & PENEKANAN:** Context, probabilistic output, schema linking, context window.
- **MISKONSEPSI UMUM:** 'AI sudah tahu skema kita karena sering dipakai.' Tidak — tanpa konteks, AI menebak.
- **PERTANYAAN PESERTA:** 'Kalau ditanya dua kali, apakah jawabannya sama?' — Jawab: belum tentu. Karena itu verifikasi harus berbasis hasil, bukan kepercayaan pada satu jawaban.
- **TRANSISI:** Di mana posisi AI dalam alat kerja kita, dan apa saja yang boleh ia sentuh?
- **DURASI:** 1,5 menit

### Slide 11 — VS Code, Claude Code, the database and the engineer
_C. Generative AI for SQL · CORE · 1,5 menit_

- **TUJUAN:** Peserta membedakan aktivitas AI dengan risiko berbeda.
- **KONSEP UTAMA & PENJELASAN:** VS Code adalah editor tempat engineer bekerja. Claude Code adalah asisten AI yang bisa membaca file dan menjalankan tool sesuai izin. Database menyimpan data dan mengeksekusi SQL. Data Engineer menentukan kebutuhan, keamanan, validasi, dan persetujuan. Lima tingkat akses: (1) AI hanya menulis SQL dari konteks; (2) AI membaca file proyek; (3) AI mengeksekusi SQL; (4) AI membaca hasil query; (5) AI mengubah objek database. Semakin tinggi, semakin besar risikonya — terutama tingkat 4 karena hasil query bisa berisi data nasabah.
- **VISUAL:** Garis 'project boundary': di proyek, Claude Code dijalankan dari folder ai_workspace, hanya boleh membaca approved_metadata dan prompts, menulis ke generated_sql; psql, curl, python, WebFetch ditolak lewat .claude/settings.json. Eksekusi SQL dilakukan manusia dengan role msig_analyst.
- **CONTOH ASURANSI / PROYEK:** Dokumentasi Claude Code menyatakan Claude Code berjalan lokal tetapi mengirim prompt dan output ke layanan model melalui jaringan (terenkripsi TLS). Jadi isi prompt meninggalkan laptop.
- **ISTILAH & PENEKANAN:** Permission, least privilege, deny rule.
- **MISKONSEPSI UMUM:** 'Read-only berarti aman.' Read-only mencegah perubahan, tetapi tidak mencegah data terbaca dan terkirim ke AI.
- **TRANSISI:** Dengan alat yang tepat pun, AI tetap membuat kesalahan khas.
- **DURASI:** 1,5 menit

### Slide 12 — Typical AI-generated SQL problems
_C. Generative AI for SQL · OPTIONAL_REFERENCE · 1 menit_

- **TUJUAN:** Peserta tahu apa yang harus dicari saat me-review SQL dari AI.
- **KONSEP UTAMA & PENJELASAN:** Masalah umum: nama tabel/kolom yang dikarang (hallucination), dialek salah (misalnya fungsi Oracle di PostgreSQL), jenis join salah, aturan bisnis disalahpahami, agregasi salah (average of averages), asumsi tidak valid, kolom sensitif ikut dipilih, dan saran optimasi yang tidak berdampak. Proyek punya tujuh pasangan SQL salah vs benar yang mewakili pola-pola ini. Untuk saran optimasi, benchmark B3 menunjukkan rewrite yang 'terlihat lebih efisien' ternyata hanya 1,03x — planner PostgreSQL sudah mengoptimasi sendiri.
- **VISUAL:** Setiap kartu masalah dipasangkan dengan kontrol: approved schema, review checklist, reference query, role privileges, benchmark.
- **TRANSISI:** Solusinya dimulai dari pemahaman database yang aman. Pertama: bedakan metadata dan data.
- **DURASI:** 1 menit (opsional)

### Slide 13 — Metadata vs actual data
_D. Secure Database Understanding · CORE · 1 menit_

- **TUJUAN:** Peserta paham apa yang boleh dan tidak boleh diberikan ke AI.
- **KONSEP UTAMA & PENJELASAN:** Urutan: (1) database berisi dua hal — struktur dan isi. (2) Struktur = metadata: nama tabel, kolom, tipe, PK, FK, constraint, index. (3) Isi = baris data: nama nasabah, NIK, polis, transaksi klaim, kode diagnosis, rekening bank. Untuk menulis SQL, AI umumnya cukup tahu struktur. Tetapi metadata pun bisa sensitif: nama kolom, komentar tabel, atau nama database bisa membuka informasi internal. Karena itu proyek tetap melakukan review keamanan pada metadata.
- **CONTOH ASURANSI / PROYEK:** Di proyek, kolom diagnosis_code dan bank_account_number diklasifikasikan EXCLUDE (tidak pernah di-sample); full_name, email, phone MASK.
- **ISTILAH & PENEKANAN:** Metadata, actual data, data classification.
- **TRANSISI:** Bagaimana mengambil metadata tanpa membaca baris data? Dengan SQLAlchemy Inspector dan role khusus.
- **DURASI:** 1 menit

### Slide 14 — Extracting metadata safely with SQLAlchemy Inspector
_D. Secure Database Understanding · CORE · 2 menit_

- **TUJUAN:** Peserta memahami mekanisme ekstraksi metadata yang aman.
- **KONSEP UTAMA & PENJELASAN:** SQLAlchemy adalah library Python untuk bekerja dengan database relasional. Engine menyimpan cara terhubung (driver, alamat) — credential tetap di .env, tidak pernah di prompt. Connection membuka sesi. Inspector membaca katalog database (pg_catalog di PostgreSQL), bukan isi tabel. Fungsi yang dipakai step06: get_table_names, get_view_names, get_columns, get_pk_constraint, get_foreign_keys, get_unique_constraints, get_indexes. Kontrol kunci: sesi berjalan sebagai role msig_metadata_preparer yang memang tidak punya hak SELECT baris. Script bahkan menguji ini: SELECT ke source.customers dan warehouse.fact_claim DITOLAK database.
- **VISUAL:** Kartu bukti: 24 objek, 299 kolom, 28 relasi, 11 komentar dihapus, 4 kolom restricted dibuang dari versi approved (customer_code, full_name, email, phone_number), host dan nama database tidak disertakan, 0 baris data diekspor, leak check CLEAN.
- **ISTILAH & PENEKANAN:** Engine, driver, connection, inspection/reflection, catalog.
- **MISKONSEPSI UMUM:** 'Kode kita tidak menjalankan SELECT, jadi aman.' Lebih kuat lagi jika database sendiri menolak SELECT — itu yang dilakukan proyek.
- **TRANSISI:** Hasilnya disimpan sebagai JSON yang bisa dibaca AI.
- **DURASI:** 2 menit

### Slide 15 — Approved metadata as AI context (JSON)
_D. Secure Database Understanding · CORE · 1 menit_

- **TUJUAN:** Peserta melihat bentuk konteks yang aman untuk AI.
- **KONSEP UTAMA & PENJELASAN:** JSON memudahkan AI membaca struktur secara konsisten. Isi untuk fact_claim: tipe objek, daftar kolom dengan tipe dan klasifikasi, primary key claim_id, foreign key ke lima dimensi, unique constraint claim_number, index, dan grain 'one row per unique claim'. File juga memuat usage_rules: jangan memilih kolom yang tidak terdaftar, gunakan view masked untuk atribut nasabah, jangan join dua fakta langsung, dialek PostgreSQL 16. table_relationships.json mencatat relasi enforced dan relasi logis.
- **VISUAL:** JSON dipangkas agar terbaca; ini cuplikan nyata, bukan contoh karangan.
- **CONTOH ASURANSI / PROYEK:** Ketika skema berubah (kolom baru), jalankan ulang step06 sehingga konteks AI tidak usang.
- **ISTILAH & PENEKANAN:** Approved metadata, usage rules, context refresh.
- **TRANSISI:** Tapi tahu struktur belum berarti paham datanya.
- **DURASI:** 1 menit

### Slide 16 — Schema discovery, sampling and profiling
_D. Secure Database Understanding · CORE · 1,5 menit_

- **TUJUAN:** Peserta paham perbedaan pemahaman skema dan pemahaman data.
- **KONSEP UTAMA & PENJELASAN:** Metadata bilang claim_status bertipe VARCHAR(20). Metadata tidak bilang nilai valid apa saja, status mana yang final, apakah ada NULL, atau apakah ada nilai tidak konsisten. Profil yang disetujui untuk AI menunjukkan distribusi agregat: SETTLED sekitar 14.600, REJECTED 1.878, UNDER_ASSESSMENT 321, APPROVED 286, SUBMITTED 107, lalu nilai kotor APPRVD 16 dan pending 10. Kategori yang jumlahnya di bawah 10 disembunyikan (__SUPPRESSED__ = 8). Tiga aktivitas: schema discovery (struktur), controlled sampling (contoh baris, hanya internal, dengan masking), profiling (statistik agregat). Sample CSV tetap di outputs/internal dan tidak pernah masuk ai_workspace.
- **VISUAL:** Grafik batang memakai angka profil nyata (data sintetis). Chip kebijakan kolom: KEEP, MASK, GENERALIZE, EXCLUDE dari sql_safety.py.
- **CONTOH ASURANSI / PROYEK:** Tanpa profil, AI mungkin memfilter claim_status = 'APPROVED' saja dan melewatkan 16 klaim 'APPRVD'. Di proyek, nilai itu distandarkan di pipeline (M1), sehingga query ke warehouse tidak perlu menanganinya.
- **ISTILAH & PENEKANAN:** Schema discovery, controlled sampling, profiling, rare-value suppression.
- **MISKONSEPSI UMUM:** 'Kirim saja 200 baris contoh ke AI.' Raw records tidak dikirim; yang dikirim profil agregat.
- **TRANSISI:** Sekarang kita gabungkan menjadi arsitektur keamanan lengkap. Profiling mendalam dibahas di M3.
- **DURASI:** 1,5 menit

### Slide 17 — Secure AI-assisted SQL architecture
_D. Secure Database Understanding · CORE · 2,5 menit_

- **TUJUAN:** Peserta bisa menggambar batas keamanan AI-assisted SQL.
- **KONSEP UTAMA & PENJELASAN:** Zona kiri (internal): database asli, credential, script ekstraksi, sampling dan profiling internal, eksekusi SQL, hasil query. Zona kanan (lingkungan AI terkontrol): metadata yang disetujui, profil tersanitasi, prompt, kebutuhan bisnis, SQL hasil AI. Alur: ekstraksi → review keamanan otomatis (allowlist, hapus komentar/host, leak check) → metadata approved → Claude Code menulis draf ke generated_sql → review manusia → dieksekusi manusia di zona internal dengan role msig_analyst → hasil divalidasi. Lima pesan: (1) VS Code lokal belum tentu inference lokal; (2) read-only mencegah perubahan, bukan kebocoran; (3) credential tidak pernah di prompt; (4) data sensitif diminimalkan; (5) kontrol ditegakkan lewat permission dan isolasi, bukan hanya instruksi prompt.
- **VISUAL:** Badge penegakan: role database, settings.json deny, folder terisolasi, tidak ada credential di ai_workspace. OWASP LLM02:2025 menyarankan sanitasi data dan akses least privilege.
- **ISTILAH & PENEKANAN:** Security boundary, defense in depth, least privilege.
- **MISKONSEPSI UMUM:** 'Cukup tulis di prompt: jangan baca data sensitif.' Prompt bukan kontrol keamanan; permission adalah kontrol.
- **PERTANYAAN PESERTA:** 'Bagaimana jika perusahaan memakai model yang di-host sendiri?' — Jawab: risiko transfer data berkurang, tetapi prinsip least privilege, review, dan validasi tetap berlaku. Detail governance di M6.
- **TRANSISI:** Konteks aman sudah siap. Sekarang kemampuan pertama: WRITE.
- **DURASI:** 2,5 menit

### Slide 18 — The SQL generation workflow
_E. WRITE — Generate SQL · CORE · 1 menit_

- **TUJUAN:** Peserta melihat bahwa 'meminta AI' hanya satu dari sepuluh langkah.
- **KONSEP UTAMA & PENJELASAN:** Langkah 1–6 adalah pekerjaan engineering sebelum AI. Langkah 7 meminta AI. Langkah 8–10 adalah review, eksekusi di lingkungan yang berwenang, dan validasi hasil. Warna menunjukkan pelaku: biru = manusia, ungu = AI, navy = database, hijau = validasi deterministik.
- **MISKONSEPSI UMUM:** 'Kalau prompt-nya bagus, hasilnya pasti benar.' Prompt bagus mengurangi risiko, tidak menghapusnya.
- **TRANSISI:** Langkah 7 sangat bergantung pada kualitas prompt. Apa isi prompt engineering yang baik?
- **DURASI:** 1 menit

### Slide 19 — Anatomy of an engineering prompt
_E. WRITE — Generate SQL · CORE · 1,5 menit_

- **TUJUAN:** Peserta mengerti mengapa setiap bagian prompt diperlukan.
- **KONSEP UTAMA & PENJELASAN:** _common_context.md di proyek sudah berisi bagian-bagian ini: peran ('helping a data engineer'), dialek PostgreSQL 16, sumber metadata ('use ONLY objects and columns listed'), privasi (gunakan v_customer_masked, jangan output diagnosis atau rekening), grain (jangan join dua fakta baris-ke-baris), aturan tanggal (half-open range, hindari fungsi pada kolom yang difilter), dan format output (satu statement + penjelasan asumsi). Prompt 01 menambahkan pertanyaan bisnis, definisi, grain hasil, tabel, dan cek yang diharapkan.
- **VISUAL:** Label warna pada setiap blok prompt menunjukkan komponennya.
- **ISTILAH & PENEKANAN:** Context block, business definition, expected check.
- **TRANSISI:** Bandingkan dengan prompt yang lemah.
- **DURASI:** 1,5 menit

### Slide 20 — Weak prompt vs structured prompt
_E. WRITE — Generate SQL · CORE · 1,5 menit_

- **TUJUAN:** Peserta melihat dampak konteks pada risiko.
- **KONSEP UTAMA & PENJELASAN:** Prompt lemah tidak menyebut dialek, tabel, definisi bisnis, grain, keamanan, atau cara validasi. AI akan berasumsi: mungkin memakai schema source, memakai kolom nama nasabah, menghitung approval rate dengan definisi sendiri, atau join fakta-ke-fakta. Prompt terstruktur mengurangi asumsi itu. Namun tetap perlu manusia: menyetujui definisi bisnis, me-review SQL, mengeksekusi di lingkungan berwenang, dan mencocokkan hasil dengan perhitungan independen.
- **MISKONSEPSI UMUM:** 'Prompt panjang = prompt bagus.' Yang penting adalah informasi yang relevan dan minimal (data minimization).
- **TRANSISI:** Mari lihat contoh SQL nyata yang dihasilkan AI di lab proyek.
- **DURASI:** 1,5 menit

### Slide 21 — Worked example: AI-generated SQL, independently verified
_E. WRITE — Generate SQL · CORE · 3 menit_

- **TUJUAN:** Menunjukkan alur WRITE end-to-end dengan bukti nyata.
- **KONSEP UTAMA & PENJELASAN:** Ini satu-satunya contoh SQL hasil AI yang tercatat di proyek (LAB.md M2, uji coba dengan model qwen/qwen3.8-flash via OpenRouter, ditempel apa adanya). Penting: sesi Claude Code nyata di folder ai_workspace belum dijalankan dalam proyek (status ILLUSTRATIVE_ONLY di PROJECT_STATUS), dan folder generated_sql masih kosong. Alurnya: buat_prompt.py menyusun prompt dari common context + metadata 3 tabel saja (minimisasi), memeriksa kebocoran (email/NIK/API key) — BERSIH. SQL dari AI: COUNT dan SUM dari fact_claim, LEFT JOIN ke dim_product, filter submission_date_key >= 20260101 AND < 20270101 (half-open, sargable), GROUP BY product_line. cek.py menjalankannya sebagai msig_analyst dalam transaksi READ ONLY dan membandingkan dengan perhitungan referensi: 5.842 klaim dan 684.335.026.000 — cocok.
- **VISUAL:** Anotasi pada SQL: join, filter, agregasi, grain. Kartu kanan: hasil verifikasi.
- **CONTOH ASURANSI / PROYEK:** Diskusi dari LAB: AI memilih LEFT JOIN dan NULLS LAST. Kapan pilihan itu penting? Jika ada klaim dengan product_key yang tidak cocok, INNER JOIN akan membuangnya diam-diam; LEFT JOIN menampilkannya sebagai NULL.
- **ISTILAH & PENEKANAN:** Independent verification, known answer, read-only execution.
- **MISKONSEPSI UMUM:** 'Karena hasilnya cocok sekali, AI pasti benar untuk pertanyaan lain.' Setiap query perlu diverifikasi.
- **PERTANYAAN PESERTA:** 'Angkanya beda dengan punya saya.' — Jawab: angka bergantung pada data yang dimuat dan run incremental; yang penting hasil AI = referensi independen pada data yang sama.
- **TRANSISI:** SQL yang sudah tervalidasi sebaiknya dijadikan transformasi yang bisa dipakai ulang.
- **DURASI:** 3 menit

### Slide 22 — From one query to a reusable transformation
_E. WRITE — Generate SQL · OPTIONAL_REFERENCE · 0,5 menit_

- **TUJUAN:** Menghubungkan SQL engineering dengan arsitektur pipeline M1.
- **KONSEP UTAMA & PENJELASAN:** Query yang sudah benar bisa menjadi view, task ELT di Airflow, tabel data mart, query validasi kualitas, atau query rekonsiliasi. Prompt 06 di proyek meminta AI membuat script ELT idempotent untuk mart_claims_monthly lengkap dengan query validasi (total claim_count mart = count fact_claim). Implementasi mart yang dipakai pipeline ada di refresh_data_marts.sql.
- **ISTILAH & PENEKANAN:** Idempotent ELT, view, reusable transformation.
- **TRANSISI:** Kemampuan kedua: REVIEW.
- **DURASI:** 0,5 menit (opsional)

### Slide 23 — Six kinds of correctness
_F. REVIEW — Validate SQL · CORE · 1 menit_

- **TUJUAN:** Peserta tahu bahwa database hanya memeriksa sintaks dan hak akses.
- **KONSEP UTAMA & PENJELASAN:** Database menolak SQL yang tidak valid secara sintaks atau tidak punya hak akses. Lapisan lainnya — logika, kebenaran data, kebenaran bisnis, keamanan data minimal, dan kesesuaian performa — harus dicek manusia dengan bantuan AI dan tes. Checklist review di README proyek: hanya objek dari approved schema dan tanpa PII; grain jelas, tanpa join fakta-ke-fakta; NULL ditangani; filter tanggal half-open dengan zona waktu eksplisit; DISTINCT hanya pada business key; hasil diverifikasi dengan reference query; dijalankan dengan role read-only.
- **ISTILAH & PENEKANAN:** Syntax vs semantic correctness.
- **TRANSISI:** Kesalahan apa yang lolos lapisan pertama tapi gagal di lapisan lain? Proyek punya tujuh contohnya.
- **DURASI:** 1 menit

### Slide 24 — Seven SQL mistakes that run without errors
_F. REVIEW — Validate SQL · CORE · 2,5 menit_

- **TUJUAN:** Peserta mengenali pola kesalahan yang paling umum.
- **KONSEP UTAMA & PENJELASAN:** Semua angka berasal dari eksekusi nyata (msig_analyst, satu snapshot REPEATABLE READ READ ONLY). 01: INNER JOIN membuang polis tanpa klaim sehingga penyebut terlalu kecil (−24,38%). 02: join dua fakta per policy menggelembungkan total (+552,79%). 03: decision <> 'REJECTED' membuang baris NULL karena perbandingan dengan NULL menghasilkan NULL (−2,73%); gunakan IS DISTINCT FROM. 04: rata-rata dari rata-rata mengabaikan ukuran grup (+192,15%). 05: BETWEEN dengan literal tanggal pada TIMESTAMPTZ berhenti di jam 00:00 hari terakhir dan memakai zona sesi (−7,75%); gunakan zona eksplisit dan range half-open. 06: DISTINCT pada nilai measure membuang klaim sah dengan nilai sama (−7,76%). 07: memilih nama/email/telepon ditolak oleh column privileges.
- **VISUAL:** Grafik batang persen error; batang kanan = menggelembung, kiri = berkurang.
- **CONTOH ASURANSI / PROYEK:** Angka di LAB.md sedikit berbeda (mis. +553,58%) karena berasal dari run lain; polanya sama.
- **ISTILAH & PENEKANAN:** Fan-out, three-valued logic, half-open interval, weighted average.
- **MISKONSEPSI UMUM:** 'Error kecil (−2,73%) tidak penting.' Untuk laporan regulator atau keuangan, selisih kecil tetap salah.
- **PERTANYAAN PESERTA:** 'Mana yang paling mungkin lolos code review?' — Jawab: biasanya NULL dan zona waktu, karena query terlihat wajar dan angkanya hanya berbeda sedikit.
- **TRANSISI:** Mari bedah kesalahan paling berbahaya: fan-out.
- **DURASI:** 2,5 menit

### Slide 25 — Fixing the fan-out: aggregate first, then join
_F. REVIEW — Validate SQL · CORE · 2 menit_

- **TUJUAN:** Peserta bisa memperbaiki fan-out dengan pre-aggregation.
- **KONSEP UTAMA & PENJELASAN:** Query salah menggabungkan fact_claim dan fact_premium_payment langsung lewat policy_key. Jika satu polis punya 4 klaim dan 10 pembayaran, hasil join 40 baris — setiap klaim diulang 10 kali, setiap pembayaran diulang 4 kali. Query benar mengagregasi masing-masing fakta ke grain yang sama (product_key) di CTE, lalu menggabungkan hasil kecil itu ke dim_product dengan LEFT JOIN. Hasilnya sama dengan referensi independen sum(claimed_amount) dari fact_claim.
- **VISUAL:** Grafik: referensi dan query benar 1,85 triliun; query salah 12,11 triliun.
- **ISTILAH & PENEKANAN:** CTE, pre-aggregation, common grain.
- **MISKONSEPSI UMUM:** 'Pakai DISTINCT agar duplikat hilang.' DISTINCT pada measure membuang nilai sah; DISTINCT hanya tepat pada business key.
- **TRANSISI:** Bagaimana membuktikan sebuah query benar, tidak hanya terlihat benar?
- **DURASI:** 2 menit

### Slide 26 — Prove correctness before you optimize
_F. REVIEW — Validate SQL · CORE · 1,5 menit_

- **TUJUAN:** Peserta punya teknik validasi independen.
- **KONSEP UTAMA & PENJELASAN:** Validasi independen berarti membandingkan hasil query dengan perhitungan yang dibuat dengan cara berbeda dan lebih sederhana. Teknik: rekonsiliasi jumlah baris, cek keunikan key, cek kardinalitas join (baris sebelum vs sesudah join), rekonsiliasi agregat (total semua grup = total fakta), skema output yang diharapkan, known-answer test, cek aturan bisnis, dan regression test. Di proyek: setiap pasangan SQL punya reference_sql independen; cek.py membandingkan SQL dari AI dengan referensi; pytest test_sql_correctness.py dan test_sql_secure_metadata.py — 23 lulus. AI bisa membantu menulis query validasi, tetapi manusia menyetujuinya.
- **ISTILAH & PENEKANAN:** Reference query, known answer, regression test, reconciliation.
- **MISKONSEPSI UMUM:** Mengoptimasi query yang belum terbukti benar hanya membuat jawaban salah lebih cepat.
- **PERTANYAAN PESERTA:** 'Bagaimana menjadikan ini kebiasaan tim?' — Jawab: simpan reference query dan jalankan test SQL di CI, seperti pytest di proyek.
- **TRANSISI:** Setelah benar, baru kita bicara efisiensi: OPTIMIZE.
- **DURASI:** 1,5 menit

### Slide 27 — How a database executes SQL
_G. OPTIMIZE — Improve with Evidence · CORE · 1 menit_

- **TUJUAN:** Peserta memahami alur eksekusi query sebelum membaca plan.
- **KONSEP UTAMA & PENJELASAN:** Urutan optimasi sesuai panduan: pertama pahami cara database mengeksekusi query. Parser memeriksa sintaks dan membuat pohon query. Planner/optimizer menyusun beberapa kemungkinan rencana dan memilih yang biayanya diperkirakan paling rendah, memakai statistik tabel (jumlah baris, distribusi nilai) yang diperbarui oleh ANALYZE. Executor menjalankan rencana itu dan menghasilkan hasil. Optimasi = memperbaiki efisiensi (waktu, CPU, memori, I/O, data yang dipindai, transfer jaringan, biaya cloud) TANPA mengubah hasil bisnis.
- **ISTILAH & PENEKANAN:** Parser, planner, optimizer, statistics, cost estimate.
- **MISKONSEPSI UMUM:** 'Optimasi = membuat query lebih pendek.' Panjang query tidak menentukan biaya; rencana eksekusi yang menentukan.
- **TRANSISI:** Rencana eksekusi adalah tempat kita melihat pilihan planner.
- **DURASI:** 1 menit

### Slide 28 — Reading a real execution plan
_G. OPTIMIZE — Improve with Evidence · CORE · 2,5 menit_

- **TUJUAN:** Peserta bisa membaca node utama plan.
- **KONSEP UTAMA & PENJELASAN:** EXPLAIN menampilkan rencana perkiraan (cost, estimasi baris) tanpa menjalankan query. EXPLAIN ANALYZE benar-benar menjalankan query lalu menampilkan baris dan waktu aktual — hati-hati pada query mahal dan statement yang mengubah data (bungkus dalam transaksi lalu ROLLBACK). Plan B2 baseline: Aggregate → Gather (2 worker) → Seq Scan claims dengan filter to_char(...); setiap proses membuang 57.167 baris untuk menemukan sekitar 359; waktu 24,08 ms. Index pada submission_date sebenarnya ADA, tetapi tidak bisa dipakai karena kolom dibungkus fungsi. Plan optimized: Index Scan memakai ix_bench_claims_subdate dengan Index Cond range tanggal; 0,088 ms. Bandingkan estimasi vs aktual: 866 vs 1.076 — cukup dekat; selisih besar menandakan statistik usang.
- **VISUAL:** Callout: Node type, Rows Removed by Filter, estimated vs actual rows, execution time.
- **ISTILAH & PENEKANAN:** Seq Scan, Index Scan, Bitmap Heap Scan, Hash Join, Nested Loop, Gather, estimated vs actual rows.
- **MISKONSEPSI UMUM:** 'Seq Scan selalu buruk.' Untuk tabel kecil atau query yang membaca sebagian besar tabel, Seq Scan bisa pilihan terbaik.
- **TRANSISI:** Apa saja yang biasanya membuat plan mahal, dan bagaimana index membantu?
- **DURASI:** 2,5 menit

### Slide 29 — Bottlenecks and how an index helps
_G. OPTIMIZE — Improve with Evidence · CORE · 1,5 menit_

- **TUJUAN:** Peserta memahami mengapa index membantu dan kapan tidak.
- **KONSEP UTAMA & PENJELASAN:** Tanpa index, database membaca seluruh tabel lalu membuang baris yang tidak cocok. Dengan B-tree index, database menelusuri pohon beberapa level untuk menemukan baris yang dicari. Selektivitas: index paling membantu jika filter mengambil sebagian kecil baris. Composite index paling efisien bila filter mengenai kolom paling kiri. Biaya: index memakan storage, memperlambat INSERT/UPDATE/DELETE karena harus diperbarui, dan perlu dipelihara; index yang jarang dipakai sebaiknya dihapus. Bukti B1: 25 polis dari 172.576 klaim — tanpa index Seq Scan membuang 57.501 baris per proses (5,09 ms), dengan index Bitmap Index Scan (0,025 ms).
- **VISUAL:** Tabel bottleneck: apa yang terjadi, mengapa mahal, cara mengidentifikasi di plan, perbaikan yang mungkin.
- **ISTILAH & PENEKANAN:** Selectivity, sargable, composite index, write overhead.
- **MISKONSEPSI UMUM:** 'Index semua kolom agar cepat.' Index berlebihan memperlambat penulisan dan memboroskan storage.
- **TRANSISI:** Sekarang hasil terukur untuk semua kasus benchmark.
- **DURASI:** 1,5 menit

### Slide 30 — Measured before-and-after results
_G. OPTIMIZE — Improve with Evidence · CORE · 1,5 menit_

- **TUJUAN:** Peserta melihat optimasi sebagai klaim terukur, bukan asumsi.
- **KONSEP UTAMA & PENJELASAN:** Benchmark dijalankan di database terpisah berisi dataset sintetis besar (172.576 klaim, 227.835 pembayaran), median dari 5 run setelah warm-up, PostgreSQL 16.14 di Mac arm64. Semua kasus diverifikasi setara secara logika (hash hasil sama). B3 penting: rewrite yang menghapus join dan SELECT * ternyata hampir tidak berpengaruh (1,03x) karena planner PostgreSQL sudah memangkas kolom yang tidak dipakai dan menghapus LEFT JOIN yang tidak perlu. Pelajarannya: ukur, jangan berasumsi. B5 cepat karena membaca tabel ringkasan, tetapi ada biaya membangun (32,4 ms) dan risiko data tidak segar.
- **VISUAL:** Grafik memakai skala logaritmik karena rentang 1x sampai 198x. Angka absolut spesifik untuk mesin ini; yang dibandingkan adalah rasio.
- **ISTILAH & PENEKANAN:** Median, warm run, logical equivalence, speed-up.
- **MISKONSEPSI UMUM:** 'Speed-up 197x berarti selalu pakai summary table.' Ada biaya build, storage, dan freshness.
- **TRANSISI:** Bagaimana AI membantu membaca plan, dan bagaimana proses benchmarking yang benar?
- **DURASI:** 1,5 menit

### Slide 31 — AI-assisted plan analysis and evidence-based benchmarking
_G. OPTIMIZE — Improve with Evidence · CORE · 1,5 menit_

- **TUJUAN:** Peserta tahu cara memakai AI untuk plan analysis tanpa membocorkan data dan cara membuktikan perbaikan.
- **KONSEP UTAMA & PENJELASAN:** Urutan: setelah memahami eksekusi dan plan, minta AI menjelaskan plan, mencari bottleneck, membandingkan estimasi vs aktual, menyarankan pola query atau index, menjelaskan trade-off, dan mengusulkan langkah validasi. Sebelum mengirim plan ke AI eksternal, review dulu: plan bisa berisi nama skema dan nilai filter (misalnya daftar policy_id atau nama nasabah di predikat). Hasil AI adalah hipotesis. Lalu ikuti loop benchmark: baseline, ambil plan, ukur, hipotesis, terapkan, jalankan ulang, cek hasil sama, bandingkan. step06c melakukan ini: setup/teardown index, 1 warm-up + N run, median, hash hasil.
- **ISTILAH & PENEKANAN:** Optimization hypothesis, equivalence check, warm cache.
- **MISKONSEPSI UMUM:** 'Satu kali run sudah cukup.' Cache, beban server, dan parameter bisa membuat satu run menyesatkan.
- **TRANSISI:** Bukti-bukti ini kita rangkum menjadi Optimized SQL Patterns — output resmi M2.
- **DURASI:** 1,5 menit

### Slide 32 — Optimized SQL Patterns (M2 output)
_G. OPTIMIZE — Improve with Evidence · CORE · 2,5 menit_

- **TUJUAN:** Menyampaikan output resmi modul.
- **KONSEP UTAMA & PENJELASAN:** Sepuluh pola, masing-masing punya bukti di proyek. Pola korektness (1, 7, 8, 9, 10) divalidasi oleh pasangan SQL; pola performa (2–6) diukur oleh benchmark. Untuk setiap pola, dokumen M2_Optimized_SQL_Patterns.md menjelaskan masalah, pendekatan awal, pendekatan perbaikan, alasan, dialek, keterbatasan, dan cara validasi. Tidak ada pola yang dijamin selalu lebih cepat: B3 adalah bukti bahwa rewrite bisa tanpa manfaat.
- **VISUAL:** Badge: MEASURED (benchmark), VALIDATED (pair), REFERENCE (konsep).
- **ISTILAH & PENEKANAN:** Pattern, evidence, trade-off.
- **TRANSISI:** Pola ini bergantung pada platform. Bagaimana PostgreSQL, Oracle, dan BigQuery berbeda?
- **DURASI:** 2,5 menit

### Slide 33 — Same question, three dialects
_H. PostgreSQL, Oracle, BigQuery · CORE · 1,5 menit_

- **TUJUAN:** Peserta sadar dialek harus disebut eksplisit di prompt dan diuji di platform target.
- **KONSEP UTAMA & PENJELASAN:** Fundamental SQL bisa dipindah, tetapi sintaks berbeda. Contoh yang sama di tiga dialek dari folder dialects/: hitung klaim tidak ditolak, total settled, dan payout ratio. PostgreSQL memakai count(*) FILTER, COALESCE, NULLIF. Oracle memakai COUNT(CASE WHEN …), NVL, dan perlu diingat Oracle saat ini memperlakukan string kosong sebagai NULL. BigQuery memakai COUNTIF, IFNULL, SAFE_DIVIDE. Hanya contoh PostgreSQL yang dieksekusi (9/9 PASS). Contoh Oracle dan BigQuery adalah referensi dan belum diuji — jangan diklaim teruji.
- **ISTILAH & PENEKANAN:** Dialect, reference-only.
- **MISKONSEPSI UMUM:** 'SQL itu standar, jadi query bisa dipindah begitu saja.'
- **TRANSISI:** Bukan hanya sintaks — strategi optimasinya juga berbeda.
- **DURASI:** 1,5 menit

### Slide 34 — Why optimization advice differs by platform
_H. PostgreSQL, Oracle, BigQuery · OPTIONAL_REFERENCE · 0,5 menit_

- **TUJUAN:** Peserta tidak menyalin saran optimasi lintas platform tanpa berpikir.
- **KONSEP UTAMA & PENJELASAN:** PostgreSQL dan Oracle adalah RDBMS dengan index dan plan yang bisa dibaca (EXPLAIN di PostgreSQL; EXPLAIN PLAN dan DBMS_XPLAN di Oracle). BigQuery adalah data warehouse cloud berbasis kolom dan pemrosesan terdistribusi; biaya dan performa sangat dipengaruhi data yang dipindai. Dokumentasi BigQuery: pilih kolom yang dibutuhkan saja, LIMIT pada SELECT * tidak mengurangi data yang dibaca, partisi dan clustering membuat blok yang tidak relevan tidak dipindai.
- **MISKONSEPSI UMUM:** 'Tambah index di BigQuery.' BigQuery tidak dioptimasi dengan cara yang sama; pakai partisi, clustering, dan proyeksi kolom.
- **TRANSISI:** Sekarang gabungkan semuanya dalam satu workflow.
- **DURASI:** 0,5 menit (opsional)

### Slide 35 — The complete AI-assisted SQL engineering workflow
_I. Integrated Case Study · CORE · 1,5 menit_

- **TUJUAN:** Merangkum seluruh alur dalam satu gambar.
- **KONSEP UTAMA & PENJELASAN:** Tunjukkan tujuh tahap dari kiri ke kanan dan pelaku setiap tahap. Understand: manusia menyusun spesifikasi. Protect: kontrol keamanan (role metadata-only, sanitasi, workspace terisolasi). Write: AI-assisted. Review: manusia + AI + checklist. Validate: eksekusi database dengan role read-only dan validasi deterministik (reference query, test). Optimize: database mengeksekusi plan, AI membantu hipotesis, benchmark membuktikan. Deliver: SQL tervalidasi menjadi transformasi atau pola.
- **TRANSISI:** Sekarang kita praktikkan di lab.
- **DURASI:** 1,5 menit

### Slide 36 — M2 hands-on: what you will run and verify
_J. Practical Bridge · CORE · 20 menit_

- **TUJUAN:** Peserta menjalankan WRITE, REVIEW, OPTIMIZE dengan bahan lab yang ada.
- **KONSEP UTAMA & PENJELASAN:** LAB.md M2 dirancang sekitar 90 menit, sedangkan slot praktik di M2 hanya 20 menit. Rekomendasi: trainer mendemokan Langkah 1 (ekstraksi metadata) dan Langkah 3 (tujuh kesalahan); peserta mengerjakan M2.2 (prompt aman → SQL dari AI → cek.py) dan satu perbaikan M2.3 (misalnya fan-out). M2.4 (optimasi non-sargable dengan EXPLAIN ANALYZE) didemokan trainer atau dijadikan pekerjaan lanjutan. Target akhir cek.py M2: 9 lulus, 0 gagal. Asisten AI bebas (Claude, ChatGPT, Copilot, Gemini), tetapi hanya prompt dari buat_prompt.py yang boleh ditempel.
- **VISUAL:** Rel langkah dengan perintah persis dari LAB.md.
- **CONTOH ASURANSI / PROYEK:** Kunci jawaban tersedia di folder kunci/ untuk trainer.
- **PERTANYAAN PESERTA:** 'Boleh tempel hasil SELECT * ke AI publik?' — Jawab: tidak. Itu raw records. Diskusi ini ada di LAB.md bagian Diskusi.
- **TRANSISI:** Mari rangkum dan uji pemahaman.
- **DURASI:** 20 menit (praktik terpandu)

### Slide 37 — Summary, knowledge check and bridge to M3
_K. Summary · CORE · 5 menit_

- **TUJUAN:** Merangkum dan menguji pemahaman.
- **KONSEP UTAMA & PENJELASAN:** Jawaban singkat: (1) Tanpa metadata AI menebak nama tabel, kolom, relasi, dan grain. (2) Tidak — read-only mencegah perubahan, tetapi data yang terbaca tetap bisa bocor jika dikirim ke AI atau ditampilkan. (3) Karena database hanya memeriksa sintaks dan hak akses, bukan makna bisnis (contoh fan-out +552,79%). (4) Join ke sisi 'banyak' mengulang claimed_amount per baris anak; SUM menghitungnya berkali-kali. (5) Hasil identik dengan baseline (equivalence), plan berubah sesuai hipotesis, dan peningkatan terukur pada beberapa run di data yang representatif. Bonus: PostgreSQL dioptimasi dengan index dan plan; BigQuery dengan proyeksi kolom, partisi, dan clustering karena biaya terkait data yang dipindai.
- **VISUAL:** Tampilkan pertanyaan, minta peserta menjawab, lalu konfirmasi.
- **TRANSISI:** Walaupun SQL benar dan efisien, datanya sendiri bisa mengandung missing value, duplikat, record tidak valid, dan pola tak terduga. M3 membahas bagaimana memastikan data itu sendiri bisa dipercaya: Data Quality & Anomaly Detection.
- **DURASI:** 5 menit

### Slide 38 — References
_References · OPTIONAL_REFERENCE · 0 menit_

- **TUJUAN:** Sumber yang bisa diverifikasi.
- **KONSEP UTAMA & PENJELASAN:** Semua referensi eksternal diperiksa 3 Desember 2026. Tidak perlu dibacakan.
- **TRANSISI:** —
- **DURASI:** 0 menit
