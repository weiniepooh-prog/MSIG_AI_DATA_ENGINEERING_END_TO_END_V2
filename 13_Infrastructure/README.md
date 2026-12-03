# 13_Infrastructure

| Folder | Isi | Status |
|---|---|---|
| `native/` | `observability.sh` (exporter + Prometheus + Grafana, start/stop/status), `create_readonly_logins.py` | **dijalankan** |
| `prometheus/` | `prometheus.yml`, `recording_rules.yml`, `alert_rules.yml` (valid `promtool`) | dijalankan |
| `grafana/` | `build_dashboards.py`, `dashboards/*.json` (5), `provisioning/` (datasource Prometheus + MonitoringDB, folder dashboard) | dijalankan |
| `docker/` | `docker-compose.yml` (profiles core/airflow/observability/app/streaming/cdc), Dockerfiles, override Prometheus — [docker/README.md](docker/README.md) | SYNTAX_CHECKED_ONLY (Docker tidak terpasang) |
| `runtime/` | gitignored: logs JSONL, run folders (landing Parquet, gate/incident JSON), data Prometheus/Grafana, pids, notifications | — |

```bash
bash 13_Infrastructure/native/observability.sh start    # Prometheus :9090, Grafana :3000, exporter :9108
bash 13_Infrastructure/native/observability.sh status
bash 13_Infrastructure/native/observability.sh stop
```
Grafana lokal: anonymous Viewer hanya di 127.0.0.1; admin password dari `.env`. Topologi: [../01_Architecture/deployment_topology.md](../01_Architecture/deployment_topology.md).
