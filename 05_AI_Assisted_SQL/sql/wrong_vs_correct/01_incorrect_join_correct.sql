-- CORRECT: LEFT JOIN keeps policies with zero claims; count(f.claim_id) ignores the NULLs from the outer join.
SELECT round(count(f.claim_id)::numeric / count(DISTINCT p.policy_key), 4) AS avg_claims_per_policy,
       count(DISTINCT p.policy_key) AS policies_in_denominator
FROM warehouse.dim_policy p
LEFT JOIN warehouse.fact_claim f ON f.policy_key = p.policy_key;
