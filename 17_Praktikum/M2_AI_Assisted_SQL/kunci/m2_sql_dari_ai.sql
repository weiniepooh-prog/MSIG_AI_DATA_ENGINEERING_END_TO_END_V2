-- KUNCI Latihan M2.2 — contoh jawaban yang benar (grain: 1 baris per product_line).
--
-- Mengapa benar
--   - Filter tahun memakai submission_date_key (INTEGER YYYYMMDD) dengan rentang setengah-terbuka
--     [20260101, 20270101): tidak ada fungsi pada kolom, tidak perlu join dim_date hanya untuk filter tahun.
--   - fact_claim = 1 baris per klaim, jadi count(*) = jumlah klaim; tidak ada join ke tabel fakta lain (tanpa fan-out).
--   - dim_product hanya dipakai untuk label product_line (relasi many-to-one, tidak menggandakan baris).
-- Cara pemeriksa menilai
--   cek.py M2 menjalankan file peserta sebagai msig_analyst (READ ONLY), memastikan kolom product_line,
--   claim_count, total_claimed ada, lalu membandingkan sum(claim_count) dan sum(total_claimed) dengan query
--   referensi independen langsung ke fact_claim (bukan dengan file kunci ini).
-- Kesalahan umum peserta / AI
--   - Alias kolom berbeda (count, total) → "kolom output sesuai" FAIL.
--   - Memakai incident_date_key (tanggal kejadian) padahal pertanyaannya tanggal pengajuan (submission).
--   - BETWEEN 20260101 AND 20261231 sebenarnya juga benar untuk key integer; yang salah adalah memfilter
--     kolom timestamp dengan BETWEEN tanggal (lihat M2.3c).
--   - Memakai warehouse.dim_customer.full_name atau schema source → permission denied untuk msig_analyst.
-- Alternatif yang valid
--   - LEFT JOIN dim_product + ORDER BY ... NULLS LAST (hasil sama bila semua product_key valid).
--   - JOIN warehouse.dim_date d ON d.date_key = f.submission_date_key WHERE d.year = 2026 — benar, sedikit lebih
--     mahal; periksa nama kolom tahun di metadata sebelum memakainya.
SELECT pr.product_line,
       count(*)              AS claim_count,
       sum(f.claimed_amount) AS total_claimed
FROM warehouse.fact_claim f
JOIN warehouse.dim_product pr ON pr.product_key = f.product_key
WHERE f.submission_date_key >= 20260101
  AND f.submission_date_key <  20270101
GROUP BY pr.product_line
ORDER BY pr.product_line;
