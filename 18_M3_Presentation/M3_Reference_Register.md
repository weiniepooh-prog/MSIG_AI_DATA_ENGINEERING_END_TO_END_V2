# M3 — Reference Register

All external references were checked on 3 December 2026. **Verification status** means:

- **VERIFIED**: the bibliographic details and the cited claim were confirmed against the source or an authoritative index (publisher, DOI registry, official docs).
- **VERIFIED (catalogue)**: the bibliographic details and abstract were confirmed, but the paid full text was not read. The claim is limited to what the abstract or catalogue states.

Project references point to files in `MSIG_AI_DATA_ENGINEERING_END_TO_END_V2`, which uses synthetic data.

## A. External references

| # | Reference | Author / organisation | Year / version | URL / DOI | Supported claim | Slides | Status |
|---|---|---|---|---|---|---|---|
| R1 | Beyond Accuracy: What Data Quality Means to Data Consumers. *Journal of Management Information Systems* 12(4), 5–33 | Wang, R. Y. & Strong, D. M. | 1996 | doi:10.1080/07421222.1996.11518099 | Data quality is broader than accuracy; contextual quality depends on the task at hand (fitness for use); hierarchical framework of DQ dimensions | 4 | VERIFIED (abstract) |
| R2 | ISO/IEC 25012:2008 SQuaRE — Data quality model | ISO / IEC | 2008 (reviewed and confirmed 2025) | https://www.iso.org/standard/35736.html | General data quality model; 15 characteristics from inherent and system-dependent viewpoints; used to define requirements and measures | 4 | VERIFIED (catalogue) |
| R3 | DAMA-DMBOK: Data Management Body of Knowledge, 2nd ed. | DAMA International | 2017, Technics Publications, ISBN 978-1-63462-234-9 | https://www.dama.org/ | Data Quality Management as a knowledge area; governance of rules and ownership | 4, 9–10 | VERIFIED (catalogue) |
| R4 | Anomaly Detection: A Survey. *ACM Computing Surveys* 41(3), Article 15 | Chandola, V., Banerjee, A. & Kumar, V. | 2009 | doi:10.1145/1541880.1541882 | Definition of anomalies; point, contextual and collective anomalies; technique categories and their assumptions | 5, 18, 20, 23 | VERIFIED |
| R5 | Isolation Forest. Proc. 8th IEEE ICDM, 413–422 | Liu, F. T., Ting, K. M. & Zhou, Z.-H. | 2008 | doi:10.1109/ICDM.2008.17 | Isolate anomalies instead of profiling normal points; linear time, low memory; converges with few trees | 20, 23 | VERIFIED (abstract) |
| R6 | Isolation-Based Anomaly Detection. *ACM TKDD* 6(1), 3:1–3:39 | Liu, F. T., Ting, K. M. & Zhou, Z.-H. | 2012 | doi:10.1145/2133360.2133363 | Anomalies are "few and different", hence susceptible to isolation; no distance or density measure | 23 | VERIFIED (abstract) |
| R7 | How to Detect and Handle Outliers (ASQC Basic References in Quality Control, Vol. 16) | Iglewicz, B. & Hoaglin, D. C. | 1993, ISBN 0-87389-247-X | NIST handbook summary: https://itl.nist.gov/div898/handbook/eda/section3/eda35h.htm | Modified z-score with MAD; recommended cut-off \| M\ | > 3.5 | 23 | VERIFIED (via NIST handbook + catalogue) |
| R8 | Detecting outliers: Do not use standard deviation around the mean, use absolute deviation around the median. *J. Experimental Social Psychology* 49(4), 764–766 | Leys, C., Ley, C., Klein, O., Bernard, P. & Licata, L. | 2013 | doi:10.1016/j.jesp.2013.03.013 | Mean ± 3 SD is sensitive to outliers; the MAD around the median is preferred | 19 | VERIFIED (abstract) |
| R9 | NIST/SEMATECH e-Handbook of Statistical Methods — 1.3.5.17 Detection of Outliers | NIST | online | https://itl.nist.gov/div898/handbook/eda/section3/eda35h.htm | Z-score definition; modified Z-score; robust techniques when outliers are present | 9, 19 | VERIFIED |
| R10 | Exploratory Data Analysis | Tukey, J. W. | 1977, Addison-Wesley | — | Box plot; inner fences Q1 − 1.5·IQR and Q3 + 1.5·IQR | 19 | VERIFIED (catalogue and secondary sources) |
| R11 | sklearn.ensemble.IsolationForest (API, version 1.5) | scikit-learn developers | 1.5 (project pins 1.5.2) | https://scikit-learn.org/1.5/modules/generated/sklearn.ensemble.IsolationForest.html | score_samples = opposite of paper score, lower = more abnormal; decision_function = score_samples − offset_; offset_ = −0.5 for contamination 'auto'; predict returns −1/+1; max_samples 'auto' = min(256, n) | 23, 26 | VERIFIED |
| R12 | Great Expectations — GX Core overview, glossary, standard arguments | Great Expectations | docs v1.x (project pins great_expectations 1.6.4) | https://docs.greatexpectations.io/docs/core/introduction/gx_overview · https://docs.greatexpectations.io/docs/reference/expectations/standard_arguments/ | Data Source, Data Asset, Batch Definition, Expectation Suite, Validation Definition, Checkpoint; `mostly` = fuzzy validation by percentage of rows; `meta` = user metadata | 11, 15 | VERIFIED |
| R13 | YData Profiling — Profiling large datasets (minimal mode); sensitive data guidance | YData | docs v4.x (project pins ydata-profiling 4.16.1) | https://docs.profiling.ydata.ai/ | Minimal mode turns off expensive computations; recommended for large datasets; report alerts list potential issues | 9 | VERIFIED |

External references explain concepts. Every number on the slides comes from project evidence (section B) or is labelled illustrative.

## B. Project references (implementation and evidence)

| # | Project file | Used for | Slides |
|---|---|---|---|
| P1 | `06_Data_Quality_Anomaly_Detection/README.md`; `16_Technical_Documentation/data_quality_and_anomaly.md` | Three approaches, rule catalog, GX suites, severity policy, evaluation summary, honest notes | 4–5, 11, 18, 29 |
| P2 | `06_Data_Quality_Anomaly_Detection/step08_profile_data.py`; `outputs/profiling/claims_full.html`, `profile_summary_*.json` | Profiling, screenshots, alerts, skewness 20.26 | 9 |
| P3 | `msig_de/quality.py` (RULES, evaluate, decide_gate, load_extra_rules) | 33 rules, quarantine, escalation, gate, extra-rule hook | 4, 10–11, 16, 32 |
| P4 | `msig_de/gx_suite.py`; `requirements.lock.txt` | GX Core 1.6.4 suites, mostly, meta.severity | 11, 15 |
| P5 | `06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py`; `outputs/dq/dq_report_dag1_basic_etl__143409.json`; `outputs/dq/data_quality_checklist.md` | Validation results, failed counts, generated checklist | 3, 9, 16, 38 |
| P6 | `00_Project_Configuration/config.yaml` (data_quality, anomaly, pipeline) | Thresholds, IF parameters, split date, freshness SLA | 4, 16, 18–19, 26 |
| P7 | `msig_de/anomaly.py` (BATCH_METRICS_SQL, IF_FEATURES, build_features, statistical_detectors, confusion) | Batch grain, features, detectors, evaluation | 18–21 |
| P8 | `msig_de/anomaly_model.py`; `step11_train_anomaly_model.py`; `step12_detect_anomaly.py`; `msig_de/model_registry.py` | Training vs inference, score convention, registry | 26–27 |
| P9 | `15_Execution_Evidence/06_dq_anomaly/step11_train_anomaly.json` | V1 evaluation (model v20261202064039, threshold 0.0475) | 26, 29 |
| P10 | `06_Data_Quality_Anomaly_Detection/outputs/anomaly/anomaly_training_scores.csv`, `anomaly_model_evaluation*.json`, `anomaly_detection_plot.png` | Latest training output file (dataset v2, model v20261211072558 — **not** in this database; threshold 0.0399). Cited only as a limitation (IF test F1 0.571 vs robust 0.500); charts no longer use this file | 9, 18, 20–21, 26, 30 |
| P11 | `15_Execution_Evidence/04_fundamentals/step04_full_load_stdout.json`, `step04_full_load.log` | SUCCESS run, reconciliation 17,191 = 374 + 151 + 16,666; gate PASS_WITH_WARNINGS | 3, 8 |
| P12 | `15_Execution_Evidence/11_scenarios/scenario_A.json`, `scenario_B.json`, `scenario_C.json`, `scenario_summary.md`; `11_End_To_End_Workshop/step20_run_end_to_end.py` | Integrated scenarios | 3, 18–19, 29, 32 |
| P13 | `msig_de/pipeline.py` (MAIN_TASKS, t_schema_validation, t_profile, t_reconciliation, t_quarantine_batch); `msig_de/etl.py` (source_availability) | Checkpoints, batch hold, reprocessing | 8, 32 |
| P14 | `03_Database_Setup/sql/03_staging_tables.sql` (staging.quarantine); `05_monitoring_tables.sql` (anomaly_results, dq_results) | Quarantine and result fields | 27, 32 |
| P15 | `17_Praktikum/M3_Data_Quality_Anomaly/LAB.md`, `latihan/m3_rule_baru.py`, `latihan/m3_detektor.py`; `17_Praktikum/cek.py` | Guided practice | 10, 37 |
| P16 | `14_Testing/tests/test_unit_schema_dq.py`, `test_unit_ai.py` (`test_anomaly_baselines_have_no_lookahead`) | Tested components | 8, 21 |
| P17 | `PROJECT_STATUS.md` | Component status (Supabase BLOCKED_BY_CREDENTIALS; IF weaker than robust baseline) | 32 |
| P18 | `18_M3_Presentation/build/extract_m3_data.py` → `build/data/m3_chart_data.json` | Read-only recomputation (2026-12-13) from `monitoring.batch_metrics` + ACTIVE model v20261202064039 (threshold 0.047546): baseline chart 8 Jun–4 Aug 2026, scatter, score histogram, re-scored quantiles (q0.90 → 59, q0.95 → 27, q0.99 → 7 days), 27/28 Jul feature rows, count statistics (581 days) | 9, 18–21, 26, 30 |
| P19 | `15_Execution_Evidence/11_scenarios/scenario_B.json`; `13_Infrastructure/runtime/runs/inc_20261211T072342_b14c06/gate.json`; `16_Technical_Documentation/WORKED_EXAMPLES.md` (Examples B, C) | Scenario B (run inc_20261211T072342_b14c06: 13/72, 4 critical rules, 27 quarantine rows, BLOCKED); scenario C (27 Jul 116 vs 36, robust 13.333 / IF −0.052; 28 Jul 0 vs 34.5, robust 5.874 / IF 0.061) | 7, 16–17, 28, 32, 34–35 |
| P20 | `06_Data_Quality_Anomaly_Detection/outputs/anomaly/anomaly_model_evaluation.json` | v2 retrain limitation (not ACTIVE) | 29 |
| P21 | `18_M3_Presentation/build/data/m3_notes_v58.json` | Snapshot of the corrected 58-slide speaker notes; detail of merged slides is carried into the notes of the 40-slide deck | all |

## C. Deck versions

- English deck (official): `18_M3_Presentation/M3_Data_Quality_and_Anomaly_Detection_MSIG.pptx` — 40 slides (condensed from 58 on 2026-12-13, GUIDE ADDENDUM 3), built by `build/build_M3.py` from `build/baseline/`. Slide numbers in this register refer to the 40-slide deck.
- Bahasa Indonesia deck: `18_M3_Presentation/M3_Data_Quality_and_Anomaly_Detection_MSIG_ID.pptx` — identical layout, slide numbers, references and speaker notes; only slide text is translated (`build/id_translations.json`, applied by `18_Presentation_Tools/translate_deck.py` at the end of `build_M3.py`). The references above apply to both decks.

