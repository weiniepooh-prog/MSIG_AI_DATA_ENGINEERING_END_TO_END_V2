# M6 — Reference Register

**Verification date:** 3 December 2026. Sources were checked online at official or primary locations where possible.

> Regulatory items are **orientation only, not legal advice**. Article numbers and current status must be confirmed by legal / compliance before they are used for decisions. The deck cites no article numbers except where shown below.

## A. Indonesian law and OJK

| # | Reference | What it is used for in M6 | Verified source | Applicability note |
|---|---|---|---|---|
| A1 | Undang-Undang RI No. 27 Tahun 2022 tentang Pelindungan Data Pribadi (enacted 17 Oct 2022) | Personal vs specific personal data. Health data is specific personal data (Pasal 4). Written breach notice to data subjects and the institution within 3×24 h | JDIH Komdigi (jdih.komdigi.go.id, produk hukum id 832); JDIH Kemenkeu PDF; Wikisource text of Pasal 4; hukumonline commentary (3×24 h) | Applies to personal data controllers, including insurers. The Constitutional Court annotation (2025) records a ruling on Pasal 53(1) — not used in the deck |
| A2 | POJK No. 4/POJK.05/2021 — Penerapan Manajemen Risiko dalam Penggunaan Teknologi Informasi oleh Lembaga Jasa Keuangan Nonbank (in force 17 Mar 2021) | IT risk management for non-bank financial institutions, including insurance | ojk.go.id regulation page; peraturan.bpk.go.id/Details/227125; peraturan.go.id | Applies to insurance (LJKNB). Check for later amendments before use |
| A3 | SEOJK No. 22/SEOJK.05/2021 (in force 24 Aug 2021) | Implementing circular for POJK 4/2021 | ojk.go.id (SubSektor includes Asuransi) | Insurance-applicable |
| A4 | POJK No. 22 Tahun 2023 — Pelindungan Konsumen dan Masyarakat di Sektor Jasa Keuangan (in force 22 Dec 2023; replaces POJK 6/POJK.07/2022) | Consumer protection principles, incl. protection of consumer assets, privacy and data; fair treatment | ojk.go.id regulation page and abstract; peraturan.go.id | Applies to financial service providers (PUJK), incl. insurers |
| A5 | OJK — Tata Kelola Kecerdasan Artifisial Perbankan Indonesia (launched 29 Apr 2025) | Shown only as a banking reference | ojk.go.id publication and press release SP 67/GKPB/OJK/IV/2025 | **Banking only** — not binding on insurance; reference practice |

## B. International frameworks and standards

| # | Reference | Use in M6 | Verified source | Note |
|---|---|---|---|---|
| B1 | NIST (2023). Artificial Intelligence Risk Management Framework (AI RMF 1.0), NIST AI 100-1. doi:10.6028/NIST.AI.100-1 | GOVERN / MAP / MEASURE / MANAGE; trustworthy characteristics; human oversight | nist.gov (verified in M5) | Voluntary |
| B2 | NIST (2024). AI RMF: Generative AI Profile, NIST AI 600-1 (26 Jul 2024) | GenAI-specific risks (data privacy, information integrity) | nist.gov (verified in M5) | Voluntary |
| B3 | ISO/IEC 27001:2022 — Information security management systems — Requirements (Edition 3, 2022-10) | ISMS, risk assessment and treatment, performance evaluation | iso.org/standard/27001 (82875) | Certification covers the management system, not each AI model |
| B4 | ISO/IEC 42001:2023 — Artificial intelligence — Management system (Edition 1, 2023-12) | AI management system (AIMS) | iso.org/standard/42001 (81230) | Management system standard |
| B5 | ISO/IEC 23894:2023 — Artificial intelligence — Guidance on risk management (Edition 1, 2023-02) | AI risk process for the register | iso.org/standard/77304 | Guidance; used with ISO 31000 |
| B6 | OWASP Top 10 for LLM Applications 2025 — LLM01 Prompt Injection, LLM02 Sensitive Information Disclosure, LLM03 Supply Chain, LLM04 Data and Model Poisoning, LLM05 Improper Output Handling, LLM06 Excessive Agency, LLM09 Misinformation | GenAI threat names | genai.owasp.org (verified in M5) | Community guidance |

## C. Technical documentation

| # | Reference | Use in M6 | Verified source |
|---|---|---|---|
| C1 | PostgreSQL docs — GRANT (column privileges); Privileges; Row Security Policies | Column-level grants; superusers and BYPASSRLS roles always bypass RLS; table owners normally bypass it unless FORCE ROW LEVEL SECURITY is set | postgresql.org/docs (sql-grant, ddl-rowsecurity) |
| C2 | Supabase docs — Row Level Security; Securing your data | service_role / secret keys bypass RLS (backend only); policies do not remove grants | supabase.com/docs/guides/database/postgres/row-level-security; /guides/database/secure-data |
| C3 | Apache Airflow docs — Secrets backend | Search order: alternative backend → environment variables → metastore; `[secrets] backend`; CloudSecretManagerBackend; VaultBackend | airflow.apache.org/docs (security/secrets/secrets-backend) |
| C4 | Google Cloud Secret Manager docs; HashiCorp Vault docs | Enterprise secret management concepts (IAM, audit, versions, rotation) | cloud.google.com/secret-manager/docs; developer.hashicorp.com/vault/docs — named as reference products, not configured in the project |
| C5 | joblib docs — Persistence (security warning) | `joblib.load` relies on pickle and can execute arbitrary code; never load untrusted files | joblib.readthedocs.io (persistence; joblib.load) |
| C6 | scikit-learn — Model persistence | Security and maintainability limits of pickle | scikit-learn.org |
| C7 | Claude Code documentation — settings and permissions | Deny/allow tool rules in `.claude/settings.json` are client-side permissions | docs.claude.com (verified in M2 context) |

## D. Project sources (read-only inventory; no code modified)

| Path | Facts used |
|---|---|
| `10_AI_Governance_Security/README.md`, `step19_execute_governance_checks.py`, `step19b_retention_and_backup.py`, `governance_checklist.yaml`, `outputs/governance_check_report.json`, `outputs/governance_checklist_results.md` | 36/36 PASS; check list; statuses; exit 5 |
| `03_Database_Setup/sql/06_governance_tables.sql`, `07_roles_and_grants.sql` | Governance tables; 7 roles; grants; masked views; no RLS / default privileges |
| `msig_de/contracts.py`, `msig_de/security.py`, `msig_de/db.py`, `msig_de/model_registry.py`, `msig_de/llm.py` | Classification; protection functions; role session; registry; LLM safety |
| `03_Database_Setup/step03_load_source_data.py` | Protection rule and AI flags |
| `05_AI_Assisted_SQL/ai_workspace/.claude/settings.json`, `.claudeignore` | AI workspace permissions |
| `13_Infrastructure/native/create_readonly_logins.py` | Grafana reader login |
| `.env.example` | Variable names only (values never read) |
| `15_Execution_Evidence/05_sql/metadata_extraction_report.json`, `10_governance/retention_backup_*.json`, `11_scenarios/*.json` | Extraction, retention / backup, scenario evidence |
| `16_Technical_Documentation/governance_and_security.md`, `PROJECT_STATUS.md` | Controls overview; Supabase BLOCKED_BY_CREDENTIALS |
| `17_Praktikum/M6_Governance_Security/LAB.md` and `latihan/` | Lab steps and commands |

## E. Items deliberately not cited

- No specific UU PDP article numbers beyond Pasal 4, and no sanction amounts.
- No POJK article numbers.
- No claim that any project control satisfies a regulation.
- No banking regulation applied to insurance.
- No draft guidance (for example, implementing government regulations still in draft) treated as binding.

## F. Slide usage and verification status

| Ref | Slides | Verification status | Type |
|---|---|---|---|
| A1 UU 27/2022 | 8, 27, 35 (+ notes 6, 7) | Verified — official JDIH text; 3×24 h via legal commentary, confirm article with legal | Binding law |
| A2 POJK 4/POJK.05/2021 | 27, 35 | Verified — ojk.go.id / BPK; amendment status to confirm | Binding regulation (non-bank, incl. insurance) |
| A3 SEOJK 22/SEOJK.05/2021 | 27 | Verified — ojk.go.id | Official circular |
| A4 POJK 22/2023 | 27, 35 | Verified — ojk.go.id; principles via legal commentary | Binding regulation |
| A5 OJK AI governance (banking) | 27 | Verified — ojk.go.id publication page | Official guidance, banking only |
| B1 NIST AI 100-1 | 4, 5, 18, 23, 24, 27, 35 | Verified (M5) | Voluntary framework |
| B2 NIST AI 600-1 | 18, 20, 27 | Verified (M5) | Voluntary profile |
| B3 ISO/IEC 27001:2022 | 5, 26, 27, 35 | Verified — iso.org catalogue (title, edition) | Voluntary standard |
| B4 ISO/IEC 42001:2023 | 4, 27, 35 | Verified — iso.org catalogue | Voluntary standard |
| B5 ISO/IEC 23894:2023 | 18, 19, 27, 35 | Verified — iso.org catalogue | Voluntary guidance |
| B6 OWASP LLM 2025 | 11, 20, 21, 35 | Verified (M5) — category names current for 2025 list | Community guidance |
| C1 PostgreSQL docs | 12, 13, 15 | Verified — official docs | Vendor documentation |
| C2 Supabase docs | 15 | Verified — official docs | Vendor documentation |
| C3 Airflow secrets backend | 17 | Verified — official docs | Vendor documentation |
| C4 Secret Manager / Vault | 16, 17 | Named as reference products; not configured | Vendor documentation (conceptual) |
| C5 joblib persistence warning | 22 | Verified — official docs | Library documentation |
| C6 scikit-learn persistence | 22 | Verified — official docs | Library documentation |
| C7 Claude Code settings / permissions | 10 | Verified in M2 work; recheck before delivery as product docs change | Vendor documentation |
| D Project files | 3, 6–17, 19–26, 28–32 | Read-only inventory of the project; numbers copied from execution artifacts | Training project evidence |
