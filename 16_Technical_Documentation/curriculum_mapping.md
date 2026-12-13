# Curriculum Mapping (M1–M8)

Dokumen ini memetakan setiap modul praktikum M1–M8 ke implementasi nyata di repository: learning objective, business context, technical concept, source code yang dipelajari, exercise (sesuai heading `### Mx.y` di `17_Praktikum/<modul>/LAB.md`), output yang wajib dihasilkan, apa yang **benar-benar** diperiksa automated checker `17_Praktikum/cek.py`, halaman Streamlit, referensi dokumentasi teknis, prerequisite, modul berikutnya, serta **alasan urutan modul**. Dokumen ini tidak berisi kunci jawaban; isi `17_Praktikum/*/kunci/` tidak direproduksi.

- **Audience:** peserta (memilih urutan belajar dan self-validation), trainer (memetakan modul ke kode dan evidence), technical reviewer (memastikan kurikulum sesuai implementasi).
- **Prerequisites:** [17_Praktikum/00_Persiapan/PERSIAPAN.md](../17_Praktikum/00_Persiapan/PERSIAPAN.md) selesai; terminal di **repo root**; virtual environment `.venv` aktif (`source .venv/bin/activate`, Windows `.venv\Scripts\Activate.ps1`). Command LAB ditulis `python ...` dengan asumsi venv aktif; tanpa aktivasi gunakan `.venv/bin/python ...`.
- **Last verified:** 2026-12-13 — heading exercise dibaca dari setiap `LAB.md`; isi checker dibaca dari `cek_m1`…`cek_m8` di [cek.py](../17_Praktikum/cek.py); `python 17_Praktikum/cek.py semua` dijalankan read-only pada folder `latihan/` (hasil di bagian 4).

> **Istilah singkat**
> - **Exercise** — satu langkah latihan bernomor (`M1.1`, `M1.2`, …) di `LAB.md`.
> - **Automated checker** — skrip [cek.py](../17_Praktikum/cek.py) yang memeriksa hasil peserta secara read-only dan mencetak status per cek: `LULUS`, `GAGAL` (dengan petunjuk), atau `LEWATI` (tidak berlaku di jalur/OS Anda).
> - **Jalur Inti / Jalur Lengkap** — Jalur Inti wajib dan jalan di semua OS (Python + PostgreSQL). Jalur Lengkap opsional dan memerlukan Prometheus/Grafana/Airflow (macOS, Linux, atau WSL2). Lihat [17_Praktikum/README.md](../17_Praktikum/README.md).
> - **Folder `latihan/`** — file yang diedit peserta. **Folder `kunci/`** — kunci jawaban trainer; **tidak** ikut paket peserta (`17_Praktikum/buat_paket_peserta.py` mengecualikan `kunci/` dan `CATATAN_TRAINER.md` kecuali `--dengan-kunci`).

## Daftar Isi

1. [Ringkasan pemetaan M1–M8](#1-ringkasan-pemetaan-m1m8)
2. [Mengapa urutan M1 → M8](#2-mengapa-urutan-m1--m8)
3. [Detail per modul](#3-detail-per-modul)
4. [Automated checker: apa yang benar-benar diperiksa](#4-automated-checker-apa-yang-benar-benar-diperiksa)
5. [Proses: menjalankan dan memvalidasi satu modul praktikum (A–L)](#5-proses-menjalankan-dan-memvalidasi-satu-modul-praktikum-al)
6. [TRAINER ONLY — rujukan materi trainer](#6-trainer-only--rujukan-materi-trainer)
7. [Discrepancy dan known gaps](#7-discrepancy-dan-known-gaps)

---

## 1. Ringkasan pemetaan M1–M8

| Modul | Business problem | Technical concept utama | Source code inti | Output modul | Checker | Streamlit (utama) |
|---|---|---|---|---|---|---|
| **M1** Data Engineering Fundamentals | Warehouse klaim harus benar tanpa baris hilang/dobel walau pipeline dijalankan ulang | Lifecycle pipeline, full vs incremental, composite watermark, idempotency, reconciliation, star schema, batch vs streaming | `msig_de/etl.py`, `msig_de/warehouse.py`, `msig_de/pipeline.py`, `04_Data_Engineering_Fundamentals/` | `latihan/m1_watermark.py`, `latihan/m1_arsitektur.md` (pipeline architecture overview) | `cek_m1` | B → Step 1–4; D → Pipeline & Rekonsiliasi |
| **M2** AI-Assisted SQL Engineering | Analis memakai AI untuk SQL tanpa membocorkan data dan tanpa angka salah | Approved metadata, least-privilege role, SQL AI = draf, verifikasi independen, fan-out/NULL/timezone, `EXPLAIN ANALYZE` | `05_AI_Assisted_SQL/step06_extract_metadata.py`, `step06b_validate_sql_pairs.py`, `step07b_profile_for_ai.py`, `ai_workspace/`, `17_Praktikum/M2_AI_Assisted_SQL/buat_prompt.py` | 6 file `latihan/m2_*.sql` + prompt | `cek_m2` | E → M2 AI-SQL Validation; E → SQL Engineering & Plans |
| **M3** Data Quality & Anomaly Detection | Data buruk tidak boleh masuk laporan; hari yang tidak biasa harus diinvestigasi | Profiling vs rules vs anomaly; severity WARNING/ERROR/CRITICAL; quarantine; Quality Gate; Isolation Forest vs statistik; look-ahead | `msig_de/quality.py`, `gx_suite.py`, `anomaly.py`, `anomaly_model.py`, `06_Data_Quality_Anomaly_Detection/step08–step12` | `latihan/m3_rule_baru.py`, `latihan/m3_detektor.py`, data quality checklist | `cek_m3` | F → Profiling & Data Quality; F → Anomali & Baseline |
| **M4** Pipeline Reliability | Pipeline yang gagal diam-diam lebih berbahaya daripada yang gagal terang-terangan | Monitoring tables, observability chain (exporter → Prometheus → Grafana), alert rule, retry/NO_RETRY, safe rerun | `msig_de/runtime.py`, `exporter.py`, `13_Infrastructure/prometheus/`, `13_Infrastructure/grafana/` | 3 query `latihan/m4_q*.sql`, `latihan/m4_alert_rule.yml`, `latihan/m4_dashboard_konsep.md` (monitoring dashboard concept) | `cek_m4` | F → Step 14–15; F → System Health & Tools |
| **M5** AI in Data Pipeline & Workflow | Prioritas klaim dan diagnosis insiden dibantu AI, keputusan tetap manusia | Detect (sebelum gate) / Enrich (setelah gate) / Diagnose (saat gagal); training vs inference; registry; LLM guardrail; DAG Airflow | `msig_de/risk.py`, `llm.py`, `incidents.py`, `pipeline.py`, `09_Airflow_Orchestration/dags/` | `latihan/m5_validasi_llm.py`, `latihan/dags/m5_dag_latihan.py` (AI-enhanced workflow) | `cek_m5` | C → Training, Registry & Activation; D → Klaim Ter-enrich AI; F → Incident & Human Review |
| **M6** AI Governance & Security | Auditor bertanya bagaimana membuktikan analis tidak bisa membaca NIK dan LLM tidak menerima email nasabah | Classification, least privilege, masking vs redaction vs pseudonymization, prompt injection, audit, retensi | `03_Database_Setup/sql/07_roles_and_grants.sql`, `msig_de/security.py`, `msig_de/db.py` (`role_session`), `10_AI_Governance_Security/step19*` | `latihan/m6_role_auditor.sql`, `latihan/m6_privasi.py`, `latihan/m6_governance_checklist.md` (governance checklist) | `cek_m6` | G → Governance & Audit |
| **M7** End-to-End Workshop | Laporan klaim harian bisa salah tanpa disadari bila feed rusak, volume aneh, atau publish gagal | Integrasi M1–M6: prediksi, investigasi 5 sudut pandang, human review, remediation, safe rerun | `11_End_To_End_Workshop/step20_run_end_to_end.py`, `msig_de/simulator.py`, `msig_de/pipeline.py` | `latihan/m7_lembar_kerja_kelompok.md` (working prototype + evidence) | `cek_m7` | D → Kontrol Skenario Aman; H → Run ID Traceability |
| **M8** Presentation & Discussion | Manajemen butuh jawaban: apakah laporan bisa dipercaya, apa yang terjadi saat masalah, apa yang kurang untuk produksi | Evidence-based technical storytelling, implemented vs future, production readiness | `18_M8_Presentation/` (template, rubric, gap analysis) | `latihan/m8_kerangka_presentasi.md` | `cek_m8` | H → Run ID Traceability; A → Overview & Arsitektur |

Semua modul juga tampil di **Streamlit → E. Workshop M1–M8 → Modul M1–M8 + cek.py** (`12_Application/views/17_workshop.py`: menampilkan isi `LAB.md` dan hasil `cek.py --json`). Jalankan Streamlit dengan `make app` dari repo root, buka http://127.0.0.1:8501.

## 2. Mengapa urutan M1 → M8

Urutan pembelajaran **tidak sama** dengan urutan runtime pipeline (lihat [EXECUTION_LIFECYCLES.md — F. Workshop Execution](EXECUTION_LIFECYCLES.md#f-workshop-execution)). Urutan dipilih berdasarkan dependency **data** dan **konsep**:

```mermaid
flowchart LR
    P["00 Persiapan - venv, PostgreSQL, cek_lingkungan"] --> M1
    M1["M1 - warehouse + riwayat run"] --> M2["M2 - SQL di atas warehouse"]
    M1 --> M3["M3 - DQ + anomaly di atas staging dan batch_metrics"]
    M3 --> M4["M4 - memantau penjaga M3"]
    M3 --> M5["M5 - model anomali ACTIVE dipakai Detect"]
    M4 --> M5
    M5 --> M6["M6 - membuktikan kontrol atas data + LLM M5"]
    M6 --> M7["M7 - satu insiden end-to-end"]
    M7 --> M8["M8 - presentasi berbasis bukti M7"]
```

| Transisi | Alasan (dependency nyata) |
|---|---|
| Persiapan → M1 | M1 membuat database, memuat `source.*`, dan menjalankan full load. Tanpa ini tidak ada table untuk modul lain. |
| M1 → M2 | M2 menulis SQL ke `warehouse.fact_claim` dan memeriksa `source.claims`; checker M2.2 membandingkan dengan total di `warehouse.fact_claim`. LAB M2 mensyaratkan `cek.py M1` lulus "Full load SUCCESS". |
| M1 → M3 | M3 memakai `staging.stg_*` dan `monitoring.batch_metrics` yang baru terisi setelah full load M1. |
| M3 → M4 | M4 memantau "penjaga" yang dibangun di M3 (`monitoring.dq_results`, `pipeline_runs`, gate). Query on-call M4.2 butuh riwayat run dan hasil DQ. |
| M3 + M4 → M5 | M5 Detect memakai model `batch_anomaly_iforest` ACTIVE dari M3.5; siklus insiden M5.4 memakai pemahaman rerun aman dan monitoring dari M4. |
| M5 → M6 | M6 membuktikan kontrol atas hal yang dibangun di M1–M5: data pribadi di warehouse dan evidence yang dikirim ke LLM (`governance.llm_interactions` dari M5). |
| M6 → M7 | M7 menggabungkan semua komponen dalam satu insiden kelompok; butuh model aktif (M3/M5) dan pemahaman governance untuk keputusan human review. |
| M7 → M8 | Lembar kerja M7 adalah sumber bukti utama presentasi M8; LAB M8 mensyaratkan `cek.py M7` lulus. |

## 3. Detail per modul

Format setiap modul: learning objective → business context → technical concept → source code → exercise → required output → automated checker → Streamlit → dokumentasi → prerequisite → next module.

### 3.1 M1 — Data Engineering Fundamentals

- **LAB:** [17_Praktikum/M1_Fundamentals/LAB.md](../17_Praktikum/M1_Fundamentals/LAB.md) · **Materi trainer:** `18_M1_Presentation/`
- **Learning objective:** (1) menjelaskan lifecycle pipeline extract → validate → transform → publish → reconcile → commit watermark; (2) membuktikan incremental load idempotent (rerun tanpa perubahan = 0 baris); (3) menulis query composite watermark yang tidak kehilangan data; (4) membandingkan latensi batch vs streaming dengan angka nyata.
- **Business context:** tim klaim butuh warehouse yang selalu benar, tanpa baris hilang atau dobel, walaupun pipeline dijalankan ulang. Semua modul berikutnya memakai warehouse hasil M1.
- **Technical concept:** full vs incremental load; composite watermark `(updated_at, pk)` dengan `safety_lag_seconds`; watermark pending vs committed; UPSERT idempotent dengan guard `source_updated_at`; reconciliation; star schema; transactional outbox dan streaming lokal.
- **Source code dipelajari:** [msig_de/etl.py](../msig_de/etl.py) (`extract`, `get_watermark`, `load_raw`, `transform`), [msig_de/warehouse.py](../msig_de/warehouse.py) (`publish`, `reconcile`, `commit_watermark`), [msig_de/pipeline.py](../msig_de/pipeline.py) (`MAIN_TASKS`), [step04_full_load.py](../04_Data_Engineering_Fundamentals/step04_full_load.py), [step05_incremental_load.py](../04_Data_Engineering_Fundamentals/step05_incremental_load.py), [streaming/run_streaming_demo.py](../04_Data_Engineering_Fundamentals/streaming/run_streaming_demo.py).

| Exercise | Aktivitas | Command utama (repo root, `.venv`) | Required output |
|---|---|---|---|
| M1.1 Siapkan data dan database | RUN | `python 02_Synthetic_Data/step01_generate_synthetic_data.py --version v1 --size medium`; `python 03_Database_Setup/step02_create_database_schema.py --reset --bench` (**DESTRUKTIF**: menghapus schema); `python 13_Infrastructure/native/create_readonly_logins.py`; `python 03_Database_Setup/step03_load_source_data.py --version v1 --size medium` | `source.*` terisi; `governance.column_classification` 117 baris |
| M1.2 Full load dan rekonsiliasi | RUN, OBSERVE | `python 04_Data_Engineering_Fundamentals/step04_full_load.py` | Run `FULL` SUCCESS di `monitoring.pipeline_runs`; `monitoring.reconciliation` PASS 4 table |
| M1.3 Incremental, idempotency, dan streaming | RUN, OBSERVE | `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --rerun`; `python 04_Data_Engineering_Fundamentals/streaming/run_streaming_demo.py` | Run INCREMENTAL dengan `rows_out > 0` dan satu rerun dengan 0 baris; `15_Execution_Evidence/04_streaming/streaming_demo_results.json` |
| M1.4 Composite watermark | EDIT, VALIDATE | edit `latihan/m1_watermark.py` | Fungsi yang mengembalikan SQL extract composite watermark |
| M1.5 Pipeline architecture overview | EDIT, VALIDATE | edit `latihan/m1_arsitektur.md` | Lembar kerja tanpa penanda `TODO` (output resmi modul: pipeline architecture overview; referensi [01_Architecture/architecture_overview.md](../01_Architecture/architecture_overview.md)) |

- **Automated checker (`cek_m1`):** `source.claims` > 0 baris; run FULL terbaru berstatus SUCCESS; semua baris `monitoring.reconciliation` run tersebut PASS; ada run INCREMENTAL SUCCESS dengan `incremental_extract.rows_out > 0` **dan** ada yang `rows_out = 0` (bukti rerun idempotent); `monitoring.watermarks` tidak kosong; fungsi di `m1_watermark.py` dijalankan pada data nyata dengan watermark di tengah *ties* (`updated_at` kembar) lalu dibandingkan dengan referensi independen: tidak ada baris hilang, tidak melewati batas atas `:upper`, tidak ada duplikat dan urutan stabil (LEWATI bila data tidak punya ties); `streaming_demo_results.json` semua cek bernilai true; `m1_arsitektur.md` tanpa `TODO`.
- **Streamlit:** B. Initial Setup → Step 1–4: Config → Source Loading; B → Database Explorer & ERD; D. End-to-End Pipeline Execution → Step 5–13 per Run ID; D → Pipeline & Rekonsiliasi.
- **Dokumentasi:** [MASTER Bab 4 Data Ingestion dan ETL](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#4-data-ingestion-dan-etl), [MASTER Bab 9](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#9-data-warehouse-data-mart-dan-publication), [data_dictionary.md](data_dictionary.md), [step_by_step_execution.md](step_by_step_execution.md), [business_definitions.md](business_definitions.md).
- **Prerequisite:** Persiapan selesai; `python 17_Praktikum/00_Persiapan/cek_lingkungan.py` menampilkan "Laptop siap".
- **Next module:** M2 (memakai warehouse M1) dan M3 (memakai staging M1).

### 3.2 M2 — AI-Assisted SQL Engineering

- **LAB:** [17_Praktikum/M2_AI_Assisted_SQL/LAB.md](../17_Praktikum/M2_AI_Assisted_SQL/LAB.md) · **Materi trainer:** `18_M2_Presentation/`
- **Learning objective:** (1) menjelaskan cara metadata aman untuk AI diekstrak dan mengapa role khusus dipakai; (2) memperlakukan SQL dari AI sebagai draf — jalankan dengan role terbatas dan cocokkan dengan referensi; (3) mengenali SQL yang "terlihat benar" tetapi salah (fan-out, NULL, zona waktu); (4) membuktikan optimasi dengan `EXPLAIN ANALYZE`.
- **Business context:** analis ingin memakai AI untuk menulis SQL ke warehouse klaim. Risikonya: data pribadi bocor ke layanan AI, dan SQL dari AI menghasilkan angka salah. **Tidak ada skrip Python yang memanggil AI** di modul ini; peserta sendiri yang menyalin prompt ke asisten AI.
- **Technical concept:** approved metadata (struktur saja, bukan isi) diekstrak oleh role `msig_metadata_preparer`; isolated AI workspace; eksekusi read-only sebagai `msig_analyst`/`msig_source_reader`; verifikasi independen; grain dan fan-out; semantik NULL dalam predikat; filter tanggal pada kolom `TIMESTAMPTZ` dan zona waktu; rencana eksekusi (Index Scan vs Seq Scan).
- **Source code dipelajari:** [step06_extract_metadata.py](../05_AI_Assisted_SQL/step06_extract_metadata.py), [step07b_profile_for_ai.py](../05_AI_Assisted_SQL/step07b_profile_for_ai.py), [step07_sample_data.py](../05_AI_Assisted_SQL/step07_sample_data.py), [step06b_validate_sql_pairs.py](../05_AI_Assisted_SQL/step06b_validate_sql_pairs.py), [ai_workspace/](../05_AI_Assisted_SQL/ai_workspace/README.md), [sql/wrong_vs_correct/](../05_AI_Assisted_SQL/sql/wrong_vs_correct/), [buat_prompt.py](../17_Praktikum/M2_AI_Assisted_SQL/buat_prompt.py), [jalankan_sql.py](../17_Praktikum/jalankan_sql.py).

| Exercise | Aktivitas | Command utama | Required output |
|---|---|---|---|
| M2.1 Metadata aman untuk AI | RUN, OBSERVE | `python 05_AI_Assisted_SQL/step06_extract_metadata.py`; opsional `python 05_AI_Assisted_SQL/step07b_profile_for_ai.py` | `05_AI_Assisted_SQL/ai_workspace/approved_metadata/database_schema.json` tanpa email/NIK |
| M2.2 SQL dari AI + verifikasi independen | EDIT, VALIDATE | `python 17_Praktikum/M2_AI_Assisted_SQL/buat_prompt.py`; edit `latihan/m2_sql_dari_ai.sql`; `python 17_Praktikum/jalankan_sql.py 17_Praktikum/M2_AI_Assisted_SQL/latihan/m2_sql_dari_ai.sql --tampil` | SQL dengan kolom `product_line`, `claim_count`, `total_claimed` |
| M2.3 Perbaiki 3 SQL yang salah | OBSERVE, EDIT, VALIDATE | `python 05_AI_Assisted_SQL/step06b_validate_sql_pairs.py`; edit `latihan/m2_perbaiki_02_fanout.sql`, `m2_perbaiki_03_null.sql`, `m2_perbaiki_05_tanggal.sql` | 3 SQL yang hasilnya cocok dengan versi benar di `pairs.yaml` |
| M2.4 Optimasi dengan bukti | EDIT, VALIDATE | edit `latihan/m2_optimasi.sql`; jalankan dengan `jalankan_sql.py ... --tampil` | Query dengan hasil identik dan rencana eksekusi memakai index |

- **Perhatian:** `jalankan_sql.py` menjalankan file sebagai user `.env` (pemilik DB) lalu COMMIT; isi file latihan M2 hanya boleh `SELECT`. `permission denied` baru terlihat di `cek.py M2` yang memakai role terbatas dalam transaksi READ ONLY.
- **Automated checker (`cek_m2`):** file `approved_metadata/database_schema.json` ada dan tidak memuat pola email atau angka 16 digit; `m2_sql_dari_ai.sql` dijalankan sebagai `msig_analyst` (READ ONLY): harus berhasil, memuat kolom `product_line`, `claim_count`, `total_claimed`, dan **jumlah total** `claim_count`/`total_claimed` sama dengan perhitungan independen klaim submission tahun 2026 di `warehouse.fact_claim` (catatan: hanya grand total + kolom wajib yang dicek, bukan nilai per grup/grain — lihat bagian 7); tiga file M2.3 dijalankan sebagai `msig_analyst` dan nilai `check_column` dibandingkan dengan SQL benar dari `05_AI_Assisted_SQL/sql/wrong_vs_correct/pairs.yaml`; `m2_optimasi.sql` dijalankan sebagai `msig_source_reader`: hasil harus sama dengan query awal dan `EXPLAIN (ANALYZE, FORMAT JSON)` harus memuat `Index` tanpa `Seq Scan`.
- **Streamlit:** E. Workshop M1–M8 → M2 AI-SQL Validation (`18_m2_sql_validation.py`: validasi basic + enhanced per grup, read-only `msig_analyst`); E → SQL Engineering & Plans (`05_sql.py`).
- **Dokumentasi:** [MASTER Bab 3 AI-Assisted Data Engineering](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#3-ai-assisted-data-engineering), [data_dictionary.md §7](data_dictionary.md#7-schema-warehouse), [governance_and_security.md](governance_and_security.md), evidence `15_Execution_Evidence/05_sql/` (termasuk `benchmark_results.md`).
- **Prerequisite:** `python 17_Praktikum/cek.py M1` lulus "Full load SUCCESS"; salah satu asisten AI siap (Persiapan Langkah 6).
- **Next module:** M3.

### 3.3 M3 — Data Quality & Anomaly Detection

- **LAB:** [17_Praktikum/M3_Data_Quality_Anomaly/LAB.md](../17_Praktikum/M3_Data_Quality_Anomaly/LAB.md) · **Materi trainer:** `18_M3_Presentation/`
- **Learning objective:** (1) membedakan profiling, data contract, schema validation, Great Expectations, custom rules, quarantine, dan Quality Gate; (2) menjelaskan severity: `WARNING` dipublish dan dicatat, `ERROR` dikarantina, `CRITICAL` memblok batch; (3) menambah rule DQ baru yang dievaluasi pipeline; (4) menulis detektor anomali tanpa look-ahead dan membandingkannya dengan Isolation Forest secara jujur.
- **Business context:** feed klaim berisi klaim tanpa polis, nominal negatif, kiriman ulang, atau hari tanpa data. Data buruk yang lolos membuat laporan salah; aturan terlalu ketat menahan klaim sah.
- **Technical concept:** profiling (untuk manusia) vs rules (memutuskan validitas) vs anomaly detection (memicu investigasi, **tidak** memengaruhi gate); config `data_quality` (`block_on: [CRITICAL]`, `quarantine_on: [ERROR, CRITICAL]`, `max_error_rate_before_critical: 0.05`); rule tambahan via env `MSIG_EXTRA_RULES` (`quality.load_extra_rules`); look-ahead (memakai data masa depan untuk menilai masa lalu); Isolation Forest (score = −decision_function, threshold kuantil 0.95) dan detektor `robust_seasonal`.
- **Source code dipelajari:** [msig_de/quality.py](../msig_de/quality.py) (`RULES` 33 rule, `evaluate`, `decide_gate`, `load_extra_rules`), [msig_de/gx_suite.py](../msig_de/gx_suite.py), [msig_de/contracts.py](../msig_de/contracts.py), [msig_de/schema_validation.py](../msig_de/schema_validation.py), [msig_de/anomaly.py](../msig_de/anomaly.py), [msig_de/anomaly_model.py](../msig_de/anomaly_model.py), [config.yaml](../00_Project_Configuration/config.yaml).

| Exercise | Aktivitas | Command utama | Required output |
|---|---|---|---|
| M3.1 Profiling dengan YData | RUN, OBSERVE | `python 06_Data_Quality_Anomaly_Detection/step08_profile_data.py --mode minimal` (atau `--mode full --tables claims --sample 8000`) | File HTML di `06_Data_Quality_Anomaly_Detection/outputs/profiling/` |
| M3.2 Validasi DQ, quarantine, dan Quality Gate | RUN, OBSERVE | `python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py` | `06_Data_Quality_Anomaly_Detection/outputs/dq/data_quality_checklist.md` (output resmi modul) |
| M3.3 Rule DQ baru masuk pipeline | EDIT, RUN, VALIDATE | edit `latihan/m3_rule_baru.py`; set `MSIG_EXTRA_RULES` sesuai LAB; `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1` | Rule `CLM_LATE_REPORTING` muncul di `monitoring.dq_results` |
| M3.4 Detektor anomali tanpa look-ahead | EDIT, VALIDATE | edit `latihan/m3_detektor.py` | Fungsi `deteksi_zscore` |
| M3.5 Latih Isolation Forest dan bandingkan dengan statistik | RUN, OBSERVE | `python 06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py --activate` | Model `batch_anomaly_iforest` ACTIVE di `governance.model_registry` |
| M3.6 Inference anomali | RUN, OBSERVE, VALIDATE | `python 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py` | Baris di `monitoring.anomaly_results` |

- **Automated checker (`cek_m3`):** ≥ 1 file HTML profiling; `data_quality_checklist.md` ada; `RULES_TAMBAHAN` di `m3_rule_baru.py` memuat rule `CLM_LATE_REPORTING` dengan severity `WARNING` + action `RECORD`, hasil check-nya pada `stg_claims` run FULL terbaru identik dengan referensi independen, dan rule tersebut sudah tercatat di `monitoring.dq_results` (bukti dievaluasi pipeline); `deteksi_zscore` di `m3_detektor.py` menghasilkan hari anomali yang sama dengan referensi pada `monitoring.batch_metrics` **dan** lolos uji look-ahead (mengubah hari terakhir tidak mengubah hasil hari sebelumnya); tepat satu model `batch_anomaly_iforest` ACTIVE; `monitoring.anomaly_results` tidak kosong.
- **Streamlit:** F. Monitoring & Observability → Profiling & Data Quality; F → Anomali & Baseline; C. Model Development & Training → Training, Registry & Activation.
- **Dokumentasi:** [MASTER Bab 5 Data Quality dan Quality Gate](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#5-data-quality-dan-quality-gate), [MASTER Bab 6 AI Model Training](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#6-ai-model-training), [data_quality_and_anomaly.md](data_quality_and_anomaly.md), [data_dictionary.md §8](data_dictionary.md#8-schema-monitoring).
- **Prerequisite:** M1 selesai (full load SUCCESS sehingga `staging.stg_*` dan `monitoring.batch_metrics` terisi); `python 17_Praktikum/cek.py M1` tanpa gagal pada cek sistem.
- **Next module:** M4.

### 3.4 M4 — Pipeline Reliability

- **LAB:** [17_Praktikum/M4_Pipeline_Reliability/LAB.md](../17_Praktikum/M4_Pipeline_Reliability/LAB.md) · **Materi trainer:** `18_M4_Presentation/`
- **Learning objective:** (1) menjawab pertanyaan on-call (sukses? segar? apa yang rusak?) dengan SQL read-only di `monitoring.*`; (2) menjelaskan rantai observability: table monitoring → exporter → Prometheus → Grafana; (3) menulis alert rule Prometheus yang benar (metrik, ambang, `for`, severity); (4) membuktikan publish gagal tidak memajukan watermark dan tidak menulis setengah data, lalu rerun aman.
- **Business context:** peserta berperan sebagai on-call pipeline klaim harian; laporan basi atau setengah jadi yang dipakai rapat manajemen adalah insiden mahal.
- **Technical concept:** "kotak hitam" pipeline (`pipeline_runs`, `task_runs`, `dq_results`, `watermarks`); watermark age vs source lag; exporter pull :9108, Prometheus :9090 (`scrape_interval` 15s), Grafana :3000; `freshness_sla_hours` 26; retry (max 3 attempt) vs `NO_RETRY_TASKS`; failure injection `--inject fatal:TASK`.
- **Source code dipelajari:** [msig_de/runtime.py](../msig_de/runtime.py), [msig_de/exporter.py](../msig_de/exporter.py), [alert_rules.yml](../13_Infrastructure/prometheus/alert_rules.yml), [recording_rules.yml](../13_Infrastructure/prometheus/recording_rules.yml), [praktikum_rules.yml](../13_Infrastructure/prometheus/praktikum_rules.yml), [build_dashboards.py](../13_Infrastructure/grafana/build_dashboards.py), [observability.sh](../13_Infrastructure/native/observability.sh), [step15_collect_pipeline_metrics.py](../07_Pipeline_Reliability/step15_collect_pipeline_metrics.py).

| Exercise (urutan LAB) | Aktivitas | Command utama | Required output |
|---|---|---|---|
| M4.2 Menjawab pertanyaan on-call dengan SQL | EDIT, RUN, VALIDATE | edit `latihan/m4_q1_success_rate.sql`, `m4_q2_top_dq_rules.sql`, `m4_q3_freshness.sql`; `python 17_Praktikum/jalankan_sql.py 17_Praktikum/M4_Pipeline_Reliability/latihan/m4_q1_success_rate.sql --tampil` (dst.) | 3 query dengan nama dan urutan kolom WAJIB sesuai LAB |
| M4.3 Alert rule `StaleWarehouseData` | EDIT, VALIDATE | edit `latihan/m4_alert_rule.yml` | YAML rule lengkap (`alert`, `expr`, `for`, `labels`, `annotations`) |
| M4.5 [Jalur Lengkap] Nyalakan observability dan muat alert | RUN, EDIT, OBSERVE | `bash 13_Infrastructure/native/observability.sh start` / `status` / `stop`; salin rule ke `13_Infrastructure/prometheus/praktikum_rules.yml`; opsional `python 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py` | Exporter, Prometheus, Grafana UP; rule termuat |
| M4.6 Picu kegagalan teknis lalu rerun aman | RUN, OBSERVE | `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject fatal:warehouse_publish`, lalu `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py` | Run FAILED tanpa publikasi parsial, lalu run SUCCESS |
| M4.4 Monitoring dashboard concept (dikerjakan terakhir) | EDIT, VALIDATE | edit `latihan/m4_dashboard_konsep.md` | Lembar kerja tanpa `TODO` (output resmi modul; referensi dashboard [13_Infrastructure/grafana/dashboards/](../13_Infrastructure/grafana/dashboards/)) |

- **Catatan penomoran:** LAB M4 tidak punya exercise M4.1; urutan pengerjaan M4.2 → M4.3 → M4.5 → M4.6 → M4.4 (M4.4 terakhir karena memakai hasil exercise lain). Jalur Inti melewati M4.5.
- **Automated checker (`cek_m4`):** tiap query M4.2 dijalankan sebagai `msig_monitoring_viewer` (READ ONLY) dan dibandingkan kolom (nama + urutan) dan barisnya dengan query referensi di dalam `cek.py`; `m4_alert_rule.yml`: YAML valid dengan field `alert`, `expr`, `for`, `labels`, `annotations`, severity `warning`/`critical`, metrik di `expr` benar-benar diekspor exporter (`msig_*`), ambang setara 26 jam; `promtool check rules` bila `promtool` terpasang (LEWATI bila tidak); `m4_dashboard_konsep.md` tanpa `TODO`; Jalur Lengkap: exporter `/metrics` aktif, semua target Prometheus UP, `expr` valid sebagai PromQL, rule `StaleWarehouseData` termuat, Grafana aktif — service yang tidak berjalan dicatat **LEWATI**, bukan GAGAL.
- **Streamlit:** F. Monitoring & Observability → Step 14–15: Incident & Observability; F → System Health & Tools; D → Pipeline & Rekonsiliasi.
- **Dokumentasi:** [MASTER Bab 11 Monitoring dan Observability](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#11-monitoring-dan-observability), [MASTER Bab 12](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#12-incident-human-review-dan-safe-rerun), [reliability_and_observability.md](reliability_and_observability.md), [runbook_incidents.md](runbook_incidents.md), [troubleshooting.md](troubleshooting.md).
- **Prerequisite:** M1 dan M3 selesai (ada riwayat run); `python 17_Praktikum/cek.py M3` tanpa gagal pada cek sistem; Jalur Lengkap: Prometheus dan Grafana terpasang.
- **Next module:** M5.

### 3.5 M5 — AI in Data Pipeline & Workflow

- **LAB:** [17_Praktikum/M5_AI_Pipeline_Workflow/LAB.md](../17_Praktikum/M5_AI_Pipeline_Workflow/LAB.md) · **Materi trainer:** `18_M5_Presentation/`
- **Learning objective:** (1) menjelaskan posisi Detect (sebelum gate), Enrich (setelah gate), Diagnose (saat gagal) beserta alasannya; (2) membedakan training vs inference dan menemukan artefak model serta jejaknya di registry; (3) menelusuri alur insiden AI dari kegagalan sampai rerun aman; (4) memperlakukan output LLM sebagai teks tidak terpercaya; (5) membedakan DAG, pipeline, task, service; menjelaskan retry, `NO_RETRY`, dan kapan watermark di-commit.
- **Business context:** tim klaim ingin tahu klaim mana yang perlu diperiksa lebih dulu; tim data ingin insiden pipeline cepat dianalisis. AI boleh membantu, keputusan tetap manusia.
- **Technical concept:** risk model LR vs RF (split `2026-01-01`, threshold LOW < 0.15 ≤ MEDIUM < 0.30 ≤ HIGH, advisory); registry `CANDIDATE` → `ACTIVE` → `RETIRED`; `NO_ACTIVE_MODEL`; `LLM_MODE` `OFFLINE_MOCK` (default) / `REAL_API`; sanitasi evidence, deteksi prompt injection, validasi `DiagnosisModel`; human review; DAG 04 dengan `gate_branch` dan `trigger_rule` `one_failed`.
- **Source code dipelajari:** [msig_de/risk.py](../msig_de/risk.py), [msig_de/llm.py](../msig_de/llm.py) (`diagnose`, `validate_output`, `DiagnosisModel`), [msig_de/incidents.py](../msig_de/incidents.py), [msig_de/model_registry.py](../msig_de/model_registry.py), [msig_de/pipeline.py](../msig_de/pipeline.py) (`NO_RETRY`, `gate_branch`), [dag_04_main_ai_pipeline.py](../09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py), [msig_common.py](../09_Airflow_Orchestration/dags/msig_common.py), [step13](../08_AI_Integration/step13_train_claim_risk_model.py), [step14](../08_AI_Integration/step14_enrich_claim_data.py), [step17](../08_AI_Integration/step17_analyze_incident.py), [step18](../08_AI_Integration/step18_validate_ai_output.py).

| Exercise | Aktivitas | Command utama | Required output |
|---|---|---|---|
| M5.1 Training model risiko klaim | RUN, OBSERVE | `python 08_AI_Integration/step13_train_claim_risk_model.py --activate` | `claim_risk_classifier` ACTIVE; artefak `08_AI_Integration/models/<model_name>/<version>/model.joblib` |
| M5.2 Pipeline dengan Detect + Enrich | RUN, OBSERVE | `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1`; `python 08_AI_Integration/step14_enrich_claim_data.py` | `warehouse.fact_claim.claim_risk_score` terisi |
| M5.3 Guardrail output LLM | EDIT, VALIDATE | edit `latihan/m5_validasi_llm.py`; `python 08_AI_Integration/step18_validate_ai_output.py` (pembanding) | Fungsi `validasi_diagnosis` yang tidak pernah raise |
| M5.4 Siklus insiden: blok → diagnosis → review → rerun aman | RUN, OBSERVE, REVIEW | `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject-source dq_failure`; `python 08_AI_Integration/step17_analyze_incident.py`; keputusan review `python -m msig_de.incidents review --review-id N --decision APPROVED --reviewer NAMA`; `python 17_Praktikum/jalankan_sql.py 17_Praktikum/M5_AI_Pipeline_Workflow/perbaiki_upstream.sql --tampil`; rerun `step05_incremental_load.py` | Run BLOCKED → insiden + diagnosis VALID + human review → run SUCCESS |
| M5.5 [Jalur Lengkap] DAG AI-enhanced buatan sendiri | EDIT, RUN, VALIDATE | edit `latihan/dags/m5_dag_latihan.py`; `bash 09_Airflow_Orchestration/airflow.sh cli dags test msig_lab_m5_ai_pipeline` | DAG `msig_lab_m5_ai_pipeline` (output resmi: AI-enhanced workflow) |

- **Automated checker (`cek_m5`):** `validasi_diagnosis` diuji dengan beberapa output LLM sintetis (JSON valid, JSON dibungkus teks, `human_review_required=false`, severity di luar domain, field wajib hilang, bukan JSON, saran SQL destruktif) — harus menerima/menolak sesuai kasus dan tidak boleh crash; tepat satu `claim_risk_classifier` ACTIVE; `warehouse.fact_claim` punya baris dengan `claim_risk_score` tidak NULL; `monitoring.incidents` tidak kosong; `governance.llm_interactions` terbaru berstatus `VALID`; `governance.human_review` tidak kosong; M5.5: bila `.venv-airflow` tidak ada → LEWATI; bila ada, DAG di-parse dengan Airflow lalu diperiksa: branch (`PASS`/`PASS_WITH_WARNINGS` lanjut, `FAIL`/None ke quarantine), rantai `batch_metrics → anomaly_inference → quality_gate → gate_branch`, `enrich` setelah gate dan `commit_watermark` setelah `reconciliation`, serta `incident_on_failure` dengan `trigger_rule one_failed` dari semua main task.
- **Streamlit:** C. Model Development & Training → Training, Registry & Activation; D → Klaim Ter-enrich AI; D → Kontrol Skenario Aman; F → Incident & Human Review; F → Anomali & Baseline.
- **Dokumentasi:** [MASTER Bab 8 Runtime AI](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#8-runtime-ai-detect-enrich-diagnose), [MASTER Bab 10 Airflow Orchestration](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#10-airflow-orchestration), [ai_runtime_use_cases.md](ai_runtime_use_cases.md), [airflow_orchestration.md](airflow_orchestration.md), [runbook_incidents.md](runbook_incidents.md), [WORKED_EXAMPLES.md](WORKED_EXAMPLES.md).
- **Prerequisite:** M3 selesai (model anomali ACTIVE: `python 17_Praktikum/cek.py M3`); M4 selesai; Jalur Lengkap: Airflow terpasang di `.venv-airflow`.
- **Next module:** M6.

### 3.6 M6 — AI Governance & Security

- **LAB:** [17_Praktikum/M6_Governance_Security/LAB.md](../17_Praktikum/M6_Governance_Security/LAB.md) · **Materi trainer:** `18_M6_Presentation/`
- **Learning objective:** (1) menjalankan governance checks dan membaca hasil allowed/denied; (2) merancang role least privilege (*deny by default*) dan mengujinya dengan `SET ROLE`; (3) membedakan masking, redaction, pseudonymization dan mengimplementasikan dua yang pertama; (4) menjelaskan prompt injection dan kontrolnya; (5) menyusun governance checklist yang jujur, termasuk yang belum siap produksi.
- **Business context:** auditor dan regulator butuh bukti yang bisa diulang bahwa analis tidak bisa membaca NIK dan LLM tidak menerima email nasabah.
- **Technical concept:** registry klasifikasi vs penegakan via GRANT; 7 role NOLOGIN + `msig_grafana_reader`; `role_session` = `SET LOCAL ROLE`; view `security_barrier`; HMAC pseudonym; redaksi log/evidence; retensi DRY-RUN; audit log.
- **Source code dipelajari:** [07_roles_and_grants.sql](../03_Database_Setup/sql/07_roles_and_grants.sql), [msig_de/security.py](../msig_de/security.py), [msig_de/db.py](../msig_de/db.py), [step19_execute_governance_checks.py](../10_AI_Governance_Security/step19_execute_governance_checks.py), [step19b_retention_and_backup.py](../10_AI_Governance_Security/step19b_retention_and_backup.py).

| Exercise | Aktivitas | Command utama | Required output |
|---|---|---|---|
| M6.1 Governance checks | RUN, OBSERVE | `python 10_AI_Governance_Security/step19_execute_governance_checks.py` | `10_AI_Governance_Security/outputs/governance_check_report.json` (36 cek) |
| M6.2 Retensi dan backup | RUN, OBSERVE | `python 10_AI_Governance_Security/step19b_retention_and_backup.py` (default DRY-RUN; **jangan** tambah `--apply` tanpa instruksi trainer) | Laporan dry-run + audit `RETENTION_DRY_RUN` |
| M6.3 Role auditor least privilege | EDIT, RUN, VALIDATE | edit `latihan/m6_role_auditor.sql`; `python 17_Praktikum/jalankan_sql.py 17_Praktikum/M6_Governance_Security/latihan/m6_role_auditor.sql` | Role `msig_lab_auditor` di database |
| M6.4 Masking dan redaction | EDIT, VALIDATE | edit `latihan/m6_privasi.py` | Fungsi `mask_email`, `mask_phone`, `redaksi_teks` |
| M6.5 Governance checklist | EDIT, VALIDATE | edit `latihan/m6_governance_checklist.md` | Checklist tanpa `TODO` (output resmi modul; referensi [governance_checklist.md](governance_checklist.md), `10_AI_Governance_Security/governance_checklist.yaml`) |

- **Automated checker (`cek_m6`):** `governance_check_report.json` ada dan `summary.failed` = 0; role `msig_lab_auditor` ada di `pg_roles`, lalu diuji nyata dengan `SET ROLE` (selalu ROLLBACK): **harus diizinkan** membaca `monitoring.pipeline_runs`, `monitoring.dq_results`, `warehouse.v_customer_masked`; **harus ditolak** membaca `source.customers`, `warehouse.dim_customer`, `governance.llm_interactions`, INSERT ke `monitoring.pipeline_runs`, DELETE dari `monitoring.dq_results`; fungsi di `m6_privasi.py` dibandingkan dengan output yang diharapkan untuk beberapa input (termasuk `None`); `m6_governance_checklist.md` tanpa `TODO`.
- **Streamlit:** G. Governance & Security → Governance & Audit; B → Database Explorer & ERD (contoh view masked sebagai `msig_analyst`).
- **Dokumentasi:** [MASTER Bab 13 Governance dan Security](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#13-governance-dan-security), [governance_and_security.md](governance_and_security.md), [governance_checklist.md](governance_checklist.md), [data_dictionary.md §9](data_dictionary.md#9-schema-governance).
- **Prerequisite:** M5 selesai (ada insiden dan diagnosis LLM); user DB di `.env` adalah pemilik DB/superuser (dibutuhkan `CREATE ROLE` di M6.3); opsional `pg_dump` di PATH untuk backup M6.2.
- **Next module:** M7.

### 3.7 M7 — End-to-End Workshop

- **LAB:** [17_Praktikum/M7_Workshop/LAB.md](../17_Praktikum/M7_Workshop/LAB.md) · **Materi trainer:** `18_M7_Presentation/`
- **Learning objective:** (1) membuat prediksi tertulis perilaku pipeline dan membandingkannya dengan hasil aktual; (2) menelusuri satu insiden lewat lima sudut pandang (quality gate, anomali batch, task orkestrasi, metrics/alert, diagnosis AI); (3) memutuskan rekomendasi AI yang diterima/ditolak beserta alasan; (4) memulihkan pipeline dan membuktikan rerun aman (status, gate, tanpa duplikat, rekonsiliasi, watermark, publikasi); (5) menambah satu modifikasi kelompok dan mendokumentasikan bukti untuk M8.
- **Business context:** unit klaim dan keuangan memakai laporan klaim harian; bila feed rusak, volume aneh, atau publish gagal di tengah jalan, laporan bisa salah tanpa disadari.
- **Technical concept:** skenario B (feed rusak → gate FAIL → BLOCKED), C1–C3 (volume spike / missing batch / duplicate surge → SUCCESS + anomaly/dedup), D1 (`fatal:warehouse_publish` → FAILED tanpa publikasi parsial), D2 (`transient:incremental_extract` → RETRY lalu SUCCESS); remediation di sumber; safe rerun.
- **Source code dipelajari:** [step20_run_end_to_end.py](../11_End_To_End_Workshop/step20_run_end_to_end.py), [msig_de/simulator.py](../msig_de/simulator.py), [msig_de/pipeline.py](../msig_de/pipeline.py), [perbaiki_upstream.sql](../17_Praktikum/M5_AI_Pipeline_Workflow/perbaiki_upstream.sql), [config.yaml](../00_Project_Configuration/config.yaml), [alert_rules.yml](../13_Infrastructure/prometheus/alert_rules.yml).

| Exercise | Aktivitas | Required output (di lembar kerja kelompok) |
|---|---|---|
| M7.1 Business scenario & prediksi | tulis | Prediksi tertulis sebelum menjalankan |
| M7.2 Environment check | RUN read-only | Hasil `cek_lingkungan.py` dan `cek.py M1` |
| M7.3 Healthy baseline | RUN (write) | Run ID baseline SUCCESS |
| M7.4 Failure scenario | RUN (write) | Run ID skenario (mis. `--simulate 1 --inject-source dq_failure`, `--inject fatal:warehouse_publish`) |
| M7.5 Investigasi data quality | OBSERVE | Rule yang gagal, jumlah quarantine |
| M7.6 Investigasi anomali | OBSERVE | Detector, skor, threshold |
| M7.7 Investigasi orkestrasi | OBSERVE | Task gagal/attempt (Airflow Graph view bila Jalur Lengkap) |
| M7.8 Observability | OBSERVE | Metrik/alert di Prometheus/Grafana |
| M7.9 Diagnosis insiden oleh AI | OBSERVE | Isi diagnosis LLM tervalidasi |
| M7.10 Human review | keputusan (write opsional) | Keputusan APPROVED/REJECTED + alasan |
| M7.11 Remediation | RUN (write) | Perbaikan di sumber (mis. `perbaiki_upstream.sql`) |
| M7.12 Safe rerun | RUN (write) + VALIDATE | Run SUCCESS, rekonsiliasi PASS, watermark maju, tanpa duplikat |
| M7.13 Prototipe kelompok | EDIT/RUN | Satu modifikasi milik kelompok |
| M7.14 Dokumentasi bukti | EDIT + `python 11_End_To_End_Workshop/step20_run_end_to_end.py --scenarios B` (atau skenario lain) | `15_Execution_Evidence/11_scenarios/scenario_<X>.json`; lembar kerja tanpa `TODO` |

- **Automated checker (`cek_m7`):** minimal satu file `15_Execution_Evidence/11_scenarios/scenario_*.json`; untuk **setiap** file, semua item `checks` harus `passed`; `latihan/m7_lembar_kerja_kelompok.md` tanpa `TODO`. Checker **tidak** menilai isi kualitatif lembar kerja (prediksi, keputusan review) — itu dinilai trainer.
- **Streamlit:** D → Kontrol Skenario Aman (`12_scenarios.py`); D → Pipeline & Rekonsiliasi; F → Profiling & Data Quality; F → Anomali & Baseline; F → Incident & Human Review; H. Execution History & Evidence → Run ID Traceability.
- **Dokumentasi:** [MASTER Bab 12 Incident, Human Review dan Safe Rerun](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#12-incident-human-review-dan-safe-rerun), [MASTER Bab 14 Complete Execution Runbook](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#14-complete-execution-runbook), [WORKED_EXAMPLES.md](WORKED_EXAMPLES.md), [runbook_incidents.md](runbook_incidents.md), [11_End_To_End_Workshop/README.md](../11_End_To_End_Workshop/README.md).
- **Prerequisite:** database melalui M1 (schema, load v1 medium, full load) dan model aktif dari M3/M5; `LLM_MODE` (default `OFFLINE_MOCK`); untuk skenario G/V3 dataset v2/v3 dan DB benchmark; Jalur Lengkap: `bash 13_Infrastructure/native/observability.sh status`, `bash 09_Airflow_Orchestration/airflow.sh status`.
- **Next module:** M8.

### 3.8 M8 — Presentation & Discussion

- **LAB:** [17_Praktikum/M8_Presentasi/LAB.md](../17_Praktikum/M8_Presentasi/LAB.md) · **Materi trainer:** [18_M8_Presentation/](../18_M8_Presentation/)
- **Learning objective:** (1) menyusun cerita teknis dari masalah bisnis sampai rencana produksi; (2) menunjukkan bukti untuk setiap klaim, termasuk prediksi vs hasil aktual M7; (3) memisahkan kemampuan yang sudah diimplementasikan dari perbaikan masa depan; (4) menjelaskan peran dan batasan AI, termasuk contoh AI keliru; (5) menjawab pertanyaan teknis dan menerima feedback.
- **Business context:** manajemen butuh jawaban "apakah laporan klaim bisa dipercaya, apa yang terjadi saat ada masalah, apa yang kurang untuk produksi", bukan daftar tools.
- **Technical concept:** evidence-based claims (angka, path file, screenshot, output command); production readiness gap analysis.
- **Source/material:** [M8_Participant_Final_Presentation_Template.pptx](../18_M8_Presentation/M8_Participant_Final_Presentation_Template.pptx), [M8_Technical_Assessment_Rubric.md](../18_M8_Presentation/M8_Technical_Assessment_Rubric.md), [M8_Production_Readiness_Gap_Analysis.md](../18_M8_Presentation/M8_Production_Readiness_Gap_Analysis.md), [M8_Project_Feedback_Template.md](../18_M8_Presentation/M8_Project_Feedback_Template.md); input dari `M7_Workshop/latihan/m7_lembar_kerja_kelompok.md`, `M1_Fundamentals/latihan/m1_arsitektur.md`, `M6_Governance_Security/latihan/m6_governance_checklist.md`.

| Exercise | Aktivitas | Required output |
|---|---|---|
| M8.1 Kumpulkan bukti | READ, RUN read-only (`python 17_Praktikum/cek.py semua`) | Daftar bukti per klaim |
| M8.2 Isi kerangka 17 bagian | EDIT | `latihan/m8_kerangka_presentasi.md` terisi |
| M8.3 Implemented vs future improvements | EDIT (bagian M8.2) | Pemisahan jujur implemented vs future |
| M8.4 Presentasi & diskusi | presentasi | 7–10 menit + 3–5 menit tanya jawab per kelompok |
| M8.5 Penilaian & feedback | rubrik | Skor rubrik + feedback |

- **Automated checker (`cek_m8`):** hanya memeriksa `latihan/m8_kerangka_presentasi.md` tanpa `TODO`. Semua exercise M8 tidak menulis database. Kualitas presentasi dinilai trainer dengan rubrik.
- **Streamlit:** H → Run ID Traceability (bukti per Run ID); A. System Overview → Overview & Arsitektur; E → Modul M1–M8 + cek.py (status semua modul).
- **Dokumentasi:** [known_limitations.md](known_limitations.md), [technical_validation_report.md](technical_validation_report.md), [governance_checklist.md](governance_checklist.md), evidence `15_Execution_Evidence/`.
- **Prerequisite:** `python 17_Praktikum/cek.py M7` lulus; lembar kerja M7 terisi angka kelompok sendiri; trainer sudah mengumumkan rubrik dan durasi.
- **Next module:** tidak ada (penutup). Kembali ke [17_Praktikum/README.md](../17_Praktikum/README.md).

## 4. Automated checker: apa yang benar-benar diperiksa

**Cara menjalankan** (repo root, `.venv`; read-only — semua query berjalan dalam transaksi READ ONLY/ROLLBACK):

```bash
python 17_Praktikum/cek.py M1                 # satu modul (folder latihan/)
python 17_Praktikum/cek.py semua              # M1..M8
python 17_Praktikum/cek.py M2 --json out.json # + hasil terstruktur (dipakai Streamlit)
```

Output per cek: `✅` LULUS, `❌` GAGAL (dengan baris `↳ petunjuk:`), `⏭️` LEWATI; diakhiri `Ringkasan <modul>: X lulus, Y gagal, Z dilewati`. `cek.py` membawa **perhitungan referensi independennya sendiri** (bukan membaca `kunci/`), sehingga bisa dipakai di paket peserta.

Ada dua jenis cek:

| Jenis | Contoh | Lulus bila |
|---|---|---|
| **Cek state sistem** | M1 "Full load SUCCESS", M3 "Model anomali ACTIVE", M5 "Diagnose: diagnosis LLM tervalidasi", M7 skenario | Command LAB sudah dijalankan dan database/evidence berada di state yang benar |
| **Cek hasil latihan** | M1.4, M2.2–M2.4, M3.3–M3.4, M4.2–M4.3, M5.3, M5.5, M6.3–M6.4, lembar kerja `.md` | File di `latihan/` sudah diedit dengan benar |

**Snapshot verifikasi 2026-12-13** (`python 17_Praktikum/cek.py semua` pada folder `latihan/` yang masih template, database lokal setelah full load + skenario):

| Modul | Lulus | Gagal | Lewati | Interpretasi |
|---|---|---|---|---|
| M1 | 7 | 4 | 0 | Semua cek state sistem lulus; M1.4 dan `m1_arsitektur.md` masih template |
| M2 | 3 | 5 | 0 | Metadata aman lulus; SQL latihan masih template |
| M3 | 6 | 4 | 0 | Profiling, checklist, model ACTIVE, inference lulus; rule/detektor latihan belum diisi |
| M4 | 4 | 8 | 1 | Exporter, Prometheus (2/2 UP), Grafana aktif; query/alert latihan belum diisi; rule praktikum belum dimuat (LEWATI) |
| M5 | 7 | 10 | 0 | Model risiko ACTIVE, 18.061 klaim berskor, 21 insiden, LLM VALID, 50 human review, DAG ter-import; guardrail & TODO DAG belum diisi |
| M6 | 4 | 5 | 0 | Governance checks 36/36; role auditor/privasi/checklist belum dikerjakan |
| M7 | 9 | 1 | 0 | 8 skenario (A–G, V3) semua ekspektasi terpenuhi; lembar kerja belum diisi |
| M8 | 0 | 1 | 0 | Kerangka presentasi belum diisi |

Hasil ini **expected** untuk repo yang belum dikerjakan peserta: cek state sistem membuktikan implementasi berjalan; cek latihan GAGAL karena file `latihan/` sengaja berisi template/TODO. Trainer dapat memverifikasi kunci dengan `python 17_Praktikum/cek.py <M> --kunci` (lihat bagian 6).

## 5. Proses: menjalankan dan memvalidasi satu modul praktikum (A–L)

### A. Business Context
Peserta harus bisa membuktikan sendiri bahwa hasil latihannya benar sebelum lanjut, tanpa bergantung pada trainer, karena modul berikutnya memakai output modul sebelumnya (mis. M5 butuh model anomali ACTIVE dari M3).

### B. Technical Objective
Menyelesaikan semua exercise satu modul dan memperoleh `cek.py <M>` tanpa GAGAL pada cek yang berlaku di jalur peserta (Jalur Inti: cek Jalur Lengkap boleh LEWATI).

### C. Position in End-to-End Flow
Lifecycle F (Workshop Execution). Sebelumnya: modul prerequisite (bagian 3). Sesudahnya: modul berikutnya. Dijalankan sekali per modul per peserta; `cek.py` boleh dijalankan berulang kapan saja (read-only).

### D. Relevant Files

| File Path | Function/Class | Purpose | Called By |
|---|---|---|---|
| `17_Praktikum/<modul>/LAB.md` | — | Instruksi exercise | Peserta |
| `17_Praktikum/<modul>/latihan/*` | — | File yang diedit | Peserta, `cek.py` |
| `17_Praktikum/cek.py` | `cek_m1` … `cek_m8`, `CEK`, `jalankan_readonly`, `coba_sebagai` | Automated checker | Peserta, Streamlit E (`--json`) |
| `17_Praktikum/_labkit.py` | `Laporan`, `muat_modul`, `baca_sql`, `masih_todo` | Utilitas checker (laporan, import latihan, deteksi TODO) | `cek.py` |
| `17_Praktikum/jalankan_sql.py` | — | Menjalankan satu file `.sql` latihan | Peserta (M2, M4, M5, M6) |

### E. Prerequisites
`.venv` aktif; PostgreSQL berjalan; `python 17_Praktikum/00_Persiapan/cek_lingkungan.py` diakhiri "Laptop siap untuk Jalur Inti"; `cek.py` modul prerequisite tanpa GAGAL pada cek state sistem.

### F. Input
File di `latihan/` (Python, SQL, YAML, Markdown) dan state database (`monitoring.*`, `governance.*`, `warehouse.*`) serta evidence (`15_Execution_Evidence/…`, `06_Data_Quality_Anomaly_Detection/outputs/…`, `10_AI_Governance_Security/outputs/…`).

### G. Processing Logic
`cek.py` memilih fungsi dari dict `CEK` sesuai argumen; tiap fungsi membuat `Laporan`, menjalankan query read-only (`jalankan_readonly` memakai `BEGIN ... READ ONLY` + `SET LOCAL ROLE` lalu ROLLBACK), mengimpor file latihan (`muat_modul`), membandingkan dengan referensi independen, dan mencatat LULUS/GAGAL/LEWATI. Uji hak akses M6.3 memakai `coba_sebagai` (`SET ROLE`, selalu ROLLBACK). Exit code diringkas oleh `Laporan.ringkas()`.

### H. Execution Instructions
1. Buka terminal, `cd` ke repo root, aktifkan `.venv`.
2. Jalankan cek prerequisite: `python 17_Praktikum/cek.py <modul sebelumnya>`.
3. Buka `17_Praktikum/<modul>/LAB.md`, kerjakan exercise berurutan sesuai tabel "Urutan Latihan".
4. Setelah setiap exercise EDIT/VALIDATE: `python 17_Praktikum/cek.py <M>`.
5. Baca baris `❌` dan `↳ petunjuk`, perbaiki file latihan, ulangi langkah 4.
6. Selesai bila tidak ada `❌` pada cek yang berlaku.

### I. Output
Ringkasan per modul di terminal; opsional JSON (`--json FILE`). Streamlit menyimpan hasil `--json` di `13_Infrastructure/runtime/app/cek/` (lihat [STREAMLIT_END_TO_END_TRACEABILITY.md](STREAMLIT_END_TO_END_TRACEABILITY.md)).

### J. Validation
`Ringkasan <modul>: X lulus, 0 gagal, Z dilewati`. LEWATI hanya dapat diterima untuk cek Jalur Lengkap/opsional (promtool, Prometheus, Grafana, Airflow) atau M1.4 bila data tidak punya ties.

### K. Troubleshooting

| Gejala | Root cause | Diagnosis | Perbaikan |
|---|---|---|---|
| `Koneksi database & schema source` error di M1 | DB belum dibuat / `.env` salah | `python 17_Praktikum/00_Persiapan/cek_lingkungan.py` | Selesaikan Persiapan, lalu M1.1 |
| `permission denied` di M2 | SQL memakai table/kolom yang tidak di-GRANT ke `msig_analyst` | Baca pesan error checker | Pakai schema `warehouse` dan view masked |
| Cek sistem GAGAL padahal command sudah dijalankan | Command dijalankan di DB lain atau gagal | `python -c "from msig_de.db import read_sql; print(read_sql('SELECT run_id, run_type, status FROM monitoring.pipeline_runs ORDER BY started_at DESC LIMIT 5'))"` | Ulangi command LAB dari repo root |
| M5.5 / Prometheus LEWATI | Jalur Lengkap tidak terpasang | — | Boleh untuk Jalur Inti |

### L. Next Step
Lanjut ke modul berikutnya (kolom "Next module" di bagian 3); output modul ini menjadi prerequisite modul berikutnya.

## 6. TRAINER ONLY — rujukan materi trainer

> **TRAINER ONLY.** Bagian ini hanya menunjuk lokasi; dokumen ini ikut paket peserta sehingga tidak memuat jawaban.

- Kunci jawaban per modul: `17_Praktikum/<modul>/kunci/` (tidak ada di paket peserta). Verifikasi kunci: `python 17_Praktikum/cek.py <M> --kunci`.
- Catatan fasilitasi, jebakan umum, dan urutan demo: [17_Praktikum/CATATAN_TRAINER.md](../17_Praktikum/CATATAN_TRAINER.md) (tidak ada di paket peserta).
- Deck, storyboard, Q&A, dan teaching guide per modul: `18_M1_Presentation/` … `18_M8_Presentation/`.
- Paket distribusi: `python 17_Praktikum/buat_paket_peserta.py` (peserta) dan `python 17_Praktikum/buat_paket_peserta.py --dengan-kunci` (trainer).

## 7. Discrepancy dan known gaps

| # | Temuan | Dampak | Status |
|---|---|---|---|
| 1 | Petunjuk di `cek.py` untuk cek "Diagnose: insiden dibuat" menulis `step05 --inject dq_failure`, padahal LAB M5.4 dan argparse `step05_incremental_load.py` memakai `--inject-source dq_failure` (`--inject` hanya untuk `transient:TASK`/`fatal:TASK`) | Peserta yang mengikuti petunjuk checker akan mendapat error argumen | Didokumentasikan; kode tidak diubah — ikuti LAB |
| 2 | `cek_m2` M2.2 hanya membandingkan grand total `claim_count`/`total_claimed` + kolom wajib, bukan nilai per `product_line` | SQL yang salah grain tetapi total sama bisa LULUS; validasi per grup tersedia di Streamlit E → M2 AI-SQL Validation (mode enhanced) | Known limitation |
| 3 | LAB M4 tidak punya exercise M4.1; urutan pengerjaan M4.2 → M4.3 → M4.5 → M4.6 → M4.4 | Penomoran tidak berurutan dapat membingungkan | Didokumentasikan |
| 4 | `cek_m7` dan `cek_m8` hanya memeriksa evidence JSON dan ketiadaan `TODO`; tidak menilai isi | Kualitas analisis/presentasi harus dinilai trainer (rubrik M8) | By design |
| 5 | Versi dokumen sebelumnya hanya berupa satu tabel ringkas (tanpa exercise, checker, Streamlit, prerequisite, alasan urutan) dan menyebut evidence M4 "jika step15 sudah dijalankan" tanpa cara verifikasi | Tidak memenuhi spec §7.16 | Diperbaiki |
| 6 | `cek.py` (ikut paket peserta) mencetak petunjuk yang cukup spesifik saat GAGAL | Petunjuk mengarah ke pendekatan solusi; ini desain praktikum, bukan kebocoran `kunci/` | Didokumentasikan untuk keputusan trainer |
