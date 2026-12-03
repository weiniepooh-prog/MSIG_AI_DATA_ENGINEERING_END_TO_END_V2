-- PostgreSQL 16 — EXECUTED and verified by step06d_run_dialect_examples.py (role msig_analyst, read-only).
-- Each example starts with "-- name: <id>".

-- name: dates_month_range
-- Dates: half-open month range on a DATE + calendar attributes from dim_date
SELECT d.year_month, count(*) AS claims
FROM warehouse.fact_claim f JOIN warehouse.dim_date d ON d.date_key = f.submission_date_key
WHERE d.full_date >= DATE '2026-03-01' AND d.full_date < DATE '2026-04-01'
GROUP BY d.year_month;

-- name: dates_arithmetic
-- Dates: interval arithmetic, date_trunc, extract, key <-> date conversion
SELECT to_date(max(submission_date_key)::text, 'YYYYMMDD')                      AS latest_submission,
       to_date(max(submission_date_key)::text, 'YYYYMMDD') - INTERVAL '30 days' AS minus_30_days,
       date_trunc('month', to_date(max(submission_date_key)::text, 'YYYYMMDD'))::date AS month_start,
       extract(isodow FROM to_date(max(submission_date_key)::text, 'YYYYMMDD'))  AS iso_weekday
FROM warehouse.fact_claim;

-- name: null_handling
-- NULL: COALESCE, NULLIF (safe division), IS DISTINCT FROM
SELECT count(*) FILTER (WHERE decision IS DISTINCT FROM 'REJECTED') AS not_rejected,
       sum(COALESCE(settled_amount, 0))                             AS settled_total,
       round(sum(settled_amount) / NULLIF(sum(claimed_amount), 0), 4) AS payout_ratio
FROM warehouse.fact_claim;

-- name: pagination_keyset
-- Pagination: keyset (seek) pagination is stable and index-friendly; OFFSET shown for comparison
SELECT claim_id, claimed_amount FROM warehouse.fact_claim
WHERE claim_id > 1000 ORDER BY claim_id LIMIT 5;

-- name: pagination_offset
SELECT claim_id, claimed_amount FROM warehouse.fact_claim ORDER BY claim_id LIMIT 5 OFFSET 10;

-- name: naming_quoting
-- Naming: unquoted identifiers fold to lower case; double quotes preserve case (avoid in models)
SELECT product_code AS "ProductCode", product_line AS product_line_lower FROM warehouse.dim_product ORDER BY 1 LIMIT 3;

-- name: type_conversion
-- Type conversion: CAST, :: shorthand, numeric rounding, text formatting
SELECT CAST(claimed_amount AS BIGINT)            AS amount_bigint,
       claimed_amount::numeric(18, 0)              AS amount_numeric,
       to_char(claimed_amount, 'FM999,999,999,990') AS amount_text,
       submission_date_key::text                    AS key_text
FROM warehouse.fact_claim ORDER BY claim_id LIMIT 3;

-- name: aggregation_filter
-- Aggregation: FILTER clause, conditional counts, percentile (ordered-set aggregate)
SELECT p.product_line, count(*) AS claims,
       count(*) FILTER (WHERE f.claim_status = 'SETTLED') AS settled,
       percentile_cont(0.5) WITHIN GROUP (ORDER BY f.claimed_amount) AS median_amount
FROM warehouse.fact_claim f JOIN warehouse.dim_product p USING (product_key)
GROUP BY p.product_line ORDER BY p.product_line;

-- name: window_functions
-- Window functions: ranking, running total, moving average
SELECT year_month, product_line, claims,
       rank() OVER (PARTITION BY year_month ORDER BY claims DESC)                     AS rank_in_month,
       sum(claims) OVER (PARTITION BY product_line ORDER BY year_month)               AS running_claims,
       round(avg(claims) OVER (PARTITION BY product_line ORDER BY year_month
                               ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 1)          AS moving_avg_3m
FROM (SELECT d.year_month, p.product_line, count(*) AS claims
      FROM warehouse.fact_claim f JOIN warehouse.dim_date d ON d.date_key = f.submission_date_key
      JOIN warehouse.dim_product p USING (product_key) GROUP BY 1, 2) m
ORDER BY year_month, rank_in_month LIMIT 12;
