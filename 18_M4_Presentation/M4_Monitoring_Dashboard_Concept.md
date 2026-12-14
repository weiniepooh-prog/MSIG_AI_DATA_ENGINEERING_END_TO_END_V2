# M4 — Monitoring Dashboard Concept (output resmi modul)

Template + contoh terisi untuk `claims_ai_pipeline` di proyek pelatihan sintetis. Dibahas di slide 36 (`M4_Pipeline_Reliability_MSIG.pptx` / `_ID.pptx`); latihannya Latihan M4.4.

> **Label status di dokumen ini**
> - **[IMPLEMENTED]** ada di proyek.
> - **[EXECUTED]** punya bukti eksekusi.
> - **[PROPOSED]** rekomendasi desain, belum dibangun.
> - **[ILLUSTRATIVE]** angka contoh untuk pengajaran.
>
> Ambang berasal dari konfigurasi pelatihan (`config.yaml`, `alert_rules.yml`), bukan SLA MSIG. Ini bukan desain monitoring produksi MSIG Life.

Peserta mengadaptasi ini ke pipeline mereka sendiri. Lembar kerja: `17_Praktikum/M4_Pipeline_Reliability/latihan/m4_dashboard_konsep.md` (dicek `python 17_Praktikum/cek.py M4`).

---

## 1. Tujuan dashboard

| Item | Pertanyaan template | Contoh terisi |
|---|---|---|
| Pengguna | Siapa yang melihat, dan kapan? | Tim on-call data engineering (harian, sebelum bisnis membuka claims mart). Pemilik data/feed dan governance reviewer untuk drill-down. |
| Pipeline yang dimonitor | Pipeline dan output apa? | `claims_ai_pipeline` (Airflow DAG `msig_04_main_ai_pipeline` atau Python runner) → warehouse `fact_claim` dan data mart. |
| Pertanyaan operasional | Apa yang harus terjawab < 30 detik? | Sehat? Kapan sukses terakhir? Data segar? Berapa yang diproses? Ada task gagal atau retry? Kualitas turun? Ada anomali? Perlu tindakan? |
| Keputusan yang didukung | Apa yang diputuskan pembaca? | Rerun atau tidak. Eskalasi ke pemilik feed. Tahan watermark. Rilis atau tahan batch yang BLOCKED (governance). |
| Di luar cakupan | Apa yang tidak dicakup? | KPI bisnis (nilai klaim per produk). Detail level nasabah. Evaluasi kualitas model (M3). |

## 2. Arsitektur monitoring

```
Airflow DAG / Python runner                         (Lifecycle D — per batch, lalu selesai)
   └─ run_task / update_metrics  ──►  PostgreSQL monitoring.* (task_runs, pipeline_runs, metrics, batch_metrics,
                                       dq_results, reconciliation, watermarks, anomaly_results, incidents, alerts)
                                            │  role read-only msig_monitoring_viewer (SELECT tiap scrape)
                                            ▼
                         exporter persisten  python -m msig_de.exporter  (127.0.0.1:9108/metrics)
                                            │  scrape tiap 15 s (pull)
                                            ▼
                         Prometheus 3.16 — TSDB · recording rules (4) · alerting rules (10), evaluasi tiap 15 s
                                            │                                   │
                                            ▼                                   ▼
             Grafana 13.3 — 5 dashboard, refresh 30 s                   UI /alerts + API  [tanpa Alertmanager]
                                                                                │
                      monitoring.alerts → insiden → diagnosis LLM → human review → file notifikasi lokal
```

Exporter, Prometheus, dan Grafana adalah **persistent service** (`16_Technical_Documentation/EXECUTION_LIFECYCLES.md` §E): dinyalakan sekali dengan `bash 13_Infrastructure/native/observability.sh start` dan terus berjalan; restart hanya setelah perubahan config (Prometheus `/-/reload`). Pipeline adalah proses per batch (Lifecycle D). Jangan me-restart stack monitoring per batch — ia harus sudah mengawasi saat run gagal.

| Komponen | Status |
|---|---|
| Exporter, Prometheus, rules, dashboard Grafana | [IMPLEMENTED] [EXECUTED] — 2/2 target UP, 14/14 rule sehat, 40 panel Prometheus berisi data |
| Alertmanager, Grafana Alerting, email/Teams/Slack/paging | [PROPOSED] — tidak di-deploy |
| Metrik host (CPU/memori/disk), tracing/OpenTelemetry | [PROPOSED] |

Mengapa exporter, bukan scrape langsung: task pipeline berumur pendek; Prometheus bekerja dengan model pull, sehingga task yang sudah selesai tidak bisa di-scrape. Task menulis status ke PostgreSQL dan exporter yang selalu hidup menyajikan status terbaru. Pushgateway tidak dipakai.

**Kapan perubahan terlihat (batas atas):** status run berubah → scrape ≤ 15 s → evaluasi rule ≤ 15 s → alert tanpa `for` firing ≈ 30 s; panel Grafana (refresh 30 s) ≈ 45 s.

## 3. Kategori metrik

Definisi lengkap ada di `M4_Monitoring_Metric_Catalog.md`. Dashboard hanya memakai nama metrik yang benar-benar ada di exporter.

| Kategori | Metrik utama | Unit |
|---|---|---|
| Eksekusi | `msig_pipeline_last_run_success`, `msig:pipeline_runs:success_ratio`, `msig_pipeline_last_run_duration_seconds`, `msig_pipeline_running_runs`, `msig_task_last_duration_seconds`, `msig_task_retries_total`, `msig_task_failures_total` | 0/1, rasio, s, run, attempt |
| Volume | `msig_run_metric{metric=rows_extracted_total\|rows_published_total\|rows_quarantined_total\|duplicates_removed_total}`, `msig_batch_metric{metric="claim_count"}` | baris, klaim |
| Kualitas | `msig_run_metric{metric="quality_score"}`, `msig_dq_failed_rows_last_run`, `msig_quality_gate_last_decision`, `msig_reconciliation_last_status` | rasio, baris, 0/1 |
| Freshness | `msig_watermark_source_lag_seconds`, `msig_watermark_age_seconds`, `msig:hours_since_last_success` | s, jam |
| Anomali (AI) | `msig_anomaly_latest_flag`, `msig_anomaly_latest_score`, `msig_anomalies_pending_review` | 0/1, skor, batch |
| Insiden & kesehatan | `msig_incidents`, `msig_human_reviews`, `msig_exporter_db_up` | jumlah, 0/1 |

## 4. Tata letak dashboard (lima area, atas ke bawah = urgensi)

| Area | Panel | Visualisasi | Query (PromQL kecuali disebut lain) | Normal | Abnormal → tindakan |
|---|---|---|---|---|---|
| **1 Kesehatan** | Last run success | stat (merah < 1, hijau ≥ 1) | `msig_pipeline_last_run_success{pipeline="claims_ai_pipeline"}` | 1 | 0 → task_runs + log, perbaiki, rerun |
| | Hours since last success | stat (jam; amber ≥ 20, merah ≥ 26 [PROPOSED]) | `msig:hours_since_last_success` | < 24 | naik → cek scheduler dan sumber |
| | Success ratio (7 hari) [PROPOSED] | stat (%) | `sum(increase(msig_pipeline_runs_total{status="SUCCESS"}[7d])) / sum(increase(msig_pipeline_runs_total[7d]))` | sesuai SLO | di bawah target → tinjau penyebab gagal |
| | Duration SLA violated | stat | `msig_pipeline_duration_sla_violation` | 0 | 1 → cek task paling lambat |
| **2 Performa** | Tren durasi run [PROPOSED] | time series (s) | `msig_pipeline_last_run_duration_seconds` | stabil | tren naik → investigasi sebelum batas |
| | Durasi task terakhir | bar gauge (s) | `msig_task_last_duration_seconds` | — | satu task dominan → bottleneck |
| | Retry per task | bar gauge | `msig_task_retries_total` | ~0 | naik → sumber tidak stabil |
| **3 Proses & kualitas** | Baris extracted / published / quarantined | stat ×3 | `msig_run_metric{metric="rows_extracted_total"}` … | per batch | lonjakan karantina → pemilik feed |
| | Quality score | stat (%) | `msig_run_metric{metric="quality_score"}` | stabil (evidence 0.9091) | turun → laporan DQ |
| | Baris gagal per tabel / severity | bar gauge | `msig_dq_failed_rows_last_run` | tanpa CRITICAL | CRITICAL → run BLOCKED |
| | Reconciliation | stat | `min(msig_reconciliation_last_status)` | 1 | 0 → tahan watermark |
| **4 Freshness & anomali** | Watermark lag vs sumber | bar gauge (s; merah > 93600) | `msig_watermark_source_lag_seconds` | 0 | > 26 h → FreshnessLag |
| | Waktu sejak watermark dikomit | bar gauge (**tambahkan threshold**, mis. amber > 20 h) | `msig_watermark_age_seconds` | baru | basi → investigasi jadwal |
| | claim_count vs baseline hari sama | time series (SQL) | MonitoringDB: `monitoring.batch_metrics` + baseline | dalam band | lonjakan/turun → AbnormalBatchVolume |
| | Flag anomali / pending review | stat | `msig_anomaly_latest_flag`, `msig_anomalies_pending_review` | 0 / kecil | backlog → kapasitas review |
| **5 Alert & insiden** | Alert firing [PROPOSED] | tabel | `ALERTS{alertstate="firing"}` | tidak ada | ikuti runbook |
| | Insiden open / in-review | stat | `sum(msig_incidents{status=~"OPEN\|IN_REVIEW"})` | 0 | > 0 → triage |
| | Antrean human review | bar gauge | `msig_human_reviews` | rendah | backlog → governance |
| | Insiden (tersanitasi) | tabel (SQL) | MonitoringDB: `monitoring.incidents` | — | drill-down |

Prinsip desain: status dulu, detail di bawah. Selalu tampilkan unit. Rentang waktu default 6 jam untuk operasi dan 7 hari untuk tren. Setiap warna punya threshold yang bermakna. Pakai tabel PostgreSQL untuk drill-down. Setiap panel terhubung ke satu tindakan.

### Wireframe

```
┌──────────────────────────── 1 KESEHATAN ──────────────────────────┐
│ Last run ✔ │ Hours since success │ Success ratio 7d │ Duration SLA │
├──────── 2 PERFORMA ───────────┬──── 3 PROSES & KUALITAS ──────────┤
│ tren durasi · bar task ·      │ baris ext/pub/quar · quality score│
│ retry per task                │ baris gagal per severity · recon  │
├──── 4 FRESHNESS & ANOMALI ────┼──── 5 ALERT & INSIDEN ────────────┤
│ lag/umur watermark · claim    │ alert firing · insiden terbuka ·  │
│ count vs baseline · flag      │ antrean review · tabel insiden    │
└───────────────────────────────┴───────────────────────────────────┘
```

## 5. Kebutuhan alerting (matriks alert)

| Alert | Metrik | Kondisi | Sumber ambang | Severity | Window (`for`) | Pemilik | Tindakan pertama | Status |
|---|---|---|---|---|---|---|---|---|
| PipelineRunFailed | `msig_pipeline_last_run_success` | `== 0` | rule | critical | tidak ada (status run terakhir) | On-call DE | task_runs, log, hipotesis LLM; rerun setelah perbaikan | [IMPLEMENTED] pernah firing |
| PipelineDurationSLAViolated | `msig_pipeline_duration_sla_violation` | `== 1` | config 300 s | warning | tidak ada → [PROPOSED] 5m | On-call DE | task paling lambat | [IMPLEMENTED] |
| QualityGateFailed | `msig_quality_gate_last_decision{decision="FAIL"}` | `== 1` | rule | critical | tidak ada | Pemilik feed | laporan DQ, karantina | [IMPLEMENTED] pernah firing |
| MissingClaimBatch | `msig_batch_metric{metric="claim_count"}` | `== 0` | rule | critical | tidak ada | Pemilik feed | konfirmasi pengiriman sumber | [IMPLEMENTED] |
| AbnormalBatchVolume | `msig_anomaly_latest_flag` | salah satu detektor `== 1` | detektor M3 | warning | tidak ada | Pemilik feed | investigasi, jangan auto-reject | [IMPLEMENTED] pernah firing |
| HighDuplicateRate | `msig:batch_duplicate_rate` | `> 0.1` | rule | warning | tidak ada | Pemilik feed | duplikat di sumber | [IMPLEMENTED] |
| ReconciliationFailed | `msig_reconciliation_last_status` | `== 0` | rule | critical | tidak ada | On-call DE | tahan watermark, bandingkan hitungan | [IMPLEMENTED] |
| FreshnessLag | `msig_watermark_source_lag_seconds` | `> 93600` | config 26 h | warning | tidak ada → [PROPOSED] 15m | On-call DE | scheduler / sumber | [IMPLEMENTED] |
| OpenCriticalIncident | `msig_incidents` | critical open > 0 | rule | warning | tidak ada | Governance | tutup atau eskalasi | [IMPLEMENTED] firing saat verifikasi |
| ExporterDatabaseDown | `msig_exporter_db_up` | `== 0 or absent` | rule | critical | 1m | On-call DE | pulihkan monitoring | [IMPLEMENTED] |
| StaleWarehouseData | `msig_watermark_age_seconds` | dirancang peserta di Latihan M4.3 | latihan | — | — | On-call DE | cek jadwal | Latihan M4.3 (lembar kerja) |
| StuckRun | `msig_pipeline_running_runs` | `> 0` lebih lama dari timeout task | usulan | warning | 15m | On-call DE | tandai run yatim | [PROPOSED] |
| RetrySpike | `msig_task_retries_total` | `increase(...[1d]) > 5` [ILLUSTRATIVE] | usulan | warning | — | On-call DE | stabilitas sumber | [PROPOSED] |

Kebutuhan routing [PROPOSED]:
- Deploy Alertmanager atau konfigurasikan Grafana Alerting.
- Kelompokkan alert per pipeline dan severity.
- Kirim critical ke paging on-call, warning ke kanal tim pada jam kerja.
- Silence alert selama jendela maintenance.
- Tinjau threshold bulanan terhadap riwayat alert.

## 6. Panduan membaca (contoh, pada saat capture screenshot)

- **Last run success 1**, hours since success 0,05, duration SLA 0 → sehat.
- **Success ratio 69,4%** tampak buruk, tetapi mencakup *semua* run termasuk uji kegagalan yang disengaja (pytest_fatal, skenario B/D). **Tindakan:** filter skenario uji atau pakai jendela 7 hari.
- **Runs in progress = 1** → cek baris RUNNING yang yatim (usulan alert StuckRun).
- **Dashboard freshness:** reconciliation 1, retries 2, failures 9 (warehouse_publish 6, reconciliation 2, transform 1), lag 0 s → sehat; kegagalan berasal dari uji.
- **"Time since watermark commit" merah pada 3,78 menit** karena panel tanpa threshold. **Tindakan:** tambahkan threshold (perbaikan desain).
- **61 anomali pending review** → backlog. Perlu kapasitas review atau kalibrasi detektor (M3), kalau tidak terjadi alert fatigue.

## 7. Pemilik dan tindakan

| Peran | Tanggung jawab di dashboard ini |
|---|---|
| On-call data engineer | Area 1, 2, 4 (freshness) dan kesehatan monitoring. Respons pertama untuk semua alert critical. Tidak pernah komit watermark manual. |
| Pemilik data / feed | Area 3, 4 (volume, anomali). Konfirmasi perilaku sumber. |
| Governance reviewer | Area 5. Keputusan rilis/waiver di `governance.human_review`. Meninjau hipotesis LLM. |
| Pemilik dashboard (platform) | Threshold, unit, kerapian panel. Tinjauan bulanan. |

## 8. Contoh terisi — bagaimana konsep menangani skenario D [EXECUTED: `15_Execution_Evidence/11_scenarios/scenario_D.json`, 2026-12-11]

1. **Error extract transient** (run `inc_20261211T072458_e72dc5`) → attempt 1 RETRY, attempt 2 SUCCESS. `msig_task_retries_total` +1 (Area 2); run tetap SUCCESS.
2. **Publish gagal fatal** (run `inc_20261211T072500_d59574`, "permission denied for warehouse.fact_claim").
   - Last run success → 0 (Area 1); PipelineRunFailed firing dalam ±30 detik (scrape + evaluasi).
   - Failures by task menunjukkan warehouse_publish (Area 2).
   - fact_claim tetap **17.820** baris — tidak ada publish parsial.
   - Watermark tetap 2026-07-29 19:51:38+07:00.
   - Insiden + diagnosis LLM (hipotesis: masalah akses/konfigurasi) + human review muncul di Area 5.
3. **Rerun SUCCESS** (run `inc_20261211T072539_be011c`) → reconciliation PASS (claims 83 = 1 karantina + 82 publish).
   - fact_claim 17.862; watermark dikomit ke 2026-07-30 19:54:16+07:00.
   - Last run success → 1 dan alert hilang setelah scrape + evaluasi berikutnya.

## 9. Gap dan langkah berikutnya [PROPOSED]

1. Alertmanager atau Grafana Alerting dengan kanal nyata.
2. Threshold di setiap panel berwarna.
3. Success ratio 7 hari yang mengecualikan run uji.
4. Panel tren durasi dan alert StuckRun.
5. Host exporter untuk CPU/memori/disk.
6. MTTD/MTTR dari `monitoring.incidents.created_at/resolved_at`.
7. Field pemilik dan dampak bisnis di insiden.
8. Counter yang sadar retensi.
