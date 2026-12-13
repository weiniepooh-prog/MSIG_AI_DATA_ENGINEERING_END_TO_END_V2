# Technical Validation Report

Laporan ini mencatat **bukti pengujian yang benar-benar ada** untuk setiap komponen project MSIG AI Data Engineering:
pengujian yang dijalankan ulang pada sesi verifikasi 2026-12-13, ditambah execution evidence yang tersimpan di
`15_Execution_Evidence/` beserta tanggalnya. Tidak ada hasil yang dikarang. Bila sebuah pengujian tidak dijalankan,
statusnya ditulis NOT TESTED atau BLOCKED beserta alasannya. Semua data **sintetis**.

- **Audience:** trainer, reviewer teknis, engineer yang menerima handover, peserta yang ingin membandingkan hasil.
- **Prerequisites:** repository + `.venv`; untuk menjalankan ulang pengujian sesi ini, PostgreSQL lokal `msig_ai_de`
  sudah di-bootstrap ([EXECUTION_LIFECYCLES.md](EXECUTION_LIFECYCLES.md#b-initial-environment-setup)) dan service
  persisten hidup ([Lifecycle E](EXECUTION_LIFECYCLES.md#e-persistent-services)).
- **Last verified:** 2026-12-13 (macOS arm64 / Darwin 25.5.0, Python 3.11.15, PostgreSQL 16.14 Homebrew, DB `msig_ai_de`).

> **Istilah singkat.** *Unit test* = test kecil tanpa database. *Integration test* = test yang memakai database
> sungguhan (di project ini sebagian **menulis** data sintetis). *Execution evidence* = file output nyata (JSON, log,
> screenshot) yang membuktikan sebuah klaim. *Health check* = request HTTP ringan untuk memastikan service hidup.

---

## 1. Metode dan status

### 1.1 Arti status

| Status | Arti |
|---|---|
| **EXECUTION VERIFIED** | Dijalankan dan hasilnya sesuai ekspektasi. Kolom Evidence menyebut tanggal: "sesi 2026-12-13" berarti dijalankan ulang saat penyusunan laporan ini; tanggal lain berarti diambil dari file evidence tersimpan |
| **STATIC VERIFIED** | Diperiksa dari source code/config (baca kode, AST, `promtool`, test statis), jalur eksekusinya tidak dijalankan |
| **FAILED** | Dijalankan dan hasilnya tidak sesuai ekspektasi |
| **NOT TESTED** | Tidak dijalankan pada sesi ini (misalnya karena menulis database). Evidence terakhir disebut bila ada |
| **BLOCKED** | Tidak dapat dijalankan di environment ini (infrastruktur/kredensial tidak tersedia) atau dilarang aturan keselamatan |

### 1.2 Aturan keselamatan sesi 2026-12-13

Pada sesi ini **tidak** dijalankan apa pun yang menulis database atau mengubah state: `make test`, `make scenarios`,
`make db/load/full/train/incremental`, `step20_run_end_to_end.py`, `test_integration_pipeline.py`, trigger DAG, start/stop
service, aktivasi model, dan panggilan REAL_API LLM berbayar. Yang dijalankan: unit test, integration test read-only
Streamlit, health check HTTP, query `SELECT`, `promtool`, `airflow.sh cli dags list*`, `cek_lingkungan.py`, dan
`cek.py` (read-only/ROLLBACK).

### 1.3 Cara menjalankan ulang pengujian sesi ini

Buka terminal di **root repository**, environment `.venv` (dipanggil langsung lewat `.venv/bin/python`, tanpa aktivasi).
Semua command di bawah aman (tidak menulis DB).

```bash
.venv/bin/python -m pytest 14_Testing/tests -m "not integration" -q -p no:cacheprovider
.venv/bin/python -m pytest 14_Testing/tests/test_learning.py 14_Testing/tests/test_app_pages.py -q -p no:cacheprovider
.venv/bin/python -m pytest 14_Testing/tests --collect-only -q -p no:cacheprovider
```

**Penjelasan.** Baris pertama memilih semua test **tanpa** marker `integration` (marker didefinisikan di `pyproject.toml`:
`integration: needs a running PostgreSQL`); test ini tidak menyentuh DB. Baris kedua menjalankan test Streamlit
(`test_learning.py`, `test_app_pages.py`), termasuk bagian integration-nya yang **hanya membaca** DB lokal dan merender
halaman dengan `streamlit.testing.AppTest` tanpa menekan tombol tulis. Baris ketiga hanya menghitung test (tidak
menjalankan). Expected: `95 passed, 90 deselected`, `97 passed`, dan total 185 test. `conftest.py` memaksa
`LLM_MODE=OFFLINE_MOCK`.

```bash
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8501/_stcore/health
bash 13_Infrastructure/native/observability.sh status
curl -s http://127.0.0.1:9090/api/v1/targets
bash 09_Airflow_Orchestration/airflow.sh status
bash 09_Airflow_Orchestration/airflow.sh cli dags list-import-errors
.venv/bin/python 17_Praktikum/00_Persiapan/cek_lingkungan.py
.venv/bin/python 17_Praktikum/cek.py semua
```

Interpretasi tiap output ada di kolom Expected/Actual tabel bagian 2.

---

## 2. Hasil pengujian sesi 2026-12-13 (dijalankan ulang)

| Test ID | Component | Test Objective | Command | Expected | Actual | Status | Evidence |
|---|---|---|---|---|---|---|---|
| TV-01 | Test suite (unit/statis) | Semua test non-integration lulus | `.venv/bin/python -m pytest 14_Testing/tests -m "not integration" -q -p no:cacheprovider` | semua passed, exit 0 | `95 passed, 90 deselected`, exit 0 | EXECUTION VERIFIED | sesi 2026-12-13 16:01 WIB; sama dengan `15_Execution_Evidence/12_application/streamlit_learning_pytest.txt` (2026-12-13 15:40) |
| TV-02 | Streamlit learning dashboard | Halaman merender tanpa exception; mode Participant menyembunyikan kunci; tombol tulis nonaktif; SQL guard; Run ID filtering | `.venv/bin/python -m pytest 14_Testing/tests/test_learning.py 14_Testing/tests/test_app_pages.py -q` | semua passed | `97 passed` (50 `test_learning.py` + 47 `test_app_pages.py`), exit 0 | EXECUTION VERIFIED | sesi 2026-12-13; `15_Execution_Evidence/12_application/streamlit_learning_pytest.txt`; [`12_Application/QA_REPORT.md`](../12_Application/QA_REPORT.md) |
| TV-03 | Inventaris test | Menghitung test per file | `.venv/bin/python -m pytest 14_Testing/tests --collect-only -q` | daftar test terkumpul tanpa error | 185 test di 14 file (rincian di [bagian 4](#4-inventaris-test-suite-2026-12-13)) | EXECUTION VERIFIED | sesi 2026-12-13 |
| TV-04 | Airflow DagBag | 5 DAG ter-import tanpa error; set `NO_RETRY_TASKS` = `pipeline.NO_RETRY` | bagian dari TV-01 (`test_airflow_dags.py`) | 3 passed | 3 passed | EXECUTION VERIFIED | sesi 2026-12-13 |
| TV-05 | Docker Compose (statis) | File compose/Dockerfile valid secara statis | bagian dari TV-01 (`test_docker_compose_static.py`) | 7 passed | 7 passed | STATIC VERIFIED | sesi 2026-12-13 |
| TV-06 | Streamlit service | Server hidup | `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8501/_stcore/health` | `200` | `200` | EXECUTION VERIFIED | sesi 2026-12-13 |
| TV-07 | Exporter | `/metrics` tersedia; jumlah metric family `msig_*` | `curl -s http://127.0.0.1:9108/metrics \| grep -c '^# TYPE msig_'` | HTTP 200; 31 family | HTTP 200; 31 family `msig_*` (35 baris `# TYPE` termasuk 4 `python_*`) | EXECUTION VERIFIED | sesi 2026-12-13; sama dengan `07_reliability/observability_verification.json` (2026-12-03, `family_count: 31`) |
| TV-08 | Prometheus | Service sehat; target ter-scrape | `curl http://127.0.0.1:9090/-/healthy`, `/-/ready`, `/api/v1/targets` | 200; target `msig_pipeline_exporter` dan `prometheus` `up` | 200/200; kedua target `up` | EXECUTION VERIFIED | sesi 2026-12-13 |
| TV-09 | Prometheus rules | Semua rule dimuat dan sehat | `curl http://127.0.0.1:9090/api/v1/rules` | 10 alerting + 4 recording, `health: ok` | 10 alerting ok, 4 recording ok (2 group; `praktikum_rules.yml` kosong) | EXECUTION VERIFIED | sesi 2026-12-13 |
| TV-10 | Prometheus config | Config dan rule file valid | `promtool check config 13_Infrastructure/prometheus/prometheus.yml` | SUCCESS | `alert_rules.yml SUCCESS: 10 rules found`; `praktikum_rules.yml SUCCESS: 0 rules found` | STATIC VERIFIED | sesi 2026-12-13 |
| TV-11 | Prometheus alerts | Alert aktif sesuai state DB | `curl http://127.0.0.1:9090/api/v1/alerts` | alert hanya firing bila kondisinya benar | `OpenCriticalIncident firing`; sesuai DB: 21 incident `IN_REVIEW` (8 CRITICAL) dengan review `PENDING` | EXECUTION VERIFIED | sesi 2026-12-13; lihat [troubleshooting S23](troubleshooting.md#s23--alert-opencriticalincident-terus-firing) |
| TV-12 | Grafana | Service dan DB internal sehat | `curl http://127.0.0.1:3000/api/health` | `"database": "ok"` | `{"database": "ok", "version": "13.3.2"}` | EXECUTION VERIFIED | sesi 2026-12-13 |
| TV-13 | Airflow webserver/scheduler | Health native | `bash 09_Airflow_Orchestration/airflow.sh status` | metadatabase dan scheduler `healthy` | metadatabase `healthy`, scheduler `healthy` (heartbeat 2026-12-13T09:01:55Z) | EXECUTION VERIFIED | sesi 2026-12-13 |
| TV-14 | Airflow DAG discovery | 5 DAG, 0 import error | `bash 09_Airflow_Orchestration/airflow.sh cli dags list-import-errors` dan `... cli dags list` | `No data found`; 5 DAG `msig_01`–`msig_05` | `No data found`; 5 DAG, semua `is_paused = True` | EXECUTION VERIFIED | sesi 2026-12-13 |
| TV-15 | Kesiapan lingkungan | Python, library, `.env`, PostgreSQL, tool opsional | `.venv/bin/python 17_Praktikum/00_Persiapan/cek_lingkungan.py` | semua wajib ✅ | semua wajib ✅ (Python 3.11.15, PostgreSQL 16.14, disk 70.6 GB); opsional prometheus/grafana/Airflow/pg_dump ✅ | EXECUTION VERIFIED | sesi 2026-12-13 |
| TV-16 | Checker praktikum (folder `latihan/`) | Checker berjalan, item infrastruktur LULUS, item latihan yang belum dikerjakan GAGAL dengan petunjuk | `.venv/bin/python 17_Praktikum/cek.py semua --json <FILE>` | exit 1 selama latihan belum dikerjakan; tidak ada crash | 40 LULUS / 38 GAGAL / 1 LEWATI, exit 1. Semua item infrastruktur LULUS (data dimuat, full load, rekonsiliasi 4/4, incremental, rerun idempoten, watermark, skenario A–V3); GAGAL hanya item latihan (template/`TODO`) | EXECUTION VERIFIED | sesi 2026-12-13 |
| TV-17 | Checker praktikum (TRAINER ONLY, `--kunci`) | Kunci jawaban lolos checker pada DB kerja | `.venv/bin/python 17_Praktikum/cek.py semua --kunci --json <FILE>` | semua LULUS kecuali item yang bergantung state peserta | 78 LULUS / 2 GAGAL / 1 LEWATI. GAGAL: "M3.3 rule ikut dievaluasi pipeline" (butuh `MSIG_EXTRA_RULES` + run pipeline) dan "M6.3 role `msig_lab_auditor` ada" (butuh peserta menjalankan SQL M6.3). LEWATI: rule Prometheus latihan belum disalin (opsional) | EXECUTION VERIFIED (dengan 2 catatan state) | sesi 2026-12-13; catatan lama "89/89" berasal dari paket bersih dan tidak diulang |
| TV-18 | Struktur DB | Schema dan role sesuai setup | `SELECT` pada `information_schema.tables` dan `pg_roles` (lihat [troubleshooting S02/S03](troubleshooting.md#s02--table-does-not-exist)) | 5 schema; 8 role `msig_*`, hanya `msig_grafana_reader` LOGIN | governance 5, monitoring 12, source 13, staging 28, warehouse 13 tabel; 8 role, 1 LOGIN | EXECUTION VERIFIED | sesi 2026-12-13 (staging 28 = 25 dari setup + 3 `staging.stream_*` dari demo streaming) |
| TV-19 | Model registry | Tepat satu versi ACTIVE per model | `SELECT ... FROM governance.model_registry WHERE status='ACTIVE'` | 2 baris | `batch_anomaly_iforest v20261202064039`, `claim_risk_classifier v20261202064042` ACTIVE; 6 versi lain CANDIDATE | EXECUTION VERIFIED | sesi 2026-12-13 |
| TV-20 | Run terakhir + reconciliation + watermark | Run FULL terakhir SUCCESS, reconciliation PASS, watermark ter-commit oleh run itu | `SELECT` pada `monitoring.pipeline_runs`, `monitoring.reconciliation`, `monitoring.watermarks` | SUCCESS; 4/4 PASS; `committed_run_id` = run terakhir | `full_20261213T043808_a3d34b` SUCCESS (`PASS_WITH_WARNINGS`); 4/4 PASS (claims 18,559 = 346 + 152 + 18,061); 11 watermark ter-commit oleh run tersebut | EXECUTION VERIFIED | sesi 2026-12-13 |
| TV-21 | Riwayat run | Distribusi status run | `SELECT status, count(*) FROM monitoring.pipeline_runs GROUP BY 1` | tidak ada run RUNNING basi | SUCCESS 61, FAILED 13, BLOCKED 8, **RUNNING 1** (`dag2_incremental_no_changes__143516`, sejak 2026-12-02) | FAILED (temuan) | sesi 2026-12-13; keterbatasan IN-8 di [known_limitations.md](known_limitations.md) |
| TV-22 | DQ rules | Jumlah rule yang dievaluasi | `SELECT rule_engine, count(DISTINCT rule_id) FROM monitoring.dq_results GROUP BY 1` | 33 CUSTOM + 22 GX | CUSTOM 33, GX 22 | EXECUTION VERIFIED | sesi 2026-12-13 |
| TV-23 | Audit LLM | Semua output LLM tersimpan tervalidasi | `SELECT mode, validation_status, count(*) FROM governance.llm_interactions GROUP BY 1,2` | tidak ada `INVALID` | REAL_API VALID 7, OFFLINE_MOCK VALID 12, OFFLINE_MOCK_FALLBACK VALID 2; 0 INVALID | EXECUTION VERIFIED | sesi 2026-12-13 |
| TV-24 | Docker runtime | Compose dapat dijalankan | `docker info` | daemon merespons | CLI Docker 29.8.0 terpasang, daemon tidak berjalan (`failed to connect to the docker API`) | BLOCKED | sesi 2026-12-13 |

---

## 3. Hasil dari execution evidence tersimpan

Baris berikut **tidak** dijalankan ulang pada sesi 2026-12-13. Status EXECUTION VERIFIED berarti file evidence ada dan
isinya menunjukkan hasil sesuai ekspektasi pada tanggal yang disebut. Tanggal = tanggal modifikasi file (beberapa file
di-regenerate oleh run yang lebih baru, lihat `15_Execution_Evidence/README.md`).

| Test ID | Component | Test Objective | Command (penghasil evidence) | Expected | Actual | Status | Evidence |
|---|---|---|---|---|---|---|---|
| EV-01 | Synthetic data | Dataset V1/V2/V3 terbentuk dengan jumlah baris konsisten | `make data` (`02_Synthetic_Data/step01_generate_synthetic_data.py --all`) | manifest per versi/ukuran | V1 small 13,026 · medium 130,760 · large 1,308,338; V2 small 12,908 · medium 127,602; V3 small 12,971 · medium 130,638 baris | EXECUTION VERIFIED | `02_Synthetic_Data/output/*/*/manifest.json` (2026-12-02) |
| EV-02 | Database setup | 5 schema, role, 7 file SQL diterapkan | `make db` (`step02_create_database_schema.py --reset`) | semua file applied | source 13, staging 25, warehouse 13, monitoring 12, governance 5 objek; 8 role | EXECUTION VERIFIED | `03_database/schema_setup_report.json` (2026-12-11, DB `msig_ai_de_v2`) |
| EV-03 | Load source | V1/V2 dimuat; V3 ditolak karena drift | `step03_load_source_data.py` | V1/V2 `LOADED`; V3 `SCHEMA_DRIFT`, exit 2 | V1 medium & large `LOADED`, V2 medium `LOADED`; V3 `SCHEMA_DRIFT` (customers −`marital_status`; claims −`claimed_amount`, +`claim_channel`, +`claim_amount`) | EXECUTION VERIFIED | `03_database/load_report_*.json` (2026-12-02/11); `11_scenarios/scenario_V3.json` |
| EV-04 | Full load V1 | Pipeline FULL SUCCESS, reconciliation PASS | `make full` (`step04_full_load.py`) | SUCCESS; 4/4 PASS, difference 0 | `full_20261202T064024_9fbede` SUCCESS; claims 17,191 extracted → 16,666 published + 374 quarantined + 151 dedup; 4/4 PASS | EXECUTION VERIFIED | `04_fundamentals/step04_full_load_stdout.json` (2026-12-02); full load ulang `full_load_full_20261211T072545_5d8fbd.json` (2026-12-11) SUCCESS |
| EV-05 | Incremental + idempotency | Rerun tanpa perubahan mengekstrak 0 baris dan warehouse tidak berubah | `step05_incremental_load.py --simulate 1 --rerun` | `rerun_extracted: 0`, `idempotent: true` | `rerun_extracted: 0`, `idempotent: true` | EXECUTION VERIFIED | `04_fundamentals/incremental_inc_20261202T064050_d2dacd.json` (2026-12-02); juga `incremental_inc_20261211T072601_689828.json` (2026-12-11) |
| EV-06 | AI-assisted SQL: metadata | Ekstraksi metadata aman via `msig_metadata_preparer` | `05_AI_Assisted_SQL/step06_extract_metadata.py` | `PASS`, akses baris DENIED, 0 raw record | `PASS`; `source.customers`/`warehouse.fact_claim` DENIED; 24 objek, 299 kolom, 28 relasi; 4 kolom restricted dibuang; leak check `CLEAN` | EXECUTION VERIFIED | `05_sql/metadata_extraction_report.json` (2026-12-13) |
| EV-07 | AI-assisted SQL: wrong vs correct | Setiap pasangan: query benar = referensi, query salah berbeda | `05_AI_Assisted_SQL/step06b_validate_sql_pairs.py` | 7/7 PASS | 7/7 PASS (contoh 01: INNER JOIN −24.38% denominator) | EXECUTION VERIFIED | `05_sql/sql_pairs_validation.json`/`.md` (2026-12-02) |
| EV-08 | SQL optimization benchmark | Query optimasi ekuivalen dan diukur | `05_AI_Assisted_SQL/step06c_benchmark_sql.py` (DB bench V1 large) | hasil ekuivalen | B1 33.68×, B2 137.18×, B3 1.03× (tanpa gain, dicatat), B3b 9.12×, B4 2.93×, B5 197.69×; semua `Equivalent = True` | EXECUTION VERIFIED | `05_sql/benchmark_results.md`, `plans/*.json` (2026-12-02) |
| EV-09 | SQL tests | SQL correctness + secure metadata | `pytest 14_Testing/tests/test_sql_correctness.py test_sql_secure_metadata.py` | semua passed | 23 passed | EXECUTION VERIFIED | `05_sql/pytest_sql.log` (2026-12-02) |
| EV-10 | Anomaly training | Evaluasi detector vs ground truth | `step11_train_anomaly_model.py --activate` | metrik tersimpan | robust seasonal F1 test 0.889 / full 0.600; Isolation Forest 0.333 / 0.378; threshold IF 0.0475 | EXECUTION VERIFIED | `06_dq_anomaly/step11_train_anomaly.json` (2026-12-02) |
| EV-11 | Risk model training | LR vs RF, pemilihan parsimony | `step13_train_claim_risk_model.py --activate` | model terpilih + metrik | LR terpilih; test ROC-AUC 0.6738, PR-AUC 0.2565, Brier 0.1215, base rate 0.1493 (n=2,331); RF test PR-AUC 0.2637 (gain ≤ 0.01) | EXECUTION VERIFIED | `08_ai/step13_train_claim_risk.json` (2026-12-02) |
| EV-12 | Validasi output LLM | Validator menolak output tidak valid dan menegakkan kebijakan | `08_AI_Integration/step18_validate_ai_output.py` | valid/markdown diterima; malformed/missing/bad severity ditolak; `human_review_required=false` dipaksa true; SQL destruktif ditahan | sesuai ekspektasi untuk semua kasus; injeksi terdeteksi | EXECUTION VERIFIED | `08_ai/step18_validate_ai_output.json` (2026-12-02) |
| EV-13 | Observability end-to-end | Exporter, target, PromQL, rules, datasource, dashboard | `make obs-verify` (`07_Pipeline_Reliability/step15_collect_pipeline_metrics.py`) | semua komponen memberi data | 31 family, 0 label high-cardinality; 2 target up; 14 rule ok; Grafana 2 datasource; 5 dashboard | EXECUTION VERIFIED | `07_reliability/observability_verification.json` (2026-12-03) |
| EV-14 | Alert firing | Alert benar-benar firing pada kondisi nyata | (script penghasil tidak ditemukan) | alert firing tercatat | PipelineRunFailed, QualityGateFailed, AbnormalBatchVolume (robust_seasonal & isolation_forest), OpenCriticalIncident | EXECUTION VERIFIED | `07_reliability/alert_firing_history.json` (2026-12-02) |
| EV-15 | Airflow run matrix | 10 run DAG sesuai state yang diharapkan | `make airflow-validate` (`09_Airflow_Orchestration/validate_airflow.py`) | 10/10 PASS | 10/10 `passed: true` (main success, retry, gate blocked → failed, technical failure → failed via `one_failed`, safe rerun, DAG 5 training) | EXECUTION VERIFIED | `09_airflow/airflow_validation_matrix.json` (2026-12-02). Catatan: `09_airflow_validation_stdout.log` mencatat percobaan pertama `dag4_technical_failure` FAIL; diulang setelah urutan matrix diperbaiki |
| EV-16 | Governance checks | Least privilege, masking, audit | `make governance` (`step19_execute_governance_checks.py`) | 36/36 PASS | 36/36 PASS | EXECUTION VERIFIED | `10_AI_Governance_Security/outputs/governance_check_report.json` (2026-12-11); `11_scenarios/scenario_F.json` (13 operasi ditolak, 144 baris audit) |
| EV-17 | Retensi + backup | Dry-run retensi; backup `pg_dump`; restore terverifikasi | `make retention` (`step19b_retention_and_backup.py`, default dry-run) | backup OK, restore identik | DRY_RUN (`runs_eligible: 0`); backup OK 19.82 MB, 68 tabel; restore ke DB uji menghasilkan row count identik lalu DB uji di-drop | EXECUTION VERIFIED | `10_governance/retention_backup_20261202T144953.json` (2026-12-02) |
| EV-18 | Skenario A (normal) | Run SUCCESS, watermark maju, tanpa double counting | `step20_run_end_to_end.py --scenarios A` | 4/4 | 4/4 | EXECUTION VERIFIED | `11_scenarios/scenario_A.json` (2026-12-11) |
| EV-19 | Skenario B (DQ failure) | BLOCKED, tidak publish, watermark tetap, diagnosis REAL_API valid, rerun setelah perbaikan SUCCESS | `... --scenarios B` | 9/9 | 9/9; gate FAIL (`CLM_AMOUNT_POSITIVE`, `CLM_STATUS_VALID` + 2 GX); REAL_API OpenRouter `qwen/qwen3.8-flash` VALID, 73,466 ms | EXECUTION VERIFIED | `11_scenarios/scenario_B.json` (2026-12-11) |
| EV-20 | Skenario C (anomali) | Spike dan missing batch ditandai; run tetap SUCCESS | `... --scenarios C` | 8/8 | 8/8; spike: robust seasonal 13.333 flag, IF −0.052 tidak flag; missing batch: keduanya flag | EXECUTION VERIFIED | `11_scenarios/scenario_C.json` (2026-12-11) |
| EV-21 | Skenario D (failure) | Transient → retry → SUCCESS; fatal publish → FAILED tanpa publish parsial; injeksi terdeteksi; rerun aman | `... --scenarios D` | 10/10 | 10/10; REAL_API VALID 37,970 ms; 2 injection flag | EXECUTION VERIFIED | `11_scenarios/scenario_D.json` (2026-12-11) |
| EV-22 | Skenario E (enrichment) | Skor/kategori/versi tersimpan; versi = ACTIVE | `... --scenarios E` | 2/2 | 2/2; HIGH 8, MEDIUM 27, LOW 47 klaim, `v20261202064042` (logistic_regression) | EXECUTION VERIFIED | `11_scenarios/scenario_E.json` (2026-12-11) |
| EV-23 | Skenario F (security) | Governance checks + operasi ditolak + audit | `... --scenarios F` | 3/3 | 3/3 | EXECUTION VERIFIED | `11_scenarios/scenario_F.json` (2026-12-11) |
| EV-24 | Skenario G (V2 capstone) | DB terpisah `msig_ai_de_v2`: setup → load → full → train → incremental | `... --scenarios G` | 2/2 | 2/2; FULL dan INCREMENTAL SUCCESS (`PASS_WITH_WARNINGS`) | EXECUTION VERIFIED | `11_scenarios/scenario_G.json` (2026-12-11) |
| EV-25 | Skenario V3 (drift) | Drift terdeteksi, load ditolak | `... --scenarios V3` | 1/1, returncode 2 | 1/1, returncode 2 | EXECUTION VERIFIED | `11_scenarios/scenario_V3.json`, `scenario_summary.md` (2026-12-11) |
| EV-26 | Streaming LOCAL_LOG | Tidak ada kehilangan/duplikasi setelah crash, replay idempoten, DLQ | `make streaming` (`run_streaming_demo.py`) | 8 check `true` | 3,818 outbox event di-relay; crash setelah 40 record; restart: 3,843 insert, 43 duplikat diskip, 2 DLQ; replay: 0 insert / 3,886 diskip; latency p50 30.2 ms, p95 59.0 ms; 8/8 check `true` | EXECUTION VERIFIED (mode simulasi, bukan Kafka) | `04_streaming/streaming_demo_results.json` (2026-12-12) |
| EV-27 | Debezium parser | Parsing sample event CDC | `pytest test_streaming_debezium_parser.py` | passed | 4 passed (sesi 2026-12-13 via TV-01); sample run tersimpan | STATIC VERIFIED (sample buatan, tanpa connector) | `04_streaming/debezium_parser_samples_run.json` (2026-12-02) |
| EV-28 | Streamlit (versi awal) | 12 halaman render, smoke server | AppTest + `streamlit run` headless :8599 | render tanpa exception; HTTP 200 | 27 passed; server 200 lalu dihentikan | EXECUTION VERIFIED | `12_application/pytest_app_pages.log`, `streamlit_smoke.log` (2026-12-02) |
| EV-29 | Streamlit (learning dashboard) | 15 kategori QA (startup, navigasi, trainer/participant, Run ID, empty state, sensitive data, lock) | lihat QA report | semua kategori sesuai | 15 kategori EXECUTION VERIFIED; checker M1–M7 via UI NOT TESTED; mematikan service sungguhan BLOCKED | EXECUTION VERIFIED | [`12_Application/QA_REPORT.md`](../12_Application/QA_REPORT.md) (2026-12-13) |
| EV-30 | Full test suite | Semua test termasuk integration | `make test` | semua passed | 107 passed (suite saat itu, 13 file) | EXECUTION VERIFIED (versi suite lama) | `14_testing/pytest_full_after_praktikum.log` (2026-12-03); run awal 95 passed `pytest_full_suite.log` (2026-12-02) |
| EV-31 | Screenshot tool | Bukti visual UI | `13_Infrastructure/capture_tool_screenshots.py` | screenshot nyata | 16 file PNG (Airflow, Grafana, Prometheus, Streamlit) | EXECUTION VERIFIED | `15_Execution_Evidence/screenshots/`, `12_application/screenshots/` |

---

## 4. Inventaris test suite (2026-12-13)

Hasil `--collect-only` pada sesi ini. Kolom "non-integration" = test yang dijalankan TV-01; kolom "read-only
integration" = bagian integration yang dijalankan TV-02.

| File | Total | Non-integration (TV-01) | Integration | Integration dijalankan sesi ini? |
|---|---|---|---|---|
| `test_airflow_dags.py` | 3 | 3 | 0 | — |
| `test_app_pages.py` | 47 | 2 | 45 | Ya (read-only, TV-02) |
| `test_docker_compose_static.py` | 7 | 7 | 0 | — |
| `test_integration_pipeline.py` | 8 | 0 | 8 | **Tidak** (menulis DB) |
| `test_learning.py` | 50 | 30 | 20 | Ya (read-only, TV-02) |
| `test_sql_correctness.py` | 16 | 1 | 15 | **Tidak** (di luar daftar aman sesi) |
| `test_sql_secure_metadata.py` | 7 | 7 | 0 | — |
| `test_streaming_debezium_parser.py` | 4 | 4 | 0 | — |
| `test_streaming_local_log.py` | 6 | 4 | 2 | **Tidak** (menulis tabel `staging.stream_*`) |
| `test_unit_ai.py` | 11 | 11 | 0 | — |
| `test_unit_praktikum_fixes.py` | 12 | 12 | 0 | — |
| `test_unit_schema_dq.py` | 4 | 4 | 0 | — |
| `test_unit_security.py` | 6 | 6 | 0 | — |
| `test_unit_synthetic.py` | 4 | 4 | 0 | — |
| **Total** | **185** | **95** | **90** | 65 dijalankan, 25 tidak |

Dibanding evidence 2026-12-12 (`14_testing/pytest_summary.txt`, 107 test), suite bertambah 78 test: `test_learning.py`
(baru, 50), `test_app_pages.py` (27 → 47), `test_unit_ai.py` (6 → 11), `test_unit_security.py` (4 → 6),
`test_airflow_dags.py` (2 → 3).

---

## 5. Tidak diuji atau terblokir

| Test ID | Component | Test Objective | Command | Expected | Actual | Status | Evidence |
|---|---|---|---|---|---|---|---|
| NT-01 | Integration pipeline | Full/incremental, idempotency, publish gagal menjaga watermark, rerun pulih | `.venv/bin/python -m pytest 14_Testing/tests/test_integration_pipeline.py` | 8 passed | tidak dijalankan (menulis data sintetis ke DB) | NOT TESTED | terakhir lulus dalam full suite 2026-12-03 (`14_testing/pytest_full_after_praktikum.log`) |
| NT-02 | SQL correctness (integration) | Pasangan SQL vs referensi independen | `.venv/bin/python -m pytest 14_Testing/tests/test_sql_correctness.py` | 16 passed | hanya 1 test non-integration yang dijalankan (TV-01) | NOT TESTED | terakhir 2026-12-02 (`05_sql/pytest_sql.log`, 16 + 7 passed) |
| NT-03 | Streaming LOCAL_LOG (integration) | Crash/restart/replay ke sink DB | `.venv/bin/python -m pytest 14_Testing/tests/test_streaming_local_log.py` | 6 passed | 4 non-integration dijalankan; 2 integration tidak | NOT TESTED | demo terakhir 2026-12-12 (EV-26) |
| NT-04 | Full suite | Semua 185 test | `make test` | semua passed | tidak dijalankan (menulis DB) | NOT TESTED | suite 107 test lulus 2026-12-03 |
| NT-05 | Skenario end-to-end A–G, V3 | Ulang skenario dengan kode terbaru | `make scenarios` | semua ekspektasi terpenuhi | tidak dijalankan (menulis DB, memanggil LLM) | NOT TESTED | 2026-12-11 (EV-18 s/d EV-25), sebelum perbaikan kode 2026-12-13 |
| NT-06 | Perbaikan kode 2026-12-13 | Mock LLM, NO_RETRY Airflow, `block_on`, freshness SLA, guard karantina, upsert anomali, `step19b` | unit test + review kode | perilaku sesuai | unit test lulus (TV-01); pipeline end-to-end belum dijalankan ulang | STATIC VERIFIED | [MASTER 20.6](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#206-perbaikan-yang-sudah-diterapkan-2026-12-13) |
| NT-07 | Human review decision | APPROVED → incident `RESOLVED` + audit | `.venv/bin/python -m msig_de.incidents review --review-id <N> --decision APPROVED --reviewer <NAMA>` | status berubah, audit tertulis | tidak dijalankan (menulis DB); semua 50 review masih `PENDING` | NOT TESTED | — |
| NT-08 | Streamlit write actions | Pipeline, governance, skenario dari UI | tombol di "H. Execution History & Evidence → Kontrol Eksekusi (allowlist)" | eksekusi tercatat | tidak dijalankan; argv/lock/gate trainer diuji unit | NOT TESTED | `12_Application/QA_REPORT.md` |
| NT-09 | LLM REAL_API | Diagnosis valid dari provider nyata | `LLM_MODE=REAL_API` + incident | VALID | tidak dipanggil pada sesi ini (biaya dan data keluar) | NOT TESTED | 2026-12-11: 2 call OpenRouter VALID (EV-19, EV-21); total 7 REAL_API VALID di DB |
| NT-10 | LLM provider Anthropic | Diagnosis via `LLM_PROVIDER=anthropic` | — | VALID | belum pernah dieksekusi | BLOCKED | — |
| NT-11 | Kafka broker + Debezium connector | Streaming nyata | `04_Data_Engineering_Fundamentals/streaming/` mode Kafka | event terkonsumsi | infrastruktur tidak tersedia | BLOCKED | hanya parser + sample (EV-27) |
| NT-12 | Docker Compose | Stack lengkap di container | `docker compose -f 13_Infrastructure/docker/docker-compose.yml up` | semua service sehat | daemon Docker tidak berjalan | BLOCKED | TV-05 (statis), TV-24 |
| NT-13 | Supabase target | Pipeline ke Supabase | `DB_TARGET=SUPABASE` | koneksi + load | kredensial tidak dipakai | BLOCKED | — |
| NT-14 | Praktikum Windows/Linux | `PERSIAPAN.md` + Lab M1 di Windows native dan WSL2 | `17_Praktikum/00_Persiapan/cek_lingkungan.py` di OS tersebut | semua ✅ | hanya macOS | NOT TESTED | — |
| NT-15 | Retensi `--apply` | Purge data lama setelah backup | `step19b_retention_and_backup.py --apply` | purge + audit | tidak ada data yang memenuhi syarat; tidak dijalankan | NOT TESTED | EV-17 (dry-run) |
| NT-16 | Watermark strategi `overlap` | Incremental dengan overlap + dedup | `step05_incremental_load.py --strategy overlap` | SUCCESS tanpa duplikat | tidak ada run dengan strategi ini | NOT TESTED | STATIC VERIFIED di MASTER 20.2 |
| NT-17 | Edge case | `batch_metrics` kosong, label satu kelas, artifact hilang, failure di failure path | — | ditangani tanpa crash | belum diuji | NOT TESTED | MASTER 20.4 |
| NT-18 | Mematikan service sungguhan | Streamlit menampilkan EVIDENCE NOT AVAILABLE | stop service | status bukan SUCCESS/exception | disimulasikan dengan monkeypatch saja | BLOCKED (aturan keselamatan) | `12_Application/QA_REPORT.md` #11 |

---

## 6. Klasifikasi komponen (ringkasan)

| Komponen | Status | Dasar |
|---|---|---|
| Synthetic data V1/V2/V3, DB setup, load source, schema drift V3 | EXECUTION VERIFIED | EV-01 s/d EV-03, TV-18 |
| Full load, incremental, idempotency, watermark, reconciliation | EXECUTION VERIFIED | EV-04, EV-05, TV-20 |
| Secure metadata, SQL pairs, benchmark, dialek PostgreSQL | EXECUTION VERIFIED | EV-06 s/d EV-09 |
| Dialek Oracle / BigQuery | STATIC VERIFIED (referensi, tidak dieksekusi) | `test_reference_dialects_are_labelled_not_executed` |
| Profiling, GX, custom rules, karantina, Quality Gate | EXECUTION VERIFIED | TV-22, EV-19 |
| Anomaly detection (robust seasonal + Isolation Forest), risk classifier, registry | EXECUTION VERIFIED | EV-10, EV-11, EV-20, EV-22, TV-19 |
| LLM diagnosis REAL_API (OpenRouter) | EXECUTION VERIFIED (2026-12-11) | EV-19, EV-21, TV-23 |
| LLM `OFFLINE_MOCK` | EXECUTION VERIFIED (mode simulasi) | TV-23 |
| LLM provider Anthropic | BLOCKED | NT-10 |
| Validasi output LLM + deteksi injeksi | EXECUTION VERIFIED | EV-12, EV-21 |
| Human review decision (CLI/UI) | NOT TESTED | NT-07 |
| Exporter, Prometheus, Grafana, alert (native) | EXECUTION VERIFIED | TV-07 s/d TV-12, EV-13, EV-14 |
| Airflow 5 DAG (native) | EXECUTION VERIFIED | TV-13, TV-14, EV-15 |
| Status run DAG 02 cabang tanpa perubahan | FAILED (run tertahan RUNNING) | TV-21 |
| Governance checks, roles, masking | EXECUTION VERIFIED | EV-16, EV-23 |
| Retensi (dry-run) + backup/restore `pg_dump` | EXECUTION VERIFIED; `--apply` NOT TESTED | EV-17, NT-15 |
| Streaming LOCAL_LOG | EXECUTION VERIFIED (simulasi Kafka) | EV-26 |
| Kafka/Debezium runtime, Docker Compose | BLOCKED (Compose: STATIC VERIFIED) | NT-11, NT-12, TV-05 |
| Supabase | BLOCKED | NT-13 |
| Streamlit read paths, Trainer/Participant Mode | EXECUTION VERIFIED | TV-02, TV-06, EV-29 |
| Streamlit write actions | NOT TESTED | NT-08 |
| Checker praktikum `cek.py` | EXECUTION VERIFIED | TV-16, TV-17 |

---

## 7. Temuan dan koreksi terhadap versi laporan sebelumnya

1. **Retensi/backup bukan NOT_IMPLEMENTED.** Versi sebelumnya menulis "Retention/purge, DB backup: NOT_IMPLEMENTED".
   `10_AI_Governance_Security/step19b_retention_and_backup.py` ada dan punya evidence (EV-17). Yang belum ada adalah
   penjadwalan otomatis ([known_limitations.md](known_limitations.md) IN-11).
2. **Angka streaming diperbarui.** Versi sebelumnya mengutip 682 event relay / 707 insert / total 747. File evidence saat
   ini (di-regenerate 2026-12-12) berisi 3,818 relay / 3,843 insert / 43 duplikat / 2 DLQ (EV-26).
3. **Jumlah role = 8**, bukan 7: `schema_setup_report.json` dan `pg_roles` mencantumkan `msig_grafana_reader` (LOGIN)
   selain 7 role NOLOGIN.
4. **Test suite = 185 test**, bukan 107. Suite bertambah sejak 2026-12-03 (bagian 4). Full suite 185 belum pernah
   dijalankan dalam satu run.
5. **Run tertahan RUNNING** di `monitoring.pipeline_runs` (TV-21). Penyebab: `ShortCircuitOperator` di DAG 02 men-skip
   `finalize`.
6. **Streamlit**: versi sebelumnya menyebut 12 halaman / 27 test. Aplikasi sekarang punya 22 halaman di 8 section A–H dan
   97 test Streamlit (TV-02).
7. **Docker**: CLI kini terpasang di mesin build, tetapi daemon tidak berjalan; jalur Docker tetap BLOCKED (TV-24).
8. **`cek.py --kunci`** pada DB kerja: 78/2/1 (TV-17), bukan 89/89. Angka 89/89 berasal dari paket bersih yang tidak diulang
   pada sesi ini.

---

## 8. Validasi dokumen ini dan langkah berikutnya

**Cara memeriksa laporan ini sendiri.** Jalankan command di [1.3](#13-cara-menjalankan-ulang-pengujian-sesi-ini). Hasil
harus sama dengan kolom Actual bagian 2, kecuali angka yang bergantung state DB (jumlah run, incident, review) yang akan
berubah bila pipeline dijalankan lagi. Untuk evidence bagian 3, buka file di kolom Evidence. Semua path relatif terhadap
`15_Execution_Evidence/` kecuali disebut lain.

**Langkah berikutnya.**
- Keterbatasan yang menjelaskan status NOT TESTED/BLOCKED → [known_limitations.md](known_limitations.md).
- Bila hasil Anda berbeda dari laporan ini → [troubleshooting.md](troubleshooting.md).
- Peta halaman Streamlit ke evidence → [STREAMLIT_END_TO_END_TRACEABILITY.md](STREAMLIT_END_TO_END_TRACEABILITY.md).
- Status verifikasi per komponen dari inspeksi kode → [MASTER walkthrough Bab 20](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#20-verification-status).
