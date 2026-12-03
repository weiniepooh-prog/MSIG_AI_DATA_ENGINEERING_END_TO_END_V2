# M7 — End-to-End Project (Workshop) · Slide Storyboard

Deck: `M7_End_To_End_Project_Workshop_MSIG.pptx` — 25 slides (24 CORE + 1 optional reference slide).
Day 2 · 13.00–14.30 · 90 minutes · Output: **Working Prototype**.
Stages: UNDERSTAND → DESIGN → PREPARE → BUILD & EXECUTE → ORCHESTRATE & MONITOR → TEST & VALIDATE → DEMONSTRATE.
Slide minutes total **90**. Hands-on work happens *during* the step slides (the slide stays on screen while groups run the step).

> All data, architecture and results are from the synthetic training project. Reference numbers come from the trainer's recorded runs (`15_Execution_Evidence/`), not from participants.

## Overview

| # | Title | Stage | Core/Optional | Min |
|---|---|---|---|---|
| 1 | M7 — End-to-End Project (Workshop) | Understand | CORE | 0,5 |
| 2 | Today's output: a working, governed prototype | Understand | CORE | 1,5 |
| 3 | A life insurer needs trusted claims data — fast, observable and safe | Understand | CORE | 1,5 |
| 4 | Every business need maps to a capability that already exists | Understand | CORE | 1,5 |
| 5 | One pipeline: data flow, quality gate, three AI roles, controls around it | Design | CORE | 4 |
| 6 | Technology stack and where each module shows up | Design | CORE | 2 |
| 7 | Five schemas and the folders you will touch | Design | CORE | 2 |
| 8 | Readiness check: green before you start | Prepare | CORE | 2 |
| 9 | Workshop roadmap: predict, run, observe, decide, prove | Prepare | CORE | 5 |
| 10 | Step 1 — Ingest a new business day incrementally | Build & Execute | CORE | 5 |
| 11 | Step 2 — Check the SQL: grain first, then joins, then numbers | Build & Execute | CORE | 5 |
| 12 | Step 3 — Data quality decides what may be published | Build & Execute | CORE | 5 |
| 13 | Step 4A — DETECT flags unusual batches for investigation | Build & Execute | CORE | 5 |
| 14 | Step 4B — ENRICH adds an advisory risk score | Build & Execute | CORE | 6 |
| 15 | Step 4C — DIAGNOSE drafts; a human decides | Build & Execute | CORE | 8 |
| 16 | Step 5 — Airflow runs the same tasks as one workflow | Orchestrate & Monitor | CORE | 9 |
| 17 | Step 6 — Monitoring: did it run, is data fresh, act? | Orchestrate & Monitor | CORE | 7 |
| 18 | Step 7 — Governance: verify controls, not just list them | Test & Validate | CORE | 3 |
| 19 | The app shows the pipeline's results — it is not the pipeline | Test & Validate | CORE | 2 |
| 20 | Test normal and abnormal behaviour — predict, run, compare | Test & Validate | CORE | 5 |
| 21 | Acceptance: never 'passed' without evidence | Demonstrate | CORE | 4 |
| 22 | Hand-over for M8: six short evidence blocks | Demonstrate | CORE | 2 |
| 23 | When something breaks: diagnose safely, fall back honestly | Demonstrate | CORE | 1 |
| 24 | What you built and validated — and what M8 will ask | Demonstrate | CORE | 3 |
| 25 | References | References | OPTIONAL | 0 |
| | **Total** | | | **90** |

## Slide 1 — M7 — End-to-End Project (Workshop)
| Field | Content |
|---|---|
| Slide # | 1 |
| Stage | Understand |
| Objective | Open M7. |
| Main content | Title, Day 2 13.00–14.30, syllabus 'Build a simple solution from a real scenario', output 'Working Prototype', principle. |
| Visual | Seven workshop stages on the cover. |
| Participant activity | — |
| Trainer activity | Open the session. |
| Supporting file | — |
| Expected output | — |
| Validation | — |
| Reference | — |
| Duration | 0,5 min |
| Core / Optional | CORE |
| Transition | What we will build today. |

## Slide 2 — Today's output: a working, governed prototype
| Field | Content |
|---|---|
| Slide # | 2 |
| Stage | Understand |
| Objective | Define the expected output and the seven stages. |
| Main content | Seven stages: UNDERSTAND → DESIGN → PREPARE → BUILD & EXECUTE → ORCHESTRATE & MONITOR → TEST & VALIDATE → DEMONSTRATE. Output = Working Prototype: (1) a scenario run end-to-end with expected vs actual, (2) evidence files, (3) one group modification (stretch), (4) filled worksheet for M8. Working = runs · Validated = expected vs actual · Observable = runs, metrics, alerts · Governed = controls + honest gaps. |
| Visual | Stage chevrons + four-quality badge (working · validated · observable · governed). |
| Participant activity | Form groups (3–5 people, one running laptop). |
| Trainer activity | State output and rules. |
| Supporting file | 17_Praktikum/M7_Workshop/latihan/m7_lembar_kerja_kelompok.md |
| Expected output | Groups know the four acceptance qualities |
| Validation | Each group can state its target scenario |
| Reference | Project: 17_Praktikum/M7_Workshop/LAB.md · 11_End_To_End_Workshop/README.md |
| Duration | 1,5 min |
| Core / Optional | CORE |
| Transition | The business scenario. |

## Slide 3 — A life insurer needs trusted claims data — fast, observable and safe
| Field | Content |
|---|---|
| Slide # | 3 |
| Stage | Understand |
| Objective | Present the synthetic insurance problem behind the prototype. |
| Main content | Hypothetical life & health insurer. Source system (PostgreSQL schema source): customers, products, policies, beneficiaries, premium schedules & payments, claims, claim assessments, settlements, investigation outcomes, agents. Daily business simulated by a simulation clock. Problems the workshop scenarios reproduce: corrupted claims feed (negative amount, unknown status), unexpected volume spike / missing batch, network timeout and failed publish (with injected text in logs), need for claim prioritisation, auditor request for access evidence, new dataset version, schema drift. All data synthetic. |
| Visual | Problem map: source system → daily feed → seven problem bubbles, each tagged with its scenario letter. |
| Participant activity | Pick a scenario (recommended B, D or C). |
| Trainer activity | Tell the story, not the tools. |
| Supporting file | 11_End_To_End_Workshop/step20_run_end_to_end.py |
| Expected output | — |
| Validation | — |
| Reference | Project: 03_Database_Setup/sql/02_source_tables.sql · 17_Praktikum/M7_Workshop/LAB.md (scenarios A–G) · msig_de/simulator.py |
| Duration | 1,5 min |
| Core / Optional | CORE |
| Transition | What the business needs vs what we built. |

## Slide 4 — Every business need maps to a capability that already exists
| Field | Content |
|---|---|
| Slide # | 4 |
| Stage | Understand |
| Objective | Map business requirements to implemented capabilities and mark mandatory vs optional outputs. |
| Main content | Reliable daily data → full + incremental load with composite watermark · Accurate reporting → star schema, 3 marts, reconciliation · Trusted data → 33 custom rules + 22 GX expectations, quality gate, quarantine · Early warning → statistical detectors + Isolation Forest · Extra analytics → advisory claim risk score · Visibility → Prometheus (10 alert rules) + Grafana (5 dashboards) + Streamlit · Faster investigation → LLM diagnosis (REAL_API or OFFLINE_MOCK) + human review · Safe operation → classification, masking, 7 roles, 36 governance checks. Mandatory today: scenario run + evidence + worksheet. Optional: Airflow UI, Grafana (Full track), group modification, V2/V3. |
| Visual | Two-column mapping with status chips (tested / executed / optional). |
| Participant activity | Note which capabilities their scenario touches. |
| Trainer activity | Point out mandatory vs optional. |
| Supporting file | PROJECT_STATUS.md |
| Expected output | — |
| Validation | — |
| Reference | Project: PROJECT_STATUS.md (component status) |
| Duration | 1,5 min |
| Core / Optional | CORE |
| Transition | How it fits together. |

## Slide 5 — One pipeline: data flow, quality gate, three AI roles, controls around it
| Field | Content |
|---|---|
| Slide # | 5 |
| Stage | Design |
| Objective | Explain the end-to-end architecture progressively. |
| Main content | Main path: source → incremental_extract (watermark) → schema_validation → raw_staging → transform (stg_*) → profile · great_expectations · batch_metrics → anomaly_inference (DETECT) → quality_gate → PASS: claim_risk_classification + enrich (ENRICH) → warehouse_publish → refresh_data_marts → reconciliation → commit_watermark → update_metrics. FAIL: quarantine_batch → create_incident → llm_diagnosis (DIAGNOSE, sanitized) → human_review → notify → BLOCKED. Any task fails: incident_on_failure → llm_diagnosis_on_failure → human review → FAILED. Layers: Airflow or Python runner (orchestration), Prometheus/Grafana + Streamlit (observability), roles/classification/sanitization/audit (governance). |
| Visual | Layered architecture: three lanes (main, blocked, failure) + orchestration, monitoring and governance bands; DETECT blue, ENRICH green, DIAGNOSE purple. |
| Participant activity | Mark where their scenario will branch. |
| Trainer activity | Walk left to right; then the two failure lanes. |
| Supporting file | 09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py |
| Expected output | — |
| Validation | — |
| Reference | Project: 09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py · msig_de/pipeline.py |
| Duration | 4 min |
| Core / Optional | CORE |
| Transition | Which technologies sit behind each box. |

## Slide 6 — Technology stack and where each module shows up
| Field | Content |
|---|---|
| Slide # | 6 |
| Stage | Design |
| Objective | Show actual technologies and the module-to-component mapping. |
| Main content | Python 3.11 · PostgreSQL 16 local (Supabase coded, blocked by credentials) · pandas + SQL (ETL + ELT marts) · YData Profiling · Great Expectations 1.6 · scikit-learn (Isolation Forest, logistic regression; joblib artifacts) · LLM via OpenRouter qwen/qwen3.8-flash (REAL_API) or OFFLINE_MOCK; Anthropic provider not executed · Apache Airflow 2.10.5 (LocalExecutor) · Prometheus 3.16 + Grafana 13.3 + custom exporter · Streamlit app (12 pages) · Docker Compose: static only (blocked). VS Code + Claude Code for AI-assisted SQL (M2). Mapping M1–M8. |
| Visual | Stack layers table + module ribbon M1…M8 pointing at layers. |
| Participant activity | — |
| Trainer activity | Highlight blocked/illustrative items. |
| Supporting file | requirements.txt, requirements.lock.txt |
| Expected output | — |
| Validation | — |
| Reference | Project: PROJECT_STATUS.md · requirements.txt · 12_Application/README.md |
| Duration | 2 min |
| Core / Optional | CORE |
| Transition | Where the data lives. |

## Slide 7 — Five schemas and the folders you will touch
| Field | Content |
|---|---|
| Slide # | 7 |
| Stage | Design |
| Objective | Show the simplified data architecture, grain and project folder map. |
| Main content | Schemas: source (operational) → staging (raw_*, stg_*, quarantine, enriched_claims) → warehouse (dim_customer, dim_policy, dim_product, dim_agent, dim_date, fact_claim, fact_premium_payment, fact_premium_schedule, 3 marts) · monitoring (pipeline_runs, task_runs, dq_results, batch_metrics, anomaly_results, reconciliation, watermarks, incidents, alerts, metrics) · governance (model_registry, llm_interactions, human_review, audit_log, column_classification). Grain: fact_claim = one row per claim_number (+ risk score, model version, timestamp); batch_metrics / anomaly_results = one row per batch day. Folders: 02 data · 03 SQL/schema · 04 ingestion · 05 SQL · 06 DQ/anomaly · 08 AI + models · 09 DAGs · 10 governance · 11 workshop · 12 app · 15 evidence · 17 praktikum. |
| Visual | Simplified ERD of five schema blocks with key tables + folder tree with icons. |
| Participant activity | Open the project folder in VS Code. |
| Trainer activity | Show the folder tree once. |
| Supporting file | 03_Database_Setup/sql/ |
| Expected output | — |
| Validation | — |
| Reference | Project: 03_Database_Setup/sql/01–06 · 08_AI_Integration/models/<model>/<version>/model.joblib |
| Duration | 2 min |
| Core / Optional | CORE |
| Transition | Is your laptop ready? |

## Slide 8 — Readiness check: green before you start
| Field | Content |
|---|---|
| Slide # | 8 |
| Stage | Prepare |
| Objective | Verify the environment with existing checks; separate before-workshop and during-workshop work. |
| Main content | Before workshop (facilitators): Python 3.11 venv, requirements, PostgreSQL 16, .env (names only, never shown), Lab M1 bootstrap (generate V1 → step02 → step03 → step04 full load), Lab M3 step11 --activate, Lab M5 step13 --activate. During workshop check: python 17_Praktikum/00_Persiapan/cek_lingkungan.py (all ✅ Core) · python 17_Praktikum/cek.py semua · LLM mode (OFFLINE_MOCK default; REAL_API only with trainer key) · Full track optional: airflow.sh status, observability.sh status, Streamlit on 127.0.0.1:8501. |
| Visual | Readiness checklist table: component · check · expected · if it fails. |
| Participant activity | Run the readiness check. |
| Trainer activity | Wait until each group is green or assigned a fallback. |
| Supporting file | 17_Praktikum/00_Persiapan/cek_lingkungan.py |
| Expected output | 'Laptop siap untuk Jalur Inti' |
| Validation | All Core items ✅ |
| Reference | Project: 17_Praktikum/00_Persiapan/PERSIAPAN.md · 17_Praktikum/M1_Fundamentals/LAB.md |
| Duration | 2 min |
| Core / Optional | CORE |
| Transition | The roadmap for the next 70 minutes. |

## Slide 9 — Workshop roadmap: predict, run, observe, decide, prove
| Field | Content |
|---|---|
| Slide # | 9 |
| Stage | Prepare |
| Objective | Give the core 90-minute path, the optional path and group roles. |
| Main content | Core path: Step 1 ingestion → Step 2 SQL → Step 3 data quality → Step 4 AI (DETECT, ENRICH, DIAGNOSE) → Step 5 orchestration → Step 6 monitoring → Step 7 governance → scenario test → acceptance → worksheet. Group loop (LAB): predict first → run scenario → observe evidence → diagnose (AI + human) → fix & safe rerun → own modification → worksheet. Roles: data engineering · SQL & DQ · AI · workflow & monitoring · governance & evidence (combine roles in small groups). Optional path: Airflow UI, Grafana, V2 capstone (G), V3 drift, modification. LAB.md estimates ≈120 min; today = core path in 90. |
| Visual | Timeline 0–90 min with step blocks; loop diagram; role chips. |
| Participant activity | Fill worksheet sections 1–2 (prediction) before running anything. |
| Trainer activity | Enforce 'predict first'. |
| Supporting file | 17_Praktikum/M7_Workshop/latihan/m7_lembar_kerja_kelompok.md |
| Expected output | Prediction written before running |
| Validation | Worksheet sections 1–2 filled |
| Reference | Project: 17_Praktikum/M7_Workshop/LAB.md |
| Duration | 5 min |
| Core / Optional | CORE |
| Transition | Step 1 — ingestion. |

## Slide 10 — Step 1 — Ingest a new business day incrementally
| Field | Content |
|---|---|
| Slide # | 10 |
| Stage | Build & Execute |
| Objective | Run incremental ingestion and prove idempotency. |
| Main content | Input: one simulated business day in source (simulate_batch). Action: python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --rerun. Output (LAB reference): new_claims 39, claim_updates 40, fact_claim 16,666 → 16,705, rerun_extracted 0, idempotent true. Checkpoint: watermark committed only after publish + reconciliation (commit_watermark). Validation: run SUCCESS; rerun extracts 0; reconciliation PASS; fact_claim grows by new claims only. |
| Visual | Objective · Input · Action · Expected output · Validation strip + before/after counters. |
| Participant activity | Run the command; read before / after / after_rerun. |
| Trainer activity | Explain why updates do not add rows. |
| Supporting file | 04_Data_Engineering_Fundamentals/step05_incremental_load.py |
| Expected output | idempotent: true; rerun_extracted: 0 |
| Validation | reconciliation PASS, watermark advanced once |
| Reference | Project: 17_Praktikum/M1_Fundamentals/LAB.md (Langkah 5) · msig_de/warehouse.py (commit_watermark) |
| Duration | 5 min |
| Core / Optional | CORE |
| Transition | Step 2 — SQL. |

## Slide 11 — Step 2 — Check the SQL: grain first, then joins, then numbers
| Field | Content |
|---|---|
| Slide # | 11 |
| Stage | Build & Execute |
| Objective | Use AI to review one existing SQL transformation and validate it. |
| Main content | Input: approved metadata (05_AI_Assisted_SQL/step06_extract_metadata.py output) + existing SQL. Action: python 05_AI_Assisted_SQL/step06b_validate_sql_pairs.py (7 wrong-vs-correct pairs) and read 04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql. AI prompt task: explain the grain, find a wrong join assumption, suggest readability changes — metadata only, no data, no keys. Validation: one row per claim / policy / month as intended; COUNT(*) = COUNT(DISTINCT key); totals match reconciliation; no double counting (tested in test_sql_correctness.py). Rule: optimisation claims need EXPLAIN or benchmark evidence. |
| Visual | Annotated SQL fragment (grain + join) + wrong vs correct mini table. |
| Participant activity | Run the validator; ask the AI assistant about one mart query using approved metadata. |
| Trainer activity | Show one wrong vs correct pair. |
| Supporting file | 05_AI_Assisted_SQL/step06b_validate_sql_pairs.py |
| Expected output | 7/7 pairs behave as documented |
| Validation | grain + count checks |
| Reference | Project: 05_AI_Assisted_SQL/ · 04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql · 14_Testing/tests/test_sql_correctness.py |
| Duration | 5 min |
| Core / Optional | CORE |
| Transition | Step 3 — data quality. |

## Slide 12 — Step 3 — Data quality decides what may be published
| Field | Content |
|---|---|
| Slide # | 12 |
| Stage | Build & Execute |
| Objective | Run validation and read the gate decision. |
| Main content | Input: staged batch. Action: python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py --run-type FULL (profiling output: step08_profile_data.py). Rules: 33 custom + 22 GX expectations with severity. Gate policy: block on CRITICAL · quarantine on ERROR and CRITICAL · warnings allowed · error rate > 5 % escalates to CRITICAL. Decisions: PASS · PASS_WITH_WARNINGS · FAIL (BLOCKED). Reference scenario B: 33 rules evaluated; CRITICAL CLM_AMOUNT_POSITIVE, CLM_STATUS_VALID + 2 GX rules; 28 records quarantined; nothing published; watermark not committed. Note: the quality_gate TASK can succeed while its DECISION is FAIL. |
| Visual | Rule results table (rule · severity · failed rows) → gate decision diamond with three outcomes. |
| Participant activity | Run validation; find the gate decision and quarantined counts. |
| Trainer activity | Explain task success ≠ data accepted. |
| Supporting file | 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py |
| Expected output | dq_results rows; gate decision |
| Validation | decision matches severity policy |
| Reference | Project: 15_Execution_Evidence/11_scenarios/scenario_B.json · msig_de/quality.py · 06_Data_Quality_Anomaly_Detection/ |
| Duration | 5 min |
| Core / Optional | CORE |
| Transition | Step 4A — DETECT. |

## Slide 13 — Step 4A — DETECT flags unusual batches for investigation
| Field | Content |
|---|---|
| Slide # | 13 |
| Stage | Build & Execute |
| Objective | Run anomaly inference and interpret the result honestly. |
| Main content | Input: monitoring.batch_metrics (volume, missing, duplicate, invalid, late rates per batch day). Action: python 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py (ACTIVE model from registry, hash-verified). Output: monitoring.anomaly_results — detector, anomaly_score, is_anomaly, review_status, model version. Reference scenario C: volume spike 116 claims vs seasonal baseline 22 → robust_seasonal flagged (score 20.0), Isolation Forest did NOT flag; missing batch 0 vs 17 → robust_seasonal flagged, IF did not. Decision: run continues, PENDING_REVIEW + alert — investigate, not reject. |
| Visual | Batch metric → two detectors → flag → policy; real Streamlit 'Anomali & Baseline' chart (TRAINER REFERENCE). |
| Participant activity | Run detection; compare the two detectors. |
| Trainer activity | Discuss why the baseline beat ML here. |
| Supporting file | 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py |
| Expected output | anomaly_results rows with review_status |
| Validation | flag → PENDING_REVIEW, run not blocked |
| Reference | Project: 15_Execution_Evidence/11_scenarios/scenario_C.json · 15_Execution_Evidence/12_application/screenshots/anomalies_baseline.png · known_limitations.md #3 |
| Duration | 5 min |
| Core / Optional | CORE |
| Transition | Step 4B — ENRICH. |

## Slide 14 — Step 4B — ENRICH adds an advisory risk score
| Field | Content |
|---|---|
| Slide # | 14 |
| Stage | Build & Execute |
| Objective | Run enrichment and compare before vs after. |
| Main content | Input: valid claims of the passed batch; features: claim and payment behaviour (no name, email or ID). Action: python 08_AI_Integration/step14_enrich_claim_data.py (after step05 --simulate 1). Output in warehouse.fact_claim: claim_risk_score, claim_risk_category (LOW < 0.15 ≤ MEDIUM < 0.30 ≤ HIGH), risk_model_version, risk_inference_timestamp. Reference scenario E: 80 claims scored — HIGH 10, MEDIUM 20, LOW 50; model v20261202064042 (logistic regression) = ACTIVE. Historical claims loaded before activation stay NOT_SCORED. Advisory only: never changes claim_status. |
| Visual | Step strip + table of the four columns ENRICH adds to fact_claim + HIGH/MEDIUM/LOW distribution from scenario E (reference). |
| Participant activity | Run enrichment; check one claim before and after. |
| Trainer activity | Stress advisory-only. |
| Supporting file | 08_AI_Integration/step14_enrich_claim_data.py |
| Expected output | new claims carry score, category, version, timestamp |
| Validation | scored version == ACTIVE registry version |
| Reference | Project: 15_Execution_Evidence/11_scenarios/scenario_E.json · 15_Execution_Evidence/12_application/screenshots/ai_claims.png · 08_AI_Integration/ |
| Duration | 6 min |
| Core / Optional | CORE |
| Transition | Step 4C — DIAGNOSE. |

## Slide 15 — Step 4C — DIAGNOSE drafts; a human decides
| Field | Content |
|---|---|
| Slide # | 15 |
| Stage | Build & Execute |
| Objective | Run incident diagnosis, validate the output and separate facts from hypotheses. |
| Main content | Input: incident from a blocked/failed run; context sanitized in code (secrets, PII, injection patterns), wrapped as untrusted log. Action: python 08_AI_Integration/step17_analyze_incident.py (default OFFLINE_MOCK; --mode REAL_API only with trainer key) → python 08_AI_Integration/step18_validate_ai_output.py. Output fields: incident_summary, severity, observed_evidence, possible_root_causes, recommended_investigation, suggested_remediation, uncertainty, human_review_required. Reference: B — REAL_API OpenRouter qwen/qwen3.8-flash, VALID, 134.9 s; D — 2 injection patterns neutralised, VALID, 50.9 s. Original incident status preserved; review via governance_reviewer. |
| Visual | Incident → sanitize → LLM → validate → review flow; fact vs hypothesis two-column card. |
| Participant activity | Run diagnosis; mark observed_evidence vs possible_root_causes; decide approve / reject / investigate. |
| Trainer activity | Show one REAL_API output from evidence. |
| Supporting file | 08_AI_Integration/step17_analyze_incident.py |
| Expected output | validation_status VALID; mode labelled |
| Validation | facts vs hypotheses marked; human decision written |
| Reference | Project: 15_Execution_Evidence/11_scenarios/scenario_B.json, scenario_D.json · 08_AI_Integration/ · msig_de/llm.py |
| Duration | 8 min |
| Core / Optional | CORE |
| Transition | Step 5 — orchestration. |

## Slide 16 — Step 5 — Airflow runs the same tasks as one workflow
| Field | Content |
|---|---|
| Slide # | 16 |
| Stage | Orchestrate & Monitor |
| Objective | Read the actual DAG and run or inspect it. |
| Main content | DAG msig_04_main_ai_pipeline (daily, max_active_runs=1). Main: initialize → source_availability → incremental_extract → schema_validation → raw_staging → transform → [profile · great_expectations · batch_metrics → anomaly_inference] → quality_gate → gate_branch. PASS: claim_risk_classification → enrich → warehouse_publish → refresh_data_marts → reconciliation → commit_watermark → update_metrics → finalize. FAIL: quarantine_batch → create_incident → llm_diagnosis → human_review → notify → mark_run_blocked. Any failure (one_failed): incident_on_failure → llm_diagnosis_on_failure → human_review_on_failure → notify_on_failure → mark_run_failed. Full track: bash 09_Airflow_Orchestration/airflow.sh start → UI 127.0.0.1:8080 → .venv/bin/python 09_Airflow_Orchestration/af_api.py trigger msig_04_main_ai_pipeline --conf '{"mode":"INCREMENTAL"}' --wait. Core track: Python runner (same tasks) via step20. |
| Visual | Editable DAG diagram coloured by task type (processing, validation, DETECT, ENRICH, DIAGNOSE, gate, publish, monitoring) (the same graph appears in the Airflow UI — trainer reference screenshot airflow_main_dag_graph.png, shown only if needed). |
| Participant activity | Core: read the DAG file and map tasks to steps 1–4. Full: trigger and watch Graph view. |
| Trainer activity | Demo a trigger or show the recorded grid. |
| Supporting file | 09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py |
| Expected output | PASS branch tasks success; others skipped |
| Validation | finalize success, reconciliation PASS, watermark committed |
| Reference | Project: 09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py · 09_Airflow_Orchestration/README.md · 15_Execution_Evidence/screenshots/airflow_main_dag_graph.png · Apache Airflow docs (DAGs, trigger rules) |
| Duration | 9 min |
| Core / Optional | CORE |
| Transition | Step 6 — monitoring. |

## Slide 17 — Step 6 — Monitoring: did it run, is data fresh, act?
| Field | Content |
|---|---|
| Slide # | 17 |
| Stage | Orchestrate & Monitor |
| Objective | Inspect operational evidence and decide whether investigation is needed. |
| Main content | Core track: Streamlit pages 4 (Pipeline & Rekonsiliasi), 6 (Profiling & Data Quality), 9 (Incident & Human Review); SQL on monitoring.pipeline_runs, reconciliation, alerts. Full track: bash 13_Infrastructure/native/observability.sh start/status → exporter + Prometheus (9090) + Grafana (3000); python 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py. Prometheus: 10 alert rules (e.g. QualityGateFailed, PipelineRunFailed, AbnormalBatchVolume, MissingClaimBatch, FreshnessLag). Grafana: 5 dashboards. Reliability checkpoint: status? records accounted? fresh? critical errors? AI tasks failing? investigation needed? |
| Visual | Real Grafana pipeline overview + AI & incidents dashboards (TRAINER REFERENCE) + six-question checkpoint card. |
| Participant activity | Answer the six questions for their run. |
| Trainer activity | Show B → QualityGateFailed, D → PipelineRunFailed. |
| Supporting file | 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py |
| Expected output | metrics updated; alerts visible for B / D |
| Validation | six checkpoint questions answered with evidence |
| Reference | Project: 13_Infrastructure/native/observability.sh · 07_Pipeline_Reliability/ · 15_Execution_Evidence/screenshots/grafana_01_pipeline_overview.png, grafana_05_ai_incidents.png · Prometheus & Grafana docs |
| Duration | 7 min |
| Core / Optional | CORE |
| Transition | Step 7 — governance. |

## Slide 18 — Step 7 — Governance: verify controls, not just list them
| Field | Content |
|---|---|
| Slide # | 18 |
| Stage | Test & Validate |
| Objective | Run the governance checks and fill the M6 checklist rows. |
| Main content | Action: python 10_AI_Governance_Security/step19_execute_governance_checks.py → 36/36 PASS (reference; exit 5 on any FAIL) — 23 privilege tests (e.g. analyst email DENIED), masking, pseudonymisation, AI payload sanitised, model hash + one ACTIVE, classification 117/117, no keys committed; writes governance.audit_log. Traceability: run_id → model version → output → validation → review. Checklist: latihan/m6_governance_checklist.md — present · verified · not verified · gaps (owner login, no RLS, .env not a vault, no fairness test). Not a compliance claim. |
| Visual | Controls placed on the architecture (privacy, access, AI, audit) + real Streamlit Governance & Audit screenshot. |
| Participant activity | Run checks; fill 3 checklist rows with evidence. |
| Trainer activity | Distinguish implemented vs tested. |
| Supporting file | 10_AI_Governance_Security/step19_execute_governance_checks.py |
| Expected output | 36/36 PASS |
| Validation | denied operations listed; audit rows written |
| Reference | Project: 10_AI_Governance_Security/ · 15_Execution_Evidence/11_scenarios/scenario_F.json · 15_Execution_Evidence/12_application/screenshots/governance_audit.png · M6_Governance_Checklist.md |
| Duration | 3 min |
| Core / Optional | CORE |
| Transition | The application view. |

## Slide 19 — The app shows the pipeline's results — it is not the pipeline
| Field | Content |
|---|---|
| Slide # | 19 |
| Stage | Test & Validate |
| Objective | Navigate the actual Streamlit app and separate it from pipeline, Airflow and monitoring. |
| Main content | Run: streamlit run 12_Application/app.py --server.port 8501 --server.address 127.0.0.1. 12 pages: 1 Overview & Arsitektur · 2 Operasi Asuransi (simulasi) · 3 Database Explorer & ERD · 4 Pipeline & Rekonsiliasi · 5 SQL Engineering & Plans · 6 Profiling & Data Quality · 7 Anomali & Baseline · 8 Klaim Ter-enrich AI · 9 Incident & Human Review · 10 Governance & Audit · 11 System Health & Tools · 12 Kontrol Skenario Aman. Reads stored results; can trigger runs and inject scenarios (with confirmation checkbox); write actions not executed in testing. App works ≠ pipeline proven. |
| Visual | Page map grouped by module + app/pipeline/Airflow/monitoring separation diagram. |
| Participant activity | Open pages 4, 6–10 for their scenario. |
| Trainer activity | Show where each page's data comes from. |
| Supporting file | 12_Application/app.py |
| Expected output | pages render with synthetic-data banner |
| Validation | values match monitoring tables |
| Reference | Project: 12_Application/README.md · 14_Testing/tests/test_app_pages.py (27 passed) · 15_Execution_Evidence/12_application/ |
| Duration | 2 min |
| Core / Optional | CORE |
| Transition | Scenario testing. |

## Slide 20 — Test normal and abnormal behaviour — predict, run, compare
| Field | Content |
|---|---|
| Slide # | 20 |
| Stage | Test & Validate |
| Objective | Run the group scenario with step20 and compare expected vs actual. |
| Main content | Command: python 11_End_To_End_Workshop/step20_run_end_to_end.py --scenarios <X> → 15_Execution_Evidence/11_scenarios/scenario_<X>.json (expectation · passed · actual); exit 6 if any expectation fails. Reference results: A normal 4/4 · B DQ failure 9/9 · C anomaly 8/8 · D failure + diagnosis 10/10 · E enrichment 2/2 · F governance 3/3 · G V2 capstone 2/2 · V3 schema drift 1/1 (39/39). CORE: A + one of B/C/D + E evidence + F. OPTIONAL: G, V3, extra failures. Check: python 17_Praktikum/cek.py M7. |
| Visual | Normal vs abnormal lanes + scenario matrix (expected · reference result · group result blank). |
| Participant activity | Run A and their scenario; compare with their prediction. |
| Trainer activity | Collect surprising differences for M8. |
| Supporting file | 11_End_To_End_Workshop/step20_run_end_to_end.py |
| Expected output | scenario_<X>.json with all expectations |
| Validation | group result vs prediction; cek.py M7 ✅ |
| Reference | Project: 11_End_To_End_Workshop/README.md · 15_Execution_Evidence/11_scenarios/scenario_summary.md |
| Duration | 5 min |
| Core / Optional | CORE |
| Transition | When is the prototype accepted? |

## Slide 21 — Acceptance: never 'passed' without evidence
| Field | Content |
|---|---|
| Slide # | 21 |
| Stage | Demonstrate |
| Objective | Apply the acceptance checklist across functional, data, AI, operational and governance areas. |
| Main content | Functional: data available, ingestion, transformation, DQ, AI tasks, orchestration, app. Data: records accounted (reconciliation), grain, critical rules enforced, freshness. AI: ACTIVE artifacts, valid outputs, anomaly interpreted, risk advisory, LLM controlled, no policy bypass. Operational: runs observable, failures visible, alerts/incidents, retry and safe rerun, watermark safe. Governance: sensitive data protected, AI context approved, no credentials exposed, traceable outputs, human review, gaps named. Matrix: ID · component · requirement · test · expected · actual · evidence · status (Passed · Failed · Partially passed · Not executed · Not applicable · Evidence unavailable). Workshop prototype ≠ production-ready. |
| Visual | Five acceptance cards + matrix with one reference row and blank group rows. |
| Participant activity | Fill at least 6 acceptance rows. |
| Trainer activity | Spot-check one 'Passed' per group. |
| Supporting file | M7_Working_Prototype_Acceptance_Checklist.md |
| Expected output | matrix filled with honest statuses |
| Validation | every Passed has evidence |
| Reference | Deliverable: M7_Working_Prototype_Acceptance_Checklist.md |
| Duration | 4 min |
| Core / Optional | CORE |
| Transition | What to hand over for M8. |

## Slide 22 — Hand-over for M8: six short evidence blocks
| Field | Content |
|---|---|
| Slide # | 22 |
| Stage | Demonstrate |
| Objective | Define concise participant deliverables. |
| Main content | O1 solution overview (problem, architecture, components) · O2 execution evidence (ingestion, SQL, DQ, AI, workflow, monitoring, app) · O3 scenario results (expected vs actual, status, evidence) · O4 governance checklist rows · O5 demo talking points (data flow, AI value, monitoring, failure, controls, evidence) · O6 lessons and improvements. Files: m7_lembar_kerja_kelompok.md + scenario_<X>.json + screenshots → M8 template. |
| Visual | Six-block deliverable card feeding the M8 template. |
| Participant activity | Save evidence paths and screenshots. |
| Trainer activity | Remind: no new documentation, only evidence. |
| Supporting file | 17_Praktikum/M7_Workshop/latihan/m7_lembar_kerja_kelompok.md |
| Expected output | worksheet complete |
| Validation | cek.py M7 ✅ |
| Reference | Deliverable: M7_Participant_Deliverable_Template.md · Project: 17_Praktikum/M7_Workshop/latihan/m7_lembar_kerja_kelompok.md · M8_Participant_Final_Presentation_Template.pptx |
| Duration | 2 min |
| Core / Optional | CORE |
| Transition | If something breaks. |

## Slide 23 — When something breaks: diagnose safely, fall back honestly
| Field | Content |
|---|---|
| Slide # | 23 |
| Stage | Demonstrate |
| Objective | Give the most common verified issues and fallback activities. |
| Main content | connection refused → start PostgreSQL · role msig_* missing → step02_create_database_schema.py · env variable not set → create .env from .env.example · PSEUDONYM_SALT not set → generate salt · Refusing to commit watermark → fix cause, new run · Gate FAIL repeats → fix upstream, rerun · ports busy → lsof, stop old process · DAG missing → list-import-errors · LLM always FALLBACK → key/API, use labelled mock · two runs at once → never runner + DAG together. Fallbacks: recorded scenario JSON, screenshots, OFFLINE_MOCK, DAG file reading — always labelled RECORDED, never 'live'. |
| Visual | Symptom → check → action table + fallback ladder. |
| Participant activity | Ask a facilitator after one failed retry. |
| Trainer activity | Keep the room moving. |
| Supporting file | 16_Technical_Documentation/troubleshooting.md |
| Expected output | group unblocked or on fallback |
| Validation | fallback labelled |
| Reference | Project: 16_Technical_Documentation/troubleshooting.md · 17_Praktikum/00_Persiapan/PERSIAPAN.md · Deliverable: M7_Workshop_Troubleshooting_Guide.md |
| Duration | 1 min |
| Core / Optional | CORE |
| Transition | Summary and M8. |

## Slide 24 — What you built and validated — and what M8 will ask
| Field | Content |
|---|---|
| Slide # | 24 |
| Stage | Demonstrate |
| Objective | Summarise the six capabilities, confirm the Working Prototype and prepare M8. |
| Main content | DATA ENGINEERING ingest, transform, publish · DATA QUALITY understand and validate · AI detect, enrich, support investigation · ORCHESTRATION coordinate the workflow · MONITORING observe reliability · GOVERNANCE protect data, control AI, stay accountable. Output: Working Prototype. M8 (14.45): business problem, solution, architecture, AI integration, demo, testing evidence, governance, limitations, feedback, improvements — 7–8 min per group. |
| Visual | Six capability tiles → Working Prototype badge → M8 agenda strip. |
| Participant activity | Move evidence into the M8 template during the break. |
| Trainer activity | Announce M8 order. |
| Supporting file | — |
| Expected output | each group has evidence for M8 |
| Validation | cek.py M7 ✅ |
| Reference | Next: M8_Participant_Final_Presentation_Template.pptx |
| Duration | 3 min |
| Core / Optional | CORE |
| Transition | M8 — Presentation & Discussion. |

## Slide 25 — References
| Field | Content |
|---|---|
| Slide # | 25 |
| Stage | References |
| Objective | List sources. |
| Main content | Project artifacts and official documentation. |
| Visual | Two-column list. |
| Participant activity | — |
| Trainer activity | — |
| Supporting file | — |
| Expected output | — |
| Validation | — |
| Reference | — |
| Duration | 0 min |
| Core / Optional | OPTIONAL |
| Transition | End. |
