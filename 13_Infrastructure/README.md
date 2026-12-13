# 13 — Infrastructure: Observability & Docker Profiles (Modul M4)

> Fokus utama **M4 Pipeline Reliability** (exporter + Prometheus + Grafana). Folder `docker/` juga berisi
> profile Docker Compose untuk modul lain: `core` (M1–M3), `airflow` (M5), `app` (demo), `streaming`/`cdc` (M1 opsional).
> Semua data **SINTETIS**; bukan data/arsitektur produksi MSIG.

## Tujuan

- Menjalankan stack observability **native** (tanpa Docker): exporter metrik pipeline → Prometheus (rules + alerts) → Grafana (5 dashboard).
- Memahami kenapa butuh **exporter persisten**: task pipeline berumur pendek, sedangkan Prometheus *pull* (scrape) metrik.
- Mengenal alternatif **Docker Compose profiles** (hanya divalidasi statis di mesin build).

## Prasyarat

- Setup project selesai (`.venv`, `pip install -e .`, `.env` terisi) — lihat [../16_Technical_Documentation/environment_setup.md](../16_Technical_Documentation/environment_setup.md).
- Database sudah dibuat (`step02_create_database_schema.py`, folder 03) — role `msig_monitoring_viewer` harus sudah ada.
- Pipeline sudah pernah jalan (minimal `step04_full_load.py`) supaya tabel `monitoring.*` berisi data untuk dashboard.
- Binary Prometheus & Grafana dari Homebrew (macOS): `brew install prometheus grafana` (Linux/WSL: paket resmi; set `GRAFANA_HOME` bila lokasi Grafana tidak standar).
- `.env` berisi `GRAFANA_ADMIN_PASSWORD` dan `GRAFANA_PG_PASSWORD` (dibuat lokal, jangan di-commit).
- **Jalankan dulu** `13_Infrastructure/native/create_readonly_logins.py`: membuat/meng-update LOGIN role
  `msig_grafana_reader` (password dari `GRAFANA_PG_PASSWORD`, tidak pernah dicetak) sebagai member `msig_monitoring_viewer`
  → Grafana datasource `MonitoringDB` hanya bisa `SELECT` di `monitoring.*`. (Sudah termasuk di `make db`.)

## Isi folder

| Folder / file | Isi | Status |
|---|---|---|
| `native/` | `observability.sh` (exporter + Prometheus + Grafana, start/stop/status), `create_readonly_logins.py` | **dijalankan** |
| `prometheus/` | `prometheus.yml`, `recording_rules.yml`, `alert_rules.yml` (valid `promtool`), `praktikum_rules.yml` (slot alert rule peserta, praktikum M4) | dijalankan |
| `grafana/` | `build_dashboards.py`, `dashboards/*.json` (5), `provisioning/` (datasource Prometheus + MonitoringDB, folder dashboard) | dijalankan |
| `docker/` | `docker-compose.yml` (profiles core/airflow/observability/app/streaming/cdc), Dockerfiles, override Prometheus — [docker/README.md](docker/README.md) | SYNTAX_CHECKED_ONLY (Docker tidak terpasang) |
| `capture_tool_screenshots.py` | screenshot Grafana/Prometheus/Airflow via headless Chrome → `15_Execution_Evidence/screenshots/` | dijalankan (butuh service hidup) |
| `runtime/` | gitignored: logs JSONL, run folders (landing Parquet, gate/incident JSON), data Prometheus/Grafana, pids, notifications, backups | — |

## Cara menjalankan

Semua perintah dari **root project**.

### Native mode (jalur yang benar-benar dieksekusi)

```bash
.venv/bin/python 13_Infrastructure/native/create_readonly_logins.py   # sekali, setelah step02
.venv/bin/python 13_Infrastructure/grafana/build_dashboards.py        # regenerate dashboards JSON (opsional)
bash 13_Infrastructure/native/observability.sh start    # Prometheus :9090, Grafana :3000, exporter :9108
bash 13_Infrastructure/native/observability.sh status
.venv/bin/python 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py   # verifikasi + evidence
bash 13_Infrastructure/native/observability.sh stop
```

Padanan Makefile: `make obs-start`, `make obs-status`, `make obs-verify`, `make obs-stop`, `make dashboards`.

Grafana lokal: anonymous Viewer hanya di 127.0.0.1; admin password dari `.env`. Topologi: [../01_Architecture/deployment_topology.md](../01_Architecture/deployment_topology.md).

Reload Prometheus setelah mengubah rule (mis. `praktikum_rules.yml`):

```bash
curl -X POST http://127.0.0.1:9090/-/reload
```

### Docker Compose profiles (opsional; hanya divalidasi statis)

```bash
docker compose --env-file .env -f 13_Infrastructure/docker/docker-compose.yml --profile core up -d
docker compose --env-file .env -f 13_Infrastructure/docker/docker-compose.yml --profile core --profile observability up -d
docker compose --env-file .env -f 13_Infrastructure/docker/docker-compose.yml --profile airflow up -d
docker compose --env-file .env -f 13_Infrastructure/docker/docker-compose.yml --profile app up -d
docker compose --env-file .env -f 13_Infrastructure/docker/docker-compose.yml --profile streaming up -d
docker compose --env-file .env -f 13_Infrastructure/docker/docker-compose.yml --profile cdc up -d
```

| Profile | Services | Modul |
|---|---|---|
| `core` | `postgres`, `bootstrap` (generate → schema → load → full load) | M1–M3 |
| `airflow` | `airflow-db` (metadata DB terpisah), `airflow-init`, `airflow-webserver` (:8080), `airflow-scheduler` | M5 |
| `observability` | `exporter` (:9108), `prometheus` (:9090), `grafana` (:3000) | M4 |
| `app` | `streamlit` (:8501) | demo |
| `streaming` | `kafka` (KRaft), `kafka-ui` (:8085) | M1 opsional |
| `cdc` | `postgres-cdc` (:5433, `wal_level=logical`), `kafka`, `debezium-connect` (:8083) | M1 opsional |

**Kafka dari host**: broker mempublish listener `HOST` hanya di **`localhost:29092`** (port `9092` adalah listener
internal `kafka:9092`, hanya terjangkau dari container lain). Script di host memakai default `KAFKA_BOOTSTRAP=localhost:29092`;
service di dalam jaringan docker memakai `kafka:9092`. Detail profile & desain: [docker/README.md](docker/README.md).

## Output yang diharapkan

- `observability.sh status` → `exporter: HTTP 200`, `prometheus: HTTP 200`, `grafana: HTTP 200`.
- http://127.0.0.1:9108/metrics → metrik `msig_*` (label hanya enum terbatas, tanpa ID klaim/customer).
- http://127.0.0.1:9090/targets → 2 target UP (`msig_pipeline_exporter`, `prometheus`); http://127.0.0.1:9090/alerts → 10 alert rule.
- http://127.0.0.1:3000 → folder "MSIG AI Data Engineering (synthetic)" berisi 5 dashboard.
- Evidence: `15_Execution_Evidence/07_reliability/observability_verification.json`, `alert_firing_history.json`, `15_Execution_Evidence/screenshots/`.

### Alur alert: `alert_rules.yml` → Prometheus

1. `msig_de/exporter.py` (proses persisten, port **9108**, role `msig_monitoring_viewer`) membaca `monitoring.*` di PostgreSQL
   dan mengubah state terakhir menjadi metrik Prometheus setiap kali di-scrape.
2. Prometheus men-scrape exporter tiap 15 detik (`prometheus.yml`), lalu setiap `evaluation_interval` (15 detik)
   mengevaluasi `recording_rules.yml` (mis. `msig:batch_duplicate_rate`) dan `alert_rules.yml`
   (mis. `PipelineRunFailed`, `QualityGateFailed`, `FreshnessLag`, `ExporterDatabaseDown`).
3. Alert yang terpenuhi berstatus **pending/firing** dan terlihat di UI `/alerts` dan API `/api/v1/alerts`.
4. **Tidak ada Alertmanager** yang dikonfigurasi → tidak ada notifikasi email/Slack. Channel notifikasi eksternal opsional (di luar scope training).

## Istilah penting

| Istilah | Arti singkat |
|---|---|
| Exporter | Proses yang menyediakan endpoint `/metrics` untuk di-scrape Prometheus |
| Scrape / pull | Prometheus yang aktif mengambil metrik, bukan aplikasi yang mengirim |
| Recording rule | Query PromQL yang hasilnya disimpan sebagai metrik baru (`msig:*`) |
| Alert rule | Kondisi PromQL yang, bila benar, membuat alert pending → firing |
| Alertmanager | Komponen routing notifikasi alert — **tidak dipakai** di project ini |
| Cardinality | Jumlah kombinasi label; label high-cardinality (ID) dilarang |
| Provisioning | Konfigurasi Grafana (datasource, dashboard) dari file, bukan klik manual |
| Docker profile | Kelompok service di compose yang hanya start bila profile dipilih |

## Troubleshooting

| Gejala | Penyebab umum | Solusi |
|---|---|---|
| `grafana: HTTP 000` | binary Grafana tidak ketemu / `GRAFANA_HOME` salah | `brew install grafana`; cek `13_Infrastructure/runtime/logs/grafana.out` |
| Datasource MonitoringDB error auth | `msig_grafana_reader` belum dibuat / password berubah | jalankan ulang `create_readonly_logins.py` lalu restart stack |
| Dashboard kosong | belum ada run pipeline | jalankan `step04_full_load.py` / `step05_incremental_load.py` |
| Alert `ExporterDatabaseDown` | exporter tidak bisa membaca DB | cek PostgreSQL hidup & `runtime/logs/exporter.out` |
| Script Kafka di host tidak konek | memakai `localhost:9092` | gunakan `localhost:29092` (listener HOST) |

Lihat juga [../16_Technical_Documentation/troubleshooting.md](../16_Technical_Documentation/troubleshooting.md).

## Selanjutnya →

[14_Testing](../14_Testing/README.md) — automated test suite untuk seluruh komponen.
