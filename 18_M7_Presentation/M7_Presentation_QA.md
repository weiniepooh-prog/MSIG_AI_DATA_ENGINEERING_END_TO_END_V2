# M7 — Presentation QA

> Dokumen QA internal (dikecualikan dari paket peserta, pola `*Presentation_QA*`). Last verified: 2026-12-13.

**Deck:** `M7_End_To_End_Project_Workshop_MSIG.pptx` (EN) dan `M7_End_To_End_Project_Workshop_MSIG_ID.pptx` (Bahasa Indonesia) — masing-masing **36 slide** (35 CORE + 1 referensi), LAYOUT_WIDE 13,33 × 7,5 in, urutan dan nomor slide identik.
**Build:** `python3 18_M7_Presentation/build/build_M7.py` (dari `build/baseline/`, idempoten; menulis EN lalu `_ID` via `translate_deck.build_id` + `build/id_translations.json`). Notes: `build/notes_M7.py` (`FINAL`, 1–36).

## 1. Riwayat jumlah slide
| Versi | Slide | Keterangan |
|---|---|---|
| Baseline | 25 | alur lama "Step 1–7", angka evidence usang |
| Enhancement v1 | 46 | +perjalanan claim 18127, 7 skenario × (setup, hasil), demo, 2 knowledge check |
| **Final (ADDENDUM 3)** | **36** | maks 40 slide + tipografi: 23 slide baseline dihapus (dibangun ulang bersih / digabung), 4 lensa → 1, 2 KC → 1, readiness/stack/schema/arsitektur → notes slide 4/11 |

## 2. Technical QA
| Cek | Hasil |
|---|---|
| `lint_deck.py --min-body 16` EN | **0 ERROR · 0 WARN** |
| `lint_deck.py --min-body 16` `_ID` | **0 ERROR · 0 WARN** (1 WARN slide 11 diperbaiki dengan memendekkan teks ID) |
| Run < 16 pt | hanya chip/tag konteks (10–11 pt), label section (11), legend (11), footer sumber (10), label PASS (12), kicker cover (13) |
| Judul | 30 pt, satu baris; EN ≤ 55 karakter (maks 55: slide 8), ID ≤ 60 |
| Font | hanya font tema (tanpa nama eksplisit) + Menlo untuk kode |
| Speaker notes | 36/36 Bahasa Indonesia (TUJUAN · BUKA DENGAN · JELASKAN · CONTOH · TANYA · MISKONSEPSI · TRANSISI · DURASI); detail slide yang digabung di bagian *DETAIL DARI SLIDE YANG DIGABUNG*; tanpa jawaban KC (lint pola kunci: bersih) |
| Nomor slide | placeholder sldNum disalin ke slide baru (toolkit tidak meng-clone-nya) |
| `_ID` | 0 paragraf belum diterjemahkan; istilah teknis, nama file/fungsi/tabel, perintah, status, dan label chip tetap English |

## 3. Execution QA (fakta vs proyek)
| Item | Diverifikasi terhadap |
|---|---|
| Urutan 19 task, FAILURE_TASKS, BLOCKED vs FAILED, NO_RETRY | `msig_de/pipeline.py` |
| Nilai claim 18127 / run A | `16_Technical_Documentation/WORKED_EXAMPLES.md` A + SQL read-only 2026-12-13 |
| Angka skenario 1–7 | `15_Execution_Evidence/11_scenarios/scenario_A/B/C/D.json`, WORKED_EXAMPLES B/E |
| Klaim terlambat 18104/18116, 601/18,061 | SQL read-only (`warehouse.fact_claim`, `monitoring.batch_metrics`) |
| Perintah | `step05_incremental_load.py` argumen `--simulate/--inject-source/--inject/--rerun`; LAB M7.1–M7.14; tidak ada perintah baru |
| Halaman Streamlit (22 halaman, 8 section) | `12_Application/app.py` |
| Tag bukti | ACTUAL EVIDENCE (slide 6–8, 15, 17, 19, 21, 23, 25, 27) vs EXPECTED OUTPUT (slide setup 14–26 genap) |
| Chip konteks | TERMINAL / CLI, VS CODE, STREAMLIT UI, DATABASE CLIENT, AIRFLOW UI, GRAFANA UI; perintah penulis DB diberi chip merah WRITES LAB DB · TRAINER-AUTHORISED |

## 4. Visual QA (jujur)
- Render v1 (46 slide, 2 putaran r1/r2, 80 dpi) dilihat semua slide sebelum render dihentikan; perbaikan: tabel perjalanan meluber, label PASS salah tempat, judul terlalu panjang, label heksagon terpotong, `config.yaml` terpotong, baris kode kosong di lensa observability.
- **Render-based visual QA TIDAK dilakukan untuk versi final 36 slide (EN dan `_ID`)** — render dinonaktifkan atas permintaan pengguna (ADDENDUM 2). QA final = lint statis + panjang teks konservatif. Disarankan trainer membuka kedua deck sekali di PowerPoint sebelum sesi (terutama slide 2, 6–8, 15–27, 29, 32–33).

## 5. Instructional QA
| Cek | Hasil |
|---|---|
| Alur WHY → WHAT → HOW → IMPLEMENTATION → OUTPUT → VALIDATION → HANDS-ON | 2 (why) → 3–4 (goal, recap) → 5–9 (journey + kode) → 10 (demo) → 11–13 (persiapan, LAB) → 14–27 (skenario) → 28–31 (demo 2, lensa, app, KC) → 32–35 (acceptance, hand-over) |
| Demo | 2 slide (10 read-only, 28 trainer-authorised) |
| Knowledge check | 1 slide (31), 6 pertanyaan; jawaban hanya di `M7_Trainer_Workshop_Guide.md` §10 |
| Batas klaim | workshop ≠ compliance (29), prototipe ≠ siap produksi (32) |

## 6. Keamanan
- Tidak ada isi `.env`, kunci, password, connection string di slide/notes/dokumen; `kunci/` dan `trainer_only/` tidak dikutip.
- `prometheus_alerts.png` tidak dipakai (path lokal berisi nama pengguna).

## 7. Keterbatasan & keputusan terbuka
1. Slide skenario (tabel + kartu) melebihi pedoman ≈ 45 kata/slide; kartu isi 18 pt, tabel 16 pt.
2. Durasi: LAB ±115 menit vs slot 90 menit → M7.13, step20 G/V3, M7.8 Jalur Lengkap opsional.
3. Tidak ada skenario step20 untuk late-arriving data; slide 19 memakai klaim terlambat alami run A.
4. LAB.md memakai nomor halaman Streamlit lama (dipetakan di slide 30).
5. Visual QA final belum berbasis render (lihat §4).
