# M6 — AI Risk Register (training example)

Applies to the synthetic training project's AI systems:
- **DETECT** — ML batch anomaly detection
- **ENRICH** — ML claim risk classification (advisory)
- **DIAGNOSE** — LLM incident analysis through an external API
- **M2 AI-assisted SQL** — coding assistant

> **ILLUSTRATIVE RATINGS.**
> - All likelihood, impact and rating values below were invented for teaching.
> - The project has **no formal risk assessment**, and these values are **not** MSIG Life ratings.
> - Controls, tests and evidence refer to actual project files where stated. "None" means no such control or evidence exists.

**Scale (illustrative).**
- Likelihood (L) and Impact (I): 1–5.
- Rating = L × I. High ≥ 12 · Medium 6–11 · Low ≤ 5.

**Method.** The steps follow ISO/IEC 23894:2023 — identify → analyse → evaluate → treat → monitor. They are organised by the NIST AI RMF functions MAP / MEASURE / MANAGE.

| ID | AI system | Risk | Cause | Impact on customer / business | L | I | Inherent | Key controls | Test | Evidence | Owner (suggested) | Res. L | Res. I | Residual | Treatment / status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-01 | DIAGNOSE | PII or secrets disclosed to an external LLM provider | Raw logs contain emails, IDs, DSNs, passwords | Personal data breach; credential compromise | 4 | 5 | 20 High | Code sanitization (secret / PII patterns), context minimization, size cap | step19 sanitizer test | "redacted=True, flags=2"; structured logs PII-free | Data Engineer + Privacy | 2 | 4 | 8 Medium | Reduce. Residual: regex gaps, provider retention. Add vendor/DPA review |
| R-02 | DIAGNOSE | Prompt injection through log content (OWASP LLM01) | Untrusted text inside error records | Misleading diagnosis; attempted secret extraction | 3 | 4 | 12 High | Injection filter, `<untrusted_log>` wrapper, no tools / DB, schema validation | Scenario D (REAL_API) | 2 patterns neutralized, VALID | Data Engineer | 2 | 2 | 4 Low | Reduce. Residual: unknown patterns |
| R-03 | DIAGNOSE | Wrong but convincing root cause (LLM09) | Hallucination; partial context | Wrong remediation; wasted time; unsafe change | 4 | 4 | 16 High | Structured output, human_review_required forced, destructive SQL flagged, no auto-action | step18 cases; LAB trial | 7 validation cases; M5 LAB: 6 hypotheses, only the 1st correct, 2 confidently wrong | Governance reviewer | 3 | 3 | 9 Medium | Reduce. Train reviewers; add a review SLA |
| R-04 | DIAGNOSE | AI service unavailable | Provider outage, timeout | Delayed investigation | 3 | 2 | 6 Medium | Timeout 90 s, 3 attempts, labelled OFFLINE_MOCK_FALLBACK, incident kept | Fallback executed | FALLBACK rows in `llm_interactions` | Technical owner | 3 | 1 | 3 Low | Accept |
| R-05 | ENRICH | Risk score used to reject or delay a claim | Misunderstood advisory score | Unfair customer treatment | 3 | 5 | 15 High | Advisory-only design; no write to claim status; documentation | Code review | Pipeline design, M5 docs | Business owner | 2 | 5 | 10 Medium | Reduce. Label scores; train users; policy sign-off |
| R-06 | ENRICH | Bias through a sensitive or proxy feature (`claim_type`, `product_line`) | Feature selection; historical label bias | Unequal treatment of groups | 3 | 4 | 12 High | **None tested.** `income_band` excluded from features | None | None | Model owner + compliance | 3 | 4 | 12 High | **Open.** Fairness / segment analysis required |
| R-07 | ENRICH | Weak or drifting model performance | Synthetic labels; data drift | Misprioritised investigations | 4 | 3 | 12 High | Evaluation at training time; advisory use | Training metrics (M5) | Model evaluation outputs | Model owner | 3 | 2 | 6 Medium | Reduce. Add drift monitoring (not implemented) |
| R-08 | DETECT | Abnormal batch missed (false negative) | Detector threshold; novel pattern | Bad data published | 3 | 4 | 12 High | Deterministic DQ rules stay blocking; statistical detector as fallback | Scenario C (M3/M5) | Scenario evidence | Data owner | 2 | 2 | 4 Low | Reduce |
| R-09 | DETECT | False positives create alert fatigue | Threshold too low | Ignored alerts | 3 | 2 | 6 Medium | Review status PENDING_REVIEW; warning-level alert | Executed | Monitoring dashboards | Ops | 3 | 2 | 6 Medium | Accept / tune |
| R-10 | Model artifacts | Tampered or unapproved model loaded (pickle executes code) | Artifact replaced; wrong version | Integrity loss; code execution | 2 | 5 | 10 Medium | Registry, one ACTIVE, SHA-256 check, fail-closed | step19 hash and ACTIVE tests | Both artifacts match | Model owner | 1 | 5 | 5 Low | Reduce. Residual: admin can alter registry and hash |
| R-11 | M2 AI-assisted SQL | Data or secrets exposed to the coding assistant | Assistant reads `.env` / data; user pastes values | Data leakage to provider | 4 | 5 | 20 High | Metadata-only extraction (USAGE role), deny rules, `.claudeignore`, leak check | Extraction report | Row access DENIED; leak check CLEAN; 0 raw records | Data Engineer | 2 | 5 | 10 Medium | Reduce. Residual: client-side rules; human paste |
| R-12 | M2 AI-assisted SQL | Generated SQL is wrong or unsafe (wrong join, destructive statement) | Hallucination; incomplete metadata | Wrong figures; data change | 3 | 4 | 12 High | Human review, testing, least-privilege execution roles (M2) | M2 review practice | M2 materials | Data Engineer | 2 | 3 | 6 Medium | Reduce |
| R-13 | All | No audit trail to reconstruct AI actions | Incomplete logging; editable logs | Cannot prove what happened | 3 | 4 | 12 High | `audit_log`, `llm_interactions`, `model_registry`, run_id | Executed | `audit_log` rows | Security | 3 | 3 | 9 Medium | Reduce. Define retention; protect logs |
| R-14 | All | Over-privileged database login used by the application | Owner/admin login + SET LOCAL ROLE | Full data exposure on a coding error | 3 | 5 | 15 High | Task roles, allow-list in `role_session` | 23 privilege tests (roles only) | report | DBA / Platform | 3 | 4 | 12 High | **Open.** One login per service in production |

## Heatmap summary (illustrative)

- **Residual High:** R-06 (fairness untested) and R-14 (owner login).
- **Residual Medium:** R-01, R-03, R-05, R-07, R-09, R-11, R-12, R-13.
- **Residual Low:** R-02, R-04, R-08, R-10.

## Review triggers

Re-assess the register whenever:
- a model version changes;
- a new feature, data source or LLM provider is added;
- an AI output is used for a new decision;
- an incident or near-miss involves an AI component;
- there is a regulatory change;
- at least every scheduled governance review.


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
