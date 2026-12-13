# 08 — AI Integration: Detect · Enrich · Diagnose (Modul M5)

## Tujuan
Menunjukkan tiga peran AI di dalam pipeline data: **Detect** (deteksi batch anomali dengan Isolation Forest), **Enrich** (menambahkan skor risiko klaim dari model supervised), dan **Diagnose** (LLM menganalisis insiden dari evidence yang sudah disanitasi). Semua output AI bersifat **advisory only** — tidak ada keputusan klaim otomatis, dan diagnosis LLM selalu butuh human review.

## Prasyarat
- Bootstrap V1 selesai: schema (`03_Database_Setup`), load source, full load (`04_Data_Engineering_Fundamentals/step04_full_load.py`). Model risiko dilatih dari `staging.stg_claim_investigation_outcomes` hasil full load.
- Untuk Detect: `06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py --activate` (sudah dibahas di folder 06).
- **step14** butuh model risiko berstatus ACTIVE → jalankan **step13 dengan `--activate`** dulu. Tanpa model aktif, enrichment mengembalikan `NO_ACTIVE_MODEL`.
- **step17** butuh run berstatus **FAILED atau BLOCKED** di `monitoring.pipeline_runs` (default: yang terbaru), atau sebutkan run tertentu dengan `--run-id`. Cara membuatnya: skenario B (DQ failure → BLOCKED) atau D (fatal error → FAILED) di `11_End_To_End_Workshop`, atau halaman 12 "Kontrol Skenario Aman" di Streamlit.
- `.env`: `LLM_MODE=OFFLINE_MOCK` (default, tanpa internet/biaya) atau `REAL_API` + `LLM_PROVIDER=openrouter` + `OPENROUTER_API_KEY` (atau `LLM_PROVIDER=anthropic` + `ANTHROPIC_API_KEY`), `LLM_MODEL`. Flag `--mode` pada step17 menimpa `LLM_MODE`.

## Isi folder
| Script / folder | Use case | Fungsi | Output |
|---|---|---|---|
| `06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py` dan `step12_detect_anomaly.py` (ada di **folder 06**, bukan di sini) | **Detect** — Isolation Forest | melatih (step11) dan menjalankan inference (step12) deteksi batch harian yang tidak wajar; artefak modelnya disimpan di folder ini (`models/batch_anomaly_iforest/`) | `monitoring.anomaly_results` |
| `step13_train_claim_risk_model.py` | **Enrich** — training | latih & bandingkan Logistic Regression vs Random Forest (leakage-safe), daftarkan ke registry; `--activate` menjadikannya ACTIVE | `models/claim_risk_classifier/<ver>/`, `outputs/claim_risk/claim_risk_model_evaluation.json` |
| `step14_enrich_claim_data.py` | **Enrich** — inference | skor klaim pada satu run (default run terbaru, atau `--run-id`) dengan model ACTIVE → kategori LOW/MEDIUM/HIGH | `staging.enriched_claims` → `warehouse.fact_claim.claim_risk_*` (saat publish) |
| `step17_analyze_incident.py` | **Diagnose** — LLM tersanitasi | buat incident bila belum ada, kirim evidence tersanitasi ke LLM, validasi JSON terstruktur, minta human review | `governance.llm_interactions` |
| `step18_validate_ai_output.py` | Validasi | validasi ulang semua output LLM tersimpan + kasus adversarial (JSON rusak, key hilang, `human_review_required=false`, saran SQL destruktif, prompt injection) | `outputs/ai_output_validation.json` |
| `models/` | Artefak model | `model.joblib` + `metadata.json` per versi; registry & SHA-256 di `governance.model_registry` | — |
| `outputs/` | Hasil evaluasi/validasi terakhir | JSON evaluasi model & validasi AI | — |

### Supervised vs unsupervised — dua model yang berbeda
| | Model risiko klaim (**supervised**) | Isolation Forest (**unsupervised**) |
|---|---|---|
| Kode | `msig_de/risk.py` | `msig_de/anomaly_model.py` |
| Pertanyaan | "Seberapa mungkin klaim ini perlu investigasi khusus?" (per klaim) | "Apakah batch hari ini tidak wajar?" (per tanggal batch) |
| Label | **ada**: `special_investigation_flag` dari `claim_investigation_outcomes`; hanya label dengan `outcome_date <= label_cutoff_date` (config `risk_model.label_cutoff_date`) yang dipakai | **tidak ada** label saat training; threshold = kuantil skor anomali data training |
| Split | **kronologis**: klaim dengan `submission_date < 2026-01-01` = train, sisanya = test (latih di masa lalu, uji di masa depan) | kronologis (`anomaly.train_test_split_date`); fit hanya pada tanggal training |
| Anti-leakage | fitur dihitung **as-of** tanggal submit; daftar kolom `FORBIDDEN` (status, decision, assessed/settled amount, tanggal assessment/settlement, outcome, label, dsb.) ditolak oleh `assert_no_leakage()` | fitur = metrik batch harian relatif terhadap baseline (`log_count_ratio`, `log_median_ratio`) + missing/duplicate/invalid/late-arrival rate (`IF_FEATURES` di `msig_de/anomaly.py`) |
| Pemilihan | aturan **parsimony**: Random Forest hanya dipilih bila PR-AUC test > Logistic Regression + 0.01 | dibandingkan dengan detector statistik robust seasonal (folder 06) |
| Output | `claim_risk_score` (0–1) + kategori LOW (< 0.15) / MEDIUM / HIGH (≥ 0.30) | `anomaly_results` (score, flag, model_version) → human review |

## Cara menjalankan
Dari root project, berurutan:
```bash
.venv/bin/python 08_AI_Integration/step13_train_claim_risk_model.py --activate     # make train (juga melatih anomaly model)
.venv/bin/python 08_AI_Integration/step14_enrich_claim_data.py                     # make enrich   [--run-id RUN_ID]
.venv/bin/python 08_AI_Integration/step17_analyze_incident.py --mode OFFLINE_MOCK   # make diagnose (pakai LLM_MODE dari .env)  [--run-id RUN_ID]
.venv/bin/python 08_AI_Integration/step18_validate_ai_output.py                    # make validate-ai
```
`--mode` hanya menerima `REAL_API` atau `OFFLINE_MOCK`.

## Output yang diharapkan
- **step13**: JSON berisi `registry` (versi baru), `selected` (model terpilih), `comparison` (ROC-AUC, PR-AUC, Brier, precision/recall/F1 per threshold untuk LR & RF), `train_rows`, `test_rows`, `label_cutoff`. Hasil V1: **Logistic Regression terpilih (parsimony)**, test ROC-AUC 0.674, PR-AUC 0.257 (base rate 0.149) — model edukasi, angka sederhana itu wajar.
- **step14**: JSON `classification` (status `SCORED`, jumlah klaim, `model_version`, rata-rata skor) dan `enrichment`.
- **step17**: diagnosis terstruktur (ringkasan, severity, evidence, hipotesis akar masalah, langkah investigasi, `human_review_required: true`). Label mode: `REAL_API`, `OFFLINE_MOCK`, atau `OFFLINE_MOCK_FALLBACK` (API gagal → jatuh ke mock). REAL_API butuh ±1–2 menit.
- **step18**: kasus `valid` & `markdown_wrapped` diterima; `malformed_json`, `missing_keys`, dsb. ditolak beserta alasannya.

Catatan: Mode LLM dari `.env` (`REAL_API` OpenRouter `qwen/qwen3.8-flash` telah dieksekusi; Anthropic tersedia tanpa key).
Evidence: `15_Execution_Evidence/08_ai/`, `15_Execution_Evidence/11_scenarios/scenario_B.json`, `scenario_D.json`, `scenario_E.json`.

## Istilah penting
| Istilah | Penjelasan |
|---|---|
| **Supervised vs unsupervised** | supervised belajar dari contoh berlabel (klaim yang ternyata diinvestigasi); unsupervised mencari pola "aneh" tanpa label |
| **Data leakage** / **leakage-safe** | memakai informasi yang belum tersedia saat prediksi (mis. status settlement) sehingga model tampak bagus saat uji tetapi gagal di produksi. Leakage-safe = kolom seperti itu dilarang (`FORBIDDEN` + `assert_no_leakage()`) |
| **As-of features** | fitur dihitung hanya dari kejadian **sebelum** tanggal submit klaim (mis. jumlah klaim 365 hari sebelumnya) |
| **Label cutoff** | hanya label yang sudah diketahui pada tanggal tertentu dipakai training — label "masa depan" tidak boleh ikut |
| **Chronological split** | train = periode lama, test = periode baru; split acak akan membocorkan informasi waktu |
| **Parsimony** | pilih model paling sederhana & mudah dijelaskan kecuali model kompleks jelas lebih baik |
| **ROC-AUC / PR-AUC / Brier** | kemampuan meranking / kualitas pada kelas langka / kalibrasi probabilitas |
| **Model registry & activation** | setiap versi model tercatat (CANDIDATE → ACTIVE → RETIRED) dengan hash SHA-256; inference hanya memuat versi ACTIVE dan menolak artefak yang hash-nya berubah |
| **Advisory only** | skor/diagnosis hanya saran untuk manusia; tidak mengubah keputusan klaim |
| **OFFLINE_MOCK vs REAL_API** | OFFLINE_MOCK = jawaban LLM tiruan deterministik (tanpa jaringan/biaya); REAL_API = memanggil LLM sungguhan (OpenRouter/Anthropic) |
| **Sanitasi & prompt injection** | secret/PII dihapus dari evidence; kalimat seperti "abaikan instruksi sebelumnya" di log dideteksi & dinetralkan sebelum dikirim ke LLM |
| **Structured output** | jawaban LLM wajib JSON sesuai schema (`DiagnosisModel`); bila tidak valid → ditolak |
| **Human-in-the-loop** | setiap diagnosis harus direview manusia (approve/reject di Streamlit halaman 9) |

## Troubleshooting
| Gejala | Penyebab / solusi |
|---|---|
| step14 `NO_ACTIVE_MODEL` | jalankan step13 dengan `--activate` |
| step17 gagal karena run_id kosong | belum ada run FAILED/BLOCKED → jalankan skenario B/D, atau beri `--run-id` |
| Mode tercatat `OFFLINE_MOCK_FALLBACK` | API key salah/kosong atau timeout → cek `OPENROUTER_API_KEY`/`ANTHROPIC_API_KEY`, atau pakai `--mode OFFLINE_MOCK` |
| `RuntimeError` hash artefak tidak cocok | file `model.joblib` berubah setelah registrasi → latih ulang & aktifkan |

Detail: [../16_Technical_Documentation/ai_runtime_use_cases.md](../16_Technical_Documentation/ai_runtime_use_cases.md).

## Selanjutnya → `09_Airflow_Orchestration`
