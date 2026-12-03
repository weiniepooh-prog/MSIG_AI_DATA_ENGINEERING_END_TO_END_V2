-- KUNCI Latihan M2 (sama dengan 05_AI_Assisted_SQL/sql/wrong_vs_correct/03_null_handling_correct.sql)
-- CORRECT: IS DISTINCT FROM treats NULL as a comparable value (NULL is distinct from 'REJECTED').
SELECT count(*) AS not_rejected_claims
FROM warehouse.fact_claim
WHERE decision IS DISTINCT FROM 'REJECTED';
