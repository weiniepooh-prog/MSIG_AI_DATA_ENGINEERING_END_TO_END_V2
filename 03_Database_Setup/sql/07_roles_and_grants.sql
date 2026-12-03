-- Least-privilege application roles (NOLOGIN group roles; real users/service accounts are granted
-- membership). Re-runnable. Roles are cluster-wide on PostgreSQL, hence the msig_ prefix.
DO $$
DECLARE r TEXT;
BEGIN
  FOREACH r IN ARRAY ARRAY['msig_source_reader','msig_staging_processor','msig_publisher','msig_analyst',
                           'msig_monitoring_viewer','msig_governance_reviewer','msig_metadata_preparer'] LOOP
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = r) THEN
      EXECUTE format('CREATE ROLE %I NOLOGIN', r);
    END IF;
  END LOOP;
END $$;
-- allow the current (owner/admin) user to SET ROLE into application roles for demos & tasks
DO $$
DECLARE r TEXT;
BEGIN
  FOREACH r IN ARRAY ARRAY['msig_source_reader','msig_staging_processor','msig_publisher','msig_analyst',
                           'msig_monitoring_viewer','msig_governance_reviewer','msig_metadata_preparer'] LOOP
    EXECUTE format('GRANT %I TO %I', r, current_user);
  END LOOP;
END $$;

-- Reset (idempotent re-application)
REVOKE ALL ON ALL TABLES IN SCHEMA source, staging, warehouse, monitoring, governance
  FROM msig_source_reader, msig_staging_processor, msig_publisher, msig_analyst,
       msig_monitoring_viewer, msig_governance_reviewer, msig_metadata_preparer;

-- 1) source reader: read the operational source only
GRANT USAGE ON SCHEMA source TO msig_source_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA source TO msig_source_reader;

-- 2) staging processor: read source, read/write staging, write run telemetry, read warehouse lookups
GRANT USAGE ON SCHEMA source, staging, monitoring, warehouse TO msig_staging_processor;
GRANT SELECT ON ALL TABLES IN SCHEMA source TO msig_staging_processor;
GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE ON ALL TABLES IN SCHEMA staging TO msig_staging_processor;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA monitoring TO msig_staging_processor;
GRANT SELECT ON ALL TABLES IN SCHEMA warehouse TO msig_staging_processor;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA staging, monitoring TO msig_staging_processor;
GRANT USAGE ON SCHEMA governance TO msig_staging_processor;
GRANT SELECT ON governance.model_registry, governance.column_classification TO msig_staging_processor;
GRANT INSERT ON governance.audit_log, governance.human_review, governance.llm_interactions TO msig_staging_processor;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA governance TO msig_staging_processor;

-- 3) publisher: read staging, write warehouse, write telemetry. NO access to source.
GRANT USAGE ON SCHEMA staging, warehouse, monitoring TO msig_publisher;
GRANT SELECT ON ALL TABLES IN SCHEMA staging TO msig_publisher;
GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE ON ALL TABLES IN SCHEMA warehouse TO msig_publisher;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA monitoring TO msig_publisher;  -- DELETE: idempotent per-run rewrite of reconciliation rows
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA warehouse, monitoring TO msig_publisher;

-- 4) analyst: warehouse facts/marts + NON-PII columns of dim_customer + approved masked views only
GRANT USAGE ON SCHEMA warehouse TO msig_analyst;
GRANT SELECT ON warehouse.dim_date, warehouse.dim_product, warehouse.dim_agent, warehouse.dim_policy,
               warehouse.fact_claim, warehouse.fact_premium_payment, warehouse.fact_premium_schedule,
               warehouse.mart_claims_monthly, warehouse.mart_premium_collection_monthly,
               warehouse.mart_policy_performance TO msig_analyst;
GRANT SELECT (customer_key, customer_pseudo_id, gender, birth_year, age_band, city, province, region,
              occupation, income_band, registration_date) ON warehouse.dim_customer TO msig_analyst;

-- 5) monitoring viewer: telemetry only (used by exporter / Grafana)
GRANT USAGE ON SCHEMA monitoring TO msig_monitoring_viewer;
GRANT SELECT ON ALL TABLES IN SCHEMA monitoring TO msig_monitoring_viewer;

-- 6) governance reviewer: governance + telemetry + quarantine review; can decide human reviews
GRANT USAGE ON SCHEMA governance, monitoring, staging TO msig_governance_reviewer;
GRANT SELECT ON ALL TABLES IN SCHEMA governance, monitoring TO msig_governance_reviewer;
GRANT SELECT, UPDATE (review_status, resolved_at) ON staging.quarantine TO msig_governance_reviewer;
GRANT UPDATE (status, reviewer, decision_notes, decided_at) ON governance.human_review TO msig_governance_reviewer;
GRANT UPDATE (review_status) ON monitoring.anomaly_results TO msig_governance_reviewer;
GRANT UPDATE (status, resolved_at) ON monitoring.incidents TO msig_governance_reviewer;
GRANT INSERT ON governance.audit_log TO msig_governance_reviewer;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA governance TO msig_governance_reviewer;

-- 7) metadata preparer: schema USAGE only. Can read catalog metadata (pg_catalog) but NOT table rows.
GRANT USAGE ON SCHEMA source, warehouse TO msig_metadata_preparer;

-- Approved masked views (security barrier; owner rights used, so analysts never touch raw PII columns)
CREATE OR REPLACE VIEW warehouse.v_customer_masked WITH (security_barrier = true) AS
SELECT customer_key, customer_pseudo_id,
       left(full_name, 1) || '***'                                      AS full_name_masked,
       CASE WHEN email LIKE '%@%' THEN left(email, 1) || '***@' || split_part(email, '@', 2) END AS email_masked,
       CASE WHEN length(phone_number) >= 6 THEN left(phone_number, 4) || '****' || right(phone_number, 2) END AS phone_masked,
       gender, age_band, city, province, region, income_band
FROM warehouse.dim_customer;

CREATE OR REPLACE VIEW warehouse.v_claims_analyst WITH (security_barrier = true) AS
SELECT f.claim_number, c.customer_pseudo_id, p.product_code, p.product_line, c.region,
       d.full_date AS submission_date, f.claim_type, f.claim_status, f.claimed_amount, f.settled_amount,
       f.days_to_settle, f.claim_risk_category
FROM warehouse.fact_claim f
JOIN warehouse.dim_customer c ON c.customer_key = f.customer_key
JOIN warehouse.dim_product p ON p.product_key = f.product_key
JOIN warehouse.dim_date d ON d.date_key = f.submission_date_key;

GRANT SELECT ON warehouse.v_customer_masked, warehouse.v_claims_analyst TO msig_analyst;

-- Aggregate-only view for observability: the exporter sees counts, never quarantined record payloads (PII)
CREATE OR REPLACE VIEW monitoring.v_quarantine_counts AS
SELECT table_name, review_status, count(*) AS records FROM staging.quarantine GROUP BY 1, 2;
GRANT SELECT ON monitoring.v_quarantine_counts TO msig_monitoring_viewer, msig_governance_reviewer;
-- exporter needs only status/type of human reviews (no free-text notes)
GRANT USAGE ON SCHEMA governance TO msig_monitoring_viewer;
GRANT SELECT (review_id, item_type, status, requested_at, decided_at) ON governance.human_review TO msig_monitoring_viewer;
