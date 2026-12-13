# M8 — Kerangka Presentasi Kelompok (17 bagian, ±10 menit + diskusi)

Kelompok: TODO · Skenario M7: TODO · Durasi yang diberikan trainer: TODO menit · Mode LLM yang dipakai: TODO

> Isi tiap bagian dengan **bukti nyata** milik kelompok (angka, path file, screenshot, output command).
> Pola per bagian: klaim → bukti → makna bagi bisnis → batasan. Satu bagian tidak harus satu slide.
> Tandai setiap komponen: **[implemented]**, **[konseptual]**, atau **[mock]**. Beri label screenshot: live / rekaman.
> Ganti semua penanda tugas (placeholder) dengan isian Anda. Cek: `python 17_Praktikum/cek.py M8`

## 1. Business problem (30 dtk)
TODO (salin dan ringkas dari lembar kerja M7 bagian 1)

## 2. Tujuan & kriteria keberhasilan (20 dtk)
TODO (apa yang dianggap berhasil, dan bagaimana mengukurnya)

## 3. Arsitektur end-to-end (45 dtk)
TODO (diagram dari M1 `m1_arsitektur.md`; tandai implemented vs konseptual; tandai posisi Detect / Enrich / Diagnose)

## 4. Data & model data (20 dtk)
TODO (dataset sintetis yang dipakai; source → staging → warehouse)

## 5. Ingestion: full, incremental, watermark, idempotency (40 dtk)
TODO (bukti rerun 0 baris; watermark sebelum/sesudah)

## 6. AI-assisted SQL (30 dtk)
TODO (SQL dari AI + cara verifikasi; satu kesalahan AI yang tertangkap)

## 7. Data quality & quality gate (40 dtk)
TODO (rule gagal, severity, keputusan gate dari M7 bagian 5)

## 8. Anomaly detection (30 dtk)
TODO (skor, threshold, flag dari M7 bagian 6; mengapa anomali tidak memblokir)

## 9. Orkestrasi (30 dtk)
TODO (task yang gagal / di-retry dari M7 bagian 7; DAG bila ada)

## 10. Observability (30 dtk)
TODO (panel / alert / tabel monitoring dari M7 bagian 8)

## 11. AI integration: risk enrichment & diagnosis LLM (45 dtk)
| Peran AI | Contoh di proyek kami | Kapan TIDAK boleh dipercaya begitu saja |
|---|---|---|
| AI-assisted (copilot SQL) | TODO | TODO |
| AI-enabled pipeline (detect / enrich) | TODO | TODO |
| AI-powered DataOps (diagnose) | TODO | TODO |

## 12. Governance & security (40 dtk)
TODO (3 kontrol terpenting dari checklist M6 + 1 celah yang masih ada)

## 13. Demo skenario M7: prediksi vs aktual, remediation, safe rerun (90 dtk)
TODO (prediksi vs aktual; keputusan review diterima/ditolak; enam pemeriksaan safe rerun; `scenario_<X>.json`)

## 14. Testing & validasi (20 dtk)
TODO (output `cek.py`, ekspektasi step20 yang lulus/gagal)

## 15. Lessons learned & keterbatasan (30 dtk)
TODO

## 16. Future improvements (20 dtk)
TODO (minimal dua item yang belum diimplementasikan, diprioritaskan)

## 17. Production deployment considerations (40 dtk)
TODO (gap ke produksi; Cloud Composer hanya sebagai rencana adaptasi; siapa yang harus menyetujui)

## Catatan feedback dari peserta lain (diisi saat diskusi)
- Pertanyaan 1: TODO
- Masukan: TODO
