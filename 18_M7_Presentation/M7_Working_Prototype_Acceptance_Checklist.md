# M7 — Working Prototype Acceptance Checklist

**Last verified:** 2026-12-13 · slide 32 deck M7 (EN dan `_ID`).
**Untuk:** setiap kelompok, diisi selama/selesai workshop M7, dibawa ke M8.
**Aturan:** status **Passed** hanya boleh diisi bila kolom *Evidence* berisi bukti yang bisa dibuka (path file JSON, output terminal, screenshot, query). Tanpa bukti → *Evidence unavailable*.
**Status yang diizinkan:** Passed · Failed · Partially passed · Not executed · Not applicable · Evidence unavailable

> Prototipe workshop di atas data sintetis. Lolos checklist ini **tidak** berarti siap produksi dan **bukan** bukti kepatuhan regulasi.

Kelompok: ______  Skenario: ______  Mode LLM: OFFLINE_MOCK / REAL_API  Track: Core / Full  Tanggal: ______

## 1. Functional

| ID | Component | Requirement | Test method | Expected | Actual | Evidence | Status |
|---|---|---|---|---|---|---|---|
| F-01 | Data | Data sumber tersedia dan termuat | `python 17_Praktikum/cek.py semua` (M1) | M1 hijau | | | |
| F-02 | Ingestion | Satu hari bisnis dimuat inkremental | `step05_incremental_load.py --simulate 1 --rerun` | status SUCCESS | | | |
| F-03 | Ingestion | Rerun idempoten | output langkah F-02 | `rerun_extracted 0`, `idempotent true` | | | |
| F-04 | Transformation | Grain mart/fact benar | query `COUNT(*)` vs `COUNT(DISTINCT key)`; `step06b_validate_sql_pairs.py` | sama; pasangan SQL sesuai dokumentasi | | | |
| F-05 | Data quality | Gate memutuskan sesuai kebijakan | `step10_validate_data_quality.py --run-type FULL` / skenario B | keputusan sesuai severity | | | |
| F-06 | DETECT | Batch tak wajar ditandai | `step12_detect_anomaly.py` / skenario C | `anomaly_results` terisi; flag → PENDING_REVIEW | | | |
| F-07 | ENRICH | Klaim baru diberi skor | `step14_enrich_claim_data.py` / skenario E | 4 kolom risiko terisi | | | |
| F-08 | DIAGNOSE | Insiden menghasilkan draf diagnosis tervalidasi | `step17` + `step18` / skenario B atau D | JSON VALID, mode tercatat | | | |
| F-09 | Orchestration | Alur berjalan sebagai satu workflow | DAG `msig_04_main_ai_pipeline` atau `step20_run_end_to_end.py` | run selesai dengan jalur yang diharapkan | | | |
| F-10 | Application | Hasil terlihat di aplikasi | Streamlit D → Pipeline & Rekonsiliasi, F → Profiling & DQ / Anomali / Incident, G → Governance & Audit (LAB hal. 4/6/7/9/10) | data skenario tampil | | | |

## 2. Data

| ID | Component | Requirement | Test method | Expected | Actual | Evidence | Status |
|---|---|---|---|---|---|---|---|
| D-01 | Reconciliation | Semua record tertelusur | `monitoring.reconciliation` / output step05 | extracted = published + quarantined (+ unchanged); PASS | | | |
| D-02 | Grain | Tidak ada double counting | `fact_claim` vs `COUNT(DISTINCT claim_number)` | sama | | | |
| D-03 | Critical rules | Data CRITICAL tidak terpublikasi | skenario B | BLOCKED; jumlah `fact_claim` tidak berubah | | | |
| D-04 | Freshness | Watermark hanya maju setelah publish + rekonsiliasi | `monitoring.watermarks` sebelum/sesudah | maju sekali per run sukses; tidak maju saat BLOCKED/FAILED | | | |

## 3. AI

| ID | Component | Requirement | Test method | Expected | Actual | Evidence | Status |
|---|---|---|---|---|---|---|---|
| A-01 | Model artifacts | Inferensi memakai versi ACTIVE | `governance.model_registry` vs `fact_claim.risk_model_version` | versi sama | | | |
| A-02 | Output validity | Output LLM berstruktur dan tervalidasi | `step18_validate_ai_output.py` | VALID (atau FALLBACK berlabel) | | | |
| A-03 | Advisory | AI tidak mengubah keputusan bisnis | bandingkan `claim_status` sebelum/sesudah ENRICH | tidak berubah | | | |
| A-04 | No bypass | AI tidak melewati gate | skenario B/D: run tetap BLOCKED/FAILED setelah diagnosis | status tidak berubah oleh LLM | | | |
| A-05 | Human review | Keputusan manusia tercatat | `governance.human_review` | baris review + keputusan | | | |
| A-06 | Honesty | Mode LLM dilabeli | lembar kerja | OFFLINE_MOCK / REAL_API tertulis | | | |

## 4. Operational

| ID | Component | Requirement | Test method | Expected | Actual | Evidence | Status |
|---|---|---|---|---|---|---|---|
| O-01 | Observability | Run & task tercatat | `monitoring.pipeline_runs`, `monitoring.task_runs` | baris untuk run kelompok | | | |
| O-02 | Failure visibility | Kegagalan terlihat dan membuat insiden | skenario D | run FAILED + insiden | | | |
| O-03 | Retry | Error transien di-retry | skenario D | attempt 1 RETRY, attempt 2 SUCCESS | | | |
| O-04 | Safe rerun | Rerun setelah perbaikan aman | skenario B/D | SUCCESS, tanpa duplikat | | | |
| O-05 | Alerting (full track) | Alert yang relevan muncul | Prometheus/Grafana atau halaman System Health & Tools (LAB hal. 11 lama) | alert sesuai skenario | | | |

## 5. Governance

| ID | Component | Requirement | Test method | Expected | Actual | Evidence | Status |
|---|---|---|---|---|---|---|---|
| G-01 | Secrets | Tidak ada rahasia di layar/bukti | review screenshot & lembar kerja | tidak ada isi `.env`/kunci | | | |
| G-02 | AI context | Hanya konteks tersanitasi ke LLM | `governance.llm_interactions` / flag sanitasi | tidak ada PII; injection dinetralkan (D) | | | |
| G-03 | Access | Operasi tak berwenang ditolak | `step19_execute_governance_checks.py` | DENIED untuk operasi terlarang | | | |
| G-04 | Traceability | Aksi tercatat | `governance.audit_log` | baris audit untuk run kelompok | | | |
| G-05 | Gaps named | Keterbatasan governance disebutkan | lembar kerja bagian keterbatasan | minimal 2 celah tertulis | | | |

## 6. Contoh baris terisi (referensi trainer — bukan hasil kelompok)

| ID | Component | Requirement | Test method | Expected | Actual | Evidence | Status |
|---|---|---|---|---|---|---|---|
| D-03 (ref) | Critical rules | Data CRITICAL tidak terpublikasi | `step20_run_end_to_end.py --scenarios B` | BLOCKED; fact_claim tetap | BLOCKED; fact_claim 17,641 → 17,641; watermark tidak maju (run inc_20261211T072342_b14c06) | `15_Execution_Evidence/11_scenarios/scenario_B.json` | Passed (reference run) |
| A-01 (ref) | Model artifacts | Versi ACTIVE dipakai | skenario E | versi = ACTIVE | v20261202064042 = ACTIVE (logistic_regression) | `scenario_E.json` | Passed (reference run) |

## 7. Ringkasan penerimaan
| Area | Passed | Partially | Failed | Not executed / N/A / No evidence |
|---|---|---|---|---|
| Functional | | | | |
| Data | | | | |
| AI | | | | |
| Operational | | | | |
| Governance | | | | |

Keputusan kelompok: ☐ Working prototype (core path) diterima ☐ Diterima dengan catatan ☐ Belum diterima
Catatan keterbatasan: ______________________________________________
