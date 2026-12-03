# Known Limitations

| # | Keterbatasan | Dampak / catatan |
|---|---|---|
| 1 | Semua data **sintetis**; pola (seasonality, anomali, label risiko) dibuat generator | hasil model tidak mewakili data asuransi nyata |
| 2 | Test window anomaly hanya **4 point anomaly** | metrik test tidak stabil; bandingkan di full window |
| 3 | Isolation Forest lebih lemah dari robust seasonal baseline (F1 test 0.333 vs 0.889; IF melewatkan spike & missing batch di skenario C) | pelajaran: baseline statistik yang tepat bisa mengalahkan ML |
| 4 | Gradual drift hampir tidak terdeteksi oleh detector titik | butuh drift monitoring distribusi jangka panjang |
| 5 | Risk model ROC-AUC ~0.67 (LR), edukasional & advisory | label sintetis dengan noise; label dekat cutoff lebih sedikit (bias survivorship) |
| 6 | Streaming dijalankan dengan **LOCAL_LOG** (substitusi lokal), bukan Kafka | Kafka/Debezium/Docker Compose: SYNTAX_CHECKED_ONLY / BLOCKED_BY_INFRASTRUCTURE |
| 7 | Supabase BLOCKED_BY_CREDENTIALS | perlu `SUPABASE_DB_URL` |
| 8 | Anthropic provider tidak dieksekusi (tanpa key); REAL_API memakai OpenRouter Qwen | |
| 9 | Oracle & BigQuery SQL hanya referensi (tidak dieksekusi) | |
| 10 | Airflow di macOS memerlukan workaround (setproctitle shim, fork start method) | tidak dibutuhkan di Linux/Docker/Composer |
| 11 | Semua layanan single-node lokal; tidak ada HA, TLS, atau Alertmanager receiver | alert hanya terlihat di UI/API Prometheus |
| 12 | Latensi LLM 36–135 s per diagnosis | tidak untuk jalur sinkron yang kritis waktu |
| 13 | Retensi: purge staging/runtime hanya untuk run > 30 hari (dry-run default); backup `pg_dump` lokal teruji restore, tetapi belum ada penjadwalan backup otomatis/offsite | `10_AI_Governance_Security/step19b_retention_and_backup.py` |
| 14 | Output evaluasi model (`outputs/anomaly/*.json`, `outputs/claim_risk/*.json`) ditimpa oleh training terakhir (V2/DAG 5) | angka V1 diambil dari `15_Execution_Evidence/06_dq_anomaly/`, `08_ai/` |
| 15 | Belum ada penjadwalan retensi/backup otomatis (job dijalankan manual) | lihat #13; governance checklist #10–11 |
| 16 | Simulasi operasional memakai `simulation_clock` (business date), bukan waktu nyata | dirancang agar arrival timeline kontinu |
| 17 | PPT & participant handbook naratif belum dibuat (di luar fase ini); panduan **praktikum** M1–M8 sudah ada di `17_Praktikum/` | |
| 18 | Praktikum diverifikasi end-to-end hanya di **macOS** (paket bersih, venv & DB baru: `cek.py semua` 89/89). Instruksi Windows native & Linux/WSL2 disiapkan tetapi **belum dieksekusi** | uji `PERSIAPAN.md` + Lab M1 di satu laptop Windows sebelum kelas |
| 19 | Airflow tidak berjalan native di Windows | peserta Windows: WSL2 atau demo trainer (Jalur Inti tetap lengkap) |
| 20 | Sebelum 2026-12-03, log JSON dengan angka ≥ 10 digit gagal ditulis (`--- Logging error ---`, baris log hilang; pipeline tidak terpengaruh) | diperbaiki di `logging_utils.py`; log lama di `15_Execution_Evidence` masih memuat pesan tersebut |
