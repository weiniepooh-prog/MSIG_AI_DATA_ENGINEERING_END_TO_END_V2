-- WRONG: DISTINCT used to "remove duplicates" before summing. Different claims with the same
-- (product, amount) collapse into one row, so the total is UNDER-counted.
SELECT sum(claimed_amount) AS total_claimed
FROM (SELECT DISTINCT f.product_key, f.claimed_amount FROM warehouse.fact_claim f) x;
