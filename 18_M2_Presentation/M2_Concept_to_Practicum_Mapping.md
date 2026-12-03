# M2 — Concept-to-Practicum Mapping

Each M2 topic is mapped to the existing project implementation (`MSIG_AI_DATA_ENGINEERING_END_TO_END_V2`, synthetic insurance data, educational simulation, **not** MSIG production). Paths, scripts and commands were checked in the project folder. Nothing in the project was modified.

**Status legend:** EXECUTED = evidence file exists in `15_Execution_Evidence/05_sql/` · LAB = exercise in `17_Praktikum/M2_AI_Assisted_SQL/` · REFERENCE ONLY = shown, not executed · ILLUSTRATIVE = concept, not a project run.

Commands assume the project root and the project's virtual environment (`.venv/bin/python` in `05_AI_Assisted_SQL/README.md`; `python` in `LAB.md`). Database credentials come from the participant's local configuration and are **never** shown on slides or in prompts.

| Slides | M2 topic | Folder / source file | SQL script / prompt | Exercise | Input | Output | Verified command | Status |
|---|---|---|---|---|---|---|---|---|
| 3–9 | Requirement → SQL; relations; grain | `03_Database_Setup` (warehouse schema), `05_AI_Assisted_SQL/prompts/_common_context.md` | `prompts/01_claims_by_product_region.md` (grain year_month × product_line × region) | LAB Langkah 2 (M2.2) | business question + approved metadata | SQL draft + reviewer notes | — | CONCEPT + LAB |
| 10–12 | LLM, VS Code + Claude Code, AI limits | `05_AI_Assisted_SQL/ai_workspace/README.md` | — | discussion | — | — | — | ILLUSTRATIVE (Claude Code session not executed in project) |
| 13–14 | Secure metadata extraction (SQLAlchemy Inspector, metadata-only role) | `05_AI_Assisted_SQL/step06_extract_metadata.py` | — | LAB Langkah 1 | warehouse DB via `msig_metadata_preparer` role | `ai_workspace/approved_metadata/database_schema.json`, `.md`, `table_relationships.json`, `metadata_extraction_report.json` | `python 05_AI_Assisted_SQL/step06_extract_metadata.py` | EXECUTED (report PASS: 24 objects, 299 columns, 28 relationships, 0 raw records, leak check CLEAN) |
| 15 | JSON metadata structure | `ai_workspace/approved_metadata/database_schema.json` | — | read-through | — | — | — | EXECUTED (artifact exists) |
| 16 | Privacy-safe profiling (k = 10, suppression) | `05_AI_Assisted_SQL/step07_sample_data.py`, `step07b_profile_for_ai.py`, `sql_safety.py` | — | LAB Langkah 1 | internal samples (`outputs/internal/`, not for AI) | `approved_metadata/data_profile_ai_approved.json` | `python 05_AI_Assisted_SQL/step07_sample_data.py --rows 200` · `python 05_AI_Assisted_SQL/step07b_profile_for_ai.py` | EXECUTED (`sampling_report.json`, `profile_summary.json`) |
| 17 | AI access boundary | `ai_workspace/.claude/settings.json`, `ai_workspace/.claudeignore` | — | inspect config | — | deny `.env*`, `outputs/**`, `02_Synthetic_Data/**`, `psql`, `curl`, `python`, WebFetch; allow `approved_metadata/**`, `prompts/**`, write `generated_sql/**` | — | CONFIG EXISTS; enforcement in a live session ILLUSTRATIVE |
| 18–22 | AI SQL generation flow, prompt anatomy, worked example, reusable prompts | `05_AI_Assisted_SQL/prompts/01`–`06`, `17_Praktikum/M2_AI_Assisted_SQL/buat_prompt.py` | prompts 01–06; `latihan/m2_sql_dari_ai.sql` | **M2.2** | prompt built from 3 approved tables (fact_claim, dim_product, dim_date) | participant SQL in `latihan/m2_sql_dari_ai.sql` | `python 17_Praktikum/M2_AI_Assisted_SQL/buat_prompt.py` → `python 17_Praktikum/cek.py M2` | LAB (one recorded trial in LAB.md: qwen/qwen3.8-flash via OpenRouter matched reference 5,842 claims / 684,335,026,000) |
| 23–26 | Human review, 7 classic mistakes, fan-out, validation | `05_AI_Assisted_SQL/sql/wrong_vs_correct/` (14 SQL + `pairs.yaml`), `step06b_validate_sql_pairs.py` | pairs 01–07 | LAB Langkah 3 + **M2.3** | warehouse as `msig_analyst` (READ ONLY snapshot) | `15_Execution_Evidence/05_sql/sql_pairs_validation.md/.json` | `python 05_AI_Assisted_SQL/step06b_validate_sql_pairs.py` | EXECUTED (7/7 PASS) |
| 24–26 | Fix 3 wrong SQL | `17_Praktikum/M2_AI_Assisted_SQL/latihan/` | `m2_perbaiki_02_fanout.sql`, `m2_perbaiki_03_null.sql`, `m2_perbaiki_05_tanggal.sql` (answers in `kunci/`) | **M2.3** | wrong SQL | corrected SQL | `python 17_Praktikum/cek.py M2` | LAB |
| 27–30 | Execution, plans, indexes, benchmark | `05_AI_Assisted_SQL/step06c_benchmark_sql.py` | cases B1, B2, B3, B3b, B4, B5 | trainer demo | bench DB v1/large | `benchmark_results.md/.json`, `plans/*.json` | `python 05_AI_Assisted_SQL/step06c_benchmark_sql.py --runs 5` | EXECUTED (all equivalent; B3 1.03× no gain) |
| 31 | AI-assisted plan reading | `15_Execution_Evidence/05_sql/plans/B2_non_sargable_*.json` | — | discussion | plan JSON | review notes | — | CONCEPT (plans EXECUTED; AI interpretation ILLUSTRATIVE) |
| 31–32 | Optimize with evidence | `17_Praktikum/M2_AI_Assisted_SQL/latihan/m2_optimasi.sql` | non-sargable `updated_at` filter → half-open TIMESTAMPTZ range | **M2.4** | slow SQL | optimized SQL + EXPLAIN ANALYZE before/after | `python 17_Praktikum/cek.py M2` | LAB |
| 32 | Optimized SQL patterns | `M2_Optimized_SQL_Patterns.md` (this package) | from pairs + benchmark | reference | — | — | — | EXECUTED evidence reused |
| 33–34 | Dialects (PostgreSQL / Oracle / BigQuery) | `05_AI_Assisted_SQL/dialects/` | `postgresql_examples.sql`, `oracle_reference.sql`, `bigquery_reference.sql` | discussion | — | `dialect_examples_postgresql.json` | `python 05_AI_Assisted_SQL/step06d_run_dialect_examples.py` | PostgreSQL EXECUTED (9/9 PASS); Oracle & BigQuery REFERENCE ONLY |
| 35 | Engineering workflow + tests | `14_Testing/tests/test_sql_correctness.py`, `test_sql_secure_metadata.py` | — | optional | — | `15_Execution_Evidence/05_sql/pytest_sql.log` | `.venv/bin/python -m pytest 14_Testing/tests/test_sql_*.py` | EXECUTED (23 passed) |
| 36 | Hands-on lab | `17_Praktikum/M2_AI_Assisted_SQL/LAB.md` | all of the above | M2.2, M2.3, M2.4 | — | `cek.py M2` → 9 passed, 0 failed (target) | `python 17_Praktikum/cek.py M2` | LAB (±90 min as written vs 20-min slot — see split below) |

## Lab time split (20-minute slot)

| Min | Who | Activity |
|---|---|---|
| 0–4 | Trainer demo | LAB Langkah 1: run metadata extraction, show `metadata_extraction_report.json` (role, DENIED row access, restricted columns removed) |
| 4–12 | Participants | M2.2: `buat_prompt.py` → paste to AI → save SQL → `cek.py M2` |
| 12–18 | Participants | M2.3: fix **one** wrong SQL (recommended `m2_perbaiki_02_fanout.sql`) |
| 18–20 | Trainer demo | LAB Langkah 3 output + M2.4 assigned as follow-up |

## Prerequisites

- M1 lab finished (warehouse loaded, read-only logins created — see `17_Praktikum/M1_Fundamentals/LAB.md`).
- For the benchmark demo: bench DB created by `03_Database_Setup/step02_create_database_schema.py --reset --bench` and loaded with v1/large (trainer machine only).
- An AI assistant for M2.2 (any provider). Participants paste **only** the generated prompt with approved metadata — never credentials, never raw rows.
