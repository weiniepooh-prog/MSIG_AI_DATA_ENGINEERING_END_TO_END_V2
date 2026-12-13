# M8 — Presentation Quality Assurance

**Tanggal QA:** 13 Desember 2026 (revisi; QA sebelumnya 3 Des 2026 untuk deck 15 + 8 slide).

**File yang diperiksa**

| File | Slide | Keterangan |
|---|---:|---|
| `M8_Presentation_and_Discussion_MSIG.pptx` | 24 (dari 15) | Deck trainer; dibangun dari `build/baseline/` oleh `build/build_M8.py` |
| `M8_Presentation_and_Discussion_MSIG_ID.pptx` | 24 | Versi Bahasa Indonesia (`build/id_translations.json`, 447 entri, 0 paragraf belum diterjemahkan) |
| `M8_Participant_Final_Presentation_Template.pptx` | 13 (dari 8) | Template kelompok: 2 slide panduan + 11 slide untuk 12 bagian |
| `M8_Participant_Final_Presentation_Template_ID.pptx` | 13 | Versi Bahasa Indonesia (`build/id_translations_template.json`, 173 entri, 0 belum diterjemahkan) |
| `M8_Participant_Evaluation_Scorecard.xlsx` | — | Diperiksa read-only oleh `check_scorecard()`: kategori E1–E8 dan bobot identik dengan rubrik → **tidak diubah** |

Perintah build: `python3 18_M8_Presentation/build/build_M8.py`. Skrip hanya membaca baseline dan file sumber; tidak menulis DB.

## 1. Jumlah slide dan durasi

| Cek | Hasil |
|---|---|
| Deck trainer ≤ 50 slide | ✓ 24 (23 CORE + 1 referensi opsional) |
| Rencana 90 menit | ✓ Briefing 10 (slide 1–15) + presentasi kelompok 40 (template) + pertanyaan 20 (16–17) + feedback & produksi 15 (18–22) + penutup 5 (23) |
| Jadwal per jumlah kelompok | ✓ Slide 4 mengikuti LAB.md M8.4 (4 kelompok 10+5; 5–6 kelompok 7+3–5; 7+ kelompok 5 menit) |
| Wrap-up (16.15–17.00) terpisah | ✓ Slide 23 dan Trainer Guide |

## 2. Isi wajib (spec §9 M8)

| Persyaratan | Lokasi |
|---|---|
| Struktur presentasi 12 bagian (business problem … production recommendations) | Trainer slide 5–6 (kolom: What to show, Evidence required, Kerangka); template T-3 sampai T-13 |
| Prompt per bagian + chip *EVIDENCE REQUIRED* | Setiap slide template: chip EVIDENCE REQUIRED + chip ACTUAL EVIDENCE / EXPECTED OUTPUT / PROPOSED ONLY |
| Pembedaan ACTUAL EVIDENCE vs EXPECTED OUTPUT, serta cara mengutip run_id / file evidence | Trainer slide 10; template T-2 (pola footer Source dengan run_id + path evidence); T-11 (prediksi vs aktual) |
| Kriteria evaluasi konsisten dengan rubrik | Trainer slide 13–15 = `M8_Technical_Assessment_Rubric.md` §1, §3, §7; scorecard dicek otomatis |
| Pertanyaan diskusi khusus peserta | Trainer slide 16–17 (12 pertanyaan). Arah jawaban hanya ada di Trainer Guide §6 dan Question Bank §10 (trainer only) |
| Workshop vs production berbasis `known_limitations.md` | Trainer slide 19 (lima label §1) dan 20–21 (ID limitation per baris; kolom produksi berlabel PROPOSED) |

## 3. Kebocoran kunci jawaban

- Speaker notes ikut paket peserta. Notes lama slide 6, 7, 10, 12 dan 13 berisi arah jawaban, sehingga dipindah ke Trainer Guide §6.
- Notes baru hanya berisi tujuan, cara fasilitasi, durasi dan pertanyaan. Arah jawaban ada di file `*Trainer*` / `*Question_Bank*`, yang dikecualikan dari paket peserta.
- File yang ikut paket (Storyboard, Rubric, Gap Analysis, Reference Register, Concept-to-Practicum Mapping) tidak berisi kunci jawaban.

## 4. Konsistensi fakta (deck vs sumber)

| Temuan | Sebelum | Sesudah | Sumber |
|---|---|---|---|
| Demo live | step20 dijalankan live | Hanya langkah read-only (cek.py M7, JSON skenario, satu halaman Streamlit) | LAB M8: "Semua exercise M8 tidak menulis ke database" |
| Durasi per kelompok | 7 + 5 menit | Opsi M8.4 | LAB.md M8.4 |
| Kerangka presentasi | "6-part outline" | Kerangka 17 bagian → 12 bagian | `m8_kerangka_presentasi.md` |
| Latensi LLM | 36–135 s | 37–135 s | known_limitations LL-3 (D 37,970 ms; B 73,466 ms) |
| Referensi limitation | #3 / #5 / #12 | ID (MP-1, MP-4, LL-1–LL-4, …) | known_limitations.md |
| 107 tes | tanpa tanggal | "full suite, 3 Dec 2026" | ME-9: suite saat ini berisi 185 tes |
| Scorecard vs rubrik | — | Konsisten; tidak diubah | `check_scorecard()` |

## 5. Lint statis (`18_Presentation_Tools/lint_deck.py`)

| Deck | ERROR | WARN | INFO |
|---|---:|---:|---:|
| Trainer EN | 0 | 12 | 24 |
| Trainer ID | 0 | 13 | 24 |
| Template EN | 0 | 6 | 13 |
| Template ID | 0 | 5 | 13 |

Semua WARN adalah heuristik "kemungkinan overflow" (judul panjang, sel tabel, blok kode). Pada render sebelum penghentian (lihat §6), slide yang ditandai tidak menunjukkan overflow.

## 6. Visual QA

- **Render-based visual QA NOT DONE for the final version (disabled at user request); static lint only.**
- Sebelum penghentian, keempat deck dirender lewat PowerPoint dan **semua** slide dilihat: EN trainer 24, EN template 13, ID trainer 24 dan ID template 13 (render ke-3).
- Build final (13 Des 2026) dibandingkan dengan build yang dirender itu. Teks, posisi dan ukuran semua shape **identik**, tetapi deck final sendiri tidak dirender ulang.
- Perbaikan dari render sebelumnya:
  - nomor slide hilang di slide baru;
  - "Source: Source:" di footer template;
  - satu baris menjadi bold seluruhnya;
  - label node flow wrap;
  - chip "PROPOSED — NOT IMPLEMENTED" wrap, diganti "PROPOSED ONLY";
  - header "Kerangka §" wrap;
  - callout menempel tabel (tinggi baris diubah menjadi 0,62).
- Catatan ID: label langkah slide 8 wrap menjadi 2 baris tetapi masih muat.
- Insiden render: satu render menghasilkan PDF deck M1 dengan nama M8, karena presentasi aktif di PowerPoint salah. Deck sudah dirender ulang dan diverifikasi dengan `pdftotext` (bug `render_deck.py`).

**Font:** slide baseline yang dipertahankan memakai body 13–15 pt, di bawah preferensi 18–24 pt. Slide baru memakai 14–16 pt untuk tabel padat. Ini gap yang tersisa.

## 7. Speaker notes

- Semua 24 slide trainer dan 13 slide template punya notes Bahasa Indonesia (`TRAINER_NOTES` / `TEMPLATE_NOTES`).
- Deck `_ID` membawa notes yang sama.
- Notes trainer identik dengan Trainer Guide §10; notes template sama dengan §11.

## 8. Keterbatasan

- Belum ada output peserta, jadi semua evaluasi tetap kosong sampai sesi.
- Rubric, Question Bank dan Gap Analysis tetap berbahasa Inggris (hanya ditambal). Dokumen yang ditulis ulang memakai Bahasa Indonesia.
- Bug toolkit: `Deck.new_slide` tidak menambahkan nomor slide. Tidak diperbaiki karena `msig_deck.py` tidak boleh diubah; diatasi lokal dengan `ensure_slide_numbers` di `build_M8.py`.
