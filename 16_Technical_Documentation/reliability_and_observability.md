# Pipeline Reliability & Observability (Modul M4)

Dokumen ini menjelaskan bagaimana pipeline klaim asuransi MSIG (sintetis) dibuat **andal** (logging terstruktur, retry, timeout, SLA, idempotency, reconciliation, watermark, incident management) dan **dapat diamati** (metric, alert, dashboard). Arsitektur observability aktual adalah: tabel monitoring PostgreSQL → exporter Prometheus (`msig_de/exporter.py`, port 9108) → Prometheus (9090, recording + alert rules) → Grafana (3000, lima dashboard). Setiap metric yang diekspor dijelaskan sumber tabel, cara hitung, unit, dan konsumennya (alert/dashboard).

**Audience:** peserta workshop, trainer, dan engineer on-call yang memantau pipeline.

**Prerequisites:** pipeline pernah dijalankan minimal sekali (`make full`, lihat [EXECUTION_LIFECYCLES.md](EXECUTION_LIFECYCLES.md)) sehingga tabel `monitoring.*` berisi data; `.venv` proyek; binary `prometheus` dan `grafana` terpasang (Homebrew di macOS, paket di Linux/WSL); `.env` berisi `GRAFANA_ADMIN_PASSWORD`, `GRAFANA_PG_USER`, `GRAFANA_PG_PASSWORD`.

**Last verified:** 2026-12-13

---

## Daftar Isi

1. [Status verifikasi](#1-status-verifikasi)
2. [Konsep dasar](#2-konsep-dasar)
3. [Proses 1: reliability pipeline (A–L)](#3-proses-1-reliability-pipeline-al)
4. [Proses 2: observability stack (A–L)](#4-proses-2-observability-stack-al)
5. [Katalog metric](#5-katalog-metric)
6. [Recording rules dan alert rules](#6-recording-rules-dan-alert-rules)
7. [Grafana dashboards](#7-grafana-dashboards)
8. [Jadwal vs interval: pipeline, scrape, evaluation, refresh](#8-jadwal-vs-interval-pipeline-scrape-evaluation-refresh)
9. [Incident management](#9-incident-management)
10. [Troubleshooting](#10-troubleshooting)
11. [Keterbatasan yang diketahui](#11-keterbatasan-yang-diketahui)

---

## 1. Status verifikasi

| Item | Status | Bukti |
|---|---|---|
| Exporter melayani 31 metric family `msig_*` | **EXECUTION VERIFIED** (2026-12-13) | `curl -s http://127.0.0.1:9108/metrics \| grep '^# TYPE msig'` → 31 baris |
| Prometheus sehat; target `msig_pipeline_exporter` dan `prometheus` UP, scrape 15s | **EXECUTION VERIFIED** (2026-12-13) | `/-/healthy`, `/api/v1/targets` |
| 4 recording rules + 10 alert rules ter-load, semua `health: ok` | **EXECUTION VERIFIED** (2026-12-13) | `/api/v1/rules`; saat verifikasi `OpenCriticalIncident` berstatus `firing`, alert lain `inactive` |
| Grafana sehat (13.3.2), datasource Prometheus & MonitoringDB OK, 5 dashboard, semua panel Prometheus berisi data | **EXECUTION VERIFIED** (Grafana health 2026-12-13; panel 2026-12-03) | `/api/health`; [`observability_verification.json`](../15_Execution_Evidence/07_reliability/observability_verification.json) |
| Riwayat alert firing (AbnormalBatchVolume, OpenCriticalIncident, PipelineRunFailed, QualityGateFailed) | **EXECUTION VERIFIED** (2026-12-02) | [`alert_firing_history.json`](../15_Execution_Evidence/07_reliability/alert_firing_history.json) |
| Retry transient → SUCCESS; fatal publish → FAILED tanpa perubahan fakta/watermark; safe rerun | **EXECUTION VERIFIED** | [`15_Execution_Evidence/11_scenarios/scenario_D.json`](../15_Execution_Evidence/11_scenarios/scenario_D.json) |
| `step15_collect_pipeline_metrics.py` dijalankan ulang pada audit ini | **NOT TESTED** (sengaja) | Script menimpa file evidence; evidence yang ada dibaca sebagai gantinya |
| Mode Docker (`13_Infrastructure/docker`) | **BLOCKED** | Docker daemon tidak berjalan di mesin build (CLI 29.8.0 terpasang per 2026-12-13, tetapi `docker info` gagal); mode native adalah jalur yang dieksekusi |

---

## 2. Konsep dasar

| Istilah | Definisi sederhana | Implementasi di repository |
|---|---|---|
| **Reliability** | Kemampuan pipeline menghasilkan output benar secara konsisten walau ada gangguan. | Retry transient, quality gate, reconciliation, watermark commit bersyarat. |
| **Observability** | Kemampuan mengetahui kondisi internal sistem dari luar lewat log, metric, dan alert. | JSON log, `monitoring.*`, exporter, Prometheus, Grafana. |
| **Structured log** | Log berformat tetap (di sini JSON satu baris per event) sehingga bisa difilter mesin. | [`msig_de/logging_utils.py`](../msig_de/logging_utils.py) |
| **Sanitization** | Membuang secret dan PII (email, NIK, API key, dsb.) sebelum teks disimpan. | `security.sanitize_text()` |
| **Retry** | Menjalankan ulang langkah yang gagal secara otomatis. | `runtime.run_task()` (hanya error transient) |
| **Transient error** | Error sementara yang mungkin hilang bila dicoba lagi (koneksi putus, timeout). | `TransientError`, `TaskTimeout`, `OperationalError` |
| **Backoff + jitter** | Jeda antar retry yang membesar eksponensial, ditambah faktor acak agar retry tidak serempak. | `min(max_delay, base·2^(i−1)) × (0.5 + random())` |
| **Timeout** | Batas waktu maksimum satu langkah. | `time_limit()` (SIGALRM, 600 s) |
| **SLA** (Service Level Agreement) | Target layanan yang terukur, mis. "run selesai ≤ 300 s", "data tidak lebih basi dari 26 jam". | `pipeline.duration_sla_seconds: 300`, `pipeline.freshness_sla_hours: 26` |
| **Idempotency** | Menjalankan langkah yang sama dua kali menghasilkan state akhir yang sama (tanpa duplikat). | delete-then-insert per `run_id`, UPSERT bersyarat |
| **Reconciliation** | Pencocokan jumlah baris/nominal antara tahap pipeline untuk membuktikan tidak ada data hilang. | `warehouse.reconcile()` → `monitoring.reconciliation` |
| **Watermark** | Penanda posisi data terakhir yang sudah diproses; extract berikutnya mulai setelahnya. | `monitoring.watermarks` (composite `(updated_at, pk)`) |
| **Metric** | Angka yang diukur berulang kali dan disimpan sebagai time-series. | `msig_*` di exporter |
| **Exporter** | Proses yang mengubah state sistem menjadi metric berformat Prometheus di endpoint HTTP `/metrics`. | `python -m msig_de.exporter` |
| **Scrape** | Prometheus mengambil (pull) `/metrics` secara berkala. | `scrape_interval: 15s` |
| **Gauge / Counter** | Gauge = nilai yang bisa naik-turun (durasi, status). Counter = jumlah kumulatif yang (seharusnya) hanya naik; nama berakhiran `_total`. | `GaugeMetricFamily`, `CounterMetricFamily` |
| **Label / cardinality** | Label = dimensi metric (mis. `table="claims"`). Cardinality = jumlah kombinasi label; harus kecil. | Hanya enum terbatas; **tidak pernah** ID klaim/nasabah/polis |
| **Recording rule** | Query PromQL yang hasilnya disimpan sebagai metric baru agar dashboard/alert lebih sederhana. | `recording_rules.yml` |
| **Alert rule** | Kondisi PromQL yang, bila benar, membuat alert `pending`/`firing`. | `alert_rules.yml`, `praktikum_rules.yml` |
| **Dashboard** | Kumpulan panel visual atas query metric/SQL. | Grafana, 5 dashboard provisioned |
| **Incident** | Catatan kejadian gagal yang butuh tindak lanjut manusia. | `monitoring.incidents` → LLM diagnosis → `governance.human_review` |

---

## 3. Proses 1: reliability pipeline (A–L)

### A. Business Context

Data klaim dan premi dipakai untuk laporan keuangan dan keputusan klaim. Kegagalan sementara (koneksi database putus) tidak boleh menggagalkan seluruh batch harian, tetapi kegagalan data (aturan CRITICAL dilanggar) tidak boleh di-retry diam-diam lalu dipublikasikan. Bila run gagal, data tidak boleh hilang atau terduplikasi saat dijalankan ulang, dan tim on-call harus tahu *apa* yang gagal tanpa membaca data sensitif di log.

### B. Technical Objective

1. Setiap task tercatat per attempt di `monitoring.task_runs` dengan error tersanitasi.
2. Error transient di-retry otomatis dengan backoff; error deterministik langsung gagal.
3. Tidak ada task yang berjalan tanpa batas waktu.
4. Rerun run yang gagal aman (idempoten) dan watermark tidak maju sebelum publish + reconciliation sukses.
5. SLA durasi dan freshness terukur dan bisa memicu alert.

### C. Position in End-to-End Flow

| Aspek | Nilai |
|---|---|
| Proses sebelumnya | Setup (Lifecycle B) dan training (Lifecycle C) |
| Proses saat ini | Lapisan yang membungkus **setiap** task Lifecycle D (runner Python maupun Airflow) |
| Proses berikutnya | Observability stack ([§4](#4-proses-2-observability-stack-al)) membaca jejak yang ditulis lapisan ini |
| Mandatory/optional | **Mandatory**: tidak bisa dimatikan; `run_single_task()` selalu memakai `run_task()` |
| Frekuensi | Setiap task di setiap run |

### D. Relevant Files

| File Path | Function/Class | Purpose | Called By |
|---|---|---|---|
| [`msig_de/runtime.py`](../msig_de/runtime.py) | `run_task()`, `time_limit()`, `_is_transient()`, `_task_row()`, `start_run()`, `finish_run()`, `record_metric()`, `raise_alert()`, `TransientError`, `QualityGateBlocked`, `TaskTimeout` | Instrumentasi, retry, timeout, status run, metric, alert | `pipeline.run_single_task()`, task pipeline |
| [`msig_de/logging_utils.py`](../msig_de/logging_utils.py) | `get_logger()`, `log_event()`, `JsonFormatter`, `_sanitize_obj()` | JSON log tersanitasi ke file `.jsonl` + stderr | `runtime`, `pipeline`, `exporter`, script step |
| [`msig_de/security.py`](../msig_de/security.py) | `sanitize_text()` (`redact_secrets` → `redact_pii`) | Membuang secret/PII dari log, error, evidence | `logging_utils`, `runtime`, `incidents`, `llm` |
| [`msig_de/pipeline.py`](../msig_de/pipeline.py) | `run_single_task()`, `NO_RETRY`, `run_pipeline()`, `maybe_inject()`, `t_update_metrics()` | Menentukan max attempt per task; failure path; injeksi kegagalan latihan; metric ringkasan run | CLI, Airflow |
| [`msig_de/warehouse.py`](../msig_de/warehouse.py) | `publish()`, `reconcile()`, `commit_watermark()` | Publish atomik + idempoten, reconciliation, commit watermark bersyarat | task pipeline |
| [`msig_de/etl.py`](../msig_de/etl.py) | `extract()`, `source_availability()`, `load_raw()`, `transform()` | Watermark usulan, freshness, staging idempoten | task pipeline |
| [`00_Project_Configuration/config.yaml`](../00_Project_Configuration/config.yaml) | `pipeline.retry`, `pipeline.task_timeout_seconds`, `pipeline.duration_sla_seconds`, `pipeline.freshness_sla_hours`, `pipeline.safety_lag_seconds` | Parameter reliability | `runtime`, `exporter`, `etl` |

### E. Prerequisites

| Prerequisite | Cara memeriksa (repo root, `.venv`) | Expected |
|---|---|---|
| Tabel monitoring ada | `.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql(\"SELECT table_name FROM information_schema.tables WHERE table_schema='monitoring' ORDER BY 1\"))"` | Termasuk `pipeline_runs`, `task_runs`, `metrics`, `alerts`, `incidents`, `reconciliation`, `watermarks`, `watermark_pending`, `dq_results`, `batch_metrics`, `anomaly_results` |
| Konfigurasi reliability | `grep -n -A14 '^pipeline:' 00_Project_Configuration/config.yaml` | `max_attempts: 3`, `task_timeout_seconds: 600`, `duration_sla_seconds: 300`, `freshness_sla_hours: 26` |
| Folder log bisa ditulis | `ls 13_Infrastructure/runtime/logs/` | `pipeline.jsonl`, `exporter.jsonl`, dsb. |

### F. Input

| Parameter | Nilai | Pengaruh |
|---|---|---|
| `pipeline.retry.max_attempts` | 3 | Attempt maksimum per task (bukan jumlah retry tambahan) |
| `pipeline.retry.base_delay_seconds` | 1.0 | Jeda dasar backoff |
| `pipeline.retry.max_delay_seconds` | 8.0 | Batas jeda sebelum jitter (dengan jitter ×0.5–1.5, jeda aktual bisa sampai ±12 s) |
| `pipeline.task_timeout_seconds` | 600 | Timeout per attempt (SIGALRM, POSIX, main thread saja) |
| `pipeline.duration_sla_seconds` | 300 | SLA durasi run; dipakai exporter untuk `msig_pipeline_duration_sla_violation` |
| `pipeline.freshness_sla_hours` | 26 | Dilaporkan `source_availability` (`freshness_sla_breached`); alert `FreshnessLag` memakai 26×3600 = 93600 s (disinkronkan oleh test) |
| `pipeline.safety_lag_seconds` | 5 | Batas atas extract = `now() − 5 s` agar transaksi yang sedang berjalan tidak terlewat |
| `NO_RETRY` | `quality_gate`, `warehouse_publish`, `reconciliation`, `commit_watermark`, `schema_validation` | Maks. 1 attempt (runtime) dan `retries=0` (Airflow) |

### G. Processing Logic

#### G.1 Logging terstruktur

```python
payload = {
    "timestamp": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
    "severity": record.levelname,
    "logger": record.name,
    "run_id": getattr(record, "run_id", None),
    "task_id": getattr(record, "task_id", None),
    "stage": getattr(record, "stage", None),
    "status": getattr(record, "status", None),
    "message": sanitize_text(record.getMessage(), max_chars=4000),
}
```

Penjelasan:

- **Fungsi:** `JsonFormatter.format()` mengubah setiap event log menjadi satu baris JSON.
- **Mengapa:** baris JSON bisa difilter per `run_id`/`task_id` (mis. `grep '"run_id": "…"'`) dan aman disalin ke incident karena sudah tersanitasi.
- **Data:** `message` dilewatkan `sanitize_text()` (redaksi secret lalu PII, potong 4000 karakter); field `data` (dict tambahan) disanitasi **per nilai** oleh `_sanitize_obj()` — string disanitasi, integer ≥ 16 digit diganti `[REDACTED_NUMBER]` (mirip NIK), kedalaman maks. 20. Traceback (`exc_info`) juga disanitasi.
- **Destination:** `get_logger(name)` memasang dua handler: file `13_Infrastructure/runtime/logs/<name>.jsonl` dan stderr. Logger `pipeline` → `pipeline.jsonl`; logger `exporter` → `exporter.jsonl`. Saat dijalankan Airflow, stderr ikut tertangkap di log task Airflow.
- **Pemanggil:** `log_event(logger, message, level=…, run_id=…, task_id=…, stage=…, status=…, data=…)`.

Contoh baris nyata (`13_Infrastructure/runtime/logs/pipeline.jsonl`, 2026-12-13):

```json
{"timestamp": "2026-12-13T04:38:55.123+00:00", "severity": "INFO", "logger": "pipeline", "run_id": "full_20261213T043808_a3d34b", "task_id": "finalize", "stage": "finalize", "status": "SUCCESS", "message": "Task finalize succeeded in 0.00s", "data": {"status": "SUCCESS"}}
```

#### G.2 Retry dan timeout (`runtime.run_task`)

```python
for i in range(1, max_attempts + 1):
    attempt = prev + i
    _task_row(run_id, task_id, attempt, "RUNNING", started)
    try:
        with time_limit(timeout):
            result = fn() or {}
        _task_row(run_id, task_id, attempt, "SUCCESS", started, result.get("rows_in"), result.get("rows_out"))
        record_metric(run_id, task_id, "task_duration_seconds", dur, "s", {"task": task_id})
        return result
    except Exception as exc:
        transient = _is_transient(exc)
        status = "RETRY" if transient and i < max_attempts else "FAILED"
        _task_row(run_id, task_id, attempt, status, started, error=err)
        record_metric(run_id, task_id, "task_failures_total", 1, "count", {"task": task_id, "transient": transient})
        if status == "FAILED":
            raise
        delay = min(rcfg["max_delay_seconds"], rcfg["base_delay_seconds"] * 2 ** (i - 1)) * (0.5 + random.random())
        record_metric(run_id, task_id, "task_retries_total", 1, "count", {"task": task_id})
        time.sleep(delay)
```

(Dipersingkat dari [`runtime.py`](../msig_de/runtime.py); baris log dihilangkan.)

Penjelasan per blok:

1. **Parameter:** `run_id`, `task_id`, `fn` (closure tanpa argumen yang menjalankan task), `retries` (attempt maksimum; `None` → `pipeline.retry.max_attempts` = 3; `run_single_task` memberi `1` untuk task NO_RETRY), `timeout` (default `task_timeout_seconds` = 600).
2. **Nomor attempt melanjutkan riwayat:** sebelum loop, `prev = MAX(attempt)` dari `monitoring.task_runs` untuk run/task ini. Retry Airflow atau rerun manual menjadi attempt 2, 3, … — riwayat tidak tertimpa.
3. **Sebelum eksekusi:** baris `RUNNING` di `monitoring.task_runs`.
4. **Eksekusi dengan timeout:** `time_limit()` memasang `SIGALRM`; bila waktu habis, `TaskTimeout` dilempar di tengah eksekusi. Di Windows atau non-main-thread, blok berjalan **tanpa** timeout.
5. **Sukses:** baris `SUCCESS` (+ `rows_in`, `rows_out`, `duration_seconds`), metric `task_duration_seconds` di `monitoring.metrics`.
6. **Gagal:** `_is_transient()` mengklasifikasi. Transient (`TransientError`, `TaskTimeout`, `OperationalError`, `DBAPIError` dengan `connection_invalidated`) dan attempt tersisa → `RETRY`; selain itu `FAILED` dan exception di-raise ulang ke pemanggil. Error disanitasi (maks. 2000 karakter) sebelum disimpan. `QualityGateBlocked` dan error data/logika **tidak pernah** di-retry.
7. **Backoff:** attempt 1 → jeda ≈ 1 s × (0.5–1.5), attempt 2 → ≈ 2 s × (0.5–1.5); dengan 3 attempt, maksimum dua jeda.
8. **Side effect:** `monitoring.task_runs`, `monitoring.metrics` (`task_duration_seconds`, `task_failures_total`, `task_retries_total`), log JSON.

Lapis retry kedua ada di Airflow (`retries=1`, kecuali task NO_RETRY) — lihat [airflow_orchestration.md §5.4](airflow_orchestration.md#54-retry-dua-lapis).

#### G.3 SLA

| SLA | Nilai | Diukur oleh | Ditindaklanjuti oleh |
|---|---|---|---|
| Durasi run | 300 s (`duration_sla_seconds`) | Exporter: `msig_pipeline_duration_sla_violation` = 1 bila `duration_seconds` run terakhir yang selesai > 300 | Alert `PipelineDurationSLAViolated` (warning); Dashboard 1 |
| Freshness source → warehouse | 26 jam (`freshness_sla_hours`) | `t_update_metrics()` menulis `watermark_source_lag_seconds` per tabel (claims, policies, premium_payments, customers); `source_availability` melaporkan `freshness_sla_breached` (tidak menggagalkan task) | Alert `FreshnessLag` (> 93600 s); Dashboard 4 "Freshness SLA violations" |
| Waktu sejak sukses terakhir | (tidak ada ambang alert) | Recording `msig:hours_since_last_success` | Dashboard 1 |

#### G.4 Idempotency

| Lokasi | Mekanisme |
|---|---|
| `monitoring.watermark_pending` | `DELETE … WHERE run_id = :r` lalu insert (`etl.extract`) |
| `staging.raw_*`, `staging.stg_*` | `DELETE … WHERE _run_id = :r` lalu insert (`etl.load_raw`, `etl.transform`) |
| `monitoring.dq_results` (CUSTOM), `staging.quarantine` | Hapus baris run ini dulu (`quality.evaluate`) |
| `staging.enriched_claims` | `DELETE … WHERE run_id = :r` (`risk.write_enrichment`) |
| `warehouse.dim_*`, `warehouse.fact_*` | `INSERT … ON CONFLICT DO UPDATE … WHERE EXCLUDED.source_updated_at >= <tabel>.source_updated_at` — versi lama yang datang terlambat tidak menimpa versi baru; satu transaksi (role `msig_publisher`) |
| `monitoring.reconciliation` | Hapus baris run ini lalu tulis ulang (`warehouse.reconcile`) |
| `monitoring.pipeline_runs` | `INSERT … ON CONFLICT (run_id) DO UPDATE SET status='RUNNING'` (`start_run`) |
| Penanda batch karantina | Guard `NOT EXISTS` (`t_quarantine_batch`) |
| `monitoring.watermarks` | Upsert hanya bila `(last_updated_at, last_pk)` tidak mundur |

#### G.5 Reconciliation

`warehouse.reconcile(run_id)` memeriksa 4 tabel di `RECON_TABLES` (role `msig_publisher`). Per tabel **PASS** bila:

1. jumlah distinct PK di `staging.raw_*` = jumlah baris `staging.stg_*` (staged);
2. baris warehouse dengan `loaded_run_id` = run ini (published) = staged − quarantined − duplicates;
3. untuk tabel bernominal (`premium_payments.paid_amount`, `claims.claimed_amount`), selisih total nominal published vs staged valid < 0.01. Tabel di `RECON_TABLES`: `customers`, `policies`, `premium_payments`, `claims`.

`source_count` (dari `watermark_pending.rows_extracted`) disimpan untuk audit tetapi **tidak** dibandingkan. Ada FAIL → `RuntimeError`, sehingga `commit_watermark` tidak berjalan. Hasil di `monitoring.reconciliation` (`extracted_count`, `quarantined_count`, `deduplicated_count`, `published_count`, `difference`, `status`).

#### G.6 Watermark

`incremental_extract` menulis watermark **usulan** ke `monitoring.watermark_pending`; `commit_watermark` memindahkannya ke `monitoring.watermarks` hanya bila `monitoring.task_runs` memuat `SUCCESS` untuk `warehouse_publish` **dan** `reconciliation` pada run yang sama. Run BLOCKED/FAILED tidak memajukan watermark → rerun mengekstrak ulang perubahan yang sama. Detail: [airflow_orchestration.md §5.7](airflow_orchestration.md#57-watermark-commit).

#### G.7 Alert aplikasi vs alert Prometheus

| Jenis | Ditulis oleh | Disimpan di | Contoh |
|---|---|---|---|
| Alert aplikasi | `runtime.raise_alert()`, `incidents.notify()` | `monitoring.alerts` (status `FIRING`) | `quality_gate_failed` (CRITICAL), `abnormal_batch_detected` (WARNING), `incident_notification` |
| Alert Prometheus | Prometheus rule engine | Memori Prometheus (`/alerts`, `/api/v1/alerts`) | `PipelineRunFailed`, `FreshnessLag` |

Tidak ada Alertmanager receiver: alert Prometheus hanya terlihat di UI/API (demo lokal, tanpa pesan keluar). Notifikasi incident ditulis ke file lokal `13_Infrastructure/runtime/notifications/<run_id>.json`.

### H. Execution Instructions

Reliability aktif otomatis di setiap run. Untuk **mengamati** retry dan failure handling dengan aman (menulis data sintetis — hanya di lingkungan latihan, atas arahan trainer):

```bash
# repo root, .venv
.venv/bin/python -m msig_de.pipeline run --mode INCREMENTAL --scenario demo_retry --inject transient:incremental_extract
```

`transient:TASK` gagal sekali dengan `TransientError` lalu sukses di attempt 2. `fatal:TASK` selalu gagal (pesan sengaja memuat teks prompt-injection untuk latihan DIAGNOSE). Jangan memakai `transient` pada task NO_RETRY (hanya 1 attempt → langsung gagal). Skenario resmi: Streamlit **D. End-to-End Pipeline Execution → Kontrol Skenario Aman** dan `17_Praktikum/M4_Pipeline_Reliability/LAB.md` (M4.6).

### I. Output

| Output | Lokasi | Kolom/isi relevan |
|---|---|---|
| Status per attempt | `monitoring.task_runs` | `run_id`, `task_id`, `attempt`, `status` (RUNNING/RETRY/SUCCESS/FAILED), `duration_seconds`, `rows_in`, `rows_out`, `error_message` |
| Status run | `monitoring.pipeline_runs` | `status` (RUNNING/SUCCESS/BLOCKED/FAILED), `duration_seconds`, `gate_decision`, `error_summary`, `orchestrator` |
| Metric mentah | `monitoring.metrics` | `metric_name`, `metric_value`, `unit`, `labels` (JSONB), `recorded_at` |
| Alert aplikasi | `monitoring.alerts` | `alert_name`, `severity`, `message`, `status` |
| Reconciliation | `monitoring.reconciliation` | lihat G.5 |
| Log | `13_Infrastructure/runtime/logs/pipeline.jsonl` | JSON tersanitasi |

### J. Validation

```bash
# Attempt RETRY yang diikuti SUCCESS (bukti retry transient)
.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql(\"SELECT run_id, task_id, attempt, status, left(error_message,60) AS err FROM monitoring.task_runs WHERE run_id IN (SELECT run_id FROM monitoring.task_runs WHERE status='RETRY') ORDER BY run_id, task_id, attempt\"))"

# Distribusi status task (read-only)
.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql('SELECT status, count(*) FROM monitoring.task_runs GROUP BY 1'))"

# Reconciliation run terakhir
.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql('SELECT run_id, table_name, published_count, difference, status FROM monitoring.reconciliation ORDER BY checked_at DESC LIMIT 4'))"
```

Expected: setiap `RETRY` diikuti `SUCCESS` (transient) atau `FAILED` (attempt habis); reconciliation `PASS` untuk run SUCCESS. Nilai nyata 2026-12-13: `task_runs` SUCCESS 1484, FAILED 15, RETRY 3. Bukti skenario: `scenario_D.json` (`incremental_extract` attempt 1 `RETRY` → attempt 2 `SUCCESS`; fatal publish → run FAILED, fakta tidak berubah, watermark tidak bergerak; safe rerun SUCCESS tanpa duplikat). Checker lab: `python 17_Praktikum/cek.py M4`.

### K. Troubleshooting

Lihat [§10](#10-troubleshooting).

### L. Next Step

Jejak yang ditulis lapisan ini (`pipeline_runs`, `task_runs`, `metrics`, `alerts`, `reconciliation`, `watermarks`, `incidents`) dibaca exporter pada setiap scrape → [§4 Observability stack](#4-proses-2-observability-stack-al).

---

## 4. Proses 2: observability stack (A–L)

### A. Business Context

Tim on-call harus tahu dalam hitungan detik apakah pipeline klaim harian sukses, apakah data basi, apakah ada batch anomali, dan apakah ada incident yang menunggu review — tanpa menjalankan query manual dan tanpa melihat data klaim mentah.

### B. Technical Objective

Mengubah state di tabel monitoring menjadi metric Prometheus berlabel kecil, mengevaluasi alert setiap 15 detik, dan menampilkan lima dashboard Grafana yang ter-refresh tiap 30 detik.

### C. Position in End-to-End Flow

```mermaid
flowchart LR
  subgraph Pipeline [Lifecycle D - pipeline run]
    T[task msig_de] -->|run_task, record_metric, raise_alert| DB[(PostgreSQL monitoring dan governance)]
  end
  subgraph Services [Lifecycle E - persistent services]
    EXP[exporter msig_de.exporter port 9108] -->|SELECT tiap scrape, role msig_monitoring_viewer| DB
    PROM[Prometheus port 9090] -->|scrape /metrics tiap 15s| EXP
    PROM -->|evaluasi rules tiap 15s| RULES[recording dan alert rules]
    GRAF[Grafana port 3000] -->|PromQL| PROM
    GRAF -->|SQL read-only msig_grafana_reader| DB
  end
  USER[on-call / trainer] --> GRAF
  USER --> PROM
```

| Aspek | Nilai |
|---|---|
| Proses sebelumnya | Pipeline menulis `monitoring.*` ([§3](#3-proses-1-reliability-pipeline-al)) |
| Proses saat ini | Lifecycle E: exporter, Prometheus, Grafana berjalan **terus-menerus** |
| Proses berikutnya | Tindak lanjut alert/incident ([§9](#9-incident-management), [runbook_incidents.md](runbook_incidents.md)) |
| Mandatory/optional | Optional untuk pipeline (pipeline tetap jalan tanpa stack), wajib untuk Modul M4 Jalur Lengkap |

**Mengapa exporter persisten?** Task pipeline adalah proses berumur pendek; Prometheus memakai model *pull*, jadi proses yang sudah selesai tidak bisa di-scrape. Task menulis histori ke PostgreSQL; exporter yang selalu hidup membaca state terbaru **pada setiap scrape** dan mengubahnya menjadi metric. Exporter tidak menyimpan state sendiri (kecuali counter `scrape_errors` di memori).

### D. Relevant Files

| File Path | Function/Class | Purpose | Called By |
|---|---|---|---|
| [`msig_de/exporter.py`](../msig_de/exporter.py) | `PipelineCollector.collect()`, `._collect()`, `main()` | Query `monitoring.*`/`governance.human_review` → metric `msig_*` di `127.0.0.1:9108/metrics` | `observability.sh start` (`.venv/bin/python -m msig_de.exporter`) |
| [`13_Infrastructure/prometheus/prometheus.yml`](../13_Infrastructure/prometheus/prometheus.yml) | `global`, `rule_files`, `scrape_configs` | Interval scrape/evaluasi, target, file rule | Prometheus |
| [`13_Infrastructure/prometheus/recording_rules.yml`](../13_Infrastructure/prometheus/recording_rules.yml) | grup `msig_recording` | 4 recording rules | Prometheus |
| [`13_Infrastructure/prometheus/alert_rules.yml`](../13_Infrastructure/prometheus/alert_rules.yml) | grup `msig_pipeline_alerts` | 10 alert rules | Prometheus |
| [`13_Infrastructure/prometheus/praktikum_rules.yml`](../13_Infrastructure/prometheus/praktikum_rules.yml) | `groups: []` | Tempat peserta memuat alert rule latihan M4.5 (default kosong) | Prometheus |
| [`13_Infrastructure/grafana/build_dashboards.py`](../13_Infrastructure/grafana/build_dashboards.py) | `DASHBOARDS`, `dashboard()`, `stat()`, `ts()`, `bars()`, `sql_table()`, `sql_ts()` | Generator JSON 5 dashboard (refresh 30s) | `make dashboards` |
| `13_Infrastructure/grafana/dashboards/0[1-5]_*.json` | — | Dashboard hasil generate | Grafana provisioning |
| [`13_Infrastructure/grafana/provisioning/datasources/datasources.yml`](../13_Infrastructure/grafana/provisioning/datasources/datasources.yml) | `Prometheus` (uid `prometheus`), `MonitoringDB` (uid `monitoringdb`) | Datasource Grafana | Grafana |
| [`13_Infrastructure/native/observability.sh`](../13_Infrastructure/native/observability.sh) | `start`, `stop`, `status` | Menjalankan stack sebagai proses lokal | Operator, `make obs-start/-stop/-status` |
| [`13_Infrastructure/native/create_readonly_logins.py`](../13_Infrastructure/native/create_readonly_logins.py) | — | Membuat login `msig_grafana_reader` (anggota `msig_monitoring_viewer`) | `make db` |
| [`07_Pipeline_Reliability/step15_collect_pipeline_metrics.py`](../07_Pipeline_Reliability/step15_collect_pipeline_metrics.py) | `main()`, `q()`, `PROMQL_EXAMPLES` | Verifikasi end-to-end stack → evidence JSON | `make obs-verify` |

### E. Prerequisites

| Prerequisite | Cara memeriksa | Expected |
|---|---|---|
| Binary Prometheus | `command -v prometheus` | path |
| Binary Grafana | `command -v grafana \|\| command -v grafana-server` | path (home: env `GRAFANA_HOME` > Homebrew > `/usr/share/grafana`) |
| Login read-only Grafana | `.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql(\"SELECT rolname FROM pg_roles WHERE rolname='msig_grafana_reader'\"))"` | 1 baris |
| Port bebas sebelum start | `lsof -iTCP:9108 -sTCP:LISTEN; lsof -iTCP:9090 -sTCP:LISTEN; lsof -iTCP:3000 -sTCP:LISTEN` | kosong (atau proses stack yang sudah jalan) |
| Data monitoring ada | `.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql('SELECT count(*) FROM monitoring.pipeline_runs'))"` | > 0 |

### F. Input

Tabel yang dibaca exporter (role `msig_monitoring_viewer`, read-only): `monitoring.pipeline_runs`, `monitoring.task_runs`, `monitoring.metrics`, `monitoring.dq_results`, `monitoring.v_quarantine_counts` (view agregat atas `staging.quarantine`), `monitoring.reconciliation`, `monitoring.watermarks`, `monitoring.batch_metrics`, `monitoring.anomaly_results`, `monitoring.incidents`, `monitoring.alerts`, `governance.human_review`. Konfigurasi: `pipeline.duration_sla_seconds` (300), `observability.exporter_port` (9108, override env `EXPORTER_PORT`).

### G. Processing Logic

```python
def collect(self):
    t0 = time.time()
    up = _g("exporter_db_up", "1 if the monitoring database could be queried")
    try:
        with role_session("msig_monitoring_viewer") as c:
            yield from self._collect(c)
        up.add_metric([], 1)
    except Exception as exc:
        self.scrape_errors += 1
        up.add_metric([], 0)
        log_event(log, f"scrape failed: {exc}", level="ERROR", stage="exporter", status="ERROR")
    yield up
    ...  # msig_exporter_scrape_errors_total, msig_exporter_scrape_duration_seconds
```

Penjelasan:

1. **Siapa yang memanggil:** `prometheus_client` memanggil `collect()` setiap kali ada HTTP GET `/metrics` — yaitu setiap scrape Prometheus (15 s) atau `curl` manual. Tidak ada loop polling di exporter; `main()` hanya mendaftarkan collector, menjalankan HTTP server di `127.0.0.1:<port>`, lalu tidur.
2. **Siapa yang membaca database:** exporter, lewat `role_session("msig_monitoring_viewer")` (`SET LOCAL ROLE`), hanya SELECT.
3. **`_collect(c)`** menjalankan ±25 query agregat dan `yield` satu metric family per area (lihat [§5](#5-katalog-metric)). Label hanya enum terbatas (`pipeline`, `task`, `table`, `severity`, `detector`, `mode`, `status`, `category`, `metric`, `decision`, `item_type`, `alert`, `engine`, `review_status`).
4. **Error handling:** bila DB tidak bisa di-query, exporter **tetap melayani** `/metrics` dengan `msig_exporter_db_up 0` dan menaikkan `scrape_errors`; metric lain tidak muncul pada scrape itu. Alert `ExporterDatabaseDown` menangkap kondisi ini (juga bila exporter mati: `absent(msig_exporter_db_up)`).
5. **Prometheus** menyimpan sample sebagai time-series di `13_Infrastructure/runtime/prometheus` (TSDB), mengevaluasi recording/alert rules tiap 15 s.
6. **Grafana** mengeksekusi query panel saat dashboard dibuka dan setiap 30 s (auto-refresh): PromQL ke Prometheus (uid `prometheus`) atau SQL ke PostgreSQL (uid `monitoringdb`, login `msig_grafana_reader`).

### H. Execution Instructions

**Langkah 1 — Persiapan.** Terminal di repo root; pastikan prerequisite [§4.E](#e-prerequisites-1) terpenuhi.

**Langkah 2 — Start stack.**

```bash
bash 13_Infrastructure/native/observability.sh start     # = make obs-start
```

Yang terjadi: `start_one exporter .venv/bin/python -m msig_de.exporter`; `start_one prometheus prometheus --config.file=13_Infrastructure/prometheus/prometheus.yml --storage.tsdb.path=13_Infrastructure/runtime/prometheus --web.listen-address=127.0.0.1:9090 --web.enable-lifecycle`; Grafana dengan `GF_PATHS_PROVISIONING=13_Infrastructure/grafana/provisioning`, data di `13_Infrastructure/runtime/grafana`, `127.0.0.1:3000`, anonymous Viewer aktif, password admin dari `GRAFANA_ADMIN_PASSWORD`. PID di `13_Infrastructure/runtime/pids/<nama>.pid`, output di `13_Infrastructure/runtime/logs/<nama>.out`. Proses yang sudah jalan tidak di-start ulang (`already running`).

**Langkah 3 — Health check.**

```bash
bash 13_Infrastructure/native/observability.sh status    # = make obs-status
curl -s http://127.0.0.1:9108/metrics | grep -c '^# TYPE msig'
curl -s http://127.0.0.1:9090/-/healthy
curl -s http://127.0.0.1:9090/api/v1/targets | python3 -c "import json,sys; [print(t['labels']['job'], t['health'], t['scrapeInterval']) for t in json.load(sys.stdin)['data']['activeTargets']]"
curl -s http://127.0.0.1:9090/api/v1/rules | python3 -c "import json,sys; [print(g['name'], r['type'], r['name'], r.get('state',''), r['health']) for g in json.load(sys.stdin)['data']['groups'] for r in g['rules']]"
curl -s http://127.0.0.1:3000/api/health
```

Expected (nilai nyata 2026-12-13): `status` → `exporter: HTTP 200`, `prometheus: HTTP 200`, `grafana: HTTP 200`; `31` family; `Prometheus Server is Healthy.`; `msig_pipeline_exporter up 15s` dan `prometheus up 15s`; 14 rule `ok`; Grafana `{"database": "ok", "version": "13.3.2", ...}`.

**Langkah 4 — Buka UI.** Prometheus http://127.0.0.1:9090 (`/alerts`, `/graph`); Grafana http://127.0.0.1:3000 (anonymous Viewer, atau `admin` / `GRAFANA_ADMIN_PASSWORD`). Streamlit **F. Monitoring & Observability → System Health & Tools** menampilkan status layanan dan tautan dashboard.

**Langkah 5 — Verifikasi end-to-end (opsional, menimpa evidence).**

```bash
.venv/bin/python 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py     # = make obs-verify
```

Script ini **hanya membaca** exporter/Prometheus/Grafana (tidak menulis database), tetapi **menimpa** `15_Execution_Evidence/07_reliability/observability_verification.json`. Exit code 8 bila ada target DOWN atau rule tidak sehat.

**Langkah 6 — Reload rule setelah mengubah `praktikum_rules.yml`.**

```bash
curl -X POST http://127.0.0.1:9090/-/reload
```

(Diaktifkan oleh `--web.enable-lifecycle`.) Pastikan file tetap YAML valid; `groups: []` = tanpa rule tambahan.

**Langkah 7 — Stop stack.**

```bash
bash 13_Infrastructure/native/observability.sh stop      # = make obs-stop
```

Menghentikan grafana, prometheus, exporter berdasarkan PID file.

### I. Output

- Endpoint `http://127.0.0.1:9108/metrics` (teks Prometheus), mis.:

  ```text
  msig_pipeline_last_run_success{pipeline="claims_ai_pipeline"} 1.0
  msig_quality_gate_last_decision{decision="PASS_WITH_WARNINGS"} 1.0
  msig_run_metric{metric="quality_score"} 0.5091
  msig_exporter_db_up 1.0
  ```

  (Nilai nyata 2026-12-13.)
- TSDB Prometheus: `13_Infrastructure/runtime/prometheus/`.
- Alert: http://127.0.0.1:9090/alerts, `/api/v1/alerts`.
- Dashboard Grafana (5) dan evidence `observability_verification.json`.
- Log: `13_Infrastructure/runtime/logs/exporter.jsonl`, `exporter.out`, `prometheus.out`, `grafana.out`, `grafana.log`.

### J. Validation

| Cek | Command | Expected |
|---|---|---|
| Family lengkap | `curl -s http://127.0.0.1:9108/metrics \| grep -c '^# TYPE msig'` | `31` |
| Tanpa label berkardinalitas tinggi | `curl -s http://127.0.0.1:9108/metrics \| grep -c -E '"(CLM-\|CUS-\|PER_)'` | `0` (juga diuji `14_Testing/tests/test_integration_pipeline.py::test_exporter_metrics_have_bounded_labels`) |
| DB terbaca | `curl -s http://127.0.0.1:9108/metrics \| grep '^msig_exporter_db_up'` | `msig_exporter_db_up 1.0` |
| Query PromQL | `curl -s 'http://127.0.0.1:9090/api/v1/query?query=msig:pipeline_runs:success_ratio'` | `"status":"success"` dengan satu nilai |
| Panel dashboard | Evidence `observability_verification.json` → `dashboards[].prometheus_panels_with_data` | 8/8, 8/8, 5/5, 9/9, 10/10 |

### K. Troubleshooting

Lihat [§10](#10-troubleshooting).

### L. Next Step

Alert yang firing ditindaklanjuti lewat [§9 Incident management](#9-incident-management) dan [runbook_incidents.md](runbook_incidents.md). Untuk latihan, lanjut ke `17_Praktikum/M4_Pipeline_Reliability/LAB.md` (M4.2 query on-call, M4.3 alert rule, M4.4 konsep dashboard, M4.5 memuat alert ke Prometheus, M4.6 rerun aman).

---

## 5. Katalog metric

Semua metric dihasilkan [`msig_de/exporter.py`](../msig_de/exporter.py) pada setiap scrape. Tipe `counter` di sini adalah **jumlah kumulatif yang dihitung ulang dari database** pada setiap scrape (bukan counter in-process), kecuali `msig_exporter_scrape_errors_total`. Kolom *Consumer* mencantumkan alert rule (`alert_rules.yml`), recording rule (`recording_rules.yml`), panel Grafana (Dashboard N "judul panel"), dan contoh PromQL `step15_collect_pipeline_metrics.py`.

| Metric | Meaning | Source (table/query) | Calculation | Unit | Consumer |
|---|---|---|---|---|---|
| `msig_pipeline_runs_total{pipeline,status}` (counter) | Jumlah run per status | `monitoring.pipeline_runs` | `count(*) GROUP BY pipeline_name, status` (termasuk `RUNNING`) | run | Recording `msig:pipeline_runs:success_ratio`; Dashboard 1 "Runs by final status"; step15 |
| `msig_pipeline_last_run_success{pipeline}` | Apakah run terakhir yang selesai sukses | `monitoring.pipeline_runs` | Run terbaru (`started_at`) dengan `status <> 'RUNNING'`: 1 bila `SUCCESS`, 0 bila `FAILED`/`BLOCKED` | 0/1 | Alert **PipelineRunFailed**; Dashboard 1 "Last run success"; step15 |
| `msig_pipeline_last_run_duration_seconds{pipeline}` | Durasi run terakhir yang selesai | `monitoring.pipeline_runs.duration_seconds` | Baris yang sama dengan di atas | detik | Dashboard 1 "Last run duration" |
| `msig_pipeline_last_success_timestamp_seconds{pipeline}` | Waktu sukses terakhir | `monitoring.pipeline_runs` | `EXTRACT(EPOCH FROM max(ended_at)) WHERE status='SUCCESS'` | unix epoch (s) | Recording `msig:hours_since_last_success` → Dashboard 1 "Hours since last success" |
| `msig_pipeline_duration_sla_violation{pipeline}` | Pelanggaran SLA durasi | `monitoring.pipeline_runs` + config | 1 bila `duration_seconds` run terakhir yang selesai > `pipeline.duration_sla_seconds` (300) | 0/1 | Alert **PipelineDurationSLAViolated**; Dashboard 1 "Duration SLA violated" |
| `msig_pipeline_running_runs` | Run yang sedang (atau tercatat) RUNNING | `monitoring.pipeline_runs` | `count(*) WHERE status='RUNNING'` | run | Dashboard 1 "Runs in progress" |
| `msig_quality_gate_last_decision{decision}` | Keputusan gate terakhir (one-hot) | `monitoring.pipeline_runs.gate_decision` | Run terbaru dengan `gate_decision IS NOT NULL`; label `PASS`, `PASS_WITH_WARNINGS`, `FAIL` = 1 untuk keputusan itu, 0 lainnya | 0/1 | Alert **QualityGateFailed**; Dashboard 2 "Gate FAIL" |
| `msig_task_last_duration_seconds{task}` | Durasi attempt sukses terakhir per task | `monitoring.task_runs` | `DISTINCT ON (task_id) … WHERE status='SUCCESS' ORDER BY started_at DESC` | detik | Dashboard 1 "Task duration — latest successful attempt" |
| `msig_task_failures_total{task}` (counter) | Attempt gagal per task | `monitoring.task_runs` | `count(*) FILTER (WHERE status='FAILED') GROUP BY task_id` | attempt | Recording `msig:task_failures:increase1h`; Dashboard 4 "Task failures (total)", "Failures by task"; step15 |
| `msig_task_retries_total{task}` (counter) | Attempt yang di-retry per task | `monitoring.task_runs` | `count(*) FILTER (WHERE status='RETRY') GROUP BY task_id` | attempt | Dashboard 4 "Task retries (total)", "Retries by task"; step15 |
| `msig_run_metric{metric}` | Nilai terbaru metric ringkasan run (ditulis `t_update_metrics`) | `monitoring.metrics` | `DISTINCT ON (metric_name) … ORDER BY recorded_at DESC` untuk `metric` ∈ `rows_extracted_total`, `rows_published_total`, `rows_quarantined_total`, `duplicates_removed_total` (baris), `quality_score` (rasio rule DQ lolos, 0–1), `watermark_lag_hours` (jam: `now() − min(last_updated_at)` di **semua** `monitoring.watermarks`) | baris / rasio / jam | Dashboard 2 "Quality score (rules passed)" (`quality_score`), "Quarantined (latest run)" (`rows_quarantined_total`), "Duplicates removed (latest run)" (`duplicates_removed_total`); step15 (`quality_score`). `rows_extracted_total`, `rows_published_total`, `watermark_lag_hours`: tidak ada konsumen dashboard/alert |
| `msig_table_completeness_ratio{table}` | Completeness profil terbaru per tabel | `monitoring.metrics` (`completeness_ratio`, ditulis `t_profile`) | Nilai terbaru per `labels->>'table'`; `1 − rata-rata null rate` kolom | rasio 0–1 | Dashboard 2 "Completeness by table" |
| `msig_dq_failed_rows_last_run{table,severity,engine}` | Baris gagal DQ pada run terakhir yang dievaluasi | `monitoring.dq_results` | `sum(failed_rows) GROUP BY table_name, severity, rule_engine` untuk `run_id` dengan `evaluated_at` terbaru | baris | Dashboard 2 "Failed rows in latest run by table / severity" |
| `msig_quarantine_records{table,review_status}` | Record karantina per tabel dan status review | `monitoring.v_quarantine_counts` | Nilai `records` dari view | record | Disebut di materi M4. Dashboard 2 membaca view yang sama langsung via SQL ("Quarantine by table & review status"), bukan metric ini |
| `msig_reconciliation_last_status{table}` | Hasil reconciliation terakhir per tabel | `monitoring.reconciliation` | Terbaru per `table_name` (`checked_at`): 1 bila `PASS`, 0 bila `FAIL` | 0/1 | Alert **ReconciliationFailed**; Dashboard 4 "Reconciliation (all tables PASS)" (`min(...)`) |
| `msig_watermark_age_seconds{table}` | Detik sejak watermark terakhir di-commit | `monitoring.watermarks` | `EXTRACT(EPOCH FROM now() − committed_at)` | detik | Dashboard 4 "Time since watermark commit"; target alert latihan M4.3 (rule ditulis peserta) |
| `msig_watermark_source_lag_seconds{table}` | Seberapa jauh watermark tertinggal dari source | `monitoring.metrics` (`watermark_source_lag_seconds`, ditulis `t_update_metrics` untuk claims, policies, premium_payments, customers) | Nilai terbaru per tabel; `max(source.<t>.updated_at) − watermarks.last_updated_at` pada saat `update_metrics` | detik | Alert **FreshnessLag** (> 93600); Dashboard 4 "Freshness SLA violations", "Watermark lag vs source (s)"; step15 |
| `msig_batch_metric{metric}` | Metric batch klaim (hari kedatangan) terbaru | `monitoring.batch_metrics` | Baris dengan `batch_date` terbaru; `metric` ∈ `claim_count` (klaim), `mean_claimed_amount`, `median_claimed_amount` (IDR), `duplicate_rate`, `invalid_rate`, `missing_rate`, `late_arrival_rate` (rasio), `batch_date_epoch` (epoch) | lihat kolom kalkulasi | Alert **MissingClaimBatch** (`claim_count == 0`); recording `msig:batch_duplicate_rate` → alert **HighDuplicateRate**; Dashboard 2 "Batch duplicate rate", "Batch invalid rate"; Dashboard 3 "Latest batch claim count"; step15 |
| `msig_anomaly_latest_score{detector}` | Skor anomali batch terbaru | `monitoring.anomaly_results` | Terbaru per `detector` (`batch_date`, `detected_at`); untuk Isolation Forest = `−decision_function` (makin tinggi makin anomali, **bukan** probabilitas) | skor | Dashboard 3 "IForest score (latest)" |
| `msig_anomaly_latest_flag{detector}` | Batch terbaru ditandai anomali | `monitoring.anomaly_results.is_anomaly` | Baris yang sama: 1 bila `is_anomaly` | 0/1 | Alert **AbnormalBatchVolume**; Dashboard 3 "Robust seasonal flag", "Isolation Forest flag"; step15 |
| `msig_anomalies_pending_review{detector}` | Anomali menunggu review manusia | `monitoring.anomaly_results` | `count(*) WHERE review_status='PENDING_REVIEW' GROUP BY detector` | batch | Dashboard 3 "Anomalies pending review" |
| `msig_risk_category_claims_last_run{category}` | Distribusi kategori risiko klaim pada enrichment terakhir | `monitoring.metrics` (`risk_category_count`, dari `staging.enriched_claims` run itu) | Nilai terbaru per kategori (`LOW`/`MEDIUM`/`HIGH`) | klaim | Dashboard 5 "Claim risk distribution (latest enrichment)"; step15 |
| `msig_inference_last_duration_seconds{task}` | Durasi task AI terakhir yang sukses | `monitoring.task_runs` | Terbaru per task untuk `anomaly_inference`, `claim_risk_classification`, `llm_diagnosis` dengan `status='SUCCESS'` | detik | Dashboard 5 "Risk inference duration" (`task="claim_risk_classification"`) |
| `msig_llm_requests_total{mode,status}` (counter) | Jumlah request diagnosis LLM | `monitoring.metrics` (`llm_duration_seconds`, ditulis `incidents.diagnose_latest_incident`) | `count(*) GROUP BY labels->>'mode', labels->>'status'`; mode `OFFLINE_MOCK`, `REAL_API`, `OFFLINE_MOCK_FALLBACK` | request | Dashboard 5 "LLM requests (real API)", "LLM requests (mock/fallback)", "LLM requests by mode / validation status"; step15 |
| `msig_llm_last_duration_seconds{mode}` | Latensi diagnosis LLM terakhir | `monitoring.metrics` (`llm_duration_seconds`) | Nilai terbaru per mode | detik | Dashboard 5 "Last LLM latency" |
| `msig_incidents{status,severity}` | Jumlah incident | `monitoring.incidents` | `count(*) GROUP BY status, severity` | incident | Alert **OpenCriticalIncident**; Dashboard 5 "Open/in-review incidents", "Incidents by status / severity"; step15 |
| `msig_human_reviews{status,item_type}` | Item antrean human review | `governance.human_review` | `count(*) GROUP BY status, item_type` | item | Dashboard 5 "Human reviews pending", "Human review queue" |
| `msig_alerts_firing{alert,severity}` | Alert aplikasi berstatus FIRING | `monitoring.alerts` | `count(*) WHERE status='FIRING' GROUP BY alert_name, severity` | alert | Tidak ada konsumen alert/dashboard Prometheus (Streamlit **System Health & Tools** membaca `monitoring.alerts` langsung) |
| `msig_exporter_db_up` | Exporter berhasil query DB | — | 1 bila `_collect` sukses, 0 bila exception | 0/1 | Alert **ExporterDatabaseDown**; Dashboard 4 "Exporter DB up" |
| `msig_exporter_scrape_errors_total` (counter) | Scrape gagal sejak exporter start | memori exporter | `self.scrape_errors` (reset saat restart) | scrape | Tidak ada konsumen |
| `msig_exporter_scrape_duration_seconds` | Waktu satu scrape | memori exporter | `time.time() − t0` | detik | Tidak ada konsumen |

Catatan perhitungan penting:

- `msig_task_failures_total` / `msig_task_retries_total` dihitung dari **status di `monitoring.task_runs`**, bukan dari baris `task_failures_total`/`task_retries_total` yang juga ditulis `record_metric()` ke `monitoring.metrics`.
- Karena counter dihitung ulang dari tabel, nilainya bisa **turun** bila baris lama dihapus (mis. oleh retention). `increase()` di Prometheus akan menganggapnya reset.
- Label `pipeline` saat ini hanya `claims_ai_pipeline` (`t_initialize` → `start_run(run_id, "claims_ai_pipeline", …)`).

Contoh PromQL:

```promql
msig_pipeline_last_run_success{pipeline="claims_ai_pipeline"}
sum by (status) (msig_pipeline_runs_total)
msig:hours_since_last_success
topk(5, msig_task_last_duration_seconds)
msig_dq_failed_rows_last_run{severity="CRITICAL"}
msig_batch_metric{metric="claim_count"}
msig_anomaly_latest_flag == 1
increase(msig_task_retries_total[1h])
sum(msig_incidents{status=~"OPEN|IN_REVIEW"})
```

---

## 6. Recording rules dan alert rules

Semua rule dievaluasi tiap `evaluation_interval: 15s`. Status terverifikasi lewat `/api/v1/rules` (2026-12-13): 14 rule, semua `health: ok`.

### 6.1 Recording rules (`recording_rules.yml`, grup `msig_recording`)

| Record | Expression | Arti | Consumer |
|---|---|---|---|
| `msig:pipeline_runs:success_ratio` | `sum(msig_pipeline_runs_total{status="SUCCESS"}) / clamp_min(sum(msig_pipeline_runs_total), 1)` | Proporsi run SUCCESS dari semua run (penyebut ikut menghitung `RUNNING`, `BLOCKED`, `FAILED`) | Dashboard 1 "Success ratio (all runs)"; step15 |
| `msig:task_failures:increase1h` | `sum by (task) (increase(msig_task_failures_total[1h]))` | Kenaikan attempt gagal per task dalam 1 jam | Tidak ada konsumen dashboard/alert |
| `msig:hours_since_last_success` | `(time() - msig_pipeline_last_success_timestamp_seconds) / 3600` | Jam sejak run sukses terakhir | Dashboard 1 "Hours since last success" |
| `msig:batch_duplicate_rate` | `msig_batch_metric{metric="duplicate_rate"}` | Alias duplicate rate batch terbaru | Alert HighDuplicateRate |

### 6.2 Alert rules (`alert_rules.yml`, grup `msig_pipeline_alerts`)

| Alert | Expression | Threshold / `for` | Severity | Arti dan tindakan |
|---|---|---|---|---|
| `PipelineRunFailed` | `msig_pipeline_last_run_success == 0` | langsung | critical | Run terakhir FAILED/BLOCKED → [runbook_incidents.md](runbook_incidents.md) |
| `PipelineDurationSLAViolated` | `msig_pipeline_duration_sla_violation == 1` | > 300 s | warning | Run terakhir melewati SLA durasi; periksa `msig_task_last_duration_seconds` |
| `QualityGateFailed` | `msig_quality_gate_last_decision{decision="FAIL"} == 1` | langsung | critical | Publikasi diblokir aturan CRITICAL |
| `MissingClaimBatch` | `msig_batch_metric{metric="claim_count"} == 0` | 0 klaim | critical | Batch hari terbaru kosong (feed hilang?) |
| `AbnormalBatchVolume` | `msig_anomaly_latest_flag{detector="robust_seasonal"} == 1 or msig_anomaly_latest_flag{detector="isolation_forest"} == 1` | flag = 1 | warning | Batch anomali; investigasi, jangan tolak otomatis |
| `HighDuplicateRate` | `msig:batch_duplicate_rate > 0.1` | > 10% | warning | Duplikat tinggi di batch terbaru |
| `ReconciliationFailed` | `msig_reconciliation_last_status == 0` | langsung | critical | Reconciliation gagal; watermark tidak dikomit |
| `FreshnessLag` | `msig_watermark_source_lag_seconds > 93600` | > 26 jam | warning | Watermark tertinggal > 26 jam dari source |
| `OpenCriticalIncident` | `sum(msig_incidents{status=~"OPEN\|IN_REVIEW", severity="CRITICAL"}) > 0` | > 0 | warning | Incident CRITICAL menunggu review manusia |
| `ExporterDatabaseDown` | `msig_exporter_db_up == 0 or absent(msig_exporter_db_up)` | `for: 1m` | critical | Exporter tidak bisa membaca DB atau exporter mati |

Hanya `ExporterDatabaseDown` yang punya `for: 1m`; alert lain langsung `firing` pada evaluasi pertama yang kondisinya benar. Saat verifikasi 2026-12-13, `OpenCriticalIncident` `firing` karena `msig_incidents{severity="CRITICAL",status="IN_REVIEW"} 8`. Riwayat firing 2026-12-02: [`alert_firing_history.json`](../15_Execution_Evidence/07_reliability/alert_firing_history.json).

### 6.3 `praktikum_rules.yml`

Berisi `groups: []` (kosong). Peserta Modul M4.5 menempelkan rule latihan dari `17_Praktikum/M4_Pipeline_Reliability/latihan/m4_alert_rule.yml` ke file ini lalu me-reload Prometheus (`curl -X POST http://127.0.0.1:9090/-/reload`). File harus selalu YAML valid; bila rusak, Prometheus menolak reload dan tetap memakai konfigurasi lama.

> **TRAINER ONLY:** kriteria penilaian dan contoh jawaban rule latihan ada di `17_Praktikum/M4_Pipeline_Reliability/kunci/` dan `17_Praktikum/CATATAN_TRAINER.md`; tidak direproduksi di sini.

---

## 7. Grafana dashboards

Dibuat oleh [`build_dashboards.py`](../13_Infrastructure/grafana/build_dashboards.py) (`make dashboards`), di-provision dari `13_Infrastructure/grafana/dashboards/`. Semua dashboard: `refresh: "30s"`, tag `msig`, `synthetic`, `training`.

| UID | Dashboard | Rentang default | Panel (datasource) |
|---|---|---|---|
| `msig-pipeline-overview` | 1. Pipeline Overview | `now-6h` | Last run success, Success ratio, Last run duration, Hours since last success, Runs in progress, Duration SLA violated, Runs by final status, Task duration (Prometheus); Recent pipeline runs (SQL `monitoring.pipeline_runs`) |
| `msig-data-quality` | 2. Data Quality | sejak 2025-01-01 | Quality score, Quarantined, Duplicates removed, Gate FAIL, Batch duplicate rate, Batch invalid rate, Completeness by table, Failed rows by table/severity (Prometheus); Missing/duplicate/invalid rate per batch (SQL `monitoring.batch_metrics`); Quarantine by table & review status (SQL `monitoring.v_quarantine_counts`) |
| `msig-anomalies` | 3. Anomaly Detection | sejak 2025-01-01 | Latest batch claim count, Robust seasonal flag, Isolation Forest flag, IForest score, Anomalies pending review (Prometheus); arrivals vs baseline, IForest score per batch, Flagged batches (SQL `monitoring.batch_metrics`/`anomaly_results`) |
| `msig-freshness-reliability` | 4. Freshness & Reliability | `now-6h` | Reconciliation, Task retries, Task failures, Freshness SLA violations, Exporter DB up, Watermark lag vs source, Time since watermark commit, Retries by task, Failures by task (Prometheus); Reconciliation history (SQL `monitoring.reconciliation`) |
| `msig-ai-incidents` | 5. AI & Incident Monitoring | `now-6h` | LLM requests (real/mock), Last LLM latency, Open/in-review incidents, Human reviews pending, Risk inference duration, Claim risk distribution, LLM requests by mode/status, Incidents by status/severity, Human review queue (Prometheus); Incidents (SQL `monitoring.incidents`) |

Datasource: `Prometheus` (uid `prometheus`, `url: ${PROMETHEUS_URL}` = `http://localhost:9090`) dan `MonitoringDB` (uid `monitoringdb`, `grafana-postgresql-datasource`, login read-only `msig_grafana_reader` dari env `GRAFANA_PG_USER`/`GRAFANA_PG_PASSWORD`). Panel SQL membaca PostgreSQL **langsung**, tidak lewat exporter. Evidence: semua panel Prometheus di kelima dashboard mengembalikan data (8/8, 8/8, 5/5, 9/9, 10/10).

---

## 8. Jadwal vs interval: pipeline, scrape, evaluation, refresh

Empat "jam" yang berbeda dan **tidak tersinkron**:

| Interval | Nilai | Dikonfigurasi di | Apa yang terjadi |
|---|---|---|---|
| Jadwal eksekusi pipeline | DAG 4 harian (`timedelta(days=1)`), DAG 2 tiap jam, DAG 5 `@weekly` — hanya bila unpaused; atau manual (`make incremental`, trigger) | File DAG ([airflow_orchestration.md](airflow_orchestration.md)) | Data dan tabel `monitoring.*` berubah |
| Prometheus scrape interval | 15 s | `prometheus.yml` → `global.scrape_interval` | Prometheus GET `:9108/metrics` → exporter menjalankan query ke DB **saat itu** |
| Prometheus evaluation interval | 15 s | `prometheus.yml` → `global.evaluation_interval` | Recording rules dihitung, alert rules dievaluasi (`inactive` → `pending` → `firing`) |
| Grafana refresh | 30 s | `build_dashboards.py` → `"refresh": "30s"` | Browser menjalankan ulang query panel |

Konsekuensi praktis:

- Antara dua run pipeline (mis. 24 jam), metric seperti `msig_pipeline_last_run_success` **tetap konstan** walau di-scrape 5.760 kali — nilainya hanya berubah setelah run baru menulis `monitoring.pipeline_runs`.
- Metric berbasis waktu (`msig_watermark_age_seconds`, `msig:hours_since_last_success`) **terus bertambah** di antara run, karena dihitung dengan `now()`/`time()` pada saat scrape/evaluasi.
- Latensi terburuk dari "pipeline selesai" sampai "alert firing": ≈ 15 s (scrape) + 15 s (evaluasi) (+ 60 s untuk `ExporterDatabaseDown`). Sampai panel Grafana berubah: ≈ 15 s + 30 s.
- Eksekusi pipeline tidak memicu scrape; Prometheus juga tidak memicu pipeline.

---

## 9. Incident management

```mermaid
flowchart LR
  F[gate FAIL atau task gagal] --> QB[quarantine_batch - hanya gate FAIL]
  F --> CI[create_incident: monitoring.incidents]
  QB --> CI
  CI --> LD[llm_diagnosis: governance.llm_interactions, incident IN_REVIEW]
  LD --> HR[human_review: governance.human_review PENDING]
  HR --> NT[notify: runtime/notifications/run_id.json dan monitoring.alerts]
  NT --> MON[exporter: msig_incidents, msig_human_reviews]
  MON --> AL[alert OpenCriticalIncident, Dashboard 5]
  HR --> DEC[keputusan manusia: python -m msig_de.incidents review]
```

1. **Pemicu:** runner Python (`run_pipeline`) — gate FAIL → semua `FAILURE_TASKS`, status `BLOCKED`; exception lain → `FAILURE_TASKS[1:]` (tanpa `quarantine_batch`), status `FAILED`. Airflow DAG 4 — jalur blocked atau `incident_on_failure` (`one_failed`).
2. **Incident:** `incidents.create_incident()` → `monitoring.incidents`; severity `CRITICAL` bila gate FAIL, selain itu `HIGH`; evidence tersanitasi juga disimpan ke `runs/<run_id>/incident.json`, `incident_evidence.json`.
3. **Diagnosis:** LLM (`LLM_MODE` default `OFFLINE_MOCK`) → output tervalidasi skema → `governance.llm_interactions`; incident `IN_REVIEW`. Hasil LLM hanya hipotesis.
4. **Human review:** item di `governance.human_review`; keputusan lewat CLI:

   ```bash
   .venv/bin/python -m msig_de.incidents review --review-id <N> --decision APPROVED --reviewer <NAMA>
   ```

   (`<N>` dari `SELECT review_id, item_type, status FROM governance.human_review WHERE status='PENDING'`.) Atau Streamlit **F. Monitoring & Observability → Incident & Human Review**.
5. **Notifikasi:** file lokal + baris `monitoring.alerts` (`incident_notification`); kanal eksternal sengaja tidak dikonfigurasi.
6. **Observability:** `msig_incidents`, `msig_human_reviews`, `msig_llm_requests_total` → Dashboard 5; alert `OpenCriticalIncident`.
7. **Recovery:** perbaiki penyebab → rerun (watermark belum maju) → run SUCCESS.

Detail lengkap: [runbook_incidents.md](runbook_incidents.md), [ai_runtime_use_cases.md](ai_runtime_use_cases.md), contoh end-to-end [WORKED_EXAMPLES.md → Example B](WORKED_EXAMPLES.md#example-b--data-quality-failure) dan [Example E](WORKED_EXAMPLES.md#example-e--llm-incident-diagnosis).

---

## 10. Troubleshooting

| Gejala | Root cause | Cara memeriksa | Perbaikan | Re-validasi |
|---|---|---|---|---|
| `status` → `exporter: HTTP 000` | Exporter tidak jalan / crash | `tail -n 30 13_Infrastructure/runtime/logs/exporter.out` | `bash 13_Infrastructure/native/observability.sh start` (hanya start yang mati) | `curl -s http://127.0.0.1:9108/metrics \| head` |
| `msig_exporter_db_up 0`, alert `ExporterDatabaseDown` | PostgreSQL mati, atau role `msig_monitoring_viewer` tidak bisa di-`SET ROLE` | `tail -n 5 13_Infrastructure/runtime/logs/exporter.jsonl` (`scrape failed: …`) | Hidupkan PostgreSQL; periksa grant (`make db` membuat ulang role — **destruktif**, hanya atas arahan trainer) | `msig_exporter_db_up 1.0` |
| Target exporter `down` di Prometheus | Port 9108 berbeda / exporter mati | `curl -s http://127.0.0.1:9090/api/v1/targets` → `lastError` | Samakan `EXPORTER_PORT` dengan target `localhost:9108` di `prometheus.yml` | target `up` |
| Rule `health: err` atau Prometheus menolak reload | YAML/PromQL salah (sering di `praktikum_rules.yml`) | `tail -n 30 13_Infrastructure/runtime/logs/prometheus.out`; `promtool check rules 13_Infrastructure/prometheus/praktikum_rules.yml` (bila `promtool` terpasang) | Perbaiki YAML; kembalikan ke `groups: []` bila ragu | `curl -X POST http://127.0.0.1:9090/-/reload`, `/api/v1/rules` |
| Grafana `HTTP 000` | Binary/home Grafana tidak ditemukan | `tail -n 30 13_Infrastructure/runtime/logs/grafana.out` | Set env `GRAFANA_HOME` lalu start ulang | `curl -s http://127.0.0.1:3000/api/health` |
| Panel SQL Grafana error | Login `msig_grafana_reader` belum ada / password beda | Grafana → Connections → MonitoringDB → Test | `.venv/bin/python 13_Infrastructure/native/create_readonly_logins.py`; restart Grafana | Test datasource OK |
| Panel "No data" | Metric belum pernah ditulis (mis. belum ada run dengan `update_metrics`) | `curl -s http://127.0.0.1:9108/metrics \| grep <nama_metric>` | Jalankan pipeline lengkap (Lifecycle D) | Panel berisi data setelah ≤ 45 s |
| `msig_pipeline_running_runs` > 0 terus | Run yang tidak ditutup (DAG 1/2/3 gagal, DAG 2 short-circuit) | `SELECT run_id, started_at FROM monitoring.pipeline_runs WHERE status='RUNNING'` | Lihat [airflow_orchestration.md §10](airflow_orchestration.md#10-keterbatasan-yang-diketahui) | — |
| Alert `PipelineRunFailed` firing setelah latihan | Run terakhir memang FAILED/BLOCKED (disengaja di skenario) | `SELECT run_id, status FROM monitoring.pipeline_runs ORDER BY started_at DESC LIMIT 3` | Safe rerun sampai SUCCESS | Alert `inactive` ≤ 30 s setelah run sukses |

---

## 11. Keterbatasan yang diketahui

1. **`msig_run_metric{metric="watermark_lag_hours"}` menyesatkan:** dihitung dari `min(last_updated_at)` di **semua** watermark, termasuk tabel referensi yang jarang berubah (mis. `products` dengan `last_updated_at` 2020-01-01). Nilai nyata 2026-12-13 ≈ 60.915 jam. Tidak dipakai alert/dashboard; gunakan `msig_watermark_source_lag_seconds` untuk freshness.
2. **`msig_pipeline_runs_total` ikut menghitung `RUNNING`**, sehingga `msig:pipeline_runs:success_ratio` turun bila ada run yang tidak pernah ditutup (lihat [airflow_orchestration.md §10](airflow_orchestration.md#10-keterbatasan-yang-diketahui)).
3. Metric tanpa konsumen: `msig_alerts_firing`, `msig_exporter_scrape_errors_total`, `msig_exporter_scrape_duration_seconds`, `msig:task_failures:increase1h`, `msig_run_metric` untuk `rows_extracted_total`/`rows_published_total`/`watermark_lag_hours`.
4. Tidak ada Alertmanager; alert hanya terlihat di UI/API Prometheus.
5. Timeout `SIGALRM` tidak berlaku di Windows native / non-main thread (gunakan WSL2).
6. Jeda retry bisa melebihi `max_delay_seconds` karena jitter dikalikan setelah pembatasan (`min(...) × (0.5–1.5)`).
7. Mode Docker tidak dieksekusi (BLOCKED).

---

**Referensi silang:** [MASTER walkthrough Bab 11](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#11-monitoring-dan-observability) · [airflow_orchestration.md](airflow_orchestration.md) · [runbook_incidents.md](runbook_incidents.md) · [data_quality_and_anomaly.md](data_quality_and_anomaly.md) · [configuration_reference.md](configuration_reference.md) · [EXECUTION_LIFECYCLES.md](EXECUTION_LIFECYCLES.md) · Lab: `17_Praktikum/M4_Pipeline_Reliability/LAB.md` · Streamlit: **F. Monitoring & Observability → Step 14–15: Incident & Observability**, **System Health & Tools**.
