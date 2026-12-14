# M3 — Data Quality & Anomaly Detection · Presentation QA (trainer only)

Tanggal QA: 13 Desember 2026. Dokumen ini tidak ikut paket peserta.

## 1. Deck yang diperiksa

| Deck | Slide | Build | Lint statis (`--min-body 16`) | Visual QA (render) |
|---|---|---|---|---|
| `M3_Data_Quality_and_Anomaly_Detection_MSIG.pptx` (English, resmi) | 40 | `python3 18_M3_Presentation/build/build_M3.py` (dari `build/baseline/`, idempotent) | ERROR 0 · WARN 0 · INFO 39 | **TIDAK DILAKUKAN untuk versi final** (render dinonaktifkan atas permintaan user); hanya lint statis |
| `M3_Data_Quality_and_Anomaly_Detection_MSIG_ID.pptx` (Bahasa Indonesia) | 40 | langkah terakhir `build_M3.py` → `translate_deck.build_id()` dengan `build/id_translations.json` (0 paragraf belum diterjemahkan) | ERROR 0 · WARN 0 · INFO 39 | **TIDAK DILAKUKAN** (render dinonaktifkan); hanya lint statis |

Riwayat render: versi 58 slide dirender sekali via PowerPoint (r1, 80 dpi) sebelum render dihentikan; masalah visual yang ditemukan di r1 sudah diperbaiki di kode. Versi 40 slide (final) dan deck _ID **belum pernah dirender** — render-based visual QA NOT DONE for the final version (disabled at user request); static lint only.

INFO 39 = run < 16 pt yang tersisa: label section 11 pt (setiap slide), chip 11 pt, header blok kode 12 pt (bawaan `msig_deck.add_code`, slide 12, 16, 22, 24, 31), legenda node 11 pt (slide 2). Tidak ada teks body/tabel/kode < 16 pt. Teks di dalam chart native (sumbu, legenda chart di slide 18, 20, 26, 30) memakai format baseline dan tidak diperiksa lint.

## 2. Pemeriksaan isi

| Aspek | Hasil |
|---|---|
| Jumlah slide | 58 → **40** (≤ 40, ADDENDUM 3). EN dan _ID identik dalam jumlah, urutan, layout, dan notes. |
| Tipografi | Judul 30 pt satu baris (EN ≤ 52 karakter, ID ≤ 51); body 18 pt; tabel, kode, diagram, langkah demo 16 pt; ≤ 6 bullet per slide. Cover di-`bump_min_font(16)`. Empat slide chart baseline: semua teks lama dihapus dan dibangun ulang ≥ 16 pt. |
| Wajib §9 M3 | Lima kontrol (6, 7) · anatomi rule + data contoh (12, 13) · CLM_LATE_REPORTING ilustratif, kriteria LAB.md, late ≠ invalid ≠ fraud, tanpa kode kunci (14) · eskalasi (16) · baseline (18) · z-score vs robust (19) · fitur IF (21) · split training (22) · tanda decision_function (24) · threshold dari kuantil (25) + distribusi skor (26) · skor ≠ probabilitas (24, 26) · anomali tidak memengaruhi gate (28, 31, 32) · kinerja + keterbatasan dari evidence (29) · tiga demo format §11 (33–35) · knowledge check tanpa jawaban (36; jawaban di Trainer guide §9) · chip konteks/evidence. |
| Angka vs sumber | Semua angka dari evidence/kode/DB read-only: skenario A/B/C 11 Des 2026 (scenario_*.json); model ACTIVE v20261202064039, threshold 0.047546 (step11_train_anomaly.json = DB); recompute read-only 13 Des 2026 (`build/extract_m3_data.py` → `build/data/m3_chart_data.json`). |
| Kunci jawaban | Tidak ada jawaban knowledge check / solusi kunci di slide, notes, atau .md peserta. Lint: tidak ada pola kunci jawaban di notes. Notes slide 14 dan 37 hanya menyebut "jangan tampilkan folder kunci/". |
| Speaker notes | 40/40 terisi; Bahasa Indonesia; baris DURASI sesuai rencana 90 menit (total 90). Detail slide yang digabung dipertahankan di blok "DETAIL TAMBAHAN" (sumber: `build/data/m3_notes_v58.json`). |
| Terjemahan _ID | 652 paragraf unik di kamus; istilah teknis, nama file/function/tabel, perintah, status, chip tetap English; markup **bold**/`code` dipertahankan; judul ID dicek ≤ 60 karakter. |

## 3. Diskrepansi yang ditemukan dan dikoreksi

1. Angka skenario C/A di baseline basi (4–5 Jul, 116 vs 22 → 20.04, 0 vs 17 → 4.12; "1 quarantined · 86 published") → evidence 11 Des: 27 Jul 116 vs 36 → 13.33; 28 Jul 0 vs 34.5 → 5.87; A 87/0/87.
2. Threshold 0.0485 (output training lama v20261202074956) ≠ model ACTIVE 0.0475 → semua grafik/teks memakai model ACTIVE.
3. `outputs/anomaly/anomaly_model_evaluation.json` berasal dari retrain dataset v2 (model v20261211072558) yang tidak ada di DB → hanya dikutip sebagai keterbatasan (slide 29).
4. Notes baseline slide z-score memuat potongan solusi M3.4 → dihapus.
5. Notes slide ringkasan baseline memuat jawaban knowledge check → dipindah ke Trainer guide §9.
6. Grafik baseline (slide 18) masih memperlihatkan injeksi skenario C lama 4–5 Jul → dijelaskan di notes.

## 4. Sisa risiko / gap (jujur)

- Tanpa render: overflow hanya diperkirakan lint (heuristik). Risiko tertinggi: baris langkah demo (33–35) dengan perintah/SQL 2 baris di kotak 0.61 in; tabel 7 kolom (13, 17, 28); kartu body 18 pt di slide 12, 16, 22. Trainer disarankan membuka deck sekali di PowerPoint sebelum kelas.
- Teks di dalam chart native memakai ukuran baseline (bisa < 16 pt).
- Header blok kode 12 pt berasal dari `msig_deck.add_code` (shared, tidak diubah).
- `translate_deck.py` (shared) memperlakukan kunci kamus yang diawali "_" sebagai metadata → header `_dq_status` ditulis sebagai `code` agar dilewati penerjemah (workaround lokal).
- Bahasa: Storyboard, Trainer guide, dan QA dalam Bahasa Indonesia; Concept_to_Practicum_Mapping, Reference_Register, dan Data_Quality_Checklist tetap berbahasa Inggris seperti versi sebelumnya (isi dan nomor slide diperbarui).
