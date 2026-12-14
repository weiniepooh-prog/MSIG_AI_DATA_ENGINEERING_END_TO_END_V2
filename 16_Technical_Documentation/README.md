# 16_Technical_Documentation — Indeks & Jalur Baca

Folder ini berisi dokumentasi teknis training **AI for Data Engineering** (MSIG Life × MAXY Academy), ditulis dalam
Bahasa Indonesia dengan istilah teknis tetap English. Semua data dan skenario di project ini **sintetis**, bukan
data atau arsitektur produksi MSIG.

- **Audience:** trainer, peserta, engineer yang menerima handover, tim operasional/support.
- **Prerequisites:** tidak ada; mulai dari bagian "Jalur baca" sesuai peran Anda.
- **Last verified:** 2026-12-13.

> **Sumber kebenaran.** Bila dokumen berbeda dengan kode, yang benar adalah kode
> (`msig_de/`, `0x_*/step*.py`, `00_Project_Configuration/config.yaml`, DAG, SQL). Selisih yang ditemukan saat audit
> dicatat di [DOCUMENTATION_AUDIT_REPORT.md](DOCUMENTATION_AUDIT_REPORT.md).

## Jalur baca

| Peran | Urutan baca |
|---|---|
| **Trainer** (menyiapkan kelas) | [EXECUTION_LIFECYCLES.md](EXECUTION_LIFECYCLES.md) → [environment_setup.md](environment_setup.md) → [step_by_step_execution.md](step_by_step_execution.md) → [curriculum_mapping.md](curriculum_mapping.md) → [WORKED_EXAMPLES.md](WORKED_EXAMPLES.md) → [runbook_incidents.md](runbook_incidents.md) → [troubleshooting.md](troubleshooting.md) |
| **Peserta** (mengikuti praktikum) | [EXECUTION_LIFECYCLES.md](EXECUTION_LIFECYCLES.md) (bagian F) → [curriculum_mapping.md](curriculum_mapping.md) → [business_definitions.md](business_definitions.md) → [data_dictionary.md](data_dictionary.md) → dokumen topik sesuai modul (tabel di bawah) → [WORKED_EXAMPLES.md](WORKED_EXAMPLES.md) |
| **Developer handover** | [MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) → [script_catalog.md](script_catalog.md) → [configuration_reference.md](configuration_reference.md) → [library_reference.md](library_reference.md) → [data_dictionary.md](data_dictionary.md) → [DOCUMENTATION_TRACEABILITY_MATRIX.md](DOCUMENTATION_TRACEABILITY_MATRIX.md) → [known_limitations.md](known_limitations.md) |
| **Operasional / support** | [EXECUTION_LIFECYCLES.md](EXECUTION_LIFECYCLES.md) (bagian D, E) → [reliability_and_observability.md](reliability_and_observability.md) → [airflow_orchestration.md](airflow_orchestration.md) → [runbook_incidents.md](runbook_incidents.md) → [troubleshooting.md](troubleshooting.md) → [governance_checklist.md](governance_checklist.md) |

## Dokumen per modul praktikum

| Modul | Dokumen utama | Praktikum |
|---|---|---|
| M1 Data Engineering Fundamentals | [step_by_step_execution.md](step_by_step_execution.md), [data_dictionary.md](data_dictionary.md), [Bab 4 walkthrough](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#4-data-ingestion-dan-etl) | `17_Praktikum/M1_*/LAB.md` |
| M2 AI-Assisted SQL | [ai_runtime_use_cases.md](ai_runtime_use_cases.md), [WORKED_EXAMPLES.md](WORKED_EXAMPLES.md) (contoh D), [governance_and_security.md](governance_and_security.md) | `17_Praktikum/M2_*/LAB.md` |
| M3 Data Quality & Anomaly | [data_quality_and_anomaly.md](data_quality_and_anomaly.md), [WORKED_EXAMPLES.md](WORKED_EXAMPLES.md) (contoh B, C) | `17_Praktikum/M3_*/LAB.md` |
| M4 Pipeline Reliability | [reliability_and_observability.md](reliability_and_observability.md), [runbook_incidents.md](runbook_incidents.md) | `17_Praktikum/M4_*/LAB.md` |
| M5 AI in Pipeline & Workflow | [ai_runtime_use_cases.md](ai_runtime_use_cases.md), [airflow_orchestration.md](airflow_orchestration.md), [WORKED_EXAMPLES.md](WORKED_EXAMPLES.md) (contoh E) | `17_Praktikum/M5_*/LAB.md` |
| M6 Governance & Security | [governance_and_security.md](governance_and_security.md), [governance_checklist.md](governance_checklist.md) | `17_Praktikum/M6_*/LAB.md` |
| M7 End-to-End Workshop | [step_by_step_execution.md](step_by_step_execution.md), [WORKED_EXAMPLES.md](WORKED_EXAMPLES.md), [runbook_incidents.md](runbook_incidents.md) | `17_Praktikum/M7_*/LAB.md` |
| M8 Presentation & Discussion | [known_limitations.md](known_limitations.md), [technical_validation_report.md](technical_validation_report.md) | `17_Praktikum/M8_*/LAB.md` |

## Seluruh dokumen

| Dokumen | Isi |
|---|---|
| [EXECUTION_LIFECYCLES.md](EXECUTION_LIFECYCLES.md) | Enam lifecycle A–F: development, setup, training, pipeline, service, workshop |
| [MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) | Walkthrough lengkap 21 bab, dari foundation sampai verification status |
| [environment_setup.md](environment_setup.md) | Prasyarat, venv, `.env`, PostgreSQL, Airflow, observability, Streamlit per OS |
| [step_by_step_execution.md](step_by_step_execution.md) | Runbook dari environment kosong sampai workshop, dengan expected output |
| [script_catalog.md](script_catalog.md) | Inventaris semua script, module, entry point, dan checker |
| [configuration_reference.md](configuration_reference.md) | Setiap parameter `config.yaml` dan environment variable, termasuk pemakainya di kode |
| [library_reference.md](library_reference.md) | Library yang benar-benar di-import, alasan, dan contoh pemakaian |
| [business_definitions.md](business_definitions.md) | Istilah bisnis, metrik, dan feature turunan beserta rumusnya |
| [data_dictionary.md](data_dictionary.md) | Semua tabel per schema, kolom, klasifikasi, writer/reader, ERD |
| [data_quality_and_anomaly.md](data_quality_and_anomaly.md) | Profiling, schema validation, GX, rule catalog, quality gate, Isolation Forest |
| [ai_runtime_use_cases.md](ai_runtime_use_cases.md) | AI-assisted SQL, batch anomaly, claim risk, LLM incident diagnosis |
| [airflow_orchestration.md](airflow_orchestration.md) | Konsep Airflow dan lima DAG project |
| [reliability_and_observability.md](reliability_and_observability.md) | Logging, retry, SLA, watermark, reconciliation, metric, alert |
| [governance_and_security.md](governance_and_security.md) | Klasifikasi data, role, masking, LLM guardrail, audit trail |
| [governance_checklist.md](governance_checklist.md) | Kontrol, perintah verifikasi read-only, expected result |
| [runbook_incidents.md](runbook_incidents.md) | Penanganan per skenario insiden dan alert |
| [troubleshooting.md](troubleshooting.md) | Masalah berdasarkan gejala, diagnosis, dan solusi aman |
| [known_limitations.md](known_limitations.md) | Keterbatasan: implementasi vs simulasi vs rekomendasi produksi |
| [technical_validation_report.md](technical_validation_report.md) | Hasil validasi dengan status dan evidence |
| [WORKED_EXAMPLES.md](WORKED_EXAMPLES.md) | Lima contoh end-to-end dari data nyata (klaim sukses, DQ fail, anomaly, AI SQL, LLM) |
| [curriculum_mapping.md](curriculum_mapping.md) | M1–M8: tujuan, kode, latihan, checker, halaman Streamlit |
| [STREAMLIT_END_TO_END_TRACEABILITY.md](STREAMLIT_END_TO_END_TRACEABILITY.md) | Halaman Streamlit ↔ kode ↔ dokumen, kontrol akses, gap |
| [DOCUMENTATION_AUDIT_REPORT.md](DOCUMENTATION_AUDIT_REPORT.md) | Hasil audit dokumentasi per dokumen |
| [DOCUMENTATION_TRACEABILITY_MATRIX.md](DOCUMENTATION_TRACEABILITY_MATRIX.md) | Proses ↔ dokumen ↔ source ↔ tabel ↔ Streamlit ↔ lab |
| [DOCUMENTATION_CHANGELOG.md](DOCUMENTATION_CHANGELOG.md) | Perubahan dokumentasi |
| [PRESENTATION_AUDIT_REPORT.md](PRESENTATION_AUDIT_REPORT.md) | Hasil audit & enhancement deck M1–M8 (EN + `_ID`) |
| [PRESENTATION_TRACEABILITY_MATRIX.md](PRESENTATION_TRACEABILITY_MATRIX.md) | Slide ↔ source ↔ dokumen ↔ lab ↔ Streamlit ↔ evidence |
| [PRESENTATION_CHANGELOG.md](PRESENTATION_CHANGELOG.md) | Perubahan materi presentasi |

Dokumen terkait di luar folder ini: `01_Architecture/` (diagram arsitektur), `12_Application/README.md` (Streamlit),
`13_Infrastructure/docker/README.md` (mode Docker), `04_Data_Engineering_Fundamentals/streaming/README.md`
(streaming/CDC), dan `18_M*_Presentation/` (materi presentasi M1–M8).

## Konvensi status

| Status | Arti |
|---|---|
| EXECUTION VERIFIED | Dijalankan pada sesi verifikasi dan hasilnya diamati |
| STATIC VERIFIED | Dicocokkan dengan kode/konfigurasi, tetapi tidak dijalankan |
| FAILED | Dijalankan dan gagal |
| NOT TESTED | Belum diuji |
| BLOCKED | Tidak bisa diuji di environment ini (mis. Docker daemon tidak berjalan) |

Label konten: **TRAINER ONLY** = panduan khusus trainer (hanya menunjuk ke `kunci/` atau `CATATAN_TRAINER.md`, tidak
memuat jawaban); **ILLUSTRATIVE EXAMPLE** = data contoh, bukan hasil eksekusi nyata.
