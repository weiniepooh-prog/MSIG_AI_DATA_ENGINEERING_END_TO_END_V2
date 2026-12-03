-- CORRECT: IS DISTINCT FROM treats NULL as a comparable value (NULL is distinct from 'REJECTED').
SELECT count(*) AS not_rejected_claims
FROM warehouse.fact_claim
WHERE decision IS DISTINCT FROM 'REJECTED';
