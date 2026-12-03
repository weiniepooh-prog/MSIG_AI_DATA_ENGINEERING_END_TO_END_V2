-- ============================================================================================
-- BigQuery GoogleSQL — REFERENCE ONLY, NOT EXECUTED (no authorized GCP project/billing used).
-- Tables would be `project.dataset.table`; types: INT64, NUMERIC/BIGNUMERIC, DATE, TIMESTAMP.
-- ============================================================================================

-- dates_month_range: DATE literal; partition-pruning works best on a DATE partition column
SELECT d.year_month, COUNT(*) AS claims
FROM `proj.warehouse.fact_claim` f JOIN `proj.warehouse.dim_date` d ON d.date_key = f.submission_date_key
WHERE d.full_date >= DATE '2026-03-01' AND d.full_date < DATE '2026-04-01'
GROUP BY d.year_month;

-- dates_arithmetic: PARSE_DATE, DATE_SUB, DATE_TRUNC, EXTRACT(DAYOFWEEK) (1 = Sunday!)
SELECT PARSE_DATE('%Y%m%d', CAST(MAX(submission_date_key) AS STRING))                               AS latest_submission,
       DATE_SUB(PARSE_DATE('%Y%m%d', CAST(MAX(submission_date_key) AS STRING)), INTERVAL 30 DAY)    AS minus_30_days,
       DATE_TRUNC(PARSE_DATE('%Y%m%d', CAST(MAX(submission_date_key) AS STRING)), MONTH)            AS month_start
FROM `proj.warehouse.fact_claim`;

-- null_handling: IFNULL/COALESCE, SAFE_DIVIDE, IS DISTINCT FROM is supported
SELECT COUNTIF(decision IS DISTINCT FROM 'REJECTED') AS not_rejected,
       SUM(IFNULL(settled_amount, 0)) AS settled_total,
       ROUND(SAFE_DIVIDE(SUM(settled_amount), SUM(claimed_amount)), 4) AS payout_ratio
FROM `proj.warehouse.fact_claim`;

-- pagination: LIMIT/OFFSET exists but scans/bills the full result; prefer keyset or exported tables
SELECT claim_id, claimed_amount FROM `proj.warehouse.fact_claim` WHERE claim_id > 1000 ORDER BY claim_id LIMIT 5;

-- naming: backticks for identifiers; case-insensitive column names, case-sensitive table names (default)
SELECT product_code AS ProductCode FROM `proj.warehouse.dim_product` LIMIT 3;

-- type_conversion: CAST / SAFE_CAST (returns NULL instead of error), FORMAT
SELECT CAST(claimed_amount AS INT64) AS amount_int, SAFE_CAST('12x' AS NUMERIC) AS bad_cast_is_null,
       FORMAT('%\'d', CAST(claimed_amount AS INT64)) AS amount_text
FROM `proj.warehouse.fact_claim` LIMIT 3;

-- aggregation: COUNTIF; APPROX_QUANTILES for cheap percentiles (PERCENTILE_CONT is analytic-only)
SELECT p.product_line, COUNT(*) AS claims, COUNTIF(f.claim_status = 'SETTLED') AS settled,
       APPROX_QUANTILES(f.claimed_amount, 100)[OFFSET(50)] AS approx_median
FROM `proj.warehouse.fact_claim` f JOIN `proj.warehouse.dim_product` p USING (product_key)
GROUP BY p.product_line;

-- window functions: ANSI syntax; QUALIFY filters on window results
SELECT year_month, product_line, claims,
       RANK() OVER (PARTITION BY year_month ORDER BY claims DESC) AS rank_in_month
FROM monthly_claims
QUALIFY rank_in_month <= 3;
