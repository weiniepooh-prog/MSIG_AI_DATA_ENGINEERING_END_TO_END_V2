# M8 — Reference Register

**Verification date:** 3 December 2026.

External references support **evaluation principles only**. The rubric weights are a **proposed instructional rubric** from the M8 master prompt. They are not derived from any external source.

## A. External references

| # | Reference | Organisation / author | Year / version | URL / DOI | Supported claim | Slides | Verification status |
|---|---|---|---|---|---|---|---|
| 1 | Artificial Intelligence Risk Management Framework (AI RMF 1.0), NIST AI 100-1 | NIST | 2023 | doi:10.6028/NIST.AI.100-1 | AI should be valid, reliable and accountable; MAP = context and intended use (opportunity screening) | 8, 13, 15 | Verified (M5/M6) |
| 2 | ISO/IEC 25010:2023 — Systems and software engineering — SQuaRE — Product quality model | ISO/IEC JTC 1 | Edition 2, 2023-11 | https://www.iso.org/standard/78176.html | A product quality model used to specify, measure and evaluate quality and to identify acceptance criteria → expected vs actual evaluation | 7, 15 | Verified — iso.org catalogue page |
| 3 | The ML Test Score: A Rubric for ML Production Readiness and Technical Debt Reduction | Breck, Cai, Nielsen, Salib, Sculley | 2017, IEEE Big Data | doi:10.1109/BigData.2017.8258038 | Tests and monitoring as evidence of ML production readiness | 8, 15 | Verified (M5) |
| 4 | Hidden Technical Debt in Machine Learning Systems | Sculley et al. | 2015, NeurIPS | proceedings.neurips.cc | A working ML prototype is not production-ready; ML-specific system risks | 12, 15 | Verified (M5) |
| 5 | OWASP Top 10 for LLM Applications 2025 | OWASP GenAI Security Project | 2025 | https://genai.owasp.org | LLM output handling, excessive agency (question bank) | 15 | Verified (M5/M6) |
| 6 | Apache Airflow documentation | Apache Software Foundation | 2.10.x | https://airflow.apache.org/docs | Orchestration concepts used in the discussion questions | 15 | Verified (M5) |
| 7 | M1–M7 Reference Registers | This training package | 2026 | `18_M*_Presentation/*_Reference_Register.md` | Module-level citations | 15 | Internal |

## B. Project artefacts (trainer reference implementation)

| Artefact | Claim used | Slides |
|---|---|---|
| `PROJECT_STATUS.md` | 39/39 scenario expectations; 107 tests passed; praktikum 89/89 (macOS); component statuses (REAL_API executed, Anthropic not executed, Composer illustrative, Supabase blocked, Kafka/Docker blocked, Streamlit write actions not executed) | 2, 6, 12 |
| `15_Execution_Evidence/11_scenarios/scenario_summary.md`, `scenario_B.json` | Scenario B 9/9 (claim → test → evidence example) | 7 |
| `15_Execution_Evidence/screenshots/airflow_main_dag_graph.png`, `grafana_01_pipeline_overview.png` | Real reference screenshots | 5 |
| `15_Execution_Evidence/12_application/screenshots/pipeline_reconciliation.png` | Real Streamlit screenshot | 5 |
| `16_Technical_Documentation/known_limitations.md` | IF vs robust baseline F1 0.333 vs 0.889; risk model ROC-AUC ≈ 0.67; LLM latency 36–135 s; no HA, TLS or Alertmanager receiver | 6, 12 |
| `17_Praktikum/M8_Presentasi/LAB.md`, `latihan/m8_kerangka_presentasi.md` | 7 + 5 min per group; 6-part outline; alternative rubric | 3, 4, 9 |
| `17_Praktikum/M7_Workshop/LAB.md` | Scenarios A–G, group modification, commands | 4, 5 |
| `12_Application/README.md` | 12 Streamlit pages; security notes | 5 |

## C. Not verified / not used

- The **≥ 4.0 / 5 practical target** is named in the M8 prompt but was not found in the provided syllabus or project materials. It is shown as "to be confirmed".
- No business-impact, productivity or participant-performance figures are cited, because none exist yet.
