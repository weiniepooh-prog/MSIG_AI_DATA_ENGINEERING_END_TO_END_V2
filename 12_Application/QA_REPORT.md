# QA Report — Streamlit Learning Dashboard (2026-12-13)

> Environment: macOS, Python 3.11 `.venv`, Streamlit 1.49.1, PostgreSQL lokal `msig_ai_de`. Observability (:9108/:9090/:3000) dan Airflow (:8080) hidup.
> Evidence: `15_Execution_Evidence/12_application/streamlit_learning_pytest.txt`.
> Tidak ada pengujian yang menulis database. `make test` dan `make scenarios` tidak dijalankan.

## Ringkasan
- `test_learning.py` + `test_app_pages.py`: **97 passed** (termasuk integration read-only terhadap DB lokal).
- Seluruh test non-integration repo: **95 passed**, 90 deselected.

## Hasil per kategori

| # | Pengujian | Cara | Status |
|---|---|---|---|
| 1 | Streamlit startup | Server `127.0.0.1:8501` di-restart; `/_stcore/health` = 200; AppTest `app.py` | EXECUTION VERIFIED |
| 2 | Navigation | `test_app_entrypoint_runs_with_navigation`, `test_app_entrypoint_lists_all_views` (22 halaman di A–H) | EXECUTION VERIFIED |
| 3 | Trainer mode | AppTest dengan sesi trainer terotorisasi → kunci M2 tampil; unit hash PBKDF2; mode lokal butuh loopback | EXECUTION VERIFIED |
| 4 | Participant mode | AppTest default → tidak ada isi `kunci/` / SQL referensi pada halaman 15/17/18; tombol tulis nonaktif | EXECUTION VERIFIED |
| 5 | Database connectivity | Semua halaman baru merender data aktual (catalog, monitoring, governance) | EXECUTION VERIFIED |
| 6 | Empty state | Monkeypatch tanpa run → pesan EVIDENCE NOT AVAILABLE, tanpa exception (halaman 16, 20) | EXECUTION VERIFIED (simulasi) |
| 7 | Run ID filtering | `test_run_evidence_is_filtered_by_run_id`; render Step 5/6/10/13/14 untuk 3 run FAILED berbeda | EXECUTION VERIFIED |
| 8 | Actual output verification | Setiap Step 1–15 dirender dan diperiksa tanpa `st.error` (skrip pemeriksaan per step + run FAILED dengan diagnosis LLM) | EXECUTION VERIFIED |
| 9 | SQL comparison | Kunci M2.2: PASS dasar + enhanced; SQL tukar grup: dasar PASS / enhanced FAIL; 7 pasangan wrong-vs-correct dijalankan | EXECUTION VERIFIED |
| 10 | Practicum checker integration | `cek.py M8 --json` (test) dan tombol UI → FAILED (TODO peserta), konsisten dengan exit code; M1–M7 tidak dijalankan dari UI pada sesi ini | EXECUTION VERIFIED (M8) · NOT TESTED (M1–M7 via UI) |
| 11 | Missing infrastructure | Monkeypatch HTTP gagal → status EVIDENCE NOT AVAILABLE, bukan exception/SUCCESS. Service sungguhan tidak dimatikan (aturan keselamatan) | EXECUTION VERIFIED (simulasi) · BLOCKED (mematikan service sungguhan) |
| 12 | Error handling | Viz dibungkus `_safe`; ditemukan dan diperbaiki bug `height=None` (StreamlitInvalidHeightError) di 13 step | EXECUTION VERIFIED |
| 13 | Sensitive data exposure | `test_no_sensitive_data_rendered` (10 halaman): email non-example, NIK, API key, password, path user. Ditemukan path `/Users/<nama>` dari evidence lama → diperbaiki dengan `scrub` | EXECUTION VERIFIED |
| 14 | Duplicate execution prevention | Lock eksklusif kedua gagal; `run()` → BLOCKED; lock basi dibersihkan; rerun setelah klik tidak mengeksekusi ulang (riwayat tetap 1 entri) | EXECUTION VERIFIED |
| 15 | Regression existing functionality | 12 halaman lama dirender + tombol tulis nonaktif sebelum konfirmasi (`test_app_pages.py`) | EXECUTION VERIFIED |

## Tidak diuji (dan alasannya)
- Command yang menulis DB dari UI (pipeline INCREMENTAL, governance, skenario A–F) dan tombol tulis lama: **NOT TESTED**. Menulis database memerlukan persetujuan. Validasi argv, lock, dan gate trainer sudah diuji secara unit.
- REAL_API LLM: **BLOCKED** (larangan paid API / mengirim data ke LLM eksternal); hanya evidence OFFLINE_MOCK yang dirender.
- Browser manual (klik di Chrome): **NOT TESTED** pada sesi ini; rendering diverifikasi lewat AppTest dan health server.

## Temuan dan perbaikan selama QA
1. `st.dataframe(height=None)` ditolak Streamlit 1.49 → semua step gagal render evidence. Diperbaiki.
2. Path user lokal bocor dari `governance.model_registry.metrics.artifact` dan `pipeline_runs.error_summary` lama → scrub di layer tampilan.
3. Status modul di atas halaman Workshop basi setelah klik checker → `st.rerun()` setelah eksekusi (hasil tetap di `session_state`).
4. Referensi katalog yang tidak cocok dengan source (`TABLES` sebagai annotated assignment, `step15 main`) → ditemukan oleh `test_catalog_source_references_resolve`, lalu diperbaiki.
