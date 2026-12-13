-- KUNCI Latihan M2.3a (sama dengan 05_AI_Assisted_SQL/sql/wrong_vs_correct/02_many_to_many_fanout_correct.sql)
--
-- Mengapa benar
--   Query salah men-join fact_claim dan fact_premium_payment per policy_key: satu klaim bertemu SEMUA pembayaran
--   polis itu, sehingga claimed_amount dijumlahkan berkali-kali (fan-out, tanpa error). Di sini setiap fakta
--   diagregasi DULU ke grain yang sama (product_key) di CTE c dan p, baru di-join ke dim_product.
-- Cara kerja
--   c = total klaim per product_key; p = total premi SUCCESS per product_key; LEFT JOIN dari dim_product supaya
--   produk tanpa klaim/pembayaran tetap muncul dengan 0 (COALESCE).
-- Cara pemeriksa menilai
--   sum(total_claimed) semua baris dibandingkan dengan SELECT sum(claimed_amount) FROM warehouse.fact_claim.
-- Kesalahan umum peserta
--   - Menambah DISTINCT pada claimed_amount: membuang klaim sah dengan nominal sama (lihat pasangan 06).
--   - Hanya memperbaiki total_claimed tetapi total_paid masih ter-fan-out oleh klaim.
-- Alternatif yang valid
--   Subquery skalar per product_line, atau agregasi ke grain product_line (bukan product_key) sebelum join.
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
