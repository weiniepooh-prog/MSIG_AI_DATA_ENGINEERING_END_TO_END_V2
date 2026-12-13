# M5 — Reference Register

External sources were checked online on 3 December 2026 unless marked otherwise. Project sources come from `MSIG_AI_DATA_ENGINEERING_END_TO_END_V2`, a synthetic training project.

## A. External references

| ID | Title | Author / organisation | Year / version | URL / DOI | Supported claim | Slides | Verification |
|---|---|---|---|---|---|---|---|
| R1 | Core Concepts — DAGs (Branching, Trigger Rules) | Apache Software Foundation | Airflow 2.10.5 | https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dags.html | Branch task returns task id(s); other paths skipped. all_success is the default; one_failed runs when at least one upstream failed. | 26, 23 | Checked |
| R2 | Core Concepts — XComs | Apache Software Foundation | Airflow 2.10.5 | https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/xcoms.html | XComs are for small amounts of data, not large values like dataframes; default backend is the Airflow DB. | 25 | Checked |
| R3 | Core Concepts — Tasks | Apache Software Foundation | Airflow 2.10.5 | https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/tasks.html | task instances, states, retries, execution_timeout | 24, 26 | Checked in M4 session |
| R4 | Managed Service for Apache Airflow (formerly Cloud Composer) — documentation & concepts | Google Cloud | accessed 2026-12-03 | https://docs.cloud.google.com/composer/docs ; https://docs.cloud.google.com/composer/docs/concepts | Product renamed. Environment = GKE cluster (schedulers, triggerers, workers), web server, Airflow DB, environment bucket; logs/metrics to Cloud Logging/Monitoring. Gen 3 supports Airflow 2 and 3. Customer manages DAGs, config options, connections, dependencies, IAM, networking, upgrades. | 32, 33 | Checked |
| R5 | Cloud Composer product page | Google Cloud | accessed 2026-12-03 | https://cloud.google.com/composer | managed workflow orchestration built on Apache Airflow; DAGs in Python | 32 | Checked |
| R6 | BigQuery, Cloud Storage, Secret Manager, IAM, Vertex AI, Cloud Monitoring documentation | Google Cloud | current | https://cloud.google.com/docs | named only as possible integration targets in the conceptual mapping | 33 | Product existence only; no capability claims beyond naming |
| R7 | Probability calibration (user guide 1.16) | scikit-learn developers | stable | https://scikit-learn.org/stable/modules/calibration.html | Calibration concept; Brier score mixes calibration and discrimination; LogisticRegression tends to be well calibrated. | 15 | Checked |
| R8 | LogisticRegression, RandomForestClassifier, Pipeline/ColumnTransformer, IsolationForest API docs | scikit-learn developers | stable | https://scikit-learn.org/stable/api/ | algorithm and preprocessing components used in the project | 9, 10, 15 | API names match project code |
| R9 | API Reference — chat completions; structured outputs (`response_format`) | OpenRouter | accessed 2026-12-03 | https://openrouter.ai/docs/api-reference/overview | `response_format: {type: 'json_object'}` enforces JSON; OpenAI-compatible schema; usage token counts | 20, 22 | Checked |
| R10 | Artificial Intelligence Risk Management Framework (AI RMF 1.0), NIST AI 100-1 | NIST (E. Tabassi) | 2023 | https://doi.org/10.6028/NIST.AI.100-1 | Context for trustworthy and controlled AI; detailed in M6 | 5, 36 | Checked |
| R11 | OWASP Top 10 for LLM Applications 2025 | OWASP GenAI Security Project | 2025 (released Nov 2024) | https://genai.owasp.org/llm-top-10/ | LLM01 Prompt Injection, LLM02 Sensitive Information Disclosure, LLM05 Improper Output Handling, LLM06 Excessive Agency | 5, 18, 19, 23 | Checked via secondary summaries listing the 2025 items; official page URL given |
| R12 | Hidden Technical Debt in Machine Learning Systems | Sculley, D., Holt, G., Golovin, D., Davydov, E., Phillips, T., Ebner, D., Chaudhary, V., Young, M., Crespo, J.-F., Dennison, D. | 2015, NeurIPS 28, pp. 2503–2511 | https://proceedings.neurips.cc/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html | ML systems incur ongoing maintenance and system-level debt (data dependencies, configuration, external change) | 4, 6 | Checked |
| R13 | The ML Test Score: A Rubric for ML Production Readiness and Technical Debt Reduction | Breck, E., Cai, S., Nielsen, E., Salib, M., Sculley, D. | 2017, IEEE Big Data | https://research.google/pubs/pub46555/ | 28 tests and monitoring needs for production ML; testing/monitoring as part of readiness | 8, 30 | Checked (Google Research page; full author list from the paper) |
| R14 | Isolation Forest | Liu, F. T., Ting, K. M., Zhou, Z.-H. | 2008, IEEE ICDM, 413–422 | doi:10.1109/ICDM.2008.17 | DETECT algorithm | 10 | Verified in M3 |

Not used: online inference serving frameworks, Agentic AI frameworks, vendor productivity claims. No performance statistics come from external sources.

## B. Project sources

| ID | Path | Supported claim | Slides |
|---|---|---|---|
| P1 | `08_AI_Integration/README.md`, `step13/14/17/18_*.py` | scripts, commands, advisory-only, LLM modes | 34, 55 |
| P2 | `08_AI_Integration/models/` (7 IF + 8 risk versions, joblib + metadata.json) | artifacts and versions | 9, 24 |
| P3 | `msig_de/model_registry.py` | CANDIDATE → ACTIVE → RETIRED, SHA-256 check | 9, 48 |
| P4 | `msig_de/anomaly.py`, `msig_de/anomaly_model.py` | DETECT features, scoring, outputs, NO_ACTIVE_MODEL | 11–14 |
| P5 | `msig_de/risk.py` | ENRICH features, leakage guard, training, selection rule, scoring, enrichment, policies | 16, 19–22, 24, 26 |
| P6 | `msig_de/warehouse.py` | fact_claim risk columns, COALESCE upsert | 24 |
| P7 | `msig_de/llm.py` | SYSTEM_PROMPT, DiagnosisModel, validate_output, providers, retries, fallback | 29, 31–34 |
| P8 | `msig_de/security.py` | secret/PII/injection patterns | 31 |
| P9 | `msig_de/incidents.py` | evidence package, storage, human review, notify | 31, 36 |
| P10 | `msig_de/pipeline.py`, `msig_de/quality.py` | task functions, gate, anomaly alerts | 13, 38 |
| P11 | `00_Project_Configuration/config.yaml` | anomaly, risk_model, llm settings | 11–12, 24, 34, 45 |
| P12 | `09_Airflow_Orchestration/dags/*.py`, `msig_common.py`, `README.md` | DAGs, operators, branching, trigger rules, DEFAULT_ARGS | 4, 36, 38, 42–46 |
| P13 | `15_Execution_Evidence/08_ai/step13_train_claim_risk.json`, `step18_validate_ai_output.json` | model metrics; validation cases; stored interactions | 22, 31, 33–34 |
| P14 | `15_Execution_Evidence/09_airflow/airflow_validation_matrix.json`, `dag_discovery.json`, task logs | 10/10 runs, task states, AI task outputs, REAL_API in blocked run | 14, 24, 34, 44, 46 |
| P15 | `15_Execution_Evidence/11_scenarios/scenario_A/C/D/E.json` | normal / anomalous batch, LLM diagnosis, enrichment version check | 13, 26, 34 |
| P16 | `15_Execution_Evidence/screenshots/airflow_main_dag_grid.png`, `grafana_05_ai_incidents.png` | actual screenshots (cropped only) | 46, 49 |
| P17 | `16_Technical_Documentation/airflow_orchestration.md`, `01_Architecture/deployment_topology.md` | Composer adaptation (ILLUSTRATIVE_ONLY) | 50–51 |
| P18 | `17_Praktikum/M5_AI_Pipeline_Workflow/LAB.md` | commands, expected outputs, real-API reviewer exercise | 33, 55 |
| P19 | `PROJECT_STATUS.md` | 10/10 Airflow matrix; statuses | 46 |

## C. Illustrative content (marked on slides)

| Slide | Content |
|---|---|
| 16 | Before/after table CL001/CL002 with scores 0.15 / 0.32 (categories follow config thresholds) |
| 19 | Raw vs sanitized log (fake values) |
| 32–33 | Cloud mapping and responsibility split (conceptual, not executed) |
