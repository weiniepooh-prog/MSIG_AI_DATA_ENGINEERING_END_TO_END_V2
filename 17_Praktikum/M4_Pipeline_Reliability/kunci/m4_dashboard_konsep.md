# M4 — Monitoring Dashboard Concept (CONTOH JAWABAN, Exercise M4.4)

> **Catatan trainer — cara menilai.** Tidak ada satu jawaban benar. Jawaban dianggap baik bila: (1) setiap panel
> memakai metrik yang benar-benar diekspor `msig_de/exporter.py` atau SQL ke `monitoring.*`; (2) angka terkini dari
> Prometheus, riwayat/tabel detail dari SQL (datasource MonitoringDB); (3) ambang punya alasan bisnis; (4) jelas
> siapa yang bertindak; (5) membedakan alert (perlu tindakan segera) dari dashboard (dilihat saat jam kerja).
> Kesalahan umum peserta: mengarang nama metrik, memakai claim_id/nama nasabah sebagai label (kardinalitas tinggi
> dan bocor privasi), menjadikan semua hal alert (alert fatigue), dan menganggap flag anomali sama dengan data salah.
> Alternatif yang valid: panel riwayat `monitoring.pipeline_runs` (SQL), `msig:hours_since_last_success`
> (recording rule), atau `msig_anomalies_pending_review` untuk antrean review.

Nama / kelompok: Contoh trainer

## 1. Pertanyaan yang harus dijawab dashboard dalam < 30 detik

1. Apakah run terakhir sukses? → panel: Stat `msig_pipeline_last_run_success` per pipeline (hijau/merah)
2. Apakah data di warehouse masih segar? → panel: Bar gauge `msig_watermark_age_seconds / 3600` per tabel
3. Apakah ada masalah kualitas data / quarantine yang naik? → panel: Time series `msig_dq_failed_rows_last_run` per severity + `msig_quarantine_records`
4. Apakah volume batch hari ini normal? → panel: Time series `msig_batch_metric{metric="claim_count"}` + anotasi `msig_anomaly_latest_flag`

## 2. Daftar panel

| # | Panel | Sumber (metrik Prometheus / SQL) | Visualisasi | Ambang (hijau/kuning/merah) | Siapa yang bertindak |
|---|---|---|---|---|---|
| 1 | Status run terakhir | `msig_pipeline_last_run_success` | Stat | 1 = hijau, 0 = merah | on-call DE |
| 2 | Umur watermark | `msig_watermark_age_seconds / 3600` | Bar gauge per tabel | < 24 jam hijau, 24–26 kuning, > 26 merah (alert StaleWarehouseData) | on-call DE |
| 3 | Baris gagal DQ per severity | `msig_dq_failed_rows_last_run` + SQL `m4_q2_top_dq_rules.sql` | Time series + tabel top-5 | CRITICAL > 0 merah; ERROR > 5% kuning | DE + data steward sistem sumber |
| 4 | Volume klaim per hari + flag anomali | `msig_batch_metric{metric="claim_count"}`, `msig_anomaly_latest_flag` | Time series + anotasi | flag = 1 kuning (investigasi, bukan tolak) | DE + unit klaim |
| 5 | Insiden & review tertunda | `msig_incidents`, `msig_human_reviews{status="PENDING"}` | Stat + tabel | > 0 PENDING lebih dari 1 hari = merah | lead DE / governance reviewer |

## 3. Alert vs dashboard

Alert (membangunkan orang): `PipelineRunFailed` dan `QualityGateFailed` (critical), karena data hari itu tidak terbit
dan laporan bisnis akan salah atau kosong. Cukup dashboard: `AbnormalBatchVolume` (warning), karena anomali volume
perlu dicek di jam kerja dan tidak menghentikan publikasi.

## 4. Mencegah insiden (bukan hanya mendeteksi)

1. Quality gate memblok batch dengan rule CRITICAL sebelum publish, jadi data buruk tidak pernah masuk warehouse.
2. Watermark hanya di-commit setelah publish + rekonsiliasi sukses, dan publish atomik. Kegagalan tidak meninggalkan
   data setengah jadi, dan rerun mengambil ulang batch yang sama (dibuktikan di Exercise M4.6: jumlah baris
   `fact_claim` sama sebelum/sesudah run FAILED, lalu bertambah sekali saat rerun SUCCESS).
