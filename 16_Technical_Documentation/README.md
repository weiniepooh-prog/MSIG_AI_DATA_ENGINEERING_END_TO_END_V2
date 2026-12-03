# 16_Technical_Documentation — Indeks

Dokumentasi teknis (Bahasa Indonesia, istilah teknis tetap English) untuk training **AI for Data Engineering** MSIG Life / MAXY Academy. Seluruh data & skenario **sintetis**.

| Mulai di sini | |
|---|---|
| [environment_setup.md](environment_setup.md) | prasyarat macOS/Linux/WSL, venv, `.env`, mode lightweight/full/Docker, workaround Airflow macOS |
| [step_by_step_execution.md](step_by_step_execution.md) | urutan perintah lengkap + expected output |
| [curriculum_mapping.md](curriculum_mapping.md) | M1–M8 → kode → output → evidence |

| Referensi | |
|---|---|
| [script_catalog.md](script_catalog.md) | semua step script & module `msig_de` |
| [library_reference.md](library_reference.md) | library & versi |
| [configuration_reference.md](configuration_reference.md) | `config.yaml` + env vars (mana yang secret) |
| [data_dictionary.md](data_dictionary.md) | kolom source (klasifikasi) + warehouse |
| [business_definitions.md](business_definitions.md) | definisi metrik bisnis |
| Arsitektur | `../01_Architecture/` (overview, ERD, star schema, security boundaries, deployment) |

| Topik | |
|---|---|
| [data_quality_and_anomaly.md](data_quality_and_anomaly.md) | M3: profiling vs rules vs ML, rule catalog, hasil anomaly |
| [ai_runtime_use_cases.md](ai_runtime_use_cases.md) | M5: Detect / Enrich / Diagnose |
| [reliability_and_observability.md](reliability_and_observability.md) | M4: retry, watermark recovery, metric, alert, dashboard |
| [airflow_orchestration.md](airflow_orchestration.md) | M5: 5 DAG, trigger rules, validation matrix, Composer |
| [governance_and_security.md](governance_and_security.md) · [governance_checklist.md](governance_checklist.md) | M6 |
| M2 AI-assisted SQL | `../05_AI_Assisted_SQL/README.md` |
| Streaming / CDC | `../04_Data_Engineering_Fundamentals/streaming/README.md` |
| Docker profiles | `../13_Infrastructure/docker/README.md` |
| Streamlit | `../12_Application/README.md` |

| Validasi & operasi | |
|---|---|
| [technical_validation_report.md](technical_validation_report.md) | ringkasan evidence + klasifikasi status |
| [known_limitations.md](known_limitations.md) | keterbatasan jujur |
| [troubleshooting.md](troubleshooting.md) | masalah nyata & perbaikan |
| [runbook_incidents.md](runbook_incidents.md) | per alert: cek & tindakan |
