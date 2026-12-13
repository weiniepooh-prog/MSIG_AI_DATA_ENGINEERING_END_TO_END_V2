"""Katalog 15 step pembelajaran dengan 15-section standard + graf 3 execution lifecycle.

Isi diverifikasi terhadap source code (2026-12-13). Graf Lifecycle 3 (operational pipeline) TIDAK ditulis tangan:
dibangun dari msig_de.pipeline.MAIN_TASKS/FAILURE_TASKS dan dependensi DAG 04
(09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py) — lihat pipeline_edges().
Field `doc` = judul section di 16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md.
"""
from __future__ import annotations

SECTIONS = [
    ("name", "Step Name"), ("business", "Business Context"), ("objective", "Technical Objective"),
    ("prerequisite", "Prerequisite"), ("trigger", "Trigger"), ("entry", "Entry Point"),
    ("source", "Source Code"), ("config", "Configuration"), ("input", "Input"), ("logic", "Processing Logic"),
    ("output", "Output"), ("destination", "Destination"), ("next", "Next Step"), ("validation", "Validation"),
    ("evidence", "Execution Evidence"),
]

STEPS: dict[int, dict] = {
    1: dict(
        name="Configuration", lifecycle="setup", tasks=[],
        business="Satu sumber parameter agar perilaku pipeline (threshold DQ, retry, SLA, model) bisa diaudit dan "
                 "diubah tanpa mengubah kode.",
        objective="Memuat config.yaml sekali per proses (lru_cache) dan .env (dotenv) untuk kredensial; menyediakan "
                  "PATHS dan dataset_selection (CLI > env > YAML).",
        prerequisite="Repository + .venv; file .env diisi dari .env.example (tidak pernah di-commit).",
        trigger="Implicit — setiap import msig_de.config oleh script/task mana pun.",
        entry="Tidak dijalankan sendiri; di-import (from msig_de.config import CFG, PATHS, env).",
        source=[("msig_de/config.py", "load_config, env, dataset_selection, Paths"),
                ("00_Project_Configuration/config.yaml", "—")],
        config="pipeline.* (retry, task_timeout_seconds, freshness_sla_hours, duration_sla_seconds), data_quality.*, "
               "anomaly.*, risk_model.*, llm.*, governance.*, observability.*, retention.*",
        input="00_Project_Configuration/config.yaml, .env (nilai secret tidak pernah ditampilkan).",
        logic="YAML di-parse → dict CFG; env() membaca os.environ setelah load_dotenv; Paths menghitung folder "
              "runtime/dataset dari PROJECT_ROOT.",
        output="Dict CFG + objek PATHS di memori proses.",
        destination="Dipakai etl, quality, anomaly, risk, llm, runtime (retry/timeout), exporter.",
        next="Step 2 Data Contract, Step 3 Database Setup.",
        validation="Halaman ini menampilkan nilai aktif yang dibaca dari CFG proses Streamlit (bukan salinan).",
        evidence="Nilai CFG aktual + daftar file/function pemakai (grep statis).",
        doc="STEP FOUND-01 — Configuration"),
    2: dict(
        name="Data Contract", lifecycle="setup", tasks=["schema_validation"],
        business="Kesepakatan struktur data source: tipe, nullable, PK/FK, klasifikasi sensitivitas — dasar DDL, "
                 "drift detection, metadata AI, dan governance.",
        objective="Satu definisi Python (TABLES) yang dipakai ulang oleh DDL generation, schema validation, metadata "
                  "extraction, dan column_classification.",
        prerequisite="Step 1.",
        trigger="Implicit — di-import oleh step02, step03, etl, schema_validation, step06.",
        entry="msig_de/contracts.py (data, bukan script).",
        source=[("msig_de/contracts.py", "TABLES, LOAD_ORDER, VALID_VALUES, generate_source_ddl, classification, is_sensitive"),
                ("msig_de/schema_validation.py", "validate_columns, validate_dataframe"),
                ("03_Database_Setup/step03_load_source_data.py", "register_classification")],
        config="Tidak ada di config.yaml — contract adalah kode yang direview.",
        input="Definisi kolom (name, type, nullable, classification, description).",
        logic="generate_source_ddl() merender CREATE TABLE + PK/FK + index (updated_at, pk); classification() "
              "→ governance.column_classification; column_types() → pembanding schema validation.",
        output="DDL source, registry klasifikasi, expected schema.",
        destination="source.* (via step02), governance.column_classification (via step03), schema_validation.json per run.",
        next="Step 3 (DDL), Step 6 (schema validation).",
        validation="Bandingkan contract vs information_schema aktual (Step 3) dan hasil schema_validation per run (Step 6).",
        evidence="Isi TABLES aktual + DDL yang di-generate saat halaman dibuka (string, tidak dieksekusi).",
        doc="STEP FOUND-02 — Data Contract"),
    3: dict(
        name="Database Setup", lifecycle="setup", tasks=[],
        business="Menyiapkan schema berlapis (source → staging → warehouse) dan role least-privilege sebelum ada data.",
        objective="Membuat schema, tabel, index, role NOLOGIN + GRANT, tabel monitoring/governance.",
        prerequisite="PostgreSQL lokal hidup; Step 1–2.",
        trigger="Manual, sekali (make db). DESTRUKTIF dengan --reset — tidak disediakan sebagai tombol di Streamlit.",
        entry="python 03_Database_Setup/step02_create_database_schema.py --reset --bench; "
              "python 13_Infrastructure/native/create_readonly_logins.py",
        source=[("03_Database_Setup/step02_create_database_schema.py", "main"),
                ("03_Database_Setup/sql/*.sql", "DDL staging/warehouse/monitoring/governance, roles, grants"),
                ("msig_de/db.py", "get_engine, role_session, run_sql_file")],
        config="database.* (config.yaml) + LOCAL_DB_* di .env",
        input="contracts.generate_source_ddl() + file SQL 03_Database_Setup/sql/.",
        logic="DROP/CREATE schema (opsi --reset) → DDL → roles → grants → database benchmark (opsi --bench).",
        output="Schema source/staging/warehouse/monitoring/governance, 8 role msig_*.",
        destination="PostgreSQL database proyek.",
        next="Step 4 Synthetic Data & Source Loading.",
        validation="information_schema/pg_catalog: tabel, PK/FK, index, role ada dan sesuai contract.",
        evidence="Query catalog aktual (current state).",
        doc="STEP SETUP-04 — Schema, tables, roles, grants (step02)"),
    4: dict(
        name="Synthetic Data & Source Loading", lifecycle="setup", tasks=[],
        business="Data asuransi sintetis realistis (dengan masalah kualitas yang disengaja) agar DQ, anomali, dan "
                 "risk model punya kasus nyata tanpa data pribadi asli.",
        objective="Generate CSV per tabel (v1/v2/v3 × small/medium/large) lalu load ke schema source sesuai LOAD_ORDER.",
        prerequisite="Step 3.",
        trigger="Manual (make data, make load).",
        entry="python 02_Synthetic_Data/step01_generate_synthetic_data.py --all; "
              "python 03_Database_Setup/step03_load_source_data.py --version v1 --size medium",
        source=[("msig_de/synthetic.py", "Generator"),
                ("03_Database_Setup/step03_load_source_data.py", "main, register_classification"),
                ("msig_de/db.py", "copy_dataframe")],
        config="dataset.* (version, size, seed) di config.yaml; DATASET_VERSION/DATASET_SIZE (env) atau --version/--size.",
        input="Parameter Generator (seed, ukuran).",
        logic="Generator membuat tabel + menyuntikkan masalah (duplikat, nilai invalid, late arrival); ground truth ke "
              "trainer_only/ (tidak di-load); step03 COPY ke source.* + isi column_classification.",
        output="CSV di 02_Synthetic_Data/output/<v>/<size>/ + baris di source.*",
        destination="source.* , governance.column_classification",
        next="Lifecycle 3 — full load (step04) lalu Lifecycle 2 (training).",
        validation="Row count per tabel source; load report di 15_Execution_Evidence/03_database/.",
        evidence="Row count aktual dari source.* + load_report_*.json.",
        doc="STEP SETUP-06 — Load source data (step03)"),
    5: dict(
        name="Data Ingestion & Watermark", lifecycle="pipeline",
        tasks=["initialize", "source_availability", "incremental_extract", "raw_staging"],
        business="Mengambil hanya perubahan sejak run sukses terakhir tanpa kehilangan atau menggandakan data.",
        objective="Extract source dengan composite watermark (updated_at, pk) dan upper bound now()-safety_lag; "
                  "simpan pending watermark; landing Parquet → staging.raw_*.",
        prerequisite="Step 4; untuk INCREMENTAL: watermark sudah pernah di-commit.",
        trigger="Scheduled (Airflow DAG 04) atau manual (run_pipeline / step04 / step05).",
        entry="python -m msig_de.pipeline run --mode INCREMENTAL | Airflow: python -m msig_de.pipeline task incremental_extract --run-id …",
        source=[("msig_de/pipeline.py", "t_initialize, t_source_availability, t_incremental_extract, t_raw_staging"),
                ("msig_de/etl.py", "get_watermark, extract, source_availability, load_raw")],
        config="pipeline.watermark_strategy, safety_lag_seconds, incremental_tables, freshness_sla_hours",
        input="source.* (role msig_source_reader), monitoring.watermarks.",
        logic="FULL: semua baris ≤ upper bound. INCREMENTAL: (updated_at, pk) > (last_updated_at, last_pk) AND "
              "updated_at ≤ upper_bound. Pending watermark dicatat; commit HANYA di Step 13.",
        output="Landing Parquet per tabel, staging.raw_* (TEXT), monitoring.watermark_pending.",
        destination="<runtime>/runs/<run_id>/landing/, staging.raw_*, monitoring.watermark_pending",
        next="Step 6 Schema Validation.",
        validation="rows_extracted (metric) = raw_rows; pending low → new; watermark committed tidak berubah sebelum publish.",
        evidence="monitoring.watermark_pending + task_runs + metrics untuk Run ID terpilih.",
        doc="STEP RUN-03 — incremental_extract"),
    6: dict(
        name="Schema Validation", lifecycle="pipeline", tasks=["schema_validation"],
        business="Mendeteksi schema drift di source sebelum data rusak masuk staging.",
        objective="Bandingkan kolom & tipe file landing dengan data contract.",
        prerequisite="Step 5 (file landing ada).",
        trigger="Task pipeline (NO_RETRY — kegagalan deterministik).",
        entry="pipeline task schema_validation",
        source=[("msig_de/pipeline.py", "t_schema_validation"),
                ("msig_de/schema_validation.py", "validate_columns, validate_dataframe, _castable")],
        config="contracts.TABLES (expected).",
        input="Parquet landing per tabel.",
        logic="missing_columns / added_columns / type_violations (uji cast sampel ≤5000 baris). Tabel tidak compatible "
              "→ RuntimeError → run FAILED, data tidak masuk staging.",
        output="schema_validation.json per run.",
        destination="<runtime>/runs/<run_id>/schema_validation.json",
        next="raw_staging → transform (Step 7–8).",
        validation="Semua tabel compatible=true, severity OK/WARNING.",
        evidence="schema_validation.json Run ID terpilih + perbandingan contract vs information_schema (current state).",
        doc="STEP RUN-04 — schema_validation"),
    7: dict(
        name="Data Profiling", lifecycle="pipeline", tasks=["transform", "profile"],
        business="Memberi gambaran statistik data untuk MANUSIA (bukan keputusan otomatis).",
        objective="Profil ringan per run: rows, completeness, null rate, distinct (4 tabel stg_*).",
        prerequisite="transform selesai (staging.stg_* run ini).",
        trigger="Task pipeline (paralel dengan great_expectations & batch_metrics di DAG 04).",
        entry="pipeline task profile | laporan lengkap: python 06_Data_Quality_Anomaly_Detection/step08_profile_data.py",
        source=[("msig_de/pipeline.py", "t_profile"), ("msig_de/etl.py", "read_stg, transform, cleanse")],
        config="—",
        input="staging.stg_claims/policies/customers/premium_payments (_run_id = run).",
        logic="Profiling = deskripsi; validation (Step 8) = aturan lulus/gagal. Profil tidak memblokir pipeline.",
        output="profile.json + metrik completeness_ratio per tabel.",
        destination="<runtime>/runs/<run_id>/profile.json, monitoring.metrics",
        next="Step 10 Quality Gate (tidak memakai profil; hanya informasi).",
        validation="profile.json ada; completeness masuk akal.",
        evidence="profile.json Run ID terpilih.",
        doc="STEP RUN-07 — profile"),
    8: dict(
        name="Data Quality Validation", lifecycle="pipeline", tasks=["great_expectations", "quality_gate"],
        business="Memastikan data yang dipublikasikan memenuhi aturan bisnis; baris buruk dikarantina, bukan dihapus.",
        objective="GX (batch-level expectation) + custom row-level rules dengan severity dan aksi.",
        prerequisite="transform selesai.",
        trigger="Task great_expectations (paralel) dan quality_gate (memanggil quality.evaluate).",
        entry="pipeline task great_expectations | pipeline task quality_gate | manual: step10_validate_data_quality.py",
        source=[("msig_de/gx_suite.py", "_suites, validate_frame, run_gx"),
                ("msig_de/quality.py", "RULES, active_rules, load_extra_rules, evaluate, decide_gate"),
                ("msig_de/contracts.py", "VALID_VALUES")],
        config="data_quality.block_on, allow_warnings, max_error_rate_before_critical, quarantine_on; MSIG_EXTRA_RULES (env)",
        input="staging.stg_* run ini + reference sets.",
        logic="Rule ERROR yang gagal > max_error_rate_before_critical dieskalasi ke CRITICAL. ERROR/CRITICAL → baris ke "
              "staging.quarantine + _dq_status. WARNING dicatat saja.",
        output="monitoring.dq_results, staging.quarantine, gx_results.json.",
        destination="monitoring.dq_results, staging.quarantine, <run_dir>/gx_results.json",
        next="Step 10 Quality Gate.",
        validation="dq_results per rule: evaluated_rows, failed_rows, failure_rate, passed.",
        evidence="dq_results + agregat quarantine untuk Run ID terpilih (payload PII tidak ditampilkan).",
        doc="5.6 Custom DQ Rules"),
    9: dict(
        name="Batch Anomaly Detection", lifecycle="pipeline", tasks=["batch_metrics", "anomaly_inference"],
        business="Mendeteksi hari yang tidak wajar (lonjakan volume, batch hilang, duplikat) untuk investigasi.",
        objective="Hitung batch metrics harian lalu skor dengan Isolation Forest aktif + detektor robust seasonal.",
        prerequisite="Model anomali aktif (Lifecycle 2); tanpa model → NO_ACTIVE_MODEL (hanya detektor statistik).",
        trigger="Task pipeline batch_metrics → anomaly_inference.",
        entry="pipeline task anomaly_inference | manual: step12_detect_anomaly.py",
        source=[("msig_de/anomaly.py", "compute_batch_metrics, build_features, statistical_detectors"),
                ("msig_de/anomaly_model.py", "_if_score, infer"), ("msig_de/model_registry.py", "load_active")],
        config="anomaly.isolation_forest.features, threshold_quantile, rolling_window_days, zscore_threshold",
        input="monitoring.batch_metrics.",
        logic="score = −decision_function(X): dibalik agar 'lebih tinggi = lebih aneh'. Threshold = kuantil 0.95 skor "
              "training. Skor BUKAN probabilitas. Anomali → alert WARNING; TIDAK menggagalkan gate.",
        output="monitoring.anomaly_results (+ monitoring.alerts).",
        destination="monitoring.anomaly_results, monitoring.alerts",
        next="Step 10 (gate tidak memakai flag anomali), human review anomali.",
        validation="anomaly_score vs threshold, is_anomaly, model_version terisi.",
        evidence="anomaly_results yang dihitung pada Run ID terpilih + batch_metrics (current state).",
        doc="STEP RUN-10 — anomaly_inference"),
    10: dict(
        name="Quality Gate", lifecycle="pipeline", tasks=["quality_gate", "gate_branch"],
        business="Keputusan tunggal apakah data boleh dipublikasikan.",
        objective="PASS / PASS_WITH_WARNINGS / FAIL berdasarkan rule CRITICAL (block_on).",
        prerequisite="Step 8 (dan di DAG 04: profile, great_expectations, anomaly_inference selesai).",
        trigger="Task quality_gate (NO_RETRY) → BranchPythonOperator gate_branch (Airflow) / if di run_pipeline.",
        entry="pipeline task quality_gate; pipeline task gate_branch",
        source=[("msig_de/pipeline.py", "t_quality_gate, gate_branch, run_pipeline"),
                ("msig_de/quality.py", "evaluate, decide_gate")],
        config="data_quality.block_on, allow_warnings",
        input="Hasil custom rules + GX run ini.",
        logic="Ada rule CRITICAL gagal → FAIL → quarantine_batch → create_incident → llm_diagnosis → human_review → "
              "notify; status run BLOCKED, publish & watermark TIDAK jalan. Selain itu PASS / PASS_WITH_WARNINGS → "
              "claim_risk_classification. Flag anomali TIDAK dipakai.",
        output="gate.json + pipeline_runs.gate_decision (+ alert quality_gate_failed bila FAIL).",
        destination="<run_dir>/gate.json, monitoring.pipeline_runs",
        next="PASS*: Step 11. FAIL: Step 14.",
        validation="gate.json.decision konsisten dengan dq_results CRITICAL yang gagal.",
        evidence="gate.json Run ID terpilih + rule yang memengaruhi.",
        doc="STEP RUN-11 — quality_gate"),
    11: dict(
        name="Claim Risk Classification", lifecycle="pipeline", tasks=["claim_risk_classification", "enrich"],
        business="Memberi skor risiko per klaim (advisory) untuk prioritas investigasi.",
        objective="Inference model risiko aktif per klaim → skor probabilitas + kategori LOW/MEDIUM/HIGH.",
        prerequisite="Gate PASS*; model risiko aktif (tanpa model → task NO_ACTIVE_MODEL, skor kosong).",
        trigger="Task claim_risk_classification → enrich.",
        entry="pipeline task claim_risk_classification | manual: step14_enrich_claim_data.py",
        source=[("msig_de/risk.py", "load_reference, build_features, score_run, categorize, write_enrichment")],
        config="risk_model.thresholds (low 0.15 / high 0.30)",
        input="staging.stg_claims run ini + referensi polis/pembayaran.",
        logic="Fitur (coverage_ratio, tenure, prior claims, late payment, …) → predict_proba → kategori. Beda dengan "
              "Step 9: Step 9 menilai SATU HARI batch, Step 11 menilai SETIAP KLAIM.",
        output="risk_scores.parquet → staging.enriched_claims.",
        destination="<run_dir>/risk_scores.parquet, staging.enriched_claims → warehouse.fact_claim (Step 12)",
        next="Step 12 warehouse_publish.",
        validation="Skor ∈ [0,1], model_version terisi, distribusi kategori wajar.",
        evidence="Agregat staging.enriched_claims untuk Run ID terpilih (tanpa identitas).",
        doc="STEP RUN-12 — claim_risk_classification"),
    12: dict(
        name="Transformation & Warehouse", lifecycle="pipeline", tasks=["transform", "warehouse_publish", "refresh_data_marts"],
        business="Model star schema siap analitik dengan identitas di-pseudonimisasi.",
        objective="Cast & cleanse ke stg_*, lalu UPSERT valid rows ke dimensi/fakta dan refresh mart.",
        prerequisite="Gate PASS* (publish menolak dengan QualityGateBlocked bila tidak).",
        trigger="Task transform; warehouse_publish (NO_RETRY); refresh_data_marts.",
        entry="pipeline task warehouse_publish | manual: step16_publish_warehouse.py",
        source=[("msig_de/etl.py", "_cast, cleanse, transform"),
                ("msig_de/warehouse.py", "publish, refresh_marts, UPSERTS, DIM_DATE_SQL"),
                ("msig_de/security.py", "pseudonymize")],
        config="PSEUDONYM_SALT (env, tidak ditampilkan)",
        input="staging.stg_* run ini (_dq_status valid, bukan duplikat).",
        logic="publish: token HMAC per orang → tmp_person_token → UPSERT dim_* lalu fact_* dalam satu transaksi role "
              "msig_publisher; refresh mart = rebuild agregat.",
        output="warehouse.dim_*, fact_*, mart_*.",
        destination="warehouse schema",
        next="Step 13 reconciliation.",
        validation="rows upserted per tabel; loaded_run_id = run.",
        evidence="Hitungan loaded_run_id per tabel (current state) + task_runs.",
        doc="9.2 Publication: `warehouse.publish()`"),
    13: dict(
        name="Reconciliation & Watermark Commit", lifecycle="pipeline", tasks=["reconciliation", "commit_watermark"],
        business="Bukti bahwa tidak ada data hilang; posisi baca baru disimpan hanya bila semuanya benar.",
        objective="extracted = published + quarantined + duplicates per tabel; lalu commit watermark pending.",
        prerequisite="warehouse_publish SUCCESS.",
        trigger="Task reconciliation → commit_watermark (keduanya NO_RETRY).",
        entry="pipeline task reconciliation; pipeline task commit_watermark",
        source=[("msig_de/warehouse.py", "reconcile, commit_watermark")],
        config="—",
        input="Hitungan raw/stg/quarantine/warehouse run ini; monitoring.watermark_pending.",
        logic="reconcile hanya 4 tabel; source_count dicatat tetapi tidak dibandingkan (gap terdokumentasi). "
              "commit_watermark memeriksa publish & reconcile SUCCESS dulu. Pipeline gagal → watermark tidak "
              "maju → run berikutnya mengambil ulang perubahan yang sama (tidak ada data terlewat).",
        output="monitoring.reconciliation, monitoring.watermarks (committed_run_id = run).",
        destination="monitoring.reconciliation, monitoring.watermarks",
        next="update_metrics → finalize (Step 15).",
        validation="status PASS, difference 0; watermark committed = pending.new_*.",
        evidence="reconciliation + watermark_pending + watermarks(committed_run_id) untuk Run ID terpilih.",
        doc="9.5 Reconciliation"),
    14: dict(
        name="Incident Management & LLM Diagnosis", lifecycle="pipeline",
        tasks=["quarantine_batch", "create_incident", "llm_diagnosis", "human_review", "notify"],
        business="Saat pipeline gagal/terblokir, on-call mendapat ringkasan penyebab yang aman dan keputusan tetap di manusia.",
        objective="Incident + evidence tersanitasi → diagnosis LLM (atau mock) → validasi JSON → human review.",
        prerequisite="Gate FAIL (status BLOCKED) atau exception task (status FAILED).",
        trigger="Failure path pipeline (FAILURE_TASKS); manual: step17_analyze_incident.py.",
        entry="pipeline task create_incident / llm_diagnosis / human_review / notify",
        source=[("msig_de/incidents.py", "_evidence, create_incident, diagnose_latest_incident, request_human_review, "
                                         "notify, apply_review_decision"),
                ("msig_de/llm.py", "build_payload, validate_output, diagnose, _mock_diagnosis"),
                ("msig_de/security.py", "sanitize_text, detect_prompt_injection, neutralize_injection")],
        config="LLM_MODE (env: OFFLINE_MOCK default | REAL_API), llm.timeout_seconds, max_retries, max_input_chars",
        input="task_runs, dq_results (≤25), anomaly_results (≤10), gate.json, contract kolom:tipe, log excerpt.",
        logic="Evidence disanitasi (secret, PII, path) + injection dinetralkan → payload → LLM/mock → pydantic "
              "DiagnosisModel → simpan → item human_review → keputusan APPROVED/REJECTED oleh reviewer.",
        output="monitoring.incidents, governance.llm_interactions, governance.human_review, monitoring.alerts.",
        destination="tabel di kiri + governance.audit_log saat keputusan review",
        next="Remediation manual → safe rerun (watermark belum maju).",
        validation="validation_status VALID; mode tercatat (REAL_API / OFFLINE_MOCK / FALLBACK); human_review_required.",
        evidence="incidents + llm_interactions + human_review untuk Run ID terpilih.",
        doc="8.3 DIAGNOSE — LLM Incident Diagnosis"),
    15: dict(
        name="Monitoring & Observability", lifecycle="service", tasks=["update_metrics", "finalize"],
        business="Operator melihat kesehatan pipeline tanpa membuka database.",
        objective="Tabel monitoring → exporter (pull, :9108) → Prometheus (scrape 15s, rules) → Grafana (:3000).",
        prerequisite="Stack observability hidup (persistent service).",
        trigger="Service — exporter/Prometheus/Grafana berjalan terus; BUKAN task Airflow yang diulang per run. "
                "Pipeline hanya menulis tabel monitoring (update_metrics, finalize).",
        entry="bash 13_Infrastructure/native/observability.sh start|status (di luar Streamlit)",
        source=[("msig_de/exporter.py", "_g, main"), ("msig_de/pipeline.py", "t_update_metrics, t_finalize"),
                ("13_Infrastructure/prometheus/alert_rules.yml", "alert rules"),
                ("07_Pipeline_Reliability/step15_collect_pipeline_metrics.py", "main")],
        config="observability.exporter_port/prometheus_port/grafana_port; pipeline.freshness_sla_hours, duration_sla_seconds",
        input="monitoring.pipeline_runs, task_runs, metrics, alerts, watermarks, anomaly_results.",
        logic="Exporter menghitung gauge saat di-scrape; Prometheus mengevaluasi alert (mis. FreshnessLag 26 jam).",
        output="Metric Prometheus, alert, dashboard.",
        destination="Prometheus TSDB, Grafana dashboards",
        next="On-call / incident.",
        validation="HTTP health exporter/Prometheus/Grafana; target UP.",
        evidence="Cek HTTP langsung saat halaman dibuka + observability_verification.json.",
        doc="11.3 Exporter"),
}

# ---------------------------------------------------------------------------------------------- lifecycles
SETUP_ACTUAL = [
    ("setup_env", "Python env + .env", "make setup", 1),
    ("setup_pg", "PostgreSQL service", "native / Docker", 3),
    ("setup_data", "Synthetic data", "step01 (make data)", 4),
    ("setup_db", "Schema + roles + grants", "step02 --reset (make db)", 3),
    ("setup_logins", "Read-only login (Grafana)", "create_readonly_logins.py", 3),
    ("setup_load", "Load source", "step03 (make load)", 4),
    ("setup_full", "Initial FULL load", "step04 (make full)", 5),
    ("setup_train", "Train + activate models", "step11 + step13 (make train)", None),
    ("setup_obs", "Observability + Airflow", "observability.sh / airflow.sh", 15),
]
SETUP_LOGICAL = ["Configuration", "Data contract", "Database connection", "Schema creation", "Synthetic data",
                 "Source loading", "Security & roles", "Infrastructure"]

TRAINING = {
    "anomaly": [
        ("Historical data", "monitoring.batch_metrics (semua tanggal)", "anomaly.load_batch_metrics"),
        ("Feature engineering", "log_count_ratio, log_median_ratio, rates", "anomaly.build_features"),
        ("Train/validation split", "kronologis anomaly.train_test_split_date", "anomaly_model.train"),
        ("Model training", "IsolationForest(n_estimators=300, random_state=42)", "anomaly_model.train"),
        ("Evaluation", "vs robust seasonal + ground truth trainer_only (evaluasi saja)", "anomaly.statistical_detectors, confusion"),
        ("Threshold", "kuantil 0.95 skor training (score = −decision_function)", "anomaly_model._if_score"),
        ("Artifact", "joblib + sha256", "model_registry.save_and_register"),
        ("Registry", "governance.model_registry (status CANDIDATE)", "model_registry.save_and_register"),
        ("Activation", "--activate → status ACTIVE (satu aktif per model)", "model_registry.activate"),
    ],
    "risk": [
        ("Historical data", "klaim dengan label diketahui ≤ label_cutoff_date", "risk.load_reference"),
        ("Feature engineering", "coverage_ratio, tenure, prior claims, late payment, …", "risk.build_features, assert_no_leakage"),
        ("Train/test split", "kronologis risk_model.train_test_split_date (tanpa validation set terpisah)", "risk.train"),
        ("Model training", "LogisticRegression vs RandomForest (Pipeline)", "risk._pipe, risk.train"),
        ("Evaluation", "PR-AUC, precision/recall pada threshold; pilih parsimony", "risk._metrics"),
        ("Threshold", "risk_model.thresholds low 0.15 / high 0.30", "risk.categorize"),
        ("Artifact", "joblib + sha256", "model_registry.save_and_register"),
        ("Registry", "governance.model_registry", "model_registry.save_and_register"),
        ("Activation", "--activate", "model_registry.activate"),
    ],
}

# grup node lifecycle 3 → step pembelajaran
TASK_TO_STEP = {
    "initialize": 5, "source_availability": 5, "incremental_extract": 5, "schema_validation": 6, "raw_staging": 5,
    "transform": 12, "profile": 7, "great_expectations": 8, "batch_metrics": 9, "anomaly_inference": 9,
    "quality_gate": 10, "gate_branch": 10, "claim_risk_classification": 11, "enrich": 11, "warehouse_publish": 12,
    "refresh_data_marts": 12, "reconciliation": 13, "commit_watermark": 13, "update_metrics": 15, "finalize": 15,
    "quarantine_batch": 14, "create_incident": 14, "llm_diagnosis": 14, "human_review": 14, "notify": 14,
}


def pipeline_edges() -> tuple[list[str], list[tuple[str, str, str]]]:
    """Node & edge Lifecycle 3 sesuai DAG 04 (dag_04_main_ai_pipeline.py L61-L83).

    Edge label: '' (normal), 'PASS*' / 'FAIL' (cabang gate_branch), 'on failure' (one_failed → failure path).
    Urutan task diverifikasi terhadap msig_de.pipeline.MAIN_TASKS di tes (test_learning.py).
    """
    from msig_de.pipeline import FAILURE_TASKS, MAIN_TASKS
    m = MAIN_TASKS
    e = [(m[i], m[i + 1], "") for i in range(0, 5)]                     # initialize … transform
    e += [("transform", "profile", ""), ("transform", "great_expectations", ""), ("transform", "batch_metrics", ""),
          ("batch_metrics", "anomaly_inference", ""),
          ("profile", "quality_gate", ""), ("great_expectations", "quality_gate", ""),
          ("anomaly_inference", "quality_gate", ""), ("quality_gate", "gate_branch", ""),
          ("gate_branch", "claim_risk_classification", "PASS / PASS_WITH_WARNINGS")]
    tail = m[m.index("claim_risk_classification"):]
    e += [(tail[i], tail[i + 1], "") for i in range(len(tail) - 1)]
    e += [("gate_branch", FAILURE_TASKS[0], "FAIL")]
    e += [(FAILURE_TASKS[i], FAILURE_TASKS[i + 1], "") for i in range(len(FAILURE_TASKS) - 1)]
    e += [("notify", "finish_BLOCKED", "")]
    e += [("any task", "create_incident (failure path)", "one_failed"),
          ("create_incident (failure path)", "llm_diagnosis → human_review → notify", ""),
          ("llm_diagnosis → human_review → notify", "finish_FAILED", "")]
    nodes = list(dict.fromkeys([a for a, _, _ in e] + [b for _, b, _ in e]))
    return nodes, e
