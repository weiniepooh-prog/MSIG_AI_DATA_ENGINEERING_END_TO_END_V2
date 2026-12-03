# 10_AI_Governance_Security (M6)

| File | Isi |
|---|---|
| `step19_execute_governance_checks.py` | 36 uji: 23 allow/deny role, masking, pseudonymization, payload AI tersanitasi, integritas artifact model, coverage klasifikasi, validasi output LLM, secret & log hygiene → `governance.audit_log` |
| `governance_checklist.yaml` | checklist machine-readable (official M6 output) |
| `outputs/governance_check_report.json`, `outputs/governance_checklist_results.md` | hasil terakhir: **36/36 PASS** |

```bash
.venv/bin/python 10_AI_Governance_Security/step19_execute_governance_checks.py   # exit 5 bila ada FAIL
```
Semua uji write dijalankan dalam transaksi yang di-rollback. Kontrol: `03_Database_Setup/sql/07_roles_and_grants.sql`, `msig_de/security.py`, `05_AI_Assisted_SQL/ai_workspace/`.
Detail: [../16_Technical_Documentation/governance_and_security.md](../16_Technical_Documentation/governance_and_security.md), [../16_Technical_Documentation/governance_checklist.md](../16_Technical_Documentation/governance_checklist.md). Next: `11_End_To_End_Workshop`.
