# Configuration Reference

Prinsip: **non-secret** di `00_Project_Configuration/config.yaml` (di-commit); **secret** hanya di environment / `.env` (gitignored). `.env` cocok untuk development lokal, **bukan** enterprise vault — produksi memakai Secret Manager / HashiCorp Vault (lihat [governance_and_security.md](governance_and_security.md)).

## config.yaml

| Key | Nilai saat ini | Arti |
|---|---|---|
| `database.schemas` | source, staging, warehouse, monitoring, governance | pemisahan logis |
| `database.benchmark_db_name` | `msig_ai_de_bench` | DB terpisah untuk benchmark 1M+ |
| `database.airflow_meta_db_name` | `airflow_meta` | metadata Airflow, bukan DB bisnis |
| `database.statement_timeout_ms` | 120000 | timeout per statement |
| `dataset.version` / `size` | v1 / medium | default; override `--version/--size` atau env `DATASET_VERSION/DATASET_SIZE` |
| `dataset.history_start/end` | 2025-01-01 / 2026-06-30 | 18 bulan histori (snapshot "as of" history_end) |
| `dataset.versions.*.seed` | v1=42, v2=2025, v3=7 | reproducibility |
| `dataset.sizes` | small 330/20/420; medium 3300/90/4200; large 33000/450/42000 (customers/agents/policies), claims_per_policy 4.0 | ≈13k / ≈130k / ≈1.31M baris |
| `pipeline.watermark_strategy` | composite | `(updated_at, pk)`; alternatif `overlap` (+dedup), override env `WATERMARK_STRATEGY` |
| `pipeline.overlap_minutes` | 10 | |
| `pipeline.safety_lag_seconds` | 5 | upper bound `now() - lag` |
| `pipeline.retry` | 3 attempt, base 1s, max 8s | hanya error transient |
| `pipeline.task_timeout_seconds` | 600 | SIGALRM |
| `pipeline.freshness_sla_hours` / `duration_sla_seconds` | 26 / 300 | alert |
| `data_quality.block_on` | [CRITICAL] | gate FAIL |
| `data_quality.allow_warnings` | true | kebijakan eksplisit |
| `data_quality.max_error_rate_before_critical` | 0.05 | eskalasi ERROR→CRITICAL (jika ≥5 baris gagal) |
| `data_quality.quarantine_on` | [ERROR, CRITICAL] | |
| `anomaly.rolling_window_days` | 28 | baseline |
| `anomaly.zscore_threshold` / `iqr_multiplier` | 3.0 / 1.5 | |
| `anomaly.isolation_forest` | 300 trees, random_state 42, threshold_quantile 0.95 | |
| `anomaly.train_test_split_date` | 2026-03-01 | split kronologis |
| `risk_model.label_cutoff_date` | 2026-04-30 | label yang sudah diketahui saja |
| `risk_model.thresholds` | low 0.15, high 0.30 | LOW < 0.15 ≤ MEDIUM < 0.30 ≤ HIGH |
| `llm.timeout_seconds` / `max_retries` / `max_input_chars` / `temperature` | 90 / 2 / 12000 / 0 | |
| `governance.rare_value_suppression_threshold` | 10 | k-suppression kategori langka |
| `observability.*_port` | 9108 / 9090 / 3000 | |

## Variabel environment (`.env.example`)

| Variable | Secret? | Fungsi |
|---|---|---|
| `DB_TARGET` | tidak | `LOCAL` atau `SUPABASE` |
| `LOCAL_DB_HOST/PORT/NAME/USER` | tidak | koneksi lokal (`LOCAL_DB_NAME=msig_ai_de_v2` dipakai skenario G) |
| `LOCAL_DB_PASSWORD` | **ya** | |
| `SUPABASE_URL` | tidak | informasi; tidak dipakai pipeline |
| `SUPABASE_PUBLISHABLE_KEY` | ya (rendah) | REST key — **bukan** kredensial Postgres |
| `SUPABASE_DB_URL` | **ya** | Session pooler URI (berisi password DB) |
| `PSEUDONYM_SALT` | **ya** | kunci HMAC pseudonymization |
| `LLM_MODE` | tidak | `OFFLINE_MOCK` / `REAL_API` |
| `LLM_PROVIDER` / `LLM_MODEL` | tidak | `openrouter` + `qwen/qwen3.8-flash` (dijalankan) atau `anthropic` + `claude-opus-5-5` |
| `OPENROUTER_API_KEY`, `ANTHROPIC_API_KEY` | **ya** | |
| `EXPORTER_PORT`, `PROMETHEUS_URL`, `GRAFANA_URL` | tidak | |
| `GRAFANA_PG_USER` | tidak | `msig_grafana_reader` |
| `GRAFANA_PG_PASSWORD`, `GRAFANA_ADMIN_PASSWORD`, `AIRFLOW_ADMIN_PASSWORD` | **ya** | generate lokal |

Airflow Connection `msig_monitoring_db` didefinisikan sebagai env var `AIRFLOW_CONN_MSIG_MONITORING_DB` di `09_Airflow_Orchestration/airflow.sh` (dibangun dari `.env`, tidak pernah ditulis di kode DAG).
