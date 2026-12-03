# Data Flow & Security Boundaries

Sumber: `03_Database_Setup/sql/07_roles_and_grants.sql`, `msig_de/db.py::role_session` (SET LOCAL ROLE). Semua role `NOLOGIN`; login hanya `msig_grafana_reader` (member `msig_monitoring_viewer`, dibuat oleh `13_Infrastructure/native/create_readonly_logins.py`).

## Role per stage

| Stage / komponen | Role yang dipakai | Boleh | Tidak boleh |
|---|---|---|---|
| Source availability check | `msig_source_reader` | SELECT `source.*` | write apa pun; baca warehouse |
| Extract, raw staging, transform, DQ, AI inference | `msig_staging_processor` | SELECT source; RW staging; RW monitoring; SELECT warehouse (lookup); INSERT audit/human_review/llm_interactions | UPDATE warehouse (wajib lewat publisher) |
| Warehouse publish, marts, reconciliation | `msig_publisher` | SELECT staging; RW warehouse; RW monitoring | baca `source` |
| Analyst / BI / Streamlit SQL page | `msig_analyst` | fakta, marts, kolom non-PII `dim_customer`, view `v_customer_masked`, `v_claims_analyst` | kolom PII, source, staging |
| Prometheus exporter, Grafana | `msig_monitoring_viewer` (`msig_grafana_reader`) | SELECT monitoring, view agregat `v_quarantine_counts`, status `human_review` | payload quarantine (PII), prompt LLM |
| Human review | `msig_governance_reviewer` | baca governance/monitoring; UPDATE status review/anomaly/incident/quarantine | ubah teks ringkasan; baca warehouse |
| Metadata untuk AI | `msig_metadata_preparer` | USAGE schema → baca catalog (`pg_catalog`) | SELECT baris data |

Diverifikasi oleh `10_AI_Governance_Security/step19_execute_governance_checks.py`: 23 uji privilege allow/deny dalam transaksi yang di-rollback — hasil **36/36 checks PASS** (`10_AI_Governance_Security/outputs/governance_check_report.json`).

## Alur data

```mermaid
flowchart LR
  SRC[(source)] -- msig_source_reader / staging_processor --> STG[(staging)]
  STG -- msig_publisher --> WH[(warehouse)]
  WH -- msig_analyst (masked views) --> BI[Streamlit / BI]
  STG & WH -- metrics --> MON[(monitoring)] -- msig_monitoring_viewer --> EXP[Exporter :9108] --> PROM[Prometheus] --> GRAF[Grafana]
  MON -- sanitized evidence --> LLM[LLM Diagnose] --> GOV[(governance)]
```

## Secure AI workflow (M2 + M6)

```mermaid
flowchart LR
  A[(Internal DB)] -->|SQLAlchemy Inspector, role msig_metadata_preparer| B[Approved metadata extractor<br/>05_AI_Assisted_SQL/step06_extract_metadata.py]
  B --> C{Security review<br/>allowlist + leak check}
  C -->|sanitized JSON| D[Isolated AI workspace<br/>05_AI_Assisted_SQL/ai_workspace/]
  D --> E[SQL generation (Claude Code / LLM)]
  E --> F{Human review}
  F --> G[Internal SQL execution<br/>role msig_analyst]
```

Kontrol yang **ditegakkan** (bukan hanya prompt): DB role tanpa SELECT baris untuk metadata; `ai_workspace/.claude/settings.json` deny `Read(.env*)`, data mentah, `outputs/`, runtime, `Bash(psql|curl|python)`, `WebFetch`; payload LLM disanitasi (`msig_de/security.py::sanitize_text`) dan teks log dianggap untrusted (`detect_prompt_injection` / `neutralize_injection`).
