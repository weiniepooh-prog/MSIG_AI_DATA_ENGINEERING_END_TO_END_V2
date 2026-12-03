# Runbook — Alerts & Incidents (human-in-the-loop)

Prinsip: AI (LLM diagnosis) memberi **hipotesis**; keputusan dan remediation dilakukan manusia. Tidak ada remediation otomatis.

| Alert | Cek pertama | Tindakan |
|---|---|---|
| **PipelineRunFailed** | Dashboard *Pipeline Overview*; `SELECT * FROM monitoring.task_runs WHERE run_id=...`; log `13_Infrastructure/runtime/logs/pipeline.jsonl`; diagnosis di `governance.llm_interactions` / Streamlit page 9 | perbaiki penyebab (grant, koneksi, kode); **jangan** commit watermark manual; jalankan run baru (`step05_incremental_load.py` atau trigger DAG) — perubahan tertahan akan di-extract ulang |
| **QualityGateFailed** | `monitoring.dq_results` (severity CRITICAL), `staging.quarantine` | koordinasi dengan pemilik feed; perbaiki di source; rerun. Release dengan waiver hanya lewat keputusan `governance.human_review` yang terdokumentasi |
| **MissingClaimBatch** | `monitoring.batch_metrics` hari tsb.; freshness | konfirmasi feed terlambat vs hilang; jika late batch, tunggu & pantau spike pada hari kedatangan |
| **AbnormalBatchVolume** | Dashboard *Anomaly Detection*; detail `anomaly_results.details` | investigasi (kampanye, outage, duplikasi); tandai `review_status` (governance reviewer). **Jangan** menolak batch hanya karena anomali |
| **HighDuplicateRate** | rule `CLM_DUPLICATE_CLAIM_NUMBER`, `PAY_DUPLICATE_REFERENCE` | duplikat sudah di-dedup; laporkan ke pemilik feed (resend) |
| **ReconciliationFailed** | `monitoring.reconciliation` (difference, amount) | watermark otomatis tidak dikomit; cari penyebab (upsert guard, data lebih lama); rerun |
| **FreshnessLag** | `msig_watermark_source_lag_seconds`, run terakhir | pastikan scheduler/DAG aktif; cek run gagal beruntun |
| **PipelineDurationSLAViolated** | durasi per task di dashboard | identifikasi task lambat (GX, LLM); evaluasi ukuran batch |
| **OpenCriticalIncident** | `monitoring.incidents`, `governance.human_review` (PENDING) | review diagnosis (fakta vs hipotesis), putuskan, tutup incident (`status=RESOLVED`) |
| **ExporterDatabaseDown** | `observability.sh status`; `pg_isready` | restart DB/exporter; cek password `msig_grafana_reader` |

Eskalasi: on-call data engineer → pemilik data/feed → governance reviewer (keputusan release/waiver). Catat keputusan di `governance.human_review.decision_notes`.
