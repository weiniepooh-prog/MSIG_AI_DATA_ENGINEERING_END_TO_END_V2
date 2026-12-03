-- WRONG: exposes direct identifiers (name, email, phone) next to claim amounts.
-- Executed as msig_analyst this is DENIED by column-level privileges (defense in depth).
SELECT c.full_name, c.email, c.phone_number, f.claim_number, f.claimed_amount
FROM warehouse.fact_claim f
JOIN warehouse.dim_customer c ON c.customer_key = f.customer_key
ORDER BY f.claimed_amount DESC
LIMIT 10;
