-- CORRECT: the fact grain is already one row per claim (claim_number deduplicated in the pipeline);
-- sum at that grain. If duplicates were a concern, DISTINCT on the business key (claim_number), never on measures.
SELECT sum(claimed_amount) AS total_claimed
FROM warehouse.fact_claim;
