# Data Dictionary

> SYNTHETIC. Klasifikasi: PUBLIC / INTERNAL / CONFIDENTIAL / RESTRICTED + tag PERSONAL / SENSITIVE. Sumber: `msig_de/contracts.py`, registry runtime: `governance.column_classification`.

## Schema `source`

### source.agents

Insurance sales agents (synthetic).

PK: `agent_id` · Business key: `agent_code` · FK: — (tidak di-enforce)

| Column | Type | Nullable | Classification | Description |
|---|---|---|---|---|
| `agent_id` | INTEGER | N | INTERNAL | Surrogate key of agent |
| `agent_code` | VARCHAR(20) | N | INTERNAL | Business agent code AGT-##### |
| `agent_name` | VARCHAR(120) | Y | CONFIDENTIAL · PERSONAL | Agent full name |
| `region` | VARCHAR(40) | Y | INTERNAL | Sales region |
| `branch_city` | VARCHAR(60) | Y | INTERNAL | Branch city |
| `channel` | VARCHAR(30) | Y | INTERNAL | AGENCY | BANCASSURANCE | DIGITAL |
| `hire_date` | DATE | Y | INTERNAL | Agent hire date |
| `agent_status` | VARCHAR(20) | Y | INTERNAL | ACTIVE | INACTIVE |
| `created_at` | TIMESTAMPTZ | N | INTERNAL | Row creation time in source |
| `updated_at` | TIMESTAMPTZ | N | INTERNAL | Last modification time (watermark column) |

### source.products

Insurance product catalogue (synthetic).

PK: `product_id` · Business key: `product_code` · FK: — (tidak di-enforce)

| Column | Type | Nullable | Classification | Description |
|---|---|---|---|---|
| `product_id` | INTEGER | N | PUBLIC | Surrogate key |
| `product_code` | VARCHAR(20) | N | PUBLIC | Product code e.g. HS-GOLD |
| `product_name` | VARCHAR(120) | N | PUBLIC | Marketing name |
| `product_line` | VARCHAR(30) | N | PUBLIC | LIFE | HEALTH | CRITICAL_ILLNESS | ACCIDENT | UNIT_LINK | EDUCATION |
| `coverage_type` | VARCHAR(40) | Y | PUBLIC | Coverage description |
| `min_sum_assured` | NUMERIC(18,2) | Y | PUBLIC | Minimum sum assured (IDR) |
| `max_sum_assured` | NUMERIC(18,2) | Y | PUBLIC | Maximum sum assured (IDR) |
| `premium_rate` | NUMERIC(10,6) | Y | INTERNAL | Annual premium as fraction of sum assured |
| `waiting_period_days` | INTEGER | Y | PUBLIC | Waiting period before claims allowed |
| `product_status` | VARCHAR(20) | Y | PUBLIC | ACTIVE | DISCONTINUED |
| `created_at` | TIMESTAMPTZ | N | INTERNAL | Row creation time |
| `updated_at` | TIMESTAMPTZ | N | INTERNAL | Last modification time |

### source.customers

Policyholders (synthetic persons; any resemblance is coincidental).

PK: `customer_id` · Business key: `customer_code` · FK: — (tidak di-enforce)

| Column | Type | Nullable | Classification | Description |
|---|---|---|---|---|
| `customer_id` | INTEGER | N | INTERNAL | Surrogate key |
| `customer_code` | VARCHAR(20) | N | INTERNAL | Business customer code CUS-######## |
| `full_name` | VARCHAR(120) | Y | RESTRICTED · PERSONAL | Customer full name |
| `national_id` | VARCHAR(20) | Y | RESTRICTED · PERSONAL | Synthetic 16-digit national ID (NIK-like) |
| `date_of_birth` | DATE | Y | RESTRICTED · PERSONAL | Date of birth |
| `gender` | VARCHAR(10) | Y | CONFIDENTIAL · PERSONAL | M | F |
| `email` | VARCHAR(120) | Y | RESTRICTED · PERSONAL | Email (example.* domains only) |
| `phone_number` | VARCHAR(20) | Y | RESTRICTED · PERSONAL | Mobile phone 08xxxxxxxxxx |
| `address_line` | VARCHAR(200) | Y | RESTRICTED · PERSONAL | Street address |
| `city` | VARCHAR(60) | Y | CONFIDENTIAL · PERSONAL | City |
| `province` | VARCHAR(60) | Y | INTERNAL | Province |
| `region` | VARCHAR(40) | Y | INTERNAL | Region grouping |
| `occupation` | VARCHAR(60) | Y | CONFIDENTIAL · PERSONAL | Occupation |
| `income_band` | VARCHAR(20) | Y | CONFIDENTIAL · PERSONAL · SENSITIVE | Income band |
| `marital_status` | VARCHAR(20) | Y | CONFIDENTIAL · PERSONAL | SINGLE | MARRIED | DIVORCED | WIDOWED |
| `registration_date` | DATE | Y | INTERNAL | Customer registration date |
| `created_at` | TIMESTAMPTZ | N | INTERNAL | Row creation time |
| `updated_at` | TIMESTAMPTZ | N | INTERNAL | Last modification time |

### source.policies

Issued insurance policies. product_code is free text from the admin system (no FK).

PK: `policy_id` · Business key: `policy_number` · FK: `customer_id`→`customers.customer_id`

| Column | Type | Nullable | Classification | Description |
|---|---|---|---|---|
| `policy_id` | INTEGER | N | INTERNAL | Surrogate key |
| `policy_number` | VARCHAR(30) | N | CONFIDENTIAL | Business policy number POL-YYYY-######## |
| `customer_id` | INTEGER | N | INTERNAL | Policyholder (FK customers) |
| `product_code` | VARCHAR(20) | Y | PUBLIC | Product code (validated against products; no FK) |
| `agent_id` | INTEGER | Y | INTERNAL | Selling agent |
| `application_date` | DATE | Y | INTERNAL | Application date |
| `issue_date` | DATE | Y | INTERNAL | Issue date |
| `start_date` | DATE | Y | INTERNAL | Coverage start |
| `end_date` | DATE | Y | INTERNAL | Coverage end |
| `sum_assured` | NUMERIC(18,2) | Y | CONFIDENTIAL | Sum assured (IDR) |
| `annual_premium` | NUMERIC(18,2) | Y | CONFIDENTIAL | Annualized premium (IDR) |
| `payment_frequency` | VARCHAR(20) | Y | INTERNAL | MONTHLY | QUARTERLY | SEMI_ANNUAL | ANNUAL |
| `policy_status` | VARCHAR(20) | Y | INTERNAL | ACTIVE | LAPSED | TERMINATED | MATURED |
| `created_at` | TIMESTAMPTZ | N | INTERNAL | Row creation time |
| `updated_at` | TIMESTAMPTZ | N | INTERNAL | Last modification time |

### source.beneficiaries

Policy beneficiaries.

PK: `beneficiary_id` · Business key: `beneficiary_id` · FK: `policy_id`→`policies.policy_id`

| Column | Type | Nullable | Classification | Description |
|---|---|---|---|---|
| `beneficiary_id` | INTEGER | N | INTERNAL | Surrogate key |
| `policy_id` | INTEGER | N | INTERNAL | Policy (FK) |
| `full_name` | VARCHAR(120) | Y | RESTRICTED · PERSONAL | Beneficiary name |
| `relationship` | VARCHAR(20) | Y | CONFIDENTIAL · PERSONAL | SPOUSE | CHILD | PARENT | SIBLING |
| `share_pct` | NUMERIC(5,2) | Y | CONFIDENTIAL | Benefit share percentage |
| `date_of_birth` | DATE | Y | RESTRICTED · PERSONAL | Beneficiary DOB |
| `created_at` | TIMESTAMPTZ | N | INTERNAL | Row creation time |
| `updated_at` | TIMESTAMPTZ | N | INTERNAL | Last modification time |

### source.premium_schedules

Premium installments due per policy within the history window.

PK: `schedule_id` · Business key: `policy_id, installment_no` · FK: `policy_id`→`policies.policy_id`

| Column | Type | Nullable | Classification | Description |
|---|---|---|---|---|
| `schedule_id` | INTEGER | N | INTERNAL | Surrogate key |
| `policy_id` | INTEGER | N | INTERNAL | Policy (FK) |
| `installment_no` | INTEGER | N | INTERNAL | Installment sequence within window |
| `due_date` | DATE | N | INTERNAL | Due date |
| `due_amount` | NUMERIC(18,2) | N | CONFIDENTIAL | Amount due (IDR) |
| `schedule_status` | VARCHAR(20) | Y | INTERNAL | PAID | OVERDUE | PENDING |
| `created_at` | TIMESTAMPTZ | N | INTERNAL | Row creation time |
| `updated_at` | TIMESTAMPTZ | N | INTERNAL | Last modification time |

### source.premium_payments

Premium payment transactions from the payment gateway feed (no FK enforced).

PK: `payment_id` · Business key: `payment_reference` · FK: — (tidak di-enforce)

| Column | Type | Nullable | Classification | Description |
|---|---|---|---|---|
| `payment_id` | INTEGER | N | INTERNAL | Surrogate key |
| `schedule_id` | INTEGER | Y | INTERNAL | Related schedule (not enforced) |
| `policy_id` | INTEGER | Y | INTERNAL | Related policy (not enforced) |
| `payment_date` | DATE | Y | INTERNAL | Date paid |
| `paid_amount` | NUMERIC(18,2) | Y | CONFIDENTIAL | Amount paid (IDR) |
| `payment_method` | VARCHAR(30) | Y | INTERNAL | AUTO_DEBIT | VIRTUAL_ACCOUNT | CREDIT_CARD | E_WALLET |
| `payment_status` | VARCHAR(20) | Y | INTERNAL | SUCCESS | FAILED | REVERSED |
| `payment_reference` | VARCHAR(40) | Y | CONFIDENTIAL | Gateway reference (duplicates = resent records) |
| `created_at` | TIMESTAMPTZ | N | INTERNAL | Row creation time |
| `updated_at` | TIMESTAMPTZ | N | INTERNAL | Last modification time |

### source.claims

Claims submitted via the claims intake feed (no FK to policies enforced).

PK: `claim_id` · Business key: `claim_number` · FK: — (tidak di-enforce)

| Column | Type | Nullable | Classification | Description |
|---|---|---|---|---|
| `claim_id` | INTEGER | N | INTERNAL | Surrogate key |
| `claim_number` | VARCHAR(30) | N | CONFIDENTIAL | Business claim number CLM-YYYYMMDD-###### |
| `policy_id` | INTEGER | Y | INTERNAL | Claimed policy (not enforced) |
| `claim_type` | VARCHAR(30) | Y | CONFIDENTIAL · SENSITIVE | HOSPITALIZATION | OUTPATIENT | SURGERY | CRITICAL_ILLNESS | DEATH | ACCIDENT | DISABILITY |
| `incident_date` | DATE | Y | CONFIDENTIAL | Date of incident |
| `submission_date` | DATE | Y | INTERNAL | Business date the claim was submitted |
| `claimed_amount` | NUMERIC(18,2) | Y | CONFIDENTIAL | Amount claimed (IDR) |
| `diagnosis_code` | VARCHAR(10) | Y | RESTRICTED · PERSONAL · SENSITIVE | ICD-10-like code (health data) |
| `hospital_name` | VARCHAR(120) | Y | CONFIDENTIAL | Provider name |
| `hospital_city` | VARCHAR(60) | Y | INTERNAL | Provider city |
| `claim_status` | VARCHAR(20) | Y | INTERNAL | SUBMITTED | UNDER_ASSESSMENT | APPROVED | REJECTED | SETTLED |
| `created_at` | TIMESTAMPTZ | N | INTERNAL | Time the record reached the source system |
| `updated_at` | TIMESTAMPTZ | N | INTERNAL | Last modification time (watermark column) |

### source.claim_assessments

Assessment decisions for claims (one per claim expected).

PK: `assessment_id` · Business key: `claim_id` · FK: — (tidak di-enforce)

| Column | Type | Nullable | Classification | Description |
|---|---|---|---|---|
| `assessment_id` | INTEGER | N | INTERNAL | Surrogate key |
| `claim_id` | INTEGER | Y | INTERNAL | Assessed claim |
| `assessor_code` | VARCHAR(20) | Y | INTERNAL | Assessor code |
| `assessment_date` | DATE | Y | INTERNAL | Decision date |
| `assessed_amount` | NUMERIC(18,2) | Y | CONFIDENTIAL | Approved amount (IDR) |
| `decision` | VARCHAR(20) | Y | INTERNAL | APPROVED | REJECTED |
| `decision_reason` | VARCHAR(60) | Y | CONFIDENTIAL | Reason code |
| `created_at` | TIMESTAMPTZ | N | INTERNAL | Row creation time |
| `updated_at` | TIMESTAMPTZ | N | INTERNAL | Last modification time |

### source.claim_settlements

Payments of approved claims.

PK: `settlement_id` · Business key: `claim_id` · FK: — (tidak di-enforce)

| Column | Type | Nullable | Classification | Description |
|---|---|---|---|---|
| `settlement_id` | INTEGER | N | INTERNAL | Surrogate key |
| `claim_id` | INTEGER | Y | INTERNAL | Settled claim |
| `settlement_date` | DATE | Y | INTERNAL | Payment date |
| `settled_amount` | NUMERIC(18,2) | Y | CONFIDENTIAL | Amount paid (IDR) |
| `settlement_method` | VARCHAR(30) | Y | INTERNAL | BANK_TRANSFER | DIRECT_BILLING |
| `bank_account_number` | VARCHAR(30) | Y | RESTRICTED · PERSONAL · SENSITIVE | Beneficiary bank account |
| `created_at` | TIMESTAMPTZ | N | INTERNAL | Row creation time |
| `updated_at` | TIMESTAMPTZ | N | INTERNAL | Last modification time |

### source.claim_investigation_outcomes

Historical special-investigation outcomes. Known only weeks after submission; used as the (synthetic, educational) label for the claim risk model.

PK: `claim_id` · Business key: `claim_id` · FK: — (tidak di-enforce)

| Column | Type | Nullable | Classification | Description |
|---|---|---|---|---|
| `claim_id` | INTEGER | N | INTERNAL | Investigated claim |
| `outcome_date` | DATE | N | INTERNAL | Date the outcome became known |
| `special_investigation_flag` | SMALLINT | N | CONFIDENTIAL | 1 = required special investigation |
| `outcome_category` | VARCHAR(40) | Y | CONFIDENTIAL | CLEARED | MISREPRESENTATION | INFLATED_BILLING | PRE_EXISTING_CONDITION |
| `created_at` | TIMESTAMPTZ | N | INTERNAL | Row creation time |
| `updated_at` | TIMESTAMPTZ | N | INTERNAL | Last modification time |

## Schema `warehouse` (dari catalog PostgreSQL, runtime)

Kolom RESTRICTED di `dim_customer` (full_name, email, phone_number, customer_code) tidak di-grant ke `msig_analyst`; analyst memakai `v_customer_masked` / `v_claims_analyst`. `customer_pseudo_id` = HMAC-SHA256(national_id, PSEUDONYM_SALT) → pseudonymized (tetap personal data).

| Table | Columns |
|---|---|
| `warehouse.dim_agent` | agent_key (bigint), agent_id (integer), agent_code (varchar), region (varchar), branch_city (varchar), channel (varchar), hire_date (date), agent_status (varchar), source_updated_at (timestamptz), loaded_run_id (varchar), loaded_at (timestamptz) |
| `warehouse.dim_customer` | customer_key (bigint), customer_id (integer), customer_pseudo_id (varchar), customer_code (varchar), full_name (varchar), email (varchar), phone_number (varchar), gender (varchar), birth_year (smallint), age_band (varchar), city (varchar), province (varchar), region (varchar), occupation (varchar), income_band (varchar), registration_date (date), is_duplicate_suspect (boolean), source_updated_at (timestamptz), loaded_run_id (varchar), loaded_at (timestamptz) |
| `warehouse.dim_date` | date_key (integer), full_date (date), year (smallint), quarter (smallint), month (smallint), month_name (varchar), year_month (character), day_of_month (smallint), day_of_week (smallint), day_name (varchar), is_weekend (boolean), week_of_year (smallint) |
| `warehouse.dim_policy` | policy_key (bigint), policy_id (integer), policy_number (varchar), customer_key (bigint), product_key (bigint), agent_key (bigint), issue_date (date), start_date (date), end_date (date), sum_assured (numeric), annual_premium (numeric), payment_frequency (varchar), policy_status (varchar), source_updated_at (timestamptz), loaded_run_id (varchar), loaded_at (timestamptz) |
| `warehouse.dim_product` | product_key (bigint), product_id (integer), product_code (varchar), product_name (varchar), product_line (varchar), coverage_type (varchar), min_sum_assured (numeric), max_sum_assured (numeric), waiting_period_days (integer), product_status (varchar), source_updated_at (timestamptz), loaded_run_id (varchar), loaded_at (timestamptz) |
| `warehouse.fact_claim` | claim_id (integer), claim_number (varchar), policy_key (bigint), customer_key (bigint), product_key (bigint), agent_key (bigint), submission_date_key (integer), incident_date_key (integer), claim_type (varchar), claim_status (varchar), diagnosis_group (character), claimed_amount (numeric), assessed_amount (numeric), settled_amount (numeric), decision (varchar), assessment_date (date), settlement_date (date), days_to_settle (integer), arrival_lag_days (integer), is_late_arrival (boolean), claim_risk_score (numeric), claim_risk_category (varchar), risk_model_version (varchar), risk_inference_timestamp (timestamptz), source_updated_at (timestamptz), loaded_run_id (varchar), loaded_at (timestamptz) |
| `warehouse.fact_premium_payment` | payment_id (integer), payment_reference (varchar), policy_key (bigint), customer_key (bigint), product_key (bigint), schedule_id (integer), payment_date_key (integer), due_date_key (integer), paid_amount (numeric), due_amount (numeric), days_late (integer), payment_method (varchar), payment_status (varchar), source_updated_at (timestamptz), loaded_run_id (varchar), loaded_at (timestamptz) |
| `warehouse.fact_premium_schedule` | schedule_id (integer), policy_key (bigint), product_key (bigint), installment_no (integer), due_date_key (integer), due_amount (numeric), schedule_status (varchar), source_updated_at (timestamptz), loaded_run_id (varchar), loaded_at (timestamptz) |
| `warehouse.mart_claims_monthly` | year_month (character), product_line (varchar), product_code (varchar), region (varchar), claim_count (integer), settled_count (integer), rejected_count (integer), total_claimed (numeric), total_settled (numeric), approval_rate (numeric), avg_days_to_settle (numeric), high_risk_count (integer), refreshed_at (timestamptz) |
| `warehouse.mart_policy_performance` | product_code (varchar), product_line (varchar), agent_region (varchar), policies_total (integer), policies_active (integer), policies_lapsed (integer), lapse_rate (numeric), premium_collected (numeric), claims_settled (numeric), loss_ratio (numeric), refreshed_at (timestamptz) |
| `warehouse.mart_premium_collection_monthly` | year_month (character), product_code (varchar), payment_frequency (varchar), installments_due (integer), amount_due (numeric), installments_paid (integer), amount_collected (numeric), collection_rate (numeric), avg_days_late (numeric), refreshed_at (timestamptz) |

## Schema staging / monitoring / governance

Lihat DDL: `03_Database_Setup/sql/03_staging_tables.sql` (raw_* TEXT + _run_id; stg_* typed + _dq_status/_dq_issues/_is_duplicate; quarantine; enriched_claims; elt_claims_clean), `05_monitoring_tables.sql`, `06_governance_tables.sql`.
