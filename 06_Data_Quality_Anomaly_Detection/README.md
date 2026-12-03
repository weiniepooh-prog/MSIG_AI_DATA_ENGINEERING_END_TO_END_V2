# 06_Data_Quality_Anomaly_Detection (M3)

**Objective**: memisahkan profiling, deterministic rules, dan anomaly detection (statistik + ML).

| Script | Fungsi | Output |
|---|---|---|
| `step08_profile_data.py` | YData Profiling minimal/full (RESTRICTED dikecualikan) | `outputs/profiling/*.html`, `profile_summary_*.json` |
| `step09_transform_data.py` | transform satu run | `staging.stg_*` |
| `step10_validate_data_quality.py` | GX + 33 rules + quarantine + gate + checklist | `monitoring.dq_results`, `outputs/dq/data_quality_checklist.md` (official M3 output) |
| `step11_train_anomaly_model.py` | train/evaluate Isolation Forest + detector statistik | `08_AI_Integration/models/batch_anomaly_iforest/`, `outputs/anomaly/` |
| `step12_detect_anomaly.py` | inference rutin | `monitoring.anomaly_results` |

```bash
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step08_profile_data.py --mode minimal
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step08_profile_data.py --mode full --tables claims policies --sample 8000
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py --activate
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py
```
**Expected**: robust seasonal F1 test 0.889 vs Isolation Forest 0.333 (V1). Anomali → investigasi, bukan penolakan.
**Catatan**: `outputs/anomaly/anomaly_model_evaluation.json` mencerminkan training **terakhir** (bisa V2/DAG 5); evidence V1: `15_Execution_Evidence/06_dq_anomaly/`.
Detail: [../16_Technical_Documentation/data_quality_and_anomaly.md](../16_Technical_Documentation/data_quality_and_anomaly.md). Next: `07_Pipeline_Reliability`.
