# M8 — Presentation Quality Assurance

**Tanggal QA:** 13 Desember 2026 (revisi kedua: pemadatan + tipografi ADDENDUM 3; QA sebelumnya 3 Des 2026 untuk deck 15 + 8 slide).

**File yang diperiksa**

| File | Slide | Keterangan |
|---|---:|---|
| `M8_Presentation_and_Discussion_MSIG.pptx` | 23 (baseline 15 → 24 → 23) | Deck trainer; dibangun dari `build/baseline/` oleh `build/build_M8.py`. Hanya cover yang dipertahankan dari baseline; semua slide lain dibangun ulang |
| `M8_Presentation_and_Discussion_MSIG_ID.pptx` | 23 | Versi Bahasa Indonesia (`build/id_translations.json`, 0 paragraf belum diterjemahkan) |
| `M8_Participant_Final_Presentation_Template.pptx` | 13 (dari 8) | Template kelompok: 2 slide panduan + 11 slide untuk 12 bagian |
| `M8_Participant_Final_Presentation_Template_ID.pptx` | 13 | Versi Bahasa Indonesia (`build/id_translations_template.json`, 0 belum diterjemahkan) |
| `M8_Participant_Evaluation_Scorecard.xlsx` | — | Diperiksa read-only oleh `check_scorecard()`: kategori E1–E8 dan bobot identik dengan rubrik → **tidak diubah** |

Perintah build: `python3 18_M8_Presentation/build/build_M8.py`. Skrip hanya membaca baseline dan file sumber; tidak menulis DB.

## 1. Jumlah slide dan durasi

| Cek | Hasil |
|---|---|
| Deck trainer ≤ 40 slide (ADDENDUM 3); template ≤ 15 | ✓ 23 (22 CORE + 1 referensi opsional); template 13 |
| Rencana 90 menit | ✓ Briefing 10 (slide 1–14) + presentasi kelompok 40 (template) + pertanyaan 20 (15–16) + feedback & produksi 15 (17–21) + penutup 5 (22) |
| Jadwal per jumlah kelompok | ✓ Slide 4 mengikuti LAB.md M8.4 (4 kelompok 10+5; 5–6 kelompok 7+3–5; 7+ kelompok 5 menit) |
| Wrap-up (16.15–17.00) terpisah | ✓ Slide 4, 22 dan Trainer Guide |

## 2. Isi wajib (spec §9 M8)

| Persyaratan | Lokasi |
|---|---|
| Struktur presentasi 12 bagian (business problem … production recommendations) | Trainer slide 5–6 (kolom: Part, What to show, Evidence required; § kerangka di notes); template T-3 sampai T-13 |
| Prompt per bagian + chip *EVIDENCE REQUIRED* | Setiap slide template: chip EVIDENCE REQUIRED + chip ACTUAL EVIDENCE / EXPECTED OUTPUT / PROPOSED ONLY |
| Pembedaan ACTUAL EVIDENCE vs EXPECTED OUTPUT, serta cara mengutip run_id / file evidence | Trainer slide 10; template T-2 (pola footer Source dengan run_id + path evidence); T-11 (prediksi vs aktual) |
| Kriteria evaluasi konsisten dengan rubrik | Trainer slide 13–14 = `M8_Technical_Assessment_Rubric.md` §1, §3, §7; scorecard dicek otomatis |
| Pertanyaan diskusi khusus peserta | Trainer slide 15–16 (12 pertanyaan). Arah jawaban hanya ada di Trainer Guide §6 dan Question Bank §10 (trainer only) |
| Workshop vs production berbasis `known_limitations.md` | Trainer slide 18 (lima label §1) dan 19–20 (ID limitation per baris; kolom produksi berlabel PROPOSED) |

## 3. Kebocoran kunci jawaban

- Speaker notes ikut paket peserta. Notes lama (baseline) slide 6, 7, 10, 12 dan 13 berisi arah jawaban, sehingga dipindah ke Trainer Guide §6.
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

## 5. Tipografi dan lint statis (ADDENDUM 3)

**Sistem tipografi** (semua slide, termasuk cover baseline):
- Judul 30 pt bold, satu baris (EN ≤ 55 karakter, ID ≤ 60 — dicek).
- Body 18–20 pt; tabel, kode, dan teks pendukung ≥ 16 pt.
- Hanya label section (11 pt), chip/legend dan bar header kode (11–12 pt), footer Source (10 pt) di bawah 16 pt.
- Font tema Calibri; kode Menlo. Maksimal 6 bullet per slide.
- Teks dipersingkat dulu, baru ukuran dinaikkan. Detail yang dipangkas dipindah ke speaker notes, Storyboard, dan Trainer Guide.

**Pemadatan deck trainer 24 → 23:**
- "Eight areas" dan "Weighted score" digabung menjadi satu slide (contoh perhitungan 4,30 pindah ke notes dan rubrik §4).
- Strip delapan langkah demo di slide 7, baris contoh feedback, dan baris "5 kelompok 8 mnt" dihapus dari slide. Baris terakhir ini tidak sesuai LAB M8.4.

**`lint_deck.py --min-body 16`:**

| Deck | ERROR | WARN | INFO |
|---|---:|---:|---:|
| Trainer EN | 0 | 0 | 22 |
| Trainer ID | 0 | 0 | 22 |
| Template EN | 0 | 0 | 13 |
| Template ID | 0 | 0 | 13 |

- Setiap INFO "run < 16 pt" hanya berisi label section, chip, legend, atau bar header kode (diperiksa per run).
- `build_M8.py` juga menjalankan `fit_check()` untuk keempat deck: overflow teks (ambang 1,0 — lebih ketat dari lint), tinggi sel tabel, dan run 13–15 pt. Hasil: **OK**, build gagal bila ada temuan.
- Teks Indonesia yang tidak muat dipersingkat (5 entri).

## 6. Visual QA

- **Render-based visual QA NOT DONE for the final version (disabled at user request); static lint only.**
- Render PowerPoint terakhir (sebelum penghentian) menunjukkan versi 24 + 13 slide sebelum pemadatan tipografi. Semua slide keempat deck dilihat saat itu, dan masalah yang ditemukan sudah diperbaiki: nomor slide, "Source: Source:", bold, wrap label, chip, header, callout.
- Versi final (23 + 13, tipografi baru) **belum pernah dirender**. Sebelum dipakai, buka sekali di PowerPoint dan periksa terutama:
  - screenshot slide 7;
  - tabel padat di slide 5–6, 13, 18–20;
  - semua slide `_ID`.
- Insiden render sebelumnya: satu render menghasilkan PDF deck M1 dengan nama M8, karena presentasi aktif di PowerPoint salah (bug `render_deck.py`).

## 7. Speaker notes

- Semua 23 slide trainer dan 13 slide template punya notes Bahasa Indonesia (`TRAINER_NOTES` / `TEMPLATE_NOTES`).
- Deck `_ID` membawa notes yang sama.
- Notes trainer identik dengan Trainer Guide §10; notes template sama dengan §11.

## 8. Keterbatasan

- Belum ada output peserta, jadi semua evaluasi tetap kosong sampai sesi.
- Rubric, Question Bank dan Gap Analysis tetap berbahasa Inggris (hanya ditambal). Dokumen yang ditulis ulang memakai Bahasa Indonesia.
- Bug toolkit: `Deck.new_slide` tidak menambahkan nomor slide. Tidak diperbaiki karena `msig_deck.py` tidak boleh diubah; diatasi lokal dengan `ensure_slide_numbers` di `build_M8.py`.
- Target ±45 kata per slide hanya perkiraan: beberapa slide terstruktur (demo, label evidence, self-check, dua slide
  pertanyaan, tabel 12 bagian / workshop vs production) berisi ±50–90 kata termasuk tabel dan callout.
