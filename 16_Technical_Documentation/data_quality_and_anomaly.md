# Data Quality & Anomaly Detection (M3)

## 1. Tiga pendekatan yang dipisahkan

| Pendekatan | Pertanyaan | Implementasi | Keputusan |
|---|---|---|---|
| **Profiling** | "Seperti apa data ini?" | YData Profiling (`step08_profile_data.py`, minimal/full; kolom RESTRICTED dikecualikan) + profil ringan in-pipeline (`task profile`) | Tidak ada — *unusual ≠ invalid* |
| **Deterministic rules** | "Apakah record/batch melanggar kontrak/aturan bisnis?" | Great Expectations (batch-level, `msig_de/gx_suite.py`) + 33 custom rules (row-level, `msig_de/quality.py`) | Quarantine / block publikasi |
| **Anomaly detection (statistik + ML)** | "Apakah batch ini menyimpang dari pola historis?" | Moving average Z-score, global Z-score, rolling IQR, robust seasonal baseline, Isolation Forest | Alert + human review, **tidak pernah** auto-reject |

## 2. Severity & gate policy (`config.yaml › data_quality`)

| Severity | Efek |
|---|---|
| INFO | dicatat |
| WARNING | dicatat, baris tetap dipublikasi (`allow_warnings: true` = kebijakan eksplisit), boleh di-flag |
| ERROR | baris di-**quarantine** (`staging.quarantine`); **eskalasi ke CRITICAL** bila failure rate > 5% **dan** ≥ 5 baris gagal (masalah sistemik) |
| CRITICAL | gate **FAIL** → publikasi diblokir, watermark tidak dikomit, incident + LLM diagnosis + human review |

GX menangani pemeriksaan batch/sistemik dengan toleransi `mostly`; custom rules menangani record dan referensi lintas tabel (warehouse dims + record valid dalam batch, berurutan parent→child sehingga cascade terdeteksi, mis. klaim pada policy yang di-quarantine).

## 3. Custom rule catalog
| Rule ID | Table | Severity | Action | Description |
|---|---|---|---|---|
| `CUS_PK_NOT_NULL` | customers | CRITICAL | QUARANTINE | customer_id must be present |
| `CUS_EMAIL_FORMAT` | customers | WARNING | RECORD | email must match a valid pattern when present |
| `CUS_EMAIL_MISSING` | customers | INFO | RECORD | email completeness |
| `CUS_PHONE_FORMAT` | customers | WARNING | RECORD | phone must be 08 + 8-12 digits |
| `CUS_DOB_VALID` | customers | ERROR | QUARANTINE | date_of_birth not in future, age <= 100 |
| `CUS_DUPLICATE_PERSON` | customers | WARNING | FLAG | same national_id registered under another customer_id (MDM review) |
| `POL_PK_NOT_NULL` | policies | CRITICAL | QUARANTINE | policy_id must be present |
| `POL_PRODUCT_CODE_VALID` | policies | ERROR | QUARANTINE | product_code must exist in product master |
| `POL_CUSTOMER_EXISTS` | policies | ERROR | QUARANTINE | customer must exist and be valid |
| `POL_STATUS_VALID` | policies | ERROR | QUARANTINE | policy_status within domain |
| `POL_DATES_VALID` | policies | ERROR | QUARANTINE | end_date >= start_date |
| `POL_SUM_ASSURED_PRESENT` | policies | ERROR | QUARANTINE | sum_assured not null and > 0 |
| `POL_PREMIUM_POSITIVE` | policies | ERROR | QUARANTINE | annual_premium > 0 |
| `SCH_POLICY_EXISTS` | premium_schedules | ERROR | QUARANTINE | schedule policy exists |
| `PAY_DUPLICATE_REFERENCE` | premium_payments | WARNING | DEDUP | payment_reference must be unique |
| `PAY_AMOUNT_PRESENT` | premium_payments | ERROR | QUARANTINE | paid_amount not null and > 0 |
| `PAY_SCHEDULE_EXISTS` | premium_payments | ERROR | QUARANTINE | schedule_id references a schedule |
| `PAY_POLICY_EXISTS` | premium_payments | ERROR | QUARANTINE | policy_id references a valid policy |
| `PAY_STATUS_VALID` | premium_payments | ERROR | QUARANTINE | payment_status within domain |
| `CLM_PK_NOT_NULL` | claims | CRITICAL | QUARANTINE | claim_id must be present |
| `CLM_DUPLICATE_CLAIM_NUMBER` | claims | WARNING | DEDUP | claim_number unique (resent records removed) |
| `CLM_POLICY_EXISTS` | claims | ERROR | QUARANTINE | claim must reference an existing valid policy |
| `CLM_AMOUNT_POSITIVE` | claims | ERROR | QUARANTINE | claimed_amount > 0 |
| `CLM_AMOUNT_VS_SUM_ASSURED` | claims | ERROR | QUARANTINE | claimed_amount <= 5 x sum_assured |
| `CLM_AMOUNT_ABOVE_SA_WARN` | claims | WARNING | RECORD | claimed_amount > 1.1 x sum_assured |
| `CLM_INCIDENT_BEFORE_SUBMISSION` | claims | ERROR | QUARANTINE | incident_date <= submission_date |
| `CLM_SUBMISSION_NOT_FUTURE` | claims | ERROR | QUARANTINE | submission_date not in the future |
| `CLM_STATUS_VALID` | claims | ERROR | QUARANTINE | claim_status within domain |
| `CLM_TYPE_PRESENT` | claims | WARNING | RECORD | claim_type present (published as UNKNOWN) |
| `ASM_CLAIM_EXISTS` | claim_assessments | ERROR | QUARANTINE | assessment refers to a known claim |
| `ASM_DECISION_VALID` | claim_assessments | ERROR | QUARANTINE | decision within domain |
| `SET_CLAIM_EXISTS` | claim_settlements | ERROR | QUARANTINE | settlement refers to a known claim |
| `SET_AMOUNT_LE_ASSESSED` | claim_settlements | ERROR | QUARANTINE | settled_amount <= assessed_amount |

## 4. Great Expectations suites (GX Core 1.6.4, ephemeral context)
| Table | Expectation | Column | Severity | mostly |
|---|---|---|---|---|
| claims | ExpectTableColumnsToMatchSet | — | CRITICAL | 1.0 |
| claims | ExpectColumnValuesToNotBeNull | claim_id | CRITICAL | 1 |
| claims | ExpectColumnValuesToBeUnique | claim_id | CRITICAL | 1 |
| claims | ExpectColumnValuesToNotBeNull | claim_number | CRITICAL | 1 |
| claims | ExpectColumnValuesToNotBeNull | submission_date | CRITICAL | 1 |
| claims | ExpectColumnValuesToBeBetween | claimed_amount | CRITICAL | 0.95 |
| claims | ExpectColumnValuesToBeInSet | claim_status | CRITICAL | 0.95 |
| claims | ExpectColumnValuesToBeInSet | claim_type | WARNING | 0.98 |
| claims | ExpectColumnValuesToMatchRegex | claim_number | WARNING | 0.99 |
| policies | ExpectColumnValuesToNotBeNull | policy_id | CRITICAL | 1 |
| policies | ExpectColumnValuesToBeUnique | policy_id | CRITICAL | 1 |
| policies | ExpectColumnValuesToBeInSet | policy_status | CRITICAL | 0.95 |
| policies | ExpectColumnValuesToNotBeNull | sum_assured | WARNING | 0.98 |
| policies | ExpectColumnValuesToBeInSet | payment_frequency | WARNING | 1 |
| customers | ExpectColumnValuesToNotBeNull | customer_id | CRITICAL | 1 |
| customers | ExpectColumnValuesToBeUnique | customer_id | CRITICAL | 1 |
| customers | ExpectColumnValuesToMatchRegex | email | WARNING | 0.95 |
| customers | ExpectColumnValuesToNotBeNull | email | WARNING | 0.95 |
| premium_payments | ExpectColumnValuesToNotBeNull | payment_id | CRITICAL | 1 |
| premium_payments | ExpectColumnValuesToBeUnique | payment_id | CRITICAL | 1 |
| premium_payments | ExpectColumnValuesToNotBeNull | paid_amount | WARNING | 0.98 |
| premium_payments | ExpectColumnValuesToBeInSet | payment_status | CRITICAL | 0.99 |

## 5. Hasil pada full load V1 medium (evidence: `15_Execution_Evidence/04_fundamentals/step04_full_load_stdout.json`)

Injected issues (trainer-only, `02_Synthetic_Data/trainer_only/v1/medium/injected_issues.csv`) vs terdeteksi: duplicate payment 113 = 113 di-dedup; duplicate person 16 = 16 di-flag (`CUS_DUPLICATE_PERSON`); quarantined: customers 10, policies 49, premium_payments 335, claims 374 (termasuk cascade dari policy yang di-quarantine). Semua 22 expectation GX lolos dalam toleransi `mostly`; gate `PASS_WITH_WARNINGS`.
Skenario B (`dq_failure`, 35% klaim negatif/status invalid): `CLM_AMOUNT_POSITIVE`, `CLM_STATUS_VALID` tereskalasi CRITICAL + dua expectation GX CRITICAL → BLOCKED.

## 6. Anomaly detection

**Batch** = semua record klaim yang *tiba* (created_at, Asia/Jakarta) pada satu hari → feed hilang/terlambat terlihat (late batch = drop lalu spike). Fitur per batch (`monitoring.batch_metrics`): claim_count, total/mean/median claimed amount, missing/duplicate/invalid/late-arrival rate, product volume, freshness. Hari tanpa arrival dicatat `claim_count = 0`.

Fitur IF bersifat seasonality-aware dan tanpa look-ahead (`shift(1)`): `log_count_ratio` (vs median 4 hari-minggu yang sama), `log_median_ratio` (vs median 28 hari), quality rates. Threshold dikalibrasi = kuantil 0.95 **skor training** (tanpa label). Split kronologis 2026-03-01.

### Hasil evaluasi V1 medium (model aktif `batch_anomaly_iforest:v20261202064039`, threshold 0.0475)
Sumber: `15_Execution_Evidence/06_dq_anomaly/step11_train_anomaly.json`. Ground truth trainer-only; jendela evaluasi = histori simulasi, hari gradual drift dilaporkan terpisah.

| Detector | Test period (P / R / F1) | Full window (P / R / F1) | Drift days flagged |
|---|---|---|---|
| **robust_seasonal** | 0.80 / 1.00 / **0.889** | 0.462 / 0.857 / 0.600 | 6/61 |
| isolation_forest | 0.50 / 0.25 / 0.333 | 0.304 / 0.500 / 0.378 | 4/61 |
| rolling_iqr | 1.00 / 0.25 / 0.400 | 0.875 / 0.500 / 0.636 | 2/61 |
| moving_average_zscore | 1.00 / 0.25 / 0.400 | 1.000 / 0.429 / 0.600 | 2/61 |
| global_zscore | 1.00 / 0.25 / 0.400 | 1.000 / 0.286 / 0.444 | 2/61 |

Catatan jujur:
- Test window hanya berisi **4 point anomaly** → metrik test sangat sensitif; gunakan full window untuk perbandingan.
- **ML tidak otomatis lebih baik**: baseline statistik yang memahami musiman (robust seasonal) mengungguli Isolation Forest di data ini. Pada skenario C, volume spike (116 vs baseline 22) dan missing batch (0 vs baseline 17) ditangkap robust seasonal (skor 20.0 dan 4.1) tetapi **tidak** oleh IF.
- **Pelajaran heavy tail**: rata-rata klaim harian didominasi klaim DEATH/CI sebesar sum assured; amount shift ×3.5 tenggelam di noise mean (log ratio harian normal 1–2.8). Detector memakai **median**.
- **Gradual drift** (amount +60% selama 61 hari) hampir tidak tertangkap detector titik dengan baseline bergulir — butuh drift monitoring terpisah (mis. perbandingan distribusi jendela panjang).
- Tail pasca-histori (hanya late arrival) sebelumnya menimbulkan false positive; diselesaikan dengan snapshot "as of history_end" + simulation clock.
- `06_Data_Quality_Anomaly_Detection/outputs/anomaly/anomaly_model_evaluation.json` saat ini berisi evaluasi **pelatihan terakhir** (V2 di skenario G / DAG training) karena path output dipakai bersama; angka V1 di atas berasal dari evidence bootstrap.

Plot: `06_Data_Quality_Anomaly_Detection/outputs/anomaly/anomaly_detection_plot.png`.
