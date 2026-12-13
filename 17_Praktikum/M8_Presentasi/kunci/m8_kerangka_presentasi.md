# M8 — Kerangka Presentasi Kelompok (CONTOH JAWABAN)

Kelompok: Contoh trainer · Skenario M7: B (feed klaim rusak) · Durasi yang diberikan trainer: 10 menit · Mode LLM yang dipakai: REAL_API (OpenRouter, `qwen/qwen3.8-flash`); peserta default OFFLINE_MOCK

> **Catatan untuk trainer.** Angka diambil dari evidence uji coba trainer (`scenario_B.json` 2026-12-11, verifikasi
> praktikum 2026-12-03, `16_Technical_Documentation/step_by_step_execution.md`). Angka kelompok akan berbeda.
> Ciri presentasi yang baik: setiap bagian punya bukti, status implemented/konseptual jelas, ada contoh AI yang keliru,
> dan bagian 15–17 jujur. Kesalahan umum: mengklaim Cloud Composer sudah berjalan, tidak menyebut mode LLM,
> menyebut skor IForest negatif sebagai anomali, dan menyalin angka dari LAB.

## 1. Business problem
Feed klaim harian mengirim nominal negatif dan status di luar domain. Tanpa kontrol, laporan klaim harian dan estimasi
cadangan klaim salah, dan unit klaim/keuangan mengambil keputusan dari angka keliru.

## 2. Tujuan & kriteria keberhasilan
Data rusak tidak pernah masuk warehouse; data yang ditahan tidak hilang; pemulihan tanpa duplikat. Diukur dengan:
run BLOCKED, `fact_claim` tidak berubah selama blocked, watermark diam, rerun SUCCESS dengan `fact_claim` = jumlah
`claim_number` unik, rekonsiliasi PASS.

## 3. Arsitektur end-to-end
Diagram M1: source → extract (composite watermark) → staging → quality gate → warehouse → reconciliation → commit
watermark. AI di tiga titik: Detect (anomali, sebelum gate), Enrich (skor risiko, setelah gate), Diagnose (LLM, saat
gagal/diblok). [implemented] PostgreSQL lokal, pipeline Python, Airflow lokal, Prometheus/Grafana lokal.
[konseptual] Cloud Composer dan warehouse cloud.

## 4. Data & model data
Dataset sintetis v1 medium (130.760 baris di schema source). Star schema warehouse dengan `fact_claim`. Data
bukan data produksi MSIG.

## 5. Ingestion: full, incremental, watermark, idempotency
Full load SUCCESS dengan rekonsiliasi PASS untuk 4 tabel. Incremental + `--rerun`: run kedua `rerun_extracted 0`,
`idempotent true`. Watermark hanya maju setelah publish + reconciliation sukses.

## 6. AI-assisted SQL
SQL buatan AI (Qwen) untuk klaim 2026 per product line cocok dengan referensi independen (`cek.py M2`). Kesalahan yang
tertangkap: join fan-out bisa menggelembungkan total hingga +553% tanpa error, sehingga grain harus diverifikasi.

## 7. Data quality & quality gate
Run insiden: gate FAIL. `CLM_AMOUNT_POSITIVE` dan `CLM_STATUS_VALID` gagal 13/72 baris (18%). Severity dasarnya
ERROR, lalu naik menjadi CRITICAL karena melewati batas 5%. `CLM_POLICY_EXISTS` (ERROR, 1 baris) cukup dikarantina.

## 8. Anomaly detection
Hari insiden: robust seasonal skor 5,88 > 3,5 (flag, PENDING_REVIEW); Isolation Forest -0,054 (negatif = normal).
Pada data uji, robust seasonal F1 0,889 > Isolation Forest 0,333. Anomali hanya memicu investigasi, tidak memblokir.

## 9. Orkestrasi
`quality_gate` selesai (SUCCESS) lalu percabangan ke `quarantine_batch` → `create_incident` → `llm_diagnosis` →
`human_review` → `notify`. Task publish/watermark ada di NO_RETRY. DAG `msig_04_main_ai_pipeline` memakai task id yang sama.

## 10. Observability
`monitoring.alerts`: `quality_gate_failed` CRITICAL. Grafana *Recent pipeline runs* (rekaman): BLOCKED disusul SUCCESS.
Alert Prometheus mengikuti kondisi terbaru, sehingga alert hilang setelah rerun sukses.

## 11. AI integration: risk enrichment & diagnosis LLM
| Peran AI | Contoh di proyek kami | Kapan TIDAK boleh dipercaya begitu saja |
|---|---|---|
| AI-assisted (copilot SQL) | Qwen menulis SQL klaim 2026 per product line, cocok dengan referensi (5.842 klaim) | tanpa verifikasi independen; fan-out bisa +553% tanpa error |
| AI-enabled pipeline (detect / enrich) | robust seasonal F1 0,889 > Isolation Forest 0,333; skor risiko ROC-AUC 0,674 | skor risiko lemah dan hanya advisory; anomali = investigasi, bukan penolakan |
| AI-powered DataOps (diagnose) | diagnosis LLM terstruktur, VALID, `human_review_required` true | 2–3 hipotesis Qwen keliru (salah baca 72 vs 149 baris, status gate), jadi human review wajib |

## 12. Governance & security
Kontrol: role least privilege (23/23 uji allow/deny di M6), payload LLM disanitasi + deteksi prompt injection
(skenario D mendeteksi "ignore previous instructions"), human review untuk semua output AI. Celah: secrets di `.env`,
login aplikasi = owner + SET ROLE, belum ada RLS.

## 13. Demo skenario M7: prediksi vs aktual, remediation, safe rerun
Prediksi = aktual: BLOCKED, `fact_claim` 17.641 → 17.641, watermark diam. Review: terima "perbaiki di sumber",
tolak "tambah RECEIVED ke status valid". Remediation: 13 klaim diperbaiki di sumber. Safe rerun: SUCCESS, gate
PASS_WITH_WARNINGS, `fact_claim` 17.673 = 17.673 unik, rekonsiliasi PASS, watermark maju ke 2026-07-26 21:41.
Bukti: `scenario_B.json` 9/9.

## 14. Testing & validasi
`cek.py M7`: semua lulus; step20 skenario A–G + V3 39/39 ekspektasi. Test suite proyek lulus di mesin trainer.
Belum diuji: Windows/Linux.

## 15. Lessons learned & keterbatasan
Quality gate + watermark yang dijaga membuat kegagalan aman dan bisa diulang. Output LLM terdengar meyakinkan walau
keliru. ML tidak otomatis lebih baik daripada statistik. Keterbatasan: data sintetis, single node, rule dirancang untuk data latihan.

## 16. Future improvements
(1) Alert routing (Alertmanager + on-call) dan SLA human review agar batch tidak tertahan lama. (2) Secret manager +
login per service. (3) Validasi model independen dan drift monitoring.

## 17. Production deployment considerations
Orkestrasi managed: Cloud Composer hanya **rencana adaptasi** (DAG ke bucket, secret backend, IAM, image berisi
`msig_de`) dan belum di-deploy. Sebelum produksi diperlukan: persetujuan pemilik data atas rule DQ, review vendor/privasi
LLM, HA/TLS/DR, backup terjadwal, dan change management. Persetujuan: pemilik data klaim, security, compliance.

## Catatan feedback dari peserta lain
- Pertanyaan 1: bagaimana jika masalahnya bukan di sumber tetapi di mapping kita sendiri?
- Masukan: tambahkan SLA human review agar batch tidak tertahan terlalu lama.
