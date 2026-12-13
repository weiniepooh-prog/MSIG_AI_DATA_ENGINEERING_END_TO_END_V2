# Data Quality & Anomaly Detection (M3)

Dokumen ini menjelaskan, langkah demi langkah dan berdasarkan source code aktual, bagaimana pipeline MSIG
memeriksa kualitas data klaim/polis/premi sebelum dipublikasikan ke warehouse: profiling, schema validation,
Great Expectations, custom row-level rules, severity, quarantine, Quality Gate, deteksi anomali statistik,
Isolation Forest, dan model inference. Setiap Data Quality Rule di `msig_de/quality.py` dan setiap expectation di
`msig_de/gx_suite.py` dikatalogkan lengkap, termasuk worked example rule praktikum `CLM_LATE_REPORTING` (M3.3).

**Audience:** data engineer peserta pelatihan (M3, M5, M7), trainer, reviewer teknis.

**Prerequisites:** Lifecycle B (Initial Environment Setup) selesai — `make setup`, `make data`, `make db`,
`make load`, `make full` sudah dijalankan; untuk Isolation Forest juga `make train` (Lifecycle C). Lihat
[EXECUTION_LIFECYCLES.md](EXECUTION_LIFECYCLES.md). Pemahaman dasar SQL, pandas, dan struktur schema
`staging`/`monitoring` ([data_dictionary.md](data_dictionary.md)).

**Last verified:** 2026-12-13

> Semua data adalah **sintetis**. Semua command dijalankan dari **root repository**
> (`MSIG_AI_DATA_ENGINEERING_END_TO_END_V2/`) dengan virtual environment **`.venv`** (`.venv/bin/python ...`
> atau aktifkan dengan `source .venv/bin/activate`). Pembahasan lebih panjang:
> [Bab 5 Master Walkthrough](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#5-data-quality-dan-quality-gate) dan
> [Bab 6](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#6-ai-model-training).

---

## Daftar Isi

- [0. Istilah dan peta posisi](#0-istilah-dan-peta-posisi)
- [1. Data profiling](#1-data-profiling)
- [2. Schema validation](#2-schema-validation)
- [3. Great Expectations](#3-great-expectations)
- [4. Custom row-level validation](#4-custom-row-level-validation)
- [5. Data Quality severity](#5-data-quality-severity)
- [6. Quarantine](#6-quarantine)
- [7. Quality Gate](#7-quality-gate)
- [8. Statistical anomaly detection](#8-statistical-anomaly-detection)
- [9. Isolation Forest](#9-isolation-forest)
- [10. Model inference](#10-model-inference)
- [11. Katalog lengkap Data Quality Rule (33 custom rule)](#11-katalog-lengkap-data-quality-rule-33-custom-rule)
- [12. Katalog Great Expectations suite (22 expectation)](#12-katalog-great-expectations-suite-22-expectation)
- [13. Integrasi rule tambahan (MSIG_EXTRA_RULES)](#13-integrasi-rule-tambahan-msig_extra_rules)
- [14. Worked example: CLM_LATE_REPORTING (praktikum M3.3)](#14-worked-example-clm_late_reporting-praktikum-m33)
- [15. Evidence aktual dan hasil evaluasi](#15-evidence-aktual-dan-hasil-evaluasi)
- [16. Validation checklist](#16-validation-checklist)

---

## 0. Istilah dan peta posisi

| Istilah | Definisi singkat |
|---|---|
| **Data profiling** | Mendeskripsikan isi data (jumlah baris, null rate, distinct, distribusi) tanpa memutuskan benar/salah. |
| **Data contract** | Definisi resmi kolom + tipe tiap tabel (`msig_de/contracts.py`, `TABLES`). |
| **Schema drift** | Perubahan struktur file sumber (kolom hilang/bertambah/tipe berubah) dibanding contract. |
| **Great Expectations (GX)** | Library validasi deklaratif; satu *expectation* = satu pernyataan tentang batch (mis. kolom tidak null). |
| **`mostly`** | Parameter GX: proporsi minimal baris yang harus lolos (0.95 = boleh 5% gagal). |
| **Custom rule** | Aturan Python per baris (`Rule` di `msig_de/quality.py`); `check` mengembalikan True untuk baris **gagal**. |
| **Severity** | Tingkat keparahan: INFO < WARNING < ERROR < CRITICAL. |
| **Quarantine** | Menahan baris (atau seluruh batch) agar tidak dipublikasikan; disalin ke `staging.quarantine` untuk audit. |
| **Quality Gate** | Keputusan tunggal per run: `PASS`, `PASS_WITH_WARNINGS`, atau `FAIL` (publikasi diblokir). |
| **Batch** | Semua klaim yang **tiba** (kolom `created_at`, zona Asia/Jakarta) pada satu hari kalender. |
| **Anomaly score** | Angka "seberapa tidak biasa" sebuah batch. **Bukan probability**; hanya dibandingkan dengan threshold. |
| **Isolation Forest** | Algoritma ML *unsupervised* (tanpa label) yang mengisolasi titik aneh dengan pohon acak. |
| **Look-ahead** | Kebocoran data masa depan ke perhitungan baseline masa lalu; dicegah dengan `shift(1)`. |

Posisi kesepuluh proses dalam task pipeline (`msig_de/pipeline.py` `MAIN_TASKS`):

```mermaid
flowchart LR
    A[incremental_extract] --> B[schema_validation]
    B --> C[raw_staging] --> D[transform]
    D --> E[profile]
    D --> F[great_expectations]
    D --> G[batch_metrics] --> H[anomaly_inference]
    E --> I[quality_gate]
    F --> I
    H --> I
    I -->|PASS atau PASS_WITH_WARNINGS| J[claim_risk_classification]
    I -->|FAIL| K[quarantine_batch] --> L[create_incident]
```

| # | Proses | Task pipeline / script | Memblokir publikasi? |
|---|---|---|---|
| 1 | Profiling | `profile` (ringan) + `step08_profile_data.py` (YData, manual) | Tidak |
| 2 | Schema validation | `schema_validation` | Ya — task gagal (RuntimeError) bila contract dilanggar |
| 3 | Great Expectations | `great_expectations` | Ya, bila expectation CRITICAL gagal (diputuskan di gate) |
| 4 | Custom rules | `quality_gate` → `quality.evaluate` | Baris ERROR dikarantina; CRITICAL memblokir |
| 5 | Severity | `quality.evaluate` | Menentukan efek |
| 6 | Quarantine | `quality.evaluate` (baris) + `quarantine_batch` (batch) | — |
| 7 | Quality Gate | `quality_gate` → `quality.decide_gate`, `gate_branch` | Ya (FAIL) |
| 8 | Statistical anomaly | `batch_metrics` + `anomaly_inference` (detektor `robust_seasonal`) | **Tidak** |
| 9 | Isolation Forest (training) | `step11_train_anomaly_model.py` / DAG training | Tidak (offline) |
| 10 | Model inference | `anomaly_inference` → `anomaly_model.infer` | **Tidak** — hanya alert + human review |

> **Prinsip utama** (docstring `quality.py`): *profiling describes data; rules decide validity; statistical
> anomalies only trigger investigation.* Flag anomali **tidak** memengaruhi Quality Gate.

---

## 1. Data profiling

**A. Business Context.** Sebelum menyepakati aturan kualitas dengan unit klaim, tim harus tahu kolom mana yang
sering kosong, rentang nominal klaim, dan nilai ekstrem. Tanpa profiling, rule ditulis berdasarkan asumsi.
Nilai yang tidak biasa belum tentu salah (*unusual ≠ invalid*).

**B. Technical Objective.** (1) Per run: menghasilkan `profile.json` dan metrik `completeness_ratio` per tabel.
(2) Manual (M3.1): laporan HTML YData Profiling tanpa kolom RESTRICTED.

**C. Position.** Setelah `transform`, paralel dengan `great_expectations` dan `batch_metrics`; sebelum
`quality_gate`. Task pipeline `profile` dijalankan **setiap batch** (mandatory di DAG, tidak memblokir).
`step08_profile_data.py` **opsional**, dijalankan manual saat praktikum.

**D. Relevant Files.**

| File Path | Function/Class | Purpose | Called By |
|---|---|---|---|
| `msig_de/pipeline.py` | `t_profile` | Profil ringan 4 tabel `stg_*` run ini | `run_pipeline`, Airflow task `profile` |
| `msig_de/etl.py` | `read_stg` | Baca `staging.stg_<table>` untuk satu `run_id` | `t_profile`, `quality.evaluate`, `gx_suite.run_gx` |
| `msig_de/runtime.py` | `record_metric`, `save_json` | Tulis metrik ke `monitoring.metrics`, JSON ke folder run | `t_profile` |
| `06_Data_Quality_Anomaly_Detection/step08_profile_data.py` | script | Laporan YData `minimal`/`full` | Manual (LAB M3.1) |

**E. Prerequisites.** PostgreSQL berjalan; `staging.stg_claims` dkk. berisi baris untuk run terkait. Cek:
`.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql('SELECT _run_id, count(*) FROM staging.stg_claims GROUP BY 1 ORDER BY 1 DESC LIMIT 3'))"`.

**F. Input.** `staging.stg_claims`, `stg_policies`, `stg_customers`, `stg_premium_payments` dengan `_run_id = run_id`.
Kolom teknis berawalan `_` (mis. `_dq_status`, `_run_id`) dibuang sebelum dihitung.

**G. Processing Logic.** `t_profile(run_id)` membuka `role_session("msig_staging_processor")`, untuk tiap tabel
membaca DataFrame lewat `read_stg`, lalu menghitung `rows`, `completeness = 1 − rata-rata null rate seluruh kolom`,
`null_rate` per kolom, dan `distinct` untuk kolom bertipe teks. `completeness` dicatat dengan
`record_metric(run_id, "profile", "completeness_ratio", ..., {"table": t})`. Tabel kosong dilewati. Tidak ada
keputusan yang dibuat. `step08` memakai `load_latest()` yang tidak men-SELECT kolom RESTRICTED (nama, NIK, email,
telepon, alamat, rekening, diagnosis).

**H. Execution Instructions.**
1. Buka terminal di root repository; pastikan `.venv` ada.
2. Profil ringan otomatis berjalan di setiap pipeline run (tidak perlu command terpisah).
3. Laporan YData (menulis file HTML/JSON, read-only terhadap DB):

```bash
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step08_profile_data.py --mode minimal
```

**I. Output.** `13_Infrastructure/runtime/runs/<run_id>/profile.json`; `monitoring.metrics`
(`task_id='profile'`, `metric_name='completeness_ratio'`); HTML di `06_Data_Quality_Anomaly_Detection/outputs/profiling/`.
Evidence run `full_20261213T043808_a3d34b`: claims 18,559 baris, completeness 0.9996.

**J. Validation.**

```bash
.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql(\"SELECT run_id, metric_value, labels FROM monitoring.metrics WHERE metric_name='completeness_ratio' ORDER BY recorded_at DESC LIMIT 4\"))"
```

Expected: 4 baris (claims, policies, customers, premium_payments) dengan nilai 0–1. `cek.py M3` memeriksa
"Laporan YData Profiling dibuat".

**K. Troubleshooting.** `profile.json` kosong → tabel staging run itu kosong (cek F). HTML tidak terbentuk →
`ydata-profiling` belum ter-install di `.venv` (`.venv/bin/pip show ydata-profiling`).

**L. Next Step.** Hasil profiling dipakai manusia untuk merancang rule (§4) dan expectation (§3).

---

## 2. Schema validation

**A. Business Context.** Bila feed klaim tiba-tiba kehilangan kolom `claimed_amount` atau tipe berubah, transform
akan salah diam-diam. Schema validation menghentikan pipeline **sebelum** data masuk staging.

**B. Technical Objective.** Membandingkan setiap file landing Parquet dengan data contract; menandai
`compatible=False` bila kolom contract hilang atau nilai tidak bisa di-cast.

**C. Position.** Setelah `incremental_extract`, sebelum `raw_staging`. Mandatory, setiap batch. Termasuk
`NO_RETRY` (kegagalan deterministik tidak di-retry).

**D. Relevant Files.**

| File Path | Function/Class | Purpose | Called By |
|---|---|---|---|
| `msig_de/schema_validation.py` | `validate_columns` | Kolom hilang → CRITICAL; kolom tambahan → WARNING | `validate_dataframe` |
| `msig_de/schema_validation.py` | `_castable` | Cek apakah nilai bisa di-cast ke tipe contract | `validate_dataframe` |
| `msig_de/schema_validation.py` | `validate_dataframe` | Gabungan cek kolom + tipe (sampel 5,000 baris pertama) | `t_schema_validation` |
| `msig_de/pipeline.py` | `t_schema_validation` | Jalankan untuk tiap `pipeline.incremental_tables`, gagal bila ada yang tidak compatible | runner / Airflow |
| `msig_de/contracts.py` | `TABLES`, `column_names`, `column_types` | Data contract | modul di atas |

**E. Prerequisites.** File `13_Infrastructure/runtime/runs/<run_id>/landing/<table>.parquet` hasil extract.

**F. Input.** DataFrame landing per tabel; `column_types(table)` dari contract (mis. `claimed_amount: NUMERIC(18,2)`).

**G. Processing Logic.** `validate_columns`: `missing = kolom contract yang tidak ada`, `added = kolom aktual di luar
contract` (kecuali berawalan `_`). Severity `CRITICAL` bila ada missing, `WARNING` bila hanya added, else `OK`;
`compatible = not missing`. `validate_dataframe` lalu menguji `head(5000)`: INTEGER harus numerik tanpa pecahan,
NUMERIC numerik, DATE/TIMESTAMP bisa di-parse; ada pelanggaran → `CRITICAL`, `compatible=False`. Laporan hanya
berisi **jumlah** pelanggaran, bukan contoh nilai (privasi). `t_schema_validation` menyimpan hasil ke
`schema_validation.json` dan melempar `RuntimeError("Schema contract violated: [...]")` bila ada tabel tidak compatible.
Tabel dengan 0 baris dianggap OK. Kolom yang di-*rename* terlihat sebagai missing + added → BREAKING.

**H. Execution Instructions.** Berjalan otomatis dalam pipeline. Tidak ada command terpisah.

**I. Output.** `13_Infrastructure/runtime/runs/<run_id>/schema_validation.json`, contoh aktual (run
`full_20261213T043808_a3d34b`, tabel claims):

```json
{"table": "claims", "missing_columns": [], "added_columns": [], "severity": "OK", "compatible": true,
 "type_violations": {}, "row_count": 18559}
```

**J. Validation.** `cat 13_Infrastructure/runtime/runs/<run_id>/schema_validation.json` — semua `compatible: true`.
Test unit: `.venv/bin/python -m pytest 14_Testing/tests/test_unit_schema_dq.py -q` (EXECUTION VERIFIED, lulus).

**K. Troubleshooting.** Task gagal dengan "Schema contract violated" → buka JSON, lihat `missing_columns` /
`type_violations`; perbaiki feed sumber (bukan contract) lalu rerun. Watermark tidak dikomit sehingga data yang
sama akan diekstrak ulang.

**L. Next Step.** `raw_staging` → `transform` → data siap untuk §3 dan §4.

---

## 3. Great Expectations

**A. Business Context.** Beberapa masalah bersifat **sistemik** (mis. 18% klaim berstatus tidak valid) dan berarti
seluruh batch tidak dapat dipercaya. GX memeriksa batch secara deklaratif dengan toleransi `mostly`.

**B. Technical Objective.** Menjalankan 22 expectation (4 tabel) pada staging run ini dan menyimpan hasil ke
`monitoring.dq_results` dengan `rule_engine='GX'`. Keputusan gate **tidak** dibuat di sini.

**C. Position.** Setelah `transform`, paralel dengan `profile`/`batch_metrics`; hasilnya dibaca oleh
`quality.decide_gate` di task `quality_gate`. Mandatory, setiap batch.

**D. Relevant Files.**

| File Path | Function/Class | Purpose | Called By |
|---|---|---|---|
| `msig_de/gx_suite.py` | `_suites` | Definisi expectation per tabel; severity di `meta` | `validate_frame`, `run_gx` |
| `msig_de/gx_suite.py` | `validate_frame` | Validasi satu DataFrame (context GX ephemeral), ubah hasil ke format `dq_results` | `run_gx` |
| `msig_de/gx_suite.py` | `run_gx` | Loop 4 tabel, delete-then-insert hasil GX untuk run | `t_great_expectations`, `step10` |
| `msig_de/pipeline.py` | `t_great_expectations` | Simpan `gx_results.json`, kembalikan ringkasan tanpa `results` (XCom kecil) | runner / Airflow |

**E. Prerequisites.** Paket `great_expectations` (GX Core 1.x) di `.venv`; staging run terisi.

**F. Input.** `staging.stg_claims`, `stg_policies`, `stg_customers`, `stg_premium_payments` untuk `run_id`,
kolom berawalan `_` dibuang. Domain nilai dari `contracts.VALID_VALUES`.

**G. Processing Logic.** `run_gx` membuat `gx.get_context(mode="ephemeral")` (in-memory, tanpa file konfigurasi),
membaca tiap tabel dengan role `msig_staging_processor`, memanggil `validate_frame`. Fungsi itu mendaftarkan
DataFrame sebagai *pandas asset*, membuat suite `<table>_suite`, menjalankan `batch.validate(suite)`, lalu per hasil
membentuk `rule_id = "<expectation type>:<kolom>"` (atau `:table`), `severity = meta.severity` (default WARNING),
`passed`, `evaluated_rows`, `failed_rows = unexpected_count`, `failure_rate = unexpected_percent/100`.
Hasil lama `rule_engine='GX'` untuk run dihapus lalu di-INSERT (idempotent).

> **Penting:** dengan `mostly`, expectation tetap `passed = true` walaupun `failed_rows > 0` selama proporsi gagal
> di bawah toleransi. Contoh aktual: `expect_column_values_to_be_between:claimed_amount` gagal 20 dari 18,559 baris
> tetapi `passed = true` (mostly 0.95).

**H. Execution Instructions.** Otomatis di pipeline. Re-run manual untuk satu run (**menulis** `monitoring.dq_results`,
`staging.quarantine`, `gate.json`, `monitoring.task_runs`):

```bash
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py --run-id full_20261213T043808_a3d34b
```

**I. Output.** `monitoring.dq_results` (`rule_engine='GX'`), `13_Infrastructure/runtime/runs/<run_id>/gx_results.json`.
Ringkasan: `expectations`, `failed`, `critical_failed`, `warning_failed`.

**J. Validation.**

```bash
.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql(\"SELECT table_name, rule_id, severity, passed, failed_rows FROM monitoring.dq_results WHERE run_id='full_20261213T043808_a3d34b' AND rule_engine='GX' ORDER BY table_name\"))"
```

Expected: 22 baris; pada full load V1 semuanya `passed = True`.

**K. Troubleshooting.** `ExpectTableColumnsToMatchSet` gagal → kolom contract hilang dari staging (cek §2).
Error import GX → versi GX bukan 1.x.

**L. Next Step.** Hasil GX CRITICAL yang gagal menjadi `GX:<rule_id>` dalam `critical_rules` di §7. Katalog
lengkap: [§12](#12-katalog-great-expectations-suite-22-expectation).

---

## 4. Custom row-level validation

**A. Business Context.** Aturan bisnis asuransi sering butuh data referensi lintas tabel (klaim harus merujuk polis
valid; settlement tidak boleh melebihi nilai assessment). GX tidak menangani ini secara native, dan record yang salah
harus dikarantina **per baris**, bukan seluruh batch.

**B. Technical Objective.** Mengevaluasi 33 rule (+ rule tambahan praktikum) pada setiap baris staging run ini,
menulis hasil per rule, mengarantina baris gagal, meng-update `_dq_status`/`_dq_issues`/`_is_duplicate`, lalu
mengembalikan keputusan gate.

**C. Position.** Di dalam task `quality_gate` (setelah `profile`, `great_expectations`, `anomaly_inference`).
Mandatory, setiap batch, `NO_RETRY`.

**D. Relevant Files.**

| File Path | Function/Class | Purpose | Called By |
|---|---|---|---|
| `msig_de/quality.py` | `Rule` (dataclass) | `rule_id, table, severity, action, description, check` | `RULES`, file rule tambahan |
| `msig_de/quality.py` | `RULES`, `RULE_ORDER` | 33 rule bawaan; urutan tabel parent → child | `active_rules`, `evaluate` |
| `msig_de/quality.py` | `load_extra_rules`, `active_rules` | Hook `MSIG_EXTRA_RULES` | `evaluate`, `step10` |
| `msig_de/quality.py` | `_reference_sets`, `_extend_refs` | Data referensi dari warehouse + parent valid batch ini | `evaluate` |
| `msig_de/quality.py` | `evaluate` | Mesin rule, quarantine, update status, panggil `decide_gate` | `t_quality_gate`, `step10` |
| `msig_de/security.py` | `pseudonymize` | `national_id` → token HMAC `PER_...` untuk deteksi duplikat orang | `evaluate` |

**E. Prerequisites.** Staging run terisi; warehouse dims terisi (untuk referential integrity); env
`PSEUDONYM_SALT` ter-set (tanpa itu `pseudonymize` menolak dengan RuntimeError).

**F. Input.** `staging.stg_<table>` untuk 11 tabel di `RULE_ORDER` (`products, agents, customers, policies,
beneficiaries, premium_schedules, premium_payments, claims, claim_assessments, claim_settlements,
claim_investigation_outcomes`); referensi dari `warehouse.dim_product`, `dim_customer`, `dim_policy`,
`fact_premium_schedule`, `fact_premium_payment`, `fact_claim`. Config `data_quality`.

**G. Processing Logic** (`evaluate(run_id)`), dipecah per blok:

1. **Siapkan.** `rules = active_rules()` (33 + tambahan); buka `role_session("msig_staging_processor")`;
   `ref = _reference_sets(conn)` memuat set/dict referensi yang **sudah terpublikasi**.
2. **Loop tabel** dalam `RULE_ORDER`. Tabel kosong dilewati. Untuk customers, kolom sementara `_person_token`
   dibuat dari `pseudonymize(national_id, "PER")` (PII mentah tidak dipakai untuk mencocokkan).
3. **Loop rule** untuk tabel itu: `fail = rule.check(df, ref).fillna(False).astype(bool)`; hitung `n_fail`,
   `rate = n_fail / n`. **Eskalasi:** bila severity `ERROR` **dan** `rate > max_error_rate_before_critical` (0.05)
   **dan** `n_fail >= 5` → severity efektif `CRITICAL`. Satu baris hasil ditambahkan ke `results`
   (`details` berisi `description`, `action`, `base_severity`).
4. **Status baris:** `DEDUP` → `DUPLICATE` (+ `_is_duplicate`) bila sebelumnya `VALID`; `QUARANTINE` dengan severity
   efektif di `quarantine_on` → `QUARANTINED` (menimpa status lain); `FLAG`/`RECORD` dengan severity `WARNING` →
   `WARNING` bila sebelumnya `VALID`. ID rule ditambahkan ke daftar `issues` baris itu.
5. **Salinan quarantine:** baris gagal dengan action `QUARANTINE` (severity di `quarantine_on`) atau `DEDUP`
   ditambahkan ke `quarantine_rows` dengan `record_payload` = JSON baris tanpa kolom `_`.
6. **Perluas referensi:** baris `VALID`/`WARNING` dari tabel parent ditambahkan ke `ref` (`_extend_refs`), sehingga
   klaim untuk polis baru di batch yang sama tidak dianggap orphan, sedangkan klaim untuk polis yang dikarantina
   ikut gagal (cascade).
7. **Persist (idempotent per run):** `DELETE` lalu `INSERT` ke `monitoring.dq_results` (`rule_engine='CUSTOM'`);
   `DELETE` lalu `COPY` ke `staging.quarantine` (dedup `table_name, record_pk, rule_id`); `UPDATE staging.stg_<table>`
   kolom `_dq_status`, `_dq_issues` (dipisah koma), `_is_duplicate` via temp table `tmp_dq`.
8. **Return** `decide_gate(run_id, results, len(quarantine_rows))` — lihat §7.

Exception: error di `check` (mis. kolom tidak ada) menggagalkan task `quality_gate`; karena `NO_RETRY`, run langsung
masuk failure path teknis (incident + LLM + human review), status `FAILED`.

**H. Execution Instructions.** Otomatis di pipeline; manual via `step10_validate_data_quality.py` (lihat §3.H).

**I. Output.** `monitoring.dq_results` (`rule_engine='CUSTOM'`), `staging.quarantine`, kolom `_dq_*` di staging,
`06_Data_Quality_Anomaly_Detection/outputs/dq/data_quality_checklist.md` (bila lewat `step10`). Distribusi status
aktual `stg_claims` run `full_20261213T043808_a3d34b`: VALID 17,825 · WARNING 236 · QUARANTINED 346 · DUPLICATE 152.

**J. Validation.**

```bash
.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql(\"SELECT table_name, rule_id, severity, failed_rows, failure_rate FROM monitoring.dq_results WHERE run_id='full_20261213T043808_a3d34b' AND rule_engine='CUSTOM' AND NOT passed ORDER BY table_name\"))"
```

Expected (full load): 27 rule gagal, tidak ada yang `CRITICAL`. Test unit `test_claim_rules_on_toy_batch` dan
`test_duplicate_rule_ignores_same_claim_updates` (EXECUTION VERIFIED).

**K. Troubleshooting.** `RuntimeError: PSEUDONYM_SALT is not set` → isi `.env` (jangan commit). Banyak
`*_EXISTS` gagal → parent di batch dikarantina (cascade) atau warehouse dims kosong (`make full` belum jalan).

**L. Next Step.** Severity (§5) dan quarantine (§6) menentukan apa yang dipublikasikan; gate (§7) memutuskan cabang.

---

## 5. Data Quality severity

**A. Business Context.** Tidak semua pelanggaran sama: email kosong cukup dicatat, klaim negatif harus ditahan,
dan masalah sistemik harus menghentikan publikasi. Severity membuat kebijakan ini eksplisit dan dapat diaudit.

**B. Technical Objective.** Memetakan severity → efek pada baris dan gate, sesuai `config.yaml › data_quality`:

```yaml
data_quality:
  block_on: [CRITICAL]
  allow_warnings: true
  max_error_rate_before_critical: 0.05
  quarantine_on: [ERROR, CRITICAL]
```

**C. Position.** Diterapkan di `quality.evaluate` (eskalasi, status baris) dan `quality.decide_gate` (keputusan).

**D. Relevant Files.** `00_Project_Configuration/config.yaml` (`data_quality`), `msig_de/quality.py`
(`evaluate`, `decide_gate`).

**E. Prerequisites.** Config terbaca (`msig_de.config.CFG`). Cek:
`.venv/bin/python -c "from msig_de.config import CFG; print(CFG['data_quality'])"`.

**F. Input.** `Rule.severity` (base severity) + failure rate hasil `check`.

**G. Processing Logic.**

| Severity efektif | Efek baris (sesuai action) | Efek gate |
|---|---|---|
| INFO | Hanya dicatat di `dq_results`; status baris tidak berubah | Tidak berpengaruh |
| WARNING | `RECORD`/`FLAG` → `_dq_status='WARNING'`, **tetap dipublikasikan**; `DEDUP` → `DUPLICATE`, tidak dipublikasikan, salinan ke quarantine | `PASS_WITH_WARNINGS` (karena `allow_warnings: true`; bila false → `FAIL`) |
| ERROR | `QUARANTINE` → `QUARANTINED`, tidak dipublikasikan, salinan ke `staging.quarantine` | `PASS_WITH_WARNINGS` (baris buruk sudah ditahan, sisanya terbit) |
| CRITICAL | `QUARANTINE` → `QUARANTINED` | `FAIL` (karena CRITICAL ada di `block_on`) |

**Mengapa threshold eskalasi dipakai:** 1–2 baris ERROR adalah *isolated bad record* (cukup dikarantina). Bila
> 5% baris gagal **dan** minimal 5 baris, itu tanda kerusakan sistemik di feed/mapping; meneruskan 95% sisanya
berisiko karena sebab yang sama mungkin merusak baris yang "lolos". Syarat `n_fail >= 5` mencegah batch kecil
(mis. 1 dari 10 baris = 10%) langsung memblokir.

Contoh aktual (skenario B, run `inc_20261211T072342_b14c06`, 72 klaim):

| Rule | Base | failed / evaluated | Rate | Efektif |
|---|---|---|---|---|
| `CLM_AMOUNT_POSITIVE` | ERROR | 13 / 72 | 0.18056 > 0.05, 13 ≥ 5 | **CRITICAL** |
| `CLM_STATUS_VALID` | ERROR | 13 / 72 | 0.18056 | **CRITICAL** |
| `CLM_POLICY_EXISTS` | ERROR | 1 / 72 | 0.01389 | ERROR |
| `CLM_AMOUNT_ABOVE_SA_WARN` | WARNING | 4 / 72 | 0.05556 | WARNING (WARNING tidak pernah dieskalasi) |

**H–I.** Tidak ada command terpisah. Severity efektif tersimpan di `monitoring.dq_results.severity`; base severity di
`details->>'base_severity'`.

**J. Validation.**

```bash
.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql(\"SELECT rule_id, severity, details->>'base_severity' AS base, failure_rate FROM monitoring.dq_results WHERE run_id='inc_20261211T072342_b14c06' AND NOT passed\"))"
```

Expected: baris dengan `severity='CRITICAL'` dan `base='ERROR'` = rule yang tereskalasi.

**K. Troubleshooting.** Gate FAIL padahal tidak ada rule ber-base CRITICAL → cek eskalasi (query di atas).
Mengubah policy hanya lewat `config.yaml` dengan review (bukan di file rule).

**L. Next Step.** §6 Quarantine.

---

## 6. Quarantine

**A. Business Context.** Record buruk tidak boleh masuk laporan klaim, tetapi juga tidak boleh hilang: tim harus
bisa menelusuri dan memperbaikinya di sumber. Quarantine menahan dan menyimpan bukti.

**B. Technical Objective.** Dua tingkat: **row-level** (baris ERROR/CRITICAL/DEDUP) dan **batch-level** (penanda
seluruh batch ditahan saat gate FAIL).

**C. Position.** Row-level di `quality_gate` (setiap batch). Batch-level di task `quarantine_batch`, task pertama
failure path, hanya bila gate FAIL.

**D. Relevant Files.**

| File Path | Function/Class | Purpose | Called By |
|---|---|---|---|
| `msig_de/quality.py` | `evaluate` | Salin baris gagal ke `staging.quarantine`, set `_dq_status` | `t_quality_gate` |
| `msig_de/pipeline.py` | `t_quarantine_batch` | Insert penanda `table_name='*batch*'`, `rule_id='QUALITY_GATE_FAIL'` (guard NOT EXISTS) | failure path |
| `msig_de/warehouse.py` | filter `VALID` | Publikasi hanya `_dq_status IN ('VALID','WARNING') AND NOT _is_duplicate` | `warehouse.publish` |

**E. Prerequisites.** Tabel `staging.quarantine` ada (dibuat `make db`).

**F. Input.** Baris gagal dari §4; `gate.json` (untuk batch-level).

**G. Processing Logic.** Row-level: lihat §4 langkah 5 dan 7. `quarantined_records` di gate = jumlah entri
(baris × rule), **bukan** jumlah record unik (satu record bisa gagal 2 rule). Batch-level: `t_quarantine_batch`
menulis satu baris dengan `record_pk NULL`, severity `CRITICAL`, payload `{"critical_rules": [...]}`. Baris staging
tetap di staging; watermark **tidak** dikomit sehingga perubahan yang sama diekstrak ulang setelah sumber diperbaiki.

**H. Execution Instructions.** Otomatis. Tidak ada command manual untuk melepas quarantine; keputusan
`QUARANTINE_BATCH` dilakukan lewat human review (lihat [runbook_incidents.md](runbook_incidents.md)).

**I. Output.** `staging.quarantine` (kolom: `quarantine_id, run_id, table_name, record_pk, rule_id, severity, reason,
record_payload, quarantined_at, review_status, resolved_at`); view `monitoring.v_quarantine_counts`
(`table_name, review_status, records`) dibaca exporter Prometheus (`quarantine_records`) dan Streamlit.
Evidence full load: 2,222 entri (`quarantined_records` di `gate.json` = 2,222).

**J. Validation.**

```bash
.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql(\"SELECT table_name, rule_id, count(*) FROM staging.quarantine WHERE run_id='full_20261213T043808_a3d34b' GROUP BY 1,2 ORDER BY 1,2\"))"
```

Expected: jumlah per rule = `failed_rows` rule `QUARANTINE`/`DEDUP` yang sama di `dq_results`. Rekonsiliasi:
`extracted = published + quarantined + deduplicated` per tabel (`monitoring.reconciliation`).

**K. Troubleshooting.** `record_payload` memuat PII mentah? Payload adalah baris staging (staging = zona internal);
akses dibatasi GRANT. Jangan ekspor ke luar. Duplicate penanda batch tidak terjadi karena guard NOT EXISTS.

**L. Next Step.** §7 Quality Gate.

---

## 7. Quality Gate

**A. Business Context.** Satu keputusan eksplisit dan dapat diaudit: boleh atau tidak batch ini dipublikasikan ke
warehouse yang dipakai laporan keuangan/klaim.

**B. Technical Objective.** Menggabungkan hasil custom rule + GX menjadi `PASS`, `PASS_WITH_WARNINGS`, atau `FAIL`,
menyimpannya, dan menentukan cabang pipeline.

**C. Position.** Task `quality_gate` → `gate_branch`. PASS/PASS_WITH_WARNINGS → `claim_risk_classification`; lainnya
→ `quarantine_batch`. Mandatory, setiap batch, `NO_RETRY`.

**D. Relevant Files.**

| File Path | Function/Class | Purpose | Called By |
|---|---|---|---|
| `msig_de/quality.py` | `decide_gate(run_id, custom_results, quarantined)` | Logika keputusan | `evaluate` |
| `msig_de/pipeline.py` | `t_quality_gate` | Simpan `gate.json`, update `pipeline_runs.gate_decision`, metrik, alert | runner / Airflow |
| `msig_de/pipeline.py` | `gate_branch` | Baca `gate.json`, kembalikan task berikutnya | runner, `BranchPythonOperator` DAG 04 |
| `msig_de/warehouse.py` | `publish` | Defense-in-depth: `QualityGateBlocked` bila gate bukan PASS/PASS_WITH_WARNINGS | `t_warehouse_publish` |

**E. Prerequisites.** `great_expectations` sudah berjalan untuk run ini (decide_gate membaca hasil GX dari DB).

**F. Input.** `custom_results` (list dict dari `evaluate`), hasil GX dari `monitoring.dq_results` (`rule_engine='GX'`),
`CFG["data_quality"]`.

**G. Processing Logic.**

```python
block_on = {str(s).upper() for s in (CFG["data_quality"].get("block_on") or ["CRITICAL"])}
critical = [r["rule_id"] for r in custom_results if r["severity"] in block_on and not r["passed"]]
critical += [f"GX:{x}" for x in gx[(gx["severity"].isin(block_on)) & (~gx["passed"])]["rule_id"]]
...
if critical:                                            decision = "FAIL"
elif warnings and not CFG["data_quality"]["allow_warnings"]: decision = "FAIL"
elif warnings or errors:                                decision = "PASS_WITH_WARNINGS"
else:                                                   decision = "PASS"
```

Penjelasan: `block_on` dibaca dari config (default `[CRITICAL]`) sehingga kebijakan dapat diubah tanpa mengubah
code. Rule custom yang gagal dengan severity efektif di `block_on` dan expectation GX yang gagal dengan severity di
`block_on` (prefix `GX:`) masuk `critical_rules`. `warnings`/`errors` hanya dari custom rule (GX WARNING tidak
memengaruhi keputusan; INFO diabaikan). Return dict: `decision`, `critical_rules`, `error_rules_quarantined`,
`warning_rules`, `quarantined_records`, `rules_evaluated` (custom + GX), `policy`. Nama key `critical_rules`
dipertahankan untuk kompatibilitas incident/LLM/Airflow. `t_quality_gate` lalu: `save_json(run_id, "gate", gate)`,
`UPDATE monitoring.pipeline_runs SET gate_decision`, metrik `quarantined_records`, dan bila FAIL →
`raise_alert(..., "quality_gate_failed", "CRITICAL", ...)`. Task itu sendiri tetap SUCCESS; percabangan oleh
`gate_branch`. Run yang FAIL berakhir dengan status `BLOCKED` setelah semua `FAILURE_TASKS`.

**H. Execution Instructions.** Otomatis. Lihat keputusan:

```bash
cat 13_Infrastructure/runtime/runs/full_20261213T043808_a3d34b/gate.json
```

**I. Output.** `gate.json`, `monitoring.pipeline_runs.gate_decision`, `monitoring.metrics` (`quarantined_records`),
`monitoring.alerts` (`quality_gate_failed`). Contoh aktual gate FAIL (skenario B):

```json
{"decision": "FAIL",
 "critical_rules": ["CLM_AMOUNT_POSITIVE", "CLM_STATUS_VALID",
                    "GX:expect_column_values_to_be_between:claimed_amount",
                    "GX:expect_column_values_to_be_in_set:claim_status"],
 "error_rules_quarantined": ["CLM_POLICY_EXISTS"], "warning_rules": ["CLM_AMOUNT_ABOVE_SA_WARN"],
 "quarantined_records": 27, "rules_evaluated": 33}
```

**J. Validation.**

```bash
.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql('SELECT run_id, status, gate_decision FROM monitoring.pipeline_runs ORDER BY started_at DESC LIMIT 5'))"
```

Interpretasi: `gate_decision=FAIL` ⇒ `status=BLOCKED`, tidak ada baris baru di warehouse untuk run itu, watermark
tidak bergerak. Test `test_gate_respects_block_on` (EXECUTION VERIFIED).

**K. Troubleshooting.** Gate `FAIL` tanpa CRITICAL → `allow_warnings` di-set false. Gate belum ada (`gate.json`
tidak ada) → `gate_branch` memilih `quarantine_batch` (fail-safe).

**L. Next Step.** PASS → enrichment & publish ([ai_runtime_use_cases.md](ai_runtime_use_cases.md)); FAIL → incident
(LLM diagnosis di [ai_runtime_use_cases.md](ai_runtime_use_cases.md#4-llm-incident-diagnosis), runbook di
[runbook_incidents.md](runbook_incidents.md)). Perjalanan lengkap satu batch FAIL:
[Example B](WORKED_EXAMPLES.md#example-b--data-quality-failure) di WORKED_EXAMPLES.md.

---

## 8. Statistical anomaly detection

**A. Business Context.** Batch bisa lolos semua rule tetapi tetap mencurigakan: volume klaim 3× normal (mis. bencana
atau feed terkirim ganda) atau 0 klaim (feed hilang). Deteksi anomali memicu **investigasi**, bukan penolakan.

**B. Technical Objective.** Menghitung metrik per batch harian dan menandai batch yang menyimpang dari baseline
musiman, tanpa memakai data masa depan.

**C. Position.** `batch_metrics` (setelah `transform`) → `anomaly_inference` → masuk ke `quality_gate` hanya sebagai
dependency urutan; hasilnya **tidak** dipakai `decide_gate`. Setiap batch.

**D. Relevant Files.**

| File Path | Function/Class | Purpose | Called By |
|---|---|---|---|
| `msig_de/anomaly.py` | `BATCH_METRICS_SQL`, `compute_batch_metrics(run_id, only_dates)` | Metrik per hari kedatangan → upsert `monitoring.batch_metrics` | `t_batch_metrics` |
| `msig_de/anomaly.py` | `load_batch_metrics` | Baca seluruh `batch_metrics` | `infer`, `train` |
| `msig_de/anomaly.py` | `build_features` | Baseline musiman + rasio log, semua dengan `shift(1)` | `infer`, `train` |
| `msig_de/anomaly.py` | `statistical_detectors` | 4 detektor statistik | `infer`, `train` |
| `msig_de/pipeline.py` | `t_batch_metrics` | Tentukan tanggal (FULL = semua; INCREMENTAL = rentang terdampak) | runner / Airflow |

**E. Prerequisites.** `staging.stg_claims` terisi; config `anomaly`.

**F. Input.** Versi staging terbaru tiap klaim. Grain output: 1 baris per `batch_date`. Kolom `batch_metrics`:
`claim_count, total_claimed_amount, mean_claimed_amount, median_claimed_amount, missing_rate, duplicate_rate,
invalid_rate, late_arrival_rate, product_volume (JSONB per claim_type), freshness_hours, computed_run_id`.
Definisi: `is_dup` = bukan kemunculan pertama `claim_number`; `is_invalid` = amount null/≤0, status di luar domain,
atau `incident_date > submission_date`; `is_missing` = `claim_type` atau `claimed_amount` null; `is_late` =
tanggal tiba − `submission_date` > 3 hari. Hari tanpa kedatangan diisi `claim_count = 0`.

**G. Processing Logic.** `build_features` (window `rolling_window_days` = 28): `seasonal_baseline` = median 4 hari
sama-hari-minggu sebelumnya; `median_baseline`/`median_mad` = median & MAD 28 hari sebelumnya; `ma`, `sd`, `q1`, `q3`;
`log_count_ratio = log((count+1)/(seasonal_baseline+1))`, `log_median_ratio` serupa untuk median amount.
`statistical_detectors` menghasilkan `<nama>_score` + flag:

| Detektor | Rumus | Flag bila |
|---|---|---|
| `moving_average_zscore` | \|count − MA28\| / SD28 | > `zscore_threshold` (3.0) |
| `global_zscore` | \|count − mean\| / sd (train saja bila `train_mask`) | > 3.0 |
| `rolling_iqr` | jarak di luar [Q1 − 1.5·IQR, Q3 + 1.5·IQR] | di luar rentang |
| `robust_seasonal` | max(\|rz volume\|, \|rz median amount\|), MAD dengan batas bawah | rz > 3.5, **atau** count = 0, **atau** duplicate/invalid/missing rate > 0.10 |

Hari *warm-up* (baseline belum ada) dipaksa False. Di pipeline hanya `robust_seasonal` yang ditulis ke
`anomaly_results` (`model_version='rules-v1'`, threshold 3.5); detektor lain dipakai di evaluasi training.
Median dipakai (bukan mean) karena klaim DEATH/CI sebesar sum assured membuat mean sangat *heavy-tailed*.

**H. Execution Instructions.** Otomatis (`batch_metrics`, `anomaly_inference`).

**I. Output.** `monitoring.batch_metrics`; baris `detector='robust_seasonal'` di `monitoring.anomaly_results`.

**J. Validation.**

```bash
.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql(\"SELECT batch_date, claim_count, median_claimed_amount, invalid_rate FROM monitoring.batch_metrics ORDER BY batch_date DESC LIMIT 5\"))"
```

Test `test_anomaly_baselines_have_no_lookahead` (EXECUTION VERIFIED). Latihan M3.4 (`cek.py M3`) menguji z-score
peserta terhadap referensi independen dan uji look-ahead (mengubah hari terakhir tidak boleh mengubah hari sebelumnya).

**K. Troubleshooting.** Banyak flag di awal histori → warm-up/baseline pendek; normal. Flag pada hari
`claim_count = 0` → feed hilang atau hari libur; verifikasi ke sumber.

**L. Next Step.** §9 (training IF) dan §10 (inference).

---

## 9. Isolation Forest

**A. Business Context.** Detektor statistik melihat satu metrik per waktu. Isolation Forest melihat kombinasi fitur
(volume, amount, quality rates) sekaligus, sebagai pembanding ML. Hasil di data ini justru menunjukkan
**ML tidak otomatis lebih baik** (lihat §15).

**B. Technical Objective.** Melatih model unsupervised pada histori, mengkalibrasi threshold dari skor training,
mengevaluasi terhadap ground truth trainer-only, dan mendaftarkan versi ke `governance.model_registry`.

**C. Position.** Lifecycle C (offline, terpisah dari pipeline harian). Dijalankan setelah `make full` (butuh
`batch_metrics`). Opsional per hari; wajib sekali agar inference IF aktif.

**D. Relevant Files.**

| File Path | Function/Class | Purpose | Called By |
|---|---|---|---|
| `msig_de/anomaly_model.py` | `train(activate_model)` | Training, kalibrasi, evaluasi, registrasi | `step11`, `make train`, DAG training |
| `msig_de/anomaly_model.py` | `_if_score(model, X)` | `-model.decision_function(X.fillna(0.0))` | `train`, `infer` |
| `msig_de/anomaly.py` | `IF_FEATURES` | Daftar fitur dari config | `train` |
| `msig_de/model_registry.py` | `save_and_register`, `activate` | Simpan artefak + SHA-256, status CANDIDATE → ACTIVE | `train` |
| `06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py` | script `--activate` | Entry point manual | Manual / LAB M3.5 |

**E. Prerequisites.** `monitoring.batch_metrics` terisi histori (setelah `make full`). Cek:
`.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql('SELECT min(batch_date), max(batch_date), count(*) FROM monitoring.batch_metrics'))"`.

**F. Input & config** (`config.yaml › anomaly`):

| Parameter | Nilai | Pengaruh |
|---|---|---|
| `isolation_forest.features` | `log_count_ratio, log_median_ratio, missing_rate, duplicate_rate, invalid_rate, late_arrival_rate` | Fitur model (disimpan di artefak) |
| `isolation_forest.n_estimators` | 300 | Jumlah pohon |
| `isolation_forest.max_samples` / `contamination` | `auto` / `auto` | Default sklearn |
| `isolation_forest.random_state` | 42 | Reproducible |
| `isolation_forest.threshold_quantile` | 0.95 | Kuantil skor training sebagai threshold |
| `train_test_split_date` | `"2026-03-01"` | Split kronologis |
| `rolling_window_days` | 28 | Jendela baseline |

**G. Processing Logic.**
1. `bm = load_batch_metrics()` → `build_features(bm)`; buang hari warm-up (`seasonal_baseline` atau
   `amount_baseline` NaN).
2. **Split kronologis:** `train_mask = batch_date < 2026-03-01`. Tidak ada validation set terpisah.
3. **Fit** `IsolationForest(...)` hanya pada baris training (`fillna(0.0)`; rasio log 0 = sama dengan baseline).
   **Tanpa label.**
4. **Skor:** `scores = -decision_function(X)`. Tanda dibalik karena sklearn memberi nilai negatif untuk outlier;
   setelah dibalik, **makin tinggi makin anomali**. Skor bisa negatif (normal) atau positif; ini **bukan
   probability** dan tidak berada di rentang 0–1.
5. **Threshold:** `np.quantile(scores[train_mask], 0.95)` → kira-kira 5% hari training akan berada di atas threshold
   (kalibrasi unsupervised). Model aktif: threshold **0.047545661432412525**.
6. Evaluasi (bila `02_Synthetic_Data/trainer_only/<v>/<s>/daily_anomaly_labels.csv` ada) dengan `confusion` untuk
   IF vs 4 detektor statistik; label **tidak** dipakai untuk fit/threshold.
7. `save_and_register(...)` menyimpan `{"model", "threshold", "features"}` ke
   `08_AI_Integration/models/batch_anomaly_iforest/<version>/model.joblib`; `--activate` → status ACTIVE.
8. File output: `06_Data_Quality_Anomaly_Detection/outputs/anomaly/anomaly_model_evaluation.json`,
   `anomaly_training_scores.csv`, `anomaly_detection_plot.png`.

**H. Execution Instructions** (menulis registry & artefak; jalankan hanya pada Lifecycle C):

```bash
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py --activate
```

**I. Output.** Registry aktif saat verifikasi: `batch_anomaly_iforest` `v20261202064039`, `training_window = "< 2026-03-01"`.

**J. Validation.**

```bash
.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql(\"SELECT model_version, status, training_window, params->>'threshold' AS threshold FROM governance.model_registry WHERE model_name='batch_anomaly_iforest'\"))"
```

Expected: tepat satu baris `ACTIVE`. `cek.py M3` → "Model anomali (Isolation Forest) dilatih & ACTIVE".

**K. Troubleshooting.** `RuntimeError: Artifact hash mismatch` saat inference → artefak diubah setelah registrasi;
latih ulang. Mengubah `features` di config hanya berlaku pada training berikutnya.

**L. Next Step.** §10 inference memakai versi ACTIVE. Lihat juga Streamlit → C. Model Development & Training →
Training, Registry & Activation.

---

## 10. Model inference

**A. Business Context.** Setiap hari batch baru harus diberi skor dengan model yang sudah disetujui, tanpa melatih
ulang, dan setiap flag harus dilihat manusia.

**B. Technical Objective.** Menilai tanggal batch run ini dengan model ACTIVE + `robust_seasonal`, menulis hasil ke
`monitoring.anomaly_results`, membuat alert WARNING untuk batch yang di-flag.

**C. Position.** Task `anomaly_inference` setelah `batch_metrics`; tidak memblokir. Setiap batch.

**D. Relevant Files.** `msig_de/anomaly_model.py` `infer(run_id, full, dates)`; `msig_de/model_registry.py`
`load_active`; `msig_de/pipeline.py` `t_anomaly_inference`; `msig_de/runtime.py` `raise_alert`;
`06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py` (manual).

**E. Prerequisites.** Model ACTIVE (bila tidak ada → hanya `robust_seasonal` ditulis, `model_version`
`NO_ACTIVE_MODEL` di ringkasan task — kondisi normal pada full load pertama sebelum `make train`).

**F. Input.** `monitoring.batch_metrics` (semua tanggal untuk baseline), tanggal terpilih: `computed_run_id = run_id`
(default), semua (FULL), atau `--dates`.

**G. Processing Logic.** `load_active` memverifikasi SHA-256 artefak lalu memuat bundle. `build_features` dihitung
ulang; hari warm-up tidak diskor IF. Untuk tiap tanggal: baris `robust_seasonal` (threshold 3.5) dan, bila model
ada, baris `isolation_forest` dengan `score = _if_score(bundle["model"], feats[bundle["features"]])` dan
**keputusan `is_anomaly = score > bundle["threshold"]`**. `review_status = PENDING_REVIEW` bila flag, else
`NOT_REQUIRED`. Upsert `ON CONFLICT (batch_date, detector, model_version)` mempertahankan keputusan manusia
(status selain PENDING_REVIEW/NOT_REQUIRED tidak ditimpa kecuali flag berubah). `t_anomaly_inference` membuat alert
`abnormal_batch_detected` (WARNING) untuk maksimal 20 anomali pertama.

**H. Execution Instructions.** Otomatis. Manual (menulis `anomaly_results`):

```bash
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py --dates 2026-07-27 2026-07-28
```

**I. Output.** `monitoring.anomaly_results` (`anomaly_id, batch_date, run_id, detector, model_version,
anomaly_score, threshold, is_anomaly, detected_at, review_status, details`), `monitoring.alerts`. Evidence skenario C:

| Tanggal | Kasus | claim_count / baseline | robust_seasonal | isolation_forest (threshold 0.0475) |
|---|---|---|---|---|
| 2026-07-27 | volume spike | 116 / 36.0 | 13.333 → **anomali** | −0.052 → normal |
| 2026-07-28 | missing batch | 0 / 34.5 | 5.874 → **anomali** | 0.061 → **anomali** |

Kedua run tetap `SUCCESS` (anomali tidak memblokir).

**J. Validation.**

```bash
.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql(\"SELECT detector, model_version, count(*) n, count(*) FILTER (WHERE is_anomaly) flagged, max(threshold) thr FROM monitoring.anomaly_results GROUP BY 1,2\"))"
```

Nilai saat verifikasi: `isolation_forest` 567 skor / 25 flag; `robust_seasonal` 581 / 41.

**K. Troubleshooting.** Tidak ada baris `isolation_forest` → belum ada model ACTIVE atau semua tanggal warm-up.

**L. Next Step.** Review manusia di Streamlit → F. Monitoring & Observability → Anomali & Baseline (keputusan
`CONFIRMED_ANOMALY` / `FALSE_POSITIVE` / `EXPECTED_BUSINESS_EVENT`, role `msig_governance_reviewer`, tercatat di
`governance.audit_log`). Contoh end-to-end: [Example C](WORKED_EXAMPLES.md#example-c--batch-anomaly) di WORKED_EXAMPLES.md.

---

## 11. Katalog lengkap Data Quality Rule (33 custom rule)

Sumber: `msig_de/quality.py` `RULES` (diverifikasi `len(RULES) == 33`). Kolom **Logic** = kondisi saat `check`
mengembalikan **True (baris gagal)**, diterjemahkan dari lambda. "Ref" = data referensi warehouse + baris
parent VALID/WARNING di batch yang sama. `_notin` menganggap NULL juga gagal.

**Kode Output** (semua rule selalu menulis 1 baris per run ke `monitoring.dq_results`, `rule_engine='CUSTOM'`):
**Q** = baris `_dq_status='QUARANTINED'`, disalin ke `staging.quarantine`, tidak dipublikasikan ·
**D** = `DUPLICATE`, `_is_duplicate=true`, disalin ke `staging.quarantine`, tidak dipublikasikan ·
**W** = `_dq_status='WARNING'`, tetap dipublikasikan · **R** = hanya dicatat (`_dq_issues`), dipublikasikan ·
**↑** = ERROR dapat tereskalasi CRITICAL (> 5% dan ≥ 5 baris) → gate FAIL.

| Rule ID | Business Context | Logic (True = gagal) | Source Columns | Severity | Action | Output |
|---|---|---|---|---|---|---|
| `CUS_PK_NOT_NULL` | Nasabah tanpa ID tidak bisa dihubungkan ke polis | `customer_id` IS NULL | customer_id | CRITICAL | QUARANTINE | Q, gate FAIL |
| `CUS_EMAIL_FORMAT` | Email salah format menggagalkan komunikasi polis | email tidak null **dan** tidak cocok regex `^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$` | email | WARNING | RECORD | W |
| `CUS_EMAIL_MISSING` | Ukuran kelengkapan kontak | email IS NULL | email | INFO | RECORD | R (tidak memengaruhi gate) |
| `CUS_PHONE_FORMAT` | Nomor HP Indonesia tidak valid | phone_number tidak null **dan** tidak cocok `^08\d{8,12}$` | phone_number | WARNING | RECORD | W |
| `CUS_DOB_VALID` | Umur mustahil merusak underwriting | date_of_birth > hari ini (WIB) **atau** < hari ini − 100 tahun | date_of_birth | ERROR | QUARANTINE | Q ↑ |
| `CUS_DUPLICATE_PERSON` | Satu orang terdaftar ganda (perlu review MDM) | token pseudonim `national_id` sudah dipakai customer_id lain di warehouse/batch, **atau** duplikat token di batch (bukan yang pertama) | national_id (via `_person_token`), customer_id | WARNING | FLAG | W |
| `POL_PK_NOT_NULL` | Polis tanpa ID tidak dapat dilacak | `policy_id` IS NULL | policy_id | CRITICAL | QUARANTINE | Q, gate FAIL |
| `POL_PRODUCT_CODE_VALID` | Polis harus untuk produk yang ada | `product_code` tidak di Ref `product_codes` | product_code | ERROR | QUARANTINE | Q ↑ |
| `POL_CUSTOMER_EXISTS` | Polis harus milik nasabah valid | `customer_id` tidak di Ref `customer_ids` | customer_id | ERROR | QUARANTINE | Q ↑ |
| `POL_STATUS_VALID` | Status di luar domain merusak laporan | `policy_status` ∉ {ACTIVE, LAPSED, MATURED, TERMINATED} | policy_status | ERROR | QUARANTINE | Q ↑ |
| `POL_DATES_VALID` | Masa pertanggungan negatif mustahil | `end_date < start_date` | start_date, end_date | ERROR | QUARANTINE | Q ↑ |
| `POL_SUM_ASSURED_PRESENT` | Uang pertanggungan wajib untuk klaim & risiko | sum_assured NULL atau ≤ 0 | sum_assured | ERROR | QUARANTINE | Q ↑ |
| `POL_PREMIUM_POSITIVE` | Premi ≤ 0 merusak pendapatan premi | annual_premium NULL atau ≤ 0 | annual_premium | ERROR | QUARANTINE | Q ↑ |
| `SCH_POLICY_EXISTS` | Jadwal tagihan harus untuk polis valid | `policy_id` tidak di Ref `policy_ids` | policy_id | ERROR | QUARANTINE | Q ↑ |
| `PAY_DUPLICATE_REFERENCE` | Pembayaran terkirim ulang menggandakan pendapatan | payment_reference sudah ada di `warehouse.fact_premium_payment` dengan payment_id lain, **atau** duplikat di batch (urut payment_id, simpan pertama) | payment_reference, payment_id | WARNING | DEDUP | D |
| `PAY_AMOUNT_PRESENT` | Pembayaran tanpa nominal tidak dapat direkonsiliasi | paid_amount NULL atau ≤ 0 | paid_amount | ERROR | QUARANTINE | Q ↑ |
| `PAY_SCHEDULE_EXISTS` | Pembayaran harus untuk tagihan yang ada | `schedule_id` tidak di Ref `schedule_ids` | schedule_id | ERROR | QUARANTINE | Q ↑ |
| `PAY_POLICY_EXISTS` | Pembayaran harus untuk polis valid | `policy_id` tidak di Ref `policy_ids` | policy_id | ERROR | QUARANTINE | Q ↑ |
| `PAY_STATUS_VALID` | Status pembayaran di luar domain | `payment_status` ∉ {FAILED, REVERSED, SUCCESS} | payment_status | ERROR | QUARANTINE | Q ↑ |
| `CLM_PK_NOT_NULL` | Klaim tanpa ID tidak dapat diproses | `claim_id` IS NULL | claim_id | CRITICAL | QUARANTINE | Q, gate FAIL |
| `CLM_DUPLICATE_CLAIM_NUMBER` | Klaim terkirim ulang tidak boleh dibayar dua kali | claim_number sudah ada di `warehouse.fact_claim` dengan claim_id lain, **atau** duplikat di batch (urut claim_id, simpan pertama) | claim_number, claim_id | WARNING | DEDUP | D |
| `CLM_POLICY_EXISTS` | Klaim harus atas polis valid | `policy_id` tidak di Ref `policy_ids` | policy_id | ERROR | QUARANTINE | Q ↑ |
| `CLM_AMOUNT_POSITIVE` | Nominal klaim ≤ 0 adalah data rusak | claimed_amount NULL atau ≤ 0 | claimed_amount | ERROR | QUARANTINE | Q ↑ |
| `CLM_AMOUNT_VS_SUM_ASSURED` | Klaim > 5× pertanggungan hampir pasti salah input | claimed_amount > 5 × sum_assured polis (polis tak dikenal → tidak gagal) | claimed_amount, policy_id (→ sum_assured) | ERROR | QUARANTINE | Q ↑ |
| `CLM_AMOUNT_ABOVE_SA_WARN` | Klaim > 110% pertanggungan perlu perhatian | claimed_amount > 1.1 × sum_assured polis | claimed_amount, policy_id | WARNING | RECORD | W |
| `CLM_INCIDENT_BEFORE_SUBMISSION` | Klaim tidak mungkin diajukan sebelum kejadian | `incident_date > submission_date` | incident_date, submission_date | ERROR | QUARANTINE | Q ↑ |
| `CLM_SUBMISSION_NOT_FUTURE` | Tanggal pengajuan di masa depan = salah input | submission_date > hari ini (WIB) | submission_date | ERROR | QUARANTINE | Q ↑ |
| `CLM_STATUS_VALID` | Status klaim di luar domain | `claim_status` ∉ {APPROVED, REJECTED, SETTLED, SUBMITTED, UNDER_ASSESSMENT} | claim_status | ERROR | QUARANTINE | Q ↑ |
| `CLM_TYPE_PRESENT` | Jenis klaim kosong (dipublikasikan sebagai UNKNOWN) | claim_type IS NULL | claim_type | WARNING | RECORD | W |
| `ASM_CLAIM_EXISTS` | Assessment harus untuk klaim yang dikenal | `claim_id` tidak di Ref `claim_ids` | claim_id | ERROR | QUARANTINE | Q ↑ |
| `ASM_DECISION_VALID` | Keputusan assessment di luar domain | `decision` ∉ {APPROVED, REJECTED} | decision | ERROR | QUARANTINE | Q ↑ |
| `SET_CLAIM_EXISTS` | Settlement harus untuk klaim yang dikenal | `claim_id` tidak di Ref `claim_ids` | claim_id | ERROR | QUARANTINE | Q ↑ |
| `SET_AMOUNT_LE_ASSESSED` | Pembayaran klaim tidak boleh melebihi nilai assessment | settled_amount > assessed_amount (assessment terbaru) + 0.01 (tanpa assessment → tidak gagal) | settled_amount, claim_id (→ assessed_amount) | ERROR | QUARANTINE | Q ↑ |

Catatan: `CUS_PK_NOT_NULL`, `POL_PK_NOT_NULL`, `CLM_PK_NOT_NULL` ber-base CRITICAL sehingga **satu** baris gagal sudah
membuat gate FAIL. Tabel `products`, `agents`, `beneficiaries`, `claim_investigation_outcomes` ada di `RULE_ORDER`
tetapi tidak punya rule bawaan (baris tetap diberi status VALID; `products` mengisi referensi `product_codes`).

---

## 12. Katalog Great Expectations suite (22 expectation)

Sumber: `msig_de/gx_suite.py` `_suites()`. `rule_id` yang tersimpan di `monitoring.dq_results` berbentuk
`<expectation_type_snake_case>:<kolom>` (contoh `expect_column_values_to_be_in_set:claim_status`;
expectation level tabel → `expect_table_columns_to_match_set:table`). Output semua expectation: 1 baris per run di
`monitoring.dq_results` (`rule_engine='GX'`) + `gx_results.json`. CRITICAL yang gagal → `GX:<rule_id>` di
`critical_rules` → gate FAIL. WARNING → dicatat saja.

| Table | Expectation (class) | Column | Parameter | mostly | Severity |
|---|---|---|---|---|---|
| claims | `ExpectTableColumnsToMatchSet` | — | `column_set = column_names("claims")`, `exact_match=False` | — | CRITICAL |
| claims | `ExpectColumnValuesToNotBeNull` | claim_id | | 1.0 (default) | CRITICAL |
| claims | `ExpectColumnValuesToBeUnique` | claim_id | | 1.0 | CRITICAL |
| claims | `ExpectColumnValuesToNotBeNull` | claim_number | | 1.0 | CRITICAL |
| claims | `ExpectColumnValuesToNotBeNull` | submission_date | | 1.0 | CRITICAL |
| claims | `ExpectColumnValuesToBeBetween` | claimed_amount | min 1, max 1e11 | 0.95 | CRITICAL |
| claims | `ExpectColumnValuesToBeInSet` | claim_status | `VALID_VALUES["claim_status"]` (5 nilai) | 0.95 | CRITICAL |
| claims | `ExpectColumnValuesToBeInSet` | claim_type | `VALID_VALUES["claim_type"]` (7 nilai) | 0.98 | WARNING |
| claims | `ExpectColumnValuesToMatchRegex` | claim_number | `^CLM-\d{8}-\d{6}$` | 0.99 | WARNING |
| policies | `ExpectColumnValuesToNotBeNull` | policy_id | | 1.0 | CRITICAL |
| policies | `ExpectColumnValuesToBeUnique` | policy_id | | 1.0 | CRITICAL |
| policies | `ExpectColumnValuesToBeInSet` | policy_status | 4 nilai | 0.95 | CRITICAL |
| policies | `ExpectColumnValuesToNotBeNull` | sum_assured | | 0.98 | WARNING |
| policies | `ExpectColumnValuesToBeInSet` | payment_frequency | 4 nilai | 1.0 | WARNING |
| customers | `ExpectColumnValuesToNotBeNull` | customer_id | | 1.0 | CRITICAL |
| customers | `ExpectColumnValuesToBeUnique` | customer_id | | 1.0 | CRITICAL |
| customers | `ExpectColumnValuesToMatchRegex` | email | `^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$` | 0.95 | WARNING |
| customers | `ExpectColumnValuesToNotBeNull` | email | | 0.95 | WARNING |
| premium_payments | `ExpectColumnValuesToNotBeNull` | payment_id | | 1.0 | CRITICAL |
| premium_payments | `ExpectColumnValuesToBeUnique` | payment_id | | 1.0 | CRITICAL |
| premium_payments | `ExpectColumnValuesToNotBeNull` | paid_amount | | 0.98 | WARNING |
| premium_payments | `ExpectColumnValuesToBeInSet` | payment_status | 3 nilai | 0.99 | CRITICAL |

**Pembagian peran GX vs custom rule:** `claimed_amount` dan `claim_status` diperiksa **dua kali** dengan tujuan
berbeda — custom rule mengarantina setiap baris buruk; GX (mostly 0.95) memblokir batch bila > 5% buruk. Pada
skenario B keduanya gagal (4 entri `critical_rules`).

---

## 13. Integrasi rule tambahan (MSIG_EXTRA_RULES)

**A. Business Context.** Unit bisnis sering meminta indikator baru. Praktikum membuktikan rule baru benar-benar
dievaluasi pipeline **tanpa** mengubah `msig_de/quality.py`.

**B–C.** Hook opsional; aktif hanya bila env `MSIG_EXTRA_RULES` di-set. Berlaku untuk **setiap** pemanggilan
`quality.evaluate` (pipeline Python, Airflow, `step10`) selama variabel itu ada.

**D. Relevant Files.** `msig_de/quality.py` `load_extra_rules`, `active_rules`; `.env.example` (baris contoh
`# MSIG_EXTRA_RULES=...` dalam keadaan ter-comment); `17_Praktikum/M3_Data_Quality_Anomaly/latihan/m3_rule_baru.py`.

**G. Processing Logic** (`load_extra_rules`):
1. Baca `os.getenv("MSIG_EXTRA_RULES")`; kosong → `[]` (perilaku default).
2. Path relatif dihitung dari root proyek (`PATHS.root`); file tidak ada → `FileNotFoundError` dengan pesan jelas.
3. File dimuat dengan `importlib` (harus file lokal tepercaya — kode di dalamnya **dieksekusi**). Error saat memuat
   → `RuntimeError` yang menyebut nama file.
4. Ambil variabel `RULES_TAMBAHAN`; setiap item harus `Rule` (else `TypeError`), severity ∈
   {INFO, WARNING, ERROR, CRITICAL} dan `table` ∈ `RULE_ORDER` (else `ValueError`), `rule_id` belum dipakai (else
   `ValueError`).
5. `active_rules()` = `RULES + load_extra_rules()`; file dibaca ulang setiap kali.

Rule tambahan diperlakukan **sama persis** dengan rule bawaan (eskalasi, status, quarantine, gate, checklist).

> **Perhatian:** bila file rule tambahan error, task `quality_gate` gagal (NO_RETRY) → run `FAILED`. Hapus atau
> beri `#` pada baris `MSIG_EXTRA_RULES` di `.env` untuk kembali ke rule bawaan.

---

## 14. Worked example: CLM_LATE_REPORTING (praktikum M3.3)

> Bagian ini menjelaskan **perilaku yang diharapkan dan kriteria validasi**. Implementasi `check` ditulis peserta
> di `17_Praktikum/M3_Data_Quality_Anomaly/latihan/m3_rule_baru.py` (TODO `M3.3-01`); solusi referensi **tidak**
> dicantumkan di sini.

**Business meaning.** Unit klaim ingin tahu klaim yang **dilaporkan lebih dari 14 hari setelah kejadian**. Pelaporan
terlambat bukan data salah — kejadiannya nyata — tetapi bisa menjadi indikator proses (nasabah tidak tahu prosedur)
atau sinyal risiko yang perlu dipantau. Threshold 14 hari adalah batas bisnis yang disepakati di skenario lab.

**Definisi rule** (sudah terisi di template, jangan diubah): `rule_id="CLM_LATE_REPORTING"`, `table="claims"`,
`severity="WARNING"`, `action="RECORD"`, `description="claim dilaporkan > 14 hari setelah incident_date"`.

**Kapan `check` harus True (rule fired untuk baris itu):**

| Kondisi baris | Hasil yang diharapkan |
|---|---|
| selisih `submission_date − incident_date` (dalam hari) **> 14** | True (terlambat) |
| selisih tepat 14 hari | False (bukan terlambat; "lebih dari") |
| selisih < 14 hari atau negatif | False (tanggal terbalik ditangani `CLM_INCIDENT_BEFORE_SUBMISSION`) |
| salah satu tanggal kosong | False (NULL ditangani rule lain) |

Kolom tanggal di staging bisa bertipe teks/objek sehingga harus dikonversi ke tipe tanggal pandas sebelum
dikurangkan. Hasil harus `pd.Series` boolean dengan index sama dengan `d`. Rule tidak memakai `r` (data referensi).

**Apa arti "rule fired":** baris itu mendapat `CLM_LATE_REPORTING` di `_dq_issues` dan, bila sebelumnya `VALID`,
`_dq_status='WARNING'`.

**Apakah dikarantina?** **Tidak.** Action `RECORD` tidak pernah menyalin ke `staging.quarantine`; baris tetap
memenuhi filter publikasi (`_dq_status IN ('VALID','WARNING')`) dan **terbit** ke `warehouse.fact_claim`.

**Apakah pipeline diblokir?** **Tidak.** WARNING tidak dieskalasi (eskalasi hanya untuk ERROR). Dengan
`allow_warnings: true`, rule yang gagal masuk `warning_rules` → gate `PASS_WITH_WARNINGS`. (Bila policy diubah ke
`allow_warnings: false`, rule ini akan membuat gate FAIL — alasan mengapa policy dikelola di config, bukan di rule.)

**Di mana hasil disimpan:**

| Lokasi | Isi |
|---|---|
| `monitoring.dq_results` | 1 baris per run: `rule_id='CLM_LATE_REPORTING'`, `rule_engine='CUSTOM'`, `severity='WARNING'`, `failed_rows`, `failure_rate`, `passed` |
| `staging.stg_claims` | `_dq_issues` memuat `CLM_LATE_REPORTING`; `_dq_status='WARNING'` |
| `gate.json` | `CLM_LATE_REPORTING` di `warning_rules` |
| `06_Data_Quality_Anomaly_Detection/outputs/dq/data_quality_checklist.md` | baris rule (bila `step10` dijalankan) |
| `monitoring.metrics` `quality_score` | turun karena satu rule lagi `passed = false` |

**Langkah integrasi** (dari [LAB M3](../17_Praktikum/M3_Data_Quality_Anomaly/LAB.md), root repository, `.venv` aktif):
1. Lengkapi TODO `M3.3-01` di file latihan.
2. Cek logika (read-only): `python 17_Praktikum/cek.py M3`.
3. Tambahkan di akhir `.env`: `MSIG_EXTRA_RULES=17_Praktikum/M3_Data_Quality_Anomaly/latihan/m3_rule_baru.py`.
4. Jalankan 1 hari bisnis + pipeline incremental, lalu checklist (keduanya **menulis** DB):
   `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1` dan
   `python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py`.
5. Expected: `step05` → `"status": "SUCCESS"`; `step10` → `"gate": "PASS_WITH_WARNINGS"`; checklist memuat
   `CLM_LATE_REPORTING`.

**Bagaimana `cek.py` (`cek_m3`) memvalidasi:**

| Pemeriksaan | Cara kerja di `17_Praktikum/cek.py` |
|---|---|
| Rule terdefinisi | Memuat `RULES_TAMBAHAN` dari file latihan (`muat_modul`), mencari objek `Rule` dengan `rule_id == "CLM_LATE_REPORTING"` |
| Severity WARNING + action RECORD | Membandingkan atribut; pesan "klaim terlambat bukan data salah → jangan ERROR/QUARANTINE" |
| Hasil rule benar pada data staging | Ambil run terbaru yang punya baris di `staging.stg_claims`, baca dengan `read_stg` (role `msig_staging_processor`), jalankan `rule.check(df, {})`, lalu bandingkan **baris per baris** (`Series.equals`) dengan referensi independen `_ref_late_reporting` milik pemeriksa (tidak bergantung pada `kunci/`) |
| Rule ikut dievaluasi pipeline | `SELECT count(*) FROM monitoring.dq_results WHERE rule_id = 'CLM_LATE_REPORTING'` > 0 |

Evidence pemeriksaan pada template asli (belum dikerjakan), 2026-12-13: dua pemeriksaan pertama LULUS; "hasil rule
benar" **GAGAL** — `gagal: 0 baris · seharusnya 4319 (dari 18,559, run full_20261213T043808_a3d34b)`; "ikut dievaluasi
pipeline" **GAGAL** — 0 baris (hook belum diaktifkan; `monitoring.dq_results` belum memuat rule ini). Ini perilaku
yang diharapkan untuk template.

> **TRAINER ONLY:** solusi referensi ada di `17_Praktikum/M3_Data_Quality_Anomaly/kunci/` (tidak ikut paket
> peserta). Verifikasi kunci: `python 17_Praktikum/cek.py M3 --kunci`. Catatan fasilitasi:
> `17_Praktikum/CATATAN_TRAINER.md`.

Streamlit: E. Workshop M1–M8 → Modul M1–M8 + cek.py; hasil DQ di F. Monitoring & Observability → Profiling & Data
Quality. Contoh perjalanan rule ERROR sampai incident: [Example B](WORKED_EXAMPLES.md#example-b--data-quality-failure) di WORKED_EXAMPLES.md.

---

## 15. Evidence aktual dan hasil evaluasi

**Full load V1 medium** (run `full_20261202T064024_9fbede`, `15_Execution_Evidence/04_fundamentals/step04_full_load_stdout.json`):
quarantined customers 10, policies 49, premium_payments 335 (+113 dedup), claims 374 (+151 dedup), semua
rekonsiliasi `PASS`; gate `PASS_WITH_WARNINGS`. Run full terbaru `full_20261213T043808_a3d34b`: 55 hasil DQ
(33 custom + 22 GX), 27 custom gagal (0 CRITICAL), 22 GX lolos, 2,222 entri quarantine.

**Skenario B** (`dq_failure`, `15_Execution_Evidence/11_scenarios/scenario_B.json`): lihat §5 dan §7 → `BLOCKED`.

**Evaluasi detektor V1** (model `batch_anomaly_iforest:v20261202064039`, threshold 0.0475;
`15_Execution_Evidence/06_dq_anomaly/step11_train_anomaly.json`; ground truth trainer-only, hari gradual drift
dilaporkan terpisah):

| Detector | Test period (P / R / F1) | Full window (P / R / F1) | Drift days flagged |
|---|---|---|---|
| **robust_seasonal** | 0.80 / 1.00 / **0.889** | 0.462 / 0.857 / 0.600 | 6/61 |
| isolation_forest | 0.50 / 0.25 / 0.333 | 0.304 / 0.500 / 0.378 | 4/61 |
| rolling_iqr | 1.00 / 0.25 / 0.400 | 0.875 / 0.500 / 0.636 | 2/61 |
| moving_average_zscore | 1.00 / 0.25 / 0.400 | 1.000 / 0.429 / 0.600 | 2/61 |
| global_zscore | 1.00 / 0.25 / 0.400 | 1.000 / 0.286 / 0.444 | 2/61 |

Interpretasi:
- Test window hanya berisi 4 point anomaly → metrik test sangat sensitif; bandingkan juga full window.
- Baseline statistik yang memahami musiman (`robust_seasonal`) mengungguli Isolation Forest pada data ini; contoh
  skenario C: spike 116 klaim tertangkap `robust_seasonal` (13.333) tetapi tidak oleh IF (−0.052 < 0.0475).
- Gradual drift (amount +60% selama 61 hari) hampir tidak tertangkap detektor titik → butuh drift monitoring
  terpisah (lihat [known_limitations.md](known_limitations.md)).
- `06_Data_Quality_Anomaly_Detection/outputs/anomaly/anomaly_model_evaluation.json` berisi evaluasi **training
  terakhir** (path bersama); angka di atas berasal dari evidence bootstrap.

---

## 16. Validation checklist

| # | Cek | Command / lokasi | Expected |
|---|---|---|---|
| 1 | Unit test DQ, anomali, security | `.venv/bin/python -m pytest 14_Testing/tests/test_unit_schema_dq.py 14_Testing/tests/test_unit_ai.py 14_Testing/tests/test_unit_security.py -q` | semua lulus (21 test, EXECUTION VERIFIED 2026-12-13) |
| 2 | Jumlah rule | `.venv/bin/python -c "from msig_de.quality import RULES; print(len(RULES))"` | `33` |
| 3 | Hasil DQ run terakhir | query §4.J | 33 custom + 22 GX untuk full load |
| 4 | Gate | `gate.json` / `monitoring.pipeline_runs.gate_decision` | PASS / PASS_WITH_WARNINGS / FAIL konsisten dengan status run |
| 5 | Model anomali | query §9.J | 1 versi ACTIVE |
| 6 | Inference | query §10.J | ada baris `isolation_forest` dan `robust_seasonal` |
| 7 | Checker M3 | `python 17_Praktikum/cek.py M3` | LULUS semua setelah latihan selesai |
| 8 | Streamlit | `make app` → http://127.0.0.1:8501, F. Monitoring & Observability → Profiling & Data Quality / Anomali & Baseline | data sama dengan query di atas |

Dokumen terkait: [ai_runtime_use_cases.md](ai_runtime_use_cases.md) · [WORKED_EXAMPLES.md](WORKED_EXAMPLES.md) ·
[runbook_incidents.md](runbook_incidents.md) · [configuration_reference.md](configuration_reference.md) ·
[STREAMLIT_END_TO_END_TRACEABILITY.md](STREAMLIT_END_TO_END_TRACEABILITY.md).
