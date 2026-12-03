-- KUNCI Latihan M2.2 — contoh jawaban yang benar (grain: 1 baris per product_line).
-- submission_date_key adalah INTEGER YYYYMMDD → rentang setengah-terbuka pada key.
SELECT pr.product_line,
       count(*)              AS claim_count,
       sum(f.claimed_amount) AS total_claimed
FROM warehouse.fact_claim f
JOIN warehouse.dim_product pr ON pr.product_key = f.product_key
WHERE f.submission_date_key >= 20260101
  AND f.submission_date_key <  20270101
GROUP BY pr.product_line
ORDER BY pr.product_line;
