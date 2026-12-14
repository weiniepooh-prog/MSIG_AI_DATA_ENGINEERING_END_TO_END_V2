# M4 — Katalog Metrik Monitoring (claims_ai_pipeline, proyek pelatihan sintetis)

Cakupan: setiap metric family yang benar-benar diekspos exporter proyek (`msig_de/exporter.py`, dijalankan `python -m msig_de.exporter` di `127.0.0.1:9108/metrics`), ditambah 4 recording rule. Daftar ini sama dengan `15_Execution_Evidence/07_reliability/observability_verification.json` (31 family, `high_cardinality_labels: []`) dan cek live 2026-12-13 (31 baris `# TYPE msig_`).

> Proyek pelatihan sintetis, bukan produksi MSIG. Ambang diambil dari `config.yaml › pipeline` dan `13_Infrastructure/prometheus/alert_rules.yml` — **konfigurasi pelatihan, bukan SLA MSIG**. "Dihitung exporter" berarti exporter menghitung nilai dari PostgreSQL `monitoring.*` / `governance.*` saat scrape (role `msig_monitoring_viewer`, read-only). Prometheus scrape tiap 15 s dan mengevaluasi rule tiap 15 s (`prometheus.yml`); dashboard Grafana refresh tiap 30 s. Slide terkait: 11 (apa yang dimonitor), 12 (reconciliation), 14 (timing), 16 (tipe metrik), 24 (rule).

**Timing (batas atas):** status run berubah → scrape berikutnya ≤ 15 s → evaluasi rule berikutnya ≤ 15 s → alert tanpa `for` firing ≈ 30 s; panel Grafana ≈ 45 s. Rule dengan `for: 1m` (hanya ExporterDatabaseDown) pending 1 menit lebih dulu.

**Legenda status validasi**
- **VERIFIED-VALUE**: nilai PromQL tercatat di `observability_verification.json`.
- **VERIFIED-PANEL**: metrik dipakai panel Grafana yang mengembalikan data (40 panel Prometheus semuanya berisi series).
- **EXPORTED**: family ada di daftar exporter terverifikasi, tetapi tidak ada nilai spesifik di evidence.
- **ALERT-FIRED**: alert pada metrik ini pernah firing (`alert_firing_history.json`).

## 1. Eksekusi

| Metrik | Tipe · unit | Label | Definisi / perhitungan | Sumber (query exporter) | Ambang / alert | Panel dashboard | Cara membaca | Status |
|---|---|---|---|---|---|---|---|---|
| `msig_pipeline_runs_total` | counter · run | pipeline, status | Jumlah run per status akhir: `count(*)` dikelompokkan per status. | monitoring.pipeline_runs | dipakai recording rule success ratio | 1 · Runs by final status | Pakai `increase()` dalam jendela waktu. Nilai bisa turun bila retensi menghapus baris (PromQL membacanya sebagai reset). | VERIFIED-VALUE (SUCCESS 37, RUNNING 1, BLOCKED 7, FAILED 8) |
| `msig_pipeline_last_run_success` | gauge · 0/1 | pipeline | 1 bila run **selesai** terakhir (status ≠ RUNNING) SUCCESS; 0 bila FAILED/BLOCKED. | monitoring.pipeline_runs | `== 0` → **PipelineRunFailed** (critical) | 1 · Last run success (stat; merah < 1) | 0 → buka `task_runs` dan log, rerun setelah perbaikan. | VERIFIED-VALUE (1) · ALERT-FIRED |
| `msig_pipeline_last_run_duration_seconds` | gauge · s | pipeline | Durasi run selesai terakhir. | monitoring.pipeline_runs.duration_seconds | — (lihat flag SLA) | 1 · Last run duration | Perhatikan tren; kenaikan pelan = leading indicator. | VERIFIED-PANEL |
| `msig_pipeline_last_success_timestamp_seconds` | gauge · epoch s | pipeline | `max(ended_at)` run SUCCESS. | monitoring.pipeline_runs | via `msig:hours_since_last_success` | 1 · Hours since last success | Mendekati 24–26 h = risiko freshness. | VERIFIED-PANEL |
| `msig_pipeline_duration_sla_violation` | gauge · 0/1 | pipeline | 1 bila durasi run terakhir > `duration_sla_seconds` (300). Diukur **setelah** run; tidak menghentikan run (beda dengan timeout 600 s per attempt). | pipeline_runs + config | `== 1` → **PipelineDurationSLAViolated** (warning) | 1 · Duration SLA violated | 1 → cek bar task paling lambat. Tidak terpicu di evidence (run ±1 s). | VERIFIED-PANEL |
| `msig_pipeline_running_runs` | gauge · run | **tanpa label** | Jumlah run berstatus RUNNING. | monitoring.pipeline_runs | — (usulan: > 0 lebih lama dari timeout) | 1 · Runs in progress | 1 yang tak pernah kembali ke 0 = run macet/yatim. Saat capture ada 1 baris RUNNING. | VERIFIED-VALUE (1) |
| `msig_task_last_duration_seconds` | gauge · s | task | Durasi attempt SUCCESS terakhir per task. | monitoring.task_runs | — | 1 · Task duration (bargauge, 24 series) | Bandingkan task, temukan bottleneck. | VERIFIED-PANEL |
| `msig_task_failures_total` | counter · attempt | task | Jumlah attempt berstatus **FAILED** saja (RETRY dihitung terpisah). | monitoring.task_runs | via `msig:task_failures:increase1h` | 4 · Task failures, Failures by task | Termasuk kegagalan uji yang disengaja. | VERIFIED-VALUE (warehouse_publish 7, reconciliation 2, transform 1) |
| `msig_task_retries_total` | counter · attempt | task | Jumlah attempt berstatus RETRY. | monitoring.task_runs | — (usulan: `increase(...[1d]) > n`) | 4 · Task retries, Retries by task | Retry naik = leading indicator sumber tidak stabil. | VERIFIED-VALUE (2) |
| `msig_quality_gate_last_decision` | gauge · 0/1 | decision | 1 untuk keputusan gate run terakhir (PASS / PASS_WITH_WARNINGS / FAIL). | monitoring.pipeline_runs.gate_decision | `{decision="FAIL"} == 1` → **QualityGateFailed** (critical) | 2 · Gate FAIL | FAIL → run BLOCKED, batch dikarantina. | VERIFIED-PANEL · ALERT-FIRED |

## 2. Volume (per run / per batch)

| Metrik | Tipe · unit | Label | Definisi | Sumber | Ambang / alert | Panel | Cara membaca | Status |
|---|---|---|---|---|---|---|---|---|
| `msig_run_metric{metric="rows_extracted_total"}` | gauge · baris | metric | Baris yang diekstrak di run terakhir (ditulis `update_metrics`). | monitoring.metrics | — | (katalog) | Bahan rekonsiliasi. | EXPORTED |
| `msig_run_metric{metric="rows_published_total"}` | gauge · baris | metric | Baris yang dipublikasikan ke warehouse. | monitoring.metrics | — | (katalog) | Rekonsiliasi: published = staged − quarantined − dups. | EXPORTED |
| `msig_run_metric{metric="rows_quarantined_total"}` | gauge · baris | metric | Baris dikarantina. | monitoring.metrics | — | 2 · Quarantined (latest run) | Lonjakan = masalah kualitas sumber. | VERIFIED-PANEL |
| `msig_run_metric{metric="duplicates_removed_total"}` | gauge · baris | metric | Duplikat yang dibuang. | monitoring.metrics | — | 2 · Duplicates removed | Bandingkan dengan batch duplicate rate. | VERIFIED-PANEL |
| `msig_batch_metric{metric="claim_count"}` | gauge · klaim | metric | Klaim di batch kedatangan terakhir. | monitoring.batch_metrics | `== 0` → **MissingClaimBatch** (critical) | 3 · Latest batch claim count | Bandingkan dengan baseline hari yang sama. | VERIFIED-VALUE (37) |
| `msig_batch_metric{metric=…}` (lainnya) | gauge · rasio / nominal / epoch | metric ∈ mean/median_claimed_amount, duplicate/invalid/missing/late_arrival_rate, batch_date_epoch | Profil batch untuk detektor M3. | monitoring.batch_metrics | `duplicate_rate > 0.1` → **HighDuplicateRate** (warning), via `msig:batch_duplicate_rate` | 2 · Batch duplicate rate, Batch invalid rate | Rate berupa pecahan (0–1). | VERIFIED-PANEL |
| `msig_risk_category_claims_last_run` | gauge · klaim | category | Klaim per kategori risiko di enrichment terakhir. | monitoring.metrics (`risk_category_count`) | — | 5 · Claim risk distribution | Pergeseran komposisi bisa berarti drift; tinjau bersama pemilik model. | VERIFIED-VALUE (3 kategori: 6 / 45 / 25) |

## 3. Kualitas data dan rekonsiliasi

| Metrik | Tipe · unit | Label | Definisi | Sumber | Ambang / alert | Panel | Cara membaca | Status |
|---|---|---|---|---|---|---|---|---|
| `msig_run_metric{metric="quality_score"}` | gauge · rasio | metric | Porsi rule DQ yang lulus di run terakhir. | monitoring.metrics | — (usulan: di bawah baseline) | 2 · Quality score | Penurunan = leading indicator. | VERIFIED-VALUE (0.9091) |
| `msig_dq_failed_rows_last_run` | gauge · baris | table, severity, engine | Baris gagal per tabel/severity di run DQ terakhir. | monitoring.dq_results | — | 2 · Failed rows by table / severity | Baris CRITICAL memblok run; baris ERROR dikarantina. | VERIFIED-PANEL |
| `msig_table_completeness_ratio` | gauge · rasio | table | Completeness hasil profiling terakhir per tabel. | monitoring.metrics (`completeness_ratio`) | — | 2 · Completeness by table | < 1 menunjukkan tabel yang tidak lengkap. | VERIFIED-PANEL |
| `msig_quarantine_records` | gauge · record | table, review_status | Record karantina per status review. | monitoring.v_quarantine_counts | — | 2 · Quarantine | PENDING yang terus naik = backlog review. | EXPORTED |
| `msig_reconciliation_last_status` | gauge · 0/1 | table | 1 bila status rekonsiliasi terakhir tabel = PASS. Rumus `warehouse.reconcile()`: PASS bila published = staged − quarantined − dups **dan** jumlah PK distinct raw = staged **dan** \|selisih amount\| < 0,01. | monitoring.reconciliation | `== 0` → **ReconciliationFailed** (critical) | 4 · Reconciliation (`min(...)`) | 0 → watermark tidak dikomit; investigasi. Bukti full load 2026-12-02: claims 17.191 − 374 − 151 = 16.666, PASS. | VERIFIED-PANEL |

## 4. Freshness

| Metrik | Tipe · unit | Label | Definisi | Sumber | Ambang / alert | Panel | Cara membaca | Status |
|---|---|---|---|---|---|---|---|---|
| `msig_watermark_source_lag_seconds` | gauge · s | table | max(updated_at) sumber − watermark terkomit, dicatat pipeline (`t_update_metrics`). | monitoring.metrics (`watermark_source_lag_seconds`) | `> 93600` (26 h = `freshness_sla_hours`) → **FreshnessLag** (warning) | 4 · Watermark lag vs source | 0 = sudah mengejar sumber. Freshness ≠ durasi: run cepat tetap bisa menghasilkan data basi. | VERIFIED-VALUE (0 untuk 4 tabel) |
| `msig_watermark_age_seconds` | gauge · s | table | now − watermark committed_at. | monitoring.watermarks | — (dipakai di Latihan M4.3) | 4 · Time since watermark commit | Panel belum diberi threshold sehingga nilai kecil tampil merah — perbaiki desain panel. | VERIFIED-PANEL |
| `msig:hours_since_last_success` | recording rule · jam | pipeline | `(time() − last_success_timestamp)/3600` | Prometheus | — | 1 · Hours since last success | Bandingkan dengan ambang freshness 26 h. | VERIFIED-PANEL |

## 5. Kesehatan jalur monitoring (infrastruktur, parsial)

| Metrik | Tipe · unit | Label | Definisi | Sumber | Ambang / alert | Panel | Cara membaca | Status |
|---|---|---|---|---|---|---|---|---|
| `msig_exporter_db_up` | gauge · 0/1 | — | 1 bila exporter bisa membaca DB monitoring pada scrape ini. | exporter | `== 0 or absent(...)`, `for: 1m` → **ExporterDatabaseDown** (critical) | 4 · Exporter DB up | 0 = monitoring buta — pulihkan dulu. | VERIFIED-PANEL |
| `msig_exporter_scrape_duration_seconds` | gauge · s | — | Waktu exporter membangun hasil scrape. | exporter | — | — | Naik = query DB melambat. | EXPORTED |
| `msig_exporter_scrape_errors_total` | counter · error | — | Scrape yang gagal dibangun. | exporter | — | — | Setiap kenaikan → cek log exporter. | EXPORTED |
| `up{job="msig_pipeline_exporter"}` | bawaan Prometheus · 0/1 | job, instance | Target bisa dijangkau. | Prometheus | (konsep: `up == 0`) | Prometheus /targets | Evidence: health up, scrape 0.041 s. | VERIFIED-VALUE |
| CPU / memori / disk | — | — | **Tidak diimplementasikan** (tidak ada node exporter). | — | — | — | Konsep untuk rollout enterprise. | CONCEPT ONLY |

## 6. Operasi AI, insiden, dan review

| Metrik | Tipe · unit | Label | Definisi | Sumber | Ambang / alert | Panel | Cara membaca | Status |
|---|---|---|---|---|---|---|---|---|
| `msig_anomaly_latest_flag` | gauge · 0/1 | detector ∈ robust_seasonal, isolation_forest | 1 bila batch terakhir di-flag detektor. | monitoring.anomaly_results | salah satu `== 1` → **AbnormalBatchVolume** (warning) | 3 · Robust seasonal flag, Isolation Forest flag | Investigasi; jangan auto-reject. | VERIFIED-VALUE (0, 0) · ALERT-FIRED |
| `msig_anomaly_latest_score` | gauge · skor | detector | Skor anomali terakhir — **bukan probabilitas**. | monitoring.anomaly_results | — | 3 · IForest score | Skor lebih tinggi = lebih anomali (konvensi proyek). | VERIFIED-PANEL |
| `msig_anomalies_pending_review` | gauge · batch | detector | Batch ter-flag yang menunggu review (`PENDING_REVIEW`). | monitoring.anomaly_results | — (usulan: backlog > n) | 3 · Anomalies pending review | 61 saat capture = backlog review / risiko alert fatigue. | VERIFIED-PANEL |
| `msig_inference_last_duration_seconds` | gauge · s | task | Durasi terakhir task anomaly_inference, claim_risk_classification, llm_diagnosis. | monitoring.task_runs | — | 5 · Risk inference duration | Untuk perencanaan kapasitas. | VERIFIED-PANEL |
| `msig_llm_requests_total` | counter · request | mode, status | Request diagnosis LLM per mode (REAL_API / OFFLINE_MOCK / OFFLINE_MOCK_FALLBACK) dan status validasi. | monitoring.metrics (`llm_duration_seconds`) | — | 5 · LLM requests by mode | FALLBACK naik = API tidak tersedia. | VERIFIED-VALUE (REAL_API 5, OFFLINE_MOCK 8, FALLBACK 2; semua VALID) |
| `msig_llm_last_duration_seconds` | gauge · s | mode | Latensi panggilan LLM terakhir per mode. | monitoring.metrics (`llm_duration_seconds`) | — | 5 · Last LLM latency | Skenario D: 50,96 s. | VERIFIED-PANEL |
| `msig_incidents` | gauge · insiden | status, severity | Insiden per status dan severity. | monitoring.incidents | `sum(status=~"OPEN\|IN_REVIEW", severity="CRITICAL") > 0` → **OpenCriticalIncident** (warning) | 5 · Open/in-review incidents | Banyak insiden terbuka = backlog penutupan. | VERIFIED-VALUE (open 15) · ALERT-FIRED |
| `msig_human_reviews` | gauge · item | status, item_type | Antrean review governance. | governance.human_review | — | 5 · Human reviews pending | 35 pending saat capture. | VERIFIED-PANEL |
| `msig_alerts_firing` | gauge · alert | alert, severity | Alert aplikasi di `monitoring.alerts` berstatus FIRING. | monitoring.alerts | — | (katalog) | Berbeda dari status alert Prometheus. | EXPORTED |

## 7. Recording rules (`recording_rules.yml`)

| Rule | Ekspresi | Dipakai oleh |
|---|---|---|
| `msig:pipeline_runs:success_ratio` | `sum(msig_pipeline_runs_total{status="SUCCESS"}) / clamp_min(sum(msig_pipeline_runs_total), 1)` | 1 · Success ratio. Evidence: 0.698 — termasuk kegagalan uji yang disengaja. |
| `msig:task_failures:increase1h` | `sum by (task)(increase(msig_task_failures_total[1h]))` | analisis |
| `msig:hours_since_last_success` | `(time() - msig_pipeline_last_success_timestamp_seconds) / 3600` | 1 · Hours since last success |
| `msig:batch_duplicate_rate` | `msig_batch_metric{metric="duplicate_rate"}` | HighDuplicateRate |

## 8. Kepemilikan dan tindakan (asumsi pelatihan)

File rule tidak menyimpan pemilik. Pemilik dan tindakan pertama mengikuti `16_Technical_Documentation/runbook_incidents.md`. Rantai eskalasi: on-call data engineer → pemilik data/feed → governance reviewer.

| Kategori | Pemilik pertama | Tindakan standar |
|---|---|---|
| Eksekusi / freshness | On-call data engineer | Cek `monitoring.task_runs` dan log JSON, perbaiki penyebab, jalankan run baru (rerun). **Jangan pernah komit watermark manual.** |
| Volume / kualitas | Pemilik data / feed | Cek karantina dan laporan DQ, konfirmasi perilaku sumber. |
| Rekonsiliasi | On-call data engineer | Tahan watermark, bandingkan hitungan. |
| AI / insiden | Governance reviewer | Tinjau hipotesis LLM, catat keputusan di `governance.human_review`. |
| Kesehatan monitoring | On-call data engineer | Pulihkan konektivitas exporter/DB sebelum memercayai panel lain. |
