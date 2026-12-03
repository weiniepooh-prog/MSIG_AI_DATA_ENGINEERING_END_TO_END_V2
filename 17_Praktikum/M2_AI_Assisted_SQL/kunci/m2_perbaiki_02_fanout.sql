-- KUNCI Latihan M2 (sama dengan 05_AI_Assisted_SQL/sql/wrong_vs_correct/02_many_to_many_fanout_correct.sql)
-- CORRECT: aggregate each fact to the common grain (product_line) first, then join the small results.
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
