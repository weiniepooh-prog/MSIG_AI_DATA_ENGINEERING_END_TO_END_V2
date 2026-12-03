# M5 — Presentation QA Report

Deck: `M5_AI_in_Data_Pipeline_and_Workflow_MSIG.pptx`
- 37 slides: 36 CORE + 1 OPTIONAL_REFERENCE (references, 0 min).
- 16:9; same design system as M1–M4. Native shapes, tables and charts.
- Bahasa Indonesia speaker notes on every slide.

## 1. Totals

| Item | Result |
|---|---|
| Slide count | 37. This is slightly above the preferred 25–35 and well under the 50 maximum, because the three use cases need input/output/validation/failure coverage. |
| Teaching duration | 90 min (sum of slide minutes): concepts 75 min incl. 15-min guided practice, output 2.5, summary 2 |
| Allocation vs master prompt | Pipelines 5.5 · AI & inference 10.5 · DETECT 6.5 · ENRICH 10.5 · DIAGNOSE 12 · Airflow 15 · Reliability & monitoring 5 · Composer 5 · Practice 15 · Output & wrap 4.5 |
| Validator | `validate.py` PASSED |
| Speaker notes | 37/37 (TUJUAN, KONSEP, ALASAN/MEKANISME, VISUAL, CONTOH, MISKONSEPSI, PERTANYAAN, TRANSISI, DURASI as relevant) |

## 2. Curriculum alignment

| Requirement | Status |
|---|---|
| Official syllabus (Airflow + Cloud Composer) | Airflow: slides 24–29. Composer: slides 32–33. |
| Expected output: AI-Enhanced Workflow | Slide 35 + `M5_AI_Enhanced_Workflow.md` |
| Storyline Traditional pipeline → … → Deliver AI-enhanced data | Order 3 → 5–7 → 8–9 → 10–23 → 24–29 → 30–31 → 35 |
| Three use cases DETECT / ENRICH / DIAGNOSE | Slides 10–12, 13–17, 18–23 |
| Framework Input → AI → Output → Validation → Decision → Action | Slide 2, then applied per use case |
| No code or Airflow config at the start | First code appears on slide 20 (prompt), and the Airflow snippet on slide 24 |
| Boundaries | M3 IF theory not repeated (slide 10 recap only). M4 tools not re-taught (slide 31 only). Governance deferred to M6. |
| Day 1 reconnection and M6 transition | Slides 2, 36 |

## 3. Technical accuracy and project consistency

| Area | Check |
|---|---|
| DAG names and tasks | All names match `dag_04_main_ai_pipeline.py`, `dag_05_model_training.py`, `msig_common.py`. Task inventory is in the workflow document. |
| Operators | BashOperator via `pipeline_task`; BranchPythonOperator `gate_branch`; ShortCircuitOperator `has_changes` (DAG 02). TaskFlow, Sensors and XCom-for-data are stated as **not used**. |
| Dependencies | Parallel profile ‖ great_expectations ‖ batch_metrics are shown as in code. The deck explicitly says there is **no** parallel per-table extraction (the master prompt's example differs from the project). |
| Trigger rules / final status | `one_failed` failure path; `mark_run_*` exit 1. Evidence comes from the validation matrix. |
| Features | DETECT `IF_FEATURES` and ENRICH `FEATURES` / `FORBIDDEN` copied from code. |
| Algorithms and parameters | IF 300 trees, threshold quantile 0.95; LR vs RF parameters and selection rule from `risk.py`. |
| Performance | Only step13 evidence values (v20261202064042). The latest retrain values are noted in the notes. The trainer-only Spearman metric is **not** shown. |
| Thresholds | 0.15 / 0.30 from `config.yaml`. The illustrative before/after categories obey them; an earlier draft risked 0.15 → "Low", which was corrected to MEDIUM. |
| Output fields | `anomaly_results`, `enriched_claims`, `fact_claim` risk columns, `llm_interactions` match code and DDL usage. |
| Prompt and schema | `SYSTEM_PROMPT` excerpt and `DiagnosisModel` fields copied from `llm.py`. |
| Real vs mock LLM | REAL_API execution is supported by scenario D, the Airflow blocked-run log and step18 stored interactions. Mock and fallback are labelled. The Anthropic provider is marked "implemented, not executed". |
| Failure policies | Derived from code: NO_ACTIVE_MODEL handling, "refusing to enrich", hash mismatch, LLM fallback. The dedicated enrichment-failure scenario is marked **not executed**. |
| Cloud Composer | Official renaming to Managed Service for Apache Airflow (verified). Components and responsibilities come from Google docs. Project status ILLUSTRATIVE_ONLY, labelled "Conceptual … Not Executed". |
| Model registry / serving | Registry exists (`governance.model_registry`). A serving API, async processing and Agentic AI are stated as absent. |

## 4. ML / LLM accuracy

- Supervised vs unsupervised is correctly distinguished (IF vs LR).
- PR-AUC is compared to the base rate. Accuracy is not used. Precision/recall are given at both thresholds.
- The risk score is called a model score, not a validated probability. The calibration remark is sourced from scikit-learn docs.
- Leakage controls are shown as code-enforced.
- LLM output: structural validation is distinguished from factual correctness, using the LAB real-API example (2 of 3 hypotheses wrong).
- Sanitization is presented as programmatic, citing OWASP LLM01/02/05/06.

## 5. Visual QA

All 37 slides were rendered and inspected. The following were found and fixed:

| Slide | Issue | Fix |
|---|---|---|
| 2 | Time-bar labels overlapped; last label ran off the slide; syllabus text wrapped | Shorter labels, right-clamped last label, smaller font |
| 6 | Arrow direction contradicted the ladder | "↓ more complexity" |
| 8 | Registry arrow label crossed the arrow; "load ACTIVE" crossed the inference header | Moved labels; header placed left of the inference chain |
| 14 | "Claim submitted" label overlapped a feature card | Label moved beside the timeline marker |
| 15 | Metrics mini-table unreadable | Replaced by a readable metrics box |
| 17 | Task captions overlapped | Shortened and aligned under each task |
| 18 | Title wrapped; ML chain overlapped a card | Title shortened; chain narrowed |
| 22 | Chain label wrapped mid-word | Relabelled "Store interaction record" |
| 23 | Card header wrapped into body | Header shortened |
| 25 | "features first" overlapped another caption | Moved |
| 29 | Grid caption squeezed | Caption moved into the evidence box |
| 31 | Unused space | Metric list enlarged |

Known minor limits:
- Dense tables on slides 7, 28, 29, 34, 35 use 10–11.5 pt. They are acceptable for reading, but the trainer should zoom when presenting.
- The Airflow grid screenshot is narrow; the full capture is in evidence.
- The fake values on slide 19 (password, email, phone) are illustrative.

## 6. Reference QA

- 14 external references with URLs/DOIs; see `M5_Reference_Register.md`.
- OWASP 2025 item names were verified via published summaries; the official page URL is given.
- No external performance numbers, productivity claims or fabricated DOIs.
- Every project number on a slide is traceable to a file in `15_Execution_Evidence/` or to code.

## 7. Security QA

- No real credentials, connection strings or API keys. Credential locations are named only (env vars, `.env` not shown).
- Trainer-only ground truth (Spearman vs hidden probability) and `kunci/` answers are excluded from slides.
- The synthetic disclaimer is on the cover and in every footer. The advisory-only statement is repeated for ENRICH.
- No modification to the application or source code. No cloud resources were provisioned.

## 8. Known limitations and discrepancies to mention

1. `09_Airflow_Orchestration/README.md` says 9/10 runs. The matrix JSON and `PROJECT_STATUS.md` say 10/10. The deck uses 10/10 and the notes explain the difference.
2. LAB.md takes about 90 min against a 15-min slot; the guided path covers Steps 1–4 + M5.3, and Steps 5–6 are homework or demo.
3. Not implemented: model serving API, async inference, Agentic AI, prediction-history table, drift monitoring, token-cost dashboard, Composer deployment.
4. Scenario E distribution (10 HIGH / 50 LOW / 20 MEDIUM) is a query sample. The deck uses the Airflow run distribution (147 claims) instead.
