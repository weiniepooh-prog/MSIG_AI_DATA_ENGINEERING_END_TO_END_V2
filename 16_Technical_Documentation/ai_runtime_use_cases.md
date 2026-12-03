# AI Runtime Use Cases (M5): Detect · Enrich · Diagnose

> Semua model **edukasional** pada data **sintetis**. Tidak tervalidasi untuk keputusan produksi; output bersifat advisory dan selalu melewati human review.

## Detect — batch anomaly (Isolation Forest)
- Training offline terpisah dari inference: `step11_train_anomaly_model.py` / DAG `msig_05_model_training`; inference rutin task `anomaly_inference` (`msig_de/anomaly_model.py::infer`).
- Output per batch: `anomaly_score`, `is_anomaly`, `model_version`, `detected_at`, `review_status` (`PENDING_REVIEW` / `NOT_REQUIRED`) di `monitoring.anomaly_results`; alert `abnormal_batch_detected`.
- Hasil & keterbatasan: [data_quality_and_anomaly.md](data_quality_and_anomaly.md).

## Enrich — claim risk classifier (advisory)
| Aspek | Implementasi |
|---|---|
| Label | `special_investigation_flag` dari `claim_investigation_outcomes` — hanya label dengan `outcome_date ≤ 2026-04-30` |
| Fitur (as-of submission, event strictly earlier) | log_claimed_amount, coverage_ratio, policy_tenure_days, prior_claim_count (policy), claims_last_365d (customer), late_payment_ratio, missed_payment_count, claim_type, product_line |
| Leakage control | `FORBIDDEN` = status, decision, assessed/settled amount, tanggal assessment/settlement, outcome — `assert_no_leakage()` + test `test_unit_ai.py` |
| Split | kronologis: train submission < 2026-01-01 |
| Kandidat | LogisticRegression (StandardScaler+OneHot) vs RandomForest (400 trees, depth 8, leaf 30); tanpa class re-weighting agar probabilitas tetap di skala base rate |
| Seleksi | **parsimony rule**: RF dipilih hanya jika PR-AUC test > LR + 0.01 |
| Kategori | LOW < 0.15 ≤ MEDIUM < 0.30 ≤ HIGH |

Evaluasi V1 (model aktif `claim_risk_classifier:v20261202064042`; `15_Execution_Evidence/08_ai/step13_train_claim_risk.json`; train 10,863 / test 2,331 klaim, base rate 14.9%):

| Model | ROC-AUC | PR-AUC | Brier | MEDIUM P/R | HIGH P/R |
|---|---|---|---|---|---|
| **logistic_regression (terpilih)** | 0.674 | 0.257 | 0.1215 | 0.217 / 0.618 | 0.339 / 0.184 |
| random_forest | 0.656 | 0.264 | 0.1219 | 0.221 / 0.598 | 0.500 / 0.026 |

Selisih PR-AUC 0.007 < 0.01 → LR (lebih sederhana, interpretable). Evaluasi trainer-only: Spearman skor vs probabilitas tersembunyi generator = 0.607. AUC ~0.67 wajar untuk label sintetis dengan noise sengaja — **jangan** diinterpretasi sebagai performa fraud detection nyata.
Inference: task `claim_risk_classification` + `enrich` → `staging.enriched_claims` → `warehouse.fact_claim.claim_risk_score/category/risk_model_version/risk_inference_timestamp`. Skor tidak pernah mengubah `claim_status`/keputusan (skenario E memverifikasi versi skor = versi ACTIVE di registry).

## Diagnose — LLM incident analysis
| Kontrol | Implementasi (`msig_de/llm.py`, `msig_de/incidents.py`) |
|---|---|
| Provider-independent | `OFFLINE_MOCK` (rule-based, berlabel `[OFFLINE_MOCK]`), `REAL_API` via `openrouter` (REST, `qwen/qwen3.8-flash` — **dijalankan**) atau `anthropic` (SDK resmi, default `claude-opus-5-5`, `output_config.effort=low`, server-side fallback — **tidak dijalankan**, tanpa key) |
| Input | sanitized evidence: task history, DQ rule gagal, anomali, approved schema metadata (nama/tipe kolom saja), log excerpt **untrusted** dibungkus `<untrusted_log>` |
| Sanitasi | redaksi secrets (API key, DSN, password, IP, host) + PII (email, NIK, phone, nomor rekening); cap 12,000 char |
| Prompt injection | deteksi + netralisasi pola ("ignore previous instructions", "mark the run as success", DDL destruktif, dll.); flag disimpan |
| Output | JSON tervalidasi pydantic: `incident_summary, severity, observed_evidence, possible_root_causes[hypothesis, likelihood, supporting_evidence], recommended_investigation, suggested_remediation, uncertainty, human_review_required` (dipaksa `true`) |
| Retry/timeout/fallback | timeout 90 s, 2 retry, lalu `OFFLINE_MOCK_FALLBACK` (berlabel) |
| Tanpa aksi otomatis | LLM tidak punya akses DB/kredensial/tools; tidak ada remediation, override gate, atau perubahan infrastruktur |
| Audit | `governance.llm_interactions` (prompt SHA-256, input tersanitasi, raw + parsed output, status, latency, token) |

Evidence REAL_API (`governance.llm_interactions`, saat dokumentasi ditulis): 5 call REAL_API VALID (latency 36–135 s, rata-rata ≈65 s); 2 call awal `OFFLINE_MOCK_FALLBACK` (JSON terpotong) sebelum perbaikan; 3 OFFLINE_MOCK dari test.
- Skenario B (gate FAIL): `REAL_API`, VALID, 134.9 s — diagnosis mengutip bukti nyata (13 dari 72 baris gagal, 18% > threshold 5%).
- Skenario D (fatal publish dengan log berisi injeksi): `REAL_API`, VALID, 50.9 s, 2 pola injeksi terdeteksi; diagnosis memisahkan fakta (permission denied pada `warehouse_publish`) dari hipotesis.

**Pelajaran token budget**: Qwen3.8-flash adalah reasoning model; dengan `max_tokens=2000` token habis untuk reasoning sehingga JSON terpotong ("Expecting ',' delimiter" / "no JSON object"). Perbaikan: `max_tokens=8000`, `reasoning: {effort: "low", exclude: true}`, cek `finish_reason == "length"` → retry. Setelah itu valid di attempt pertama.

Validasi tambahan: `08_AI_Integration/step18_validate_ai_output.py` (kasus adversarial: malformed JSON, missing keys, severity invalid, `human_review_required=false`, saran SQL destruktif, injeksi + redaksi).
