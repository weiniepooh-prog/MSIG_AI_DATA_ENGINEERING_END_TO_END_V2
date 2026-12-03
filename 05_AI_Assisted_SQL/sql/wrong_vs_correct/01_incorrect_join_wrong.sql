-- WRONG: "average number of claims per policy" with INNER JOIN.
-- Policies without claims disappear, so the denominator is too small and the average is inflated.
SELECT round(count(f.claim_id)::numeric / count(DISTINCT p.policy_key), 4) AS avg_claims_per_policy,
       count(DISTINCT p.policy_key) AS policies_in_denominator
FROM warehouse.dim_policy p
JOIN warehouse.fact_claim f ON f.policy_key = p.policy_key;
