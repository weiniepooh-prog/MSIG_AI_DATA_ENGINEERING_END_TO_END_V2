# AI Governance & Security (M6)

> Kontrol ini adalah implementasi edukasional pada data sintetis. Tidak ada klaim kepatuhan regulasi (mis. UU PDP, POJK) atau kepatuhan MSIG tanpa assessment formal.

## 1. Security di setiap fase (bukan di akhir)

| Fase | Kontrol |
|---|---|
| Setup | role least-privilege + grants, `REVOKE ALL ... FROM PUBLIC` pada 5 schema, classification registry diisi saat load |
| Ingestion/transform | role `msig_staging_processor`; log tersanitasi; telemetry library pihak ketiga dimatikan (`GX_ANALYTICS_ENABLED=False`, Streamlit `gatherUsageStats=false`) |
| Publish | role `msig_publisher` tanpa akses source; pseudonym person token di `dim_customer` |
| Konsumsi | `msig_analyst`: column-level grant + `v_customer_masked`, `v_claims_analyst` (security_barrier) |
| AI (M2/M5) | metadata-only role, approved JSON, workspace terisolasi, payload LLM tersanitasi, injection filter, output tervalidasi, human review |
| Ops | audit_log, model registry + hash artifact, incident & review trail |

## 2. Classification registry (`governance.column_classification`, 117 kolom source)

| Classification | Personal | Sensitive | Protection rule | Jumlah kolom |
|---|---|---|---|---|
| INTERNAL | – | – | NONE | 73 |
| CONFIDENTIAL | – | – | NONE | 16 |
| PUBLIC | – | – | NONE | 10 |
| RESTRICTED | ✓ | – | MASK | 7 |
| CONFIDENTIAL | ✓ | – | GENERALIZE | 6 |
| RESTRICTED | ✓ | ✓ | EXCLUDE (diagnosis_code, bank_account_number) | 2 |
| CONFIDENTIAL | ✓ | ✓ | GENERALIZE (income_band) | 1 |
| CONFIDENTIAL | – | ✓ | NONE (claim_type) | 1 |
| RESTRICTED | ✓ | – | PSEUDONYMIZE (national_id) | 1 |

Setiap kolom juga punya `ai_metadata_allowed` (nama/tipe boleh ke AI) dan `ai_values_allowed` (nilai hanya jika tidak personal/sensitive/restricted).

## 3. Masking vs pseudonymization vs anonymization

| Teknik | Implementasi | Reversible? | Status hukum data |
|---|---|---|---|
| **Masking** | `mask_email` → `b***@example.com`, `mask_phone`, view `v_customer_masked` | tidak bagi viewer | data asli tetap ada di sumber |
| **Pseudonymization** | `pseudonymize()` = HMAC-SHA256(nilai, `PSEUDONYM_SALT`) → `PER_<16hex>`; deterministik (bisa join) | ya bagi pemegang salt + sumber | **tetap personal data** |
| **Anonymization** | agregasi + suppression kategori langka (k=10) di ringkasan AI (`step07b_profile_for_ai.py`) | tidak | mendekati anonim bila agregat cukup |
| **Minimization** | kolom RESTRICTED dikecualikan dari profiling HTML, sampling, metadata AI; `diagnosis_code` hanya huruf pertama (`diagnosis_group`) di warehouse | — | — |

Read-only **bukan** privacy protection: analyst read-only tetap ditolak membaca `dim_customer.email` (uji step19).

## 4. Least-privilege roles
Matriks lengkap: `01_Architecture/data_flow_and_security_boundaries.md`. Hasil uji `step19`: **36/36 PASS** — 23 uji allow/deny role (mis. analyst → email DENIED, publisher → source DENIED, monitoring viewer → payload quarantine & prompt LLM DENIED, metadata preparer → baris DENIED tapi catalog ALLOWED), 5 data protection, 5 registry/LLM, 3 hygiene file/log. Setiap hasil ditulis ke `governance.audit_log` (action `GOVERNANCE_CHECK`). Semua uji write di dalam transaksi yang di-rollback.

## 5. Secrets
- `.env` hanya lokal (gitignored, `chmod 600`), `.env.example` placeholder; tidak ada secret di kode/YAML/DAG; koneksi DB tidak pernah di-log (`hide_parameters=True`, redaksi DSN).
- Airflow: Connection via env `AIRFLOW_CONN_*`; enterprise: secrets backend (Google **Secret Manager** `CloudSecretManagerBackend` atau **HashiCorp Vault** `VaultBackend`) dengan rotasi & audit akses. `.env` **bukan** enterprise vault.
- Kredensial yang pernah ditempel ke chat/transcript harus dirotasi.

## 6. Secure AI workflow & workspace isolation
Diagram: `01_Architecture/data_flow_and_security_boundaries.md`. Kontrol teknis:
- Role DB `msig_metadata_preparer` (USAGE saja) → Inspector bisa membaca catalog, `SELECT` baris ditolak.
- `05_AI_Assisted_SQL/ai_workspace/.claude/settings.json`: **deny** `Read(../../**/.env*)`, `Read(../outputs/**)`, `Read(../../02_Synthetic_Data/**)`, `Read(../../13_Infrastructure/runtime/**)`, `Bash(psql:*)`, `Bash(curl:*)`, `Bash(python:*)`, `WebFetch`; **allow** hanya `approved_metadata/`, `prompts/`, tulis ke `generated_sql/`. Plus `.claudeignore`.
- SQL hasil AI → human review → dieksekusi internal sebagai `msig_analyst`.

## 7. LLM safety (Diagnose)
Log = input **untrusted**: filter injeksi + netralisasi, sanitasi PII/secret, batas ukuran, output JSON tervalidasi (pydantic) dengan `human_review_required` dipaksa true, deteksi saran SQL destruktif, timeout/retry/fallback berlabel, audit di `governance.llm_interactions`. Tidak ada tool/DB/credential access, tidak ada remediation otomatis atau override gate.

## 8. Model governance
`governance.model_registry`: versi, SHA-256 artifact (diverifikasi sebelum `joblib.load`), training window, fitur, parameter, metrik, status CANDIDATE → ACTIVE (aktivasi eksplisit & ter-audit, satu ACTIVE per model) → RETIRED. Disclaimer edukasional di `metadata.json`.

Checklist: [governance_checklist.md](governance_checklist.md) · machine-readable: `10_AI_Governance_Security/governance_checklist.yaml` · hasil: `10_AI_Governance_Security/outputs/governance_checklist_results.md`.
