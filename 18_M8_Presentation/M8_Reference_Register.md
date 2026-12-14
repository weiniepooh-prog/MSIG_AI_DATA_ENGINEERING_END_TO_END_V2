# M8 — Reference Register

**Tanggal verifikasi:** 13 Desember 2026 (revisi deck 23 + 13 slide setelah pemadatan tipografi; referensi eksternal dari verifikasi 3 Des 2026).

Referensi eksternal hanya mendukung **prinsip evaluasi**. Bobot rubrik adalah **proposed instructional rubric** dari
master prompt M8, bukan turunan sumber eksternal mana pun.

Nomor slide di bawah mengacu pada deck trainer `M8_Presentation_and_Discussion_MSIG.pptx` (23 slide). Versi Bahasa
Indonesia `M8_Presentation_and_Discussion_MSIG_ID.pptx` memakai nomor slide yang sama. "T-n" = slide n pada template
`M8_Participant_Final_Presentation_Template.pptx` / `_ID.pptx` (13 slide).

## A. Referensi eksternal

| # | Referensi | Organisasi / penulis | Tahun / versi | URL / DOI | Klaim yang didukung | Slide | Status |
|---|---|---|---|---|---|---|---|
| 1 | AI Risk Management Framework (AI RMF 1.0), NIST AI 100-1 | NIST | 2023 | doi:10.6028/NIST.AI.100-1 | AI harus valid, reliable, accountable; MAP = konteks dan intended use | 13, 21, 23 | Verified (M5/M6) |
| 2 | ISO/IEC 25010:2023 — SQuaRE — Product quality model | ISO/IEC JTC 1 | Edisi 2, 2023-11 | https://www.iso.org/standard/78176.html | Model kualitas untuk menetapkan kriteria penerimaan → evaluasi expected vs actual | 12, 23 | Verified — katalog iso.org |
| 3 | The ML Test Score: A Rubric for ML Production Readiness | Breck, Cai, Nielsen, Salib, Sculley | 2017, IEEE Big Data | doi:10.1109/BigData.2017.8258038 | Test dan monitoring sebagai bukti kesiapan produksi ML | 13, 23 | Verified (M5) |
| 4 | Hidden Technical Debt in Machine Learning Systems | Sculley et al. | 2015, NeurIPS | proceedings.neurips.cc | Prototype ML yang berjalan belum tentu siap produksi | 23 (prinsip di balik slide 18–20) | Verified (M5) |
| 5 | OWASP Top 10 for LLM Applications 2025 | OWASP GenAI Security Project | 2025 | https://genai.owasp.org | Penanganan output LLM, excessive agency (pertanyaan diskusi) | 23 (prinsip di balik slide 16) | Verified (M5/M6) |
| 6 | Apache Airflow documentation | Apache Software Foundation | 2.10.x | https://airflow.apache.org/docs | Konsep orkestrasi pada pertanyaan diskusi | 23 (prinsip di balik slide 16) | Verified (M5) |
| 7 | M1–M7 Reference Registers | Paket training ini | 2026 | `18_M*_Presentation/*_Reference_Register.md` | Sitasi per modul | 23 | Internal |

## B. Artefak proyek (implementasi referensi trainer)

| Artefak | Klaim yang dipakai | Slide |
|---|---|---|
| `PROJECT_STATUS.md` | 39/39 ekspektasi skenario; 107 tes lulus (full suite 3 Des 2026); praktikum 89/89 (macOS); status komponen (REAL_API dieksekusi, Anthropic tidak, Composer illustrative, Supabase blocked, Kafka/Docker blocked, aksi tulis Streamlit tidak dieksekusi) | 2, 3, 18–20 |
| `15_Execution_Evidence/11_scenarios/scenario_B.json` | Run `inc_20261211T072342_b14c06` BLOCKED, rerun `inc_20261211T072456_24fa5c` SUCCESS; checks 9/9; gate FAIL (4 rule CRITICAL); 27 baris dikarantina; LLM REAL_API OpenRouter `qwen/qwen3.8-flash`, 73,466 ms | 8, 10, 12, T-2 |
| `15_Execution_Evidence/11_scenarios/scenario_A.json` | Run `inc_20261211T072338_5d9da6`; `fact_claim` 17,594 → 17,641 | 8, 15 (bank) |
| `15_Execution_Evidence/11_scenarios/scenario_D.json`, `scenario_summary.md` | Transient retry lalu publish fatal FAILED; latensi 37,970 ms; total 39/39 | 7, 16 |
| `15_Execution_Evidence/screenshots/*.png`, `12_application/screenshots/pipeline_reconciliation.png` | Screenshot referensi asli berlabel TRAINER REFERENCE | 7 |
| `16_Technical_Documentation/known_limitations.md` | §1 lima klasifikasi; MP-1 (ROC-AUC 0.6738), MP-4 (F1 0.333 vs 0.889), AD-1, AD-3, AD-4, LL-1–LL-4 (latensi 37–135 s), SE-3/4/5/9, SQ-1/3, IN-1/2/8/10/11, SC-1/2/4/8, ME-1/2/8/9, MI-10/11/13/14; §10 workshop vs production | 3, 9, 18, 19, 20 |
| `16_Technical_Documentation/EXECUTION_LIFECYCLES.md` | Siklus run, retry vs NO_RETRY, safe rerun | 8, 16, 23 |
| `msig_de/pipeline.py` (baris 402, `NO_RETRY`) | Task tanpa retry: quality_gate, warehouse_publish, reconciliation, commit_watermark, schema_validation | 16 (bank / guide §6) |
| `17_Praktikum/M8_Presentasi/LAB.md` | M8.4 jadwal (4 kelompok 10+5; 5–6 kelompok 7+3–5; 7+ kelompok 5 menit); M8.5 rubrik LAB dan tiga pengurang nilai; semua exercise M8 read-only | 4, 13, 14 |
| `17_Praktikum/M8_Presentasi/latihan/m8_kerangka_presentasi.md` | Kerangka 17 bagian → 12 bagian presentasi (kolom "Kerangka") | 5, 6, T-1, T-3–T-13 |
| `17_Praktikum/cek.py` (`cek_m8`) | Hanya memeriksa file kerangka tidak berisi TODO; tidak membaca deck | T-1 |
| `17_Praktikum/M7_Workshop/LAB.md` | Skenario A–G, modifikasi kelompok (M7.13), lembar kerja §1–2 | 3, 8, T-3, T-6 |
| `12_Application/views/20_run_trace.py` | Halaman Streamlit "H. Execution History & Evidence → Run ID Traceability" | 8, T-9 |
| `M8_Technical_Assessment_Rubric.md` | E1–E8 dan bobot; §7 pengurang; §8 pemetaan ke 12 bagian | 13, 14 |
| `M8_Participant_Evaluation_Scorecard.xlsx` | Kategori dan bobot identik dengan rubrik (dicek read-only oleh `build_M8.py`; tidak diubah) | 13 |

## C. Tidak terverifikasi / tidak dipakai

- **Target praktik ≥ 4.0 / 5** disebut di prompt M8 tetapi tidak ditemukan di silabus atau materi proyek. Ditampilkan
  sebagai "to be confirmed".
- Angka "107 tes" bertanggal 3 Des 2026. Suite saat ini berisi 185 tes, dan integration test yang menulis DB belum
  dijalankan ulang (`known_limitations.md` ME-9). Deck menampilkan angka ini dengan tanggalnya.
- Tidak ada angka dampak bisnis, produktivitas, atau kinerja peserta yang dikutip, karena belum ada datanya.
