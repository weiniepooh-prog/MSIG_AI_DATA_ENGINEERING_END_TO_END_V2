# Changelog — 12_Application

## 2026-12-13 — Learning, execution & traceability enhancement
### Ditambahkan
- Navigasi A–H (`app.py`, `st.navigation` bersection). Semua halaman lama dipertahankan.
- Paket `learning/`: `status` (7 status baku), `auth` (Trainer/Participant, PBKDF2, mode lokal loopback), `catalog` (15 step × 15 section, 3 lifecycle; Lifecycle 3 dari `pipeline.py`), `evidence` (per Run ID), `exec_control` (allowlist, lock, riwayat), `praktikum` (LAB.md + `cek.py --json`), `sqlcheck` (read-only, role terbatas, timeout, guard), `render`, `viz` (Step 1–15).
- Halaman: `13_architecture`, `14_setup_steps`, `15_training`, `16_pipeline_steps`, `17_workshop`, `18_m2_sql_validation`, `19_monitoring_steps`, `20_run_trace`, `21_exec_control`, `22_walkthrough`.
- `make_trainer_hash.py`; `TRAINER_GUIDE.md`; `PARTICIPANT_GUIDE.md`; `QA_REPORT.md`.
- `17_Praktikum/cek.py --json FILE` dan `_labkit.Laporan.ke_dict()` (perilaku pemeriksaan tidak berubah).
- Test: `14_Testing/tests/test_learning.py`.
### Diubah
- `app_common.confirm_button`: aksi tulis hanya untuk trainer terotorisasi (atau `MSIG_ALLOW_PARTICIPANT_WRITES=1`).
- `app_common.query`/`read_json`: scrub path user lokal pada nilai yang ditampilkan.
- `02_operations.py`: form tulis mengikuti `can_write()`.
- `04_pipeline.py`, `12_scenarios.py`: lock `pipeline` dan cek RUNNING di DB untuk mencegah duplicate/concurrent run.
- `07_anomalies.py`: evaluasi terhadap ground truth hanya di Trainer Mode.
- `.env.example`: variabel `MSIG_TRAINER_*`, `MSIG_ALLOW_PARTICIPANT_WRITES` (dikomentari).
