# M8 — Technical Discussion Question Bank (TRAINER ONLY)

> **Trainer-only material.** Keep the answer guidance away from participants.
>
> **How to use**
> - Questions test engineering reasoning, not terminology or syntax.
> - Pick 2–3 per group to match its scenario.
> - Always follow up with *"show me the evidence"*.
>
> **Sources.** Answer guidance comes from the training project (`PROJECT_STATUS.md`, `16_Technical_Documentation/`, `15_Execution_Evidence/`). Where an answer is general practice rather than a project fact, it is marked *(general)*.

## 1. Data Engineering

| Question | Answer guidance |
|---|---|
| Why did you select this pipeline architecture? | Batch with incremental load suits a daily claims feed. Source / staging / warehouse layers separate raw input, validation and published data. Strong answers mention trade-offs (latency vs simplicity). |
| Why is a staging layer necessary? | It lets you validate, quarantine and reconcile before publishing. A failed batch never reaches the warehouse half-written. |
| When is incremental loading better than full loading? | When volume is large and changes are small. It needs a reliable watermark. The project uses a composite watermark and full load for initial and backfill runs. |
| How do you prevent missing or duplicate data during reprocessing? | Composite watermark plus idempotent publish. The watermark advances only after a successful publish, so a rerun loads 0 rows. Evidence: scenario D (no partial data, rerun without duplicates) and pytest. |
| When would streaming add business value? | When decisions need minutes, not days (e.g. fraud signals) *(general)*. In the project, streaming ran only as a local log; Kafka/Debezium are blocked by infrastructure. |

## 2. SQL Engineering

| Question | Answer guidance |
|---|---|
| How did you verify AI-generated SQL? | Run it on data and check the grain and row counts against reconciliation. Compare with a known correct pattern (the project has 7 wrong-vs-correct pairs, 7/7 tested). Review the joins. |
| How did you determine the data grain? | State "one row per …" (claim, policy, day) and check it with `COUNT(*)` vs `COUNT(DISTINCT key)`. |
| What happens if a one-to-many JOIN is aggregated incorrectly? | Amounts are double-counted. The project tests anti double counting (`test_sql_correctness.py`). |
| What evidence supports the claimed optimization? | EXPLAIN plans and measured benchmark timings. The project's benchmark (1.31 M rows) includes one "no gain" case. AI suggestions alone are not evidence. |
| How did you protect database information when using an AI assistant? | Approved metadata only, extracted by `msig_metadata_preparer` (row access DENIED). Deny rules for `.env` and data. No real values in prompts. |

## 3. Data Quality

| Question | Answer guidance |
|---|---|
| Profiling vs validation? | Profiling describes the data (distributions, nulls). Validation checks it against rules with a severity and an action. |
| Which rules are critical? | Rules whose failure makes published data wrong, e.g. a negative claim amount or an invalid status (scenario B). |
| What happens when a critical rule fails? | Gate FAIL → batch BLOCKED → quarantine → incident → LLM diagnosis → human review → upstream fix → safe rerun (scenario B, 9/9). |
| Why is an unusual observation not necessarily invalid data? | A volume spike can be real business activity. Anomalies are investigated, not rejected (scenario C: spike 116 vs baseline 29). |
| Statistical anomaly vs confirmed DQ incident? | An anomaly is a signal. An incident is confirmed by investigation and evidence (rule failures, source checks). |

## 4. Machine Learning (DETECT, ENRICH)

| Question | Answer guidance |
|---|---|
| Why is ML appropriate for DETECT? | Batch patterns vary by season and day, so ML can flag combinations that fixed thresholds miss. **Honest point:** on the test window the robust seasonal baseline beat Isolation Forest (F1 0.889 vs 0.333), so statistics may be enough. |
| What does ENRICH add? | An advisory claim risk score, category and model version for prioritisation. ROC-AUC ≈ 0.67 on synthetic labels. It never approves or rejects a claim. |
| How do you know the model used is approved? | Model registry with one ACTIVE version and a SHA-256 hash check before loading (governance checks 36/36). |
| What happens if inference fails? | It follows the approved policy. DETECT falls back to the statistical detector (visible). An invalid score or hash mismatch means no publish. |
| Why should a high risk score not automatically reject a claim? | The score is uncertain and may be unfair (proxy features, no fairness testing). Decisions need policy, evidence and human authority. |

## 5. Generative AI (DIAGNOSE)

| Question | Answer guidance |
|---|---|
| Why an LLM for DIAGNOSE? | It summarises unstructured incident context into hypotheses and next steps. The output is advisory. |
| How do you validate LLM output? | JSON extraction → pydantic schema → allowed values → destructive SQL flagged → `human_review_required` forced true. Factual correctness is still checked by a human (LAB trial: 1 of 3 hypotheses correct). |
| What if the LLM service fails? | Timeout 90 s, 3 attempts, then a labelled OFFLINE_MOCK_FALLBACK. The original pipeline failure status and the incident are kept. |
| How is sensitive data kept out of the prompt? | Code sanitization (secrets, PII, injection patterns), size cap, `<untrusted_log>` wrapper. Prompt instructions alone are not a control. |
| Was the LLM really executed? | REAL_API (OpenRouter qwen/qwen3.8-flash) ran in scenarios B and D and in Airflow. The Anthropic provider was not executed. Mock runs must be labelled. |

## 6. Airflow

| Question | Answer guidance |
|---|---|
| Why is Airflow needed? | Scheduling, dependencies, retries, branching, run history and UI. The Python runner executes the same tasks for demos. |
| Which task dependencies are critical? | DQ before the quality gate. DETECT before the gate (evidence). ENRICH after the gate. Publish before commit_watermark. The failure path uses the `one_failed` trigger rule. |
| How do you prevent duplicate processing during a retry? | Idempotent tasks and the watermark committed only after publish. Retries reuse the same `run_id`. |
| How could the workflow move to Cloud Composer? | Adapt the DAGs: secrets backend, paths, dependencies, IAM. In the project this is illustrative only (not provisioned). |

## 7. Monitoring

| Question | Answer guidance |
|---|---|
| Which metrics indicate pipeline health? | Last run success, success ratio, duration vs SLA, hours since last success, quarantine counts, anomaly flags, LLM requests by mode. |
| Prometheus vs Grafana? | Prometheus scrapes, stores and evaluates metrics and alert rules (10 rules, 4 seen firing). Grafana visualises them (5 dashboards). |
| How does the system recover from a failed batch? | An incident is created, the cause is fixed (upstream or transient), and the rerun is safe. Evidence: run history, reconciliation PASS. |
| Do operational metrics show model quality? | No. A successful inference task can still produce poor predictions; model quality needs separate monitoring (drift is not implemented). |

## 8. Governance

| Question | Answer guidance |
|---|---|
| What must be excluded from AI inputs? | Credentials, national ID, email, phone, address, diagnosis, bank account — anything restricted or personal. |
| Why is read-only access insufficient for privacy? | A read-only user can still read and copy personal data. Column grants, masked views and minimization are needed. |
| How are service identities restricted? | 7 NOLOGIN task roles via SET LOCAL ROLE, 23 privilege tests. **Residual risk:** the app logs in as owner/admin, and there is no RLS. |
| How are secrets protected? | A gitignored `.env` and placeholder-only `.env.example`. This is not an enterprise vault (Secret Manager / Vault are illustrative only). Rotate keys that were pasted into chat. |
| How can an AI output be traced? | run_id → model version + hash → output → validation → policy decision → human review record (`audit_log`, `llm_interactions`). |
| What residual risks remain? | Owner login, no RLS, `.env`, no fairness testing, retention as a dry run only, audit log editable by an admin. |

## 9. Enterprise Architecture

| Question | Answer guidance |
|---|---|
| What changes if the dataset becomes much larger? | Partitioning, incremental processing, columnar warehouse, distributed workers, query plans re-checked *(general)*. |
| What changes for near-real-time processing? | CDC / streaming, stateful processing, exactly-once or idempotent sinks, and latency SLOs. The LLM stays off the synchronous path because of its 37–135 s latency (`known_limitations.md` LL-3). |
| What controls are needed for production? | Per-service logins, secret manager, RLS where needed, TLS, HA/DR, scheduled backups, model validation and approval, fairness review, SLOs, incident response, change management *(general + project gaps)*. |
| Which components need higher availability? | Warehouse database, orchestrator and its metadata DB, monitoring/alerting. The LLM is advisory and is not on the critical path. |
| How would model performance be monitored after deployment? | Prediction and feature distributions, drift, outcome-based metrics once labels arrive, segment and fairness indicators, and the alert review outcomes *(general; not implemented in the project)*. |

## 10. Mapping of the deck questions (slides 15–16) to this bank

The trainer deck shows the questions only; speaker notes carry no answers, because notes ship with the participant package. Fuller answer guidance for each deck question is in `M8_Trainer_Facilitation_Guide.md` §6.

| Slide | Deck question (short) | Section here | Key evidence |
|---|---|---|---|
| 15 | Rerun did not duplicate data? | §1 (reprocessing) | Scenario A `inc_20261211T072338_5d9da6`; scenario B rerun `inc_20261211T072456_24fa5c` |
| 15 | Watermark committed after reconciliation? | §1 | `commit_watermark` is a NO_RETRY task after `reconciliation` |
| 15 | Verifying AI-generated SQL grain and joins | §2 | `cek.py M2`; known_limitations SQ-1 (checker compares totals only) |
| 15 | Anomaly flagged but batch still published | §3 / §4 | known_limitations AD-3 (anomaly flag does not block the gate) |
| 15 | Negative Isolation Forest score | §4 | known_limitations AD-1, AD-4 (scenario C: IF −0.052 vs robust 13.333) |
| 15 | Rejected LLM suggestion; LLM mode | §5 | `scenario_B.json` `llm.mode` REAL_API; known_limitations LL-1, LL-4 |
| 16 | Retried vs stopping task | §6 | NO_RETRY: quality_gate, warehouse_publish, reconciliation, commit_watermark, schema_validation; scenario D |
| 16 | What must never reach an LLM prompt | §5 / §8 | known_limitations SE-3, LL-5 |
| 16 | Hardest governance control | §8 | Open question; judge the reasoning, not a fixed answer |
| 16 | 100× larger or near-real-time | §9 | known_limitations SC-1, SC-2, IN-2, LL-3 |
| 16 | Moving DAGs to Cloud Composer | §6 / §9 | known_limitations IN-10 (ILLUSTRATIVE_ONLY), IN-6, IN-9 |
| 16 | What needs high availability first | §9 | known_limitations IN-1 |
