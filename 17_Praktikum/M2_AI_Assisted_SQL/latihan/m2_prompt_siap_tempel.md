You are helping a data engineer write SQL for a SYNTHETIC insurance training warehouse.

- Dialect: **PostgreSQL 16**.
- Schema: use ONLY objects and columns listed in `ai_workspace/approved_metadata/database_schema.json`
  (and the aggregated statistics in `data_profile_ai_approved.json`). Do not invent columns.
- Use the `warehouse` schema (star schema). Never query `source` or `staging` for analytics.
- Privacy: never select direct identifiers. For customer attributes use `warehouse.v_customer_masked`
  or the non-PII columns of `warehouse.dim_customer` (customer_pseudo_id, gender, age_band, city, province,
  region, occupation, income_band). Never output diagnosis codes or bank account numbers.
- Grain: `fact_claim` = 1 row per claim; `fact_premium_payment` = 1 row per payment;
  `fact_premium_schedule` = 1 row per installment due. **Never join two fact tables row-to-row**;
  aggregate each fact to a common grain first, then join.
- Dates: `*_date_key` are INTEGER `YYYYMMDD` keys → join `warehouse.dim_date` for calendar attributes.
  Use half-open ranges (`>= start AND < next_start`) on date keys/dates; avoid functions on filtered columns.
- Output: one SQL statement + a short explanation of grain, joins, NULL handling and any assumption.
  The SQL will be reviewed by a human and executed internally — you have no database access.

---

**Business question:** For claims SUBMITTED in calendar year 2026: number of claims and total claimed amount
per product line.

**Required output columns (exact names):** product_line, claim_count, total_claimed
**Grain of result:** one row per product_line.
**Expected check:** sum of claim_count over all rows = number of fact_claim rows submitted in 2026.

---

## Approved metadata (structure only, no data values)

### `warehouse.fact_claim` (TABLE)
Grain: one row per unique claim (claim_number deduplicated)  
PK: `claim_id`  
FK: `agent_key` → `warehouse.dim_agent`  
FK: `customer_key` → `warehouse.dim_customer`  
FK: `incident_date_key` → `warehouse.dim_date`  
FK: `policy_key` → `warehouse.dim_policy`  
FK: `product_key` → `warehouse.dim_product`  
FK: `submission_date_key` → `warehouse.dim_date`  

| column | type | nullable | classification |
|---|---|---|---|
| claim_id | INTEGER | False | INTERNAL |
| claim_number | VARCHAR(30) | False | INTERNAL |
| policy_key | BIGINT | False | INTERNAL |
| customer_key | BIGINT | False | INTERNAL |
| product_key | BIGINT | False | INTERNAL |
| agent_key | BIGINT | True | INTERNAL |
| submission_date_key | INTEGER | False | INTERNAL |
| incident_date_key | INTEGER | True | INTERNAL |
| claim_type | VARCHAR(30) | True | INTERNAL |
| claim_status | VARCHAR(20) | True | INTERNAL |
| diagnosis_group | CHAR(1) | True | INTERNAL |
| claimed_amount | NUMERIC(18, 2) | False | INTERNAL |
| assessed_amount | NUMERIC(18, 2) | True | INTERNAL |
| settled_amount | NUMERIC(18, 2) | True | INTERNAL |
| decision | VARCHAR(20) | True | INTERNAL |
| assessment_date | DATE | True | INTERNAL |
| settlement_date | DATE | True | INTERNAL |
| days_to_settle | INTEGER | True | INTERNAL |
| arrival_lag_days | INTEGER | True | INTERNAL |
| is_late_arrival | BOOLEAN | True | INTERNAL |
| claim_risk_score | NUMERIC(6, 4) | True | INTERNAL |
| claim_risk_category | VARCHAR(10) | True | INTERNAL |
| risk_model_version | VARCHAR(40) | True | INTERNAL |
| risk_inference_timestamp | TIMESTAMP | True | INTERNAL |
| source_updated_at | TIMESTAMP | True | INTERNAL |
| loaded_run_id | VARCHAR(80) | True | INTERNAL |
| loaded_at | TIMESTAMP | True | INTERNAL |

### `warehouse.dim_product` (TABLE)
PK: `product_key`  

| column | type | nullable | classification |
|---|---|---|---|
| product_key | BIGINT | False | INTERNAL |
| product_id | INTEGER | False | INTERNAL |
| product_code | VARCHAR(20) | False | INTERNAL |
| product_name | VARCHAR(120) | True | INTERNAL |
| product_line | VARCHAR(30) | True | INTERNAL |
| coverage_type | VARCHAR(40) | True | INTERNAL |
| min_sum_assured | NUMERIC(18, 2) | True | INTERNAL |
| max_sum_assured | NUMERIC(18, 2) | True | INTERNAL |
| waiting_period_days | INTEGER | True | INTERNAL |
| product_status | VARCHAR(20) | True | INTERNAL |
| source_updated_at | TIMESTAMP | True | INTERNAL |
| loaded_run_id | VARCHAR(80) | True | INTERNAL |
| loaded_at | TIMESTAMP | True | INTERNAL |

### `warehouse.dim_date` (TABLE)
PK: `date_key`  

| column | type | nullable | classification |
|---|---|---|---|
| date_key | INTEGER | False | INTERNAL |
| full_date | DATE | False | INTERNAL |
| year | SMALLINT | True | INTERNAL |
| quarter | SMALLINT | True | INTERNAL |
| month | SMALLINT | True | INTERNAL |
| month_name | VARCHAR(10) | True | INTERNAL |
| year_month | CHAR(7) | True | INTERNAL |
| day_of_month | SMALLINT | True | INTERNAL |
| day_of_week | SMALLINT | True | INTERNAL |
| day_name | VARCHAR(10) | True | INTERNAL |
| is_weekend | BOOLEAN | True | INTERNAL |
| week_of_year | SMALLINT | True | INTERNAL |
