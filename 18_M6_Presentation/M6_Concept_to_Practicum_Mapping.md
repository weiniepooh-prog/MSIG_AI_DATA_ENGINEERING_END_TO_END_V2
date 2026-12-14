# M6 — Concept-to-Practicum Mapping

This document links each M6 concept to its slide, the existing project files, the lab activity, the verified command (where one exists), the evidence and the honest status. No new application code was created. All paths are relative to the project root.

**Lab guide:** `17_Praktikum/M6_Governance_Security/LAB.md` (≈ 60 min in full; the in-class slot is 15 min).

**Answer keys:** the `kunci/` folder is trainer-only and must not be shown.

## 1. Mapping table

| Concept | Slide(s) | Project folder / file | Lab activity | Command (verified in LAB / README) | Input → Output | Control objective | Status | Evidence | Known limitations |
|---|---|---|---|---|---|---|---|---|---|
| Risk points on the pipeline | 3 | `01_Architecture/data_flow_and_security_boundaries.md`; `09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py` | Discussion | — | — | Identify assets and exposures | Concept on actual architecture | — | — |
| Data classification | 5–7 | `msig_de/contracts.py`; `03_Database_Setup/step03_load_source_data.py`; `governance.column_classification` | Demo 1 | `python 10_AI_Governance_Security/step19_execute_governance_checks.py` | source schema → 117 classified columns | Every column has a tier and a protection rule | TESTED | 117/117 in `governance_check_report.json` | Training classification only |
| Privacy lifecycle, minimization, retention | 8 (notes) | `16_Technical_Documentation/governance_and_security.md`; `10_AI_Governance_Security/step19b_retention_and_backup.py` | Demo (trainer) | `python 10_AI_Governance_Security/step19b_retention_and_backup.py` | DB → dry-run report, backup file | Limit retention; recoverability | DRY RUN (retention); TESTED (restore) | `15_Execution_Evidence/10_governance/retention_backup_*.json` | `pg_dump` needed; YAML note inconsistent |
| Masking / pseudonymization | 8, 14 | `msig_de/security.py`; `03_Database_Setup/sql/07_roles_and_grants.sql` (v_customer_masked) | Demo 2; Latihan M6.4 (homework) | `python 17_Praktikum/cek.py M6` (after editing `latihan/m6_privasi.py`) | raw values → masked / redacted text | Show only what the task needs | TESTED | 0 raw of 50; b***@example.com; 3306 pseudonyms | Raw PII remains in `dim_customer` |
| AI coding assistant data protection | 9 | `05_AI_Assisted_SQL/ai_workspace/.claude/settings.json`; `.claudeignore`; `15_Execution_Evidence/05_sql/metadata_extraction_report.json` | Review evidence | — (M2 extraction already executed) | DB catalogue → approved metadata | No data or secrets to the assistant | TESTED | row access DENIED; leak check CLEAN | Client-side rules |
| LLM sanitization | 10–11, 22 | `msig_de/security.py`; `msig_de/llm.py` | Demo 5 (links to M5) | step19 (sanitizer test); M5 step17 / step18 | raw incident context → sanitized prompt | No PII / secrets / injections reach the LLM | TESTED | redacted=True, flags=2; scenario D | Regex gaps |
| Authentication / authorization, service identities | 12 | `msig_de/db.py`; `13_Infrastructure/native/create_readonly_logins.py` | Discussion | — | — | Separate identity from permission | PARTIAL | code | Owner/admin login |
| RBAC and least privilege | 12–17 | `07_roles_and_grants.sql`; step19 | Demo 3; **Latihan M6.3 (core, in class)** | `python 17_Praktikum/jalankan_sql.py 17_Praktikum/M6_Governance_Security/latihan/m6_role_auditor.sql` then `python 17_Praktikum/cek.py M6` | role design → ALLOWED / DENIED results | Minimum permissions, proven by negative tests | TESTED | 23 privilege tests; checker | No RLS / default privileges |
| Read-only, row vs column, SoD, environments | 18–19 | `PROJECT_STATUS.md` (Supabase blocked) | Discussion | — | — | Confidentiality beyond read-only | Column: TESTED; Row: NOT IMPLEMENTED | — | — |
| Secrets management | 20 | `.env.example`; `16_Technical_Documentation/governance_and_security.md` | Demo 4 | step19 (repo checks) | repository → key scan | No secrets in code or prompts | TESTED (`.env` hygiene); ILLUSTRATIVE (vault) | "no real keys committed" | Never open `.env` in class |
| AI risk lifecycle and register | 21 | — | Discussion; `M6_AI_Risk_Register.md` | — | — | Risk → control → evidence | ILLUSTRATIVE ratings | — | No formal assessment |
| Output validation vs fact verification | 23–24 | `08_AI_Integration/step18_validate_ai_output.py` | Reference to M5 Latihan M5.3 | (M5) | LLM JSON → accept / reject / force review | Safe use of AI output | TESTED | 7 validation cases | Facts need human check |
| Model inventory and approval | 25 | `msig_de/model_registry.py`; `governance.model_registry` | Demo 6 | step19 | registry → ACTIVE / hash checks | Only an approved artifact runs | TESTED | hash match; one ACTIVE | No formal sign-off |
| Fairness | 26 | `msig_de/risk.py`; `msig_de/contracts.py` | Discussion | — | — | Recognise proxy / sensitive features | NOT IMPLEMENTED | — | Do not claim fair / unfair |
| Human oversight | 26 | `governance.human_review`; DAG | Discussion | — | AI output → policy → action | Separate recommendation from decision | TESTED (grants) | "rewrite summary DENIED" | No SLA |
| Audit trail and traceability | 27 | `governance.audit_log`; `governance.llm_interactions` | Demo 7 | step19 writes `audit_log` | checks → audit rows | Prove what happened | EXECUTED | `audit_log` rows; report | Editable; retention undefined |
| Regulations and frameworks | 30 | — | — | — | — | Orientation | — | `M6_Reference_Register.md` | Not legal advice |
| Integrated architecture and scenarios | 31 (+3) | `15_Execution_Evidence/11_scenarios/*.json` | Discussion | — | — | Apply controls end to end | mixed (shown per box) | scenario JSON | — |
| Governance Checklist | 35 | `10_AI_Governance_Security/governance_checklist.yaml`; `outputs/governance_checklist_results.md`; `17_Praktikum/M6_Governance_Security/latihan/m6_governance_checklist.md` | Fill 3 rows (in class); Latihan M6.5 (homework) | — | controls → status + evidence | Official output | — | `M6_Governance_Checklist.md` | Not compliance proof |

## 1b. Pembaruan 13 Des 2026 (edisi ringkas 37 slide)

- Nomor slide di tabel di atas mengikuti deck **37 slide** (EN dan `_ID` identik). Demo: **Demo B** slide 17 (grant kolom), **Demo C** slide 24 (sanitizer/guard/validator, opsional), **Demo A** slide 33 (step19). Knowledge check: slide 32 (jawaban hanya di Trainer guide).
- Konsep baru yang dipetakan: matriks role → skema dari catalog (slide 13; query read-only `has_table_privilege`), `role_session()` (slide 15), SQL yang ditolak `guard()` (slide 19, `12_Application/learning/sqlcheck.py`), output LLM yang ditolak step18 (slide 23), bukan batas keamanan (slide 28), keterbatasan login owner + SET LOCAL ROLE (slide 29).
- Keterbatasan tambahan yang tercatat: 3 tabel `staging.stream_*` tanpa grant; nomor telepon berspasi lolos `sanitize_text()`; 50 human review PENDING, 0 diputuskan.

## 2. 15-minute guided practice plan

| Minute | Activity | Output |
|---|---|---|
| 0–2 | Read Latihan M6.3 | Understand "deny by default" |
| 2–9 | Complete `latihan/m6_role_auditor.sql` | Role `msig_lab_auditor` with minimal USAGE + SELECT |
| 9–12 | Run `jalankan_sql.py` then `cek.py M6` | Checker result (flags over-broad grants) |
| 12–15 | Fill 3 rows of the Governance Checklist | Control, test, evidence, status, residual |
| Homework | Latihan M6.4 (privacy functions), M6.5 (checklist section D) | Checker pass; written reflection |

**Before class (trainer):**
- Run step19 and confirm 36/36 PASS (exit code 5 = a check failed).
- Prepare the step19b demo if `pg_dump` is available.

## 3. Safety rules for the session

- Local training database only.
- Never test production or the Supabase target.
- Do not open, print or project `.env`, credentials, `kunci/` or `02_Synthetic_Data/trainer_only/`.
- Use `REAL_API` LLM mode only with a trainer-provided training key, and always state which mode is in use.
