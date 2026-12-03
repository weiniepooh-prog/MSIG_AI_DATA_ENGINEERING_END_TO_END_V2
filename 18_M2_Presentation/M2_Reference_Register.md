# M2 — Reference Register

All external references were opened and checked during preparation (Dec 2026). Project references point to files in `MSIG_AI_DATA_ENGINEERING_END_TO_END_V2` (synthetic, educational simulation).

**Type:** OFFICIAL DOC · STANDARD/FRAMEWORK · PEER-REVIEWED · BOOK · PROJECT

## A. External references

| # | Reference | Type | Used for | Slides |
|---|---|---|---|---|
| R1 | PostgreSQL Global Development Group. *PostgreSQL Documentation — 14.1 Using EXPLAIN*. https://www.postgresql.org/docs/current/using-explain.html | OFFICIAL DOC | EXPLAIN vs EXPLAIN ANALYZE, estimated vs actual rows, reading plan nodes | 6, 28, 31 |
| R2 | PostgreSQL Documentation — *14.2 Statistics Used by the Planner*. https://www.postgresql.org/docs/current/planner-stats.html | OFFICIAL DOC | Why stale statistics mislead the planner; ANALYZE | 27 |
| R3 | PostgreSQL Documentation — *11.1 Indexes: Introduction*. https://www.postgresql.org/docs/current/indexes-intro.html | OFFICIAL DOC | Index benefit and overhead; remove unused indexes | 29 |
| R4 | PostgreSQL Documentation — *11.3 Multicolumn Indexes*. https://www.postgresql.org/docs/current/indexes-multicolumn.html | OFFICIAL DOC | Leading (leftmost) columns most efficient | 29 |
| R5 | SQLAlchemy 2.0 Documentation — *Reflecting Database Objects: Fine Grained Reflection with Inspector*. https://docs.sqlalchemy.org/en/20/core/reflection.html | OFFICIAL DOC | `inspect()`, `get_columns`, `get_foreign_keys`, `get_indexes`… | 14 |
| R6 | Anthropic. *Claude Code — Settings* (permission rules allow/deny, project `.claude/settings.json`). https://code.claude.com/docs/en/settings | OFFICIAL DOC | AI workspace permission boundary | 11, 17 |
| R7 | Anthropic. *Claude Code — Data usage* (runs locally; prompts and model outputs sent over the network, TLS). https://code.claude.com/docs/en/data-usage | OFFICIAL DOC | What leaves the laptop when using an AI coding assistant | 11 |
| R8 | OWASP GenAI Security Project. *LLM02:2025 Sensitive Information Disclosure*. https://genai.owasp.org/llmrisk/llm022025-sensitive-information-disclosure/ | STANDARD/FRAMEWORK | Data sanitization, least privilege for LLM inputs | 17 |
| R9 | Tabassi, E. (2023). *Artificial Intelligence Risk Management Framework (AI RMF 1.0)*. NIST AI 100-1. doi:10.6028/NIST.AI.100-1 | STANDARD/FRAMEWORK | Human oversight and validation of AI output — background reading for the review step (not cited on slides) | — |
| R10 | Oracle. *Oracle Database SQL Tuning Guide*, ch. 6 "Explaining and Displaying Execution Plans" (EXPLAIN PLAN, PLAN_TABLE, DBMS_XPLAN.DISPLAY). https://docs.oracle.com/en/database/oracle/oracle-database/23/tgsql/generating-and-displaying-execution-plans.html | OFFICIAL DOC | Oracle plan inspection | 27, 34 |
| R11 | Oracle. *Oracle Database SQL Language Reference — Nulls* (zero-length character value treated as null). https://docs.oracle.com/en/database/oracle/oracle-database/26/sqlrf/Nulls.html | OFFICIAL DOC | Dialect difference in NULL handling | 33 |
| R12 | Google Cloud. *BigQuery — Optimize query computation* (avoid SELECT *, LIMIT does not reduce data read, partition filters). https://docs.cloud.google.com/bigquery/docs/best-practices-performance-compute | OFFICIAL DOC | Columnar cost model | 34 |
| R13 | Google Cloud. *BigQuery — Introduction to clustered tables* (block pruning). https://docs.cloud.google.com/bigquery/docs/clustered-tables | OFFICIAL DOC | Clustering instead of indexes | 34 |
| R14 | Yu, T. et al. (2018). Spider: A Large-Scale Human-Labeled Dataset for Complex and Cross-Domain Semantic Parsing and Text-to-SQL Task. *EMNLP 2018*, pp. 3911–3921. doi:10.18653/v1/D18-1425 | PEER-REVIEWED | Text-to-SQL benchmarks; why schema knowledge matters | 10 |
| R15 | Li, J. et al. (2023). Can LLM Already Serve as a Database Interface? A BIg Bench for Large-Scale Database Grounded Text-to-SQLs (BIRD). *NeurIPS 2023 Datasets & Benchmarks*. arXiv:2305.03111 | PEER-REVIEWED | Value/knowledge grounding gap in real databases | 10 |
| R16 | Kimball, R. & Ross, M. (2013). *The Data Warehouse Toolkit* (3rd ed.). Wiley. | BOOK | Grain, facts, dimensions | 9 |
| R17 | Reis, J. & Housley, M. (2022). *Fundamentals of Data Engineering*. O'Reilly. | BOOK | SQL in the data engineering lifecycle | 5 |

Usage note: references explain concepts; numbers on slides come only from project evidence (section B), never from these sources.

## B. Project references (existing implementation and evidence)

| # | Project file | Used for | Slides |
|---|---|---|---|
| P1 | `05_AI_Assisted_SQL/README.md` | Secure workflow, human review checklist, commands | 18, 23, 35 |
| P2 | `05_AI_Assisted_SQL/prompts/_common_context.md`, `01`–`06` | Prompt anatomy, business definitions, reusable prompts | 4, 7, 19–22 |
| P3 | `05_AI_Assisted_SQL/ai_workspace/.claude/settings.json`, `.claudeignore`, `README.md` | AI access boundary (config) | 11, 17 |
| P4 | `05_AI_Assisted_SQL/ai_workspace/approved_metadata/` (`database_schema.json/.md`, `table_relationships.json`, `data_profile_ai_approved.json`, `metadata_extraction_report.json`) | Approved metadata, JSON structure, profile | 4, 8, 13–16 |
| P5 | `05_AI_Assisted_SQL/step06_extract_metadata.py`, `step07_sample_data.py`, `step07b_profile_for_ai.py`, `sql_safety.py` | Metadata extraction and privacy controls | 13, 14, 16 |
| P6 | `05_AI_Assisted_SQL/sql/wrong_vs_correct/*.sql`, `pairs.yaml`; `step06b_validate_sql_pairs.py` | Seven classic mistakes | 12, 24, 25 |
| P7 | `15_Execution_Evidence/05_sql/sql_pairs_validation.md/.json` | Validated wrong-vs-correct results (7/7 PASS) | 9, 24, 25, 32 |
| P8 | `05_AI_Assisted_SQL/step06c_benchmark_sql.py`; `15_Execution_Evidence/05_sql/benchmark_results.md/.json`; `plans/*.json` | Benchmark and execution plans | 6, 12, 28–32 |
| P9 | `05_AI_Assisted_SQL/dialects/*`; `step06d_run_dialect_examples.py`; `15_Execution_Evidence/05_sql/dialect_examples_postgresql.json` | Dialects (PostgreSQL executed; Oracle/BigQuery reference only) | 33, 34 |
| P10 | `14_Testing/tests/test_sql_correctness.py`, `test_sql_secure_metadata.py`; `15_Execution_Evidence/05_sql/pytest_sql.log` | Automated SQL validation (23 passed) | 26, 35 |
| P11 | `17_Praktikum/M2_AI_Assisted_SQL/LAB.md`, `buat_prompt.py`, `latihan/*.sql`, `kunci/*.sql`; `17_Praktikum/cek.py` | Hands-on lab | 21, 36 |
| P12 | `01_Architecture/architecture_overview.md`, `01_Architecture/erd.md`; `04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql` | Where SQL fits; relations; data mart | 3, 8, 22 |
| P13 | `PROJECT_STATUS.md` (project root) | Honest status: Claude Code workspace session ILLUSTRATIVE_ONLY | 11, 17 (notes) |
