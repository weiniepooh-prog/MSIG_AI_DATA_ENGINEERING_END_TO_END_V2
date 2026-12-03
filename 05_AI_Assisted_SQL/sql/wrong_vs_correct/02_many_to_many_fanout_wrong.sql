-- WRONG: joining two fact tables on policy_key (many claims x many payments per policy).
-- Every claim is repeated once per payment and vice versa => both totals are inflated.
SELECT pr.product_line,
       sum(f.claimed_amount) AS total_claimed,
       sum(pay.paid_amount)  AS total_paid
FROM warehouse.fact_claim f
JOIN warehouse.fact_premium_payment pay ON pay.policy_key = f.policy_key
JOIN warehouse.dim_product pr ON pr.product_key = f.product_key
GROUP BY pr.product_line
ORDER BY pr.product_line;
