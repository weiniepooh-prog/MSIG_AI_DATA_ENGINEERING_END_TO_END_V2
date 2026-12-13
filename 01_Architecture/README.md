# 01 — Arsitektur Platform (Modul M1 Data Engineering Fundamentals; batas keamanan: M6)

> Semua data, skenario, dan arsitektur bersifat **SYNTHETIC** untuk training. Bukan representasi sistem, data, atau kebijakan produksi MSIG Life.

## Tujuan
Memberi gambaran besar platform **sebelum** menjalankan kode: layer data (source → staging → warehouse →
monitoring/governance), bentuk data (ERD dan star schema), siapa boleh mengakses apa, dan di mana platform
dijalankan. Tanpa peta ini, script di folder 02–12 akan terasa seperti langkah terpisah yang tidak saling terkait.

## Prasyarat
Tidak ada — folder ini hanya berisi dokumen Markdown (dibaca, tidak dijalankan). Disarankan sudah membaca
[../00_Project_Configuration/README.md](../00_Project_Configuration/README.md).

## Isi folder

| Dokumen | Isi | Modul |
|---|---|---|
| [architecture_overview.md](architecture_overview.md) | Layered architecture, tiga peran AI, apa yang *bukan* AI | M1 |
| [erd.md](erd.md) | ERD schema `source` (operational simulation) | M1 |
| [star_schema.md](star_schema.md) | Star schema `warehouse`, grain, pencegahan double counting, data marts | M1 |
| [data_flow_and_security_boundaries.md](data_flow_and_security_boundaries.md) | Role least-privilege per stage, secure AI workflow | **M6** (materi governance & security; dibaca ulang saat M6) |
| [deployment_topology.md](deployment_topology.md) | Topologi yang benar-benar dijalankan (native) vs Docker vs Supabase vs Cloud Composer | M1 |

Official output M1: **Pipeline architecture overview** → [architecture_overview.md](architecture_overview.md).

## Cara menjalankan
Tidak ada script. Urutan baca yang disarankan:
1. `architecture_overview.md` — gambaran besar dan peran AI.
2. `erd.md` — tabel operasional (`source`) yang akan dimuat oleh step03.
3. `star_schema.md` — bentuk akhir `warehouse` yang dibangun oleh step04/05.
4. `deployment_topology.md` — apa yang berjalan di mesin Anda (native: PostgreSQL + `.venv`).
5. `data_flow_and_security_boundaries.md` — **materi M6**; boleh dibaca sekilas di M1, dibahas mendalam saat M6.

Sumber kebenaran DDL ada di kode, bukan di dokumen ini: `msig_de/contracts.py` (schema `source`/`staging`) dan
`03_Database_Setup/sql/*.sql`.

## Output yang diharapkan
Tidak ada file yang terbentuk. Setelah membaca, peserta bisa menjelaskan: lima schema dan fungsinya, grain tabel
fact, alasan data marts dibangun dengan SQL (ELT), dan bahwa **pemisahan schema bukan security boundary** —
permission ditegakkan lewat role database.

## Istilah penting
- **Layered architecture** — data mengalir bertahap: `source` (simulasi sistem operasional) → `staging` (raw + typed) → `warehouse` (star schema + marts); `monitoring` (telemetri run) dan `governance` (registry, audit) di samping.
- **ERD** — diagram relasi antar tabel (PK/FK).
- **Star schema** — satu tabel fact (angka/kejadian) dikelilingi tabel dimension (konteks: waktu, produk, wilayah…).
- **Grain** — arti satu baris di tabel fact (mis. "satu klaim"). Grain yang salah → double counting.
- **Data mart** — tabel agregat siap pakai untuk kebutuhan bisnis tertentu.
- **Least privilege** — setiap stage hanya diberi hak minimum yang dibutuhkan (role `msig_*`).
- **Native mode** — dijalankan langsung di mesin (tanpa Docker); ini jalur yang dieksekusi di proyek ini.

## Selanjutnya → `02_Synthetic_Data`
Mulai eksekusi: generate dataset sintetis (step01).
