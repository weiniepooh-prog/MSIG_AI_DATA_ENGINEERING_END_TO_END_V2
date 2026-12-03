# Lab M8 — Presentation & Discussion

**Topik:** membagikan hasil dan menerima masukan
**Output yang diharapkan:** *Final presentation*, 7 menit per kelompok + 5 menit diskusi, **berbasis bukti** dari M1–M7
**Waktu:** ±60 menit (persiapan 20 menit + presentasi)

> Deck PowerPoint resmi pelatihan disiapkan terpisah oleh trainer. Di lab ini kelompok cukup menyusun kerangka
> `latihan/m8_kerangka_presentasi.md`. Kerangka itu bisa ditampilkan langsung (markdown preview) atau dipindah ke
> slide masing-masing.

## Langkah 1 — Kumpulkan bukti (10 menit)

| Bagian presentasi | Ambil dari |
|---|---|
| Arsitektur | `17_Praktikum/M1_Fundamentals/latihan/m1_arsitektur.md` (diagram mermaid) |
| SQL dan AI | `M2_.../latihan/m2_sql_dari_ai.sql` + output `cek.py M2` |
| Kualitas data | `06_Data_Quality_Anomaly_Detection/outputs/dq/data_quality_checklist.md` |
| Monitoring | `M4_.../latihan/m4_dashboard_konsep.md` (+ screenshot Grafana bila Jalur Lengkap) |
| AI workflow | diagnosis LLM dari M5/M7, DAG Graph view bila ada |
| Governance | `M6_.../latihan/m6_governance_checklist.md` |
| Skenario | `M7_Workshop/latihan/m7_lembar_kerja_kelompok.md` + `scenario_<X>.json` |

Cara cepat melihat semua status:
```bash
python 17_Praktikum/cek.py semua
```

## Langkah 2 — Isi kerangka (10 menit)

Isi `latihan/m8_kerangka_presentasi.md` (6 bagian ≈ 6 slide). Aturannya: **setiap klaim harus ada angka atau buktinya.**

## Langkah 3 — Presentasi dan diskusi

Rubrik penilaian (dipakai trainer dan kelompok lain):

| Kriteria | Bobot | 1 (kurang) | 3 (cukup) | 5 (sangat baik) |
|---|---|---|---|---|
| Pemahaman masalah bisnis | 15% | tidak jelas | jelas | jelas + dampak terukur |
| Bukti teknis | 25% | klaim tanpa bukti | ada output | prediksi vs aktual + angka |
| Peran AI & batasannya | 20% | AI dianggap selalu benar | menyebut batasan | menunjukkan contoh AI keliru + kontrolnya |
| Governance & keamanan | 20% | tidak dibahas | kontrol disebut | kontrol + celah yang jujur |
| Modifikasi kelompok | 10% | tidak ada | ada | ada + terverifikasi |
| Komunikasi | 10% | melebihi waktu | tepat waktu | tepat waktu + menjawab pertanyaan |

Pertanyaan pemantik untuk diskusi:
1. Bagian mana dari pipeline ini yang **paling cepat** bisa diterapkan di tim Anda minggu depan?
2. Di mana Anda **tidak** akan memakai AI, dan mengapa?
3. Kontrol governance mana yang paling sulit diterapkan di organisasi nyata?

## Cek

```bash
python 17_Praktikum/cek.py M8
```
