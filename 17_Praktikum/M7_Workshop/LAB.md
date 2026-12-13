# M7 — End-to-End Workshop: Simulasi Insiden Kelompok

[← Panduan utama](../README.md) · [← Modul sebelumnya](../M6_Governance_Security/LAB.md) · [Modul berikutnya →](../M8_Presentasi/LAB.md)

> **Estimasi waktu:** ±120 menit · **Tingkat kesulitan:** menengah–lanjut · **Prerequisite:** M1–M6 selesai (minimal Jalur Inti) · **Hasil akhir:** *working prototype* kelompok + lembar kerja berisi bukti nyata (`latihan/m7_lembar_kerja_kelompok.md`)

## 1. Gambaran Umum

Di M1–M6 setiap komponen dipelajari terpisah. Di M7 kelompok menjalankan **satu insiden dari awal sampai pulih**:
batch sehat → batch bermasalah → investigasi (data quality, anomali, orkestrasi, observability, AI) → keputusan
manusia → perbaikan dengan mekanisme yang sudah ada → *safe rerun* → bukti tertulis.

Business problem: unit klaim dan keuangan memakai laporan klaim harian dari warehouse. Bila feed klaim rusak, volume
klaim aneh, atau proses publish gagal di tengah jalan, laporan bisa salah tanpa ada yang sadar. Workshop ini melatih
cara tim data mendeteksi, menahan, mendiagnosis, dan memulihkan masalah itu **tanpa** menggandakan atau kehilangan data.

Semua yang dipakai sudah ada di proyek: injeksi skenario di [`msig_de/simulator.py`](../../msig_de/simulator.py),
failure injection di [`msig_de/pipeline.py`](../../msig_de/pipeline.py), skenario terotomasi A–G + V3 di
[`11_End_To_End_Workshop`](../../11_End_To_End_Workshop/README.md), aplikasi Streamlit, Grafana, dan Airflow.

## 2. Tujuan Pembelajaran

Setelah M7, kelompok mampu:

1. Membuat prediksi tertulis tentang perilaku pipeline lalu membandingkannya dengan hasil aktual.
2. Menelusuri satu insiden lewat lima sudut pandang: quality gate, anomali batch, task orkestrasi, metrics/alert, dan diagnosis AI.
3. Memutuskan rekomendasi AI mana yang **diterima** dan mana yang **ditolak**, beserta alasannya.
4. Memulihkan pipeline dengan mekanisme yang ada (perbaikan di sumber, rerun) dan membuktikan rerun aman: status, gate, tanpa duplikat, rekonsiliasi, watermark, publikasi.
5. Menambahkan satu modifikasi milik kelompok dan mendokumentasikan bukti untuk presentasi M8.

## 3. Konsep Dasar

| Istilah | Penjelasan singkat | Di proyek ini |
|---|---|---|
| **Injection** (skenario) | gangguan yang disengaja untuk latihan | data: `dq_failure`, `volume_spike`, `missing_batch`, `duplicate_surge`, `late_batch`; pipeline: `transient:TASK`, `fatal:TASK` |
| **Quality Gate** | keputusan PASS / PASS_WITH_WARNINGS / FAIL setelah semua rule DQ dievaluasi | rule ERROR naik jadi CRITICAL bila failure rate > 5% dan ≥ 5 baris gagal; CRITICAL → FAIL → run BLOCKED |
| **Quarantine** | baris tidak valid disisihkan ke `staging.quarantine`, tidak dipublikasi | dilihat agregatnya di Streamlit halaman 6 |
| **Anomaly (batch)** | hari yang polanya tidak biasa dibanding baseline | `monitoring.batch_metrics` → `monitoring.anomaly_results`; berjalan **sebelum** gate dan **tidak memblokir** publikasi |
| **Transient vs fatal error** | transient = gangguan sementara, di-retry otomatis; fatal = gagal permanen | task di NO_RETRY (`quality_gate`, `warehouse_publish`, `reconciliation`, `commit_watermark`, `schema_validation`) tidak di-retry |
| **Watermark (guarded)** | penanda sampai mana data sudah diproses | hanya di-commit setelah publish + reconciliation sukses |
| **Safe rerun** | menjalankan ulang tanpa duplikat dan tanpa kehilangan data | rerun kedua mengekstrak 0 baris; `fact_claim` = jumlah `claim_number` unik |
| **Human-in-the-Loop** | keputusan akhir tetap di tangan manusia | antrean `governance.human_review`; diagnosis LLM hanya saran |

> **Catatan:** Skor Isolation Forest = `-decision_function`. Makin tinggi makin aneh; nilai **negatif berarti normal**.
> Anomali **bukan** fraud dan **bukan** alasan menolak data — anomali adalah alasan untuk menginvestigasi.

## 4. Posisi dalam End-to-End Pipeline

```mermaid
flowchart LR
    SIM["simulator: injeksi data"] --> SRC[source]
    SRC --> EXT[extract dan transform]
    EXT --> DET["batch_metrics dan anomaly_inference"]
    DET --> GATE{quality_gate}
    GATE -- PASS --> PUB["enrich, publish, reconciliation"]
    PUB --> WM[commit_watermark]
    GATE -- FAIL --> FP["quarantine, incident, llm_diagnosis, human_review"]
    PUB -. fatal error .-> FP
    FP --> FIX["perbaikan di sumber lalu safe rerun"]
    FIX --> EXT
    style FP fill:#ffe0e0
    style FIX fill:#e0f0ff
    style GATE fill:#fff3c4
```

M7 menyentuh seluruh jalur. Yang disorot: jalur kegagalan (merah) dan pemulihan (biru).

## 5. Prerequisite

- [ ] Database sudah melalui M1 (schema, load v1 medium, full load) dan model aktif dari M3/M5.
- [ ] Virtual environment aktif dan terminal berada di **root proyek** (bukan di folder `latihan/` atau `kunci/`).
- [ ] `LLM_MODE` di `.env` (default `OFFLINE_MOCK`; REAL_API hanya dengan key latihan dari trainer).
- [ ] Untuk skenario G/V3 saja: dataset v2/v3 dan DB benchmark sudah dibuat (lihat Tahap 14).
- [ ] [Jalur Lengkap] Prometheus/Grafana menyala (`bash 13_Infrastructure/native/observability.sh status`) dan, bila dipakai, Airflow (`bash 09_Airflow_Orchestration/airflow.sh status`).

```bash
python 17_Praktikum/00_Persiapan/cek_lingkungan.py
python 17_Praktikum/cek.py M1
```

> **Catatan:** Kelompok 3–5 orang cukup memakai **satu laptop** yang menjalankan command. Anggota lain membuka
> Streamlit/Grafana, mencatat bukti, dan menulis lembar kerja.

## 6. Daftar File yang Digunakan

| File | Fungsi | Tindakan peserta |
|---|---|---|
| [`latihan/m7_lembar_kerja_kelompok.md`](latihan/m7_lembar_kerja_kelompok.md) | lembar kerja kelompok (diperiksa `cek.py M7`) | EDIT |
| [`04_Data_Engineering_Fundamentals/step05_incremental_load.py`](../../04_Data_Engineering_Fundamentals/step05_incremental_load.py) | simulasi hari bisnis + injeksi + run INCREMENTAL + uji idempotency | RUN |
| [`msig_de/simulator.py`](../../msig_de/simulator.py) | lima injeksi data skenario | READ, DO NOT EDIT |
| [`msig_de/pipeline.py`](../../msig_de/pipeline.py) | 19 task utama, jalur kegagalan, `maybe_inject` | READ, DO NOT EDIT |
| [`00_Project_Configuration/config.yaml`](../../00_Project_Configuration/config.yaml) | kebijakan gate, threshold anomali | REFERENCE |
| [`M5_AI_Pipeline_Workflow/perbaiki_upstream.sql`](../M5_AI_Pipeline_Workflow/perbaiki_upstream.sql) | perbaikan feed klaim di sumber (skenario B) | READ, RUN |
| [`11_End_To_End_Workshop/step20_run_end_to_end.py`](../../11_End_To_End_Workshop/step20_run_end_to_end.py) | skenario terotomasi A–G + V3, menulis evidence JSON | RUN |
| `15_Execution_Evidence/11_scenarios/scenario_<X>.json` | evidence skenario (dibuat oleh step20; dibaca `cek.py M7`) | OBSERVE, VALIDATE |
| [`12_Application/app.py`](../../12_Application/app.py) | Streamlit halaman 4, 6, 7, 9, 12 | OBSERVE |
| [`13_Infrastructure/grafana/dashboards/`](../../13_Infrastructure/grafana/dashboards/) | 5 dashboard Grafana | OBSERVE |
| [`13_Infrastructure/prometheus/alert_rules.yml`](../../13_Infrastructure/prometheus/alert_rules.yml) | definisi alert | REFERENCE |
| [`09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py`](../../09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py) | DAG utama (Graph view) | OBSERVE |
| [`08_AI_Integration/step17_analyze_incident.py`](../../08_AI_Integration/step17_analyze_incident.py) | diagnosis LLM ulang untuk run gagal/blocked (opsional) | RUN (opsional) |
| [`cek.py`](../cek.py) | pemeriksa otomatis | VALIDATE, DO NOT EDIT |
| [`18_M7_Presentation/`](../../18_M7_Presentation/) | materi trainer M7 (deck, matriks skenario, acceptance checklist) | REFERENCE |

## 7. Urutan Latihan

Pilih **satu skenario utama** per kelompok. Rekomendasi: kelompok 1–2 ambil **B**, kelompok 3–4 ambil **D**,
kelompok 5 ambil **C**. Kelompok yang cepat lanjut ke **G** di Tahap 14.

| Skenario | Masalah bisnis | Command Tahap 4 (injeksi) | Perilaku yang diharapkan |
|---|---|---|---|
| **B** feed rusak | nominal klaim negatif & status di luar domain | `--simulate 1 --inject-source dq_failure` | gate FAIL → run BLOCKED, tidak ada publikasi, watermark diam |
| **C1** lonjakan volume | klaim harian ±4× normal | `--simulate 1 --inject-source volume_spike` | run SUCCESS, batch ditandai detektor, review PENDING |
| **C2** batch hilang | tidak ada klaim baru hari itu | `--simulate 1 --inject-source missing_batch` | run SUCCESS, `claim_count` 0, ditandai detektor |
| **C3** kiriman ganda | ±20% klaim dikirim ulang | `--simulate 1 --inject-source duplicate_surge` | run SUCCESS, duplikat dibuang (deduplicated > 0) |
| **D1** publish gagal | izin tabel warehouse hilang | `--simulate 1 --inject fatal:warehouse_publish` | run FAILED, tidak ada publikasi parsial, incident + diagnosis |
| **D2** jaringan putus sesaat | koneksi reset sekali | `--simulate 1 --inject transient:incremental_extract` | attempt 1 RETRY, attempt 2 SUCCESS, run SUCCESS |

`late_batch` (klaim terlambat 8–30 hari) boleh dipakai sebagai variasi C.

| Exercise ID | Tahap | Aktivitas | Estimasi |
|---|---|---|---|
| M7.1 | Business scenario & prediksi | tulis | 5 mnt |
| M7.2 | Environment check | RUN (read-only) | 5 mnt |
| M7.3 | Healthy baseline | RUN (write) | 5 mnt |
| M7.4 | Failure scenario | RUN (write) | 5 mnt |
| M7.5 | Investigasi data quality | OBSERVE | 10 mnt |
| M7.6 | Investigasi anomali | OBSERVE | 10 mnt |
| M7.7 | Investigasi orkestrasi | OBSERVE | 5 mnt |
| M7.8 | Observability | OBSERVE | 10 mnt |
| M7.9 | Diagnosis insiden oleh AI | OBSERVE | 10 mnt |
| M7.10 | Human review | keputusan (write opsional) | 10 mnt |
| M7.11 | Remediation | RUN (write) | 5 mnt |
| M7.12 | Safe rerun | RUN (write) + VALIDATE | 10 mnt |
| M7.13 | Prototipe kelompok | EDIT/RUN | 15 mnt |
| M7.14 | Dokumentasi bukti | RUN (write) + VALIDATE | 10 mnt |

> **Catatan:** Karena 14 tahap dikerjakan sebagai satu alur, setiap tahap memakai format ringkas: **Tujuan ·
> Informasi Pengerjaan · Command · Expected behavior · Bukti yang dikumpulkan · Pertanyaan diskusi · Kriteria selesai.**
> Angka di LAB ini hanya contoh; database setiap kelompok berbeda. Catat angka **Anda sendiri** di lembar kerja.

---

### M7.1 — Business scenario & prediksi

**Tujuan.** Menyepakati masalah bisnis dan menulis prediksi **sebelum** menjalankan apa pun.

| Informasi | |
|---|---|
| File yang diedit | `latihan/m7_lembar_kerja_kelompok.md` bagian 1–2 |
| Database impact | None |

**Langkah.** Pilih skenario dari tabel di atas. Isi bagian 1 (dampak bisnis) dan bagian 2 (prediksi: status run,
keputusan gate, watermark, data warehouse, alert, apa yang dilakukan AI). Prediksi tidak boleh diubah setelah run.

**Bukti.** Bagian 1–2 lembar kerja terisi.

**Pertanyaan diskusi.** Siapa pengguna laporan yang terdampak? Apa yang lebih buruk: laporan terlambat satu hari,
atau laporan tepat waktu tetapi salah?

**Kriteria selesai.** Skenario dipilih, prediksi tertulis untuk semua baris tabel bagian 2.

---

### M7.2 — Environment check

**Tujuan.** Memastikan laptop kelompok siap dan mencatat kondisi awal.

| Informasi | |
|---|---|
| Working directory | root proyek |
| Database impact | Read-only |
| Required service | PostgreSQL; Streamlit (dinyalakan di tahap ini) |

```bash
python 17_Praktikum/00_Persiapan/cek_lingkungan.py
python 17_Praktikum/cek.py M1
```

Nyalakan Streamlit di terminal **kedua** (biarkan berjalan selama workshop):

```bash
streamlit run 12_Application/app.py --server.port 8501 --server.address 127.0.0.1
```

Buka http://127.0.0.1:8501 → halaman **4. Pipeline & Rekonsiliasi**. Catat run terakhir dan tabel *Committed watermarks*.

[Opsional, bila `psql` tersedia] kondisi awal secara read-only:

```bash
psql -d msig_ai_de -c "SELECT business_date FROM source.simulation_clock"
psql -d msig_ai_de -c "SELECT table_name, last_updated_at, committed_run_id FROM monitoring.watermarks ORDER BY 1"
```

> **Catatan:** Nama database mengikuti `LOCAL_DB_NAME` di `.env` (baris `Target database:` di output `cek.py`).
> `business_date` adalah "tanggal hari ini" di dunia simulasi; setiap `--simulate 1` memajukannya satu hari.

**Expected behavior.** `cek_lingkungan.py` tidak melaporkan kegagalan wajib; `cek.py M1` lulus untuk bagian yang sudah
dikerjakan di M1; Streamlit menampilkan riwayat run.

**Bukti.** Watermark `claims` sebelum workshop, run terakhir (run_id, status).

**Pertanyaan diskusi.** Mengapa penting mencatat kondisi awal sebelum menyuntikkan gangguan?

**Kriteria selesai.** Lingkungan siap, kondisi awal tercatat di lembar kerja bagian 3.

---

### M7.3 — Healthy baseline

**Tujuan.** Melihat seperti apa run yang **sehat**, sebagai pembanding.

| Informasi | |
|---|---|
| File yang dijalankan | `04_Data_Engineering_Fundamentals/step05_incremental_load.py` |
| Database impact | Write (source + staging + warehouse + monitoring) |

> **Perhatian:** Command ini menambah satu hari bisnis sintetis di `source`, lalu menjalankan pipeline INCREMENTAL
> yang menulis ke staging, warehouse, dan monitoring. Jangan dijalankan bersamaan dengan DAG Airflow pada database yang sama.

```bash
python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1
```

**Expected behavior.** Output JSON menampilkan `run.status` = `SUCCESS`, daftar 19 task dari `initialize` sampai
`finalize`, `after.fact_claim_rows` lebih besar dari `before.fact_claim_rows`, dan rekonsiliasi semua tabel `PASS`.
Evidence tersimpan di `15_Execution_Evidence/04_fundamentals/incremental_<run_id>.json`.

**Bukti.** run_id baseline, status, gate decision (Streamlit halaman 4), jumlah klaim terpublikasi.

**Pertanyaan diskusi.** Task mana yang terakhir menggeser watermark? Mengapa bukan `warehouse_publish`?

**Kriteria selesai.** Satu run SUCCESS tercatat sebagai baseline.

---

### M7.4 — Failure scenario

**Tujuan.** Menyuntikkan gangguan skenario kelompok dan mengamati reaksi pipeline.

| Informasi | |
|---|---|
| File yang dibuka | `msig_de/simulator.py` (cari `inject ==`), `msig_de/pipeline.py` (fungsi `maybe_inject`) |
| Database impact | Write |

> **Perhatian:** Command berikut menulis data sintetis rusak/aneh ke `source` dan menjalankan pipeline. Itulah
> tujuan latihan, tetapi hasilnya menetap di database kelompok sampai diperbaiki (Tahap 11–12) atau database di-reset trainer.

Jalankan **satu** sesuai skenario (lihat tabel di bagian 7):

```bash
python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject-source dq_failure
```

```bash
python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject fatal:warehouse_publish
```

```bash
python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject-source volume_spike
```

Untuk C2/C3/D2 ganti nilai injeksinya (`missing_batch`, `duplicate_surge`, `transient:incremental_extract`).

**Expected behavior.**

| Skenario | `run.status` | Ciri di daftar `run.tasks` |
|---|---|---|
| B | `BLOCKED` | berhenti di `quality_gate`, lalu `quarantine_batch`, `create_incident`, `llm_diagnosis`, `human_review`, `notify` |
| D1 | `FAILED` | `warehouse_publish` gagal, lalu jalur kegagalan; `after` = `before` |
| C1/C2, D2 | `SUCCESS` | 19 task utama lengkap |
| C3 | `SUCCESS` | 19 task lengkap; rule `CLM_DUPLICATE_CLAIM_NUMBER` (WARNING, aksi DEDUP) gagal; gate tidak FAIL (biasanya `PASS_WITH_WARNINGS`) |

Untuk B dan D, diagnosis LLM bisa memakan waktu 1–2 menit bila `LLM_MODE=REAL_API`; dengan OFFLINE_MOCK hanya beberapa detik.

**Bukti.** run_id gagal/terdampak, status, `before` vs `after` dari output, tanggal bisnis (`simulated[0].business_date`).

**Pertanyaan diskusi.** Bandingkan dengan prediksi M7.1. Mana yang meleset, dan mengapa?

**Kriteria selesai.** run_id insiden tercatat di lembar kerja bagian 4.

---

### M7.5 — Investigasi data quality

**Tujuan.** Menjelaskan **mengapa** gate mengambil keputusannya: rule gagal, severity, baris gagal, quarantine, keputusan gate.

| Informasi | |
|---|---|
| File yang dibuka | `13_Infrastructure/runtime/runs/<run_id>/gate.json`; Streamlit halaman **6. Profiling & Data Quality** |
| Database impact | Read-only |

**Langkah.**

1. Streamlit halaman 6 → pilih run insiden. Lihat metric *Failed* dan *CRITICAL failed*, lalu tabel rule
   (`rule_id`, `severity`, `evaluated_rows`, `failed_rows`, `failure_rate`, `passed`) dan *Gate decision*.
2. Buka `gate.json` di folder run: `decision`, `critical_rules`, `error_rules_quarantined`, `warning_rules`,
   `quarantined_records`, `policy`.
3. Bagian *Quarantine* di halaman 6 menampilkan agregat per tabel dan `review_status` (payload PII sengaja tidak ditampilkan).

[Opsional, `psql`]:

```bash
psql -d msig_ai_de -c "SELECT rule_id, severity, failed_rows, evaluated_rows, failure_rate FROM monitoring.dq_results WHERE run_id = 'RUN_ID_ANDA' AND NOT passed ORDER BY severity"
```

**Expected behavior.** B: `decision` = `FAIL`; `critical_rules` memuat `CLM_AMOUNT_POSITIVE` dan `CLM_STATUS_VALID`
(dan ekspektasi GX yang setara). Severity dasar kedua rule itu ERROR, lalu naik jadi CRITICAL karena failure rate
melewati `max_error_rate_before_critical`. Skenario lain: `PASS` atau `PASS_WITH_WARNINGS`, rule ERROR kecil hanya
mengkarantina baris.

**Bukti.** Keputusan gate, daftar rule gagal + severity + failed_rows, jumlah quarantined.

**Pertanyaan diskusi.** Mengapa satu baris tanpa polis cukup dikarantina, tetapi 30% nominal negatif memblokir seluruh batch?

**Kriteria selesai.** Kelompok bisa menjelaskan keputusan gate dengan menunjuk rule dan angka.

---

### M7.6 — Investigasi anomali

**Tujuan.** Membaca metrics batch, skor, threshold, flag, dan antrean investigasi untuk hari insiden.

| Informasi | |
|---|---|
| File yang dibuka | Streamlit halaman **7. Anomali & Baseline**; [`msig_de/anomaly.py`](../../msig_de/anomaly.py), [`msig_de/anomaly_model.py`](../../msig_de/anomaly_model.py) |
| Database impact | Read-only (tombol *Simpan review* menulis — lihat M7.10) |

[Opsional, `psql`]:

```bash
psql -d msig_ai_de -c "SELECT batch_date, claim_count, duplicate_rate, invalid_rate, late_arrival_rate FROM monitoring.batch_metrics ORDER BY batch_date DESC LIMIT 5"
psql -d msig_ai_de -c "SELECT batch_date, detector, round(anomaly_score::numeric,3) AS score, round(threshold::numeric,3) AS threshold, is_anomaly, review_status FROM monitoring.anomaly_results ORDER BY batch_date DESC, detector LIMIT 10"
```

**Expected behavior.** Ada dua detektor per hari: `robust_seasonal` (median 4 hari-sama sebelumnya + robust z > 3.5)
dan `isolation_forest` (flag bila score > threshold kuantil 0.95). C1/C2 biasanya ditandai minimal satu detektor dengan
`review_status` = `PENDING_REVIEW`. Kedua detektor tidak selalu sepakat; misalnya pada uji coba trainer, lonjakan volume
ditandai `robust_seasonal` tetapi Isolation Forest memberi skor negatif (normal). Pada skenario B/D, deteksi tetap
berjalan karena posisinya sebelum gate.

**Bukti.** `claim_count` hari insiden vs baseline, skor + threshold + flag kedua detektor, status review.

**Pertanyaan diskusi.** Batch ditandai anomali tetapi run SUCCESS. Apakah itu bug? Apa yang harus dilakukan analis klaim?

**Kriteria selesai.** Kelompok bisa menyebut detektor mana yang menandai, berapa skornya, dan apa artinya.

---

### M7.7 — Investigasi orkestrasi

**Tujuan.** Menelusuri task mana yang berjalan, gagal, di-retry, atau dilewati.

| Informasi | |
|---|---|
| File yang dibuka | Streamlit halaman **4** → *Task timeline*; [`dag_04_main_ai_pipeline.py`](../../09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py) (docstring) |
| Database impact | Read-only |

**Langkah.** Pilih run insiden di halaman 4. Perhatikan `task_id`, `attempt`, `status`, `error`. Bandingkan dengan
urutan 19 task di docstring `msig_de/pipeline.py`.

**Expected behavior.** D2: `incremental_extract` muncul dua kali (attempt 1 `RETRY`, attempt 2 `SUCCESS`). D1:
`warehouse_publish` `FAILED` satu kali saja karena termasuk NO_RETRY; pesan error memuat teks *prompt injection*
yang sengaja ditanam. B: `quality_gate` berstatus SUCCESS (task-nya selesai), tetapi percabangan mengarah ke
`quarantine_batch`.

[Jalur Lengkap, opsional — demo trainer] Airflow http://127.0.0.1:8080 → `msig_04_main_ai_pipeline` → *Graph*.
Jalur blocked dan jalur kegagalan (`trigger_rule=one_failed`) terlihat sebagai cabang terpisah.

> **Perhatian:** *Trigger DAG w/ config* `{"inject": "fatal:warehouse_publish"}` menjalankan pipeline sungguhan dan
> menulis ke database. Lakukan hanya bila trainer mengizinkan, dan jangan bersamaan dengan command CLI di database yang sama.

**Bukti.** Daftar task yang gagal/di-retry + attempt + potongan error (tanpa data sensitif).

**Pertanyaan diskusi.** Mengapa `warehouse_publish` dan `commit_watermark` tidak boleh di-retry otomatis?

**Kriteria selesai.** Kelompok bisa menunjuk task tempat insiden terjadi dan menjelaskan retry/no-retry.

---

### M7.8 — Observability

**Tujuan.** Melihat insiden dari sisi metrics, dashboard, dan alert.

| Informasi | |
|---|---|
| Required service | [Jalur Lengkap] exporter :9108, Prometheus :9090, Grafana :3000 |
| Database impact | Read-only |

**Langkah.** Buka Grafana http://127.0.0.1:3000 dan dashboard yang relevan:

| Dashboard (uid) | Panel yang dilihat |
|---|---|
| 1. Pipeline Overview (`msig-pipeline-overview`) | *Last run success*, *Runs by final status*, *Recent pipeline runs* |
| 2. Data Quality (`msig-data-quality`) | *Gate FAIL*, *Quarantined (latest run)*, *Failed rows in latest run by table / severity* |
| 3. Anomaly Detection (`msig-anomalies`) | *Robust seasonal flag*, *IForest score (latest)*, *Flagged batches (investigation queue)* |
| 4. Freshness & Reliability (`msig-freshness-reliability`) | *Task retries*, *Task failures*, *Watermark lag vs source*, *Reconciliation history* |
| 5. AI & Incident Monitoring (`msig-ai-incidents`) | *Open/in-review incidents*, *Human reviews pending*, *Incidents (sanitized)* |

Prometheus http://127.0.0.1:9090/alerts: B → `QualityGateFailed`; D1 → `PipelineRunFailed`; C1 → `AbnormalBatchVolume`;
C2 → `MissingClaimBatch`; C3 → `HighDuplicateRate` bila duplicate rate > 10%.

**Expected behavior.** Panel *stat* membaca Prometheus (kondisi **terbaru**, scrape tiap 15 detik); grafik riwayat dan
tabel membaca SQL langsung (datasource MonitoringDB). Alert mengikuti kondisi terbaru: setelah rerun sukses di Tahap 12,
alert gate/run kembali normal, sedangkan riwayatnya tetap terlihat di tabel SQL.

> **Catatan:** Jalur Inti (tanpa Grafana): pakai Streamlit halaman 4, 6, 7, 9 dan tabel `monitoring.alerts`. Exporter
> adalah service yang terus berjalan dan meng-query `monitoring.*` saat di-scrape; dashboard tidak perlu "dijalankan ulang".

**Bukti.** Screenshot satu panel + satu alert (atau tabel halaman Streamlit), dengan label waktu "live" atau "rekaman".

**Pertanyaan diskusi.** Mengapa alert bisa sudah hilang ketika Anda membuka Prometheus, padahal insidennya nyata?

**Kriteria selesai.** Minimal satu bukti observability terkait insiden tercatat.

---

### M7.9 — Diagnosis insiden oleh AI

**Tujuan.** Membaca diagnosis LLM terstruktur dan memisahkan fakta dari hipotesis.

| Informasi | |
|---|---|
| File yang dibuka | Streamlit halaman **9. Incident & Human Review**; `13_Infrastructure/runtime/runs/<run_id>/llm_diagnosis.json` |
| Database impact | Read-only (opsional step17: Write) |

**Langkah.** Di halaman 9 baca *Summary*, *Severity*, *Observed evidence (fakta)*, *Possible root causes (hipotesis)*,
*Recommended investigation*, *Suggested remediation*, *Uncertainty*. Catat `mode` (OFFLINE_MOCK / REAL_API) dan
peringatan *Prompt-injection terdeteksi & dinetralkan* (D1). Skenario C tidak membuat incident LLM; pakai diagnosis
dari run B/D milik kelompok lain atau dari skenario terotomasi di Tahap 14.

[Opsional, butuh key latihan dari trainer] diagnosis ulang dengan LLM sungguhan:

> **Perhatian:** step17 memanggil LLM (biaya kredit bila REAL_API) dan menulis ke `governance.llm_interactions` serta
> antrean human review.

```bash
python 08_AI_Integration/step17_analyze_incident.py --run-id RUN_ID_ANDA --mode REAL_API
```

**Expected behavior.** Output berupa JSON valid sesuai skema, `human_review_required: true`. OFFLINE_MOCK memakai aturan
keyword dan diberi label `[OFFLINE_MOCK]`. Input ke LLM sudah disanitasi; LLM tidak punya akses ke database.

**Bukti.** Mode, 2 fakta, 2 hipotesis, dan minimal satu hal yang menurut kelompok **keliru atau tidak didukung bukti**.

**Pertanyaan diskusi.** Mengapa output "terdengar meyakinkan" belum tentu benar? Bagaimana cara memeriksanya?

**Kriteria selesai.** Fakta dan hipotesis dipisahkan di lembar kerja bagian 9.

---

### M7.10 — Human review

**Tujuan.** Mengambil keputusan sebagai reviewer: rekomendasi mana diterima, mana ditolak, dan alasannya.

| Informasi | |
|---|---|
| File yang dibuka | Streamlit halaman 9 → *Antrian human review*; halaman 7 → *Review* (skenario C) |
| Database impact | None bila hanya dicatat di lembar kerja; Write bila tombol simpan ditekan |

**Langkah.** Diskusikan setiap *Suggested remediation*. Isi tabel bagian 10 lembar kerja: rekomendasi, diterima/ditolak,
alasan. Untuk C, tentukan status anomali: `CONFIRMED_ANOMALY`, `FALSE_POSITIVE`, atau `EXPECTED_BUSINESS_EVENT`.

> **Perhatian:** Tombol *Simpan keputusan* (halaman 9) dan *Simpan review* (halaman 7) baru aktif setelah checkbox
> konfirmasi dicentang. Keduanya menulis ke `governance.human_review` / `monitoring.anomaly_results` dan
> `governance.audit_log`. Satu kelompok cukup menyimpan satu keputusan sebagai latihan.

**Expected behavior.** Antrean berisi item `INCIDENT`, `LLM_DIAGNOSIS`, dan (B) `QUARANTINE_BATCH` berstatus `PENDING`.

**Bukti.** Minimal satu rekomendasi diterima dan satu ditolak, masing-masing dengan alasan.

**Pertanyaan diskusi.** Rekomendasi seperti "longgarkan rule" atau "tandai run sebagai sukses" — siapa yang berwenang
memutuskan, dan bukti apa yang dibutuhkan?

**Kriteria selesai.** Tabel keputusan bagian 10 terisi dengan alasan.

---

### M7.11 — Remediation

**Tujuan.** Memperbaiki penyebab dengan mekanisme yang sudah ada, bukan dengan mengedit warehouse.

| Skenario | Mekanisme | Database impact |
|---|---|---|
| B | perbaiki feed di sumber: [`perbaiki_upstream.sql`](../M5_AI_Pipeline_Workflow/perbaiki_upstream.sql) | Write |
| D1 | penyebab adalah injeksi; "perbaikan" = run berikutnya **tanpa** `--inject` (setara izin dipulihkan) | None di tahap ini |
| C | tidak ada perbaikan data; keputusan review sudah menjadi tindakannya (M7.10) | None |

> **Perhatian:** Script ini meng-UPDATE `source.claims` (klaim negatif / status `RECEIVED` di atas watermark) dan
> memajukan `updated_at` agar terambil incremental berikutnya. Di dunia nyata dilakukan tim sumber setelah keputusan review.

```bash
python 17_Praktikum/jalankan_sql.py 17_Praktikum/M5_AI_Pipeline_Workflow/perbaiki_upstream.sql --tampil
```

**Expected behavior.** Output `klaim_diperbaiki` > 0 untuk B. Nilai 0 berarti batch rusak sudah diperbaiki sebelumnya
atau injeksi B belum dijalankan.

**Bukti.** Jumlah klaim yang diperbaiki; alasan perbaikan dilakukan di sumber.

**Pertanyaan diskusi.** Mengapa filter `updated_at > watermark` penting? Apa risikonya bila data historis ikut diubah?

**Kriteria selesai.** Perbaikan dijalankan (B) atau keputusan "tidak ada perbaikan data" tercatat (C/D).

---

### M7.12 — Safe rerun

**Tujuan.** Membuktikan pemulihan aman: status, gate, tanpa duplikat, rekonsiliasi, watermark, publikasi.

> **Perhatian:** Menjalankan pipeline INCREMENTAL **dua kali** (run pemulihan + run idempotency) dan menulis ke
> staging, warehouse, dan monitoring.

```bash
python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --rerun
```

**Expected behavior.**

| Pemeriksaan | Di mana | Hasil yang diharapkan |
|---|---|---|
| Status | `run.status` | `SUCCESS` |
| Gate | Streamlit halaman 4 / 6 | `PASS` atau `PASS_WITH_WARNINGS` |
| Duplikat | `rerun_extracted`, `idempotent` | `0` dan `true`; `fact_claim` = jumlah `claim_number` unik |
| Rekonsiliasi | `reconciliation` | semua tabel `PASS`, `difference` 0 |
| Watermark | `watermarks_after` di file evidence | B/D1: `claims` maju, `committed_run_id` = run pemulihan. C/D2: sudah maju di Tahap 4 |
| Publikasi | `before` vs `after` | B/D1: `fact_claim_rows` bertambah karena data yang tadinya ditahan kini terpublikasi. C/D2: tidak berubah karena data sudah terpublikasi di Tahap 4, dan itu juga bukti idempotency |

Cek duplikat langsung (opsional, `psql`, read-only):

```bash
psql -d msig_ai_de -c "SELECT count(*) AS fact_rows, count(DISTINCT claim_number) AS distinct_claims FROM warehouse.fact_claim"
```

**Bukti.** run_id pemulihan, enam pemeriksaan di atas dengan nilai aktual. File evidence:
`15_Execution_Evidence/04_fundamentals/incremental_<run_id>.json`.

**Pertanyaan diskusi.** Mengapa data yang ditahan saat BLOCKED/FAILED tidak hilang, padahal kita tidak menyimpannya di tempat lain?

**Kriteria selesai.** Keenam pemeriksaan tercatat dan sesuai harapan, atau penyimpangannya dijelaskan.

---

### M7.13 — Prototipe kelompok

**Tujuan.** Menambahkan minimal satu modifikasi milik kelompok dari M3–M6, lalu membuktikan efeknya.

| Modifikasi | Cara | Bukti | Database impact |
|---|---|---|---|
| Rule DQ baru | rule kelompok di `M3_Data_Quality_Anomaly/latihan/m3_rule_baru.py`, aktif lewat `MSIG_EXTRA_RULES` | baris rule di halaman 6 / `monitoring.dq_results` setelah run berikutnya | Write (saat run) |
| Alert baru | expr baru di `13_Infrastructure/prometheus/praktikum_rules.yml` (cara di LAB M4) | rule terlihat di Prometheus *Rules* | None (file konfigurasi) |
| DAG kelompok | DAG M5 + satu task tambahan | Graph view / `dags test` sukses | Write (saat dijalankan) |
| Role baru | role `msig_lab_<nama>` dengan uji allow/deny (pola M6) | output uji allow/deny | DDL |
| Prompt LLM (key dari trainer) | lihat catatan di bawah | `validation_status: VALID`, isi berbahasa Indonesia | Write |

> **Catatan:** `msig_de/` adalah kode inti. Modifikasi prompt hanya boleh dilakukan di **salinan kerja kelompok**
> dengan izin trainer, dan dikembalikan setelah demo. Pilihan lain tidak menyentuh kode inti.

> **Perhatian:** Setiap modifikasi yang diuji dengan menjalankan pipeline atau SQL DDL menulis ke database kelompok.

**Bukti.** Path file yang diubah + output/screenshot yang membuktikan modifikasi bekerja.

**Pertanyaan diskusi.** Apa risiko modifikasi Anda bila dibawa ke produksi? Siapa yang perlu menyetujuinya?

**Kriteria selesai.** Satu modifikasi terverifikasi dan tercatat di bagian 13.

---

### M7.14 — Dokumentasi bukti

**Tujuan.** Menjalankan skenario terotomasi sebagai bukti yang bisa diulang, lalu melengkapi lembar kerja.

> **Perhatian:** step20 menjalankan simulasi, injeksi, perbaikan upstream (B: UPDATE langsung ke `source.claims`), dan
> beberapa run pipeline. F menulis audit log; G membuat/mereset database terpisah `<LOCAL_DB_NAME>_v2`.

```bash
python 11_End_To_End_Workshop/step20_run_end_to_end.py --scenarios B
```

Ganti `B` dengan skenario kelompok (`C`, `D`, ...). Kelompok yang cepat: G (butuh dataset v2) dan V3 (butuh dataset v3 + DB bench).

> **Perhatian:** Dua command pertama di bawah membuat file data; command ketiga menjalankan G dan V3 (lihat peringatan di atas).

```bash
python 02_Synthetic_Data/step01_generate_synthetic_data.py --version v2 --size medium
python 02_Synthetic_Data/step01_generate_synthetic_data.py --version v3 --size small
python 11_End_To_End_Workshop/step20_run_end_to_end.py --scenarios G V3
```

**Expected behavior.** Layar menampilkan `Scenario B: 9/9 expectations met (…s)`; ekspektasi gagal ditandai `✗`.
Jumlah ekspektasi: A 4, B 9, C 8, D 10, E 2, F 3, G 2, V3 1. File
`15_Execution_Evidence/11_scenarios/scenario_<X>.json` berisi `checks` (`expectation`, `passed`, `actual`) dan
`scenario_summary.md` dibangun ulang dari semua JSON. Exit code 0 bila semua ekspektasi terpenuhi, 6 bila ada yang gagal.

Lalu validasi:

```bash
python 17_Praktikum/cek.py M7
```

> **Expected output:** (contoh — daftar skenario Anda bisa berbeda)

```text
✅ Minimal satu skenario dijalankan — scenario_B
✅ scenario_B: ekspektasi terpenuhi — 9/9
✅ Lembar kerja kelompok (m7_lembar_kerja_kelompok.md) — terisi
```

`cek.py M7` hanya memeriksa dua hal: setiap `scenario_*.json` memenuhi semua ekspektasinya, dan lembar kerja tidak lagi
berisi kata `TODO`. Kualitas isi lembar kerja dinilai trainer di M8.

**Bukti.** Bagian 3 lembar kerja: tabel ekspektasi dari JSON; bagian 14: daftar file bukti untuk M8.

**Pertanyaan diskusi.** Apa beda bukti dari alur manual (M7.3–M7.12) dan bukti dari step20? Mana yang lebih kuat untuk auditor?

**Kriteria selesai.** `cek.py M7` lulus semua.

---

### Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| `No such file or directory` / `ModuleNotFoundError: msig_de` | terminal berada di `latihan/` atau `kunci/` | `pwd` | `cd` ke root proyek |
| Prompt berubah jadi `quote>` | tanda kutip tidak tertutup saat menempel command | lihat baris terakhir | tekan Ctrl+C, tempel ulang |
| `python` bukan dari venv | venv belum aktif | `which python` (Windows: `where python`) | aktifkan `.venv` |
| B tidak BLOCKED | failure rate di bawah 5% atau kurang dari 5 baris gagal (acak) | halaman 6: `failure_rate` | jalankan ulang Tahap 4 B, atau pakai step20 B |
| `klaim_diperbaiki` = 0 | tidak ada klaim rusak di atas watermark | halaman 6 run terakhir | pastikan Tahap 4 B dijalankan dan belum diperbaiki |
| Rerun tetap BLOCKED | perbaikan belum dijalankan | halaman 4: gate decision | jalankan Tahap 11 lalu ulangi Tahap 12 |
| step20 exit 6 | ekspektasi gagal | baris `✗` di layar + `scenario_<X>.json` | baca `actual`; pastikan bootstrap & model aktif |
| B/D gagal "validated LLM diagnosis" | key/mode LLM bermasalah | `.env` `LLM_MODE` | set `LLM_MODE=OFFLINE_MOCK` |
| G gagal | dataset v2 belum ada / user DB tidak boleh `CREATE DATABASE` | output step G di JSON | generate v2, minta trainer cek hak DB |
| Streamlit "Antrian kosong" | belum ada run B/D | halaman 4 | kerjakan Tahap 4 |

## 8. Ringkasan Modul

Kelompok menjalankan satu insiden ujung ke ujung: baseline sehat, gangguan terkontrol, investigasi lima sudut pandang,
keputusan manusia atas saran AI, perbaikan di sumber, safe rerun, dan evidence terotomasi.

Yang **berubah** di database kelompok: beberapa hari bisnis sintetis baru di `source` (jam simulasi maju), run baru di
`monitoring.*`, baris karantina, incident, interaksi LLM, item human review, baris baru di `warehouse.fact_claim`,
watermark maju, dan (B) klaim yang diperbaiki di `source.claims`. File baru: evidence di `15_Execution_Evidence/`
dan folder run di `13_Infrastructure/runtime/runs/`.

Konsep inti: quality gate memblokir, anomali hanya memicu investigasi, watermark dijaga sampai publish + rekonsiliasi
sukses, AI memberi saran yang divalidasi manusia.

## 9. Completion Checklist

- [ ] Prediksi ditulis sebelum run (M7.1)
- [ ] Baseline sehat dan insiden tercatat dengan run_id (M7.3–M7.4)
- [ ] Investigasi DQ, anomali, orkestrasi, observability, AI terdokumentasi (M7.5–M7.9)
- [ ] Keputusan diterima/ditolak + alasan (M7.10)
- [ ] Remediation dan enam pemeriksaan safe rerun (M7.11–M7.12)
- [ ] Satu modifikasi kelompok terverifikasi (M7.13)
- [ ] `python 17_Praktikum/cek.py M7` lulus (M7.14)

## 10. Modul Berikutnya

[M8 — Presentation & Discussion](../M8_Presentasi/LAB.md): lembar kerja M7 menjadi bahan utama presentasi kelompok.
