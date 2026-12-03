-- WRONG: average of averages. Each product gets equal weight regardless of its claim volume.
SELECT round(avg(avg_amount), 2) AS mean_claimed_amount
FROM (SELECT product_key, avg(claimed_amount) AS avg_amount
      FROM warehouse.fact_claim GROUP BY product_key) per_product;
