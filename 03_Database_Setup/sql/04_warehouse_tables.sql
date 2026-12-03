-- Star schema. Grain definitions:
--   fact_claim             : ONE row per unique claim (claim_number deduplicated; latest version wins)
--   fact_premium_payment   : ONE row per successful/failed payment transaction (payment_reference deduplicated)
--   fact_premium_schedule  : ONE row per premium installment due (needed for collection-rate; unpaid rows exist)
-- Dimensions are SCD Type 1 (overwrite) for simplicity; dim keys are surrogate identity columns.
CREATE TABLE IF NOT EXISTS warehouse.dim_date (
    date_key INTEGER PRIMARY KEY, full_date DATE NOT NULL UNIQUE, year SMALLINT, quarter SMALLINT,
    month SMALLINT, month_name VARCHAR(10), year_month CHAR(7), day_of_month SMALLINT,
    day_of_week SMALLINT, day_name VARCHAR(10), is_weekend BOOLEAN, week_of_year SMALLINT);

CREATE TABLE IF NOT EXISTS warehouse.dim_customer (
    customer_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id INTEGER NOT NULL UNIQUE,
    customer_pseudo_id VARCHAR(40) NOT NULL,          -- HMAC pseudonym, safe join key for analytics
    customer_code VARCHAR(20), full_name VARCHAR(120), email VARCHAR(120), phone_number VARCHAR(20),  -- RESTRICTED
    gender VARCHAR(10), birth_year SMALLINT, age_band VARCHAR(10), city VARCHAR(60), province VARCHAR(60),
    region VARCHAR(40), occupation VARCHAR(60), income_band VARCHAR(20), registration_date DATE,
    is_duplicate_suspect BOOLEAN DEFAULT FALSE, source_updated_at TIMESTAMPTZ, loaded_run_id VARCHAR(80),
    loaded_at TIMESTAMPTZ DEFAULT now());

CREATE TABLE IF NOT EXISTS warehouse.dim_product (
    product_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, product_id INTEGER NOT NULL UNIQUE,
    product_code VARCHAR(20) NOT NULL UNIQUE, product_name VARCHAR(120), product_line VARCHAR(30),
    coverage_type VARCHAR(40), min_sum_assured NUMERIC(18,2), max_sum_assured NUMERIC(18,2),
    waiting_period_days INTEGER, product_status VARCHAR(20), source_updated_at TIMESTAMPTZ,
    loaded_run_id VARCHAR(80), loaded_at TIMESTAMPTZ DEFAULT now());

CREATE TABLE IF NOT EXISTS warehouse.dim_agent (
    agent_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, agent_id INTEGER NOT NULL UNIQUE,
    agent_code VARCHAR(20), region VARCHAR(40), branch_city VARCHAR(60), channel VARCHAR(30),
    hire_date DATE, agent_status VARCHAR(20), source_updated_at TIMESTAMPTZ, loaded_run_id VARCHAR(80),
    loaded_at TIMESTAMPTZ DEFAULT now());

CREATE TABLE IF NOT EXISTS warehouse.dim_policy (
    policy_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, policy_id INTEGER NOT NULL UNIQUE,
    policy_number VARCHAR(30) NOT NULL, customer_key BIGINT REFERENCES warehouse.dim_customer(customer_key),
    product_key BIGINT REFERENCES warehouse.dim_product(product_key),
    agent_key BIGINT REFERENCES warehouse.dim_agent(agent_key),
    issue_date DATE, start_date DATE, end_date DATE, sum_assured NUMERIC(18,2), annual_premium NUMERIC(18,2),
    payment_frequency VARCHAR(20), policy_status VARCHAR(20), source_updated_at TIMESTAMPTZ,
    loaded_run_id VARCHAR(80), loaded_at TIMESTAMPTZ DEFAULT now());

CREATE TABLE IF NOT EXISTS warehouse.fact_claim (
    claim_id INTEGER PRIMARY KEY,                       -- degenerate key (surviving record after dedup)
    claim_number VARCHAR(30) NOT NULL UNIQUE,           -- business key => prevents double counting
    policy_key BIGINT NOT NULL REFERENCES warehouse.dim_policy(policy_key),
    customer_key BIGINT NOT NULL REFERENCES warehouse.dim_customer(customer_key),
    product_key BIGINT NOT NULL REFERENCES warehouse.dim_product(product_key),
    agent_key BIGINT REFERENCES warehouse.dim_agent(agent_key),
    submission_date_key INTEGER NOT NULL REFERENCES warehouse.dim_date(date_key),
    incident_date_key INTEGER REFERENCES warehouse.dim_date(date_key),
    claim_type VARCHAR(30), claim_status VARCHAR(20), diagnosis_group CHAR(1),   -- first ICD letter only
    claimed_amount NUMERIC(18,2) NOT NULL, assessed_amount NUMERIC(18,2), settled_amount NUMERIC(18,2),
    decision VARCHAR(20), assessment_date DATE, settlement_date DATE, days_to_settle INTEGER,
    arrival_lag_days INTEGER, is_late_arrival BOOLEAN,
    claim_risk_score NUMERIC(6,4), claim_risk_category VARCHAR(10), risk_model_version VARCHAR(40),
    risk_inference_timestamp TIMESTAMPTZ,
    source_updated_at TIMESTAMPTZ, loaded_run_id VARCHAR(80), loaded_at TIMESTAMPTZ DEFAULT now());

CREATE TABLE IF NOT EXISTS warehouse.fact_premium_payment (
    payment_id INTEGER PRIMARY KEY, payment_reference VARCHAR(40) NOT NULL UNIQUE,
    policy_key BIGINT NOT NULL REFERENCES warehouse.dim_policy(policy_key),
    customer_key BIGINT NOT NULL REFERENCES warehouse.dim_customer(customer_key),
    product_key BIGINT NOT NULL REFERENCES warehouse.dim_product(product_key),
    schedule_id INTEGER, payment_date_key INTEGER REFERENCES warehouse.dim_date(date_key),
    due_date_key INTEGER REFERENCES warehouse.dim_date(date_key),
    paid_amount NUMERIC(18,2) NOT NULL, due_amount NUMERIC(18,2), days_late INTEGER,
    payment_method VARCHAR(30), payment_status VARCHAR(20),
    source_updated_at TIMESTAMPTZ, loaded_run_id VARCHAR(80), loaded_at TIMESTAMPTZ DEFAULT now());

CREATE TABLE IF NOT EXISTS warehouse.fact_premium_schedule (
    schedule_id INTEGER PRIMARY KEY, policy_key BIGINT NOT NULL REFERENCES warehouse.dim_policy(policy_key),
    product_key BIGINT NOT NULL REFERENCES warehouse.dim_product(product_key),
    installment_no INTEGER, due_date_key INTEGER REFERENCES warehouse.dim_date(date_key),
    due_amount NUMERIC(18,2), schedule_status VARCHAR(20),
    source_updated_at TIMESTAMPTZ, loaded_run_id VARCHAR(80), loaded_at TIMESTAMPTZ DEFAULT now());

CREATE INDEX IF NOT EXISTS ix_fact_claim_sub_date ON warehouse.fact_claim (submission_date_key);
CREATE INDEX IF NOT EXISTS ix_fact_claim_product ON warehouse.fact_claim (product_key);
CREATE INDEX IF NOT EXISTS ix_fact_claim_policy ON warehouse.fact_claim (policy_key);
CREATE INDEX IF NOT EXISTS ix_fact_pay_policy ON warehouse.fact_premium_payment (policy_key);
CREATE INDEX IF NOT EXISTS ix_fact_pay_date ON warehouse.fact_premium_payment (payment_date_key);
CREATE INDEX IF NOT EXISTS ix_fact_sched_due ON warehouse.fact_premium_schedule (due_date_key);

-- Data marts (refreshed by ELT SQL in 04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql)
CREATE TABLE IF NOT EXISTS warehouse.mart_claims_monthly (
    year_month CHAR(7), product_line VARCHAR(30), product_code VARCHAR(20), region VARCHAR(40),
    claim_count INTEGER, settled_count INTEGER, rejected_count INTEGER, total_claimed NUMERIC(20,2),
    total_settled NUMERIC(20,2), approval_rate NUMERIC(6,4), avg_days_to_settle NUMERIC(8,2),
    high_risk_count INTEGER, refreshed_at TIMESTAMPTZ DEFAULT now(),
    PRIMARY KEY (year_month, product_code, region));
CREATE TABLE IF NOT EXISTS warehouse.mart_premium_collection_monthly (
    year_month CHAR(7), product_code VARCHAR(20), payment_frequency VARCHAR(20),
    installments_due INTEGER, amount_due NUMERIC(20,2), installments_paid INTEGER, amount_collected NUMERIC(20,2),
    collection_rate NUMERIC(6,4), avg_days_late NUMERIC(8,2), refreshed_at TIMESTAMPTZ DEFAULT now(),
    PRIMARY KEY (year_month, product_code, payment_frequency));
CREATE TABLE IF NOT EXISTS warehouse.mart_policy_performance (
    product_code VARCHAR(20), product_line VARCHAR(30), agent_region VARCHAR(40),
    policies_total INTEGER, policies_active INTEGER, policies_lapsed INTEGER, lapse_rate NUMERIC(6,4),
    premium_collected NUMERIC(20,2), claims_settled NUMERIC(20,2), loss_ratio NUMERIC(8,4),
    refreshed_at TIMESTAMPTZ DEFAULT now(), PRIMARY KEY (product_code, agent_region));
