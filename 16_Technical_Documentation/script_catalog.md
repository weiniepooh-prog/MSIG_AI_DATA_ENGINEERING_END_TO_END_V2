# Script Catalog

Katalog ini menginventarisasi semua file yang bisa dieksekusi di proyek (skrip `stepNN`, CLI package `msig_de`,
skrip shell layanan, skrip Airflow, skrip praktikum, entry point aplikasi), serta membedakannya dari modul Python yang
hanya di-import, file konfigurasi, dan file SQL. Untuk setiap skrip dicatat tujuan, prerequisite, perintah persis,
input, output, langkah berikutnya, frekuensi, cara dipanggil (langsung atau oleh file lain), dan apakah aman
dijalankan dengan `--help`.

**Audience:** Data Engineer baru, developer handover, trainer, tim operasional.

**Prerequisites:** [environment_setup.md](environment_setup.md) selesai (`.venv`, `.env`). Urutan eksekusi lengkap:
[step_by_step_execution.md](step_by_step_execution.md).

**Last verified:** 2026-12-13

> **Metode verifikasi.** Argumen setiap skrip dibaca langsung dari kode (`argparse.add_argument` / `add_parser`) dengan
> analisis AST (**STATIC VERIFIED**). `--help` dijalankan hanya pada skrip yang mem-parse argumen sebelum efek samping
> apa pun (`step03`, `step05`, `step19b`, `step20`, `cek.py`, `af_api.py`, `python -m msig_de.pipeline`,
> `python -m msig_de.incidents`, `python -m msig_de.training_tasks`) — output cocok dengan tabel di bawah. Skrip yang
> mengubah state tidak dijalankan saat penyusunan katalog.

---

## Daftar Isi

1. [Jenis file dan cara membaca katalog](#1-jenis-file-dan-cara-membaca-katalog)
2. [Mengapa nomor step tidak mengikuti urutan folder](#2-mengapa-nomor-step-tidak-mengikuti-urutan-folder)
3. [Stage scripts step01–step20](#3-stage-scripts-step01step20)
4. [CLI package msig_de](#4-cli-package-msig_de)
5. [Orchestration, observability, dan service entry point](#5-orchestration-observability-dan-service-entry-point)
6. [Streaming dan CDC](#6-streaming-dan-cdc)
7. [Praktikum dan automated checker](#7-praktikum-dan-automated-checker)
8. [Utilitas aplikasi dan evidence](#8-utilitas-aplikasi-dan-evidence)
9. [Reusable Python modules (tidak dijalankan langsung)](#9-reusable-python-modules-tidak-dijalankan-langsung)
10. [Configuration files](#10-configuration-files)
11. [SQL scripts](#11-sql-scripts)
12. [Peta pemanggilan antar-file](#12-peta-pemanggilan-antar-file)
13. [Keamanan eksekusi: read-only, state-changing, dan --help](#13-keamanan-eksekusi-read-only-state-changing-dan---help)
14. [Validasi dan troubleshooting katalog](#14-validasi-dan-troubleshooting-katalog)

---

## 1. Jenis file dan cara membaca katalog

| Jenis | Definisi | Contoh |
|---|---|---|
| **Executable script** | File yang dijalankan langsung dengan `python <file>` dan melakukan satu tahap pekerjaan (batch job), lalu selesai. | `step04_full_load.py` |
| **Training script** | Executable script yang melatih model ML dan mendaftarkannya ke `governance.model_registry`. | `step11`, `step13` |
| **Inference script** | Executable script yang memakai model ACTIVE untuk memberi skor data. | `step12`, `step14` |
| **Service entry point** | Proses yang berjalan terus (persistent) atau skrip yang menyalakan/mematikan proses tersebut. | `msig_de/exporter.py`, `observability.sh`, `airflow.sh`, `12_Application/app.py` |
| **Automated checker** | Skrip yang memeriksa hasil dan memberi status lulus/gagal tanpa mengubah data bisnis. | `17_Praktikum/cek.py`, `cek_lingkungan.py`, `step15`, `step19` |
| **Reusable Python module** | File `.py` yang hanya di-import oleh file lain; tidak punya fungsi utama sendiri. | `msig_de/etl.py` |
| **Configuration file** | YAML/TOML/env yang dibaca kode; tidak dieksekusi. | `00_Project_Configuration/config.yaml` |
| **SQL script** | File `.sql` yang dijalankan oleh skrip Python (bukan oleh `psql` manual, kecuali praktikum). | `03_Database_Setup/sql/*.sql` |
| **DAG file** | File Python yang di-*parse* Airflow scheduler untuk membentuk DAG; tidak dijalankan dengan `python` langsung. | `09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py` |

**Kolom tabel.** *Invocation* = cara file dipanggil: **langsung** (manual / `make`) atau **dipanggil oleh** file lain.
*Frequency* = sekali (setup), per batch, sesekali (training/lab), atau terus-menerus (service). Semua perintah dari
**root proyek**, environment `.venv` kecuali disebut lain. Windows native: ganti `.venv/bin/python` dengan
`.venv\Scripts\python`; skrip `.sh` butuh macOS/Linux/WSL2.

## 2. Mengapa nomor step tidak mengikuti urutan folder

Nomor `stepNN` mengikuti alur cerita pipeline (generate → schema → load → full load → … → end-to-end), sedangkan
file disimpan di folder modulnya (`step09` di `06_…`, `step16` di `04_…`, `step13` di `08_…`). Urutan runtime
bootstrap yang benar: `step01 → step02 → step03 → step04 → step11 → step13`, kemudian `step05`, lalu skrip lab lain
(lihat [step_by_step_execution.md §0.3](step_by_step_execution.md#03-peta-eksekusi)). `step09`, `step10`, `step12`,
`step14`, `step16`, `step17` adalah **pembungkus standalone** atas task pipeline yang sama
(`msig_de.pipeline.run_single_task`); di produksi task itu dijalankan oleh `step04`/`step05`/Airflow.

## 3. Stage scripts step01–step20

Exit code: 0 = sukses kecuali disebut lain.

| Script | Type / Invocation | Purpose | Prerequisite | Command (argumen terverifikasi) | Input | Output | Next Step | Execution Frequency |
|---|---|---|---|---|---|---|---|---|
| `02_Synthetic_Data/step01_generate_synthetic_data.py` | Executable · langsung (`make data`, `make data-large`) | Generate dataset asuransi sintetis seeded | `.venv` | `.venv/bin/python 02_Synthetic_Data/step01_generate_synthetic_data.py --all` · opsi: `--version v1\|v2\|v3`, `--size small\|medium\|large`, `--all` | `config.yaml › dataset` | `02_Synthetic_Data/output/<v>/<size>/source/*.csv`, `manifest.json`; `02_Synthetic_Data/trainer_only/<v>/<size>/` (ground truth, trainer only) | step02 | sekali (atau saat data dibuat ulang) |
| `03_Database_Setup/step02_create_database_schema.py` | Executable · langsung (`make db`); dipanggil subprocess oleh `step20` skenario G | Buat DB, 5 schema, tabel, role, grant (+ DB benchmark) | PostgreSQL, user CREATEDB/CREATEROLE | `.venv/bin/python 03_Database_Setup/step02_create_database_schema.py --reset --bench` · opsi: `--reset` (⚠️ DROP SCHEMA CASCADE), `--bench` | `msig_de/contracts.py`, `03_Database_Setup/sql/*.sql` | DB object; rewrite `sql/02_source_tables.sql`, `sql/03_staging_tables.sql`; `15_Execution_Evidence/03_database/schema_setup_report.json` | `create_readonly_logins.py`, step03 | sekali (reset hanya dengan otorisasi) |
| `03_Database_Setup/step03_load_source_data.py` | Executable · langsung (`make load`); subprocess oleh `step20` (G, V3) | Validasi kontrak CSV lalu TRUNCATE + COPY ke `source.*`; isi classification | step01, step02 | `.venv/bin/python 03_Database_Setup/step03_load_source_data.py --version v1 --size medium` · opsi: `--version`, `--size`, `--db primary\|bench` (default `primary`) | CSV step01 | `source.*`, `governance.column_classification`, `15_Execution_Evidence/03_database/load_report_<v>_<size>_<db>.json`; **exit 2** bila `SCHEMA_DRIFT` | step04 | sekali; `--db bench` untuk M2 |
| `04_Data_Engineering_Fundamentals/step04_full_load.py` | Executable · langsung (`make full`); subprocess oleh `step20` G | FULL load 19 task (`run_pipeline("FULL")`) | step03 | `.venv/bin/python 04_Data_Engineering_Fundamentals/step04_full_load.py` · tanpa argumen | `source.*` | `staging.*`, `warehouse.*`, `monitoring.*`; `15_Execution_Evidence/04_fundamentals/full_load_<run_id>.json`; **exit 3** bila tidak SUCCESS | step11, step13 | sekali saat bootstrap / rebuild |
| `04_Data_Engineering_Fundamentals/step05_incremental_load.py` | Executable · langsung (`make incremental`); subprocess oleh `step20` G | Simulasi aktivitas + INCREMENTAL + bukti idempotensi / failure injection | step04, step11, step13 | `.venv/bin/python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --rerun` · opsi: `--simulate N` (default 0), `--inject-source dq_failure\|volume_spike\|missing_batch\|duplicate_surge\|late_batch`, `--inject transient:TASK\|fatal:TASK`, `--strategy composite\|overlap`, `--rerun` | perubahan `source.*` sejak watermark | run baru; `monitoring.watermarks`; `15_Execution_Evidence/04_fundamentals/incremental_<run_id>.json` | lab M1/M4 | per batch / lab |
| `05_AI_Assisted_SQL/step06_extract_metadata.py` | Executable · langsung; juga tombol Streamlit "Kontrol Eksekusi" (`metadata`) | Ekspor STRUKTUR DB (tanpa baris) untuk AI, role `msig_metadata_preparer` | step02 | `.venv/bin/python 05_AI_Assisted_SQL/step06_extract_metadata.py` · tanpa argumen | catalog schema `source` + `warehouse` | `05_AI_Assisted_SQL/outputs/internal/*`, `05_AI_Assisted_SQL/ai_workspace/approved_metadata/*` (`database_schema.json/.md`, `table_relationships.json`, `metadata_extraction_report.json`) | `buat_prompt.py`, step07 | sesekali (M2) |
| `05_AI_Assisted_SQL/step06b_validate_sql_pairs.py` | Checker · langsung; tombol Streamlit (`sql_pairs`) | Jalankan SQL salah vs benar, bandingkan dengan referensi independen (READ ONLY, `msig_analyst`) | step04 | `.venv/bin/python 05_AI_Assisted_SQL/step06b_validate_sql_pairs.py` · tanpa argumen | `05_AI_Assisted_SQL/sql/wrong_vs_correct/*.sql` + `pairs.yaml` | `15_Execution_Evidence/05_sql/sql_pairs_validation.json` + `.md`; **exit 1** bila ada pair FAIL | step06c | sesekali (M2) |
| `05_AI_Assisted_SQL/step06c_benchmark_sql.py` | Executable · langsung | Benchmark baseline vs optimized + `EXPLAIN (ANALYZE, BUFFERS)` di DB benchmark | step03 `--version v1 --size large --db bench` | `.venv/bin/python 05_AI_Assisted_SQL/step06c_benchmark_sql.py --runs 5` · opsi: `--runs N` (default 5), `--only CASE_ID` | `msig_ai_de_bench.source.*` | `15_Execution_Evidence/05_sql/benchmark_results.json`, `benchmark_results.md`, `plans/*.json` | step06d | sesekali (M2) |
| `05_AI_Assisted_SQL/step06d_run_dialect_examples.py` | Checker · langsung | Jalankan contoh dialek PostgreSQL (Oracle/BigQuery referensi saja) | step04 | `.venv/bin/python 05_AI_Assisted_SQL/step06d_run_dialect_examples.py` · tanpa argumen | `05_AI_Assisted_SQL/dialects/postgresql_examples.sql` | `15_Execution_Evidence/05_sql/dialect_examples_postgresql.json`; **exit 1** bila ada FAIL | lab M2 | sesekali (M2) |
| `05_AI_Assisted_SQL/step07_sample_data.py` | Executable · langsung | Sampel internal termasking (READ ONLY, `msig_source_reader`) | step03 | `.venv/bin/python 05_AI_Assisted_SQL/step07_sample_data.py --rows 200` · opsi: `--tables ...` (default customers policies claims premium_payments), `--rows N` (default `governance.sample_default_rows`), `--seed F` (default 0.42), `--synthetic` | `source.*` | `05_AI_Assisted_SQL/outputs/internal/samples/<table>_sample.csv`, `sampling_report.json` | step07b | sesekali (M2/M6) |
| `05_AI_Assisted_SQL/step07b_profile_for_ai.py` | Executable · langsung | Profil internal + ringkasan statistik tersanitasi untuk AI (k-suppression) | step03 | `.venv/bin/python 05_AI_Assisted_SQL/step07b_profile_for_ai.py` · opsi: `--tables ...` (default 6 tabel) | `source.*` | `05_AI_Assisted_SQL/outputs/internal/data_profile_internal.json`, `05_AI_Assisted_SQL/ai_workspace/approved_metadata/data_profile_ai_approved.json` | step06b | sesekali (M2/M3/M6) |
| `06_Data_Quality_Anomaly_Detection/step08_profile_data.py` | Executable · langsung (`make profile`) | YData Profiling HTML (kolom RESTRICTED dikecualikan) | step04 | `.venv/bin/python 06_Data_Quality_Anomaly_Detection/step08_profile_data.py --mode minimal` · opsi: `--mode minimal\|full` (default minimal), `--tables ...` (default claims policies premium_payments customers), `--sample N` (default 20000) | `staging.stg_*` versi terbaru | `06_Data_Quality_Anomaly_Detection/outputs/profiling/<table>_<mode>.html`, `profile_summary.json` | step10 | sesekali (M3) |
| `06_Data_Quality_Anomaly_Detection/step09_transform_data.py` | Executable (standalone task) · langsung | Jalankan task `transform` untuk satu run | run dengan `staging.raw_*` | `.venv/bin/python 06_Data_Quality_Anomaly_Detection/step09_transform_data.py --run-id <RUN_ID>` · tanpa `--run-id` = run terbaru | `staging.raw_*` | `staging.stg_*` run tsb.; JSON ringkas | step10 | debugging / lab |
| `06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py` | Checker + executable · langsung (`make dq`) | Jalankan ulang `great_expectations` + `quality_gate` untuk satu run dan tulis checklist | run dengan `staging.stg_*` | `.venv/bin/python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py --run-type FULL` · opsi: `--run-id`, `--run-type FULL\|INCREMENTAL`; default run terbaru | `staging.stg_*` | `monitoring.dq_results`, `staging.quarantine`, `06_Data_Quality_Anomaly_Detection/outputs/dq/dq_report_<run>.json`, `data_quality_checklist.md` | step12 / step16 | per lab |
| `06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py` | **Training** · langsung (`make train`); subprocess `step20` G | Latih + evaluasi Isolation Forest vs detector statistik; registry | step04 | `.venv/bin/python 06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py --activate` · opsi: `--activate` | `monitoring.batch_metrics`; ground truth trainer-only | `08_AI_Integration/models/batch_anomaly_iforest/<version>/`, `governance.model_registry`, `06_Data_Quality_Anomaly_Detection/outputs/anomaly/*` | step13 | sekali + sesekali (retrain) |
| `06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py` | **Inference** · langsung (`make detect`) | Skor batch dengan model ACTIVE + robust seasonal | step11 | `.venv/bin/python 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py --dates 2026-07-03` · opsi: `--dates D ...` (kosong = semua batch), `--run-id` (default run id baru `detect_...`) | `monitoring.batch_metrics` | `monitoring.anomaly_results` (+ alert WARNING) | review di Streamlit | per lab (di produksi: task `anomaly_inference`) |
| `08_AI_Integration/step13_train_claim_risk_model.py` | **Training** · langsung (`make train`); subprocess `step20` G | Latih LR vs RF (leakage-safe), pilih parsimony PR-AUC | step04 | `.venv/bin/python 08_AI_Integration/step13_train_claim_risk_model.py --activate` · opsi: `--activate` | `warehouse.fact_*`, `dim_policy`, `staging.stg_claim_investigation_outcomes` | `08_AI_Integration/models/claim_risk_classifier/<version>/`, `08_AI_Integration/outputs/claim_risk/claim_risk_model_evaluation.json`, registry | step05 | sekali + sesekali |
| `08_AI_Integration/step14_enrich_claim_data.py` | **Inference** · langsung (`make enrich`) | Task `claim_risk_classification` + `enrich` untuk satu run | step13 ACTIVE | `.venv/bin/python 08_AI_Integration/step14_enrich_claim_data.py --run-id <RUN_ID>` · default run terbaru | `staging.stg_claims` run tsb. | `staging.enriched_claims` (score, category, model_version, inference_timestamp) | step16 | per lab |
| `07_Pipeline_Reliability/step15_collect_pipeline_metrics.py` | Checker · langsung (`make obs-verify`) | Verifikasi stack observability live | `observability.sh start` | `.venv/bin/python 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py` · tanpa argumen | exporter :9108, Prometheus :9090, Grafana :3000 | `15_Execution_Evidence/07_reliability/observability_verification.json` | lab M4 | sesekali |
| `04_Data_Engineering_Fundamentals/step16_publish_warehouse.py` | Executable (standalone task) · langsung | `warehouse_publish` + `refresh_data_marts` + `reconciliation` satu run | gate lolos | `.venv/bin/python 04_Data_Engineering_Fundamentals/step16_publish_warehouse.py --run-id <RUN_ID>` · default run terbaru | `staging.stg_*`, `staging.enriched_claims` | `warehouse.*`, `monitoring.reconciliation` | commit watermark (oleh pipeline) | debugging / lab |
| `08_AI_Integration/step17_analyze_incident.py` | **Inference (LLM)** · langsung (`make diagnose`) | Buat incident (bila belum) + diagnosis LLM tersanitasi | run FAILED/BLOCKED | `.venv/bin/python 08_AI_Integration/step17_analyze_incident.py --mode OFFLINE_MOCK` · opsi: `--run-id` (default FAILED/BLOCKED terbaru), `--mode REAL_API\|OFFLINE_MOCK` (override `LLM_MODE`) | evidence incident | `monitoring.incidents`, `governance.llm_interactions` | human review (`msig_de.incidents review`) | per incident |
| `08_AI_Integration/step18_validate_ai_output.py` | Checker · langsung (`make validate-ai`); tombol Streamlit (`validate_ai`) | Validasi ulang output LLM + kasus adversarial | ada `governance.llm_interactions` (opsional) | `.venv/bin/python 08_AI_Integration/step18_validate_ai_output.py` · tanpa argumen | `governance.llm_interactions` | `08_AI_Integration/outputs/ai_output_validation.json` | lab M5/M6 | sesekali |
| `10_AI_Governance_Security/step19_execute_governance_checks.py` | Checker · langsung (`make governance`); subprocess `step20` F; tombol Streamlit (`governance`) | Uji allow/deny, masking, payload AI, secret/log hygiene, integritas model (transaksi di-ROLLBACK) | step02, step04 | `.venv/bin/python 10_AI_Governance_Security/step19_execute_governance_checks.py` · tanpa argumen | DB, file repo, log runtime | `10_AI_Governance_Security/outputs/governance_check_report.json`, `governance_checklist_results.md`; baris `governance.audit_log`; **exit 5** bila FAIL | step19b | sesekali (M6) |
| `10_AI_Governance_Security/step19b_retention_and_backup.py` | Executable · langsung (`make retention`) | Retensi (dry-run default) + backup `pg_dump` terverifikasi | `pg_dump`, `pg_restore` | `.venv/bin/python 10_AI_Governance_Security/step19b_retention_and_backup.py` · opsi: `--apply` (⚠️ purge), `--no-backup` | `config.yaml › retention` | `15_Execution_Evidence/10_governance/retention_backup_<ts>.json`, `13_Infrastructure/runtime/backups/*.dump`, `governance.audit_log` | — | sesekali |
| `11_End_To_End_Workshop/step20_run_end_to_end.py` | Executable · langsung (`make scenarios`); tombol Streamlit (`scenario`) | Skenario A–G + V3 dengan ekspektasi vs aktual | bootstrap lengkap | `.venv/bin/python 11_End_To_End_Workshop/step20_run_end_to_end.py --scenarios A B C D E F G V3` · opsi: `--scenarios ...` (default semua) | DB V1 | `15_Execution_Evidence/11_scenarios/scenario_<X>.json`, `scenario_summary.md`; DB `msig_ai_de_v2` (G, ⚠️ di-reset); **exit 6** bila ekspektasi gagal | M8 | per workshop |

## 4. CLI package msig_de

Modul berikut adalah **reusable module sekaligus CLI** (`python -m`). Prasyarat umum: `pip install -e .`.

| Script | Type / Invocation | Purpose | Prerequisite | Command (argumen terverifikasi) | Input | Output | Next Step | Execution Frequency |
|---|---|---|---|---|---|---|---|---|
| `msig_de/pipeline.py` | Executable + module · langsung; dipanggil BashOperator DAG 01–04 (`msig_common.pipeline_task`), Streamlit (`pipeline_incremental`, `04_pipeline.py` meng-import `run_pipeline`), `step04`/`step05`/`step09`/`step10`/`step14`/`step16`/`step17` (import) | Runner lokal + CLI per task | step03 | `.venv/bin/python -m msig_de.pipeline run --mode INCREMENTAL` · `run`: `--mode FULL\|INCREMENTAL` (default INCREMENTAL), `--scenario`, `--inject`, `--run-id`. `task <task_id> --run-id <id>`: `task_id` ∈ 19 main task + 5 failure task + `gate_branch`; opsi `--mode`, `--scenario`, `--inject`, `--orchestrator` (default `airflow`), `--error`, `--failed-task` | `source.*`, `staging.*` | `run`: JSON + **exit 3** bila tidak SUCCESS; `task`: baris stdout terakhir JSON ≤4000 karakter (XCom); `gate_branch` mencetak nama cabang | — | per batch |
| `msig_de/incidents.py` | Executable + module · langsung (review); dipanggil `pipeline.t_create_incident` / `t_human_review` / `t_notify` | Lifecycle incident; keputusan human review | ada `governance.human_review` PENDING | `.venv/bin/python -m msig_de.incidents review --review-id N --decision APPROVED --reviewer NAMA` · opsi wajib `--review-id`, `--decision APPROVED\|REJECTED`, `--reviewer`; opsional `--notes` | `governance.human_review` | update `governance.human_review` (status, reviewer, decision_notes, decided_at) | rerun bila perlu | per incident |
| `msig_de/training_tasks.py` | Executable + module · dipanggil BashOperator DAG `msig_05_model_training` (`msig_common`) | Task training untuk Airflow | step04 | `.venv/bin/python -m msig_de.training_tasks prepare_history --run-id <ID>` · `task` ∈ `prepare_history`, `train_anomaly`, `train_risk`, `evaluate`, `activate`; `--run-id` wajib; `--activate true\|false` (default `false`) | `monitoring.batch_metrics`, warehouse | model CANDIDATE (aktif hanya bila `activate --activate true`); state di `13_Infrastructure/runtime/training/` | review → aktivasi manual | mingguan (`@weekly`) |
| `msig_de/exporter.py` | **Service entry point** · dipanggil `observability.sh start`; Docker memakai `13_Infrastructure/docker/exporter_entrypoint.py` | Prometheus exporter (pull) `127.0.0.1:${EXPORTER_PORT:-9108}` | DB `monitoring.*` | `.venv/bin/python -m msig_de.exporter` · tanpa argumen (berjalan terus) | `monitoring.*` | endpoint `/metrics` | Prometheus scrape | terus-menerus |

## 5. Orchestration, observability, dan service entry point

| Script | Type / Invocation | Purpose | Prerequisite | Command | Input | Output | Next Step | Execution Frequency |
|---|---|---|---|---|---|---|---|---|
| `09_Airflow_Orchestration/airflow.sh` | Service entry point · langsung / `make airflow-init\|airflow-start\|airflow-stop` | Wrapper Airflow 2.10.5 native (LocalExecutor, metadata DB `airflow_meta`) | `.env`, `.venv-airflow` | `bash 09_Airflow_Orchestration/airflow.sh install\|init\|start\|stop\|status\|cli <args>` | `.env`, `09_Airflow_Orchestration/dags/` | `.venv-airflow/`, `09_Airflow_Orchestration/airflow_home/`, DB `airflow_meta`, proses scheduler + webserver :8080 | `af_api.py` | install/init sekali; start/stop per sesi |
| `09_Airflow_Orchestration/af_api.py` | Executable · langsung; di-import `validate_airflow.py` | Klien REST: discovery, trigger, evidence | Airflow start | `.venv/bin/python 09_Airflow_Orchestration/af_api.py dags` · `trigger DAG_ID [--conf JSON] [--run-id ID] [--wait]` · `evidence DAG_ID RUN_ID` | REST API :8080, `AIRFLOW_ADMIN_PASSWORD` | `15_Execution_Evidence/09_airflow/dag_discovery.json`, `<dag_id>/.../run_summary.json`; **exit 4** bila run tidak success | verifikasi DB | per trigger |
| `09_Airflow_Orchestration/validate_airflow.py` | Checker (state-changing) · langsung (`make airflow-validate`) | Matrix 10 DAG run nyata | Airflow start | `.venv/bin/python 09_Airflow_Orchestration/validate_airflow.py` · opsi `--only CASE ...` | Airflow + DB | `15_Execution_Evidence/09_airflow/airflow_validation_matrix.json` | — | sesekali (trainer) |
| `09_Airflow_Orchestration/dags/dag_01_basic_etl.py` … `dag_05_model_training.py` | DAG file · di-parse scheduler | DAG `msig_01_basic_etl` (manual), `msig_02_incremental_watermark` (tiap jam), `msig_03_data_quality` (manual), `msig_04_main_ai_pipeline` (harian), `msig_05_model_training` (`@weekly`) | Airflow | trigger lewat UI atau `af_api.py trigger` | `dag_run.conf` | DAG run → task `python -m msig_de.pipeline task ...` / `msig_de.training_tasks` | — | terjadwal / manual |
| `09_Airflow_Orchestration/dags/msig_common.py` | Reusable module · di-import DAG | `PY` (`.venv/bin/python`), `PROJECT`, `pipeline_task()`, `NO_RETRY_TASKS`, `DEFAULT_ARGS` | — | — | env `MSIG_PROJECT_ROOT` | BashOperator | — | — |
| `09_Airflow_Orchestration/macos_workaround/setproctitle_shim.py`, `msig_macos_fork.py` | Support file · disalin oleh `airflow.sh init` (Darwin) ke site-packages `.venv-airflow` | Hindari crash `setproctitle` dan paksa multiprocessing `fork` | macOS | (otomatis) | — | `setproctitle.py`, `msig_macos_fork.pth` | — | sekali |
| `13_Infrastructure/native/observability.sh` | Service entry point · langsung / `make obs-start\|obs-stop\|obs-status` | Start/stop/status exporter + Prometheus + Grafana | `.env`, binary prometheus + grafana | `bash 13_Infrastructure/native/observability.sh start\|stop\|status` (default `status`) | `prometheus.yml`, provisioning Grafana | proses :9108/:9090/:3000; PID & log di `13_Infrastructure/runtime/` | `step15` | per sesi |
| `13_Infrastructure/native/create_readonly_logins.py` | Executable · `make db` (setelah step02) | `CREATE/ALTER ROLE msig_grafana_reader LOGIN ... CONNECTION LIMIT 5`, `GRANT msig_monitoring_viewer` | step02, `GRAFANA_PG_PASSWORD` | `.venv/bin/python 13_Infrastructure/native/create_readonly_logins.py` · tanpa argumen | `.env` | role login PostgreSQL | `observability.sh start` | sekali (ulang bila password berubah) |
| `13_Infrastructure/grafana/build_dashboards.py` | Executable · `make dashboards` | Dashboards-as-code (5 dashboard) | `.venv` | `.venv/bin/python 13_Infrastructure/grafana/build_dashboards.py` · tanpa argumen | definisi di skrip | `13_Infrastructure/grafana/dashboards/*.json` | restart Grafana | saat dashboard diubah |
| `12_Application/app.py` | Service entry point · `make app` | Streamlit learning dashboard (section A–H) | `.venv` | `.venv/bin/streamlit run 12_Application/app.py --server.port 8501 --server.address 127.0.0.1` | DB (read), evidence | UI :8501 | — | terus-menerus saat dipakai |
| `13_Infrastructure/docker/exporter_entrypoint.py` | Service entry point (Docker, **BLOCKED**) · CMD container exporter | Exporter di container, bind `0.0.0.0:9108` | Docker | (oleh Compose profile `observability`) | `monitoring.*` | `/metrics` | — | terus-menerus |
| `13_Infrastructure/docker/initdb/99_create_logins.sh` | Support script (Docker, **BLOCKED**) · initdb container postgres | Buat login read-only di container | Docker | (oleh image postgres saat init) | env Docker | role | — | sekali per volume |

## 6. Streaming dan CDC

| Script | Type / Invocation | Purpose | Prerequisite | Command | Input | Output | Next Step | Execution Frequency |
|---|---|---|---|---|---|---|---|---|
| `04_Data_Engineering_Fundamentals/streaming/run_streaming_demo.py` | Executable · `make streaming` | Demo LOCAL_LOG (pengganti Kafka): outbox relay, DLQ, retry duplicate, crash consumer, replay, latency | step02, step05 (outbox) | `.venv/bin/python 04_Data_Engineering_Fundamentals/streaming/run_streaming_demo.py` · tanpa argumen (mereset data demo dulu) | `source.outbox_events` (read), event sintetis | `staging.stream_*`, `13_Infrastructure/runtime/stream_log/`, `15_Execution_Evidence/04_streaming/streaming_demo_results.json`; **exit 1** bila check gagal | lab M1 | sesekali |
| `04_Data_Engineering_Fundamentals/streaming/producer.py` | Executable + module · langsung; di-import demo | Produce event sintetis / relay outbox | — | `.venv/bin/python 04_Data_Engineering_Fundamentals/streaming/producer.py --source synthetic --count 50` · opsi `--source synthetic\|outbox`, `--mode local\|kafka`, `--count` (50), `--schema-version` (1), `--topic` | outbox / sintetis | event log | consumer | sesekali |
| `04_Data_Engineering_Fundamentals/streaming/consumer.py` | Executable + module · langsung; di-import demo | Consumer idempotent → `staging.stream_claim_events` | event log | `.venv/bin/python 04_Data_Engineering_Fundamentals/streaming/consumer.py --mode local` · opsi `--mode local\|kafka`, `--group` (`claims-sink`), `--topic`, `--replay-from`, `--max-records` (1000) | event log | `staging.stream_claim_events`, `staging.stream_consumer_offsets`, DLQ file | — | sesekali |
| `04_Data_Engineering_Fundamentals/streaming/event_contract.py` | Module + CLI kecil · di-import producer/consumer | JSON Schema envelope event v1/v2 | — | `.venv/bin/python 04_Data_Engineering_Fundamentals/streaming/event_contract.py` (mencetak schema) | — | stdout | — | — |
| `04_Data_Engineering_Fundamentals/streaming/cdc/debezium_consumer.py` | Executable · langsung | Parse event Debezium (sample); mode Kafka **BLOCKED** | — | `.venv/bin/python 04_Data_Engineering_Fundamentals/streaming/cdc/debezium_consumer.py --samples` · opsi `--samples`, `--kafka` | sample event | stdout / mirror | — | sesekali |
| `04_Data_Engineering_Fundamentals/streaming/cdc/register_connector.sh` | Support script (**BLOCKED**, Docker profile `cdc`) | Daftarkan connector Debezium | Kafka Connect | `bash 04_Data_Engineering_Fundamentals/streaming/cdc/register_connector.sh http://localhost:8083` | config connector | connector | — | sekali |

## 7. Praktikum dan automated checker

| Script | Type / Invocation | Purpose | Prerequisite | Command | Input | Output | Next Step | Execution Frequency |
|---|---|---|---|---|---|---|---|---|
| `17_Praktikum/00_Persiapan/cek_lingkungan.py` | Checker (read-only) · langsung; tombol Streamlit (`env_check`) | Cek kesiapan laptop | `.venv` | `.venv/bin/python 17_Praktikum/00_Persiapan/cek_lingkungan.py` · tanpa argumen | env, `.env`, DB | terminal; **exit 1** bila wajib gagal | Lab M1 | sekali per laptop |
| `17_Praktikum/cek.py` | Checker (read-only/ROLLBACK) · langsung; tombol Streamlit (`cek_latihan`, `cek_kunci`) | Pemeriksa otomatis per modul | lab terkait | `.venv/bin/python 17_Praktikum/cek.py M1` · `modul` ∈ `M1`…`M8`, `semua`; `--kunci` (trainer), `--json FILE` | DB + `17_Praktikum/M*/latihan/` | status LULUS/GAGAL/LEWATI; JSON opsional; **exit 1** bila wajib gagal | modul berikutnya | per modul |
| `17_Praktikum/jalankan_sql.py` | Executable · langsung | Jalankan satu file `.sql` ke DB praktikum (pengganti `psql`, lintas OS) | `.env` | `.venv/bin/python 17_Praktikum/jalankan_sql.py 17_Praktikum/M6_Governance_Security/latihan/m6_role_auditor.sql --tampil` · `file` wajib; `--tampil` | file SQL | perubahan sesuai isi SQL; hasil SELECT terakhir bila `--tampil` | `cek.py` | per lab |
| `17_Praktikum/M2_AI_Assisted_SQL/buat_prompt.py` | Executable · langsung | Susun prompt AI aman dari metadata yang disetujui (tanpa DB, tanpa AI) | step06 | `.venv/bin/python 17_Praktikum/M2_AI_Assisted_SQL/buat_prompt.py` · tanpa argumen | `05_AI_Assisted_SQL/prompts/_common_context.md`, `ai_workspace/approved_metadata/database_schema.md` | `17_Praktikum/M2_AI_Assisted_SQL/latihan/m2_prompt_siap_tempel.md` | lab M2 | per lab |
| `17_Praktikum/buat_paket_peserta.py` | Executable · langsung (**TRAINER**) | Bangun ZIP peserta tanpa secret, data, evidence, `kunci/` | — | `.venv/bin/python 17_Praktikum/buat_paket_peserta.py` · opsi `--dengan-kunci` (paket trainer), `--out PATH` | repo | file ZIP | distribusi | per angkatan |
| `17_Praktikum/_labkit.py` | Reusable module · di-import `cek.py`, `jalankan_sql.py` | Helper checker (`Laporan`, `muat_modul`, query) | — | — | — | — | — | — |
| `17_Praktikum/M1_Fundamentals/latihan/m1_watermark.py`, `M3_Data_Quality_Anomaly/latihan/m3_rule_baru.py`, `m3_detektor.py`, `M5_AI_Pipeline_Workflow/latihan/m5_validasi_llm.py`, `latihan/dags/m5_dag_latihan.py`, `M6_Governance_Security/latihan/m6_privasi.py` | File latihan peserta · **tidak dijalankan langsung**; dimuat `cek.py` via `muat_modul` (M3 rule juga lewat env `MSIG_EXTRA_RULES`) | Template yang diisi peserta | LAB.md modul | diperiksa dengan `cek.py M<n>` | — | — | — | per lab |

> **TRAINER ONLY.** Padanan jawaban berada di `17_Praktikum/*/kunci/` dan panduan di `17_Praktikum/CATATAN_TRAINER.md`.
> Keduanya tidak ikut paket peserta (`buat_paket_peserta.py`) dan tidak direproduksi di dokumen ini. Trainer
> memeriksa kunci dengan `.venv/bin/python 17_Praktikum/cek.py <M> --kunci`.

## 8. Utilitas aplikasi dan evidence

| Script | Type / Invocation | Purpose | Prerequisite | Command | Input | Output | Next Step | Execution Frequency |
|---|---|---|---|---|---|---|---|---|
| `12_Application/make_trainer_hash.py` | Executable · langsung | Buat `MSIG_TRAINER_PASSWORD_HASH` (PBKDF2-SHA256, 240.000 iterasi) | `.venv` | `.venv/bin/python 12_Application/make_trainer_hash.py` (password diketik via getpass) | password | baris hash untuk `.env` | restart Streamlit | sekali |
| `12_Application/capture_screenshots.py` | Executable · langsung | Screenshot Streamlit via headless Chrome | Chrome, Streamlit berjalan | `.venv/bin/python 12_Application/capture_screenshots.py --base http://127.0.0.1:8501` · opsi `--base` (default `http://127.0.0.1:8599`), `--out` (default `15_Execution_Evidence/12_application/screenshots`), `--wait` (12) | UI | PNG | — | sesekali |
| `13_Infrastructure/capture_tool_screenshots.py` | Executable · langsung | Screenshot Grafana, Prometheus, Airflow | Chrome, service berjalan | `.venv/bin/python 13_Infrastructure/capture_tool_screenshots.py` · opsi `--airflow-run-id` | UI | `15_Execution_Evidence/screenshots/<name>.png` | — | sesekali |

## 9. Reusable Python modules (tidak dijalankan langsung)

Package `msig_de/` berisi logika bersama karena nama folder bernomor (`04_…`) bukan identifier Python yang valid.
Penjelasan per fungsi: [library_reference.md](library_reference.md) dan MASTER walkthrough.

| Module | Tanggung jawab | Di-import oleh (contoh) |
|---|---|---|
| `msig_de/config.py` | `CFG` (config.yaml), `PATHS`, `env()`, `dataset_selection()`, `load_dotenv` | semua |
| `msig_de/db.py` | `database_url`, `get_engine`, `role_session` (SET LOCAL ROLE), `read_sql`, `scalar`, `copy_dataframe`, `run_sql_file` | semua skrip DB |
| `msig_de/contracts.py` | Data contract source, `LOAD_ORDER`, `generate_source_ddl` | step02, step03 |
| `msig_de/synthetic.py` | `Generator` data + injeksi DQ/anomali + ground truth | step01 |
| `msig_de/schema_validation.py` | `validate_columns` (drift: missing CRITICAL, added WARNING, tipe) | step03, task `schema_validation` |
| `msig_de/etl.py` | Extract watermark komposit, raw staging, transform | pipeline |
| `msig_de/quality.py` | `RULES`, `load_extra_rules`, quarantine, gate | pipeline, step10 |
| `msig_de/gx_suite.py` | Suite Great Expectations | pipeline |
| `msig_de/warehouse.py` | Upsert star schema, marts (`04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql`), reconciliation, `commit_watermark` | pipeline |
| `msig_de/anomaly.py`, `msig_de/anomaly_model.py` | `compute_batch_metrics`; `train`, `infer` | pipeline, step11, step12, training_tasks |
| `msig_de/risk.py` | `train`, `score_run`, `write_enrichment`, `categorize` | pipeline, step13, step14, training_tasks |
| `msig_de/model_registry.py` | `save_and_register`, `activate`, `load_active` (verifikasi SHA-256) | training, inference |
| `msig_de/llm.py` | `build_payload`, `validate_output`, `diagnose` (`DiagnosisModel`) | incidents, step18 |
| `msig_de/runtime.py` | `new_run_id`, `safe_run_id`, `run_task` (retry/timeout/metrics) | pipeline |
| `msig_de/security.py`, `msig_de/logging_utils.py` | Redaksi, masking, pseudonymization (`PSEUDONYM_SALT`), injection filter; log JSON tersanitasi | semua |
| `msig_de/simulator.py` | `simulate_batch` (source + outbox atomik) | step05, step20, validate_airflow, Streamlit |
| `05_AI_Assisted_SQL/sql_safety.py` | Helper stage 05 (`column_policy`) | step06*, step07* |
| `04_Data_Engineering_Fundamentals/streaming/local_log.py`, `kafka_client.py` | Event log JSONL lokal; klien Kafka (**NOT EXECUTED**) | producer, consumer |
| `12_Application/app_common.py`, `12_Application/learning/*.py`, `12_Application/views/*.py` | Helper UI, auth, catalog, exec_control (allowlist subprocess), halaman | `app.py` |

## 10. Configuration files

| File | Dibaca oleh | Isi utama |
|---|---|---|
| `00_Project_Configuration/config.yaml` | `msig_de/config.py` (`CFG`) | database, dataset, pipeline, data_quality, anomaly, risk_model, llm, governance, observability, retention. Rujukan: [configuration_reference.md](configuration_reference.md) |
| `.env.example` → `.env` | `msig_de/config.py`, `airflow.sh`, `observability.sh` | Rahasia & mode (nama variabel di [environment_setup.md §7](environment_setup.md#7-proses-e3--environment-variables-env)) |
| `pyproject.toml` | pip, pytest | package `msig_de`, marker `integration`, `slow` |
| `requirements.txt`, `requirements.lock.txt`, `requirements-airflow.txt` | pip | dependency |
| `.streamlit/config.toml` | Streamlit | konfigurasi UI |
| `05_AI_Assisted_SQL/sql/wrong_vs_correct/pairs.yaml` | step06b | manifest pasangan SQL + query referensi |
| `05_AI_Assisted_SQL/ai_workspace/.claude/settings.json`, `.claudeignore` | Claude Code (bila folder dibuka sebagai workspace) | deny-list akses AI |
| `10_AI_Governance_Security/governance_checklist.yaml` | tidak di-import kode Python (dokumen checklist terstruktur) | daftar kontrol governance |
| `13_Infrastructure/prometheus/prometheus.yml`, `alert_rules.yml`, `recording_rules.yml`, `praktikum_rules.yml` | Prometheus | scrape 15s, rules |
| `13_Infrastructure/grafana/provisioning/datasources/datasources.yml`, `provisioning/dashboards/dashboards.yml` | Grafana | datasource `prometheus`, `monitoringdb`; provider dashboard |
| `13_Infrastructure/docker/docker-compose.yml`, `prometheus/prometheus.docker.yml`, `.env.docker.example` | Docker Compose (**BLOCKED**) | profile core/airflow/observability/app/streaming/cdc |

## 11. SQL scripts

| File | Dijalankan oleh | Tujuan |
|---|---|---|
| `03_Database_Setup/sql/01_create_schemas.sql` … `07_roles_and_grants.sql` | `step02` via `msig_de.db.run_sql_file` (urut 01→07, satu transaksi). `02_source_tables.sql` dan `03_staging_tables.sql` **di-generate ulang** setiap step02 | Schema, tabel, role, grant |
| `04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql` | `msig_de/warehouse.py` (task `refresh_data_marts`) | Refresh mart ELT |
| `04_Data_Engineering_Fundamentals/streaming/sql/01_stream_tables.sql` | demo streaming | `staging.stream_claim_events`, `stream_consumer_offsets`, `stream_outbox_relay_progress` |
| `05_AI_Assisted_SQL/sql/wrong_vs_correct/*_wrong.sql`, `*_correct.sql` | `step06b` | Contoh kesalahan SQL vs perbaikan (materi M2) |
| `05_AI_Assisted_SQL/dialects/postgresql_examples.sql` | `step06d` | Contoh dialek yang dieksekusi |
| `05_AI_Assisted_SQL/dialects/oracle_reference.sql`, `bigquery_reference.sql` | tidak dieksekusi (referensi) | Perbandingan dialek |
| `17_Praktikum/M*/latihan/*.sql` | peserta via `17_Praktikum/jalankan_sql.py`; diperiksa `cek.py` | Template latihan |
| `17_Praktikum/M5_AI_Pipeline_Workflow/perbaiki_upstream.sql` | peserta via `jalankan_sql.py` (lab M5) | Perbaikan data upstream sebelum safe rerun |

## 12. Peta pemanggilan antar-file

```mermaid
flowchart LR
  MK[Makefile] --> S01[step01..step20]
  MK --> OBS[observability.sh]
  MK --> AFS[airflow.sh]
  MK --> APP[12_Application/app.py]
  S04[step04 / step05] --> PIPE[msig_de.pipeline.run_pipeline]
  S09[step09/10/14/16/17] --> RST[msig_de.pipeline.run_single_task]
  PIPE --> RST
  RST --> TASKS[t_task functions: etl, quality, gx_suite, anomaly, risk, warehouse, incidents]
  S20[step20] -->|subprocess| S02x[step02, step03, step04, step05, step11, step13, step19]
  DAG[DAG 01-04 BashOperator] -->|python -m msig_de.pipeline task| RST
  DAG5[DAG 05] -->|python -m msig_de.training_tasks| TT[training_tasks]
  TT --> AM[anomaly_model.train / risk.train]
  S11[step11 / step13] --> AM
  OBS -->|python -m msig_de.exporter| EXP[exporter]
  VAL[validate_airflow.py] --> AFAPI[af_api.py]
  APP --> EXC[learning/exec_control allowlist]
  EXC -->|subprocess| ALLOW[cek_lingkungan, cek.py, step06, step06b, step18, step19, step20, pipeline run, observability.sh status]
  CEK[cek.py] --> LAT[latihan/*.py via muat_modul]
```

## 13. Keamanan eksekusi: read-only, state-changing, dan --help

> **Peringatan.** Beberapa skrip **tidak punya argparse**, sehingga `--help` diabaikan dan skrip **langsung bekerja**.
> Contoh berbahaya: `.venv/bin/python 04_Data_Engineering_Fundamentals/step04_full_load.py --help` menjalankan full
> load; `create_readonly_logins.py --help` mengubah password role. Jangan memakai `--help` untuk menebak isi skrip;
> baca docstring di kepala file.

| Kelompok | Skrip | Mengubah state? | `--help` aman? |
|---|---|---|---|
| Destruktif | `step02 --reset`, `step03` (TRUNCATE source), `step19b --apply`, `step20` (G me-reset `msig_ai_de_v2`), `make clean-runtime` | **Ya — butuh otorisasi** | step02/03/19b/20: ya (argparse di awal `main`) |
| Menulis DB/model | `step04`, `step05`, `step09`, `step10`, `step11`, `step12`, `step13`, `step14`, `step16`, `step17`, `msig_de.pipeline`, `msig_de.training_tasks`, `msig_de.incidents review`, `validate_airflow.py`, `af_api.py trigger`, `run_streaming_demo.py`, `create_readonly_logins.py`, `step19` (audit log), `jalankan_sql.py` | Ya | step04, step19, `run_streaming_demo.py`, `create_readonly_logins.py`: **tidak** (tanpa argparse). Lainnya: ya — step09/10/11/12/13/14/16/17 mem-parse argumen di level modul sebelum query; `msig_de.*` CLI dan step05 di awal `main` |
| Menulis file saja | `step01`, `step06`, `step07`, `step07b`, `step08`, `step18`, `step15`, `build_dashboards.py`, `buat_prompt.py`, `buat_paket_peserta.py`, `capture_*` | file lokal / evidence | step06, step18, step15, `build_dashboards.py`, `buat_prompt.py`: **tidak** (tanpa argparse). step01/07/07b/08, `buat_paket_peserta.py`, `capture_*`: ya |
| Read-only | `cek.py`, `cek_lingkungan.py`, `step06b`, `step06c`, `step06d` (READ ONLY transaksi; step06c membuat/menghapus index helper di DB benchmark), `af_api.py dags`, `observability.sh status`, `airflow.sh status` | Tidak (kecuali evidence JSON / index benchmark sementara) | `cek.py`: ya; step06b/06d, `cek_lingkungan.py`: tanpa argparse (langsung jalan, aman) |
| Service | `msig_de.exporter`, `observability.sh start`, `airflow.sh start`, `app.py` | proses | exporter: tanpa argparse (langsung start server) |

## 14. Validasi dan troubleshooting katalog

**Cara memverifikasi katalog ini terhadap kode** (root proyek, `.venv`, read-only):

```bash
.venv/bin/python -m msig_de.pipeline task --help
.venv/bin/python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --help
.venv/bin/python 17_Praktikum/cek.py --help
make -n bootstrap
```

Expected: usage `python -m msig_de.pipeline task [-h] --run-id RUN_ID [--mode MODE] [--scenario SCENARIO] [--inject
INJECT] [--orchestrator ORCHESTRATOR] [--error ERROR] [--failed-task FAILED_TASK]`; step05 menampilkan `--simulate`,
`--inject-source`, `--inject`, `--strategy {composite,overlap}`, `--rerun`; `cek.py` menampilkan
`{M1,M2,M3,M4,M5,M6,M7,M8,semua}`; `make -n bootstrap` mencetak 7 baris perintah (step01, step02, create_readonly_logins,
step03, step04, step11, step13).

| Gejala | Penyebab | Perbaikan |
|---|---|---|
| `ModuleNotFoundError: msig_de` | skrip dijalankan dengan Python lain | gunakan `.venv/bin/python`; `pip install -e .` |
| `unrecognized arguments` | argumen tidak ada di skrip | cek kolom Command di tabel ini |
| Skrip standalone memproses run yang salah | tanpa `--run-id` memakai run terbaru | beri `--run-id` eksplisit dari `monitoring.pipeline_runs` |
| `step17` tidak menemukan run | tidak ada run FAILED/BLOCKED | jalankan D3 di runbook atau beri `--run-id` |
| Exit code non-zero | 1 (checker/step06b/06d/demo streaming), 2 (drift step03), 3 (pipeline tidak SUCCESS), 4 (DAG run gagal, af_api), 5 (governance FAIL), 6 (skenario gagal) | baca output JSON/evidence skrip tersebut |

**Next step:** jalankan urutan di [step_by_step_execution.md](step_by_step_execution.md); untuk detail fungsi per
modul lihat [library_reference.md](library_reference.md).
