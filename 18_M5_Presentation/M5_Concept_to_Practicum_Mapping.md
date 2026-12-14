# M5 — Concept to Practicum Mapping

The practicum is `17_Praktikum/M5_AI_Pipeline_Workflow/LAB.md`, designed for about 90 min. The M5 slot is 15 min (slide 34).
- **Core track:** Steps 1–5 + Exercise M5.3.
- **Full track:** Step 6 (own Airflow DAG, Exercise M5.5).

Commands come from LAB.md, `08_AI_Integration/README.md` and `09_Airflow_Orchestration/README.md`.

> Never project `.env`, API keys or `17_Praktikum/M5_AI_Pipeline_Workflow/kunci/`. REAL_API mode is used only with a training key supplied by the trainer; the default is OFFLINE_MOCK (always labelled).

| Concept (slides) | Project folder / source file | Model artifact / prompt / config | DAG / task | Practical exercise | Input → Output | Command (verified) | Validation evidence | Known limitations |
|---|---|---|---|---|---|---|---|---|
| Conventional vs AI-enhanced pipeline (3) | `09_Airflow_Orchestration/dags/dag_01_basic_etl.py`, `dag_04_main_ai_pipeline.py` | — | msig_01 (no AI) vs msig_04 | LAB intro diagram | — | — | `airflow_validation_matrix.json` (dag1, dag4) | — |
| Model lifecycle, registry (5) | `msig_de/model_registry.py`, `msig_de/training_tasks.py` | `08_AI_Integration/models/<model>/<version>/model.joblib + metadata.json`; `governance.model_registry` | msig_05_model_training | Step 1 (`--activate`) | history → CANDIDATE/ACTIVE version | `python 08_AI_Integration/step13_train_claim_risk_model.py --activate` | `15_Execution_Evidence/08_ai/step13_train_claim_risk.json`; matrix dag5 | no model serving API |
| DETECT (6–8) | `msig_de/anomaly.py`, `msig_de/anomaly_model.py` | `batch_anomaly_iforest` ACTIVE; `config.yaml › anomaly` | `batch_metrics → anomaly_inference` | Prerequisite Lab M3 (model ACTIVE); Step 2 run | batch_metrics → `monitoring.anomaly_results` | `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1` (runs the pipeline) | Airflow `dag4_main_success__143537/anomaly_inference__try1.log`; `scenario_C.json` | flags do not block; IF skips warm-up dates |
| ENRICH features & leakage (9, 12–13) | `msig_de/risk.py` (`build_features`, `FORBIDDEN`) | `config.yaml › risk_model` | `claim_risk_classification` | Step 1 concept | raw claims → as-of features | Step 1 command | `assert_no_leakage` in code | synthetic label |
| ENRICH evaluation (14) | `msig_de/risk.py › train` | `08_AI_Integration/outputs/claim_risk/claim_risk_model_evaluation.json` | msig_05 `train_risk_candidate` | Step 1 output | → LR selected, ROC-AUC 0.6738, PR-AUC 0.2565 | Step 1 command | step13 evidence | weak–moderate; not production |
| ENRICH output & storage (15, 28) | `08_AI_Integration/step14_enrich_claim_data.py`, `msig_de/risk.py › score_run, write_enrichment`, `msig_de/warehouse.py` | ACTIVE `claim_risk_classifier`; thresholds 0.15 / 0.30 | `claim_risk_classification → enrich → warehouse_publish` | Step 2 | valid claims → `staging.enriched_claims` → `warehouse.fact_claim` risk columns | `python 08_AI_Integration/step14_enrich_claim_data.py` | `scenario_E.json`; Airflow `dag4_main_success` enrich log; `cek.py M5` ("Enrich: klaim punya skor risiko") | latest score only in fact_claim |
| Blocked batch / gate (8, 26) | `msig_de/quality.py`, `msig_de/pipeline.py` | `config.yaml` quality policy | `quality_gate → gate_branch → quarantine_batch` | Step 3 | dq_failure batch → BLOCKED, no publish | `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject-source dq_failure` | LAB Step 3 output; matrix `dag4_quality_gate_blocked` | — |
| DIAGNOSE sanitization & prompt (19–20) | `msig_de/security.py`, `msig_de/incidents.py › _evidence`, `msig_de/llm.py › SYSTEM_PROMPT, build_payload` | `config.yaml › llm`; env LLM_MODE/LLM_PROVIDER/LLM_MODEL (not shown) | `create_incident → llm_diagnosis` | Step 4 | incident evidence → sanitized prompt | `python 08_AI_Integration/step17_analyze_incident.py` (`--mode REAL_API` only with trainer key) | `step18_validate_ai_output.json` (injection_and_redaction) | prompt template not numbered (prompt_sha256 only) |
| Structured output & validation (20) | `msig_de/llm.py › DiagnosisModel, validate_output` | — | `llm_diagnosis` | Step 4 + **Exercise M5.3** | raw LLM text → accepted/rejected | `python 08_AI_Integration/step18_validate_ai_output.py`; edit `latihan/m5_validasi_llm.py`; `python 17_Praktikum/cek.py M5` | step18 evidence; cek.py M5 (7 M5.3 checks) | content correctness requires a human (LAB: 2 of 3 real hypotheses wrong) |
| REAL_API vs mock vs fallback (21) | `msig_de/llm.py › diagnose` | OpenRouter `qwen/qwen3.8-flash`; `rules-v1` | `llm_diagnosis`, `llm_diagnosis_on_failure` | Step 4 | — | Step 4 command | `scenario_D.json` (REAL_API); matrix blocked-run log (REAL_API 45.1 s); step18 stored interactions | Anthropic provider not executed |
| Advisory boundary, recovery (22) | `msig_de/incidents.py › request_human_review, notify` | — | `human_review → notify → mark_run_*` | Step 5 | source fix → rerun SUCCESS | `python 17_Praktikum/jalankan_sql.py 17_Praktikum/M5_AI_Pipeline_Workflow/perbaiki_upstream.sql --tampil`; `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py` | LAB Step 5 output | — |
| Script → task, dependencies, branching, trigger rules (23, 25–26) | `09_Airflow_Orchestration/dags/msig_common.py`, `dag_04_main_ai_pipeline.py` | Airflow Connection `msig_monitoring_db` (env var, not shown) | whole msig_04 | **Step 6 / Exercise M5.5 (full track)**: TODO A branch, B DETECT before gate, C ENRICH after gate + watermark last, D one_failed | DAG file → 20 tasks SUCCESS | `bash 09_Airflow_Orchestration/airflow.sh cli dags test msig_lab_m5_ai_pipeline`; `python 17_Praktikum/cek.py M5` | LAB Step 6 output; matrix | requires Airflow (not Windows without WSL) |
| Training vs inference DAG, configuration (27) | `dag_05_model_training.py`, `00_Project_Configuration/config.yaml` | — | msig_05 | demo only | conf activate=false → CANDIDATE | `python 09_Airflow_Orchestration/af_api.py trigger …` (README) | matrix `dag5_model_training` | — |
| Execution scenarios (27) | `09_Airflow_Orchestration/validate_airflow.py` | — | msig_01…05 | trainer demo | 10 runs | `python 09_Airflow_Orchestration/validate_airflow.py` | `airflow_validation_matrix.json` (10/10); screenshots `airflow_main_dag_grid.png` | README 09 says 9/10 (outdated) |
| AI failure policies, idempotency (28) | `risk.py`, `anomaly_model.py`, `model_registry.py`, `llm.py` | — | — | discussion | — | — | code + scenario D/E | enrichment-failure scenario not executed |
| AI monitoring (29) | `msig_de/exporter.py`; Grafana dashboard 05 | — | update_metrics | M4 Lab dashboards | metrics → Grafana | (M4) `bash 13_Infrastructure/native/observability.sh start` | screenshot `grafana_05_ai_incidents.png` | no drift / cost dashboards |
| Cloud Composer (30) | `01_Architecture/deployment_topology.md`, `16_Technical_Documentation/airflow_orchestration.md` | — | — | LAB discussion question 3 | — | — | none (ILLUSTRATIVE_ONLY) | not provisioned; no cloud evidence |
| AI-Enhanced Workflow (36) | `M5_AI_Enhanced_Workflow.md`, `M5_AI_Use_Case_Catalog.md` | — | msig_04, msig_05 | Exercise M5.5 + discussion | — | — | — | — |

## LAB discussion questions → slides

1. Why does anomaly inference run before the gate but risk scoring after the gate? → slides 8, 25, 36.
2. What is the risk of giving the LLM write access to the database? → slide 22 (OWASP Excessive Agency).
3. What changes in Cloud Composer, and what stays the same? → slides 30.

## Slides tanpa baris tersendiri di tabel
- Demo 1–3 (slide 31–33) memakai perintah Langkah M5.1, M5.2, M5.4, M5.5 dari tabel di atas; praktik terpandu = slide 34.
- Knowledge check gabungan = slide 35 (jawaban hanya di `M5_Trainer_Teaching_Guide.md` §9).
- Nomor slide berlaku untuk deck English dan `_ID` (urutan identik).
