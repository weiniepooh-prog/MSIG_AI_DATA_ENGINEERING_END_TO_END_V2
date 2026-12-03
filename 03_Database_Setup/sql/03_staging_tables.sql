-- GENERATED from msig_de/contracts.py. raw_* = text landing copy; stg_* = typed, cleansed, per run.

CREATE TABLE IF NOT EXISTS staging.raw_agents (
    agent_id TEXT,
    agent_code TEXT,
    agent_name TEXT,
    region TEXT,
    branch_city TEXT,
    channel TEXT,
    hire_date TEXT,
    agent_status TEXT,
    created_at TEXT,
    updated_at TEXT,
    _run_id VARCHAR(80) NOT NULL, _extracted_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    _source_system VARCHAR(40) DEFAULT 'source_db');
CREATE INDEX IF NOT EXISTS ix_raw_agents_run ON staging.raw_agents (_run_id);
CREATE TABLE IF NOT EXISTS staging.stg_agents (
    agent_id INTEGER,
    agent_code VARCHAR(20),
    agent_name VARCHAR(120),
    region VARCHAR(40),
    branch_city VARCHAR(60),
    channel VARCHAR(30),
    hire_date DATE,
    agent_status VARCHAR(20),
    created_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ,
    _run_id VARCHAR(80) NOT NULL, _dq_status VARCHAR(12) DEFAULT 'VALID',
    _dq_issues TEXT, _is_duplicate BOOLEAN DEFAULT FALSE, _transformed_at TIMESTAMPTZ DEFAULT now(),
    PRIMARY KEY (_run_id, agent_id));

CREATE TABLE IF NOT EXISTS staging.raw_products (
    product_id TEXT,
    product_code TEXT,
    product_name TEXT,
    product_line TEXT,
    coverage_type TEXT,
    min_sum_assured TEXT,
    max_sum_assured TEXT,
    premium_rate TEXT,
    waiting_period_days TEXT,
    product_status TEXT,
    created_at TEXT,
    updated_at TEXT,
    _run_id VARCHAR(80) NOT NULL, _extracted_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    _source_system VARCHAR(40) DEFAULT 'source_db');
CREATE INDEX IF NOT EXISTS ix_raw_products_run ON staging.raw_products (_run_id);
CREATE TABLE IF NOT EXISTS staging.stg_products (
    product_id INTEGER,
    product_code VARCHAR(20),
    product_name VARCHAR(120),
    product_line VARCHAR(30),
    coverage_type VARCHAR(40),
    min_sum_assured NUMERIC(18,2),
    max_sum_assured NUMERIC(18,2),
    premium_rate NUMERIC(10,6),
    waiting_period_days INTEGER,
    product_status VARCHAR(20),
    created_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ,
    _run_id VARCHAR(80) NOT NULL, _dq_status VARCHAR(12) DEFAULT 'VALID',
    _dq_issues TEXT, _is_duplicate BOOLEAN DEFAULT FALSE, _transformed_at TIMESTAMPTZ DEFAULT now(),
    PRIMARY KEY (_run_id, product_id));

CREATE TABLE IF NOT EXISTS staging.raw_customers (
    customer_id TEXT,
    customer_code TEXT,
    full_name TEXT,
    national_id TEXT,
    date_of_birth TEXT,
    gender TEXT,
    email TEXT,
    phone_number TEXT,
    address_line TEXT,
    city TEXT,
    province TEXT,
    region TEXT,
    occupation TEXT,
    income_band TEXT,
    marital_status TEXT,
    registration_date TEXT,
    created_at TEXT,
    updated_at TEXT,
    _run_id VARCHAR(80) NOT NULL, _extracted_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    _source_system VARCHAR(40) DEFAULT 'source_db');
CREATE INDEX IF NOT EXISTS ix_raw_customers_run ON staging.raw_customers (_run_id);
CREATE TABLE IF NOT EXISTS staging.stg_customers (
    customer_id INTEGER,
    customer_code VARCHAR(20),
    full_name VARCHAR(120),
    national_id VARCHAR(20),
    date_of_birth DATE,
    gender VARCHAR(10),
    email VARCHAR(120),
    phone_number VARCHAR(20),
    address_line VARCHAR(200),
    city VARCHAR(60),
    province VARCHAR(60),
    region VARCHAR(40),
    occupation VARCHAR(60),
    income_band VARCHAR(20),
    marital_status VARCHAR(20),
    registration_date DATE,
    created_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ,
    _run_id VARCHAR(80) NOT NULL, _dq_status VARCHAR(12) DEFAULT 'VALID',
    _dq_issues TEXT, _is_duplicate BOOLEAN DEFAULT FALSE, _transformed_at TIMESTAMPTZ DEFAULT now(),
    PRIMARY KEY (_run_id, customer_id));

CREATE TABLE IF NOT EXISTS staging.raw_policies (
    policy_id TEXT,
    policy_number TEXT,
    customer_id TEXT,
    product_code TEXT,
    agent_id TEXT,
    application_date TEXT,
    issue_date TEXT,
    start_date TEXT,
    end_date TEXT,
    sum_assured TEXT,
    annual_premium TEXT,
    payment_frequency TEXT,
    policy_status TEXT,
    created_at TEXT,
    updated_at TEXT,
    _run_id VARCHAR(80) NOT NULL, _extracted_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    _source_system VARCHAR(40) DEFAULT 'source_db');
CREATE INDEX IF NOT EXISTS ix_raw_policies_run ON staging.raw_policies (_run_id);
CREATE TABLE IF NOT EXISTS staging.stg_policies (
    policy_id INTEGER,
    policy_number VARCHAR(30),
    customer_id INTEGER,
    product_code VARCHAR(20),
    agent_id INTEGER,
    application_date DATE,
    issue_date DATE,
    start_date DATE,
    end_date DATE,
    sum_assured NUMERIC(18,2),
    annual_premium NUMERIC(18,2),
    payment_frequency VARCHAR(20),
    policy_status VARCHAR(20),
    created_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ,
    _run_id VARCHAR(80) NOT NULL, _dq_status VARCHAR(12) DEFAULT 'VALID',
    _dq_issues TEXT, _is_duplicate BOOLEAN DEFAULT FALSE, _transformed_at TIMESTAMPTZ DEFAULT now(),
    PRIMARY KEY (_run_id, policy_id));

CREATE TABLE IF NOT EXISTS staging.raw_beneficiaries (
    beneficiary_id TEXT,
    policy_id TEXT,
    full_name TEXT,
    relationship TEXT,
    share_pct TEXT,
    date_of_birth TEXT,
    created_at TEXT,
    updated_at TEXT,
    _run_id VARCHAR(80) NOT NULL, _extracted_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    _source_system VARCHAR(40) DEFAULT 'source_db');
CREATE INDEX IF NOT EXISTS ix_raw_beneficiaries_run ON staging.raw_beneficiaries (_run_id);
CREATE TABLE IF NOT EXISTS staging.stg_beneficiaries (
    beneficiary_id INTEGER,
    policy_id INTEGER,
    full_name VARCHAR(120),
    relationship VARCHAR(20),
    share_pct NUMERIC(5,2),
    date_of_birth DATE,
    created_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ,
    _run_id VARCHAR(80) NOT NULL, _dq_status VARCHAR(12) DEFAULT 'VALID',
    _dq_issues TEXT, _is_duplicate BOOLEAN DEFAULT FALSE, _transformed_at TIMESTAMPTZ DEFAULT now(),
    PRIMARY KEY (_run_id, beneficiary_id));

CREATE TABLE IF NOT EXISTS staging.raw_premium_schedules (
    schedule_id TEXT,
    policy_id TEXT,
    installment_no TEXT,
    due_date TEXT,
    due_amount TEXT,
    schedule_status TEXT,
    created_at TEXT,
    updated_at TEXT,
    _run_id VARCHAR(80) NOT NULL, _extracted_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    _source_system VARCHAR(40) DEFAULT 'source_db');
CREATE INDEX IF NOT EXISTS ix_raw_premium_schedules_run ON staging.raw_premium_schedules (_run_id);
CREATE TABLE IF NOT EXISTS staging.stg_premium_schedules (
    schedule_id INTEGER,
    policy_id INTEGER,
    installment_no INTEGER,
    due_date DATE,
    due_amount NUMERIC(18,2),
    schedule_status VARCHAR(20),
    created_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ,
    _run_id VARCHAR(80) NOT NULL, _dq_status VARCHAR(12) DEFAULT 'VALID',
    _dq_issues TEXT, _is_duplicate BOOLEAN DEFAULT FALSE, _transformed_at TIMESTAMPTZ DEFAULT now(),
    PRIMARY KEY (_run_id, schedule_id));

CREATE TABLE IF NOT EXISTS staging.raw_premium_payments (
    payment_id TEXT,
    schedule_id TEXT,
    policy_id TEXT,
    payment_date TEXT,
    paid_amount TEXT,
    payment_method TEXT,
    payment_status TEXT,
    payment_reference TEXT,
    created_at TEXT,
    updated_at TEXT,
    _run_id VARCHAR(80) NOT NULL, _extracted_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    _source_system VARCHAR(40) DEFAULT 'source_db');
CREATE INDEX IF NOT EXISTS ix_raw_premium_payments_run ON staging.raw_premium_payments (_run_id);
CREATE TABLE IF NOT EXISTS staging.stg_premium_payments (
    payment_id INTEGER,
    schedule_id INTEGER,
    policy_id INTEGER,
    payment_date DATE,
    paid_amount NUMERIC(18,2),
    payment_method VARCHAR(30),
    payment_status VARCHAR(20),
    payment_reference VARCHAR(40),
    created_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ,
    _run_id VARCHAR(80) NOT NULL, _dq_status VARCHAR(12) DEFAULT 'VALID',
    _dq_issues TEXT, _is_duplicate BOOLEAN DEFAULT FALSE, _transformed_at TIMESTAMPTZ DEFAULT now(),
    PRIMARY KEY (_run_id, payment_id));

CREATE TABLE IF NOT EXISTS staging.raw_claims (
    claim_id TEXT,
    claim_number TEXT,
    policy_id TEXT,
    claim_type TEXT,
    incident_date TEXT,
    submission_date TEXT,
    claimed_amount TEXT,
    diagnosis_code TEXT,
    hospital_name TEXT,
    hospital_city TEXT,
    claim_status TEXT,
    created_at TEXT,
    updated_at TEXT,
    _run_id VARCHAR(80) NOT NULL, _extracted_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    _source_system VARCHAR(40) DEFAULT 'source_db');
CREATE INDEX IF NOT EXISTS ix_raw_claims_run ON staging.raw_claims (_run_id);
CREATE TABLE IF NOT EXISTS staging.stg_claims (
    claim_id INTEGER,
    claim_number VARCHAR(30),
    policy_id INTEGER,
    claim_type VARCHAR(30),
    incident_date DATE,
    submission_date DATE,
    claimed_amount NUMERIC(18,2),
    diagnosis_code VARCHAR(10),
    hospital_name VARCHAR(120),
    hospital_city VARCHAR(60),
    claim_status VARCHAR(20),
    created_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ,
    _run_id VARCHAR(80) NOT NULL, _dq_status VARCHAR(12) DEFAULT 'VALID',
    _dq_issues TEXT, _is_duplicate BOOLEAN DEFAULT FALSE, _transformed_at TIMESTAMPTZ DEFAULT now(),
    PRIMARY KEY (_run_id, claim_id));

CREATE TABLE IF NOT EXISTS staging.raw_claim_assessments (
    assessment_id TEXT,
    claim_id TEXT,
    assessor_code TEXT,
    assessment_date TEXT,
    assessed_amount TEXT,
    decision TEXT,
    decision_reason TEXT,
    created_at TEXT,
    updated_at TEXT,
    _run_id VARCHAR(80) NOT NULL, _extracted_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    _source_system VARCHAR(40) DEFAULT 'source_db');
CREATE INDEX IF NOT EXISTS ix_raw_claim_assessments_run ON staging.raw_claim_assessments (_run_id);
CREATE TABLE IF NOT EXISTS staging.stg_claim_assessments (
    assessment_id INTEGER,
    claim_id INTEGER,
    assessor_code VARCHAR(20),
    assessment_date DATE,
    assessed_amount NUMERIC(18,2),
    decision VARCHAR(20),
    decision_reason VARCHAR(60),
    created_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ,
    _run_id VARCHAR(80) NOT NULL, _dq_status VARCHAR(12) DEFAULT 'VALID',
    _dq_issues TEXT, _is_duplicate BOOLEAN DEFAULT FALSE, _transformed_at TIMESTAMPTZ DEFAULT now(),
    PRIMARY KEY (_run_id, assessment_id));

CREATE TABLE IF NOT EXISTS staging.raw_claim_settlements (
    settlement_id TEXT,
    claim_id TEXT,
    settlement_date TEXT,
    settled_amount TEXT,
    settlement_method TEXT,
    bank_account_number TEXT,
    created_at TEXT,
    updated_at TEXT,
    _run_id VARCHAR(80) NOT NULL, _extracted_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    _source_system VARCHAR(40) DEFAULT 'source_db');
CREATE INDEX IF NOT EXISTS ix_raw_claim_settlements_run ON staging.raw_claim_settlements (_run_id);
CREATE TABLE IF NOT EXISTS staging.stg_claim_settlements (
    settlement_id INTEGER,
    claim_id INTEGER,
    settlement_date DATE,
    settled_amount NUMERIC(18,2),
    settlement_method VARCHAR(30),
    bank_account_number VARCHAR(30),
    created_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ,
    _run_id VARCHAR(80) NOT NULL, _dq_status VARCHAR(12) DEFAULT 'VALID',
    _dq_issues TEXT, _is_duplicate BOOLEAN DEFAULT FALSE, _transformed_at TIMESTAMPTZ DEFAULT now(),
    PRIMARY KEY (_run_id, settlement_id));

CREATE TABLE IF NOT EXISTS staging.raw_claim_investigation_outcomes (
    claim_id TEXT,
    outcome_date TEXT,
    special_investigation_flag TEXT,
    outcome_category TEXT,
    created_at TEXT,
    updated_at TEXT,
    _run_id VARCHAR(80) NOT NULL, _extracted_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    _source_system VARCHAR(40) DEFAULT 'source_db');
CREATE INDEX IF NOT EXISTS ix_raw_claim_investigation_outcomes_run ON staging.raw_claim_investigation_outcomes (_run_id);
CREATE TABLE IF NOT EXISTS staging.stg_claim_investigation_outcomes (
    claim_id INTEGER,
    outcome_date DATE,
    special_investigation_flag SMALLINT,
    outcome_category VARCHAR(40),
    created_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ,
    _run_id VARCHAR(80) NOT NULL, _dq_status VARCHAR(12) DEFAULT 'VALID',
    _dq_issues TEXT, _is_duplicate BOOLEAN DEFAULT FALSE, _transformed_at TIMESTAMPTZ DEFAULT now(),
    PRIMARY KEY (_run_id, claim_id));

CREATE TABLE IF NOT EXISTS staging.quarantine (
    quarantine_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, run_id VARCHAR(80) NOT NULL,
    table_name VARCHAR(60) NOT NULL, record_pk BIGINT, rule_id VARCHAR(80) NOT NULL, severity VARCHAR(10) NOT NULL,
    reason TEXT, record_payload JSONB, quarantined_at TIMESTAMPTZ DEFAULT now(),
    review_status VARCHAR(20) DEFAULT 'PENDING_REVIEW', resolved_at TIMESTAMPTZ,
    UNIQUE (run_id, table_name, record_pk, rule_id));
CREATE TABLE IF NOT EXISTS staging.enriched_claims (
    run_id VARCHAR(80) NOT NULL, claim_id INTEGER NOT NULL, claimed_amount NUMERIC(18,2), coverage_ratio DOUBLE PRECISION,
    policy_tenure_days INTEGER, prior_claim_count INTEGER, claims_last_365d INTEGER, late_payment_ratio DOUBLE PRECISION,
    missed_payment_count INTEGER, claim_risk_score NUMERIC(6,4), claim_risk_category VARCHAR(10),
    model_version VARCHAR(40), inference_timestamp TIMESTAMPTZ, PRIMARY KEY (run_id, claim_id));
CREATE TABLE IF NOT EXISTS staging.elt_claims_clean (
    claim_id INTEGER PRIMARY KEY, claim_number VARCHAR(30), policy_id INTEGER, claim_type VARCHAR(30),
    incident_date DATE, submission_date DATE, claimed_amount NUMERIC(18,2), claim_status VARCHAR(20),
    is_valid BOOLEAN, validation_note TEXT, _run_id VARCHAR(80));