# MSIG_AI_DATA_ENGINEERING_END_TO_END_V2

**AI-Enabled Insurance Claims Data Engineering Platform** — fondasi teknis untuk training dua hari
*AI for Data Engineering* (MSIG Life × MAXY Academy).

> ⚠️ **SEMUA DATA, SKENARIO, DAN ARSITEKTUR ADALAH SINTETIS.** Proyek ini tidak merepresentasikan data produksi,
> sistem, arsitektur, atau kebijakan MSIG Life, dan tidak mengklaim kepatuhan regulasi apa pun.

## Apa yang ada di proyek ini

Pipeline klaim asuransi lengkap yang **benar-benar dijalankan** di mesin ini: synthetic data → PostgreSQL
(`source` / `staging` / `warehouse` / `monitoring` / `governance`) → full & incremental load dengan watermark →
data quality (YData Profiling, Great Expectations, custom rules, quarantine, quality gate) → AI runtime
(**Detect**: Isolation Forest + robust seasonal baseline, **Enrich**: claim risk classifier, **Diagnose**: LLM
incident analysis) → star schema + data marts → Prometheus/Grafana → Apache Airflow → governance & security.

Tiga peran AI dibedakan secara eksplisit (orkestrasi, retry, dan rules **bukan** AI):

| Peran | Di mana | Contoh di proyek |
|---|---|---|
| AI-Assisted Data Engineering (development copilot) | M2 | `05_AI_Assisted_SQL/` — metadata ter-sanitasi, prompt Claude Code, wrong-vs-correct SQL, benchmark |
| AI-Enabled Data Pipeline (runtime intelligence) | M3/M5 | anomaly inference & risk enrichment di DAG utama |
| AI-Powered DataOps (monitoring & incident diagnosis) | M4/M5 | diagnosis LLM ter-validasi (OpenRouter `qwen/qwen3.8-flash`, REAL_API) + human review |

## Quick start (macOS/Linux; Windows → WSL)

```bash
make setup                 # .venv (Python 3.11) + dependencies; buat .env dari .env.example lalu isi lokal
make bootstrap             # generate data → DB (schemas, roles, grants) → load V1 medium → full load → train 2 model
make incremental           # simulasi 1 hari bisnis → incremental load → bukti idempotency
make scenarios             # skenario workshop A–G + V3 (expected vs actual)
make obs-start             # exporter :9108 + Prometheus :9090 + Grafana :3000 (native, tanpa Docker)
make airflow-init && make airflow-start    # Airflow 2.10.5 :8080 (metadata DB terpisah: airflow_meta)
make app                   # Streamlit :8501
make test                  # 107 automated tests
```

Panduan lengkap langkah demi langkah: [`16_Technical_Documentation/step_by_step_execution.md`](16_Technical_Documentation/step_by_step_execution.md).
Praktikum peserta modul per modul (copas + pemeriksa otomatis): [`17_Praktikum/README.md`](17_Praktikum/README.md).
Mode ringan (*core mode*): cukup PostgreSQL + `.venv` — `make bootstrap incremental scenarios test-unit`.

## Peta folder → modul kurikulum

| Folder | Modul | Isi utama |
|---|---|---|
| `00_Project_Configuration/` | — | `config.yaml` (non-secret); secrets hanya di `.env` |
| `01_Architecture/` | M1 | arsitektur, ERD, star schema, batas keamanan, topologi deployment |
| `02_Synthetic_Data/` | M1/M3/M7 | generator V1/V2/V3 × small/medium/large, ground truth trainer-only |
| `03_Database_Setup/` | M1/M6 | DDL lima schema, least-privilege roles, loader source |
| `04_Data_Engineering_Fundamentals/` | M1 | full/incremental load, ELT marts, publish; `streaming/` (outbox, local log, CDC) |
| `05_AI_Assisted_SQL/` | M2 | metadata extractor aman, sampling/profiling ter-sanitasi, prompts, SQL pairs, benchmark, dialects |
| `06_Data_Quality_Anomaly_Detection/` | M3 | YData profiling, GX + rules + checklist, anomaly training/inference |
| `07_Pipeline_Reliability/` | M4 | verifikasi observability (scrape, rules, alerts, dashboards) |
| `08_AI_Integration/` | M5 | risk model, enrichment, LLM diagnosis, validasi output AI, `models/` |
| `09_Airflow_Orchestration/` | M5 | 5 DAG, `airflow.sh`, REST client, validation matrix, workaround macOS |
| `10_AI_Governance_Security/` | M6 | governance checks (allow/deny), retensi & backup, checklist YAML |
| `11_End_To_End_Workshop/` | M7 | skenario A–G (+V3) |
| `12_Application/` | M7/M8 | Streamlit demo (12 halaman) |
| `13_Infrastructure/` | M4 | Prometheus rules, Grafana provisioning + 5 dashboard, native scripts, Docker Compose profiles |
| `14_Testing/` | semua | pytest suite |
| `15_Execution_Evidence/` | semua | log, JSON, screenshot asli |
| `16_Technical_Documentation/` | semua | dokumentasi teknis (Bahasa Indonesia) |
| `17_Praktikum/` | M1–M8 | **panduan praktikum peserta**: LAB.md per modul, latihan copas, `cek.py` pemeriksa otomatis, paket ZIP peserta |
| `msig_de/` | — | package Python bersama (folder bernomor bukan identifier Python valid) |

Pemetaan lengkap Module → Business Problem → Concept → Implementation → Source Code → Input → Output → Evidence:
[`16_Technical_Documentation/curriculum_mapping.md`](16_Technical_Documentation/curriculum_mapping.md).

## Hasil validasi (ringkas — bukti di `15_Execution_Evidence/`)

| Area | Hasil terukur |
|---|---|
| Synthetic data | V1/V2/V3 × small (~13k) / medium (~130k), V1 large 1.31 juta baris; seed deterministik (diuji) |
| Full load V1 medium | 19 task SUCCESS; rekonsiliasi PASS (claims: 17.191 extracted = 16.666 published + 374 quarantined + 151 duplicates) |
| Incremental | watermark composite `(updated_at, pk)`; rerun tanpa perubahan → 0 rows, warehouse identik |
| Skenario A–G + V3 | **39/39 ekspektasi terpenuhi** (`15_Execution_Evidence/11_scenarios/scenario_summary.md`) |
| Airflow (nyata) | 5 DAG, 0 import error; **validation matrix 10/10** (success, retry, branch blocked, one_failed, rerun, training) |
| Observability | 31 metric family, 2/2 target UP, 14/14 rules OK, 5 dashboard (semua panel Prometheus berisi data); alert yang benar-benar firing: QualityGateFailed, PipelineRunFailed, AbnormalBatchVolume, OpenCriticalIncident |
| Anomaly detection | robust seasonal: test F1 0.889 vs Isolation Forest 0.333 (dilaporkan apa adanya) |
| Claim risk (edukasi) | Logistic Regression terpilih (parsimony); test ROC-AUC 0.674, PR-AUC 0.257 (base rate 0.149) |
| LLM diagnosis | REAL_API via OpenRouter tervalidasi (structured JSON, injection terdeteksi & dinetralkan, human review wajib) |
| Governance | 36/36 checks (allow/deny per role, masking, pseudonymization, secrets & log hygiene); backup → restore diverifikasi |
| SQL engineering | 7/7 wrong-vs-correct pairs; benchmark 1.31 juta baris dengan speed-up terukur |
| Tests | **107 passed** (`14_Testing/`, log di `15_Execution_Evidence/14_testing/pytest_full_after_praktikum.log`) |
| Praktikum M1–M8 | paket peserta diuji dari nol (venv & DB baru): `cek.py semua` **89/89**, skenario 39/39 (macOS; Windows/WSL belum diuji) |

Status setiap komponen (IMPLEMENTED_AND_EXECUTED / ... / BLOCKED_BY_CREDENTIALS): [`PROJECT_STATUS.md`](PROJECT_STATUS.md).

## Keamanan & privasi (ringkas)

- Secrets hanya di `.env` (gitignored, `chmod 600`); `.env.example` berisi placeholder. `.env` **bukan** enterprise vault —
  gunakan Secret Manager / Vault di lingkungan nyata.
- Least-privilege roles diuji dengan operasi allowed/denied nyata; analyst hanya melihat masked view & kolom non-PII.
- LLM hanya menerima evidence ter-sanitasi + metadata schema yang disetujui; output divalidasi; tidak ada remediasi otomatis.
- Telemetry pihak ketiga dimatikan (Great Expectations analytics, Streamlit usage stats).

## Blocker eksternal & mode mock

| Item | Status | Tindakan yang dibutuhkan |
|---|---|---|
| Supabase (target DB) | BLOCKED_BY_CREDENTIALS | Isi `SUPABASE_DB_URL` (Dashboard → Connect → Session pooler URI) di `.env`, set `DB_TARGET=SUPABASE`, jalankan `make db load full train`. REST keys (`sb_publishable`/`sb_secret`) bukan kredensial PostgreSQL |
| Anthropic provider | IMPLEMENTED_NOT_EXECUTED | Isi `ANTHROPIC_API_KEY`, set `LLM_PROVIDER=anthropic` |
| Docker Compose, Kafka, Debezium | BLOCKED_BY_INFRASTRUCTURE | Docker tidak terpasang; file tervalidasi statis. Mode native yang dijalankan |
| Oracle / BigQuery SQL | ILLUSTRATIVE_ONLY | tidak ada instance |
| OFFLINE_MOCK LLM | tersedia | selalu diberi label `[OFFLINE_MOCK]`; dipakai otomatis sebagai fallback |
