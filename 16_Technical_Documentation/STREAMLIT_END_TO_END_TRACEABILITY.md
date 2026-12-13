# Streamlit End-to-End Traceability

> Pemetaan halaman Streamlit (`12_Application`) ke tahapan pipeline, source code, input/output, dan sumber evidence.
> Disusun 2026-12-13 dari source code aktual dan pengujian (`14_Testing/tests/test_learning.py`,
> `test_app_pages.py`). Semua data SYNTHETIC.
> Acuan proses: [MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md).

## 1. Status verifikasi

| Status | Arti |
|---|---|
| **EXECUTION VERIFIED** | Halaman dirender oleh `streamlit.testing.AppTest` terhadap database lokal yang hidup, dengan evidence nyata (run `full_20261213T043808_a3d34b`, `inc_20261211T140051_0bd3c5`, dll.), tanpa exception dan tanpa `st.error`. |
| **STATIC VERIFIED** | Kode dan referensi dicek (AST/test unit/grep), tetapi jalur eksekusinya tidak dijalankan pada pengujian ini. |
| **NOT TESTED** | Belum diuji. |
| **BLOCKED** | Tidak bisa diuji di environment ini, atau dilarang aturan keselamatan. |

## 2. Navigasi A–H

| Seksi | Halaman (file) | Isi |
|---|---|---|
| A. System Overview | `01_overview.py`, **`13_architecture.py`**, **`22_walkthrough.py`** | Arsitektur, 3 lifecycle interaktif, walkthrough per bab, struktur folder, batch job vs persistent service |
| B. Initial Setup | **`14_setup_steps.py`**, `03_db_explorer.py` | Step 1–4 |
| C. Model Development & Training | **`15_training.py`** | Lifecycle 2: anomaly vs risk, registry, aktivasi |
| D. End-to-End Pipeline Execution | **`16_pipeline_steps.py`**, `04_pipeline.py`, `02_operations.py`, `08_ai_claims.py`, `12_scenarios.py` | Step 5–13 per Run ID |
| E. Workshop M1–M8 | **`17_workshop.py`**, **`18_m2_sql_validation.py`**, `05_sql.py` | LAB.md dan `cek.py`; validasi M2 |
| F. Monitoring & Observability | **`19_monitoring_steps.py`**, `06_quality.py`, `07_anomalies.py`, `09_incidents.py`, `11_health.py` | Step 14–15 |
| G. Governance & Security | `10_governance.py` (+ sidebar mode) | Klasifikasi, role, masking, audit |
| H. Execution History & Evidence | **`20_run_trace.py`**, **`21_exec_control.py`** | Run ID trace, eksekusi allowlist, riwayat |

Halaman bercetak tebal adalah halaman baru. Semua halaman lama tetap ada (regresi: `test_app_pages.py`).

## 3. Traceability matrix

| Streamlit Page | Pipeline Step | Source File | Function | Input | Output | Destination | Evidence Source | Verification Status |
|---|---|---|---|---|---|---|---|---|
| B · Step 1 | Configuration | `msig_de/config.py` | `load_config`, `env`, `dataset_selection` | `config.yaml`, `.env` | `CFG`, `PATHS` | memori proses | `CFG` aktual (bagian `database` disamarkan); scan statis pemakai `CFG[...]` | EXECUTION VERIFIED |
| B · Step 2 | Data Contract | `msig_de/contracts.py` | `TABLES`, `generate_source_ddl`, `classification` | definisi kolom | DDL, expected schema | `source.*` lewat step02 | `TABLES` + DDL hasil generate (tidak dieksekusi) | EXECUTION VERIFIED |
| B · Step 3 | Database Setup | `03_Database_Setup/step02_create_database_schema.py` | `main` | contract dan file SQL | schema, role, grant | PostgreSQL | `information_schema`, `pg_indexes`, `pg_roles` (current state) | EXECUTION VERIFIED (baca catalog); step02 sendiri BLOCKED (destruktif, sengaja tanpa tombol) |
| B · Step 4 | Synthetic Data & Loading | `msig_de/synthetic.py`, `step03_load_source_data.py` | `Generator`, `main`, `register_classification` | parameter Generator | CSV, `source.*` | `source.*`, `governance.column_classification` | row count `source.*`, `load_report_*.json`, sample PUBLIC/masked | EXECUTION VERIFIED |
| D · Step 5 | Ingestion & Watermark | `msig_de/pipeline.py`, `msig_de/etl.py` | `t_incremental_extract`, `etl.extract`, `get_watermark`, `load_raw` | `source.*`, `monitoring.watermarks` | landing Parquet, `raw_*`, pending watermark | `runs/<id>/landing`, `staging.raw_*`, `monitoring.watermark_pending` | `watermark_pending`/`watermarks`/`metrics`/`staging` per `run_id` | EXECUTION VERIFIED |
| D · Step 6 | Schema Validation | `msig_de/schema_validation.py` | `validate_columns`, `validate_dataframe` | landing Parquet | hasil per tabel | `runs/<id>/schema_validation.json` | file run dan contract vs `information_schema` | EXECUTION VERIFIED |
| D · Step 7 | Profiling | `msig_de/pipeline.py` | `t_profile` | `stg_*` run ini | rows, completeness, null rate, distinct | `runs/<id>/profile.json`, `monitoring.metrics` | `profile.json` | EXECUTION VERIFIED |
| D · Step 8 | Data Quality | `msig_de/quality.py`, `msig_de/gx_suite.py` | `evaluate`, `RULES`, `run_gx` | `stg_*` | dq results, quarantine | `monitoring.dq_results`, `staging.quarantine` | `dq_results` per run (GX vs CUSTOM); quarantine hanya agregat | EXECUTION VERIFIED |
| D · Step 9 | Batch Anomaly | `msig_de/anomaly.py`, `msig_de/anomaly_model.py` | `compute_batch_metrics`, `infer`, `_if_score` | `monitoring.batch_metrics` | score, threshold, flag | `monitoring.anomaly_results`, `alerts` | `anomaly_results` per run, `batch_metrics`, registry ACTIVE | EXECUTION VERIFIED |
| D · Step 10 | Quality Gate | `msig_de/pipeline.py`, `msig_de/quality.py` | `t_quality_gate`, `gate_branch`, `decide_gate` | hasil rule | decision | `runs/<id>/gate.json`, `pipeline_runs.gate_decision` | `gate.json` dan status task publish/commit | EXECUTION VERIFIED |
| D · Step 11 | Claim Risk | `msig_de/risk.py` | `score_run`, `categorize`, `write_enrichment` | `stg_claims` dan referensi | skor + kategori | `staging.enriched_claims` → `fact_claim` | agregat `enriched_claims` per run, registry, `v_claims_analyst` | EXECUTION VERIFIED |
| D · Step 12 | Transformation & Warehouse | `msig_de/etl.py`, `msig_de/warehouse.py` | `transform`, `publish`, `UPSERTS`, `refresh_marts` | `stg_*` valid | dim/fact/mart | schema `warehouse` | `task_runs`, count `loaded_run_id` (current state), SQL UPSERT aktual | EXECUTION VERIFIED |
| D · Step 13 | Reconciliation & Watermark | `msig_de/warehouse.py` | `reconcile`, `commit_watermark` | hitungan per layer, pending | rekonsiliasi, watermark | `monitoring.reconciliation`, `monitoring.watermarks` | per run: pending vs committed | EXECUTION VERIFIED |
| F · Step 14 | Incident & LLM | `msig_de/incidents.py`, `msig_de/llm.py` | `create_incident`, `diagnose`, `validate_output`, `request_human_review` | evidence tersanitasi | diagnosis tervalidasi | `monitoring.incidents`, `governance.llm_interactions`, `human_review` | per run (diuji pada run FAILED `inc_20261211T140051_0bd3c5`, mode OFFLINE_MOCK) | EXECUTION VERIFIED (mode mock); REAL_API tidak dipanggil (aturan: tanpa paid API) |
| F · Step 15 | Monitoring | `msig_de/exporter.py`, `pipeline.py` | `main`, `t_update_metrics`, `t_finalize` | tabel monitoring | metric, alert | Prometheus, Grafana | HTTP health :9108/:9090/:3000 (semua 200 saat diuji), targets, `observability_verification.json` | EXECUTION VERIFIED; skenario service mati: STATIC/monkeypatch (service tidak dimatikan) |
| A · Arsitektur | Lifecycle 1–3 | `learning/catalog.py` | `pipeline_edges`, `SETUP_ACTUAL`, `TRAINING` | `MAIN_TASKS`, `FAILURE_TASKS`, DAG 04 | graf berwarna status | UI | `task_runs` per run | EXECUTION VERIFIED (+ test kesesuaian dengan `pipeline.py`) |
| C · Training | Lifecycle 2 | `msig_de/anomaly_model.py`, `msig_de/risk.py`, `msig_de/model_registry.py` | `train`, `save_and_register`, `activate` | history | artifact, registry | `governance.model_registry` | registry (current state), file evidence step11/step13 | EXECUTION VERIFIED (baca); training sendiri BLOCKED (tanpa tombol retrain) |
| E · Workshop | M1–M8 | `17_Praktikum/cek.py`, `_labkit.py` | `cek_m1`…`cek_m8`, `Laporan.ke_dict`, `--json` | `latihan/` atau `kunci/` | LULUS/GAGAL/LEWATI | `13_Infrastructure/runtime/app/cek/<M>_<folder>.json` | output cek.py (source of truth) | EXECUTION VERIFIED (M8 via tombol UI; M1–M7 belum dijalankan dari UI pada pengujian ini) |
| E · M2 SQL | M2.1–M2.4 | `learning/sqlcheck.py`, `cek.py` | `run_readonly`, `guard`, `m22_basic`, `m22_enhanced`, `cek_m2` | SQL peserta, `pairs.yaml` | hasil, perbandingan | UI dan JSON cek | role `msig_analyst`, READ ONLY, timeout | EXECUTION VERIFIED (kunci = PASS; SQL tukar grup → enhanced FAIL; 7 pasangan dijalankan) |
| H · Run trace | semua | `learning/evidence.py` | `tasks`, `dq`, `anomalies`, `reconciliation`, `llm`… | `run_id` | evidence per run | UI | semua tabel ber-`run_id` dan folder run | EXECUTION VERIFIED (+ test filter `run_id`) |
| H · Exec control | allowlist | `learning/exec_control.py` | `COMMANDS`, `build_argv`, `exclusive`, `run` | pilihan enumerasi | stdout/stderr/exit code | `runtime/app/exec_history.jsonl` | riwayat eksekusi | EXECUTION VERIFIED (cek M8, lock BLOCKED); command tulis-DB: STATIC VERIFIED (tidak dijalankan dalam pengujian) |
| D · Pipeline/Skenario (lama) | run_pipeline | `msig_de/pipeline.py` | `run_pipeline` | — | run baru | semua schema | `pipeline_runs` | STATIC VERIFIED (kini terkunci untuk trainer + lock); tidak dijalankan (menulis DB) |

## 4. Trainer Mode vs Participant Mode (batas keamanan)

| Lapisan | Mekanisme | Status |
|---|---|---|
| Distribusi terpisah | `buat_paket_peserta.py` tanpa `--dengan-kunci` tidak menyertakan `kunci/`, `CATATAN_TRAINER.md`, `trainer_only/` | STATIC VERIFIED (kode packager) |
| Otorisasi sisi server | `MSIG_TRAINER_PASSWORD_HASH` (PBKDF2), status di `st.session_state` (server) | EXECUTION VERIFIED (unit test hash; AppTest: participant tidak melihat kunci, trainer melihat) |
| Mode lokal | `MSIG_TRAINER_LOCAL=1` hanya bila `server.address` loopback | EXECUTION VERIFIED (unit test) |
| Aksi tulis DB | `can_write()` = trainer, atau `MSIG_ALLOW_PARTICIPANT_WRITES=1` | EXECUTION VERIFIED (AppTest: tombol tulis nonaktif) |

UI hiding bukan batas keamanan. Pilihan "Preview Participant" oleh trainer hanya mengubah tampilan.

## 5. Unresolved gaps

| # | Gap | Dampak | Rekomendasi |
|---|---|---|---|
| G1 | File `05_AI_Assisted_SQL/sql/wrong_vs_correct/*_correct.sql` ikut dalam paket peserta. Pasangan 02/03/05 mirip latihan M2.3. | Peserta bisa membaca jawaban dari repo. UI menyembunyikannya, tetapi itu bukan batas keamanan. | Keluarkan `*_correct.sql` dari paket peserta, atau ubah soal M2.3 agar berbeda dari pasangan 02/03/05 |
| G2 | Koneksi aplikasi login sebagai pemilik DB lalu `SET LOCAL ROLE` ke role terbatas (role praktikum NOLOGIN). | Guard kata kunci (`ROLE`/`AUTHORIZATION`/`set_config`) menutup `RESET ROLE`, tetapi itu kontrol berbasis teks. `cek.py` (`jalankan_readonly`) tidak punya guard dan tidak punya `statement_timeout`. | Buat login role read-only khusus (seperti `msig_grafana_reader`) untuk eksekusi SQL AI; tambahkan timeout di `cek.py` |
| G3 | Checker M2.2 hanya membandingkan grand total dan kolom wajib. | SQL dengan distribusi per grup salah tetap LULUS (dibuktikan oleh test) | Enhanced validation sudah tersedia sebagai fitur terpisah; pertimbangkan masuk ke `cek_m2` (keputusan trainer) |
| G4 | `reconcile` hanya 4 tabel, `source_count` tidak dibandingkan (dari walkthrough Bab 20) | Rekonsiliasi parsial | Lihat walkthrough 20.3 |
| G5 | Evidence lama berisi path lokal (`artifact_path`, `error_summary` sebelum redaksi path) | Ditangani di layer tampilan (`app_common.scrub`). Data di DB tetap berisi path. | Bersihkan data lama bila perlu (UPDATE dengan persetujuan) |
| G6 | Staging/warehouse hanya menyimpan state terkini; hitungan per run = current state | Run lama bisa menampilkan 0 baris staging | Sudah diberi label CURRENT STATE |
| G7 | Retraining, aktivasi model, reset DB, start/stop service, retensi `--apply`, skenario G/V3 tidak tersedia sebagai tombol | Harus lewat terminal | Disengaja (aturan keselamatan) |
| G8 | Eksekusi tombol bersifat sinkron (satu sesi menunggu sampai selesai) | Pipeline panjang menahan sesi itu | Cukup untuk pelatihan; worker async bila diperlukan |
| G9 | Diagram arsitektur memakai Graphviz; node dipilih lewat selectbox, bukan klik langsung di gambar | — | Batasan Streamlit |
| G10 | Plot `anomaly_detection_plot.png` di halaman 7 (lama) tetap tampil untuk semua mode | Plot bisa menandai hari anomali ground truth | Pertimbangkan gate trainer (tidak diubah agar perilaku lama tetap) |
