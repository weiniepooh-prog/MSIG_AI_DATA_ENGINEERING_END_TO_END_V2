# M2 — AI-Assisted SQL Engineering · Slide Storyboard

Deck: `M2_AI_Assisted_SQL_Engineering_MSIG.pptx` · **40 slides** · 16:9 · planned delivery 75 minutes (incl. Demos 1–3 and the hands-on slot).
Indonesian version: `M2_AI_Assisted_SQL_Engineering_MSIG_ID.pptx` — identical layout, slide order and numbering (slide text translated, speaker notes unchanged), so every slide number below is valid for both decks.
Build: `python3 18_M2_Presentation/build/build_M2.py` (keeps the baseline cover from `build/baseline/`, builds slides 2–40, writes both decks; ID text from `build/id_translations.json`; speaker notes from `build/notes_v59.json`).
Condensation (2026-12-13, user request): the 59-slide v59 deck was condensed to 40 slides with larger typography (titles 30 pt one line, body 20 pt / min 18, tables and code ≥ 16 pt, ≤ 6 bullets). Content cut from slides was moved to the speaker notes (each merged slide's notes keep the full v59 notes under `[v59 title]` headers), to this storyboard ("Detail moved to notes") and to the Trainer Guide. The three v59 knowledge checks (slides 22, 44, 58) were replaced by one knowledge check (slide 29).
Storyline: Business Requirement → Understand the Database → Prepare Secure AI Context (metadata pipeline, restricted execution) → Generate SQL (WRITE) → Review SQL (REVIEW: executes ≠ correct, 7 cases, cek.py M2 and its limits, Streamlit per-group check) → Analyze Performance → Optimize SQL (OPTIMIZE) → Deliver Trusted Data.

Status legend: **CORE** = must teach · **OPTIONAL_REFERENCE** = skip if behind schedule (slides 19, 20, 21, 40; saves 1,5 minutes). Demos 1–3 (35–37) and the hands-on map (38) form the practical slot.
Evidence tags on slides: ACTUAL EVIDENCE (from 15_Execution_Evidence or a read-only run on 2026-12-13) · ILLUSTRATIVE EXAMPLE (sample tables / SQL written for teaching, not project data and not kunci answers). Knowledge-check answers are NOT in the deck or notes — only in `M2_Trainer_Teaching_Guide.md` §9.

| # | Title | Section | Status | Min |
|---|---|---|---|---|
| 1 | M2 — AI-Assisted SQL Engineering (cover) | Introduction | CORE | 0,5 |
| 2 | M2 objectives: WRITE, REVIEW and OPTIMIZE SQL with AI | Introduction | CORE | 1,5 |
| 3 | SQL in every pipeline stage: the claims mart case | A. Business Context | CORE | 1,5 |
| 4 | AI drafts the SQL; the engineer stays accountable | C. Generative AI For SQL | CORE | 1,5 |
| 5 | From business question to SQL specification | B. SQL Engineering Fundamentals | CORE | 1,5 |
| 6 | Keys, cardinality and grain decide the number | B. SQL Engineering Fundamentals | CORE | 2 |
| 7 | Context, not access: where the AI sits | C. Generative AI For SQL | CORE | 2 |
| 8 | Metadata is structure; actual data is records | D. Secure Database Understanding | CORE | 1,5 |
| 9 | The metadata pipeline: catalog to AI prompt | D. Secure Database Understanding | CORE | 2 |
| 10 | Inspector: the database itself refuses row access | D. Secure Database Understanding | CORE | 1,5 |
| 11 | Sanitization: internal copy vs approved copy | D. Secure Database Understanding | CORE | 1,5 |
| 12 | Restricted execution: role, read-only, timeout | D. Secure Database Understanding | CORE | 2 |
| 13 | Anatomy of an engineering prompt | E. WRITE — Generate SQL | CORE | 1,5 |
| 14 | Weak prompt vs structured prompt | E. WRITE — Generate SQL | CORE | 1,5 |
| 15 | Worked example: runs, looks right — and is wrong | E. WRITE — Generate SQL | CORE | 3 |
| 16 | Executes ≠ correct: seven cases, one pattern | F. REVIEW — Executes ≠ correct | CORE | 1 |
| 17 | Case 1 · INNER vs LEFT JOIN: rows vanish | F. REVIEW — Executes ≠ correct | CORE | 1,5 |
| 18 | Case 2 · Fan-out: joining two facts | F. REVIEW — Executes ≠ correct | CORE | 1,5 |
| 19 | Case 3 · Duplicates: DISTINCT on a measure | F. REVIEW — Executes ≠ correct | OPTIONAL_REFERENCE | 0,5 |
| 20 | Case 4 · Average of averages | F. REVIEW — Executes ≠ correct | OPTIONAL_REFERENCE | 0,5 |
| 21 | Case 5 · NULL: aggregates skip NULLs | F. REVIEW — Executes ≠ correct | OPTIONAL_REFERENCE | 0,5 |
| 22 | Case 6 · Date filter: BETWEEN drops a day | F. REVIEW — Executes ≠ correct | CORE | 1,5 |
| 23 | Case 7 · Sensitive data: the total leaks names | F. REVIEW — Executes ≠ correct | CORE | 1,5 |
| 24 | Seven patterns, measured on the project warehouse | F. REVIEW — Validate SQL | CORE | 1,5 |
| 25 | How cek.py M2 decides PASS or FAIL | F. REVIEW — Validate SQL | CORE | 1,5 |
| 26 | cek.py M2 output before the exercises | F. REVIEW — Validate SQL | CORE | 1 |
| 27 | What cek.py M2 proves — and what it cannot | F. REVIEW — Validate SQL | CORE | 2,5 |
| 28 | Streamlit M2 AI-SQL Validation: per-group checks | F. REVIEW — Validate SQL | CORE | 1,5 |
| 29 | Knowledge check: secure, correct, optimized | F. REVIEW — Validate SQL | CORE | 3 |
| 30 | Reading a real execution plan (B2) | G. OPTIMIZE — Improve With Evidence | CORE | 2 |
| 31 | Measured before-and-after results | G. OPTIMIZE — Improve With Evidence | CORE | 2 |
| 32 | AI-assisted plan analysis: hypothesis, then proof | G. OPTIMIZE — Improve With Evidence | CORE | 1 |
| 33 | Optimized SQL Patterns (M2 output) | G. OPTIMIZE — Improve With Evidence | CORE | 1,5 |
| 34 | One question, three dialects: test on the target | H. PostgreSQL, Oracle, BigQuery | CORE | 1 |
| 35 | Demo 1 — Safe metadata extraction (step06) | J. Practical Bridge | CORE | 4 |
| 36 | Demo 2 — From prompt to verified AI SQL (M2.2) | J. Practical Bridge | CORE | 8 |
| 37 | Demo 3 — Streamlit per-group validation | J. Practical Bridge | CORE | 3 |
| 38 | M2 hands-on: what you will run and verify | J. Practical Bridge | CORE | 5 |
| 39 | Key takeaways and next: M3 Data Quality | K. Summary | CORE | 3 |
| 40 | References | References | OPTIONAL_REFERENCE | 0 |

## Slide mapping v59 → final (40)

| Final | v59 source slide(s) |
|---|---|
| 1 | 1 |
| 2 | 2 |
| 3 | 3, 4 |
| 4 | 5, 10, 12 |
| 5 | 7 |
| 6 | 8, 9 |
| 7 | 11, 19 |
| 8 | 13, 18 |
| 9 | 14 |
| 10 | 15 |
| 11 | 16, 17 |
| 12 | 20, 21 |
| 13 | 23, 24, 27 |
| 14 | 25 |
| 15 | 26 |
| 16 | 28, 29 |
| 17 | 30 |
| 18 | 31 |
| 19 | 32 |
| 20 | 33 |
| 21 | 34 |
| 22 | 35 |
| 23 | 36 |
| 24 | 37, 38 |
| 25 | 39, 40 |
| 26 | 41 |
| 27 | 42 |
| 28 | 43 |
| 29 | 22, 44, 58 |
| 30 | 6, 45, 46 |
| 31 | 47, 48 |
| 32 | 49 |
| 33 | 50 |
| 34 | 51, 52 |
| 35 | 54 |
| 36 | 55 |
| 37 | 56 |
| 38 | 57 |
| 39 | 53, 58 |
| 40 | 59 |

---

## Slide 1 — M2 — AI-Assisted SQL Engineering (cover)

- **Section:** Introduction · **Status:** CORE · **Estimated duration:** 0,5 min
- **Learning objective:** Membuka M2 dan membingkai pertanyaan sentral.
- **On-slide content:** Title, Day 1 · M2 · 75 minutes, SYNTHETIC-data disclaimer.
- **From v59 slide:** 1 (M2 — AI-Assisted SQL Engineering)
- **Citation:** —
- **Transition:** Dari judul ke tujuan dan posisi modul.

## Slide 2 — M2 objectives: WRITE, REVIEW and OPTIMIZE SQL with AI

- **Section:** Introduction · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Peserta tahu arah modul, empat prinsip, output resmi, dan posisi M2 di hari pertama.
- **On-slide content:** How can Data Engineers use AI to write SQL faster — without losing correctness, performance, security or privacy? · WRITE · Generate SQL from requirements and approved metadata · REVIEW · Prove the result: joins, grain, NULL, dates, privacy · OPTIMIZE · Read plans, measure, keep the same result · Correct · Efficient · Secure · Reliable · Output: Optimized SQL Patterns · Day 1 · 10.45–12.00 · after M1 (pipeline), before M3 (data quality) · 55 min concepts + 20 min hands-on
- **From v59 slide:** 2 (What we will learn in 75 minutes)
- **Citation:** Official M2 syllabus (MSIG × MAXY); 17_Praktikum/M2_AI_Assisted_SQL/LAB.md
- **Transition:** Mulai dari masalah bisnis: di mana SQL berada dalam pipeline?

## Slide 3 — SQL in every pipeline stage: the claims mart case

- **Section:** A. Business Context · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Menunjukkan SQL sebagai alat inti di setiap tahap pipeline dan memperkenalkan kasus bisnis Claims Analysis Data Mart.
- **On-slide content:** Business case: claims data mart · •  Claims by product & region / •  Settlement trends / •  Premium reconciliation, policy status / •  Privacy-safe customer view / •  Build mart_claims_monthly · An error early in the pipeline flows into every report downstream.
- **Merged from v59 slides:** 3 (SQL is everywhere in the data pipeline), 4 (Our business case: a claims analysis data mart)
  - *Detail moved to notes (v59 slide 3):* Source → Ingestion → Staging → Transformation → Data Quality → Warehouse → Data Mart → Analytics, with SQL activities under each stage: extraction, cleansing, integration, validation, reconciliation, warehouse/mart build, feature engineering. Project examples: incremental extract query, refresh_data_marts.sql, reconciliation.
  - *Detail moved to notes (v59 slide 4):* Six real prompts in the project: claims by product & region (approval rate), settlement trends, premium reconciliation (due vs collected), policy status, privacy-safe customer aggregation, data-mart construction. Star schema: fact_claim, fact_premium_payment, fact_premium_schedule + dim_date, dim_product, dim_customer, dim_policy, dim_agent.
- **Citation:** Project: 01_Architecture/architecture_overview.md; 04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql; 05_AI_Assisted_SQL/prompts/01–06
- **Transition:** Bagaimana SQL biasanya dikembangkan, dan di mana AI membantu?

## Slide 4 — AI drafts the SQL; the engineer stays accountable

- **Section:** C. Generative AI For SQL · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Peserta memahami cara LLM menghasilkan usulan SQL, di mana AI membantu, dan kesalahan khasnya.
- **On-slide content:** Question + business definitions · LLM: probabilistic, limited context · SQL draft + explanation · AI can help · •  Draft SQL, tests and docs / •  Explain schemas and plans / •  Give a second-opinion review · Typical AI mistakes · •  Hallucinated tables or columns / •  Wrong JOIN, grain or business rule / •  Sensitive columns in the output · AI knows our schema only from the context we give it.
- **Merged from v59 slides:** 5 (Traditional SQL development, and where AI can help), 10 (How an LLM turns context into a SQL proposal), 12 (Typical AI-generated SQL problems)
  - *Detail moved to notes (v59 slide 5):* Requirement → database investigation → SQL development → testing → review → optimization → documentation. Challenges: complex schemas, missing docs, many relationships, dialects, unclear definitions, wrong joins, duplicates, slow queries, repetitive work. AI helps at each step; the engineer stays accountable.
  - *Detail moved to notes (v59 slide 10):* Inputs: business requirement + database context + dialect + engineering constraints → LLM (learned SQL patterns, probabilistic next-token generation) → SQL proposal + explanation. Uses: generate, explain, review, debug, optimize, tests, docs. The final SQL is deterministic in the pipeline; no AI call at runtime.
  - *Detail moved to notes (v59 slide 12):* Hallucinated tables/columns; wrong dialect; wrong join type; misread business rule; wrong aggregation; invalid assumptions; sensitive columns; ineffective optimization advice. Project mapping: pairs 01–07, B3 'no gain' rewrite, column-level DENY for PII.
- **Citation:** Li et al. (2023) BIRD; Yu et al. (2018) Spider; Reis & Housley (2022); Project: sql/wrong_vs_correct/pairs.yaml
- **Transition:** Sebelum meminta AI, kita butuh spesifikasi yang jelas.

## Slide 5 — From business question to SQL specification

- **Section:** B. SQL Engineering Fundamentals · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Peserta bisa menurunkan spesifikasi SQL (tabel, definisi, join, filter, grain, cek) dari pertanyaan bisnis.
- **On-slide content:** Prompt 01: "For each month of 2026, product line and customer region: claims, claimed, settled and approval rate." · Column names cannot tell AI: · •  which statuses count as approved / •  how to treat a NULL settled amount / •  which date defines the month
- **From v59 slide:** 7 (From business question to SQL specification)
- **Citation:** Project: 05_AI_Assisted_SQL/prompts/01_claims_by_product_region.md
- **Transition:** Join aman atau tidak ditentukan oleh key dan kardinalitas.

## Slide 6 — Keys, cardinality and grain decide the number

- **Section:** B. SQL Engineering Fundamentals · **Status:** CORE · **Estimated duration:** 2 min · **Tags:** ACTUAL EVIDENCE, ILLUSTRATIVE EXAMPLE
- **Learning objective:** Peserta memahami primary/foreign/business key, kardinalitas, dan grain — serta mengapa join yang salah menggandakan angka.
- **On-slide content:** Illustration: 1 claim of 10,000,000 joined to 3 assessments → SUM = 30,000,000 ✗ · Project pair 02: fact-to-fact join → total claimed +552.79 %, no error raised · Syntactically correct SQL does not guarantee a correct business result.
- **Merged from v59 slides:** 8 (Keys and cardinality decide whether a JOIN is safe), 9 (Grain: valid SQL can still return the wrong number)
  - *Detail moved to notes (v59 slide 8):* fact_claim: PK claim_id, business key claim_number (UNIQUE), FKs to 5 dims (N:1). Source feeds: claims → claim_assessments 1:N without enforced FK. policies → claims and policies → payments: each 1:N, so claims × payments via policy = N:M. 28 relationships in approved metadata.
  - *Detail moved to notes (v59 slide 9):* Illustration: one claim IDR 10 million with three assessment rows → join gives three rows → SUM = 30 million. Real project: joining fact_claim and fact_premium_payment on policy_key → total claimed 12,106,381,082,000 vs reference 1,854,570,632,000 (+552.79%), no error raised.
- **Citation:** Kimball & Ross (2013); Project: ai_workspace/approved_metadata/table_relationships.json; 15_Execution_Evidence/05_sql/sql_pairs_validation.md (pair 02)
- **Transition:** AI hanya tahu skema dari konteks — siapa memberi konteks, dan apa yang boleh AI lakukan?

## Slide 7 — Context, not access: where the AI sits

- **Section:** C. Generative AI For SQL · **Status:** CORE · **Estimated duration:** 2 min
- **Learning objective:** Peserta memahami batas akses AI: konteks yang disetujui, bukan akses ke database.
- **On-slide content:** Internal data environment · •  Database, credentials (.env), raw rows / •  Runs SQL as msig_analyst, validates · Controlled AI workspace · •  Approved metadata + prompts only / •  Claude Code drafts SQL → human review · Read-only prevents changes, not disclosure. Local VS Code ≠ local LLM.
- **Merged from v59 slides:** 11 (VS Code, Claude Code, the database and the engineer), 19 (Secure AI-assisted SQL architecture)
  - *Detail moved to notes (v59 slide 11):* VS Code = development environment. Claude Code = AI coding assistant using supplied context and authorized tools. Database = stores data, executes SQL. Data Engineer = requirements, security, validation, approval. Permission ladder: generate SQL → read project files → execute SQL → read results → modify DB objects. In the project AI stops at level 2 (approved files only).
  - *Detail moved to notes (v59 slide 19):* Internal data environment: database, credentials (.env), metadata extraction, internal sampling/profiling, SQL execution (msig_analyst, read-only, PII columns not granted), results. Controlled AI environment (ai_workspace): approved metadata JSON, sanitized profile, prompts, business requirements, generated SQL. Flow: DB → extraction → security review → approved metadata → Claude Code → generated SQL → human review → internal execution → validation. Controls by permission, not only prompt.
- **Citation:** OWASP LLM02:2025; Claude Code docs — Settings, Data usage; Project: ai_workspace/.claude/settings.json, ai_workspace/README.md
- **Transition:** Konteks itu dimulai dari metadata — apa bedanya dengan data?

## Slide 8 — Metadata is structure; actual data is records

- **Section:** D. Secure Database Understanding · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Peserta membedakan metadata (struktur) dari data aktual (record), dan tahu bahwa profil agregat pun disanitasi.
- **On-slide content:** Metadata can be sensitive too: comments and host/DB names are removed before AI use. · Profiling adds aggregated statistics only (rare values suppressed, k = 10).
- **Merged from v59 slides:** 13 (Metadata vs actual data), 18 (Schema discovery, sampling and profiling)
  - *Detail moved to notes (v59 slide 13):* Metadata: table/column names, types, PK, FK, constraints, indexes (e.g., fact_claim.claimed_amount NUMERIC(18,2)). Actual data: names, identity numbers, policy records, claim transactions, medical and financial data. Metadata can be confidential (e.g., a column named national_id reveals what is stored).
  - *Detail moved to notes (v59 slide 18):* claim_status is VARCHAR(20) — metadata does not say valid values. AI-approved profile: SETTLED ≈14,600, REJECTED 1,878, UNDER_ASSESSMENT 321, APPROVED 286, SUBMITTED 107, APPRVD 16, pending 10, suppressed 8 (k = 10). Three activities: schema discovery, controlled sampling (internal only, KEEP / MASK / GENERALIZE / EXCLUDE), profiling (aggregated, rare-value suppression).
- **Citation:** Project: ai_workspace/approved_metadata/database_schema.json; 05_AI_Assisted_SQL/sql_safety.py; data_profile_ai_approved.json
- **Transition:** Bagaimana metadata itu mengalir dari katalog ke prompt?

## Slide 9 — The metadata pipeline: catalog to AI prompt

- **Section:** D. Secure Database Understanding · **Status:** CORE · **Estimated duration:** 2 min · **Tags:** ACTUAL EVIDENCE, TERMINAL / CLI
- **Learning objective:** Peserta melihat seluruh pipeline metadata sebagai Input → Process → Output: siapa menjalankan apa, dan salinan mana yang boleh sampai ke AI.
- **On-slide content:** Live catalog · Inspector · Internal metadata · Sanitization · Approved metadata · Prompt builder · No script calls an AI; the AI never connects to the database.
- **From v59 slide:** 14 (The metadata pipeline: from database catalog to AI prompt)
- **Citation:** Project: 05_AI_Assisted_SQL/step06_extract_metadata.py; 17_Praktikum/M2_AI_Assisted_SQL/buat_prompt.py; 15_Execution_Evidence/05_sql/metadata_extraction_report.json
- **Transition:** Langkah pertama: Inspector — dan bukti bahwa database menolak akses baris.

## Slide 10 — Inspector: the database itself refuses row access

- **Section:** D. Secure Database Understanding · **Status:** CORE · **Estimated duration:** 1,5 min · **Tags:** ACTUAL EVIDENCE, VS CODE
- **Learning objective:** Peserta memahami ekstraksi metadata yang aman dengan SQLAlchemy Inspector di bawah role khusus katalog.
- **On-slide content:** ▶ conn.execute(text(f"SET LOCAL ROLE {ROLE}")) / ▶ access = denied_row_access(conn) / insp = inspect(conn) / insp.get_columns(t, schema=s) / insp.get_pk_constraint(t, schema=s) / insp.get_foreign_keys(t, schema=s) / insp.get_indexes(t, schema=s) / ▶ trans.rollback()  # nothing kept · step06_extract_metadata.py · extract() (simplified) · The database refuses row access — not just the code.
- **From v59 slide:** 15 (Extracting metadata safely with SQLAlchemy Inspector)
- **Citation:** SQLAlchemy 2.0 docs — Reflecting Database Objects; Project: 05_AI_Assisted_SQL/step06_extract_metadata.py — extract(); metadata_extraction_report.json
- **Transition:** Apa yang berubah antara salinan internal dan approved?

## Slide 11 — Sanitization: internal copy vs approved copy

- **Section:** D. Secure Database Understanding · **Status:** CORE · **Estimated duration:** 1,5 min · **Tags:** ACTUAL EVIDENCE, VS CODE
- **Learning objective:** Peserta tahu persis apa yang dibuang sanitize() dan apa isi JSON approved.
- **On-slide content:** Approved JSON gives the AI: columns + types, keys, relationships, grain and usage rules (masked views, no fact-to-fact joins, PostgreSQL 16). · Sanitize the context, not only the output. Re-run step06 when the schema changes.
- **Merged from v59 slides:** 16 (Sanitization: what changes from internal to approved metadata), 17 (Approved metadata as AI context (JSON))
  - *Detail moved to notes (v59 slide 16):* Internal vs approved: comments kept → removed (11); dim_customer full_name, email, phone_number, customer_code → removed (4); sensitive source columns → name only, ai_may_select false; host/DB/DSN → not included; leak_check() post-export CLEAN. Input/output of sanitize().
  - *Detail moved to notes (v59 slide 17):* database_schema.json excerpt for warehouse.fact_claim: object_type, columns (name/type/classification), primary_key, foreign_keys, unique_constraints, indexes, grain. table_relationships.json: from/to/enforced. Usage rules embedded. Refresh by re-running step06 when the schema changes.
- **Citation:** Project: step06_extract_metadata.py — sanitize(), leak_check(); msig_de/security.py — redact_secrets(); ai_workspace/approved_metadata/database_schema.json
- **Transition:** Konteks sudah aman. Bagaimana SQL-nya dijalankan dengan aman?

## Slide 12 — Restricted execution: role, read-only, timeout

- **Section:** D. Secure Database Understanding · **Status:** CORE · **Estimated duration:** 2 min · **Tags:** ACTUAL EVIDENCE, VS CODE
- **Learning objective:** Peserta memahami lapisan eksekusi terbatas (role, READ ONLY, timeout, ROLLBACK, guard) dan batasnya.
- **On-slide content:** ▶ cur.execute("BEGIN ISOLATION LEVEL " / "REPEATABLE READ READ ONLY") / ▶ cur.execute(f"SET LOCAL ROLE {role}") / cur.execute(sql) / rows = cur.fetchall() / … / finally: / ▶     raw.rollback() · cek.py · jalankan_readonly() (excerpt) · Actual (2026-12-13): full_name → permission denied for table · source.claims → permission denied for schema · These layers stop damage and disclosure — they do NOT prove the numbers are right.
- **Merged from v59 slides:** 20 (Restricted execution: role, read-only transaction, timeout), 21 (Reading the code: how cek.py runs your SQL safely)
  - *Detail moved to notes (v59 slide 20):* Five layers: guard (Streamlit sqlcheck only; cek.py has none), READ ONLY transaction, SET LOCAL ROLE msig_analyst, statement_timeout (120 000 ms engine default; 15 000 ms Streamlit), always ROLLBACK. Actual rejections 2026-12-13: full_name → permission denied for table; source.claims → permission denied for schema; DELETE → guard. Message: stops damage and disclosure, not wrong numbers.
  - *Detail moved to notes (v59 slide 21):* Code excerpt (BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY, SET LOCAL ROLE, execute, rollback in finally); input sql + role; output dict {ok, columns, rows} / {ok False, error}; timeout from get_engine(); destination cek_m2().
- **Citation:** Project: 17_Praktikum/cek.py — jalankan_readonly(); 12_Application/learning/sqlcheck.py — guard(), run_readonly(); msig_de/db.py — get_engine(); config.yaml
- **Transition:** Sekarang kita menulis SQL: seperti apa prompt yang baik?

## Slide 13 — Anatomy of an engineering prompt

- **Section:** E. WRITE — Generate SQL · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Peserta mengenali bagian-bagian prompt engineering dan workflow 10 langkah.
- **On-slide content:** Only 1 of 10 workflow steps is 'ask the AI' — the rest is engineering.
- **Merged from v59 slides:** 23 (The SQL generation workflow), 24 (Anatomy of an engineering prompt), 27 (From one query to a reusable transformation)
  - *Detail moved to notes (v59 slide 23):* 1 Define requirement · 2 Understand schema · 3 Identify tables · 4 Define grain · 5 Identify joins and rules · 6 Prepare approved context · 7 Ask AI · 8 Review · 9 Execute in authorized environment · 10 Validate output.
  - *Detail moved to notes (v59 slide 24):* Role · business objective · dialect (PostgreSQL 16) · metadata source (approved schema only) · relationships & grain (never join two facts row-to-row) · business definitions · required grain & columns · security (no direct identifiers; masked view) · performance (half-open date ranges, no functions on filtered columns) · validation (expected check) · output format (one statement + explanation).
  - *Detail moved to notes (v59 slide 27):* Validated SQL → view, ELT task, data mart, validation query, reconciliation query. Project: Prompt 06 asks for idempotent rebuild of mart_claims_monthly (TRUNCATE + INSERT … SELECT in one transaction or INSERT … ON CONFLICT) plus a validation query; implemented mart logic lives in refresh_data_marts.sql.
- **Citation:** Project: 05_AI_Assisted_SQL/prompts/_common_context.md; prompts/01_claims_by_product_region.md; 05_AI_Assisted_SQL/README.md
- **Transition:** Bandingkan prompt lemah dan prompt terstruktur.

## Slide 14 — Weak prompt vs structured prompt

- **Section:** E. WRITE — Generate SQL · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Peserta melihat apa yang hilang dari prompt lemah dan apa yang tetap butuh manusia.
- **On-slide content:** Weak prompt · "Create a SQL query for insurance claims." / AI may assume any schema or dialect, its own approval-rate rule, and customer names in the output. · Structured prompt · "Using only the approved metadata, write one PostgreSQL 16 query: 2026, per year_month × product_line × region — claim count, claimed, settled (NULL = 0), approval rate. Claim grain; no fact-to-fact joins; half-open dates; no identifiers. Explain your assumptions." · Still human: approve rules · review · run read-only · reconcile totals
- **From v59 slide:** 25 (Weak prompt vs structured prompt)
- **Citation:** Project: prompts/_common_context.md, prompts/01
- **Transition:** Contoh: SQL ala AI yang jalan dan tampak benar — tapi salah.

## Slide 15 — Worked example: runs, looks right — and is wrong

- **Section:** E. WRITE — Generate SQL · **Status:** CORE · **Estimated duration:** 3 min · **Tags:** ACTUAL EVIDENCE, ILLUSTRATIVE EXAMPLE
- **Learning objective:** Peserta melihat SQL ala AI (ILLUSTRATIVE) yang jalan, tampak benar, tetapi salah kolom tanggal — dan cek grand total yang menangkapnya.
- **On-slide content:** Lab M2.2 question: claims submitted in 2026 — claim count and total claimed per product_line. · SELECT pr.product_line, / count(*) AS claim_count, / sum(f.claimed_amount) / AS total_claimed / FROM warehouse.fact_claim f / JOIN warehouse.dim_product pr / ON pr.product_key = f.product_key / ▶ WHERE f.incident_date_key >= 20260101 / ▶   AND f.incident_date_key <  20270101 / GROUP BY pr.product_line; · No error, 6 rows, right columns. / But it filters the incident date; the question asks for submission.
- **From v59 slide:** 26 (Worked example: AI-style SQL that runs, looks right — and is wrong)
  - *Detail moved to notes (v59 slide 26):* Lab M2.2 question (claims submitted in 2026 per product_line). ILLUSTRATIVE SQL filtering incident_date_key: 6 rows, right columns/grain (ACCIDENT 835 … UNIT_LINK 470). Grand-total check (m22_basic = cek_m2 logic, run read-only 2026-12-13): 6,847 vs 7,176 claims and 1,004,292,685,005 vs 1,040,874,385,005 → FAIL. Not a kunci answer; not an AI transcript.
- **Citation:** Project: 16_Technical_Documentation/WORKED_EXAMPLES.md (Example D); LAB.md (M2.2); 12_Application/learning/sqlcheck.py — m22_basic(); read-only run 2026-12-13
- **Transition:** Ini satu contoh. Ada tujuh pola yang sama-sama jalan tanpa error.

## Slide 16 — Executes ≠ correct: seven cases, one pattern

- **Section:** F. REVIEW — Executes ≠ correct · **Status:** CORE · **Estimated duration:** 1 min
- **Learning objective:** Peserta tahu enam jenis kebenaran dan pola lima langkah yang dipakai di tujuh kasus.
- **On-slide content:** Question · Wrong SQL · Wrong result · Correct SQL · Correct result · 1 INNER vs LEFT / rows without a match vanish · 2 Fan-out / two facts multiply rows · 3 Duplicates / DISTINCT on a value · 4 Aggregation / average of averages · 5 NULL / aggregates skip NULL · 6 Date filter / BETWEEN drops a day · 7 Sensitive data / right total, leaked names · The database checks syntax and privileges only. · Each case uses a tiny ILLUSTRATIVE table, so you can count the rows yourself.
- **Merged from v59 slides:** 28 (Six kinds of correctness), 29 (Executes ≠ correct: seven cases, one pattern)
  - *Detail moved to notes (v59 slide 28):* Syntax (parses) · logical (joins/filters do what is intended) · data (handles NULL, duplicates, time zones) · business (matches definitions) · security (no sensitive columns, least privilege) · performance (fit for workload). Human review checklist from the project (7 questions).
  - *Detail moved to notes (v59 slide 29):* Seven case cards (INNER vs LEFT, fan-out, duplicates, average of averages, NULL, date filter, sensitive data) + the five-step pattern Business question → Wrong SQL → Wrong result → Correct SQL → Correct result.
- **Citation:** Cases: illustrative sample tables. Project counterparts: sql/wrong_vs_correct/pairs.yaml; 15_Execution_Evidence/05_sql/sql_pairs_validation.md
- **Transition:** Kasus 1: INNER vs LEFT JOIN.

## Slide 17 — Case 1 · INNER vs LEFT JOIN: rows vanish

- **Section:** F. REVIEW — Executes ≠ correct · **Status:** CORE · **Estimated duration:** 1,5 min · **Tags:** ILLUSTRATIVE EXAMPLE
- **Learning objective:** Peserta mengenali pola 'INNER vs LEFT JOIN: rows vanish' dengan menghitung sendiri tabel sampel kecil (ILLUSTRATIVE, bukan data proyek dan bukan kunci).
- **On-slide content:** Business question · Average claims per policy — over all policies, incl. those with no claim. · policies · claims · Pair 01 (warehouse): policies 4,151 → 3,139, −24.38 %. · ✗  Wrong SQL — runs without any error · Wrong result · SELECT count(c.claim)::numeric / / count(DISTINCT p.policy) / AS avg_claims / FROM policies p / ▶ JOIN claims c / ON c.policy = p.policy; · 4 ÷ 3: P4 silently dropped. · ✓  Correct SQL · Correct result · SELECT count(c.claim)::numeric / / count(DISTINCT p.policy) / AS avg_claims / FROM policies p / ▶ LEFT JOIN claims c / ON c.policy = p.policy; · 4 ÷ 4: start FROM the full side.
- **From v59 slide:** 30 (Case 1 · INNER vs LEFT JOIN: policies without claims vanish)
- **Citation:** Illustrative sample data (not project data); counterpart: 15_Execution_Evidence/05_sql/sql_pairs_validation.md, pair 01
- **Transition:** Kasus 2: fan-out many-to-many.

## Slide 18 — Case 2 · Fan-out: joining two facts

- **Section:** F. REVIEW — Executes ≠ correct · **Status:** CORE · **Estimated duration:** 1,5 min · **Tags:** ILLUSTRATIVE EXAMPLE
- **Learning objective:** Peserta mengenali pola 'Fan-out: joining two facts' dengan menghitung sendiri tabel sampel kecil (ILLUSTRATIVE, bukan data proyek dan bukan kunci).
- **On-slide content:** Business question · Policy P1: total claimed and total premium paid. · claims · payments · Pair 02 (warehouse): total claimed +552.79 %, no error. · ✗  Wrong SQL — runs without any error · Wrong result · SELECT sum(c.claimed) AS claimed, / sum(y.paid)    AS paid / ▶ FROM claims c JOIN payments y / ▶   ON y.policy = c.policy / WHERE c.policy = 'P1'; · 6 joined rows: claims 3×, payments 2×. · ✓  Correct SQL · Correct result · WITH c AS ( / SELECT policy, sum(claimed) AS s / ▶   FROM claims GROUP BY policy), / y AS ( / SELECT policy, sum(paid) AS s / ▶   FROM payments GROUP BY policy) / SELECT c.s AS claimed, y.s AS paid / ▶ FROM c JOIN y USING (policy) / WHERE policy = 'P1'; · Aggregate each fact, then join.
- **From v59 slide:** 31 (Case 2 · Many-to-many fan-out: joining two facts multiplies rows)
- **Citation:** Illustrative sample data (not project data); counterpart: 15_Execution_Evidence/05_sql/sql_pairs_validation.md, pair 02
- **Transition:** Kasus 3: duplikat dan DISTINCT.

## Slide 19 — Case 3 · Duplicates: DISTINCT on a measure

- **Section:** F. REVIEW — Executes ≠ correct · **Status:** OPTIONAL_REFERENCE · **Estimated duration:** 0,5 min · **Tags:** ILLUSTRATIVE EXAMPLE
- **Learning objective:** Peserta mengenali pola 'Duplicates: DISTINCT on a measure' dengan menghitung sendiri tabel sampel kecil (ILLUSTRATIVE, bukan data proyek dan bukan kunci).
- **On-slide content:** Business question · Total claimed, each claim once. The feed sent C2 twice. · claims_raw · Pair 06: DISTINCT on claimed_amount, −7.76 %. · ✗  Wrong SQL — runs without any error · Wrong result · ▶ SELECT sum(DISTINCT claimed) / AS total / FROM claims_raw; · Values {100, 50}: C2 lost. · ✓  Correct SQL · Correct result · SELECT sum(claimed) AS total / ▶ FROM (SELECT DISTINCT / ▶         claim, claimed / FROM claims_raw) d; · De-duplicate on the key, then sum.
- **From v59 slide:** 32 (Case 3 · Duplicates: DISTINCT on a measure is not de-duplication)
- **Citation:** Illustrative sample data (not project data); counterpart: 15_Execution_Evidence/05_sql/sql_pairs_validation.md, pair 06
- **Transition:** Kasus 4: rata-rata dari rata-rata.

## Slide 20 — Case 4 · Average of averages

- **Section:** F. REVIEW — Executes ≠ correct · **Status:** OPTIONAL_REFERENCE · **Estimated duration:** 0,5 min · **Tags:** ILLUSTRATIVE EXAMPLE
- **Learning objective:** Peserta mengenali pola 'Average of averages' dengan menghitung sendiri tabel sampel kecil (ILLUSTRATIVE, bukan data proyek dan bukan kunci).
- **On-slide content:** Business question · Average claimed amount per claim, over all claims. · claims · Pair 04: average of averages, +192.15 %. · ✗  Wrong SQL — runs without any error · Wrong result · ▶ SELECT avg(region_avg) AS avg_amt / FROM (SELECT region, / ▶         avg(claimed) AS region_avg / FROM claims / GROUP BY region) r; · (100 + 500) ÷ 2 ignores size. · ✓  Correct SQL · Correct result · ▶ SELECT avg(claimed) AS avg_amt / FROM claims; · Base grain: 800 ÷ 4.
- **From v59 slide:** 33 (Case 4 · Average of averages: group size is ignored)
- **Citation:** Illustrative sample data (not project data); counterpart: 15_Execution_Evidence/05_sql/sql_pairs_validation.md, pair 04
- **Transition:** Kasus 5: NULL.

## Slide 21 — Case 5 · NULL: aggregates skip NULLs

- **Section:** F. REVIEW — Executes ≠ correct · **Status:** OPTIONAL_REFERENCE · **Estimated duration:** 0,5 min · **Tags:** ILLUSTRATIVE EXAMPLE
- **Learning objective:** Peserta mengenali pola 'NULL: aggregates skip NULLs' dengan menghitung sendiri tabel sampel kecil (ILLUSTRATIVE, bukan data proyek dan bukan kunci).
- **On-slide content:** Business question · Average payout per claim so far; unsettled claims paid nothing (NULL). · claims · Pair 03 (same family): NULL in WHERE drops rows, −2.73 %. · ✗  Wrong SQL — runs without any error · Wrong result · ▶ SELECT avg(settled) AS avg_payout / FROM claims; · avg() skips NULL: 300 ÷ 2. · ✓  Correct SQL · Correct result · ▶ SELECT avg(COALESCE(settled, 0)) / AS avg_payout / FROM claims; · Rule made explicit: 300 ÷ 4.
- **From v59 slide:** 34 (Case 5 · NULL handling: aggregates silently skip NULLs)
- **Citation:** Illustrative sample data (not project data); counterpart: 15_Execution_Evidence/05_sql/sql_pairs_validation.md, pair 03; Prompt 01 uses COALESCE(settled_amount, 0)
- **Transition:** Kasus 6: filter tanggal.

## Slide 22 — Case 6 · Date filter: BETWEEN drops a day

- **Section:** F. REVIEW — Executes ≠ correct · **Status:** CORE · **Estimated duration:** 1,5 min · **Tags:** ILLUSTRATIVE EXAMPLE
- **Learning objective:** Peserta mengenali pola 'Date filter: BETWEEN drops a day' dengan menghitung sendiri tabel sampel kecil (ILLUSTRATIVE, bukan data proyek dan bukan kunci).
- **On-slide content:** Business question · How many claims were submitted in March 2026? · claims · Pair 05: BETWEEN + time zone on TIMESTAMPTZ, −7.75 %. · ✗  Wrong SQL — runs without any error · Wrong result · SELECT count(*) AS march_claims / FROM claims / WHERE submitted_at BETWEEN / ▶     '2026-03-01' AND '2026-03-31'; · Ends 31 Mar 00:00: C3 lost. · ✓  Correct SQL · Correct result · SELECT count(*) AS march_claims / FROM claims / ▶ WHERE submitted_at >= '2026-03-01' / ▶   AND submitted_at <  '2026-04-01'; · Half-open: whole last day.
- **From v59 slide:** 35 (Case 6 · Date filter: BETWEEN on a timestamp drops the last day)
- **Citation:** Illustrative sample data (not project data); counterpart: 15_Execution_Evidence/05_sql/sql_pairs_validation.md, pair 05; WORKED_EXAMPLES.md Example D
- **Transition:** Kasus 7: data sensitif.

## Slide 23 — Case 7 · Sensitive data: the total leaks names

- **Section:** F. REVIEW — Executes ≠ correct · **Status:** CORE · **Estimated duration:** 1,5 min · **Tags:** ILLUSTRATIVE EXAMPLE
- **Learning objective:** Peserta mengenali pola 'Sensitive data: the total leaks names' dengan menghitung sendiri tabel sampel kecil (ILLUSTRATIVE, bukan data proyek dan bukan kunci).
- **On-slide content:** Business question · Total claimed per customer. · customers · claims · Pair 07 (actual): full_name → permission denied. · ✗  Wrong SQL — runs without any error · Wrong result · ▶ SELECT cu.full_name, / sum(c.claimed) AS total / FROM claims c / JOIN customers cu USING (cust_key) / GROUP BY cu.full_name; · Right numbers, names leak. · ✓  Correct SQL · Correct result · ▶ SELECT c.cust_key, / sum(c.claimed) AS total / FROM claims c / ▶ GROUP BY c.cust_key; · Pseudonymous key, no PII.
- **From v59 slide:** 36 (Case 7 · Sensitive data: a correct total can still leak identities)
- **Citation:** Illustrative sample data (not project data); counterpart: 15_Execution_Evidence/05_sql/sql_pairs_validation.md, pair 07; 03_Database_Setup/sql/07_roles_and_grants.sql
- **Transition:** Tujuh pola ini juga diukur di warehouse proyek.

## Slide 24 — Seven patterns, measured on the project warehouse

- **Section:** F. REVIEW — Validate SQL · **Status:** CORE · **Estimated duration:** 1,5 min · **Tags:** ACTUAL EVIDENCE
- **Learning objective:** Peserta melihat tujuh pasangan salah/benar yang dieksekusi di warehouse dan cara membuktikan kebenaran secara independen.
- **On-slide content:** Correctness before performance: each pair has an independent reference_sql · pytest 23 passed.
- **Merged from v59 slides:** 37 (The seven patterns, measured on the project warehouse), 38 (Prove correctness before you optimize)
  - *Detail moved to notes (v59 slide 37):* 01 INNER instead of LEFT: −24.38% · 02 fact-to-fact fan-out: +552.79% · 03 NULL in predicate: −2.73% · 04 average of averages: +192.15% · 05 BETWEEN + time zone on TIMESTAMPTZ: −7.75% · 06 DISTINCT on measures: −7.76% · 07 sensitive columns: DENIED by column privileges. All 7 PASS (correct = independent reference).
  - *Detail moved to notes (v59 slide 38):* Record-count reconciliation · unique-key checks · join-cardinality checks · aggregate reconciliation (grand total = fact total) · expected output schema · known-answer tests · business-rule checks · regression tests. Project: reference_sql per pair; cek.py compares required columns + grand totals with one reference query (not per group); pytest test_sql_correctness (16) + test_sql_secure_metadata (7) = 23 passed. AI can draft these checks; humans approve them.
- **Citation:** Project: 15_Execution_Evidence/05_sql/sql_pairs_validation.md; sql/wrong_vs_correct/pairs.yaml; 15_Execution_Evidence/05_sql/pytest_sql.log
- **Transition:** Bagaimana cek.py M2 memutuskan PASS atau FAIL?

## Slide 25 — How cek.py M2 decides PASS or FAIL

- **Section:** F. REVIEW — Validate SQL · **Status:** CORE · **Estimated duration:** 1,5 min · **Tags:** TERMINAL / CLI, VS CODE
- **Learning objective:** Peserta memahami alur PASS/FAIL cek_m2() untuk M2.2 dan kodenya.
- **On-slide content:** ① Runs as msig_analyst without error? / FAIL → table or column not granted · ② Columns product_line, claim_count, total_claimed? / FAIL → fix the aliases · ③ Both sums = reference for 2026? / FAIL → check filter and grain · ✅ PASS: "total cocok dengan perhitungan independen" · res = jalankan_readonly(sql, ROLE) / ref = qdf(REF)  # count + sum, 2026 / need = {"product_line", "claim_count", / "total_claimed"} / ▶ if need <= set(res["columns"]): / n = sum(kolom(res, "claim_count")) / amt = sum(kolom(res, "total_claimed")) / ▶     ok = (dekat(n, ref.n[0]) and / ▶           dekat(amt, ref.amt[0])) · cek.py · cek_m2(), Latihan M2.2 (condensed) · It compares columns + grand totals with one reference query — not each group.
- **Merged from v59 slides:** 39 (How cek.py M2 turns your SQL into PASS or FAIL), 40 (Reading cek_m2(): the M2.2 comparison in code)
  - *Detail moved to notes (v59 slide 39):* AI SQL and reference SQL both run as msig_analyst; ① ran without error, ② required columns product_line / claim_count / total_claimed, ③ sum(claim_count) and sum(total_claimed) equal the reference (rel. tolerance 1e-6). FAIL branches with hints.
  - *Detail moved to notes (v59 slide 40):* Condensed excerpt of cek_m2() lines 258–277: reference query (count + sum over fact_claim, submission_date_key 2026), kolom(), dekat(); input/compares/output cards.
- **Citation:** Project: 17_Praktikum/cek.py — cek_m2() lines 242–277 (condensed), jalankan_readonly(), qdf(), kolom(), dekat()
- **Transition:** Seperti apa output nyatanya sebelum latihan dikerjakan?

## Slide 26 — cek.py M2 output before the exercises

- **Section:** F. REVIEW — Validate SQL · **Status:** CORE · **Estimated duration:** 1 min · **Tags:** ACTUAL EVIDENCE, TERMINAL / CLI
- **Learning objective:** Peserta mengenali format output cek.py M2 dan arti ✅/❌.
- **On-slide content:** $ python 17_Praktikum/cek.py M2 / ✅ Metadata aman untuk AI sudah diekstrak / ✅ Metadata AI tidak memuat email/NIK / ❌ Latihan M2.2: kolom output sesuai / kolom: ['?column?'] / ❌ M2.3 02_fanout: 14,006,451,720,084 / seharusnya 2,207,552,930,015 / ❌ M2.3 03_null: 14,871 vs 16,207 / ❌ M2.3 05_tanggal: 1,064 vs 1,126 / ✅ M2.4: hasil sama dengan query awal / ❌ M2.4: planner memakai index / Ringkasan: 3 lulus, 5 gagal · ✅ passed · ❌ failed, with a ↳ hint line (omitted here) · 8 lines, not 9: the M2.2 total check runs only after the columns are right · Target after the lab: 9 lulus, 0 gagal · Reference values change after new pipeline runs.
- **From v59 slide:** 41 (cek.py M2 in action: actual output before the exercises)
- **Citation:** Execution: python 17_Praktikum/cek.py M2 (read-only), 2026-12-13, untouched latihan/ files; 17_Praktikum/M2_AI_Assisted_SQL/LAB.md
- **Transition:** Apa yang dibuktikan cek.py — dan apa yang tidak?

## Slide 27 — What cek.py M2 proves — and what it cannot

- **Section:** F. REVIEW — Validate SQL · **Status:** CORE · **Estimated duration:** 2,5 min · **Tags:** ACTUAL EVIDENCE, ILLUSTRATIVE EXAMPLE
- **Learning objective:** Peserta memahami batas cek.py M2: kolom wajib + grand total vs satu referensi; bukan bukti JOIN, grain, atau nilai per grup; bukan validator universal.
- **On-slide content:** Counter-example: GROUP BY product_code, aliased as product_line → 12 rows instead of 6. · Passing cek.py M2 is necessary, not sufficient — read the SQL and reconcile per group.
- **From v59 slide:** 42 (What cek.py M2 proves — and what it cannot)
  - *Detail moved to notes (v59 slide 42):* Checked vs NOT checked table; counter-example (ILLUSTRATIVE) GROUP BY product_code aliased as product_line → 12 rows, grand totals 7,176 / 1,040,874,385,005 PASS → cek.py LULUS, enhanced cardinality 12 vs 6 FAIL (read-only run 2026-12-13).
- **Citation:** Project: 17_Praktikum/cek.py — cek_m2(); WORKED_EXAMPLES.md D.6; read-only re-run with 12_Application/learning/sqlcheck.py m22_basic / m22_enhanced (2026-12-13)
- **Transition:** Streamlit menambahkan cek per grup.

## Slide 28 — Streamlit M2 AI-SQL Validation: per-group checks

- **Section:** F. REVIEW — Validate SQL · **Status:** CORE · **Estimated duration:** 1,5 min · **Tags:** ACTUAL EVIDENCE, STREAMLIT UI
- **Learning objective:** Peserta melihat halaman Streamlit sebagai enhanced validation per grup di atas logika cek.py.
- **On-slide content:** 127.0.0.1:8501 → E. Workshop M1–M8 → M2 AI-SQL Validation · tabs ① ② ③ · Same controls as cek.py plus a guard: msig_analyst, READ ONLY, 15 s, max 200 rows, ROLLBACK, one SELECT/WITH. · Not part of cek.py: the official PASS/FAIL stays cek.py M2.
- **From v59 slide:** 43 (Streamlit M2 AI-SQL Validation: per-group checks on top)
  - *Detail moved to notes (v59 slide 43):* Path http://127.0.0.1:8501 → E. Workshop M1–M8 → M2 AI-SQL Validation; tabs ①②③; sqlcheck.py checks table for the two ILLUSTRATIVE SQL variants; controls (msig_analyst, READ ONLY, 15 s, 200 rows, ROLLBACK, guard). Official status stays cek.py M2; expected per-group query only in Trainer Mode.
- **Citation:** Project: 12_Application/views/18_m2_sql_validation.py; 12_Application/learning/sqlcheck.py — run_readonly(), m22_basic(), m22_enhanced(); app.py section E
- **Transition:** Uji pemahaman sebelum masuk ke optimasi.

## Slide 29 — Knowledge check: secure, correct, optimized

- **Section:** F. REVIEW — Validate SQL · **Status:** CORE · **Estimated duration:** 3 min
- **Learning objective:** Mengecek pemahaman konteks aman, eksekusi terbatas, executes ≠ correct, dan optimasi.
- **On-slide content:** Q1 · Why must "row access DENIED" be enforced by the database, not the Python code? · Q2 · Why does read-only access not remove privacy risk? · Q3 · A query returns 6 plausible rows and no error. Name two independent checks. · Q4 · Why is adding DISTINCT not a fix for a fan-out join? · Q5 · cek.py M2 says LULUS. Describe one wrong SQL that would still pass. · Q6 · What must be verified before calling a query 'optimized'? · Answers: Trainer Teaching Guide (trainer only).
- **Key content:** Six discussion questions (Q1–Q2 secure context and restricted execution; Q3–Q5 executes ≠ correct and cek.py M2 limits; Q6 optimization). Discussion points only in M2_Trainer_Teaching_Guide.md §9 (trainer only).
- **Citation:** —
- **Transition:** SQL sudah benar. Sekarang: apakah juga efisien?

## Slide 30 — Reading a real execution plan (B2)

- **Section:** G. OPTIMIZE — Improve With Evidence · **Status:** CORE · **Estimated duration:** 2 min · **Tags:** ACTUAL EVIDENCE
- **Learning objective:** Peserta memahami cara database mengeksekusi SQL dan membaca plan nyata B2 (non-sargable vs sargable).
- **On-slide content:** Baseline · 24.08 ms · •  to_char(submission_date) BETWEEN … / •  Seq Scan on claims / •  57,167 rows removed per process · Optimized · 0.088 ms · •  submission_date >= … AND < … / •  Index Scan ix_bench_claims_subdate / •  same result, 137× faster · EXPLAIN shows the estimated plan without running it. EXPLAIN ANALYZE runs it and reports actual rows and time — use the benchmark DB and wrap writes in a rollback. · The index existed in both — the function on the column made it unusable.
- **Merged from v59 slides:** 6 (SQL says WHAT; the database decides HOW), 45 (How a database executes SQL), 46 (Reading a real execution plan)
  - *Detail moved to notes (v59 slide 6):* Declarative vs procedural. Same business intent written two ways (B2): to_char(...) BETWEEN vs range predicate — same result, 24.08 ms vs 0.088 ms on 1.3M-row benchmark DB.
  - *Detail moved to notes (v59 slide 45):* SQL → parser → planner/optimizer (uses statistics: row counts, value distribution; considers indexes, join strategies, sort/aggregate methods) → execution plan → executor → result. Optimization goals: time, CPU, memory, I/O, data scanned, network transfer, cloud cost — while preserving the result.
  - *Detail moved to notes (v59 slide 46):* B2 baseline (to_char(submission_date) BETWEEN …): Parallel Seq Scan on claims, 2 workers, 57,167 rows removed by filter per process, est. 360 vs actual 359 rows per loop; execution 24.08 ms. B2 optimized (submission_date >= … AND < …): Index Scan ix_bench_claims_subdate, est. 866 vs actual 1,076 rows; execution 0.088 ms. EXPLAIN = estimated plan, does not run; EXPLAIN ANALYZE = runs the statement and reports actual rows/time — use a transaction + ROLLBACK for writes; use the synthetic benchmark DB.
- **Citation:** PostgreSQL docs — Using EXPLAIN; Statistics Used by the Planner; Project: 15_Execution_Evidence/05_sql/plans/B2_non_sargable_*.json
- **Transition:** Berapa besar perbaikannya di semua kasus?

## Slide 31 — Measured before-and-after results

- **Section:** G. OPTIMIZE — Improve With Evidence · **Status:** CORE · **Estimated duration:** 2 min · **Tags:** ACTUAL EVIDENCE
- **Learning objective:** Peserta membaca hasil benchmark terukur dan bottleneck umum beserta perbaikannya.
- **On-slide content:** Synthetic DB: claims 172,576 · PostgreSQL 16.14, Mac arm64 · same result in every case. · B3: no measurable gain (1.03×). Measure — do not assume a rewrite is faster.
- **Merged from v59 slides:** 47 (Bottlenecks and how an index helps), 48 (Measured before-and-after results)
  - *Detail moved to notes (v59 slide 47):* Bottlenecks: unnecessary rows/columns, large intermediate joins, missing/unsuitable index, poor selectivity, non-sargable predicates, excessive sorting, repeated computation, stale statistics, no partition pruning. Index: B-tree lookup vs full scan (B1: Seq Scan removing 57,501 rows per process, 5.09 ms → Bitmap Index Scan on ix_bench_claims_policy, 0.025 ms). Selectivity, composite index column order (leftmost first), storage and write overhead, maintenance — do not index every column.
  - *Detail moved to notes (v59 slide 48):* Synthetic v1/large benchmark DB (claims 172,576; payments 227,835). Median of 5 warm runs. B1 index 6.40 → 0.19 ms (33.68×); B2 sargable 23.32 → 0.17 ms (137.18×); B3 remove joins/SELECT * 21.45 → 20.89 ms (1.03×, no measurable gain); B3b fewer columns to client 376.02 → 41.21 ms (9.12×); B4 correlated subquery → window 272.67 → 93.17 ms (2.93×); B5 pre-aggregation 31.63 → 0.16 ms (197.69×, + 32.4 ms one-off build). All logically_equivalent = true.
- **Citation:** Project: 15_Execution_Evidence/05_sql/benchmark_results.md / .json; step06c_benchmark_sql.py
- **Transition:** Di mana peran AI dalam optimasi?

## Slide 32 — AI-assisted plan analysis: hypothesis, then proof

- **Section:** G. OPTIMIZE — Improve With Evidence · **Status:** CORE · **Estimated duration:** 1 min
- **Learning objective:** Peserta memakai AI sebagai pembuat hipotesis optimasi, lalu membuktikannya dengan loop bukti.
- **On-slide content:** Ask AI to… · •  explain the plan in plain words / •  spot likely bottlenecks / •  propose a rewrite or an index · 1 Baseline · 2 Capture plan · 3 Measure · 4 Hypothesis · 5 Implement · 6 Re-run · 7 Same result? · 8 Compare · Security review first: plans can contain literal filter values — redact before using an external AI.
- **From v59 slide:** 49 (AI-assisted plan analysis and evidence-based benchmarking)
- **Citation:** PostgreSQL docs — Using EXPLAIN; Project: 05_AI_Assisted_SQL/step06c_benchmark_sql.py (warm-up + N runs, result hash)
- **Transition:** Hasilnya: Optimized SQL Patterns, output resmi M2.

## Slide 33 — Optimized SQL Patterns (M2 output)

- **Section:** G. OPTIMIZE — Improve With Evidence · **Status:** CORE · **Estimated duration:** 1,5 min
- **Learning objective:** Peserta mengenal sepuluh pola SQL teroptimasi beserta buktinya.
- **On-slide content:** 
- **From v59 slide:** 50 (Optimized SQL Patterns (M2 output))
- **Citation:** Project: benchmark_results.md; sql_pairs_validation.md; full catalogue: M2_Optimized_SQL_Patterns.md
- **Transition:** Apakah pola ini berlaku di semua platform?

## Slide 34 — One question, three dialects: test on the target

- **Section:** H. PostgreSQL, Oracle, BigQuery · **Status:** CORE · **Estimated duration:** 1 min · **Tags:** ACTUAL EVIDENCE
- **Learning objective:** Peserta tahu perbedaan dialek dan model biaya PostgreSQL, Oracle, BigQuery.
- **On-slide content:** State the dialect in every prompt. An index tip for PostgreSQL may not apply to BigQuery.
- **Merged from v59 slides:** 51 (Same question, three dialects), 52 (Why optimization advice differs by platform)
  - *Detail moved to notes (v59 slide 51):* Same intent across dialects (null_handling example): PostgreSQL count(*) FILTER + COALESCE + NULLIF; Oracle COUNT(CASE …) + NVL (and '' is NULL); BigQuery COUNTIF + IFNULL + SAFE_DIVIDE. Differences: dates (date_trunc / TRUNC(d,'MM') / DATE_TRUNC(d, MONTH)), pagination (LIMIT/OFFSET, OFFSET … FETCH, LIMIT bills full scan), naming (lower / UPPER / backticks project.dataset.table), conversion (CAST/:: , TO_NUMBER, SAFE_CAST). PostgreSQL executed (9/9 PASS); Oracle and BigQuery reference only, not executed.
  - *Detail moved to notes (v59 slide 52):* PostgreSQL/Oracle: relational engines, indexes, execution plans (EXPLAIN / EXPLAIN PLAN + DBMS_XPLAN), partitioning; OLTP and analytical workloads. BigQuery: columnar storage, distributed execution, partitioning and clustering prune blocks; cost tied to data processed; avoid SELECT *; LIMIT does not reduce data read. An index-centric tip may not apply to BigQuery.
- **Citation:** Project: 05_AI_Assisted_SQL/dialects/*; dialect_examples_postgresql.json; Oracle SQL Language Reference — Nulls; BigQuery docs — Optimize query computation
- **Transition:** Sekarang praktik: tiga demo, lalu lab.

## Slide 35 — Demo 1 — Safe metadata extraction (step06)

- **Section:** J. Practical Bridge · **Status:** CORE · **Estimated duration:** 4 min · **Tags:** TERMINAL / CLI, VS CODE
- **Learning objective:** Trainer mendemokan ekstraksi metadata yang aman.
- **On-slide content:** Demo objective: prove the AI context holds structure only; the database refuses rows. · Prerequisite: M1 done (warehouse loaded) · VS Code terminal at repo root · venv active. · Step 1 — Open file · step06_extract_metadata.py: ALLOWLIST, WAREHOUSE_RESTRICTED · Step 2 — Review logic · extract() → denied_row_access() → inspect(), then sanitize(), leak_check() · Step 3 — Execute · python 05_AI_Assisted_SQL/step06_extract_metadata.py · Step 4 — Inspect output · PASS · DENIED ×2 · 24 / 299 / 28 · CLEAN · Step 5 — Validate · python 17_Praktikum/cek.py M2 → two metadata lines ✅ · Step 6 — Interpret · open approved database_schema.md: names and types, no values
- **From v59 slide:** 54 (Demo 1 — Safe metadata extraction (step06))
- **Citation:** Project: 17_Praktikum/M2_AI_Assisted_SQL/LAB.md (M2.1); step06_extract_metadata.py; cek.py cek_m2()
- **Transition:** Demo 2: dari prompt ke SQL AI terverifikasi.

## Slide 36 — Demo 2 — From prompt to verified AI SQL (M2.2)

- **Section:** J. Practical Bridge · **Status:** CORE · **Estimated duration:** 8 min · **Tags:** BROWSER, TERMINAL / CLI, VS CODE
- **Learning objective:** Peserta menjalankan loop penuh M2.2.
- **On-slide content:** Demo objective: safe prompt → AI draft → restricted run → independent comparison. · Prerequisite: Demo 1 done · an AI chat open · never paste .env, passwords or results. · Step 1 — Build prompt · python 17_Praktikum/M2_AI_Assisted_SQL/buat_prompt.py → leak check BERSIH · Step 2 — Review prompt · latihan/m2_prompt_siap_tempel.md: context + question + 3 tables · Step 3 — Ask the AI · paste the prompt; copy only the SQL into m2_sql_dari_ai.sql · Step 4 — Run read-only · python 17_Praktikum/jalankan_sql.py … --tampil · Step 5 — Validate · python 17_Praktikum/cek.py M2 → two "Latihan M2.2" lines · Step 6 — Interpret · still read the SQL: date column, join type, grain
- **From v59 slide:** 55 (Demo 2 — From prompt to verified AI SQL (Lab M2.2))
- **Citation:** Project: 17_Praktikum/M2_AI_Assisted_SQL/LAB.md (M2.2); buat_prompt.py; jalankan_sql.py; cek.py
- **Transition:** Demo 3: cek per grup di Streamlit.

## Slide 37 — Demo 3 — Streamlit per-group validation

- **Section:** J. Practical Bridge · **Status:** CORE · **Estimated duration:** 3 min · **Tags:** BROWSER, STREAMLIT UI, TERMINAL / CLI
- **Learning objective:** Trainer menunjukkan perbedaan cek grand total dan rekonsiliasi per grup.
- **On-slide content:** Demo objective: compare the cek.py-style grand total with per-group reconciliation. · Prerequisite: make app running (127.0.0.1:8501) · m2_sql_dari_ai.sql holds real SQL. · Step 1 — Open · sidebar E. Workshop M1–M8 → M2 AI-SQL Validation · Step 2 — Review · tab ①: question, internal vs approved metadata, prompt, SQL · Step 3 — Execute · ▶ Jalankan SQL AI + referensi (read-only) · Step 4 — Inspect · steps 9–13: SQL output, reference, comparison, PASS/FAIL · Step 5 — Validate · tab ③: ▶ Jalankan enhanced validation pada SQL M2.2 (read-only) · Step 6 — Interpret · totals PASS, groups FAIL ⇒ wrong SQL; status = cek.py M2
- **From v59 slide:** 56 (Demo 3 — Streamlit M2 AI-SQL Validation (per-group check))
- **Citation:** Project: 12_Application/views/18_m2_sql_validation.py; learning/sqlcheck.py; Makefile target app
- **Transition:** Ringkasan lab yang akan dikerjakan peserta.

## Slide 38 — M2 hands-on: what you will run and verify

- **Section:** J. Practical Bridge · **Status:** CORE · **Estimated duration:** 5 min · **Tags:** STREAMLIT UI, TERMINAL / CLI, VS CODE
- **Learning objective:** Peserta tahu apa yang dijalankan di lab dan apa yang diamati.
- **On-slide content:** 20 minutes in class: Demos 1–3, then M2.2 and one M2.3 fix. LAB.md plans ≈ 90 minutes in total. · Target: python 17_Praktikum/cek.py M2 → 9 lulus, 0 gagal.
- **From v59 slide:** 57 (M2 hands-on: what you will run and verify)
- **Citation:** Project: 17_Praktikum/M2_AI_Assisted_SQL/LAB.md; buat_prompt.py; latihan/*.sql; 17_Praktikum/cek.py
- **Transition:** Rangkuman dan jembatan ke M3.

## Slide 39 — Key takeaways and next: M3 Data Quality

- **Section:** K. Summary · **Status:** CORE · **Estimated duration:** 3 min
- **Learning objective:** Merangkum WRITE/REVIEW/OPTIMIZE, workflow terintegrasi, dan menjembatani ke M3.
- **On-slide content:** UNDERSTAND · PROTECT · WRITE · REVIEW · VALIDATE · OPTIMIZE · DELIVER · •  WRITE: approved context and explicit definitions before generating SQL / •  REVIEW: executes ≠ correct — reconcile with an independent reference / •  OPTIMIZE: read the plan, measure, prove the same result · AI can generate SQL, but Data Engineers remain responsible for correctness, performance, security and business meaning. · Next — M3: Data Quality & Anomaly Detection. Correct SQL can still read missing, duplicate or unusual data.
- **Merged from v59 slides:** 53 (The complete AI-assisted SQL engineering workflow), 58 (Summary, knowledge check and bridge to M3)
  - *Detail moved to notes (v59 slide 53):* Understand (Prompt 01 spec, star schema, grain) → Protect (step06 approved metadata, step07b profile, ai_workspace) → Write (structured prompt, AI draft) → Review (checklist, 7 pitfalls) → Validate (msig_analyst read-only, reference query, cek.py) → Optimize (EXPLAIN ANALYZE, hypothesis, benchmark) → Deliver (validated SQL, mart/ELT, pattern). Actor legend: human, AI-assisted, database-executed, deterministic validation, security control.
  - *Detail moved to notes (v59 slide 58):* WRITE: understand requirements and context first. REVIEW: correctness, logic, relationships, security. OPTIMIZE: measure with plans and benchmarks. Principles: Correct · Efficient · Secure · Reliable. Knowledge check (5): why AI needs metadata; does read-only remove privacy risk; why valid SQL can be wrong; how a one-to-many join inflates claims; what to verify before claiming 'optimized'. Output: Optimized SQL Patterns. Next: M3 — Data Quality & Anomaly Detection.
- **Citation:** Project: 05_AI_Assisted_SQL (all), 17_Praktikum/M2_AI_Assisted_SQL
- **Transition:** M3: bisakah datanya sendiri dipercaya?

## Slide 40 — References

- **Section:** References · **Status:** OPTIONAL_REFERENCE · **Estimated duration:** 0 min
- **Learning objective:** Sumber yang bisa diverifikasi.
- **On-slide content:** [1] PostgreSQL docs — Using EXPLAIN / [2] PostgreSQL docs — Planner statistics / [3] PostgreSQL docs — Indexes, multicolumn / [4] SQLAlchemy 2.0 — Reflection (Inspector) / [5] Claude Code docs — Settings; Data usage / [6] OWASP LLM02:2025 Sensitive Information · [7] NIST AI 100-1 (2023), AI RMF 1.0 / [8] Oracle SQL Tuning Guide; SQL Ref. Nulls / [9] BigQuery docs — compute; clustered tables / [10] Yu et al. 2018 Spider; Li et al. 2023 BIRD / [11] Kimball & Ross 2013; Reis & Housley 2022 / [12] Project: 05_AI_Assisted_SQL, 15_Execution_Evidence/05_sql, 17_Praktikum/M2
- **From v59 slide:** 59 (References)
- **Citation:** Full list with URLs and DOIs: M2_Reference_Register.md
- **Transition:** —
