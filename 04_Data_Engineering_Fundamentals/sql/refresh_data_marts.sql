-- ELT inside PostgreSQL: data marts are rebuilt from the star schema with set-based SQL.
-- Business definitions:
--   approval_rate      = approved-or-settled claims / decided claims (APPROVED+SETTLED+REJECTED)
--   avg_days_to_settle = mean(settlement_date - submission_date) for SETTLED claims
--   collection_rate    = amount collected (successful payments) / amount due, by due month
--   lapse_rate         = lapsed policies / total policies
--   loss_ratio         = settled claim amount / premium collected (same product & agent region, all time)
-- Grain safety: each mart aggregates ONE fact at its own grain, then joins small dimensions only,
-- so there is no fact-to-fact join (which would multiply rows and double count).

TRUNCATE warehouse.mart_claims_monthly;
INSERT INTO warehouse.mart_claims_monthly
SELECT d.year_month, p.product_line, p.product_code, COALESCE(c.region, 'UNKNOWN') AS region,
       count(*)                                                        AS claim_count,
       count(*) FILTER (WHERE f.claim_status = 'SETTLED')              AS settled_count,
       count(*) FILTER (WHERE f.claim_status = 'REJECTED')             AS rejected_count,
       sum(f.claimed_amount)                                           AS total_claimed,
       COALESCE(sum(f.settled_amount), 0)                              AS total_settled,
       round(count(*) FILTER (WHERE f.claim_status IN ('APPROVED','SETTLED'))::numeric
             / NULLIF(count(*) FILTER (WHERE f.claim_status IN ('APPROVED','SETTLED','REJECTED')), 0), 4),
       round(avg(f.days_to_settle) FILTER (WHERE f.claim_status = 'SETTLED'), 2),
       count(*) FILTER (WHERE f.claim_risk_category = 'HIGH'),
       now()
FROM warehouse.fact_claim f
JOIN warehouse.dim_date d     ON d.date_key = f.submission_date_key
JOIN warehouse.dim_product p  ON p.product_key = f.product_key
JOIN warehouse.dim_customer c ON c.customer_key = f.customer_key
GROUP BY d.year_month, p.product_line, p.product_code, COALESCE(c.region, 'UNKNOWN');

TRUNCATE warehouse.mart_premium_collection_monthly;
INSERT INTO warehouse.mart_premium_collection_monthly
WITH paid AS (   -- one row per schedule: did a SUCCESS payment exist? (pre-aggregate to avoid fan-out)
    SELECT schedule_id, sum(paid_amount) AS paid_amount, max(days_late) AS days_late
    FROM warehouse.fact_premium_payment WHERE payment_status = 'SUCCESS' GROUP BY schedule_id)
SELECT d.year_month, p.product_code, pol.payment_frequency,
       count(*), sum(s.due_amount), count(paid.schedule_id), COALESCE(sum(paid.paid_amount), 0),
       round(COALESCE(sum(paid.paid_amount), 0) / NULLIF(sum(s.due_amount), 0), 4),
       round(avg(paid.days_late), 2), now()
FROM warehouse.fact_premium_schedule s
JOIN warehouse.dim_date d     ON d.date_key = s.due_date_key
JOIN warehouse.dim_policy pol ON pol.policy_key = s.policy_key
JOIN warehouse.dim_product p  ON p.product_key = s.product_key
LEFT JOIN paid ON paid.schedule_id = s.schedule_id
WHERE s.schedule_status <> 'PENDING'
GROUP BY d.year_month, p.product_code, pol.payment_frequency;

TRUNCATE warehouse.mart_policy_performance;
INSERT INTO warehouse.mart_policy_performance
WITH pol AS (
    SELECT p.product_code, p.product_line, COALESCE(a.region, 'UNKNOWN') AS agent_region, dp.policy_key, dp.policy_status
    FROM warehouse.dim_policy dp
    JOIN warehouse.dim_product p ON p.product_key = dp.product_key
    LEFT JOIN warehouse.dim_agent a ON a.agent_key = dp.agent_key),
prem AS (SELECT policy_key, sum(paid_amount) AS collected FROM warehouse.fact_premium_payment
         WHERE payment_status = 'SUCCESS' GROUP BY policy_key),
clm AS  (SELECT policy_key, sum(settled_amount) AS settled FROM warehouse.fact_claim
         WHERE claim_status = 'SETTLED' GROUP BY policy_key)
SELECT pol.product_code, min(pol.product_line), pol.agent_region,
       count(*), count(*) FILTER (WHERE policy_status = 'ACTIVE'), count(*) FILTER (WHERE policy_status = 'LAPSED'),
       round(count(*) FILTER (WHERE policy_status = 'LAPSED')::numeric / count(*), 4),
       COALESCE(sum(prem.collected), 0), COALESCE(sum(clm.settled), 0),
       round(COALESCE(sum(clm.settled), 0) / NULLIF(sum(prem.collected), 0), 4), now()
FROM pol LEFT JOIN prem USING (policy_key) LEFT JOIN clm USING (policy_key)
GROUP BY pol.product_code, pol.agent_region;
