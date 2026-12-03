# Lab M2 — AI-Assisted SQL Engineering

**Topik:** memakai AI untuk menulis, me-review, dan mengoptimasi SQL, **dengan aman**
**Output yang diharapkan:** *Optimized SQL patterns*, yaitu 3 SQL yang diperbaiki, 1 SQL hasil optimasi (bukti
`EXPLAIN ANALYZE`), dan 1 SQL dari AI yang lolos verifikasi independen
**Waktu:** ±90 menit · **Jalur:** Inti (semua OS) · Asisten AI: bebas (Claude, ChatGPT, Copilot, Gemini, …)

## Tujuan

1. Memberi AI **hanya metadata yang disetujui** (struktur, bukan isi data) melalui role khusus.
2. Memperlakukan SQL dari AI sebagai **draf**: jalankan dengan role terbatas, cocokkan dengan perhitungan independen.
3. Mengenali kesalahan SQL yang "terlihat benar": fan-out, NULL, zona waktu.
4. Membuktikan optimasi dengan **rencana eksekusi**, bukan perasaan.

Prasyarat: Lab M1 selesai (warehouse terisi).

---

## Langkah 1 — Ekstrak metadata yang aman untuk AI

```bash
python 05_AI_Assisted_SQL/step06_extract_metadata.py
```
Cuplikan output yang diharapkan:
```
"status": "PASS",
"role_used": "msig_metadata_preparer",
"row_access_check": {"source.customers": "DENIED", "warehouse.fact_claim": "DENIED"},
"objects_extracted": 24, "columns_extracted": 299, "relationships": 28,
"restricted_columns_removed_from_approved": ["warehouse.dim_customer.customer_code", "...full_name", "...email", "...phone_number"],
"raw_records_exported": 0,
"post_export_leak_check": "CLEAN"
```
**Konsep:** role `msig_metadata_preparer` hanya bisa membaca katalog. Baca baris data **ditolak** oleh database,
bukan sekadar oleh kode. Hasilnya ada di `05_AI_Assisted_SQL/ai_workspace/approved_metadata/`.

Opsional, profil statistik yang sudah disanitasi (rare value disembunyikan):
```bash
python 05_AI_Assisted_SQL/step07b_profile_for_ai.py
```

## Langkah 2 — Minta AI menulis SQL (Latihan M2.2)

1. Susun prompt aman (konteks + pertanyaan bisnis + metadata 3 tabel yang relevan saja):
   ```bash
   python 17_Praktikum/M2_AI_Assisted_SQL/buat_prompt.py
   ```
   ```
   ✅ Prompt ditulis: 17_Praktikum/M2_AI_Assisted_SQL/latihan/m2_prompt_siap_tempel.md (4,966 karakter, 3 tabel)
      Pemeriksaan kebocoran (email/NIK/API key): BERSIH
   ```
2. Buka `latihan/m2_prompt_siap_tempel.md`, **salin seluruh isinya** ke asisten AI pilihan Anda.
3. Tempel SQL jawaban AI ke `latihan/m2_sql_dari_ai.sql` (ganti `SELECT 1;`, hapus baris TODO).
4. Verifikasi:
   ```bash
   python 17_Praktikum/cek.py M2
   ```

Contoh nyata saat uji coba (`qwen/qwen3.8-flash` via OpenRouter, ditempel apa adanya):
```sql
SELECT
    p.product_line,
    COUNT(f.claim_id) AS claim_count,
    SUM(f.claimed_amount) AS total_claimed
FROM warehouse.fact_claim AS f
LEFT JOIN warehouse.dim_product AS p
    ON p.product_key = f.product_key
WHERE f.submission_date_key >= 20260101
  AND f.submission_date_key <  20270101
GROUP BY p.product_line
ORDER BY p.product_line NULLS LAST;
```
```
✅ Latihan M2.2: kolom output sesuai — kolom: ['claim_count', 'product_line', 'total_claimed']
✅ Latihan M2.2: total cocok dengan perhitungan independen — AI: 5,842 klaim / 684,335,026,000 · referensi: 5,842 / 684,335,026,000
```
SQL dijalankan sebagai `msig_analyst` dalam transaksi **READ ONLY**. Kalau AI memakai kolom PII atau schema `source`,
database menolaknya (`permission denied`).

**Diskusikan:** AI memilih `LEFT JOIN` dan `NULLS LAST`. Kapan pilihan itu penting? Apakah jawaban AI Anda berbeda
dari teman sebelah? Kenapa keduanya bisa sama-sama benar, atau salah?

## Langkah 3 — Lihat 7 kesalahan SQL klasik

```bash
python 05_AI_Assisted_SQL/step06b_validate_sql_pairs.py
```
Output yang diharapkan (angka dari data Anda):
```
| 01 | Incorrect JOIN type (INNER instead of LEFT)      | 4,151.00 | 4,151.00 | 3,146.00 | -24.21% | PASS |
| 02 | Many-to-many duplication (fact-to-fact fan-out)  | 1,851,007,571,000.00 | ... | 12,097,886,338,000.00 | 553.58% | PASS |
| 03 | NULL handling in predicates                      | 14,895.00 | 14,895.00 | 14,488.00 | -2.73% | PASS |
| 05 | Date filter on TIMESTAMPTZ (BETWEEN + time zone) | 1,561.00 | 1,561.00 | 1,443.00 | -7.56% | PASS |
| 07 | Sensitive column exposure                        | — | approved view OK | DENIED (column privileges) | — | PASS |
```
Perhatikan kolom **Wrong error**: query fan-out menggelembungkan total klaim **+553%** tanpa error apa pun.

---

## Latihan M2.3 — Perbaiki 3 SQL yang salah (copas)

File di `latihan/`: `m2_perbaiki_02_fanout.sql`, `m2_perbaiki_03_null.sql`, `m2_perbaiki_05_tanggal.sql`.
Setiap file berisi pertanyaan bisnis dan SQL yang salah. Boleh minta bantuan AI untuk me-*review*, tetapi
**pemeriksa yang menentukan**. Sebelum diperbaiki:
```
❌ Latihan M2.3 m2_perbaiki_02_fanout.sql — hasil 11,775,782,386,000.00 · seharusnya 1,851,007,571,000.00
   ↳ petunjuk: jangan join dua tabel fakta baris-ke-baris; agregasi masing-masing dulu ke product_key
❌ Latihan M2.3 m2_perbaiki_03_null.sql — hasil 14,488.00 · seharusnya 14,895.00
❌ Latihan M2.3 m2_perbaiki_05_tanggal.sql — hasil 1,443.00 · seharusnya 1,561.00
```

<details><summary>▶ Kode untuk ditempel: <code>m2_perbaiki_02_fanout.sql</code> (ganti seluruh isi)</summary>

```sql
-- Agregasi tiap tabel fakta ke grain yang sama (product_key) DULU, baru di-join.
WITH c AS (SELECT product_key, sum(claimed_amount) AS total_claimed FROM warehouse.fact_claim GROUP BY product_key),
     p AS (SELECT product_key, sum(paid_amount) AS total_paid FROM warehouse.fact_premium_payment
           WHERE payment_status = 'SUCCESS' GROUP BY product_key)
SELECT pr.product_line,
       COALESCE(sum(c.total_claimed), 0) AS total_claimed,
       COALESCE(sum(p.total_paid), 0)    AS total_paid
FROM warehouse.dim_product pr
LEFT JOIN c ON c.product_key = pr.product_key
LEFT JOIN p ON p.product_key = pr.product_key
GROUP BY pr.product_line
ORDER BY pr.product_line;
```
</details>

<details><summary>▶ Kode untuk ditempel: <code>m2_perbaiki_03_null.sql</code></summary>

```sql
-- NULL <> 'REJECTED' menghasilkan NULL (bukan TRUE) → klaim yang belum dinilai ikut terbuang.
SELECT count(*) AS not_rejected_claims
FROM warehouse.fact_claim
WHERE decision IS DISTINCT FROM 'REJECTED';
```
</details>

<details><summary>▶ Kode untuk ditempel: <code>m2_perbaiki_05_tanggal.sql</code></summary>

```sql
-- Zona waktu eksplisit (+07 = Jakarta) + rentang setengah-terbuka [1 Juni, 1 Juli).
SELECT count(*) AS claims_updated_in_june
FROM warehouse.fact_claim
WHERE source_updated_at >= TIMESTAMPTZ '2026-06-01 00:00:00+07'
  AND source_updated_at <  TIMESTAMPTZ '2026-07-01 00:00:00+07';
```
</details>

## Latihan M2.4 — Optimasi dengan bukti (copas)

File: `latihan/m2_optimasi.sql`. Query membungkus kolom ber-index dengan fungsi
(`(updated_at AT TIME ZONE ...)::date = ...`), sehingga index tidak bisa dipakai (*non-sargable*).

<details><summary>▶ Kode untuk ditempel: <code>m2_optimasi.sql</code></summary>

```sql
-- Rentang setengah-terbuka pada kolom asli → planner bisa memakai index ix_claims_updated_at_pk.
SELECT count(*) AS claims_updated
FROM source.claims
WHERE updated_at >= TIMESTAMPTZ '2026-06-15 00:00:00+07'
  AND updated_at <  TIMESTAMPTZ '2026-06-16 00:00:00+07';
```
</details>

Hasil uji coba setelah ditempel (waktu Anda akan berbeda, polanya sama):
```
✅ Latihan M2.4: hasil sama dengan query awal — 61.0 vs 61.0
✅ Latihan M2.4: planner memakai index (bukan Seq Scan) — waktu eksekusi 0.01 ms vs awal 3.79 ms
```
Di data 1,3 juta baris (benchmark trainer, `step06c_benchmark_sql.py`) selisihnya jauh lebih besar. Di tabel kecil
optimasi kadang **tidak** terasa, dan itu juga hasil yang valid untuk dilaporkan.

Target akhir: `python 17_Praktikum/cek.py M2` → **9 lulus, 0 gagal**.

## Diskusi

1. Data apa yang **boleh** dan **tidak boleh** Anda tempel ke asisten AI publik? Bagaimana jika yang Anda tempel adalah
   hasil `SELECT *`?
2. Kesalahan mana (fan-out / NULL / zona waktu) yang paling mungkin lolos code review manusia? Mengapa?
3. Bagaimana tim Anda bisa menjadikan "verifikasi independen" sebagai kebiasaan, misalnya test SQL di CI?

## Troubleshooting

| Gejala | Solusi |
|---|---|
| `permission denied for table ...` pada SQL dari AI | AI memakai tabel/kolom terlarang. Minta AI memakai schema `warehouse` dan kolom non-PII saja |
| `Metadata belum ada` saat `buat_prompt.py` | jalankan Langkah 1 |
| SQL AI berisi beberapa statement | tempel satu `SELECT` saja |
