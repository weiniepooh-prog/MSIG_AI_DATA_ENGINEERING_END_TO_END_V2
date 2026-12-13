# Changelog Praktikum

Dokumen trainer. Tidak ikut paket peserta.

## Desember 2026 — penyempurnaan instructional design

Prinsip: logika pipeline, Data Contract, rule DQ, model, kontrol keamanan, nama file latihan/kunci, signature
fungsi, dan exercise ID yang sudah ada **tidak diubah**. Perubahan ada di dokumentasi, komentar latihan, penjelasan
kunci, teks petunjuk validator, dan pengemasan.

### Panduan utama

- `README.md` — ditulis ulang: tentang praktikum, diagram arsitektur, tabel jenis komponen (setup, training, job
  terjadwal, inference, service, review manusia), cara memakai praktikum, persiapan environment (native vs Docker),
  roadmap dengan link, progress checklist, troubleshooting umum.
- `00_Persiapan/PERSIAPAN.md` — Langkah 6 baru: download VS Code per OS, extension Python, opsi asisten AI
  (claude.ai gratis / Claude Code berbayar), aturan keamanan; navigasi dan format callout diseragamkan.

### LAB.md (semua modul)

Ditulis ulang mengikuti template seragam: gambaran umum, tujuan, konsep dasar, posisi di pipeline (Mermaid),
prerequisite, daftar file (READ/EDIT/RUN/OBSERVE/VALIDATE), urutan latihan, ringkasan, checklist, modul berikutnya.
Jawaban lengkap diganti hint bertahap. Command yang menulis DB diberi `Perhatian`.

Pemetaan exercise ID lama → baru:

| Modul | Lama | Baru |
|---|---|---|
| M1 | Langkah 1–3 · Langkah 4 · Langkah 5+6 · Latihan M1.4 · M1.5 | M1.1 · M1.2 · M1.3 · M1.4 · M1.5 |
| M2 | Langkah 1 · Langkah 2/M2.2 · Langkah 3 (step06b) · M2.3 · M2.4 | M2.1 · M2.2 · bagian dari M2.3 · M2.3 · M2.4 |
| M3 | Langkah 1 · Langkah 2 · M3.3 · M3.4 · Langkah 3 (step11) · Langkah 4 (step12) | M3.1 · M3.2 · M3.3 · M3.4 · M3.5 · M3.6 |
| M4 | M4.2 · M4.3 · Langkah 3+4 · Langkah 5 · M4.4 | M4.2 · M4.3 · M4.5 · M4.6 · M4.4 (dikerjakan terakhir) |
| M5 | Langkah 1 · Langkah 2 · M5.3 · Langkah 3–5 · Langkah 6/M5.5 | M5.1 · M5.2 · M5.3 · M5.4 (4a–4c) · M5.5 |
| M6 | Langkah 1 · Langkah 2 · M6.3 · M6.4 · M6.5 | M6.1 · M6.2 · M6.3 · M6.4 · M6.5 |
| M7 | Langkah 1–6 (tanpa ID) | M7.1–M7.14 (14 tahap simulasi insiden) |
| M8 | Langkah 1–3 | M8.1–M8.5 (M8.3 implemented vs future baru) |

### File latihan dan kunci

- `latihan/*` — komentar TODO terstruktur dengan exercise ID (`TODO M4.2-01`, dst.): tujuan, input, expected
  behavior/output, constraint, hint tanpa jawaban. Body latihan (yang sengaja belum benar) tidak diubah.
- `kunci/*` — header penjelasan: mengapa benar, cara kerja, alasan pendekatan, kesalahan umum, alternatif valid.
  Kode solusi tidak diubah; tidak ada kata "TODO".
- `M6_Governance_Security/latihan|kunci/m6_role_auditor.sql` — blok reset REVOKE agar file idempoten.
- `M7_Workshop/*/m7_lembar_kerja_kelompok.md` — 14 bagian sesuai tahap; kunci diisi dari evidence trainer (contoh).
- `M8_Presentasi/*/m8_kerangka_presentasi.md` — 17 bagian.
- Lembar kerja M1/M4/M7/M8 — baris instruksi tidak lagi memuat kata "TODO" (sebelumnya membuat lembar yang sudah
  terisi tetap gagal).

### Validator dan pendukung

- `cek.py` — hanya teks petunjuk: rujukan "LAB Mx Langkah n" diganti exercise ID; petunjuk rule Prometheus kini
  menyebut `praktikum_rules.yml`. Logika pemeriksaan tidak berubah.
- `buat_paket_peserta.py` — paket peserta juga mengeluarkan `AUDIT_PRAKTIKUM.md`, `QA_REPORT.md`,
  `CHANGELOG_PRAKTIKUM.md`, `18_M*_Presentation/*Trainer*`, `*Presentation_QA*`, `*Question_Bank*`,
  `*Evaluation_Scorecard*`, dan folder `Claude outputs/`. Rubrik penilaian dan slide tetap ikut.
- `M2_AI_Assisted_SQL/buat_prompt.py`, `M5_AI_Pipeline_Workflow/perbaiki_upstream.sql` — komentar/docstring saja.
- `CATATAN_TRAINER.md` — ditulis ulang: urutan mengajar, demo per modul, miskonsepsi umum, error teknis umum,
  recovery dan SAFE RESET, kebijakan key LLM per peserta, fasilitasi M7, rubrik.

### Di luar 17_Praktikum (hanya teks)

- `13_Infrastructure/prometheus/praktikum_rules.yml` — komentar merujuk exercise M4.5.
- `18_M8_Presentation/M8_Trainer_Facilitation_Guide.md` — rujukan kerangka 6 bagian → 17 bagian.
