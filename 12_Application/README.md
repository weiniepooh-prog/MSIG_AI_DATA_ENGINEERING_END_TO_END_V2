# 12 — Application: Streamlit Demonstration App (Modul M7, M8) — SYNTHETIC DATA

> ⚠️ Semua data **sintetis**. UI ini adalah **demo pelatihan**, bukan pengganti **Apache Airflow** (orkestrasi) atau **Grafana/Prometheus** (observability). Status & output yang ditampilkan berasal dari database/artefak nyata hasil eksekusi pipeline.

## Tujuan
Satu tempat untuk mendemonstrasikan alur end-to-end: operasi asuransi sintetis → pipeline (full/incremental) → data quality & quarantine → anomaly detection → AI enrichment (advisory) → incident + LLM diagnosis + human review → governance & audit.

## Prasyarat
- PostgreSQL lokal sudah di-setup (03_Database_Setup) dan minimal satu full load (04_Data_Engineering_Fundamentals/step04_full_load.py). Halaman tetap tampil (dengan pesan informatif) jika tabel/layanan belum tersedia.
- Agar semua halaman berisi data: model aktif (step11/step13 `--activate`), dan idealnya skenario `11_End_To_End_Workshop` sudah dijalankan (incident, anomali, diagnosis LLM).
- Opsional untuk halaman 11 (System Health): observability stack (`07_Pipeline_Reliability`, port 9090/3000/9108) dan Airflow (`09_Airflow_Orchestration`, port 8080) hidup.
- `.env` berisi kredensial DB dan `PSEUDONYM_SALT` (untuk demo masking/pseudonymization).

## Isi folder
| File / folder | Fungsi |
|---|---|
| `app.py` | entrypoint Streamlit: navigasi A–H (22 halaman) + pemilih mode Trainer/Participant di sidebar |
| `learning/` | paket learning dashboard: status, auth, katalog 15 step, evidence per Run ID, eksekusi allowlist, integrasi cek.py, SQL runner read-only, visualisasi |
| `make_trainer_hash.py` | membuat `MSIG_TRAINER_PASSWORD_HASH` untuk Trainer Mode instance bersama |
| `TRAINER_GUIDE.md` / `PARTICIPANT_GUIDE.md` | panduan pemakaian per mode |
| `QA_REPORT.md` / `CHANGELOG.md` | hasil pengujian dan riwayat perubahan |
| `app_common.py` | helper bersama: baca data dengan role least-privilege (`SET LOCAL ROLE`), banner, aksi tulis yang dijaga checkbox konfirmasi |
| `views/01_overview.py` … `views/22_walkthrough.py` | satu file per halaman (lihat tabel Halaman) |
| `capture_screenshots.py` | ambil screenshot semua halaman via Chrome DevTools (`--base`, `--out`, `--wait`) |

## Cara menjalankan (dari root project)
```bash
.venv/bin/streamlit run 12_Application/app.py --server.port 8501 --server.address 127.0.0.1   # atau: make app
# buka http://127.0.0.1:8501
```

## Learning dashboard (navigasi A–H)
| Seksi | Halaman baru | Isi |
|---|---|---|
| A. System Overview | 13 Arsitektur Interaktif · 22 Walkthrough | 3 lifecycle (setup, training, pipeline dari source code), pilih node → 15-section + output aktual; walkthrough per bab |
| B. Initial Setup | 14 Step 1–4 | Configuration, Data Contract (+DDL), Database Setup (catalog vs contract), Synthetic Data & Loading |
| C. Model Development | 15 Training | Anomaly vs Risk: tahapan, registry, versi aktif, metrics (ground truth hanya trainer) |
| D. Pipeline Execution | 16 Step 5–13 | Per **Run ID**: watermark, schema validation, profiling, DQ, anomaly, gate, risk, warehouse, reconciliation |
| E. Workshop | 17 Modul M1–M8 · 18 M2 AI-SQL | Isi dari LAB.md; PASS/FAIL dari `cek.py --json`; M2: 14 langkah, wrong vs correct, enhanced validation |
| F. Monitoring | 19 Step 14–15 | Incident → LLM (mode aktual) → human review; exporter → Prometheus → Grafana (cek HTTP) |
| H. Evidence | 20 Run ID Trace · 21 Kontrol Eksekusi | Semua evidence satu run; tombol allowlist (command, cwd, env, stdout/stderr, exit code) + riwayat |

Setiap step memakai **15-section standard** (Step Name … Execution Evidence) dari `learning/catalog.py` dan status baku
`NOT RUN · RUNNING · SUCCESS · FAILED · BLOCKED · SKIPPED · EVIDENCE NOT AVAILABLE`. SUCCESS hanya bila ada evidence.
Matriks lengkap: `16_Technical_Documentation/STREAMLIT_END_TO_END_TRACEABILITY.md`.

### Trainer vs Participant
Default **Participant Mode**. Trainer Mode butuh otorisasi sisi server: `MSIG_TRAINER_PASSWORD_HASH` (instance bersama)
atau `MSIG_TRAINER_LOCAL=1` (hanya bila server di 127.0.0.1). Paket peserta tidak berisi `kunci/` sama sekali.
Lihat `TRAINER_GUIDE.md` dan `PARTICIPANT_GUIDE.md`.

### Eksekusi dari UI
Hanya command allowlist (`learning/exec_control.py`), tanpa shell, parameter dari enumerasi tetap. Refresh halaman tidak
mengeksekusi ulang. Lock per grup mencegah duplicate/concurrent run; grup pipeline juga menolak bila ada run RUNNING
di DB. Command yang menulis DB = Trainer Mode + konfirmasi. Tidak ada tombol untuk reset DB, retraining/aktivasi model,
start/stop service, atau retensi `--apply`.

## Halaman

Tabel ini memakai **nomor file** `views/NN_*.py` untuk 12 halaman awal, bukan urutan di sidebar. Di sidebar, halaman dikelompokkan per section A–H (lihat bagian "Learning dashboard" di atas); contoh: "Halaman 5" = `views/05_sql.py` = **E. Workshop M1–M8 → SQL Engineering & Plans**.

| # (file) | Halaman | Isi | Role DB |
|---|---|---|---|
| 1 | Overview & Arsitektur | Peta modul M1–M8, alur data, 3 peran AI | monitoring viewer |
| 2 | Operasi Asuransi (simulasi) | Register customer, issue policy, submit claim, record payment, simulate business day (+ outbox) | owner app sintetis → **hanya schema `source`** |
| 3 | Database Explorer & ERD | Row count dari catalog, ERD mermaid dari data contract, sampel ter-masking | metadata preparer / analyst |
| 4 | Pipeline & Rekonsiliasi | Run FULL/INCREMENTAL, task timeline, watermark, reconciliation | monitoring viewer (+ pipeline roles saat run) |
| 5 | SQL Engineering & Plans | **Katalog tetap** query (wrong vs correct), eksekusi read-only + EXPLAIN (JSON), hasil benchmark | `msig_analyst` |
| 6 | Profiling & Data Quality | dq_results (GX vs custom), gate, quarantine (agregat), YData report | monitoring viewer |
| 7 | Anomali & Baseline | Volume vs baseline, flagged batches, evaluasi detector, review | monitoring viewer / governance reviewer |
| 8 | Klaim Ter-enrich AI | Distribusi risk category, HIGH risk (pseudonym), perbandingan model — **advisory only** | `msig_analyst` |
| 9 | Incident & Human Review | Incident, diagnosis LLM (label REAL_API / OFFLINE_MOCK / FALLBACK), approve/reject | governance reviewer |
| 10 | Governance & Audit | Column classification, role matrix, audit log, model registry, demo masking/pseudonymization | governance reviewer |
| 11 | System Health & Tools | Health exporter/Prometheus/Grafana/Airflow + link dashboard & DAG | — |
| 12 | Kontrol Skenario Aman | Injeksi dq_failure / volume_spike / missing_batch / duplicate_surge / late_batch, failure injection transient/fatal | source sintetis + pipeline |

## Catatan keamanan
- **Tidak ada input SQL bebas.** Halaman 5 hanya menjalankan file SQL dari katalog yang sudah direview, dengan guard read-only (hanya `SELECT`/`WITH`, satu statement; satu-satunya preamble yang diizinkan adalah `SET LOCAL TIME ZONE '<zone>'`), di bawah `SET LOCAL ROLE msig_analyst` dan `statement_timeout`. Query yang mengekspos PII **ditolak oleh column-level privilege** — itu hasil yang diharapkan.
- Semua aksi tulis butuh **checkbox konfirmasi**; tombol non-aktif sebelum dikonfirmasi (diuji otomatis).
- Penulisan data operasional hanya lewat `msig_de.simulator` ke schema `source` (transactional outbox dalam transaksi yang sama). Keputusan review ditulis oleh `msig_governance_reviewer` dan dicatat di `governance.audit_log`.
- Payload quarantine (berisi PII) tidak ditampilkan — hanya agregat via `monitoring.v_quarantine_counts`. Klaim ditampilkan dengan `customer_pseudo_id` (HMAC), bukan identitas.
- Kredensial dibaca dari `.env` oleh `msig_de` dan tidak pernah ditampilkan.

## Pengujian & evidence
```bash
.venv/bin/python -m pytest 14_Testing/tests/test_app_pages.py -q        # read-only AppTest (setiap halaman + entrypoint)
.venv/bin/python -m pytest 14_Testing/tests/test_learning.py -q         # learning dashboard: auth, allowlist, lock, guard SQL, katalog, Run ID, data sensitif
.venv/bin/python 12_Application/capture_screenshots.py --base http://127.0.0.1:8501   # screenshot via Chrome DevTools
```
Evidence: `15_Execution_Evidence/12_application/` (pytest log, smoke log, screenshots).

## Output yang diharapkan
- Terminal Streamlit menampilkan `Local URL: http://127.0.0.1:8501`; sidebar berisi 12 halaman dengan banner **SYNTHETIC DATA**.
- Halaman 4 menampilkan run terakhir (task timeline, watermark, rekonsiliasi PASS); halaman 9 menampilkan incident + label mode LLM; halaman 5 untuk query PII menampilkan **permission denied** (memang diharapkan).
- `pytest … test_app_pages.py -q` lulus untuk semua halaman + entrypoint; screenshot tersimpan di `15_Execution_Evidence/12_application/screenshots/`.

## Troubleshooting
| Gejala | Penyebab / solusi |
|---|---|
| "Query gagal / tabel belum tersedia" | Jalankan step02 (schema) & step04 (full load) |
| Halaman 11 menunjukkan DOWN | Start `bash 13_Infrastructure/native/observability.sh start` / `bash 09_Airflow_Orchestration/airflow.sh start` |
| `PSEUDONYM_SALT belum diset` di demo masking | Isi `PSEUDONYM_SALT` di `.env` |
| Screenshot hanya skeleton | Gunakan `capture_screenshots.py` (menunggu render websocket secara real-time) |
| Port 8501 sudah dipakai | hentikan proses Streamlit lama, atau pakai `--server.port` lain (sesuaikan `--base` saat screenshot) |

## Istilah penting
| Istilah | Penjelasan |
|---|---|
| **Least privilege / `SET LOCAL ROLE`** | setiap query halaman berjalan di bawah role DB minimum yang dibutuhkan, hanya selama transaksi itu |
| **Column-level privilege** | hak akses per kolom; kolom PII tidak bisa dibaca analyst walau tabelnya boleh |
| **Masking / pseudonymization** | menyamarkan nilai PII / mengganti identitas dengan `customer_pseudo_id` (HMAC) |
| **Transactional outbox** | perubahan di schema `source` dan event outbox-nya ditulis dalam transaksi yang sama, sehingga tidak ada event yang hilang |
| **EXPLAIN (JSON)** | rencana eksekusi query PostgreSQL untuk membandingkan query salah vs benar |
| **Human-in-the-loop** | approve/reject diagnosis dan anomali dilakukan manusia (role `msig_governance_reviewer`) dan tercatat di audit log |
| **REAL_API / OFFLINE_MOCK / FALLBACK** | asal diagnosis LLM: API sungguhan, mock deterministik, atau mock karena API gagal |
| **AppTest** | test Streamlit headless (tanpa browser) yang merender setiap halaman secara read-only |

## Selanjutnya → `13_Infrastructure`
