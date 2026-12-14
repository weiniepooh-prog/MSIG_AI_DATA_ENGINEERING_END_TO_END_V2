# M7 — Application Walkthrough (Streamlit Demo App)

**Last verified:** 2026-12-13 · terkait slide 10, 28, 30 deck M7 (36 slide) (English dan `_ID`).

**Sumber:** `12_Application/README.md`, `12_Application/app.py`, bukti di `15_Execution_Evidence/12_application/`.
**Jalankan (dari root proyek):**
```bash
.venv/bin/streamlit run 12_Application/app.py --server.port 8501 --server.address 127.0.0.1
# buka http://127.0.0.1:8501
```
Prasyarat: skema (step02) dan minimal satu full load (step04). Halaman tetap tampil dengan pesan informatif bila tabel/layanan belum tersedia.

> Aplikasi adalah **demo pelatihan** di atas data sintetis. Ia menampilkan hasil pipeline — **bukan** pipeline, **bukan** pengganti Airflow (orkestrasi) atau Prometheus/Grafana (observability).

## 1. Empat hal yang berbeda
| Komponen | Peran | Di mana |
|---|---|---|
| Aplikasi (Streamlit) | menampilkan hasil; aksi tulis terbatas dengan konfirmasi | `12_Application/` |
| Pipeline (`msig_de`) | ingest, transform, validasi, AI, publish | dipanggil oleh step-script / DAG |
| Airflow | menjadwalkan & mengorkestrasi task | `09_Airflow_Orchestration/` (UI 127.0.0.1:8080) |
| Monitoring | metrik, alert, dashboard | exporter 9108 · Prometheus 9090 · Grafana 3000 |

## 2. Peta halaman → modul → pertanyaan workshop

Nama halaman mengikuti `12_Application/app.py` (8 section, 22 halaman; diverifikasi 2026-12-13). Kolom "LAB" memberi
nomor halaman **lama** yang masih dipakai di `17_Praktikum/M7_Workshop/LAB.md`. Slide deck terkait: 30.

| Section → halaman | LAB (lama) | Modul | Dipakai di | Pertanyaan yang dijawab |
|---|---|---|---|---|
| A → Overview & Arsitektur | 1 | semua | briefing | Di mana skenario kami di arsitektur? |
| B → Database Explorer & ERD | 3 | M1 | perjalanan klaim | Tabel apa dan bagaimana relasinya? (read-only) |
| D → Step 5–13 per Run ID | — | M1–M5 | slide 5–10, Skenario 1–5 | Apa yang terjadi di tiap task untuk satu run_id? |
| D → Pipeline & Rekonsiliasi | 4 | M1 · M4 | M7.2, M7.3, M7.7, M7.12 | Run sukses? Task timeline? Watermark? Rekonsiliasi? |
| D → Operasi Asuransi (simulasi) | 2 | M1 | opsional | Bagaimana data sintetis dibuat? (tombol simulasi = **menulis** source) |
| D → Klaim Ter-enrich AI | 8 | M5 | Skenario 1, E | Distribusi risiko? Versi model? |
| D → Kontrol Skenario Aman | 12 | M7 | Skenario 2–5 (trainer) | Injeksi dq_failure, volume_spike, missing_batch, duplicate_surge, late_batch; failure transient/fatal — **menulis**, perlu checkbox konfirmasi, dikunci `exclusive` |
| E → SQL Engineering & Plans | 5 | M2 | lensa M2 (slide 29) | Query mana yang benar dan mengapa? |
| F → Step 14–15: Incident & Observability | — | M4 · M5 | Skenario 5–6 | Alur incident per run_id |
| F → Profiling & Data Quality | 6 | M3 | M7.5, Skenario 2 | Rule mana yang gagal? Keputusan gate? Quarantine (agregat)? |
| F → Anomali & Baseline | 7 | M3 | M7.6, Skenario 3–4 | Batch mana di-flag, oleh detektor apa? late_arrival_rate? |
| F → Incident & Human Review | 9 | M5 · M6 | M7.9–M7.10, Skenario 6 | Diagnosis apa, mode apa, keputusan siapa? |
| F → System Health & Tools | 11 | M4 | M7.8 | Layanan mana UP/DOWN? |
| G → Governance & Audit | 10 | M6 | lensa governance (slide 29) | Klasifikasi, role, audit, registry, llm_interactions |
| H → Run ID Traceability | — | semua | Demo 1, M7.14 | Semua bukti satu run di satu tempat |

## 3. Rute walkthrough per skenario deck (Jalur Inti)

| Skenario (slide) | Urutan halaman | Yang ditunjukkan |
|---|---|---|
| 1 Successful run (14–15) | D Step 5–13 → D Pipeline & Rekonsiliasi → D Klaim Ter-enrich AI | 19 task SUCCESS, rekonsiliasi PASS, watermark maju, skor risiko |
| 2 DQ failure (16–17) | F Profiling & DQ → D Pipeline & Rekonsiliasi → F Incident & Human Review | rule CRITICAL, run BLOCKED, diagnosis berlabel + 3 item review |
| 3 Late-arriving (18–19) | F Anomali & Baseline → B Database Explorer | late_arrival_rate per batch; is_late_arrival di fact_claim |
| 4 Batch anomaly (20–21) | F Anomali & Baseline → D Pipeline & Rekonsiliasi | flag detektor, review PENDING, run tetap SUCCESS |
| 5 Technical failure (22–23) | D Pipeline & Rekonsiliasi (task timeline) → F Step 14–15 | attempt RETRY/SUCCESS; warehouse_publish FAILED; failure path |
| 6 LLM diagnosis (24–25) | F Incident & Human Review → G Governance & Audit | fakta vs hipotesis, injection flags, llm_interactions |
| 7 Safe rerun (26–27) | D Pipeline & Rekonsiliasi → H Run ID Traceability | run pemulihan SUCCESS, watermark committed_run_id baru |

## 4. Kontrol keamanan aplikasi (dari README)
- Tidak ada input SQL bebas; halaman 5 hanya menjalankan katalog SQL yang sudah direview dengan guard read-only.
- Semua aksi tulis membutuhkan checkbox konfirmasi; tombol non-aktif sebelum dikonfirmasi.
- Penulisan data operasional hanya ke schema `source` lewat `msig_de.simulator` (transactional outbox).
- Payload quarantine (berisi PII) tidak ditampilkan — hanya agregat. Klaim memakai `customer_pseudo_id` (HMAC).
- Kredensial dibaca dari `.env` dan tidak pernah ditampilkan.

## 5. Status pengujian (jujur)
| Aspek | Status | Bukti |
|---|---|---|
| Render halaman (AppTest read-only) | lihat `14_Testing/tests/test_app_pages.py` (jumlah tes berubah sejak 12 → 22 halaman; jalankan ulang untuk angka terkini) | `14_Testing/tests/test_app_pages.py`, `15_Execution_Evidence/12_application/` |
| Screenshot halaman | tersedia (referensi trainer) | `15_Execution_Evidence/12_application/screenshots/` |
| Aksi tulis (simulasi bisnis, injeksi skenario, approve/reject) | **Terimplementasi, tidak dieksekusi dalam pengujian** | — |
| A → Overview & Arsitektur (LAB hal. 1) | screenshot referensi menampilkan "Dokumen 01_Architecture belum tersedia" (keterbatasan kecil) | `overview_architecture.png` |

## 6. Masalah umum
| Gejala | Penanganan |
|---|---|
| "Query gagal / tabel belum tersedia" | jalankan step02 (schema) dan step04 (full load) |
| F → System Health & Tools DOWN | `bash 13_Infrastructure/native/observability.sh start` / `bash 09_Airflow_Orchestration/airflow.sh start` (full track) |
| `PSEUDONYM_SALT belum diset` | isi variabel di `.env` (jangan tampilkan nilainya) |
| Port 8501 terpakai | `lsof -iTCP:8501 -sTCP:LISTEN`, hentikan proses lama |
