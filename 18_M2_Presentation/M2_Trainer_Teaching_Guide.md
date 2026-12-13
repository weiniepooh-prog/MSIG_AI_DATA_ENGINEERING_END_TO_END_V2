# M2 — AI-Assisted SQL Engineering · Panduan Mengajar Trainer

Modul: Day 1 · M2 · 10.45–12.00 (75 menit) · Applied AI Enterprise Training Program — AI for Data Engineering · MSIG Life × MAXY Academy
Deck: `M2_AI_Assisted_SQL_Engineering_MSIG.pptx` (59 slide; speaker notes identik dengan bagian 8 dokumen ini). Versi Bahasa Indonesia: `M2_AI_Assisted_SQL_Engineering_MSIG_ID.pptx` — layout dan nomor slide identik, teks slide diterjemahkan, speaker notes sama.

> Semua data, skenario, dan arsitektur adalah SINTETIS. Jangan menyebutnya sebagai lingkungan produksi MSIG Life.
> **Dokumen ini KHUSUS TRAINER.** Bagian 9 berisi jawaban knowledge check; jangan dibagikan ke peserta. Deck (termasuk notes) dibagikan ke peserta dan sengaja tidak memuat jawaban maupun isi folder `kunci/`.

## 1. Prinsip mengajar

**"AI can generate SQL, but Data Engineers remain responsible for correctness, performance, security, and business meaning."**

Jangan membuka modul dengan Claude Code atau teknik prompt. Mulai dari masalah bisnis, lalu fondasi SQL (grain, kardinalitas), lalu konteks aman, baru AI. Empat prinsip yang diulang di setiap bagian: **Correct · Efficient · Secure · Reliable**.

Urutan wajib untuk topik sulit:
- **Metadata:** isi database → beda struktur vs record → pipeline metadata (Inspector → internal → sanitasi → approved → prompt) → hanya salinan approved masuk `ai_workspace/` → credential dan record sensitif tetap di lingkungan internal.
- **Eksekusi & validasi:** eksekusi terbatas (role, READ ONLY, timeout, ROLLBACK) mencegah kerusakan dan kebocoran, **bukan** angka salah → executes ≠ correct (7 kasus) → cek.py M2 (kolom + grand total vs referensi) → batasnya → cek per grup di Streamlit.
- **Optimasi:** cara database mengeksekusi query → execution plan → bottleneck → rekomendasi AI sebagai hipotesis → ukur dan buktikan hasil tetap sama.

## 2. Alur cerita lengkap

1. **Konteks bisnis** (slide 3–5): SQL di setiap tahap pipeline M1; kasus Claims Analysis Data Mart; alur tradisional dan peran AI.
2. **Fondasi SQL** (6–9): deklaratif; spesifikasi dari pertanyaan bisnis; key dan kardinalitas; grain (+552,79% dari fan-out).
3. **Generative AI** (10–12): mekanisme LLM; VS Code, Claude Code, database, engineer; masalah khas SQL dari AI.
4. **Pemahaman database yang aman** (13–22): metadata vs data; pipeline metadata IPO (14); Inspector dengan role katalog saja (15); sanitasi internal → approved (16); JSON approved (17); profil (18); arsitektur (19); eksekusi terbatas + penolakan nyata (20); kode `jalankan_readonly()` (21); knowledge check 1 (22).
5. **WRITE** (23–27): workflow 10 langkah; anatomi prompt; prompt lemah vs terstruktur; worked example SQL ala AI yang salah kolom tanggal (26); transformasi reusable.
6. **REVIEW** (28–44): enam jenis kebenaran; executes ≠ correct dan 7 kasus dengan tabel sampel ILUSTRATIF (29–36); tujuh pair terukur di warehouse (37); validasi independen (38); alur, kode, output nyata, dan batas cek.py M2 (39–42); Streamlit M2 AI-SQL Validation (43); knowledge check 2 (44).
7. **OPTIMIZE** (45–50): eksekusi query; plan nyata (B2); bottleneck dan index (B1); benchmark; analisis plan dengan AI; Optimized SQL Patterns.
8. **Dialek** (51–52): PostgreSQL (dieksekusi) vs Oracle dan BigQuery (referensi).
9. **Workflow terintegrasi** (53) → **Demo 1–3 + praktik** (54–57) → **ringkasan + knowledge check + jembatan ke M3** (58).

## 3. Alokasi waktu

| Bagian | Slide | Menit |
|---|---|---:|
| Introduction | 1–2 | 1,5 |
| A. Business Context | 3–5 | 3 |
| B. SQL Engineering Fundamentals | 6–9 | 4 |
| C. Generative AI for SQL | 10–12 | 2,5 |
| D. Secure Database Understanding (incl. KC1) | 13–22 | 12 |
| E. WRITE — Generate SQL | 23–27 | 4,5 |
| F. REVIEW — Executes ≠ correct, validate SQL (incl. KC2) | 28–44 | 16,5 |
| G. OPTIMIZE — Improve with Evidence | 45–50 | 6,5 |
| H. PostgreSQL, Oracle, BigQuery | 51–52 | 1,5 |
| I. Integrated Case Study | 53 | 0,5 |
| J. Practical Bridge (Demo 1–3 + hands-on) | 54–57 | 20 |
| K. Summary | 58 | 2,5 |
| References | 59 | 0 |
| **Total** | | **75** |

Slide OPTIONAL (label "OPTIONAL" di header slide): 6, 12, 27, 32 (Kasus 3), 33 (Kasus 4), 34 (Kasus 5), 52, 59 — hemat 3,5 menit. Jika masih terlambat: bahas Kasus 1, 2, 6, 7 saja; ringkas slide 40 (kode cek_m2) menjadi satu kalimat; pindahkan M2.4 menjadi demo singkat trainer atau pekerjaan lanjutan.
Waktu ini padat (59 slide). Slide kasus dirancang agar peserta menghitung sendiri dalam ±1 menit; jangan membacakan kode baris demi baris.

## 4. Panduan demonstrasi (20 menit, slide 54–57)

| Menit | Aktivitas | Siapa | Perintah / file | Yang ditunjukkan |
|---|---|---|---|---|
| 0–4 | Demo 1 — ekstraksi metadata aman (slide 54) | Trainer | `python 05_AI_Assisted_SQL/step06_extract_metadata.py` | status PASS, `row_access_check` DENIED ×2, 24 / 299 / 28, CLEAN; buka `ai_workspace/approved_metadata/database_schema.md` |
| 4–12 | Demo 2 — M2.2 SQL dari AI (slide 55) | Peserta | `python 17_Praktikum/M2_AI_Assisted_SQL/buat_prompt.py` → tempel ke asisten AI → simpan ke `latihan/m2_sql_dari_ai.sql` → `python 17_Praktikum/jalankan_sql.py … --tampil` → `python 17_Praktikum/cek.py M2` | dua baris "Latihan M2.2"; tetap baca SQL (kolom tanggal, join, grain) |
| 12–15 | Demo 3 — Streamlit M2 AI-SQL Validation (slide 56) | Trainer | `make app` (sudah berjalan) → http://127.0.0.1:8501 → E. Workshop M1–M8 → M2 AI-SQL Validation | tab ① tombol "▶ Jalankan SQL AI + referensi (read-only)"; tab ③ "▶ Jalankan enhanced validation pada SQL M2.2 (read-only)" → grand total vs per grup |
| 15–19 | M2.3 perbaiki satu SQL | Peserta | `latihan/m2_perbaiki_02_fanout.sql` | cek.py ❌ → ✅ |
| 19–20 | M2.4 (opsional) / penutup | Trainer | `latihan/m2_optimasi.sql` | hasil sama + index dipakai (EXPLAIN ANALYZE) |

Persiapan sebelum sesi: database dan warehouse sudah terisi (Lab M1 selesai); `make app` sudah berjalan di 127.0.0.1:8501; untuk benchmark, DB `msig_ai_de_bench` sudah dimuat v1/large (opsional). Solusi M2.3/M2.4 ada di `17_Praktikum/M2_AI_Assisted_SQL/kunci/` — buka hanya di laptop trainer, jangan ditampilkan di layar atau ditempel ke slide.
Catatan: LAB.md M2 dirancang ±90 menit. Di kelas hanya sebagian yang realistis; sisanya pekerjaan lanjutan.
Output awal cek.py M2 (file latihan belum diubah, run 2026-12-13): 3 lulus, 5 gagal (8 baris karena cek total M2.2 dilewati saat kolom salah). Target akhir: 9 lulus, 0 gagal.

## 5. Glosarium istilah kunci

| Istilah | Penjelasan singkat |
|---|---|
| Declarative | SQL menyatakan hasil, planner menentukan cara |
| Business definition | Aturan bisnis yang tidak bisa disimpulkan dari nama kolom (mis. approval rate) |
| Primary / foreign / business key | Identitas baris / referensi ke induk / identitas bisnis (claim_number) |
| Cardinality | 1:1, 1:N, N:M — menentukan apakah join memperbanyak baris |
| Grain | Arti satu baris |
| Restricted execution | Eksekusi dengan role least-privilege, transaksi READ ONLY, statement_timeout, dan ROLLBACK |
| Reference query | Query independen yang menghitung angka yang seharusnya; dibandingkan dengan hasil SQL AI |
| Per-group reconciliation | Membandingkan nilai per grup (mis. per product_line), bukan hanya grand total |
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

- Sesi Claude Code nyata di `ai_workspace/` **belum dijalankan** dalam proyek (PROJECT_STATUS: ILLUSTRATIVE_ONLY); `generated_sql/` masih kosong. **Tidak ada transkrip SQL hasil AI yang tercatat** di LAB.md saat ini; worked example (slide 26) dan SQL tandingan (slide 42–43) adalah SQL ILUSTRATIF (WORKED_EXAMPLES D.5–D.6) yang dijalankan read-only pada 2026-12-13 — bukan output model dan bukan kunci.
- cek.py M2 (M2.2) hanya memeriksa kolom wajib + grand total vs satu query referensi. Ini **bukan** bukti JOIN, grain, atau nilai per grup, dan bukan validator SQL universal. Cek per grup ada di Streamlit (`sqlcheck.m22_enhanced`), bukan di cek.py.
- `cek.py` tidak punya guard keyword; perlindungannya transaksi READ ONLY + role msig_analyst + ROLLBACK. Guard `SELECT/WITH` hanya di Streamlit (`sqlcheck.guard`).
- Kontrol isolasi Claude Code (`.claude/settings.json`) dikonfigurasi dan diuji statis.
- Oracle dan BigQuery: contoh referensi, **tidak dieksekusi**.
- Angka benchmark spesifik untuk satu mesin (Mac arm64, PostgreSQL 16.14); bandingkan rasio. LAB.md menyebut benchmark "1,3 juta baris", sedangkan bukti eksekusi menunjukkan claims 172,576 / payments 227,835 / policies 42,000 — deck memakai angka bukti.
- Nilai referensi cek.py berubah setelah pipeline dijalankan ulang (LAB.md kini 7,176 / 1,040,874,385,005); minta peserta membandingkan dengan baris "seharusnya", bukan angka slide.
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
- TAMBAHAN (enhancement): Deck kini memuat 7 slide kasus 'executes ≠ correct', bagian cek.py M2 + keterbatasannya, 3 demo, dan 2 knowledge check. Slide berlabel OPTIONAL boleh dilewati agar tetap 75 menit — lihat alokasi waktu di M2_Trainer_Teaching_Guide.md.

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
_B. SQL Engineering Fundamentals · CORE · 1 menit_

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
_B. SQL Engineering Fundamentals · CORE · 1,5 menit_

- **TUJUAN:** Menanamkan kalimat kunci: syntactically correct SQL does not guarantee a correct business result.
- **KONSEP UTAMA & PENJELASAN:** Grain = arti satu baris. fact_claim satu baris per klaim; claim_assessments bisa beberapa baris per klaim. Contoh ilustratif: klaim Rp10 juta punya tiga assessment. Join menghasilkan tiga baris dengan claimed_amount yang sama; SUM menjadi Rp30 juta. Query tetap berjalan tanpa error. Bukti nyata di proyek: pasangan SQL 02 menggabungkan fact_claim dengan fact_premium_payment lewat policy_key; total claimed melonjak +552,79% dibanding referensi independen. Solusi: tentukan grain hasil, agregasi setiap fakta ke grain bersama dulu, baru join.
- **VISUAL:** Kiri: ilustrasi 1 baris menjadi 3 (diberi label ilustratif). Kanan: angka nyata dari bukti eksekusi.
- **ISTILAH & PENEKANAN:** Grain, fan-out, pre-aggregation.
- **MISKONSEPSI UMUM:** 'Tambahkan DISTINCT saja.' DISTINCT pada measure justru bisa membuang nilai sah yang kebetulan sama (lihat pasangan 06, −7,76%).
- **PERTANYAAN PESERTA:** 'Kenapa database tidak memberi peringatan?' — Jawab: karena secara SQL tidak ada yang salah; database tidak tahu makna bisnis.
- **TRANSISI:** Dengan fondasi ini, sekarang kita lihat bagaimana Generative AI membantu.
- **DURASI:** 2 menit

### Slide 10 — How an LLM turns context into a SQL proposal
_C. Generative AI For SQL · CORE · 1 menit_

- **TUJUAN:** Peserta paham AI menghasilkan usulan berdasarkan konteks, bukan pengetahuan tentang database perusahaan.
- **KONSEP UTAMA & PENJELASAN:** LLM belajar pola bahasa dan kode, termasuk pola SQL umum. Saat diminta, LLM menghasilkan teks token demi token secara probabilistik berdasarkan instruksi dan konteks yang diberikan. LLM tidak tahu nama tabel, relasi, atau definisi bisnis perusahaan kecuali kita memberikannya. Riset Text-to-SQL menunjukkan hal ini: benchmark BIRD menekankan bahwa pemahaman nilai data dan pengetahuan eksternal penting untuk SQL yang akurat di database besar. Hasilnya adalah usulan (proposal) yang harus diverifikasi. Setelah divalidasi, SQL menjadi komponen deterministik pipeline — pipeline tidak memanggil AI saat berjalan (ini AI-assisted, bukan AI-enabled, sesuai kerangka M1).
- **ISTILAH & PENEKANAN:** Context, probabilistic output, schema linking, context window.
- **MISKONSEPSI UMUM:** 'AI sudah tahu skema kita karena sering dipakai.' Tidak — tanpa konteks, AI menebak.
- **PERTANYAAN PESERTA:** 'Kalau ditanya dua kali, apakah jawabannya sama?' — Jawab: belum tentu. Karena itu verifikasi harus berbasis hasil, bukan kepercayaan pada satu jawaban.
- **TRANSISI:** Di mana posisi AI dalam alat kerja kita, dan apa saja yang boleh ia sentuh?
- **DURASI:** 1,5 menit

### Slide 11 — VS Code, Claude Code, the database and the engineer
_C. Generative AI For SQL · CORE · 1 menit_

- **TUJUAN:** Peserta membedakan aktivitas AI dengan risiko berbeda.
- **KONSEP UTAMA & PENJELASAN:** VS Code adalah editor tempat engineer bekerja. Claude Code adalah asisten AI yang bisa membaca file dan menjalankan tool sesuai izin. Database menyimpan data dan mengeksekusi SQL. Data Engineer menentukan kebutuhan, keamanan, validasi, dan persetujuan. Lima tingkat akses: (1) AI hanya menulis SQL dari konteks; (2) AI membaca file proyek; (3) AI mengeksekusi SQL; (4) AI membaca hasil query; (5) AI mengubah objek database. Semakin tinggi, semakin besar risikonya — terutama tingkat 4 karena hasil query bisa berisi data nasabah.
- **VISUAL:** Garis 'project boundary': di proyek, Claude Code dijalankan dari folder ai_workspace, hanya boleh membaca approved_metadata dan prompts, menulis ke generated_sql; psql, curl, python, WebFetch ditolak lewat .claude/settings.json. Eksekusi SQL dilakukan manusia dengan role msig_analyst.
- **CONTOH ASURANSI / PROYEK:** Dokumentasi Claude Code menyatakan Claude Code berjalan lokal tetapi mengirim prompt dan output ke layanan model melalui jaringan (terenkripsi TLS). Jadi isi prompt meninggalkan laptop.
- **ISTILAH & PENEKANAN:** Permission, least privilege, deny rule.
- **MISKONSEPSI UMUM:** 'Read-only berarti aman.' Read-only mencegah perubahan, tetapi tidak mencegah data terbaca dan terkirim ke AI.
- **TRANSISI:** Dengan alat yang tepat pun, AI tetap membuat kesalahan khas.
- **DURASI:** 1,5 menit

### Slide 12 — Typical AI-generated SQL problems
_C. Generative AI For SQL · OPTIONAL_REFERENCE · 0,5 menit_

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

### Slide 14 — The metadata pipeline: from database catalog to AI prompt
_D. Secure Database Understanding · CORE · 2 menit_

- **TUJUAN:** Peserta melihat seluruh perjalanan metadata dalam satu gambar sebelum masuk ke detail tiap langkah.
- **CARA MEMBUKA:** "Slide sebelumnya membedakan metadata dan data. Sekarang: bagaimana metadata itu sampai ke AI tanpa membawa data?"
- PENJELASAN (baca dari kiri ke kanan, pakai baris INPUT/PROCESS/OUTPUT):
- 1) Live catalog = katalog PostgreSQL (pg_catalog) untuk schema source dan warehouse. Isinya struktur, bukan baris.
- 2) Inspector (SQLAlchemy) dijalankan oleh step06_extract_metadata.py, fungsi extract(). Sesi turun ke role msig_metadata_preparer yang hanya punya USAGE schema, tanpa SELECT tabel. Script membuktikan SELECT baris DITOLAK database (denied_row_access).
- 3) Internal metadata (outputs/internal/) = salinan lengkap termasuk komentar dan kolom identitas. Ini untuk engineer, tidak untuk AI.
- 4) sanitize() membuat salinan approved: hanya tabel allowlist, komentar dibuang, 4 kolom identitas dim_customer dibuang, pola rahasia di-redact; leak_check() memindai DSN, IP, API key, nama DB, email.
- 5) Approved metadata (ai_workspace/approved_metadata/) = satu-satunya yang boleh dibaca AI. Evidence 2026-12-13: 24 objek, 299 kolom, 28 relasi, leak check CLEAN.
- 6) buat_prompt.py memotong hanya 3 tabel (fact_claim, dim_product, dim_date) — data minimization — lalu manusia menempelkan prompt ke AI.
- **PERTANYAAN KE PESERTA:** "Di kotak mana data nasabah bisa bocor bila salah konfigurasi?" (arahkan ke role dan ke salinan internal).
- **MISKONSEPSI:** "Folder ai_workspace adalah sandbox." Bukan — pengaman sebenarnya adalah isi file (metadata saja), GRANT database, dan review manusia.
- **TRANSISI:** Mari lihat bagaimana Inspector dipanggil di kode.
- **DURASI:** 2 menit

### Slide 15 — Extracting metadata safely with SQLAlchemy Inspector
_D. Secure Database Understanding · CORE · 1 menit_

- **TUJUAN:** Peserta memahami mekanisme ekstraksi metadata yang aman.
- **KONSEP UTAMA & PENJELASAN:** SQLAlchemy adalah library Python untuk bekerja dengan database relasional. Engine menyimpan cara terhubung (driver, alamat) — credential tetap di .env, tidak pernah di prompt. Connection membuka sesi. Inspector membaca katalog database (pg_catalog di PostgreSQL), bukan isi tabel. Fungsi yang dipakai step06: get_table_names, get_view_names, get_columns, get_pk_constraint, get_foreign_keys, get_unique_constraints, get_indexes. Kontrol kunci: sesi berjalan sebagai role msig_metadata_preparer yang memang tidak punya hak SELECT baris. Script bahkan menguji ini: SELECT ke source.customers dan warehouse.fact_claim DITOLAK database.
- **VISUAL:** Kartu bukti: 24 objek, 299 kolom, 28 relasi, 11 komentar dihapus, 4 kolom restricted dibuang dari versi approved (customer_code, full_name, email, phone_number), host dan nama database tidak disertakan, 0 baris data diekspor, leak check CLEAN.
- **ISTILAH & PENEKANAN:** Engine, driver, connection, inspection/reflection, catalog.
- **MISKONSEPSI UMUM:** 'Kode kita tidak menjalankan SELECT, jadi aman.' Lebih kuat lagi jika database sendiri menolak SELECT — itu yang dilakukan proyek.
- **TRANSISI:** Hasilnya disimpan sebagai JSON yang bisa dibaca AI.
- **DURASI:** 2 menit
- TAMBAHAN (enhancement): Slide berikutnya memperlihatkan kode sanitize(); slide sebelumnya adalah peta pipeline lengkap. Angka di kartu kanan = evidence metadata_extraction_report.json (ekstraksi 2026-12-13).

### Slide 16 — Sanitization: what changes from internal to approved metadata
_D. Secure Database Understanding · CORE · 1 menit_

- **TUJUAN:** Peserta bisa menunjuk baris kode yang membuat salinan approved berbeda dari salinan internal.
- CARA MEMBACA KODE (bertahap):
- 1) Loop per kolom. Bila kolom punya comment, counter comments bertambah dan comment TIDAK disalin (entry baru hanya berisi name, type, nullable, classification, ai_may_select).
- 2) Bila klasifikasi diawali RESTRICTED dan schema warehouse → kolom dicatat di removed["restricted_columns"] lalu continue: kolom itu tidak masuk salinan approved. Di evidence: customer_code, full_name, email, phone_number.
- 3) Kolom sensitif di schema source tetap tercantum NAMANYA tetapi dengan ai_may_select: false — nama kolom bukan data, dan msig_analyst memang tidak bisa membaca schema source.
- 4) Seluruh JSON approved lalu dilewatkan redact_secrets() (msig_de/security.py): DSN postgres, IP, API key, host=… diganti [REDACTED_*].
- 5) Setelah file ditulis, leak_check() memindai folder approved untuk pola DSN/IP/API key/nama DB/email. Hasil evidence: CLEAN, comments_removed 11, secret_patterns_redacted 0.
- **PERTANYAAN KE PESERTA:** "Mengapa komentar tabel dibuang? Bukankah itu membantu AI?" (komentar bisa berisi nama sistem internal, nama orang, catatan bisnis sensitif — tidak terkontrol).
- **MISKONSEPSI:** "Kalau tidak ada baris data, metadata pasti aman." Metadata juga bisa bocorkan informasi; karena itu ada allowlist + review.
- **TRANSISI:** Inilah bentuk JSON approved yang dibaca AI.
- **DURASI:** 1,5 menit

### Slide 17 — Approved metadata as AI context (JSON)
_D. Secure Database Understanding · CORE · 0,5 menit_

- **TUJUAN:** Peserta melihat bentuk konteks yang aman untuk AI.
- **KONSEP UTAMA & PENJELASAN:** JSON memudahkan AI membaca struktur secara konsisten. Isi untuk fact_claim: tipe objek, daftar kolom dengan tipe dan klasifikasi, primary key claim_id, foreign key ke lima dimensi, unique constraint claim_number, index, dan grain 'one row per unique claim'. File juga memuat usage_rules: jangan memilih kolom yang tidak terdaftar, gunakan view masked untuk atribut nasabah, jangan join dua fakta langsung, dialek PostgreSQL 16. table_relationships.json mencatat relasi enforced dan relasi logis.
- **VISUAL:** JSON dipangkas agar terbaca; ini cuplikan nyata, bukan contoh karangan.
- **CONTOH ASURANSI / PROYEK:** Ketika skema berubah (kolom baru), jalankan ulang step06 sehingga konteks AI tidak usang.
- **ISTILAH & PENEKANAN:** Approved metadata, usage rules, context refresh.
- **TRANSISI:** Tapi tahu struktur belum berarti paham datanya.
- **DURASI:** 1 menit

### Slide 18 — Schema discovery, sampling and profiling
_D. Secure Database Understanding · CORE · 1 menit_

- **TUJUAN:** Peserta paham perbedaan pemahaman skema dan pemahaman data.
- **KONSEP UTAMA & PENJELASAN:** Metadata bilang claim_status bertipe VARCHAR(20). Metadata tidak bilang nilai valid apa saja, status mana yang final, apakah ada NULL, atau apakah ada nilai tidak konsisten. Profil yang disetujui untuk AI menunjukkan distribusi agregat: SETTLED sekitar 14.600, REJECTED 1.878, UNDER_ASSESSMENT 321, APPROVED 286, SUBMITTED 107, lalu nilai kotor APPRVD 16 dan pending 10. Kategori yang jumlahnya di bawah 10 disembunyikan (__SUPPRESSED__ = 8). Tiga aktivitas: schema discovery (struktur), controlled sampling (contoh baris, hanya internal, dengan masking), profiling (statistik agregat). Sample CSV tetap di outputs/internal dan tidak pernah masuk ai_workspace.
- **VISUAL:** Grafik batang memakai angka profil nyata (data sintetis). Chip kebijakan kolom: KEEP, MASK, GENERALIZE, EXCLUDE dari sql_safety.py.
- **CONTOH ASURANSI / PROYEK:** Tanpa profil, AI mungkin memfilter claim_status = 'APPROVED' saja dan melewatkan 16 klaim 'APPRVD'. Di proyek, nilai itu distandarkan di pipeline (M1), sehingga query ke warehouse tidak perlu menanganinya.
- **ISTILAH & PENEKANAN:** Schema discovery, controlled sampling, profiling, rare-value suppression.
- **MISKONSEPSI UMUM:** 'Kirim saja 200 baris contoh ke AI.' Raw records tidak dikirim; yang dikirim profil agregat.
- **TRANSISI:** Sekarang kita gabungkan menjadi arsitektur keamanan lengkap. Profiling mendalam dibahas di M3.
- **DURASI:** 1,5 menit

### Slide 19 — Secure AI-assisted SQL architecture
_D. Secure Database Understanding · CORE · 1,5 menit_

- **TUJUAN:** Peserta bisa menggambar batas keamanan AI-assisted SQL.
- **KONSEP UTAMA & PENJELASAN:** Zona kiri (internal): database asli, credential, script ekstraksi, sampling dan profiling internal, eksekusi SQL, hasil query. Zona kanan (lingkungan AI terkontrol): metadata yang disetujui, profil tersanitasi, prompt, kebutuhan bisnis, SQL hasil AI. Alur: ekstraksi → review keamanan otomatis (allowlist, hapus komentar/host, leak check) → metadata approved → Claude Code menulis draf ke generated_sql → review manusia → dieksekusi manusia di zona internal dengan role msig_analyst → hasil divalidasi. Lima pesan: (1) VS Code lokal belum tentu inference lokal; (2) read-only mencegah perubahan, bukan kebocoran; (3) credential tidak pernah di prompt; (4) data sensitif diminimalkan; (5) kontrol ditegakkan lewat permission dan isolasi, bukan hanya instruksi prompt.
- **VISUAL:** Badge penegakan: role database, settings.json deny, folder terisolasi, tidak ada credential di ai_workspace. OWASP LLM02:2025 menyarankan sanitasi data dan akses least privilege.
- **ISTILAH & PENEKANAN:** Security boundary, defense in depth, least privilege.
- **MISKONSEPSI UMUM:** 'Cukup tulis di prompt: jangan baca data sensitif.' Prompt bukan kontrol keamanan; permission adalah kontrol.
- **PERTANYAAN PESERTA:** 'Bagaimana jika perusahaan memakai model yang di-host sendiri?' — Jawab: risiko transfer data berkurang, tetapi prinsip least privilege, review, dan validasi tetap berlaku. Detail governance di M6.
- **TRANSISI:** Konteks aman sudah siap. Sekarang kemampuan pertama: WRITE.
- **DURASI:** 2,5 menit

### Slide 20 — Restricted execution: role, read-only transaction, timeout
_D. Secure Database Understanding · CORE · 1,5 menit_

- **TUJUAN:** Peserta paham apa arti "restricted execution" secara konkret, dan apa batasnya.
- **CARA MEMBUKA:** "SQL dari AI kita perlakukan sebagai kode dari orang asing. Bagaimana cara menjalankannya dengan aman?"
- **PENJELASAN PER LAPIS:** 
- 1) Guard: sqlcheck.guard() di Streamlit membuang komentar, hanya mengizinkan satu statement yang diawali SELECT/WITH/EXPLAIN, dan menolak kata kunci seperti DELETE, DROP, ROLE, SET_CONFIG, PG_SLEEP. Jujur: cek.py TIDAK punya guard ini — ia mengandalkan lapis 2–5.
- 2) READ ONLY transaction: database sendiri menolak write, walaupun koneksi login sebagai pemilik DB.
- 3) SET LOCAL ROLE msig_analyst: hak baca hanya tabel warehouse tertentu, kolom non-PII dim_customer (column-level GRANT), view masked; tidak ada akses schema source. Role hanya berlaku sampai transaksi selesai.
- 4) statement_timeout: get_engine() memasang 120000 ms dari config.yaml untuk semua koneksi; Streamlit memasang 15000 ms per transaksi.
- 5) ROLLBACK di blok finally: tidak ada yang tersimpan.
- **BUKTI NYATA:** dijalankan read-only hari ini dengan run_readonly(): membaca full_name → permission denied for table dim_customer; membaca source.claims → permission denied for schema source. Penolakan DELETE oleh guard didokumentasikan di WORKED_EXAMPLES D.5.
- **PESAN KUNCI:** Semua lapis ini menjaga keamanan. Tidak satu pun memeriksa apakah angkanya benar. Itu tugas validasi (bagian F).
- **PERTANYAAN KE PESERTA:** "Kalau SQL berhasil dijalankan sebagai msig_analyst, apa yang sudah terbukti?" (hanya: tidak menulis, tidak membaca kolom terlarang).
- **TRANSISI:** Lihat kodenya di cek.py.
- **DURASI:** 2 menit

### Slide 21 — Reading the code: how cek.py runs your SQL safely
_D. Secure Database Understanding · CORE · 1 menit_

- **TUJUAN:** Peserta bisa membaca fungsi yang benar-benar menjalankan SQL mereka di checker.
- CARA MEMBACA (ikuti baris yang disorot):
- - Baris BEGIN … READ ONLY: transaksi snapshot yang menolak semua write.
- - SET LOCAL ROLE {role}: turun ke role terbatas; LOCAL berarti hanya sampai transaksi berakhir.
- - cur.execute(sql): SQL Anda dijalankan apa adanya (boleh beberapa statement — tidak ada guard di sini).
- - Bila error (mis. permission denied), fungsi mengembalikan {"ok": False, "error": ...}; cek_m2 menampilkannya sebagai FAIL dengan petunjuk.
- - finally: raw.rollback() — apa pun yang terjadi, tidak ada yang tersimpan.
- Timeout tidak terlihat di fungsi ini: berasal dari get_engine() di msig_de/db.py (connect_args options -c statement_timeout=120000, nilai dari config.yaml database.statement_timeout_ms).
- **KLARIFIKASI:** jalankan_sql.py (dipakai untuk --tampil di LAB) BERBEDA: ia berjalan sebagai user .env (pemilik DB) dan COMMIT. Karena itu permission denied baru terlihat di cek.py. Hanya SELECT yang boleh ada di file latihan.
- **PERTANYAAN KE PESERTA:** "Apa yang terjadi bila file latihan berisi INSERT?" (cek.py: ditolak oleh READ ONLY; jalankan_sql.py: bisa ter-COMMIT — karena itu file latihan hanya boleh SELECT).
- **TRANSISI:** Kita uji pemahaman bagian D.
- **DURASI:** 1,5 menit

### Slide 22 — Knowledge check: secure context and restricted execution
_D. Secure Database Understanding · CORE · 1,5 menit_

- **TUJUAN:** Mengecek pemahaman bagian D sebelum masuk ke WRITE.
- **CARA MEMANDU:** Beri 2 menit diskusi berpasangan, lalu minta 2–3 pasangan menjawab. Jawaban dan penjelasan ada di M2_Trainer_Teaching_Guide.md (bagian Knowledge check, khusus trainer) — jangan dibacakan dari slide ini.
- PETUNJUK DISKUSI (tanpa jawaban): arahkan peserta kembali ke slide pipeline metadata, slide sanitization, dan tabel lapisan restricted execution.
- **TRANSISI:** Konteks sudah aman. Sekarang: bagaimana meminta AI menulis SQL (WRITE).
- **DURASI:** 3 menit

### Slide 23 — The SQL generation workflow
_E. WRITE — Generate SQL · CORE · 0,5 menit_

- **TUJUAN:** Peserta melihat bahwa 'meminta AI' hanya satu dari sepuluh langkah.
- **KONSEP UTAMA & PENJELASAN:** Langkah 1–6 adalah pekerjaan engineering sebelum AI. Langkah 7 meminta AI. Langkah 8–10 adalah review, eksekusi di lingkungan yang berwenang, dan validasi hasil. Warna menunjukkan pelaku: biru = manusia, ungu = AI, navy = database, hijau = validasi deterministik.
- **MISKONSEPSI UMUM:** 'Kalau prompt-nya bagus, hasilnya pasti benar.' Prompt bagus mengurangi risiko, tidak menghapusnya.
- **TRANSISI:** Langkah 7 sangat bergantung pada kualitas prompt. Apa isi prompt engineering yang baik?
- **DURASI:** 1 menit

### Slide 24 — Anatomy of an engineering prompt
_E. WRITE — Generate SQL · CORE · 1 menit_

- **TUJUAN:** Peserta mengerti mengapa setiap bagian prompt diperlukan.
- **KONSEP UTAMA & PENJELASAN:** _common_context.md di proyek sudah berisi bagian-bagian ini: peran ('helping a data engineer'), dialek PostgreSQL 16, sumber metadata ('use ONLY objects and columns listed'), privasi (gunakan v_customer_masked, jangan output diagnosis atau rekening), grain (jangan join dua fakta baris-ke-baris), aturan tanggal (half-open range, hindari fungsi pada kolom yang difilter), dan format output (satu statement + penjelasan asumsi). Prompt 01 menambahkan pertanyaan bisnis, definisi, grain hasil, tabel, dan cek yang diharapkan.
- **VISUAL:** Label warna pada setiap blok prompt menunjukkan komponennya.
- **ISTILAH & PENEKANAN:** Context block, business definition, expected check.
- **TRANSISI:** Bandingkan dengan prompt yang lemah.
- **DURASI:** 1,5 menit

### Slide 25 — Weak prompt vs structured prompt
_E. WRITE — Generate SQL · CORE · 1 menit_

- **TUJUAN:** Peserta melihat dampak konteks pada risiko.
- **KONSEP UTAMA & PENJELASAN:** Prompt lemah tidak menyebut dialek, tabel, definisi bisnis, grain, keamanan, atau cara validasi. AI akan berasumsi: mungkin memakai schema source, memakai kolom nama nasabah, menghitung approval rate dengan definisi sendiri, atau join fakta-ke-fakta. Prompt terstruktur mengurangi asumsi itu. Namun tetap perlu manusia: menyetujui definisi bisnis, me-review SQL, mengeksekusi di lingkungan berwenang, dan mencocokkan hasil dengan perhitungan independen.
- **MISKONSEPSI UMUM:** 'Prompt panjang = prompt bagus.' Yang penting adalah informasi yang relevan dan minimal (data minimization).
- **TRANSISI:** Mari lihat contoh SQL nyata yang dihasilkan AI di lab proyek.
- **DURASI:** 1,5 menit

### Slide 26 — Worked example: AI-style SQL that runs, looks right — and is wrong
_E. WRITE — Generate SQL · CORE · 1,5 menit_

- **TUJUAN:** Membuktikan dengan angka nyata bahwa SQL yang berjalan mulus bisa salah secara bisnis.
- **STATUS BUKTI:** SQL di slide adalah ILLUSTRATIVE EXAMPLE yang sengaja salah (WORKED_EXAMPLES.md Example D) — BUKAN solusi M2.2. Hasil eksekusinya nyata: dijalankan read-only sebagai msig_analyst pada 2026-12-13 terhadap warehouse.fact_claim saat itu. Angka referensi bisa berubah setelah pipeline run baru.
- **CARA MEMBAWAKAN:** 
- 1) Baca pertanyaan bisnis: kata kuncinya "submitted".
- 2) Tunjukkan SQL: join ke dimensi produk N:1, alias kolom benar, GROUP BY product_line. Tanyakan: "Ada yang salah?" Biarkan peserta mencari 30 detik.
- 3) Tunjukkan hasil: 6 baris masuk akal, tanpa error.
- 4) Baru buka perbandingan: grand total 6.847 vs referensi 7.176 klaim — FAIL. Penyebab: incident_date_key = tanggal kejadian. Klaim yang kejadiannya 2025 tetapi diajukan 2026 hilang; incident_date_key juga boleh NULL.
- **PESAN:** database hanya memeriksa sintaks dan hak akses. Kebenaran bisnis harus dibuktikan dengan perbandingan independen.
- **CATATAN JUJUR:** Proyek tidak menyimpan sesi Claude Code yang nyata (generated_sql/ kosong; PROJECT_STATUS: ILLUSTRATIVE_ONLY). Karena itu contoh ini berlabel ILLUSTRATIVE. Jangan menampilkan solusi M2.2 — itu hanya di paket trainer.
- **PERTANYAAN KE PESERTA:** "Seandainya angka referensi tidak ada, bagaimana Anda tahu SQL ini salah?"
- **TRANSISI:** SQL yang sudah benar bisa dipakai ulang sebagai transformasi.
- **DURASI:** 3 menit

### Slide 27 — From one query to a reusable transformation
_E. WRITE — Generate SQL · OPTIONAL_REFERENCE · 0,5 menit_

- **TUJUAN:** Menghubungkan SQL engineering dengan arsitektur pipeline M1.
- **KONSEP UTAMA & PENJELASAN:** Query yang sudah benar bisa menjadi view, task ELT di Airflow, tabel data mart, query validasi kualitas, atau query rekonsiliasi. Prompt 06 di proyek meminta AI membuat script ELT idempotent untuk mart_claims_monthly lengkap dengan query validasi (total claim_count mart = count fact_claim). Implementasi mart yang dipakai pipeline ada di refresh_data_marts.sql.
- **ISTILAH & PENEKANAN:** Idempotent ELT, view, reusable transformation.
- **TRANSISI:** Kemampuan kedua: REVIEW.
- **DURASI:** 0,5 menit (opsional)

### Slide 28 — Six kinds of correctness
_F. REVIEW — Validate SQL · CORE · 0,5 menit_

- **TUJUAN:** Peserta tahu bahwa database hanya memeriksa sintaks dan hak akses.
- **KONSEP UTAMA & PENJELASAN:** Database menolak SQL yang tidak valid secara sintaks atau tidak punya hak akses. Lapisan lainnya — logika, kebenaran data, kebenaran bisnis, keamanan data minimal, dan kesesuaian performa — harus dicek manusia dengan bantuan AI dan tes. Checklist review di README proyek: hanya objek dari approved schema dan tanpa PII; grain jelas, tanpa join fakta-ke-fakta; NULL ditangani; filter tanggal half-open dengan zona waktu eksplisit; DISTINCT hanya pada business key; hasil diverifikasi dengan reference query; dijalankan dengan role read-only.
- **ISTILAH & PENEKANAN:** Syntax vs semantic correctness.
- **TRANSISI:** Kesalahan apa yang lolos lapisan pertama tapi gagal di lapisan lain? Proyek punya tujuh contohnya.
- **DURASI:** 1 menit

### Slide 29 — Executes ≠ correct: seven cases, one pattern
_F. REVIEW — Executes ≠ correct · CORE · 1 menit_

- **TUJUAN:** Memberi peta untuk tujuh kasus berikutnya agar peserta tahu pola bacanya.
- **CARA MEMBAWAKAN:** Jelaskan bahwa setiap slide kasus dibaca dengan urutan yang sama: Business question → Wrong SQL → Wrong result → Correct SQL → Correct result. Tabel contohnya sangat kecil (2–5 baris) supaya peserta bisa menghitung sendiri dan melihat MENGAPA hasilnya salah — tidak perlu percaya pada slide.
- **LABEL:** Semua tabel kasus adalah ILLUSTRATIVE EXAMPLE (data mainan). Setiap slide punya kotak amber yang menyebut pasangan SQL proyek yang setara (05_AI_Assisted_SQL/sql/wrong_vs_correct, dieksekusi di warehouse sintetis, evidence snapshot 2026-12-02).
- **CATATAN TRAINER:** SQL benar di slide kasus sengaja ditulis untuk tabel mainan, bukan salinan file latihan/kunci M2.3. Peserta tetap harus mengerjakan M2.3 sendiri.
- **PERTANYAAN KE PESERTA:** "Dari tujuh ini, mana yang pernah Anda temui di laporan nyata?"
- **TRANSISI:** Kasus 1 — jenis JOIN.
- **DURASI:** 1 menit

### Slide 30 — Case 1 · INNER vs LEFT JOIN: policies without claims vanish
_F. REVIEW — Executes ≠ correct · CORE · 1,5 menit_

- **TUJUAN:** Peserta melihat bahwa INNER JOIN membuang baris yang tidak punya pasangan, sehingga penyebut rata-rata salah.
- **CARA MEMBAWAKAN:** 
- 1) Pertanyaan bisnis: rata-rata klaim per polis untuk SEMUA polis.
- 2) Hitung bersama dari tabel contoh: 4 polis, 4 klaim. P4 tidak punya klaim. Jawaban yang benar 4 ÷ 4 = 1,00.
- 3) SQL salah: INNER JOIN hanya menyimpan baris yang cocok. P4 hilang → count(DISTINCT p.policy) = 3 → 1,33. Tidak ada error.
- 4) SQL benar: LEFT JOIN dari tabel polis. P4 tetap ada dengan c.claim = NULL; count(c.claim) mengabaikan NULL sehingga pembilang tetap 4, penyebut 4.
- **ATURAN PRAKTIS:** Saat pertanyaan berkata "semua X", mulai FROM tabel X yang lengkap lalu LEFT JOIN sisi opsional. INNER JOIN tidak salah — ia salah bila pertanyaannya membutuhkan baris tanpa pasangan.
- **BUKTI PROYEK:** pasangan 01 di warehouse: penyebut 4.151 polis menjadi 3.139 (−24,38%).
- **PERTANYAAN KE PESERTA:** "Kalau di SQL benar kita tulis count(*) alih-alih count(c.claim), hasilnya berapa?" (5 ÷ 4 — baris P4 ikut terhitung sebagai satu baris).
- **TRANSISI:** Kasus 2 — dua tabel fakta.
- **DURASI:** 1,5 menit

### Slide 31 — Case 2 · Many-to-many fan-out: joining two facts multiplies rows
_F. REVIEW — Executes ≠ correct · CORE · 1,5 menit_

- **TUJUAN:** Peserta memahami fan-out: join dua tabel 'banyak' lewat kunci yang sama menghasilkan perkalian baris.
- **CARA MEMBAWAKAN:** 
- 1) Jawaban yang benar dari tabel: klaim P1 = 100 + 50 = 150; premi P1 = 3 × 10 = 30.
- 2) SQL salah: setiap baris klaim bertemu SEMUA baris pembayaran polis yang sama → 2 × 3 = 6 baris. sum(claimed) = (100+50) × 3 = 450; sum(paid) = 30 × 2 = 60. Query berjalan tanpa error.
- 3) SQL benar: ringkas tiap tabel fakta ke grain yang sama (policy) di CTE, baru join 1 baris : 1 baris.
- **KENAPA DISTINCT BUKAN SOLUSI:** sum(DISTINCT claimed) akan membuang klaim sah yang nominalnya sama (lihat Kasus 3).
- **BUKTI PROYEK:** pasangan 02 di warehouse (fact_claim × fact_premium_payment per policy_key): total klaim +552,79%. Ini juga topik latihan M2.3 — peserta mengerjakannya sendiri pada tabel proyek; slide ini memakai tabel mainan, bukan jawaban latihan.
- **PERTANYAAN KE PESERTA:** "Bagaimana mendeteksi fan-out sebelum melihat totalnya?" (bandingkan jumlah baris sebelum dan sesudah join — join-cardinality check).
- **TRANSISI:** Kasus 3 — duplikat.
- **DURASI:** 1,5 menit

### Slide 32 — Case 3 · Duplicates: DISTINCT on a measure is not de-duplication
_F. REVIEW — Executes ≠ correct · OPTIONAL_REFERENCE · 0,5 menit_

- **TUJUAN:** Peserta membedakan de-duplikasi berdasarkan business key dengan DISTINCT pada nilai ukuran.
- **CARA MEMBAWAKAN:** 
- 1) Hasil yang diharapkan: klaim unik C1, C2, C3 → 100 + 100 + 50 = 250.
- 2) sum(claimed) biasa = 350 karena C2 terhitung dua kali (duplikat kiriman feed).
- 3) "Perbaikan" yang sering diusulkan AI: sum(DISTINCT claimed) = 150. Salah, karena DISTINCT bekerja pada NILAI, bukan pada klaim: C1 dan C2 sama-sama 100 sehingga satu hilang.
- 4) Benar: buang duplikat berdasarkan business key (claim) dulu, baru jumlahkan. Di data nyata duplikat bisa berbeda nilainya (versi update) — pilih versi terbaru per key, misalnya ROW_NUMBER() OVER (PARTITION BY claim ORDER BY updated_at DESC). Di proyek ini dilakukan di staging M1 (dedup per claim_number).
- **BUKTI PROYEK:** pasangan 06: DISTINCT pada claimed_amount −7,76%.
- **STATUS:** OPTIONAL bila waktu sempit — cukup sebut pesan kuncinya.
- **PERTANYAAN KE PESERTA:** "Apa business key klaim di warehouse?" (claim_number — lihat unique constraint di metadata).
- **TRANSISI:** Kasus 4 — agregasi.
- **DURASI:** 1 menit

### Slide 33 — Case 4 · Average of averages: group size is ignored
_F. REVIEW — Executes ≠ correct · OPTIONAL_REFERENCE · 0,5 menit_

- **TUJUAN:** Peserta tahu bahwa rata-rata dari rata-rata kelompok hanya benar bila semua kelompok berukuran sama.
- **CARA MEMBAWAKAN:** 
- 1) Hasil yang diharapkan: (100+100+100+500) ÷ 4 = 200.
- 2) SQL salah menghitung rata-rata per region dulu (JKT 100, SBY 500) lalu merata-ratakan dua angka itu → 300. Region dengan satu klaim berbobot sama dengan region dengan tiga klaim.
- 3) SQL benar: hitung di grain dasar (per klaim): avg(claimed) atau sum(claimed) ÷ count(*).
- **VARIASI YANG SAMA:** rasio (approval rate, payout ratio) juga harus dihitung sebagai sum ÷ sum, bukan rata-rata rasio per kelompok.
- **BUKTI PROYEK:** pasangan 04 di warehouse: +192,15%.
- **STATUS:** OPTIONAL bila waktu sempit.
- **PERTANYAAN KE PESERTA:** "Kapan rata-rata dari rata-rata kebetulan benar?" (bila semua kelompok punya jumlah baris yang sama).
- **TRANSISI:** Kasus 5 — NULL.
- **DURASI:** 1 menit

### Slide 34 — Case 5 · NULL handling: aggregates silently skip NULLs
_F. REVIEW — Executes ≠ correct · OPTIONAL_REFERENCE · 0,5 menit_

- **TUJUAN:** Peserta sadar bahwa NULL tidak dihitung oleh fungsi agregat dan menghasilkan UNKNOWN pada perbandingan.
- **CARA MEMBAWAKAN:** 
- 1) Aturan bisnis di pertanyaan: klaim yang belum diselesaikan dianggap belum membayar (0). Hasil yang diharapkan: (100+200+0+0) ÷ 4 = 75.
- 2) avg(settled) mengabaikan baris NULL → 300 ÷ 2 = 150. Query sah, tidak ada error, tetapi menjawab pertanyaan lain ("rata-rata klaim yang sudah dibayar").
- 3) SQL benar membuat aturan bisnis eksplisit dengan COALESCE(settled, 0). Prompt 01 di proyek memakai definisi yang sama: sum(COALESCE(settled_amount, 0)).
- KELUARGA YANG SAMA (kotak amber): di WHERE, NULL <> 'REJECTED' menghasilkan NULL, bukan TRUE, sehingga baris itu terbuang. Ini dilatih di M2.3 — jangan berikan jawabannya di sini; arahkan ke petunjuk LAB dan cek.py.
- **CATATAN:** COALESCE ke 0 bukan selalu benar. Yang menentukan adalah definisi bisnis — itulah mengapa definisi harus ditulis di prompt.
- **STATUS:** OPTIONAL bila waktu sempit.
- **PERTANYAAN KE PESERTA:** "Berapa hasil count(settled) dan count(*) pada tabel ini?" (2 dan 4).
- **TRANSISI:** Kasus 6 — filter tanggal.
- **DURASI:** 1 menit

### Slide 35 — Case 6 · Date filter: BETWEEN on a timestamp drops the last day
_F. REVIEW — Executes ≠ correct · CORE · 1 menit_

- **TUJUAN:** Peserta memahami batas tanggal pada kolom timestamp dan pola half-open range.
- **CARA MEMBAWAKAN:** 
- 1) Jawaban benar dari tabel: C2 dan C3 diajukan di Maret → 2.
- 2) SQL salah: BETWEEN '2026-03-01' AND '2026-03-31' pada kolom timestamp berarti sampai 31 Maret pukul 00:00. C3 (16:45) terbuang → 1.
- 3) SQL benar: rentang setengah-terbuka >= awal bulan AND < awal bulan berikutnya. Seluruh hari terakhir ikut, C4 (1 April 00:00) tidak ikut. Pola ini juga sargable: kolom tidak dibungkus fungsi, index bisa dipakai (lihat bagian OPTIMIZE).
- **DUA JEBAKAN TANGGAL LAIN DI PROYEK:** 
- - Zona waktu: kolom TIMESTAMPTZ + literal tanpa zona ditafsirkan memakai zona session (pasangan 05, latihan M2.3 — peserta mengerjakannya sendiri).
- - Kolom tanggal yang salah: worked example tadi memfilter incident_date_key padahal pertanyaannya submission (6.847 vs 7.176).
- **PERTANYAAN KE PESERTA:** "Apakah BETWEEN aman untuk key tanggal integer YYYYMMDD?" (ya, karena tidak ada komponen jam; masalahnya ada pada kolom timestamp).
- **TRANSISI:** Kasus 7 — data sensitif.
- **DURASI:** 1,5 menit

### Slide 36 — Case 7 · Sensitive data: a correct total can still leak identities
_F. REVIEW — Executes ≠ correct · CORE · 1 menit_

- **TUJUAN:** Peserta melihat bahwa "benar" juga berarti "tidak mengekspos data yang tidak diperlukan".
- **CARA MEMBAWAKAN:** 
- 1) Angka di SQL salah sebenarnya benar (K1 = 100, K2 = 70). Masalahnya: output memuat nama lengkap. Nama itu lalu ikut ke hasil query, screenshot, log, atau prompt AI berikutnya.
- 2) SQL benar memakai pseudonymous key dan atribut non-PII (region) saja — cukup untuk analisis churn per region.
- **DI PROYEK:** database sendiri menegakkan ini. msig_analyst hanya punya GRANT kolom non-PII pada dim_customer; percobaan read-only hari ini (run_readonly) membaca full_name → "permission denied for table dim_customer" (ACTUAL EVIDENCE). Untuk atribut nasabah gunakan view warehouse.v_customer_masked. Pseudonym tetap data pribadi (msig_de/security.py) — kurangi kolom seminimal mungkin.
- **PERTANYAAN KE PESERTA:** "Kalau Anda menjalankan SQL salah ini dengan user pemilik database, apa yang terjadi?" (berhasil — dan nama keluar. Karena itu eksekusi wajib memakai role terbatas.)
- **TRANSISI:** Tujuh pola ini juga diukur di warehouse proyek — lihat slide berikut.
- **DURASI:** 1,5 menit

### Slide 37 — The seven patterns, measured on the project warehouse
_F. REVIEW — Validate SQL · CORE · 1 menit_

- **TUJUAN:** Peserta mengenali pola kesalahan yang paling umum.
- **KONSEP UTAMA & PENJELASAN:** Semua angka berasal dari eksekusi nyata (msig_analyst, satu snapshot REPEATABLE READ READ ONLY). 01: INNER JOIN membuang polis tanpa klaim sehingga penyebut terlalu kecil (−24,38%). 02: join dua fakta per policy menggelembungkan total (+552,79%). 03: decision <> 'REJECTED' membuang baris NULL karena perbandingan dengan NULL menghasilkan NULL (−2,73%); gunakan IS DISTINCT FROM. 04: rata-rata dari rata-rata mengabaikan ukuran grup (+192,15%). 05: BETWEEN dengan literal tanggal pada TIMESTAMPTZ berhenti di jam 00:00 hari terakhir dan memakai zona sesi (−7,75%); gunakan zona eksplisit dan range half-open. 06: DISTINCT pada nilai measure membuang klaim sah dengan nilai sama (−7,76%). 07: memilih nama/email/telepon ditolak oleh column privileges.
- **VISUAL:** Grafik batang persen error; batang kanan = menggelembung, kiri = berkurang.
- **CONTOH ASURANSI / PROYEK:** Angka di LAB.md sedikit berbeda (mis. +553,58%) karena berasal dari run lain; polanya sama.
- **ISTILAH & PENEKANAN:** Fan-out, three-valued logic, half-open interval, weighted average.
- **MISKONSEPSI UMUM:** 'Error kecil (−2,73%) tidak penting.' Untuk laporan regulator atau keuangan, selisih kecil tetap salah.
- **PERTANYAAN PESERTA:** 'Mana yang paling mungkin lolos code review?' — Jawab: biasanya NULL dan zona waktu, karena query terlihat wajar dan angkanya hanya berbeda sedikit.
- **TRANSISI:** Mari bedah kesalahan paling berbahaya: fan-out.
- **DURASI:** 2,5 menit
- TAMBAHAN (enhancement): Slide ini sekarang datang SETELAH tujuh slide kasus dengan tabel contoh. Gunakan sebagai bukti bahwa pola yang sama terjadi di warehouse proyek (evidence snapshot 2026-12-02, sql_pairs_validation.md). Angka 'seharusnya' di cek.py hari ini bisa berbeda karena isi warehouse berubah. Pasangan 02, 03, 05 adalah topik latihan M2.3 — jangan tampilkan SQL benar dari folder kunci.

### Slide 38 — Prove correctness before you optimize
_F. REVIEW — Validate SQL · CORE · 0,5 menit_

- **TUJUAN:** Peserta punya teknik validasi independen.
- **KONSEP UTAMA & PENJELASAN:** Validasi independen berarti membandingkan hasil query dengan perhitungan yang dibuat dengan cara berbeda dan lebih sederhana. Teknik: rekonsiliasi jumlah baris, cek keunikan key, cek kardinalitas join (baris sebelum vs sesudah join), rekonsiliasi agregat (total semua grup = total fakta), skema output yang diharapkan, known-answer test, cek aturan bisnis, dan regression test. Di proyek: setiap pasangan SQL punya reference_sql independen; cek.py membandingkan SQL dari AI dengan referensi; pytest test_sql_correctness.py dan test_sql_secure_metadata.py — 23 lulus. AI bisa membantu menulis query validasi, tetapi manusia menyetujuinya.
- **ISTILAH & PENEKANAN:** Reference query, known answer, regression test, reconciliation.
- **MISKONSEPSI UMUM:** Mengoptimasi query yang belum terbukti benar hanya membuat jawaban salah lebih cepat.
- **PERTANYAAN PESERTA:** 'Bagaimana menjadikan ini kebiasaan tim?' — Jawab: simpan reference query dan jalankan test SQL di CI, seperti pytest di proyek.
- **TRANSISI:** Setelah benar, baru kita bicara efisiensi: OPTIMIZE.
- **DURASI:** 1,5 menit
- TAMBAHAN (enhancement): cek.py M2 hanya membandingkan kolom wajib dan grand total dengan satu query referensi; ia tidak membuktikan join, grain, atau nilai per grup. Detailnya ada di slide 'What cek.py M2 proves — and what it cannot' dan Streamlit M2 AI-SQL Validation.

### Slide 39 — How cek.py M2 turns your SQL into PASS or FAIL
_F. REVIEW — Validate SQL · CORE · 1 menit_

- **TUJUAN:** Peserta tahu persis bagaimana checker memutuskan PASS/FAIL untuk Latihan M2.2.
- CARA MEMBAWAKAN (kiri ke kanan):
- 1) Input 1: SQL dari AI di latihan/m2_sql_dari_ai.sql. Dijalankan oleh jalankan_readonly() sebagai msig_analyst, READ ONLY, ROLLBACK.
- 2) Input 2: Reference SQL yang ditulis developer di dalam cek_m2(): count(*) dan sum(claimed_amount) dari warehouse.fact_claim untuk submission_date_key tahun 2026. Dijalankan lewat qdf() (engine default, read-only SELECT). Ini kriteria validasi, bukan "jawaban SQL" — SQL peserta tidak harus mirip.
- 3) Tiga keputusan berurutan:
- ① SQL bisa dijalankan sebagai msig_analyst? Bila tidak → FAIL dengan petunjuk "permission denied = AI memakai tabel/kolom yang tidak diizinkan".
- ② Kolom wajib ada? Bila tidak → FAIL, dan cek total TIDAK dijalankan (karena itu output awal hanya 8 baris, bukan 9).
- ③ Jumlah semua claim_count = n DAN jumlah semua total_claimed = amt, dengan toleransi relatif 1e-6 (fungsi dekat()). Bila ya → PASS.
- 4) Setiap FAIL dicetak dengan "↳ petunjuk".
- Untuk M2.3 polanya serupa: satu check_column dari pairs.yaml (dijumlah bila check_aggregate = sum) dibandingkan dengan reference_sql. M2.4: hasil sama dengan query awal + EXPLAIN ANALYZE harus memuat "Index" dan tanpa "Seq Scan".
- **PERTANYAAN KE PESERTA:** "Pada keputusan ③, apa yang dijumlahkan?" (semua baris — grand total. Ingat ini untuk slide keterbatasan.)
- **TRANSISI:** Lihat kodenya.
- **DURASI:** 2 menit

### Slide 40 — Reading cek_m2(): the M2.2 comparison in code
_F. REVIEW — Validate SQL · CORE · 1 menit_

- **TUJUAN:** Peserta membaca kode checker sendiri dan melihat bahwa yang dibandingkan adalah grand total.
- CARA MEMBACA KODE (ikuti baris yang disorot):
- - Baris 1–3: SQL peserta dijalankan sebagai msig_analyst; reference dihitung terpisah langsung dari fact_claim.
- - Baris 8: need = tiga nama kolom wajib. need <= cols artinya "semua kolom wajib ada" (kolom ekstra boleh).
- - Baris 10–11: kolom() mengambil semua nilai satu kolom; sum(...) menjumlahkan SEMUA baris. Distribusi per product_line tidak dilihat sama sekali.
- - Baris 13: dekat() = toleransi relatif 1e-6 terhadap referensi.
- lap.cek() mencetak ✅/❌ dan petunjuk; lap.ringkas() mencetak ringkasan "x lulus, y gagal, z dilewati". Opsi --json menulis hasil terstruktur yang dibaca Streamlit.
- **KLARIFIKASI:** Checker tidak membandingkan teks SQL dengan file kunci. Dua SQL berbeda bisa sama-sama lulus.
- **PERTANYAAN KE PESERTA:** "Dari kode ini, apakah checker tahu bila ada dua baris untuk product_line yang sama?" (tidak — baris itu hanya ikut dijumlahkan).
- **TRANSISI:** Seperti apa output nyatanya?
- **DURASI:** 1,5 menit

### Slide 41 — cek.py M2 in action: actual output before the exercises
_F. REVIEW — Validate SQL · CORE · 1 menit_

- **TUJUAN:** Peserta tahu cara membaca output cek.py sebelum mulai praktik.
- **STATUS BUKTI:** ACTUAL EVIDENCE — dijalankan read-only pada 2026-12-13 dengan file latihan yang belum dikerjakan. Output diringkas: judul pasangan dipotong dengan "…" dan baris "↳ petunjuk" tidak ditampilkan; isi angka dan status apa adanya.
- **CARA MEMBACA:** 
- - Dua baris pertama ✅: metadata approved sudah ada dan tidak memuat pola email/NIK.
- - M2.2 ❌ "kolom output sesuai": file masih berisi SELECT 1 → kolom ?column?. Karena kolom gagal, cek total M2.2 tidak dijalankan; itulah sebabnya hanya 8 baris status (target akhir 9).
- - M2.3 ❌ tiga kali: "hasil" = angka query salah, "seharusnya" = referensi independen dari pairs.yaml. Fan-out membuat total klaim ~6× lebih besar.
- - M2.4: hasil sudah sama (44 vs 44) karena query awal memang benar secara logika; yang gagal adalah rencana eksekusi (masih Seq Scan).
- **PENTING:** angka referensi mengikuti isi warehouse saat itu. Bila pipeline dijalankan ulang, angka berubah — bandingkan dengan "seharusnya" di layar Anda sendiri.
- **PERTANYAAN KE PESERTA:** "Mengapa M2.4 'hasil sama' sudah lulus padahal latihan belum dikerjakan?"
- **TRANSISI:** PASS di sini berarti apa — dan tidak berarti apa?
- **DURASI:** 1,5 menit

### Slide 42 — What cek.py M2 proves — and what it cannot
_F. REVIEW — Validate SQL · CORE · 1,5 menit_

- **TUJUAN:** Menyampaikan keterbatasan checker secara jujur — spec modul mewajibkan ini.
- **PENJELASAN:** 
- - cek_m2 untuk M2.2 hanya memastikan SQL bisa jalan sebagai msig_analyst, tiga kolom wajib ada, dan GRAND TOTAL jumlah klaim serta total claimed sama dengan satu query referensi yang sudah ditentukan developer.
- - Ia TIDAK membuktikan join type yang benar, grain yang benar, nilai per product_line yang benar, tidak adanya grup duplikat/hilang/ekstra, atau makna SQL secara umum. Untuk M2.3 sama: satu kolom (dijumlah) dibandingkan satu angka referensi.
- CONTOH NYATA (ILLUSTRATIVE SQL, dijalankan read-only 2026-12-13, juga di WORKED_EXAMPLES D.6): SQL yang filter tanggalnya benar tetapi GROUP BY product_code dan memberi alias product_line menghasilkan 12 baris kode produk. Grand total tetap 7.176 klaim dan 1.040.874.385.005 → cek.py M2.2 LULUS. Padahal jawabannya salah grain. Enhanced validation di Streamlit menangkapnya: grup hilang 6, grup ekstra 12, kardinalitas 12 vs 6 → FAIL. Streamlit juga mencatat contoh lain: SQL yang menukar angka antar product_line tetap lulus bila totalnya sama.
- **PESAN:** Lulus cek.py = syarat perlu, bukan bukti cukup. Tetap baca SQL (human review) dan lakukan rekonsiliasi per grup.
- **MISKONSEPSI:** "Checker otomatis = SQL pasti benar." Checker hanya sebaik kriteria yang ditulis developer.
- **TRANSISI:** Bagaimana Streamlit menambah pemeriksaan per grup?
- **DURASI:** 2 menit

### Slide 43 — Streamlit M2 AI-SQL Validation: per-group checks on top
_F. REVIEW — Validate SQL · CORE · 1 menit_

- **TUJUAN:** Menunjukkan enhancement per grup yang menutup celah checker, dan di mana menemukannya.
- **LOKASI:** Streamlit (make app, http://127.0.0.1:8501) → section E. Workshop M1–M8 → halaman "M2 AI-SQL Validation". Tiga tab: ① alur 14 langkah M2.2, ② Wrong vs Correct SQL dari pairs.yaml, ③ Batasan checker & enhanced validation.
- PENJELASAN TABEL (dua SQL ILLUSTRATIVE dari WORKED_EXAMPLES, dijalankan read-only 2026-12-13):
- - Kolom "Wrong date column" = worked example tadi (incident_date_key). Grand total FAIL; grup lengkap 6 vs 6, tetapi per-group reconciliation FAIL karena setiap angka per lini produk salah.
- - Kolom "product_code grain" = contoh pada slide keterbatasan. Grand total PASS (cek.py lulus), tetapi enhanced menemukan 6 grup hilang, 12 grup ekstra, kardinalitas 12 vs 6.
- Enhanced validation = m22_enhanced(): grup duplikat, grup hilang, grup ekstra, kardinalitas, rekonsiliasi count & amount per product_line terhadap expected yang dihitung independen dari business requirement.
- **KONTROL EKSEKUSI:** sama dengan cek.py (msig_analyst, READ ONLY, ROLLBACK) ditambah guard satu statement SELECT/WITH, timeout 15 detik, maksimal 200 baris. Halaman tidak punya input SQL bebas — ia membaca file latihan.
- **JUJUR:** Enhanced validation BUKAN bagian cek.py; status resmi tetap cek.py M2. Query expected per grup hanya terlihat di Trainer Mode, karena hampir sama dengan solusi. Ingat: Trainer Mode/Participant Preview adalah pemisahan tampilan, bukan security boundary.
- **TRANSISI:** Uji pemahaman bagian F.
- **DURASI:** 2 menit

### Slide 44 — Knowledge check: executes ≠ correct
_F. REVIEW — Validate SQL · CORE · 1,5 menit_

- **TUJUAN:** Mengecek pemahaman bagian F (executes ≠ correct, checker dan keterbatasannya).
- **CARA MEMANDU:** Pilih 3 pertanyaan bila waktu sempit (Q1, Q3, Q4). Minta peserta menjawab dengan menunjuk slide kasus atau slide checker yang relevan. Jawaban dan penjelasan: M2_Trainer_Teaching_Guide.md bagian Knowledge check (khusus trainer).
- **TRANSISI:** Setelah SQL terbukti benar, baru kita boleh membuatnya cepat — OPTIMIZE.
- **DURASI:** 3 menit

### Slide 45 — How a database executes SQL
_G. OPTIMIZE — Improve With Evidence · CORE · 0,5 menit_

- **TUJUAN:** Peserta memahami alur eksekusi query sebelum membaca plan.
- **KONSEP UTAMA & PENJELASAN:** Urutan optimasi sesuai panduan: pertama pahami cara database mengeksekusi query. Parser memeriksa sintaks dan membuat pohon query. Planner/optimizer menyusun beberapa kemungkinan rencana dan memilih yang biayanya diperkirakan paling rendah, memakai statistik tabel (jumlah baris, distribusi nilai) yang diperbarui oleh ANALYZE. Executor menjalankan rencana itu dan menghasilkan hasil. Optimasi = memperbaiki efisiensi (waktu, CPU, memori, I/O, data yang dipindai, transfer jaringan, biaya cloud) TANPA mengubah hasil bisnis.
- **ISTILAH & PENEKANAN:** Parser, planner, optimizer, statistics, cost estimate.
- **MISKONSEPSI UMUM:** 'Optimasi = membuat query lebih pendek.' Panjang query tidak menentukan biaya; rencana eksekusi yang menentukan.
- **TRANSISI:** Rencana eksekusi adalah tempat kita melihat pilihan planner.
- **DURASI:** 1 menit

### Slide 46 — Reading a real execution plan
_G. OPTIMIZE — Improve With Evidence · CORE · 1,5 menit_

- **TUJUAN:** Peserta bisa membaca node utama plan.
- **KONSEP UTAMA & PENJELASAN:** EXPLAIN menampilkan rencana perkiraan (cost, estimasi baris) tanpa menjalankan query. EXPLAIN ANALYZE benar-benar menjalankan query lalu menampilkan baris dan waktu aktual — hati-hati pada query mahal dan statement yang mengubah data (bungkus dalam transaksi lalu ROLLBACK). Plan B2 baseline: Aggregate → Gather (2 worker) → Seq Scan claims dengan filter to_char(...); setiap proses membuang 57.167 baris untuk menemukan sekitar 359; waktu 24,08 ms. Index pada submission_date sebenarnya ADA, tetapi tidak bisa dipakai karena kolom dibungkus fungsi. Plan optimized: Index Scan memakai ix_bench_claims_subdate dengan Index Cond range tanggal; 0,088 ms. Bandingkan estimasi vs aktual: 866 vs 1.076 — cukup dekat; selisih besar menandakan statistik usang.
- **VISUAL:** Callout: Node type, Rows Removed by Filter, estimated vs actual rows, execution time.
- **ISTILAH & PENEKANAN:** Seq Scan, Index Scan, Bitmap Heap Scan, Hash Join, Nested Loop, Gather, estimated vs actual rows.
- **MISKONSEPSI UMUM:** 'Seq Scan selalu buruk.' Untuk tabel kecil atau query yang membaca sebagian besar tabel, Seq Scan bisa pilihan terbaik.
- **TRANSISI:** Apa saja yang biasanya membuat plan mahal, dan bagaimana index membantu?
- **DURASI:** 2,5 menit

### Slide 47 — Bottlenecks and how an index helps
_G. OPTIMIZE — Improve With Evidence · CORE · 1 menit_

- **TUJUAN:** Peserta memahami mengapa index membantu dan kapan tidak.
- **KONSEP UTAMA & PENJELASAN:** Tanpa index, database membaca seluruh tabel lalu membuang baris yang tidak cocok. Dengan B-tree index, database menelusuri pohon beberapa level untuk menemukan baris yang dicari. Selektivitas: index paling membantu jika filter mengambil sebagian kecil baris. Composite index paling efisien bila filter mengenai kolom paling kiri. Biaya: index memakan storage, memperlambat INSERT/UPDATE/DELETE karena harus diperbarui, dan perlu dipelihara; index yang jarang dipakai sebaiknya dihapus. Bukti B1: 25 polis dari 172.576 klaim — tanpa index Seq Scan membuang 57.501 baris per proses (5,09 ms), dengan index Bitmap Index Scan (0,025 ms).
- **VISUAL:** Tabel bottleneck: apa yang terjadi, mengapa mahal, cara mengidentifikasi di plan, perbaikan yang mungkin.
- **ISTILAH & PENEKANAN:** Selectivity, sargable, composite index, write overhead.
- **MISKONSEPSI UMUM:** 'Index semua kolom agar cepat.' Index berlebihan memperlambat penulisan dan memboroskan storage.
- **TRANSISI:** Sekarang hasil terukur untuk semua kasus benchmark.
- **DURASI:** 1,5 menit

### Slide 48 — Measured before-and-after results
_G. OPTIMIZE — Improve With Evidence · CORE · 1 menit_

- **TUJUAN:** Peserta melihat optimasi sebagai klaim terukur, bukan asumsi.
- **KONSEP UTAMA & PENJELASAN:** Benchmark dijalankan di database terpisah berisi dataset sintetis besar (172.576 klaim, 227.835 pembayaran), median dari 5 run setelah warm-up, PostgreSQL 16.14 di Mac arm64. Semua kasus diverifikasi setara secara logika (hash hasil sama). B3 penting: rewrite yang menghapus join dan SELECT * ternyata hampir tidak berpengaruh (1,03x) karena planner PostgreSQL sudah memangkas kolom yang tidak dipakai dan menghapus LEFT JOIN yang tidak perlu. Pelajarannya: ukur, jangan berasumsi. B5 cepat karena membaca tabel ringkasan, tetapi ada biaya membangun (32,4 ms) dan risiko data tidak segar.
- **VISUAL:** Grafik memakai skala logaritmik karena rentang 1x sampai 198x. Angka absolut spesifik untuk mesin ini; yang dibandingkan adalah rasio.
- **ISTILAH & PENEKANAN:** Median, warm run, logical equivalence, speed-up.
- **MISKONSEPSI UMUM:** 'Speed-up 197x berarti selalu pakai summary table.' Ada biaya build, storage, dan freshness.
- **TRANSISI:** Bagaimana AI membantu membaca plan, dan bagaimana proses benchmarking yang benar?
- **DURASI:** 1,5 menit

### Slide 49 — AI-assisted plan analysis and evidence-based benchmarking
_G. OPTIMIZE — Improve With Evidence · CORE · 1 menit_

- **TUJUAN:** Peserta tahu cara memakai AI untuk plan analysis tanpa membocorkan data dan cara membuktikan perbaikan.
- **KONSEP UTAMA & PENJELASAN:** Urutan: setelah memahami eksekusi dan plan, minta AI menjelaskan plan, mencari bottleneck, membandingkan estimasi vs aktual, menyarankan pola query atau index, menjelaskan trade-off, dan mengusulkan langkah validasi. Sebelum mengirim plan ke AI eksternal, review dulu: plan bisa berisi nama skema dan nilai filter (misalnya daftar policy_id atau nama nasabah di predikat). Hasil AI adalah hipotesis. Lalu ikuti loop benchmark: baseline, ambil plan, ukur, hipotesis, terapkan, jalankan ulang, cek hasil sama, bandingkan. step06c melakukan ini: setup/teardown index, 1 warm-up + N run, median, hash hasil.
- **ISTILAH & PENEKANAN:** Optimization hypothesis, equivalence check, warm cache.
- **MISKONSEPSI UMUM:** 'Satu kali run sudah cukup.' Cache, beban server, dan parameter bisa membuat satu run menyesatkan.
- **TRANSISI:** Bukti-bukti ini kita rangkum menjadi Optimized SQL Patterns — output resmi M2.
- **DURASI:** 1,5 menit

### Slide 50 — Optimized SQL Patterns (M2 output)
_G. OPTIMIZE — Improve With Evidence · CORE · 1,5 menit_

- **TUJUAN:** Menyampaikan output resmi modul.
- **KONSEP UTAMA & PENJELASAN:** Sepuluh pola, masing-masing punya bukti di proyek. Pola korektness (1, 7, 8, 9, 10) divalidasi oleh pasangan SQL; pola performa (2–6) diukur oleh benchmark. Untuk setiap pola, dokumen M2_Optimized_SQL_Patterns.md menjelaskan masalah, pendekatan awal, pendekatan perbaikan, alasan, dialek, keterbatasan, dan cara validasi. Tidak ada pola yang dijamin selalu lebih cepat: B3 adalah bukti bahwa rewrite bisa tanpa manfaat.
- **VISUAL:** Badge: MEASURED (benchmark), VALIDATED (pair), REFERENCE (konsep).
- **ISTILAH & PENEKANAN:** Pattern, evidence, trade-off.
- **TRANSISI:** Pola ini bergantung pada platform. Bagaimana PostgreSQL, Oracle, dan BigQuery berbeda?
- **DURASI:** 2,5 menit

### Slide 51 — Same question, three dialects
_H. PostgreSQL, Oracle, BigQuery · CORE · 1 menit_

- **TUJUAN:** Peserta sadar dialek harus disebut eksplisit di prompt dan diuji di platform target.
- **KONSEP UTAMA & PENJELASAN:** Fundamental SQL bisa dipindah, tetapi sintaks berbeda. Contoh yang sama di tiga dialek dari folder dialects/: hitung klaim tidak ditolak, total settled, dan payout ratio. PostgreSQL memakai count(*) FILTER, COALESCE, NULLIF. Oracle memakai COUNT(CASE WHEN …), NVL, dan perlu diingat Oracle saat ini memperlakukan string kosong sebagai NULL. BigQuery memakai COUNTIF, IFNULL, SAFE_DIVIDE. Hanya contoh PostgreSQL yang dieksekusi (9/9 PASS). Contoh Oracle dan BigQuery adalah referensi dan belum diuji — jangan diklaim teruji.
- **ISTILAH & PENEKANAN:** Dialect, reference-only.
- **MISKONSEPSI UMUM:** 'SQL itu standar, jadi query bisa dipindah begitu saja.'
- **TRANSISI:** Bukan hanya sintaks — strategi optimasinya juga berbeda.
- **DURASI:** 1,5 menit

### Slide 52 — Why optimization advice differs by platform
_H. PostgreSQL, Oracle, BigQuery · OPTIONAL_REFERENCE · 0,5 menit_

- **TUJUAN:** Peserta tidak menyalin saran optimasi lintas platform tanpa berpikir.
- **KONSEP UTAMA & PENJELASAN:** PostgreSQL dan Oracle adalah RDBMS dengan index dan plan yang bisa dibaca (EXPLAIN di PostgreSQL; EXPLAIN PLAN dan DBMS_XPLAN di Oracle). BigQuery adalah data warehouse cloud berbasis kolom dan pemrosesan terdistribusi; biaya dan performa sangat dipengaruhi data yang dipindai. Dokumentasi BigQuery: pilih kolom yang dibutuhkan saja, LIMIT pada SELECT * tidak mengurangi data yang dibaca, partisi dan clustering membuat blok yang tidak relevan tidak dipindai.
- **MISKONSEPSI UMUM:** 'Tambah index di BigQuery.' BigQuery tidak dioptimasi dengan cara yang sama; pakai partisi, clustering, dan proyeksi kolom.
- **TRANSISI:** Sekarang gabungkan semuanya dalam satu workflow.
- **DURASI:** 0,5 menit (opsional)

### Slide 53 — The complete AI-assisted SQL engineering workflow
_I. Integrated Case Study · CORE · 0,5 menit_

- **TUJUAN:** Merangkum seluruh alur dalam satu gambar.
- **KONSEP UTAMA & PENJELASAN:** Tunjukkan tujuh tahap dari kiri ke kanan dan pelaku setiap tahap. Understand: manusia menyusun spesifikasi. Protect: kontrol keamanan (role metadata-only, sanitasi, workspace terisolasi). Write: AI-assisted. Review: manusia + AI + checklist. Validate: eksekusi database dengan role read-only dan validasi deterministik (reference query, test). Optimize: database mengeksekusi plan, AI membantu hipotesis, benchmark membuktikan. Deliver: SQL tervalidasi menjadi transformasi atau pola.
- **TRANSISI:** Sekarang kita praktikkan di lab.
- **DURASI:** 1,5 menit

### Slide 54 — Demo 1 — Safe metadata extraction (step06)
_J. Practical Bridge · CORE · 4 menit_

- **TUJUAN DEMO:** Membuktikan secara langsung bahwa metadata untuk AI tidak berisi baris data dan bahwa database menolak akses baris untuk role ekstraksi.
- **PERSIAPAN:** M1 selesai (warehouse terisi), terminal VS Code di root repo, venv aktif. step06 hanya membaca katalog (transaksi di-rollback) tetapi MENULIS file JSON/MD ke outputs/internal, ai_workspace/approved_metadata dan evidence 05_sql — aman untuk diulang.
- **LANGKAH:** ikuti 7 langkah di slide. Saat Step 4, tunjuk tiga baris: row_access_check (DENIED dua kali), raw_records_exported 0, post_export_leak_check CLEAN. Saat Step 6, buka database_schema.md dan cari "full_name" di bagian warehouse.dim_customer — tidak ada.
- **YANG BISA SALAH:** role "msig_metadata_preparer" does not exist → step02 belum dijalankan (ulangi M1.1). "status": "FAIL" → role ternyata bisa membaca baris; hentikan dan jangan kirim metadata ke AI.
- **PERTANYAAN KE PESERTA:** "Apa yang akan Anda tunjukkan ke tim compliance sebagai bukti?"
- **DURASI:** 4 menit

### Slide 55 — Demo 2 — From prompt to verified AI SQL (Lab M2.2)
_J. Practical Bridge · CORE · 8 menit_

- **TUJUAN DEMO:** Menjalankan alur WRITE → VALIDATE seperti yang akan dikerjakan peserta di M2.2.
- **CATATAN PENTING:** 
- - buat_prompt.py tidak memanggil AI dan tidak membuka koneksi database; ia menimpa latihan/m2_prompt_siap_tempel.md. Jangan edit file prompt itu manual.
- - Hanya isi file prompt yang dikirim ke AI. Jangan menempelkan isi .env, password, atau hasil query (raw records).
- - Perintah lengkap Step 4: python 17_Praktikum/jalankan_sql.py 17_Praktikum/M2_AI_Assisted_SQL/latihan/m2_sql_dari_ai.sql --tampil
- - jalankan_sql.py (Step 4) berjalan sebagai user .env (pemilik DB) lalu COMMIT. Karena itu file latihan hanya boleh SELECT, dan permission denied baru terlihat di cek.py (Step 5) yang memakai msig_analyst READ ONLY.
- - Jangan pernah membuka atau menampilkan SQL di folder kunci/ saat demo; bila AI menghasilkan SQL yang gagal, gunakan baris "↳ petunjuk" dan minta AI memperbaikinya — catat apa yang diperbaiki.
- INTERPRETASI (Step 6): LULUS berarti kolom dan grand total cocok. Tetap baca SQL-nya: kolom tanggal mana yang difilter, jenis join, satu baris per product_line? Lanjutkan ke Demo 3 untuk cek per grup.
- **PERTANYAAN KE PESERTA:** "SQL Anda berbeda dengan teman, keduanya lulus. Mana yang benar?"
- **DURASI:** 5 menit

### Slide 56 — Demo 3 — Streamlit M2 AI-SQL Validation (per-group check)
_J. Practical Bridge · CORE · 3 menit_

- **TUJUAN DEMO:** Memperlihatkan bahwa satu SQL bisa lulus grand total tetapi gagal per grup, memakai halaman Streamlit yang sama dengan yang dipakai peserta.
- **PERSIAPAN:** make app (Streamlit di 127.0.0.1:8501). Halaman membaca file latihan/m2_sql_dari_ai.sql; tidak ada kotak input SQL bebas. Tombol hanya MEMBACA; refresh halaman tidak menjalankan ulang.
- **LANGKAH:** ikuti slide. Di tab ① tunjuk langkah 5 (selisih internal → approved) agar peserta melihat kolom yang dibuang. Di tab ③, setelah enhanced validation, baca tabel pemeriksaan: duplikat, hilang, ekstra, kardinalitas, per-group.
- **TIPS TRAINER:** Untuk menunjukkan kasus "lulus cek.py tetapi salah grain", pakai contoh product_code dari WORKED_EXAMPLES D.6 di laptop trainer — jangan memakai SQL kunci di layar peserta. Sumber "kunci/ (trainer)" di halaman ini hanya muncul di Trainer Mode dan bukan untuk diproyeksikan saat peserta masih mengerjakan.
- **JUJUR:** Status resmi tetap cek.py M2. Enhanced validation adalah fitur tambahan.
- **DURASI:** 4 menit

### Slide 57 — M2 hands-on: what you will run and verify
_J. Practical Bridge · CORE · 5 menit_

- **TUJUAN:** Peserta tahu apa yang dijalankan sendiri di slot praktik dan bagaimana memverifikasinya.
- **KONSEP UTAMA & PENJELASAN:** LAB.md M2 dirancang ±90 menit (M2.1 15, M2.2 25, M2.3 30, M2.4 20), sedangkan slot praktik di sesi ini 20 menit. Rekomendasi: trainer sudah mendemokan M2.1 dan alur M2.2 (Demo 1–3); peserta mengerjakan M2.2 (prompt aman → SQL dari AI → cek.py) dan satu perbaikan M2.3 (misalnya fan-out). M2.4 (optimasi non-sargable dengan EXPLAIN ANALYZE) didemokan trainer atau dijadikan pekerjaan lanjutan. Target akhir cek.py M2: 9 lulus, 0 gagal.
- **ATURAN:** Asisten AI bebas (Claude, ChatGPT, Copilot, Gemini), tetapi hanya isi m2_prompt_siap_tempel.md yang boleh ditempel. Hasil SELECT * adalah raw records — jangan ditempel ke AI publik. step06b menjalankan 7 pasangan SQL contoh (bukan SQL Anda); cek.py memeriksa SQL Anda.
- **KONTEKS EKSEKUSI:** semua perintah di slide dijalankan di TERMINAL VS Code dari root repo dengan venv aktif; file .sql diedit di VS CODE; pemeriksaan per grup tersedia di STREAMLIT UI (M2 AI-SQL Validation).
- **BILA PESERTA BUNTU:** ikuti Hint 1–3 di LAB.md dan baris "↳ petunjuk" dari cek.py. Solusi referensi hanya ditunjukkan trainer setelah Hint 3, tidak diproyeksikan ke seluruh kelas.
- **TRANSISI:** Ringkasan dan jembatan ke M3.
- **DURASI:** 20 menit

### Slide 58 — Summary, knowledge check and bridge to M3
_K. Summary · CORE · 2,5 menit_

- **TUJUAN:** Merangkum WRITE · REVIEW · OPTIMIZE dan menguji pemahaman inti.
- **CARA MEMBAWAKAN:** Ulangi tiga kemampuan dan empat prinsip (Correct, Efficient, Secure, Reliable). Ajukan Q1–Q5 ke kelas; minta jawaban yang merujuk ke slide atau bukti tertentu (mis. pipeline metadata, Case 2, slide keterbatasan cek.py, benchmark B3). Jawaban dan penjelasan lengkap ada di M2_Trainer_Teaching_Guide.md bagian Knowledge check (khusus trainer) — speaker notes ini ikut dibagikan ke peserta, jadi jawaban tidak ditulis di sini.
- **OUTPUT RESMI:** Optimized SQL Patterns (M2_Optimized_SQL_Patterns.md).
- JEMBATAN KE M3: SQL yang benar dan efisien tetap bisa membaca data yang hilang, duplikat, tidak valid, atau tidak biasa. M3 membahas data quality gate dan anomaly detection agar datanya sendiri bisa dipercaya.
- **DURASI:** 4 menit

### Slide 59 — References
_References · OPTIONAL_REFERENCE · 0 menit_

- **TUJUAN:** Sumber yang bisa diverifikasi.
- **KONSEP UTAMA & PENJELASAN:** Semua referensi eksternal diperiksa 3 Desember 2026. Tidak perlu dibacakan.
- **TRANSISI:** —
- **DURASI:** 0 menit

---

## 9. Kunci knowledge check (KHUSUS TRAINER — jangan dibagikan)

### Knowledge check 1 — slide 22 (konteks aman dan eksekusi terbatas)

1. **Mengapa bukti DENIED harus dari database?** Kode Python bisa salah, diubah, atau dilewati (client lain, psql). Privilege yang ditegakkan PostgreSQL berlaku untuk semua client. step06 benar-benar mencoba SELECT ke `source.customers` dan `warehouse.fact_claim` sebagai `msig_metadata_preparer`, lalu database menolak (`row_access_check` DENIED ×2 di `metadata_extraction_report.json`).
2. **Mengapa komentar dan 4 kolom dim_customer tetap dibuang?** Komentar bisa memuat info internal atau bisnis (11 dihapus). Nama kolom identitas (full_name, email, phone_number, customer_code) mengundang AI memilih PII dan mengungkap apa yang disimpan. Prinsip minimisasi: AI tidak membutuhkannya untuk tugas analitik; jalur yang benar adalah `v_customer_masked`.
3. **Salinan mana yang boleh masuk ai_workspace?** Hanya salinan approved (`ai_workspace/approved_metadata/`). Salinan internal tetap di lingkungan internal untuk referensi engineer, audit, dan pembanding sanitasi; tidak pernah dikirim ke AI.
4. **"Aman dan benar" — bagian mana yang salah?** "Benar". Kontrol eksekusi (READ ONLY, role, timeout, ROLLBACK) mencegah penulisan dan membatasi akses, tetapi tidak memeriksa logika bisnis. Contoh slide 26: 6 baris rapi, tanpa error, tetapi kolom tanggal salah → grand total FAIL.
5. **Mengapa READ ONLY tidak mencegah kebocoran privasi?** READ ONLY mencegah perubahan, bukan pembacaan. Data apa pun yang boleh dibaca role bisa dikembalikan, ditampilkan, lalu ditempel ke AI. Privasi butuh GRANT level kolom, masked view, minimisasi, dan disiplin tidak menempel hasil query.

### Knowledge check 2 — slide 44 (executes ≠ correct)

1. **Dua cek independen:** (a) rekonsiliasi grand total dengan query referensi independen (cek.py M2); (b) rekonsiliasi per grup + kardinalitas (jumlah baris = jumlah grup yang diharapkan, tanpa grup duplikat, hilang, atau berlebih) — Streamlit enhanced validation. Tambahan yang baik: baca SQL (kolom tanggal, tipe join, grain) dan known-answer test kecil.
2. **Kasus 1 dengan INNER JOIN:** polis P4 tanpa klaim hilang → penyebut 3, bukan 4 → rata-rata naik (4 ÷ 3 ≈ 1,33, bukan 1,0). Di proyek (pair 01) penyebut polis turun 4,151 → 3,139 (−24,38%).
3. **Mengapa DISTINCT bukan perbaikan fan-out:** baris hasil fan-out biasanya tidak identik (nilai pembayaran berbeda), jadi DISTINCT tidak menghapusnya. Kalau dipakai pada measure, DISTINCT malah membuang nominal sah yang kebetulan sama (pair 06, −7,76%). Perbaikan: agregasi tiap fact ke grain bersama dulu, lalu join 1 : 1.
4. **SQL salah yang tetap LULUS:** `GROUP BY product_code` dialiaskan sebagai `product_line` → 12 baris, tetapi grand total 7,176 / 1,040,874,385,005 sama → cek.py LULUS. Ditangkap oleh enhanced validation (kardinalitas 12 vs 6, 6 grup hilang, 12 grup berlebih) atau review SQL. Contoh lain: distribusi antar grup salah dengan total tetap sama.
5. **Mengapa query referensi, bukan teks "SQL benar":** banyak formulasi SQL yang benar; perbandingan teks menolak alternatif yang sah dan tidak menguji hasil bisnis. Perbandingan hasil menguji jawaban. Referensi yang ditulis independen tidak berbagi bug yang sama. Catatan: referensi pun harus di-review.

### Knowledge check — slide 58 (ringkasan)

1. **Mengapa AI butuh metadata?** AI hanya tahu skema dari konteks. Tanpa metadata, AI menebak nama tabel/kolom, relasi, dan grain (halusinasi). Metadata approved memberi nama, tipe, key, relasi, grain, dan aturan pemakaian.
2. **Apakah read-only menghapus risiko privasi?** Tidak. Read-only mencegah perubahan, bukan pengungkapan; prompt dan hasil yang ditempel dikirim ke layanan model. Perlu least privilege, masked view, dan minimisasi.
3. **Mengapa SQL valid bisa salah secara bisnis?** Database hanya memeriksa sintaks dan privilege. Salah join, grain, NULL, atau filter tanggal tetap menghasilkan angka yang tampak wajar (pair 01–06).
4. **Bagaimana join one-to-many menggelembungkan klaim?** Tiap baris klaim diulang sebanyak baris pasangan di sisi "banyak" (mis. pembayaran per polis), sehingga sum(claimed) menghitung klaim berkali-kali (pair 02: +552,79%). Perbaikan: pre-agregasi.
5. **Apa yang diverifikasi sebelum disebut "optimized"?** Hasil identik dengan baseline (equivalence / hash), plan berubah sesuai hipotesis (EXPLAIN ANALYZE), peningkatan terukur pada beberapa warm run dengan data representatif, dan trade-off dipahami (biaya tulis index). B3 menunjukkan rewrite bisa tanpa gain (1,03×).
