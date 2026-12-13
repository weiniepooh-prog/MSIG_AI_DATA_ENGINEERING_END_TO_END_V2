-- KUNCI Latihan M2.3c (sama dengan 05_AI_Assisted_SQL/sql/wrong_vs_correct/05_date_filter_correct.sql)
--
-- Mengapa benar
--   Dua bug di query salah: (1) literal '2026-06-30' pada TIMESTAMPTZ berarti 30 Juni pukul 00:00, sehingga hampir
--   seluruh hari 30 Juni terbuang; (2) literal tanpa zona ditafsirkan memakai zona session (di latihan: UTC),
--   bukan jam Jakarta. Versi ini memakai TIMESTAMPTZ eksplisit +07 dan rentang setengah-terbuka
--   [1 Juni 00:00+07, 1 Juli 00:00+07), sehingga hasilnya sama di zona session mana pun.
-- Cara pemeriksa menilai
--   claims_updated_in_june dibandingkan dengan referensi yang menghitung tanggal Jakarta per baris.
--   Baris SET LOCAL TIME ZONE 'UTC' di file latihan boleh tetap ada; hasil versi ini tidak terpengaruh.
-- Kesalahan umum peserta
--   - Hanya mengganti batas akhir menjadi '2026-06-30 23:59:59' (masih salah zona, dan melewatkan pecahan detik).
--   - Menambah +07 tetapi tetap memakai BETWEEN dengan batas akhir 30 Juni 00:00.
-- Alternatif yang valid
--   WHERE (source_updated_at AT TIME ZONE 'Asia/Jakarta')::date BETWEEN DATE '2026-06-01' AND DATE '2026-06-30'
--   (benar, tetapi non-sargable karena kolom dibungkus fungsi).
SELECT count(*) AS claims_updated_in_june
FROM warehouse.fact_claim
WHERE source_updated_at >= TIMESTAMPTZ '2026-06-01 00:00:00+07'
  AND source_updated_at <  TIMESTAMPTZ '2026-07-01 00:00:00+07';
