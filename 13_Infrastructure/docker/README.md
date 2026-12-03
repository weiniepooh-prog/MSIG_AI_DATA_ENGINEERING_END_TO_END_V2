# 13_Infrastructure/docker — Docker Compose profiles (opsional)

> **Status di mesin build: `BLOCKED_BY_INFRASTRUCTURE`** — Docker tidak ter-install. File di folder ini
> **hanya divalidasi secara statis** (`14_Testing/tests/test_docker_compose_static.py`: parse YAML, profile,
> image ter-pin, healthcheck, named volume, tidak ada secret inline). Stack yang **benar-benar dijalankan**
> di mesin build adalah **native mode**:
> `bash 13_Infrastructure/native/observability.sh start` (exporter + Prometheus + Grafana) dan
> `bash 09_Airflow_Orchestration/airflow.sh init|start` (Airflow 2.10.5, LocalExecutor, metadata DB terpisah).

Semua data **SINTETIS**; bukan data/arsitektur produksi MSIG.

## Profiles

| Profile | Services | Kegunaan |
|---|---|---|
| `core` | `postgres` (business DB, DDL otomatis dari `03_Database_Setup/sql`), `bootstrap` (generate → load → full load) | **Lightweight core mode** — cukup untuk modul M1–M3 |
| `airflow` | `airflow-db` (metadata DB **terpisah**), `airflow-init`, `airflow-webserver`, `airflow-scheduler` | M5 orchestration |
| `observability` | `exporter`, `prometheus`, `grafana` (provisioning sama dengan native mode) | M4 monitoring |
| `app` | `streamlit` | Demo application |
| `streaming` | `kafka` (KRaft single node), `kafka-ui` | Opsional: Producer → Kafka → Consumer |
| `cdc` | `postgres-cdc` (`wal_level=logical`), `kafka`, `debezium-connect` | Opsional: CDC demo |

## Perintah (dari project root)

```bash
# 1) siapkan variabel tambahan (lihat 13_Infrastructure/docker/.env.docker.example) ke file .env
# 2) start per profile
docker compose --env-file .env -f 13_Infrastructure/docker/docker-compose.yml --profile core up -d
docker compose --env-file .env -f 13_Infrastructure/docker/docker-compose.yml --profile core --profile observability up -d
docker compose --env-file .env -f 13_Infrastructure/docker/docker-compose.yml --profile airflow up -d
docker compose --env-file .env -f 13_Infrastructure/docker/docker-compose.yml --profile streaming up -d
docker compose --env-file .env -f 13_Infrastructure/docker/docker-compose.yml --profile cdc up -d
bash 04_Data_Engineering_Fundamentals/streaming/cdc/register_connector.sh http://localhost:8083
# status / logs / stop
docker compose -f 13_Infrastructure/docker/docker-compose.yml ps
docker compose -f 13_Infrastructure/docker/docker-compose.yml logs -f airflow-scheduler
docker compose -f 13_Infrastructure/docker/docker-compose.yml --profile core --profile observability down      # keep volumes
docker compose -f 13_Infrastructure/docker/docker-compose.yml down -v                                           # hapus volumes
```

UI (semua hanya bind ke `127.0.0.1`): Airflow `:8080`, Grafana `:3000`, Prometheus `:9090`, Streamlit `:8501`,
Kafka UI `:8085`, Kafka Connect `:8083`, exporter `:9108`.

## Catatan desain

- **Secrets**: hanya `${VAR}` dari `.env` (`:?` membuat compose gagal cepat jika belum diisi). `.env` adalah
  local-development convenience, bukan enterprise vault (lihat `10_AI_Governance_Security`).
- **Airflow metadata DB terpisah** (`airflow-db`) — business DB tidak dipakai sebagai metadata DB.
- **Project venv di container**: DAG memanggil `$MSIG_PROJECT_ROOT/.venv/bin/python`. `.venv` host (macOS)
  tidak bisa dipakai di Linux, jadi named volume `msig_venv` di-mount di `/opt/msig/.venv` dan diisi dari image
  (`Dockerfile` / `Dockerfile.airflow`) saat pertama kali dibuat.
- **Prometheus di container** memakai `prometheus/prometheus.docker.yml` (target `exporter:9108`); rule files
  di-mount dari `13_Infrastructure/prometheus/`. **Grafana** memakai provisioning yang sama dengan native mode;
  hanya env var yang berbeda (`PROMETHEUS_URL=http://prometheus:9090`, `GRAFANA_PG_HOST=postgres:5432`).
- **Exporter** native bind ke `127.0.0.1`; di container `exporter_entrypoint.py` memakai collector yang sama tetapi
  bind `0.0.0.0` (port hanya dipublish ke `127.0.0.1` host).
- **CDC**: `wal_level=logical` hanya di container `postgres-cdc` khusus — jangan ubah konfigurasi server
  bersama/produksi. Buat `secrets/cdc.properties` (`user=...`, `password=...`) secara lokal; folder ini di-gitignore.
- Image ter-pin: `postgres:16.6`, `apache/airflow:2.10.5-python3.11`, `prom/prometheus:v3.1.0`,
  `grafana/grafana-oss:11.4.0`, `apache/kafka:3.9.0`, `provectuslabs/kafka-ui:v0.7.2`,
  `quay.io/debezium/connect:2.7.3.Final`, `python:3.11-slim`. Native mode memakai Prometheus 3.16 / Grafana 13.3
  (Homebrew) — dashboard JSON kompatibel (schemaVersion 39).
