# M4 — Laporan QA Presentasi (trainer only)

Deck:
- `M4_Pipeline_Reliability_MSIG.pptx` — teks slide English.
- `M4_Pipeline_Reliability_MSIG_ID.pptx` — teks slide Bahasa Indonesia; layout, urutan, nomor slide, dan speaker notes identik dengan deck English.

Keduanya dibangun ulang oleh `build/build_M4.py` (python-pptx, idempotent, selalu dari `build/baseline/`) — tanggal 2026-12-13.

## 1. Ringkasan versi

| Tahap | Jumlah slide | Keterangan |
|---|---:|---|
| Baseline | 38 | deck awal (font body 11–16 pt) |
| Enhancement 1 | 59 | + definisi, perbandingan, arsitektur, demo, 3 knowledge check |
| **Final (ADDENDUM 3)** | **38** | dipadatkan (maks 40), tipografi tunggal; cover baseline dipertahankan, 37 slide konten dibangun ulang |

## 2. QA teknis

| Cek | Hasil |
|---|---|
| `lint_deck.py --min-body 16` (EN) | 0 ERROR, 0 WARN. INFO hanya run 11–12 pt = label section, chip konteks/evidence, legend, disclaimer cover |
| `lint_deck.py --min-body 16` (_ID) | 0 ERROR, 0 WARN. INFO sama seperti EN |
| Cek geometri statis tambahan (skrip scratch: estimasi lebar teks, pertumbuhan baris tabel, batas area konten) | EN dan _ID: tidak ada overflow terdeteksi; sisa: 1 baris tabel slide 10 diperkirakan tumbuh 0,04 in (tanpa tabrakan) |
| Jumlah slide ≤ 40, EN = _ID | 38 = 38 |
| Speaker notes di setiap slide | 38/38 (TUJUAN, PEMBUKA, KONSEP, CONTOH, PERTANYAAN, MISKONSEPSI, TRANSISI, DURASI) |
| Total menit | 135 (praktik 26 + Demo 2–4 3 menit masing-masing di bagian teori) |
| Nomor slide | placeholder nomor slide ada di 38/38 slide (toolkit sudah diperbaiki koordinator) |
| Terjemahan _ID | 0 paragraf tanpa terjemahan; judul ID ≤ 57 karakter |

### Tipografi (ADDENDUM 3)

- Judul 30 pt tebal, satu baris (EN ≤ 53 karakter, ID ≤ 57 karakter).
- Body 18–20 pt.
- Tabel, kode, dan label diagram ≥ 16 pt; header blok kode dinaikkan dari 13 ke 16 pt.
- Chip, legend, footer, dan source 10–12 pt.
- Font Calibri (tema) dan Menlo untuk kode.
- ≤ 6 butir per slide.

## 3. QA visual — JUJUR

- **Render (sebelum dihentikan):** render PowerPoint dilakukan untuk versi 59 slide, iterasi r1–r3, dan seluruh 59 slide dilihat. Temuan pada versi itu sudah diperbaiki: label timeline yang terbungkus, panah yang bertumpuk, teks yang menimpa chip, dan nomor slide yang hilang.
- **Render-based visual QA NOT DONE for the final version (disabled at user request); static lint only.** Deck final 38 slide (EN dan _ID) **belum pernah dirender atau dilihat**. Yang dijalankan hanya `lint_deck.py` dan cek geometri statis.
- **Risiko sisa yang perlu dicek saat membuka di PowerPoint:**
  - crop screenshot pada slide 18 dan 21;
  - label step yang panjang di slide demo _ID (17, 19, 22);
  - kotak timeline di slide 7, 8, dan 14.

## 4. QA instruksional

| Syarat | Status |
|---|---|
| Tidak mulai dari Prometheus/Grafana | dampak bisnis di slide 3; Prometheus pertama kali di slide 13 |
| Metrik → Prometheus → Grafana → alerting → pencegahan → AI | 11–12 → 13–19 → 20–22 → 23–25 → 26–31 → 32 |
| Perbandingan dengan timeline (SLA vs timeout, freshness vs duration, retry vs rerun, metric vs alert) | slide 7, 8, 29, 23 |
| Backoff nilai nyata + NO_RETRY | slide 27–28 |
| Pertanyaan pembuka "sehat tanpa menatap terminal?" + arsitektur IPO | slide 13 |
| Persistent service ≠ pipeline per batch (Lifecycle E) | slide 15 |
| Rumus rekonsiliasi dari kode + evidence nyata | slide 12 |
| Demo /metrics, Prometheus UI, Grafana | slide 17, 19, 22 |
| Satu knowledge check (jawaban di Trainer guide §9) | slide 34 |
| Output resmi Monitoring Dashboard Concept | slide 36 + `M4_Monitoring_Dashboard_Concept.md` |

## 5. Akurasi (tanpa artefak karangan)

- Semua nama metrik, rule, threshold, task, dan DAG diambil dari kode/config/evidence. Detailnya per slide ada di footer "Source" dan di `M4_Reference_Register.md`.
- **Koreksi terhadap baseline:**
  - Skenario D: fact_claim 17.069 → **17.820**, watermark 2026-07-10 → **2026-07-29**.
  - Skenario A: 86 published → **87**, 0 karantina.
  - Skenario C: baseline 22/17 → **36 / 34,5**.
  - Rumus rekonsiliasi: "extracted = quarantined + dedup + published" → rumus `reconcile()` (published = staged − quarantined − dups + cek PK + selisih amount).
  - Angka LAB lama (ASM_CLAIM_EXISTS 357; fact_claim 16.743 → 16.774) dihapus karena tidak ada lagi di LAB.md.
  - `msig_pipeline_running_runs` tidak berlabel (katalog sebelumnya menyebut label `pipeline`).
  - Sumber `msig_watermark_source_lag_seconds` adalah `monitoring.metrics`.
  - `msig_task_failures_total` hanya menghitung attempt FAILED.

## 6. QA keamanan / paket peserta

- Kebocoran kunci jawaban yang ditemukan dan dihapus:
  - rule solusi Latihan M4.3 (`> 26*3600`, `for: 10m`) di slide 23 baseline, di `M4_Monitoring_Metric_Catalog.md`, di `M4_Monitoring_Dashboard_Concept.md`, dan di `M4_Concept_to_Practicum_Mapping.md`;
  - jawaban di speaker notes slide alert fatigue, AI, dan ringkasan;
  - jawaban inline "No." di slide watermark.
- Jawaban knowledge check dan kunci M4.3 kini hanya ada di `M4_Trainer_Teaching_Guide.md` (tidak ikut paket peserta).
- Tidak ada credential, connection string, atau isi `.env` di slide, notes, maupun dokumen.
- Tidak ada perubahan pada kode inti, Streamlit, LAB.md, atau cek.py.

## 7. Catatan untuk trainer

1. LAB.md 60–75 menit vs praktik 26 menit di kelas: jalankan Jalur Inti, selesaikan M4.4 setelah kelas.
2. Sebelum kelas: `observability.sh start`; cek apakah ada run RUNNING yang yatim (bisa dipakai sebagai bahan diskusi).
3. Jika stack native tidak tersedia, pakai screenshot di slide 18 dan 21 sebagai pengganti Demo 3–4.
