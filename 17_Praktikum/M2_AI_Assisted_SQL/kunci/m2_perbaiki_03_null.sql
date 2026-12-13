-- KUNCI Latihan M2.3b (sama dengan 05_AI_Assisted_SQL/sql/wrong_vs_correct/03_null_handling_correct.sql)
--
-- Mengapa benar
--   Di SQL, NULL <> 'REJECTED' menghasilkan NULL (unknown), bukan TRUE, sehingga WHERE membuang klaim yang belum
--   dinilai. IS DISTINCT FROM memperlakukan NULL sebagai nilai yang bisa dibandingkan: NULL IS DISTINCT FROM
--   'REJECTED' = TRUE.
-- Cara pemeriksa menilai
--   not_rejected_claims dibandingkan dengan count(*) - count(*) FILTER (WHERE decision = 'REJECTED').
-- Kesalahan umum peserta
--   - Menulis decision != 'REJECTED' (sama saja dengan <>).
--   - decision = 'APPROVED' saja: klaim yang belum dinilai tetap tidak terhitung.
-- Alternatif yang valid
--   WHERE decision <> 'REJECTED' OR decision IS NULL
--   WHERE COALESCE(decision, 'PENDING') <> 'REJECTED'
SELECT count(*) AS not_rejected_claims
FROM warehouse.fact_claim
WHERE decision IS DISTINCT FROM 'REJECTED';
