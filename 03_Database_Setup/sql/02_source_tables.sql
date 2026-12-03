-- GENERATED from msig_de/contracts.py by 03_Database_Setup/step02_create_database_schema.py
-- Source = simulated operational system (synthetic).

CREATE TABLE IF NOT EXISTS source.agents (
    agent_id INTEGER NOT NULL,
    agent_code VARCHAR(20) NOT NULL,
    agent_name VARCHAR(120),
    region VARCHAR(40),
    branch_city VARCHAR(60),
    channel VARCHAR(30),
    hire_date DATE,
    agent_status VARCHAR(20),
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT pk_agents PRIMARY KEY (agent_id)
);
COMMENT ON TABLE source.agents IS 'Insurance sales agents (synthetic).';
CREATE INDEX IF NOT EXISTS ix_agents_updated_at_pk ON source.agents (updated_at, agent_id);

CREATE TABLE IF NOT EXISTS source.products (
    product_id INTEGER NOT NULL,
    product_code VARCHAR(20) NOT NULL,
    product_name VARCHAR(120) NOT NULL,
    product_line VARCHAR(30) NOT NULL,
    coverage_type VARCHAR(40),
    min_sum_assured NUMERIC(18,2),
    max_sum_assured NUMERIC(18,2),
    premium_rate NUMERIC(10,6),
    waiting_period_days INTEGER,
    product_status VARCHAR(20),
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT pk_products PRIMARY KEY (product_id)
);
COMMENT ON TABLE source.products IS 'Insurance product catalogue (synthetic).';
CREATE INDEX IF NOT EXISTS ix_products_updated_at_pk ON source.products (updated_at, product_id);

CREATE TABLE IF NOT EXISTS source.customers (
    customer_id INTEGER NOT NULL,
    customer_code VARCHAR(20) NOT NULL,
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
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT pk_customers PRIMARY KEY (customer_id)
);
COMMENT ON TABLE source.customers IS 'Policyholders (synthetic persons; any resemblance is coincidental).';
CREATE INDEX IF NOT EXISTS ix_customers_updated_at_pk ON source.customers (updated_at, customer_id);

CREATE TABLE IF NOT EXISTS source.policies (
    policy_id INTEGER NOT NULL,
    policy_number VARCHAR(30) NOT NULL,
    customer_id INTEGER NOT NULL,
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
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT pk_policies PRIMARY KEY (policy_id),
    CONSTRAINT fk_policies_customer_id FOREIGN KEY (customer_id) REFERENCES source.customers(customer_id)
);
COMMENT ON TABLE source.policies IS 'Issued insurance policies. product_code is free text from the admin system (no FK).';
CREATE INDEX IF NOT EXISTS ix_policies_updated_at_pk ON source.policies (updated_at, policy_id);

CREATE TABLE IF NOT EXISTS source.beneficiaries (
    beneficiary_id INTEGER NOT NULL,
    policy_id INTEGER NOT NULL,
    full_name VARCHAR(120),
    relationship VARCHAR(20),
    share_pct NUMERIC(5,2),
    date_of_birth DATE,
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT pk_beneficiaries PRIMARY KEY (beneficiary_id),
    CONSTRAINT fk_beneficiaries_policy_id FOREIGN KEY (policy_id) REFERENCES source.policies(policy_id)
);
COMMENT ON TABLE source.beneficiaries IS 'Policy beneficiaries.';
CREATE INDEX IF NOT EXISTS ix_beneficiaries_updated_at_pk ON source.beneficiaries (updated_at, beneficiary_id);

CREATE TABLE IF NOT EXISTS source.premium_schedules (
    schedule_id INTEGER NOT NULL,
    policy_id INTEGER NOT NULL,
    installment_no INTEGER NOT NULL,
    due_date DATE NOT NULL,
    due_amount NUMERIC(18,2) NOT NULL,
    schedule_status VARCHAR(20),
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT pk_premium_schedules PRIMARY KEY (schedule_id),
    CONSTRAINT fk_premium_schedules_policy_id FOREIGN KEY (policy_id) REFERENCES source.policies(policy_id)
);
COMMENT ON TABLE source.premium_schedules IS 'Premium installments due per policy within the history window.';
CREATE INDEX IF NOT EXISTS ix_premium_schedules_updated_at_pk ON source.premium_schedules (updated_at, schedule_id);

CREATE TABLE IF NOT EXISTS source.premium_payments (
    payment_id INTEGER NOT NULL,
    schedule_id INTEGER,
    policy_id INTEGER,
    payment_date DATE,
    paid_amount NUMERIC(18,2),
    payment_method VARCHAR(30),
    payment_status VARCHAR(20),
    payment_reference VARCHAR(40),
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT pk_premium_payments PRIMARY KEY (payment_id)
);
COMMENT ON TABLE source.premium_payments IS 'Premium payment transactions from the payment gateway feed (no FK enforced).';
CREATE INDEX IF NOT EXISTS ix_premium_payments_updated_at_pk ON source.premium_payments (updated_at, payment_id);

CREATE TABLE IF NOT EXISTS source.claims (
    claim_id INTEGER NOT NULL,
    claim_number VARCHAR(30) NOT NULL,
    policy_id INTEGER,
    claim_type VARCHAR(30),
    incident_date DATE,
    submission_date DATE,
    claimed_amount NUMERIC(18,2),
    diagnosis_code VARCHAR(10),
    hospital_name VARCHAR(120),
    hospital_city VARCHAR(60),
    claim_status VARCHAR(20),
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT pk_claims PRIMARY KEY (claim_id)
);
COMMENT ON TABLE source.claims IS 'Claims submitted via the claims intake feed (no FK to policies enforced).';
CREATE INDEX IF NOT EXISTS ix_claims_updated_at_pk ON source.claims (updated_at, claim_id);

CREATE TABLE IF NOT EXISTS source.claim_assessments (
    assessment_id INTEGER NOT NULL,
    claim_id INTEGER,
    assessor_code VARCHAR(20),
    assessment_date DATE,
    assessed_amount NUMERIC(18,2),
    decision VARCHAR(20),
    decision_reason VARCHAR(60),
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT pk_claim_assessments PRIMARY KEY (assessment_id)
);
COMMENT ON TABLE source.claim_assessments IS 'Assessment decisions for claims (one per claim expected).';
CREATE INDEX IF NOT EXISTS ix_claim_assessments_updated_at_pk ON source.claim_assessments (updated_at, assessment_id);

CREATE TABLE IF NOT EXISTS source.claim_settlements (
    settlement_id INTEGER NOT NULL,
    claim_id INTEGER,
    settlement_date DATE,
    settled_amount NUMERIC(18,2),
    settlement_method VARCHAR(30),
    bank_account_number VARCHAR(30),
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT pk_claim_settlements PRIMARY KEY (settlement_id)
);
COMMENT ON TABLE source.claim_settlements IS 'Payments of approved claims.';
CREATE INDEX IF NOT EXISTS ix_claim_settlements_updated_at_pk ON source.claim_settlements (updated_at, settlement_id);

CREATE TABLE IF NOT EXISTS source.claim_investigation_outcomes (
    claim_id INTEGER NOT NULL,
    outcome_date DATE NOT NULL,
    special_investigation_flag SMALLINT NOT NULL,
    outcome_category VARCHAR(40),
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT pk_claim_investigation_outcomes PRIMARY KEY (claim_id)
);
COMMENT ON TABLE source.claim_investigation_outcomes IS 'Historical special-investigation outcomes. Known only weeks after submission; used as the (synthetic, educational) label for the claim risk model.';
CREATE INDEX IF NOT EXISTS ix_claim_investigation_outcomes_updated_at_pk ON source.claim_investigation_outcomes (updated_at, claim_id);

-- Transactional outbox (M1 streaming concept): business row + event written in ONE transaction,
-- a relay publishes events to Kafka later => no dual-write inconsistency.
CREATE TABLE IF NOT EXISTS source.outbox_events (
    event_id UUID PRIMARY KEY, aggregate_type VARCHAR(40) NOT NULL, aggregate_id BIGINT NOT NULL,
    event_type VARCHAR(60) NOT NULL, schema_version SMALLINT NOT NULL DEFAULT 1, payload JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(), published_at TIMESTAMPTZ);
CREATE INDEX IF NOT EXISTS ix_outbox_unpublished ON source.outbox_events (created_at) WHERE published_at IS NULL;
-- Simulation clock: each simulated operational batch advances one business day (keeps arrivals continuous)
CREATE TABLE IF NOT EXISTS source.simulation_clock (
    clock_id SMALLINT PRIMARY KEY DEFAULT 1 CHECK (clock_id = 1), business_date DATE NOT NULL,
    updated_at TIMESTAMPTZ DEFAULT now());
