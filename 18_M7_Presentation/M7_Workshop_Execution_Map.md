# M7 — Workshop Execution Map

Peta ini menghubungkan setiap exercise LAB M7 (M7.1–M7.14) dengan slide deck, modul sebelumnya, file yang **sudah
ada** di proyek, command yang terverifikasi, konteks eksekusi, dampak database, dan cara validasi. Tidak ada file,
command, atau tabel baru yang dibuat untuk M7.

**Audience:** trainer & fasilitator. **Prerequisites:** bootstrap Lifecycle B–C selesai (lihat
`16_Technical_Documentation/EXECUTION_LIFECYCLES.md`). **Last verified:** 2026-12-13.

Working directory: root repo · environment `.venv` (bukan `.venv-airflow`). Jangan menampilkan isi `.env`.
Konteks: **CLI** = TERMINAL / CLI · **UI** = STREAMLIT UI · **VS** = VS CODE · **AF** = AIRFLOW UI · **GF** = GRAFANA/PROMETHEUS UI.
Dampak DB: **R** read-only · **W** menulis lab DB (izin trainer) · **–** tidak menyentuh DB.

## A. Persiapan (fasilitator, sebelum sesi — Lifecycle B/C)

| Step | Modul | Aktivitas | File | Command | DB | Validasi |
|---|---|---|---|---|---|---|
| P0 | — | Cek lingkungan | `17_Praktikum/00_Persiapan/cek_lingkungan.py` | `python 17_Praktikum/00_Persiapan/cek_lingkungan.py` | R | tidak ada ❌ wajib |
| P1 | M1 | Data sintetis V1 | `02_Synthetic_Data/step01_generate_synthetic_data.py` | `python 02_Synthetic_Data/step01_generate_synthetic_data.py --version v1 --size medium` | – | exit 0 |
| P2 | M1 | Schema + role (DESTRUKTIF `--reset`) | `03_Database_Setup/step02_create_database_schema.py` | `make db` | W | exit 0 |
| P3 | M1 | Load source | `03_Database_Setup/step03_load_source_data.py` | `make load` | W | exit 0 |
| P4 | M1 | Full load (run pertama bisa NO_ACTIVE_MODEL) | `04_Data_Engineering_Fundamentals/step04_full_load.py` | `make full` | W | rekonsiliasi PASS |
| P5 | M3/M5 | Model aktif | `06_…/step11_train_anomaly_model.py`, `08_…/step13_train_claim_risk_model.py` | `make train` | W | `python 17_Praktikum/cek.py M3` / `M5` |
| P6 | semua | Cek modul | `17_Praktikum/cek.py` | `python 17_Praktikum/cek.py semua` | R | hijau M1/M3/M5 |

## B. Briefing (slide 1–13; deck 36 slide, EN dan `_ID` bernomor sama)

| Slide | Isi | Konteks | DB |
|---|---|---|---|
| 1–4 | cover, masalah bisnis, tujuan + output, rekap M1–M6 (arsitektur/stack/schema dipindah ke notes slide 4) | — | – |
| 5–9 | perjalanan klaim 18127 (run A) dalam urutan `MAIN_TASKS`, kode `run_pipeline` | VS | – |
| 10 | Demo 1 — penelusuran read-only | VS, UI, DATABASE CLIENT | R |
| 11–13 | konteks eksekusi (+ cek kesiapan di notes), roadmap LAB, matriks skenario | CLI | R |

## C. Exercise LAB M7.1–M7.14

| LAB | Slide | Modul | Aktivitas | File | Command / halaman | Konteks | DB | Validasi / bukti |
|---|---|---|---|---|---|---|---|---|
| M7.1 | 12–13 | — | skenario & prediksi | `latihan/m7_lembar_kerja_kelompok.md` §1–2 | — | VS | – | prediksi tertulis sebelum run |
| M7.2 | 11 | M1 | environment check, kondisi awal | `cek_lingkungan.py`, `cek.py` | `python 17_Praktikum/00_Persiapan/cek_lingkungan.py` · `python 17_Praktikum/cek.py M1` · `make app` | CLI, UI | R | watermark claims + run terakhir (D → Pipeline & Rekonsiliasi) |
| M7.3 | 14–15 | M1 | baseline sehat (Skenario 1) | `step05_incremental_load.py` | `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1` | CLI | W | `run.status` SUCCESS, 19 task, recon PASS; `15_Execution_Evidence/04_fundamentals/incremental_<run_id>.json` |
| M7.4 | 16, 18, 20, 22 | M3/M4 | failure scenario | `msig_de/simulator.py`, `msig_de/pipeline.py` | `… step05_incremental_load.py --simulate 1 --inject-source dq_failure` (B) · `--inject-source volume_spike` / `missing_batch` / `duplicate_surge` / `late_batch` (C, late) · `--inject fatal:warehouse_publish` / `transient:incremental_extract` (D) | CLI | W | run_id insiden, status, before/after |
| M7.5 | 17 | M3 | investigasi DQ | `runs/<run_id>/gate.json` | F → Profiling & Data Quality | UI, VS | R | decision, critical_rules, failed_rows |
| M7.6 | 19, 21 | M3 | investigasi anomali | `msig_de/anomaly.py`, `anomaly_model.py` | F → Anomali & Baseline | UI | R | skor + threshold + flag dua detektor |
| M7.7 | 23, 29 | M4/M5 | investigasi orkestrasi | `dag_04_main_ai_pipeline.py` | D → Pipeline & Rekonsiliasi (task timeline); Airflow Graph (opsional, trainer) | UI, AF | R (trigger = W) | attempt/status per task, NO_RETRY |
| M7.8 | 29 | M4 | observability | `13_Infrastructure/grafana/dashboards/`, `alert_rules.yml` | Grafana :3000, Prometheus :9090/alerts (Jalur Lengkap) | GF | R | satu panel + satu alert (label live/rekaman) |
| M7.9 | 24–25 | M5/M6 | diagnosis AI | `runs/<run_id>/llm_diagnosis.json` | F → Incident & Human Review; opsional `python 08_AI_Integration/step17_analyze_incident.py --run-id RUN_ID --mode REAL_API` | UI (CLI opsional) | R (step17 = W) | mode, 2 fakta, 2 hipotesis, 1 klaim tak didukung |
| M7.10 | 25 | M6 | human review | — | F → Incident & Human Review (Simpan keputusan) / Anomali (Simpan review) | UI | – / W | ≥ 1 diterima, ≥ 1 ditolak + alasan |
| M7.11 | 26 | M5 | remediation | `17_Praktikum/M5_AI_Pipeline_Workflow/perbaiki_upstream.sql` | `python 17_Praktikum/jalankan_sql.py 17_Praktikum/M5_AI_Pipeline_Workflow/perbaiki_upstream.sql --tampil` (B) | CLI | W | `klaim_diperbaiki` > 0 |
| M7.12 | 27 | M1/M4 | safe rerun | `step05_incremental_load.py` | `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --rerun` | CLI | W | 6 pemeriksaan (status, gate, duplikat, recon, watermark, publikasi) |
| M7.13 | 29 | M3–M6 | prototipe kelompok | `m3_rule_baru.py` (`MSIG_EXTRA_RULES`), `praktikum_rules.yml`, DAG M5, role `msig_lab_<nama>` | lihat LAB M7.13 | VS, CLI | W / DDL | path file + output bukti |
| M7.14 | 13, 32–33 | — | dokumentasi bukti | `step20_run_end_to_end.py` | `python 11_End_To_End_Workshop/step20_run_end_to_end.py --scenarios B` lalu `python 17_Praktikum/cek.py M7` | CLI | W (cek = R) | `Scenario B: 9/9 expectations met`; cek M7 lulus |

## D. Demo trainer

| Slide | Demo | DB | Fallback |
|---|---|---|---|
| 10 | Demo 1 — telusuri claim 18127 / run `inc_20261211T072338_5d9da6` | R | `scenario_A.json` + WORKED_EXAMPLES Example A (RECORDED) |
| 28 | Demo 2 — Skenario 2 live: block → diagnosis → recover | W (laptop trainer) | `scenario_B.json` + WORKED_EXAMPLES Example B (RECORDED) |

## E. Investigasi & penutup (slide 29–36)
Empat lensa modul (29: M2 SQL, orkestrasi, observability, governance — menggantikan 4 slide lensa lama), peta Streamlit
(30), satu knowledge check (31; jawaban di Trainer guide), acceptance (32), hand-over M8 (33), troubleshooting (34),
ringkasan (35), referensi (36).

## F. Catatan
- Runner Python (`step05`, `step20`) dan DAG Airflow menjalankan task yang sama — jangan bersamaan di DB yang sama
  (`max_active_runs=1` hanya berlaku di Airflow).
- `LLM_MODE=REAL_API` hanya dengan key latihan dari trainer; selain itu `OFFLINE_MOCK` dan dilabeli.
- LAB.md memakai nomor halaman Streamlit lama (4, 6, 7, 9, 12) — terjemahannya di slide 30 dan
  `M7_Application_Walkthrough.md`.
- Kunci lembar kerja di `17_Praktikum/M7_Workshop/kunci/` hanya untuk trainer.
