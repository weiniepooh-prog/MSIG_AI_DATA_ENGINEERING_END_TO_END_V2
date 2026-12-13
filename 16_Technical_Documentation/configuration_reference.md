# Configuration Reference

Dokumen ini adalah referensi lengkap **setiap parameter konfigurasi** project: semua key di
[`00_Project_Configuration/config.yaml`](../00_Project_Configuration/config.yaml) dan semua environment variable yang
didokumentasikan di [`.env.example`](../.env.example) (plus beberapa env var operasional yang dibaca kode). Untuk setiap
parameter dijelaskan nilai saat ini, tipe data, unit, file sumber, **function yang benar-benar membacanya** (hasil
grep `CFG["..."]` / `env("...")` / `os.getenv("...")`), dan efeknya terhadap eksekusi. Parameter yang **tidak dibaca
kode** (informational only) ditandai secara eksplisit.

- **Audience**: data engineer peserta pelatihan, trainer, reviewer teknis yang perlu mengubah threshold/policy.
- **Prerequisites**: sudah membaca [README.md](README.md) dan [environment_setup.md](environment_setup.md); paham
  dasar YAML dan environment variable.
- **Last verified**: 2026-12-13 (STATIC VERIFIED terhadap source code; nilai runtime diverifikasi dengan query
  read-only ke database lokal dan `pytest -m "not integration"`).

> **Istilah dasar**
> - **Configuration parameter**: nilai yang mengatur perilaku program tanpa mengubah kode.
> - **`CFG`**: dict Python hasil membaca `config.yaml` (lihat `msig_de/config.py::load_config`).
> - **Environment variable (env var)**: variabel milik proses OS; di project ini diisi dari shell atau file `.env`.
> - **Secret**: nilai rahasia (password, API key, salt). Secret **tidak pernah** ditulis di `config.yaml`.

---

## Daftar Isi

1. [Prinsip dan cara konfigurasi dimuat](#1-prinsip-dan-cara-konfigurasi-dimuat)
2. [Proses: mengubah parameter konfigurasi (struktur A–L)](#2-proses-mengubah-parameter-konfigurasi-struktur-al)
3. [Tabel lengkap `config.yaml`](#3-tabel-lengkap-configyaml)
4. [Tabel lengkap environment variable](#4-tabel-lengkap-environment-variable)
5. [Penjelasan khusus per topik](#5-penjelasan-khusus-per-topik)
6. [Parameter yang sering tertukar](#6-parameter-yang-sering-tertukar)
7. [Parameter informational only / tidak dibaca kode](#7-parameter-informational-only--tidak-dibaca-kode)
8. [Konfigurasi di luar config.yaml yang sering dikira konfigurasi](#8-konfigurasi-di-luar-configyaml-yang-sering-dikira-konfigurasi)

---

## 1. Prinsip dan cara konfigurasi dimuat

| Jenis | Lokasi | Di-commit? | Dibaca oleh |
|---|---|---|---|
| Non-secret (threshold, policy, port, tanggal split) | `00_Project_Configuration/config.yaml` | Ya | `msig_de/config.py::load_config` → `CFG` |
| Secret dan pilihan per-mesin (DB, API key, mode LLM) | environment / `.env` (gitignored), template `.env.example` | Tidak (`.env`) / Ya (`.env.example`) | `msig_de/config.py::env` (dan `os.getenv` langsung di beberapa tempat) |
| Konstanta yang sengaja di-hard-code (mis. robust z 3.5, Airflow `execution_timeout`) | source code | Ya | lihat [§8](#8-konfigurasi-di-luar-configyaml-yang-sering-dikira-konfigurasi) |

`.env` cocok untuk development lokal, **bukan** enterprise secret vault; di produksi gunakan Secret Manager /
HashiCorp Vault (lihat [governance_and_security.md](governance_and_security.md)).

```python
# msig_de/config.py (ringkas)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env", override=False)

@lru_cache(maxsize=1)
def load_config() -> dict:
    with open(PATHS.config / "config.yaml", "r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)

CFG = load_config()

def env(name, default=None, required=False):
    value = os.getenv(name, default)
    if required and not value:
        raise RuntimeError(f"Required environment variable {name} is not set (see .env.example)")
    return value
```

**Penjelasan code:**
- `load_dotenv(..., override=False)` memuat `.env` ke `os.environ` saat modul di-import; **env var yang sudah ada di
  shell menang** (tidak ditimpa). Jadi `LLM_MODE=REAL_API python ...` di shell mengalahkan isi `.env`.
- `load_config()` memakai `yaml.safe_load` (tidak mengeksekusi tag Python) dan di-cache `lru_cache`: file hanya dibaca
  **sekali per proses**. Side effect penting: perubahan `config.yaml` baru berlaku pada **proses baru** (run pipeline
  berikutnya, restart Streamlit, restart exporter). Proses yang sedang berjalan (exporter `:9108`, Streamlit `:8501`)
  tetap memakai nilai lama sampai di-restart.
- `env()` tidak pernah me-log nilai. `required=True` → `RuntimeError` bila kosong (dipakai untuk `OPENROUTER_API_KEY`,
  `GRAFANA_PG_PASSWORD`, `GRAFANA_ADMIN_PASSWORD`, `AIRFLOW_ADMIN_PASSWORD`).
- `dataset_selection(version, size)` menentukan dataset dengan prioritas **argumen CLI > env `DATASET_VERSION` /
  `DATASET_SIZE` > `config.yaml`**; nilai di luar `dataset.versions` / `dataset.sizes` → `ValueError`.
- Tidak ada validasi skema untuk `config.yaml`: key yang salah ketik baru gagal (`KeyError`) saat function pembacanya
  dipanggil.

---

## 2. Proses: mengubah parameter konfigurasi (struktur A–L)

### A. Business Context
Threshold dan policy (mis. kapan batch diblokir, kapan klaim dianggap HIGH risk) adalah **keputusan bisnis/risiko**
yang harus bisa direview tanpa mengubah kode. Memisahkan konfigurasi dari kode membuat perubahan bisa diaudit (git diff)
dan mencegah secret ikut ter-commit. Bila konfigurasi diubah sembarangan, pipeline bisa meloloskan data buruk ke
warehouse MSIG (sintetis) atau sebaliknya memblokir semua batch.

### B. Technical Objective
Mengubah satu parameter dengan benar, memastikan proses pembacanya memakai nilai baru, dan memvalidasi efeknya.

### C. Position in End-to-End Flow
- Sebelumnya: [Lifecycle B — Initial Environment Setup](EXECUTION_LIFECYCLES.md#b-initial-environment-setup) (`make setup`, `.env` dibuat).
- Saat ini: konfigurasi dibaca saat **import** `msig_de.config` oleh setiap proses Python.
- Berikutnya: proses yang membaca parameter (pipeline run, training, Streamlit, exporter).
- Mandatory: `config.yaml` wajib ada; `.env` opsional (semua env var punya default kecuali yang `required=True`).
- Frekuensi: dibaca sekali per proses; perubahan bersifat ad hoc (change management).

### D. Relevant Files

| File Path | Function/Class | Purpose | Called By |
|---|---|---|---|
| `00_Project_Configuration/config.yaml` | — | Nilai non-secret | `msig_de/config.py::load_config` |
| `.env.example` | — | Template nama env var (tanpa nilai rahasia) | manusia (disalin ke `.env`) |
| `msig_de/config.py` | `load_config`, `CFG`, `env`, `dataset_selection`, `Paths` | Loader pusat | semua modul `msig_de/*`, step scripts, Streamlit |
| `12_Application/learning/viz.py` | `step1`, `_config_usage` | Menampilkan `CFG` per section + pemakainya | Streamlit → B. Initial Setup → Step 1–4 |
| `14_Testing/tests/test_unit_security.py` | `test_freshness_sla_in_sync_with_alert_rules` | Memastikan alert `FreshnessLag` = `freshness_sla_hours × 3600` | pytest |
| `14_Testing/tests/test_unit_ai.py` | `test_anomaly_features_come_from_config`, `test_gate_respects_block_on` | Memastikan fitur IF & policy gate dibaca dari config | pytest |

### E. Prerequisites
- Terminal di **repo root**, environment `.venv` (Python 3.11). Cek: `.venv/bin/python --version`.
- Database tidak diperlukan untuk membaca config; diperlukan untuk memvalidasi efek di pipeline.

### F. Input
`config.yaml` (YAML, struktur di [§3](#3-tabel-lengkap-configyaml)) dan env var (string). Semua nilai env adalah
**string**; kode yang butuh angka melakukan cast (mis. `int(env("LOCAL_DB_PORT", "5432"))`).

### G. Processing Logic
1. Proses Python meng-import `msig_de.config` → `.env` dimuat, `config.yaml` di-parse, `CFG` dibuat (sekali).
2. Modul membaca `CFG["section"]["key"]` **pada saat function dipanggil** (mis. `runtime.run_task`) atau **pada saat
   import** (mis. `anomaly.IF_FEATURES`, `step19b` `RET`, `step07b` `K`). Keduanya tetap butuh proses baru agar nilai baru
   terbaca karena `CFG` di-cache.
3. Beberapa nilai juga **dibekukan ke artefak model** saat training (fitur & threshold IF, lihat [§5.10](#510-model-configuration));
   mengubah config tidak mengubah model ACTIVE sampai training ulang + aktivasi.

### H. Execution Instructions
1. Buka terminal, `cd` ke repo root.
2. Lihat nilai yang sedang efektif (read-only):
   ```bash
   .venv/bin/python -c "from msig_de.config import CFG; import json; print(json.dumps(CFG['pipeline'], indent=2))"
   ```
3. Buka `00_Project_Configuration/config.yaml`, ubah **satu** parameter, simpan.
4. Cari semua pembacanya sebelum menjalankan apa pun:
   ```bash
   grep -rn 'CFG\["pipeline"\]\["retry"\]' --include='*.py' msig_de 0*_* 1*_*
   ```
5. Jalankan unit test yang menjaga sinkronisasi config:
   ```bash
   .venv/bin/python -m pytest 14_Testing/tests -m "not integration" -q
   ```
6. Restart proses long-running yang membaca parameter tsb (exporter: `bash 13_Infrastructure/native/observability.sh stop`
   lalu `start`; Streamlit: hentikan `make app` lalu jalankan lagi). **Catatan:** start/stop mengubah state service —
   lakukan hanya bila Anda operator lingkungan tsb.
7. Jalankan proses pembaca (mis. run pipeline berikutnya, lihat [step_by_step_execution.md](step_by_step_execution.md)).
8. Periksa output (lihat J).

### I. Output
Tidak ada file output khusus; efek terlihat di tabel/metric yang dipengaruhi parameter (kolom "Effect" di §3).
Streamlit → B. Initial Setup → Step 1–4 (Step 1 Configuration) menampilkan `CFG` aktif per section beserta file
pemakainya (section `database` disamarkan `•••`).

### J. Validation
- Nilai efektif: perintah di H.2.
- Test sinkronisasi: `pytest ... -m "not integration"` harus lulus (memastikan `FreshnessLag` = 26×3600 = 93600 dan
  `IF_FEATURES == CFG["anomaly"]["isolation_forest"]["features"]`).
- Efek di DB (contoh policy gate):
  ```sql
  SELECT run_id, gate_decision, status FROM monitoring.pipeline_runs ORDER BY started_at DESC LIMIT 5;
  ```
- Failure condition: `KeyError`/`ValueError` saat proses start (key hilang/salah ketik), atau test sinkronisasi gagal.

### K. Troubleshooting

| Gejala | Root cause | Cara cek | Perbaikan |
|---|---|---|---|
| Nilai baru tidak berpengaruh | Proses lama masih memakai `CFG` ter-cache | `ps aux \| grep msig_de.exporter` | Restart proses |
| `KeyError: 'retry'` | Key YAML salah indentasi/ketik | Perintah H.2 | Perbaiki YAML |
| Alert `FreshnessLag` tidak sesuai SLA baru | `alert_rules.yml` tidak membaca YAML (angka literal) | `grep -n 93600 13_Infrastructure/prometheus/alert_rules.yml` | Ubah juga angka di `alert_rules.yml`, test akan memaksa sinkron |
| Fitur/threshold IF tidak berubah | Model ACTIVE menyimpan fitur & threshold di artefak | `SELECT model_version, status FROM governance.model_registry WHERE status='ACTIVE';` | Training ulang + `--activate` (Lifecycle C) |
| `RuntimeError: Required environment variable ...` | Env var `required=True` kosong | Cek nama di `.env.example` | Isi di `.env` (jangan commit) |

### L. Next Step
Setelah parameter divalidasi, jalankan proses yang terdampak (lihat kolom "Used By" di §3) dan catat perubahan di
change log/PR. Untuk perubahan model (fitur, split date) lanjut ke
[Lifecycle C — Model Development and Training](EXECUTION_LIFECYCLES.md#c-model-development-and-training).

---

## 3. Tabel lengkap `config.yaml`

Kolom **Used By** berformat `file::function` (hasil grep, 2026-12-13). `<module>` = dibaca saat import modul.
Source file semua baris = `00_Project_Configuration/config.yaml`.

### 3.1 `project`

| Parameter | Default/Current Value | Data Type | Unit | Source File | Used By | Effect |
|---|---|---|---|---|---|---|
| `project.name` | `MSIG_AI_DATA_ENGINEERING_END_TO_END_V2` | string | — | config.yaml | **tidak dibaca kode** (ditampilkan di Streamlit Step 1) | Informational |
| `project.disclaimer` | "All data, scenarios and architecture are SYNTHETIC ..." | string | — | config.yaml | **tidak dibaca kode** (Streamlit Step 1 saja; `model_registry` memakai teks disclaimer sendiri) | Informational |

### 3.2 `database`

| Parameter | Default/Current Value | Data Type | Unit | Source File | Used By | Effect |
|---|---|---|---|---|---|---|
| `database.schemas` | `[source, staging, warehouse, monitoring, governance]` | list[string] | — | config.yaml | `03_Database_Setup/step02_create_database_schema.py::<module>` (`SCHEMAS`), dipakai di `main` | Schema yang di-drop/dibuat oleh `step02 --reset` dan dihitung tabelnya. DDL sendiri ada di `03_Database_Setup/sql/01_create_schemas.sql` |
| `database.benchmark_db_name` | `msig_ai_de_bench` | string | — | config.yaml | `step02_create_database_schema.py::main`, `step03_load_source_data.py::main` (`--db bench`), `05_AI_Assisted_SQL/step06c_benchmark_sql.py::<module>` | Nama DB terpisah untuk benchmark SQL dataset large (1M+ baris) |
| `database.airflow_meta_db_name` | `airflow_meta` | string | — | config.yaml | **tidak dibaca kode Python**; nama `airflow_meta` di-hard-code di `Makefile` (`airflow-init`) / `09_Airflow_Orchestration/airflow.sh` | Informational (dokumentasi bahwa metadata Airflow ≠ DB bisnis) |
| `database.statement_timeout_ms` | `120000` | int | milidetik | config.yaml | `msig_de/db.py::get_engine` | Setiap koneksi SQLAlchemy di-set `-c statement_timeout=120000`; query > 120 s dibatalkan PostgreSQL (`QueryCanceled`). Berlaku per **statement**, bukan per task |

### 3.3 `dataset`

| Parameter | Default/Current Value | Data Type | Unit | Source File | Used By | Effect |
|---|---|---|---|---|---|---|
| `dataset.version` | `v1` | string (`v1`\|`v2`\|`v3`) | — | config.yaml | `msig_de/config.py::dataset_selection` | Default dataset bila tidak ada `--version` / env `DATASET_VERSION`. Menentukan folder `02_Synthetic_Data/output/<version>/<size>` dan file evaluasi model per dataset |
| `dataset.size` | `medium` | string (`small`\|`medium`\|`large`) | — | config.yaml | `config.py::dataset_selection` | Default ukuran (override `--size` / env `DATASET_SIZE`) |
| `dataset.history_start` | `"2025-01-01"` | date string | tanggal | config.yaml | `msig_de/synthetic.py::Generator.__init__` | Awal jendela histori data sintetis |
| `dataset.history_end` | `"2026-06-30"` | date string | tanggal | config.yaml | `synthetic.py::Generator.__init__`, `msig_de/anomaly_model.py::train` | Akhir histori (snapshot "as of"); `anomaly_model.train` membatasi jendela evaluasi ground-truth ≤ tanggal ini |
| `dataset.versions.v1.seed` / `.purpose` | `42` / "Guided learning dataset" | int / string | — | config.yaml | `synthetic.py::Generator.__init__` (seed), `synthetic.py::Generator.write` (purpose → manifest) | Seed RNG → data identik setiap generate ulang |
| `dataset.versions.v2.seed` / `.purpose` | `2025` / "Independent capstone challenge ..." | int / string | — | config.yaml | idem | Dataset capstone (skenario G memakai DB `<LOCAL_DB_NAME>_v2`) |
| `dataset.versions.v3.seed` / `.purpose` | `7` / "Optional exploration with controlled schema drift" | int / string | — | config.yaml | idem | Dataset eksplorasi schema drift |
| `dataset.sizes.small` | customers 330, agents 20, policies 420, claims_per_policy 4.0 | dict (int, float) | jumlah entitas | config.yaml | `synthetic.py::Generator.__init__` → `self.sizes` (dipakai generator agents/customers/policies/claims) | ≈13k baris total |
| `dataset.sizes.medium` | 3300 / 90 / 4200 / 4.0 | dict | jumlah entitas | config.yaml | idem | ≈130k baris (default) |
| `dataset.sizes.large` | 33000 / 450 / 42000 / 4.0 | dict | jumlah entitas | config.yaml | idem | ≈1.31M baris (benchmark DB) |
| `dataset.sizes.*.claims_per_policy` | `4.0` | float | klaim per polis (rata-rata) | config.yaml | `synthetic.py` (generator klaim: `total = policies × claims_per_policy`) | Volume klaim |

Daftar key `dataset.versions` dan `dataset.sizes` juga menjadi `choices` argparse di
`02_Synthetic_Data/step01_generate_synthetic_data.py::main` dan `03_Database_Setup/step03_load_source_data.py::main`.

### 3.4 `pipeline`

| Parameter | Default/Current Value | Data Type | Unit | Source File | Used By | Effect |
|---|---|---|---|---|---|---|
| `pipeline.watermark_strategy` | `composite` | string (`composite`\|`overlap`) | — | config.yaml | `msig_de/etl.py::extract` (override env `WATERMARK_STRATEGY`, diset oleh `step05_incremental_load.py --strategy`) | `composite`: `(updated_at, pk) > (last_ts, last_pk)`; `overlap`: baca ulang jendela `overlap_minutes` |
| `pipeline.overlap_minutes` | `10` | int | menit | config.yaml | `etl.py::extract` (hanya bila strategy = `overlap`) | Lebar jendela baca-ulang; duplikat ditangani UPSERT warehouse |
| `pipeline.safety_lag_seconds` | `5` | int | detik | config.yaml | `etl.py::extract` | Batas atas extract = `now() - 5 s`, agar transaksi yang belum commit tidak terlewat |
| `pipeline.incremental_tables` | 11 tabel: customers, agents, products, policies, beneficiaries, premium_schedules, premium_payments, claims, claim_assessments, claim_settlements, claim_investigation_outcomes | list[string] | — | config.yaml | `etl.py::extract`, `etl.py::load_raw`, `etl.py::transform`, `msig_de/pipeline.py::t_schema_validation` | Tabel yang diekstrak, di-stage, di-transform, dan divalidasi skemanya per run |
| `pipeline.retry.max_attempts` | `3` | int | attempt (total, bukan retry tambahan) | config.yaml | `msig_de/runtime.py::run_task` | Maksimum attempt untuk error transient; task di `NO_RETRY` dipaksa 1 attempt |
| `pipeline.retry.base_delay_seconds` | `1.0` | float | detik | config.yaml | `runtime.py::run_task` | Basis exponential backoff |
| `pipeline.retry.max_delay_seconds` | `8.0` | float | detik | config.yaml | `runtime.py::run_task` | Batas atas delay sebelum jitter |
| `pipeline.task_timeout_seconds` | `600` | int | detik | config.yaml | `runtime.py::run_task` → `runtime.py::time_limit` | Task > 600 s dihentikan `TaskTimeout` (SIGALRM, hanya POSIX + main thread). `TaskTimeout` dianggap transient → di-retry |
| `pipeline.freshness_sla_hours` | `26` | int/float | jam | config.yaml | `etl.py::source_availability` | Melaporkan `freshness_sla_breached` (tidak menggagalkan task). Alert Prometheus `FreshnessLag` memakai literal `93600` (= 26×3600) di `alert_rules.yml`, dijaga test |
| `pipeline.duration_sla_seconds` | `300` | int | detik | config.yaml | `msig_de/exporter.py::PipelineCollector._collect` | Metric `msig_pipeline_duration_sla_violation` = 1 bila durasi run terakhir > 300 s → alert `PipelineDurationSLAViolated` |

### 3.5 `data_quality`

| Parameter | Default/Current Value | Data Type | Unit | Source File | Used By | Effect |
|---|---|---|---|---|---|---|
| `data_quality.block_on` | `[CRITICAL]` | list[string] | severity | config.yaml | `msig_de/quality.py::decide_gate` | Rule (custom atau GX) dengan severity di daftar ini yang gagal → gate `FAIL` (publikasi diblokir). Default kode bila kosong: `["CRITICAL"]` |
| `data_quality.allow_warnings` | `true` | bool | — | config.yaml | `quality.py::decide_gate` | `true`: WARNING custom yang gagal → `PASS_WITH_WARNINGS`; `false`: → `FAIL` |
| `data_quality.max_error_rate_before_critical` | `0.05` | float | rasio (0–1) | config.yaml | `quality.py::evaluate` | Rule ERROR dengan `failure_rate > 0.05` **dan** `failed_rows >= 5` dieskalasi menjadi CRITICAL untuk run itu |
| `data_quality.quarantine_on` | `[ERROR, CRITICAL]` | list[string] | severity | config.yaml | `quality.py::evaluate` | Rule ber-action `QUARANTINE` dengan severity di daftar ini → baris `QUARANTINED` + disalin ke `staging.quarantine` |

Juga ditampilkan (bukan diputuskan) oleh `06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py::<module>`
dan Streamlit `learning/viz.py::step8`; seluruh dict disalin ke `gate.json` (`"policy"`).

### 3.6 `anomaly`

| Parameter | Default/Current Value | Data Type | Unit | Source File | Used By | Effect |
|---|---|---|---|---|---|---|
| `anomaly.batch_metrics` | 8 nama metrik | list[string] | — | config.yaml | **tidak dibaca kode** (komentar YAML: "Informational") | Daftar metrik di `monitoring.batch_metrics`; SQL sebenarnya di `msig_de/anomaly.py::BATCH_METRICS_SQL` |
| `anomaly.rolling_window_days` | `28` | int | hari | config.yaml | `msig_de/anomaly.py::build_features`, `anomaly_model.py::train` (disimpan di params registry) | Jendela baseline amount median/MAD dan MA/SD/Q1/Q3 volume |
| `anomaly.zscore_threshold` | `3.0` | float | z (SD) | config.yaml | `anomaly.py::statistical_detectors` | Batas detektor `moving_average_zscore` & `global_zscore`. **Hanya dipakai di evaluasi training** (CSV/plot/JSON); tidak ditulis ke `monitoring.anomaly_results` |
| `anomaly.iqr_multiplier` | `1.5` | float | × IQR | config.yaml | `anomaly.py::statistical_detectors` | Batas detektor `rolling_iqr` (sama: hanya evaluasi training) |
| `anomaly.isolation_forest.n_estimators` | `300` | int | pohon | config.yaml | `anomaly_model.py::train` | Jumlah tree IsolationForest |
| `anomaly.isolation_forest.max_samples` | `auto` | string/int | sampel | config.yaml | `anomaly_model.py::train` | Sampel per tree (`auto` = min(256, n)) |
| `anomaly.isolation_forest.contamination` | `auto` | string/float | rasio | config.yaml | `anomaly_model.py::train` | Parameter sklearn; flag project **tidak** memakai `predict()`, melainkan threshold kuantil di bawah |
| `anomaly.isolation_forest.random_state` | `42` | int | — | config.yaml | `anomaly_model.py::train` | Reproducibility |
| `anomaly.isolation_forest.threshold_quantile` | `0.95` | float | kuantil (0–1) | config.yaml | `anomaly_model.py::train` | Threshold = kuantil 0.95 skor hari training; disimpan di artefak (`bundle["threshold"]`). Model ACTIVE saat ini: threshold 0.0475 |
| `anomaly.isolation_forest.features` | `[log_count_ratio, log_median_ratio, missing_rate, duplicate_rate, invalid_rate, late_arrival_rate]` | list[string] | — | config.yaml | `anomaly.py::<module>` (`IF_FEATURES`), `anomaly_model.py::train` | Kolom input IF saat training. Inference memakai `bundle["features"]` dari artefak ACTIVE |
| `anomaly.train_test_split_date` | `"2026-03-01"` | date string | tanggal | config.yaml | `anomaly_model.py::train` | Hari `< split` = training (fit + threshold); sisanya = test |

### 3.7 `risk_model`

| Parameter | Default/Current Value | Data Type | Unit | Source File | Used By | Effect |
|---|---|---|---|---|---|---|
| `risk_model.label_cutoff_date` | `"2026-04-30"` | date string | tanggal | config.yaml | `msig_de/risk.py::train` | Hanya label `outcome_date <= cutoff` dan klaim `submission_date <= cutoff` dipakai (mencegah label masa depan) |
| `risk_model.train_test_split_date` | `"2026-01-01"` | date string | tanggal | config.yaml | `risk.py::train` (default kode `"2026-01-01"` bila key hilang) | `submission_date < split` = train, sisanya = test. Tidak ada validation set terpisah |
| `risk_model.thresholds.low` | `0.15` | float | probabilitas | config.yaml | `risk.py::categorize` (dipanggil `risk.write_enrichment`), `risk.py::train` (`_metrics`), Streamlit `viz.py::step11` | Skor `>= 0.15` → minimal MEDIUM |
| `risk_model.thresholds.high` | `0.30` | float | probabilitas | config.yaml | idem | Skor `>= 0.30` → HIGH |
| `risk_model.random_state` | `42` | int | — | config.yaml | `risk.py::train` (RandomForest) | Reproducibility RF |

### 3.8 `llm`

| Parameter | Default/Current Value | Data Type | Unit | Source File | Used By | Effect |
|---|---|---|---|---|---|---|
| `llm.timeout_seconds` | `90` | int | detik | config.yaml | `msig_de/llm.py::diagnose` → `_call_openrouter` / `_call_anthropic` | Timeout HTTP satu panggilan provider (REAL_API) |
| `llm.max_retries` | `2` | int | retry tambahan | config.yaml | `llm.py::diagnose` | Total attempt = `max_retries + 1` = 3; backoff `min(2**attempt, 8)` s; habis → `OFFLINE_MOCK_FALLBACK` |
| `llm.max_input_chars` | `12000` | int | karakter | config.yaml | `llm.py::build_payload` | Batas ukuran evidence JSON (log excerpt dipotong terpisah ke 4000 karakter) |
| `llm.temperature` | `0` | int/float | — | config.yaml | `llm.py::_call_openrouter` **saja** | Determinisme output OpenRouter. **Tidak dikirim** ke Anthropic (`_call_anthropic` tidak memakai temperature) |

### 3.9 `governance`

| Parameter | Default/Current Value | Data Type | Unit | Source File | Used By | Effect |
|---|---|---|---|---|---|---|
| `governance.ai_approved_metadata_dir` | `05_AI_Assisted_SQL/ai_workspace/approved_metadata` | path string | — | config.yaml | **tidak dibaca kode**; path yang sama di-hard-code di `step06_extract_metadata.py` (`APPROVED`) dan `step07b_profile_for_ai.py::main` | Informational |
| `governance.rare_value_suppression_threshold` | `10` | int | jumlah baris (k) | config.yaml | `05_AI_Assisted_SQL/step07b_profile_for_ai.py::<module>` (`K`) | Nilai kategori dengan frekuensi < 10 diganti `__SUPPRESSED__` di profil untuk AI |
| `governance.sample_default_rows` | `200` | int | baris | config.yaml | `05_AI_Assisted_SQL/step07_sample_data.py::main` (default `--rows`) | Jumlah baris sampel aman untuk AI |

### 3.10 `observability`

| Parameter | Default/Current Value | Data Type | Unit | Source File | Used By | Effect |
|---|---|---|---|---|---|---|
| `observability.exporter_port` | `9108` | int | port TCP | config.yaml | `msig_de/exporter.py::main` (default bila env `EXPORTER_PORT` kosong), `viz.py::step15` | Port `/metrics`. Target scrape Prometheus di-hard-code di `13_Infrastructure/prometheus/prometheus.yml` |
| `observability.prometheus_port` | `9090` | int | port | config.yaml | `viz.py::step15` saja (health check Streamlit) | Informational untuk pipeline; port Prometheus sebenarnya diatur `observability.sh` |
| `observability.grafana_port` | `3000` | int | port | config.yaml | `viz.py::step15` saja | Informational; Grafana memakai `GF_SERVER_HTTP_PORT=3000` di `observability.sh` |

### 3.11 `retention`

| Parameter | Default/Current Value | Data Type | Unit | Source File | Used By | Effect |
|---|---|---|---|---|---|---|
| `retention.staging_run_days` | `30` | int | hari | config.yaml | `10_AI_Governance_Security/step19b_retention_and_backup.py::purge` | Baris `staging.raw_*`/`stg_*`/`quarantine` milik run > 30 hari dihapus (hanya dengan `--apply`) |
| `retention.runtime_run_folder_days` | `30` | int | hari | config.yaml | `step19b...::purge` | Folder `13_Infrastructure/runtime/runs/<run_id>` > 30 hari dihapus |
| `retention.monitoring_metrics_days` | `180` | int | hari | config.yaml | `step19b...::purge` | Detail `monitoring.metrics` > 180 hari dihapus |
| `retention.keep_backups` | `5` | int | file | config.yaml | `step19b...::backup` | Hanya 5 file `pg_dump` terbaru yang disimpan |

---

## 4. Tabel lengkap environment variable

Nilai **tidak pernah** ditampilkan di dokumen ini. "Secret?" = ya berarti nilai tidak boleh di-commit, di-log, atau
ditempel ke chat/LLM.

### 4.1 Database dan pseudonymization

| Parameter | Default/Current Value | Data Type | Unit | Source File | Used By | Effect | Secret? |
|---|---|---|---|---|---|---|---|
| `DB_TARGET` | `LOCAL` (default kode) | string (`LOCAL`\|`SUPABASE`) | — | .env.example | `msig_de/db.py::database_url`, `db.py::describe_target`, `step02_create_database_schema.py::main` | Memilih target DB | tidak |
| `LOCAL_DB_HOST` | `localhost` | string | — | .env.example | `db.py::database_url`, `step19b...::backup` | Host PostgreSQL lokal | tidak |
| `LOCAL_DB_PORT` | `5432` | string→int | port | .env.example | `db.py::database_url`, `step19b...::backup` | Port | tidak |
| `LOCAL_DB_NAME` | `msig_ai_de` | string | — | .env.example | `db.py::database_url`/`describe_target`, `step02...::main`, `step19b...::backup`, `11_End_To_End_Workshop/step20_run_end_to_end.py::<module>` (`V2_DB = LOCAL_DB_NAME + "_v2"`), `observability.sh` (datasource Grafana) | Nama DB bisnis; skenario G memakai `<LOCAL_DB_NAME>_v2` | tidak |
| `LOCAL_DB_USER` | kosong → user OS (`getpass.getuser()`) | string | — | .env.example | `db.py::database_url`, `step19b...::backup` | Login DB | tidak |
| `LOCAL_DB_PASSWORD` | kosong | string | — | .env.example | `db.py::database_url`, `step19b...::backup` | Password DB lokal | **ya** |
| `SUPABASE_URL` | placeholder | string | — | .env.example | **tidak dibaca kode** | Informational | tidak |
| `SUPABASE_PUBLISHABLE_KEY` | placeholder | string | — | .env.example | **tidak dibaca kode** (REST key, bukan kredensial Postgres) | Informational | ya (rendah) |
| `SUPABASE_DB_URL` | placeholder | string (URI) | — | .env.example | `db.py::database_url` bila `DB_TARGET=SUPABASE` | Session pooler URI (berisi password) | **ya** |
| `PSEUDONYM_SALT` | placeholder (hex acak) | string | — | .env.example | `msig_de/security.py::pseudonymize` (tanpa salt → `RuntimeError`) | Kunci HMAC token pseudonim (`customer_pseudo_id`, `_person_token`). Mengganti salt mengubah semua token | **ya** |

### 4.2 Dataset dan Data Quality

| Parameter | Default/Current Value | Data Type | Unit | Source File | Used By | Effect | Secret? |
|---|---|---|---|---|---|---|---|
| `DATASET_VERSION` | tidak diset → `dataset.version` | string | — | (tidak ada di .env.example; disebut di docstring `step01`) | `config.py::dataset_selection`; diset oleh `step20_run_end_to_end.py` (skenario G: `v2`) | Override versi dataset | tidak |
| `DATASET_SIZE` | tidak diset → `dataset.size` | string | — | idem | `config.py::dataset_selection` | Override ukuran dataset | tidak |
| `MSIG_DATASET_VERSION` / `MSIG_DATASET_SIZE` | — | string | — | — | tidak dibaca kode mana pun | **Discrepancy (sudah diperbaiki 2026-12-13):** Streamlit `viz.py::step1` dan `learning/catalog.py` sebelumnya menampilkan nama ini; sekarang menampilkan `DATASET_VERSION`/`DATASET_SIZE` | tidak |
| `MSIG_EXTRA_RULES` | tidak diset (dikomentari) | path string | — | .env.example | `msig_de/quality.py::load_extra_rules` (via `active_rules` di `evaluate`) | Memuat `RULES_TAMBAHAN` dari file Python lokal (Praktikum M3). Path relatif dihitung dari repo root; file hilang → `FileNotFoundError`, rule_id duplikat/objek bukan `Rule` → error | tidak |
| `WATERMARK_STRATEGY` | tidak diset → `pipeline.watermark_strategy` | string | — | tidak ada di .env.example | `etl.py::extract`; diset `step05_incremental_load.py::main` (`--strategy`) | Override strategi watermark | tidak |

### 4.3 LLM

| Parameter | Default/Current Value | Data Type | Unit | Source File | Used By | Effect | Secret? |
|---|---|---|---|---|---|---|---|
| `LLM_MODE` | `OFFLINE_MOCK` | string (`OFFLINE_MOCK`\|`REAL_API`) | — | .env.example | `llm.py::diagnose`; `08_AI_Integration/step17_analyze_incident.py` (`--mode` menimpa env) | `OFFLINE_MOCK` = rule-based `_mock_diagnosis` (bukan LLM); `REAL_API` = panggil provider | tidak |
| `LLM_PROVIDER` | `openrouter` | string (`openrouter`\|`anthropic`) | — | .env.example | `llm.py::diagnose` | Memilih `_call_openrouter` atau `_call_anthropic` | tidak |
| `LLM_MODEL` | `.env.example`: `qwen/qwen3.8-flash`; default kode: `qwen/qwen3.8-flash` (openrouter) atau `claude-opus-5-5` (anthropic) | string | — | .env.example | `llm.py::diagnose` | ID model provider | tidak |
| `OPENROUTER_API_KEY` | placeholder | string | — | .env.example | `llm.py::_call_openrouter` (`required=True`) | Auth OpenRouter | **ya** |
| `ANTHROPIC_API_KEY` | placeholder | string | — | .env.example | dibaca otomatis oleh SDK `anthropic.Anthropic()` di `llm.py::_call_anthropic` (tidak ada `env()` eksplisit) | Auth Anthropic | **ya** |

### 4.4 Observability dan Airflow

| Parameter | Default/Current Value | Data Type | Unit | Source File | Used By | Effect | Secret? |
|---|---|---|---|---|---|---|---|
| `EXPORTER_PORT` | `9108` | string→int | port | .env.example | `exporter.py::main` (menimpa `observability.exporter_port`), `17_Praktikum/cek.py` | Port exporter | tidak |
| `PROMETHEUS_URL` | `http://localhost:9090` | URL | — | .env.example | Grafana datasource `13_Infrastructure/grafana/provisioning/datasources/datasources.yml` (`${PROMETHEUS_URL}`), di-set eksplisit oleh `observability.sh` | URL Prometheus untuk Grafana. Python (`step15`) memakai URL hard-code `http://127.0.0.1:9090` | tidak |
| `GRAFANA_URL` | `http://localhost:3000` | URL | — | .env.example | **tidak dibaca kode** (`step15` hard-code `http://127.0.0.1:3000`) | Informational | tidak |
| `GRAFANA_PG_USER` | `msig_grafana_reader` | string | — | .env.example | `datasources.yml`, `09_Airflow_Orchestration/airflow.sh` (`AIRFLOW_CONN_MSIG_MONITORING_DB`), docker compose | Login read-only untuk Grafana & branch gate Airflow | tidak |
| `GRAFANA_PG_PASSWORD` | placeholder | string | — | .env.example | `13_Infrastructure/native/create_readonly_logins.py` (`required=True`), `airflow.sh`, `datasources.yml` | Password login read-only | **ya** |
| `GRAFANA_ADMIN_PASSWORD` | placeholder | string | — | .env.example | `observability.sh` (`GF_SECURITY_ADMIN_PASSWORD`), `07_Pipeline_Reliability/step15_collect_pipeline_metrics.py` (`required=True`) | Admin Grafana | **ya** |
| `AIRFLOW_ADMIN_PASSWORD` | placeholder | string | — | .env.example | `airflow.sh` (create user), `09_Airflow_Orchestration/af_api.py`, `13_Infrastructure/capture_tool_screenshots.py` | Admin Airflow UI/REST | **ya** |
| `AIRFLOW_CONN_MSIG_MONITORING_DB` | dibangun dari `GRAFANA_PG_*` + `LOCAL_DB_*` | URI | — | `airflow.sh` (bukan .env.example) | `msig_common.py::gate_decision` (`PostgresHook(postgres_conn_id="msig_monitoring_db")`) | Airflow Connection untuk membaca `gate_decision` di branch gate. Tidak pernah ditulis di kode DAG | **ya** |
| `MSIG_PROJECT_ROOT` | path repo (diekspor `airflow.sh`) | path | — | `airflow.sh` | `09_Airflow_Orchestration/dags/msig_common.py::<module>` | Lokasi `.venv/bin/python` yang dipanggil BashOperator | tidak |
| `KAFKA_BOOTSTRAP` | `localhost:29092` | host:port | — | tidak ada di .env.example | `04_Data_Engineering_Fundamentals/streaming/kafka_client.py::<module>`, `streaming/cdc/debezium_consumer.py` | Hanya mode KAFKA (opsional, tidak dieksekusi di mesin build) | tidak |

### 4.5 Streamlit (12_Application)

| Parameter | Default/Current Value | Data Type | Unit | Source File | Used By | Effect | Secret? |
|---|---|---|---|---|---|---|---|
| `MSIG_TRAINER_PASSWORD_HASH` | tidak diset (dikomentari) | string `pbkdf2_sha256$<iter>$<salt_hex>$<hash_hex>` | — | .env.example | `12_Application/learning/auth.py::trainer_method`, `verify_password`, `sidebar_mode_selector` | Bila diisi: Trainer Mode terbuka setelah login password (verifikasi PBKDF2-SHA256, constant-time, maks. 5 percobaan per sesi). Buat dengan `.venv/bin/python 12_Application/make_trainer_hash.py`; tulis dengan **kutip tunggal** agar `$` tidak diinterpolasi dotenv | **ya** (hash, tetap rahasiakan) |
| `MSIG_TRAINER_LOCAL` | tidak diset | string (`1`) | — | .env.example | `auth.py::trainer_method` | `1` = Trainer Mode tanpa password **hanya** bila `server.address` Streamlit loopback (`127.0.0.1`/`localhost`/`::1`); ditolak otomatis bila tidak. Prioritas lebih rendah dari `MSIG_TRAINER_PASSWORD_HASH` | tidak |
| `MSIG_ALLOW_PARTICIPANT_WRITES` | tidak diset | string (`1`) | — | .env.example | `auth.py::can_write` → `app_common.py::confirm_button`, `views/02_operations.py` | `1` = Participant Mode boleh menjalankan aksi tulis DB (untuk DB lokal milik peserta sendiri). Tetap butuh checkbox konfirmasi | tidak |

Tanpa `MSIG_TRAINER_PASSWORD_HASH` maupun `MSIG_TRAINER_LOCAL=1` (+loopback), Trainer Mode tidak tersedia (default
aman = Participant Mode). Lihat [governance_and_security.md](governance_and_security.md).

---

## 5. Penjelasan khusus per topik

### 5.1 Watermark configuration

**Watermark** = checkpoint posisi terakhir data source yang sudah diproses dengan sukses, sehingga run berikutnya hanya
membaca perubahan baru (incremental).

- Strategi `composite` (default): kunci `(updated_at, pk)`. Filter di `etl.py::extract`:
  `(updated_at, <pk>) > (:wm_ts, :wm_pk) AND updated_at <= :upper`. Tie-breaker `pk` mencegah baris dengan
  `updated_at` sama terlewat.
- Strategi `overlap`: `updated_at > :wm_ts - overlap_minutes AND updated_at <= :upper` → sengaja membaca ulang 10 menit
  terakhir; duplikat diserap UPSERT warehouse (guard `source_updated_at`).
- FULL mode atau belum ada watermark → semua baris `updated_at <= :upper`.
- Usulan watermark baru ditulis ke `monitoring.watermark_pending`; baru disalin ke `monitoring.watermarks` oleh
  `warehouse.commit_watermark` setelah `warehouse_publish` **dan** `reconciliation` SUCCESS. Run yang gagal/BLOCKED tidak
  memajukan watermark → batch akan diekstrak ulang.

Contoh perubahan: `watermark_strategy: overlap` → run berikutnya membaca ulang 10 menit; `rows_extracted` di
`monitoring.watermark_pending` naik sedikit, warehouse tetap sama (idempotent).

### 5.2 Safety lag

`safety_lag_seconds: 5` → `upper = now() - 5 s` (dihitung di DB: `SELECT now() - make_interval(secs => :s)`). Tujuan:
baris yang `updated_at`-nya sudah terisi tetapi transaksinya belum commit tidak akan "terlompati" oleh watermark.
Menaikkan nilai → data paling baru tertunda satu run; menurunkan ke 0 → risiko kehilangan baris in-flight. Nilai
`upper_bound` tercatat di `monitoring.watermark_pending.upper_bound`.

### 5.3 Retry

Retry ada di **dua level** (detail: [MASTER §10.8](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#108-retry-dan-timeout-level-airflow-vs-level-runtime)):

| Level | Konfigurasi | Kapan |
|---|---|---|
| Runtime Python | `pipeline.retry.max_attempts: 3` di `runtime.py::run_task` | Hanya error **transient** (`_is_transient`: `TransientError`, `TaskTimeout`, SQLAlchemy `OperationalError`, `DBAPIError` dengan `connection_invalidated`) |
| Airflow | `DEFAULT_ARGS["retries"] = 1` di `09_Airflow_Orchestration/dags/msig_common.py` (hard-code) | Proses task (BashOperator) gagal |

Task `NO_RETRY` (`quality_gate`, `warehouse_publish`, `reconciliation`, `commit_watermark`, `schema_validation`) dipanggil
dengan `retries=1` (1 attempt) di `pipeline.py` dan `retries=0` di Airflow (`NO_RETRY_TASKS`), karena mengubah state
penting. Error data/logika (mis. `QualityGateBlocked`, `ValueError`) **tidak** di-retry.

### 5.4 Retry backoff

Rumus di `runtime.py::run_task` untuk attempt ke-`i` yang gagal (i mulai 1):

```python
delay = min(max_delay_seconds, base_delay_seconds * 2 ** (i - 1)) * (0.5 + random.random())
```

**Penjelasan:** exponential backoff (1, 2, 4, 8, 8 ... detik) dibatasi `max_delay_seconds`, lalu dikali **jitter**
acak 0.5–1.5× agar banyak task tidak retry bersamaan. Dengan `max_attempts: 3` hanya ada 2 jeda:

| Attempt gagal | Delay dasar | Rentang setelah jitter |
|---|---|---|
| 1 | min(8, 1×2⁰) = 1 s | 0.5–1.5 s |
| 2 | min(8, 1×2¹) = 2 s | 1.0–3.0 s |
| 3 | — (attempt terakhir → `FAILED`, exception di-raise) | — |

Setiap retry menulis baris `RETRY` di `monitoring.task_runs` dan metric `task_retries_total` di `monitoring.metrics`.
Airflow memakai backoff sendiri: `retry_delay` 5 s, `retry_exponential_backoff=True`, `max_retry_delay` 30 s.

### 5.5 Task timeout

`task_timeout_seconds: 600` → `runtime.py::time_limit(600)` memasang `signal.alarm`. Bila task melewati 600 s,
`TaskTimeout` di-raise di tengah eksekusi, dicatat `RETRY` (transient) dan di-retry sampai `max_attempts`.
Keterbatasan: SIGALRM hanya bekerja di POSIX dan main thread; di Windows/thread lain blok berjalan **tanpa** batas waktu.
Airflow punya batas terpisah `execution_timeout = 10 menit` (hard-code, sama dengan 600 s). Batas per query SQL adalah
`database.statement_timeout_ms` (120 s).

### 5.6 Duration SLA

**SLA (Service Level Agreement)** = target layanan; di sini target durasi satu run pipeline.
`duration_sla_seconds: 300` dibaca `exporter.py::PipelineCollector._collect`: untuk run terakhir yang sudah selesai per
pipeline, `msig_pipeline_duration_sla_violation = 1 if duration_seconds > 300`. Alert `PipelineDurationSLAViolated`
(`13_Infrastructure/prometheus/alert_rules.yml`). SLA **tidak** menghentikan run; ia hanya mengukur dan memberi alert.
Evidence: run terakhir `claims_ai_pipeline` berdurasi 46.2 s (< 300 s → violation 0).

### 5.7 Freshness SLA

**Freshness** = seberapa lama sejak data terakhir berubah/diproses. Ada dua pengukuran berbeda:

| Ukuran | Rumus | Ditulis ke | Konfigurasi |
|---|---|---|---|
| `source_freshness_hours` (task `source_availability`) | `EXTRACT(EPOCH FROM now() - max(updated_at))/3600` dari `source.claims` | output task (`freshness_sla_breached`) | `freshness_sla_hours: 26` |
| `watermark_source_lag_seconds` (task `update_metrics`) | `max(source.<t>.updated_at) - monitoring.watermarks.last_updated_at`, untuk claims, policies, premium_payments, customers | `monitoring.metrics` → exporter | alert `FreshnessLag`: `> 93600` (literal) |

Pelanggaran SLA hanya **dilaporkan**, tidak menggagalkan task. Karena Prometheus tidak bisa membaca YAML, angka 93600
ditulis literal di `alert_rules.yml`; test di `14_Testing/tests/test_unit_security.py` memastikan
`int(freshness_sla_hours * 3600)` sama dengan angka tsb. Mengubah SLA = ubah **dua** tempat.

### 5.8 Data Quality severity, quarantine policy, dan error escalation

**Severity** = tingkat keparahan rule DQ: `INFO` < `WARNING` < `ERROR` < `CRITICAL` (didefinisikan per rule di
`msig_de/quality.py::RULES` dan `meta` GX di `msig_de/gx_suite.py`). Alur di `quality.py::evaluate` + `decide_gate`:

```mermaid
flowchart TD
    A[rule gagal pada n_fail baris] --> B{severity ERROR dan rate lebih dari 0.05 dan n_fail minimal 5}
    B -- ya --> C[eskalasi ke CRITICAL]
    B -- tidak --> D[severity tetap]
    C --> E{action QUARANTINE dan severity di quarantine_on}
    D --> E
    E -- ya --> F[baris QUARANTINED + salin ke staging.quarantine]
    E -- tidak --> G{action DEDUP}
    G -- ya --> H[baris DUPLICATE + salin ke staging.quarantine]
    G -- tidak --> I[FLAG atau RECORD dengan WARNING: baris WARNING, tetap dipublish]
    F --> J[decide_gate]
    H --> J
    I --> J
    J --> K{ada rule severity di block_on yang gagal}
    K -- ya --> L[FAIL: publikasi diblokir]
    K -- tidak --> M{ada WARNING gagal dan allow_warnings false}
    M -- ya --> L
    M -- tidak --> N{ada WARNING atau ERROR gagal}
    N -- ya --> O[PASS_WITH_WARNINGS]
    N -- tidak --> P[PASS]
```

Catatan penting:
- **Escalation** (`max_error_rate_before_critical`): rule ERROR yang gagal pada > 5% baris **dan** ≥ 5 baris dianggap
  masalah sistemik → CRITICAL → gate FAIL. Syarat `n_fail >= 5` mencegah batch kecil (mis. 1 dari 10 baris) langsung
  memblokir. `details.base_severity` di `monitoring.dq_results` menyimpan severity asli.
- **Quarantine**: baris yang dikarantina tidak dipublish (warehouse hanya mengambil `_dq_status IN ('VALID','WARNING')`
  dan `NOT _is_duplicate`). Rule ERROR yang tidak tereskalasi → baris dikarantina, gate tetap `PASS_WITH_WARNINGS`.
- GX dengan severity WARNING yang gagal **tidak** memengaruhi keputusan.
- Contoh eksperimen (praktikum): `block_on: [CRITICAL, ERROR]` membuat setiap rule ERROR yang gagal → FAIL (diuji di
  `test_unit_ai.py`). Detail rule: [data_quality_and_anomaly.md](data_quality_and_anomaly.md) dan
  [MASTER §5.7](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#57-severity-policy-escalation-dan-quarantine).

### 5.9 Anomaly threshold

Dua detektor ditulis ke `monitoring.anomaly_results` saat inference (`anomaly_model.py::infer`):

| Detektor | Skor | Threshold | Sumber threshold |
|---|---|---|---|
| `isolation_forest` | `-decision_function(X)` (makin tinggi makin anomali; **bukan probabilitas**) | kuantil `threshold_quantile` (0.95) skor hari training → saat ini **0.0475** (model `v20261202064039`) | dihitung saat training, disimpan di artefak |
| `robust_seasonal` | max(|robust z volume|, |robust z median amount|) | **3.5** (+ volume nol, atau missing/duplicate/invalid rate > 0.10) | **hard-code** di `anomaly.py::statistical_detectors` dan `infer` (bukan config) |

`zscore_threshold` dan `iqr_multiplier` hanya memengaruhi detektor pembanding (`moving_average_zscore`, `global_zscore`,
`rolling_iqr`) di file evaluasi training. Flag anomali → `review_status = PENDING_REVIEW` + alert; **tidak** memengaruhi
quality gate. Detail: [MASTER §6.1](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#61-batch-anomaly-model-isolation-forest--robust-seasonal-baseline).

### 5.10 Model configuration

| Model | Parameter config | Dibekukan di artefak? | Kapan perubahan berlaku |
|---|---|---|---|
| `batch_anomaly_iforest` | `anomaly.isolation_forest.*`, `anomaly.train_test_split_date`, `rolling_window_days` | Ya: model, `threshold`, `features` | Training ulang (`step11_train_anomaly_model.py --activate`). **Pengecualian**: `rolling_window_days` dipakai `build_features` saat inference juga → langsung berlaku pada run berikutnya (fitur bisa tidak konsisten dengan model) |
| `claim_risk_classifier` | `risk_model.label_cutoff_date`, `train_test_split_date`, `random_state` | Ya: pipeline sklearn | Training ulang (`step13_train_claim_risk_model.py --activate`) |
| (kategori risk) | `risk_model.thresholds` | Disimpan sebagai metadata registry, **tetapi** `categorize` membaca config saat runtime | Langsung pada task `enrich` berikutnya, tanpa training ulang |

Hyperparameter LR/RF (`C=1.0`, `n_estimators=400`, `max_depth=8`, `min_samples_leaf=30`) dan aturan parsimony (RF dipilih
hanya bila PR-AUC test > LR + 0.01) **hard-code** di `risk.py::train`. Model baru selalu `CANDIDATE` sampai diaktifkan.

### 5.11 Claim risk threshold

`risk.py::categorize`: `HIGH if score >= 0.30`, `MEDIUM if score >= 0.15`, selain itu `LOW`. Skor adalah
probabilitas terprediksi (tanpa class re-weighting, jadi berada di skala base rate). Distribusi aktual
`warehouse.fact_claim` (2026-12-13): LOW 11.670, MEDIUM 5.232, HIGH 1.159. Menurunkan `high` ke 0.25 → lebih banyak
klaim HIGH pada `enrich` berikutnya (baris lama di `fact_claim` tidak dihitung ulang kecuali klaimnya diproses lagi).
Kategori bersifat **advisory**, tidak pernah approve/reject klaim. Definisi bisnis: [business_definitions.md](business_definitions.md).

### 5.12 LLM configuration

Gabungan env + config (`llm.py::diagnose`):

| Aspek | Sumber | Nilai |
|---|---|---|
| Mode | env `LLM_MODE` | `OFFLINE_MOCK` (default) / `REAL_API` |
| Provider & model | env `LLM_PROVIDER`, `LLM_MODEL` | `openrouter` + `qwen/qwen3.8-flash` / `anthropic` + `claude-opus-5-5` |
| Timeout per panggilan | `llm.timeout_seconds` | 90 s |
| Attempt | `llm.max_retries` + 1 | 3; jeda `min(2**attempt, 8)` s (hard-code) |
| Ukuran input | `llm.max_input_chars` | 12000 karakter evidence; log 4000 (hard-code) |
| Temperature | `llm.temperature` | 0 (OpenRouter saja) |
| `max_tokens` | hard-code | 8000 (OpenRouter), 16000 (Anthropic) |

Bila semua attempt gagal validasi/HTTP → `mode = OFFLINE_MOCK_FALLBACK`, mock dipakai, record tetap disimpan ke
`governance.llm_interactions`. `human_review_required` selalu dipaksa `True`. Detail:
[MASTER §8.3](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#83-diagnose--llm-incident-diagnosis).

### 5.13 Monitoring configuration

| Item | Lokasi | Nilai |
|---|---|---|
| Port exporter | env `EXPORTER_PORT` > `observability.exporter_port` | 9108 |
| Scrape & evaluation interval | `13_Infrastructure/prometheus/prometheus.yml` | 15s / 15s |
| Rules | `alert_rules.yml`, `recording_rules.yml`, `praktikum_rules.yml` | 10 alert di `alert_rules.yml` (mis. `PipelineRunFailed`, `QualityGateFailed`, `FreshnessLag`) |
| Dashboard refresh | `13_Infrastructure/grafana` | 30s |
| SLA yang dibaca exporter | `pipeline.duration_sla_seconds` | 300 s |
| Retensi metric detail | `retention.monitoring_metrics_days` | 180 hari |

Lihat [reliability_and_observability.md](reliability_and_observability.md) dan
[MASTER §11.4](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#114-prometheus).

---

## 6. Parameter yang sering tertukar

| Pasangan | Yang pertama | Yang kedua | Mengapa berbeda |
|---|---|---|---|
| **Timeout vs SLA** | `task_timeout_seconds` (600 s): **batas keras**; task dihentikan (`TaskTimeout`) | `duration_sla_seconds` (300 s): **target**; run tetap jalan, hanya metric/alert | Timeout mengubah eksekusi; SLA hanya mengukur. Timeout per **task**, SLA per **run** |
| **Freshness vs duration** | `freshness_sla_hours` (26 jam): umur data source/watermark | `duration_sla_seconds` (300 s): lama satu run berjalan | Run bisa cepat (durasi OK) tapi datanya basi (freshness breach), dan sebaliknya |
| **Retry count vs execution attempt** | `pipeline.retry.max_attempts = 3` = **total attempt** (1 awal + 2 retry). `llm.max_retries = 2` = **retry tambahan** (total 3) | Kolom `monitoring.task_runs.attempt` = nomor attempt kumulatif per `(run_id, task_id)`; menjalankan ulang task melanjutkan nomor (mis. 4, 5) | Nama mirip, semantik beda; Airflow `retries: 1` = 1 retry tambahan di level proses |
| **Anomaly threshold vs probability** | `threshold_quantile = 0.95`: kuantil untuk **menghitung** threshold (≈5% hari training di atas threshold) | `anomaly_score` IF (mis. 0.0475) adalah skor isolasi tanpa batas skala, **bukan** probabilitas | Skor 0.06 tidak berarti "6% anomali". Sebaliknya `claim_risk_score` **adalah** probabilitas (0–1) |
| **DQ severity vs gate decision** | Severity = atribut **per rule** (INFO/WARNING/ERROR/CRITICAL), bisa naik karena eskalasi | Gate decision = keputusan **per run** (PASS/PASS_WITH_WARNINGS/FAIL) hasil `decide_gate` + `block_on` + `allow_warnings` | Rule ERROR gagal ≠ run gagal: barisnya dikarantina, run `PASS_WITH_WARNINGS` |
| `statement_timeout_ms` vs `task_timeout_seconds` | 120000 ms per **query SQL** (PostgreSQL) | 600 s per **task Python** | Unit beda (ms vs s); query lambat gagal lebih dulu |
| `risk_model.train_test_split_date` vs `anomaly.train_test_split_date` | 2026-01-01, split per `submission_date` klaim | 2026-03-01, split per `batch_date` | Dua model, dua split independen |
| `label_cutoff_date` vs split date | 2026-04-30: label yang **sudah diketahui** | 2026-01-01: batas train/test | Cutoff mencegah label masa depan; split mencegah evaluasi bocor waktu |

---

## 7. Parameter informational only / tidak dibaca kode

Hasil verifikasi grep (2026-12-13):

| Parameter | Status | Catatan |
|---|---|---|
| `project.name`, `project.disclaimer` | Tidak dibaca logic | Hanya tampil di Streamlit Step 1 |
| `database.airflow_meta_db_name` | Tidak dibaca kode | Nama di-hard-code di `Makefile`/`airflow.sh` |
| `anomaly.batch_metrics` | Tidak dibaca kode | Berlabel "Informational" di YAML |
| `governance.ai_approved_metadata_dir` | Tidak dibaca kode | Path di-hard-code di step06/step07b |
| `observability.prometheus_port`, `observability.grafana_port` | Hanya Streamlit health check | Port service diatur `observability.sh` |
| `anomaly.zscore_threshold`, `anomaly.iqr_multiplier` | Dibaca, **hanya** untuk evaluasi training | Tidak memengaruhi `monitoring.anomaly_results` |
| `llm.temperature` | Dibaca hanya jalur OpenRouter | Diabaikan untuk Anthropic |
| `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY`, `GRAFANA_URL` | Tidak dibaca kode | Informational |
| `MSIG_DATASET_VERSION`, `MSIG_DATASET_SIZE` | Nama lama yang sempat tampil di Streamlit (sudah diperbaiki 2026-12-13) | Gunakan `DATASET_VERSION`/`DATASET_SIZE` |

---

## 8. Konfigurasi di luar config.yaml yang sering dikira konfigurasi

| Nilai | Lokasi | Nilai saat ini |
|---|---|---|
| Daftar task tanpa retry | `msig_de/pipeline.py::NO_RETRY`, `09_Airflow_Orchestration/dags/msig_common.py::NO_RETRY_TASKS` (dijaga sama oleh `test_airflow_dags.py::test_no_retry_sets_in_sync`) | 5 task |
| Airflow `retries`, `retry_delay`, `max_retry_delay`, `execution_timeout` | `msig_common.py::DEFAULT_ARGS` | 1, 5 s, 30 s, 10 menit |
| Robust seasonal threshold | `anomaly.py::statistical_detectors`, `anomaly_model.py::infer` | 3.5 (+ quality rate > 0.10) |
| Batas late arrival | `anomaly.py::BATCH_METRICS_SQL`, `warehouse.py` (fact_claim) | arrival lag > 3 hari |
| Batas rule DQ (mis. `claimed_amount <= 5 × sum_assured`) | `quality.py::RULES` | lihat [data_quality_and_anomaly.md](data_quality_and_anomaly.md) |
| Alert `FreshnessLag` | `13_Infrastructure/prometheus/alert_rules.yml` | `> 93600` s |
| Scrape interval | `13_Infrastructure/prometheus/prometheus.yml` | 15s |
| Domain nilai (status, claim_type) | `msig_de/contracts.py::VALID_VALUES` | lihat [data_dictionary.md](data_dictionary.md) |
| Parameter Make (`VERSION`, `SIZE`) | `Makefile` | `v1`, `medium` (untuk `make load`) |

Referensi silang: [MASTER STEP FOUND-01 — Configuration](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#step-found-01--configuration),
[library_reference.md](library_reference.md) (PyYAML, python-dotenv), [business_definitions.md](business_definitions.md).
