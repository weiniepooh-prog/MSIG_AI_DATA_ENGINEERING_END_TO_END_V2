# M3 — Data Quality & Anomaly Detection
[← Panduan utama](../README.md) · [← Modul sebelumnya](../M2_AI_Assisted_SQL/LAB.md) · [Modul berikutnya →](../M4_Pipeline_Reliability/LAB.md)

> **Estimasi waktu:** ±90 menit · **Tingkat kesulitan:** Menengah · **Prerequisite:** Lab M1 selesai (full load SUCCESS) · **Hasil akhir:** *Data quality checklist* `06_Data_Quality_Anomaly_Detection/outputs/dq/data_quality_checklist.md` yang memuat rule buatan Anda sendiri

## 1. Gambaran Umum

Data klaim dari sistem sumber tidak selalu bersih: ada klaim tanpa polis, nominal negatif, duplikat kiriman ulang,
atau hari tanpa data sama sekali. Modul ini membangun "penjaga" sebelum data masuk warehouse. Ada tiga alat yang
sering tercampur dan harus Anda bedakan:

- **Profiling** menggambarkan data untuk manusia.
- **Rules** memutuskan baris valid atau tidak, dan apa tindakannya.
- **Anomaly detection** menandai hari yang tidak biasa untuk diinvestigasi, bukan untuk ditolak.

Business problem: laporan klaim harian dipakai manajemen dan unit klaim. Data buruk yang lolos membuat angka salah;
aturan yang terlalu ketat membuat klaim sah tertahan. Modul ini melatih Anda menempatkan setiap masalah di lapisan
yang tepat.

## 2. Tujuan Pembelajaran

Setelah modul ini Anda bisa:

1. Membedakan profiling, data contract, schema validation, Great Expectations, custom rules, quarantine, dan Quality Gate.
2. Menjelaskan kebijakan severity: `WARNING` dipublish dan dicatat, `ERROR` dikarantina, `CRITICAL` memblok batch.
3. Menambah rule DQ baru yang benar-benar dievaluasi pipeline.
4. Menulis detektor anomali tanpa look-ahead, lalu membandingkannya dengan Isolation Forest secara jujur.

## 3. Konsep Dasar

### 3.1 Siapa mendefinisikan, siapa menjalankan, siapa memutuskan

| Lapisan | Standar didefinisikan di | Validasi dijalankan oleh | Tindakan diputuskan oleh |
|---|---|---|---|
| Data Contract | `msig_de/contracts.py` (kolom, tipe, nullable, klasifikasi) | tidak menjalankan apa pun; dipakai lapisan lain | — |
| Schema validation | contract di atas | `msig_de/schema_validation.py` (task `schema_validation`) | kolom hilang/tipe salah → task gagal, run berhenti; kolom tambahan → WARNING |
| Great Expectations | `msig_de/gx_suite.py` (`meta.severity`, toleransi `mostly`) | task `great_expectations` | hasil ke `monitoring.dq_results` (engine `GX`); CRITICAL gagal ikut dipakai Quality Gate |
| Custom DQ rules | `msig_de/quality.py` (33 rule) + file `MSIG_EXTRA_RULES` | `quality.evaluate()` (task `quality_gate`) | `action` tiap rule: QUARANTINE, DEDUP, FLAG, RECORD |
| Kebijakan (config) | `00_Project_Configuration/config.yaml` › `data_quality` | dibaca oleh `evaluate()` dan `decide_gate()` | `block_on: [CRITICAL]`, `allow_warnings: true`, `max_error_rate_before_critical: 0.05`, `quarantine_on: [ERROR, CRITICAL]` |
| Quarantine | tabel `staging.quarantine` | `evaluate()` menyalin baris gagal | baris tidak dipublish, menunggu review |
| Quality Gate | `quality.decide_gate()` | task `quality_gate` | `PASS`, `PASS_WITH_WARNINGS`, atau `FAIL` (publish diblok) |

- **Data Contract**: kesepakatan tertulis tentang bentuk data yang dikirim sistem sumber.
- **Quarantine**: tempat parkir baris yang gagal rule berat, supaya tidak masuk warehouse tetapi tetap bisa diaudit.
- **Quality Gate**: satu keputusan per batch, apakah batch boleh dipublish.

Aturan eskalasi: rule `ERROR` yang gagal pada lebih dari 5% baris (dan minimal 5 baris) naik menjadi `CRITICAL`.
Artinya masalahnya sistemik, bukan beberapa baris rusak, sehingga seluruh batch diblok.

### 3.2 Profiling hanya untuk manusia

`step08_profile_data.py` membuat laporan HTML YData Profiling supaya Anda **memahami** data: completeness,
distribusi, nilai ekstrem. Profiling tidak memutuskan apa pun dan tidak dipakai pipeline.

- Kolom berklasifikasi `RESTRICTED` (nama, NIK, email, telepon, alamat, diagnosis) dibuang sebelum profiling,
  karena profiling bisa membocorkan PII lewat daftar nilai yang paling sering muncul.
- "Alert" YData seperti `has unique values` atau `is highly skewed` bersifat informatif. Untuk `claim_id`, unik
  memang seharusnya. Alert bukan pelanggaran rule.
- Jumlah baris di laporan profiling **bukan baseline**. Itu hanya ukuran sampel (`--sample`, default 20000) dari
  versi terbaru setiap record. Baseline "berapa klaim yang normal per hari" ada di anomaly detection.

### 3.3 Anomaly detection: level batch, memicu investigasi

Pipeline menghitung metrik per hari kedatangan data (`monitoring.batch_metrics`), lalu memberi skor di task
`anomaly_inference` **sebelum** `quality_gate`. Anomali tidak memblokir publish. Anomali juga tidak sama dengan
fraud; anomali adalah hari yang perlu dicek manusia (`review_status = PENDING_REVIEW`).

| Detektor | Skor | Ambang & flag |
|---|---|---|
| `robust_seasonal` (`msig_de/anomaly.py`) | robust z = selisih terhadap median 4 hari-sama sebelumnya, dibagi MAD | flag bila \|z\| > 3.5 pada volume atau median amount, volume 0, atau rate duplikat/invalid/missing > 10% |
| `isolation_forest` (`msig_de/anomaly_model.py`) | `score = -decision_function`: makin tinggi makin aneh, **negatif = normal** | ambang = kuantil 0.95 skor hari training (`config.yaml` › `anomaly.isolation_forest.threshold_quantile`); flag bila `score > threshold` |

Model dilatih hanya pada hari sebelum `anomaly.train_test_split_date` (`2026-03-01`), lalu diuji pada hari
sesudahnya. Hari gradual drift (2026-05-01 s.d. 2026-06-30) dilaporkan terpisah sebagai "drift days flagged",
karena baseline ikut bergeser pelan dan detektor titik memang sulit menangkapnya.

**Look-ahead** berarti memakai data masa depan untuk menilai hari ini. Semua baseline di proyek memakai
`shift(1)` supaya hari yang dinilai tidak ikut menghitung baseline-nya sendiri.

## 4. Posisi dalam End-to-End Pipeline

```mermaid
flowchart LR
    A[incremental_extract] --> B[schema_validation]
    B --> C[raw_staging] --> D[transform] --> E[profile]
    E --> F[great_expectations] --> G[batch_metrics] --> H[anomaly_inference]
    H --> I[quality_gate]
    I -->|PASS / PASS_WITH_WARNINGS| J[warehouse_publish]
    I -->|FAIL| K[quarantine_batch dan incident]
    style B fill:#ffe9a8
    style F fill:#ffe9a8
    style G fill:#ffe9a8
    style H fill:#ffe9a8
    style I fill:#ffe9a8
```

Task berwarna adalah fokus M3. Script di folder `06_Data_Quality_Anomaly_Detection` menjalankan tahap yang sama
secara terpisah untuk belajar dan membuat laporan; di produksi semuanya berjalan otomatis di dalam pipeline.

## 5. Prerequisite

- [ ] Lab M1 selesai: full load SUCCESS, sehingga `staging.stg_*` dan `monitoring.batch_metrics` terisi.
- [ ] Terminal VS Code berada di **root proyek** dan venv aktif (`source .venv/bin/activate`, Windows `.venv\Scripts\Activate.ps1`).
- [ ] Lingkungan siap:

```bash
python 17_Praktikum/00_Persiapan/cek_lingkungan.py
python 17_Praktikum/cek.py M1
```

> **Expected output:** `cek_lingkungan.py` diakhiri `Laptop siap untuk Jalur Inti`, dan `cek.py M1` tidak punya gagal.

## 6. Daftar File yang Digunakan

| File | Fungsi | Tindakan peserta |
|---|---|---|
| [`latihan/m3_rule_baru.py`](latihan/m3_rule_baru.py) | rule `CLM_LATE_REPORTING` (M3.3) | EDIT |
| [`latihan/m3_detektor.py`](latihan/m3_detektor.py) | detektor z-score tanpa look-ahead (M3.4) | EDIT |
| [`step08_profile_data.py`](../../06_Data_Quality_Anomaly_Detection/step08_profile_data.py) | laporan YData Profiling | RUN |
| [`step10_validate_data_quality.py`](../../06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py) | GX + custom rules + gate + checklist | RUN |
| [`step11_train_anomaly_model.py`](../../06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py) | latih & evaluasi Isolation Forest | RUN |
| [`step12_detect_anomaly.py`](../../06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py) | inference anomali | RUN |
| [`step05_incremental_load.py`](../../04_Data_Engineering_Fundamentals/step05_incremental_load.py) | simulasi 1 hari + pipeline incremental (M3.3) | RUN |
| [`msig_de/quality.py`](../../msig_de/quality.py) | 33 rule, `evaluate()`, `decide_gate()`, `load_extra_rules()` | READ, DO NOT EDIT |
| [`msig_de/gx_suite.py`](../../msig_de/gx_suite.py), [`msig_de/contracts.py`](../../msig_de/contracts.py), [`msig_de/schema_validation.py`](../../msig_de/schema_validation.py) | expectation GX, data contract, schema drift | REFERENCE |
| [`msig_de/anomaly.py`](../../msig_de/anomaly.py), [`msig_de/anomaly_model.py`](../../msig_de/anomaly_model.py) | detektor statistik dan Isolation Forest | REFERENCE |
| [`config.yaml`](../../00_Project_Configuration/config.yaml) | kebijakan `data_quality` dan parameter `anomaly` | READ, DO NOT EDIT |
| [`cek.py`](../cek.py) | pemeriksa otomatis | VALIDATE |

## 7. Urutan Latihan

| Exercise ID | Judul | Aktivitas | Estimasi |
|---|---|---|---|
| M3.1 | Profiling dengan YData | RUN, OBSERVE | 10 menit |
| M3.2 | Validasi DQ, quarantine, dan Quality Gate | RUN, OBSERVE | 15 menit |
| M3.3 | Rule DQ baru masuk pipeline | EDIT, RUN, VALIDATE | 25 menit |
| M3.4 | Detektor anomali tanpa look-ahead | EDIT, VALIDATE | 15 menit |
| M3.5 | Latih Isolation Forest dan bandingkan dengan statistik | RUN, OBSERVE | 15 menit |
| M3.6 | Inference anomali | RUN, OBSERVE, VALIDATE | 10 menit |


---

### M3.1 — Profiling dengan YData

#### A. Tujuan
Memahami isi tabel staging sebelum menulis rule, tanpa membocorkan PII.

#### B. Business Scenario
Tim data baru menerima feed klaim. Sebelum menyepakati aturan kualitas dengan unit klaim, tim perlu tahu kolom
mana yang sering kosong, berapa rentang nominal klaim, dan apakah ada nilai ekstrem.

#### C. Informasi Pengerjaan

| Item | Nilai |
|---|---|
| Estimasi waktu | 10 menit |
| Jenis aktivitas | RUN, OBSERVE |
| Working directory | root proyek |
| File yang dibuka | `06_Data_Quality_Anomaly_Detection/outputs/profiling/claims_full.html` |
| File yang diedit | tidak ada |
| File yang dijalankan | `06_Data_Quality_Anomaly_Detection/step08_profile_data.py` |
| Database impact | Read-only (menulis file HTML/JSON di `outputs/profiling/`) |
| Required service | PostgreSQL |
| Expected result | file `*_minimal.html`, `claims_full.html`, `profile_summary_*.json` |

#### D. Kondisi Awal
`staging.stg_claims` dan tabel staging lain sudah terisi dari Lab M1.

#### E. Langkah Pengerjaan

##### Langkah 1 — Buka file
Tidak ada file yang diedit. Buka [`step08_profile_data.py`](../../06_Data_Quality_Anomaly_Detection/step08_profile_data.py).

##### Langkah 2 — Pahami code yang tersedia
Fungsi `load_latest()` mengambil versi terbaru tiap record dan **tidak** men-SELECT kolom `RESTRICTED`
(`classification()` dari `contracts.py`). Lalu `ProfileReport` membuat HTML.

##### Langkah 3 — Lengkapi latihan
Tidak ada yang dilengkapi.

##### Langkah 4 — Jalankan program
Membuat profil ringkas 4 tabel, lalu profil lengkap tabel claims. Hanya membaca database.

```bash
python 06_Data_Quality_Anomaly_Detection/step08_profile_data.py --mode minimal
python 06_Data_Quality_Anomaly_Detection/step08_profile_data.py --mode full --tables claims --sample 8000
```

##### Langkah 5 — Amati hasil

> **Expected output:** satu baris per tabel dengan format `<tabel>: <file>.html (<n> rows, <k> alerts)`.

Contoh — angka Anda akan berbeda:

```text
claims: claims_minimal.html (17701 rows, 2 alerts)
policies: policies_minimal.html (4200 rows, 3 alerts)
premium_payments: premium_payments_minimal.html (20000 rows, 2 alerts)
customers: customers_minimal.html (3316 rows, 4 alerts)
claims: claims_full.html (8000 rows, 2 alerts)
```

Buka `06_Data_Quality_Anomaly_Detection/outputs/profiling/claims_full.html` di browser.

##### Langkah 6 — Interpretasikan hasil
- `premium_payments` tepat 20000 dan `claims_full` tepat 8000: itu batas sampel, bukan jumlah data. Jangan dipakai sebagai baseline.
- Alert `[claim_id] has unique values` normal untuk primary key. `[claimed_amount] is highly skewed` wajar untuk nominal klaim (banyak klaim kecil, sedikit klaim besar).
- Cari kolom `diagnosis_code` di laporan claims: tidak ada, karena berklasifikasi RESTRICTED.

##### Langkah 7 — Validasi hasil
Divalidasi bersama di M3.6 (`cek.py M3` baris "Laporan YData Profiling dibuat").

##### Langkah 8 — Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| `0 rows` atau error kolom | staging kosong | `python 17_Praktikum/cek.py M1` | selesaikan Lab M1 |
| Mode full sangat lama | sampel terlalu besar | lihat argumen `--sample` | pakai `--sample 8000` |

##### Langkah 9 — Pertanyaan Pemahaman
1. Mengapa jumlah baris di profil tidak boleh dipakai sebagai "volume normal"?
2. Bagaimana profiling bisa membocorkan PII, padahal tidak ada query ke tabel nasabah secara langsung?

##### Langkah 10 — Completion Checklist
- [ ] File HTML ada di `outputs/profiling/`.
- [ ] Saya bisa menjelaskan bahwa alert YData bersifat informatif.

##### Langkah 11 — Lanjutkan ke Exercise Berikutnya
Lanjut ke M3.2.

---

### M3.2 — Validasi DQ, quarantine, dan Quality Gate

#### A. Tujuan
Melihat bagaimana GX dan 33 custom rule dievaluasi, baris mana yang dikarantina, dan bagaimana gate diputuskan.

#### B. Business Scenario
Auditor bertanya: "Kenapa batch kemarin tetap terbit padahal ada klaim bernominal negatif?" Anda harus bisa
menunjukkan rule, severity, tindakan, dan keputusan gate dari checklist.

#### C. Informasi Pengerjaan

| Item | Nilai |
|---|---|
| Estimasi waktu | 15 menit |
| Jenis aktivitas | RUN, OBSERVE |
| Working directory | root proyek |
| File yang dibuka | `06_Data_Quality_Anomaly_Detection/outputs/dq/data_quality_checklist.md` |
| File yang diedit | tidak ada |
| File yang dijalankan | `06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py` |
| Database impact | Write: menulis ulang `monitoring.dq_results`, `staging.quarantine`, dan status `_dq_*` untuk run tersebut (idempotent per run) |
| Required service | PostgreSQL |
| Expected result | JSON ringkasan gate + checklist Markdown |

#### D. Kondisi Awal
Ada minimal satu run FULL di `monitoring.pipeline_runs` (dari Lab M1).

#### E. Langkah Pengerjaan

##### Langkah 1 — Buka file
Tidak ada file yang diedit. Buka [`msig_de/quality.py`](../../msig_de/quality.py) dan bagian `data_quality` di
[`config.yaml`](../../00_Project_Configuration/config.yaml).

##### Langkah 2 — Pahami code yang tersedia
- `RULES` berisi 33 rule (`Rule(rule_id, table, severity, action, description, check)`).
- `evaluate()` menjalankan setiap rule, menerapkan eskalasi ERROR → CRITICAL, menulis hasil, dan mengisi quarantine.
- `decide_gate()` menggabungkan hasil custom rules dan GX menjadi satu keputusan.
- `step10` memanggil task `great_expectations` lalu `quality_gate` untuk satu run, lalu menulis checklist.

##### Langkah 3 — Lengkapi latihan
Tidak ada yang dilengkapi.

##### Langkah 4 — Jalankan program
Memvalidasi ulang run FULL terbaru dan membuat checklist.

> **Perhatian:** Command ini menulis ke `monitoring.dq_results` dan `staging.quarantine` untuk run tersebut.
> Aman diulang (hasil lama run yang sama dihapus lalu ditulis ulang). Warehouse tidak berubah.

```bash
python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py --run-type FULL
```

##### Langkah 5 — Amati hasil

> **Expected output:** JSON dengan `run_id`, `gate`, `critical`, `quarantined`, `checklist`. Untuk data praktikum
> standar, `gate` bernilai `PASS_WITH_WARNINGS` dan `critical` kosong.

Contoh — angka Anda akan berbeda:

```text
"run_id": "full_20261202T230924_061b8e",
"gate": "PASS_WITH_WARNINGS",
"critical": [],
"quarantined": 2241,
"checklist": "outputs/dq/data_quality_checklist.md"
```

Buka `06_Data_Quality_Anomaly_Detection/outputs/dq/data_quality_checklist.md`. Cuplikan (contoh):

```text
| CUS_DOB_VALID | customers | ERROR | QUARANTINE | date_of_birth not in future, age <= 100 | 10 | ❌ fail |
| CUS_DUPLICATE_PERSON | customers | WARNING | FLAG | same national_id registered under another customer_id (MDM review) | 16 | ❌ fail |
```

##### Langkah 6 — Interpretasikan hasil
Banyak rule gagal, tetapi gate tetap `PASS_WITH_WARNINGS`:
- baris yang gagal rule ERROR sudah dikarantina satu per satu, jadi tidak ikut dipublish;
- rule WARNING hanya dicatat karena `allow_warnings: true`;
- batch hanya diblok bila ada CRITICAL (termasuk ERROR yang tereskalasi > 5%). Skenario itu dibuktikan di M5.

Kolom "Base severity" di checklist adalah severity rule sebelum eskalasi.

##### Langkah 7 — Validasi hasil
Divalidasi di M3.6 (`cek.py M3` baris "Data quality checklist dibuat").

##### Langkah 8 — Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| Checklist berisi `n/a (no rows)` | run yang dipilih tidak membawa baris untuk tabel itu | lihat `run_id` di output | pakai `--run-type FULL` |
| `gate: FAIL` | ada CRITICAL, mis. data sengaja dirusak di modul lain | lihat daftar `critical` | wajar bila Anda menjalankan skenario M5; untuk M3 pakai run FULL |

##### Langkah 9 — Pertanyaan Pemahaman
1. Rule `CLM_AMOUNT_POSITIVE` (ERROR) gagal pada 4% baris. Apa yang terjadi pada batch? Bagaimana bila 8%?
2. File mana yang harus diubah bila perusahaan memutuskan WARNING tidak boleh lolos?

##### Langkah 10 — Completion Checklist
- [ ] Checklist ada dan saya bisa membaca severity, action, dan hasil tiap rule.
- [ ] Saya bisa menjelaskan siapa yang memutuskan gate (`decide_gate`) dan dari mana kebijakannya (`config.yaml`).

##### Langkah 11 — Lanjutkan ke Exercise Berikutnya
Lanjut ke M3.3.

---

### M3.3 — Rule DQ baru masuk pipeline

#### A. Tujuan
Menambah rule bisnis baru dengan severity dan action yang tepat, lalu membuktikan pipeline benar-benar menjalankannya.

#### B. Business Scenario
Unit klaim ingin tahu klaim yang **dilaporkan lebih dari 14 hari** setelah kejadian. Ini bukan data salah, jadi
severity-nya `WARNING` dan action-nya `RECORD`: klaim tetap terbit ke warehouse, tetapi tercatat.

#### C. Informasi Pengerjaan

| Item | Nilai |
|---|---|
| Estimasi waktu | 25 menit |
| Jenis aktivitas | EDIT, RUN, VALIDATE |
| Working directory | root proyek |
| File yang dibuka | `latihan/m3_rule_baru.py`, `.env` |
| File yang diedit | `latihan/m3_rule_baru.py`, `.env` (satu baris) |
| File yang dijalankan | `step05_incremental_load.py`, `step10_validate_data_quality.py`, `cek.py` |
| Database impact | Write: simulasi 1 hari bisnis di `source.*` dan satu run pipeline penuh sampai warehouse |
| Required service | PostgreSQL |
| Expected result | rule `CLM_LATE_REPORTING` muncul di checklist dan di `monitoring.dq_results` |

#### D. Kondisi Awal
`latihan/m3_rule_baru.py` berisi rule dengan `check` yang selalu mengembalikan False (belum ada yang gagal).

#### E. Langkah Pengerjaan

##### Langkah 1 — Buka file
Buka [`latihan/m3_rule_baru.py`](latihan/m3_rule_baru.py) di VS Code. Cari `TODO M3.3-01`.

##### Langkah 2 — Pahami code yang tersedia
- `RULES_TAMBAHAN` adalah list objek `Rule`. Nama variabel ini wajib, karena `load_extra_rules()` di
  `msig_de/quality.py` mencarinya.
- `check=lambda d, r: ...` menerima `d` (DataFrame staging claims satu run) dan harus mengembalikan
  `pd.Series` boolean: True = baris gagal.
- Jangan ubah `rule_id`, `table`, `severity`, `action`. `load_extra_rules()` menolak `rule_id` ganda, severity di
  luar INFO/WARNING/ERROR/CRITICAL, atau tabel yang tidak dikenal.

##### Langkah 3 — Lengkapi latihan
TODO `M3.3-01`: ganti lambda `check`.
- Input: kolom `submission_date` dan `incident_date` di `d`.
- Expected behavior: True bila selisih hari > 14; tanggal kosong tidak dianggap gagal.
- Constraint: tepat 14 hari bukan terlambat.

<details><summary>Hint 1</summary>

Kolom tanggal di staging belum tentu bertipe tanggal pandas. Ubah dulu supaya bisa dikurangkan.
</details>

<details><summary>Hint 2</summary>

Selisih dua kolom tanggal menghasilkan Timedelta. Accessor `.dt` punya atribut untuk mengambil jumlah hari.
</details>

<details><summary>Hint 3</summary>

Kerangka: `check=lambda d, r: (<submission sebagai tanggal> - <incident sebagai tanggal>)<ambil hari> > <batas>`.
</details>

Jika masih buntu setelah Hint 3, minta trainer menunjukkan solusi referensi.

##### Langkah 4 — Jalankan program
Pertama, cek logika rule Anda pada data staging yang sudah ada. Ini hanya membaca database:

```bash
python 17_Praktikum/cek.py M3
```

Baris "hasil rule benar pada data staging" harus lulus sebelum lanjut. Baris "rule ikut dievaluasi pipeline" masih gagal.

Kedua, aktifkan rule di pipeline. `MSIG_EXTRA_RULES` adalah *hook* praktikum: bila variabel ini di-set,
`quality.active_rules()` memuat `RULES_TAMBAHAN` dari file tersebut dan menambahkannya ke 33 rule bawaan, setiap kali
pipeline atau `step10` berjalan. Bila tidak di-set, pipeline berjalan seperti biasa. Tambahkan baris ini di akhir
file `.env` di root proyek (sama di semua OS):

```text
MSIG_EXTRA_RULES=17_Praktikum/M3_Data_Quality_Anomaly/latihan/m3_rule_baru.py
```

> **Perhatian:** Selama baris ini ada, **setiap** run pipeline (termasuk di M4, M5, M7) memuat file latihan Anda.
> Bila file itu error (salah sintaks), task `quality_gate` ikut gagal. Hapus atau beri `#` di depan baris tersebut
> bila Anda ingin pipeline kembali ke rule bawaan.

Ketiga, jalankan 1 hari bisnis baru lalu buat ulang checklist untuk run terbaru:

> **Perhatian:** `step05 --simulate 1` menulis data simulasi 1 hari ke `source.*`, memajukan tanggal simulasi, dan
> menjalankan pipeline incremental sampai warehouse. `step10` menulis ulang hasil DQ run terbaru.

```bash
python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1
python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py
```

##### Langkah 5 — Amati hasil

> **Expected output:** output `step05` memuat `"status": "SUCCESS"`; output `step10` memuat
> `"gate": "PASS_WITH_WARNINGS"`; checklist memuat baris `CLM_LATE_REPORTING`.

Contoh — angka Anda akan berbeda:

```text
| CLM_LATE_REPORTING | claims | WARNING | RECORD | claim dilaporkan > 14 hari setelah incident_date | 11 | ❌ fail |
```

##### Langkah 6 — Interpretasikan hasil
`❌ fail` di checklist berarti ada klaim terlambat lapor, bukan berarti latihan Anda salah. Klaim tersebut berstatus
`WARNING` dan tetap masuk warehouse; tidak ada yang masuk `staging.quarantine` karena rule ini.

##### Langkah 7 — Validasi hasil

```bash
python 17_Praktikum/cek.py M3
```

> **Expected output:** empat baris M3.3 bernilai lulus, termasuk
> `rule ikut dievaluasi pipeline (monitoring.dq_results) — N baris hasil` dengan N > 0.

Bila "hasil rule benar" gagal, perbaiki lambda. Bila "rule ikut dievaluasi pipeline" gagal, ulangi Langkah 4 bagian kedua dan ketiga.

##### Langkah 8 — Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| `rule ikut dievaluasi pipeline` gagal (0 baris) | baris `MSIG_EXTRA_RULES` belum ada / salah ketik, atau pipeline belum dijalankan setelahnya | buka `.env`, cek path persis sama | perbaiki baris, jalankan ulang `step05 --simulate 1` |
| `Rule id ... sudah dipakai` | `rule_id` bentrok dengan rule bawaan | baca pesan error | jangan ubah `rule_id` dari template |
| `TypeError: unsupported operand` | kolom tanggal belum dikonversi | baca traceback | lihat Hint 1 |
| Run `step05` FAILED di `quality_gate` | file latihan error sintaks | `python -m py_compile 17_Praktikum/M3_Data_Quality_Anomaly/latihan/m3_rule_baru.py` | perbaiki file, jalankan ulang |
| Checklist `n/a (no rows)` untuk CLM_LATE_REPORTING | run terbaru tidak membawa klaim | lihat `run_id` di output step10 | jalankan `step05 --simulate 1` lagi |

##### Langkah 9 — Pertanyaan Pemahaman
1. Apa yang terjadi pada klaim terlambat bila rule ini diberi `ERROR` + `QUARANTINE`? Apakah itu benar secara bisnis?
2. Di file mana ambang "> 5% menjadi CRITICAL" diatur, dan apakah berlaku untuk rule WARNING Anda?
3. Mengapa rule tambahan dimuat dari file lokal tepercaya, bukan dari input pengguna?

##### Langkah 10 — Completion Checklist
- [ ] `cek.py M3`: empat baris M3.3 lulus.
- [ ] Checklist memuat `CLM_LATE_REPORTING`.
- [ ] Saya tahu cara menonaktifkan rule (hapus/komentari baris di `.env`).

##### Langkah 11 — Lanjutkan ke Exercise Berikutnya
Lanjut ke M3.4.

---

### M3.4 — Detektor anomali tanpa look-ahead

#### A. Tujuan
Menulis detektor moving-average z-score yang hanya memakai masa lalu.

#### B. Business Scenario
Analis membuat detektor yang "akurat sekali" saat diuji pada data historis, tetapi gagal di produksi. Penyebabnya:
rata-rata dihitung dari seluruh data, termasuk hari-hari sesudah hari yang dinilai.

#### C. Informasi Pengerjaan

| Item | Nilai |
|---|---|
| Estimasi waktu | 15 menit |
| Jenis aktivitas | EDIT, VALIDATE |
| Working directory | root proyek |
| File yang dibuka | `latihan/m3_detektor.py` |
| File yang diedit | `latihan/m3_detektor.py` |
| File yang dijalankan | `17_Praktikum/cek.py` |
| Database impact | Read-only (`cek.py` membaca `monitoring.batch_metrics`) |
| Required service | PostgreSQL |
| Expected result | jumlah hari anomali sama dengan referensi, uji look-ahead lulus |

#### D. Kondisi Awal
`deteksi_zscore()` menghitung `rata_rata` dan `std` dari seluruh data (look-ahead).

#### E. Langkah Pengerjaan

##### Langkah 1 — Buka file
Buka [`latihan/m3_detektor.py`](latihan/m3_detektor.py). Cari `TODO M3.4-01` dan `TODO M3.4-02`.

##### Langkah 2 — Pahami code yang tersedia
Input `df` berisi `batch_date` dan `claim_count`, satu baris per hari. Baris `zscore` dan `anomali` sudah benar;
yang salah hanya cara menghitung `rata_rata` dan `std`. Nama fungsi, parameter, dan nama kolom output jangan diubah.

##### Langkah 3 — Lengkapi latihan
- `M3.4-01`: `rata_rata` baris ke-i hanya dari `window` hari sebelumnya; hari tanpa sejarah lengkap = NaN.
- `M3.4-02`: `std` dari jendela yang sama; std 0 tidak boleh menghasilkan zscore tak hingga.

<details><summary>Hint 1</summary>

"Hari sebelumnya" bisa didapat dengan menggeser deret satu baris ke bawah, sehingga baris ke-i berisi nilai hari i-1.
</details>

<details><summary>Hint 2</summary>

Setelah digeser, hitung jendela bergulir sepanjang `window` dengan syarat jumlah data minimal juga `window`.
Pakai objek jendela yang sama untuk mean dan std.
</details>

<details><summary>Hint 3</summary>

Kerangka: `jendela = <cnt digeser 1>.<rolling window, min_periods=window>`, lalu `rata_rata = jendela.<mean>`,
`std = jendela.<std>` dengan nilai 0 diganti NaN.
</details>

Jika masih buntu setelah Hint 3, minta trainer menunjukkan solusi referensi.

##### Langkah 4 — Jalankan program
Tidak ada program terpisah; `cek.py` memanggil fungsi Anda (Langkah 7).

##### Langkah 5 — Amati hasil
Lihat dua baris "Latihan M3.4" dan daftar tanggal anomali yang dicetak di bawahnya.

##### Langkah 6 — Interpretasikan hasil
Pemeriksa mengubah hari **terakhir** menjadi sangat ekstrem lalu menjalankan fungsi Anda lagi. Bila hasil hari-hari
sebelumnya berubah, fungsi Anda masih memakai masa depan. Bandingkan juga: detektor ini tidak paham pola mingguan
(Senin biasanya ramai), sehingga bisa salah menandai. Itu alasan proyek memakai `robust_seasonal`.

##### Langkah 7 — Validasi hasil

```bash
python 17_Praktikum/cek.py M3
```

> **Expected output:** `✅ Latihan M3.4: hari anomali sesuai — Anda: N hari · seharusnya N hari` dan
> `✅ Latihan M3.4: tanpa look-ahead (masa depan tidak memengaruhi masa lalu)`. N bergantung data Anda.

##### Langkah 8 — Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| Jumlah hari lebih sedikit dari referensi | hari ini ikut baseline (tanpa geser) | baca Hint 1 | geser deret sebelum rolling |
| Uji look-ahead gagal | masih ada mean/std seluruh data, atau geser ke arah salah | cari `cnt.mean()` / `cnt.std()` | hitung dari jendela masa lalu saja |
| Jumlah hari lebih banyak | std 0 menghasilkan inf | cek nilai `std` | ganti 0 dengan NaN |

##### Langkah 9 — Pertanyaan Pemahaman
1. Mengapa look-ahead membuat evaluasi terlihat bagus padahal tidak bisa dipakai di produksi?
2. Apa kelemahan moving-average z-score untuk data klaim yang punya pola mingguan?

##### Langkah 10 — Completion Checklist
- [ ] Dua baris M3.4 lulus.

##### Langkah 11 — Lanjutkan ke Exercise Berikutnya
Lanjut ke M3.5.

---

### M3.5 — Latih Isolation Forest dan bandingkan dengan statistik

#### A. Tujuan
Melatih model anomali ML, membaca threshold dan skor, lalu membandingkan kinerjanya dengan detektor statistik secara jujur.

#### B. Business Scenario
Manajemen bertanya apakah "AI" lebih baik dari aturan statistik untuk mendeteksi hari bermasalah. Anda harus
menjawab dengan angka dari periode test, bukan dengan asumsi.

#### C. Informasi Pengerjaan

| Item | Nilai |
|---|---|
| Estimasi waktu | 15 menit |
| Jenis aktivitas | RUN, OBSERVE |
| Working directory | root proyek |
| File yang dibuka | `06_Data_Quality_Anomaly_Detection/outputs/anomaly/anomaly_model_evaluation.json` |
| File yang diedit | tidak ada |
| File yang dijalankan | `06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py` |
| Database impact | Write: baris baru di `governance.model_registry`; dengan `--activate` versi baru menjadi ACTIVE |
| Required service | PostgreSQL |
| Expected result | JSON berisi `model`, `threshold`, `evaluation` per detektor |

#### D. Kondisi Awal
`monitoring.batch_metrics` terisi (dari pipeline Lab M1).

#### E. Langkah Pengerjaan

##### Langkah 1 — Buka file
Tidak ada file yang diedit. Baca fungsi `train()` di [`msig_de/anomaly_model.py`](../../msig_de/anomaly_model.py).

##### Langkah 2 — Pahami code yang tersedia
- Fitur dinormalisasi musiman (`build_features()`), hari warm-up dibuang.
- Model di-fit hanya pada hari sebelum `2026-03-01`, tanpa label.
- `threshold` = kuantil 0.95 skor hari training. Skor = `-decision_function`, jadi skor negatif = normal.
- Ground truth trainer-only hanya dipakai untuk evaluasi, tidak untuk melatih atau menentukan threshold.

##### Langkah 3 — Lengkapi latihan
Tidak ada yang dilengkapi.

##### Langkah 4 — Jalankan program
Melatih model, mendaftarkannya ke registry, dan mengaktifkannya.

> **Perhatian:** Menulis versi model baru ke `governance.model_registry` dan file model ke
> `08_AI_Integration/models/batch_anomaly_iforest/`. Dengan `--activate`, versi lama tidak lagi ACTIVE.

```bash
python 06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py --activate
```

##### Langkah 5 — Amati hasil

> **Expected output:** JSON dengan `model.model_version`, `threshold` (angka kecil, biasanya mendekati 0), dan
> `evaluation` berisi `isolation_forest`, `global_zscore`, `moving_average_zscore`, `rolling_iqr`, `robust_seasonal`,
> masing-masing punya `test_period` (precision, recall, f1) dan `gradual_drift_days_flagged`.

Contoh `test_period` — angka Anda akan berbeda:

```text
isolation_forest       precision 0.5  recall 0.667  f1 0.571   drift days flagged 6/77
moving_average_zscore  precision 0.0  recall 0.0    f1 0.0     drift days flagged 2/77
robust_seasonal        precision 0.4  recall 0.667  f1 0.5     drift days flagged 8/77
```

##### Langkah 6 — Interpretasikan hasil
- Periode test hanya berisi sedikit hari anomali, jadi satu hari benar/salah mengubah F1 banyak. Jangan menyimpulkan berlebihan.
- Detektor sederhana yang tidak paham pola mingguan (`moving_average_zscore`) biasanya paling lemah. Pemenang antara
  ML dan `robust_seasonal` bisa berganti antar-dataset. AI tidak otomatis lebih baik.
- Model disimpan dengan hash di registry dan diaktifkan secara terkontrol lewat `--activate`.

##### Langkah 7 — Validasi hasil
Divalidasi di M3.6 (`cek.py M3` baris "Model anomali (Isolation Forest) dilatih & ACTIVE").

##### Langkah 8 — Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| `evaluation` kosong | file ground truth trainer-only tidak ada | cek folder `02_Synthetic_Data/trainer_only/` | model tetap terlatih; minta trainer bila perlu angka evaluasi |
| Error batch_metrics kosong | pipeline belum pernah jalan | `python 17_Praktikum/cek.py M1` | selesaikan Lab M1 |

##### Langkah 9 — Pertanyaan Pemahaman
1. Satu hari mendapat skor Isolation Forest -0.12. Apakah hari itu anomali? Mengapa?
2. Mengapa threshold dikalibrasi dari skor training, bukan dari label?
3. Mengapa hari gradual drift dilaporkan terpisah?

##### Langkah 10 — Completion Checklist
- [ ] Model versi baru ACTIVE.
- [ ] Saya bisa menjelaskan arti tanda skor dan threshold.

##### Langkah 11 — Lanjutkan ke Exercise Berikutnya
Lanjut ke M3.6.

---

### M3.6 — Inference anomali

#### A. Tujuan
Menjalankan inference rutin (terpisah dari training) dan memahami status review anomali.

#### B. Business Scenario
Setiap pagi tim on-call perlu daftar hari yang perlu dicek, lengkap dengan detektor dan skornya.

#### C. Informasi Pengerjaan

| Item | Nilai |
|---|---|
| Estimasi waktu | 10 menit |
| Jenis aktivitas | RUN, OBSERVE, VALIDATE |
| Working directory | root proyek |
| File yang dibuka | tidak ada |
| File yang diedit | tidak ada |
| File yang dijalankan | `06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py`, `cek.py` |
| Database impact | Write: upsert `monitoring.anomaly_results` |
| Required service | PostgreSQL |
| Expected result | JSON `scored_dates`, `model_version`, daftar `anomalies` |

#### D. Kondisi Awal
Model Isolation Forest berstatus ACTIVE (M3.5).

#### E. Langkah Pengerjaan

##### Langkah 1 — Buka file
Tidak ada file yang diedit. Baca fungsi `infer()` di [`msig_de/anomaly_model.py`](../../msig_de/anomaly_model.py).

##### Langkah 2 — Pahami code yang tersedia
Untuk setiap hari: `robust_seasonal` (threshold tetap 3.5, `model_version = rules-v1`) dan `isolation_forest`
(threshold dari model ACTIVE). Hari yang ditandai mendapat `review_status = PENDING_REVIEW`, lainnya `NOT_REQUIRED`.

##### Langkah 3 — Lengkapi latihan
Tidak ada yang dilengkapi.

##### Langkah 4 — Jalankan program
Memberi skor semua hari batch.

> **Perhatian:** Menulis (upsert) `monitoring.anomaly_results`. Aman diulang.

```bash
python 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py
```

##### Langkah 5 — Amati hasil

> **Expected output:** JSON dengan `scored_dates` (jumlah hari), `model_version` versi ACTIVE, dan `anomalies`
> berisi `batch_date`, `detector`, `score`.

Contoh — angka Anda akan berbeda:

```text
"scored_dates": 581,
"anomalies": [{"batch_date": "2025-02-05", "detector": "robust_seasonal", "score": 4.10}, ...]
```

##### Langkah 6 — Interpretasikan hasil
Skor `robust_seasonal` 4.10 berarti volume atau median amount berjarak 4.1 MAD dari baseline hari-sama, di atas 3.5.
Anomali **memicu investigasi** (alert WARNING `abnormal_batch_detected` di pipeline, antrean review), tidak
menolak data.

##### Langkah 7 — Validasi hasil
Validasi seluruh M3:

```bash
python 17_Praktikum/cek.py M3
```

> **Expected output:** semua baris lulus dan ringkasan `0 gagal`. Baris model menampilkan versi ACTIVE dan baris
> inference menampilkan jumlah skor (> 0).

##### Langkah 8 — Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| `model_version: NO_ACTIVE_MODEL` | step11 dijalankan tanpa `--activate` | output M3.5 | jalankan ulang step11 dengan `--activate` |
| `Model anomali ... ACTIVE` gagal | sama dengan di atas | `cek.py M3` | sama dengan di atas |

##### Langkah 9 — Pertanyaan Pemahaman
1. Siapa yang meninjau anomali `PENDING_REVIEW` di organisasi Anda, dan dalam berapa jam?
2. Mengapa anomaly detection berjalan sebelum `quality_gate` tetapi tidak memblokir publish?

##### Langkah 10 — Completion Checklist
- [ ] `cek.py M3` tanpa gagal.

##### Langkah 11 — Lanjutkan ke Exercise Berikutnya
Lanjut ke Ringkasan Modul.

## 8. Ringkasan Modul

- **Dikerjakan:** profiling, validasi DQ + gate, rule `CLM_LATE_REPORTING`, detektor z-score tanpa look-ahead,
  training dan inference anomali.
- **Dihasilkan:** laporan HTML profiling, `data_quality_checklist.md` dengan rule Anda, model anomali ACTIVE.
- **Yang berubah di DB/sistem:** `monitoring.dq_results`, `staging.quarantine`, dan status `_dq_*` ditulis ulang;
  satu hari simulasi + satu run incremental (source, staging, warehouse, watermark); versi baru di
  `governance.model_registry`; `monitoring.anomaly_results` di-upsert; baris `MSIG_EXTRA_RULES` di `.env`.
- **Konsep:** contract → schema validation → GX → custom rules → quarantine → Quality Gate; profiling untuk manusia;
  anomali = investigasi, bukan penolakan; tanpa look-ahead.

Untuk presentasi, tandai 3 rule di checklist yang paling penting bagi bisnis dan jelaskan alasan severity-nya.

## 9. Completion Checklist

- [ ] `python 17_Praktikum/cek.py M3` tanpa gagal.
- [ ] Checklist memuat `CLM_LATE_REPORTING`.
- [ ] Saya bisa menjelaskan file mana yang mendefinisikan standar, menjalankan validasi, dan memutuskan tindakan.
- [ ] Saya tahu `MSIG_EXTRA_RULES` masih aktif di `.env` dan cara menonaktifkannya.

## 10. Modul Berikutnya

[M4 — Pipeline Reliability](../M4_Pipeline_Reliability/LAB.md): memantau semua penjaga ini dengan SQL, Prometheus, dan Grafana.
