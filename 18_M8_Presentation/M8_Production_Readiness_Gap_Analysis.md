# M8 — Production Readiness Gap Analysis

> **Not a certification.** This is a discussion tool, not a formal production readiness certification. What production actually needs depends on business criticality, regulatory obligations, risk, scale and organisational standards.
>
> **Part A** lists actual gaps in the **trainer reference project**, taken from `PROJECT_STATUS.md`, `16_Technical_Documentation/known_limitations.md` (IDs in brackets, e.g. `[IN-5]`) and the M6 Governance Checklist. The same gaps appear on trainer deck slides 19–21 (*Workshop vs production*). Every "Recommended action" is **PROPOSED**: none of it is implemented in the repository.
> **Part B** is an empty template for each group.

## Part A — Reference project (trainer implementation)

**Field definitions**
- **Business impact:** impact if the item were deployed as-is (illustrative).
- **Priority:** suggested priority for discussion.
- **Responsible role:** suggested role.

| Domain | Current implementation | Production requirement | Identified gap | Business impact | Recommended action | Priority | Responsible role |
|---|---|---|---|---|---|---|---|
| Data architecture | Local PostgreSQL 16; Supabase target coded | Approved managed database target | Supabase BLOCKED_BY_CREDENTIALS [IN-5, ME-3] | Target platform unproven | Configure the connection; rerun the load, governance checks and scenarios | High | Platform / Data Engineer |
| Scalability | Medium/large synthetic data (up to 1.31 M rows benchmark); single node | Capacity for real volumes and peaks | No load or performance testing at production scale; extract not chunked, marts fully rebuilt [SC-1, SC-2] | Missed SLAs at volume | Capacity test; partitioning; query plan review | Medium | Data Engineer |
| Streaming / CDC | Local log + outbox relay executed | Real broker / CDC where near-real-time is required | Kafka, Debezium and Docker profiles BLOCKED_BY_INFRASTRUCTURE [IN-2, IN-3, ME-1, ME-2] | Near-real-time use cases not supported | Provision the infrastructure and run integration tests, only if the business needs it | Low–Medium | Platform |
| Data quality | 33 custom rules + 22 GX expectations; gate; quarantine | Rules agreed with data owners; monitored | Rules are designed for synthetic data | False blocks or missed issues on real data | Review the rules with the business; tune severity | High | Data owner / Data Engineer |
| AI model validation | IF and LR models; registry, hash; advisory use | Independent validation, approval, fairness review | No independent validation, no fairness testing, no sign-off; risk model ROC-AUC 0.6738 [MP-1]; IF weaker than the statistical baseline, F1 0.333 vs 0.889 [MP-4] | Unreliable or unfair outputs | Model validation process; segment / fairness analysis; documented approval | High | Model owner + Risk / Compliance |
| GenAI | REAL_API via OpenRouter executed; validation; fallback | Approved provider, data processing terms, monitoring | Provider approval and data-transfer review not done; Anthropic provider not executed [LL-2, ME-4]; 37–135 s latency [LL-3] | Data exposure; latency | Vendor and privacy review; keep the LLM off the critical path | High | Privacy / Platform |
| Workflow reliability | Airflow 2.10.5 local (LocalExecutor); 5 DAGs; 10/10 validation matrix; macOS workarounds | Managed / HA orchestrator | Composer ILLUSTRATIVE_ONLY [IN-10]; single node; DAGs `msig_01`–`msig_03` have no failure path [IN-8] | Outage stops the pipeline | Adapt the DAGs to the managed service; secrets backend; IAM | Medium | Platform |
| Monitoring | Prometheus (10 rules) + Grafana (5 dashboards) | Alert routing, on-call, security monitoring | No Alertmanager receiver [IN-1, MI-11]; no security event monitoring; no model drift monitoring [MP-7, MI-10] | Alerts unseen; drift undetected | Configure alert routing; add drift and security monitoring | High | Ops |
| Infrastructure | Single-node local services | HA, TLS, DR | No HA, no TLS, no offsite backup [IN-1, IN-11, MI-12, MI-13] | Data loss; interception | HA design; TLS; DR plan and drills | High | Platform |
| Security | 7 task roles; 36/36 checks; owner login + SET ROLE; `.env` | Per-service identities; secret manager; RLS where needed | Owner/admin app login [SE-5, SQ-3]; no RLS; no default privileges; `.env` is not a vault [SE-9, MI-14] | Broad exposure on a code error | Per-service logins; secret manager; RLS; access review | Critical | Security / DBA |
| Governance | Classification, masking, audit log, human review | Defined retention, protected audit evidence, formal risk assessment | Retention only as a dry run; audit log editable by an admin; no formal risk assessment | Compliance and accountability gaps | Retention policy; tamper-resistant audit logs; risk assessment | High | Compliance / Data owner |
| Operational support | Runbook, troubleshooting docs; manual backup verified by restore | Ownership, SLOs, incident response, change management | No backup schedule, no SLOs, no on-call | Slow recovery | Define SLOs, on-call and change process; schedule backups | Medium | Ops / Management |
| Platform coverage | Praktikum verified on macOS (89/89) | Works on the organisation's standard OS | Windows / Linux instructions not executed | Participant or ops friction | Test on Windows/WSL2 before rollout | Medium | Trainer / Platform |

## Part B — Group template

**Group:** ______ · **Scenario:** ______

| Domain | Current implementation | Production requirement | Identified gap | Business impact | Recommended action | Priority | Responsible role |
|---|---|---|---|---|---|---|---|
| Data architecture | | | | | | | |
| Scalability | | | | | | | |
| Data quality | | | | | | | |
| AI model validation | | | | | | | |
| Workflow reliability | | | | | | | |
| Monitoring | | | | | | | |
| Infrastructure | | | | | | | |
| Security | | | | | | | |
| Governance | | | | | | | |
| Operational support | | | | | | | |

**Priority:** Critical · High · Medium · Low
