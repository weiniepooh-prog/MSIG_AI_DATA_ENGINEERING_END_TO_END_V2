# M8 — Presentation & Discussion · Slide Storyboard

Trainer deck: `M8_Presentation_and_Discussion_MSIG.pptx` — 15 slides (14 CORE + 1 optional references). Participant template: `M8_Participant_Final_Presentation_Template.pptx` — 8 slides.
Storyline: Business Problem → Proposed Solution → Technical Architecture → Working Implementation → AI Integration → Validation Evidence → Operational Reliability → Governance → Limitations → Feedback → Improvement.
Session plan (90 min): briefing 10 (slides 1–9) · group presentations & demos 40 (no trainer slide; groups use their own decks) · technical questions 20 (slide 10) · evaluation & feedback 15 (slides 11–13) · close 5 (slide 14). Slide minutes below total 50; plus 40 min of group presentations = 90.

| # | Title | Section | Status | Min |
|---|---|---|---|---|
| 1 | M8 — Presentation & Discussion | Opening | CORE | 0,5 |
| 2 | From eight modules to one working prototype | Opening | CORE | 1 |
| 3 | Show it, explain it, prove it — in 90 minutes | Opening | CORE | 1,5 |
| 4 | Eight slides, one storyline: problem to improvement | Participant Presentation | CORE | 2 |
| 5 | Demonstrate behaviour, not navigation | Participant Presentation | CORE | 1,5 |
| 6 | Explain why AI is there — and when it is not needed | Participant Presentation | CORE | 1 |
| 7 | A claim becomes a conclusion only through a test and evidence | Validation & Evaluation | CORE | 1,5 |
| 8 | Eight areas: value, correctness, AI, reliability, governance | Validation & Evaluation | CORE | 0,5 |
| 9 | Weighted score out of 5 — proposed rubric | Validation & Evaluation | CORE | 0,5 |
| 10 | Questions that test engineering reasoning, not memory | Discussion | CORE | 20 |
| 11 | Feedback that is specific, evidenced and prioritised | Feedback | CORE | 5 |
| 12 | A working prototype is not a production system | Feedback | CORE | 5 |
| 13 | Opportunities: start from the problem, not the model | Feedback | CORE | 5 |
| 14 | Final Presentation delivered — and what improves next | Close | CORE | 5 |
| 15 | References | References | OPTIONAL_REFERENCE | 0 |
| — | *Group presentations & demonstrations (after slide 9)* | Participant activity | CORE | 40 |
| | **Total** | | | **90** |

## Slide 1 — M8 — Presentation & Discussion
- **Section / status / duration:** Opening · CORE · 0,5 min
- **Learning objective:** Open M8.
- **Main content:** Title, Day 2 14.45–16.15 (90 min), official syllabus 'Share results and receive feedback', output 'Final Presentation', principle line.
- **Visual concept:** Dark cover with the six activities EXPLAIN → DEMONSTRATE → VALIDATE → EVALUATE → DISCUSS → IMPROVE.
- **Trainer action:** Open; state syllabus, output and the end time (16.15).
- **Participant activity:** Listen.
- **Relevant reference:** —
- **Transition:** Recap the journey from M1 to M7.

## Slide 2 — From eight modules to one working prototype
- **Section / status / duration:** Opening · CORE · 1 min
- **Learning objective:** Connect M1–M7 outcomes to what each group must now demonstrate.
- **Main content:** M1 data flow → M2 AI-assisted SQL → M3 data quality → M4 reliability → M5 AI in workflow → M6 governance → M7 working prototype → M8 demonstrate, evaluate, improve. Each module output becomes evidence in the final presentation (architecture, SQL, DQ checklist, dashboard concept, AI workflow, governance checklist, scenario worksheet). Trainer reference implementation: 39/39 scenario expectations, 107 automated tests passed — reference only, not participant achievement.
- **Visual concept:** Eight-step journey with the module output under each step, converging into 'Final Presentation'.
- **Trainer action:** Point at each module output and where it appears in the final presentation.
- **Participant activity:** Locate their own module outputs.
- **Relevant reference:** Project: PROJECT_STATUS.md · 17_Praktikum/M8_Presentasi/LAB.md (evidence sources per module)
- **Transition:** What we expect from this session.

## Slide 3 — Show it, explain it, prove it — in 90 minutes
- **Section / status / duration:** Opening · CORE · 1,5 min
- **Learning objective:** Explain the three capabilities, the output and the session plan, including schedules by group count.
- **Main content:** Showing a system (display the output) vs explaining it (architecture, mechanisms, decisions) vs validating it (evidence against expected behaviour). Session plan: briefing 10 · presentations 40 · questions 20 · evaluation & feedback 15 · summary 5. Schedule options: 4 groups 10+5 min; 5 groups 8+4; 6 groups ≈7+3; 7+ groups lightning 5 min + selected demos. LAB.md default: 7 min + 5 min discussion. Contingency: verified screenshots, logs or scenario JSON when live demo fails — labelled as recorded evidence.
- **Visual concept:** Three-step ladder (show < explain < validate); 90-minute bar; schedule table.
- **Trainer action:** Confirm group count and choose the schedule; appoint a timekeeper.
- **Participant activity:** Note their slot and time limit.
- **Relevant reference:** Project: 17_Praktikum/M8_Presentasi/LAB.md (7 + 5 min per group)
- **Transition:** What each group presents.

## Slide 4 — Eight slides, one storyline: problem to improvement
- **Section / status / duration:** Participant Presentation · CORE · 2 min
- **Learning objective:** Give groups the reusable 8-slide structure and the evidence each slide needs.
- **Main content:** 1 Business problem & objective · 2 End-to-end architecture (mark implemented vs conceptual) · 3 Data engineering & data quality (rules, findings, reconciliation) · 4 AI integration — DETECT / ENRICH / DIAGNOSE (input, processing, output, validation, decision; real vs mock) · 5 Workflow & monitoring (Airflow, metrics, alerts) · 6 Prototype demonstration (meaning of outputs) · 7 Testing & governance (expected vs actual, controls, remaining risks) · 8 Limitations & recommendations (implemented vs proposed). Rule: every claim needs a number, a file or a screenshot.
- **Visual concept:** Eight numbered cards following Business Problem → … → Improvement, each with an evidence chip.
- **Trainer action:** Show the template; stress 'no claim without evidence'.
- **Participant activity:** Map their material to the 8 slides.
- **Relevant reference:** Template: M8_Participant_Final_Presentation_Template.pptx · Project: 17_Praktikum/M8_Presentasi/latihan/m8_kerangka_presentasi.md
- **Transition:** How to run the demo.

## Slide 5 — Demonstrate behaviour, not navigation
- **Section / status / duration:** Participant Presentation · CORE · 1,5 min
- **Learning objective:** Give the demonstration sequence, the short-live / recorded-long rule and the failure-handling requirement.
- **Main content:** Eight demo steps: scenario → expected behaviour → input → run or show verified workflow → output → explain → evidence → limitation. Sequence on the project: synthetic data → pipeline run → DQ results → AI results → monitoring → Streamlit app → governance evidence. Live only short steps (e.g. step20 single scenario, a Streamlit page); show recorded evidence for long runs (Airflow DAG, Grafana). Include one failure scenario: how detected, evidence, decision policy, continue or stop, recovery / human review. Screenshots: real reference evidence from the project.
- **Visual concept:** Demo flow strip + three real screenshots (Airflow grid, Grafana overview, Streamlit pipeline runs), labelled TRAINER REFERENCE.
- **Trainer action:** Show what good evidence looks like using reference screenshots.
- **Participant activity:** Prepare one normal and one failure demo.
- **Relevant reference:** Project: 15_Execution_Evidence/screenshots/airflow_main_dag_graph.png, grafana_01_pipeline_overview.png · 15_Execution_Evidence/12_application/screenshots/pipeline_reconciliation.png · 12_Application/README.md
- **Transition:** Explain the AI, not just show it.

## Slide 6 — Explain why AI is there — and when it is not needed
- **Section / status / duration:** Participant Presentation · CORE · 1 min
- **Learning objective:** Set expectations for presenting DETECT, ENRICH and DIAGNOSE and AI appropriateness.
- **Main content:** DETECT (Isolation Forest + statistical baselines): unusual batch behaviour beyond fixed rules; output anomaly score; decision → investigate, not reject. Known: robust seasonal baseline outperformed IF on the test window (F1 0.889 vs 0.333). ENRICH (claim risk classifier, LR, ROC-AUC ≈ 0.67): advisory risk score + model version; never approves or rejects claims. DIAGNOSE (LLM via OpenRouter REAL_API or OFFLINE_MOCK): sanitized incident context → structured hypotheses → human review; latency 36–135 s. Ask: could deterministic rules or statistics do this without AI?
- **Visual concept:** Three-column comparison (blue DETECT, green ENRICH, purple DIAGNOSE): input · processing · output · validation · decision · honest limit.
- **Trainer action:** Ask each group the 'is AI necessary?' question.
- **Participant activity:** Explain AI value and limits with their own outputs.
- **Relevant reference:** Project: 16_Technical_Documentation/known_limitations.md (#3, #5, #12) · PROJECT_STATUS.md · M5 AI Use Case Catalog
- **Transition:** From claims to evidence.

## Slide 7 — A claim becomes a conclusion only through a test and evidence
- **Section / status / duration:** Validation & Evaluation · CORE · 1,5 min
- **Learning objective:** Teach claim → test → evidence → conclusion, evidence categories and the expected-vs-actual matrix.
- **Main content:** Worked example (project scenario B): claim 'the pipeline blocks a corrupted claims feed' → test step20 --scenarios B → evidence scenario_B.json (9/9 expectations, gate FAIL, quarantine, incident, LLM diagnosis, human review) → conclusion 'the tested scenario behaved per policy' (not 'all corrupted feeds are handled'). Evidence categories: data engineering, data quality, AI, operational, governance. Status: Passed · Failed · Partially passed · Not executed · Evidence unavailable · Not applicable. Honest failures are valued.
- **Visual concept:** Four-step chain; five evidence category chips; expected-vs-actual matrix with one reference row and empty group rows.
- **Trainer action:** Ask groups to state one claim and its evidence.
- **Participant activity:** Fill the expected-vs-actual table on template slide 7.
- **Relevant reference:** Project: 15_Execution_Evidence/11_scenarios/scenario_B.json · scenario_summary.md · ISO/IEC 25010:2023 (quality evaluation, acceptance criteria)
- **Transition:** How we evaluate.

## Slide 8 — Eight areas: value, correctness, AI, reliability, governance
- **Section / status / duration:** Validation & Evaluation · CORE · 0,5 min
- **Learning objective:** Present the eight categories and what evidence each needs.
- **Main content:** E1 Business problem & solution relevance · E2 Data engineering architecture · E3 SQL engineering & data quality · E4 AI integration · E5 Pipeline reliability & monitoring · E6 AI governance & security · E7 Working prototype & validation evidence · E8 Presentation & technical communication. Each with 'look for' and 'evidence'. Central formula: Business Value + Technical Correctness + AI Appropriateness + Reliability + Governance + Evidence.
- **Visual concept:** Eight-tile grid, each tile with 'look for' and 'evidence' lines.
- **Trainer action:** Read the 'look for' items once.
- **Participant activity:** Self-check against the grid.
- **Relevant reference:** Proposed instructional rubric (this module) · NIST AI 100-1 (valid & reliable, accountable) · Breck et al. 2017 (ML Test Score)
- **Transition:** How scores are calculated.

## Slide 9 — Weighted score out of 5 — proposed rubric
- **Section / status / duration:** Validation & Evaluation · CORE · 0,5 min
- **Learning objective:** Show weights, the 1–5 scale and an accurate illustrative calculation.
- **Main content:** Weights: Business 10 · Data engineering 15 · SQL & DQ 15 · AI 20 · Reliability 10 · Governance 10 · Prototype & evidence 15 · Communication 5 = 100%. Scale: 1 Insufficient · 2 Developing · 3 Competent · 4 Proficient · 5 Excellent. Final = Σ(score × weight). Illustrative: 4,4,5,4,4,4,5,4 → 0.40+0.60+0.75+0.80+0.40+0.40+0.75+0.20 = 4.30. Target ≥ 4.0 only if confirmed by the official syllabus (not found in provided materials). LAB.md contains a 6-criterion rubric — trainer chooses one before the session.
- **Visual concept:** Native bar chart of weights; scale ladder; worked calculation table labelled ILLUSTRATIVE.
- **Trainer action:** Confirm which rubric is used today.
- **Participant activity:** Understand the scale.
- **Relevant reference:** Proposed instructional rubric (weights from M8 master prompt, not an external framework) · Project: 17_Praktikum/M8_Presentasi/LAB.md (alternative rubric)
- **Transition:** Presentations start; then questions.

## (Activity) Group presentations & demonstrations — 40 min
- Groups present with `M8_Participant_Final_Presentation_Template.pptx` (or the 6-part LAB outline). Trainer keeps slide 4 or a timer on screen and scores in `M8_Participant_Evaluation_Scorecard.xlsx`.

## Slide 10 — Questions that test engineering reasoning, not memory
- **Section / status / duration:** Discussion · CORE · 20 min
- **Learning objective:** Run the 20-minute technical discussion with reasoning questions across seven areas.
- **Main content:** Data engineering: why staging? how is duplicate data prevented on rerun? · AI-assisted SQL: how did you verify AI SQL and the grain? · Data quality: what happens when a critical rule fails? unusual ≠ invalid? · AI: why ML for DETECT, LLM for DIAGNOSE? what if AI fails? · Workflow & monitoring: which dependencies are critical? Prometheus vs Grafana? · Governance: what must never reach an AI prompt? what residual risks remain? · Enterprise: what changes at 100× data or near-real-time? what for Composer and production?
- **Visual concept:** Seven question cards, two questions each; answer guidance kept in notes and the question bank.
- **Trainer action:** Pick 2–3 questions per group; follow up with 'show me the evidence'.
- **Participant activity:** Answer with evidence from their run.
- **Relevant reference:** Question bank: M8_Technical_Discussion_Question_Bank.md · Project evidence per answer
- **Transition:** Turn answers into feedback.

## Slide 11 — Feedback that is specific, evidenced and prioritised
- **Section / status / duration:** Feedback · CORE · 5 min
- **Learning objective:** Give the four-part feedback structure and the defect / risk / trade-off / enhancement distinction.
- **Main content:** Strengths → observed gaps → recommended improvements → priority (Critical · High · Medium · Low). Template: Area · Observation · Supporting evidence · Recommendation · Priority. Classify each point: confirmed defect (evidence shows wrong behaviour) · potential risk (could fail, not observed) · architectural trade-off (valid choice with costs) · optional enhancement (nice to have). Personal preference is not a defect.
- **Visual concept:** Four-quadrant feedback frame + classification ladder + one worked example row.
- **Trainer action:** Deliver feedback per group using the frame (≈2–3 min each).
- **Participant activity:** Record feedback; ask clarifying questions.
- **Relevant reference:** Template: M8_Project_Feedback_Template.md
- **Transition:** Is the prototype ready for production?

## Slide 12 — A working prototype is not a production system
- **Section / status / duration:** Feedback · CORE · 5 min
- **Learning objective:** Contrast prototype and production and walk through actual project gaps.
- **Main content:** Prototype: synthetic data, single-node local services, selected scenarios, simplified security, demo-oriented. Production may need: approved requirements, data access approval, scale, comprehensive testing, HA/DR, security assessment, privacy review, model validation & governance, ownership, SLOs, incident response, change management, compliance assessment. Actual gaps (from project): Supabase blocked by credentials · Kafka/Debezium/Docker blocked by infrastructure · no HA, TLS or Alertmanager receiver · Composer illustrative · Anthropic provider not executed · no automated backup schedule · owner login + SET ROLE, no RLS · no fairness testing · Windows/Linux praktikum not executed.
- **Visual concept:** Two-column comparison + gap matrix (domain · current · requirement · gap · action) with real project rows.
- **Trainer action:** Ask each group to name their top production gap.
- **Participant activity:** Add one gap row to their slide 8.
- **Relevant reference:** Project: 16_Technical_Documentation/known_limitations.md · PROJECT_STATUS.md · M6_Governance_Checklist.md · Template: M8_Production_Readiness_Gap_Analysis.md
- **Transition:** Where could this help the organisation?

## Slide 13 — Opportunities: start from the problem, not the model
- **Section / status / duration:** Feedback · CORE · 5 min
- **Learning objective:** Facilitate a short opportunity discussion using seven screening questions, without assuming MSIG internals.
- **Main content:** Hypothetical insurance opportunities: AI-assisted development (SQL, code review, documentation, test cases) · AI-enabled pipelines (DQ anomaly detection, enrichment, classification, document extraction, prediction) · AI-powered DataOps (incident investigation, operational anomalies, early warning, root-cause support). Screening: problem? data? is AI necessary? architecture? risks? evidence of value? approvals and resources? Personal action plans belong to Wrap-up (16.15).
- **Visual concept:** Opportunity map: three columns × examples, with a seven-question filter funnel.
- **Trainer action:** Ask 2–3 groups for one opportunity each and run it through the filter.
- **Participant activity:** Propose one opportunity and challenge whether AI is needed.
- **Relevant reference:** NIST AI 100-1 (MAP: context and intended use) · Project: M5 AI Use Case Catalog
- **Transition:** Wrap up M8.

## Slide 14 — Final Presentation delivered — and what improves next
- **Section / status / duration:** Close · CORE · 5 min
- **Learning objective:** Summarise learning outcomes, confirm the Final Presentation output and hand over to Wrap-up.
- **Main content:** Key outcomes: communicate a solution from problem to evidence; separate showing, explaining and validating; judge where AI adds value; report failures and limits honestly; turn feedback into prioritised improvements. Output delivered: Final Presentation per group (+ scorecard and feedback record). Next: Wrap-up & Next Steps 16.15–17.00 — reflection, post-assessment where applicable, action plan.
- **Visual concept:** Six-activity loop closing into 'Final Presentation' and an arrow to the separate Wrap-up session.
- **Trainer action:** Collect group decks and scorecards; announce break / wrap-up.
- **Participant activity:** Submit final presentation file.
- **Relevant reference:** —
- **Transition:** Wrap-up & Next Steps (separate session).

## Slide 15 — References
- **Section / status / duration:** References · OPTIONAL_REFERENCE · 0 min
- **Learning objective:** List sources.
- **Main content:** Project artifacts; NIST AI 100-1; ISO/IEC 25010:2023; Breck et al. 2017; Sculley et al. 2015; OWASP LLM 2025; Airflow docs; M1–M7 reference registers.
- **Visual concept:** Two-column list.
- **Trainer action:** —
- **Participant activity:** —
- **Relevant reference:** —
- **Transition:** End.
