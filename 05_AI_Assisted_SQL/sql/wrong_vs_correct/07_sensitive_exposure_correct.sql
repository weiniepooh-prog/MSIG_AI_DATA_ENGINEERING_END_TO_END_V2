-- CORRECT: pseudonymous id + approved masked view; only what the analysis needs (data minimization).
SELECT v.customer_pseudo_id, v.claim_number, v.claimed_amount, v.region, v.product_line
FROM warehouse.v_claims_analyst v
ORDER BY v.claimed_amount DESC
LIMIT 10;
