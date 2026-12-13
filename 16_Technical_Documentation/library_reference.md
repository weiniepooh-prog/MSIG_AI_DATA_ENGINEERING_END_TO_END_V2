# Library Reference

Dokumen ini menjelaskan **setiap library pihak ketiga yang benar-benar dipakai** project: mengapa dipilih, alternatifnya,
file dan function yang memakainya, input/output, contoh kecil, serta referensi implementasi nyata. Daftar disusun dari
scan AST semua `import` di `msig_de/`, step scripts `02_`–`11_`, `12_Application/`, `13_Infrastructure/`, `14_Testing/`,
`17_Praktikum/` (tanpa `kunci/`), dan DAG `09_Airflow_Orchestration/dags/`, lalu dicocokkan dengan versi terpasang.

- **Audience**: peserta yang membaca source code, trainer, reviewer dependency/security.
- **Prerequisites**: [environment_setup.md](environment_setup.md) (`make setup` membuat `.venv`; Airflow memakai `.venv-airflow`).
- **Last verified**: 2026-12-13 (`pip list` di `.venv` dan `.venv-airflow`; scan import STATIC VERIFIED).

> **Istilah dasar**
> - **Library / package**: kode pihak ketiga yang di-install dengan `pip` dan di-`import`.
> - **Pin**: mengunci versi persis (`==`) agar hasil bisa direproduksi.
> - **Virtual environment (venv)**: folder Python terisolasi; project memakai dua (`.venv` untuk pipeline/app,
>   `.venv-airflow` untuk Airflow) agar dependency tidak bentrok.

---

## 1. Sumber versi

| File | Isi | Dipakai oleh |
|---|---|---|
| [`requirements.txt`](../requirements.txt) | Range/pin dependency runtime (Python 3.11) | `make setup` |
| [`requirements.lock.txt`](../requirements.lock.txt) | Versi hasil resolve (freeze) | reproduksi persis |
| [`requirements-airflow.txt`](../requirements-airflow.txt) | `apache-airflow[postgres]==2.10.5` (+ constraints resmi 2.10.5/Python 3.11) | `.venv-airflow` |

Cara memeriksa versi terpasang (repo root):

```bash
.venv/bin/python -m pip list | grep -iE "pandas|sqlalchemy|scikit-learn|great.expectations|streamlit"
.venv-airflow/bin/python -m pip list | grep -iE "^apache-airflow"
```

**Mengapa dua venv:** setiap task Airflow menjalankan `.venv/bin/python -m msig_de.pipeline task <task_id>` lewat
`BashOperator` (`09_Airflow_Orchestration/dags/msig_common.py`), sehingga pin Airflow tidak pernah bentrok dengan
pandas/scikit-learn/GX milik pipeline.

## 2. Ringkasan

| Library | Versi terpasang (`requirements.txt`) | Kategori | Dipakai langsung di kode? |
|---|---|---|---|
| pandas | 2.1.4 (`>=2.1,<2.3`) | data processing | Ya (37 file) |
| numpy | 1.26.4 (`==`) | numerik | Ya |
| pyarrow | 17.0.0 (`==`) | Parquet engine | Tidak langsung (engine `pandas.to_parquet`) |
| SQLAlchemy | 2.0.36 (`==`) | DB toolkit | Ya (36 file) |
| psycopg2-binary | 2.9.10 (`==`) | driver PostgreSQL | Lewat SQLAlchemy + cursor DBAPI mentah |
| python-dotenv | 1.0.1 (`==`) | config | Ya |
| PyYAML | 6.0.2 (`==`) | config | Ya |
| pydantic | 2.10.6 (`==`) | validasi output LLM | Ya |
| scikit-learn | 1.5.2 (`==`) | ML | Ya |
| scipy | 1.14.1 (`>=1.13,<1.15`) | statistik | Tidak langsung (dependency sklearn/ydata) |
| joblib | 1.4.2 (`==`) | serialisasi model | Ya |
| ydata-profiling | 4.16.1 (`>=4.12,<4.17`) | profiling | Ya (step08) |
| great_expectations | 1.6.4 (`>=1.3,<1.7`) | DQ | Ya |
| prometheus-client | 0.21.1 (`==`) | metrics exporter | Ya |
| anthropic | 2.16.0 (`>=0.49`) | LLM SDK | Ya (hanya REAL_API + provider anthropic) |
| requests | 2.32.3 (`==`) | HTTP | Ya |
| streamlit | 1.49.1 (`>=1.41,<1.50`) | UI | Ya |
| matplotlib | 3.9.4 (`==`) | plot | Ya |
| pytest | 8.3.4 (`==`) | testing | Ya |
| setuptools | 80.10.2 (`<81`) | build/compat | Tidak (kompatibilitas `pkg_resources` untuk ydata) |
| sqlparse | 0.5.3 (`==`) | SQL parsing | **Tidak di-import di kode project** (terpasang/pinned saja) |
| tabulate | 0.9.0 (`==`) | tabel teks | **Tidak di-import di kode project** (terpasang/pinned saja) |
| jsonschema | 4.26.0 (**tidak ada di requirements.txt**; terpasang transitif) | validasi event | Ya (`streaming/event_contract.py`) |
| tornado | 6.6.1 (transitif dari streamlit) | websocket | Ya (script screenshot saja) |
| apache-airflow (+ providers-postgres 6.0.0, Flask-AppBuilder 4.5.2, gunicorn 23.0.0) | 2.10.5 | orkestrasi | Ya (DAG, `.venv-airflow`) |
| confluent-kafka | — (dikomentari di requirements, **tidak terpasang**) | streaming | Ya, tetapi hanya mode KAFKA (tidak dieksekusi) |

Tools non-Python yang dipakai: PostgreSQL 16, Prometheus 3.x (`promtool`), Grafana — lihat
[environment_setup.md](environment_setup.md) dan [reliability_and_observability.md](reliability_and_observability.md).

---

## 3. Referensi per library

Setiap entri: **Purpose · Mengapa · Alternatif · Source files · Function/class yang dipakai · Input → Output · Contoh ·
Implementasi nyata**. Contoh kode adalah ILLUSTRATIVE EXAMPLE kecil yang memakai API yang sama dengan project.

### 3.1 pandas

- **Purpose**: struktur data tabular (`DataFrame`) untuk extract, transform, DQ rule, feature engineering, dan tampilan.
- **Mengapa**: dataset medium (~130k baris) muat di memori; integrasi langsung dengan SQLAlchemy (`read_sql`),
  Parquet, scikit-learn, GX, dan Streamlit. Dibatasi `<2.3` karena kompatibilitas GX 1.x.
- **Alternatif**: Polars (lebih cepat, API berbeda), PySpark (untuk data besar terdistribusi), SQL murni di PostgreSQL
  (dipakai untuk mart & UPSERT).
- **Source files**: `msig_de/etl.py`, `quality.py`, `anomaly.py`, `anomaly_model.py`, `risk.py`, `gx_suite.py`,
  `synthetic.py`, `db.py`; `03_Database_Setup/step03_load_source_data.py`; `12_Application/*`; dll.
- **Function/class**: `pd.read_sql`, `DataFrame.to_parquet` / `pd.read_parquet`, `merge`, `groupby().transform`,
  `rolling().median()`, `shift`, `pd.to_datetime`, `pd.date_range`, `reindex`, `pd.Timestamp`.
- **Input → Output**: hasil query SQL / file Parquet / CSV → `DataFrame` → tabel DB (via COPY) atau Parquet.
- **Contoh**:
  ```python
  import pandas as pd
  from sqlalchemy import text
  from msig_de.db import role_session
  with role_session("msig_monitoring_viewer") as conn:
      df = pd.read_sql(text("SELECT batch_date, claim_count FROM monitoring.batch_metrics ORDER BY batch_date"), conn)
  df["ma7"] = df["claim_count"].shift(1).rolling(7, min_periods=7).mean()   # baseline tanpa look-ahead
  ```
  **Penjelasan:** query read-only di bawah role monitoring; `shift(1)` memastikan hari ini tidak ikut baseline-nya
  sendiri (pola yang sama dipakai `anomaly.build_features`). Tidak ada side effect ke DB.
- **Implementasi nyata**: `msig_de/anomaly.py::build_features` (rolling baseline), `msig_de/risk.py::build_features`
  (as-of merge), `msig_de/etl.py::extract` (`read_sql` → `to_parquet`).

### 3.2 numpy

- **Purpose**: operasi numerik vektor (log, quantile, random generator).
- **Mengapa**: dasar pandas/sklearn; generator sintetis butuh RNG ber-seed (`np.random.default_rng`) yang reproducible.
- **Alternatif**: modul `random`/`math` stdlib (lambat untuk vektor).
- **Source files**: `msig_de/synthetic.py`, `anomaly.py`, `anomaly_model.py`, `risk.py`, `simulator.py`, `etl.py`.
- **Function/class**: `np.log`, `np.log1p`, `np.expm1`, `np.quantile`, `np.where`, `np.maximum`, `np.nanmax`, `np.median`.
- **Input → Output**: array/Series → array.
- **Contoh**:
  ```python
  import numpy as np
  scores = np.array([0.01, -0.02, 0.05, 0.03])
  threshold = float(np.quantile(scores, 0.95))
  ```
  **Penjelasan:** cara yang sama dipakai untuk threshold Isolation Forest (kuantil 0.95 skor training).
- **Implementasi nyata**: `msig_de/anomaly_model.py::train` (`np.quantile`), `msig_de/risk.py::categorize` (`np.where`),
  `msig_de/risk.py::build_features` (`np.log1p`).

### 3.3 pyarrow

- **Purpose**: engine Parquet untuk pandas.
- **Mengapa**: landing zone per run disimpan sebagai Parquet (`<runtime>/runs/<run_id>/landing/<tabel>.parquet`) —
  kolumnar, terkompresi, menyimpan tipe.
- **Alternatif**: fastparquet, CSV (kehilangan tipe), Feather.
- **Source files**: tidak di-import langsung; dipakai implisit oleh `DataFrame.to_parquet` di `msig_de/etl.py`,
  `msig_de/pipeline.py`, `msig_de/risk.py`.
- **Function/class**: (implisit) `to_parquet`, `read_parquet`.
- **Input → Output**: DataFrame ↔ file `.parquet`.
- **Contoh**: `df.to_parquet(path, index=False)`.
- **Implementasi nyata**: `msig_de/etl.py::extract` (landing), `msig_de/risk.py::score_run` (`risk_scores.parquet`).

### 3.4 SQLAlchemy

- **Purpose**: membuat engine/koneksi, transaksi, parameter binding, dan introspeksi skema.
- **Mengapa**: satu API untuk LOCAL dan SUPABASE; `text()` dengan bind parameter mencegah SQL injection;
  `hide_parameters=True` mencegah nilai (bisa PII) tampil di pesan error; transaksi + `SET LOCAL ROLE` untuk least privilege.
- **Alternatif**: psycopg2 langsung, psycopg 3, asyncpg, ORM penuh (tidak dipakai — project memakai SQL eksplisit).
- **Source files**: `msig_de/db.py` dan hampir semua modul `msig_de/*`, `03_Database_Setup/*`, `05_AI_Assisted_SQL/*`.
- **Function/class**: `create_engine`, `URL.create`, `text`, `Engine`, `Connection`, `inspect` (Inspector),
  `sqlalchemy.exc.OperationalError` / `DBAPIError` / `ProgrammingError`.
- **Input → Output**: URL koneksi + SQL → `Result` / DataFrame.
- **Contoh**:
  ```python
  from sqlalchemy import text
  from msig_de.db import role_session
  with role_session("msig_monitoring_viewer") as conn:
      n = conn.execute(text("SELECT count(*) FROM monitoring.pipeline_runs WHERE status = :s"), {"s": "SUCCESS"}).scalar()
  ```
  **Penjelasan:** `role_session` membuka transaksi lalu `SET LOCAL ROLE msig_monitoring_viewer`; `:s` adalah bind
  parameter (bukan string concatenation). Role berlaku sampai transaksi selesai.
- **Implementasi nyata**: `msig_de/db.py::get_engine` (statement_timeout, `pool_pre_ping`, `hide_parameters`),
  `msig_de/db.py::role_session`, `msig_de/runtime.py::_is_transient` (klasifikasi exception),
  `05_AI_Assisted_SQL/step06_extract_metadata.py` (`inspect(conn).get_table_names`).

### 3.5 psycopg2-binary

- **Purpose**: driver DBAPI PostgreSQL di bawah SQLAlchemy (`postgresql+psycopg2`).
- **Mengapa**: mendukung `COPY ... FROM STDIN` (bulk load jauh lebih cepat dari INSERT) dan eksekusi script multi-statement.
- **Alternatif**: psycopg 3 (`postgresql+psycopg`), asyncpg, pg8000.
- **Source files**: `msig_de/db.py`; `05_AI_Assisted_SQL/step06b_validate_sql_pairs.py`, `step06d_run_dialect_examples.py`
  (`get_engine().raw_connection()`).
- **Function/class**: cursor `copy_expert`, `execute` multi-statement.
- **Input → Output**: CSV buffer → baris tabel.
- **Contoh**: `cur.copy_expert("COPY staging.quarantine (...) FROM STDIN WITH (FORMAT csv, NULL '\\N')", buf)`.
- **Implementasi nyata**: `msig_de/db.py::copy_dataframe` (COPY), `msig_de/db.py::run_sql_file` (script SQL utuh).

### 3.6 python-dotenv

- **Purpose**: memuat `.env` ke environment proses.
- **Mengapa**: secret lokal tidak masuk git; `override=False` membuat env shell tetap menang.
- **Alternatif**: export manual di shell, direnv, Secret Manager/Vault (produksi).
- **Source files**: `msig_de/config.py`, `17_Praktikum/00_Persiapan/cek_lingkungan.py`.
- **Function/class**: `load_dotenv` (config.py), `dotenv_values` (cek_lingkungan: memeriksa key kosong tanpa memuat ke environment).
- **Input → Output**: file `.env` → `os.environ`.
- **Contoh**: `load_dotenv(PROJECT_ROOT / ".env", override=False)`.
- **Implementasi nyata**: `msig_de/config.py` (level modul). Lihat [configuration_reference.md](configuration_reference.md).

### 3.7 PyYAML

- **Purpose**: parse YAML.
- **Mengapa**: `config.yaml` dan `pairs.yaml` mudah dibaca/direview manusia; `safe_load` tidak mengeksekusi tag Python.
- **Alternatif**: TOML (`tomllib` stdlib), JSON, ruamel.yaml.
- **Source files**: `msig_de/config.py`, `05_AI_Assisted_SQL/step06b_validate_sql_pairs.py`,
  `12_Application/learning/sqlcheck.py`, `17_Praktikum/cek.py`, `14_Testing/tests/test_docker_compose_static.py`.
- **Function/class**: `yaml.safe_load`.
- **Input → Output**: teks YAML → dict/list.
- **Contoh**: `CFG = yaml.safe_load(open("00_Project_Configuration/config.yaml"))`.
- **Implementasi nyata**: `msig_de/config.py::load_config`; `17_Praktikum/cek.py` (membaca `m4_alert_rule.yml` peserta).

### 3.8 pydantic

- **Purpose**: validasi skema data dengan type hint.
- **Mengapa**: output LLM tidak bisa dipercaya; harus divalidasi struktur, panjang, dan enum sebelum disimpan/dipakai.
- **Alternatif**: `jsonschema`, dataclasses + validasi manual, marshmallow.
- **Source files**: `msig_de/llm.py`, `17_Praktikum/M5_AI_Pipeline_Workflow/latihan/m5_validasi_llm.py`.
- **Function/class**: `BaseModel`, `Field(min_length, max_length)`, `field_validator`, `model_validate`,
  `ValidationError`, `model_dump`.
- **Input → Output**: dict hasil parse JSON → objek `DiagnosisModel` atau daftar error.
- **Contoh**:
  ```python
  from pydantic import BaseModel, Field, ValidationError
  class Mini(BaseModel):
      incident_summary: str = Field(min_length=10, max_length=1500)
  try:
      Mini.model_validate({"incident_summary": "short"})
  except ValidationError as exc:
      print(exc.errors()[0]["type"])   # string_too_short
  ```
  **Penjelasan:** sama dengan pola `validate_output`: output yang tidak lolos skema → `INVALID`, memicu retry/fallback.
- **Implementasi nyata**: `msig_de/llm.py::DiagnosisModel`, `RootCause`, `msig_de/llm.py::validate_output`.

### 3.9 scikit-learn

- **Purpose**: model ML dan metrik.
- **Mengapa**: standar industri untuk model tabular klasik; `Pipeline` + `ColumnTransformer` membuat preprocessing ikut
  ter-fit hanya di data training dan ikut tersimpan di artefak.
- **Alternatif**: XGBoost/LightGBM (risk), PyOD (anomaly), statsmodels (LR dengan inferensi statistik).
- **Source files**: `msig_de/anomaly_model.py`, `msig_de/risk.py`.
- **Function/class**: `IsolationForest` (`fit`, `decision_function`), `LogisticRegression`, `RandomForestClassifier`,
  `Pipeline`, `ColumnTransformer`, `StandardScaler`, `OneHotEncoder(handle_unknown="ignore")`, metrik
  `roc_auc_score`, `average_precision_score`, `brier_score_loss`, `precision_score`, `recall_score`, `f1_score`,
  `confusion_matrix`.
- **Input → Output**: DataFrame fitur → model ter-fit; fitur baru → skor (`decision_function`) / probabilitas (`predict_proba`).
- **Contoh**:
  ```python
  from sklearn.ensemble import IsolationForest
  m = IsolationForest(n_estimators=300, random_state=42).fit(X_train)
  score = -m.decision_function(X_new)   # makin tinggi makin anomali (bukan probabilitas)
  ```
- **Implementasi nyata**: `msig_de/anomaly_model.py::train` dan `_if_score`; `msig_de/risk.py::_pipe`, `train`,
  `_metrics`, `score_run`.

### 3.10 scipy

- **Purpose**: fungsi statistik; dependency scikit-learn dan ydata-profiling.
- **Mengapa**: dibatasi `<1.15` untuk kompatibilitas chi-square ydata-profiling mode full.
- **Alternatif**: — (dependency wajib).
- **Source files**: tidak di-import langsung oleh kode project.
- **Implementasi nyata**: tidak ada pemanggilan langsung (STATIC VERIFIED).

### 3.11 joblib

- **Purpose**: serialisasi objek Python/sklearn ke file.
- **Mengapa**: format standar sklearn; project menambahkan verifikasi SHA-256 artefak di registry sebelum load.
- **Alternatif**: pickle (sama risikonya), skops (lebih aman), ONNX (portabel).
- **Source files**: `msig_de/model_registry.py`.
- **Function/class**: `joblib.dump`, `joblib.load`.
- **Input → Output**: objek model ↔ file artefak di `08_AI_Integration/models/`.
- **Contoh**: `joblib.dump({"model": m, "threshold": t, "features": f}, artifact_path)`.
- **Implementasi nyata**: `msig_de/model_registry.py::save_and_register` (dump + `sha256_file`), `load_active` (load).
  **Peringatan**: memuat file joblib dari sumber tak tepercaya = eksekusi kode; karena itu hash diverifikasi.

### 3.12 ydata-profiling

- **Purpose**: laporan profiling HTML (distribusi, missing, korelasi, alert).
- **Mengapa**: eksplorasi DQ cepat untuk manusia (M3). Bukan bagian task pipeline harian (task `profile` memakai pandas ringan).
- **Alternatif**: Sweetviz, D-Tale, profil pandas manual (`describe`).
- **Source files**: `06_Data_Quality_Anomaly_Detection/step08_profile_data.py`.
- **Function/class**: `ProfileReport(df, title=..., minimal=...)`, `to_file`.
- **Input → Output**: sampel `staging.stg_*` (default 20000 baris) → `outputs/profiling/<table>_<mode>.html` +
  `profile_summary_<mode>.json`.
- **Contoh** (repo root, `.venv`): `.venv/bin/python 06_Data_Quality_Anomaly_Detection/step08_profile_data.py --mode minimal`
  (atau `make profile`). Hanya membaca DB, menulis file HTML.
- **Implementasi nyata**: `step08_profile_data.py::main`. Butuh `setuptools<81` (`pkg_resources`).

### 3.13 great_expectations (GX Core 1.x)

- **Purpose**: expectation suite deklaratif untuk validasi batch.
- **Mengapa**: standar industri untuk "data unit test"; hasil dapat dibandingkan dengan custom rule (rule_engine `GX` vs
  `CUSTOM` di `monitoring.dq_results`). Dipakai dengan **ephemeral context** (tidak ada folder GX persisten).
- **Alternatif**: Soda Core, dbt tests, Pandera, custom rule (`msig_de/quality.py`).
- **Source files**: `msig_de/gx_suite.py`.
- **Function/class**: `gx.get_context(mode="ephemeral")`, `context.data_sources.add_or_update_pandas`,
  `add_dataframe_asset`, `add_batch_definition_whole_dataframe`, `gx.ExpectationSuite`, `batch.validate(suite)`,
  `gx.expectations.ExpectColumnValuesToNotBeNull`, `ExpectColumnValuesToBeUnique`, `ExpectColumnValuesToBeInSet`,
  `ExpectColumnValuesToBeBetween`, `ExpectColumnValuesToMatchRegex`, `ExpectTableColumnsToMatchSet`.
- **Input → Output**: DataFrame `stg_*` satu run → hasil per expectation → `monitoring.dq_results` (rule_engine `GX`).
- **Contoh**:
  ```python
  import great_expectations as gx
  ctx = gx.get_context(mode="ephemeral")
  batch = (ctx.data_sources.add_or_update_pandas("p").add_dataframe_asset(name="a")
           .add_batch_definition_whole_dataframe("b").get_batch(batch_parameters={"dataframe": df}))
  suite = ctx.suites.add(gx.ExpectationSuite(name="s"))
  suite.add_expectation(gx.expectations.ExpectColumnValuesToNotBeNull(column="claim_id"))
  print(batch.validate(suite).success)
  ```
- **Implementasi nyata**: `msig_de/gx_suite.py::_suites`, `validate_frame`, `run_gx` (task `great_expectations`).
  Severity diambil dari `meta` expectation (CRITICAL/WARNING) dan dibaca `quality.decide_gate`.

### 3.14 prometheus-client

- **Purpose**: mengekspos metric format Prometheus di HTTP `/metrics`.
- **Mengapa**: pola **custom collector**: setiap scrape menjalankan query ke `monitoring.*`, jadi metric selalu sesuai DB
  tanpa state di proses exporter.
- **Alternatif**: Pushgateway (push), OpenTelemetry SDK, StatsD.
- **Source files**: `msig_de/exporter.py`, `13_Infrastructure/docker/exporter_entrypoint.py`.
- **Function/class**: `start_http_server(port, addr="127.0.0.1")`, `REGISTRY.register`, `GaugeMetricFamily`,
  `CounterMetricFamily`.
- **Input → Output**: tabel `monitoring.*` / `governance.human_review` → teks metric `msig_*` di `:9108/metrics`.
- **Contoh** (read-only): `curl -s http://127.0.0.1:9108/metrics | grep msig_pipeline_last_run_success`.
- **Implementasi nyata**: `msig_de/exporter.py::PipelineCollector.collect` / `_collect`, `exporter.py::main`.

### 3.15 anthropic

- **Purpose**: SDK resmi Claude API.
- **Mengapa**: provider alternatif untuk use case DIAGNOSE (`LLM_PROVIDER=anthropic`). Retry SDK dimatikan
  (`max_retries=0`) karena retry diatur `llm.diagnose`.
- **Alternatif**: OpenRouter via `requests` (default yang dieksekusi), SDK provider lain.
- **Source files**: `msig_de/llm.py` (import di dalam function, jadi tidak wajib saat `OFFLINE_MOCK`).
- **Function/class**: `anthropic.Anthropic(timeout=..., max_retries=0)`, `client.beta.messages.create(...)`.
- **Input → Output**: system prompt + evidence tersanitasi → teks JSON diagnosis + usage token.
- **Implementasi nyata**: `msig_de/llm.py::_call_anthropic`. Kredensial `ANTHROPIC_API_KEY` dibaca SDK dari env.
  Status: NOT TESTED di mesin build (tanpa key); jalur OpenRouter yang dieksekusi.

### 3.16 requests

- **Purpose**: HTTP client.
- **Mengapa**: sederhana untuk REST OpenRouter, Airflow REST API, Prometheus/Grafana API, dan health check.
- **Alternatif**: httpx, urllib (stdlib; dipakai di sebagian Streamlit `viz.py`).
- **Source files**: `msig_de/llm.py`, `07_Pipeline_Reliability/step15_collect_pipeline_metrics.py`,
  `09_Airflow_Orchestration/af_api.py`, `12_Application/views/11_health.py`, `13_Infrastructure/capture_tool_screenshots.py`.
- **Function/class**: `requests.post`, `requests.get`, `requests.Session` (auth).
- **Contoh**: `requests.get("http://127.0.0.1:9090/api/v1/targets", timeout=10).json()`.
- **Implementasi nyata**: `msig_de/llm.py::_call_openrouter` (POST chat completions, `timeout=llm.timeout_seconds`),
  `step15_collect_pipeline_metrics.py` (PromQL, targets, rules).

### 3.17 streamlit

- **Purpose**: dashboard pembelajaran web (`make app`, `http://127.0.0.1:8501`).
- **Mengapa**: UI Python murni tanpa frontend terpisah; `st.navigation`/`st.Page` untuk multi-page per section A–H.
- **Alternatif**: Dash, Gradio, Flask + template, Grafana (untuk metric saja).
- **Source files**: `12_Application/app.py`, `app_common.py`, `learning/*.py`, `views/*.py` (27 file).
- **Function/class**: `st.set_page_config`, `st.navigation`, `st.Page`, `st.cache_data(ttl=15)`, `st.session_state`,
  `st.form`, `st.button`, `st.checkbox`, `st.json`, `st.dataframe`, `st.get_option("server.address")`.
- **Input → Output**: query read-only + file evidence → halaman web.
- **Implementasi nyata**: `12_Application/app.py` (navigasi), `12_Application/learning/auth.py::sidebar_mode_selector`
  (Trainer/Participant Mode, server-side), `app_common.py::confirm_button` (guard aksi tulis). Telemetry dimatikan via
  `.streamlit/config.toml` (repo root).

### 3.18 matplotlib

- **Purpose**: plot statis.
- **Mengapa**: plot evaluasi anomaly (backend `Agg`, tanpa GUI).
- **Alternatif**: plotly, seaborn.
- **Source files**: `msig_de/anomaly_model.py` (import di dalam function).
- **Function/class**: `matplotlib.use("Agg")`, `plt.subplots`, `fig.savefig`.
- **Output**: `06_Data_Quality_Anomaly_Detection/outputs/anomaly/anomaly_detection_plot.png`.
- **Implementasi nyata**: `msig_de/anomaly_model.py::_plot` (dipanggil `train`).

### 3.19 pytest

- **Purpose**: test runner.
- **Mengapa**: fixture, marker `integration` untuk memisahkan test yang menulis DB.
- **Alternatif**: unittest (stdlib).
- **Source files**: `14_Testing/tests/*.py`.
- **Contoh (aman, repo root, `.venv`)**: `.venv/bin/python -m pytest 14_Testing/tests -m "not integration" -q`.
- **Implementasi nyata**: `14_Testing/tests/conftest.py`, `test_unit_ai.py`, `test_airflow_dags.py`. Lihat [script_catalog.md](script_catalog.md).

### 3.20 setuptools, sqlparse, tabulate

- **setuptools `<81`**: tidak di-import; dipin karena ydata-profiling 4.16 masih `import pkg_resources` (dihapus di 81).
- **sqlparse 0.5.3, tabulate 0.9.0**: dipin di `requirements.txt` dan terpasang, tetapi **tidak ada `import` di kode
  project** (scan 2026-12-13). Perlakukan sebagai tooling opsional untuk eksperimen M2; kandidat untuk dibersihkan.

### 3.21 jsonschema (transitif)

- **Purpose**: validasi JSON Schema Draft 2020-12 untuk envelope event streaming.
- **Mengapa**: kontrak event eksplisit pada demo streaming LOCAL_LOG.
- **Alternatif**: pydantic, fastjsonschema.
- **Source files**: `04_Data_Engineering_Fundamentals/streaming/event_contract.py`.
- **Function/class**: `Draft202012Validator(ENVELOPE_SCHEMA)` → `validate_event`.
- **Catatan**: **tidak tercantum** di `requirements.txt`; terpasang sebagai dependency Great Expectations (docstring
  modul menyatakannya). Bila GX dihapus, demo streaming akan gagal import.

### 3.22 tornado (transitif)

- Dipakai hanya oleh script screenshot (`12_Application/capture_screenshots.py`, `13_Infrastructure/capture_tool_screenshots.py`,
  `tornado.websocket.websocket_connect`). Terpasang sebagai dependency streamlit. Bukan bagian pipeline.

### 3.23 apache-airflow 2.10.5 (+ apache-airflow-providers-postgres 6.0.0)

- **Purpose**: orkestrasi DAG terjadwal dengan retry, branching, UI.
- **Mengapa**: standar industri; dipasang di `.venv-airflow` terpisah dengan constraints resmi.
- **Alternatif**: Dagster, Prefect, cron + runner Python (`msig_de.pipeline run`, dipakai juga).
- **Source files**: `09_Airflow_Orchestration/dags/dag_01_basic_etl.py` … `dag_05_model_training.py`, `msig_common.py`,
  `17_Praktikum/M5_AI_Pipeline_Workflow/latihan/dags/m5_dag_latihan.py`.
- **Function/class**: `DAG`, `BashOperator`, `BranchPythonOperator`, `ShortCircuitOperator`, `TriggerRule`,
  `PostgresHook(postgres_conn_id="msig_monitoring_db").get_first`.
- **Input → Output**: definisi DAG → task run yang memanggil `.venv/bin/python -m msig_de.pipeline task <task_id> --run-id <id>`.
- **Implementasi nyata**: `msig_common.py::gate_decision` (PostgresHook membaca `monitoring.pipeline_runs.gate_decision`
  untuk branch), `DEFAULT_ARGS`, `NO_RETRY_TASKS`. Flask-AppBuilder hanya di `airflow_home/webserver_config.py`
  (`AUTH_DB`). Lihat [airflow_orchestration.md](airflow_orchestration.md).

### 3.24 confluent-kafka (opsional, tidak terpasang)

- **Purpose**: client Kafka untuk mode KAFKA demo streaming/CDC Debezium.
- **Status**: baris di `requirements.txt` dikomentari; tidak terpasang; mode KAFKA NOT TESTED. Demo yang dieksekusi
  memakai LOCAL_LOG (tanpa dependency tambahan).
- **Source files**: `04_Data_Engineering_Fundamentals/streaming/kafka_client.py`, `streaming/cdc/debezium_consumer.py`
  (env `KAFKA_BOOTSTRAP`, default `localhost:29092`).

---

## 4. Stdlib yang penting secara desain (bukan dependency)

| Modul | Dipakai di | Untuk |
|---|---|---|
| `hmac`, `hashlib` | `msig_de/security.py::pseudonymize`; `12_Application/learning/auth.py::verify_password`; `model_registry.sha256_file` | HMAC-SHA256 pseudonim, PBKDF2 password trainer, hash artefak |
| `signal` | `msig_de/runtime.py::time_limit` | Task timeout (SIGALRM) |
| `logging`, `json` | `msig_de/logging_utils.py` | Log terstruktur JSON per run |
| `importlib.util` | `msig_de/quality.py::load_extra_rules` | Memuat rule tambahan dari `MSIG_EXTRA_RULES` |
| `argparse` | semua step script | CLI |

## 5. Validasi dan troubleshooting dependency

| Gejala | Root cause | Diagnosis | Perbaikan |
|---|---|---|---|
| `ModuleNotFoundError: pkg_resources` saat step08 | setuptools ≥ 81 | `.venv/bin/python -m pip show setuptools` | `pip install "setuptools<81"` di `.venv` |
| `ModuleNotFoundError: anthropic` saat REAL_API | belum `make setup` ulang | `pip show anthropic` | `make setup` |
| `ModuleNotFoundError: confluent_kafka` | mode KAFKA opsional | — | gunakan LOCAL_LOG, atau install manual `confluent-kafka==2.6.1` |
| Import error GX setelah upgrade pandas | GX 1.x butuh pandas `<2.3` | `pip show pandas great_expectations` | kembali ke versi `requirements.lock.txt` |
| DAG import error di Airflow | menjalankan DAG dengan `.venv` (bukan `.venv-airflow`) | `bash 09_Airflow_Orchestration/airflow.sh` memakai `.venv-airflow` | jalankan lewat `airflow.sh` |

Referensi silang: [configuration_reference.md](configuration_reference.md), [script_catalog.md](script_catalog.md),
[MASTER STEP SETUP-01](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#step-setup-01--python-environment--env).
