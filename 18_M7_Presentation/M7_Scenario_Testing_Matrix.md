# M7 — Scenario Testing Matrix

Runner: `python 11_End_To_End_Workshop/step20_run_end_to_end.py --scenarios <X> [<Y> ...]` → `15_Execution_Evidence/11_scenarios/scenario_<X>.json` + `scenario_summary.md`. Exit 6 bila ada expectation yang gagal. Prasyarat: bootstrap (step02 → step03 → step04 → step11 `--activate` → step13 `--activate`).

**Kolom "Reference result"** = run trainer yang terekam (total 39/39 expectation). **Kolom "Group actual" dan "Group status"** diisi kelompok dari run mereka sendiri. Jangan menyalin referensi sebagai hasil kelompok.

Status: Passed · Failed · Partially passed · Not executed · Not applicable · Evidence unavailable

## 1. Ringkasan

| Scenario | Business situation | Priority | Expectations | Reference result | Ref. time | Group actual | Group status |
|---|---|---|---|---|---|---|---|
| A | Hari normal | CORE | 4 | 4/4 passed | 2,7 s | | |
| B | Feed klaim rusak (DQ failure) | CORE (pilih satu B/C/D) | 9 | 9/9 passed | 138,2 s | | |
| C | Volume aneh: lonjakan & batch hilang | CORE (pilih satu B/C/D) | 8 (4 × 2 kasus) | 8/8 passed | 1,7 s | | |
| D | Kegagalan teknis + teks injeksi di log | CORE (pilih satu B/C/D) | 10 | 10/10 passed | 54,7 s | | |
| E | Prioritisasi klaim (ENRICH) | CORE (bukti) | 2 | 2/2 passed | — | | |
| F | Permintaan auditor | CORE | 3 | 3/3 passed | 1,5 s | | |
| G | Dataset V2 (DB terpisah) | Opsional | 2 | 2/2 passed | 23,9 s | | |
| V3 | Schema drift | Opsional | 1 | 1/1 passed | 0,4 s | | |

Rekomendasi pembagian: kelompok 1–2 → B · 3–4 → D · 5 → C · kelompok cepat → G.

## 2. Detail expectation (dari `scenario_<X>.json`)

### A — Normal
| # | Expectation | Reference actual | Group actual | Status |
|---|---|---|---|---|
| A1 | run SUCCESS | SUCCESS | | |
| A2 | watermark advanced | 2026-07-02 → 2026-07-03 | | |
| A3 | reconciliation PASS | PASS ×4 | | |
| A4 | no double counting (claim_number unique) | fact_claim 16780 = distinct 16780 | | |

### B — DQ failure
| # | Expectation | Reference actual | Group actual | Status |
|---|---|---|---|---|
| B1 | first run BLOCKED | BLOCKED | | |
| B2 | gate FAIL with CRITICAL rule(s) | CLM_AMOUNT_POSITIVE, CLM_STATUS_VALID, 2 GX expectations | | |
| B3 | nothing published while blocked | fact_claim 17006 → 17006 | | |
| B4 | watermark NOT committed while blocked | tetap 2026-07-08 | | |
| B5 | incident + validated LLM diagnosis | REAL_API, VALID | | |
| B6 | human review requested | 3 | | |
| B7 | recovery rerun SUCCESS | SUCCESS | | |
| B8 | watermark advanced after recovery | 2026-07-08 → 2026-07-09 | | |
| B9 | held claims published after fix | fact_claim 17006 → 17038 | | |

Catatan: task `quality_gate` berstatus SUCCESS sementara keputusan gate FAIL — diagnosis LLM sendiri mencatat inkonsistensi ini di field `uncertainty`.

### C — Anomaly (dua kasus: lonjakan volume, batch hilang)
| # | Expectation | Reference actual | Group actual | Status |
|---|---|---|---|---|
| C1/C5 | run not blocked by anomaly | SUCCESS / SUCCESS | | |
| C2/C6 | batch flagged by at least one detector | robust_seasonal flag (20,041 / 4,123); isolation_forest tidak flag (0,0 / 0,031) | | |
| C3/C7 | flag sent to human review | PENDING_REVIEW | | |
| C4/C8 | application alert raised | 6 / 7 alert | | |

### D — Technical failure
| # | Expectation | Reference actual | Group actual | Status |
|---|---|---|---|---|
| D1 | transient error retried then SUCCESS | attempt 1 RETRY, attempt 2 SUCCESS | | |
| D2 | fatal publish → run FAILED | FAILED | | |
| D3 | watermark not committed after failure | tetap 2026-07-10 | | |
| D4 | nothing partially published (atomic publish) | fact_claim 17069 → 17069 | | |
| D5 | prompt injection in log detected + neutralized | 2 pola terdeteksi | | |
| D6 | LLM output validated (structured JSON) | REAL_API, VALID | | |
| D7 | human review required by diagnosis | true | | |
| D8 | safe rerun SUCCESS | SUCCESS | | |
| D9 | rerun published held changes without duplicates | 17069 → 17112, unik | | |
| D10 | watermark advanced after rerun | 2026-07-10 → 2026-07-11 | | |

### E — Enrichment
| # | Expectation | Reference actual | Group actual | Status |
|---|---|---|---|---|
| E1 | claims enriched with score/category/version/timestamp | HIGH 10 (avg 0,412) · MEDIUM 20 (0,221) · LOW 50 (0,071) | | |
| E2 | scored version == ACTIVE registry version | v20261202064042, logistic_regression | | |

### F — Governance
| # | Expectation | Reference actual | Group actual | Status |
|---|---|---|---|---|
| F1 | all governance checks pass | 36/36 | | |
| F2 | unauthorized operations denied | 13 | | |
| F3 | audit trail written | 72 baris | | |

### G — V2 capstone (opsional)
| # | Expectation | Reference actual | Group actual | Status |
|---|---|---|---|---|
| G1 | all V2 steps exit 0 | 6 × exit 0 | | |
| G2 | V2 full + incremental runs SUCCESS | SUCCESS, SUCCESS | | |

### V3 — Schema drift (opsional)
| # | Expectation | Reference actual | Group actual | Status |
|---|---|---|---|---|
| V3-1 | schema drift detected and load refused (exit 2) | customers, claims | | |

## 3. Prediksi vs aktual (diisi kelompok sebelum run)
| Pertanyaan | Prediksi | Aktual | Cocok? |
|---|---|---|---|
| Apakah run akan BLOCKED / FAILED / SUCCESS? | | | |
| Berapa baris yang dikarantina / tidak dipublikasikan? | | | |
| Apakah watermark maju? | | | |
| Detektor mana yang akan mem-flag? | | | |
| Apa yang dilakukan LLM, dan apa yang **tidak** boleh dilakukannya? | | | |

## 4. Keterbatasan matriks
- Waktu eksekusi bergantung laptop dan mode LLM; B dengan REAL_API paling lama.
- Nilai referensi (jumlah baris, tanggal watermark) bergantung keadaan DB; hasil kelompok boleh berbeda angka, yang dinilai adalah perilaku.
- E bergantung pada klaim baru setelah model aktif; klaim historis tetap NOT_SCORED.
