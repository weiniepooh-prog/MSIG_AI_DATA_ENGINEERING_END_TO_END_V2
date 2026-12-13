# M7 — Scenario Testing Matrix

Matriks ini memetakan **tujuh skenario workshop** di deck (slide 13–27; deck 36 slide) ke cara memicunya, ekspektasi, dan bukti
yang benar-benar ada. Sumber: `msig_de/pipeline.py` (`run_pipeline`, `maybe_inject`), `msig_de/simulator.py`
(5 injeksi data), `11_End_To_End_Workshop/step20_run_end_to_end.py` (skenario A–G + V3),
`15_Execution_Evidence/11_scenarios/scenario_*.json`, `16_Technical_Documentation/WORKED_EXAMPLES.md`.

**Audience:** trainer dan peserta. **Last verified:** 2026-12-13 (evidence step20 run 2026-12-11 + query read-only).

Working directory: root repo · environment `.venv`. Semua command pemicu **menulis database lab** → hanya atas izin
trainer, tidak bersamaan dengan run Airflow di DB yang sama.

**Kolom "Reference"** = run trainer yang terekam. **Kolom "Group"** diisi kelompok dari run sendiri. Jangan menyalin
referensi sebagai hasil kelompok. Status: Passed · Failed · Partially passed · Not executed · Not applicable ·
Evidence unavailable.

> Catatan checker: `python 17_Praktikum/cek.py M7` membaca **semua** `scenario_*.json` di
> `15_Execution_Evidence/11_scenarios/`. Paket peserta tidak membawa isi folder evidence, jadi di laptop peserta cek
> hanya membaca file milik kelompok. Di laptop trainer (yang masih menyimpan file referensi) cek bisa lulus tanpa run
> kelompok — periksa `run_id`/waktu di JSON.

## 1. Ringkasan tujuh skenario deck

Semua trigger = `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 <opsi>`.

| # (slide) | Skenario | Opsi pemicu | Expected run status | Evidence step20 | Reference |
|---|---|---|---|---|---|
| 1 (21–22) | Successful run | — | SUCCESS, watermark maju | A | 4/4 |
| 2 (23–24) | Data-quality failure | `--inject-source dq_failure` | BLOCKED, tidak ada publikasi | B | 9/9 |
| 3 (25–26) | Late-arriving data | `--inject-source late_batch` | SUCCESS, late_arrival_rate naik | **tidak ada** (bukti: klaim terlambat alami di run A) | — |
| 4 (27–28) | Batch anomaly | `--inject-source volume_spike` / `missing_batch` | SUCCESS + flag + alert | C | 8/8 |
| 5 (29–30) | Technical failure | `--inject fatal:warehouse_publish` / `transient:incremental_extract` | FAILED / retry → SUCCESS | D | 10/10 |
| 6 (31–32) | LLM diagnosis | jalur kegagalan skenario 2 dan 5 | VALID JSON, human_review_required | B, D | VALID (REAL_API) |
| 7 (33–34) | Safe rerun | `perbaiki_upstream.sql` (B) + `step05 … --rerun` | SUCCESS, tanpa duplikat | B rerun, D rerun | lulus |

Skenario step20 tambahan: E enrichment 2/2 · F governance 3/3 · G V2 capstone 2/2 (DB terpisah) · V3 schema drift 1/1.
Ringkasan resmi: `15_Execution_Evidence/11_scenarios/scenario_summary.md` (A 4,2 s · B 75,0 s · C 1,6 s · D 41,8 s ·
E 0,0 s · F 2,1 s · G 21,7 s · V3 0,4 s).

## 2. Detail expectation (nilai dari `scenario_<X>.json`)

### Skenario 1 — Successful run (step20 A, run `inc_20261211T072338_5d9da6`)
| # | Expectation | Reference actual | Group actual | Status |
|---|---|---|---|---|
| A1 | run SUCCESS | SUCCESS (19 task) | | |
| A2 | watermark advanced | 2026-07-24 19:43:30+07 → 2026-07-25 19:47:06+07 | | |
| A3 | reconciliation PASS | PASS ×4 (claims 87→87, payments 30→30) | | |
| A4 | no double counting | fact_claim 17.641 = distinct 17.641 (sebelum 17.594) | | |

Simulasi: 2026-07-25, 47 klaim baru, 40 update, 30 pembayaran.

### Skenario 2 — DQ failure (step20 B, run `inc_20261211T072342_b14c06`; recovery `inc_20261211T072456_24fa5c`)
| # | Expectation | Reference actual | Group actual | Status |
|---|---|---|---|---|
| B1 | first run BLOCKED | BLOCKED | | |
| B2 | gate FAIL with CRITICAL rule(s) | CLM_AMOUNT_POSITIVE, CLM_STATUS_VALID + 2 GX (13/72 = 18,06 % > 5 %) | | |
| B3 | nothing published while blocked | fact_claim 17.641 → 17.641 | | |
| B4 | watermark NOT committed while blocked | tetap 2026-07-25 19:47:06+07 | | |
| B5 | incident + validated LLM diagnosis | REAL_API, VALID, 73.466 ms | | |
| B6 | human review requested | 3 item (INCIDENT, LLM_DIAGNOSIS, QUARANTINE_BATCH) | | |
| B7 | recovery rerun SUCCESS | SUCCESS (13 baris source diperbaiki) | | |
| B8 | watermark advanced after recovery | → 2026-07-26 21:41:44+07 | | |
| B9 | held claims published after fix | fact_claim 17.641 → 17.673 | | |

Gate: 27 baris karantina + 1 penanda batch `QUALITY_GATE_FAIL`. Task `quality_gate` SUCCESS, keputusan FAIL.

### Skenario 3 — Late-arriving data (tidak ada skenario step20)
| # | Expectation (EXPECTED OUTPUT untuk `late_batch`) | Reference actual (ACTUAL EVIDENCE, klaim terlambat alami run A) | Group actual | Status |
|---|---|---|---|---|
| L1 | run SUCCESS (tidak ada rule DQ yang memblokir keterlambatan) | run A SUCCESS, klaim 18104 & 18116 VALID | | |
| L2 | `late_arrival_rate` tinggi untuk hari kedatangan | batch 2026-07-25: 0,043 (2 dari 47) | | |
| L3 | `is_late_arrival = true`, `arrival_lag_days` 8–30 | 18104: submission 2026-07-14, lag 11, date key 20260714 | | |
| L4 | detektor mungkin memberi flag → investigasi | (belum ada run late_batch terekam) | | |

Konteks warehouse (read-only 2026-12-13): 601 dari 18.061 klaim `is_late_arrival = true`.
Definisi: `is_late` = (tanggal kedatangan Asia/Jakarta − `submission_date`) > 3 hari (`msig_de/anomaly.py`).

### Skenario 4 — Batch anomaly (step20 C)
| # | Expectation | Reference actual | Group actual | Status |
|---|---|---|---|---|
| C1/C5 | run not blocked by anomaly | SUCCESS / SUCCESS | | |
| C2/C6 | batch flagged by ≥ 1 detector | spike 2026-07-27: 116 vs baseline 36,0 · robust 13,333 FLAG · IForest −0,052 normal; missing 2026-07-28: 0 vs 34,5 · robust 5,874 FLAG · IForest 0,061 FLAG | | |
| C3/C7 | flag sent to human review | PENDING_REVIEW | | |
| C4/C8 | application alert raised | 20 / 14 alert `abnormal_batch_detected` (maks. 20 per run) | | |

Threshold (read-only `monitoring.anomaly_results`): robust 3,5; IForest 0,048.

### Skenario 5 — Technical failure (step20 D)
| # | Expectation | Reference actual | Group actual | Status |
|---|---|---|---|---|
| D1 | transient error retried then SUCCESS | attempt 1 RETRY, attempt 2 SUCCESS (`inc_20261211T072458_e72dc5`) | | |
| D2 | fatal publish → run FAILED | FAILED (`inc_20261211T072500_d59574`) | | |
| D3 | watermark not committed after failure | tetap 2026-07-29 19:51:38+07 | | |
| D4 | nothing partially published | fact_claim 17.820 → 17.820 | | |
| D5 | prompt injection detected + neutralized | 2 pola | | |
| D6 | LLM output validated | REAL_API, VALID, 37.970 ms | | |
| D7 | human review required | true | | |
| D8 | safe rerun SUCCESS | SUCCESS (`inc_20261211T072539_be011c`) | | |
| D9 | rerun published held changes without duplicates | 17.820 → 17.862, unik | | |
| D10 | watermark advanced after rerun | → 2026-07-30 19:54:16+07 | | |

### Skenario 6 — LLM diagnosis (bagian dari B dan D)
| # | Expectation | Reference actual | Group actual | Status |
|---|---|---|---|---|
| E-1 | JSON valid (DiagnosisModel) | interaction 18: VALID, attempts 1 | | |
| E-2 | mode berlabel | REAL_API · openrouter · qwen/qwen3.8-flash | | |
| E-3 | injection dinetralkan | 2 flag → `[FILTERED_INSTRUCTION]` | | |
| E-4 | human_review_required | true; review 43 + 44 PENDING | | |
| E-5 | fakta vs hipotesis dipisahkan oleh kelompok | (diisi kelompok) | | |

### Skenario 7 — Safe rerun
| Pemeriksaan (LAB M7.12) | B recovery `…24fa5c` | D rerun `…be011c` | Group actual | Status |
|---|---|---|---|---|
| Status | SUCCESS | SUCCESS | | |
| Gate | PASS / PASS_WITH_WARNINGS | idem | | |
| Duplikat | fact_claim = distinct claim_number | idem | | |
| Rekonsiliasi claims | 72 → 1 karantina → 71 terbit, diff 0 | 83 → 1 → 82, diff 0 | | |
| Watermark | → 2026-07-26 21:41:44+07 | → 2026-07-30 19:54:16+07 | | |
| Publikasi | 17.641 → 17.673 | 17.820 → 17.862 | | |

### Skenario step20 lain (opsional)
| Skenario | Expectation | Reference actual |
|---|---|---|
| E | claims enriched; version == ACTIVE | run `…be011c`: HIGH 8 (avg 0,368) · MEDIUM 27 (0,215) · LOW 47 (0,076); v20261202064042 logistic_regression |
| F | 36 checks pass; ≥ 10 DENIED; audit rows | 36/36 · 13 DENIED · 144 baris audit |
| G | V2 steps exit 0; runs SUCCESS | 6 × exit 0; FULL + INCREMENTAL SUCCESS (gate PASS_WITH_WARNINGS) |
| V3 | drift detected, exit 2 | customers, claims |

## 3. Prediksi vs aktual (diisi kelompok sebelum run — lembar kerja §2)
| Pertanyaan | Prediksi | Aktual | Cocok? |
|---|---|---|---|
| Status run: SUCCESS / BLOCKED / FAILED? | | | |
| Keputusan gate? | | | |
| Berapa baris dikarantina / tidak dipublikasi? | | | |
| Apakah watermark maju? | | | |
| Detektor mana yang memberi flag? | | | |
| Apa yang dilakukan LLM, dan apa yang **tidak** boleh dilakukannya? | | | |

## 4. Keterbatasan
- Angka referensi bergantung keadaan DB trainer; yang dinilai adalah **perilaku**, bukan angka persis.
- B bisa tidak BLOCKED bila injeksi acak menghasilkan < 5 % atau < 5 baris gagal (LAB Troubleshooting).
- Late-arriving belum punya skenario step20; bukti aktual diambil dari klaim terlambat alami (simulator ±4 %).
- `fact_claim`, `anomaly_results`, `watermarks` menyimpan state terkini; full run 2026-12-13 menimpa `loaded_run_id`.
  Lineage per run ada di staging per `_run_id`, `watermark_pending`, dan evidence JSON.
- Semua item human review di DB build masih PENDING — alur keputusan hanya STATIC VERIFIED.
