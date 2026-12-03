# M7 — Application Walkthrough (Streamlit Demo App)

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
| # | Halaman | Modul | Pakai di langkah | Pertanyaan yang dijawab | Role DB |
|---|---|---|---|---|---|
| 1 | Overview & Arsitektur | semua | Design | Di mana skenario kami di arsitektur? | monitoring viewer |
| 2 | Operasi Asuransi (simulasi) | M1 | 1 | Bagaimana data operasional sintetis dibuat? | owner app sintetis (hanya schema `source`) |
| 3 | Database Explorer & ERD | M1 | 1–2 | Tabel apa dan bagaimana relasinya? | metadata preparer / analyst |
| 4 | Pipeline & Rekonsiliasi | M1 · M4 | 1, 5, 6 | Run sukses? Watermark? Rekonsiliasi? | monitoring viewer |
| 5 | SQL Engineering & Plans | M2 | 2 | Query mana yang benar dan mengapa? | `msig_analyst` |
| 6 | Profiling & Data Quality | M3 | 3 | Aturan mana yang gagal? Keputusan gate? | monitoring viewer |
| 7 | Anomali & Baseline | M3 | 4A | Batch mana di-flag, oleh detektor apa? | monitoring viewer / governance reviewer |
| 8 | Klaim Ter-enrich AI | M5 | 4B | Distribusi risiko? Versi model? | `msig_analyst` |
| 9 | Incident & Human Review | M5 | 4C | Diagnosis apa, mode apa, keputusan siapa? | governance reviewer |
| 10 | Governance & Audit | M6 | 7 | Klasifikasi, role, audit, registry | governance reviewer |
| 11 | System Health & Tools | M4 | 6 | Layanan mana UP/DOWN? | — |
| 12 | Kontrol Skenario Aman | M7 | uji skenario | Injeksi dq_failure, volume_spike, missing_batch, duplicate_surge, late_batch, failure transient/fatal | source sintetis + pipeline |

## 3. Rute walkthrough per skenario (core track)
| Skenario | Urutan halaman | Yang ditunjukkan |
|---|---|---|
| A Normal | 4 → 6 → 8 | run SUCCESS, rekonsiliasi PASS, watermark maju, klaim baru ter-enrich |
| B DQ failure | 6 → 4 → 9 → 4 | aturan CRITICAL, run BLOCKED, diagnosis (label mode) + review, rerun setelah perbaikan |
| C Anomaly | 7 → 9 → 4 | flag detektor, review PENDING, run tidak diblokir |
| D Failure | 4 → 9 → 4 | retry, run FAILED, diagnosis (injeksi dinetralkan), rerun aman |
| E Enrich | 8 → 10 | distribusi HIGH/MEDIUM/LOW, versi = ACTIVE di registry |
| F Governance | 10 | role matrix, audit log, masking/pseudonymization demo |

## 4. Kontrol keamanan aplikasi (dari README)
- Tidak ada input SQL bebas; halaman 5 hanya menjalankan katalog SQL yang sudah direview dengan guard read-only.
- Semua aksi tulis membutuhkan checkbox konfirmasi; tombol non-aktif sebelum dikonfirmasi.
- Penulisan data operasional hanya ke schema `source` lewat `msig_de.simulator` (transactional outbox).
- Payload quarantine (berisi PII) tidak ditampilkan — hanya agregat. Klaim memakai `customer_pseudo_id` (HMAC).
- Kredensial dibaca dari `.env` dan tidak pernah ditampilkan.

## 5. Status pengujian (jujur)
| Aspek | Status | Bukti |
|---|---|---|
| Render setiap halaman (AppTest read-only) | 27 tes lulus | `14_Testing/tests/test_app_pages.py`, `15_Execution_Evidence/12_application/` |
| Screenshot halaman | tersedia (referensi trainer) | `15_Execution_Evidence/12_application/screenshots/` |
| Aksi tulis (simulasi bisnis, injeksi skenario, approve/reject) | **Terimplementasi, tidak dieksekusi dalam pengujian** | — |
| Halaman 1 | screenshot referensi menampilkan "Dokumen 01_Architecture belum tersedia" (keterbatasan kecil) | `overview_architecture.png` |

## 6. Masalah umum
| Gejala | Penanganan |
|---|---|
| "Query gagal / tabel belum tersedia" | jalankan step02 (schema) dan step04 (full load) |
| Halaman 11 DOWN | `bash 13_Infrastructure/native/observability.sh start` / `bash 09_Airflow_Orchestration/airflow.sh start` (full track) |
| `PSEUDONYM_SALT belum diset` | isi variabel di `.env` (jangan tampilkan nilainya) |
| Port 8501 terpakai | `lsof -iTCP:8501 -sTCP:LISTEN`, hentikan proses lama |
