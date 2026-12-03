# M7 — Lembar Kerja Kelompok (CONTOH JAWABAN)

Kelompok: Contoh trainer · Anggota: — · Skenario yang dipilih: B (feed klaim rusak)

## 1. Masalah bisnis

Feed klaim harian mengirim nominal negatif dan status yang tidak dikenal. Jika lolos, laporan total klaim dan cadangan
klaim harian salah, dan tim keuangan bisa mengambil keputusan dari angka keliru.

## 2. Prediksi SEBELUM menjalankan

| Pertanyaan | Prediksi kami |
|---|---|
| Status run pertama | BLOCKED |
| Apakah watermark maju? | tidak |
| Apakah ada data yang masuk warehouse? | tidak ada sama sekali (publish atomik) |
| Alert / insiden apa yang muncul? | QualityGateFailed + insiden CRITICAL + diagnosis LLM |

## 3. Hasil aktual (scenario_B.json)

| Ekspektasi | Lulus? | Nilai aktual |
|---|---|---|
| first run BLOCKED | ✅ | BLOCKED |
| gate FAIL with CRITICAL rule(s) | ✅ | CLM_AMOUNT_POSITIVE, CLM_STATUS_VALID + 2 GX |
| nothing published while blocked | ✅ | fact_claim 16.962 → 16.962 |
| watermark NOT committed while blocked | ✅ | tetap 2026-07-08 19:51:18+07 |
| recovery rerun SUCCESS + held claims published | ✅ | fact_claim 16.962 → 16.995, distinct claim_number = 16.995 |

Prediksi tepat. Yang mengejutkan: rule dasarnya hanya ERROR, tetapi naik menjadi CRITICAL karena tingkat gagal > 5%.

## 4. Diagnosis (peran AI + manusia)

- Mode: OFFLINE_MOCK (uji coba REAL_API Qwen di M5 juga VALID).
- Masuk akal: penyebab "feed upstream bermasalah" didukung bukti rule yang gagal. Hipotesis Qwen tentang
  "159 vs 74 baris" dan "status quality_gate SUCCESS" keliru (salah membaca konteks).
- Keputusan reviewer: approve remediation di **sumber** (bukan di warehouse), tolak saran mengubah aturan gate.

## 5. Perbaikan & rerun aman

- Perbaikan: koreksi nominal negatif & status di `source.claims` (batch di atas watermark), lalu rerun.
- Tidak ada duplikat: fact_claim 16.995 = 16.995 claim_number distinct.
- Watermark baru maju setelah sukses: 2026-07-08 19:51 → 2026-07-09 21:41.

## 6. Prototipe kelompok

- [x] rule DQ baru (M3) aktif dan muncul di `monitoring.dq_results`

Modifikasi + bukti: `CLM_LATE_REPORTING` (WARNING/RECORD) aktif lewat `MSIG_EXTRA_RULES`. Di checklist DQ muncul
"CLM_LATE_REPORTING | claims | WARNING | RECORD | … | 11 | ❌ fail", sedangkan gate tetap PASS_WITH_WARNINGS.
