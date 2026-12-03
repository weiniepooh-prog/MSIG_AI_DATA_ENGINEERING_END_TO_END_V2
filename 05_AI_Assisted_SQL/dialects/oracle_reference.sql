-- ============================================================================================
-- Oracle SQL (19c+) — REFERENCE ONLY, NOT EXECUTED in this project (no Oracle instance available).
-- Same business intent as postgresql_examples.sql. Verify on an authorized Oracle environment.
-- ============================================================================================

-- dates_month_range: DATE literal + half-open range
SELECT d.year_month, COUNT(*) AS claims
FROM warehouse.fact_claim f JOIN warehouse.dim_date d ON d.date_key = f.submission_date_key
WHERE d.full_date >= DATE '2026-03-01' AND d.full_date < DATE '2026-04-01'
GROUP BY d.year_month;

-- dates_arithmetic: TO_DATE, date - number (days), TRUNC(date,'MM'), TO_CHAR(date,'D') is NLS-dependent
SELECT TO_DATE(TO_CHAR(MAX(submission_date_key)), 'YYYYMMDD')              AS latest_submission,
       TO_DATE(TO_CHAR(MAX(submission_date_key)), 'YYYYMMDD') - 30         AS minus_30_days,
       TRUNC(TO_DATE(TO_CHAR(MAX(submission_date_key)), 'YYYYMMDD'), 'MM') AS month_start
FROM warehouse.fact_claim;

-- null_handling: NVL / COALESCE, NULLIF; NOTE: Oracle treats '' (empty string) as NULL
SELECT COUNT(CASE WHEN decision IS NULL OR decision <> 'REJECTED' THEN 1 END) AS not_rejected,
       SUM(NVL(settled_amount, 0)) AS settled_total,
       ROUND(SUM(settled_amount) / NULLIF(SUM(claimed_amount), 0), 4) AS payout_ratio
FROM warehouse.fact_claim;

-- pagination: OFFSET ... FETCH (12c+); keyset pagination works the same way
SELECT claim_id, claimed_amount FROM warehouse.fact_claim
ORDER BY claim_id OFFSET 10 ROWS FETCH NEXT 5 ROWS ONLY;

-- naming: unquoted identifiers fold to UPPER case; max identifier length 128 (12.2+)
SELECT product_code AS "ProductCode" FROM warehouse.dim_product FETCH FIRST 3 ROWS ONLY;

-- type_conversion: CAST, TO_NUMBER, TO_CHAR with format model
SELECT CAST(claimed_amount AS NUMBER(18)) AS amount_num,
       TO_CHAR(claimed_amount, 'FM999G999G999G990') AS amount_text
FROM warehouse.fact_claim FETCH FIRST 3 ROWS ONLY;

-- aggregation: no FILTER clause -> use CASE inside the aggregate; MEDIAN() / PERCENTILE_CONT
SELECT p.product_line, COUNT(*) AS claims,
       COUNT(CASE WHEN f.claim_status = 'SETTLED' THEN 1 END) AS settled,
       PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY f.claimed_amount) AS median_amount
FROM warehouse.fact_claim f JOIN warehouse.dim_product p ON p.product_key = f.product_key
GROUP BY p.product_line;

-- window functions: identical ANSI syntax (RANK, SUM OVER, ROWS BETWEEN)
SELECT year_month, product_line, claims,
       RANK() OVER (PARTITION BY year_month ORDER BY claims DESC) AS rank_in_month,
       AVG(claims) OVER (PARTITION BY product_line ORDER BY year_month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS ma3
FROM monthly_claims;  -- assume an equivalent inline view
