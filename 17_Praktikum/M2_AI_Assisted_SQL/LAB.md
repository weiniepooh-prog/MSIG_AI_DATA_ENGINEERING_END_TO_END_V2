# M2 — AI-Assisted SQL Engineering
[← Panduan utama](../README.md) · [← Modul sebelumnya](../M1_Fundamentals/LAB.md) · [Modul berikutnya →](../M3_Data_Quality_Anomaly/LAB.md)

> **Estimasi waktu:** ±90 menit · **Tingkat kesulitan:** Menengah · **Prerequisite:** M1 selesai (warehouse terisi), asisten AI siap ([Persiapan Langkah 6](../00_Persiapan/PERSIAPAN.md)) · **Hasil akhir:** *Optimized SQL patterns*: 1 SQL dari AI yang lolos verifikasi independen, 3 SQL yang diperbaiki, 1 SQL hasil optimasi dengan bukti rencana eksekusi

## 1. Gambaran Umum

Analis ingin memakai AI untuk menulis SQL ke warehouse klaim. Risikonya dua: data pribadi bocor ke layanan AI, dan
SQL dari AI terlihat benar padahal angkanya salah. Di modul ini Anda menjalankan alur kerja yang aman: AI hanya
melihat **struktur** database (bukan isi data), SQL dari AI diperlakukan sebagai draf, lalu dijalankan dengan role
read-only dan dicocokkan dengan perhitungan independen.

> **Catatan:** tidak ada skrip Python di proyek ini yang memanggil AI. Bagian AI dikerjakan **Anda sendiri**:
> menyalin prompt ke AI chat (claude.ai paket gratis cukup) atau memakai Claude Code di folder
> `05_AI_Assisted_SQL/ai_workspace`.

## 2. Tujuan Pembelajaran

1. Menjelaskan cara metadata yang aman untuk AI diekstrak dan mengapa role khusus yang dipakai.
2. Memperlakukan SQL dari AI sebagai draf: menjalankannya dengan role terbatas dan mencocokkan dengan referensi.
3. Mengenali kesalahan SQL yang "terlihat benar": fan-out, NULL, zona waktu.
4. Membuktikan optimasi dengan rencana eksekusi (`EXPLAIN ANALYZE`), bukan perasaan.

## 3. Konsep Dasar

**Metadata extraction.** `step06_extract_metadata.py` membaca katalog database dengan SQLAlchemy Inspector (API
untuk membaca tabel, kolom, tipe, PK/FK, index dari `pg_catalog`). Ia berjalan sebagai role
`msig_metadata_preparer` yang hanya punya `USAGE` pada schema `source` dan `warehouse`, tanpa `SELECT` pada tabel.
Skrip juga membuktikan bahwa membaca baris **ditolak database** (`row_access_check: DENIED`), bukan sekadar oleh
kode. Hasilnya dua salinan:

| Salinan | Lokasi | Isi |
|---|---|---|
| Internal (lengkap) | `05_AI_Assisted_SQL/outputs/internal/` | semua kolom + komentar; tidak untuk AI |
| Approved | `05_AI_Assisted_SQL/ai_workspace/approved_metadata/` | tabel allowlist, tanpa komentar/host/nama DB, kolom identitas `dim_customer` dibuang, lalu dipindai kebocoran |

**Profile untuk AI.** `step07b_profile_for_ai.py` membuat ringkasan statistik (null rate, kardinalitas, domain
nilai) agar AI paham bentuk data. Nilai yang jarang muncul (count < 10) digabung menjadi `__SUPPRESSED__`, kolom
pribadi hanya mendapat null rate. Hasil approved: `ai_workspace/approved_metadata/data_profile_ai_approved.json`.

**Sample data internal.** `step07_sample_data.py` mengambil sampel baris ter-masking untuk engineer yang ingin
mengecek SQL secara **internal**. Sampel ditulis ke `outputs/internal/samples/` dan **tidak pernah** masuk
`ai_workspace` atau dikirim ke AI. Tidak wajib dijalankan di lab ini.

**ai_workspace.** Folder `05_AI_Assisted_SQL/ai_workspace` hanya berisi metadata approved dan tempat draf SQL
(`generated_sql/`). File `.claude/settings.json` di sana (deny baca `.env`, `outputs/`, data sintetis; deny
`psql`/`python`/`curl`) **hanya berlaku bila Claude Code dibuka dengan folder itu sebagai working folder**. Folder
kerja saja **bukan** security sandbox. Pengaman sebenarnya:

1. yang dikirim ke AI hanya metadata tanpa baris data;
2. tidak ada credential di folder itu, dan AI tidak punya koneksi database;
3. GRANT database: SQL dijalankan sebagai `msig_analyst`, yang hanya bisa `SELECT` tabel `warehouse` tertentu,
   **kolom non-PII** `dim_customer` (column-level grant), dan view ter-masking — tanpa akses schema `source`;
4. human review + verifikasi otomatis `cek.py M2` sebelum SQL dipercaya.

**Dua jenis SQL di modul ini — jangan tertukar:**

| | SQL contoh tetap (predefined) | SQL buatan AI |
|---|---|---|
| Sumber | `05_AI_Assisted_SQL/sql/wrong_vs_correct/` (7 pasangan salah vs benar, `pairs.yaml`) | jawaban asisten AI Anda |
| Diperiksa oleh | `step06b_validate_sql_pairs.py` (M2.3, observasi) | `python 17_Praktikum/cek.py M2` (M2.2) |
| Tujuan | menunjukkan pola kesalahan klasik dengan angka | membuktikan SQL **Anda** benar sebelum dipakai |

`step06b` tidak pernah memeriksa SQL dari AI.

## 4. Posisi dalam End-to-End Pipeline

```mermaid
flowchart LR
    W[(warehouse<br/>hasil M1)] --> X[step06 metadata<br/>role msig_metadata_preparer]
    X --> A[ai_workspace<br/>approved_metadata]
    A --> P[buat_prompt.py]
    P --> AI[Asisten AI<br/>tanpa akses DB]
    AI --> F[latihan .sql<br/>review manusia]
    F --> C[cek.py M2<br/>msig_analyst READ ONLY]
    C --> W
    classDef m2 fill:#dbeafe,stroke:#1d4ed8;
    class X,A,P,AI,F,C m2;
```

## 5. Prerequisite

- [ ] M1 selesai: `python 17_Praktikum/cek.py M1` lulus "Full load SUCCESS".
- [ ] Proyek terbuka di VS Code (File → Open Folder → root proyek), terminal VS Code (Terminal → New Terminal)
      berada di root proyek, venv aktif.
- [ ] Salah satu asisten AI siap (Persiapan Langkah 6).

```bash
python 17_Praktikum/cek.py M1
```

**Cara kerja SQL di lab ini** (berlaku untuk M2.2–M2.4):

1. Buka file `.sql` di `17_Praktikum/M2_AI_Assisted_SQL/latihan/` di VS Code, edit, simpan (`Cmd/Ctrl+S`).
2. Lihat hasilnya dari root proyek:
   ```bash
   python 17_Praktikum/jalankan_sql.py 17_Praktikum/M2_AI_Assisted_SQL/latihan/<nama_file>.sql --tampil
   ```
3. Validasi:
   ```bash
   python 17_Praktikum/cek.py M2
   ```

> **Perhatian:** `jalankan_sql.py` menjalankan file sebagai user `.env` (pemilik database) lalu COMMIT. Isi file
> latihan M2 hanya boleh `SELECT` (plus `SET LOCAL` yang sudah ada). Karena user `.env` punya hak penuh,
> `permission denied` baru terlihat di `cek.py M2`, yang menjalankan SQL sebagai `msig_analyst` (atau
> `msig_source_reader` untuk M2.4) dalam transaksi READ ONLY.

## 6. Daftar File yang Digunakan

| File | Fungsi | Tindakan peserta |
|---|---|---|
| [step06_extract_metadata.py](../../05_AI_Assisted_SQL/step06_extract_metadata.py) | Ekstrak metadata aman | RUN |
| [step07b_profile_for_ai.py](../../05_AI_Assisted_SQL/step07b_profile_for_ai.py) | Profil statistik tersanitasi | RUN (opsional) |
| [step07_sample_data.py](../../05_AI_Assisted_SQL/step07_sample_data.py) | Sampel internal ter-masking | REFERENCE |
| [ai_workspace/](../../05_AI_Assisted_SQL/ai_workspace/README.md) | Folder metadata approved untuk AI | READ |
| [07_roles_and_grants.sql](../../03_Database_Setup/sql/07_roles_and_grants.sql) | GRANT `msig_analyst`, `msig_metadata_preparer` | REFERENCE, DO NOT EDIT |
| [buat_prompt.py](buat_prompt.py) | Susun prompt aman | RUN |
| `latihan/m2_prompt_siap_tempel.md` | Prompt hasil `buat_prompt.py` (di-generate, jangan diedit) | READ |
| [latihan/m2_sql_dari_ai.sql](latihan/m2_sql_dari_ai.sql) | Latihan M2.2 | EDIT |
| [step06b_validate_sql_pairs.py](../../05_AI_Assisted_SQL/step06b_validate_sql_pairs.py) | Validasi 7 pasangan SQL contoh | RUN, OBSERVE |
| [latihan/m2_perbaiki_02_fanout.sql](latihan/m2_perbaiki_02_fanout.sql), [03_null](latihan/m2_perbaiki_03_null.sql), [05_tanggal](latihan/m2_perbaiki_05_tanggal.sql) | Latihan M2.3 | EDIT |
| [latihan/m2_optimasi.sql](latihan/m2_optimasi.sql) | Latihan M2.4 | EDIT |
| [jalankan_sql.py](../jalankan_sql.py) | Jalankan satu file `.sql` | RUN, DO NOT EDIT |
| [cek.py](../cek.py) | Pemeriksa otomatis | VALIDATE, DO NOT EDIT |

## 7. Urutan Latihan

| Exercise ID | Judul | Aktivitas | Estimasi |
|---|---|---|---|
| M2.1 | Metadata aman untuk AI | RUN, OBSERVE | 15 menit |
| M2.2 | SQL dari AI + verifikasi independen | EDIT, VALIDATE | 25 menit |
| M2.3 | Perbaiki 3 SQL yang salah | OBSERVE, EDIT, VALIDATE | 30 menit |
| M2.4 | Optimasi dengan bukti | EDIT, VALIDATE | 20 menit |


---

### M2.1 — Metadata aman untuk AI

#### A. Tujuan
Menghasilkan metadata approved di `ai_workspace` dan memahami mengapa AI tidak pernah melihat baris data.

#### B. Business Scenario
Tim compliance hanya mengizinkan AI publik bila tidak ada data nasabah yang keluar. Anda harus bisa menunjukkan
bukti teknisnya, bukan sekadar janji.

#### C. Informasi Pengerjaan

| Item | Nilai |
|---|---|
| Estimasi waktu | 15 menit |
| Jenis aktivitas | RUN, OBSERVE |
| Working directory | root proyek |
| File yang dibuka | `ai_workspace/approved_metadata/database_schema.md` |
| File yang diedit | — |
| File yang dijalankan | `step06_extract_metadata.py`, opsional `step07b_profile_for_ai.py` |
| Database impact | Read-only (katalog / transaksi READ ONLY); menulis file JSON/MD |
| Required service | PostgreSQL |
| Expected result | `"status": "PASS"`, `"raw_records_exported": 0`, `"post_export_leak_check": "CLEAN"` |

#### D. Kondisi Awal
M1 selesai.

#### E. Langkah Pengerjaan

##### Langkah 1 — Buka file
Tidak ada file yang diedit. Buka docstring `step06_extract_metadata.py` dan bagian "7) metadata preparer" di
`07_roles_and_grants.sql`.

##### Langkah 2 — Pahami code yang tersedia
`extract()` menjalankan `SET LOCAL ROLE msig_metadata_preparer`, mencoba `SELECT` ke `source.customers` dan
`warehouse.fact_claim` (harus DENIED), lalu memakai `inspect(conn)` untuk membaca struktur. Transaksi di-rollback.
`sanitize()` menyusun salinan approved; `leak_check()` memindai pola email/NIK/secret.

##### Langkah 3 — Lengkapi latihan
Tidak ada kode yang dilengkapi.

##### Langkah 4 — Jalankan program

```bash
python 05_AI_Assisted_SQL/step06_extract_metadata.py
```

Opsional, profil statistik tersanitasi (membaca `source` read-only sebagai `msig_source_reader`):

```bash
python 05_AI_Assisted_SQL/step07b_profile_for_ai.py
```

##### Langkah 5 — Amati hasil

> **Expected output:** `step06` (cuplikan):

```text
"status": "PASS",
"role_used": "msig_metadata_preparer",
"row_access_check": {"source.customers": "DENIED", "warehouse.fact_claim": "DENIED"},
"objects_extracted": 24, "columns_extracted": 299, "relationships": 28,
"restricted_columns_removed_from_approved": ["warehouse.dim_customer.customer_code", "...full_name", "...email", "...phone_number"],
"raw_records_exported": 0,
"post_export_leak_check": "CLEAN"
```

##### Langkah 6 — Interpretasikan hasil
Buka `05_AI_Assisted_SQL/ai_workspace/approved_metadata/database_schema.md`. Isinya nama tabel, kolom, tipe,
PK/FK, dan label klasifikasi, tanpa satu pun nilai data. Kolom `source` yang sensitif tetap tercantum namanya
dengan `ai_may_select: false` di versi JSON; nama kolom bukan data, dan `msig_analyst` memang tidak bisa membacanya.

##### Langkah 7 — Validasi hasil

```bash
python 17_Praktikum/cek.py M2
```

PASS: "Metadata aman untuk AI sudah diekstrak" dan "Metadata untuk AI tidak memuat email/NIK — 0 temuan". Baris
latihan masih FAIL — itu benar.

##### Langkah 8 — Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| `role "msig_metadata_preparer" does not exist` | `step02` belum dijalankan | `cek.py M1` | ulangi M1.1 |
| `"status": "FAIL"` | role ternyata bisa membaca baris | lihat `row_access_check` | laporkan ke trainer; jangan kirim metadata ke AI |

##### Langkah 9 — Pertanyaan Pemahaman
1. Mengapa bukti "akses baris DENIED" harus datang dari database, bukan dari kode Python?
2. Apa beda salinan internal dan approved?

##### Langkah 10 — Completion Checklist
- [ ] `step06` PASS, leak check CLEAN.
- [ ] Anda sudah membuka `database_schema.md` dan memastikan tidak ada nilai data.

##### Langkah 11 — Lanjutkan ke Exercise Berikutnya
Lanjut ke M2.2.

---

### M2.2 — SQL dari AI + verifikasi independen

#### A. Tujuan
Meminta AI menulis SQL hanya dari metadata approved, lalu membuktikan hasilnya cocok dengan perhitungan independen.

#### B. Business Scenario
Kepala unit produk bertanya: "Untuk klaim yang diajukan tahun 2026, berapa jumlah klaim dan total nilai klaim per
lini produk?" Anda memakai AI agar cepat, tetapi angka yang dilaporkan harus terbukti benar.

#### C. Informasi Pengerjaan

| Item | Nilai |
|---|---|
| Estimasi waktu | 25 menit |
| Jenis aktivitas | EDIT, VALIDATE |
| Working directory | root proyek |
| File yang dibuka | `latihan/m2_prompt_siap_tempel.md`, `latihan/m2_sql_dari_ai.sql` |
| File yang diedit | `latihan/m2_sql_dari_ai.sql` |
| File yang dijalankan | `buat_prompt.py`, `jalankan_sql.py`, `cek.py M2` |
| Database impact | Read-only (SELECT) |
| Required service | PostgreSQL, asisten AI |
| Expected result | 2 pemeriksaan "Latihan M2.2" PASS |

#### D. Kondisi Awal
M2.1 selesai. `m2_sql_dari_ai.sql` masih berisi `SELECT 1;`.

#### E. Langkah Pengerjaan

##### Langkah 1 — Buka file
Susun prompt (skrip ini tidak memanggil AI dan tidak membuka koneksi database; ia menimpa file prompt):

```bash
python 17_Praktikum/M2_AI_Assisted_SQL/buat_prompt.py
```

> **Expected output:** (jumlah karakter bisa sedikit berbeda)

```text
✅ Prompt ditulis: 17_Praktikum/M2_AI_Assisted_SQL/latihan/m2_prompt_siap_tempel.md (4,966 karakter, 3 tabel)
   Pemeriksaan kebocoran (email/NIK/API key): BERSIH
```

Buka `latihan/m2_prompt_siap_tempel.md` dan [latihan/m2_sql_dari_ai.sql](latihan/m2_sql_dari_ai.sql).

##### Langkah 2 — Pahami code yang tersedia
Prompt berisi aturan dialek/privasi/grain (`05_AI_Assisted_SQL/prompts/_common_context.md`), pertanyaan bisnis,
dan metadata **hanya** untuk `fact_claim`, `dim_product`, `dim_date` (data minimization).

##### Langkah 3 — Lengkapi latihan
TODO `M2.2-01` di `m2_sql_dari_ai.sql`.

- **Opsi A (claude.ai / AI chat lain):** salin seluruh isi `m2_prompt_siap_tempel.md` ke chat, lalu salin SQL
  jawabannya ke `m2_sql_dari_ai.sql` menggantikan `SELECT 1;`. Hapus blok TODO, simpan.
- **Opsi B (Claude Code):** buka `05_AI_Assisted_SQL/ai_workspace` sebagai folder di window VS Code baru, minta
  Claude menulis SQL ke `generated_sql/` berdasarkan `approved_metadata/` dan pertanyaan bisnis di atas. Salin
  SQL itu secara manual ke `m2_sql_dari_ai.sql` (Claude Code di folder itu tidak bisa menulis ke luar).
- Jangan menempel isi `.env`, password, atau hasil query ke AI. Satu statement `SELECT` saja.

<details><summary>Hint 1</summary>

Kolom output wajib persis `product_line`, `claim_count`, `total_claimed`. Bila AI memakai nama lain, minta AI
memperbaiki aliasnya.
</details>

<details><summary>Hint 2</summary>

"Diajukan tahun 2026" = `submission_date_key`, bukan `incident_date_key`. Key tanggal bertipe INTEGER `YYYYMMDD`.
</details>

<details><summary>Hint 3</summary>

Bila `cek.py` FAIL, salin baris yang gagal beserta `↳ petunjuk` ke AI dan minta perbaikan. Catat apa yang AI perbaiki —
itu bahan diskusi.
</details>

Jika masih buntu setelah Hint 3, minta trainer menunjukkan solusi referensi.

##### Langkah 4 — Jalankan program
Lihat hasil SQL Anda (hanya SELECT, tidak mengubah data):

```bash
python 17_Praktikum/jalankan_sql.py 17_Praktikum/M2_AI_Assisted_SQL/latihan/m2_sql_dari_ai.sql --tampil
```

##### Langkah 5 — Amati hasil

> **Expected output:** contoh — angka Anda akan berbeda:

```text
product_line | claim_count | total_claimed
ACCIDENT | 883 | 66795897000.00
CRITICAL_ILLNESS | 521 | 308132991000.00
...
✅ selesai (COMMIT)
```

##### Langkah 6 — Interpretasikan hasil
Satu baris per lini produk. Bandingkan SQL Anda dengan teman: AI bisa memilih `JOIN` atau `LEFT JOIN`, join
`dim_date` atau filter key langsung. Keduanya bisa sama-sama benar; yang menentukan adalah verifikasi.

##### Langkah 7 — Validasi hasil

```bash
python 17_Praktikum/cek.py M2
```

> **Expected output:** contoh — angka Anda akan berbeda:

```text
✅ Latihan M2.2: kolom output sesuai — kolom: ['claim_count', 'product_line', 'total_claimed']
✅ Latihan M2.2: total cocok dengan perhitungan independen — AI: 7,176 klaim / 1,040,874,385,005 · referensi: 7,176 / 1,040,874,385,005
```

Pemeriksa menjalankan SQL Anda sebagai `msig_analyst` (READ ONLY) dan membandingkan total dengan query referensi
langsung ke `fact_claim`. FAIL "kolom output" → perbaiki alias. FAIL "total cocok" → periksa filter tahun dan grain.
FAIL "bisa dijalankan sebagai msig_analyst" → AI memakai tabel/kolom yang tidak di-GRANT.

##### Langkah 8 — Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| `permission denied for table ...` | AI memakai schema `source` atau kolom PII | baca FROM/SELECT | minta AI memakai `warehouse` dan kolom non-PII |
| `Metadata belum ada` dari `buat_prompt.py` | M2.1 belum dijalankan | `ls 05_AI_Assisted_SQL/ai_workspace/approved_metadata` | jalankan M2.1 |
| `jalankan_sql.py` lancar tetapi `cek.py` permission denied | `jalankan_sql.py` memakai user `.env` (hak penuh) | lihat pesan `cek.py` | ikuti pesan `cek.py`; itu yang berlaku |
| error sintaks di awal file | SQL ditempel bersama teks penjelasan AI | lihat file | sisakan SQL saja |

##### Langkah 9 — Pertanyaan Pemahaman
1. Data apa yang boleh dan tidak boleh Anda tempel ke AI publik? Bagaimana bila yang ditempel hasil `SELECT *`?
2. Mengapa verifikasi memakai query referensi independen, bukan membaca SQL-nya saja?

##### Langkah 10 — Completion Checklist
- [ ] Prompt dibuat dengan `buat_prompt.py`, hanya isi file itu yang dikirim ke AI.
- [ ] 2 pemeriksaan "Latihan M2.2" PASS.

##### Langkah 11 — Lanjutkan ke Exercise Berikutnya
Lanjut ke M2.3.

---

### M2.3 — Perbaiki 3 SQL yang salah

#### A. Tujuan
Melihat 7 pola kesalahan SQL klasik dengan angka nyata, lalu memperbaiki 3 di antaranya: fan-out, NULL, zona waktu.

#### B. Business Scenario
Laporan bulanan total klaim vs premi tiba-tiba naik lima kali lipat, tanpa error. Anda diminta menemukan
penyebabnya dan memperbaiki query lain yang punya pola serupa.

#### C. Informasi Pengerjaan

| Item | Nilai |
|---|---|
| Estimasi waktu | 30 menit |
| Jenis aktivitas | OBSERVE, EDIT, VALIDATE |
| Working directory | root proyek |
| File yang dibuka | 3 file `latihan/m2_perbaiki_*.sql` |
| File yang diedit | `m2_perbaiki_02_fanout.sql`, `m2_perbaiki_03_null.sql`, `m2_perbaiki_05_tanggal.sql` |
| File yang dijalankan | `step06b_validate_sql_pairs.py`, `jalankan_sql.py`, `cek.py M2` |
| Database impact | Read-only; `step06b` menulis evidence ke `15_Execution_Evidence/05_sql/` |
| Required service | PostgreSQL |
| Expected result | 3 pemeriksaan "Latihan M2.3" PASS |

#### D. Kondisi Awal
M1 selesai. Ketiga file latihan masih berisi SQL yang salah.

#### E. Langkah Pengerjaan

##### Langkah 1 — Buka file
Buka ketiga file `m2_perbaiki_*.sql`. Setiap file berisi pertanyaan bisnis, TODO, dan SQL yang salah.

##### Langkah 2 — Pahami code yang tersedia
Jalankan validasi 7 pasangan SQL **contoh tetap** (bukan SQL Anda, bukan SQL dari AI). Skrip menjalankan versi
salah dan benar sebagai `msig_analyst` dalam satu snapshot READ ONLY dan membandingkan versi benar dengan referensi
independen dari `pairs.yaml`:

```bash
python 05_AI_Assisted_SQL/step06b_validate_sql_pairs.py
```

> **Expected output:** (contoh — angka Anda akan berbeda; ringkas)

```text
| 02 | Many-to-many duplication (fact-to-fact fan-out) | 1,854,570,632,000.00 | 1,854,570,632,000.00 | 12,106,381,082,000.00 | 552.79% | PASS |
| 03 | NULL handling in predicates | 14,889.00 | 14,889.00 | 14,482.00 | -2.73% | PASS |
| 05 | Date filter on TIMESTAMPTZ (BETWEEN + time zone) | 1,562.00 | 1,562.00 | 1,441.00 | -7.75% | PASS |
| 07 | Sensitive column exposure | — | approved view OK | DENIED (column privileges) | — | PASS |
```

Kolom **Wrong error** menunjukkan seberapa jauh versi salah meleset: fan-out menggelembungkan total klaim lebih dari
500% tanpa error apa pun. Pasangan 07 membuktikan GRANT kolom: `msig_analyst` ditolak saat membaca kolom PII.

> **Catatan:** folder `05_AI_Assisted_SQL/sql/wrong_vs_correct/` juga berisi file `*_correct.sql`. Coba sendiri
> dulu sebelum membukanya.

##### Langkah 3 — Lengkapi latihan

| TODO | File | Bug | Kolom yang dicek |
|---|---|---|---|
| M2.3-01 | `m2_perbaiki_02_fanout.sql` | total klaim terlalu besar | `total_claimed` (dijumlah semua baris) |
| M2.3-02 | `m2_perbaiki_03_null.sql` | jumlah terlalu kecil | `not_rejected_claims` |
| M2.3-03 | `m2_perbaiki_05_tanggal.sql` | zona waktu + batas tanggal | `claims_updated_in_june` |

Jangan ubah alias kolom. Biarkan baris `SET LOCAL TIME ZONE 'UTC'` di file 05. Boleh minta AI me-review, tetapi
pemeriksa yang menentukan.

<details><summary>Hint 1</summary>

- 02: `fact_claim` = 1 baris per klaim, `fact_premium_payment` = 1 baris per pembayaran. Satu polis punya banyak
  pembayaran. Berapa kali satu klaim terhitung setelah join per `policy_key`?
- 03: hasil `NULL <> 'REJECTED'` bukan TRUE.
- 05: `'2026-06-30'` sebagai batas atas berarti 30 Juni pukul 00:00, di zona session (UTC).
</details>

<details><summary>Hint 2</summary>

- 02: jangan join dua tabel fakta baris-ke-baris. Ringkas masing-masing ke grain yang sama dulu.
- 03: PostgreSQL punya operator perbandingan yang memperlakukan NULL sebagai nilai biasa.
- 05: tulis literal waktu dengan zona eksplisit (`+07`) dan pakai rentang setengah-terbuka.
</details>

<details><summary>Hint 3</summary>

Kerangka (bukan jawaban siap tempel):

```text
02: WITH klaim_per_produk AS (... GROUP BY product_key),
         bayar_per_produk AS (... WHERE payment_status = 'SUCCESS' GROUP BY product_key)
    SELECT product_line, total_claimed, total_paid
    FROM dim_product LEFT JOIN kedua CTE ... GROUP BY product_line
03: WHERE decision <operator yang NULL-safe> 'REJECTED'
05: WHERE source_updated_at >= <awal Juni +07> AND source_updated_at < <awal Juli +07>
```
</details>

Jika masih buntu setelah Hint 3, minta trainer menunjukkan solusi referensi.

##### Langkah 4 — Jalankan program
Lihat hasil tiap file (hanya SELECT):

```bash
python 17_Praktikum/jalankan_sql.py 17_Praktikum/M2_AI_Assisted_SQL/latihan/m2_perbaiki_02_fanout.sql --tampil
python 17_Praktikum/jalankan_sql.py 17_Praktikum/M2_AI_Assisted_SQL/latihan/m2_perbaiki_03_null.sql --tampil
python 17_Praktikum/jalankan_sql.py 17_Praktikum/M2_AI_Assisted_SQL/latihan/m2_perbaiki_05_tanggal.sql --tampil
```

##### Langkah 5 — Amati hasil

> **Expected output:** `cek.py M2` sebelum diperbaiki (contoh — angka Anda akan berbeda):

```text
❌ Latihan M2.3 m2_perbaiki_02_fanout.sql (Many-to-many duplication (fact-to-fact fan-out)) — hasil 14,006,451,720,084.00 · seharusnya 2,207,552,930,015.00
❌ Latihan M2.3 m2_perbaiki_03_null.sql (NULL handling in predicates) — hasil 14,871.00 · seharusnya 16,207.00
❌ Latihan M2.3 m2_perbaiki_05_tanggal.sql (Date filter on TIMESTAMPTZ (BETWEEN + time zone)) — hasil 1,064.00 · seharusnya 1,126.00
```

Setelah benar, ketiganya lulus dengan "hasil" = "seharusnya".

##### Langkah 6 — Interpretasikan hasil
Ketiga bug tidak menimbulkan error. Satu-satunya cara menangkapnya adalah membandingkan dengan angka yang dihitung
dengan cara lain (referensi independen).

##### Langkah 7 — Validasi hasil

```bash
python 17_Praktikum/cek.py M2
```

PASS bila "hasil" = "seharusnya". Bila FAIL, baca `↳ petunjuk` di bawah baris tersebut. "kolom ... tidak ada" →
Anda mengubah alias.

##### Langkah 8 — Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| `kolom total_claimed tidak ada` | alias berubah | lihat SELECT | kembalikan alias asli |
| hasil 05 masih meleset | literal tanpa `+07` (ditafsirkan UTC) atau batas akhir BETWEEN | lihat WHERE | pakai literal `+07` dan `<` awal bulan berikutnya |
| `query tidak mengembalikan baris` | statement terakhir bukan SELECT | lihat akhir file | pastikan file diakhiri SELECT |

##### Langkah 9 — Pertanyaan Pemahaman
1. Kesalahan mana yang paling mungkin lolos code review manusia? Mengapa?
2. Mengapa menambah `DISTINCT` bukan perbaikan yang benar untuk fan-out?

##### Langkah 10 — Completion Checklist
- [ ] Output `step06b` sudah diamati, termasuk pasangan 07.
- [ ] 3 pemeriksaan "Latihan M2.3" PASS.

##### Langkah 11 — Lanjutkan ke Exercise Berikutnya
Lanjut ke M2.4.

---

### M2.4 — Optimasi dengan bukti

#### A. Tujuan
Menulis ulang filter tanggal agar index terpakai (sargable) dengan hasil yang sama, dan membuktikannya lewat
rencana eksekusi.

#### B. Business Scenario
Query monitoring harian ke `source.claims` lambat saat data membesar. Optimasi hanya diterima bila hasilnya
identik dan planner terbukti memakai index.

#### C. Informasi Pengerjaan

| Item | Nilai |
|---|---|
| Estimasi waktu | 20 menit |
| Jenis aktivitas | EDIT, VALIDATE |
| Working directory | root proyek |
| File yang dibuka | `latihan/m2_optimasi.sql` |
| File yang diedit | `latihan/m2_optimasi.sql` |
| File yang dijalankan | `jalankan_sql.py`, `cek.py M2` |
| Database impact | Read-only (`EXPLAIN ANALYZE` atas SELECT, sebagai `msig_source_reader`) |
| Required service | PostgreSQL |
| Expected result | "hasil sama" dan "planner memakai index" PASS |

#### D. Kondisi Awal
M1 selesai. Index `ix_claims_updated_at_pk` pada `source.claims (updated_at, claim_id)` dibuat oleh
`03_Database_Setup/sql/02_source_tables.sql`.

#### E. Langkah Pengerjaan

##### Langkah 1 — Buka file
Buka [latihan/m2_optimasi.sql](latihan/m2_optimasi.sql).

##### Langkah 2 — Pahami code yang tersedia
Query membungkus kolom ber-index dengan fungsi: `(updated_at AT TIME ZONE 'Asia/Jakarta')::date = ...`. Planner
harus menghitung fungsi itu untuk setiap baris, sehingga memilih Seq Scan (non-sargable). Query ini sengaja
memakai `source.claims` (role `msig_source_reader`) karena index ada di sana.

##### Langkah 3 — Lengkapi latihan
TODO `M2.4-01`. Hasil `claims_updated` harus sama dengan query awal. Jangan biarkan `EXPLAIN` di file final.

<details><summary>Hint 1</summary>

Index menyimpan nilai `updated_at` apa adanya. Supaya index bisa dipakai, kolom harus berdiri sendiri di satu
sisi perbandingan.
</details>

<details><summary>Hint 2</summary>

"Tanggal Jakarta = 15 Juni" sama dengan "`updated_at` mulai 15 Juni 00:00 jam Jakarta sampai sebelum 16 Juni
00:00 jam Jakarta".
</details>

<details><summary>Hint 3</summary>

Kerangka: `WHERE updated_at >= <TIMESTAMPTZ awal hari, +07> AND updated_at < <TIMESTAMPTZ awal hari berikutnya, +07>`.
</details>

Jika masih buntu setelah Hint 3, minta trainer menunjukkan solusi referensi.

##### Langkah 4 — Jalankan program
Lihat hasilnya (hanya SELECT):

```bash
python 17_Praktikum/jalankan_sql.py 17_Praktikum/M2_AI_Assisted_SQL/latihan/m2_optimasi.sql --tampil
```

Untuk melihat rencana eksekusi sendiri, tambahkan sementara `EXPLAIN ANALYZE` di baris sebelum `SELECT`, jalankan
perintah di atas, lalu **hapus lagi** sebelum `cek.py`.

##### Langkah 5 — Amati hasil

> **Expected output:** rencana query awal (contoh — waktu Anda akan berbeda):

```text
QUERY PLAN
Aggregate  (cost=694.15..694.16 rows=1 width=8) (actual time=14.578..14.578 rows=1 loops=1)
  ->  Seq Scan on claims  (cost=0.00..693.92 rows=93 width=0) (actual time=11.982..14.559 rows=44 loops=1)
        Filter: (((updated_at AT TIME ZONE 'Asia/Jakarta'::text))::date = '2026-06-15'::date)
        Rows Removed by Filter: 18515
```

Setelah benar, rencana memuat `Index Only Scan using ix_claims_updated_at_pk on claims` dan tidak ada `Seq Scan`.

##### Langkah 6 — Interpretasikan hasil
Di tabel kecil selisih waktunya mungkin hanya milidetik; di data 1,3 juta baris (benchmark trainer,
`step06c_benchmark_sql.py` di database `msig_ai_de_bench`) selisihnya jauh lebih besar. Bila optimasi tidak terasa,
itu juga hasil yang valid untuk dilaporkan — yang dinilai adalah rencana eksekusinya.

##### Langkah 7 — Validasi hasil

```bash
python 17_Praktikum/cek.py M2
```

> **Expected output:** contoh — angka Anda akan berbeda:

```text
✅ Latihan M2.4: hasil sama dengan query awal — 44.0 vs 44.0
✅ Latihan M2.4: planner memakai index (bukan Seq Scan) — waktu eksekusi 0.02 ms vs awal 4.57 ms

Ringkasan M2 AI-Assisted SQL Engineering: 9 lulus, 0 gagal, 0 dilewati
```

FAIL "hasil sama" → batas tanggal/zona berbeda. FAIL "planner memakai index" → kolom masih dibungkus fungsi/cast.

##### Langkah 8 — Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| "hasil sama" FAIL dengan teks rencana (`Aggregate ...`) | `EXPLAIN` masih ada di file | lihat file | hapus `EXPLAIN ANALYZE` |
| `query optimasi berjalan` FAIL | error sintaks / bukan SELECT | jalankan dengan `jalankan_sql.py` | perbaiki SQL |
| hasil beda 1–2 baris | zona waktu salah atau batas `<=` | bandingkan dengan query awal | pakai `+07` dan `<` hari berikutnya |
| masih Seq Scan | `updated_at::date` atau fungsi lain di kolom | lihat WHERE | pindahkan konversi ke sisi konstanta |

##### Langkah 9 — Pertanyaan Pemahaman
1. Mengapa fungsi pada kolom mencegah pemakaian index?
2. Bagaimana tim Anda menjadikan "verifikasi independen" dan "bukti rencana eksekusi" kebiasaan, misalnya test SQL
   di CI?

##### Langkah 10 — Completion Checklist
- [ ] 2 pemeriksaan "Latihan M2.4" PASS.
- [ ] `cek.py M2`: 9 lulus, 0 gagal.

##### Langkah 11 — Lanjutkan ke Exercise Berikutnya
Modul selesai. Lanjut ke bagian 8.

---

## 8. Ringkasan Modul

- **Dikerjakan:** ekstraksi metadata aman, prompt dengan data minimization, SQL dari AI dengan verifikasi
  independen, perbaikan 3 SQL, optimasi sargable.
- **Dihasilkan:** file approved di `05_AI_Assisted_SQL/ai_workspace/approved_metadata/`, prompt, 5 file `.sql` di
  `latihan/`, evidence `15_Execution_Evidence/05_sql/sql_pairs_validation.*`.
- **Yang berubah di sistem:** tidak ada perubahan data database; semua query di modul ini read-only. Yang berubah
  hanya file.
- **Konsep:** metadata vs data, Least Privilege (`msig_metadata_preparer`, `msig_analyst` + column grant),
  ai_workspace bukan sandbox, SQL dari AI = draf, fan-out/NULL/zona waktu, sargability.

## 9. Completion Checklist

- [ ] M2.1–M2.4 selesai.
- [ ] `python 17_Praktikum/cek.py M2` → 9 lulus, 0 gagal.

## 10. Modul Berikutnya

[M3 — Data Quality & Anomaly Detection →](../M3_Data_Quality_Anomaly/LAB.md): menambah penjaga kualitas data dan
deteksi anomali pada pipeline.
