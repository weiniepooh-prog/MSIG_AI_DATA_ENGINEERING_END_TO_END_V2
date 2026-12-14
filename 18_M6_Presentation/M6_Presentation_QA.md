# M6 — Presentation QA (khusus trainer)

**Deck:** `M6_AI_Governance_and_Security_MSIG.pptx` (EN) dan `M6_AI_Governance_and_Security_MSIG_ID.pptx` (Bahasa Indonesia), masing-masing **37 slide**, urutan/layout/notes identik. 16:9. Lengkap 90 menit; inti 84,5 menit (opsional: 24, 30, 31).
**Build:** `python3 18_M6_Presentation/build/build_M6.py` (dari root repo; baseline 35 slide di `build/baseline/` tidak diubah). Terjemahan: `build/id_translations.json` (0 paragraf belum diterjemahkan). Sumber notes: `build/notes_v58.json`.
**Tanggal QA:** 13 Des 2026.

## 1. Riwayat edisi

| Edisi | Slide | Catatan |
|---|---:|---|
| Baseline | 35 | Body 11–15 pt, tabel 10–12 pt; beberapa angka tidak sesuai evidence |
| Enhancement (edisi 58) | 58 | +23 slide baru (klasifikasi, matriks role nyata, guard, validasi LLM, batas keamanan, keterbatasan, demo, 3 KC); EN dirender dan semua slide dilihat |
| **Ringkas (final, ADDENDUM 3)** | **37** | Maks. 40 slide; semua slide isi dibangun ulang dengan tipografi baru; cover baseline dipertahankan (baris 15 pt → 16 pt) |

## 2. Tipografi & QA statis (final)

| Aturan ADDENDUM 3 | Hasil |
|---|---|
| ≤ 40 slide, EN = ID | ✓ 37 = 37 |
| Judul 30 pt bold satu baris (EN ≤ ~55, ID ≤ ~60 karakter) | ✓ semua judul EN ≤ 52 karakter; ID ≤ 60 (dicek skrip) |
| Body 20 pt (min 18); tabel & kode min 16 pt | ✓ dibangun dengan helper lokal (bullets 18–20, card 18–20, tabel 16, kode 16) |
| ≤ 6 bullet per slide | ✓ di-assert di `bullets()` |
| Font: tema Calibri; kode Menlo | ✓ tidak ada nama font eksplisit selain Menlo |
| `lint_deck.py --min-body 16` → 0 ERROR | ✓ EN `{ERROR 0, WARN 0, INFO 37}` · ID `{ERROR 0, WARN 0, INFO 37}` |
| INFO "run < 16 pt" hanya footer/source/chip/legenda | ✓ 11 pt = label section + chip konteks/evidence (semua slide); 12 pt = legenda matriks (slide 13), catatan "Ratings are illustrative" (slide 21), catatan jawaban KC (slide 32); cover: label program 13 pt, chip pilar 12 pt, disclaimer 12 pt |
| Overflow WARN diperbaiki dengan memendekkan teks | ✓ langkah demo slide 17 dan 33 dipendekkan; 0 WARN tersisa |
| Speaker notes di semua slide, tanpa kunci jawaban | ✓ lint ANSWER_RE bersih; build meng-assert tidak ada " J: " / "JAWABAN KNOWLEDGE" |

**Visual QA berbasis render: TIDAK DILAKUKAN untuk versi final (render PowerPoint dinonaktifkan atas permintaan user); hanya lint statis.** Edisi 58 slide (EN) dulu dirender dan seluruh slide dilihat, tetapi layout final 37 slide seluruhnya baru, sehingga hasil itu tidak berlaku. Rekomendasi sebelum kelas: buka kedua deck di PowerPoint dan cek cepat slide 8, 11, 13, 16, 17, 23, 24, 33 (tabel/kode terpadat) serta versi ID (teks Indonesia lebih panjang).

## 3. Kebenaran isi (diverifikasi read-only)

| Klaim di slide | Sumber |
|---|---|
| 4 level 10/73/24/10; tag PERSONAL 17, SENSITIVE 4; rule 2/1/7/7/100; ai_values FALSE 18 | `msig_de/contracts.py`, `register_classification()`, `governance.column_classification` |
| Before/after masking, redaksi, pseudonim; telepon berspasi lolos | Fungsi murni `msig_de/security.py` dijalankan lokal pada string fiktif; token dari `governance_check_report.json` |
| Matriks role → skema; analis 11/20 kolom; 3 tabel stream tanpa grant | Catalog `has_*_privilege` (SELECT) |
| 23/23 uji privilege, 36/36 PASS, pesan error | `10_AI_Governance_Security/outputs/governance_check_report.json` |
| Pesan `guard()` | `12_Application/learning/sqlcheck.py` dijalankan lokal pada string (tanpa DB) |
| Output LLM yang ditolak | `15_Execution_Evidence/08_ai/step18_validate_ai_output.json` |
| audit_log 144/2/1/0; 50 review PENDING; 21 diagnosis VALID; 2 ACTIVE + 6 CANDIDATE | Query read-only `governance.*` |

## 4. Ketidaksesuaian yang ditemukan

Diperbaiki di deck (sejak edisi 58, tetap benar di edisi ringkas): "1 of 3 hypotheses" → M5 LAB 6 hipotesis, yang pertama benar, 2 salah dengan yakin · "35 reviews pending" → 50 PENDING, 0 diputuskan · klaim telepon berspasi diredaksi dan nama placeholder salah → output nyata · "restricted columns removed" (step06) → hanya kolom identitas warehouse · "INTERNAL amounts" → claimed_amount/sum_assured CONFIDENTIAL. Juga diperbaiki di `M6_AI_Risk_Register.md` (R-03).

Hanya dicatat (kode/konfigurasi tidak diubah): `customer_code` INTERNAL di contract tetapi diperlakukan sebagai identitas oleh step06 dan grant analis · `governance_checklist.yaml` menyebut backup belum ada padahal evidence restore terverifikasi · 3 tabel `staging.stream_*` tanpa grant · `income_band` SENSITIVE tetapi di-grant ke analis · metadata approved memberi `ai_may_select=true` untuk city walau `ai_values_allowed=false` (semantik berbeda).

## 5. Kepatuhan paket peserta

- Notes dan Markdown peserta tidak memuat jawaban; jawaban KC (slide 32), pertanyaan cadangan, dan jawaban pertanyaan diskusi hanya di `M6_Trainer_Teaching_Guide.md` §9–§10.
- Tidak ada rahasia, `.env`, kredensial, atau nama user OS di slide/notes. Login disebut "DB owner (superuser)" tanpa nama.

## 6. Sisa gap / keputusan terbuka

- Visual QA render untuk deck final (EN dan ID) belum dilakukan.
- Markdown pendamping berbahasa Inggris (Concept_to_Practicum, Reference_Register, Security_Control_Matrix, AI_Risk_Register, Governance_Checklist) diperbarui nomor slidenya dan diberi bagian pembaruan berbahasa Indonesia; terjemahan penuh belum dilakukan.
- Toolkit: `msig_deck.demo_slide` memakai 15 pt untuk objective/langkah (di bawah aturan 16/18 pt) → M6 memakai helper demo lokal. Slide nomor kini disalin oleh `new_slide` (perbaikan koordinator); build M6 tidak lagi menambah salinan sendiri.
