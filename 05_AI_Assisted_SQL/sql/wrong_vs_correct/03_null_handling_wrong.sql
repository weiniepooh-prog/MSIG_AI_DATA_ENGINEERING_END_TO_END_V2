-- WRONG: "claims that were NOT rejected". decision is NULL for claims not yet assessed;
-- NULL <> 'REJECTED' evaluates to NULL (not TRUE), so pending claims are silently dropped.
SELECT count(*) AS not_rejected_claims
FROM warehouse.fact_claim
WHERE decision <> 'REJECTED';
