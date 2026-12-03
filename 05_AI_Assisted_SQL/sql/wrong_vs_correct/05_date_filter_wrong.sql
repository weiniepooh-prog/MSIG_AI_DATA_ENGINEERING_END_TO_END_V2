-- WRONG: "claims last updated in June 2026 (Jakarta time)" with BETWEEN on a TIMESTAMPTZ.
-- '2026-06-30' means 2026-06-30 00:00 in the SESSION time zone, so almost all of June 30 is excluded,
-- and the boundaries are interpreted in the session zone, not Asia/Jakarta.
SET LOCAL TIME ZONE 'UTC';
SELECT count(*) AS claims_updated_in_june
FROM warehouse.fact_claim
WHERE source_updated_at BETWEEN '2026-06-01' AND '2026-06-30';
