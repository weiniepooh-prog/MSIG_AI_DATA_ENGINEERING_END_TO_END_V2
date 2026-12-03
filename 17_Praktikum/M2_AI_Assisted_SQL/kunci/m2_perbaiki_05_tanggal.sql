-- KUNCI Latihan M2 (sama dengan 05_AI_Assisted_SQL/sql/wrong_vs_correct/05_date_filter_correct.sql)
-- CORRECT: explicit time zone + half-open interval [start, next_start). Sargable (no function on the column).
SELECT count(*) AS claims_updated_in_june
FROM warehouse.fact_claim
WHERE source_updated_at >= TIMESTAMPTZ '2026-06-01 00:00:00+07'
  AND source_updated_at <  TIMESTAMPTZ '2026-07-01 00:00:00+07';
