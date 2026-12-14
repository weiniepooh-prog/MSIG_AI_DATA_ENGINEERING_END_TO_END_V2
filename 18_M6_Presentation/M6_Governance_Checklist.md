# M6 — Governance Checklist for AI-Enhanced Data Engineering Workflows

**Official M6 output.** Applied AI Enterprise Training Program — AI for Data Engineering · MSIG Life × MAXY Academy.

> **Important.**
> - This checklist is a management and engineering tool. It is not a compliance certificate, and **completing it does not prove regulatory compliance.**
> - The completed example in Part B describes the **synthetic training project**. It is **not** MSIG Life's security architecture, governance policy or compliance status.
> - **A control is not effective just because a configuration file exists.** A control may be marked "Implemented and tested" only when a repeatable test has produced retained evidence.

---

## Part A — Reusable template

### A.1 Status values

| Status | Use when |
|---|---|
| Implemented and tested | The control exists, a repeatable test ran, and the evidence is retained |
| Implemented but not tested | The control exists, but no test proves it works |
| Partially implemented | Some of the control exists, or it covers only part of the scope |
| Not implemented | The control does not exist |
| Not applicable | The control does not apply to this AI system (give the reason) |
| Evidence unavailable | The control may exist, but no evidence can be produced |

### A.2 Row structure

| Control ID | Domain | Risk | Control Requirement | Implementation | Test Method | Evidence | Owner | Status | Residual Risk |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |

### A.3 Checklist items by area

Use one row per item that applies.

**O1 AI use case identification**
- [ ] AI system identifier
- [ ] Business purpose
- [ ] Intended use
- [ ] Prohibited use
- [ ] Model or AI service
- [ ] Business owner
- [ ] Technical owner
- [ ] Deployment environment
- [ ] Risk classification

**O2 Data privacy**
- [ ] Data classification completed
- [ ] Sensitive fields identified
- [ ] Data minimization applied
- [ ] Data usage authorization reviewed
- [ ] Masking or sanitization applied where appropriate
- [ ] External AI context approved
- [ ] Data retention requirements identified
- [ ] Data transfer requirements reviewed

**O3 Access control**
- [ ] Authentication configured
- [ ] Authorization configured
- [ ] Roles documented
- [ ] Least privilege applied
- [ ] Service accounts separated
- [ ] Database permissions verified by tests
- [ ] Environment separation implemented
- [ ] Periodic access review defined

**O4 Secrets management**
- [ ] Credentials excluded from source code
- [ ] Secrets excluded from AI prompts
- [ ] Configuration files protected
- [ ] Approved secret storage mechanism used
- [ ] Credential rotation defined
- [ ] Secret access monitored
- [ ] Exposure response procedure defined

**O5 Machine learning governance**
- [ ] Training data documented
- [ ] Feature definitions documented
- [ ] Model version recorded
- [ ] Model evaluation completed
- [ ] Model limitations documented
- [ ] Relevant fairness risks assessed
- [ ] Model approved before deployment
- [ ] Approved artifact used (hash verified)
- [ ] Monitoring and retraining policy defined

**O6 Generative AI security**
- [ ] Approved LLM provider identified
- [ ] AI data handling reviewed
- [ ] Input context minimized
- [ ] Sensitive logs sanitized
- [ ] Prompt injection risks assessed
- [ ] Tool permissions restricted
- [ ] Structured output validation implemented
- [ ] Human review requirements defined
- [ ] External API timeout and failure policies defined

**O7 Decision governance**
- [ ] AI output separated from business decision
- [ ] Decision policy documented
- [ ] Critical quality rules protected
- [ ] High-impact actions require authorization
- [ ] Human review process defined
- [ ] Override and escalation procedures documented

**O8 Auditability**
- [ ] Data lineage documented
- [ ] Model version traceability available
- [ ] AI inference timestamp recorded
- [ ] Validation result recorded
- [ ] Decision and approval recorded where applicable
- [ ] Relevant audit logs protected
- [ ] Evidence retention requirements defined

**O9 Monitoring and incident management**
- [ ] AI operational metrics defined
- [ ] Security events monitored
- [ ] Model performance monitored where feasible
- [ ] Alert ownership defined
- [ ] Incident response procedure documented
- [ ] Recovery and fallback controls defined
- [ ] Risk reassessment scheduled

---

## Part B — Completed example (synthetic training project)

**Scope.**
- Environment: local PostgreSQL 16 training database, with Airflow running locally. The Supabase target is BLOCKED_BY_CREDENTIALS.
- Evidence sources (paths are relative to the project root):
  - `10_AI_Governance_Security/outputs/governance_check_report.json` — 36/36 PASS
  - `10_AI_Governance_Security/governance_checklist.yaml`
  - `15_Execution_Evidence/05_sql/metadata_extraction_report.json`
  - `15_Execution_Evidence/10_governance/retention_backup_*.json`
  - `15_Execution_Evidence/11_scenarios/*.json`

**Owner column.** The owners are *suggested roles* for teaching. The project does not designate owners.

### O1 — AI use case identification

| Control ID | Domain | Risk | Control Requirement | Implementation | Test Method | Evidence | Owner | Status | Residual Risk |
|---|---|---|---|---|---|---|---|---|---|
| UC-01 | AI inventory | Unknown AI systems run unmanaged | List every AI system with its purpose | `governance.model_registry` lists 2 ML models. The DIAGNOSE LLM (OpenRouter) is not in that registry; it appears only in config/docs and `llm_interactions` | Compare the registry with the DAG tasks | registry rows; M5 documentation | Technical owner | Partially implemented | The LLM service and the M2 coding assistant are not in one inventory |
| UC-02 | Intended / prohibited use | Risk score used to decide claims | Document "advisory only — never approve or reject a claim" | Documentation and pipeline design. No automated claim action exists | Code review: no write to claim_status | M5 docs; pipeline code | Business owner | Implemented but not tested | Downstream users may misread the score |
| UC-03 | Risk classification | AI systems not risk-tiered | Assign a risk tier per AI system | Not done | — | — | Risk owner | Not implemented | No formal risk assessment |

### O2 — Data privacy

| Control ID | Domain | Risk | Control Requirement | Implementation | Test Method | Evidence | Owner | Status | Residual Risk |
|---|---|---|---|---|---|---|---|---|---|
| PR-01 | Classification | Sensitive columns are treated as ordinary data | Classify every source column | `msig_de/contracts.py` and `governance.column_classification` | step19: check coverage | 117/117 columns (report) | Data owner | Implemented and tested | Classification is for training data only; no periodic review |
| PR-02 | Masking | Analysts see raw PII | Masked view for analysts | `warehouse.v_customer_masked` (security_barrier) | step19: count raw values in the view | "0 raw of 50" | Data owner / DBA | Implemented and tested | Raw PII still exists in `dim_customer` |
| PR-03 | Pseudonymization | Re-identification of customers | Pseudonymize with a keyed HMAC | `security.pseudonymize` (HMAC-SHA256 + salt) | step19: deterministic token; pseudonym coverage | "PER_2065…", 3306 customers | Data Engineer | Implemented and tested | Still personal data; the salt is in `.env` |
| PR-04 | Minimization for the AI assistant | Data or secrets sent to a coding assistant | Share only approved metadata | `msig_metadata_preparer` (USAGE only), extraction filters | Row-access check; post-export leak check | DENIED ×2; CLEAN; 0 raw records | Data Engineer | Implemented and tested | Client-side deny rules only |
| PR-05 | LLM context sanitization | PII or secrets sent to an external LLM | Sanitize in code before the prompt | `security.py` patterns + size cap + `<untrusted_log>` | step19: sanitizer test | "redacted=True, flags=2" | Data Engineer | Implemented and tested | Regex can miss new formats and free-text names |
| PR-06 | External AI context approval | Unapproved data transfer to a provider | Vendor and data-transfer review | Not in project scope (training key only) | — | — | Privacy / legal | Not implemented | Provider retention is unknown |
| PR-07 | Retention | Data kept longer than needed | Define and enforce retention | step19b retention DRY_RUN; LLM log and audit log retention undefined | Dry run | `retention_backup_*.json` (0 eligible) | Data owner | Partially implemented | Nothing is purged; periods undefined |

### O3 — Access control

| Control ID | Domain | Risk | Control Requirement | Implementation | Test Method | Evidence | Owner | Status | Residual Risk |
|---|---|---|---|---|---|---|---|---|---|
| AC-01 | Least privilege (analyst) | Analyst reads PII | Column grants + masked view | `07_roles_and_grants.sql` | `SET ROLE msig_analyst`; `SELECT email` | "permission denied for table dim_customer" | Data owner | Implemented and tested | Owner/admin login path |
| AC-02 | Task roles | One identity can do everything | 7 task roles, REVOKE ALL first | `07_roles_and_grants.sql` | 23 privilege tests (ALLOWED / DENIED) | report: 23/23 as expected | DBA | Implemented and tested | Roles are NOLOGIN, used via the owner login |
| AC-03 | Service identity separation | Shared admin credentials | One login per service, no owner rights | App: owner login + `SET LOCAL ROLE`. Grafana: separate reader login | Not tested | `db.py`; `create_readonly_logins.py` | Platform | Partially implemented | A coding error can bypass the role |
| AC-04 | Row-level access | Users see records outside their scope | RLS policies where needed | None | — | — | DBA | Not implemented | All rows visible within granted tables |
| AC-05 | Default privileges | New tables are exposed or ungoverned | ALTER DEFAULT PRIVILEGES + review | None | — | — | DBA | Not implemented | New objects need a manual grant review |
| AC-06 | Environment separation | Training touches production | Separate dev/test/prod and credentials | One local database for training | — | PROJECT_STATUS.md | Platform | Not implemented | Acceptable for training only |
| AC-07 | Access review | Stale permissions | Periodic access review | None | — | — | Security | Not implemented | — |

### O4 — Secrets management

| Control ID | Domain | Risk | Control Requirement | Implementation | Test Method | Evidence | Owner | Status | Residual Risk |
|---|---|---|---|---|---|---|---|---|---|
| SEC-01 | No secrets in code | Credentials committed to Git | Keep secrets out of the repository | `.env` gitignored; `.env.example` holds names only | step19: repository checks | "no real keys committed"; "placeholders only" | Developer | Implemented and tested | Local plain-text `.env` file |
| SEC-02 | Secrets in logs | Credentials printed in errors | Hide parameters; sanitize logs | `hide_parameters=True`; structured-log check | step19 log check | "no emails / IDs / API keys" | Developer | Implemented and tested | New log paths are not covered |
| SEC-03 | Enterprise secret backend | Secret exposure at scale; no audit | Secret Manager / Vault with IAM and audit | Documented as ILLUSTRATIVE_ONLY | — | — | Platform | Not implemented | `.env` is plain text with no access log |
| SEC-04 | Rotation and exposure response | Leaked key stays valid | Rotation schedule; revoke-and-rotate procedure | Guidance in documentation ("rotate credentials pasted into chat") | — | governance_and_security.md | Security | Partially implemented | No schedule, no drill |

### O5 — Machine learning governance

| Control ID | Domain | Risk | Control Requirement | Implementation | Test Method | Evidence | Owner | Status | Residual Risk |
|---|---|---|---|---|---|---|---|---|---|
| ML-01 | Model versioning | Unknown model in production | Registry with version and status | `governance.model_registry` | step19: exactly one ACTIVE per model | report PASS | Model owner | Implemented and tested | Registry is editable by an admin |
| ML-02 | Artifact integrity | Tampered or unapproved artifact (pickle risk) | SHA-256 check before load | `model_registry.py` | step19: hash comparison | both artifacts match | Model owner | Implemented and tested | Hash is stored in the same database |
| ML-03 | Approval | Unreviewed model activated | Documented sign-off before ACTIVE | Activation is a script step that writes `audit_log` | — | `audit_log` rows | Model owner | Partially implemented | No independent validation |
| ML-04 | Fairness | Unfair outcomes; proxy bias (`claim_type`) | Segment metrics and fairness assessment | None | — | — | Model owner + compliance | Not implemented | Bias is unknown |
| ML-05 | Monitoring and retraining | Drift goes unnoticed | Drift monitoring and retraining policy | Operational metrics only (M4/M5) | — | — | Model owner | Not implemented | — |

### O6 — Generative AI security

| Control ID | Domain | Risk | Control Requirement | Implementation | Test Method | Evidence | Owner | Status | Residual Risk |
|---|---|---|---|---|---|---|---|---|---|
| GA-01 | Prompt injection | Log content steers the LLM | Filter + wrap + no tools | `security.py`; `llm.py` | Scenario D (REAL_API) | 2 patterns neutralized, VALID | Data Engineer | Implemented and tested | Injection cannot be fully prevented |
| GA-02 | Output validation | Malformed or unsafe output is used | Pydantic schema, policy flags, forced human review | `validate_output` | step18 cases | 7 cases behave as expected | Data Engineer | Implemented and tested | Factual correctness is not checked by code |
| GA-03 | Excessive agency | LLM executes actions | No DB, no tools, no write path | Architecture | Code review | `llm.py` | Technical owner | Implemented but not tested | Future integrations could add tools |
| GA-04 | Failure policy | Outage blocks investigation | Timeout 90 s, 3 attempts, labelled fallback | `llm.py` | Fallback path executed | `llm_interactions` contains FALLBACK rows | Technical owner | Implemented and tested | Mock output is not LLM reasoning |

### O7 — Decision governance

| Control ID | Domain | Risk | Control Requirement | Implementation | Test Method | Evidence | Owner | Status | Residual Risk |
|---|---|---|---|---|---|---|---|---|---|
| DG-01 | Critical rules protected | AI overrides a quality failure | Gate FAIL blocks regardless of the AI result | Deterministic gate policy | Blocked-path scenario (M3/M5) | Scenario evidence; Airflow blocked run | Data owner | Implemented and tested | — |
| DG-02 | Human review | AI advice acted on blindly | Reviewer decides; cannot rewrite AI output | `human_review`; `governance_reviewer` grants | step19: "rewrite summary DENIED" | report | Governance reviewer | Implemented and tested | No SLA or escalation; queue backlog |

### O8 — Auditability

| Control ID | Domain | Risk | Control Requirement | Implementation | Test Method | Evidence | Owner | Status | Residual Risk |
|---|---|---|---|---|---|---|---|---|---|
| AUD-01 | Audit trail | Actions cannot be reconstructed | Record actor, role, action, object, outcome | `governance.audit_log` (governance checks, model activation) | Executed | `audit_log` rows | Security | Implemented but not tested | Not every action is logged; SELECT statements are not logged |
| AUD-02 | Audit log retention and protection | Evidence lost or altered | Retention period; tamper protection | None | — | — | Compliance | Not implemented | Admin can edit or delete |
| AUD-03 | AI traceability | Score cannot be traced to its model | Run → model version/hash → output → validation | `run_id`, registry, `llm_interactions` | Executed in M5 scenarios | scenario JSON | Technical owner | Implemented but not tested | No single lineage view |

### O9 — Monitoring and incident management

| Control ID | Domain | Risk | Control Requirement | Implementation | Test Method | Evidence | Owner | Status | Residual Risk |
|---|---|---|---|---|---|---|---|---|---|
| MI-01 | AI operational metrics | AI failures are invisible | Metrics and alerts for AI tasks | Prometheus/Grafana (M4/M5) | Executed | dashboards and screenshots | Ops | Implemented but not tested | Security events are not monitored |
| MI-02 | Backup and recovery | Data loss | Backup with a verified restore | step19b `pg_dump` + restore test | Restore to a test database; row counts | restore verified (3 tables) | Platform | Implemented and tested | YAML note contradicts the evidence; no schedule |
| MI-03 | Breach response | Late personal-data breach notice | Procedure aligned with UU PDP (3×24 h notice) | None in project | — | — | Privacy / legal | Not implemented | — |

---

## Part C — What is NOT enough for production (discussion, cf. LAB Latihan M6.5 section D)

- An owner/admin application login switching roles in code.
- A `.env` file instead of a secret manager with IAM, audit and rotation.
- No RLS, no default privileges, no access review.
- Retention only as a dry run. Audit logs are unprotected and kept without a defined period.
- No fairness assessment and no formal model sign-off.
- No vendor or data-transfer approval for an external LLM.
- No formal risk assessment.
- No independent assessment of any control.


## Pembaruan 13 Des 2026 (edisi deck 37 slide)

Angka diverifikasi dengan query read-only dan pembacaan kode (lihat `M6_Reference_Register.md` bagian G). Rujukan slide mengikuti deck 37 slide.

| Temuan / keterbatasan | Dampak | Kontrol saat ini | Status | Slide |
|---|---|---|---|---|
| Pipeline & aplikasi login sebagai owner DB (superuser), dipersempit `SET LOCAL ROLE` | Bug atau `get_engine()` langsung membaca semua PII | `role_session()` + allow-list role; uji step19 hanya menguji role tugas | PARTIAL — jalur owner tidak diuji | 15, 29 |
| 3 tabel `staging.stream_*` tanpa grant | Fitur streaming tidak terbaca role tugas (deny by default); grant baru perlu dijalankan ulang | — | Celah konfigurasi | 13 |
| Nomor telepon berspasi tidak diredaksi `sanitize_text()` | PII bisa masuk payload LLM | Minimasi konteks; redaksi regex | PARTIAL | 11 |
| 50 human review PENDING, 0 diputuskan; HUMAN_REVIEW_DECISION = 0 di audit_log | Oversight manusia belum berjalan | Antrean human_review; reviewer tidak bisa menulis ulang ringkasan LLM | EXECUTED tanpa SLA | 26, 27 |
| Validasi output step18: JSON rusak, field hilang, severity tidak valid ditolak; human_review_required=false dipaksa true; saran DROP TABLE ditandai | Format terjaga, isi belum terverifikasi | `validate_output()` + review manusia | TESTED (format) | 23 |
| audit_log & model_registry di DB yang sama | Bukti dapat diubah owner | — | NOT IMPLEMENTED (tamper protection) | 27, 29 |
