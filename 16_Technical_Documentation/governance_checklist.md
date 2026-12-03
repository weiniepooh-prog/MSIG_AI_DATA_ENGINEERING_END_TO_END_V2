# Governance Checklist (human-readable)

Versi machine-readable: `10_AI_Governance_Security/governance_checklist.yaml`. Hasil uji otomatis: `10_AI_Governance_Security/outputs/governance_checklist_results.md` (36/36).

| # | Area | Kontrol | Bukti | Status |
|---|---|---|---|---|
| 1 | Classification | Semua 117 kolom source terklasifikasi + izin AI metadata/nilai | `governance.column_classification`, step19 | ✅ tested |
| 2 | Protection | Masked views, HMAC pseudonym, minimization, PII dikecualikan dari profiling/sampling | step19, `step08`, `step07` | ✅ tested |
| 3 | Approved AI access | Metadata-only role, approved JSON, workspace deny rules, payload LLM tersanitasi | `15_Execution_Evidence/05_sql/` | ✅ tested |
| 4 | Least privilege | 7 role aplikasi, SET LOCAL ROLE per task, 23 uji allow/deny | step19 | ✅ tested |
| 5 | Secrets | `.env` lokal gitignored, Airflow Connection via env, 0 key di repo/log | step19 | ✅ tested (vault enterprise: dokumentasi saja) |
| 6 | Model versioning & validation | Registry + SHA-256, evaluasi kronologis, acceptance gates, aktivasi terkontrol | step11/13 evidence, DAG 5 | ✅ tested |
| 7 | Human oversight | Review anomali, diagnosis LLM, incident, batch terblokir; risk score advisory | skenario B, Streamlit page 9 | ✅ executed |
| 8 | Audit | `audit_log`, `llm_interactions`, `task_runs` | skenario F | ✅ executed |
| 9 | Incidents | Incident + diagnosis tervalidasi + notifikasi lokal + runbook | skenario B/D, `runbook_incidents.md` | ✅ executed |
| 10 | Retention | Kebijakan retensi staging/quarantine/enrichment/runtime (config `retention`) | `step19b_retention_and_backup.py` | ✅ executed (dry-run; `--apply` untuk purge). Audit & LLM log sengaja disimpan |
| 11 | Recovery | Watermark guard, safe rerun, idempotency, backup `pg_dump` + uji restore | skenario D, test integrasi, `15_Execution_Evidence/10_governance/` | ✅ tested (restore ke DB uji: row count identik) |
