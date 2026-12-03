# M3 — Data Quality & Anomaly Detection · Slide Storyboard

Deck: `M3_Data_Quality_and_Anomaly_Detection_MSIG.pptx` · 38 slides · 16:9 · planned delivery 90 minutes (incl. 20-minute guided practice).
Storyline: Business Risk → Understand the Data → Define Acceptable Data → Validate Data → Learn Historical Behaviour → Detect Abnormal Patterns → Apply Decision Policies → Protect Downstream Systems.
Three approaches (Profiling · Rule-based validation · Statistical & AI anomaly detection) joined by the Data Quality Gate. Official output: **Data Quality Checklist**.

Status legend: **CORE** = must teach · **OPTIONAL_REFERENCE** = 0 live minutes; use only if time allows (slides 18, 29).

| # | Title | Section | Status | Min |
|---|---|---|---|---|
| 1 | M3 — Data Quality & Anomaly Detection | Introduction | CORE | 0,5 |
| 2 | Can we trust the data that flows through our pipeline? | Introduction | CORE | 1,5 |
| 3 | Correct SQL + incorrect data = incorrect business information | A. Business Context | CORE | 2 |
| 4 | Insurance case: where bad data comes from and what it breaks | A. Business Context | CORE | 2 |
| 5 | Data quality means fitness for an intended use | B. Data Quality Fundamentals | CORE | 1,5 |
| 6 | Seven data quality dimensions, measured on insurance data | B. Data Quality Fundamentals | CORE | 2 |
| 7 | Quality is assessed at four levels: field, record, dataset, batch | B. Data Quality Fundamentals | CORE | 1 |
| 8 | Invalid is not the same as unusual | B. Data Quality Fundamentals | CORE | 2 |
| 9 | Quality checkpoints across the M1 pipeline | C. Quality Checkpoints | CORE | 2,5 |
| 10 | Profiling describes the data; it does not decide what is acceptable | D. Data Profiling | CORE | 2 |
| 11 | What profiling statistics tell a Data Engineer | D. Data Profiling | CORE | 2,5 |
| 12 | From observations to data quality metrics | D. Data Profiling | CORE | 2,5 |
| 13 | YData Profiling in the project: report, findings, limits | D. Data Profiling | CORE | 1,5 |
| 14 | From profiling findings to approved quality rules | D. Data Profiling | CORE | 1,5 |
| 15 | Nine rule types, mapped to the project's rule catalog | E. Rule-Based Validation | CORE | 2,5 |
| 16 | Technical rules vs business rules — and where GenAI fits | E. Rule-Based Validation | CORE | 2 |
| 17 | Great Expectations: define, execute, interpret | E. Rule-Based Validation | CORE | 2,5 |
| 18 | SQL, custom Python or Great Expectations? | E. Rule-Based Validation | OPTIONAL_REFERENCE | 0 |
| 19 | Reading validation results and applying a severity policy | E. Rule-Based Validation | CORE | 3 |
| 20 | What is an anomaly? Point, contextual and collective | F. Statistical Anomaly Detection | CORE | 1,5 |
| 21 | Historical baselines and dynamic expected ranges | F. Statistical Anomaly Detection | CORE | 3 |
| 22 | The Z-score: distance from normal in units of variability | F. Statistical Anomaly Detection | CORE | 2,5 |
| 23 | Robust statistics: median, IQR and MAD — a worked project example | F. Statistical Anomaly Detection | CORE | 3 |
| 24 | When statistics are enough — and when ML may add value | G. AI-Based Anomaly Detection | CORE | 2 |
| 25 | Define the detection objective before choosing an algorithm | G. AI-Based Anomaly Detection | CORE | 1,5 |
| 26 | From raw claims to monitoring features: grain changes everything | H. Feature Engineering | CORE | 2 |
| 27 | Isolation Forest: unusual points are easier to isolate | I. Isolation Forest | CORE | 2,5 |
| 28 | Parameters and scores: what the number really means | I. Isolation Forest | CORE | 2 |
| 29 | Why Isolation Forest — and what else exists | I. Isolation Forest | OPTIONAL_REFERENCE | 0 |
| 30 | Training learns history; inference evaluates new batches | J. Training vs Inference | CORE | 2,5 |
| 31 | Evaluation: in this project, robust statistics beat Isolation Forest | K. Evaluation | CORE | 2 |
| 32 | Threshold calibration: sensitivity versus alert workload | K. Evaluation | CORE | 1,5 |
| 33 | The quality gate decides; quarantine keeps evidence | L. Quality Gate & Quarantine | CORE | 2,5 |
| 34 | Integrated architecture and three tested scenarios | M. Integrated Case | CORE | 1,5 |
| 35 | Guided practice (20 minutes): from profile to checklist | N. Guided Practice | CORE | 20 |
| 36 | The Data Quality Checklist: from requirement to executable control | O. Data Quality Checklist | CORE | 2 |
| 37 | Understand. Define. Detect. Protect. | P. Summary | CORE | 3 |
| 38 | References | References | OPTIONAL_REFERENCE | 0 |

---

## Slide 1 — M3 — Data Quality & Anomaly Detection

- **Section:** Introduction · **Status:** CORE · **Estimated duration:** 0,5 min
- **Learning objective:** Open M3 and connect it to M2.
- **Key content:** Title, Day 1 13.00–14.30, synthetic disclaimer, motif UNDERSTAND · DEFINE · DETECT · PROTECT.
- **Visual concept:** Dark cover with four stacked capability blocks.
- **Citation:** —
- **Transition:** From the title to the central question and the 90-minute plan.

## Slide 2 — Can we trust the data that flows through our pipeline?

- **Section:** Introduction · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Show the central question, the storyline, the three approaches, the quality gate and the time plan.
- **Key content:** Storyline: Business Risk → Understand → Define → Validate → Learn history → Detect → Decide → Protect. Three approaches (Profiling / Rules / Anomaly detection) joined by the Data Quality Gate. Official output: Data Quality Checklist. 90-minute time bar with 20-minute guided practice.
- **Visual concept:** Storyline chevrons, three approach cards feeding one gate, time bar.
- **Citation:** Official M3 syllabus (MSIG × MAXY): data profiling; anomaly detection with AI
- **Transition:** Start with a business problem: correct SQL, wrong data.

## Slide 3 — Correct SQL + incorrect data = incorrect business information

- **Section:** A. Business Context · **Status:** CORE · **Estimated duration:** 2 min
- **Learning objective:** Distinguish query correctness, data correctness, execution success and information reliability.
- **Key content:** Equation visual. Four kinds of 'correct': query correct (M2), data correct (M3), pipeline succeeded (M4), information reliable (business). Principle: a pipeline can execute successfully while delivering incorrect data. Project evidence: V1 full load run status SUCCESS, yet 374 of 17,191 extracted claims had to be quarantined and 151 duplicates removed.
- **Visual concept:** Equation with three tiles; 2×2 grid of four 'correctness' checks; evidence strip.
- **Citation:** Project: 15_Execution_Evidence/04_fundamentals/step04_full_load_stdout.json
- **Transition:** Which data problems exist in our insurance case, and what do they break?

## Slide 4 — Insurance case: where bad data comes from and what it breaks

- **Section:** A. Business Context · **Status:** CORE · **Estimated duration:** 2 min
- **Learning objective:** Show the project's simulated data problems and the downstream consequence chain.
- **Key content:** Project-simulated problems with rule IDs and failed counts from run dag1_basic_etl__143409: duplicate claim numbers (CLM_DUPLICATE_CLAIM_NUMBER 153), claims on unknown/invalid policies (CLM_POLICY_EXISTS 222), invalid status (CLM_STATUS_VALID 18), non-positive amount (CLM_AMOUNT_POSITIVE 20), incident after submission (CLM_INCIDENT_BEFORE_SUBMISSION 51), missing claim type (CLM_TYPE_PRESENT 85); batch-level: missing batch, late arrival, volume spike (scenario C). Consequence chain: Source issue → Incorrect transformation → Unreliable warehouse → Misleading analytics → Poor decision. Impact areas: claims reporting, financial reconciliation, dashboards, risk analysis, ML models, regulatory reporting, customer service.
- **Visual concept:** Left: problem table with counts. Bottom: five-step consequence chain. Right: impacted areas.
- **Citation:** Project: 06_Data_Quality_Anomaly_Detection/outputs/dq/data_quality_checklist.md; 15_Execution_Evidence/11_scenarios/scenario_C.json
- **Transition:** Before fixing data we need a definition: what does 'quality' mean?

## Slide 5 — Data quality means fitness for an intended use

- **Section:** B. Data Quality Fundamentals · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Define data quality as fitness for use and separate profiling, validation, cleansing, monitoring and management.
- **Key content:** Definition: degree to which data satisfies defined requirements and is fit for its intended purpose. Same data, different purposes: monthly aggregated claim amounts are fine for executive reporting but not for individual claim risk analysis. Quality depends on requirements, intended use, definitions, grain, timeliness, risk, tolerance. Activities: Profiling → Understand; Validation → Evaluate; Cleansing → Correct; Monitoring → Observe; Management → Policies, ownership, improvement. Not every issue should be auto-corrected.
- **Visual concept:** Left: one dataset, two uses (fit / not fit). Right: five activity chips with verbs.
- **Citation:** Wang & Strong (1996); ISO/IEC 25012:2008; DAMA-DMBOK2 (2017)
- **Transition:** How do we describe 'quality' in measurable parts? Dimensions.

## Slide 6 — Seven data quality dimensions, measured on insurance data

- **Section:** B. Data Quality Fundamentals · **Status:** CORE · **Estimated duration:** 2 min
- **Learning objective:** Define seven common dimensions with insurance examples, measurement and impact, mapped to project rules.
- **Key content:** Completeness (required values present; CLM_TYPE_PRESENT), Accuracy (matches authoritative facts; needs reference or reconciliation — not fully measurable inside one dataset), Validity (format/domain/rule; CLM_STATUS_VALID), Uniqueness (unique at grain; CLM_DUPLICATE_CLAIM_NUMBER), Consistency (related records agree; SET_AMOUNT_LE_ASSESSED), Timeliness (available when needed; freshness SLA 26 h, late_arrival_rate), Referential integrity (CLM_POLICY_EXISTS). Note: standards categorise dimensions differently (ISO/IEC 25012 defines 15 characteristics).
- **Visual concept:** Seven-row table: dimension · question · insurance example · how measured · project control.
- **Citation:** Wang & Strong (1996); ISO/IEC 25012:2008; DAMA-DMBOK2 (2017); project: 16_Technical_Documentation/data_quality_and_anomaly.md
- **Transition:** Dimensions tell us what to check; levels tell us at which scope.

## Slide 7 — Quality is assessed at four levels: field, record, dataset, batch

- **Section:** B. Data Quality Fundamentals · **Status:** CORE · **Estimated duration:** 1 min
- **Learning objective:** Show that different scopes need different checks and metrics.
- **Key content:** Field: missing claim_type (CLM_TYPE_PRESENT). Record: incident_date > submission_date (CLM_INCIDENT_BEFORE_SUBMISSION). Dataset: duplicate claim_number, unknown policy reference (CLM_DUPLICATE_CLAIM_NUMBER, CLM_POLICY_EXISTS, GX unique claim_id). Batch: claim_count = 0 on an arrival day, unusual volume (monitoring.batch_metrics). Each level has its own metric and its own action.
- **Visual concept:** Four nested scope blocks from small (field) to large (batch) with example, check and metric.
- **Citation:** Project: msig_de/quality.py; msig_de/gx_suite.py; msig_de/anomaly.py (batch metrics)
- **Transition:** One more critical distinction before we build controls: invalid versus unusual.

## Slide 8 — Invalid is not the same as unusual

- **Section:** B. Data Quality Fundamentals · **Status:** CORE · **Estimated duration:** 2 min
- **Learning objective:** Separate deterministic rule violations from statistical anomalies.
- **Key content:** Example 1: claimed_amount ≤ 0 violates the approved rule (CLM_AMOUNT_POSITIVE) → invalid, deterministic. Example 2: a very large claim (e.g. a DEATH claim at full sum assured) satisfies every rule but is far from typical → may be an anomaly, still valid. 2×2: valid & typical (publish), valid & unusual (investigate), invalid & typical (quarantine), invalid & unusual (quarantine + escalate). Invalid data is not always statistically unusual; unusual data is not always invalid. Anomaly ≠ fraud.
- **Visual concept:** 2×2 quadrant (rule result × statistical behaviour) with insurance examples and actions.
- **Citation:** Chandola et al. (2009); project: 16_Technical_Documentation/data_quality_and_anomaly.md
- **Transition:** Where in the pipeline should these controls run?

## Slide 9 — Quality checkpoints across the M1 pipeline

- **Section:** C. Quality Checkpoints · **Status:** CORE · **Estimated duration:** 2,5 min
- **Learning objective:** Place controls at four checkpoints using the project's actual task order.
- **Key content:** Source → Extract → Raw staging → Transform → Validated staging → Warehouse → Data mart. CP1 after ingestion: source_availability, schema_validation (missing column = breaking). CP2 after transformation: profile, great_expectations, custom rules. CP3 before publication: batch_metrics, anomaly_inference, quality_gate. CP4 after publication: reconciliation (extracted = quarantined + deduplicated + published), commit_watermark only after success. Evidence V1 claims: 17,191 = 374 + 151 + 16,666, difference 0. Cross-cutting: monitoring tables, structured logs, run_id traceability. Not every check at every checkpoint.
- **Visual concept:** Pipeline strip with four numbered checkpoint flags; reconciliation equation callout.
- **Citation:** Project: msig_de/pipeline.py (MAIN_TASKS); 15_Execution_Evidence/04_fundamentals/step04_full_load_stdout.json
- **Transition:** Checkpoint 2 starts with understanding the data: profiling.

## Slide 10 — Profiling describes the data; it does not decide what is acceptable

- **Section:** D. Data Profiling · **Status:** CORE · **Estimated duration:** 2 min
- **Learning objective:** Define profiling, its three types and the difference from metadata.
- **Key content:** Questions: how much data, which fields are missing, common/unusual values, duplicates, distributions, relationships. Structural (rows, columns, types, unique values, candidate keys), content (missing, distributions, min/max, mean/median, SD, quantiles, outliers), relationship (correlation, cross-field, referential, join cardinality). Metadata (M2, SQLAlchemy Inspector) describes structure; profiling examines values. Profiling gives observations, not verdicts.
- **Visual concept:** Metadata vs profiling side-by-side; three profiling type columns with claims examples.
- **Citation:** DAMA-DMBOK2 (2017); SQLAlchemy 2.0 Inspector (M2); project: step08_profile_data.py
- **Transition:** To read a profile we need a few statistics — especially mean versus median.

## Slide 11 — What profiling statistics tell a Data Engineer

- **Section:** D. Data Profiling · **Status:** CORE · **Estimated duration:** 2,5 min
- **Learning objective:** Explain count, frequency, min/max, mean, median, SD, quantiles, distribution, correlation and outliers with numbers.
- **Key content:** Worked example (illustrative, 5 claims in IDR m: 5, 7, 8, 10, 500): mean 106, median 8. Project (synthetic): claimed_amount skewness γ1 = 20.26 (profile alert), sample mean IDR 123.7 m, max IDR 16.74 bn; average of daily mean claim ≈ IDR 132.5 m vs typical daily median ≈ IDR 9.0 m. Daily claim_count: mean 31.7, median 32, SD 13.6, Q1 23.25, Q3 39, max 124. Correlation shows co-movement, not cause.
- **Visual concept:** Bar chart mean vs median (illustrative); metric tiles from project; 'what it tells you' table.
- **Citation:** NIST/SEMATECH e-Handbook of Statistical Methods; project: outputs/profiling/profile_summary_minimal.json, outputs/anomaly/anomaly_training_scores.csv
- **Transition:** Turn these observations into measurable quality metrics.

## Slide 12 — From observations to data quality metrics

- **Section:** D. Data Profiling · **Status:** CORE · **Estimated duration:** 2,5 min
- **Learning objective:** Define metrics with formula, unit, denominator, interpretation and limitation.
- **Key content:** Worked on run dag1_basic_etl__143409 (17,633 claim rows evaluated): missing-value rate claim_type = 85 / 17,633 = 0.48% (completeness 99.52%); duplicate rate claim_number = 153 / 17,633 = 0.87%; validity rate claim_status = 1 − 18 / 17,633 = 99.90%; referential integrity rate = 1 − 222 / 17,633 = 98.74%; record count. Denominator = eligible values. Duplicates defined at the required grain (claim_number, not full-row equality). Limitation: a rate hides absolute impact and depends on the denominator.
- **Visual concept:** Metric cards with formula, numerator/denominator and result; grain warning callout.
- **Citation:** Project: outputs/dq/dq_report_dag1_basic_etl__143409.json; data_quality_checklist.md
- **Transition:** Who computes all this for us? YData Profiling.

## Slide 13 — YData Profiling in the project: report, findings, limits

- **Section:** D. Data Profiling · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Show the actual report and how to interpret it, plus limits and privacy.
- **Key content:** Flow: staging.stg_claims → SQL (latest version, RESTRICTED columns excluded) → pandas DataFrame (sample) → ProfileReport (minimal/full) → HTML → engineer interpretation. Actual claims_full.html (8,000 sampled rows, 12 variables, 40 missing cells < 0.1%, 0 duplicate rows, alerts: claim_status imbalanced 67.1%, claim_id unique; claimed_amount mean 1.237×10⁸, max 1.674×10¹⁰, 10 zeros). diagnosis_code excluded. Limits: compute cost, sampling hides rare issues, outliers ≠ errors, inferred types may be wrong, reports may leak sensitive values.
- **Visual concept:** Three cropped screenshots of the actual report with interpretation callouts.
- **Citation:** YData Profiling docs (minimal mode, sensitive data); project: step08_profile_data.py; outputs/profiling/claims_full.html (ydata-profiling 4.16.1)
- **Transition:** A finding is not yet a rule. How does it become one?

## Slide 14 — From profiling findings to approved quality rules

- **Section:** D. Data Profiling · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Show the governed path from observation to automated rule.
- **Key content:** Profiling finding → Investigation → Business discussion → Approved rule (ID, severity, action, owner) → Automated validation. Example: missing claim_type found → business decides it is not mandatory for publication → CLM_TYPE_PRESENT = WARNING, published as UNKNOWN. Counter-example: missing claim_id → mandatory → CLM_PK_NOT_NULL = CRITICAL. Do not convert every historical observation into a rule: history may already contain errors.
- **Visual concept:** Five-step flow with a decision diamond and two outcomes.
- **Citation:** DAMA-DMBOK2 (2017) — Data Quality Management; project: msig_de/quality.py
- **Transition:** Now we write rules. What kinds of rules exist?

## Slide 15 — Nine rule types, mapped to the project's rule catalog

- **Section:** E. Rule-Based Validation · **Status:** CORE · **Estimated duration:** 2,5 min
- **Learning objective:** Explain deterministic validation and map rule types to real rule IDs.
- **Key content:** A rule = explicit condition data must satisfy; no training needed. Schema (GX ExpectTableColumnsToMatchSet; schema_validation), Completeness (CLM_PK_NOT_NULL, CLM_TYPE_PRESENT), Uniqueness (CLM_DUPLICATE_CLAIM_NUMBER, GX unique claim_id), Range (CLM_AMOUNT_POSITIVE, CLM_AMOUNT_VS_SUM_ASSURED ≤ 5× SA), Domain (CLM_STATUS_VALID), Pattern (GX claim_number ^CLM-\d{8}-\d{6}$, CUS_PHONE_FORMAT), Cross-field (CLM_INCIDENT_BEFORE_SUBMISSION, POL_DATES_VALID), Referential (CLM_POLICY_EXISTS, PAY_SCHEDULE_EXISTS), Reconciliation (task reconciliation). Catalog: 33 custom rules + 22 GX expectations.
- **Visual concept:** 3×3 grid of rule-type cards with definition and project rule IDs.
- **Citation:** Project: 16_Technical_Documentation/data_quality_and_anomaly.md §3–4; msig_de/quality.py; msig_de/gx_suite.py
- **Transition:** Some rules are technical, others are business decisions. The difference matters.

## Slide 16 — Technical rules vs business rules — and where GenAI fits

- **Section:** E. Rule-Based Validation · **Status:** CORE · **Estimated duration:** 2 min
- **Learning objective:** Separate technical and business rules; define the governed lifecycle; position GenAI.
- **Key content:** Technical: claimed_amount must be numeric; claim_id not null. Business: settled_amount ≤ assessed_amount; incident_date ≤ submission_date; claim ≤ 5× sum assured (training assumption). Business rules must be defined, approved, documented, versioned, tested, monitored and reviewed when requirements change. GenAI may draft or review rules from approved metadata and profiles; it must not invent and enforce unapproved rules. Project hook: MSIG_EXTRA_RULES loads extra rules from a local, trusted file (Lab M3.3).
- **Visual concept:** Two columns (technical / business) + 7-step lifecycle ring + GenAI guardrail box.
- **Citation:** DAMA-DMBOK2 (2017); NIST AI RMF 1.0 (2023); project: msig_de/quality.py (load_extra_rules)
- **Transition:** How does a framework like Great Expectations express rules?

## Slide 17 — Great Expectations: define, execute, interpret

- **Section:** E. Rule-Based Validation · **Status:** CORE · **Estimated duration:** 2,5 min
- **Learning objective:** Explain the GX Core 1.x workflow exactly as implemented (1.6.4).
- **Key content:** Business requirement → Expectation → Data batch → Validation → Validation result. Project objects: ephemeral Data Context; pandas Data Source; dataframe Data Asset; whole-dataframe Batch Definition; Expectation Suite per table; batch.validate(suite). Expectations carry meta.severity (CRITICAL/WARNING) and mostly (e.g. claimed_amount between 1 and 1e11, mostly 0.95). Actual: claimed_amount 20 of 17,633 outside range (0.11%) → success true because ≥ 95% pass. claim_type in-set: 0 failed although 85 values missing (nulls are not evaluated by this expectation) → separate completeness rule needed. GX is deterministic validation, not AI. Validation Definitions/Checkpoints exist in GX 1.x but are not used here.
- **Visual concept:** Five-step workflow; code-free object diagram; two 'interpretation' callouts.
- **Citation:** Great Expectations GX Core docs (overview, glossary, standard arguments); project: msig_de/gx_suite.py; requirements.lock.txt (great_expectations==1.6.4)
- **Transition:** Optional: when to use SQL, Python or GX.

## Slide 18 — SQL, custom Python or Great Expectations?

- **Section:** E. Rule-Based Validation · **Status:** OPTIONAL_REFERENCE · **Estimated duration:** 0 min
- **Learning objective:** Compare the three validation approaches; show why the project uses all three.
- **Key content:** SQL: runs in the database, transparent, fast for set-based checks and reconciliation (project: batch-metrics SQL, reconciliation). Custom Python: flexible cross-table logic and quarantine actions (33 rules). GX: standard, reusable, structured results with mostly tolerance (22 expectations). Compare transparency, flexibility, reusability, standardisation, maintenance, reporting, integration, performance.
- **Visual concept:** Comparison table with qualitative ratings and project usage row.
- **Citation:** Project: msig_de/anomaly.py (BATCH_METRICS_SQL); msig_de/quality.py; msig_de/gx_suite.py
- **Transition:** Back to the core: what does a validation result tell us and what do we do with it?

## Slide 19 — Reading validation results and applying a severity policy

- **Section:** E. Rule-Based Validation · **Status:** CORE · **Estimated duration:** 3 min
- **Learning objective:** Interpret a validation result table and the project's severity/decision policy.
- **Key content:** Actual rows (run dag1_basic_etl__143409, claims, 17,633 evaluated): CLM_PK_NOT_NULL CRITICAL 0 failed pass; CLM_POLICY_EXISTS ERROR 222 quarantine; CLM_STATUS_VALID ERROR 18 quarantine; CLM_DUPLICATE_CLAIM_NUMBER WARNING 153 dedup; CLM_TYPE_PRESENT WARNING 85 record. Policy (config.yaml › data_quality): INFO recorded; WARNING recorded + published (allow_warnings: true); ERROR → row quarantined, escalated to CRITICAL if failure rate > 5% and ≥ 5 rows; CRITICAL → gate FAIL, publication blocked. Gate decision: PASS_WITH_WARNINGS. Passing all rules ≠ perfect data.
- **Visual concept:** Result table with severity chips; severity ladder with actions; gate decision badge.
- **Citation:** Project: outputs/dq/dq_report_dag1_basic_etl__143409.json; 00_Project_Configuration/config.yaml; msig_de/quality.py (decide_gate)
- **Transition:** Rules define what is acceptable. Next: detecting what is unusual — starting with statistics.

## Slide 20 — What is an anomaly? Point, contextual and collective

- **Section:** F. Statistical Anomaly Detection · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Define anomaly and its three types with insurance examples.
- **Key content:** Anomaly = observation or pattern that differs substantially from expected/reference behaviour. Point: one day with 116 arrivals vs a baseline of 22 (scenario C). Contextual: 40 claims is normal on a Monday but unusual on a Sunday — the project uses a same-weekday baseline. Collective: a sequence, e.g. a gradual +60% amount drift over 61 days where no single day is extreme.
- **Visual concept:** Three mini time-series sketches (illustrative shapes) with labels.
- **Citation:** Chandola, Banerjee & Kumar (2009); project: 16_Technical_Documentation/data_quality_and_anomaly.md §6
- **Transition:** Everything depends on a reference: the historical baseline.

## Slide 21 — Historical baselines and dynamic expected ranges

- **Section:** F. Statistical Anomaly Detection · **Status:** CORE · **Estimated duration:** 3 min
- **Learning objective:** Explain baselines, rolling windows, fixed vs dynamic thresholds using actual daily claim arrivals.
- **Key content:** Actual synthetic batch metrics 20 May–14 Jul 2026: daily arrivals, 28-day moving average (previous days only) and MA ± 3 SD band, same-weekday median baseline. Spike 4 Jul: 116 claims; drop 5 Jul: 0 claims (scenario C). Illustrative: normal ≈ 1,000/day; 100 or 10,000 both need investigation. Fixed threshold (business-defined, e.g. quality rate > 10%) vs dynamic threshold (from history). Dynamic ≠ ML. Baselines need: window, variability, weekly pattern, seasonality, month-end, changing business; history may be dirty.
- **Visual concept:** Native line chart (4 series) with spike/drop annotations; fixed vs dynamic comparison strip.
- **Citation:** Project: outputs/anomaly/anomaly_training_scores.csv (latest V1 training output); msig_de/anomaly.py; config.yaml (rolling_window_days 28, zscore_threshold 3.0)
- **Transition:** How far is 'too far'? The Z-score quantifies it.

## Slide 22 — The Z-score: distance from normal in units of variability

- **Section:** F. Statistical Anomaly Detection · **Status:** CORE · **Estimated duration:** 2,5 min
- **Learning objective:** Compute and interpret a Z-score and know its limits.
- **Key content:** z = (x − μ) / σ. Illustrative: μ = 1,000 claims/day, σ = 100, x = 1,500 → z = 5: five standard deviations above the reference mean. Project config: zscore_threshold 3.0 for moving-average and global Z-score detectors (training assumption). Limits: skewed distributions, extreme values inflate μ and σ (masking), seasonality, small samples, zero variance (division by zero — project replaces SD 0 with NaN), changing behaviour. No universal threshold.
- **Visual concept:** Number line with μ, ±1σ…±5σ and x; formula card; limitations list.
- **Citation:** NIST/SEMATECH e-Handbook (z-scores); project: msig_de/anomaly.py; config.yaml
- **Transition:** Insurance data is skewed — so we need robust statistics.

## Slide 23 — Robust statistics: median, IQR and MAD — a worked project example

- **Section:** F. Statistical Anomaly Detection · **Status:** CORE · **Estimated duration:** 3 min
- **Learning objective:** Explain IQR fences and MAD-based robust z; compute the project's scenario C scores.
- **Key content:** IQR = Q3 − Q1; Tukey fences Q1 − 1.5·IQR, Q3 + 1.5·IQR (project rolling_iqr, iqr_multiplier 1.5). MAD = median(|x − median|); robust z = (x − median) / (1.4826·MAD), threshold 3.5 (Iglewicz & Hoaglin). Project robust_seasonal: same-weekday median of previous 4 weeks; scale floor √baseline for low volumes. Worked (actual): 4 Jul: (116 − 22) / √22 = 94 / 4.69 = 20.04 → flagged; 5 Jul: (0 − 17) / √17 = −4.12 → flagged. Record outliers ≠ batch anomalies.
- **Visual concept:** Boxplot-style diagram with fences; two worked-calculation cards with actual numbers.
- **Citation:** Iglewicz & Hoaglin (1993); Leys et al. (2013); Tukey (1977); project: msig_de/anomaly.py (statistical_detectors); 15_Execution_Evidence/11_scenarios/scenario_C.json
- **Transition:** When is statistics enough — and when does ML add value?

## Slide 24 — When statistics are enough — and when ML may add value

- **Section:** G. AI-Based Anomaly Detection · **Status:** CORE · **Estimated duration:** 2 min
- **Learning objective:** Explain univariate vs multivariate detection with actual features.
- **Key content:** Statistics enough: few indicators, stable patterns, well-understood behaviour, limited history, high interpretability. ML may help: many interacting metrics, unusual combinations, patterns hard to express as single thresholds. Example: volume, median amount and missing rate each within range, but the combination is rare. Scatter (actual, 554 daily batches): log_count_ratio vs log_median_ratio; points flagged by Isolation Forest highlighted; univariate band shown. ML is not automatically better.
- **Visual concept:** Native scatter chart with two series and a univariate band overlay; two-column criteria.
- **Citation:** Chandola et al. (2009); project: outputs/anomaly/anomaly_training_scores.csv
- **Transition:** Before choosing a model: what exactly are we detecting?

## Slide 25 — Define the detection objective before choosing an algorithm

- **Section:** G. AI-Based Anomaly Detection · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Distinguish record, batch and pipeline-level detection; DQ anomaly vs fraud; supervised vs unsupervised.
- **Key content:** Record-level: unusual claims (not M3). Batch-level (implemented): one row per arrival day of claims, flags abnormal daily batches. Pipeline-level: unusual run duration/data movement (M4). DQ anomaly detection ≠ claim risk/fraud classification (M5, supervised). Supervised learns a labelled target; unsupervised finds unusual observations without labels. Reliable anomaly labels are rare in data engineering → Isolation Forest (unsupervised). Still needs features, representative history, calibration, evaluation, thresholds, human review.
- **Visual concept:** Three objective lanes with 'implemented' badge on batch-level; supervised vs unsupervised comparison.
- **Citation:** Liu, Ting & Zhou (2008); project: msig_de/anomaly.py; msig_de/risk.py (M5)
- **Transition:** How raw claims become model features.

## Slide 26 — From raw claims to monitoring features: grain changes everything

- **Section:** H. Feature Engineering · **Status:** CORE · **Estimated duration:** 2 min
- **Learning objective:** Show the feature pipeline, the six model features and the feature grain.
- **Key content:** Raw claims (staging.stg_claims, latest version) → SQL aggregation per arrival day (Asia/Jakarta) → monitoring.batch_metrics (claim_count, total/mean/median amount, missing/duplicate/invalid/late-arrival rate, product_volume, freshness_hours) → features → model. Model features (6): log_count_ratio (vs same-weekday median of previous 4 weeks), log_median_ratio (vs 28-day median), missing_rate, duplicate_rate, invalid_rate, late_arrival_rate. Grain: one row per arrival day; ~17k claims → 554 daily observations (training output). Chronological split 2026-03-01 (410 training days). No look-ahead (shift(1)). Days without arrivals stored as claim_count 0. Labels never used as features.
- **Visual concept:** Left-to-right flow; actual feature table (3 sample rows); grain callout 17k → 554.
- **Citation:** Project: msig_de/anomaly.py (BATCH_METRICS_SQL, IF_FEATURES, build_features); config.yaml anomaly.*; outputs/anomaly/anomaly_training_scores.csv
- **Transition:** Now the algorithm itself: how does Isolation Forest isolate a day?

## Slide 27 — Isolation Forest: unusual points are easier to isolate

- **Section:** I. Isolation Forest · **Status:** CORE · **Estimated duration:** 2,5 min
- **Learning objective:** Explain the isolation mechanism step by step.
- **Key content:** Principle: anomalies are few and different, so random splits separate them quickly. Steps: (1) random feature, (2) random split value between min and max, (3) divide, (4) repeat recursively, (5) count path length to isolate a point, (6) build many trees on random sub-samples, (7) average path length → anomaly score. Short average path = more anomalous. Not a distance-from-average method.
- **Visual concept:** Three progressive panels (illustrative 2-D data: volume ratio × missing rate): split 1, split 2–3, isolated point vs dense cluster; path-length tree sketch.
- **Citation:** Liu, Ting & Zhou (2008, 2012); scikit-learn 1.5 IsolationForest docs
- **Transition:** How the project configures the model and reads its scores.

## Slide 28 — Parameters and scores: what the number really means

- **Section:** I. Isolation Forest · **Status:** CORE · **Estimated duration:** 2 min
- **Learning objective:** Explain actual parameters and score conventions; show the score distribution and threshold.
- **Key content:** Parameters (config.yaml): n_estimators 300, max_samples auto (= min(256, n)), contamination auto, random_state 42, threshold_quantile 0.95. scikit-learn 1.5: score_samples = opposite of paper score (lower = more abnormal); decision_function = score_samples − offset_ (offset_ = −0.5 with contamination auto; negative = outlier); predict returns −1/+1. Project score = −decision_function (higher = more anomalous); threshold = 95th percentile of training scores (unsupervised calibration). Latest V1 training: threshold 0.0485; 25 of 554 days above. Evidence run: threshold 0.0475. Score ≠ probability.
- **Visual concept:** Native histogram of actual scores with threshold marker; three-row score convention table.
- **Citation:** scikit-learn 1.5 IsolationForest API; project: msig_de/anomaly_model.py (_if_score, train); config.yaml; outputs/anomaly/anomaly_training_scores.csv
- **Transition:** Optional: how Isolation Forest compares with other methods.

## Slide 29 — Why Isolation Forest — and what else exists

- **Section:** I. Isolation Forest · **Status:** OPTIONAL_REFERENCE · **Estimated duration:** 0 min
- **Learning objective:** Position Isolation Forest against alternatives; selection depends on objective and evidence.
- **Key content:** Isolation Forest: unsupervised, multivariate, non-linear, fast, low memory; limited interpretability, sensitive to feature design. Statistical thresholds: transparent, few metrics. Local Outlier Factor: density-based, local neighbourhoods, costlier on large data. One-Class SVM: boundary around normal data, kernel and scaling sensitive. Time-series methods (seasonal decomposition, forecasting residuals): model trend and seasonality explicitly. Only Isolation Forest and statistical detectors are implemented.
- **Visual concept:** Comparison table; 'implemented' badges.
- **Citation:** Liu et al. (2008, 2012); Chandola et al. (2009); scikit-learn docs
- **Transition:** Back to the core: training is not the same as inference.

## Slide 30 — Training learns history; inference evaluates new batches

- **Section:** J. Training vs Inference · **Status:** CORE · **Estimated duration:** 2,5 min
- **Learning objective:** Separate the training and inference workflows with actual artefacts.
- **Key content:** Training (step11, offline): batch_metrics → features → fit on days < 2026-03-01 → score → threshold (training q95) → evaluate vs statistical detectors (trainer-only ground truth, never for fitting) → save versioned artefact 08_AI_Integration/models/batch_anomaly_iforest/<version>/ (model.joblib + metadata.json, SHA-256) → registry (governance.model_registry) → --activate (controlled). Inference (step12 / pipeline task anomaly_inference): new batch → identical features (same order) → load ACTIVE model → score → compare threshold → write monitoring.anomaly_results (score, flag, model_version, detected_at, review_status PENDING_REVIEW) → decision policy. Pipeline: … → batch_metrics → anomaly_inference → quality_gate → … (Airflow integration in M5). No retraining on every run.
- **Visual concept:** Two horizontal lanes (training, inference) linked by the versioned model artefact.
- **Citation:** Project: msig_de/anomaly_model.py; step11_train_anomaly_model.py; step12_detect_anomaly.py; 15_Execution_Evidence/06_dq_anomaly/step11_train_anomaly.json
- **Transition:** Is the model actually useful? Evaluation.

## Slide 31 — Evaluation: in this project, robust statistics beat Isolation Forest

- **Section:** K. Evaluation · **Status:** CORE · **Estimated duration:** 2 min
- **Learning objective:** Read confusion matrices and precision/recall/F1 honestly.
- **Key content:** Actual V1 evaluation (evidence step11_train_anomaly.json; ground truth = injected point anomalies, trainer-only; test = days ≥ 2026-03-01, only 4 anomalies). Test F1: robust_seasonal 0.889 (P 0.80, R 1.00), isolation_forest 0.333 (P 0.50, R 0.25), rolling_iqr 0.400, moving_average_zscore 0.400, global_zscore 0.400. Full window F1: robust 0.600, IF 0.378, IQR 0.636, MA-z 0.600, global-z 0.444. Confusion (full window): robust TP 12 FP 14 FN 2 TN 443; IF TP 7 FP 16 FN 7 TN 441. FP → unnecessary investigation; FN → issue undetected. Synthetic success ≠ production readiness.
- **Visual concept:** Native clustered bar chart (F1 test vs full per detector); two confusion matrices; FP/FN consequence cards.
- **Citation:** Project: 15_Execution_Evidence/06_dq_anomaly/step11_train_anomaly.json; 16_Technical_Documentation/data_quality_and_anomaly.md §6
- **Transition:** Every one of these numbers depends on a threshold.

## Slide 32 — Threshold calibration: sensitivity versus alert workload

- **Section:** K. Evaluation · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Show how the threshold changes alert volume and trade-offs; list model limitations.
- **Key content:** Actual (latest V1 training scores, no labels used): threshold at training q0.90 = 0.0057 → 59 of 554 days flagged (18 after split); q0.95 = 0.0485 → 25 (4); q0.99 = 0.1224 → 7 (2). Lower threshold: more sensitivity, more false alarms, more workload. Higher: fewer alerts, more missed issues. Calibrate on evidence and operational capacity; no universal threshold. Limitations: dirty history, changing normal, seasonality, few observations, no root cause, drift. Controls: monitoring, human feedback, threshold review, controlled retraining, versioning.
- **Visual concept:** Native bar chart (alerts per threshold) + trade-off arrows + limitations/controls list.
- **Citation:** Project: outputs/anomaly/anomaly_training_scores.csv; config.yaml (threshold_quantile 0.95)
- **Transition:** How do rule results and anomaly results combine into one decision?

## Slide 33 — The quality gate decides; quarantine keeps evidence

- **Section:** L. Quality Gate & Quarantine · **Status:** CORE · **Estimated duration:** 2,5 min
- **Learning objective:** Explain gate outcomes, the rules × AI decision matrix and quarantine/reprocessing.
- **Key content:** Outcomes: Publish, Warn, Quarantine, Hold, Block. Project gate (decide_gate): any CRITICAL (custom or GX) → FAIL → run BLOCKED, batch held (QUALITY_GATE_FAIL row), watermark not committed → re-extracted after fix; ERROR → rows quarantined; WARNING → published + recorded (PASS_WITH_WARNINGS); none → PASS. Anomaly results never block: PENDING_REVIEW. Matrix: Pass+Normal → publish; Pass+Unusual → publish + investigate (project) / warn or hold per policy; Critical+Normal → block/quarantine; Critical+Unusual → block + escalate. A normal anomaly score never overrides a critical rule. Quarantine record (staging.quarantine): run_id, table, record_pk, rule_id, severity, reason, payload, quarantined_at, review_status, resolved_at. Owner and automated correction/re-validation workflow: not implemented (conceptual). Never silently delete.
- **Visual concept:** Left: 2×2 decision matrix. Right: quarantine flow Invalid → Quarantine → Investigate → Correct/Approve → Revalidate → Reprocess with 'implemented' vs 'conceptual' badges.
- **Citation:** Project: msig_de/quality.py (decide_gate); msig_de/pipeline.py (t_quarantine_batch); 03_Database_Setup/sql/03_staging_tables.sql (staging.quarantine)
- **Transition:** Put it all together: one architecture, three scenarios.

## Slide 34 — Integrated architecture and three tested scenarios

- **Section:** M. Integrated Case · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Connect all components and show actual scenario evidence.
- **Key content:** Architecture: synthetic source (PostgreSQL 16 local) → extract → raw staging → transform → profile (YData offline + in-pipeline) → GX + custom rules → quarantine → batch_metrics → statistical + IF inference → quality gate → warehouse publish → reconciliation → monitoring metadata. Roles: PostgreSQL storage; SQL/Python processing; YData exploration; GX deterministic validation; scikit-learn ML; Airflow orchestration (M5). Scenario A normal (3 Jul): 87 claims extracted, 1 quarantined, 86 published, reconciliation PASS. Scenario B DQ failure (9 Jul, 35% injected): 13 of 72 claims rows failed 18.1% → CLM_AMOUNT_POSITIVE, CLM_STATUS_VALID escalated CRITICAL + 2 GX CRITICAL → gate FAIL → BLOCKED. Scenario C anomaly (4–5 Jul): spike 116 vs 22, missing 0 vs 17 → robust_seasonal flagged (20.04, 4.12), IF not flagged → run SUCCESS + PENDING_REVIEW + alerts.
- **Visual concept:** Architecture strip with technology role chips; three scenario cards (input · detection · output · decision · evidence).
- **Citation:** Project: 15_Execution_Evidence/11_scenarios/scenario_A.json, scenario_B.json, scenario_C.json; PROJECT_STATUS.md (Supabase BLOCKED_BY_CREDENTIALS)
- **Transition:** Now you run it: the guided practice.

## Slide 35 — Guided practice (20 minutes): from profile to checklist

- **Section:** N. Guided Practice · **Status:** CORE · **Estimated duration:** 20 min
- **Learning objective:** Connect concepts to the existing Lab M3 within 20 minutes.
- **Key content:** Demo 1 profiling: step08 --mode minimal (trainer). Demo 2 rules + gate: step10 --run-type FULL → checklist (trainer). Exercise M3.3 (participants): add CLM_LATE_REPORTING (> 14 days, WARNING/RECORD) in latihan/m3_rule_baru.py, enable MSIG_EXTRA_RULES, run step05 --simulate 1 and step10. Demo 3–5 statistics + IF: step11 --activate, step12 (trainer). Demo 6 gate: scenario B evidence. Exercise M3.4 (follow-up): no-look-ahead Z-score in latihan/m3_detektor.py. Check: python 17_Praktikum/cek.py M3 (target 10 passed). LAB.md is ±90 min; this slot covers M3.3 hands-on.
- **Visual concept:** Timeline 0–20 min with who/what; command cards; expected outputs.
- **Citation:** Project: 17_Praktikum/M3_Data_Quality_Anomaly/LAB.md; latihan/*.py; 17_Praktikum/cek.py
- **Transition:** The output of all this: the Data Quality Checklist.

## Slide 36 — The Data Quality Checklist: from requirement to executable control

- **Section:** O. Data Quality Checklist · **Status:** CORE · **Estimated duration:** 2 min
- **Learning objective:** Present the official output: reusable template + completed project example.
- **Key content:** Sections: dataset identification (name, purpose, source, target, owner, grain, frequency); DQ controls (schema, completeness, uniqueness, validity, consistency, referential integrity, timeliness, accuracy, reconciliation); anomaly controls (metric, baseline, method, model version, threshold, alert, review); operational controls (severity, checkpoint, failure action, quarantine, owner, escalation, evidence, review frequency). Columns: Rule ID · Dimension · Dataset/Column · Rule or metric · Threshold · Method · Severity · Checkpoint · Failure action · Evidence. Generated by step10: outputs/dq/data_quality_checklist.md; full template in M3_Data_Quality_Checklist.md.
- **Visual concept:** Four-block checklist anatomy + example table (6 rows from the project).
- **Citation:** Project: outputs/dq/data_quality_checklist.md; config.yaml; M3_Data_Quality_Checklist.md
- **Transition:** Summary, knowledge check and the bridge to M4.

## Slide 37 — Understand. Define. Detect. Protect.

- **Section:** P. Summary · **Status:** CORE · **Estimated duration:** 3 min
- **Learning objective:** Summarise, check understanding and transition to M4.
- **Key content:** Profiling: understand condition and characteristics. Rules: define and enforce what is acceptable. Statistical & AI anomaly detection: detect what is unusual. Quality gate: protect downstream systems with an approved policy. Knowledge check (5): profiling vs validation; why a large claim is not necessarily invalid; when statistical thresholds are sufficient; can a normal anomaly score override a critical failure; why an anomaly score is not a probability. Output: Data Quality Checklist. Next: M4 — Pipeline Reliability: how do we monitor pipeline health, alert and prevent incidents?
- **Visual concept:** Four pillars + five question cards + M4 bridge banner.
- **Citation:** —
- **Transition:** M4 — Pipeline Reliability.

## Slide 38 — References

- **Section:** References · **Status:** OPTIONAL_REFERENCE · **Estimated duration:** 0 min
- **Learning objective:** Verified sources.
- **Key content:** Research, standards, official documentation, project evidence.
- **Visual concept:** Two-column list.
- **Citation:** See M3_Reference_Register.md
- **Transition:** —
