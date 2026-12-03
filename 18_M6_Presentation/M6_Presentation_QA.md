# M6 — Presentation Quality Assurance

**Deck:** `M6_AI_Governance_and_Security_MSIG.pptx` — 35 slides (34 CORE + 1 OPTIONAL_REFERENCE), 16:9, 90 minutes.
**QA date:** 3 December 2026.

## 1. Technical checks

| Check | Result |
|---|---|
| Built from a structured pptxgenjs deck (theme, layouts, sections) | ✓ |
| Package validation (`validate.py`) | ✓ All validations PASSED |
| Slide count within limits (25–35 preferred, max 50) | ✓ 35 |
| Every slide has detailed Indonesian speaker notes | ✓ All 35 (none under 200 characters) |
| Time plan sums to 90 min, with 15 min guided practice | ✓ 90 (context 8 · privacy 15 · access 12 · secrets 8 · AI risk 12 · ML gov. 8 · audit 7 · practice 15 · checklist/KC 5) |
| Editable shapes and tables (no images of diagrams) | ✓ All diagrams are native shapes and tables. No screenshots were used — none of the available evidence screenshots shows a security test |
| Rendered and visually inspected every slide (LibreOffice → PDF → JPEG) | ✓ Two review rounds |

## 2. Visual QA — issues found and fixed

| Slide | Issue | Fix |
|---|---|---|
| 3 | Risk labels pushed to the bottom of their boxes (margin order) | Separate text boxes beside the number markers |
| 4, 7, 12, 15, 27, 29, 32, 33 | Titles wrapped to two lines | Titles shortened |
| 4 | Venn labels crossed the circle edges | Labels moved inward |
| 5 | Triangle shape name invalid; corner letters touched the edges | ISOSCELES_TRIANGLE; letters repositioned |
| 9 | Warehouse column line wrapped | Shortened to `age_band` |
| 10 | "approved metadata" label collided with the arrow | Merged into the trust-boundary caption |
| 16 | ILLUSTRATIVE badge overlapped the ENTERPRISE label | Merged into the label |
| 17 | Status badges overlapped the next row | Row spacing increased |
| 19 | Heatmap markers overlapped; deck IDs and ratings differed from the risk register | IDs and ratings aligned with `M6_AI_Risk_Register.md`; marker offset |
| 20 | Defence layer 7 hidden behind the residual box; citation overlap | Layer heights reduced; boxes resized |
| 28 | Legend badges overlapped the takeaway bar | Legend moved to one row |
| 30, 31 | Command lines wrapped or clipped | Comments shortened; font adjusted |

**Font sizes.**
- Body text is mostly 12–15 pt; takeaways are 15 pt.
- Footer, source lines, status badges and code are 10–11 pt; heatmap markers are 9 pt.
- These are below the master prompt's preferred 14–16 pt for technical labels. This is a deliberate density trade-off for matrix and table slides. Recommended: present the RBAC and checklist slides with the zoom tool, or share the markdown deliverables.

## 3. Security and privacy QA

| Check | Result |
|---|---|
| No real secrets, keys, passwords or connection strings in slides, notes or documents | ✓ Pattern scan clean. Only placeholders (`<password>`, `[REDACTED]`, empty `.env.example` names) |
| `.env`, `kunci/` and `02_Synthetic_Data/trainer_only/` never opened or shown | ✓ Only variable names from `.env.example` were used |
| Fictional example values are obviously fictional | ✓ example.com emails, `9999…` ID, `0812 0000 0099`, private IP 10.0.0.12, "Jl. Contoh" |
| No application or source code modified; no new app or participant workbook | ✓ |
| No security tests run against production or Supabase; no project data sent to external AI | ✓ |
| Not presented as MSIG's architecture, policy or compliance status | ✓ Cover disclaimer, footer on every slide, notes, document headers |
| No claim that Supabase is protected by RLS | ✓ Slides 15 and 28 state that RLS is not configured |
| No control marked effective just because a config file exists | ✓ e.g. the `.claude/settings.json` control is PARTIAL |
| No claim that the checklist proves compliance | ✓ Slides 26 and 32; checklist header |

## 4. Accuracy QA — every factual claim traced to a project file or evidence

| Claim | Source |
|---|---|
| 36/36 PASS; 23 privilege tests; exit 5 | `governance_check_report.json`, step19 |
| 117 columns; tier and tag counts; SENSITIVE columns | `contracts.py`, `register_classification`, report |
| Masking, pseudonym and sanitizer results | report |
| Role grants; no RLS; no default privileges | `07_roles_and_grants.sql` |
| Owner login + SET LOCAL ROLE | `msig_de/db.py` |
| Metadata extraction figures | `metadata_extraction_report.json` |
| Retention DRY_RUN; restore verified | `retention_backup_20261202T144953.json` |
| Model versions; one ACTIVE; hash match | report; `model_registry` |
| Scenario D (REAL_API, 2 injections neutralized); step18 validation cases; LAB trial 1 of 3 hypotheses correct; 35 pending reviews; 5 real + 9 mock requests | M5 evidence (cross-module) |

**Illustrative content is labelled.**
- The inherent vs residual bars (slide 5) and all risk-register ratings (slide 19 and the document) carry ILLUSTRATIVE labels.
- Owners in the checklist are suggested roles.

## 5. Regulatory reference QA

- Verified on official sources:
  - UU 27/2022: JDIH
  - POJK 4/POJK.05/2021, SEOJK 22/SEOJK.05/2021 and POJK 22/2023: ojk.go.id, peraturan.go.id
  - ISO/IEC 27001:2022, 42001:2023, 23894:2023: iso.org
  - NIST AI 100-1 and AI 600-1, and OWASP LLM 2025: verified in M5
- The only article number cited is UU PDP Pasal 4 (specific data incl. health), in the notes and the register. The 3×24 h notice is described without an article number.
- The banking AI governance guide is shown as banking-only and non-binding for insurance. No draft regulation is treated as binding.
- **Open:** confirm with legal whether POJK 4/POJK.05/2021 has been amended or replaced after 2021. No replacement was found in this search.

## 6. Instructional QA

| Check | Result |
|---|---|
| Opens from actual pipeline risks, not laws | ✓ Laws first appear on slide 27 |
| Storyline follows assets → risks → privacy → access → secure AI → validate → govern → audit → prove | ✓ |
| Pattern "protected · risk · control · location · owner · test · evidence · residual" in notes | ✓ POLA KONTROL field on key slides |
| Required distinctions covered | ✓ authn/authz; read-only vs confidentiality; masking vs encryption; pseudonymization vs anonymization; env vars vs secret manager; human vs service identity; inherent vs residual; validation vs fact check; recommendation vs action; metrics vs audit trail; policy vs control; implemented vs tested; testing vs compliance |
| Knowledge check with answers in notes | ✓ 5 questions on slide 33, plus 5 backup questions in the guide |
| Transition to M7 — End-to-End Project (Workshop) | ✓ |
| Practice is realistic for the 15-minute slot | ✓ Latihan M6.3 + 3 checklist rows in class; M6.4 and M6.5 as homework (full LAB ≈ 60 min) |

## 7. Known limitations and honesty points (also in the teaching guide §8)

- Supabase was not executed. RLS and default privileges are absent. The application uses an owner/admin login.
- Raw PII remains in `dim_customer`. The pseudonym salt is in `.env`. The enterprise secret backend is illustrative only. Encryption has no local evidence.
- `claim_type` is SENSITIVE yet is a model feature. There is no fairness testing.
- Retention is a dry run only. LLM-log and audit-log retention periods are undefined. The audit log is editable by an admin.
- **Documentation inconsistency:** the YAML recovery note says "Database backup/restore procedure not implemented", but the execution evidence shows a verified restore. Recommend fixing the YAML note in the project (not modified here, per the constraints).
- There is no formal risk assessment.
- LAB.md uses `python`, while the README uses `.venv/bin/python`.

## 8. Re-audit against the master prompt (second pass, 3 Dec 2026)

The master prompt was re-submitted unchanged. All 18 sections were re-checked against the delivered files.

| Requirement | Finding | Action |
|---|---|---|
| §16F Risk register columns (business asset, threat/vulnerability, control effectiveness, review requirement) | Asset, effectiveness and review columns were missing | **Added** — 19 columns, 14 risks |
| §16G Control matrix columns (expected result, actual result, owner) | Missing | **Added** — 36 controls; untested controls show "not tested" or "—", never a result |
| §16H Reference register (slide numbers, verification status, type) | Missing | **Added** — section F |
| §9 Font sizes (body 18–24 pt, labels ≥ 14–16 pt) | **Not met.** Body is 12–15 pt; tables and badges are 10–12 pt. Same density as M4/M5 | Not changed. Meeting it would need about 45–50 slides or less content per slide. Open decision for the trainer |
| §16A Slide count, notes, CORE / OPTIONAL labels | Met (35 slides, notes on all) | — |
| §14 90-minute plan with 15-minute practice | Met | — |
| §P Knowledge check (3–5 questions, answers in notes) | Met — 5 on the slide; prompt Q4 (.env) and Q5 (validate before execution) are backup questions in the guide | — |
| §3 Constraints (no secrets, no code change, no production tests, not MSIG's status) | Met | — |
