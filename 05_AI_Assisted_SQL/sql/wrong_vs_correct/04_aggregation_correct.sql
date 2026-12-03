-- CORRECT: weighted mean = total amount / total claims (equivalently avg() over the base grain).
SELECT round(sum(total_amount) / sum(n), 2) AS mean_claimed_amount
FROM (SELECT product_key, sum(claimed_amount) AS total_amount, count(*) AS n
      FROM warehouse.fact_claim GROUP BY product_key) per_product;
