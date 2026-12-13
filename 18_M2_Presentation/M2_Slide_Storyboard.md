# M2 — AI-Assisted SQL Engineering · Slide Storyboard

Deck: `M2_AI_Assisted_SQL_Engineering_MSIG.pptx` · 59 slides · 16:9 · planned delivery 75 minutes (incl. 20-minute hands-on with Demos 1–3).
Indonesian version: `M2_AI_Assisted_SQL_Engineering_MSIG_ID.pptx` — identical layout, slide order and numbering (slide text translated, speaker notes unchanged), so every slide number below is valid for both decks.
Build: `python3 18_M2_Presentation/build/build_M2.py` (starts from `build/baseline/`, writes both decks; ID text from `build/id_translations.json`).
Storyline: Business Requirement → Understand the Database → Prepare Secure AI Context (metadata pipeline, restricted execution) → Generate SQL (WRITE) → Review SQL (REVIEW: executes ≠ correct, 7 cases, cek.py M2 and its limits, Streamlit per-group check) → Analyze Performance → Optimize SQL (OPTIMIZE) → Deliver Trusted Data.

Status legend: **CORE** = must teach · **OPTIONAL_REFERENCE** = skip if behind schedule (saves 3,5 minutes: slides 6, 12, 27, 32, 33, 34, 52, 59). Demos 1–3 (54–56) are delivered inside the 20-minute practical slot.
Evidence tags on slides: ACTUAL EVIDENCE (from 15_Execution_Evidence or a read-only run on 2026-12-13) · ILLUSTRATIVE EXAMPLE (sample tables / SQL written for teaching, not project data and not kunci answers). Knowledge-check answers are NOT in the deck or notes — only in `M2_Trainer_Teaching_Guide.md` §9.

| # | Title | Section | Status | Min |
|---|---|---|---|---|
| 1 | M2 — AI-Assisted SQL Engineering | Introduction | CORE | 0,5 |
| 2 | What we will learn in 75 minutes | Introduction | CORE | 1 |
| 3 | SQL is everywhere in the data pipeline | A. Business Context | CORE | 1 |
| 4 | Our business case: a claims analysis data mart | A. Business Context | CORE | 1 |
| 5 | Traditional SQL development, and where AI can help | A. Business Context | CORE | 1 |
| 6 | SQL says WHAT; the database decides HOW | B. SQL Engineering Fundamentals | OPTIONAL_REFERENCE | 0,5 |
| 7 | From business question to SQL specification | B. SQL Engineering Fundamentals | CORE | 1 |
| 8 | Keys and cardinality decide whether a JOIN is safe | B. SQL Engineering Fundamentals | CORE | 1 |
| 9 | Grain: valid SQL can still return the wrong number | B. SQL Engineering Fundamentals | CORE | 1,5 |
| 10 | How an LLM turns context into a SQL proposal | C. Generative AI For SQL | CORE | 1 |
| 11 | VS Code, Claude Code, the database and the engineer | C. Generative AI For SQL | CORE | 1 |
| 12 | Typical AI-generated SQL problems | C. Generative AI For SQL | OPTIONAL_REFERENCE | 0,5 |
| 13 | Metadata vs actual data | D. Secure Database Understanding | CORE | 1 |
| 14 | The metadata pipeline: from database catalog to AI prompt | D. Secure Database Understanding | CORE | 2 |
| 15 | Extracting metadata safely with SQLAlchemy Inspector | D. Secure Database Understanding | CORE | 1 |
| 16 | Sanitization: what changes from internal to approved metadata | D. Secure Database Understanding | CORE | 1 |
| 17 | Approved metadata as AI context (JSON) | D. Secure Database Understanding | CORE | 0,5 |
| 18 | Schema discovery, sampling and profiling | D. Secure Database Understanding | CORE | 1 |
| 19 | Secure AI-assisted SQL architecture | D. Secure Database Understanding | CORE | 1,5 |
| 20 | Restricted execution: role, read-only transaction, timeout | D. Secure Database Understanding | CORE | 1,5 |
| 21 | Reading the code: how cek.py runs your SQL safely | D. Secure Database Understanding | CORE | 1 |
| 22 | Knowledge check: secure context and restricted execution | D. Secure Database Understanding | CORE | 1,5 |
| 23 | The SQL generation workflow | E. WRITE — Generate SQL | CORE | 0,5 |
| 24 | Anatomy of an engineering prompt | E. WRITE — Generate SQL | CORE | 1 |
| 25 | Weak prompt vs structured prompt | E. WRITE — Generate SQL | CORE | 1 |
| 26 | Worked example: AI-style SQL that runs, looks right — and is wrong | E. WRITE — Generate SQL | CORE | 1,5 |
| 27 | From one query to a reusable transformation | E. WRITE — Generate SQL | OPTIONAL_REFERENCE | 0,5 |
| 28 | Six kinds of correctness | F. REVIEW — Validate SQL | CORE | 0,5 |
| 29 | Executes ≠ correct: seven cases, one pattern | F. REVIEW — Executes ≠ correct | CORE | 1 |
| 30 | Case 1 · INNER vs LEFT JOIN: policies without claims vanish | F. REVIEW — Executes ≠ correct | CORE | 1,5 |
| 31 | Case 2 · Many-to-many fan-out: joining two facts multiplies rows | F. REVIEW — Executes ≠ correct | CORE | 1,5 |
| 32 | Case 3 · Duplicates: DISTINCT on a measure is not de-duplication | F. REVIEW — Executes ≠ correct | OPTIONAL_REFERENCE | 0,5 |
| 33 | Case 4 · Average of averages: group size is ignored | F. REVIEW — Executes ≠ correct | OPTIONAL_REFERENCE | 0,5 |
| 34 | Case 5 · NULL handling: aggregates silently skip NULLs | F. REVIEW — Executes ≠ correct | OPTIONAL_REFERENCE | 0,5 |
| 35 | Case 6 · Date filter: BETWEEN on a timestamp drops the last day | F. REVIEW — Executes ≠ correct | CORE | 1 |
| 36 | Case 7 · Sensitive data: a correct total can still leak identities | F. REVIEW — Executes ≠ correct | CORE | 1 |
| 37 | The seven patterns, measured on the project warehouse | F. REVIEW — Validate SQL | CORE | 1 |
| 38 | Prove correctness before you optimize | F. REVIEW — Validate SQL | CORE | 0,5 |
| 39 | How cek.py M2 turns your SQL into PASS or FAIL | F. REVIEW — Validate SQL | CORE | 1 |
| 40 | Reading cek_m2(): the M2.2 comparison in code | F. REVIEW — Validate SQL | CORE | 1 |
| 41 | cek.py M2 in action: actual output before the exercises | F. REVIEW — Validate SQL | CORE | 1 |
| 42 | What cek.py M2 proves — and what it cannot | F. REVIEW — Validate SQL | CORE | 1,5 |
| 43 | Streamlit M2 AI-SQL Validation: per-group checks on top | F. REVIEW — Validate SQL | CORE | 1 |
| 44 | Knowledge check: executes ≠ correct | F. REVIEW — Validate SQL | CORE | 1,5 |
| 45 | How a database executes SQL | G. OPTIMIZE — Improve With Evidence | CORE | 0,5 |
| 46 | Reading a real execution plan | G. OPTIMIZE — Improve With Evidence | CORE | 1,5 |
| 47 | Bottlenecks and how an index helps | G. OPTIMIZE — Improve With Evidence | CORE | 1 |
| 48 | Measured before-and-after results | G. OPTIMIZE — Improve With Evidence | CORE | 1 |
| 49 | AI-assisted plan analysis and evidence-based benchmarking | G. OPTIMIZE — Improve With Evidence | CORE | 1 |
| 50 | Optimized SQL Patterns (M2 output) | G. OPTIMIZE — Improve With Evidence | CORE | 1,5 |
| 51 | Same question, three dialects | H. PostgreSQL, Oracle, BigQuery | CORE | 1 |
| 52 | Why optimization advice differs by platform | H. PostgreSQL, Oracle, BigQuery | OPTIONAL_REFERENCE | 0,5 |
| 53 | The complete AI-assisted SQL engineering workflow | I. Integrated Case Study | CORE | 0,5 |
| 54 | Demo 1 — Safe metadata extraction (step06) | J. Practical Bridge | CORE | 4 |
| 55 | Demo 2 — From prompt to verified AI SQL (Lab M2.2) | J. Practical Bridge | CORE | 8 |
| 56 | Demo 3 — Streamlit M2 AI-SQL Validation (per-group check) | J. Practical Bridge | CORE | 3 |
| 57 | M2 hands-on: what you will run and verify | J. Practical Bridge | CORE | 5 |
| 58 | Summary, knowledge check and bridge to M3 | K. Summary | CORE | 2,5 |
| 59 | References | References | OPTIONAL_REFERENCE | 0 |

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

- **Section:** B. SQL Engineering Fundamentals · **Status:** CORE · **Estimated duration:** 1 min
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

- **Section:** B. SQL Engineering Fundamentals · **Status:** CORE · **Estimated duration:** 1,5 min · **Tags:** ACTUAL EVIDENCE, ILLUSTRATIVE EXAMPLE
- **Learning objective:** Show how a one-to-many join inflates SUM, with an illustration and real project evidence.
- **Key content:** Illustration: one claim IDR 10 million with three assessment rows → join gives three rows → SUM = 30 million. Real project: joining fact_claim and fact_premium_payment on policy_key → total claimed 12,106,381,082,000 vs reference 1,854,570,632,000 (+552.79%), no error raised.
- **Visual concept:** Row-level illustration (1 → 3 rows) + real result bar comparison.
- **Citation:** Kimball & Ross (2013); Project: 15_Execution_Evidence/05_sql/sql_pairs_validation.md (pair 02)
- **Transition:** Now: how does Generative AI fit into this work?

## Slide 10 — How an LLM turns context into a SQL proposal

- **Section:** C. Generative AI For SQL · **Status:** CORE · **Estimated duration:** 1 min
- **Learning objective:** Explain AI-assisted SQL engineering and the conceptual generation mechanism.
- **Key content:** Inputs: business requirement + database context + dialect + engineering constraints → LLM (learned SQL patterns, probabilistic next-token generation) → SQL proposal + explanation. Uses: generate, explain, review, debug, optimize, tests, docs. The final SQL is deterministic in the pipeline; no AI call at runtime.
- **Visual concept:** Input blocks → LLM → proposal; side panel of seven uses; note 'proposal, not answer'.
- **Citation:** Li et al. (2023) BIRD; Yu et al. (2018) Spider
- **Transition:** Where does the LLM sit in our tools, and what may it touch?

## Slide 11 — VS Code, Claude Code, the database and the engineer

- **Section:** C. Generative AI For SQL · **Status:** CORE · **Estimated duration:** 1 min
- **Learning objective:** Clarify responsibilities and the five permission levels.
- **Key content:** VS Code = development environment. Claude Code = AI coding assistant using supplied context and authorized tools. Database = stores data, executes SQL. Data Engineer = requirements, security, validation, approval. Permission ladder: generate SQL → read project files → execute SQL → read results → modify DB objects. In the project AI stops at level 2 (approved files only).
- **Visual concept:** Component diagram + five-step permission ladder with risk colors and 'project boundary' line.
- **Citation:** Claude Code docs — Settings, Data usage; Project: ai_workspace/.claude/settings.json
- **Transition:** Even with good tools, AI makes typical mistakes.

## Slide 12 — Typical AI-generated SQL problems

- **Section:** C. Generative AI For SQL · **Status:** OPTIONAL_REFERENCE · **Estimated duration:** 0,5 min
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
- **Transition:** The full metadata pipeline, from catalog to prompt.

## Slide 14 — The metadata pipeline: from database catalog to AI prompt

- **Section:** D. Secure Database Understanding · **Status:** CORE · **Estimated duration:** 2 min · **Tags:** ACTUAL EVIDENCE, TERMINAL / CLI
- **Learning objective:** Show the full metadata IPO pipeline: who runs what, which copy may reach the AI.
- **Key content:** Live catalog → Inspector (catalog-only role msig_metadata_preparer, row SELECT DENIED) → internal metadata (comments + identity columns; never for AI) → sanitization (allowlist, drop comments + 4 identity columns, redact secrets, leak scan) → approved metadata (24 objects · 299 columns · 28 relationships · CLEAN) → buat_prompt.py (3 tables). A person runs the scripts; no script calls an AI.
- **Visual concept:** Six-node IPO flow (INPUT / PROCESS / OUTPUT rows) with icon legend database / script / file.
- **Citation:** Project: 05_AI_Assisted_SQL/step06_extract_metadata.py (extract, sanitize, leak_check); 17_Praktikum/M2_AI_Assisted_SQL/buat_prompt.py; 15_Execution_Evidence/05_sql/metadata_extraction_report.json
- **Transition:** Sanitization in detail.

## Slide 15 — Extracting metadata safely with SQLAlchemy Inspector

- **Section:** D. Secure Database Understanding · **Status:** CORE · **Estimated duration:** 1 min · **Tags:** ACTUAL EVIDENCE
- **Learning objective:** Explain engine, connection, inspection and the project's metadata-only role.
- **Key content:** SQLAlchemy engine + driver → connection → SET LOCAL ROLE msig_metadata_preparer → inspect(conn) → get_table_names, get_view_names, get_columns, get_pk_constraint, get_foreign_keys, get_unique_constraints, get_indexes → sanitize → JSON. Evidence: row access DENIED on source.customers and warehouse.fact_claim; 24 objects, 299 columns, 28 relationships; 4 restricted columns removed; 0 raw records; leak check CLEAN.
- **Visual concept:** Architecture flow + short code snippet (5 lines) + evidence card.
- **Citation:** SQLAlchemy 2.0 docs — Reflecting Database Objects (Inspector); Project: step06_extract_metadata.py; metadata_extraction_report.json
- **Transition:** What sanitization changes between the internal and approved copy.

## Slide 16 — Sanitization: what changes from internal to approved metadata

- **Section:** D. Secure Database Understanding · **Status:** CORE · **Estimated duration:** 1 min · **Tags:** ACTUAL EVIDENCE, VS CODE
- **Learning objective:** Make the sanitize() step concrete: what is removed and why.
- **Key content:** Internal vs approved: comments kept → removed (11); dim_customer full_name, email, phone_number, customer_code → removed (4); sensitive source columns → name only, ai_may_select false; host/DB/DSN → not included; leak_check() post-export CLEAN. Input/output of sanitize().
- **Visual concept:** Two-column comparison table + input/output strip.
- **Citation:** Project: 05_AI_Assisted_SQL/step06_extract_metadata.py — sanitize(), leak_check(); msig_de/security.py — redact_secrets(); metadata_extraction_report.json
- **Transition:** What the approved JSON looks like.

## Slide 17 — Approved metadata as AI context (JSON)

- **Section:** D. Secure Database Understanding · **Status:** CORE · **Estimated duration:** 0,5 min
- **Learning objective:** Show the real approved JSON structure and how Claude Code uses it.
- **Key content:** database_schema.json excerpt for warehouse.fact_claim: object_type, columns (name/type/classification), primary_key, foreign_keys, unique_constraints, indexes, grain. table_relationships.json: from/to/enforced. Usage rules embedded. Refresh by re-running step06 when the schema changes.
- **Visual concept:** Formatted JSON card (trimmed) with callouts for PK, FK, grain, classification.
- **Citation:** Project: ai_workspace/approved_metadata/database_schema.json, table_relationships.json
- **Transition:** Structure is not the same as understanding the data.

## Slide 18 — Schema discovery, sampling and profiling

- **Section:** D. Secure Database Understanding · **Status:** CORE · **Estimated duration:** 1 min · **Tags:** ACTUAL EVIDENCE
- **Learning objective:** Explain why structure is not enough and how to understand data safely.
- **Key content:** claim_status is VARCHAR(20) — metadata does not say valid values. AI-approved profile: SETTLED ≈14,600, REJECTED 1,878, UNDER_ASSESSMENT 321, APPROVED 286, SUBMITTED 107, APPRVD 16, pending 10, suppressed 8 (k = 10). Three activities: schema discovery, controlled sampling (internal only, KEEP / MASK / GENERALIZE / EXCLUDE), profiling (aggregated, rare-value suppression).
- **Visual concept:** Three-step lane + real claim_status distribution bar chart + column policy chips.
- **Citation:** Project: ai_workspace/approved_metadata/data_profile_ai_approved.json; step07_sample_data.py; step07b_profile_for_ai.py; sql_safety.py
- **Transition:** Put it together: the secure AI-assisted SQL architecture.

## Slide 19 — Secure AI-assisted SQL architecture

- **Section:** D. Secure Database Understanding · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Show the two environments and the controlled workflow.
- **Key content:** Internal data environment: database, credentials (.env), metadata extraction, internal sampling/profiling, SQL execution (msig_analyst, read-only, PII columns not granted), results. Controlled AI environment (ai_workspace): approved metadata JSON, sanitized profile, prompts, business requirements, generated SQL. Flow: DB → extraction → security review → approved metadata → Claude Code → generated SQL → human review → internal execution → validation. Controls by permission, not only prompt.
- **Visual concept:** Two-zone boundary diagram with numbered flow and enforcement badges.
- **Citation:** OWASP LLM02:2025 Sensitive Information Disclosure; Claude Code docs — Settings; Project: README.md, ai_workspace/README.md, .claude/settings.json
- **Transition:** Safe context is not enough: how is the SQL itself executed safely?

## Slide 20 — Restricted execution: role, read-only transaction, timeout

- **Section:** D. Secure Database Understanding · **Status:** CORE · **Estimated duration:** 1,5 min · **Tags:** ACTUAL EVIDENCE
- **Learning objective:** Explain the restricted-execution controls and what they do NOT prove.
- **Key content:** Five layers: guard (Streamlit sqlcheck only; cek.py has none), READ ONLY transaction, SET LOCAL ROLE msig_analyst, statement_timeout (120 000 ms engine default; 15 000 ms Streamlit), always ROLLBACK. Actual rejections 2026-12-13: full_name → permission denied for table; source.claims → permission denied for schema; DELETE → guard. Message: stops damage and disclosure, not wrong numbers.
- **Visual concept:** Layer table + actual-rejection table + red banner.
- **Citation:** Project: 17_Praktikum/cek.py — jalankan_readonly(); 12_Application/learning/sqlcheck.py — guard(), run_readonly(); msig_de/db.py — get_engine(); config.yaml database.statement_timeout_ms; WORKED_EXAMPLES.md D.5
- **Transition:** Read the code that does it.

## Slide 21 — Reading the code: how cek.py runs your SQL safely

- **Section:** D. Secure Database Understanding · **Status:** CORE · **Estimated duration:** 1 min · **Tags:** VS CODE
- **Learning objective:** Read jalankan_readonly() in cek.py as an IPO block.
- **Key content:** Code excerpt (BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY, SET LOCAL ROLE, execute, rollback in finally); input sql + role; output dict {ok, columns, rows} / {ok False, error}; timeout from get_engine(); destination cek_m2().
- **Visual concept:** Code panel + IPO cards.
- **Citation:** Project: 17_Praktikum/cek.py — jalankan_readonly() (lines 43–61); msig_de/db.py — get_engine(); 00_Project_Configuration/config.yaml
- **Transition:** Knowledge check 1.

## Slide 22 — Knowledge check: secure context and restricted execution

- **Section:** D. Secure Database Understanding · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Check understanding of secure context and restricted execution.
- **Key content:** Five questions (DB-enforced DENIED; why comments/identity columns are dropped; which copy enters ai_workspace; 'safe and correct' fallacy; READ ONLY vs privacy). Answers only in Trainer Guide §9.
- **Visual concept:** Five question rows.
- **Citation:** —
- **Transition:** Now generate SQL: the workflow.

## Slide 23 — The SQL generation workflow

- **Section:** E. WRITE — Generate SQL · **Status:** CORE · **Estimated duration:** 0,5 min
- **Learning objective:** Show ten steps with who does each step.
- **Key content:** 1 Define requirement · 2 Understand schema · 3 Identify tables · 4 Define grain · 5 Identify joins and rules · 6 Prepare approved context · 7 Ask AI · 8 Review · 9 Execute in authorized environment · 10 Validate output.
- **Visual concept:** Ten-step flow colored by actor: human, AI-assisted, database, validation.
- **Citation:** Project: 05_AI_Assisted_SQL/README.md (secure workflow)
- **Transition:** Step 7 depends on a good prompt. What makes one?

## Slide 24 — Anatomy of an engineering prompt

- **Section:** E. WRITE — Generate SQL · **Status:** CORE · **Estimated duration:** 1 min
- **Learning objective:** Explain each prompt component using the project's real prompt.
- **Key content:** Role · business objective · dialect (PostgreSQL 16) · metadata source (approved schema only) · relationships & grain (never join two facts row-to-row) · business definitions · required grain & columns · security (no direct identifiers; masked view) · performance (half-open date ranges, no functions on filtered columns) · validation (expected check) · output format (one statement + explanation).
- **Visual concept:** Annotated prompt card (_common_context + Prompt 01) with component labels.
- **Citation:** Project: 05_AI_Assisted_SQL/prompts/_common_context.md; prompts/01_claims_by_product_region.md
- **Transition:** Compare with a weak prompt.

## Slide 25 — Weak prompt vs structured prompt

- **Section:** E. WRITE — Generate SQL · **Status:** CORE · **Estimated duration:** 1 min
- **Learning objective:** Show what is missing from a weak prompt and what still needs a human.
- **Key content:** Weak: 'Create a SQL query for insurance claims.' Structured (adapted to project): approved metadata, PostgreSQL 16, total claimed and settled + approval rate by year_month × product_line × region for 2026, claim-level grain, no fact-to-fact joins, exclude identifiers, half-open date range on submission_date_key, explain assumptions. Missing in weak: dialect, tables, definitions, grain, security, validation. Still human: definitions approval, review, execution, reconciliation.
- **Visual concept:** Side-by-side cards with 'AI may assume…' risks vs 'reduced risk' and a bottom 'still requires human' strip.
- **Citation:** Project: prompts/_common_context.md, prompts/01
- **Transition:** A worked example: AI-style SQL that runs, looks right — and is wrong.

## Slide 26 — Worked example: AI-style SQL that runs, looks right — and is wrong

- **Section:** E. WRITE — Generate SQL · **Status:** CORE · **Estimated duration:** 1,5 min · **Tags:** ACTUAL EVIDENCE, ILLUSTRATIVE EXAMPLE
- **Learning objective:** Show AI-style SQL that runs, looks right and is wrong (wrong date column).
- **Key content:** Lab M2.2 question (claims submitted in 2026 per product_line). ILLUSTRATIVE SQL filtering incident_date_key: 6 rows, right columns/grain (ACCIDENT 835 … UNIT_LINK 470). Grand-total check (m22_basic = cek_m2 logic, run read-only 2026-12-13): 6,847 vs 7,176 claims and 1,004,292,685,005 vs 1,040,874,385,005 → FAIL. Not a kunci answer; not an AI transcript.
- **Visual concept:** Question strip, result table, FAIL comparison table, 'Executes ≠ correct' banner.
- **Citation:** Project: 16_Technical_Documentation/WORKED_EXAMPLES.md (Example D); 17_Praktikum/M2_AI_Assisted_SQL/LAB.md (M2.2); buat_prompt.py; 12_Application/learning/sqlcheck.py — m22_basic()
- **Transition:** Make validated SQL reusable.

## Slide 27 — From one query to a reusable transformation

- **Section:** E. WRITE — Generate SQL · **Status:** OPTIONAL_REFERENCE · **Estimated duration:** 0,5 min
- **Learning objective:** Show how validated SQL becomes pipeline assets.
- **Key content:** Validated SQL → view, ELT task, data mart, validation query, reconciliation query. Project: Prompt 06 asks for idempotent rebuild of mart_claims_monthly (TRUNCATE + INSERT … SELECT in one transaction or INSERT … ON CONFLICT) plus a validation query; implemented mart logic lives in refresh_data_marts.sql.
- **Visual concept:** One query fanning out to five reuse forms linked to M1 pipeline stages.
- **Citation:** Project: prompts/06_data_mart_construction.md; 04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql
- **Transition:** Next capability: REVIEW.

## Slide 28 — Six kinds of correctness

- **Section:** F. REVIEW — Validate SQL · **Status:** CORE · **Estimated duration:** 0,5 min
- **Learning objective:** Distinguish syntax, logical, data, business, security and performance correctness.
- **Key content:** Syntax (parses) · logical (joins/filters do what is intended) · data (handles NULL, duplicates, time zones) · business (matches definitions) · security (no sensitive columns, least privilege) · performance (fit for workload). Human review checklist from the project (7 questions).
- **Visual concept:** Six-layer stack with 'database only checks the first layer' marker + checklist panel.
- **Citation:** Project: 05_AI_Assisted_SQL/README.md (human review checklist)
- **Transition:** Executes ≠ correct: seven cases.

## Slide 29 — Executes ≠ correct: seven cases, one pattern

- **Section:** F. REVIEW — Executes ≠ correct · **Status:** CORE · **Estimated duration:** 1 min
- **Learning objective:** Introduce the seven executes-≠-correct cases and the common pattern.
- **Key content:** Seven case cards (INNER vs LEFT, fan-out, duplicates, average of averages, NULL, date filter, sensitive data) + the five-step pattern Business question → Wrong SQL → Wrong result → Correct SQL → Correct result.
- **Visual concept:** Grid of 7 cards + pattern strip.
- **Citation:** Cases: illustrative sample tables. Project counterparts: 05_AI_Assisted_SQL/sql/wrong_vs_correct/pairs.yaml; 15_Execution_Evidence/05_sql/sql_pairs_validation.md
- **Transition:** Case 1.

## Slide 30 — Case 1 · INNER vs LEFT JOIN: policies without claims vanish

- **Section:** F. REVIEW — Executes ≠ correct · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Case 1: recognise INNER vs LEFT JOIN by computing a tiny sample by hand.
- **Key content:** Business question → wrong SQL (runs without error) → wrong result → correct SQL → correct result, on an ILLUSTRATIVE sample table (not project data, not a kunci answer). Amber box links to the measured project counterpart: pair 01 (−24.38%).
- **Visual concept:** Left: question + ILLUSTRATIVE sample tables + project box; right: red wrong SQL/result, green correct SQL/result.
- **Citation:** Illustrative sample data (not project data); project counterpart: 15_Execution_Evidence/05_sql/sql_pairs_validation.md, pair 01
- **Transition:** Next case.

## Slide 31 — Case 2 · Many-to-many fan-out: joining two facts multiplies rows

- **Section:** F. REVIEW — Executes ≠ correct · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Case 2: recognise many-to-many fan-out by computing a tiny sample by hand.
- **Key content:** Business question → wrong SQL (runs without error) → wrong result → correct SQL → correct result, on an ILLUSTRATIVE sample table (not project data, not a kunci answer). Amber box links to the measured project counterpart: pair 02 (+552.79%).
- **Visual concept:** Left: question + ILLUSTRATIVE sample tables + project box; right: red wrong SQL/result, green correct SQL/result.
- **Citation:** Illustrative sample data (not project data); project counterpart: 15_Execution_Evidence/05_sql/sql_pairs_validation.md, pair 02
- **Transition:** Next case.

## Slide 32 — Case 3 · Duplicates: DISTINCT on a measure is not de-duplication

- **Section:** F. REVIEW — Executes ≠ correct · **Status:** OPTIONAL_REFERENCE · **Estimated duration:** 0,5 min
- **Learning objective:** Case 3: recognise duplicates / DISTINCT on a measure by computing a tiny sample by hand.
- **Key content:** Business question → wrong SQL (runs without error) → wrong result → correct SQL → correct result, on an ILLUSTRATIVE sample table (not project data, not a kunci answer). Amber box links to the measured project counterpart: pair 06 (−7.76%).
- **Visual concept:** Left: question + ILLUSTRATIVE sample tables + project box; right: red wrong SQL/result, green correct SQL/result.
- **Citation:** Illustrative sample data (not project data); project counterpart: 15_Execution_Evidence/05_sql/sql_pairs_validation.md, pair 06
- **Transition:** Next case.

## Slide 33 — Case 4 · Average of averages: group size is ignored

- **Section:** F. REVIEW — Executes ≠ correct · **Status:** OPTIONAL_REFERENCE · **Estimated duration:** 0,5 min
- **Learning objective:** Case 4: recognise average of averages by computing a tiny sample by hand.
- **Key content:** Business question → wrong SQL (runs without error) → wrong result → correct SQL → correct result, on an ILLUSTRATIVE sample table (not project data, not a kunci answer). Amber box links to the measured project counterpart: pair 04 (+192.15%).
- **Visual concept:** Left: question + ILLUSTRATIVE sample tables + project box; right: red wrong SQL/result, green correct SQL/result.
- **Citation:** Illustrative sample data (not project data); project counterpart: 15_Execution_Evidence/05_sql/sql_pairs_validation.md, pair 04
- **Transition:** Next case.

## Slide 34 — Case 5 · NULL handling: aggregates silently skip NULLs

- **Section:** F. REVIEW — Executes ≠ correct · **Status:** OPTIONAL_REFERENCE · **Estimated duration:** 0,5 min
- **Learning objective:** Case 5: recognise NULL handling by computing a tiny sample by hand.
- **Key content:** Business question → wrong SQL (runs without error) → wrong result → correct SQL → correct result, on an ILLUSTRATIVE sample table (not project data, not a kunci answer). Amber box links to the measured project counterpart: pair 03 (−2.73%).
- **Visual concept:** Left: question + ILLUSTRATIVE sample tables + project box; right: red wrong SQL/result, green correct SQL/result.
- **Citation:** Illustrative sample data (not project data); project counterpart: 15_Execution_Evidence/05_sql/sql_pairs_validation.md, pair 03; Prompt 01 definition sum(COALESCE(settled_amount, 0))
- **Transition:** Next case.

## Slide 35 — Case 6 · Date filter: BETWEEN on a timestamp drops the last day

- **Section:** F. REVIEW — Executes ≠ correct · **Status:** CORE · **Estimated duration:** 1 min
- **Learning objective:** Case 6: recognise BETWEEN on a timestamp by computing a tiny sample by hand.
- **Key content:** Business question → wrong SQL (runs without error) → wrong result → correct SQL → correct result, on an ILLUSTRATIVE sample table (not project data, not a kunci answer). Amber box links to the measured project counterpart: pair 05 (−7.75%).
- **Visual concept:** Left: question + ILLUSTRATIVE sample tables + project box; right: red wrong SQL/result, green correct SQL/result.
- **Citation:** Illustrative sample data (not project data); project counterpart: 15_Execution_Evidence/05_sql/sql_pairs_validation.md, pair 05; WORKED_EXAMPLES.md Example D (wrong date column)
- **Transition:** Next case.

## Slide 36 — Case 7 · Sensitive data: a correct total can still leak identities

- **Section:** F. REVIEW — Executes ≠ correct · **Status:** CORE · **Estimated duration:** 1 min
- **Learning objective:** Case 7: recognise sensitive data exposure by computing a tiny sample by hand.
- **Key content:** Business question → wrong SQL (runs without error) → wrong result → correct SQL → correct result, on an ILLUSTRATIVE sample table (not project data, not a kunci answer). Amber box links to the measured project counterpart: pair 07 (DENIED).
- **Visual concept:** Left: question + ILLUSTRATIVE sample tables + project box; right: red wrong SQL/result, green correct SQL/result.
- **Citation:** Illustrative sample data (not project data); project counterpart: 15_Execution_Evidence/05_sql/sql_pairs_validation.md, pair 07; 03_Database_Setup/sql/07_roles_and_grants.sql (column-level GRANT)
- **Transition:** The seven patterns measured on the warehouse.

## Slide 37 — The seven patterns, measured on the project warehouse

- **Section:** F. REVIEW — Validate SQL · **Status:** CORE · **Estimated duration:** 1 min · **Tags:** ACTUAL EVIDENCE
- **Learning objective:** Show the seven executed wrong-vs-correct pairs and their measured error.
- **Key content:** 01 INNER instead of LEFT: −24.38% · 02 fact-to-fact fan-out: +552.79% · 03 NULL in predicate: −2.73% · 04 average of averages: +192.15% · 05 BETWEEN + time zone on TIMESTAMPTZ: −7.75% · 06 DISTINCT on measures: −7.76% · 07 sensitive columns: DENIED by column privileges. All 7 PASS (correct = independent reference).
- **Visual concept:** Error bars per mistake (diverging, % error) + mistake/fix captions.
- **Citation:** Project: 15_Execution_Evidence/05_sql/sql_pairs_validation.md; sql/wrong_vs_correct/pairs.yaml
- **Transition:** How to prove correctness independently.

## Slide 38 — Prove correctness before you optimize

- **Section:** F. REVIEW — Validate SQL · **Status:** CORE · **Estimated duration:** 0,5 min
- **Learning objective:** Introduce independent validation techniques and the project's automated tests.
- **Key content:** Record-count reconciliation · unique-key checks · join-cardinality checks · aggregate reconciliation (grand total = fact total) · expected output schema · known-answer tests · business-rule checks · regression tests. Project: reference_sql per pair; cek.py compares required columns + grand totals with one reference query (not per group); pytest test_sql_correctness (16) + test_sql_secure_metadata (7) = 23 passed. AI can draft these checks; humans approve them.
- **Visual concept:** Validation toolbox grid + evidence card + 'Correctness before performance' banner.
- **Citation:** Project: 14_Testing/tests/test_sql_*.py; 15_Execution_Evidence/05_sql/pytest_sql.log
- **Transition:** How cek.py M2 turns this into PASS or FAIL.

## Slide 39 — How cek.py M2 turns your SQL into PASS or FAIL

- **Section:** F. REVIEW — Validate SQL · **Status:** CORE · **Estimated duration:** 1 min · **Tags:** TERMINAL / CLI
- **Learning objective:** Explain the cek.py M2 PASS/FAIL flow honestly.
- **Key content:** AI SQL and reference SQL both run as msig_analyst; ① ran without error, ② required columns product_line / claim_count / total_claimed, ③ sum(claim_count) and sum(total_claimed) equal the reference (rel. tolerance 1e-6). FAIL branches with hints.
- **Visual concept:** Decision flow with three diamonds.
- **Citation:** Project: 17_Praktikum/cek.py — cek_m2() (lines 242–277), jalankan_readonly(), qdf(), dekat()
- **Transition:** The code behind it.

## Slide 40 — Reading cek_m2(): the M2.2 comparison in code

- **Section:** F. REVIEW — Validate SQL · **Status:** CORE · **Estimated duration:** 1 min · **Tags:** VS CODE
- **Learning objective:** Read cek_m2() M2.2 code.
- **Key content:** Condensed excerpt of cek_m2() lines 258–277: reference query (count + sum over fact_claim, submission_date_key 2026), kolom(), dekat(); input/compares/output cards.
- **Visual concept:** Code panel + three cards.
- **Citation:** Project: 17_Praktikum/cek.py — cek_m2() lines 258–277 (condensed, wrapped); kolom(), dekat()
- **Transition:** Actual output.

## Slide 41 — cek.py M2 in action: actual output before the exercises

- **Section:** F. REVIEW — Validate SQL · **Status:** CORE · **Estimated duration:** 1 min · **Tags:** ACTUAL EVIDENCE, TERMINAL / CLI
- **Learning objective:** Show actual cek.py M2 output before the exercises.
- **Key content:** Run 2026-12-13 on untouched latihan files: 3 lulus, 5 gagal (M2.2 columns ['?column?']; fan-out 14,006,451,720,084 vs 2,207,552,930,015; null 14,871 vs 16,207; tanggal 1,064 vs 1,126; M2.4 same result ✅, index ❌). 8 lines because the M2.2 total check is skipped. Target 9 lulus.
- **Visual concept:** Terminal panel + legend cards.
- **Citation:** Execution: python 17_Praktikum/cek.py M2 (read-only), 2026-12-13, untouched latihan/ files; 17_Praktikum/M2_AI_Assisted_SQL/LAB.md (expected outputs)
- **Transition:** What it proves and what it does not.

## Slide 42 — What cek.py M2 proves — and what it cannot

- **Section:** F. REVIEW — Validate SQL · **Status:** CORE · **Estimated duration:** 1,5 min · **Tags:** ACTUAL EVIDENCE
- **Learning objective:** State the limitation: cek.py M2 is necessary, not sufficient.
- **Key content:** Checked vs NOT checked table; counter-example (ILLUSTRATIVE) GROUP BY product_code aliased as product_line → 12 rows, grand totals 7,176 / 1,040,874,385,005 PASS → cek.py LULUS, enhanced cardinality 12 vs 6 FAIL (read-only run 2026-12-13).
- **Visual concept:** Two-column table + counter-example + banner.
- **Citation:** Project: 17_Praktikum/cek.py — cek_m2(); WORKED_EXAMPLES.md D.6; read-only re-run with 12_Application/learning/sqlcheck.py m22_basic / m22_enhanced (2026-12-13)
- **Transition:** Streamlit per-group enhancement.

## Slide 43 — Streamlit M2 AI-SQL Validation: per-group checks on top

- **Section:** F. REVIEW — Validate SQL · **Status:** CORE · **Estimated duration:** 1 min · **Tags:** ACTUAL EVIDENCE, STREAMLIT UI
- **Learning objective:** Show the Streamlit M2 AI-SQL Validation page as the per-group enhancement.
- **Key content:** Path http://127.0.0.1:8501 → E. Workshop M1–M8 → M2 AI-SQL Validation; tabs ①②③; sqlcheck.py checks table for the two ILLUSTRATIVE SQL variants; controls (msig_analyst, READ ONLY, 15 s, 200 rows, ROLLBACK, guard). Official status stays cek.py M2; expected per-group query only in Trainer Mode.
- **Visual concept:** Path bar, tab cards, check table, side note.
- **Citation:** Project: 12_Application/views/18_m2_sql_validation.py; 12_Application/learning/sqlcheck.py — run_readonly(), m22_basic(), m22_enhanced(); app.py section E
- **Transition:** Knowledge check 2.

## Slide 44 — Knowledge check: executes ≠ correct

- **Section:** F. REVIEW — Validate SQL · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Check understanding of executes ≠ correct.
- **Key content:** Five questions (two independent checks; Case 1 INNER; DISTINCT vs fan-out; a wrong SQL that passes cek.py; reference query vs stored SQL text). Answers only in Trainer Guide §9.
- **Visual concept:** Five question rows.
- **Citation:** —
- **Transition:** Optimization.

## Slide 45 — How a database executes SQL

- **Section:** G. OPTIMIZE — Improve With Evidence · **Status:** CORE · **Estimated duration:** 0,5 min
- **Learning objective:** Explain parser, planner/optimizer, plan, executor and the role of statistics.
- **Key content:** SQL → parser → planner/optimizer (uses statistics: row counts, value distribution; considers indexes, join strategies, sort/aggregate methods) → execution plan → executor → result. Optimization goals: time, CPU, memory, I/O, data scanned, network transfer, cloud cost — while preserving the result.
- **Visual concept:** Pipeline diagram with statistics feeding the planner; goals chips.
- **Citation:** PostgreSQL docs — Statistics Used by the Planner; Oracle SQL Tuning Guide ch. 6
- **Transition:** The plan is where we see the planner's choice.

## Slide 46 — Reading a real execution plan

- **Section:** G. OPTIMIZE — Improve With Evidence · **Status:** CORE · **Estimated duration:** 1,5 min · **Tags:** ACTUAL EVIDENCE
- **Learning objective:** Annotate the project's B2 plans and explain EXPLAIN vs EXPLAIN ANALYZE.
- **Key content:** B2 baseline (to_char(submission_date) BETWEEN …): Parallel Seq Scan on claims, 2 workers, 57,167 rows removed by filter per process, est. 360 vs actual 359 rows per loop; execution 24.08 ms. B2 optimized (submission_date >= … AND < …): Index Scan ix_bench_claims_subdate, est. 866 vs actual 1,076 rows; execution 0.088 ms. EXPLAIN = estimated plan, does not run; EXPLAIN ANALYZE = runs the statement and reports actual rows/time — use a transaction + ROLLBACK for writes; use the synthetic benchmark DB.
- **Visual concept:** Two plan trees side by side with callouts on node type, rows removed, estimated vs actual, time.
- **Citation:** PostgreSQL docs — Using EXPLAIN; Project: 15_Execution_Evidence/05_sql/plans/B2_non_sargable_*.json
- **Transition:** What usually makes a plan expensive?

## Slide 47 — Bottlenecks and how an index helps

- **Section:** G. OPTIMIZE — Improve With Evidence · **Status:** CORE · **Estimated duration:** 1 min
- **Learning objective:** Explain common bottlenecks and index fundamentals with project evidence.
- **Key content:** Bottlenecks: unnecessary rows/columns, large intermediate joins, missing/unsuitable index, poor selectivity, non-sargable predicates, excessive sorting, repeated computation, stale statistics, no partition pruning. Index: B-tree lookup vs full scan (B1: Seq Scan removing 57,501 rows per process, 5.09 ms → Bitmap Index Scan on ix_bench_claims_policy, 0.025 ms). Selectivity, composite index column order (leftmost first), storage and write overhead, maintenance — do not index every column.
- **Visual concept:** Without-index vs with-index illustration + bottleneck table (what / why / identify / remedy).
- **Citation:** PostgreSQL docs — Indexes: Introduction; Multicolumn Indexes; Project: plans/B1_indexing_*.json
- **Transition:** Measured before-and-after results for all cases.

## Slide 48 — Measured before-and-after results

- **Section:** G. OPTIMIZE — Improve With Evidence · **Status:** CORE · **Estimated duration:** 1 min · **Tags:** ACTUAL EVIDENCE
- **Learning objective:** Present the six benchmark cases with equivalence and honest 'no gain'.
- **Key content:** Synthetic v1/large benchmark DB (claims 172,576; payments 227,835). Median of 5 warm runs. B1 index 6.40 → 0.19 ms (33.68×); B2 sargable 23.32 → 0.17 ms (137.18×); B3 remove joins/SELECT * 21.45 → 20.89 ms (1.03×, no measurable gain); B3b fewer columns to client 376.02 → 41.21 ms (9.12×); B4 correlated subquery → window 272.67 → 93.17 ms (2.93×); B5 pre-aggregation 31.63 → 0.16 ms (197.69×, + 32.4 ms one-off build). All logically_equivalent = true.
- **Visual concept:** Native bar chart of speed-up (log scale) + table of medians; B3 highlighted amber.
- **Citation:** Project: 15_Execution_Evidence/05_sql/benchmark_results.md / .json; step06c_benchmark_sql.py
- **Transition:** How can AI help interpret plans, and how do we benchmark properly?

## Slide 49 — AI-assisted plan analysis and evidence-based benchmarking

- **Section:** G. OPTIMIZE — Improve With Evidence · **Status:** CORE · **Estimated duration:** 1 min
- **Learning objective:** Show how to ask AI about a plan safely and the benchmarking loop.
- **Key content:** Prompt asks AI to: explain the plan, find bottlenecks, compare estimated vs actual rows, spot inefficient joins, suggest query patterns and indexes, explain trade-offs, propose validation and benchmark steps. Security review first: plans can contain schema names and filter values. Loop: baseline → capture plan → measure → hypothesis → implement → re-execute → verify equivalence → compare. Factors: data volume, statistics, cache, parameters, infrastructure, concurrency, repetitions.
- **Visual concept:** Prompt checklist card + circular benchmarking loop + factors chips.
- **Citation:** PostgreSQL docs — Using EXPLAIN; Project: step06c_benchmark_sql.py (warm-up + N runs, result hash)
- **Transition:** Turn the evidence into reusable patterns.

## Slide 50 — Optimized SQL Patterns (M2 output)

- **Section:** G. OPTIMIZE — Improve With Evidence · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Deliver the official expected output as a reusable pattern catalogue.
- **Key content:** 1 Grain-aware joins: aggregate each fact, then join (pair 02) · 2 Sargable range filters, half-open + explicit time zone (B2, pair 05) · 3 Index for selective lookups (B1) · 4 Select only needed columns (B3b; B3 shows planner may already prune) · 5 Window function instead of correlated subquery (B4) · 6 Pre-aggregated summary for repeated reads (B5, with freshness trade-off) · 7 NULL-safe logic: IS DISTINCT FROM, COALESCE, NULLIF (pair 03) · 8 Weighted aggregates at base grain (pair 04) · 9 DISTINCT only on business keys (pair 06) · 10 Privacy-safe projection via masked views (pair 07).
- **Visual concept:** Ten-pattern grid with evidence badges (measured / validated / reference).
- **Citation:** Project: benchmark_results.md; sql_pairs_validation.md; see M2_Optimized_SQL_Patterns.md
- **Transition:** Patterns depend on the platform: PostgreSQL, Oracle, BigQuery.

## Slide 51 — Same question, three dialects

- **Section:** H. PostgreSQL, Oracle, BigQuery · **Status:** CORE · **Estimated duration:** 1 min
- **Learning objective:** Compare syntax for one business query and common differences.
- **Key content:** Same intent across dialects (null_handling example): PostgreSQL count(*) FILTER + COALESCE + NULLIF; Oracle COUNT(CASE …) + NVL (and '' is NULL); BigQuery COUNTIF + IFNULL + SAFE_DIVIDE. Differences: dates (date_trunc / TRUNC(d,'MM') / DATE_TRUNC(d, MONTH)), pagination (LIMIT/OFFSET, OFFSET … FETCH, LIMIT bills full scan), naming (lower / UPPER / backticks project.dataset.table), conversion (CAST/:: , TO_NUMBER, SAFE_CAST). PostgreSQL executed (9/9 PASS); Oracle and BigQuery reference only, not executed.
- **Visual concept:** Three code columns for the same query + difference table; EXECUTED vs REFERENCE ONLY badges.
- **Citation:** Project: 05_AI_Assisted_SQL/dialects/*; dialect_examples_postgresql.json; Oracle SQL Language Reference — Nulls
- **Transition:** Optimization strategy differs too.

## Slide 52 — Why optimization advice differs by platform

- **Section:** H. PostgreSQL, Oracle, BigQuery · **Status:** OPTIONAL_REFERENCE · **Estimated duration:** 0,5 min
- **Learning objective:** Contrast row-store RDBMS tuning with BigQuery's scan-based cost model.
- **Key content:** PostgreSQL/Oracle: relational engines, indexes, execution plans (EXPLAIN / EXPLAIN PLAN + DBMS_XPLAN), partitioning; OLTP and analytical workloads. BigQuery: columnar storage, distributed execution, partitioning and clustering prune blocks; cost tied to data processed; avoid SELECT *; LIMIT does not reduce data read. An index-centric tip may not apply to BigQuery.
- **Visual concept:** Two-column comparison with 'what helps' lists.
- **Citation:** Oracle SQL Tuning Guide — Explaining and Displaying Execution Plans; BigQuery docs — Optimize query computation; Clustered tables
- **Transition:** Bring everything together in one workflow.

## Slide 53 — The complete AI-assisted SQL engineering workflow

- **Section:** I. Integrated Case Study · **Status:** CORE · **Estimated duration:** 0,5 min
- **Learning objective:** Consolidate with UNDERSTAND → PROTECT → WRITE → REVIEW → VALIDATE → OPTIMIZE → DELIVER on the claims case.
- **Key content:** Understand (Prompt 01 spec, star schema, grain) → Protect (step06 approved metadata, step07b profile, ai_workspace) → Write (structured prompt, AI draft) → Review (checklist, 7 pitfalls) → Validate (msig_analyst read-only, reference query, cek.py) → Optimize (EXPLAIN ANALYZE, hypothesis, benchmark) → Deliver (validated SQL, mart/ELT, pattern). Actor legend: human, AI-assisted, database-executed, deterministic validation, security control.
- **Visual concept:** Seven-stage horizontal workflow with actor badges and project artefacts under each stage.
- **Citation:** Project: 05_AI_Assisted_SQL (all), 17_Praktikum/M2_AI_Assisted_SQL
- **Transition:** Demo 1–3, then the lab.

## Slide 54 — Demo 1 — Safe metadata extraction (step06)

- **Section:** J. Practical Bridge · **Status:** CORE · **Estimated duration:** 4 min
- **Learning objective:** Demo 1: safe metadata extraction.
- **Key content:** 7 steps (VS Code / Terminal): open step06, review extract()/sanitize()/leak_check(), run, inspect JSON (PASS, DENIED×2, 24/299/28, CLEAN), cek.py M2 metadata lines, open database_schema.md, go to buat_prompt.py.
- **Visual concept:** Demo template: objective, prerequisite, 7 step rows with tool chips.
- **Citation:** Project: 17_Praktikum/M2_AI_Assisted_SQL/LAB.md (M2.1); step06_extract_metadata.py; cek.py cek_m2()
- **Transition:** Demo 2.

## Slide 55 — Demo 2 — From prompt to verified AI SQL (Lab M2.2)

- **Section:** J. Practical Bridge · **Status:** CORE · **Estimated duration:** 8 min
- **Learning objective:** Demo 2: prompt → AI SQL → restricted run → cek.py.
- **Key content:** buat_prompt.py → paste into AI → m2_sql_dari_ai.sql → jalankan_sql.py --tampil → cek.py M2 → still read the SQL → Streamlit.
- **Visual concept:** Demo template.
- **Citation:** Project: 17_Praktikum/M2_AI_Assisted_SQL/LAB.md (M2.2); buat_prompt.py; jalankan_sql.py; cek.py
- **Transition:** Demo 3.

## Slide 56 — Demo 3 — Streamlit M2 AI-SQL Validation (per-group check)

- **Section:** J. Practical Bridge · **Status:** CORE · **Estimated duration:** 3 min
- **Learning objective:** Demo 3: Streamlit per-group check.
- **Key content:** Open M2 AI-SQL Validation, tab ① flow, button ▶ Jalankan SQL AI + referensi (read-only), steps 9–13, tab ③ ▶ Jalankan enhanced validation pada SQL M2.2 (read-only), interpret grand-total PASS vs per-group FAIL, official status cek.py M2.
- **Visual concept:** Demo template.
- **Citation:** Project: 12_Application/views/18_m2_sql_validation.py; learning/sqlcheck.py; Makefile target app
- **Transition:** Hands-on map.

## Slide 57 — M2 hands-on: what you will run and verify

- **Section:** J. Practical Bridge · **Status:** CORE · **Estimated duration:** 5 min · **Tags:** STREAMLIT UI, VS CODE, TERMINAL / CLI
- **Learning objective:** Bridge to the existing M2 lab within the 20-minute slot.
- **Key content:** M2.1 step06_extract_metadata.py (observe DENIED row access, leak check CLEAN) · M2.2 buat_prompt.py → paste to any AI assistant → paste SQL into latihan/m2_sql_dari_ai.sql → cek.py M2 (columns + grand total = reference) · M2.3 observe 7 pairs (step06b_validate_sql_pairs.py) and fix wrong SQL (fan-out, NULL, date) · M2.4 optimize non-sargable filter (same result + index) · Target: cek.py M2 → 9 passed, 0 failed. In class (20 min): trainer Demos 1–3, participants M2.2 + one M2.3 fix; M2.4 as trainer demo or follow-up. No kunci content on the slide.
- **Visual concept:** Step rail with commands and 'observe' notes; time split card.
- **Citation:** Project: 17_Praktikum/M2_AI_Assisted_SQL/LAB.md; buat_prompt.py; latihan/*.sql; 17_Praktikum/cek.py
- **Transition:** Summary and knowledge check.

## Slide 58 — Summary, knowledge check and bridge to M3

- **Section:** K. Summary · **Status:** CORE · **Estimated duration:** 2,5 min
- **Learning objective:** Summarize WRITE/REVIEW/OPTIMIZE and the four principles; check understanding; transition to M3.
- **Key content:** WRITE: understand requirements and context first. REVIEW: correctness, logic, relationships, security. OPTIMIZE: measure with plans and benchmarks. Principles: Correct · Efficient · Secure · Reliable. Knowledge check (5): why AI needs metadata; does read-only remove privacy risk; why valid SQL can be wrong; how a one-to-many join inflates claims; what to verify before claiming 'optimized'. Output: Optimized SQL Patterns. Next: M3 — Data Quality & Anomaly Detection.
- **Visual concept:** Three capability columns + five question cards + M3 bridge banner.
- **Citation:** —
- **Transition:** M3: can we trust the data itself?

## Slide 59 — References

- **Section:** References · **Status:** OPTIONAL_REFERENCE · **Estimated duration:** 0 min
- **Learning objective:** Verified sources.
- **Key content:** Official docs, research, project evidence.
- **Visual concept:** Two-column list.
- **Citation:** See M2_Reference_Register.md
- **Transition:** —
