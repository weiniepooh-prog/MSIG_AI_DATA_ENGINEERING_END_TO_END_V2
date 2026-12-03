# M3 — Data Quality Checklist

This is the official expected output of **M3 — Data Quality & Anomaly Detection** (MSIG Life × MAXY Academy). It has two parts:

- **Part A** is a reusable template.
- **Part B** is a completed example. It is built from the training project `MSIG_AI_DATA_ENGINEERING_END_TO_END_V2`, which uses synthetic data.

All thresholds, severities and owners in Part B are **training assumptions** from the project configuration. They are not MSIG policies. Owners are shown as roles to be confirmed (TBC), not as named people.

The pipeline also generates a run-specific checklist automatically: `06_Data_Quality_Anomaly_Detection/outputs/dq/data_quality_checklist.md`, produced by `step10_validate_data_quality.py`. This document adds dimension, threshold, checkpoint, owner and evidence to it.

---

## Part A — Reusable template

### A1. Dataset identification

| Field | Value |
|---|---|
| Dataset name | |
| Business purpose / intended use | |
| Source system | |
| Target system | |
| Data owner (role) | |
| Data steward / engineer (role) | |
| Data grain (one row = …) | |
| Business key(s) | |
| Update frequency / SLA | |
| Classification (public / internal / restricted columns) | |

### A2. Data quality controls

| Rule ID | Dimension | Dataset / column | Rule or metric | Threshold | Method (SQL / Python / GX) | Severity | Checkpoint (CP1–CP4) | Failure action | Owner | Evidence |
|---|---|---|---|---|---|---|---|---|---|---|
| | Schema | | | | | | | | | |
| | Completeness | | | | | | | | | |
| | Uniqueness | | | | | | | | | |
| | Validity | | | | | | | | | |
| | Consistency | | | | | | | | | |
| | Referential integrity | | | | | | | | | |
| | Timeliness | | | | | | | | | |
| | Accuracy (vs authoritative source) | | | | | | | | | |
| | Reconciliation | | | | | | | | | |

### A3. Anomaly detection controls

| Control ID | Monitoring metric | Grain | Historical baseline | Detection method | Model version | Threshold | Alert condition | Review requirement | Owner | Evidence |
|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | |

### A4. Operational controls

| Item | Value |
|---|---|
| Severity levels and meaning | |
| Gate decision policy (publish / warn / quarantine / hold / block) | |
| Quarantine location and retained fields | |
| Reprocessing procedure | |
| Escalation path and response time | |
| Review frequency of rules and thresholds | |
| Change control for rules (approval, versioning) | |
| Where validation evidence is stored | |

### A5. How a requirement becomes an executable control

1. **Write the requirement** in business language and name an owner. Example: "every claim must reference a valid policy".
2. **Choose the dimension, grain and metric.** Example: referential integrity; claim grain; orphan rate.
3. **Set the threshold and severity** from business impact. Get them approved.
4. **Choose the method and checkpoint**: SQL, Python or GX, at CP1–CP4.
5. **Implement it with a stable rule ID** and version control.
6. **Store the result and the evidence** for every run (run_id).
7. **Review the rule** when requirements change or the evidence shows drift.

---

## Part B — Completed example (training project)

### B1. Dataset identification

| Field | Value |
|---|---|
| Dataset name | Claims (`source.claims` → `staging.stg_claims` → `warehouse.fact_claim`) |
| Business purpose | Claims reporting and claims analytics data mart (`mart_claims_monthly`) |
| Source system | Synthetic insurance source schema on local PostgreSQL 16 (Supabase target ready in code; BLOCKED_BY_CREDENTIALS) |
| Target system | `warehouse.fact_claim` (star schema) and data marts |
| Data owner | Claims Data Owner (role — TBC) |
| Data steward / engineer | Data Engineering team (role — TBC) |
| Data grain | One row per unique claim (`claim_number` deduplicated) |
| Business key | `claim_number`; technical key `claim_id` |
| Update frequency / SLA | Incremental runs with composite watermark; freshness SLA 26 hours (`config.yaml › pipeline.freshness_sla_hours`) |
| Classification | `diagnosis_code` RESTRICTED (excluded from profiling and AI context) |

### B2. Data quality controls

Failed counts come from run `dag1_basic_etl__143409`, in which 17,633 claim rows were evaluated (`outputs/dq/dq_report_dag1_basic_etl__143409.json`). The **checkpoint labels** follow the four-checkpoint model in the deck:

- CP1: after ingestion.
- CP2: after transformation.
- CP3: before publication.
- CP4: after publication.

| Rule ID | Dimension | Dataset / column | Rule or metric | Threshold | Method | Severity | Checkpoint | Failure action | Owner | Evidence (example run) |
|---|---|---|---|---|---|---|---|---|---|---|
| `schema_validation` (task) | Schema | claims landing file | required columns present; a missing column is breaking | 0 missing columns | Python (`t_schema_validation`) | breaking → run fails | CP1 | stop run | Data Engineering (TBC) | run JSON `schema_validation` |
| GX `ExpectTableColumnsToMatchSet` | Schema | claims | contract columns present | exact_match = false | GX | CRITICAL | CP2 | gate FAIL | Data Engineering (TBC) | dq_results: passed |
| `CLM_PK_NOT_NULL` | Completeness | claims.claim_id | not null | 0 rows | Python | CRITICAL | CP2 | quarantine; gate FAIL | Data Engineering (TBC) | 0 failed |
| `CLM_TYPE_PRESENT` | Completeness | claims.claim_type | present (published as UNKNOWN) | recorded | Python | WARNING | CP2 | record + publish | Claims Data Owner (TBC) | 85 failed (0.48%) |
| `CLM_DUPLICATE_CLAIM_NUMBER` | Uniqueness | claims.claim_number | unique at claim grain | 0 duplicates | Python | WARNING | CP2 | dedup (kept in quarantine for audit) | Data Engineering (TBC) | 153 failed (0.87%) |
| GX `ExpectColumnValuesToBeUnique` | Uniqueness | claims.claim_id | unique | mostly 1 | GX | CRITICAL | CP2 | gate FAIL | Data Engineering (TBC) | 0 failed |
| `CLM_STATUS_VALID` | Validity | claims.claim_status | in {SUBMITTED, UNDER_ASSESSMENT, APPROVED, REJECTED, SETTLED} | 0 rows | Python | ERROR (→ CRITICAL if > 5% and ≥ 5 rows) | CP2 | quarantine | Claims Data Owner (TBC) | 18 failed (0.10%) |
| GX `ExpectColumnValuesToBeInSet` | Validity | claims.claim_status | in domain | mostly 0.95 | GX | CRITICAL | CP2 | gate FAIL if < 95% valid | Data Engineering (TBC) | 18 unexpected, passed |
| `CLM_AMOUNT_POSITIVE` | Validity (range) | claims.claimed_amount | > 0 | 0 rows | Python | ERROR (escalates) | CP2 | quarantine | Claims Data Owner (TBC) | 20 failed (0.11%) |
| GX `ExpectColumnValuesToBeBetween` | Validity (range) | claims.claimed_amount | 1 … 1e11 | mostly 0.95 | GX | CRITICAL | CP2 | gate FAIL if < 95% in range | Data Engineering (TBC) | 20 unexpected, passed |
| GX `ExpectColumnValuesToMatchRegex` | Validity (pattern) | claims.claim_number | `^CLM-\d{8}-\d{6}$` | mostly 0.99 | GX | WARNING | CP2 | record | Data Engineering (TBC) | 0 failed |
| `CLM_AMOUNT_VS_SUM_ASSURED` | Validity (business range) | claims.claimed_amount vs policy sum_assured | ≤ 5 × sum assured (*training assumption*) | 0 rows | Python | ERROR | CP2 | quarantine | Claims Data Owner (TBC) | 35 failed |
| `CLM_AMOUNT_ABOVE_SA_WARN` | Validity (business range) | same | > 1.1 × sum assured | recorded | Python | WARNING | CP2 | record + publish | Claims Data Owner (TBC) | 193 failed |
| `CLM_INCIDENT_BEFORE_SUBMISSION` | Consistency (cross-field) | incident_date, submission_date | incident ≤ submission | 0 rows | Python | ERROR | CP2 | quarantine | Claims Data Owner (TBC) | 51 failed |
| `CLM_SUBMISSION_NOT_FUTURE` | Validity | submission_date | not in the future | 0 rows | Python | ERROR | CP2 | quarantine | Data Engineering (TBC) | 0 failed |
| `SET_AMOUNT_LE_ASSESSED` | Consistency | claim_settlements | settled ≤ assessed amount | 0 rows | Python | ERROR | CP2 | quarantine | Claims Data Owner (TBC) | 43 failed |
| `CLM_POLICY_EXISTS` | Referential integrity | claims.policy_id → valid policy | reference exists and policy not quarantined | 0 orphans | Python (parent → child order) | ERROR | CP2 | quarantine (cascade) | Data Engineering (TBC) | 222 failed (1.26%) |
| `CLM_LATE_REPORTING` (Lab M3.3) | Timeliness (business) | submission − incident | > 14 days → recorded | recorded | Python (extra rule) | WARNING | CP2 | record + publish | Claims Data Owner (TBC) | LAB.md trial: 11 claims |
| Freshness | Timeliness | source.claims max(updated_at) | source freshness | ≤ 26 h SLA | SQL (`source_availability`, metrics) | operational | CP1 | alert (M4) | Platform / Data Engineering (TBC) | `freshness_hours` in batch_metrics |
| Accuracy | Accuracy | claimed_amount vs claim document | match authoritative source | — | **not implemented** (needs external reference) | — | — | — | Claims Data Owner (TBC) | — |
| Reconciliation (task) | Reconciliation | claims | extracted = quarantined + deduplicated + published | difference 0 | SQL (`warehouse.reconcile`) | CRITICAL (no watermark commit if failed) | CP4 | do not commit watermark; investigate | Data Engineering (TBC) | V1 full load: 17,191 = 374 + 151 + 16,666 → PASS |

### B3. Anomaly detection controls

| Control | Monitoring metric | Grain | Historical baseline | Detection method | Model version | Threshold | Alert condition | Review | Evidence |
|---|---|---|---|---|---|---|---|---|---|
| Robust seasonal (primary) | claim_count; median claimed amount; missing / duplicate / invalid rates | one row per arrival day (`monitoring.batch_metrics`) | same-weekday median of previous 4 weeks (volume); 28-day median (amount) | robust z = (x − baseline) / max(1.4826·MAD, √baseline); quality-rate guard > 10%; zero-volume day | `rules-v1` | \|z\| > 3.5 | flag → `monitoring.anomaly_results` | PENDING_REVIEW (human) | scenario C: 116 vs 22 → 20.04; 0 vs 17 → 4.12 |
| Isolation Forest (secondary) | 6 features: log_count_ratio, log_median_ratio, missing_rate, duplicate_rate, invalid_rate, late_arrival_rate | per arrival day | trained on days < 2026-03-01 | IsolationForest (n_estimators 300, max_samples auto, contamination auto, random_state 42); score = −decision_function | evidence `v20261202064039` (latest output `v20261202074956`) | 95th percentile of training scores (0.0475; latest 0.0485) | score > threshold | PENDING_REVIEW (human) | V1 test F1 0.333 vs robust 0.889 (`step11_train_anomaly.json`) |
| Moving-average Z-score / rolling IQR / global Z (comparison) | claim_count | per arrival day | previous 28 days (MA, SD, Q1, Q3); training period (global) | z-score / Tukey fences | — | \|z\| > 3.0; k = 1.5 | evaluation only | — | full-window F1 0.600 / 0.636 / 0.444 |

### B4. Operational controls

| Item | Value (project) |
|---|---|
| Severity levels | INFO recorded · WARNING recorded and published (`allow_warnings: true`) · ERROR row quarantined · CRITICAL gate FAIL |
| Escalation rule | ERROR → CRITICAL when failure rate > 5% **and** ≥ 5 rows fail (`max_error_rate_before_critical: 0.05`) |
| Gate decision | any CRITICAL (custom or GX) → FAIL; otherwise warnings/errors → PASS_WITH_WARNINGS; none → PASS. Anomalies never block (PENDING_REVIEW). |
| Quarantine | `staging.quarantine`: run_id, table_name, record_pk, rule_id, severity, reason, record_payload, quarantined_at, review_status, resolved_at. Records are never deleted silently. |
| Batch hold and reprocessing | Gate FAIL → `QUALITY_GATE_FAIL` batch row, run BLOCKED, incident + human review; watermark not committed → the same changes are re-extracted after the fix (scenario B evidence). |
| Not implemented (conceptual) | owner assignment per quarantined record; automated correction → revalidation → reprocess per record; accuracy checks against source documents; drift monitoring for gradual change |
| Rule change control | custom rules in code (`msig_de/quality.py`); extra rules via `MSIG_EXTRA_RULES` hook (unique ID, valid severity enforced). Approval workflow: to be defined by governance (M6). |
| Model change control | versioned artefact (model.joblib + metadata.json + SHA-256) in registry; activation only with `--activate` |
| Evidence | `monitoring.dq_results`, `staging.quarantine`, `monitoring.reconciliation`, `monitoring.anomaly_results`, `outputs/dq/dq_report_<run>.json`, `15_Execution_Evidence/` |
| Review frequency | to be agreed with the data owner (example: monthly rule review, threshold review after each incident) |

### B5. Three rules to present (LAB "Output modul" task) — example answer

1. **`CLM_POLICY_EXISTS` (ERROR, quarantine).** A claim on an unknown policy breaks product and policy reporting, and the financial reconciliation. Quarantining the claim keeps the evidence while the source is fixed.
2. **`CLM_DUPLICATE_CLAIM_NUMBER` (WARNING, dedup).** Re-sent claims inflate claim counts and amounts. Deduplication at the business key protects totals. The removed rows stay in quarantine for audit.
3. **`CLM_AMOUNT_POSITIVE` (ERROR, escalates to CRITICAL).** A few bad rows are isolated cases. Above 5% of rows the problem is systemic, so the whole batch is blocked (scenario B).
