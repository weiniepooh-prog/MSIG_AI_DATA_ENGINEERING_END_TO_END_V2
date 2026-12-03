# Architecture Overview — AI-Enabled Insurance Claims Data Engineering Platform

> SYNTHETIC training platform. Satu database PostgreSQL yang diotorisasi (lokal; Supabase opsional) dengan lima schema yang dipisah secara logis. **Pemisahan schema bukan security boundary** — permission ditegakkan lewat role (lihat [data_flow_and_security_boundaries.md](data_flow_and_security_boundaries.md)).

## 1. Layered architecture

```mermaid
flowchart LR
  subgraph SRC["source (operational simulation)"]
    S1[customers / policies / agents / products]
    S2[premium_schedules / premium_payments]
    S3[claims / assessments / settlements / investigation_outcomes]
    S4[outbox_events]
  end
  subgraph STG["staging"]
    L[landing Parquet per run<br/>13_Infrastructure/runtime/runs/&lt;run_id&gt;/landing]
    R[raw_* (TEXT)]
    T[stg_* (typed, cleansed)]
    Q[quarantine]
    E[enriched_claims (AI)]
  end
  subgraph WH["warehouse"]
    D[dim_date / dim_customer / dim_product / dim_agent / dim_policy]
    F[fact_claim / fact_premium_payment / fact_premium_schedule]
    M[mart_claims_monthly / mart_premium_collection_monthly / mart_policy_performance]
  end
  subgraph MON["monitoring"]
    MR[pipeline_runs / task_runs / metrics / watermarks / batch_metrics<br/>anomaly_results / dq_results / reconciliation / alerts / incidents]
  end
  subgraph GOV["governance"]
    G1[column_classification / audit_log / model_registry / human_review / llm_interactions]
  end
  SRC -->|incremental extract<br/>composite watermark| L --> R --> T
  T -->|DQ rules + GX| Q
  T -->|Detect + Enrich| E
  T --> D & F
  E --> F
  F --> M
  T -.metrics.-> MON
  MON -.exporter :9108.-> P[(Prometheus)] --> GF[Grafana]
  MON -.incident evidence (sanitized).-> LLM[LLM Diagnose]
  LLM --> GOV
```

## 2. Alur main pipeline (19 task, identik di Python runner dan Airflow DAG `msig_04_main_ai_pipeline`)

`initialize → source_availability → incremental_extract → schema_validation → raw_staging → transform → [profile | great_expectations | batch_metrics → anomaly_inference] → quality_gate → gate_branch → claim_risk_classification → enrich → warehouse_publish → refresh_data_marts → reconciliation → commit_watermark → update_metrics → finalize`

Jalur gagal: `quarantine_batch → create_incident → llm_diagnosis → human_review → notify` (gate FAIL) dan `incident_on_failure → … → mark_run_failed` (task gagal). Implementasi: `msig_de/pipeline.py`, `09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py`.

## 3. Tiga peran AI (dibedakan secara eksplisit)

| Peran | Kapan | Implementasi di project | Module |
|---|---|---|---|
| **AI-Assisted Data Engineering** (development copilot) | Saat *development* — engineer memakai Claude Code/LLM untuk menulis, review, optimasi SQL | Approved metadata + prompt siap pakai di workspace terisolasi: `05_AI_Assisted_SQL/prompts/`, `05_AI_Assisted_SQL/ai_workspace/` | M2 |
| **AI-Enabled Data Pipeline** (runtime intelligence) | Saat *runtime* di dalam pipeline | **Detect**: Isolation Forest pada batch metrics (`msig_de/anomaly_model.py`); **Enrich**: claim risk classifier (`msig_de/risk.py`) | M3, M5 |
| **AI-Powered DataOps** (monitoring & incident diagnosis) | Saat operasi / incident | **Diagnose**: LLM atas log yang sudah disanitasi (`msig_de/llm.py`, `msig_de/incidents.py`), output JSON tervalidasi, human review wajib | M4, M5 |

### Yang **bukan** AI (jangan dilabeli AI)

| Komponen | Sifat |
|---|---|
| Airflow scheduling, dependency, retry, branching | Orchestration/automation deterministik |
| Data-quality rules, Great Expectations, quality gate | Deterministic rules |
| Moving average / Z-score / IQR / robust seasonal baseline | Statistik klasik (bukan ML), tetap disebut *statistical detector* |
| Watermark, idempotent upsert, reconciliation, alert rules Prometheus | Engineering controls |

## 4. Prinsip desain utama

- **Idempotent**: semua write = UPSERT dengan guard `source_updated_at`; rerun run_id yang sama menghasilkan state yang sama.
- **Watermark dikomit hanya setelah publish + reconciliation sukses** (`msig_de/warehouse.py::commit_watermark`).
- **Atomic publish**: dimensi + fakta dalam satu transaksi di bawah role `msig_publisher`.
- **Statistical anomaly → investigasi, bukan penolakan otomatis.** CRITICAL DQ → blokir publikasi.
- **AI advisory only**: risk score tidak mengubah keputusan klaim; LLM tidak punya akses DB/kredensial dan tidak melakukan remediation.
- **Security by design** sejak setup (roles, classification registry, masking, sanitized logs).
