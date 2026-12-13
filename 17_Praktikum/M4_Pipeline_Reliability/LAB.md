# M4 — Pipeline Reliability
[← Panduan utama](../README.md) · [← Modul sebelumnya](../M3_Data_Quality_Anomaly/LAB.md) · [Modul berikutnya →](../M5_AI_Pipeline_Workflow/LAB.md)

> **Estimasi waktu:** 60–75 menit · **Tingkat kesulitan:** Menengah · **Prerequisite:** Lab M1 dan M3 selesai · **Hasil akhir:** *Monitoring dashboard concept* (`latihan/m4_dashboard_konsep.md`) + 3 query monitoring + 1 alert rule

## 1. Gambaran Umum

Anda bertugas **on-call** (siaga) untuk pipeline klaim harian minggu ini. Pagi hari, unit klaim bertanya: "Apakah
laporan hari ini sudah benar?" Modul ini mengikuti hari kerja Anda sebagai on-call:

1. menjawab pertanyaan kesehatan pipeline dengan **SQL** di tabel `monitoring.*` (M4.2);
2. menulis **alert rule** `StaleWarehouseData` supaya data basi ketahuan sebelum user bisnis melihatnya (M4.3);
3. **[Jalur Lengkap]** menyalakan Exporter, Prometheus, Grafana, dan memuat alert Anda (M4.5);
4. memicu kegagalan teknis lalu **rerun aman** (M4.6);
5. merancang **konsep dashboard** untuk tim on-call (M4.4, output modul).

Business problem: pipeline yang gagal diam-diam lebih berbahaya daripada pipeline yang gagal terang-terangan.
Laporan basi atau setengah jadi yang terlanjur dipakai rapat manajemen adalah *incident* yang mahal.

## 2. Tujuan Pembelajaran

1. Menjawab pertanyaan on-call (sukses? segar? apa yang rusak?) dengan SQL read-only di `monitoring.*`.
2. Menjelaskan rantai observability: tabel monitoring → Exporter → Prometheus → Grafana.
3. Menulis alert rule Prometheus yang benar (metrik, ambang, `for`, severity).
4. Membuktikan publish yang gagal tidak memajukan Watermark dan tidak menulis setengah data, lalu rerun aman.

## 3. Konsep Dasar

### 3.1 Tabel monitoring adalah "kotak hitam" pipeline

Setiap task menulis jejaknya ke PostgreSQL: `monitoring.pipeline_runs` (satu baris per run), `task_runs`,
`dq_results`, `watermarks`, `reconciliation`, `alerts`, `incidents`. Role `msig_monitoring_viewer` hanya boleh
membaca schema ini (Least Privilege: role hanya diberi hak minimum yang dibutuhkan). Pemeriksa `cek.py` menjalankan
query Anda sebagai role ini dalam transaksi read-only.

### 3.2 Rantai observability

```mermaid
flowchart LR
    T[Task pipeline berumur pendek] -->|menulis| DB[(PostgreSQL monitoring.*)]
    DB -->|query saat di-scrape| X[Exporter :9108]
    P[Prometheus :9090] -->|scrape tiap 15 detik| X
    P -->|evaluasi rule tiap 15 detik| R[Recording dan Alert rule]
    G[Grafana :3000] -->|datasource Prometheus| P
    G -->|datasource MonitoringDB SQL| DB
```

| Komponen | Peran | File |
|---|---|---|
| Exporter | service yang **hidup terus**; setiap kali di-scrape, meng-query `monitoring.*` sebagai `msig_monitoring_viewer` lalu menyajikan 31 metric family `msig_*` | [`msig_de/exporter.py`](../../msig_de/exporter.py) |
| Prometheus | menarik (*pull*) metrik tiap 15 detik, menyimpan time series, mengevaluasi rule | [`prometheus.yml`](../../13_Infrastructure/prometheus/prometheus.yml) |
| Recording rule | PromQL yang dihitung terus dan disimpan sebagai seri baru, mis. `msig:pipeline_runs:success_ratio` | [`recording_rules.yml`](../../13_Infrastructure/prometheus/recording_rules.yml) |
| Alert rule | kondisi yang, bila benar selama `for`, berubah dari *pending* menjadi *firing* | [`alert_rules.yml`](../../13_Infrastructure/prometheus/alert_rules.yml), [`praktikum_rules.yml`](../../13_Infrastructure/prometheus/praktikum_rules.yml) |
| Grafana | 5 dashboard, refresh otomatis 30 detik; panel angka terkini dari datasource **Prometheus**, grafik riwayat dan tabel detail dari datasource **MonitoringDB** (SQL langsung ke PostgreSQL, user read-only) | [`grafana/dashboards/`](../../13_Infrastructure/grafana/dashboards/) |

- **Mengapa Exporter harus persisten?** Task pipeline hanya hidup beberapa detik lalu selesai. Prometheus *menarik*
  metrik, jadi proses yang sudah mati tidak bisa di-scrape. Exporter menjembatani: task menyimpan state di database,
  Exporter yang selalu hidup mengubahnya menjadi metrik.
- **Label metrik** hanya berisi nilai terbatas (`table`, `severity`, `task`), tidak pernah `claim_id` atau nama
  nasabah: itu meledakkan jumlah seri (kardinalitas) dan membocorkan data pribadi.
- **Alertmanager tidak dikonfigurasi.** Alert terlihat di Prometheus → *Alerts*, tidak dikirim ke email/chat.
- **Dashboard sebagai code.** [`build_dashboards.py`](../../13_Infrastructure/grafana/build_dashboards.py) membuat file
  JSON dashboard. Script ini hanya dijalankan saat **desain** dashboard berubah, tidak perlu dijadwalkan Airflow;
  data di panel diperbarui sendiri oleh refresh Grafana. Peserta tidak perlu menjalankannya.

### 3.3 Watermark age vs source lag

- `msig_watermark_age_seconds{table}` = detik sejak watermark terakhir **di-commit** (`now() - committed_at`). Ini
  ukuran "kapan pipeline terakhir sukses". Dipakai alert Anda, `StaleWarehouseData`.
- `msig_watermark_source_lag_seconds{table}` = selisih data terbaru di source dengan watermark. Sudah dipakai alert
  bawaan `FreshnessLag`.

### 3.4 Menulis dan menjalankan SQL latihan

1. Di VS Code buka file `.sql` di `17_Praktikum/M4_Pipeline_Reliability/latihan/`.
2. Ganti `SELECT 1;` dengan query Anda, hapus blok komentar `TODO`, lalu **simpan** (Ctrl+S / Cmd+S).
3. Di terminal yang berada di **root proyek**, jalankan:

```bash
python 17_Praktikum/jalankan_sql.py 17_Praktikum/M4_Pipeline_Reliability/latihan/m4_q1_success_rate.sql --tampil
```

`jalankan_sql.py` mengeksekusi file sebagai user `.env` (pemilik database), mencetak hasil statement terakhir
(maks 50 baris), lalu COMMIT. Untuk file yang hanya berisi SELECT, tidak ada yang berubah. Penilaian resmi tetap
`cek.py`, yang menjalankan query sebagai `msig_monitoring_viewer`.

> **Troubleshooting:** Dua kesalahan paling sering:
> (1) Terminal berada di dalam folder `latihan/` atau `kunci/`, sehingga muncul
> `can't open file '.../latihan/17_Praktikum/jalankan_sql.py'`. Kembali ke root proyek (`cd` ke folder
> `MSIG_AI_DATA_ENGINEERING_END_TO_END_V2`), lalu ulangi.
> (2) Ada tanda kutip `'` atau `"` yang tidak tertutup di command, sehingga prompt berubah menjadi `quote>` atau
> `dquote>`. Tekan Ctrl+C, lalu ketik ulang command tanpa kutip.

## 4. Posisi dalam End-to-End Pipeline

```mermaid
flowchart LR
    A[extract sampai quality_gate] --> B[warehouse_publish] --> C[reconciliation] --> D[commit_watermark]
    D --> E[update_metrics] --> F[finalize]
    B -. gagal .-> I[create_incident, llm_diagnosis, human_review, notify]
    F --> M[(monitoring.*)]
    M --> X[Exporter] --> P[Prometheus] --> G[Grafana]
    style M fill:#ffe9a8
    style X fill:#ffe9a8
    style P fill:#ffe9a8
    style G fill:#ffe9a8
```

M4 tidak mengubah logika pipeline. M4 mengamati hasilnya, dan M4.6 sengaja menggagalkan task `warehouse_publish`.

## 5. Prerequisite

- [ ] Lab M1 dan M3 selesai (ada riwayat run di `monitoring.pipeline_runs`).
- [ ] Terminal VS Code di **root proyek**, venv aktif.
- [ ] **[Jalur Lengkap]** Prometheus dan Grafana terpasang (macOS, Linux, atau WSL2).

```bash
python 17_Praktikum/00_Persiapan/cek_lingkungan.py
python 17_Praktikum/cek.py M3
```

> **Expected output:** `cek_lingkungan.py` diakhiri `Laptop siap untuk Jalur Inti` (Jalur Lengkap: tool
> Prometheus/Grafana juga terdeteksi). `cek.py M3` tanpa gagal.

## 6. Daftar File yang Digunakan

| File | Fungsi | Tindakan peserta |
|---|---|---|
| [`latihan/m4_q1_success_rate.sql`](latihan/m4_q1_success_rate.sql), [`m4_q2_top_dq_rules.sql`](latihan/m4_q2_top_dq_rules.sql), [`m4_q3_freshness.sql`](latihan/m4_q3_freshness.sql) | 3 query on-call (M4.2) | EDIT, RUN |
| [`latihan/m4_alert_rule.yml`](latihan/m4_alert_rule.yml) | alert `StaleWarehouseData` (M4.3) | EDIT |
| [`latihan/m4_dashboard_konsep.md`](latihan/m4_dashboard_konsep.md) | lembar kerja dashboard (M4.4) | EDIT |
| [`jalankan_sql.py`](../jalankan_sql.py) | menjalankan file `.sql` dan menampilkan hasil | RUN |
| [`praktikum_rules.yml`](../../13_Infrastructure/prometheus/praktikum_rules.yml) | tempat memuat alert Anda ke Prometheus (M4.5) | EDIT (Jalur Lengkap) |
| [`observability.sh`](../../13_Infrastructure/native/observability.sh) | start/status/stop Exporter, Prometheus, Grafana | RUN (Jalur Lengkap) |
| [`step15_collect_pipeline_metrics.py`](../../07_Pipeline_Reliability/step15_collect_pipeline_metrics.py) | verifikasi stack observability | RUN (opsional) |
| [`step05_incremental_load.py`](../../04_Data_Engineering_Fundamentals/step05_incremental_load.py) | simulasi + injeksi kegagalan + rerun (M4.6) | RUN |
| [`msig_de/exporter.py`](../../msig_de/exporter.py), [`alert_rules.yml`](../../13_Infrastructure/prometheus/alert_rules.yml), [`recording_rules.yml`](../../13_Infrastructure/prometheus/recording_rules.yml) | daftar metrik dan rule bawaan | REFERENCE, DO NOT EDIT |
| [`build_dashboards.py`](../../13_Infrastructure/grafana/build_dashboards.py) | generator dashboard JSON | REFERENCE, DO NOT EDIT |
| [`cek.py`](../cek.py) | pemeriksa otomatis | VALIDATE |

## 7. Urutan Latihan

| Exercise ID | Judul | Aktivitas | Estimasi |
|---|---|---|---|
| M4.2 | Menjawab pertanyaan on-call dengan SQL | EDIT, RUN, VALIDATE | 15 menit |
| M4.3 | Alert rule `StaleWarehouseData` | EDIT, VALIDATE | 10 menit |
| M4.5 | [Jalur Lengkap] Nyalakan observability dan muat alert | RUN, EDIT, OBSERVE | 15 menit |
| M4.6 | Picu kegagalan teknis lalu rerun aman | RUN, OBSERVE | 10 menit |
| M4.4 | Monitoring dashboard concept (output modul) | EDIT, VALIDATE | 15 menit |

M4.4 dikerjakan terakhir karena memakai hasil semua exercise sebelumnya. Jalur Inti melewati M4.5.


---

### M4.2 — Menjawab pertanyaan on-call dengan SQL

#### A. Tujuan
Menulis tiga query read-only yang menjawab: seberapa sering run sukses, rule kualitas apa yang paling banyak menolak
data, dan seberapa segar warehouse.

#### B. Business Scenario
Jam 08.00 kepala unit klaim bertanya di chat: "Pipeline aman? Data hari ini sudah masuk?" Anda punya 5 menit dan
akses read-only ke `monitoring.*`.

#### C. Informasi Pengerjaan

| Item | Nilai |
|---|---|
| Estimasi waktu | 15 menit |
| Jenis aktivitas | EDIT, RUN, VALIDATE |
| Working directory | root proyek |
| File yang dibuka | `latihan/m4_q1_success_rate.sql`, `m4_q2_top_dq_rules.sql`, `m4_q3_freshness.sql` |
| File yang diedit | tiga file di atas |
| File yang dijalankan | `17_Praktikum/jalankan_sql.py`, `17_Praktikum/cek.py` |
| Database impact | Read-only |
| Required service | PostgreSQL |
| Expected result | tiga baris `✅ Latihan M4.2 ...` di `cek.py M4` |

#### D. Kondisi Awal
Setiap file berisi `SELECT 1;` dan blok `TODO M4.2-0x`. Kolom output WAJIB tertulis di komentar file.

#### E. Langkah Pengerjaan

##### Langkah 1 — Buka file
Buka ketiga file `.sql` di VS Code (lihat bagian 3.4).

##### Langkah 2 — Pahami code yang tersedia
Komentar di tiap file menyebut tabel, kolom yang tersedia, kolom output WAJIB (nama dan urutan), dan urutan baris.
`cek.py` membandingkan hasil Anda dengan referensi dari data Anda sendiri, jadi query tidak harus sama persis,
tetapi nama kolom, urutan kolom, dan isi baris harus sama.

##### Langkah 3 — Lengkapi latihan
- `M4.2-01` (q1): `run_type, total_run, run_sukses, success_rate_pct` dari `monitoring.pipeline_runs`, urut `run_type`.
- `M4.2-02` (q2): `rule_id, table_name, total_failed_rows` untuk severity ERROR/CRITICAL, top 5.
- `M4.2-03` (q3): `table_name, last_updated_at, umur_jam` dari `monitoring.watermarks`.

<details><summary>Hint 1</summary>

q1: PostgreSQL bisa menghitung subset di dalam agregat dengan `count(*) FILTER (WHERE ...)`. q2: filter severity
dengan `WHERE ... IN (...)` sebelum `GROUP BY`. q3: `now() - committed_at` menghasilkan interval.
</details>

<details><summary>Hint 2</summary>

q1: kalikan dengan `100.0` (bukan `100`) agar pembagian desimal, dan bungkus penyebut dengan `NULLIF(..., 0)`.
q2: urutkan dua kunci: total turun, lalu `rule_id` naik; batasi 5. q3: `extract(epoch FROM <interval>)` memberi
detik; bagi 3600 untuk jam.
</details>

<details><summary>Hint 3</summary>

Kerangka q1: `SELECT run_type, count(*) AS total_run, <count sukses> AS run_sukses, round(<persen>, 1) AS
success_rate_pct FROM monitoring.pipeline_runs GROUP BY ... ORDER BY ...`. Kerangka q3: `round((<detik> / 3600)::numeric, 1)`;
`::numeric` diperlukan karena `round(x, 1)` tidak menerima double precision.
</details>

Jika masih buntu setelah Hint 3, minta trainer menunjukkan solusi referensi.

##### Langkah 4 — Jalankan program
Menampilkan hasil query Anda. Hanya SELECT, tidak mengubah database.

```bash
python 17_Praktikum/jalankan_sql.py 17_Praktikum/M4_Pipeline_Reliability/latihan/m4_q1_success_rate.sql --tampil
python 17_Praktikum/jalankan_sql.py 17_Praktikum/M4_Pipeline_Reliability/latihan/m4_q2_top_dq_rules.sql --tampil
python 17_Praktikum/jalankan_sql.py 17_Praktikum/M4_Pipeline_Reliability/latihan/m4_q3_freshness.sql --tampil
```

##### Langkah 5 — Amati hasil

> **Expected output:** baris `Target: LOCAL PostgreSQL ...`, header kolom sesuai komentar file, baris hasil, dan
> `✅ selesai (COMMIT)`. q1 = satu baris per `run_type`; q2 = maksimal 5 baris; q3 = satu baris per tabel (11 tabel).

Contoh output q2 — angka Anda akan berbeda:

```text
rule_id | table_name | total_failed_rows
ASM_CLAIM_EXISTS | claim_assessments | 1046
SCH_POLICY_EXISTS | premium_schedules | 909
SET_CLAIM_EXISTS | claim_settlements | 895
PAY_SCHEDULE_EXISTS | premium_payments | 822
CLM_POLICY_EXISTS | claims | 689
```

##### Langkah 6 — Interpretasikan hasil
- q1: run INCREMENTAL yang tidak SUCCESS berasal dari skenario kegagalan yang sengaja dijalankan (FAILED atau BLOCKED oleh gate).
- q2: rule teratas umumnya *referential integrity* (`*_EXISTS`: baris anak tanpa induk). Ini temuan untuk tim sistem sumber, bukan bug pipeline.
- q3: `umur_jam` sama untuk semua tabel karena setiap run sukses meng-commit watermark semua tabel. `last_updated_at`
  tabel master (mis. `products`) bisa sangat lama karena datanya jarang berubah; itu bukan tanda pipeline macet.

##### Langkah 7 — Validasi hasil

```bash
python 17_Praktikum/cek.py M4
```

> **Expected output:** `✅ Latihan M4.2 m4_q1_success_rate.sql — N baris`, begitu juga q2 dan q3.

Bila gagal `kolom [...] ≠ [...]`: samakan nama dan urutan kolom. Bila gagal `cek nilai/urutan`: periksa filter, pembulatan,
dan ORDER BY.

##### Langkah 8 — Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| `can't open file '.../latihan/17_Praktikum/jalankan_sql.py'` | terminal di dalam folder latihan/kunci | lihat prompt terminal | `cd` ke root proyek |
| `FileNotFoundError: ... .sql` | path file salah atau relatif terhadap folder lain | `ls 17_Praktikum/M4_Pipeline_Reliability/latihan` | pakai path lengkap dari root seperti di Langkah 4 |
| Prompt menjadi `quote>` / `dquote>` | tanda kutip tidak tertutup | lihat command terakhir | Ctrl+C, ketik ulang tanpa kutip |
| Hasil masih `?column?` / `1` | file belum disimpan | judul tab VS Code bertanda titik | simpan file (Ctrl+S / Cmd+S) |
| `success_rate_pct` = 0 atau bulat | pembagian integer | lihat Hint 2 | pakai `100.0` |
| `function round(double precision, integer) does not exist` | lupa cast | lihat Hint 3 | tambahkan `::numeric` |

##### Langkah 9 — Pertanyaan Pemahaman
1. Mengapa umur watermark dihitung dari `committed_at`, bukan `last_updated_at`?
2. Mengapa on-call cukup diberi role read-only `msig_monitoring_viewer`, bukan akses ke tabel klaim?

##### Langkah 10 — Completion Checklist
- [ ] Tiga baris M4.2 lulus.

##### Langkah 11 — Lanjutkan ke Exercise Berikutnya
Lanjut ke M4.3.

---

### M4.3 — Alert rule `StaleWarehouseData`

#### A. Tujuan
Menulis alert rule Prometheus yang mendeteksi watermark tidak maju lebih dari 26 jam.

#### B. Business Scenario
Pipeline berjalan harian. Bila suatu pagi DAG harian tidak jalan, laporan kemarin tetap tampil seolah-olah terbaru.
Tim harus tahu **sebelum** user bisnis membuka laporan basi. Toleransi: 24 jam + 2 jam = 26 jam.

#### C. Informasi Pengerjaan

| Item | Nilai |
|---|---|
| Estimasi waktu | 10 menit |
| Jenis aktivitas | EDIT, VALIDATE |
| Working directory | root proyek |
| File yang dibuka | `latihan/m4_alert_rule.yml`, `13_Infrastructure/prometheus/alert_rules.yml` (contoh) |
| File yang diedit | `latihan/m4_alert_rule.yml` |
| File yang dijalankan | `17_Praktikum/cek.py` |
| Database impact | Read-only (cek.py membaca metrik exporter dari `monitoring.*`) |
| Required service | PostgreSQL (untuk daftar metrik); `promtool` opsional |
| Expected result | lima baris `✅ Latihan M4.3 ...` |

#### D. Kondisi Awal
`expr`, `labels.severity`, dan `annotations.summary` bernilai `"TODO"`. `alert: StaleWarehouseData` dan `for: 10m` sudah benar.

#### E. Langkah Pengerjaan

##### Langkah 1 — Buka file
Buka [`latihan/m4_alert_rule.yml`](latihan/m4_alert_rule.yml). Buka juga
[`alert_rules.yml`](../../13_Infrastructure/prometheus/alert_rules.yml) sebagai contoh bentuk rule.

##### Langkah 2 — Pahami code yang tersedia
- `expr`: kondisi PromQL. Setiap seri yang memenuhi kondisi menjadi satu alert (satu per tabel).
- `for: 10m`: kondisi harus bertahan 10 menit sebelum *firing*, supaya alert tidak berkedip (*flapping*).
- `labels.severity`: `warning` atau `critical`.
- `annotations.summary`: pesan untuk on-call; `{{ $labels.table }}` diganti nama tabel.

##### Langkah 3 — Lengkapi latihan
TODO `M4.3-01` (expr), `M4.3-02` (severity), `M4.3-03` (summary). Satuan `msig_watermark_age_seconds` adalah detik.

<details><summary>Hint 1</summary>

Bentuk expr: `<nama_metrik> > <ambang>`. Lihat contoh `FreshnessLag` di `alert_rules.yml`, tetapi metriknya berbeda.
</details>

<details><summary>Hint 2</summary>

26 jam dalam detik = 26 × 3600. Pemeriksa menerima angka langsung atau perkalian (`26 * 3600`). Data basi tetap
data (bukan kosong), dan kegagalan run sudah ditangkap `PipelineRunFailed` (critical); pilih severity yang sesuai.
</details>

<details><summary>Hint 3</summary>

Kerangka: `expr: msig_watermark_age_seconds > <angka>`, `severity: <warning|critical>`,
`summary: "Watermark {{ $labels.table }} ... — cek ..."`.
</details>

Jika masih buntu setelah Hint 3, minta trainer menunjukkan solusi referensi.

##### Langkah 4 — Jalankan program
Tidak ada program terpisah. Opsional, bila `promtool` terpasang:

```bash
promtool check rules 17_Praktikum/M4_Pipeline_Reliability/latihan/m4_alert_rule.yml
```

##### Langkah 5 — Amati hasil

> **Expected output:** `SUCCESS: 1 rules found`.

##### Langkah 6 — Interpretasikan hasil
`promtool` hanya memeriksa sintaks. Kebenaran metrik dan ambang diperiksa `cek.py`.

##### Langkah 7 — Validasi hasil

```bash
python 17_Praktikum/cek.py M4
```

> **Expected output (bagian M4.3):**

```text
✅ Latihan M4.3: YAML valid & field lengkap — StaleWarehouseData
✅ Latihan M4.3: severity warning/critical — warning
✅ Latihan M4.3: metrik di expr benar-benar ada di exporter — msig_watermark_age_seconds
✅ Latihan M4.3: ambang = 26 jam — 93600 detik
✅ Latihan M4.3: promtool check rules —   SUCCESS: 1 rules found
```

Tanpa `promtool`, baris terakhir menjadi `⏭️` (dilewati), bukan gagal.

##### Langkah 8 — Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| `ambang = 26 jam — tidak terbaca` | ambang ditulis `26h` atau ada teks lain | lihat expr | tulis angka atau `26 * 3600` |
| `metrik ... ada di exporter` gagal | salah ketik nama metrik | bandingkan dengan `msig_de/exporter.py` | pakai `msig_watermark_age_seconds` |
| `YAML valid & field lengkap` gagal | masih ada `TODO` di nilai rule, atau indentasi rusak | `promtool check rules ...` | ganti ketiga nilai, pakai spasi (bukan tab) |

##### Langkah 9 — Pertanyaan Pemahaman
1. Apa yang terjadi bila `for: 10m` dihapus?
2. Apa beda alert Anda dengan `FreshnessLag` bawaan?

##### Langkah 10 — Completion Checklist
- [ ] Lima baris M4.3 lulus (atau promtool dilewati).

##### Langkah 11 — Lanjutkan ke Exercise Berikutnya
Jalur Lengkap: lanjut ke M4.5. Jalur Inti: lanjut ke M4.6.

---

### M4.5 — [Jalur Lengkap] Nyalakan observability dan muat alert

#### A. Tujuan
Melihat rantai observability berjalan nyata, lalu memuat alert Anda ke Prometheus.

#### B. Business Scenario
Tim ingin alert data basi aktif di Prometheus yang sama dengan alert produksi lainnya, dan dashboard Grafana siap
dibuka saat rapat pagi.

#### C. Informasi Pengerjaan

| Item | Nilai |
|---|---|
| Estimasi waktu | 15 menit |
| Jenis aktivitas | RUN, EDIT, OBSERVE |
| Working directory | root proyek |
| File yang dibuka | `13_Infrastructure/prometheus/praktikum_rules.yml` |
| File yang diedit | `13_Infrastructure/prometheus/praktikum_rules.yml` |
| File yang dijalankan | `observability.sh`, `step15_collect_pipeline_metrics.py` (opsional), `cek.py` |
| Database impact | Read-only (Exporter dan Grafana hanya membaca) |
| Required service | PostgreSQL, Prometheus, Grafana (macOS/Linux/WSL2) |
| Expected result | 3 service HTTP 200; `✅ Prometheus: rule StaleWarehouseData dimuat` |

#### D. Kondisi Awal
M4.3 lulus. `praktikum_rules.yml` berisi `groups: []` (tidak ada rule tambahan).

#### E. Langkah Pengerjaan

##### Langkah 1 — Buka file
Buka [`praktikum_rules.yml`](../../13_Infrastructure/prometheus/praktikum_rules.yml) dan
[`prometheus.yml`](../../13_Infrastructure/prometheus/prometheus.yml).

##### Langkah 2 — Pahami code yang tersedia
`prometheus.yml` men-scrape `localhost:9108` (Exporter) dan dirinya sendiri setiap 15 detik, lalu memuat tiga file
rule: `recording_rules.yml`, `alert_rules.yml`, `praktikum_rules.yml`.

##### Langkah 3 — Lengkapi latihan
Salin **seluruh isi** `latihan/m4_alert_rule.yml` ke `praktikum_rules.yml`, menggantikan baris `groups: []`.
Simpan. File ini harus selalu YAML yang valid.

##### Langkah 4 — Jalankan program
Menyalakan tiga service sebagai proses background lokal.

> **Perhatian:** `start` menjalankan proses Exporter (:9108), Prometheus (:9090), dan Grafana (:3000) di laptop Anda
> sampai dihentikan dengan `stop`. Tidak menulis database.

```bash
bash 13_Infrastructure/native/observability.sh start
bash 13_Infrastructure/native/observability.sh status
```

Validasi file rule, lalu minta Prometheus membaca ulang konfigurasinya:

```bash
promtool check rules 13_Infrastructure/prometheus/praktikum_rules.yml
curl -X POST http://127.0.0.1:9090/-/reload
```

Opsional, verifikasi otomatis seluruh stack (menulis file bukti `15_Execution_Evidence/07_reliability/observability_verification.json`):

```bash
python 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py
```

Peserta Windows tanpa WSL hanya bisa menjalankan Exporter: `python -m msig_de.exporter` (hentikan dengan Ctrl+C),
lalu buka http://127.0.0.1:9108/metrics.

##### Langkah 5 — Amati hasil

> **Expected output (status):**

```text
exporter: HTTP 200 (http://127.0.0.1:9108/metrics)
prometheus: HTTP 200 (http://127.0.0.1:9090/-/healthy)
grafana: HTTP 200 (http://127.0.0.1:3000/api/health)
```

> **Expected output (step15, cuplikan):** `"exporter_families": 31`, `"targets_up": 2`, `rules_ok` = jumlah rule
> (14 bawaan, 15 setelah rule Anda dimuat), dan datasource `MonitoringDB` serta `Prometheus` berstatus `OK`.

Buka di browser:
- http://127.0.0.1:9108/metrics: cari `msig_watermark_age_seconds`.
- http://127.0.0.1:9090: *Status → Targets* (2 UP), *Alerts* (rule `StaleWarehouseData` berstatus inactive).
- http://127.0.0.1:3000 (tanpa login, mode viewer): Dashboards → folder **MSIG AI Data Engineering (synthetic)**.

##### Langkah 6 — Interpretasikan hasil
Alert Anda *inactive* karena watermark masih segar. Di dashboard, panel stat di atas berasal dari Prometheus,
sedangkan grafik riwayat dan tabel di bawah berasal dari MonitoringDB. Dashboard 5 (*AI & Incident*) baru terisi
penuh setelah Lab M5.

##### Langkah 7 — Validasi hasil

```bash
python 17_Praktikum/cek.py M4
```

> **Expected output (bagian Jalur Lengkap):**

```text
✅ Exporter /metrics aktif — http://127.0.0.1:9108/metrics
✅ Prometheus: semua target UP — 2/2 UP
✅ Prometheus: expr alert Anda valid (PromQL) — 0 seri cocok saat ini
✅ Prometheus: rule StaleWarehouseData dimuat
✅ Grafana aktif — http://127.0.0.1:3000
```

"0 seri cocok" berarti expr valid tetapi tidak ada tabel yang basi. Itu yang diharapkan.

##### Langkah 8 — Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| Rule `dimuat` dilewati | belum disalin atau belum reload | buka `praktikum_rules.yml` | salin isi rule, jalankan `curl -X POST .../-/reload` |
| Reload gagal / rule tidak muncul | YAML tidak valid | `promtool check rules 13_Infrastructure/prometheus/praktikum_rules.yml` | perbaiki indentasi; minimal kembalikan ke `groups: []` |
| Grafana gagal start: `could not find config defaults` (Linux) | Grafana di lokasi non-standar | `cat 13_Infrastructure/runtime/logs/grafana.out` | tambahkan `GRAFANA_HOME=<folder share/grafana>` di `.env` |
| Port 9090/3000 sudah dipakai | service bawaan apt masih jalan | `bash 13_Infrastructure/native/observability.sh status` | `sudo systemctl stop prometheus grafana-server` |

##### Langkah 9 — Pertanyaan Pemahaman
1. Mengapa Prometheus tidak men-scrape task pipeline secara langsung?
2. Kapan `build_dashboards.py` perlu dijalankan ulang, dan kapan tidak?

##### Langkah 10 — Completion Checklist
- [ ] Tiga service HTTP 200.
- [ ] `✅ Prometheus: rule StaleWarehouseData dimuat`.

##### Langkah 11 — Lanjutkan ke Exercise Berikutnya
Lanjut ke M4.6. Biarkan service tetap hidup untuk melihat alert *firing*.

---

### M4.6 — Picu kegagalan teknis lalu rerun aman

#### A. Tujuan
Membuktikan bahwa publish yang gagal tidak mengubah warehouse dan tidak memajukan Watermark, lalu rerun
mempublikasikan perubahan tepat sekali.

#### B. Business Scenario
Malam ini koneksi ke warehouse putus di tengah pipeline. Pagi hari Anda harus memastikan tidak ada data setengah
jadi, lalu menjalankan ulang tanpa menghasilkan duplikat.

#### C. Informasi Pengerjaan

| Item | Nilai |
|---|---|
| Estimasi waktu | 10 menit |
| Jenis aktivitas | RUN, OBSERVE |
| Working directory | root proyek |
| File yang dibuka | tidak ada |
| File yang diedit | tidak ada |
| File yang dijalankan | `04_Data_Engineering_Fundamentals/step05_incremental_load.py` |
| Database impact | Write: 1 hari simulasi di `source.*`, 2 run pipeline, incident + diagnosis LLM + human review |
| Required service | PostgreSQL; Prometheus untuk melihat alert (Jalur Lengkap) |
| Expected result | run pertama FAILED dan warehouse tetap; rerun SUCCESS dan warehouse bertambah |

#### D. Kondisi Awal
Pipeline sehat (run terakhir SUCCESS).

#### E. Langkah Pengerjaan

##### Langkah 1 — Buka file
Tidak ada file yang diedit. Baca docstring [`step05_incremental_load.py`](../../04_Data_Engineering_Fundamentals/step05_incremental_load.py).

##### Langkah 2 — Pahami code yang tersedia
`--inject fatal:warehouse_publish` membuat task `warehouse_publish` gagal di awal task. Task ini termasuk NO_RETRY
(tidak di-retry otomatis). Publish sendiri berjalan dalam satu transaksi, jadi kegagalan di tengah publish pun
di-ROLLBACK. `commit_watermark` hanya berjalan setelah publish dan reconciliation sukses. Bila run gagal, failure
path menjalankan `create_incident`, `llm_diagnosis` (mode `OFFLINE_MOCK` tanpa API key), `human_review`, `notify`.

##### Langkah 3 — Lengkapi latihan
Tidak ada yang dilengkapi. Sebelum mulai, catat output `m4_q1_success_rate.sql` dan `m4_q3_freshness.sql` (M4.2).

##### Langkah 4 — Jalankan program
Simulasikan 1 hari bisnis dan gagalkan publish secara sengaja:

> **Perhatian:** Menulis 1 hari data simulasi ke `source.*` (tanggal simulasi maju 1 hari), menjalankan pipeline
> sampai gagal, dan membuat incident, diagnosis, serta permintaan human review. Data ini dipakai lagi di Lab M5.

```bash
python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject fatal:warehouse_publish
```

Rerun tanpa perbaikan apa pun (anggap gangguan tadi bersifat sementara):

> **Perhatian:** Menjalankan pipeline incremental yang mempublikasikan perubahan yang tertahan ke warehouse.

```bash
python 04_Data_Engineering_Fundamentals/step05_incremental_load.py
```

##### Langkah 5 — Amati hasil

> **Expected output (run 1):** `"status": "FAILED"`, dan `before.fact_claim_rows` **sama dengan**
> `after.fact_claim_rows`.
>
> **Expected output (rerun):** `"status": "SUCCESS"`, dan `after.fact_claim_rows` lebih besar dari `before`
> (bertambah sebanyak klaim baru hari simulasi itu).

Ulangi query M4.2 q1 dan q3: `total_run` INCREMENTAL bertambah 2 dan `run_sukses` bertambah 1. Setelah run FAILED,
`umur_jam` tidak kembali ke 0; setelah rerun SUCCESS, `umur_jam` kembali mendekati 0.

**[Jalur Lengkap]** Dalam ±30 detik setelah run 1 (scrape 15 detik + evaluasi 15 detik), Prometheus → *Alerts*
menampilkan `PipelineRunFailed` **firing** (critical). Alert reda sendiri setelah rerun SUCCESS.

##### Langkah 6 — Interpretasikan hasil
Watermark tidak maju saat gagal, sehingga rerun mengambil ulang perubahan yang sama. Publish atomik ditambah
watermark yang di-commit terakhir membuat rerun aman: tidak ada data hilang, tidak ada duplikat.

##### Langkah 7 — Validasi hasil
Tidak ada pemeriksaan `cek.py` khusus. Validasi dengan membandingkan angka `before`/`after` dan query M4.2.

##### Langkah 8 — Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| Run 1 FAILED di `quality_gate`, bukan `warehouse_publish` | file `MSIG_EXTRA_RULES` dari M3 error | baca output/log run | perbaiki file latihan M3 atau komentari barisnya di `.env` |
| Rerun status BLOCKED | Quality Gate FAIL karena data hari itu | lihat `gate` di output | wajar untuk data rusak; dibahas di M5 |
| Alert tidak muncul | Prometheus tidak hidup (Jalur Inti) | `bash 13_Infrastructure/native/observability.sh status` | lewati bagian Jalur Lengkap |

##### Langkah 9 — Pertanyaan Pemahaman
1. Apa yang terjadi bila watermark di-commit **sebelum** publish?
2. Mengapa `warehouse_publish` tidak di-retry otomatis?

##### Langkah 10 — Completion Checklist
- [ ] Run 1 FAILED, `fact_claim_rows` tidak berubah.
- [ ] Rerun SUCCESS, `fact_claim_rows` bertambah sekali.

##### Langkah 11 — Lanjutkan ke Exercise Berikutnya
Lanjut ke M4.4.

---

### M4.4 — Monitoring dashboard concept (output modul)

#### A. Tujuan
Merancang dashboard on-call yang menjawab empat pertanyaan kunci dalam kurang dari 30 detik.

#### B. Business Scenario
Tim on-call baru akan dirotasi bulan depan. Mereka butuh satu layar yang menunjukkan apakah pipeline aman, dan
aturan jelas mana yang membangunkan orang di malam hari.

#### C. Informasi Pengerjaan

| Item | Nilai |
|---|---|
| Estimasi waktu | 15 menit |
| Jenis aktivitas | EDIT, VALIDATE |
| Working directory | root proyek |
| File yang dibuka | `latihan/m4_dashboard_konsep.md`, `msig_de/exporter.py`, `alert_rules.yml` |
| File yang diedit | `latihan/m4_dashboard_konsep.md` |
| File yang dijalankan | `17_Praktikum/cek.py` |
| Database impact | None |
| Required service | tidak ada (Grafana opsional sebagai inspirasi) |
| Expected result | `✅ Konsep dashboard (m4_dashboard_konsep.md) — terisi` |

#### D. Kondisi Awal
Lembar kerja berisi penanda `TODO M4.4-01` s.d. `TODO M4.4-04` dan satu baris contoh panel.

#### E. Langkah Pengerjaan

##### Langkah 1 — Buka file
Buka [`latihan/m4_dashboard_konsep.md`](latihan/m4_dashboard_konsep.md).

##### Langkah 2 — Pahami code yang tersedia
Baris contoh: `msig_pipeline_last_run_success`, Stat, 1 hijau / 0 merah, on-call DE. Daftar metrik yang tersedia
ada di `msig_de/exporter.py` (atau http://127.0.0.1:9108/metrics); query riwayat bisa memakai SQL M4.2.

##### Langkah 3 — Lengkapi latihan
- `M4.4-01`: panel untuk 4 pertanyaan.
- `M4.4-02`: panel 2–5 (sumber, visualisasi, ambang, siapa bertindak).
- `M4.4-03`: satu contoh alert dan satu contoh cukup dashboard.
- `M4.4-04`: dua kontrol yang **mencegah** data buruk sampai ke laporan.

<details><summary>Hint 1</summary>

Pakai alert Anda (M4.3) untuk menentukan ambang panel umur watermark. Untuk kualitas data, lihat metrik
`msig_dq_failed_rows_last_run` dan `msig_quarantine_records`.
</details>

<details><summary>Hint 2</summary>

Untuk volume dan anomali, lihat `msig_batch_metric{metric="claim_count"}` dan `msig_anomaly_latest_flag`. Ingat:
flag anomali berarti investigasi, bukan tolak.
</details>

<details><summary>Hint 3</summary>

Alert = data hari itu tidak terbit atau salah (lihat severity `critical` di `alert_rules.yml`). Kontrol pencegah:
pikirkan apa yang terjadi di M3.2 (gate) dan M4.6 (watermark + publish atomik).
</details>

Jika masih buntu setelah Hint 3, minta trainer menunjukkan solusi referensi.

##### Langkah 4 — Jalankan program
Tidak ada program terpisah. **Jangan** menjalankan `build_dashboards.py`; latihan ini konsep, bukan mengubah dashboard.

##### Langkah 5 — Amati hasil
Pastikan tidak ada lagi kata `TODO` di file (termasuk di judul bagian).

##### Langkah 6 — Interpretasikan hasil
Bandingkan rancangan Anda dengan 5 dashboard Grafana yang sudah ada (Jalur Lengkap): panel mana yang Anda tambahkan
atau buang, dan mengapa.

##### Langkah 7 — Validasi hasil

```bash
python 17_Praktikum/cek.py M4
```

> **Expected output:** `✅ Konsep dashboard (m4_dashboard_konsep.md) — terisi` dan ringkasan `0 gagal`.
> Jalur Inti: baris Exporter/Prometheus/Grafana bernilai `⏭️` (dilewati), bukan gagal.

##### Langkah 8 — Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| `N baris masih TODO` | masih ada kata TODO | cari "TODO" di VS Code (Ctrl+F / Cmd+F) | ganti semua dengan jawaban |

##### Langkah 9 — Pertanyaan Pemahaman
1. Alert mana yang harus membangunkan orang jam 2 pagi? Mana yang cukup dilihat esok hari?
2. Kenapa label metrik tidak boleh berisi `claim_id` atau nama nasabah?
3. Sebutkan 3 kontrol di pipeline ini yang mencegah insiden, bukan hanya mendeteksinya.

##### Langkah 10 — Completion Checklist
- [ ] `cek.py M4` tanpa gagal.

##### Langkah 11 — Lanjutkan ke Exercise Berikutnya
Lanjut ke Ringkasan Modul.

## 8. Ringkasan Modul

- **Dikerjakan:** 3 query on-call, alert `StaleWarehouseData`, (Jalur Lengkap) stack observability + alert dimuat,
  injeksi kegagalan + rerun aman, konsep dashboard.
- **Dihasilkan:** file SQL, alert rule, `m4_dashboard_konsep.md`.
- **Yang berubah di DB/sistem:** M4.6 menambah 1 hari simulasi, 2 run pipeline, incident, diagnosis LLM, dan item
  human review. Jalur Lengkap: `praktikum_rules.yml` berisi rule Anda dan tiga service berjalan di background.
  Query M4.2 dan konsep dashboard tidak mengubah database.
- **Konsep:** monitoring sebagai data, Exporter persisten, scrape dan evaluasi 15 detik, recording vs alert rule,
  dua datasource Grafana, watermark yang di-commit terakhir membuat rerun aman.

Menghentikan service Jalur Lengkap bila sudah selesai:

```bash
bash 13_Infrastructure/native/observability.sh stop
```

## 9. Completion Checklist

- [ ] `python 17_Praktikum/cek.py M4` tanpa gagal.
- [ ] Saya bisa menggambar rantai tabel monitoring → Exporter → Prometheus → Grafana.
- [ ] Saya bisa menjelaskan mengapa run FAILED tidak meninggalkan data setengah jadi.

## 10. Modul Berikutnya

[M5 — AI in Data Pipeline & Workflow](../M5_AI_Pipeline_Workflow/LAB.md): menambahkan risk scoring klaim, diagnosis
incident oleh LLM, dan human review ke pipeline yang sudah Anda pantau.
