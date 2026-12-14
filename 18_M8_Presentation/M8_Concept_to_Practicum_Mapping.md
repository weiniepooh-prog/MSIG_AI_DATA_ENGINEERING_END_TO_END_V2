# M8 — Pemetaan Konsep ke Praktikum

> Dokumen pendukung (ikut paket peserta). Peta ini menghubungkan slide M8 dengan praktikum
> `17_Praktikum/M8_Presentasi/LAB.md` dan file bukti yang dipakai kelompok. Kunci jawaban tidak ada di sini.
> **Semua exercise M8 tidak menulis ke database.** Semua langkah di bawah bersifat read-only.

## 1. Slide trainer → bagian LAB

| Slide trainer | Konsep | LAB M8 | Yang dikerjakan kelompok |
|---|---|---|---|
| 2–4 | Business question, tujuan, jadwal 90 menit | M8.4 (jadwal per jumlah kelompok) | Tahu durasi presentasi dan sesi tanya jawab kelompoknya |
| 5–6 | Struktur 12 bagian | M8.2 (`latihan/m8_kerangka_presentasi.md`, 17 bagian) | Isi kerangka dulu, lalu salin ke template |
| 7–8 | Demo berbasis perilaku; resep demo read-only 7 langkah | M8.3 | Siapkan satu klaim + run_id; demo LIVE atau RECORDED (diberi label) |
| 9 | Peran AI dan kapan AI tidak diperlukan | Kerangka §6, §8, §11 | Sebut mode LLM; tunjukkan satu kontrol terhadap output AI |
| 10–11 | Label evidence; self-check 6 poin | M8.2 + Validasi (`cek.py M8`) | Beri label setiap angka; jalankan `python 17_Praktikum/cek.py M8` |
| 12–14 | Klaim → test → bukti; rubrik E1–E8 dan bobot; pengurang nilai | M8.5 | Cocokkan setiap bagian dengan kategori rubrik |
| 15–16 | Pertanyaan diskusi | M8.4 (sesi tanya jawab) | Siapkan bukti untuk menjawab "show me the evidence" |
| 17 | Feedback spesifik dan diprioritaskan | M8.5 + `M8_Project_Feedback_Template.md` | Beri dan terima feedback dengan format template |
| 18–20 | Lima label limitation; workshop vs production | Kerangka §16–17 | Tandai usulan sebagai PROPOSED; kutip ID `known_limitations.md` |
| 21–22 | Peluang dan penutup | — | Satu peluang yang dimulai dari masalah bisnis |

## 2. Bagian template → sumber bukti

| Bagian (template) | Kerangka | Bukti yang dikutip (contoh lokasi) | Label |
|---|---|---|---|
| 1 Business problem (T-3) | §1–2 | Lembar kerja M7 §1–2 | EXPECTED OUTPUT (prediksi) |
| 2 Arsitektur (T-4) | §3 | `17_Praktikum/M1_Fundamentals/latihan/m1_arsitektur.md` + run_id | ACTUAL EVIDENCE / CONCEPTUAL ONLY |
| 3 Data flow (T-5) | §4–5 | `scenario_<X>.json` (`reconciliation`), Streamlit D. Pipeline & Rekonsiliasi | ACTUAL EVIDENCE |
| 4 Implementasi teknis (T-6) | §5, M7 §13 | Path file yang diubah + output (modifikasi M7.13) | ACTUAL EVIDENCE |
| 5 Data quality (T-7) | §7 | Blok `gate` di `scenario_<X>.json`; Streamlit F. Monitoring → Profiling & Data Quality | ACTUAL EVIDENCE |
| 6 Integrasi AI (T-8) | §6, §8, §11 | `llm.mode` + `llm_diagnosis`; `cek.py M2` | ACTUAL / SIMULATED RESULT (OFFLINE_MOCK) |
| 7 Monitoring (T-9) | §9–10 | Screenshot Airflow/Grafana berlabel LIVE/RECORDED; Streamlit H. Run ID Traceability | ACTUAL EVIDENCE |
| 8 Governance (T-10) | §12 | `m6_governance_checklist.md` + `cek.py M6` | ACTUAL EVIDENCE |
| 9 Execution evidence (T-11) | §13–14 | `checks` di `scenario_<X>.json` + `cek.py M7` | EXPECTED vs ACTUAL berdampingan |
| 10–11 Tantangan & pelajaran (T-12) | §15 | Error, check gagal, screenshot | ACTUAL EVIDENCE |
| 12 Rekomendasi produksi (T-13) | §16–17 | `M8_Production_Readiness_Gap_Analysis.md` Part B; `known_limitations.md` §10–11 | PROPOSED ONLY |

## 3. Batas

- `cek.py M8` hanya memeriksa bahwa file kerangka tidak berisi TODO. Skrip ini tidak membaca deck dan tidak menilai isi.
- Run_id referensi trainer (misalnya skenario B `inc_20261211T072342_b14c06`) hanya contoh format. Kelompok mengutip
  run_id **miliknya sendiri**.
- Cloud Composer, Alertmanager receiver, secret manager dan drift monitoring **tidak** ada di repository
  (`known_limitations.md` IN-10, MI-10, MI-11, MI-14). Sebut sebagai CONCEPTUAL atau PROPOSED, bukan sebagai komponen yang berjalan.
