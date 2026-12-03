# M2 — AI-Assisted SQL Engineering · Slide Storyboard

Deck: `M2_AI_Assisted_SQL_Engineering_MSIG.pptx` · 38 slides · 16:9 · planned delivery 75 minutes (incl. 20-minute hands-on).
Storyline: Business Requirement → Understand the Database → Prepare Secure AI Context → Generate SQL (WRITE) → Review SQL (REVIEW) → Execute and Validate → Analyze Performance → Optimize SQL (OPTIMIZE) → Deliver Trusted Data.

Status legend: **CORE** = must teach · **OPTIONAL_REFERENCE** = skip if behind schedule (saves 2,5 minutes).

| # | Title | Section | Status | Min |
|---|---|---|---|---|
| 1 | M2 — AI-Assisted SQL Engineering | Introduction | CORE | 0,5 |
| 2 | What we will learn in 75 minutes | Introduction | CORE | 1 |
| 3 | SQL is everywhere in the data pipeline | A. Business Context | CORE | 1 |
| 4 | Our business case: a claims analysis data mart | A. Business Context | CORE | 1 |
| 5 | Traditional SQL development, and where AI can help | A. Business Context | CORE | 1 |
| 6 | SQL says WHAT; the database decides HOW | B. SQL Engineering Fundamentals | OPTIONAL_REFERENCE | 0,5 |
| 7 | From business question to SQL specification | B. SQL Engineering Fundamentals | CORE | 1,5 |
| 8 | Keys and cardinality decide whether a JOIN is safe | B. SQL Engineering Fundamentals | CORE | 1 |
| 9 | Grain: valid SQL can still return the wrong number | B. SQL Engineering Fundamentals | CORE | 2 |
| 10 | How an LLM turns context into a SQL proposal | C. Generative AI for SQL | CORE | 1,5 |
| 11 | VS Code, Claude Code, the database and the engineer | C. Generative AI for SQL | CORE | 1,5 |
| 12 | Typical AI-generated SQL problems | C. Generative AI for SQL | OPTIONAL_REFERENCE | 1 |
| 13 | Metadata vs actual data | D. Secure Database Understanding | CORE | 1 |
| 14 | Extracting metadata safely with SQLAlchemy Inspector | D. Secure Database Understanding | CORE | 2 |
| 15 | Approved metadata as AI context (JSON) | D. Secure Database Understanding | CORE | 1 |
| 16 | Schema discovery, sampling and profiling | D. Secure Database Understanding | CORE | 1,5 |
| 17 | Secure AI-assisted SQL architecture | D. Secure Database Understanding | CORE | 2,5 |
| 18 | The SQL generation workflow | E. WRITE — Generate SQL | CORE | 1 |
| 19 | Anatomy of an engineering prompt | E. WRITE — Generate SQL | CORE | 1,5 |
| 20 | Weak prompt vs structured prompt | E. WRITE — Generate SQL | CORE | 1,5 |
| 21 | Worked example: AI-generated SQL, independently verified | E. WRITE — Generate SQL | CORE | 3 |
| 22 | From one query to a reusable transformation | E. WRITE — Generate SQL | OPTIONAL_REFERENCE | 0,5 |
| 23 | Six kinds of correctness | F. REVIEW — Validate SQL | CORE | 1 |
| 24 | Seven SQL mistakes that run without errors | F. REVIEW — Validate SQL | CORE | 2,5 |
| 25 | Fixing the fan-out: aggregate first, then join | F. REVIEW — Validate SQL | CORE | 2 |
| 26 | Prove correctness before you optimize | F. REVIEW — Validate SQL | CORE | 1,5 |
| 27 | How a database executes SQL | G. OPTIMIZE — Improve with Evidence | CORE | 1 |
| 28 | Reading a real execution plan | G. OPTIMIZE — Improve with Evidence | CORE | 2,5 |
| 29 | Bottlenecks and how an index helps | G. OPTIMIZE — Improve with Evidence | CORE | 1,5 |
| 30 | Measured before-and-after results | G. OPTIMIZE — Improve with Evidence | CORE | 1,5 |
| 31 | AI-assisted plan analysis and evidence-based benchmarking | G. OPTIMIZE — Improve with Evidence | CORE | 1,5 |
| 32 | Optimized SQL Patterns (M2 output) | G. OPTIMIZE — Improve with Evidence | CORE | 2,5 |
| 33 | Same question, three dialects | H. PostgreSQL, Oracle, BigQuery | CORE | 1,5 |
| 34 | Why optimization advice differs by platform | H. PostgreSQL, Oracle, BigQuery | OPTIONAL_REFERENCE | 0,5 |
| 35 | The complete AI-assisted SQL engineering workflow | I. Integrated Case Study | CORE | 1,5 |
| 36 | M2 hands-on: what you will run and verify | J. Practical Bridge | CORE | 20 |
| 37 | Summary, knowledge check and bridge to M3 | K. Summary | CORE | 5 |
| 38 | References | References | OPTIONAL_REFERENCE | 0 |

---

## Slide 1 — M2 — AI-Assisted SQL Engineering

- **Section:** Introduction · **Status:** CORE · **Estimated duration:** 0,5 min
- **Learning objective:** Open M2 and frame the central question.
- **Key content:** Title, Day 1 10.45–12.00, synthetic disclaimer, WRITE · REVIEW · OPTIMIZE motif.
- **Visual concept:** Dark cover with three capability blocks.
- **Citation:** —
- **Transition:** From title to the plan for 75 minutes.

## Slide 2 — What we will learn in 75 minutes

- **Section:** Introduction · **Status:** CORE · **Estimated duration:** 1 min
- **Learning objective:** Show the central question, the three capabilities, the four principles and the time plan.
- **Key content:** Central question; WRITE / REVIEW / OPTIMIZE; four principles Correct · Efficient · Secure · Reliable; expected output Optimized SQL Patterns; time bar with 20-minute lab.
- **Visual concept:** Question banner, three capability cards, four principle chips, time bar.
- **Citation:** Official M2 syllabus (MSIG × MAXY)
- **Transition:** Start with where SQL lives in the pipeline.

## Slide 3 — SQL is everywhere in the data pipeline

- **Section:** A. Business Context · **Status:** CORE · **Estimated duration:** 1 min
- **Learning objective:** Reconnect to M1 and show where SQL is used.
- **Key content:** Source → Ingestion → Staging → Transformation → Data Quality → Warehouse → Data Mart → Analytics, with SQL activities under each stage: extraction, cleansing, integration, validation, reconciliation, warehouse/mart build, feature engineering. Project examples: incremental extract query, refresh_data_marts.sql, reconciliation.
- **Visual concept:** Pipeline strip with SQL activity chips per stage.
- **Citation:** Project: 01_Architecture/architecture_overview.md; 04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql
- **Transition:** Which business questions will our SQL answer?

## Slide 4 — Our business case: a claims analysis data mart

- **Section:** A. Business Context · **Status:** CORE · **Estimated duration:** 1 min
- **Learning objective:** Introduce the continuous business case and the tables involved.
- **Key content:** Six real prompts in the project: claims by product & region (approval rate), settlement trends, premium reconciliation (due vs collected), policy status, privacy-safe customer aggregation, data-mart construction. Star schema: fact_claim, fact_premium_payment, fact_premium_schedule + dim_date, dim_product, dim_customer, dim_policy, dim_agent.
- **Visual concept:** Requirement cards on the left; mini star schema on the right with the tables each requirement needs.
- **Citation:** Project: 05_AI_Assisted_SQL/prompts/01–06; ai_workspace/approved_metadata/database_schema.json
- **Transition:** How do engineers traditionally build such SQL, and where does it hurt?

## Slide 5 — Traditional SQL development, and where AI can help

- **Section:** A. Business Context · **Status:** CORE · **Estimated duration:** 1 min
- **Learning objective:** Show the traditional workflow, its pain points and AI's supporting role.
- **Key content:** Requirement → database investigation → SQL development → testing → review → optimization → documentation. Challenges: complex schemas, missing docs, many relationships, dialects, unclear definitions, wrong joins, duplicates, slow queries, repetitive work. AI helps at each step; the engineer stays accountable.
- **Visual concept:** Seven-step flow with pain-point tags and AI-assist markers; accountability banner.
- **Citation:** Reis & Housley (2022)
- **Transition:** Before AI: the SQL fundamentals AI must respect.

## Slide 6 — SQL says WHAT; the database decides HOW

- **Section:** B. SQL Engineering Fundamentals · **Status:** OPTIONAL_REFERENCE · **Estimated duration:** 0,5 min
- **Learning objective:** Explain declarative SQL and why the engine still matters with AI.
- **Key content:** Declarative vs procedural. Same business intent written two ways (B2): to_char(...) BETWEEN vs range predicate — same result, 24.08 ms vs 0.088 ms on 1.3M-row benchmark DB.
- **Visual concept:** Two columns: procedural steps vs one SQL statement; small two-query comparison.
- **Citation:** PostgreSQL docs — Using EXPLAIN; Project: 15_Execution_Evidence/05_sql/plans/B2_*
- **Transition:** Turning a business question into a precise SQL specification.

## Slide 7 — From business question to SQL specification

- **Section:** B. SQL Engineering Fundamentals · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Translate a business question into tables, columns, definitions, joins, filters, aggregation, grain and expected output.
- **Key content:** Prompt 01: 'For each month of 2026, product line and region: number of claims, total claimed, total settled, approval rate.' Spec: fact_claim + dim_date + dim_product + dim_customer(region); claim month = submission_date_key → dim_date.year_month; approval rate = (APPROVED+SETTLED)/(APPROVED+SETTLED+REJECTED), NULL if 0; NULL settled_amount = 0; grain = year_month × product_line × region; check: sum(claim_count) = count of 2026 claims.
- **Visual concept:** Five-step chain: Business question → Data requirement → Query logic → SQL → Output; spec card with eight fields.
- **Citation:** Project: 05_AI_Assisted_SQL/prompts/01_claims_by_product_region.md
- **Transition:** Joins need relationships. What are they in our database?

## Slide 8 — Keys and cardinality decide whether a JOIN is safe

- **Section:** B. SQL Engineering Fundamentals · **Status:** CORE · **Estimated duration:** 1 min
- **Learning objective:** Explain PK, FK, business key, referential integrity and 1:1 / 1:N / N:M with real project relationships.
- **Key content:** fact_claim: PK claim_id, business key claim_number (UNIQUE), FKs to 5 dims (N:1). Source feeds: claims → claim_assessments 1:N without enforced FK. policies → claims and policies → payments: each 1:N, so claims × payments via policy = N:M. 28 relationships in approved metadata.
- **Visual concept:** Relationship diagram with crow's-foot style labels; enforced vs logical (dashed) relationships.
- **Citation:** Project: ai_workspace/approved_metadata/table_relationships.json; database_schema.json; 01_Architecture/erd.md
- **Transition:** Cardinality leads to the most important idea: grain.

## Slide 9 — Grain: valid SQL can still return the wrong number

- **Section:** B. SQL Engineering Fundamentals · **Status:** CORE · **Estimated duration:** 2 min
- **Learning objective:** Show how a one-to-many join inflates SUM, with an illustration and real project evidence.
- **Key content:** Illustration: one claim IDR 10 million with three assessment rows → join gives three rows → SUM = 30 million. Real project: joining fact_claim and fact_premium_payment on policy_key → total claimed 12,106,381,082,000 vs reference 1,854,570,632,000 (+552.79%), no error raised.
- **Visual concept:** Row-level illustration (1 → 3 rows) + real result bar comparison.
- **Citation:** Kimball & Ross (2013); Project: 15_Execution_Evidence/05_sql/sql_pairs_validation.md (pair 02)
- **Transition:** Now: how does Generative AI fit into this work?

## Slide 10 — How an LLM turns context into a SQL proposal

- **Section:** C. Generative AI for SQL · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Explain AI-assisted SQL engineering and the conceptual generation mechanism.
- **Key content:** Inputs: business requirement + database context + dialect + engineering constraints → LLM (learned SQL patterns, probabilistic next-token generation) → SQL proposal + explanation. Uses: generate, explain, review, debug, optimize, tests, docs. The final SQL is deterministic in the pipeline; no AI call at runtime.
- **Visual concept:** Input blocks → LLM → proposal; side panel of seven uses; note 'proposal, not answer'.
- **Citation:** Li et al. (2023) BIRD; Yu et al. (2018) Spider
- **Transition:** Where does the LLM sit in our tools, and what may it touch?

## Slide 11 — VS Code, Claude Code, the database and the engineer

- **Section:** C. Generative AI for SQL · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Clarify responsibilities and the five permission levels.
- **Key content:** VS Code = development environment. Claude Code = AI coding assistant using supplied context and authorized tools. Database = stores data, executes SQL. Data Engineer = requirements, security, validation, approval. Permission ladder: generate SQL → read project files → execute SQL → read results → modify DB objects. In the project AI stops at level 2 (approved files only).
- **Visual concept:** Component diagram + five-step permission ladder with risk colors and 'project boundary' line.
- **Citation:** Claude Code docs — Settings, Data usage; Project: ai_workspace/.claude/settings.json
- **Transition:** Even with good tools, AI makes typical mistakes.

## Slide 12 — Typical AI-generated SQL problems

- **Section:** C. Generative AI for SQL · **Status:** OPTIONAL_REFERENCE · **Estimated duration:** 1 min
- **Learning objective:** List common failure modes and map them to project examples.
- **Key content:** Hallucinated tables/columns; wrong dialect; wrong join type; misread business rule; wrong aggregation; invalid assumptions; sensitive columns; ineffective optimization advice. Project mapping: pairs 01–07, B3 'no gain' rewrite, column-level DENY for PII.
- **Visual concept:** Problem cards with icons and the project control that catches each.
- **Citation:** Project: sql/wrong_vs_correct/pairs.yaml; benchmark_results.md (B3)
- **Transition:** The fix starts with secure database understanding.

## Slide 13 — Metadata vs actual data

- **Section:** D. Secure Database Understanding · **Status:** CORE · **Estimated duration:** 1 min
- **Learning objective:** Distinguish structure from records and note that metadata can be sensitive too.
- **Key content:** Metadata: table/column names, types, PK, FK, constraints, indexes (e.g., fact_claim.claimed_amount NUMERIC(18,2)). Actual data: names, identity numbers, policy records, claim transactions, medical and financial data. Metadata can be confidential (e.g., a column named national_id reveals what is stored).
- **Visual concept:** Side-by-side panels with real metadata example vs data categories (no real values).
- **Citation:** Project: ai_workspace/approved_metadata/database_schema.json; 05_AI_Assisted_SQL/sql_safety.py
- **Transition:** How do we extract metadata without touching rows?

## Slide 14 — Extracting metadata safely with SQLAlchemy Inspector

- **Section:** D. Secure Database Understanding · **Status:** CORE · **Estimated duration:** 2 min
- **Learning objective:** Explain engine, connection, inspection and the project's metadata-only role.
- **Key content:** SQLAlchemy engine + driver → connection → SET LOCAL ROLE msig_metadata_preparer → inspect(conn) → get_table_names, get_view_names, get_columns, get_pk_constraint, get_foreign_keys, get_unique_constraints, get_indexes → sanitize → JSON. Evidence: row access DENIED on source.customers and warehouse.fact_claim; 24 objects, 299 columns, 28 relationships; 4 restricted columns removed; 0 raw records; leak check CLEAN.
- **Visual concept:** Architecture flow + short code snippet (5 lines) + evidence card.
- **Citation:** SQLAlchemy 2.0 docs — Reflecting Database Objects (Inspector); Project: step06_extract_metadata.py; metadata_extraction_report.json
- **Transition:** What does the approved metadata look like?

## Slide 15 — Approved metadata as AI context (JSON)

- **Section:** D. Secure Database Understanding · **Status:** CORE · **Estimated duration:** 1 min
- **Learning objective:** Show the real approved JSON structure and how Claude Code uses it.
- **Key content:** database_schema.json excerpt for warehouse.fact_claim: object_type, columns (name/type/classification), primary_key, foreign_keys, unique_constraints, indexes, grain. table_relationships.json: from/to/enforced. Usage rules embedded. Refresh by re-running step06 when the schema changes.
- **Visual concept:** Formatted JSON card (trimmed) with callouts for PK, FK, grain, classification.
- **Citation:** Project: ai_workspace/approved_metadata/database_schema.json, table_relationships.json
- **Transition:** Structure is not the same as understanding the data.

## Slide 16 — Schema discovery, sampling and profiling

- **Section:** D. Secure Database Understanding · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Explain why structure is not enough and how to understand data safely.
- **Key content:** claim_status is VARCHAR(20) — metadata does not say valid values. AI-approved profile: SETTLED ≈14,600, REJECTED 1,878, UNDER_ASSESSMENT 321, APPROVED 286, SUBMITTED 107, APPRVD 16, pending 10, suppressed 8 (k = 10). Three activities: schema discovery, controlled sampling (internal only, KEEP / MASK / GENERALIZE / EXCLUDE), profiling (aggregated, rare-value suppression).
- **Visual concept:** Three-step lane + real claim_status distribution bar chart + column policy chips.
- **Citation:** Project: ai_workspace/approved_metadata/data_profile_ai_approved.json; step07_sample_data.py; step07b_profile_for_ai.py; sql_safety.py
- **Transition:** Put it together: the secure AI-assisted SQL architecture.

## Slide 17 — Secure AI-assisted SQL architecture

- **Section:** D. Secure Database Understanding · **Status:** CORE · **Estimated duration:** 2,5 min
- **Learning objective:** Show the two environments and the controlled workflow.
- **Key content:** Internal data environment: database, credentials (.env), metadata extraction, internal sampling/profiling, SQL execution (msig_analyst, read-only, PII columns not granted), results. Controlled AI environment (ai_workspace): approved metadata JSON, sanitized profile, prompts, business requirements, generated SQL. Flow: DB → extraction → security review → approved metadata → Claude Code → generated SQL → human review → internal execution → validation. Controls by permission, not only prompt.
- **Visual concept:** Two-zone boundary diagram with numbered flow and enforcement badges.
- **Citation:** OWASP LLM02:2025 Sensitive Information Disclosure; Claude Code docs — Settings; Project: README.md, ai_workspace/README.md, .claude/settings.json
- **Transition:** With safe context in place, we can WRITE SQL.

## Slide 18 — The SQL generation workflow

- **Section:** E. WRITE — Generate SQL · **Status:** CORE · **Estimated duration:** 1 min
- **Learning objective:** Show ten steps with who does each step.
- **Key content:** 1 Define requirement · 2 Understand schema · 3 Identify tables · 4 Define grain · 5 Identify joins and rules · 6 Prepare approved context · 7 Ask AI · 8 Review · 9 Execute in authorized environment · 10 Validate output.
- **Visual concept:** Ten-step flow colored by actor: human, AI-assisted, database, validation.
- **Citation:** Project: 05_AI_Assisted_SQL/README.md (secure workflow)
- **Transition:** Step 7 depends on a good prompt. What makes one?

## Slide 19 — Anatomy of an engineering prompt

- **Section:** E. WRITE — Generate SQL · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Explain each prompt component using the project's real prompt.
- **Key content:** Role · business objective · dialect (PostgreSQL 16) · metadata source (approved schema only) · relationships & grain (never join two facts row-to-row) · business definitions · required grain & columns · security (no direct identifiers; masked view) · performance (half-open date ranges, no functions on filtered columns) · validation (expected check) · output format (one statement + explanation).
- **Visual concept:** Annotated prompt card (_common_context + Prompt 01) with component labels.
- **Citation:** Project: 05_AI_Assisted_SQL/prompts/_common_context.md; prompts/01_claims_by_product_region.md
- **Transition:** Compare with a weak prompt.

## Slide 20 — Weak prompt vs structured prompt

- **Section:** E. WRITE — Generate SQL · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Show what is missing from a weak prompt and what still needs a human.
- **Key content:** Weak: 'Create a SQL query for insurance claims.' Structured (adapted to project): approved metadata, PostgreSQL 16, total claimed and settled + approval rate by year_month × product_line × region for 2026, claim-level grain, no fact-to-fact joins, exclude identifiers, half-open date range on submission_date_key, explain assumptions. Missing in weak: dialect, tables, definitions, grain, security, validation. Still human: definitions approval, review, execution, reconciliation.
- **Visual concept:** Side-by-side cards with 'AI may assume…' risks vs 'reduced risk' and a bottom 'still requires human' strip.
- **Citation:** Project: prompts/_common_context.md, prompts/01
- **Transition:** A real AI-generated query from the project lab.

## Slide 21 — Worked example: AI-generated SQL, independently verified

- **Section:** E. WRITE — Generate SQL · **Status:** CORE · **Estimated duration:** 3 min
- **Learning objective:** Walk through a real AI output from the project lab and its verification.
- **Key content:** Requirement (Lab M2.2): claims submitted in 2026 — claim count and total claimed per product_line; output columns product_line, claim_count, total_claimed. Context: buat_prompt.py builds a prompt from _common_context + approved metadata of 3 tables (fact_claim, dim_product, dim_date), leak check CLEAN. AI output (qwen/qwen3.8-flash via OpenRouter, pasted as-is): LEFT JOIN dim_product, half-open filter on submission_date_key, GROUP BY product_line. Verification by cek.py as msig_analyst in a READ ONLY transaction: 5,842 claims / 684,335,026,000 = independent reference.
- **Visual concept:** Three panels: requirement → SQL (annotated) → verification result card.
- **Citation:** Project: 17_Praktikum/M2_AI_Assisted_SQL/LAB.md (Step 2); buat_prompt.py; 17_Praktikum/cek.py
- **Transition:** Validated SQL should not stay a one-off query.

## Slide 22 — From one query to a reusable transformation

- **Section:** E. WRITE — Generate SQL · **Status:** OPTIONAL_REFERENCE · **Estimated duration:** 0,5 min
- **Learning objective:** Show how validated SQL becomes pipeline assets.
- **Key content:** Validated SQL → view, ELT task, data mart, validation query, reconciliation query. Project: Prompt 06 asks for idempotent rebuild of mart_claims_monthly (TRUNCATE + INSERT … SELECT in one transaction or INSERT … ON CONFLICT) plus a validation query; implemented mart logic lives in refresh_data_marts.sql.
- **Visual concept:** One query fanning out to five reuse forms linked to M1 pipeline stages.
- **Citation:** Project: prompts/06_data_mart_construction.md; 04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql
- **Transition:** Next capability: REVIEW.

## Slide 23 — Six kinds of correctness

- **Section:** F. REVIEW — Validate SQL · **Status:** CORE · **Estimated duration:** 1 min
- **Learning objective:** Distinguish syntax, logical, data, business, security and performance correctness.
- **Key content:** Syntax (parses) · logical (joins/filters do what is intended) · data (handles NULL, duplicates, time zones) · business (matches definitions) · security (no sensitive columns, least privilege) · performance (fit for workload). Human review checklist from the project (7 questions).
- **Visual concept:** Six-layer stack with 'database only checks the first layer' marker + checklist panel.
- **Citation:** Project: 05_AI_Assisted_SQL/README.md (human review checklist)
- **Transition:** Which errors pass the first layer but fail the others?

## Slide 24 — Seven SQL mistakes that run without errors

- **Section:** F. REVIEW — Validate SQL · **Status:** CORE · **Estimated duration:** 2,5 min
- **Learning objective:** Show the seven executed wrong-vs-correct pairs and their measured error.
- **Key content:** 01 INNER instead of LEFT: −24.38% · 02 fact-to-fact fan-out: +552.79% · 03 NULL in predicate: −2.73% · 04 average of averages: +192.15% · 05 BETWEEN + time zone on TIMESTAMPTZ: −7.75% · 06 DISTINCT on measures: −7.76% · 07 sensitive columns: DENIED by column privileges. All 7 PASS (correct = independent reference).
- **Visual concept:** Error bars per mistake (diverging, % error) + mistake/fix captions.
- **Citation:** Project: 15_Execution_Evidence/05_sql/sql_pairs_validation.md; sql/wrong_vs_correct/pairs.yaml
- **Transition:** Zoom in on the most dangerous one: the fan-out.

## Slide 25 — Fixing the fan-out: aggregate first, then join

- **Section:** F. REVIEW — Validate SQL · **Status:** CORE · **Estimated duration:** 2 min
- **Learning objective:** Show wrong vs correct SQL and the corrected business result.
- **Key content:** Wrong: fact_claim JOIN fact_premium_payment ON policy_key → every claim repeated per payment. Correct: CTE c = sum(claimed) per product_key; CTE p = sum(paid) per product_key (SUCCESS only); LEFT JOIN both to dim_product. Result: 12,106,381,082,000 (wrong) vs 1,854,570,632,000 (correct = reference). Remedies: define grain, check cardinality, pre-aggregate children, correct join keys and filters. DISTINCT is not a universal fix.
- **Visual concept:** Two code cards + native bar chart (reference / correct / wrong).
- **Citation:** Project: sql/wrong_vs_correct/02_many_to_many_fanout_wrong.sql / _correct.sql; sql_pairs_validation.md
- **Transition:** How do we prove a query is correct?

## Slide 26 — Prove correctness before you optimize

- **Section:** F. REVIEW — Validate SQL · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Introduce independent validation techniques and the project's automated tests.
- **Key content:** Record-count reconciliation · unique-key checks · join-cardinality checks · aggregate reconciliation (grand total = fact total) · expected output schema · known-answer tests · business-rule checks · regression tests. Project: reference_sql per pair; cek.py compares AI SQL to reference; pytest test_sql_correctness (16) + test_sql_secure_metadata (7) = 23 passed. AI can draft these checks; humans approve them.
- **Visual concept:** Validation toolbox grid + evidence card + 'Correctness before performance' banner.
- **Citation:** Project: 14_Testing/tests/test_sql_*.py; 15_Execution_Evidence/05_sql/pytest_sql.log
- **Transition:** Correct first. Now: OPTIMIZE.

## Slide 27 — How a database executes SQL

- **Section:** G. OPTIMIZE — Improve with Evidence · **Status:** CORE · **Estimated duration:** 1 min
- **Learning objective:** Explain parser, planner/optimizer, plan, executor and the role of statistics.
- **Key content:** SQL → parser → planner/optimizer (uses statistics: row counts, value distribution; considers indexes, join strategies, sort/aggregate methods) → execution plan → executor → result. Optimization goals: time, CPU, memory, I/O, data scanned, network transfer, cloud cost — while preserving the result.
- **Visual concept:** Pipeline diagram with statistics feeding the planner; goals chips.
- **Citation:** PostgreSQL docs — Statistics Used by the Planner; Oracle SQL Tuning Guide ch. 6
- **Transition:** The plan is where we see the planner's choice.

## Slide 28 — Reading a real execution plan

- **Section:** G. OPTIMIZE — Improve with Evidence · **Status:** CORE · **Estimated duration:** 2,5 min
- **Learning objective:** Annotate the project's B2 plans and explain EXPLAIN vs EXPLAIN ANALYZE.
- **Key content:** B2 baseline (to_char(submission_date) BETWEEN …): Parallel Seq Scan on claims, 2 workers, 57,167 rows removed by filter per process, est. 360 vs actual 359 rows per loop; execution 24.08 ms. B2 optimized (submission_date >= … AND < …): Index Scan ix_bench_claims_subdate, est. 866 vs actual 1,076 rows; execution 0.088 ms. EXPLAIN = estimated plan, does not run; EXPLAIN ANALYZE = runs the statement and reports actual rows/time — use a transaction + ROLLBACK for writes; use the synthetic benchmark DB.
- **Visual concept:** Two plan trees side by side with callouts on node type, rows removed, estimated vs actual, time.
- **Citation:** PostgreSQL docs — Using EXPLAIN; Project: 15_Execution_Evidence/05_sql/plans/B2_non_sargable_*.json
- **Transition:** What usually makes a plan expensive?

## Slide 29 — Bottlenecks and how an index helps

- **Section:** G. OPTIMIZE — Improve with Evidence · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Explain common bottlenecks and index fundamentals with project evidence.
- **Key content:** Bottlenecks: unnecessary rows/columns, large intermediate joins, missing/unsuitable index, poor selectivity, non-sargable predicates, excessive sorting, repeated computation, stale statistics, no partition pruning. Index: B-tree lookup vs full scan (B1: Seq Scan removing 57,501 rows per process, 5.09 ms → Bitmap Index Scan on ix_bench_claims_policy, 0.025 ms). Selectivity, composite index column order (leftmost first), storage and write overhead, maintenance — do not index every column.
- **Visual concept:** Without-index vs with-index illustration + bottleneck table (what / why / identify / remedy).
- **Citation:** PostgreSQL docs — Indexes: Introduction; Multicolumn Indexes; Project: plans/B1_indexing_*.json
- **Transition:** Measured before-and-after results for all cases.

## Slide 30 — Measured before-and-after results

- **Section:** G. OPTIMIZE — Improve with Evidence · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Present the six benchmark cases with equivalence and honest 'no gain'.
- **Key content:** Synthetic v1/large benchmark DB (claims 172,576; payments 227,835). Median of 5 warm runs. B1 index 6.40 → 0.19 ms (33.68×); B2 sargable 23.32 → 0.17 ms (137.18×); B3 remove joins/SELECT * 21.45 → 20.89 ms (1.03×, no measurable gain); B3b fewer columns to client 376.02 → 41.21 ms (9.12×); B4 correlated subquery → window 272.67 → 93.17 ms (2.93×); B5 pre-aggregation 31.63 → 0.16 ms (197.69×, + 32.4 ms one-off build). All logically_equivalent = true.
- **Visual concept:** Native bar chart of speed-up (log scale) + table of medians; B3 highlighted amber.
- **Citation:** Project: 15_Execution_Evidence/05_sql/benchmark_results.md / .json; step06c_benchmark_sql.py
- **Transition:** How can AI help interpret plans, and how do we benchmark properly?

## Slide 31 — AI-assisted plan analysis and evidence-based benchmarking

- **Section:** G. OPTIMIZE — Improve with Evidence · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Show how to ask AI about a plan safely and the benchmarking loop.
- **Key content:** Prompt asks AI to: explain the plan, find bottlenecks, compare estimated vs actual rows, spot inefficient joins, suggest query patterns and indexes, explain trade-offs, propose validation and benchmark steps. Security review first: plans can contain schema names and filter values. Loop: baseline → capture plan → measure → hypothesis → implement → re-execute → verify equivalence → compare. Factors: data volume, statistics, cache, parameters, infrastructure, concurrency, repetitions.
- **Visual concept:** Prompt checklist card + circular benchmarking loop + factors chips.
- **Citation:** PostgreSQL docs — Using EXPLAIN; Project: step06c_benchmark_sql.py (warm-up + N runs, result hash)
- **Transition:** Turn the evidence into reusable patterns.

## Slide 32 — Optimized SQL Patterns (M2 output)

- **Section:** G. OPTIMIZE — Improve with Evidence · **Status:** CORE · **Estimated duration:** 2,5 min
- **Learning objective:** Deliver the official expected output as a reusable pattern catalogue.
- **Key content:** 1 Grain-aware joins: aggregate each fact, then join (pair 02) · 2 Sargable range filters, half-open + explicit time zone (B2, pair 05) · 3 Index for selective lookups (B1) · 4 Select only needed columns (B3b; B3 shows planner may already prune) · 5 Window function instead of correlated subquery (B4) · 6 Pre-aggregated summary for repeated reads (B5, with freshness trade-off) · 7 NULL-safe logic: IS DISTINCT FROM, COALESCE, NULLIF (pair 03) · 8 Weighted aggregates at base grain (pair 04) · 9 DISTINCT only on business keys (pair 06) · 10 Privacy-safe projection via masked views (pair 07).
- **Visual concept:** Ten-pattern grid with evidence badges (measured / validated / reference).
- **Citation:** Project: benchmark_results.md; sql_pairs_validation.md; see M2_Optimized_SQL_Patterns.md
- **Transition:** Patterns depend on the platform: PostgreSQL, Oracle, BigQuery.

## Slide 33 — Same question, three dialects

- **Section:** H. PostgreSQL, Oracle, BigQuery · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Compare syntax for one business query and common differences.
- **Key content:** Same intent across dialects (null_handling example): PostgreSQL count(*) FILTER + COALESCE + NULLIF; Oracle COUNT(CASE …) + NVL (and '' is NULL); BigQuery COUNTIF + IFNULL + SAFE_DIVIDE. Differences: dates (date_trunc / TRUNC(d,'MM') / DATE_TRUNC(d, MONTH)), pagination (LIMIT/OFFSET, OFFSET … FETCH, LIMIT bills full scan), naming (lower / UPPER / backticks project.dataset.table), conversion (CAST/:: , TO_NUMBER, SAFE_CAST). PostgreSQL executed (9/9 PASS); Oracle and BigQuery reference only, not executed.
- **Visual concept:** Three code columns for the same query + difference table; EXECUTED vs REFERENCE ONLY badges.
- **Citation:** Project: 05_AI_Assisted_SQL/dialects/*; dialect_examples_postgresql.json; Oracle SQL Language Reference — Nulls
- **Transition:** Optimization strategy differs too.

## Slide 34 — Why optimization advice differs by platform

- **Section:** H. PostgreSQL, Oracle, BigQuery · **Status:** OPTIONAL_REFERENCE · **Estimated duration:** 0,5 min
- **Learning objective:** Contrast row-store RDBMS tuning with BigQuery's scan-based cost model.
- **Key content:** PostgreSQL/Oracle: relational engines, indexes, execution plans (EXPLAIN / EXPLAIN PLAN + DBMS_XPLAN), partitioning; OLTP and analytical workloads. BigQuery: columnar storage, distributed execution, partitioning and clustering prune blocks; cost tied to data processed; avoid SELECT *; LIMIT does not reduce data read. An index-centric tip may not apply to BigQuery.
- **Visual concept:** Two-column comparison with 'what helps' lists.
- **Citation:** Oracle SQL Tuning Guide — Explaining and Displaying Execution Plans; BigQuery docs — Optimize query computation; Clustered tables
- **Transition:** Bring everything together in one workflow.

## Slide 35 — The complete AI-assisted SQL engineering workflow

- **Section:** I. Integrated Case Study · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Consolidate with UNDERSTAND → PROTECT → WRITE → REVIEW → VALIDATE → OPTIMIZE → DELIVER on the claims case.
- **Key content:** Understand (Prompt 01 spec, star schema, grain) → Protect (step06 approved metadata, step07b profile, ai_workspace) → Write (structured prompt, AI draft) → Review (checklist, 7 pitfalls) → Validate (msig_analyst read-only, reference query, cek.py) → Optimize (EXPLAIN ANALYZE, hypothesis, benchmark) → Deliver (validated SQL, mart/ELT, pattern). Actor legend: human, AI-assisted, database-executed, deterministic validation, security control.
- **Visual concept:** Seven-stage horizontal workflow with actor badges and project artefacts under each stage.
- **Citation:** Project: 05_AI_Assisted_SQL (all), 17_Praktikum/M2_AI_Assisted_SQL
- **Transition:** Now practise it in the lab.

## Slide 36 — M2 hands-on: what you will run and verify

- **Section:** J. Practical Bridge · **Status:** CORE · **Estimated duration:** 20 min
- **Learning objective:** Bridge to the existing M2 lab within the 20-minute slot.
- **Key content:** Step 1 step06_extract_metadata.py (observe DENIED row access, leak check CLEAN) · Step 2 / M2.2 buat_prompt.py → paste to any AI assistant → paste SQL into latihan/m2_sql_dari_ai.sql → cek.py M2 · Step 3 step06b_validate_sql_pairs.py (7 pitfalls) · M2.3 fix 3 wrong SQL (fan-out, NULL, time zone) · M2.4 optimize non-sargable filter (EXPLAIN ANALYZE check) · Target: cek.py M2 → 9 passed, 0 failed. LAB.md plans ±90 min: in class do Steps 1–3 + M2.2 + one M2.3 fix; rest as follow-up.
- **Visual concept:** Step rail with commands and 'observe' notes; time split card.
- **Citation:** Project: 17_Praktikum/M2_AI_Assisted_SQL/LAB.md; buat_prompt.py; latihan/*.sql; kunci/*.sql; 17_Praktikum/cek.py
- **Transition:** Summary and knowledge check.

## Slide 37 — Summary, knowledge check and bridge to M3

- **Section:** K. Summary · **Status:** CORE · **Estimated duration:** 5 min
- **Learning objective:** Summarize WRITE/REVIEW/OPTIMIZE and the four principles; check understanding; transition to M3.
- **Key content:** WRITE: understand requirements and context first. REVIEW: correctness, logic, relationships, security. OPTIMIZE: measure with plans and benchmarks. Principles: Correct · Efficient · Secure · Reliable. Knowledge check (5): why AI needs metadata; does read-only remove privacy risk; why valid SQL can be wrong; how a one-to-many join inflates claims; what to verify before claiming 'optimized'. Output: Optimized SQL Patterns. Next: M3 — Data Quality & Anomaly Detection.
- **Visual concept:** Three capability columns + five question cards + M3 bridge banner.
- **Citation:** —
- **Transition:** M3: can we trust the data itself?

## Slide 38 — References

- **Section:** References · **Status:** OPTIONAL_REFERENCE · **Estimated duration:** 0 min
- **Learning objective:** Verified sources.
- **Key content:** Official docs, research, project evidence.
- **Visual concept:** Two-column list.
- **Citation:** See M2_Reference_Register.md
- **Transition:** —
