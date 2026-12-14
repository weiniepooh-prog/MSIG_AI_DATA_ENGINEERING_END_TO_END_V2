# M8 — Technical Assessment Rubric

> **Status of this rubric**
> - The weights are a **proposed instructional rubric** taken from the M8 master prompt. They do not come from any external framework.
> - If MAXY Academy supplies an official rubric, use it instead.
> - The project lab guide `17_Praktikum/M8_Presentasi/LAB.md` contains an alternative 6-criterion rubric (see §6). Choose one before the session.
>
> **Grounding.** External sources support only the evaluation principles:
> - NIST AI 100-1 — valid and reliable AI, accountability;
> - ISO/IEC 25010:2023 — product quality characteristics and acceptance criteria;
> - Breck et al. 2017 — tests and monitoring as evidence of ML production readiness.

## 1. Categories and weights

| ID | Category | Weight |
|---|---|---:|
| E1 | Business Problem and Solution Relevance | 10% |
| E2 | Data Engineering Architecture | 15% |
| E3 | SQL Engineering and Data Quality | 15% |
| E4 | AI Integration | 20% |
| E5 | Pipeline Reliability and Monitoring | 10% |
| E6 | AI Governance and Security | 10% |
| E7 | Working Prototype and Validation Evidence | 15% |
| E8 | Presentation and Technical Communication | 5% |
| | **Total** | **100%** |

## 2. Score definitions (all categories)

| Score | Level | General meaning |
|---|---|---|
| 1 | Insufficient | Major requirements not demonstrated; limited understanding; evidence missing |
| 2 | Developing | Some requirements shown; significant gaps; evidence incomplete |
| 3 | Competent | Core requirements understood; relevant functionality shown; basic evidence; some improvement needed |
| 4 | Proficient | Strong understanding; appropriate implementation; meaningful evidence; aware of limits and risks |
| 5 | Excellent | Coherent reasoning; integrated and validated implementation; evidence-based decisions; reliability and governance considered; clear limits and improvements |

## 3. Category-specific descriptors and evidence requirements

| Cat. | 1 Insufficient | 3 Competent | 5 Excellent | Evidence required |
|---|---|---|---|---|
| **E1** Business relevance | Problem unclear or starts with tools | Clear insurance problem and objective; solution linked to it | Clear problem, expected outcome and why this architecture fits; states what success looks like | M7 worksheet section 1; template Part 1 |
| **E2** Data engineering | Flow wrong or unclear; layers mixed | Correct source → staging → warehouse flow; batch/incremental choice explained | Explains grain, dependencies, watermark/idempotency and trade-offs; marks implemented vs conceptual | Architecture diagram (M1); run history / reconciliation — template Parts 2–3 |
| **E3** SQL & data quality | AI SQL used without checks; no DQ evidence | SQL verified on data; critical rules and gate behaviour explained | Grain and join correctness proven; reconciliation PASS shown; performance claims backed by EXPLAIN or benchmark (no credit for AI suggestions alone) | `m2_sql_dari_ai.sql` + `cek.py M2`; `data_quality_checklist.md`; `dq_results` — template Parts 4–5 |
| **E4** AI integration | AI treated as always right; real and mock not distinguished | DETECT / ENRICH / DIAGNOSE distinguished; inputs, outputs and validation explained; mode stated | Explains when AI is *not* needed; shows an AI error and its control; decision policy separates AI output from action | `scenario_X.json` (`llm_diagnosis`, mode); anomaly / risk outputs; model version — template Part 6 |
| **E5** Reliability & monitoring | No failure handling shown | One failure scenario explained; metrics interpreted | Retry, safe rerun without duplicates, freshness and alerting explained with evidence | Scenario D / B evidence; Grafana / Prometheus; Airflow run status — template Part 7 |
| **E6** Governance & security | Not discussed or claims compliance | Key controls named (privacy, access, secrets, AI output validation, human review) | Controls with evidence **plus** honest remaining risks; no compliance claim | `m6_governance_checklist.md`; `cek.py M6`; governance report — template Part 8 |
| **E7** Prototype & evidence | Claims without evidence; untested shown as passed | Working scenario with expected vs actual and status | Normal and failure cases; group modification verified; limits documented honestly; failed tests analysed | `scenario_X.json`; `cek.py M7`; screenshots / logs labelled live vs recorded — template Parts 9–11 |
| **E8** Communication | Over time; cannot answer questions | On time; clear storyline; answers most questions | Concise evidence-based story; precise answers; practical recommendations | Observation during session; Part 12 recommendations labelled PROPOSED |

Score 2 sits between 1 and 3, and score 4 sits between 3 and 5.

## 4. Weighted score calculation

**Final weighted score (out of 5) = Σ (category score × category weight as a decimal).**

**Illustrative example.** These scores are invented and do not represent any participant.

| Category | Weight | Score | Score × weight |
|---|---:|---:|---:|
| Business relevance | 0.10 | 4 | 0.40 |
| Data engineering | 0.15 | 4 | 0.60 |
| SQL & data quality | 0.15 | 5 | 0.75 |
| AI integration | 0.20 | 4 | 0.80 |
| Reliability | 0.10 | 4 | 0.40 |
| Governance | 0.10 | 4 | 0.40 |
| Prototype & evidence | 0.15 | 5 | 0.75 |
| Communication | 0.05 | 4 | 0.20 |
| **Final** | **1.00** | | **4.30** |

**Target.** The prompt names ≥ 4.0 / 5 as the practical target, but only "if confirmed by the original training syllabus". That target was not found in the provided materials, so confirm it with MAXY before use. The scorecard keeps the target in an editable cell (`Weights!C16`).

## 5. Fairness guidelines

- **Judge within scope.** Assess against the assigned workshop scope and the resources available, which include the OS and the core vs full track.
- **Credit only the group's own work.** Do not credit reference code the group did not change or run. Do credit the group's own modification (M7 Step 5) and their understanding of it.
- **Keep understanding and execution separate.** Record them separately (the scorecard has a column for each).
  - A group that explains correctly but could not run a step gets understanding credit, not execution credit.
- **External services.** Do not penalise a group only because an optional external service was unavailable (LLM API key, Airflow on Windows). Equally, do not credit an activity as executed when it was not.
- **Honest failures are good evidence.** A failed test, reported honestly with the cause analysed, can score well under E7.
- **Ignore surface features.** Visual polish and the number of technologies are not criteria.
- **Use one rubric throughout.** Every group is scored with the same rubric and the same evidence standard.

## 6. Mapping to the LAB.md rubric (alternative)

| LAB.md criterion | LAB weight | Closest categories here |
|---|---:|---|
| Business problem understanding | 15% | E1 |
| Technical evidence | 25% | E2, E3, E5, E7 |
| AI role & limits | 20% | E4 |
| Governance & security | 20% | E6 |
| Group modification | 10% | E7 (own modification) |
| Communication | 10% | E8 |

The LAB rubric puts more weight on governance and evidence. The rubric proposed here spreads the technical weight across data engineering, SQL/DQ and reliability.

## 7. Deductions that always apply (LAB.md M8.5)

These apply under **either** rubric (E1–E8 or the LAB 6-criterion rubric). They are shown to participants on trainer deck slide 14.

| Deduction (LAB.md M8.5) | Most affected category | What the group should do instead |
|---|---|---|
| Claiming a conceptual component (e.g. Cloud Composer) as already running | E2, E6, E7 | Label it CONCEPTUAL ONLY or PROPOSED |
| Not stating the LLM mode | E4 | State `llm.mode` (REAL_API or OFFLINE_MOCK) from `scenario_<X>.json` |
| Presenting numbers from the LAB or answer key as the group's own results | E7 | Cite the group's own `run_id` and evidence file; label LAB numbers as EXPECTED OUTPUT |

## 8. Mapping to the 12-part template

The participant template (`M8_Participant_Final_Presentation_Template.pptx`, 13 slides) follows the 12 parts on trainer slides 5–6: Part 1 → E1; Parts 2–3 → E2; Parts 4–5 → E3; Part 6 → E4; Part 7 → E5; Part 8 → E6; Parts 9–11 → E7; delivery and Part 12 → E8. The *EVIDENCE REQUIRED* chip on each slide names the evidence listed in §3.
