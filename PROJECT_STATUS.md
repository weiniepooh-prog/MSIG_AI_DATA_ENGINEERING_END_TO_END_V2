# PROJECT_STATUS — MSIG_AI_DATA_ENGINEERING_END_TO_END_V2

Terakhir diperbarui: 2026-12-03 · Target DB yang dieksekusi: **PostgreSQL 16 lokal** (fallback resmi) · Data: **sintetis**

Legenda: IMPLEMENTED_AND_EXECUTED · IMPLEMENTED_AND_TESTED · IMPLEMENTED_NOT_EXECUTED · SYNTAX_CHECKED_ONLY ·
MOCK_EXECUTION · ILLUSTRATIVE_ONLY · BLOCKED_BY_CREDENTIALS · BLOCKED_BY_INFRASTRUCTURE · NOT_IMPLEMENTED

## Fase eksekusi

| # | Fase | Status | Bukti utama |
|---|---|---|---|
| 1 | Arsitektur & environment | ✅ selesai | `01_Architecture/`, `requirements*.txt`, `requirements.lock.txt` |
| 2 | Synthetic data & database | ✅ selesai | `02_Synthetic_Data/output/*/manifest.json`, `15_Execution_Evidence/03_database/` |
| 3 | Core ETL/ELT | ✅ selesai | `15_Execution_Evidence/04_fundamentals/` |
| 4 | Secure SQL (M2) | ✅ selesai | `15_Execution_Evidence/05_sql/` |
| 5 | Quality & ML (M3) | ✅ selesai | `15_Execution_Evidence/06_dq_anomaly/`, `06_.../outputs/` |
| 6 | Reliability / Prometheus / Grafana (M4) | ✅ selesai | `15_Execution_Evidence/07_reliability/`, `screenshots/` |
| 7 | AI integration & Airflow (M5) | ✅ selesai | `15_Execution_Evidence/08_ai/`, `09_airflow/` |
| 8 | Governance verification (M6) | ✅ selesai | `10_AI_Governance_Security/outputs/`, `15_Execution_Evidence/10_governance/` |
| 9 | Optional streaming | ✅ local-log dieksekusi; Kafka/Debezium blocked | `15_Execution_Evidence/04_streaming/` |
| 10 | Streamlit | ✅ render diuji; aksi tulis tidak dieksekusi | `15_Execution_Evidence/12_application/` |
| 11 | End-to-end testing | ✅ 39/39 ekspektasi skenario, 107 tests passed | `15_Execution_Evidence/11_scenarios/`, `14_testing/` |
| 12 | Technical documentation | ✅ selesai | `16_Technical_Documentation/` |
| 13 | Panduan praktikum M1–M8 (copas + pemeriksa otomatis) | ✅ selesai, diverifikasi dari paket bersih (macOS) | `17_Praktikum/`, `17_Praktikum/CATATAN_TRAINER.md` |

## Status per komponen

| Komponen | Status | Catatan / bukti |
|---|---|---|
| Synthetic generator V1/V2/V3 × small/medium/large | IMPLEMENTED_AND_TESTED | determinisme & injeksi diuji (`test_unit_synthetic.py`); large 1.31 juta baris |
| Trainer-only ground truth | IMPLEMENTED_AND_EXECUTED | `02_Synthetic_Data/trainer_only/` (tidak dimuat ke DB, tidak jadi input model) |
| DDL lima schema + least-privilege roles | IMPLEMENTED_AND_TESTED | `03_Database_Setup/sql/`; allow/deny diuji (step19, pytest) |
| Supabase target | BLOCKED_BY_CREDENTIALS | kode siap (`DB_TARGET=SUPABASE`); butuh `SUPABASE_DB_URL` (session pooler URI). Lihat README |
| Full load (19 task) | IMPLEMENTED_AND_EXECUTED | rekonsiliasi PASS semua tabel |
| Incremental load + composite watermark + idempotency | IMPLEMENTED_AND_TESTED | rerun 0 rows; failed publish tidak commit watermark (pytest + skenario D) |
| Late-arriving data & missing batch | IMPLEMENTED_AND_EXECUTED | skenario C (missing batch count 0 terdeteksi) |
| ETL (pandas) + ELT marts (SQL di PostgreSQL) | IMPLEMENTED_AND_EXECUTED | `refresh_data_marts.sql` |
| Star schema + 3 data marts | IMPLEMENTED_AND_EXECUTED | grain & anti double counting diuji (`test_sql_correctness.py`) |
| Metadata extractor aman (M2) | IMPLEMENTED_AND_TESTED | `msig_metadata_preparer` baca katalog, row access DENIED |
| Sampling / profiling ter-sanitasi untuk AI | IMPLEMENTED_AND_TESTED | rare-value suppression, masking |
| Prompt Claude Code + AI workspace isolation | ILLUSTRATIVE_ONLY | prompt siap pakai; isolasi dikonfigurasi & diuji statis; sesi AI nyata tidak dijalankan |
| Wrong vs correct SQL (7 pasang) | IMPLEMENTED_AND_TESTED | 7/7 |
| SQL benchmark (1.31 juta baris) | IMPLEMENTED_AND_EXECUTED | speed-up terukur, termasuk 1 kasus "no gain" |
| PostgreSQL dialect examples | IMPLEMENTED_AND_TESTED | 9/9 dieksekusi |
| Oracle / BigQuery examples | ILLUSTRATIVE_ONLY | tidak ada instance |
| YData Profiling (minimal + full) | IMPLEMENTED_AND_EXECUTED | kolom RESTRICTED dikecualikan; chi-square dimatikan (kompatibilitas scipy) |
| Great Expectations (GX Core 1.6) | IMPLEMENTED_AND_EXECUTED | 22 expectations, severity via `meta` |
| Custom rules + quarantine + quality gate | IMPLEMENTED_AND_TESTED | 33 rules; eskalasi ERROR→CRITICAL; skenario B |
| Statistical detectors (MA z-score, global z, IQR, robust seasonal) | IMPLEMENTED_AND_TESTED | no look-ahead diuji |
| Isolation Forest train / inference terpisah | IMPLEMENTED_AND_EXECUTED | registry + aktivasi terkontrol; lebih lemah dari robust baseline (dilaporkan) |
| Claim risk classifier (LR vs RF) + enrichment | IMPLEMENTED_AND_EXECUTED | leakage guard diuji; advisory only |
| LLM diagnosis — REAL_API (OpenRouter qwen/qwen3.8-flash) | IMPLEMENTED_AND_EXECUTED | skenario B/D + Airflow; output tervalidasi |
| LLM diagnosis — Anthropic provider | IMPLEMENTED_NOT_EXECUTED | tidak ada `ANTHROPIC_API_KEY` |
| LLM diagnosis — OFFLINE_MOCK | MOCK_EXECUTION | berlabel `[OFFLINE_MOCK]`; fallback & tests |
| Structured output validation + injection mitigation | IMPLEMENTED_AND_TESTED | step18 + pytest |
| Structured logging + sanitasi | IMPLEMENTED_AND_TESTED | log hygiene check (step19) |
| Retry/backoff, timeout, safe rerun | IMPLEMENTED_AND_TESTED | transient retry + Airflow retry + rerun |
| Prometheus exporter + Prometheus 3.16 (native) | IMPLEMENTED_AND_EXECUTED | 2/2 target UP, 14/14 rules |
| Alert rules (10) | IMPLEMENTED_AND_EXECUTED | 4 alert benar-benar firing (riwayat ALERTS) |
| Grafana 13.3 + 5 dashboard + 2 datasource | IMPLEMENTED_AND_EXECUTED | semua panel Prometheus berisi data; screenshot asli |
| Apache Airflow 2.10.5 (native, LocalExecutor, metadata DB terpisah) | IMPLEMENTED_AND_EXECUTED | 3 workaround khusus macOS (terdokumentasi) |
| 5 DAG + validation matrix | IMPLEMENTED_AND_TESTED | 10/10 |
| Cloud Composer adaptation | ILLUSTRATIVE_ONLY | dijelaskan; tidak ada resource berbayar diprovisi |
| Governance checks (36) | IMPLEMENTED_AND_TESTED | 36/36 |
| Retensi + backup/restore | IMPLEMENTED_AND_EXECUTED | dry-run; backup diverifikasi restore |
| Streaming local log + outbox relay | IMPLEMENTED_AND_EXECUTED | crash/restart tanpa loss/duplikat, replay idempoten |
| Kafka producer/consumer, Debezium CDC | BLOCKED_BY_INFRASTRUCTURE | SYNTAX_CHECKED_ONLY + parser diuji pada sample |
| Docker Compose (6 profile) | BLOCKED_BY_INFRASTRUCTURE | Docker tidak terpasang; validasi statis lulus |
| Streamlit (12 halaman) | IMPLEMENTED_AND_TESTED | render diuji; aksi tulis IMPLEMENTED_NOT_EXECUTED |
| End-to-end skenario A–G + V3 | IMPLEMENTED_AND_EXECUTED | 39/39 |
| Praktikum M1–M8 (LAB.md, latihan/kunci, `cek.py`, paket ZIP) | IMPLEMENTED_AND_TESTED | paket peserta diekstrak ke folder baru + venv baru + DB `msig_lab`: `cek.py semua` 89/89, skenario 39/39, DAG peserta 20 task SUCCESS |
| Praktikum di Windows native / Linux-WSL2 | IMPLEMENTED_NOT_EXECUTED | instruksi lintas OS tersedia; belum dijalankan di mesin Windows/Linux |

## Instruksi untuk blocker

1. **Supabase** — Missing: PostgreSQL connection string. Done: semua kode mendukung `DB_TARGET=SUPABASE`.
   Action: Supabase Dashboard → *Connect* → *Session pooler* → salin URI ke `SUPABASE_DB_URL` di `.env`, set
   `DB_TARGET=SUPABASE`. Validasi: `make db load full train && make governance && make scenarios`.
   Catatan: role `msig_*` dibuat di project Supabase; schema separation tetap bukan batas keamanan.
2. **Docker profiles** — Missing: Docker Engine. Validasi: `docker compose -f 13_Infrastructure/docker/docker-compose.yml --profile core up -d` (lihat `13_Infrastructure/docker/README.md`).
3. **Kafka / Debezium** — Missing: broker & Kafka Connect (profile `streaming` / `cdc`). Validasi: lihat `04_Data_Engineering_Fundamentals/streaming/README.md`.
4. **Anthropic provider** — Missing: `ANTHROPIC_API_KEY`. Validasi: `LLM_PROVIDER=anthropic make diagnose`.

## Catatan keamanan sesi ini

Kredensial yang dikirim lewat chat (OpenRouter key, Supabase keys) tersimpan hanya di `.env` lokal. Kunci `sb_secret`
tidak disimpan (tidak dibutuhkan). **Rekomendasi: rotasi OpenRouter key dan Supabase secret key setelah training**,
karena keduanya pernah ditempel di percakapan.
