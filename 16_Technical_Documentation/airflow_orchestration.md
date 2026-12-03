# Airflow Orchestration (M5)

Apache Airflow **2.10.5**, LocalExecutor, metadata DB terpisah `airflow_meta` (bukan DB bisnis), dijalankan native (`09_Airflow_Orchestration/airflow.sh`). Airflow = **orchestrator**, bukan streaming engine dan bukan AI.

## DAGs (`09_Airflow_Orchestration/dags/`)

| DAG | Schedule | Isi |
|---|---|---|
| `msig_01_basic_etl` | manual | FULL load linear tanpa AI (init → extract → … → commit_watermark → finalize) |
| `msig_02_incremental_watermark` | hourly, `max_active_runs=1` | simulate_source_activity → extract → **ShortCircuit `has_changes`** (tidak ada perubahan → downstream SKIPPED, run tetap success) → … → commit_watermark |
| `msig_03_data_quality` | manual | profile ‖ great_expectations ‖ batch_metrics (paralel) → quality_gate → checklist; validation-only (tanpa publish/watermark) |
| `msig_04_main_ai_pipeline` | daily, `max_active_runs=1` | 19 task utama + blocked path + failure path (lihat graph) |
| `msig_05_model_training` | weekly | prepare_history → train_anomaly_candidate ‖ train_risk_candidate → evaluate_candidates (acceptance gates) → activate_models (hanya jika `conf.activate == true`) |

Setiap task menjalankan `python -m msig_de.pipeline task <task_id> --run-id {{ run_id }}` di `.venv` via BashOperator → logika identik dengan runner Python, dependency terisolasi. State antar task di PostgreSQL + folder run.

## Graph main DAG

```mermaid
flowchart LR
  init[initialize] --> sa[source_availability] --> ex[incremental_extract] --> sv[schema_validation] --> raw[raw_staging] --> tr[transform]
  tr --> pr[profile] & gx[great_expectations] & bm[batch_metrics]
  bm --> an[anomaly_inference]
  pr & gx & an --> qg[quality_gate] --> br{gate_branch}
  br -->|PASS / PASS_WITH_WARNINGS| rc[claim_risk_classification] --> en[enrich] --> pub[warehouse_publish] --> mart[refresh_data_marts] --> rec[reconciliation] --> wm[commit_watermark] --> um[update_metrics] --> fin[finalize]
  br -->|FAIL| qb[quarantine_batch] --> ci[create_incident] --> ld[llm_diagnosis] --> hr[human_review] --> nt[notify] --> mb[mark_run_blocked ✗]
  ALL[any main task] -. one_failed .-> iof[incident_on_failure] --> ldf[llm_diagnosis_on_failure] --> hrf[human_review_on_failure] --> ntf[notify_on_failure] --> mf[mark_run_failed ✗]
```

**Trigger rules & status DAG**: `incident_on_failure` = `one_failed`; `finalize`, `mark_run_blocked`, `mark_run_failed` = `all_success` (tidak ada leaf `all_done`). `mark_run_*` sengaja exit non-zero sehingga run yang sudah ditangani tetap berstatus **failed** — kegagalan upstream tidak tertutupi. `commit_watermark` hanya downstream dari `reconciliation`.
**Branching**: `BranchPythonOperator` membaca `gate_decision` lewat **Airflow Connection** `msig_monitoring_db` (`PostgresHook`, login read-only, didefinisikan via env `AIRFLOW_CONN_MSIG_MONITORING_DB` di `airflow.sh`).
**dag_run.conf**: `{"mode": "INCREMENTAL"|"FULL", "inject": "transient:TASK"|"fatal:TASK"|"airflow_retry:TASK"}`.

## Validation matrix (Airflow nyata) — `15_Execution_Evidence/09_airflow/airflow_validation_matrix.json`

Discovery: 5 DAG, **0 import error**.

| Run | Hasil | Expected | Lolos | Catatan |
|---|---|---|---|---|
| dag1_basic_etl | success | success | ✅ | |
| dag2_incremental_with_changes | success | success | ✅ | |
| dag2_incremental_no_changes | success | success | ✅ | ShortCircuit → 10 task skipped |
| dag3_data_quality | success | success | ✅ | profile/GX/batch_metrics paralel |
| dag4_main_success | success | success | ✅ | blocked & failure path skipped |
| dag4_airflow_retry | success | success | ✅ | `transform` try_number 2 (retry level Airflow) |
| dag4_quality_gate_blocked | failed | failed | ✅ | publish/reconciliation/commit_watermark skipped; llm_diagnosis success; `mark_run_blocked` failed |
| dag4_technical_failure | failed | failed | ✅ | Diulang setelah urutan matrix diperbaiki (upstream fix dipindah ke sebelum run ini): `reconciliation` failed (try 2), `commit_watermark`/`update_metrics`/`finalize` upstream_failed, rantai `one_failed` (incident → LLM → review → notify) success, `mark_run_failed` failed → DAG FAILED. Percobaan pertama (sebelum perbaikan urutan) berakhir di blocked path karena cacat dq_failure belum diperbaiki — perilaku pipeline tetap benar |
| dag4_safe_rerun | success | success | ✅ | setelah upstream fix |
| dag5_model_training | success | success | ✅ | `train_risk_candidate` try 2; aktivasi tidak disetujui (`activate=false`) → kandidat tetap CANDIDATE |

Log task tersanitasi per run: `15_Execution_Evidence/09_airflow/<dag_id>/<run_id>/`.

## Cloud Composer (managed Airflow) — adaptasi, tidak diprovisikan
DAG ke bucket GCS Composer; image/`KubernetesPodOperator` berisi `msig_de`; Connection/secret via Secret Manager backend; warehouse BigQuery (MERGE), Cloud SQL untuk operasional; service account least-privilege; Cloud Monitoring untuk metric/alert. Lihat `01_Architecture/deployment_topology.md`.
