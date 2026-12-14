# M5 — AI Use Case Catalog (synthetic training project)

> The project files listed here are the source of truth. This is not MSIG Life production. Each field is marked as follows:
> - **[IMPL]** implemented in code
> - **[EXEC]** has execution evidence
> - **[CONCEPT]** design recommendation only, not built

---

## Ringkasan 9 atribut per use case (sesuai use-case card di deck: slide 6, 9, 17)

| Atribut | UC-1 DETECT | UC-2 ENRICH | UC-3 DIAGNOSE |
|---|---|---|---|
| Masalah bisnis | Semua aturan DQ lolos, tetapi batch tampak abnormal (lonjakan, hari hilang) | Tim klaim butuh prioritas review per klaim tanpa mengubah keputusan klaim | Run diblokir/gagal; engineer on-call harus cepat membaca status task, kegagalan DQ, teks error |
| Pendekatan | ML unsupervised + statistik robust | ML supervised (klasifikasi biner), LR dipilih atas RF (parsimoni) | GenAI, satu panggilan, tanpa tools, tanpa akses DB |
| Input | `monitoring.batch_metrics` (1 baris per hari kedatangan) | klaim staging VALID run + histori warehouse (`load_reference()`) | evidence `_evidence()`: task_runs, dq_results, anomaly_results, gate, log tersanitasi |
| Model | Isolation Forest (300 pohon, threshold persentil 95) + robust_seasonal (threshold 3,5) | Logistic Regression `claim_risk_classifier` ACTIVE v20261202064042 | OpenRouter qwen/qwen3.8-flash (REAL_API) atau OFFLINE_MOCK rules-v1 |
| Pemrosesan | `build_features()` (6 rasio vs baseline hari yang sama) → `infer()` / `statistical_detectors` | `build_features()` as-of (9 fitur) → `score_run()` → cek [0,1] + `categorize()` → `write_enrichment()` | `build_payload()` (sanitasi + batas ukuran) → `diagnose()` → `validate_output()` |
| Output | anomaly_score, threshold, is_anomaly, model_version, review_status | claim_risk_score, claim_risk_category, model_version, inference_timestamp | JSON DiagnosisModel (7 field + human_review_required) |
| Tabel tujuan | `monitoring.anomaly_results` (UPSERT) | `staging.enriched_claims` → `warehouse.fact_claim` | `governance.llm_interactions`, `monitoring.incidents`, `governance.human_review` |
| Keterlibatan manusia | Flag → PENDING_REVIEW; reviewer mengisi review_status (Streamlit "Anomali & Baseline"); tidak memblokir | Advisory: reviewer memakai kategori untuk prioritas; claim_status tidak pernah diubah | Reviewer menyetujui/menolak (Streamlit "Incident & Human Review" atau `python -m msig_de.incidents review`); remediasi manual |
| Keterbatasan | Skor ≠ probabilitas; detektor bisa berbeda; hari warm-up tanpa skor IF; maks 20 alert per run | Model lemah–sedang (ROC-AUC 0,67), label sintetis, fact_claim hanya skor terbaru | Hipotesis bisa salah; mock ≠ penalaran LLM; tanpa remediasi otomatis; belum ada dashboard biaya token |

Deck bahasa Indonesia `M5_AI_in_Data_Pipeline_and_Workflow_MSIG_ID.pptx` memakai nomor slide yang sama.

---

## UC-1 · DETECT — ML-based batch anomaly detection

| Field | Content |
|---|---|
| Use case ID | UC-1 DETECT |
| Business objective | Spot claim batches that pass every deterministic rule but behave unusually (volume spike, sudden drop, odd missing/duplicate/invalid mix), so they get investigated before people rely on them. |
| AI type | Traditional ML, unsupervised (Isolation Forest), plus a robust statistical detector. |
| Algorithm / service | `sklearn.ensemble.IsolationForest`: n_estimators 300, max_samples auto, contamination auto, random_state 42. The threshold is the 95th percentile of training scores (`config.yaml › anomaly.isolation_forest.threshold_quantile`). Robust seasonal detector (median + MAD by weekday), threshold 3.5. [IMPL] |
| Input data | `monitoring.batch_metrics`, one row per arrival day, produced by task `batch_metrics`. |
| Feature definitions | `IF_FEATURES` in `msig_de/anomaly.py`: `log_count_ratio`, `log_median_ratio`, `missing_rate`, `duplicate_rate`, `invalid_rate`, `late_arrival_rate`. Ratios are relative to the same-weekday baseline with a 28-day rolling window (`rolling_window_days`). Warm-up dates that have no baseline are not scored by Isolation Forest. |
| Model version | Registry name `batch_anomaly_iforest`. There are 8 version folders under `08_AI_Integration/models/batch_anomaly_iforest/`; the registry holds 1 ACTIVE (`v20261202064039`, also used by the Airflow evidence run) + 3 CANDIDATE (read-only query 2026-12-13). [EXEC] |
| Output | `monitoring.anomaly_results` with `batch_date, run_id, detector, model_version, anomaly_score, threshold, is_anomaly, detected_at, review_status (PENDING_REVIEW / NOT_REQUIRED), details JSONB`. |
| Pipeline placement | `transform → batch_metrics → anomaly_inference → quality_gate → gate_branch`. It runs in parallel with `profile` and `great_expectations`. |
| Storage | UPSERT on `(batch_date, detector, model_version)`, so reruns are idempotent. |
| Validation | Score compared to the stored threshold; model loaded only from the ACTIVE registry entry with SHA-256 verification; feature list stored with the model bundle. |
| Decision policy | The anomaly result does **not** change the gate decision. Gate FAIL comes only from CRITICAL rules. A flagged batch triggers three things: a WARNING alert `abnormal_batch_detected` (`monitoring.alerts`), review status `PENDING_REVIEW`, and the Prometheus alert `AbnormalBatchVolume`. |
| Failure handling | No ACTIVE model: the statistical detector still runs and the IF result is labelled `NO_ACTIVE_MODEL` (fail-open). Hash mismatch or exception: the task fails, the `one_failed` incident path runs, and nothing is published in that run (fail-closed). |
| Monitoring | `msig_anomaly_latest_score{detector}`, `msig_anomaly_latest_flag{detector}`, `msig_anomalies_pending_review`. Grafana dashboard 3 (Anomaly Detection). |
| Implementation status | IMPLEMENTED_AND_EXECUTED. |
| Validation evidence | `15_Execution_Evidence/09_airflow/msig_04_main_ai_pipeline/dag4_main_success__143537/anomaly_inference__try1.log` · `15_Execution_Evidence/11_scenarios/scenario_C.json` (Worked Example C: 2026-07-27 116 claims vs baseline 36 → robust 13.33 flagged, IF −0.052 not flagged; 2026-07-28 0 vs 34.5 → both flag) · M3 evaluation `15_Execution_Evidence/06_dq_anomaly/step11_train_anomaly.json`. |

---

## UC-2 · ENRICH — ML-based claim risk classification

| Field | Content |
|---|---|
| Use case ID | UC-2 ENRICH |
| Business objective | Add an educational risk indicator that helps prioritise claim review. It is **advisory only**: it never approves or rejects a claim and never changes `claim_status`. |
| AI type | Traditional ML, supervised binary classification. |
| Algorithm / service | Candidates: `LogisticRegression(max_iter=2000, C=1.0)` vs `RandomForestClassifier(n_estimators=400, max_depth=8, min_samples_leaf=30)`. Both are wrapped in a `Pipeline(ColumnTransformer(StandardScaler numeric, OneHotEncoder(handle_unknown='ignore') categorical) + classifier)`. Selection rule: RF only if test PR-AUC improves by > 0.01. **Logistic Regression was selected.** [IMPL][EXEC] |
| Input data | Validated, non-duplicate staging claims of the run (`_dq_status IN ('VALID','WARNING') AND NOT _is_duplicate`), plus warehouse reference data for policies, claims, payments and schedules. |
| Feature definitions | All computed **as of** the submission date from strictly earlier events (`msig_de/risk.py › build_features`):<br>• `log_claimed_amount`<br>• `coverage_ratio` (claimed / sum_assured)<br>• `policy_tenure_days`<br>• `prior_claim_count` (same policy)<br>• `claims_last_365d` (same customer)<br>• `late_payment_ratio` (earlier successful payments more than 7 days late)<br>• `missed_payment_count` (dues more than 30 days before the claim, unpaid)<br>• `claim_type`, `product_line`<br>Forbidden features are enforced by `assert_no_leakage()`. |
| Label | `special_investigation_flag` (synthetic). Labels are used only when `outcome_date ≤ label_cutoff_date` (2026-04-30). Split is chronological: train before 2026-01-01 (10,863 rows), test after (2,331 rows). |
| Model / version | Registry name `claim_risk_classifier`. There are 9 version folders on disk; the registry holds 1 ACTIVE (`v20261202064042` — step13 evidence, Airflow run, scenario E) + 3 CANDIDATE (2026-12-13). Not every folder is registered (e.g. the LAB.md retrain with 11,028/1,938 rows, ROC-AUC 0.6661, is not in the registry). |
| Performance (test, step13 evidence) | ROC-AUC 0.6738 · PR-AUC 0.2565 (base rate 0.1493) · Brier 0.1215.<br>At threshold 0.15: precision 0.2165, recall 0.6178, F1 0.3207, CM [[1205, 778], [133, 215]].<br>At 0.30: precision 0.3386, recall 0.1839.<br>RF test PR-AUC was 0.2637 (+0.0072 over LR). **Weak–moderate; synthetic; not production fraud capability.** |
| Output | `claim_risk_score` (`predict_proba` positive class, rounded to 4 decimals). `claim_risk_category` from config thresholds: LOW < 0.15 ≤ MEDIUM < 0.30 ≤ HIGH. Also `model_version` and `inference_timestamp` (UTC). |
| Pipeline placement | `quality_gate → gate_branch (PASS / PASS_WITH_WARNINGS) → claim_risk_classification → enrich → warehouse_publish`. Only validated batches are scored. |
| Storage | `claim_risk_classification` writes `risk_scores.parquet` in the run folder. `enrich` writes `staging.enriched_claims` (delete-then-insert per run_id). `warehouse_publish` UPSERTs into `warehouse.fact_claim` (`claim_risk_score`, `claim_risk_category`, `risk_model_version`, `risk_inference_timestamp`); COALESCE keeps the previous score if the new one is NULL. The warehouse keeps the latest score only, with no prediction-history table [CONCEPT for history]. |
| Validation | All scores must lie in [0, 1], otherwise the task raises "refusing to enrich". Category is derived from configured thresholds. The model is loaded only from the ACTIVE registry entry with a SHA-256 check. Scenario E checks that the scored version equals the ACTIVE version. |
| Decision policy | Advisory prioritisation only. No automatic claim decisions. |
| Failure handling | No ACTIVE model: `NO_ACTIVE_MODEL`, 0 scored, and publication continues with NULL or previous risk fields (fail-open, visible). No claims: `NO_CLAIMS`. Score out of range: task FAILED, `one_failed` path, no publication (fail-closed). Hash mismatch or incompatible features: exception, FAILED (fail-closed). |
| Monitoring | `msig_risk_category_claims_last_run{category}`, `msig_inference_last_duration_seconds{task}`. Grafana dashboard 5. |
| Implementation status | IMPLEMENTED_AND_EXECUTED. |
| Validation evidence | `15_Execution_Evidence/08_ai/step13_train_claim_risk.json` · `08_AI_Integration/outputs/claim_risk/claim_risk_model_evaluation.json` · Airflow run `dag4_main_success__143537` (147 scored, mean 0.1508, LOW 81 / MEDIUM 53 / HIGH 13) · `15_Execution_Evidence/11_scenarios/scenario_E.json`. |

---

## UC-3 · DIAGNOSE — GenAI incident investigation

| Field | Content |
|---|---|
| Use case ID | UC-3 DIAGNOSE |
| Business objective | Speed up investigation of failed or blocked runs. The LLM interprets sanitized operational evidence and proposes hypotheses and investigation steps. **Humans decide.** |
| AI type | Generative AI (LLM), single call, no tools, no database access. |
| Service | **REAL_API:** OpenRouter chat completions, model `qwen/qwen3.8-flash`, `response_format: json_object`, temperature 0. [EXEC]<br>**Anthropic SDK provider:** implemented, not executed.<br>**OFFLINE_MOCK:** deterministic keyword rules `rules-v1`, always labelled.<br>**OFFLINE_MOCK_FALLBACK:** used after the real call fails. |
| Input / context | `msig_de/incidents.py › _evidence`, which collects:<br>• run_id and failed_task<br>• gate decision<br>• task_history (status, attempt, duration, rows_out)<br>• failed_dq_rules (top 25)<br>• anomalies_in_run<br>• approved_schema_metadata<br>• log_excerpt (last 3 errors, sanitized, ≤ 4,000 chars) |
| Sanitization | `msig_de/security.py`:<br>• SECRET_PATTERNS: OpenRouter/Anthropic/Supabase keys, `password|secret|token|api_key=…`, postgres DSN, IP, `host=`<br>• PII_PATTERNS: email, 16-digit ID, Indonesian phone, 10–15 digit numbers<br>• INJECTION_PATTERNS: detected and replaced by `[FILTERED_INSTRUCTION]`<br>The log is wrapped as `<untrusted_log>`. Total input is capped at 12,000 chars. |
| Prompt / version | `SYSTEM_PROMPT` in `msig_de/llm.py`. The template is not numbered; every interaction stores `prompt_sha256` (system prompt + sanitized input). |
| Output | `DiagnosisModel`:<br>• incident_summary<br>• severity (LOW/MEDIUM/HIGH/CRITICAL)<br>• observed_evidence[]<br>• possible_root_causes[{hypothesis, likelihood, supporting_evidence}]<br>• recommended_investigation[]<br>• suggested_remediation[]<br>• uncertainty<br>• human_review_required |
| Pipeline placement | **Blocked path:** `quarantine_batch → create_incident → llm_diagnosis → human_review → notify → mark_run_blocked`.<br>**Failure path (`trigger_rule one_failed`):** `incident_on_failure → llm_diagnosis_on_failure → human_review_on_failure → notify_on_failure → mark_run_failed`. |
| Storage | `governance.llm_interactions`: mode, provider, model, prompt_sha256, sanitized_input, injection_flags, raw_output, parsed_output, validation_status, validation_errors, latency_ms, tokens, attempts.<br>`monitoring.incidents` (status IN_REVIEW, llm_interaction_id); `monitoring.metrics` (llm_duration_seconds); `governance.human_review`; local notification file. |
| Validation | `validate_output`:<br>• JSON extraction, including from ```json wrappers<br>• pydantic schema check<br>• destructive SQL is flagged and kept for review, never executed<br>• `human_review_required` is forced to true<br>Content correctness needs human review. |
| Decision policy | Advisory only. No remediation, no gate override, no configuration change, no claim decisions. The DAG run stays FAILED. |
| Failure handling | Timeout 90 s; `max_retries` 2 (3 attempts); backoff min(2^n, 8) s. After that, `OFFLINE_MOCK_FALLBACK` (labelled). The incident is always recorded (fail-safe). |
| Monitoring | `msig_llm_requests_total{mode,status}`, `msig_llm_last_duration_seconds{mode}`, `msig_incidents`, `msig_human_reviews`. Grafana dashboard 5. Token cost dashboard [CONCEPT]. |
| Implementation status | IMPLEMENTED_AND_EXECUTED (REAL_API and mock). |
| Validation evidence | `15_Execution_Evidence/11_scenarios/scenario_D.json` (REAL_API, VALID, 37.97 s ≈ 38.0 s, tokens 2,936/4,152, 2 injection patterns neutralized; interaction 18 = Worked Example E) · Airflow run `dag4_quality_gate_blocked__143725/llm_diagnosis__try1.log` (REAL_API, VALID, 45.1 s) · `15_Execution_Evidence/08_ai/step18_validate_ai_output.json` (7 output cases + injection/redaction check + stored interactions with REAL_API, OFFLINE_MOCK, OFFLINE_MOCK_FALLBACK). |
| Known limitation | In the LAB M5.4 trial with the real API the model produced 6 hypotheses; two of them (listed in the slide 20 speaker notes) were confidently wrong ('only 72 of 149 rows evaluated'; 'gate marked SUCCESS despite FAIL'). step18 re-validation of 14 stored interactions: 13 OK, #8 json_parse error. This is why review is mandatory. |
