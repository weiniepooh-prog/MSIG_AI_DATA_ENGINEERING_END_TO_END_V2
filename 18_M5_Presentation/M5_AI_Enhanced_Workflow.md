# M5 — AI-Enhanced Workflow (official module output)

This is a reusable design framework, completed with the actual training project: DAG `msig_04_main_ai_pipeline` and DAG `msig_05_model_training` (Apache Airflow 2.10.5, LocalExecutor).

> **Status labels**
> - [IMPL] implemented
> - [EXEC] has execution evidence
> - [CONCEPT] recommendation or reference only
>
> The project is a synthetic training environment, not MSIG Life production. The cloud mapping is a **Conceptual Cloud Deployment Reference — Not Executed in the Workshop Environment.**

---

## 1. AI use case definition (template + completed)

| Field | DETECT | ENRICH | DIAGNOSE |
|---|---|---|---|
| Business objective | find unusual claim batches that pass rules | add an advisory review-priority risk score | speed up investigation of failed or blocked runs |
| AI use case | batch anomaly detection | claim risk classification | LLM incident analysis |
| AI type | ML unsupervised (Isolation Forest) + robust statistics | ML supervised (Logistic Regression) | GenAI (LLM) |
| Why AI | seasonal, multi-indicator behaviour that is hard to capture with fixed rules | many interacting features; learned pattern from labelled history | textual, semantic evidence (error messages, rule names, schema) |
| Input data | `monitoring.batch_metrics` | validated staging claims + warehouse reference data | sanitized incident evidence |
| Features / context | 6 ratio features (see catalog) | 9 as-of features (see catalog) | run, task history, DQ failures, anomalies, schema metadata, sanitized log |
| Model / service | `batch_anomaly_iforest` (ACTIVE) + `rules-v1` robust seasonal | `claim_risk_classifier` (ACTIVE) | OpenRouter `qwen/qwen3.8-flash` / OFFLINE_MOCK `rules-v1` |
| Expected output | score, flag, threshold, model_version, review_status | score 0–1, LOW/MEDIUM/HIGH, model_version, inference_timestamp | structured JSON diagnosis |
| Output storage | `monitoring.anomaly_results` | `staging.enriched_claims` → `warehouse.fact_claim` | `governance.llm_interactions`, `monitoring.incidents`, `governance.human_review` |
| Validation | threshold; ACTIVE + SHA-256; feature list from bundle | score in [0, 1]; category from config; ACTIVE + SHA-256 | JSON + pydantic schema + policy flags + forced human review |
| Operational decision | investigate (no automatic block) | advisory prioritisation (no claim decision) | human decides remediation |
| Failure handling | no model → stats only; error → failure path | no model → publish without new scores; invalid → block | 3 attempts → labelled mock fallback; incident kept |
| Monitoring | `msig_anomaly_latest_*`, `msig_anomalies_pending_review` | `msig_risk_category_claims_last_run`, `msig_inference_last_duration_seconds` | `msig_llm_requests_total`, `msig_llm_last_duration_seconds`, `msig_incidents` |
| Responsible owner (training assumption) | data / feed owner reviews flags | model owner (data science) + analytics consumer | on-call data engineer + governance reviewer |

## 2. AI task design matrix

| AI use case | AI type | Input | Processing | Output | Pipeline placement | Validation | Failure handling |
|---|---|---|---|---|---|---|---|
| DETECT | ML | batch metric ratios | in-process Isolation Forest + robust seasonal | anomaly score, flag, version | after `batch_metrics`, before `quality_gate` | threshold + review status | no model → fail-open (stats); hash/exception → fail-closed |
| ENRICH | ML | valid claim features | in-process batch classification | risk score, category, version, timestamp | after `gate_branch`, before `warehouse_publish` | range [0,1] + category | no model → visible fail-open; invalid score → fail-closed |
| DIAGNOSE | GenAI | sanitized incident context | external LLM API (structured JSON) | structured recommendations | blocked path and `one_failed` failure path | schema + policy + human review | retry → labelled mock fallback; incident always recorded |

## 3. Integrated workflow architecture

```
                ┌──────────────────── Airflow 2.10.5 · DAG msig_04_main_ai_pipeline (daily) ────────────────────┐
 Source DB ──► initialize → source_availability → incremental_extract → schema_validation → raw_staging → transform
                                                                                                         │
                         ┌───────────────────────────────┬──────────────────────────────┬─────────────────┘
                     profile                    great_expectations               batch_metrics
                         │                               │                              │
                         │                               │                     anomaly_inference  ◄── DETECT (ML)
                         └───────────────┬───────────────┴──────────────────────────────┘
                                   quality_gate (deterministic rules)
                                         │
                                    gate_branch (policy: PASS / PASS_WITH_WARNINGS vs FAIL/unknown)
                 ┌───────────────────────┴───────────────────────────┐
     claim_risk_classification ◄── ENRICH (ML)               quarantine_batch
              enrich (output validation)                     create_incident
          warehouse_publish (atomic)                         llm_diagnosis  ◄── DIAGNOSE (GenAI)
          refresh_data_marts                                 human_review
          reconciliation                                     notify
          commit_watermark                                   mark_run_blocked (exit 1 → DAG FAILED)
          update_metrics → finalize
 any main task FAILED ──(trigger_rule one_failed)──► incident_on_failure → llm_diagnosis_on_failure →
                                                    human_review_on_failure → notify_on_failure → mark_run_failed (exit 1)

 Monitoring: monitoring.* tables → exporter (:9108) → Prometheus → Grafana (dashboards 1–5)
 AI outputs: anomaly_results · enriched_claims · fact_claim risk columns · llm_interactions · human_review
 Model lifecycle: DAG msig_05_model_training (weekly) → governance.model_registry (CANDIDATE → ACTIVE → RETIRED)
```

## 4. DAG task inventory (actual `msig_04_main_ai_pipeline`)

| Task ID | Purpose | Processing type | Input | Output | Upstream | Failure policy |
|---|---|---|---|---|---|---|
| initialize | create run record, mode, inject flags | conventional | dag_run.conf | `monitoring.pipeline_runs` | — | default retries; failure → one_failed path |
| source_availability | source tables present and fresh | deterministic validation | source DB | check result | initialize | same |
| incremental_extract | changed rows above watermark (all tables) | conventional | source DB, watermarks | raw data, `watermark_pending` | source_availability | same; transient errors retried in task |
| schema_validation | contract columns and types | deterministic validation | raw data | pass/fail | incremental_extract | breaking → FAILED |
| raw_staging | load raw/staging | conventional | raw data | `staging.*` | schema_validation | default |
| transform | cleanse and standardise | conventional | staging | staging (typed) | raw_staging | default (evidence: Airflow retry try 2) |
| profile | profiling | deterministic (descriptive) | staging | profile report | transform | default |
| great_expectations | GX expectations | deterministic validation | staging | `monitoring.dq_results` | transform | default |
| batch_metrics | batch features per arrival day | conventional (feature calculation) | staging | `monitoring.batch_metrics` | transform | default |
| anomaly_inference | **DETECT** | ML inference | batch_metrics | `monitoring.anomaly_results`, alerts | batch_metrics | no model → stats only; error → FAILED |
| quality_gate | rules → decision | deterministic validation | DQ results | gate decision | profile, great_expectations, anomaly_inference | FAIL → alert, branch to blocked path |
| gate_branch | choose path | operational policy (BranchPythonOperator) | gate_decision via Connection `msig_monitoring_db` | next task id | quality_gate | unknown → quarantine |
| claim_risk_classification | **ENRICH** scoring | ML inference | valid claims + reference | `risk_scores.parquet` | gate_branch | no model → NO_ACTIVE_MODEL (continue); error → FAILED |
| enrich | validate + categorise + store | output validation / enrichment | risk_scores.parquet | `staging.enriched_claims` | claim_risk_classification | score outside [0,1] → FAILED |
| warehouse_publish | atomic publish (with risk columns) | publication | staging + enriched | `warehouse.*` | enrich | FAILED → no partial data |
| refresh_data_marts | marts | publication | warehouse | marts | warehouse_publish | default |
| reconciliation | extracted = quarantined + dedup + published | deterministic validation | counts | `monitoring.reconciliation` | refresh_data_marts | FAILED → watermark not committed |
| commit_watermark | safe checkpoint | operational policy | watermark_pending | `monitoring.watermarks` | reconciliation | only after reconciliation |
| update_metrics | run metrics | monitoring | run state | `monitoring.metrics` | commit_watermark | default |
| finalize | close run | monitoring | run state | run status | update_metrics | all_success |
| quarantine_batch | hold the blocked batch | operational policy | gate result | quarantine | gate_branch | — |
| create_incident | sanitized evidence package | monitoring / incident | run state | `monitoring.incidents` | quarantine_batch | — |
| llm_diagnosis | **DIAGNOSE** | GenAI inference | incident evidence | `governance.llm_interactions` | create_incident | retry → labelled mock fallback |
| human_review | request review | human review support | diagnosis | `governance.human_review` | llm_diagnosis | — |
| notify | local notification | monitoring | incident + diagnosis | notification file, `monitoring.alerts` | human_review | — |
| mark_run_blocked | record BLOCKED, exit 1 | operational policy | — | DAG run FAILED | notify | intentionally fails |
| incident_on_failure … mark_run_failed | technical-failure path (incident → LLM → review → notify → mark FAILED) | monitoring / GenAI / human review | failed run | incident, diagnosis, review | any main task (one_failed) | `retries=0`; ends FAILED |

Training DAG `msig_05_model_training` (weekly): `prepare_history → [train_anomaly_candidate ‖ train_risk_candidate] → evaluate_candidates → activate_models`. Activation happens only if `dag_run.conf.activate == true`; otherwise the candidates stay CANDIDATE for human approval.

## 5. Workflows by type

- **Model training:** historical data, features, labels (ENRICH), chronological split, evaluation, threshold, then artifact + metadata + SHA-256. The registry records CANDIDATE; explicit activation produces ACTIVE.
- **Model inference:** new run data, then the same `build_features`, then load ACTIVE (with hash check), predict, validate, and store with `model_version` and `inference_timestamp`.
- **LLM incident investigation:** failure or gate FAIL creates the evidence package. Then sanitization (secrets, PII, injection), prompt, and the API call (timeout, retries). The response is validated with JSON + schema + policy. Results are stored and sent to human review and notification.

## 6. Quality gates, branching, failure handling

- Deterministic gate: CRITICAL rule failures → FAIL → BLOCKED. A normal anomaly score never overrides this.
- Branching: `gate_branch` (BranchPythonOperator); `has_changes` (ShortCircuitOperator, DAG 02).
- Trigger rules: `all_success` on the main path, `one_failed` on the failure path. `mark_run_*` exit 1, so handled failures stay FAILED.
- Retries: Airflow DEFAULT_ARGS (1 retry, 5 s, exponential, max 30 s, timeout 10 min) plus in-task retry of transient errors (3 attempts). LLM: 3 attempts, then labelled fallback.
- Idempotency: anomaly UPSERT key; enriched_claims delete-then-insert per run_id; fact_claim UPSERT; watermark committed only after reconciliation.

## 7. Monitoring and human review

- Prometheus/Grafana: AI execution metrics (see catalog). Labels are bounded, with no IDs or LLM text.
- PostgreSQL: AI outputs and audit records.
- Human review: `governance.human_review` covers incidents, LLM diagnoses, quarantine releases and anomaly reviews (`review_status`).
- [CONCEPT] gaps: drift monitoring, model quality on new outcome labels, token cost dashboard, prediction history table.

## 8. Local-to-cloud mapping [CONCEPT — not executed]

| Local training | Google Cloud option |
|---|---|
| Airflow 2.10.5 local | Cloud Composer, now Managed Service for Apache Airflow (DAGs in the environment bucket; Gen 3 supports Airflow 2 and 3) |
| PostgreSQL (Supabase BLOCKED_BY_CREDENTIALS) | Cloud SQL for PostgreSQL or an approved source |
| Run folder / Parquet | Cloud Storage |
| Warehouse | BigQuery (replace `ON CONFLICT` with `MERGE`) |
| Python ML inference in `.venv` | packaged image / KubernetesPodOperator with `msig_de`, or a managed inference service (e.g. Vertex AI) |
| LLM API (OpenRouter) | approved LLM endpoint or Vertex AI |
| `.env`, `AIRFLOW_CONN_*` | Secret Manager (Airflow secrets backend) |
| DB roles | service accounts + IAM least privilege |
| Prometheus / Grafana | Cloud Monitoring (+ approved tools) |

Adaptation steps:
1. Test locally.
2. Package dependencies and providers.
3. Set up connections and secrets.
4. Configure identity and IAM.
5. Configure network and API egress.
6. Deploy the DAG.
7. Validate execution.
8. Set up monitoring and cost controls.

Note that the local BashOperators reference a local `.venv` path, so they need adaptation before deployment.

## 9. Workflow validation criteria (with project evidence)

| Criterion | Evidence |
|---|---|
| Required tasks execute in the correct order | DAG code; Airflow run `dag4_main_success` task states |
| AI inputs are valid | enrichment scores only validated, non-duplicate claims; IF skips warm-up dates |
| Approved model versions are used | `load_active` + SHA-256; scenario E: scored version == ACTIVE |
| AI outputs are validated | `write_enrichment` range check; `validate_output` + step18 cases |
| Critical quality gates remain effective | `dag4_quality_gate_blocked`: enrich and publish skipped |
| AI failures follow the approved policy | code paths (NO_ACTIVE_MODEL, refusing to enrich, fallback); scenario D LLM |
| Predictions are not duplicated | UPSERT / delete-then-insert keys; `test_incremental_rerun_is_idempotent` (M4) |
| Incident recommendations remain advisory | `human_review_required` forced true; no remediation code path |
| Monitoring information is available | exporter metrics; Grafana dashboard 5 |
| Warehouse publication is reconciled | reconciliation task; scenario D/A evidence |
| Processing checkpoints are updated safely | `dag4_technical_failure`: commit_watermark upstream_failed |
| Whole DAG behaves as expected | validation matrix 10/10 |

## 10. Deck mapping (38-slide deck, English and `_ID`)

The design matrix in §2 is presented on slide 36 ("AI-Enhanced Workflow: your design matrix"); the validation criteria of §9
are listed in that slide's speaker notes. Use cases: DETECT slides 6–8, ENRICH slides 9–16, DIAGNOSE slides 17–22; DAG 04
flow slide 25; branch / ONE_FAILED slide 26; failure policies slide 28. Slide numbers are identical in
`M5_AI_in_Data_Pipeline_and_Workflow_MSIG_ID.pptx`.
