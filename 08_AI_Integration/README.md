# 08_AI_Integration (M5: Detect · Enrich · Diagnose)

| Script | Use case | Output |
|---|---|---|
| (06) `step11/12` | Detect — Isolation Forest | `monitoring.anomaly_results` |
| `step13_train_claim_risk_model.py` | Enrich — train LR vs RF (leakage-safe) | `models/claim_risk_classifier/<ver>/`, `outputs/claim_risk/claim_risk_model_evaluation.json` |
| `step14_enrich_claim_data.py` | Enrich — inference | `staging.enriched_claims` → `warehouse.fact_claim.claim_risk_*` |
| `step17_analyze_incident.py` | Diagnose — LLM tersanitasi | `governance.llm_interactions` |
| `step18_validate_ai_output.py` | validasi output & kasus adversarial | `outputs/ai_output_validation.json` |

```bash
.venv/bin/python 08_AI_Integration/step13_train_claim_risk_model.py --activate
.venv/bin/python 08_AI_Integration/step14_enrich_claim_data.py
.venv/bin/python 08_AI_Integration/step17_analyze_incident.py --mode OFFLINE_MOCK
.venv/bin/python 08_AI_Integration/step18_validate_ai_output.py
```
`models/` berisi artifact joblib + `metadata.json` per versi; registry & SHA-256 di `governance.model_registry`. Mode LLM dari `.env` (`REAL_API` OpenRouter `qwen/qwen3.8-flash` telah dieksekusi; Anthropic tersedia tanpa key). **Advisory only** — tidak ada keputusan klaim otomatis.
Evidence: `15_Execution_Evidence/08_ai/`, `11_scenarios/scenario_B.json`, `scenario_D.json`, `scenario_E.json`. Detail: [../16_Technical_Documentation/ai_runtime_use_cases.md](../16_Technical_Documentation/ai_runtime_use_cases.md). Next: `09_Airflow_Orchestration`.
