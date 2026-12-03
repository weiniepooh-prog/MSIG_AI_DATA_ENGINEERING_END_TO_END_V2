# 12_Application — Streamlit Demonstration App (SYNTHETIC DATA)

> ⚠️ Semua data **sintetis**. UI ini adalah **demo pelatihan**, bukan pengganti **Apache Airflow** (orkestrasi) atau **Grafana/Prometheus** (observability). Status & output yang ditampilkan berasal dari database/artefak nyata hasil eksekusi pipeline.

## Tujuan
Satu tempat untuk mendemonstrasikan alur end-to-end: operasi asuransi sintetis → pipeline (full/incremental) → data quality & quarantine → anomaly detection → AI enrichment (advisory) → incident + LLM diagnosis + human review → governance & audit.

## Cara menjalankan (dari root project)
```bash
.venv/bin/streamlit run 12_Application/app.py --server.port 8501 --server.address 127.0.0.1
# buka http://127.0.0.1:8501
```
Prasyarat: PostgreSQL lokal sudah di-setup (03_Database_Setup) dan minimal satu full load (04_Data_Engineering_Fundamentals/step04_full_load.py). Halaman tetap tampil (dengan pesan informatif) jika tabel/layanan belum tersedia.

## Halaman
| # | Halaman | Isi | Role DB |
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
.venv/bin/python 12_Application/capture_screenshots.py --base http://127.0.0.1:8501   # screenshot via Chrome DevTools
```
Evidence: `15_Execution_Evidence/12_application/` (pytest log, smoke log, screenshots).

## Troubleshooting
| Gejala | Penyebab / solusi |
|---|---|
| "Query gagal / tabel belum tersedia" | Jalankan step02 (schema) & step04 (full load) |
| Halaman 11 menunjukkan DOWN | Start `bash 13_Infrastructure/native/observability.sh start` / `bash 09_Airflow_Orchestration/airflow.sh start` |
| `PSEUDONYM_SALT belum diset` di demo masking | Isi `PSEUDONYM_SALT` di `.env` |
| Screenshot hanya skeleton | Gunakan `capture_screenshots.py` (menunggu render websocket secara real-time) |
