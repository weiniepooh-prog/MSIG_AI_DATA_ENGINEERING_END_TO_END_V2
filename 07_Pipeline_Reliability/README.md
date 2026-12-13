# 07 — Pipeline Reliability: Monitoring, Alerting & Incident Prevention (Modul M4)

## Tujuan
Membuktikan bahwa pipeline **bisa diamati (observable)** dengan tools nyata: setiap run/task menghasilkan metrik, Prometheus mengumpulkan (scrape) dan mengevaluasi aturan alert, Grafana menampilkan 5 dashboard. Folder ini berisi script verifikasi yang mengecek seluruh stack observability benar-benar hidup dan memberi data.

## Prasyarat
- Folder sebelumnya sudah dijalankan: database & schema (`03_Database_Setup`), minimal satu full load (`04_Data_Engineering_Fundamentals/step04_full_load.py`). Agar alert benar-benar *firing*, perlu ada run gagal/blocked (mis. skenario B/D di `11_End_To_End_Workshop`).
- PostgreSQL lokal hidup (`pg_isready`).
- Prometheus & Grafana terpasang **native** via Homebrew (tanpa Docker):
  ```bash
  brew install prometheus grafana
  ```
  (Linux/WSL2: paket resmi / tarball — lihat [../16_Technical_Documentation/environment_setup.md](../16_Technical_Documentation/environment_setup.md).)
- `.env` berisi `GRAFANA_PG_USER`, `GRAFANA_PG_PASSWORD` (login read-only untuk datasource PostgreSQL Grafana) dan `GRAFANA_ADMIN_PASSWORD` (generate lokal, jangan di-commit).
- Port bebas: exporter **9108**, Prometheus **9090**, Grafana **3000**.

## Isi folder
| Komponen | Lokasi | Fungsi |
|---|---|---|
| Verifikasi stack live | `step15_collect_pipeline_metrics.py` (folder ini) | cek exporter, target Prometheus, rules, alert, datasource & dashboard Grafana → simpan evidence |
| Instrumentasi task, retry/backoff, timeout, alerts DB | `msig_de/runtime.py` | mencatat setiap task ke `monitoring.task_runs`, retry error transient dengan exponential backoff + jitter, timeout per task |
| Exporter persisten `:9108` | `msig_de/exporter.py` | membaca tabel `monitoring.*` dan menyajikannya sebagai metrik Prometheus di `http://127.0.0.1:9108/metrics` |
| Prometheus config + 4 recording + 10 alert rules | `13_Infrastructure/prometheus/` | `prometheus.yml`, `recording_rules.yml`, `alert_rules.yml` |
| 5 Grafana dashboards (as-code) + provisioning | `13_Infrastructure/grafana/` | JSON dashboard dibangkitkan oleh `build_dashboards.py`, datasource dipasang otomatis |
| Start/stop stack | `13_Infrastructure/native/observability.sh` | menjalankan exporter + Prometheus + Grafana sebagai proses lokal (`start` / `stop` / `status`) |
| Login read-only Grafana | `13_Infrastructure/native/create_readonly_logins.py` | membuat/memperbarui role `msig_grafana_reader` (anggota `msig_monitoring_viewer`, hanya SELECT `monitoring.*`) |

## Cara menjalankan
Dari root project:
```bash
# 1) buat login read-only untuk datasource PostgreSQL Grafana (password dari .env, tidak dicetak)
.venv/bin/python 13_Infrastructure/native/create_readonly_logins.py

# 2) start exporter (9108) + Prometheus (9090) + Grafana (3000)
bash 13_Infrastructure/native/observability.sh start      # atau: make obs-start
bash 13_Infrastructure/native/observability.sh status     # atau: make obs-status

# 3) verifikasi stack & simpan evidence (tunggu ±30 detik setelah start agar scrape pertama selesai)
.venv/bin/python 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py   # atau: make obs-verify

# selesai
bash 13_Infrastructure/native/observability.sh stop       # atau: make obs-stop
```
UI: Prometheus http://127.0.0.1:9090 · Grafana http://127.0.0.1:3000 (user `admin`, password `GRAFANA_ADMIN_PASSWORD`; anonymous viewer juga aktif) · metrik mentah http://127.0.0.1:9108/metrics.
Regenerasi JSON dashboard (opsional): `make dashboards`.

## Output yang diharapkan
Script mencetak ringkasan JSON (jumlah metric family, target UP, rules OK, alert, datasource, panel per dashboard) dan menulis `15_Execution_Evidence/07_reliability/observability_verification.json`. Exit code **0** bila semua target UP dan semua rules sehat, **8** bila tidak.

Evidence yang tersimpan (`15_Execution_Evidence/07_reliability/`), dan artinya:
| Hasil | Artinya |
|---|---|
| **31 metric family** tanpa label high-cardinality | exporter menyajikan 31 jenis metrik (mis. `msig_pipeline_last_run_success`); label-nya terbatas (pipeline, status, detector …) — **tidak** memakai `run_id`/`claim_id` sebagai label |
| **Target UP** (2/2) | Prometheus berhasil scrape exporter (`localhost:9108`) dan dirinya sendiri (`localhost:9090`) |
| **Rules health OK** (14/14) | 4 recording rule + 10 alert rule terbaca & dievaluasi tanpa error |
| **Datasource OK** | 2 datasource Grafana (Prometheus + PostgreSQL `MonitoringDB`) lolos health check |
| **48 panel** di 5 dashboard | semua 40 panel berbasis Prometheus mengembalikan data; 8 panel SQL diverifikasi lewat health datasource + screenshot |
| Alert yang benar-benar **firing** | `PipelineRunFailed`, `QualityGateFailed`, `AbnormalBatchVolume`, `OpenCriticalIncident` (riwayat di `alert_firing_history.json`) |

Screenshot: `15_Execution_Evidence/screenshots/grafana_*.png`, `prometheus_*.png`.
Kegagalan/recovery didemokan di skenario D (`11_End_To_End_Workshop`).

## Istilah penting
| Istilah | Penjelasan |
|---|---|
| **Exporter** | proses kecil yang selalu hidup dan menyajikan metrik di endpoint `/metrics`. Diperlukan karena task pipeline berumur pendek, sedangkan Prometheus *menarik* (pull) metrik secara berkala |
| **Scrape / target** | Prometheus mengambil metrik dari *target* setiap 15 detik; target `UP` = scrape terakhir berhasil |
| **Metric family** | satu nama metrik beserta semua kombinasi label-nya (mis. `msig_pipeline_runs_total{status=...}`) |
| **Label high-cardinality** | label dengan nilai yang sangat banyak/unik (run_id, claim_id, timestamp). Membuat jumlah time series meledak → Prometheus lambat/boros memori. Karena itu dihindari |
| **Recording rule** | query PromQL yang dihitung ulang berkala dan disimpan sebagai metrik baru (mis. `msig:pipeline_runs:success_ratio`) agar dashboard cepat |
| **Alert rule** (inactive → pending → firing) | kondisi PromQL; bila terpenuhi selama durasi `for:` status menjadi **firing** |
| **Datasource / provisioning** | koneksi Grafana ke Prometheus & PostgreSQL; *provisioning* = dipasang otomatis dari file, bukan klik manual |
| **Dashboard as-code** | dashboard disimpan sebagai JSON di repo (bisa di-review & di-versikan) |
| **Retry + exponential backoff + jitter** | error transient dicoba ulang dengan jeda yang makin panjang + acak kecil, agar tidak membanjiri sistem yang sedang bermasalah |
| **Timeout** | batas waktu maksimum task; melewatinya → task gagal (tidak menggantung selamanya) |
| **SLA / freshness** | target waktu selesai & kesegaran data (alert `PipelineDurationSLAViolated`, `FreshnessLag`) |

## Troubleshooting
| Gejala | Penyebab / solusi |
|---|---|
| `prometheus: command not found` / Grafana tidak start | `brew install prometheus grafana`; cek log di `13_Infrastructure/runtime/logs/` |
| Exit code 8, target DOWN | exporter belum hidup atau DB mati → `bash 13_Infrastructure/native/observability.sh status`, `pg_isready` |
| Datasource `MonitoringDB` gagal | jalankan ulang `create_readonly_logins.py`; pastikan `GRAFANA_PG_PASSWORD` di `.env` |
| Panel kosong / tidak ada alert firing | belum ada run (jalankan full/incremental) atau belum ada run gagal (skenario B/D) |
| Port sudah dipakai | hentikan proses lama: `bash 13_Infrastructure/native/observability.sh stop` |

Detail: [../16_Technical_Documentation/reliability_and_observability.md](../16_Technical_Documentation/reliability_and_observability.md), runbook: [../16_Technical_Documentation/runbook_incidents.md](../16_Technical_Documentation/runbook_incidents.md).

## Selanjutnya → `08_AI_Integration`
