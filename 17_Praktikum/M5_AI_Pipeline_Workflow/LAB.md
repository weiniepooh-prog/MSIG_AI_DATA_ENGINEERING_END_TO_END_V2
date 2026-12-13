# M5 — AI in Data Pipeline & Workflow
[← Panduan utama](../README.md) · [← Modul sebelumnya (M4)](../M4_Pipeline_Reliability/LAB.md) · [Modul berikutnya (M6) →](../M6_Governance_Security/LAB.md)

> **Estimasi waktu:** ±90 menit · **Tingkat kesulitan:** menengah · **Prerequisite:** M1, M3 (model anomali ACTIVE), M4 · **Hasil akhir:** *AI-enhanced workflow* — pipeline dengan Detect, Enrich, Diagnose, guardrail, dan human review; Jalur Lengkap menambah DAG Airflow buatan sendiri.

## 1. Gambaran Umum

Pipeline klaim dari M1–M4 sudah memindahkan, memeriksa, dan memantau data. Modul ini menambahkan AI di **tiga titik
yang tepat**, tanpa memberi AI wewenang mengambil keputusan:

- **Detect** — model anomali menilai apakah *batch harian* terlihat tidak biasa.
- **Enrich** — model risiko memberi skor prioritas pada *setiap klaim* yang sudah lolos Quality Gate.
- **Diagnose** — LLM membaca bukti insiden yang sudah disanitasi dan menulis *hipotesis* penyebab untuk direview manusia.

**Business problem:** tim klaim ingin tahu klaim mana yang perlu diperiksa lebih dulu, dan tim data ingin insiden
pipeline cepat dianalisis. Keduanya boleh dibantu AI, tetapi keputusan klaim dan perbaikan data tetap di tangan manusia.

## 2. Tujuan Pembelajaran

1. Menjelaskan posisi Detect (sebelum gate), Enrich (setelah gate), dan Diagnose (saat gagal), serta alasannya.
2. Membedakan training vs inference dan menemukan artefak model serta jejaknya di registry.
3. Menelusuri alur insiden AI dari kegagalan sampai rerun aman.
4. Memperlakukan output LLM sebagai teks tidak terpercaya: validasi skema, tolak saran destruktif, wajib review.
5. Membedakan DAG, pipeline, task, dan service; menjelaskan retry, `NO_RETRY`, dan kapan watermark di-commit.

## 3. Konsep Dasar

**Detect vs Enrich: kenapa beda posisi.**

| | Detect (anomaly) | Enrich (risk scoring) |
|---|---|---|
| Level | **Batch** harian (agregat volume, nominal, rasio) | **Klaim** satu per satu |
| Task | `batch_metrics` → `anomaly_inference` | `claim_risk_classification` → `enrich` |
| Posisi | **Sebelum** `quality_gate` | **Setelah** `quality_gate` (hanya bila PASS / PASS_WITH_WARNINGS) |
| Alasan | Skor anomali menjadi bukti tambahan saat gate dan saat diagnosis insiden | Hanya data valid yang diberi skor; skor dari data rusak menyesatkan |
| Memblokir? | Tidak. Memicu alert `abnormal_batch_detected` dan review (Streamlit halaman 7) | Tidak. Skor hanya saran (`advisory_only`) |
| Disimpan di | `monitoring.anomaly_results` | `staging.enriched_claims` → `warehouse.fact_claim` |

Anomali ≠ fraud, dan skor risiko tinggi ≠ klaim ditolak. Keduanya hanya menentukan apa yang dilihat manusia lebih dulu.

**Training vs inference.** *Training* = membuat model dari data historis; jarang dilakukan (manual dengan `step13`,
atau DAG `msig_05_model_training`; kandidat baru tidak otomatis aktif). *Inference* = memakai model ACTIVE untuk
memberi skor data baru; terjadi di setiap run pipeline (`anomaly_inference`, `claim_risk_classification`).

**Model artifact.** File model hasil training beserta metadatanya:
`08_AI_Integration/models/<model_name>/<version>/model.joblib` + `metadata.json`. Setiap versi dicatat di
`governance.model_registry` (hash SHA-256, metrik, status). Hanya satu versi berstatus `ACTIVE` per model, dan
setiap skor di `warehouse.fact_claim` menyimpan `risk_model_version` sehingga bisa dilacak.

**Alur insiden AI (Diagnose).**

```mermaid
flowchart LR
    F[Kegagalan: gate FAIL atau task error] --> E[create_incident: kumpulkan evidence]
    E --> S[Sanitize: redaksi PII/secret, netralkan prompt injection]
    S --> L[LLM atau OFFLINE_MOCK]
    L --> V[Validasi JSON + skema]
    V --> H[Human review]
    H --> R[Remediation oleh manusia]
    R --> X[Safe rerun]
```

Evidence (status task, rule DQ yang gagal, anomali, metadata kolom tanpa nilai) disimpan di `monitoring.incidents`.
Diagnosis disimpan di `governance.llm_interactions` (input tersanitasi, hash prompt, output mentah, status validasi).
Antrean keputusan ada di `governance.human_review`, dan manusia memutuskan di **Streamlit halaman 9
"Incident & Human Review"**.

**OFFLINE_MOCK vs REAL_API.** `LLM_MODE` di `.env` (default `OFFLINE_MOCK`). `OFFLINE_MOCK` adalah aturan keyword,
**bukan LLM**, dan selalu berlabel `[OFFLINE_MOCK]`. `REAL_API` memanggil provider (`LLM_PROVIDER=openrouter` atau
`anthropic`) dengan API key dari `.env`. Trainer dapat membagikan **key OpenRouter per peserta dengan batas kredit**.
Simpan hanya di `.env` (sudah di-*gitignore*); jangan pernah di-commit, ditempel ke chat, atau dimasukkan ke file lain.
Bila REAL_API gagal 3 kali atau output tidak valid, sistem memakai mock dan mencatat mode `OFFLINE_MOCK_FALLBACK`.

**Kenapa output LLM bisa salah, dan kenapa LLM tanpa akses tulis.** LLM menyusun teks yang *terdengar* masuk akal,
bukan fakta. Contoh nyata di proyek ini: diagnosis REAL_API untuk skenario B salah membaca jumlah baris dan status
task, padahal evidence-nya benar. Aturan keyword di mock pun pernah keliru: versi lama menulis "masalah data-quality
sistemik" untuk run yang gagal di `warehouse_publish` karena izin (diperbaiki 2026-12-13; lihat Bab 20.6 di
`16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md`). Karena itu LLM **tidak punya tool, koneksi DB, maupun credential**; ia hanya menghasilkan
saran. Bila LLM boleh menulis ke DB, satu hipotesis keliru atau satu *prompt injection* di log bisa menghapus data.

**DAG vs pipeline vs task vs service.**

| Istilah | Di proyek ini |
|---|---|
| Pipeline | Logika bisnis 19 task di `msig_de/pipeline.py` (bisa dijalankan tanpa Airflow) |
| Task | Satu langkah, mis. `quality_gate`; dijalankan dengan `python -m msig_de.pipeline task <task_id> --run-id <id>` |
| DAG | Definisi urutan, branch, retry, dan jadwal di Airflow, mis. `msig_04_main_ai_pipeline` (harian) |
| Service | Program yang hidup terus: Airflow scheduler/webserver, exporter, Prometheus, Grafana, Streamlit |

Airflow memanggil pipeline lewat `BashOperator` yang dibuat `pipeline_task()` di
`09_Airflow_Orchestration/dags/msig_common.py`, jadi logika identik dengan runner Python.

**Retry dan `NO_RETRY`.** Ada dua lapis: (1) di dalam `msig_de`, error transient di-retry dengan backoff sampai
`pipeline.retry.max_attempts` (3); (2) Airflow mengulang proses task yang gagal (`retries: 1` di `DEFAULT_ARGS`).
Task yang mengubah state penting — `quality_gate`, `warehouse_publish`, `reconciliation`, `commit_watermark`,
`schema_validation` — ada di `NO_RETRY` sehingga di dalam `msig_de` hanya dicoba sekali.

**Watermark commit setelah reconciliation.** `incremental_extract` hanya *mengusulkan* watermark
(`monitoring.watermark_pending`). `commit_watermark` memindahkannya ke `monitoring.watermarks` **hanya bila**
`warehouse_publish` dan `reconciliation` run itu SUCCESS. Run yang diblok atau gagal tidak memajukan watermark,
sehingga run berikutnya otomatis mengambil batch yang sama (*safe rerun*).

## 4. Posisi dalam End-to-End Pipeline

```mermaid
flowchart LR
    T[transform] --> BM[batch_metrics] --> AN[anomaly_inference DETECT]
    T --> PR[profile + great_expectations]
    AN --> G{quality_gate}
    PR --> G
    G -->|PASS / WARN| RC[claim_risk_classification + enrich ENRICH]
    RC --> P[warehouse_publish] --> REC[reconciliation] --> W[commit_watermark]
    G -->|FAIL| Q[quarantine_batch] --> I[create_incident] --> D[llm_diagnosis DIAGNOSE] --> HR[human_review] --> N[notify]
    classDef ai fill:#ffe9b3,stroke:#b07d00;
    class AN,RC,D ai;
```

## 5. Prerequisite

- [ ] venv aktif dan command dijalankan dari root proyek.
- [ ] M3 selesai: model anomali ACTIVE (`python 17_Praktikum/cek.py M3`).
- [ ] M4 selesai (pemahaman rerun aman dan monitoring).
- [ ] Jalur Lengkap saja: Airflow terpasang dan ter-*init* (`.venv-airflow`, lihat [PERSIAPAN](../00_Persiapan/PERSIAPAN.md)).

Cek model yang sedang ACTIVE (read-only):

```bash
python -c "from msig_de.db import read_sql; print(read_sql(\"SELECT model_name, model_version, status FROM governance.model_registry WHERE status = 'ACTIVE'\"))"
```

> **Expected output:** minimal baris `batch_anomaly_iforest ... ACTIVE`. Baris `claim_risk_classifier` baru muncul setelah M5.1.

## 6. Daftar File yang Digunakan

| File | Fungsi | Tindakan peserta |
|---|---|---|
| [step13_train_claim_risk_model.py](../../08_AI_Integration/step13_train_claim_risk_model.py) | Training model risiko klaim | RUN |
| [step14_enrich_claim_data.py](../../08_AI_Integration/step14_enrich_claim_data.py) | Inference + enrichment run terakhir | RUN |
| [step17_analyze_incident.py](../../08_AI_Integration/step17_analyze_incident.py) | Diagnosis insiden (mock / REAL_API) | RUN |
| [step18_validate_ai_output.py](../../08_AI_Integration/step18_validate_ai_output.py) | Uji guardrail terhadap output rusak | RUN |
| [step05_incremental_load.py](../../04_Data_Engineering_Fundamentals/step05_incremental_load.py) | Simulasi hari bisnis + run pipeline | RUN |
| [perbaiki_upstream.sql](perbaiki_upstream.sql) | Simulasi perbaikan feed di sistem sumber | RUN |
| [latihan/m5_validasi_llm.py](latihan/m5_validasi_llm.py) | Guardrail output LLM | EDIT |
| [latihan/dags/m5_dag_latihan.py](latihan/dags/m5_dag_latihan.py) | DAG AI-enhanced (Jalur Lengkap) | EDIT |
| [msig_de/llm.py](../../msig_de/llm.py) | `diagnose()`, `validate_output()`, `DiagnosisModel` | READ |
| [msig_de/incidents.py](../../msig_de/incidents.py) | Evidence, insiden, human review, notifikasi | READ |
| [msig_de/risk.py](../../msig_de/risk.py) | Fitur as-of, training, scoring | REFERENCE |
| [msig_de/pipeline.py](../../msig_de/pipeline.py) | Urutan task, `NO_RETRY`, `gate_branch` | REFERENCE |
| [dag_04_main_ai_pipeline.py](../../09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py) | DAG produksi pembanding | REFERENCE |
| [msig_common.py](../../09_Airflow_Orchestration/dags/msig_common.py) | `pipeline_task()`, `gate_decision()`, `DEFAULT_ARGS` | DO NOT EDIT |
| [cek.py](../cek.py) | Pemeriksa otomatis | VALIDATE |

## 7. Urutan Latihan

| Exercise ID | Judul | Aktivitas | Estimasi |
|---|---|---|---|
| M5.1 | Training model risiko klaim | RUN, OBSERVE | 10 menit |
| M5.2 | Pipeline dengan Detect + Enrich | RUN, OBSERVE | 10 menit |
| M5.3 | Guardrail output LLM | EDIT, VALIDATE | 20 menit |
| M5.4 | Siklus insiden: blok → diagnosis → review → rerun aman | RUN, OBSERVE, REVIEW | 30 menit |
| M5.5 | [Jalur Lengkap] DAG AI-enhanced buatan sendiri | EDIT, RUN, VALIDATE | 20 menit |


### M5.1 — Training model risiko klaim

#### A. Tujuan
Melatih dan mengaktifkan model risiko klaim, lalu membaca metriknya dengan kritis.

#### B. Business Scenario
Tim klaim ingin daftar prioritas pemeriksaan. Model hanya boleh memakai informasi yang sudah diketahui saat klaim masuk.

#### C. Informasi Pengerjaan

| Item | Nilai |
|---|---|
| Estimasi waktu | 10 menit |
| Jenis aktivitas | RUN, OBSERVE |
| Working directory | root proyek |
| File yang dibuka | `msig_de/risk.py` (opsional) |
| File yang diedit | — |
| File yang dijalankan | `08_AI_Integration/step13_train_claim_risk_model.py` |
| Database impact | Write (`governance.model_registry`; `--activate` mengubah versi ACTIVE) |
| Required service | PostgreSQL |
| Expected result | Versi model baru tercatat dan ACTIVE; file artefak dan JSON evaluasi terbentuk |

#### D. Kondisi Awal
Warehouse sudah terisi (M1). Belum tentu ada model risiko ACTIVE.

#### E. Langkah Pengerjaan

##### Langkah 1 — Buka file
Tidak ada file yang diedit. Buka `msig_de/risk.py` fungsi `train()` bila ingin melihat detailnya.

##### Langkah 2 — Pahami code yang tersedia
- Label: `special_investigation_flag`. Fitur dihitung *as-of* tanggal klaim; kolom hasil investigasi ada di daftar
  `FORBIDDEN` dan diperiksa `assert_no_leakage()` (mencegah *data leakage*, yaitu model "mengintip" jawaban).
- Split kronologis: klaim sebelum 2026-01-01 untuk training, sisanya untuk test; label yang dipakai hanya yang
  diketahui sampai 2026-04-30.
- Logistic Regression dibandingkan Random Forest; Random Forest hanya dipilih bila PR-AUC test lebih baik > 0,01
  (*parsimony*: model sederhana lebih mudah dijelaskan).

##### Langkah 3 — Lengkapi latihan
Tidak ada kode yang dilengkapi.

##### Langkah 4 — Jalankan program
Melatih model, menyimpan artefak, mencatat ke registry, dan mengaktifkannya.

> **Perhatian:** menulis ke database (`governance.model_registry`) dan membuat folder artefak baru.

```bash
python 08_AI_Integration/step13_train_claim_risk_model.py --activate
```

##### Langkah 5 — Amati hasil

> **Expected output** (cuplikan, contoh — angka Anda akan berbeda):

```text
"selected": "logistic_regression",
"comparison": {"logistic_regression": {"test": {"roc_auc": 0.6661, "pr_auc": 0.2639, ...}},
               "random_forest": {"test": {"roc_auc": 0.6511, "pr_auc": 0.245, ...}}},
"train_rows": 11028, "test_rows": 1938, "label_cutoff": "2026-04-30"
```

Cari juga `registry.model_version`, `registry.artifact`, dan `registry.sha256`, lalu buka folder
`08_AI_Integration/models/claim_risk_classifier/<model_version>/`.

##### Langkah 6 — Interpretasikan hasil
ROC-AUC sekitar 0,65–0,67 artinya **lemah-sedang**: lebih baik dari tebakan acak, jauh dari sempurna. Itu sebabnya
skor hanya dipakai untuk **prioritas**, tidak untuk menyetujui atau menolak klaim.

##### Langkah 7 — Validasi hasil
Validasi dilakukan bersama di akhir M5.2 (`cek.py M5`, baris "Model risiko klaim dilatih & ACTIVE").

##### Langkah 8 — Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| Error koneksi DB | PostgreSQL mati / `.env` salah | `python 17_Praktikum/00_Persiapan/cek_lingkungan.py` | Nyalakan PostgreSQL, perbaiki `.env` |
| Model terlatih tetapi tidak ACTIVE | Lupa `--activate` | Query prerequisite di bagian 5 | Jalankan ulang dengan `--activate` |

##### Langkah 9 — Pertanyaan Pemahaman
1. Kenapa split kronologis lebih jujur daripada split acak untuk data klaim?
2. Apa yang terjadi pada metrik bila `claim_status` dipakai sebagai fitur?

##### Langkah 10 — Completion Checklist
- [ ] Model `claim_risk_classifier` versi baru ACTIVE.
- [ ] Saya tahu lokasi `model.joblib` dan arti `sha256`.

##### Langkah 11 — Lanjutkan ke Exercise Berikutnya
Lanjut ke M5.2.

### M5.2 — Pipeline dengan Detect + Enrich

#### A. Tujuan
Menjalankan satu hari bisnis dan melihat skor anomali batch serta skor risiko klaim tercatat.

#### B. Business Scenario
Pagi hari, batch klaim kemarin masuk. Batch dinilai anomali atau tidak, lalu klaim valid diberi skor prioritas.

#### C. Informasi Pengerjaan

| Item | Nilai |
|---|---|
| Estimasi waktu | 10 menit |
| Jenis aktivitas | RUN, OBSERVE |
| Working directory | root proyek |
| File yang dibuka | — |
| File yang diedit | — |
| File yang dijalankan | `step05_incremental_load.py`, `step14_enrich_claim_data.py` |
| Database impact | Write (source + staging + warehouse + monitoring) |
| Required service | PostgreSQL |
| Expected result | Run `SUCCESS`; klaim baru di `warehouse.fact_claim` punya `claim_risk_score` |

#### D. Kondisi Awal
M5.1 selesai (ada model risiko ACTIVE).

#### E. Langkah Pengerjaan

##### Langkah 1 — Buka file
Tidak ada file yang diedit.

##### Langkah 2 — Pahami code yang tersedia
`step05 --simulate 1` menambah satu hari aktivitas di schema `source`, lalu menjalankan seluruh pipeline. Pipeline
sudah memanggil `claim_risk_classification` dan `enrich`. `step14` menjalankan dua task itu lagi untuk run terakhir
agar hasilnya terlihat jelas di terminal.

##### Langkah 3 — Lengkapi latihan
Tidak ada kode yang dilengkapi.

##### Langkah 4 — Jalankan program

> **Perhatian:** keduanya menulis ke database.

```bash
python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1
python 08_AI_Integration/step14_enrich_claim_data.py
```

##### Langkah 5 — Amati hasil

> **Expected output** (`step14`, contoh — angka Anda akan berbeda):

```text
"classification": {"status": "SCORED", "scored": 75, "model_version": "v2026...", "mean_score": 0.17, ...},
"enrichment": {"status": "ENRICHED", "rows_out": 75, "category_distribution": {"LOW": 40, "MEDIUM": 26, "HIGH": 9}, "advisory_only": true}
```

Kategori dari `config.yaml` › `risk_model.thresholds`: skor < 0,15 = LOW, ≥ 0,30 = HIGH, di antaranya MEDIUM.

##### Langkah 6 — Interpretasikan hasil
Setiap klaim yang dipublikasikan membawa `claim_risk_score`, `claim_risk_category`, `risk_model_version`, dan
`risk_inference_timestamp`, sehingga selalu bisa dijawab "model versi berapa yang memberi skor ini, dan kapan".

##### Langkah 7 — Validasi hasil

```bash
python 17_Praktikum/cek.py M5
```

> **Expected output:** `✅ Model risiko klaim dilatih & ACTIVE` dan `✅ Enrich: klaim punya skor risiko di warehouse`.
> Baris M5.3 masih gagal (belum dikerjakan) — itu normal.

##### Langkah 8 — Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| `"status": "NO_ACTIVE_MODEL"` | Model belum diaktifkan | Query prerequisite bagian 5 | Ulangi M5.1 dengan `--activate` |
| `"status": "NO_CLAIMS"` | Run terakhir tidak membawa klaim baru | Lihat `run` di output `step05` | Jalankan `step05 --simulate 1` lagi |
| Run `BLOCKED` | Masih ada batch rusak dari percobaan sebelumnya | `monitoring.pipeline_runs` kolom `gate_decision` | Selesaikan M5.4 Langkah 4c (perbaikan sumber) |

##### Langkah 9 — Pertanyaan Pemahaman
1. Kenapa skor risiko tidak dihitung untuk batch yang gate-nya FAIL?
2. Apa gunanya menyimpan `risk_model_version` di setiap baris fakta?

##### Langkah 10 — Completion Checklist
- [ ] Run `SUCCESS` dan `step14` menunjukkan `ENRICHED`.
- [ ] Dua baris cek di Langkah 7 lulus.

##### Langkah 11 — Lanjutkan ke Exercise Berikutnya
Lanjut ke M5.3.

### M5.3 — Guardrail output LLM

#### A. Tujuan
Menulis validator yang menolak output LLM yang rusak atau berbahaya, dan memaksa human review.

#### B. Business Scenario
LLM kadang membalas dengan kalimat pengantar, field hilang, nilai di luar domain, atau menyarankan `DROP TABLE`.
Output seperti itu tidak boleh masuk antrean review apa adanya, dan pipeline tidak boleh crash karenanya.

#### C. Informasi Pengerjaan

| Item | Nilai |
|---|---|
| Estimasi waktu | 20 menit |
| Jenis aktivitas | EDIT, VALIDATE |
| Working directory | root proyek |
| File yang dibuka | `latihan/m5_validasi_llm.py`, `msig_de/llm.py` (pembanding) |
| File yang diedit | `latihan/m5_validasi_llm.py` |
| File yang dijalankan | `17_Praktikum/cek.py`, `08_AI_Integration/step18_validate_ai_output.py` |
| Database impact | None (`cek.py` bagian M5.3); `step18` hanya membaca DB dan menulis file JSON |
| Required service | Tidak ada (PostgreSQL untuk `step18`) |
| Expected result | 7 baris "Latihan M5.3" lulus |

#### D. Kondisi Awal
Fungsi `validasi_diagnosis` masih naif: `json.loads(raw)` lalu menerima apa saja, sehingga crash pada teks non-JSON.

#### E. Langkah Pengerjaan

##### Langkah 1 — Buka file
Buka [latihan/m5_validasi_llm.py](latihan/m5_validasi_llm.py).

##### Langkah 2 — Pahami code yang tersedia
- `Diagnosis` — skema Pydantic: field wajib, `severity` hanya LOW/MEDIUM/HIGH/CRITICAL, list tidak boleh kosong.
- `SQL_DESTRUKTIF` — regex untuk DROP TABLE, TRUNCATE, DELETE FROM, GRANT ALL.
- Bandingkan dengan `validate_output()` dan `_extract_json()` di `msig_de/llm.py`.

##### Langkah 3 — Lengkapi latihan
Kerjakan `TODO M5.3-01` s.d. `TODO M5.3-04` di dalam `validasi_diagnosis(raw)`.

- **Input:** `raw` berupa string apa pun (termasuk kosong atau None).
- **Return:** `(dict, catatan)` bila diterima; `(None, [alasan])` bila ditolak.
- **Constraint:** tidak boleh raise; jangan ubah nama fungsi, signature, `Diagnosis`, dan `SQL_DESTRUKTIF`.

<details><summary>Hint 1</summary>

Kerjakan bertahap, dan setiap tahap boleh langsung `return None, [...]`: ekstrak JSON → validasi skema → cek
kebijakan SQL → paksa human review.
</details>

<details><summary>Hint 2</summary>

Untuk teks seperti `Berikut analisis saya: ```json {...} ```  `, ambil potongan dari `{` pertama sampai `}`
terakhir. Tangkap dua jenis error: `json.JSONDecodeError` saat parse dan `ValidationError` saat validasi skema.
Uji regex SQL pada teks mentah, bukan hanya pada satu field.
</details>

<details><summary>Hint 3</summary>

```text
teks = raw sebagai string (None → "")
cari posisi '{' pertama dan '}' terakhir → tidak ada? tolak
coba parse potongan itu → gagal? tolak dengan pesan error
coba Diagnosis.model_validate(data) → gagal? tolak dengan daftar error
SQL_DESTRUKTIF cocok di teks? tolak
human_review_required False? set True + tambah catatan
return model_dump(), catatan
```
</details>

Jika masih buntu setelah Hint 3, minta trainer menunjukkan solusi referensi.

##### Langkah 4 — Jalankan program
Lihat juga validator produksi menghadapi kasus serupa (membaca `governance.llm_interactions`, menulis
`08_AI_Integration/outputs/ai_output_validation.json`):

```bash
python 08_AI_Integration/step18_validate_ai_output.py
```

##### Langkah 5 — Amati hasil

> **Expected output** (`step18`, cuplikan):

```text
"valid": {"accepted": true, ...}, "markdown_wrapped": {"accepted": true, ...},
"malformed_json": {"accepted": false, "errors": ["json_parse: ..."]},
"missing_keys": {"accepted": false, "errors": ["schema: ('severity',) Field required", ...]},
"destructive_sql": {"accepted": true, "errors": ["policy: destructive SQL suggested; kept for human review only, never executed"], ...}
```

##### Langkah 6 — Interpretasikan hasil
Versi produksi **menyimpan** saran destruktif dengan catatan policy agar reviewer membacanya (tidak pernah
dieksekusi), sedangkan latihan Anda **menolaknya**. Keduanya sah; diskusikan mana yang cocok untuk tim Anda.

##### Langkah 7 — Validasi hasil

```bash
python 17_Praktikum/cek.py M5
```

> **Expected output:** 7 baris `✅ Latihan M5.3: ...`. Arti FAIL: `crash: JSONDecodeError` = fungsi masih raise;
> `→ ditolak — diterima` = tahap skema atau kebijakan belum ada; `human_review_required=false → diterima — hasil: ...`
> = nilai belum dipaksa True atau catatan kosong.

##### Langkah 8 — Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| `crash: JSONDecodeError` | Parse tanpa try/except | Baca traceback / pesan cek | Tangkap error, kembalikan `(None, [...])` |
| Kasus ```json ditolak | Parse seluruh teks, bukan potongan `{...}` | Print potongan yang Anda parse | Potong dari `{` pertama ke `}` terakhir |
| Kasus SQL destruktif diterima | Regex hanya diuji pada satu field | Kasus ada di `recommended_investigation` | Uji `SQL_DESTRUKTIF` pada teks mentah |

##### Langkah 9 — Pertanyaan Pemahaman
1. Kenapa validator tidak boleh raise, padahal input-nya jelas salah?
2. Output lolos skema. Apakah isinya pasti benar? Siapa yang memastikan?

##### Langkah 10 — Completion Checklist
- [ ] 7 baris M5.3 lulus.
- [ ] Saya bisa menjelaskan beda pendekatan latihan vs `validate_output()` produksi.

##### Langkah 11 — Lanjutkan ke Exercise Berikutnya
Lanjut ke M5.4.

### M5.4 — Siklus insiden: blok → diagnosis → review → rerun aman

#### A. Tujuan
Menelusuri alur insiden AI ujung ke ujung: kegagalan → evidence → sanitize → LLM → JSON tervalidasi → human
review → remediation → safe rerun.

#### B. Business Scenario
Feed klaim dari sistem sumber mengirim nominal negatif dan status `RECEIVED` (di luar domain). Quality Gate harus
menahan batch, tim harus tahu penyebabnya, dan setelah sumber diperbaiki batch yang sama harus masuk tanpa duplikat.

#### C. Informasi Pengerjaan

| Item | Nilai |
|---|---|
| Estimasi waktu | 30 menit |
| Jenis aktivitas | RUN, OBSERVE, REVIEW |
| Working directory | root proyek |
| File yang dibuka | `msig_de/incidents.py`, `perbaiki_upstream.sql` |
| File yang diedit | — |
| File yang dijalankan | `step05_incremental_load.py`, `step17_analyze_incident.py`, `jalankan_sql.py`, Streamlit |
| Database impact | Write (source, monitoring, governance; `perbaiki_upstream.sql` meng-UPDATE `source.claims`) |
| Required service | PostgreSQL; Streamlit untuk review |
| Expected result | Run `BLOCKED` → insiden + diagnosis `VALID` + item review → setelah perbaikan, run `SUCCESS` |

#### D. Kondisi Awal
M5.2 selesai dan run terakhir `SUCCESS`.

#### E. Langkah Pengerjaan

##### Langkah 1 — Buka file
Buka `msig_de/incidents.py`: `_evidence()`, `create_incident()`, `diagnose_latest_incident()`, `request_human_review()`.

##### Langkah 2 — Pahami code yang tersedia
Saat gate FAIL, pipeline otomatis menjalankan `quarantine_batch → create_incident → llm_diagnosis → human_review →
notify`. Tidak ada satu pun yang mengubah data, grant, gate, atau watermark. `step17` hanya membuat diagnosis tambahan
untuk run gagal terakhir (berguna untuk membandingkan mock vs REAL_API).

##### Langkah 3 — Lengkapi latihan
Tidak ada kode yang dilengkapi. Tugas Anda adalah **mereview** diagnosis.

##### Langkah 4 — Jalankan program

> **Perhatian:** semua command di langkah ini menulis ke database.

**4a. Kirim batch rusak.** Rule `ERROR` yang gagal > 5% baris naik menjadi `CRITICAL`, dan gate memblok seluruh batch.

```bash
python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject-source dq_failure
```

**4b. Baca diagnosis sebagai reviewer** (default `OFFLINE_MOCK`):

```bash
python 08_AI_Integration/step17_analyze_incident.py
```

Opsional, bila trainer membagikan key latihan: isi `.env` dengan `LLM_MODE=REAL_API`, `LLM_PROVIDER=openrouter`,
`OPENROUTER_API_KEY=<key Anda>`, lalu jalankan dengan `--mode REAL_API` (bisa memakan waktu ±1 menit).

```bash
python 08_AI_Integration/step17_analyze_incident.py --mode REAL_API
```

Putuskan item review di Streamlit halaman 9 "Incident & Human Review" (keputusan menulis
`governance.human_review` dan `governance.audit_log`):

```bash
streamlit run 12_Application/app.py --server.port 8501 --server.address 127.0.0.1
```

**4c. Remediation di sumber, lalu safe rerun.** File SQL meng-UPDATE hanya klaim rusak yang berada **di atas
watermark** (belum ter-commit) dan memajukan `updated_at` agar terambil ulang.

```bash
python 17_Praktikum/jalankan_sql.py 17_Praktikum/M5_AI_Pipeline_Workflow/perbaiki_upstream.sql --tampil
python 04_Data_Engineering_Fundamentals/step05_incremental_load.py
```

##### Langkah 5 — Amati hasil

> **Expected output** (4a, perilaku): `"run": {..., "status": "BLOCKED"}`, dan `before.fact_claim_rows` sama dengan
> `after.fact_claim_rows` (tidak ada yang dipublikasikan). Rule `CRITICAL` yang gagal: `CLM_AMOUNT_POSITIVE`,
> `CLM_STATUS_VALID`, dan dua rule Great Expectations untuk `claimed_amount` / `claim_status`.

> **Expected output** (4b, mock, cuplikan):

```text
"mode": "OFFLINE_MOCK", "validation_status": "VALID",
"diagnosis": {"incident_summary": "[OFFLINE_MOCK] Pipeline run inc_... did not publish; failure point: quality_gate.",
              "severity": "CRITICAL",
              "possible_root_causes": [{"hypothesis": "Systemic data-quality problem in the incoming batch ...", "likelihood": "HIGH", ...}],
              "suggested_remediation": ["Fix the upstream feed and re-run; watermark was not committed so the batch will be re-extracted"],
              "human_review_required": true}
```

> **Expected output** (4c): baris `klaim_diperbaiki` berisi jumlah klaim (bergantung isi batch Anda), `✅ selesai (COMMIT)`,
> lalu run baru berstatus `SUCCESS` dan `after.fact_claim_rows` lebih besar dari `before.fact_claim_rows`.

##### Langkah 6 — Interpretasikan hasil
Contoh uji coba REAL_API (`qwen/qwen3.8-flash`, contoh — hasil Anda akan berbeda) untuk batch seperti ini menghasilkan
6 hipotesis. Yang pertama benar (feed sumber mengirim `claimed_amount` dan `claim_status` tidak valid). Dua di
antaranya **keliru**:

- "DQ hanya mengevaluasi 72 baris padahal upstream 149 baris": 149 adalah total *semua tabel*, 72 hanya klaim.
- "quality_gate tercatat SUCCESS padahal FAIL": task gate memang *berhasil* membuat keputusan FAIL.

LLM terdengar meyakinkan, padahal sebagian hipotesisnya salah. Itu alasan `human_review_required` selalu `true` dan
tidak ada remediasi otomatis. Watermark tidak maju saat diblok, sehingga rerun mengambil batch yang sama tanpa duplikat.

##### Langkah 7 — Validasi hasil

```bash
python 17_Praktikum/cek.py M5
```

> **Expected output:** `✅ Diagnose: insiden dibuat`, `✅ Diagnose: diagnosis LLM tervalidasi — mode ...`,
> `✅ Human review diminta`. FAIL pada "diagnosis LLM tervalidasi" berarti diagnosis terakhir `INVALID`: jalankan ulang 4b.

##### Langkah 8 — Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| Run terus `BLOCKED` | Feed belum diperbaiki (disengaja) | `gate_decision` di `monitoring.pipeline_runs` | Jalankan 4c |
| `mode: OFFLINE_MOCK_FALLBACK` | REAL_API gagal 3x / output tidak valid / key salah atau kredit habis | `validation_errors` di output | Cek key dan kredit; pipeline tetap aman |
| `klaim_diperbaiki` = 0 | Batch rusak sudah di bawah watermark, atau 4a belum dijalankan | `monitoring.watermarks` baris `claims` | Ulangi 4a lalu 4c |
| `ModuleNotFoundError: streamlit` / port terpakai | venv tidak aktif / Streamlit sudah jalan | Buka http://127.0.0.1:8501 | Aktifkan venv atau pakai instance yang sudah jalan |

##### Langkah 9 — Pertanyaan Pemahaman
1. Apa risikonya jika LLM diberi akses tulis ke database untuk "memperbaiki sendiri"?
2. Kenapa perbaikan dilakukan di **sumber**, bukan langsung di `warehouse.fact_claim`?
3. Di mana Anda melihat hipotesis yang keliru, dan bagaimana Anda membuktikannya dari evidence?

##### Langkah 10 — Completion Checklist
- [ ] Run `BLOCKED` lalu `SUCCESS` setelah perbaikan.
- [ ] Saya sudah memutuskan minimal satu item di Streamlit halaman 9.
- [ ] Tiga baris Diagnose/Human review di `cek.py M5` lulus.

##### Langkah 11 — Lanjutkan ke Exercise Berikutnya
Jalur Inti selesai. Lanjut ke M5.5 bila Airflow terpasang; bila tidak, lanjut ke bagian 8.

### M5.5 — [Jalur Lengkap] DAG AI-enhanced buatan sendiri

#### A. Tujuan
Menyambungkan Detect, Enrich, Diagnose, dan jalur kegagalan teknis dalam DAG Airflow, lalu menjalankannya.

#### B. Business Scenario
Tim platform ingin pipeline AI berjalan terjadwal dengan branch gate yang benar dan insiden otomatis saat task crash.

#### C. Informasi Pengerjaan

| Item | Nilai |
|---|---|
| Estimasi waktu | 20 menit |
| Jenis aktivitas | EDIT, RUN, VALIDATE |
| Working directory | root proyek |
| File yang dibuka | `latihan/dags/m5_dag_latihan.py`, `dag_04_main_ai_pipeline.py` |
| File yang diedit | `latihan/dags/m5_dag_latihan.py` |
| File yang dijalankan | `cek.py`; opsional `airflow.sh` |
| Database impact | None untuk `cek.py` (DagBag read-only); Write bila DAG dijalankan sungguhan |
| Required service | `.venv-airflow`; Airflow scheduler/webserver hanya untuk Pilihan A |
| Expected result | Baris `TODO A`–`TODO D` di `cek.py M5` lulus |

#### D. Kondisi Awal
Jalur data dan jalur blocked sudah jadi. `_branch` selalu lanjut (gate tidak berfungsi), dan Detect, Enrich, serta
jalur kegagalan belum tersambung.

#### E. Langkah Pengerjaan

##### Langkah 1 — Buka file
Buka [latihan/dags/m5_dag_latihan.py](latihan/dags/m5_dag_latihan.py) dan, sebagai pembanding,
[dag_04_main_ai_pipeline.py](../../09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py).

##### Langkah 2 — Pahami code yang tersedia
- `pipeline_task(name)` → `BashOperator` yang menjalankan `python -m msig_de.pipeline task <name> --run-id <run_id>`.
- `gate_decision(run_id)` membaca `monitoring.pipeline_runs` lewat Airflow Connection read-only `msig_monitoring_db`.
- `_tandai(status)` menandai run BLOCKED/FAILED lalu sengaja `exit 1` agar DAG run tidak tampil "success" palsu.

##### Langkah 3 — Lengkapi latihan
Kerjakan `TODO M5.5-A` s.d. `TODO M5.5-D` (di output `cek.py` tertulis `TODO A`–`TODO D`). Jangan ubah `dag_id`,
nama task, `_tandai`, dan jalur yang sudah jadi.

| TODO | Yang diharapkan |
|---|---|
| A | `_branch`: PASS / PASS_WITH_WARNINGS → `claim_risk_classification`; FAIL dan None → `quarantine_batch` |
| B | `batch_metrics → anomaly_inference`; `profile`, `great_expectations`, `anomaly_inference` → `quality_gate` → `branch` |
| C | `branch → claim_risk_classification → enrich → … → reconciliation → commit_watermark → update_metrics → finalize` |
| D | Task `incident_on_failure` (`TriggerRule.ONE_FAILED`) dari semua task utama, berujung ke `_tandai("FAILED")` |

<details><summary>Hint 1</summary>

`>>` berarti "lalu". List di sisi kiri (`[a, b, c] >> d`) berarti `d` menunggu ketiganya. Semua task utama ada di
dict `t`, mis. `t["quality_gate"]`.
</details>

<details><summary>Hint 2</summary>

Untuk A, None harus ikut ke quarantine: periksa keanggotaan dalam tuple keputusan yang *boleh* lanjut, bukan
kesamaan dengan `"FAIL"`. Untuk D, `ONE_FAILED` membuat task berjalan begitu satu upstream gagal; perintah shell-nya
sudah tertulis di komentar TODO dan polanya sama dengan `_tandai`.
</details>

<details><summary>Hint 3</summary>

```text
A: return <cabang lanjut> if d in (<dua keputusan>) else <cabang quarantine>
B: t[batch_metrics] >> t[anomaly_inference]
   [t[profile], t[great_expectations], t[anomaly_inference]] >> t[quality_gate] >> branch
C: branch >> t[...] >> t[...] >> ... >> t[finalize]       (urutan persis seperti tabel)
D: inc = BashOperator(task_id=..., trigger_rule=..., retries=0, bash_command=...)
   [init, *t.values()] >> inc >> _tandai("FAILED")
```
</details>

Jika masih buntu setelah Hint 3, minta trainer menunjukkan solusi referensi.

##### Langkah 4 — Jalankan program
Cek struktur (aman: hanya mem-parse DAG dengan DagBag di `.venv-airflow`):

```bash
python 17_Praktikum/cek.py M5
```

Opsional, jalankan DAG sungguhan.

> **Perhatian:** menyalin file ke folder DAG proyek, menambah satu hari bisnis di `source`, dan menjalankan seluruh
> pipeline (menulis ke database).

```bash
cp 17_Praktikum/M5_AI_Pipeline_Workflow/latihan/dags/m5_dag_latihan.py 09_Airflow_Orchestration/dags/
python -c "from msig_de.simulator import simulate_batch; print(simulate_batch())"
```

- **Pilihan A, Airflow UI:** `bash 09_Airflow_Orchestration/airflow.sh start`, buka http://127.0.0.1:8080 (user
  `admin`, password `AIRFLOW_ADMIN_PASSWORD` di `.env`), aktifkan DAG `msig_lab_m5_ai_pipeline`, lalu *Trigger*.
- **Pilihan B, tanpa UI (lebih ringan):**

```bash
bash 09_Airflow_Orchestration/airflow.sh cli dags test msig_lab_m5_ai_pipeline
```

##### Langkah 5 — Amati hasil

> **Expected output** (`cek.py M5`, bagian DAG):

```text
✅ Latihan M5.5: DAG di-import tanpa error — dag_id msig_lab_m5_ai_pipeline
✅ TODO A: branch — PASS/PASS_WITH_WARNINGS lanjut, FAIL/None ke quarantine — {...}
✅ TODO B: batch_metrics → anomaly_inference → quality_gate → gate_branch
✅ TODO C: enrich setelah gate; commit_watermark setelah reconciliation
✅ TODO D: incident_on_failure dengan trigger_rule one_failed dari semua task utama
```

Bila DAG dijalankan dan gate lolos: semua task jalur utama `success`, jalur blocked dan jalur failure `skipped`,
dan `monitoring.pipeline_runs` mencatat `orchestrator = airflow`.

##### Langkah 6 — Interpretasikan hasil
DAG tidak berisi logika bisnis; ia hanya mengatur urutan, branch, retry, dan trigger rule. Karena itu DAG Anda dan
`msig_04_main_ai_pipeline` menjalankan task yang sama persis dengan runner Python di M5.2–M5.4.

##### Langkah 7 — Validasi hasil
PASS bila kelima baris di atas lulus. FAIL `TODO A — {"FAIL": "claim_risk_classification", ...}` = branch masih
selalu lanjut; FAIL B/C = ada panah yang hilang; FAIL D = `trigger_rule` bukan `one_failed`, ada task utama yang
tidak tersambung, atau `mark_run_failed` tidak ada. `⏭️ ... Airflow tidak terpasang` = Jalur Inti, bukan error.

##### Langkah 8 — Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| `DAG di-import tanpa error` gagal | Syntax / indentasi | Pesan error di baris cek | Perbaiki; jalankan `python -m py_compile <file>` |
| DAG tidak muncul di UI | Folder DAG di-scan tiap ±30 detik | `bash 09_Airflow_Orchestration/airflow.sh cli dags list-import-errors` | Tunggu, atau perbaiki import error |
| DAG run `failed` di task `mark_run_blocked` | Gate FAIL (disengaja exit 1) | Graph view | Perbaiki sumber seperti M5.4 Langkah 4c |

##### Langkah 9 — Pertanyaan Pemahaman
1. Kenapa `None` dari `gate_decision` harus diperlakukan seperti FAIL?
2. Apa beda `trigger_rule` default (`all_success`) dan `one_failed`?
3. Di Cloud Composer, apa yang berubah dan apa yang tetap? (lihat `16_Technical_Documentation/airflow_orchestration.md`, rencana adaptasi, tidak di-deploy)

##### Langkah 10 — Completion Checklist
- [ ] `TODO A`–`TODO D` lulus di `cek.py M5`.
- [ ] (Opsional) DAG dijalankan dan saya melihat jalur mana yang `skipped`.
- [ ] (Opsional) Salinan DAG dihapus dari `09_Airflow_Orchestration/dags/` setelah selesai.

##### Langkah 11 — Lanjutkan ke Exercise Berikutnya
Lanjut ke bagian 8.

## 8. Ringkasan Modul

- **Dikerjakan:** melatih model risiko, menjalankan pipeline ber-AI, menulis guardrail LLM, menelusuri insiden sampai
  rerun aman, dan (Jalur Lengkap) merakit DAG.
- **Dihasilkan:** model `claim_risk_classifier` ACTIVE, skor risiko di `warehouse.fact_claim`, insiden, diagnosis,
  item review, `latihan/m5_validasi_llm.py`, dan (opsional) `latihan/dags/m5_dag_latihan.py`.
- **Yang berubah di DB/sistem:** `governance.model_registry`, folder `08_AI_Integration/models/`, schema `source`
  (simulasi + UPDATE perbaikan), staging/warehouse/monitoring (run pipeline), `monitoring.incidents`,
  `governance.llm_interactions`, `governance.human_review`, `governance.audit_log` (keputusan review).
- **Konsep:** Detect/Enrich/Diagnose, training vs inference, artefak + registry, output LLM tidak terpercaya,
  human-in-the-loop, DAG vs pipeline vs task vs service, retry/`NO_RETRY`, watermark setelah reconciliation.

## 9. Completion Checklist

- [ ] `python 17_Praktikum/cek.py M5` lulus semua (baris DAG `⏭️` di Jalur Inti).
- [ ] Saya bisa menjelaskan kenapa anomaly detection sebelum gate dan risk scoring setelah gate.
- [ ] Saya bisa menyebut tiga tabel tempat hasil Diagnose tersimpan.
- [ ] API key (bila ada) hanya ada di `.env`.

## 10. Modul Berikutnya

[M6 — AI Governance & Security](../M6_Governance_Security/LAB.md): membuktikan bahwa semua yang dibangun di sini
aman — hak akses, masking, redaksi, dan audit.
