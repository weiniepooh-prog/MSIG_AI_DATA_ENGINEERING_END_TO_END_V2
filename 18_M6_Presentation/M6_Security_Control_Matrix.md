# M6 — Security Control Matrix (training project)

The matrix maps each control in the synthetic training project to the pipeline stage it protects, the pillar it serves, how it is enforced, its test, its evidence and its status. The status values come from the project's `governance_checklist.yaml` vocabulary, extended with M6 categories:

- **TESTED** = IMPLEMENTED_AND_TESTED
- **EXECUTED** = IMPLEMENTED_AND_EXECUTED (ran, but no pass/fail test)
- **PARTIAL**
- **DRY RUN**
- **ILLUSTRATIVE** = ILLUSTRATIVE_ONLY
- **NOT IMPLEMENTED**
- **NO EVIDENCE**

> This is not MSIG Life's security architecture. The framework column is orientation only — it is not an assessed compliance mapping.

## 1. Control matrix

| # | Control | Pillar | Pipeline stage | Enforcement point (file / object) | Protects | Test | Expected result | Actual result | Evidence | Owner (suggested) | Status | Residual risk | Framework orientation |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C-01 | Column classification (117 cols, tiers + tags, protection rule, AI flags) | Privacy | Source → all | `msig_de/contracts.py`; `governance.column_classification` | All personal / sensitive fields | Coverage check | 117/117 classified | 117/117 PASS | 117/117 (report) | Data owner | TESTED | No periodic review | UU PDP (personal / specific data); NIST MAP |
| C-02 | Masked analyst view | Privacy | Warehouse | `warehouse.v_customer_masked` (security_barrier) | Name, email, phone | Raw-value count | 0 raw values | 0 raw of 50 PASS | 0 raw of 50 | Data owner / DBA | TESTED | Raw PII remains in table | ISO/IEC 27001 |
| C-03 | Keyed pseudonymization (HMAC-SHA256) | Privacy | Transform | `msig_de/security.py` `pseudonymize` | Customer identity in warehouse | Determinism; coverage | same input → same token; all customers pseudonymised | PER_… deterministic; 3306 PASS | PER_…; 3306 customers | Data Engineer | TESTED | Still personal data; salt in `.env` | UU PDP |
| C-04 | Generalization (age_band, diagnosis_group) | Privacy | Transform | load / transform steps | DOB, diagnosis detail | — | — (no test defined) | not tested | governance_and_security.md | Data Engineer | EXECUTED | — | — |
| C-05 | AI profiling aggregation + rare-value suppression (k = 10) | Privacy | AI context prep | `step07b_profile_for_ai.py` | Re-identification in AI context | — | — (no test defined) | not tested | documentation | Data Engineer | EXECUTED | — | NIST AI 600-1 (data privacy) |
| C-06 | Metadata-only extraction for the AI assistant | Privacy / Access | M2 AI-assisted SQL | `msig_metadata_preparer`; extraction script | Data rows, comments, restricted cols, host / DB name | Row access check; leak check | rows DENIED; leak check CLEAN | DENIED ×2; CLEAN | DENIED ×2; CLEAN; 0 raw | Data Engineer | TESTED | Human paste of data | OWASP LLM02 |
| C-07 | AI workspace tool permissions | Access | M2 AI-assisted SQL | `ai_workspace/.claude/settings.json`; `.claudeignore` | `.env`, data, runtime; network and shell tools | — (config review) | — (no test defined) | not tested | file exists | Developer | PARTIAL | Client-side, user-modifiable — not OS isolation | OWASP LLM06 |
| C-08 | LLM context sanitization (secret, PII, injection, size cap, wrapper) | Privacy / AI risk | DIAGNOSE | `msig_de/security.py`; `msig_de/llm.py` | Secrets, PII, prompt integrity | Sanitizer test; scenario D | secrets/PII redacted; injections neutralised | redacted=True, flags=2; 2 patterns neutralised | redacted=True, flags=2; 2 patterns neutralized | Data Engineer | TESTED | Regex gaps | OWASP LLM01, LLM02 |
| C-09 | Seven task roles, REVOKE ALL, column grants | Access | All DB stages | `03_Database_Setup/sql/07_roles_and_grants.sql` | Schema / table / column access | 23 privilege tests | each operation ALLOWED/DENIED as designed | 23/23 as expected | all as expected | DBA | TESTED | Used via owner login | POJK 4/POJK.05/2021 (IT risk); ISO/IEC 27001 |
| C-10 | Role session switching with allow-list | Access | Application | `msig_de/db.py` `role_session` | Task isolation | Indirect (privilege tests) | — (no test defined) | not tested | — | Platform | PARTIAL | Owner/admin login; code error bypass | — |
| C-11 | Separate Grafana read-only login | Access | Monitoring | `13_Infrastructure/native/create_readonly_logins.py` | Monitoring data only | — | — (no test defined) | not tested | script | Platform | EXECUTED | — | — |
| C-12 | Row-level security | Access | Warehouse / API | — | Row scope | — | — (no test defined) | — | — | DBA | NOT IMPLEMENTED | All rows visible within grants | — |
| C-13 | Default privileges for new objects | Access | All | — | New tables | — | — (no test defined) | — | — | DBA | NOT IMPLEMENTED | Manual review needed | — |
| C-14 | Environment separation | Access | All | — | Production data | — | — (no test defined) | — | single local DB | Platform | NOT IMPLEMENTED | Training only | — |
| C-15 | `.env` gitignored, chmod 600; `.env.example` placeholders | Secrets | Config | repository; `.gitignore` | Credentials, salt, API keys | Repo checks | no real keys; placeholders only | PASS | no real keys; placeholders only | Developer | TESTED | Plain text on disk | ISO/IEC 27001 |
| C-16 | `hide_parameters=True`; PII-free structured logs | Secrets / Privacy | Logging | SQLAlchemy engine; logging | Values in error messages | Log check | no emails/IDs/keys in logs | PASS | no emails / IDs / keys | Developer | TESTED | New log paths | OWASP LLM02 |
| C-17 | Airflow connections via `AIRFLOW_CONN_*` env vars | Secrets | Orchestration | Airflow environment | DB credentials | — | — (no test defined) | not tested | configuration | Platform | EXECUTED | No access audit | — |
| C-18 | Enterprise secrets backend (Secret Manager / Vault) | Secrets | Orchestration | `[secrets] backend` — not configured | Credentials at scale | — | — (no test defined) | — | — | Platform | ILLUSTRATIVE | — | ISO/IEC 27001 |
| C-19 | TLS to database; encryption at rest | Secrets / Privacy | Transport / storage | — | Data in transit / at rest | — | — (no test defined) | not tested | none locally | Platform | NO EVIDENCE | — | ISO/IEC 27001 |
| C-20 | HTTPS to LLM API | Secrets / Privacy | DIAGNOSE | `msig_de/llm.py` (provider endpoint) | Prompt in transit | — | — (no test defined) | not tested | executed calls | Technical owner | EXECUTED | Provider-side handling | — |
| C-21 | Model registry, exactly one ACTIVE | AI risk | ENRICH / DETECT | `governance.model_registry`; `msig_de/model_registry.py` | Model version integrity | ACTIVE check | exactly one ACTIVE per model | PASS | PASS | Model owner | TESTED | Admin can edit | NIST GOVERN; ISO/IEC 42001 |
| C-22 | Artifact SHA-256 check, fail-closed | AI risk | Model load | `model_registry.py` | Artifact tampering (pickle) | Hash check | hash equal to registry | both match | both match | Model owner | TESTED | Hash stored in same DB | OWASP LLM03 / LLM04 (supply chain, poisoning) |
| C-23 | Activation writes `audit_log` | Audit | Model approval | `model_registry.activate` | Traceability | — | — (no test defined) | not tested | `audit_log` rows | Model owner | EXECUTED | No formal sign-off | NIST GOVERN |
| C-24 | LLM output validation (pydantic schema, policy flags, forced review) | AI risk | DIAGNOSE | `08_AI_Integration/step18_validate_ai_output.py`; `llm.py` | Downstream misuse of output | 7 validation cases | invalid output rejected; review forced | 7 cases as expected | as expected | Data Engineer | TESTED | Factual correctness unchecked | OWASP LLM05, LLM09 |
| C-25 | No LLM tools / DB / write path | AI risk | DIAGNOSE | architecture | Excessive agency | Code review | — (no test defined) | not tested | — | Technical owner | EXECUTED | Future changes | OWASP LLM06 |
| C-26 | LLM failure policy (90 s timeout, 3 attempts, labelled fallback) | AI risk | DIAGNOSE | `llm.py` | Availability | Fallback executed | labelled fallback after 3 attempts | FALLBACK rows recorded | FALLBACK rows | Technical owner | TESTED | Mock is not reasoning | NIST MANAGE |
| C-27 | Deterministic quality gate (critical rules block) | Decision | Gate | pipeline policy; DAG branch | AI override of quality | Blocked-path scenario | publication BLOCKED on critical fail | blocked run observed | blocked run evidence | Data owner | TESTED | — | NIST MANAGE |
| C-28 | Advisory-only risk score | Decision | ENRICH → warehouse | pipeline design | Automated claim decisions | Code review | — (no test defined) | not tested | — | Business owner | EXECUTED | Misreading by users | POJK 22/2023 (fair treatment) |
| C-29 | Human review with restricted reviewer grants | Decision | DIAGNOSE / DETECT | `governance.human_review`; `governance_reviewer` grants | Integrity of AI output vs decision | "rewrite summary DENIED" | review decision ALLOWED; summary rewrite DENIED | PASS | report | Governance reviewer | TESTED | No SLA / escalation | NIST MANAGE |
| C-30 | Audit log | Audit | All | `governance.audit_log` | Accountability | — | — (no test defined) | not tested | rows from step19, activation | Security | EXECUTED | Editable; retention undefined | ISO/IEC 27001 |
| C-31 | LLM interaction log | Audit | DIAGNOSE | `governance.llm_interactions` | Traceability of AI calls | — | — (no test defined) | not tested | rows (REAL_API / MOCK / FALLBACK) | Security | EXECUTED | Contains prompts → restricted to roles; retention undefined | — |
| C-32 | Monitoring metrics and alerts | Monitoring | All | Prometheus / Grafana (M4 / M5) | Operational visibility | — | — (no test defined) | not tested | dashboards | Ops | EXECUTED | No security event monitoring | — |
| C-33 | Retention purge | Privacy | Storage | `step19b_retention_and_backup.py` | Over-retention | Dry run | eligible rows reported, none deleted | 0 eligible (dry run) | 0 eligible | Data owner | DRY RUN | Nothing purged | UU PDP |
| C-34 | Backup + verified restore | Availability | Storage | `step19b` (`pg_dump` / `pg_restore`) | Data loss | Restore to test DB | restored row counts identical | identical (3 tables) | identical counts (3 tables) | Platform | TESTED | YAML note inconsistent; no schedule | POJK 4/POJK.05/2021 |
| C-35 | Fairness / segment analysis | AI risk | ENRICH | — | Unfair outcomes | — | — (no test defined) | — | — | Model owner + compliance | NOT IMPLEMENTED | Bias unknown | NIST MEASURE |
| C-36 | Formal risk assessment | Governance | All | — | Unmanaged risk | — | — (no test defined) | — | — | Risk owner | NOT IMPLEMENTED | — | ISO/IEC 23894 |

## 2. Matriks izin AKTUAL dari catalog (query read-only, 13 Des 2026) — dipakai di slide 13

Sumber: `has_table_privilege` / `has_schema_privilege` / `has_column_privilege` pada `information_schema` (SELECT saja). R = SELECT · RW = + INSERT/UPDATE/DELETE · INS/UPD = hanya insert/update · n/N = objek yang diberi / total objek di skema · kolom = grant level kolom · – = tidak ada.

| Role (msig_…) | source | staging | warehouse | monitoring | governance |
|---|---|---|---|---|---|
| source_reader | R 13/13 | – | – | – | – |
| staging_processor | R 13/13 | RW 25/28 | R 13/13 | RW 11/12 | R 2 · INS 3 |
| publisher | – | R 25/28 | RW 13/13 | RW 11/12 | – |
| analyst | – | – | R 12/13 + 11 kolom dim_customer | – | – |
| monitoring_viewer | – | – | – | R 12/12 | 5 kolom human_review |
| governance_reviewer | – | R 1/28 + UPD | – | R 12/12 + UPD | R 5/5 · INS |
| metadata_preparer | USAGE saja | – | USAGE saja | – | – |
| grafana_reader (LOGIN, anggota monitoring_viewer) | – | – | – | R 12/12 | 5 kolom human_review |
| Login aplikasi/pipeline | owner DB (superuser di mesin build) — semua, dipersempit via `SET LOCAL ROLE` | | | | |

Temuan catalog:
- Analis **tidak** dapat membaca 9 dari 20 kolom `warehouse.dim_customer`: full_name, email, phone_number, customer_code, customer_id, is_duplicate_suspect, source_updated_at, loaded_run_id, loaded_at.
- Tiga tabel `staging.stream_*` **tanpa grant** untuk role mana pun (deny by default; akan tetap begitu sampai grant dijalankan ulang). Penyebab: tidak ada `ALTER DEFAULT PRIVILEGES`.
- `income_band` ber-tag SENSITIVE tetapi termasuk kolom yang di-grant ke analis — keputusan yang perlu didokumentasikan pemilik data.
- Hasil uji perilaku (step19): 23/23 uji privilege sesuai desain (10 ALLOWED, 13 DENIED); 36/36 cek PASS.

## 2b. Matriks desain (from `07_roles_and_grants.sql`)

| Role / login | Type | source | staging | warehouse | monitoring | governance |
|---|---|---|---|---|---|---|
| msig_source_reader | NOLOGIN role | SELECT | — | — | — | — |
| msig_staging_processor | NOLOGIN role | SELECT | CRUD + TRUNCATE | SELECT | CRUD | SELECT model_registry, column_classification; INSERT audit_log, human_review, llm_interactions |
| msig_publisher | NOLOGIN role | — | SELECT | CRUD | CRUD | — |
| msig_analyst | NOLOGIN role | — | — | SELECT listed tables / marts; column-level dim_customer; masked views | — | — |
| msig_monitoring_viewer | NOLOGIN role | — | v_quarantine_counts (aggregate) | — | SELECT | human_review (5 columns) |
| msig_governance_reviewer | NOLOGIN role | — | SELECT + UPDATE(review_status, resolved_at) on quarantine | — | SELECT; UPDATE(review_status) anomaly_results; UPDATE(status, resolved_at) incidents | SELECT; UPDATE(status, reviewer, decision_notes, decided_at) human_review; INSERT audit_log |
| msig_metadata_preparer | NOLOGIN role | USAGE | — | USAGE | — | — |
| msig_grafana_reader | LOGIN (limit 5) | inherits msig_monitoring_viewer | | | | |
| Application login | Owner / admin | all (switches via SET LOCAL ROLE) | | | | |

**Note.** Section 1 describes the governance_reviewer and monitoring_viewer grants at the level stated in the SQL inventory. Re-read the SQL file before using this table as a reference for a specific object.

## 2c. Bukan batas keamanan (slide 28) dan keterbatasan yang diketahui (slide 29)

| Kontrol | Peran sebenarnya | Mengapa bukan batas | Batas nyata |
|---|---|---|---|
| Folder isolation (`ai_workspace/.claude/settings.json`, `.claudeignore`) | Mencegah asisten membaca rahasia secara tidak sengaja | Izin alat sisi klien; proses lain milik user OS yang sama tetap bisa membaca | Role `msig_metadata_preparer` tanpa SELECT; folder tidak berisi data sensitif |
| UI hiding (Streamlit Participant Preview) | Tampilan mengajar yang bersih | Hanya tampilan; login DB aplikasi tetap owner | Paket peserta tanpa `kunci/`; auth trainer sisi server (PBKDF2 `MSIG_TRAINER_PASSWORD_HASH` atau `MSIG_TRAINER_LOCAL` di loopback); GRANT |
| Prompt instruction (`SYSTEM_PROMPT`) | Mengarahkan model | Model masih bisa menuruti teks injeksi; data sudah terkirim | Sanitasi di kode, LLM tanpa tools/DB, validasi skema, review manusia |

Keterbatasan: (1) login owner + `SET LOCAL ROLE`; (2) panggilan `get_engine()` langsung (model_registry, runtime, incidents, simulator, pipeline, training_tasks) berjalan dengan hak owner; (3) `RESET ROLE` hanya diblokir `guard()` di Streamlit; (4) audit_log dan model_registry di DB yang sama dapat diubah owner; (5) tanpa RLS dan default privileges.

## 3. Trust boundaries

1. **Human ↔ database.** Authenticated login; authorization via roles.
2. **Application ↔ database.** Owner login narrowed to task roles. This is the weakest boundary.
3. **Internal ↔ external LLM provider (HTTPS).** Only sanitized, minimized context may cross it.
4. **Internal data ↔ AI coding assistant.** Only approved metadata may cross it.
5. **AI output ↔ business action.** Policy and human review sit in between.
