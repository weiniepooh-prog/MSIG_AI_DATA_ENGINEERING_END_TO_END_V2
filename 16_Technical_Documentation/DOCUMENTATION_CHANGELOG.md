# Documentation Changelog — 16_Technical_Documentation

Catatan perubahan penting dokumentasi teknis. Detail per dokumen ada di
[DOCUMENTATION_AUDIT_REPORT.md](DOCUMENTATION_AUDIT_REPORT.md).

- **Audience:** maintainer dokumentasi, trainer.
- **Prerequisites:** —
- **Last verified:** 2026-12-13.

## 2026-12-13 — Audit & penulisan ulang menyeluruh

### Baru
- `EXECUTION_LIFECYCLES.md`: enam lifecycle A–F (System Development, Initial Environment Setup, Model Development and
  Training, Operational Pipeline, Persistent Services, Workshop Execution). Isinya trigger, perintah sebenarnya dari
  `make -n`, jadwal DAG dari kode, dan peringatan destruktif (`make db`, `make load` TRUNCATE, `make train --activate`).
- `WORKED_EXAMPLES.md`: lima contoh end-to-end dari data nyata (read-only), yaitu klaim sukses 18127, run BLOCKED
  `inc_20261211T072342_b14c06` beserta recovery, batch anomaly 2026-07-27, AI-generated SQL (ILLUSTRATIVE, tanpa isi
  `kunci/`), dan diagnosis LLM (interaction 18).
- `DOCUMENTATION_AUDIT_REPORT.md`, `DOCUMENTATION_TRACEABILITY_MATRIX.md` (161 baris), dan `DOCUMENTATION_CHANGELOG.md`.

### Ditulis ulang total (struktur A–L, header Audience/Prerequisites/Last verified, penjelasan setelah setiap snippet)
| Dokumen | Baris sebelum → sesudah | Perubahan utama |
|---|---|---|
| README.md | 37 → 82 | Jalur baca per peran, peta per modul M1–M8, konvensi status |
| environment_setup.md | 65 → 836 | Proses E1–E8; instruksi macOS/Linux/WSL2/Windows/Docker dipisah; tabel service & connectivity |
| step_by_step_execution.md | 112 → 1110 | Setiap target Makefile dijelaskan (dari `make -n`); setiap step memakai field §7.15; peringatan destruktif |
| script_catalog.md | 94 → 287 | Semua script diklasifikasi; opsi argparse dari kode; daftar script yang `--help`-nya tidak aman |
| configuration_reference.md | 55 → 620 | Setiap key `config.yaml` + env var, kolom "Used By" dari AST scan; pasangan yang sering tertukar; parameter yang tidak dibaca kode |
| library_reference.md | 31 → 431 | 24 library yang benar-benar di-import, dengan file::function nyata |
| business_definitions.md | 20 → 416 | Rumus dari kode; label [INDUSTRI]/[SINTETIS]/[TEKNIS]; contoh perhitungan dari baris DB nyata |
| data_dictionary.md | 243 → 1502 | 71 objek dari live `information_schema`, 88 constraint, writer/reader, 3 diagram Mermaid, source-to-target |
| curriculum_mapping.md | 14 → 369 | M1–M8 lengkap; isi pemeriksaan `cek_mX`; alasan urutan modul |
| data_quality_and_anomaly.md | 115 → 1014 | Katalog 33 rule + 22 ekspektasi GX; eskalasi (> 5 % **dan** ≥ 5 baris); Isolation Forest |
| ai_runtime_use_cases.md | 81 → 387 | 4 use case (AI-assisted SQL ditambahkan); 6 lapis validasi SQL; batasan `cek_m2` |
| airflow_orchestration.md | 54 → 754 | Tabel task per DAG (5 DAG), diagram Mermaid, retry/failure path, log |
| reliability_and_observability.md | 97 → 668 | 31 metric family, 10 alert + 4 recording rule, perbedaan interval |
| governance_and_security.md | 63 → 807 | Matriks role dari katalog DB; policy vs control vs limitation; register L1–L14 |
| governance_checklist.md | 17 → 322 | 24 kontrol dengan perintah verifikasi read-only yang benar-benar dijalankan |
| runbook_incidents.md | 18 → 505 | Skenario S1–S7, SQL diagnosis Q1–Q10, recovery aman, closure via CLI review |
| troubleshooting.md | 35 → 1096 | 26 gejala dengan diagnosis read-only, expected output nyata, solusi aman |
| known_limitations.md | 24 → 245 | Label implementasi / demonstrasi / simulasi / proposed / rekomendasi produksi |
| technical_validation_report.md | 66 → 260 | TV-01..24 (dijalankan sesi ini), EV-01..31 (evidence bertanggal), NT-01..18 (NOT TESTED/BLOCKED) |

### Di-patch
- `MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md`
  - §10.8: task NO_RETRY kini `retries=0` di Airflow (`NO_RETRY_TASKS`); evidence 2026-12-02 ditandai historis.
  - REVIEW-01: CLI `python -m msig_de.incidents review` memang ada; `apply_review_decision` mengubah status incident
    (RESOLVED/OPEN) dan menulis `audit_log`.
  - Opsi *waiver* batch karantina dihapus (tidak ada jalur kode).
- `STREAMLIT_END_TO_END_TRACEABILITY.md`: nama section D diselaraskan dengan `app.py`.

### Koreksi faktual penting (dokumen lama vs kode)
- Split risk model dibaca dari `config.yaml` (`risk_model.train_test_split_date`), tidak di-hardcode.
- Rumus reconciliation: `source_count` tidak dibandingkan; cek amount hanya untuk `premium_payments` dan `claims`.
- `customer_pseudo_id` = `PER_` + 16 hex (fallback `customer_code`), bukan HMAC `national_id` mentah.
- Rule DQ dideklarasikan ERROR dan menjadi CRITICAL hanya lewat eskalasi.
- `quarantined_records` di gate menghitung pasangan record×rule.
- Retensi/backup sudah terimplementasi dan terverifikasi (sebelumnya ditulis NOT_IMPLEMENTED); yang belum ada adalah penjadwalan.
- Angka usang diperbarui: unit test 57 → 95 passed (185 test total), Streamlit 12 → 22 halaman, role 7 → 8,
  staging 25 → 28 tabel (3 `stream_*`).
- Docker: CLI terpasang tetapi daemon tidak berjalan → tetap BLOCKED.

### Di luar folder ini (terkait dokumentasi)
- `12_Application/learning/viz.py`, `catalog.py`: nama env yang ditampilkan dikoreksi menjadi `DATASET_VERSION` /
  `DATASET_SIZE`. Ini bug tampilan dari kode Streamlit baru dan diperbaiki secara terbuka.
- `12_Application/README.md`: dijelaskan bahwa nomor halaman = nomor file, bukan urutan sidebar.
- `15_Execution_Evidence/README.md`: angka 107 test diberi konteks snapshot plus angka suite saat ini.
