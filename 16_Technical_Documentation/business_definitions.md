# Business Definitions (SYNTHETIC)

Dokumen ini adalah **business glossary** project: definisi istilah bisnis asuransi yang dipakai di data, aturan bisnis
yang ditegakkan pipeline, dan **rumus setiap metric/derived feature** persis seperti di kode (Python & SQL). Untuk tiap
metric dijelaskan arti bisnis, formula, kolom sumber, grain, unit, penanganan NULL, contoh perhitungan, dan keterbatasan.
Setiap aturan diberi label apakah ia **asumsi training sintetis** atau konsep yang memang berlaku di industri.

- **Audience**: peserta (data engineer/analyst), trainer, reviewer bisnis.
- **Prerequisites**: [data_dictionary.md](data_dictionary.md) (struktur tabel), [configuration_reference.md](configuration_reference.md) (threshold).
- **Last verified**: 2026-12-13 (rumus dicocokkan dengan source code; contoh angka dari query read-only ke database lokal
  dataset V1/medium, kecuali yang berlabel ILLUSTRATIVE EXAMPLE).

> **PENTING — data dan aturan sintetis.** Semua data, produk, threshold, dan skenario dibuat untuk pelatihan dan
> **tidak** merepresentasikan data, sistem, kebijakan underwriting/klaim, maupun ketentuan MSIG Life. Angka seperti
> "klaim > 5× sum assured dikarantina" atau "late arrival > 3 hari" adalah **asumsi desain training**, bukan ketentuan
> regulator (mis. OJK) atau kebijakan perusahaan. Di dunia nyata aturan tsb. berasal dari polis (policy wording),
> pedoman underwriting/klaim internal, dan regulasi yang berlaku — semuanya di luar cakupan project ini.

> **Istilah dasar**
> - **Grain**: "satu baris mewakili apa" (mis. satu klaim, satu hari, satu bulan × produk).
> - **Derived feature**: kolom hasil perhitungan dari kolom lain, dipakai model ML atau laporan.
> - **As-of**: dihitung hanya dengan informasi yang sudah ada pada tanggal tertentu (tanpa melihat masa depan).
> - **Data mart**: tabel ringkasan siap-analisis yang dibangun dari star schema warehouse.

---

## Daftar Isi

1. [Label klasifikasi aturan](#1-label-klasifikasi-aturan)
2. [Entitas inti](#2-entitas-inti)
3. [Atribut klaim dan polis](#3-atribut-klaim-dan-polis)
4. [Derived feature model risiko klaim](#4-derived-feature-model-risiko-klaim)
5. [Claim risk score dan kategori](#5-claim-risk-score-dan-kategori)
6. [Batch, batch metrics, dan batch anomaly](#6-batch-batch-metrics-dan-batch-anomaly)
7. [Data freshness, watermark, dan SLA](#7-data-freshness-watermark-dan-sla)
8. [Data Quality violation, quarantine, quality gate](#8-data-quality-violation-quarantine-quality-gate)
9. [Metric data mart](#9-metric-data-mart)
10. [Proses perhitungan derived metric (struktur A–L)](#10-proses-perhitungan-derived-metric-struktur-al)

---

## 1. Label klasifikasi aturan

| Label | Arti |
|---|---|
| **[INDUSTRI]** | Konsep umum asuransi/data engineering yang memang dipakai di industri (definisinya umum, implementasinya di project bisa disederhanakan). |
| **[SINTETIS]** | Angka/aturan yang ditetapkan khusus untuk skenario training; tidak boleh dianggap ketentuan nyata. |
| **[TEKNIS]** | Aturan engineering project (bukan aturan bisnis), mis. threshold anomaly, grain batch. |

---

## 2. Entitas inti

| Istilah | Definisi di project | Tabel / grain | Label |
|---|---|---|---|
| **Customer** (nasabah) | Orang yang memiliki polis. Identitas langsung (nama, `national_id`, email, telepon) adalah PII; di warehouse nasabah juga diberi `customer_pseudo_id` (token HMAC dari `national_id`, atau `customer_code` bila kosong) | `source.customers` (1 baris = 1 `customer_id`) → `warehouse.dim_customer` | [INDUSTRI] konsep; data [SINTETIS] |
| **Agent** | Tenaga pemasar yang menjual polis; atribut `region` agen dipakai di mart kinerja polis | `source.agents` → `warehouse.dim_agent` | [INDUSTRI] |
| **Product** | Produk asuransi (`product_line`: HEALTH, LIFE, ACCIDENT, UNIT_LINK, EDUCATION, CRITICAL_ILLNESS) dengan batas `min/max_sum_assured`, `waiting_period_days` | `source.products` → `warehouse.dim_product` | Produk [SINTETIS] |
| **Policy** (polis) | Kontrak asuransi milik satu customer untuk satu produk, dengan `sum_assured`, `annual_premium`, `payment_frequency`, `policy_status` ∈ {ACTIVE, LAPSED, TERMINATED, MATURED} | `source.policies` (1 baris = 1 `policy_id`) → `warehouse.dim_policy` | [INDUSTRI] |
| **Premium schedule / payment** | Jadwal cicilan premi (`due_date`, `due_amount`) dan pembayarannya (`payment_status` ∈ {SUCCESS, FAILED, REVERSED}) | `source.premium_schedules`, `source.premium_payments` → `fact_premium_schedule`, `fact_premium_payment` | [INDUSTRI] |
| **Claim** (klaim) | Permintaan manfaat atas polis. `claim_type` ∈ {HOSPITALIZATION, OUTPATIENT, SURGERY, CRITICAL_ILLNESS, DEATH, ACCIDENT, DISABILITY}; grain `warehouse.fact_claim` = satu `claim_id` (duplikat `claim_number` dibuang sebelum publish) | `source.claims` → `warehouse.fact_claim` | [INDUSTRI] |
| **Claim lifecycle** | SUBMITTED → UNDER_ASSESSMENT → APPROVED / REJECTED → SETTLED (domain di `msig_de/contracts.py::VALID_VALUES["claim_status"]`) | `claim_status`; assessment & settlement di `fact_claim` kolom `assessed_amount`, `decision`, `settled_amount`, `settlement_date` | [INDUSTRI] disederhanakan |
| **Investigation outcome** | Hasil investigasi khusus klaim; `special_investigation_flag` (0/1) adalah **label** model risiko, baru diketahui berminggu-minggu setelah submission | `source.claim_investigation_outcomes` | Label [SINTETIS] (dibangkitkan generator) |

---

## 3. Atribut klaim dan polis

### 3.1 Incident date dan submission date

| Istilah | Arti | Kolom | Aturan yang ditegakkan | Label |
|---|---|---|---|---|
| **Incident date** | Tanggal kejadian yang diklaim (masuk RS, kecelakaan, meninggal) | `claims.incident_date` (DATE) → `fact_claim.incident_date_key` (YYYYMMDD) | `CLM_INCIDENT_BEFORE_SUBMISSION` (ERROR, QUARANTINE): `incident_date <= submission_date` | Aturan logis [INDUSTRI]; severity [SINTETIS] |
| **Submission date** | Tanggal klaim diajukan nasabah | `claims.submission_date` → `fact_claim.submission_date_key` | `CLM_SUBMISSION_NOT_FUTURE` (ERROR): tidak boleh setelah "hari ini" menurut Asia/Jakarta (`quality.py::_today`) | [INDUSTRI] |
| **Arrival / created_at** | Waktu record **tiba** di sistem source (bukan tanggal bisnis) | `claims.created_at` (TIMESTAMPTZ) | Dipakai untuk batch harian & late arrival | [TEKNIS] |

Contoh nyata: klaim `claim_id = 2` (HOSPITALIZATION): `incident_date_key = 20241228`, `submission_date_key = 20250101`
→ selisih 4 hari, lolos aturan.

### 3.2 Claim amount dan sum assured

| Istilah | Arti | Kolom / unit | Aturan | Label |
|---|---|---|---|---|
| **Claim amount** (`claimed_amount`) | Nominal yang diajukan | `claims.claimed_amount` NUMERIC(18,2), Rupiah (IDR) | `CLM_AMOUNT_POSITIVE` (ERROR): > 0 dan tidak NULL; `CLM_AMOUNT_VS_SUM_ASSURED` (ERROR, QUARANTINE): ≤ 5 × sum assured; `CLM_AMOUNT_ABOVE_SA_WARN` (WARNING, RECORD): > 1.1 × sum assured | Faktor 5× dan 1.1× [SINTETIS] |
| **Sum assured** (uang pertanggungan) | Nilai manfaat maksimum polis | `policies.sum_assured` NUMERIC(18,2), IDR | `POL_SUM_ASSURED_PRESENT` (ERROR): tidak NULL dan > 0 | Konsep [INDUSTRI] |
| **Assessed / settled amount** | Nominal yang disetujui assessor / dibayarkan | `fact_claim.assessed_amount`, `settled_amount` | `SET_AMOUNT_LE_ASSESSED` (ERROR): settled ≤ assessed + 0.01 | [INDUSTRI] |

Catatan generator [SINTETIS]: klaim medis berdistribusi lognormal; CRITICAL_ILLNESS/DEATH/DISABILITY dibangkitkan sebagai
persentase sum assured (`msig_de/synthetic.py`), sehingga rata-rata amount sangat dipengaruhi klaim DEATH/CI (heavy tail).

### 3.3 Late reporting / late-arriving claim

- **Arti bisnis**: klaim yang datanya baru masuk ke sistem lama setelah tanggal pengajuan (feed terlambat). Ini **bukan**
  keterlambatan pelaporan nasabah (incident → submission); project tidak menghitung metric incident-to-submission.
- **Formula** (SQL, `msig_de/warehouse.py` UPSERT `fact_claim`, dan `anomaly.py::BATCH_METRICS_SQL`):
  ```sql
  arrival_lag_days = (created_at AT TIME ZONE 'Asia/Jakarta')::date - submission_date
  is_late_arrival  = arrival_lag_days > 3
  ```
- **Source columns**: `stg_claims.created_at`, `stg_claims.submission_date`. **Grain**: per klaim. **Unit**: hari (integer).
- **Null handling**: bila salah satu NULL → hasil NULL (`is_late_arrival` NULL, tidak dihitung terlambat).
- **Contoh**: `claim_id = 16328`, `submission_date_key = 20260606`, `arrival_lag_days = 21` → `21 > 3` → late.
  Di seluruh `fact_claim` (18.061 klaim), rata-rata `is_late_arrival` = 0.0333 (3.3%).
- **Keterbatasan**: batas 3 hari **[SINTETIS]**; timezone dipaku Asia/Jakarta; `created_at` adalah waktu sistem source
  sintetis (generator menyuntikkan late arrival 4–45 hari dan "late batch").

### 3.4 Claim frequency

Project tidak punya satu kolom bernama "claim frequency"; frekuensi klaim diukur dengan dua derived feature as-of:
`prior_claim_count` (per polis) dan `claims_last_365d` (per customer) — lihat [§4](#4-derived-feature-model-risiko-klaim).
Di level agregat, `mart_claims_monthly.claim_count` adalah jumlah klaim per bulan submission × produk × region.

---

## 4. Derived feature model risiko klaim

Semua dihitung di `msig_de/risk.py::build_features(claims, ref)` **as-of `submission_date`**: hanya kejadian yang
**strictly sebelum** tanggal submission yang dihitung, sehingga fitur saat training sama dengan yang tersedia saat klaim
baru masuk. `ref` berasal dari `risk.py::load_reference` (warehouse + baris staging valid run berjalan). Hasil disimpan ke
`staging.enriched_claims` (per run) lalu sebagian kolom ke `warehouse.fact_claim`. Grain semua fitur: **per klaim**.
Label semua definisi fitur: [TEKNIS] (pilihan desain model training); konsepnya umum di industri.

| Feature | Business meaning | Formula (kode) | Source columns | Unit | Null handling |
|---|---|---|---|---|---|
| `log_claimed_amount` | Besar klaim, diredam skala log | `np.log1p(claimed_amount.clip(lower=0))` | `claims.claimed_amount` | log(IDR+1) | amount NULL → NaN (klaim seperti itu umumnya sudah dikarantina rule `CLM_AMOUNT_POSITIVE` sebelum diskor) |
| `coverage_ratio` | Proporsi klaim terhadap uang pertanggungan | `claimed_amount / sum_assured`; ±inf → NaN | `claims.claimed_amount`, `policies.sum_assured` | rasio | Polis tak ditemukan / sum_assured 0 → NaN; baris NaN **dibuang** saat training (`dropna`) |
| `policy_tenure_days` | Umur polis saat klaim (klaim dini = risiko lebih tinggi) | `(submission_date - start_date).days` | `claims.submission_date`, `policies.start_date` | hari | Polis tak ditemukan → NaN (dibuang saat training); di `enriched_claims` NaN → 0 |
| `prior_claim_count` | Jumlah klaim sebelumnya pada **polis yang sama** | count klaim `policy_id` sama dengan `submission_date_h < submission_date` | `claims.policy_id`, `submission_date` | klaim | tidak ada → 0 |
| `claims_last_365d` | Frekuensi klaim **customer** (semua polisnya) 365 hari terakhir | count klaim `customer_id` sama dengan `submission_date - 365 hari <= submission_date_h < submission_date` | `claims` + `policies.customer_id` | klaim | tidak ada → 0 |
| `late_payment_ratio` | Kedisiplinan bayar premi | porsi pembayaran SUCCESS dengan `payment_date < submission_date` yang `days_late > 7` | `premium_payments.payment_date`, `days_late` (= `payment_date - due_date`) | rasio 0–1 | tanpa pembayaran → 0.0 |
| `missed_payment_count` | Jumlah cicilan yang tertunggak | count jadwal dengan `due_date < submission_date - 30 hari` dan (belum pernah dibayar **atau** pembayaran pertama ≥ submission_date) | `premium_schedules.due_date`, pembayaran pertama per `schedule_id` | cicilan | tidak ada → 0 |
| `claim_type` | Jenis klaim (kategori) | as-is | `claims.claim_type` | kategori | NULL → `'UNKNOWN'` |
| `product_line` | Lini produk (kategori) | dari `dim_product` | `products.product_line` | kategori | NULL → `'UNKNOWN'` |

Fitur numerik di-standardisasi (`StandardScaler`) dan kategori di-one-hot (`OneHotEncoder(handle_unknown="ignore")`) di
dalam pipeline sklearn (`risk.py::_pipe`). Kolom yang **dilarang** sebagai fitur karena leakage (status, decision,
assessed/settled amount, settlement date, outcome, label) dijaga `risk.py::assert_no_leakage`.

**Contoh perhitungan (data nyata, `claim_id = 2`)**:

| Langkah | Nilai |
|---|---|
| `claimed_amount` | 23.311.000 |
| `sum_assured` polis | 929.000.000 |
| `coverage_ratio` = 23.311.000 / 929.000.000 | **0.025093** (sama dengan `staging.enriched_claims`) |
| `start_date` → `submission_date` | 2024-05-16 → 2025-01-01 |
| `policy_tenure_days` | **230** |
| `prior_claim_count`, `claims_last_365d`, `late_payment_ratio`, `missed_payment_count` | 0, 0, 0.0, 0 (klaim di awal histori) |
| `log_claimed_amount` = ln(1 + 23.311.000) | ≈ 16.9644 |

**Keterbatasan**: histori dimulai 2025-01-01, sehingga klaim awal selalu punya frekuensi 0 (cold start); `days_late > 7`
dan `30 hari` adalah ambang [SINTETIS]; pembayaran non-SUCCESS diabaikan.

---

## 5. Claim risk score dan kategori

- **Business meaning**: estimasi probabilitas (0–1) bahwa klaim akan memerlukan **special investigation**. **Advisory
  only** — dipakai untuk memprioritaskan review manusia, tidak pernah meng-approve/menolak klaim. [TEKNIS]/[SINTETIS]
- **Formula**: `claim_risk_score = model.predict_proba(features)[:, 1]`, dibulatkan 4 desimal (`risk.py::score_run`),
  dengan model ACTIVE `claim_risk_classifier` (LogisticRegression atau RandomForest; dipilih dengan aturan parsimony:
  RF hanya bila PR-AUC test > LR + 0.01).
- **Kategori** (`risk.py::categorize`, threshold dari `config.yaml › risk_model.thresholds`):
  `HIGH` bila score ≥ 0.30; `MEDIUM` bila 0.15 ≤ score < 0.30; `LOW` bila score < 0.15. Ambang [SINTETIS].
- **Label training**: `special_investigation_flag` dengan `outcome_date <= 2026-04-30` (label cutoff); split train/test
  kronologis `submission_date < 2026-01-01`. Label sendiri dibangkitkan generator sintetis dari pola risiko tersembunyi
  (detail hanya di kode generator dan ground truth trainer-only; tidak dipakai sebagai fitur).
- **Grain/unit**: per klaim; probabilitas (tanpa satuan). Tidak ada class re-weighting, jadi skor berada di skala base rate.
- **Null handling**: tanpa model ACTIVE → task `claim_risk_classification` mengembalikan `NO_ACTIVE_MODEL`, kolom risiko di
  `fact_claim` NULL. Saat UPSERT ulang tanpa skor baru, nilai lama dipertahankan (`COALESCE(EXCLUDED..., existing)`).
  Skor di luar [0,1] → `write_enrichment` menolak (`ValueError`).
- **Contoh nyata**: `claim_id = 2` → score 0.1493 → `< 0.15` → **LOW** (tipis di bawah MEDIUM). Distribusi
  `warehouse.fact_claim`: LOW 11.670, MEDIUM 5.232, HIGH 1.159.
- **Keterbatasan**: model dilatih pada data sintetis; tidak ada validation set terpisah; tidak ada fairness review; skor
  bukan keputusan klaim. Lihat [MASTER §6.2](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#62-claim-risk-model).

---

## 6. Batch, batch metrics, dan batch anomaly

### 6.1 Batch

**Batch** = semua record klaim yang **tiba** (`created_at`, Asia/Jakarta) pada satu hari kalender. Berbasis kedatangan,
bukan tanggal submission, sehingga feed yang hilang/terlambat terlihat sebagai penurunan lalu lonjakan. [TEKNIS]

### 6.2 Batch metrics (`monitoring.batch_metrics`, grain = 1 baris per `batch_date`)

Dihitung `msig_de/anomaly.py::compute_batch_metrics` dengan `BATCH_METRICS_SQL` atas **versi staging terbaru tiap klaim**
(`DISTINCT ON (claim_id) ... ORDER BY claim_id, _transformed_at DESC`) dari `staging.stg_claims`.

| Metric | Formula | Unit | Null handling |
|---|---|---|---|
| `claim_count` | `count(*)` per batch_date | klaim | hari tanpa kedatangan diisi **0** (reindex kalender) agar batch hilang terlihat |
| `is_dup` (per baris) | `row_number() OVER (PARTITION BY claim_number ORDER BY claim_id) > 1` | bool | — |
| `total_claimed_amount` | `sum(claimed_amount)` untuk `claimed_amount > 0 AND NOT is_dup` | IDR | hari kosong → NULL |
| `mean_claimed_amount` | `avg(claimed_amount)` (filter sama) | IDR | idem |
| `median_claimed_amount` | `percentile_cont(0.5)` (filter sama) | IDR | idem |
| `missing_rate` | `avg((claim_type IS NULL OR claimed_amount IS NULL)::int)` | rasio | hari kosong → 0.0 |
| `duplicate_rate` | `avg(is_dup::int)` | rasio | → 0.0 |
| `invalid_rate` | `avg(is_invalid::int)`; invalid = amount NULL/≤0, status di luar domain, atau `incident_date > submission_date` | rasio | → 0.0 |
| `late_arrival_rate` | `avg(is_late::int)`; late = arrival lag > 3 hari | rasio | → 0.0 |
| `product_volume` | JSON `{claim_type: count}` (NULL type → `UNKNOWN`) | JSON | → `{}` |
| `freshness_hours` | `EXTRACT(EPOCH FROM now() - max(created_at))/3600` | jam | — (berubah setiap dihitung ulang) |

**Contoh nyata** (`batch_date = 2026-03-09`): `claim_count = 38`, `late_arrival_rate = 0.02632` = 1/38 (satu klaim tiba
> 3 hari setelah submission), `duplicate_rate = 0.0`, `median_claimed_amount = 6.860.000`, `mean_claimed_amount ≈ 287.088.800`
(mean ≫ median karena heavy tail klaim DEATH/CI — alasan model memakai median).

### 6.3 Feature anomaly (`anomaly.py::build_features`, grain = per batch_date)

| Feature | Formula | Catatan |
|---|---|---|
| `seasonal_baseline` | median `claim_count` 4 hari **sama-weekday** sebelumnya (`shift(1).rolling(4, min_periods=2)`) | menangkap pola mingguan |
| `median_baseline` | median `median_claimed_amount` 28 hari sebelumnya (`rolling_window_days`, min 7) | — |
| `log_count_ratio` | `ln((claim_count + 1) / (seasonal_baseline + 1))` | 0 = normal; + lonjakan; − penurunan |
| `log_median_ratio` | `ln((median_claimed_amount + 1) / (median_baseline + 1))`; median NULL diganti baseline | pergeseran nominal |
| `missing_rate`, `duplicate_rate`, `invalid_rate`, `late_arrival_rate` | langsung dari batch metrics | — |

ILLUSTRATIVE EXAMPLE: `claim_count = 45`, `seasonal_baseline = 37` → `log_count_ratio = ln(46/38) ≈ 0.191` (≈ 21% di atas
pola hari yang sama). Hari warm-up (baseline belum ada) bernilai NaN dan **tidak diskor** Isolation Forest.

### 6.4 Batch anomaly

- **Business meaning**: hari yang perilakunya menyimpang dari pola historis (volume, nominal, kualitas) sehingga perlu
  **investigasi manusia** — bukan penolakan otomatis. [TEKNIS]
- **Detektor yang ditulis ke `monitoring.anomaly_results`** (grain: `batch_date × detector × model_version`):
  1. `isolation_forest`: `anomaly_score = -decision_function(features)`; anomali bila `score > threshold`, threshold =
     kuantil 0.95 skor hari training (model ACTIVE saat ini: 0.0475). Skor **bukan probabilitas**.
  2. `robust_seasonal`: anomali bila |robust z volume| > 3.5 atau |robust z median amount| > 3.5 atau `claim_count = 0`
     atau salah satu rate kualitas > 0.10. Robust z = `(x - baseline) / max(1.4826·MAD, batas bawah)`.
- **Efek**: flag → `review_status = PENDING_REVIEW`, alert Prometheus `AbnormalBatchVolume`. **Tidak** memengaruhi quality gate.
- **Evidence**: 567 skor IF dengan 25 flag; 581 skor robust_seasonal dengan 41 flag (2026-12-13).
- **Keterbatasan**: ambang 3.5 dan 0.10 hard-code; anomali yang disuntikkan generator adalah ground truth trainer-only.
  Detail: [data_quality_and_anomaly.md](data_quality_and_anomaly.md).

---

## 7. Data freshness, watermark, dan SLA

| Istilah | Definisi / formula | Sumber | Unit | Label |
|---|---|---|---|---|
| **Data freshness (source)** | `now() - max(source.claims.updated_at)` | `etl.py::source_availability` → `source_freshness_hours` | jam | [TEKNIS] |
| **Freshness SLA** | breach bila `source_freshness_hours > freshness_sla_hours` (26) — hanya dilaporkan | config `pipeline.freshness_sla_hours` | jam | [SINTETIS] |
| **Watermark** | checkpoint `(updated_at, pk)` terakhir yang **sudah dipublish dan direkonsiliasi** per tabel | `monitoring.watermarks` | timestamp + id | [INDUSTRI] pola umum |
| **Watermark source lag** | `max(source.<t>.updated_at) - watermarks.last_updated_at` (claims, policies, premium_payments, customers) | `pipeline.py` task `update_metrics` → `monitoring.metrics` `watermark_source_lag_seconds`; alert `FreshnessLag` > 93600 s | detik | [TEKNIS] |
| **Watermark lag hours** | `now() - min(watermarks.last_updated_at)` | metric `watermark_lag_hours` | jam | [TEKNIS] |
| **Batch freshness** | `freshness_hours` di batch metrics (lihat §6.2) | `monitoring.batch_metrics` | jam | [TEKNIS] |

Keterbatasan: pada lingkungan training yang tidak menerima data baru setiap hari, freshness akan terus naik (mis.
`freshness_hours` ribuan jam pada batch terakhir) — ini sifat data sintetis statis, bukan kegagalan pipeline.

---

## 8. Data Quality violation, quarantine, quality gate

| Istilah | Definisi | Label |
|---|---|---|
| **Data Quality violation** | Satu baris gagal satu rule (`Rule.check` bernilai True). Dicatat agregat per rule per run di `monitoring.dq_results` (`evaluated_rows`, `failed_rows`, `failure_rate = failed_rows / evaluated_rows`, `passed = failed_rows == 0`) dan per baris di `staging.stg_<t>._dq_issues` | [INDUSTRI] konsep |
| **Severity** | INFO / WARNING / ERROR / CRITICAL per rule (`quality.py::RULES`) | Penetapan severity [SINTETIS] |
| **Escalation** | ERROR → CRITICAL bila `failure_rate > 0.05` **dan** `failed_rows >= 5` (masalah sistemik) | [SINTETIS] |
| **Quarantine** | Baris gagal rule ber-action QUARANTINE (severity ERROR/CRITICAL) atau DEDUP; disalin ke `staging.quarantine`, tidak dipublish | [INDUSTRI] pola |
| **Duplicate claim** | `claim_number` yang sudah ada dengan `claim_id` lain (resend feed) → `DUPLICATE`, `_is_duplicate = true` (rule `CLM_DUPLICATE_CLAIM_NUMBER`, WARNING/DEDUP) | [SINTETIS] skenario |
| **Duplicate person** | `national_id` yang sama (dibandingkan sebagai token HMAC `_person_token`, bukan PII mentah) pada `customer_id` lain → flag WARNING, `dim_customer.is_duplicate_suspect` | [SINTETIS] |
| **Quality gate** | Keputusan per run: `FAIL` bila ada rule severity `block_on` (CRITICAL) gagal; `PASS_WITH_WARNINGS` bila ada WARNING/ERROR gagal; selain itu `PASS` (`quality.py::decide_gate`) | [TEKNIS] |
| **Quality score** | `count(passed) / count(*)` hasil rule satu run (custom + GX) → metric `quality_score` | [TEKNIS] |

**Contoh nyata eskalasi** (`monitoring.dq_results`): `CLM_AMOUNT_POSITIVE`, `evaluated_rows = 72`, `failed_rows = 13`,
`failure_rate = 13/72 = 0.18056` > 0.05 dan 13 ≥ 5 → severity CRITICAL (`base_severity` ERROR) → gate FAIL (skenario
uji). Bandingkan full load: rule yang sama gagal 52 dari 17.191 baris (`0.00302` ≤ 0.05) → tetap ERROR, 52 baris
dikarantina, gate `PASS_WITH_WARNINGS`.

---

## 9. Metric data mart

Dibangun ulang setiap run oleh `04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql` (dipanggil
`warehouse.py::refresh_marts`, `TRUNCATE` + `INSERT`). Setiap mart mengagregasi **satu fact** pada grain-nya sendiri lalu
join dimensi kecil — tidak ada join fact-to-fact (mencegah double counting).

### 9.1 `warehouse.mart_claims_monthly` — grain: `year_month` (bulan submission) × `product_code` × `region` (region customer)

| Metric | Formula | Unit | Null handling |
|---|---|---|---|
| `claim_count`, `settled_count`, `rejected_count` | `count(*)`, filter `claim_status = 'SETTLED'` / `'REJECTED'` | klaim | — |
| `total_claimed` / `total_settled` | `sum(claimed_amount)` / `COALESCE(sum(settled_amount), 0)` | IDR | settled NULL → 0 |
| `approval_rate` | `count(status IN (APPROVED, SETTLED)) / NULLIF(count(status IN (APPROVED, SETTLED, REJECTED)), 0)`, 4 desimal | rasio | tanpa klaim terputus → NULL |
| `avg_days_to_settle` | `avg(days_to_settle)` untuk SETTLED; `days_to_settle = settlement_date - submission_date` | hari | — |
| `high_risk_count` | `count(claim_risk_category = 'HIGH')` | klaim | skor NULL tidak dihitung |
| region | `COALESCE(dim_customer.region, 'UNKNOWN')` | — | — |

Contoh nyata (2026-03, HS-SILVER, JABODETABEK): 106 klaim, 88 SETTLED, 18 REJECTED → `approval_rate = 88 / (88 + 18)
= 0.8302`; `avg_days_to_settle = 25.34`; `high_risk_count = 9`.

### 9.2 `warehouse.mart_premium_collection_monthly` — grain: `year_month` (bulan jatuh tempo) × `product_code` × `payment_frequency`

| Metric | Formula | Unit |
|---|---|---|
| `installments_due` / `amount_due` | `count(*)` / `sum(due_amount)` jadwal dengan `schedule_status <> 'PENDING'` | cicilan / IDR |
| `installments_paid` / `amount_collected` | jadwal yang punya pembayaran SUCCESS (pra-agregasi per `schedule_id`) / `sum(paid_amount)` | cicilan / IDR |
| `collection_rate` | `amount_collected / NULLIF(amount_due, 0)` | rasio |
| `avg_days_late` | `avg(max(days_late) per schedule)`; `days_late = payment_date - due_date` | hari |

Contoh nyata (2026-03, EDU-01, MONTHLY): `58.391.250,03 / 66.404.166,69 = 0.8793`; 56 dari 62 cicilan terbayar; rata-rata
telat 3.04 hari.

### 9.3 `warehouse.mart_policy_performance` — grain: `product_code` × `agent_region` (region agen; all time)

| Metric | Formula | Unit |
|---|---|---|
| `policies_total` / `policies_active` / `policies_lapsed` | count polis / status ACTIVE / LAPSED | polis |
| `lapse_rate` | `policies_lapsed / policies_total` | rasio |
| `premium_collected` | `sum(paid_amount)` SUCCESS per polis | IDR |
| `claims_settled` | `sum(settled_amount)` klaim SETTLED per polis | IDR |
| `loss_ratio` | `claims_settled / NULLIF(premium_collected, 0)` | rasio |

Contoh nyata (HS-SILVER, JABODETABEK): `lapse_rate = 14 / 128 = 0.1094`; `loss_ratio = 9.796.458.000,00 / 627.709.916,57 = 15.6067`.

**Keterbatasan loss ratio [INDUSTRI vs SINTETIS]:** di industri, loss ratio umumnya = klaim incurred / premi earned
pada periode yang sama. Versi project disederhanakan: klaim **settled** dibagi premi **terkumpul** all time di jendela
histori 18 bulan, padahal klaim bisa jauh lebih besar dari premi 18 bulan (mis. DEATH = 100% sum assured). Karena itu
nilai > 1 (bahkan > 15) adalah artefak data sintetis dan **tidak boleh** ditafsirkan sebagai kinerja produk nyata.
`lapse_rate` dan `approval_rate` juga definisi training yang disederhanakan (tanpa periode observasi/cohort).

---

## 10. Proses perhitungan derived metric (struktur A–L)

### A. Business Context
Analis dan model membutuhkan definisi yang konsisten: "approval rate" atau "late claim" yang dihitung berbeda di dua
laporan akan menghasilkan keputusan bertentangan. Dengan menaruh rumus di kode tunggal (SQL mart, `risk.build_features`,
`BATCH_METRICS_SQL`), semua konsumen (Grafana, Streamlit, model) memakai angka yang sama.

### B. Technical Objective
Menghasilkan derived feature per klaim (`staging.enriched_claims` → `fact_claim`), batch metrics per hari
(`monitoring.batch_metrics`), dan mart (`warehouse.mart_*`) yang dapat direproduksi dari data warehouse/staging.

### C. Position in End-to-End Flow
Bagian dari [Lifecycle D — Operational Pipeline](EXECUTION_LIFECYCLES.md#d-operational-pipeline), setiap batch:
`transform` → `batch_metrics` → `anomaly_inference` → `quality_gate` → `claim_risk_classification` → `enrich` →
`warehouse_publish` (arrival lag, days_late, days_to_settle) → `refresh_data_marts`. Mandatory pada setiap run (mart
dan batch metrics), kecuali risk score yang butuh model ACTIVE.

### D. Relevant Files

| File Path | Function/Class | Purpose | Called By |
|---|---|---|---|
| `msig_de/anomaly.py` | `BATCH_METRICS_SQL`, `compute_batch_metrics`, `build_features`, `statistical_detectors` | Batch metrics & fitur anomaly | task `batch_metrics`, `anomaly_model.infer/train` |
| `msig_de/risk.py` | `load_reference`, `build_features`, `categorize`, `score_run`, `write_enrichment` | Fitur & skor risiko | task `claim_risk_classification`, `enrich`; `risk.train` |
| `msig_de/warehouse.py` | `UPSERTS` (fact_claim, fact_premium_payment, fact_claim_lifecycle), `refresh_marts` | arrival lag, days_late, days_to_settle; refresh mart | task `warehouse_publish`, `refresh_data_marts` |
| `04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql` | — | Rumus mart | `warehouse.refresh_marts` |
| `msig_de/quality.py` | `RULES`, `evaluate`, `decide_gate` | Aturan bisnis DQ | task `quality_gate` |

### E. Prerequisites
`.venv` aktif di repo root; database lokal sudah melalui `make db load full` (Lifecycle B); untuk risk score: model
`claim_risk_classifier` ACTIVE (`make train`). Cek:
```bash
.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql(\"SELECT model_name, model_version FROM governance.model_registry WHERE status='ACTIVE'\"))"
```

### F. Input
`staging.stg_claims`, `stg_policies`, `stg_premium_*` (per `_run_id`, `_dq_status IN ('VALID','WARNING')`, bukan
duplikat), dimensi/fact warehouse untuk histori. Konfigurasi: `risk_model.thresholds`, `anomaly.rolling_window_days`.

### G. Processing Logic
1. `compute_batch_metrics(run_id)` menjalankan `BATCH_METRICS_SQL`, mengisi hari kosong dengan 0, UPSERT per `batch_date`.
2. `score_run(run_id)` memuat model ACTIVE, `load_reference(conn, run_id)` menggabungkan warehouse + staging run,
   `build_features` menghitung fitur as-of, `predict_proba` → `risk_scores.parquet`.
3. `write_enrichment(run_id)` memvalidasi skor ∈ [0,1], `categorize`, `expm1` mengembalikan `claimed_amount`, NaN count → 0,
   delete-then-COPY ke `staging.enriched_claims`.
4. `publish` menjalankan UPSERT: `fact_claim` menghitung `arrival_lag_days`/`is_late_arrival` dan join `enriched_claims`;
   `fact_premium_payment` menghitung `days_late`; `fact_claim_lifecycle` menghitung `days_to_settle`.
5. `refresh_marts` menjalankan `refresh_data_marts.sql`.

### H. Execution Instructions
Derived metric dihitung otomatis oleh run pipeline (lihat [step_by_step_execution.md](step_by_step_execution.md));
dokumen ini **tidak** menjalankan proses tulis. Untuk memeriksa hasil (read-only), dari repo root dengan `.venv`:
```bash
.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql('SELECT claim_id, coverage_ratio, policy_tenure_days, claim_risk_score, claim_risk_category FROM staging.enriched_claims ORDER BY claim_id LIMIT 5'))"
```

### I. Output
`staging.enriched_claims` (13 kolom per klaim per run), `warehouse.fact_claim` (kolom risiko, `arrival_lag_days`,
`is_late_arrival`, `days_to_settle`), `monitoring.batch_metrics`, `warehouse.mart_claims_monthly`,
`mart_premium_collection_monthly`, `mart_policy_performance`.

### J. Validation
Rekonsiliasi rumus mart secara manual (harus sama dengan kolom `approval_rate`):
```sql
SELECT d.year_month, p.product_code,
       round(count(*) FILTER (WHERE f.claim_status IN ('APPROVED','SETTLED'))::numeric
             / NULLIF(count(*) FILTER (WHERE f.claim_status IN ('APPROVED','SETTLED','REJECTED')), 0), 4) AS approval_rate_check
FROM warehouse.fact_claim f
JOIN warehouse.dim_date d ON d.date_key = f.submission_date_key
JOIN warehouse.dim_product p ON p.product_key = f.product_key
JOIN warehouse.dim_customer c ON c.customer_key = f.customer_key
WHERE d.year_month = '2026-03' AND p.product_code = 'HS-SILVER' AND COALESCE(c.region, 'UNKNOWN') = 'JABODETABEK'
GROUP BY 1, 2;
```
Expected: `0.8302`, sama dengan `mart_claims_monthly.approval_rate` untuk grain yang sama (diverifikasi 2026-12-13).
Berbeda → mart belum di-refresh setelah publish terakhir, atau query memakai grain lain. Cek skor: `SELECT count(*) FROM staging.enriched_claims WHERE claim_risk_score NOT BETWEEN 0 AND 1;`
→ 0. Checker praktikum M2 (`python 17_Praktikum/cek.py M2`) memvalidasi total dan kolom wajib query mart peserta (bukan per grain).

### K. Troubleshooting

| Gejala | Root cause | Cek | Perbaikan |
|---|---|---|---|
| Kolom risiko NULL di `fact_claim` | Tidak ada model ACTIVE (`NO_ACTIVE_MODEL`) | query di E | Lifecycle C: training + `--activate`, lalu run berikutnya |
| `loss_ratio` sangat besar | Definisi disederhanakan + histori premi pendek | §9.3 | Interpretasi, bukan bug |
| `approval_rate` NULL | Tidak ada klaim terputus pada grain itu | `rejected_count`, `settled_count` | Normal |
| `freshness_hours` sangat besar | Data sintetis statis | §7 | Normal di lingkungan training |
| Hitungan mart ganda | Join fact-to-fact pada query buatan sendiri | bandingkan `count(*)` dengan fact | Pra-agregasi per fact (pola di `refresh_data_marts.sql`) |

### L. Next Step
Mart dan metric dikonsumsi Grafana (exporter `:9108`), Streamlit (D. End-to-End Pipeline Execution → Step 5–13 per Run ID;
F. Monitoring), dan latihan M2 (SQL mart). Lanjut ke [data_dictionary.md](data_dictionary.md) untuk struktur kolom
lengkap dan [WORKED_EXAMPLES.md](WORKED_EXAMPLES.md) (Example A — Successful Claim Processing) untuk trace satu klaim.
