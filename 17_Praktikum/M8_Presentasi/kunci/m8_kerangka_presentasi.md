# M8 — Kerangka Presentasi Kelompok (CONTOH JAWABAN)

Kelompok: Contoh trainer · Skenario: B (feed klaim rusak)

## Slide 1 — Masalah bisnis
Feed klaim mengirim nominal negatif dan status asing. Tanpa kontrol, laporan klaim harian dan cadangan klaim salah.

## Slide 2 — Arsitektur pipeline
Diagram M1: source → extract (composite watermark) → staging → quality gate → warehouse → rekonsiliasi → commit
watermark. AI ada di tiga titik: Detect (sebelum gate), Enrich (setelah gate), Diagnose (saat gagal/diblok).

## Slide 3 — Apa yang terjadi saat demo
Prediksi = aktual: BLOCKED, 0 baris terpublish (16.962 → 16.962), watermark diam. Setelah perbaikan di sumber:
SUCCESS, 16.995 klaim, tanpa duplikat. Screenshot: Prometheus alert `QualityGateFailed` firing.

## Slide 4 — Peran AI dan batasannya
| Peran AI | Contoh di skenario kami | Kapan TIDAK boleh dipercaya begitu saja |
|---|---|---|
| AI-assisted (copilot SQL) | Qwen menulis SQL klaim 2026 per product line, cocok dengan referensi (5.842 klaim) | saat tidak ada verifikasi independen; fan-out bisa +553% tanpa error |
| AI-enabled pipeline (detect / enrich) | robust seasonal F1 0,889 > Isolation Forest 0,333; skor risiko AUC 0,67 | skor risiko lemah dan hanya saran; anomali = investigasi, bukan penolakan |
| AI-powered DataOps (diagnose) | diagnosis LLM terstruktur & tervalidasi | 2 dari 5 hipotesis Qwen keliru, jadi human review wajib |

## Slide 5 — Governance & keamanan
Kontrol terpenting: role least privilege (23/23 uji allow/deny), payload LLM disanitasi + deteksi prompt injection,
human review untuk semua output AI. Celah: secrets masih di `.env`, approval workflow belum ada.

## Slide 6 — Pelajaran & langkah berikutnya
- Berhasil: quality gate + watermark setelah rekonsiliasi membuat kegagalan aman dan bisa diulang.
- Risiko: output LLM terdengar meyakinkan walau keliru; ML tidak otomatis lebih baik dari statistik.
- Langkah pertama di tim kami: terapkan rekonsiliasi + commit watermark setelah publish di pipeline klaim yang ada.

## Catatan feedback dari peserta lain
- Pertanyaan 1: bagaimana jika masalahnya bukan di sumber tetapi di mapping kita sendiri?
- Masukan: tambahkan SLA human review agar batch tidak tertahan terlalu lama.
