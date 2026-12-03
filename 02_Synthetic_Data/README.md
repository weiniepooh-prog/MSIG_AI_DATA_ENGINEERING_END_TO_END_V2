# 02_Synthetic_Data — Generator data asuransi sintetis

**Objective**: dataset relasional reproducible (≥12 bulan: 2025-01-01 s/d 2026-06-30) dengan pola musiman dan masalah kualitas yang terdokumentasi. **Module**: M1, M3, M7.

| Versi | Seed | Tujuan |
|---|---|---|
| V1 | 42 | guided learning |
| V2 | 2025 | capstone: schema sama, pola berbeda (health-heavy, Sumatra-heavy, puncak Q3, mix anomali lain) |
| V3 | 7 | eksplorasi: schema drift terkontrol (claims +`claim_channel`, `claimed_amount`→`claim_amount` teks "IDR 1,234,000", payments +`currency_code`, customers −`marital_status`, product line baru SHARIA_HEALTH) |

| Size | Baris (V1) |
|---|---|
| small | 13,026 |
| medium | 130,760 |
| large | 1,308,338 |

```bash
.venv/bin/python 02_Synthetic_Data/step01_generate_synthetic_data.py --all
.venv/bin/python 02_Synthetic_Data/step01_generate_synthetic_data.py --version v1 --size large
```
**Output**: `output/<v>/<size>/source/*.csv` (11 tabel) + `manifest.json` (rows, sha256); **trainer-only**: `trainer_only/<v>/<size>/` — `injected_issues.csv`, `daily_anomaly_labels.csv`, `claim_risk_ground_truth.csv`, (V3) `schema_drift_manifest.csv`. Ground truth tidak pernah dimuat ke DB, tidak dipakai sebagai input model, dan tidak untuk peserta.

**Masalah yang diinjeksi**: missing value, duplicate (customer, claim resend, payment), format invalid (email/phone), tanggal invalid (DOB masa depan, end<start, incident>submission), amount invalid (negatif/nol/>10× SA), orphan FK, status invalid, product code salah, missing batch, late batch, volume spike/drop, amount shift, duplicate surge, gradual drift. Label risiko probabilistik (tanpa leakage trivial). Semua timestamp dipotong di history_end (snapshot).

**Validasi**: `.venv/bin/python -m pytest 14_Testing/tests/test_unit_synthetic.py -q` (determinism, V1≠V2, issues ada, V3 drift).
Data dictionary: [../16_Technical_Documentation/data_dictionary.md](../16_Technical_Documentation/data_dictionary.md), ERD: [../01_Architecture/erd.md](../01_Architecture/erd.md). Next: `03_Database_Setup`.
