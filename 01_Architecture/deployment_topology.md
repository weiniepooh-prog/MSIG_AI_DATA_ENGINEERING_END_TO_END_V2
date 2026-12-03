# Deployment Topology

## Yang benar-benar dijalankan (native mode, macOS arm64)

| Komponen | Versi | Endpoint | Start/stop |
|---|---|---|---|
| PostgreSQL (Homebrew service) | 16.14 | localhost:5432; DB `msig_ai_de` (V1), `msig_ai_de_v2` (V2 capstone), `msig_ai_de_bench` (1.3M rows benchmark), `airflow_meta` (Airflow metadata, terpisah) | `brew services` (sudah berjalan) |
| Python pipeline venv | Python 3.11.15, `.venv` | — | `pip install -r requirements.txt && pip install -e .` |
| Apache Airflow | 2.10.5, LocalExecutor, `.venv-airflow` | http://127.0.0.1:8080 | `bash 09_Airflow_Orchestration/airflow.sh init|start|stop|status` |
| Prometheus | 3.16.0 (Homebrew) | http://127.0.0.1:9090 | `bash 13_Infrastructure/native/observability.sh start|stop|status` |
| Grafana | 13.3.2 (Homebrew) | http://127.0.0.1:3000 (anonymous Viewer, localhost saja) | idem |
| Pipeline exporter | `python -m msig_de.exporter` | http://127.0.0.1:9108/metrics | idem |
| Streamlit app | 1.49.1 | http://127.0.0.1:8501 | `.venv/bin/streamlit run 12_Application/app.py --server.port 8501 --server.address 127.0.0.1` |
| LLM | OpenRouter `qwen/qwen3.8-flash` (REAL_API) | https://openrouter.ai | `.env` `LLM_MODE/LLM_PROVIDER/LLM_MODEL` |

```mermaid
flowchart TB
  subgraph Host["Laptop trainer (native)"]
    PG[(PostgreSQL 16)]
    AF[Airflow scheduler + webserver] --> PY[.venv pipeline tasks] --> PG
    EXP[Exporter :9108] --> PG
    PR[Prometheus :9090] --> EXP
    GF[Grafana :3000] --> PR
    GF --> PG
    ST[Streamlit :8501] --> PG
  end
  PY -. sanitized evidence .-> OR[(OpenRouter LLM API)]
```

## Tidak dijalankan

| Target | Status | Catatan |
|---|---|---|
| Docker Compose (`13_Infrastructure/docker/docker-compose.yml`, profiles core/airflow/observability/app/streaming/cdc) | SYNTAX_CHECKED_ONLY / BLOCKED_BY_INFRASTRUCTURE | Docker tidak terpasang; divalidasi statis oleh `14_Testing/tests/test_docker_compose_static.py` |
| Kafka + Debezium CDC | BLOCKED_BY_INFRASTRUCTURE | Demo streaming dijalankan dengan LOCAL_LOG (substitusi lokal, bukan Kafka) — `04_Data_Engineering_Fundamentals/streaming/README.md` |
| Supabase | BLOCKED_BY_CREDENTIALS | Didukung lewat `DB_TARGET=SUPABASE` + `SUPABASE_DB_URL` (Dashboard → Connect → Session pooler URI). Key REST (`sb_publishable_*`, `sb_secret_*`) **bukan** kredensial PostgreSQL. |
| Anthropic Claude API | IMPLEMENTED_NOT_EXECUTED | Provider tersedia (`LLM_PROVIDER=anthropic`, default `claude-opus-5-5`), tidak ada `ANTHROPIC_API_KEY` |
| Cloud Composer | ILLUSTRATIVE_ONLY | Tidak ada resource berbayar yang diprovisikan |

## Adaptasi ke Cloud Composer (managed Airflow, GCP)

| Lokal | Composer / GCP |
|---|---|
| `09_Airflow_Orchestration/dags/` | DAG bucket GCS (`gs://<composer-bucket>/dags`) |
| BashOperator memanggil `.venv` lokal | KubernetesPodOperator / PythonVirtualenvOperator dengan image berisi `msig_de` (dependency isolation tetap) |
| PostgreSQL lokal | Cloud SQL for PostgreSQL atau BigQuery (warehouse/marts; ganti SQL `ON CONFLICT` dengan `MERGE`) |
| `.env`, `AIRFLOW_CONN_*` env var | Secret Manager (Airflow secrets backend `CloudSecretManagerBackend`) |
| Role DB lokal | Service account + IAM least privilege (BigQuery dataset roles, column-level policy tags) |
| Prometheus/Grafana | Cloud Monitoring (custom metrics) + alerting policies; atau Managed Service for Prometheus |
| Landing Parquet di disk | GCS landing bucket |
