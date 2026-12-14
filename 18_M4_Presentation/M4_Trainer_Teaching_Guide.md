# M4 — Pipeline Reliability · Panduan Mengajar Trainer

Modul: Day 1 · M4 · 14.45–17.00 (135 menit) · Applied AI Enterprise Training Program — AI for Data Engineering · MSIG Life × MAXY Academy
Deck: `M4_Pipeline_Reliability_MSIG.pptx` (38 slide, English) dan `M4_Pipeline_Reliability_MSIG_ID.pptx` (teks slide Bahasa Indonesia, layout dan nomor slide identik). Speaker notes identik dengan bagian 10 dokumen ini.

> **TRAINER ONLY.** Dokumen ini tidak ikut paket peserta karena memuat jawaban knowledge check (§9) dan kunci latihan (§4). Semua data, skenario, metrik, ambang, dan screenshot berasal dari proyek pelatihan SINTETIS. Jangan membuka `.env`, folder `kunci/`, atau `02_Synthetic_Data/trainer_only/` di proyektor. Grafana dibuka dalam mode viewer anonim.

## 1. Prinsip mengajar

**"You cannot reliably operate a pipeline that you cannot observe."**

Jangan membuka modul dengan Prometheus atau Grafana. Urutan wajib: dampak bisnis → definisi reliability → apa yang dimonitor → bagaimana metrik dihasilkan → bagaimana dikumpulkan dan disimpan (Prometheus) → bagaimana divisualisasikan (Grafana) → deteksi → alert → pencegahan → pemulihan → peningkatan. AI dibahas paling akhir sebagai peningkatan, bukan pengganti kontrol rekayasa.

Pembeda yang harus selalu jelas: konsep fundamental · contoh ilustratif (badge ILLUSTRATIVE) · implementasi yang ada · hasil eksekusi tervalidasi (EXECUTED) · konsep yang tidak diimplementasikan (CONCEPT ONLY).





## 2. Alur cerita lengkap

1. **Introduction** (slide 1–2): cover; pertanyaan sentral, empat tujuan belajar, posisi M4 dalam pipeline.
2. **A. Business Context** (slide 3): kualitas data ≠ reliability; rantai kegagalan claims mart; bukti skenario D.
3. **B. Reliability Fundamentals** (slide 4–8): definisi + lima jenis kegagalan; SLI/SLO/SLA; kosakata di kode; duration SLA vs timeout; freshness vs duration.
4. **C. Monitoring & Observability** (slide 9–10): monitoring vs observability, tiga sinyal; satu baris log JSON nyata.
5. **D. What to Monitor** (slide 11–12): metrik dari pertanyaan operasional (nama metrik nyata); rumus reconcile() + bukti 17.191 − 374 − 151 = 16.666.
6. **E. Time Series & Prometheus** (slide 13–19): pertanyaan pembuka + arsitektur IPO; timeline 15 + 15 + 30 s; persistent service ≠ pipeline per batch (Lifecycle E); tipe metrik + aturan label; Demo 2; Prometheus di proyek; Demo 3.
7. **F. Grafana & Dashboards** (slide 20–22): data source → query → panel → dashboard; lima dashboard; Demo 4.
8. **G. Alerting** (slide 23–25): metric vs alert; anatomi rule + sepuluh rule; siklus alert, notifikasi, alert fatigue.
9. **H. Incident Prevention & Recovery** (slide 26–31): leading signal + kontrol; backoff nilai nyata; NO_RETRY; retry vs rerun; watermark skenario D; jalur kegagalan + pemulihan.
10. **I. AI for Reliability** (slide 32): yang dieksekusi vs konsep; batas AI.
11. **K. Integrated Case** (slide 33–34): empat skenario teruji; satu knowledge check (enam pertanyaan).
12. **L. Guided Practice** (slide 35): praktik 26 menit (Demo 2–4 sudah di bagian teori).
13. **M. Monitoring Dashboard Concept** (slide 36): output resmi modul.
14. **N. Summary** (slide 37): ringkasan, penutup Hari 1, jembatan ke M5.
15. **References** (slide 38): referensi (opsional, 0 menit).

## 3. Alokasi waktu

| Bagian | Slide | Menit |
|---|---|---:|
| Introduction | 1–2 | 2,5 |
| A. Business Context | 3 | 3 |
| B. Reliability Fundamentals | 4–8 | 13 |
| C. Monitoring & Observability | 9–10 | 6 |
| D. What to Monitor | 11–12 | 8 |
| E. Time Series & Prometheus | 13–19 | 24 |
| F. Grafana & Dashboards | 20–22 | 9,5 |
| G. Alerting | 23–25 | 9,5 |
| H. Incident Prevention & Recovery | 26–31 | 16,5 |
| I. AI for Reliability | 32 | 3,5 |
| K. Integrated Case | 33–34 | 7 |
| L. Guided Practice | 35 | 26 |
| M. Monitoring Dashboard Concept | 36 | 3 |
| N. Summary | 37 | 3,5 |
| References | 38 | 0 |
| **Total** | | **135** |

Menit per slide ada di §10 dan di baris DURASI pada speaker notes. Jika terlambat: ringkas slide 5 (SLI/SLO/SLA) dan 16 (tipe metrik) menjadi satu kalimat; pada praktik jalankan hanya Jalur Inti (M4.2, M4.3, M4.6); Demo 2–4 bisa diganti screenshot di slide 18 dan 21.

## 4. Panduan demonstrasi dan praktik

Demo 2 (slide 17), Demo 3 (slide 19), dan Demo 4 (slide 22) dibawakan di bagian teori (3 menit masing-masing). Slide 35 memakai 26 menit praktik.

| Menit | Aktivitas | Siapa | Perintah / file (terverifikasi di LAB.md) | Yang ditunjukkan (EXPECTED OUTPUT) |
|---|---|---|---|---|
| 0–7 | Demo 1 + Latihan M4.2 · SQL monitoring | Trainer → peserta | `python 17_Praktikum/jalankan_sql.py 17_Praktikum/M4_Pipeline_Reliability/latihan/m4_q2_top_dq_rules.sql --tampil` (juga m4_q1_success_rate.sql, m4_q3_freshness.sql) | rule DQ teratas didominasi referential integrity (*_EXISTS); angka persis bergantung pada data lokal |
| 7–12 | Latihan M4.3 · alert rule | Peserta | lengkapi rule `StaleWarehouseData` di `latihan/m4_alert_rule.yml`; `python 17_Praktikum/cek.py M4` | **Kunci (trainer only):** `msig_watermark_age_seconds > 26*3600`, `for: 10m`, severity warning |
| 12–16 | Latihan M4.5 · muat rule (Jalur Lengkap) | Trainer / peserta | `bash 13_Infrastructure/native/observability.sh start` / `status`; `python 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py`; salin rule ke `13_Infrastructure/prometheus/praktikum_rules.yml`; `curl -X POST http://127.0.0.1:9090/-/reload` | 31 family di /metrics, target UP, rule praktikum muncul di /alerts |
| 16–23 | Demo 5 · gagal dan pulih (Latihan M4.6) | Semua | `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject fatal:warehouse_publish` lalu tanpa flag | run FAILED; fact_claim sebelum = sesudah; watermark tidak maju; PipelineRunFailed firing dalam ±30 detik (Jalur Lengkap); rerun SUCCESS, fact_claim bertambah sekali, alert hilang setelah scrape + evaluasi berikutnya |
| 23–26 | Latihan M4.4 dimulai + Demo 6 | Peserta + trainer | `latihan/m4_dashboard_konsep.md` | flag anomali di dashboard 3; konsep 5 panel diselesaikan setelah kelas |

Catatan: angka lama (ASM_CLAIM_EXISTS 357; fact_claim 16.743 → 16.774) tidak lagi ada di LAB.md dan dihapus. Bukti skenario D terbaru (2026-12-11): fact_claim 17.820 → 17.820 saat gagal, 17.862 setelah rerun. LAB.md dirancang 60–75 menit; sisa latihan dikerjakan setelah kelas.

Persiapan sebelum kelas: Lab M1–M3 selesai; `.venv/bin/python 13_Infrastructure/native/create_readonly_logins.py`; `bash 13_Infrastructure/native/observability.sh start`; buka Grafana 127.0.0.1:3000 (viewer) dan Prometheus 127.0.0.1:9090. Jangan menampilkan isi `.env` atau string koneksi data source.

**Timing yang perlu diucapkan dengan benar:** scrape 15 s + evaluasi rule 15 s → alert terlihat ≤ ±30 s setelah status berubah; panel Grafana (refresh 30 s) ≤ ±45 s. Nilai ini batas atas, bergantung fase scrape/evaluasi.

## 5. Fondasi yang perlu dikuasai trainer

### 5.1 Reliability
Availability (bisa dijalankan) ≠ reliability (hasil benar, tepat waktu, konsisten) ≠ resilience (menyerap gangguan) ≠ recoverability (kembali ke kondisi benar) ≠ fault tolerance (tetap berjalan walau ada bagian gagal).

### 5.2 SLI / SLO / SLA, MTTD / MTTR
SLI = ukuran kuantitatif; SLO = target untuk SLI; SLA = perjanjian formal dengan konsekuensi (Google SRE, bab 4). MTTD = rata-rata (waktu terdeteksi − waktu mulai gagal). MTTR = rata-rata waktu sampai pulih; definisi titik awal dan akhir harus disepakati. Di proyek: tidak dihitung; ambang "SLA" (300 detik, 26 jam) adalah konfigurasi pelatihan.

### 5.3 Prometheus
- Model pull: server mengambil /metrics dari target setiap scrape_interval (15 detik di proyek).
- Task berumur pendek tidak bisa di-scrape setelah selesai → proyek: task menulis ke PostgreSQL `monitoring.*`, exporter persisten `python -m msig_de.exporter` (127.0.0.1:9108) membaca state terbaru setiap scrape dengan role read-only `msig_monitoring_viewer`.
- Pushgateway: alternatif untuk batch job level layanan; tidak pernah melupakan series dan kehilangan metrik `up` — tidak dipakai.
- Tipe: counter (hanya naik/reset; pakai `rate()`/`increase()`), gauge (naik-turun), histogram/summary (distribusi; tidak dipakai di proyek).
- Kardinalitas: setiap kombinasi label = satu time series; tidak boleh ID nasabah/klaim/polis/run_id sebagai label. Diuji oleh `test_exporter_metrics_have_bounded_labels`.
- Catatan desain: counter proyek berasal dari count(*) tabel run; jika baris lama dihapus oleh retensi, nilai bisa turun dan PromQL membacanya sebagai reset.
- Recording rules (4) dan alerting rules (10). Hanya ExporterDatabaseDown memakai `for: 1m`. Alertmanager tidak di-deploy.

### 5.4 Grafana
Data source → query → panel → dashboard. Proyek: data source Prometheus dan MonitoringDB (PostgreSQL, login read-only); 5 dashboard sebagai kode (`build_dashboards.py` → JSON, provisioned), refresh 30 detik. Grafana Alerting tidak dikonfigurasi.

### 5.5 Pencegahan dan pemulihan
- Retry hanya untuk error transient (`_is_transient`: TransientError, TaskTimeout, OperationalError, koneksi invalid). Parameter: 3 percobaan, base 1 detik, maks 8 detik, exponential × jitter 0,5–1,5. Airflow: retries 1, retry_delay 5 detik, exponential, maks 30 detik.
- Idempotency: staging delete-then-insert per run_id; warehouse UPSERT dengan guard source_updated_at; publish dalam satu transaksi (role msig_publisher).
- Watermark: diusulkan saat extract (`watermark_pending`), dikomit hanya setelah publish dan rekonsiliasi berhasil.
- DAG: branch setelah gate; jalur kegagalan `trigger_rule=one_failed`; `mark_run_failed`/`mark_run_blocked` sengaja exit 1.

## 6. Glosarium

| Istilah | Penjelasan singkat |
|---|---|
| Reliability | Konsisten menghasilkan output yang diharapkan dalam batas operasional dan kualitas |
| SLI / SLO / SLA | Indikator / target internal / komitmen formal |
| MTTD / MTTR | Rata-rata waktu deteksi / pemulihan |
| Monitoring | Pengumpulan dan evaluasi kondisi yang sudah ditentukan |
| Observability | Kemampuan memahami kondisi internal dari telemetry, termasuk yang tidak terduga |
| Telemetry | Metrics, logs, traces |
| Exporter | Proses yang menyajikan metrik dalam format Prometheus di endpoint /metrics |
| Scrape | Prometheus mengambil /metrics dari target |
| Counter / Gauge | Metrik yang hanya naik / bisa naik-turun |
| Label / cardinality | Dimensi metrik / jumlah kombinasi label (time series) |
| PromQL | Bahasa query Prometheus |
| Recording rule | Query yang hasilnya disimpan sebagai metrik baru |
| Alerting rule | Kondisi PromQL yang menghasilkan alert |
| for / pending / firing | Durasi kondisi harus bertahan / menunggu / aktif |
| Alertmanager | Komponen grouping, routing, dedup, silence (tidak di-deploy) |
| Panel / dashboard | Visual satu query / kumpulan panel |
| Alert fatigue | Tim mengabaikan alert karena terlalu banyak/tidak bermakna |
| Leading / lagging indicator | Tanda risiko naik / bukti masalah sudah terjadi |
| Idempotency | Menjalankan ulang tidak menghasilkan efek samping ganda |
| Watermark | Penanda sampai mana data sudah diproses |
| RCA | Root cause analysis — gejala, kegagalan langsung, faktor kontribusi, akar masalah |
| Runbook | Panduan langkah investigasi per alert |

## 7. Miskonsepsi yang paling sering muncul

- "Script berjalan = pipeline reliable." → Reliability diukur terhadap kebutuhan bisnis.
- "Kalau rule DQ lolos, tidak perlu monitoring." → Data bisa tetap terlambat atau tidak terpublikasi.
- "Punya dashboard = observable." → Observability butuh bukti yang bisa diinvestigasi (log, run history, run_id).
- "Prometheus menyimpan data klaim." → Hanya angka operasional; data bisnis tetap di warehouse.
- "Prometheus bisa scrape script Python setelah selesai." → Tidak bisa (model pull).
- "Grafana menyimpan metrik." → Grafana membaca dari data source.
- "rate() bisa untuk gauge." → Hanya untuk counter.
- "Claim ID sebagai label agar bisa drill-down." → Ledakan kardinalitas + kebocoran data pribadi; detail ada di PostgreSQL.
- "Alert firing = notifikasi terkirim." → Di proyek tidak ada Alertmanager/kanal eksternal.
- "Retry menyelesaikan semua kegagalan." → Hanya kegagalan transient; tanpa idempotency bisa menggandakan data.
- "Restart job = recovery." → Recovery memulihkan integritas data dan kesiapan bisnis.
- "AI memprediksi kegagalan." → Proyek hanya mendeteksi anomali batch dan membantu diagnosis; tidak ada model prediksi kegagalan.

## 8. Hal yang harus disampaikan dengan jujur (status proyek)

- **Alertmanager tidak di-deploy.** Alert terlihat di UI Prometheus /alerts dan API; alert aplikasi ditulis ke `monitoring.alerts`; notifikasi hanya file lokal (`13_Infrastructure/runtime/notifications/<run_id>.json`, channel LOCAL_FILE). Tidak ada email/Teams/Slack/paging.
- Grafana Alerting tidak dikonfigurasi. Tidak ada tracing terdistribusi/OpenTelemetry, Pushgateway, histogram/summary, atau exporter host (CPU/memori/disk).
- Hanya ExporterDatabaseDown yang memakai `for`; rule lain firing pada evaluasi pertama.
- Nama "SLA" di config (durasi 300 detik, freshness 26 jam) adalah ambang pelatihan, bukan SLA MSIG. MTTD/MTTR tidak dihitung.
- Skenario durasi abnormal tidak dieksekusi (run pelatihan ±1 detik); rule PipelineDurationSLAViolated ada.
- Angka screenshot (mis. success ratio 69,4%, 14 insiden terbuka) berbeda sedikit dari `observability_verification.json` (0,698; 15) karena waktu capture berbeda. Rasio sukses rendah karena mencakup run uji kegagalan yang disengaja.
- Pada saat capture ada 1 run berstatus RUNNING dan 61 anomali menunggu review — gunakan sebagai bahan diskusi (run tertinggal, backlog review).
- Panel "Time since watermark commit" merah tanpa ambang — kelemahan desain dashboard, bukan masalah data.
- LLM diagnosis dieksekusi dengan REAL_API (OpenRouter qwen/qwen3.8-flash) di skenario B dan D; provider Anthropic IMPLEMENTED_NOT_EXECUTED. Output LLM adalah hipotesis; keputusan di human review.
- Database yang dieksekusi: PostgreSQL 16 lokal; Supabase BLOCKED_BY_CREDENTIALS.
- LAB.md 60–75 menit vs praktik 26 menit di kelas (slide 35) + Demo 2–4 di bagian teori.





## 9. Pertanyaan knowledge check dan jawaban (TRAINER ONLY)

### Knowledge check — slide 34 (enam pertanyaan di slide)
1. **Run 45 s, tetapi laporan berisi data dua hari lalu — duration SLA atau freshness?** Freshness. 45 s jauh di bawah `duration_sla_seconds` 300, jadi duration SLA diam. Yang menangkap: alert `FreshnessLag` (`msig_watermark_source_lag_seconds > 93600` = 26 h = `freshness_sla_hours`). Run cepat tidak berarti data segar.
2. **Run gagal pukul 10:00:00 — kapan PipelineRunFailed firing, dan mengapa?** Paling lambat sekitar 10:00:30: hingga 15 s sampai scrape berikutnya membaca status baru dari exporter + hingga 15 s sampai evaluasi rule berikutnya; rule tanpa `for`, jadi langsung firing. Panel Grafana bisa baru berubah sampai ±45 s (refresh 30 s). Bukti: alert_firing_history.json (PipelineRunFailed firing 07:38:18–07:43:03 UTC).
3. **Mengapa Prometheus tidak di-restart tiap run?** Prometheus adalah persistent service (EXECUTION_LIFECYCLES.md Lifecycle E): ia harus terus scrape, menyimpan riwayat, dan mengevaluasi rule tiap 15 s, juga di antara run. Pipeline adalah proses per batch (Lifecycle D). Restart per run memutus riwayat dan membuat alert tidak dievaluasi saat paling dibutuhkan.
4. **Retry atau rerun: mana yang membuat run_id baru, dan kapan aman?** Rerun membuat run_id baru (mis. `inc_20261211T072500_d59574` FAILED → `inc_20261211T072539_be011c` SUCCESS); aman karena publish atomik/idempotent dan watermark tidak dikomit saat gagal. Retry memakai run_id sama, attempt + 1, hanya untuk error transient (`inc_20261211T072458_e72dc5` attempt 1 RETRY → 2 SUCCESS); aman karena task pengubah state ada di NO_RETRY.
5. **Claims staged 17.191, quarantined 374, dups 151 — berapa published agar PASS?** 17.191 − 374 − 151 = 16.666 (evidence step04_full_load_stdout.json: published 16.666, selisih 0 → PASS). Syarat lain: PK distinct raw = staged, |selisih amount| < 0,01.
6. **Mengapa watermark tidak boleh maju setelah batch gagal?** Run berikutnya akan mulai setelah periode yang gagal, sehingga perubahan itu tidak pernah diproses lagi (data hilang). `commit_watermark` mensyaratkan publish dan reconciliation SUCCESS (diuji `test_watermark_commit_refused_without_reconciliation`).

### Bank pertanyaan tambahan (dari knowledge check versi sebelumnya; pakai bila waktu tersisa)

#### Istilah reliability
1. **Run 45 s tetapi claims mart menampilkan data dua hari lalu — duration SLA atau freshness?** Freshness. Durasi 45 s jauh di bawah `duration_sla_seconds` 300, jadi duration SLA diam. Yang menangkap adalah freshness: alert `FreshnessLag` (`msig_watermark_source_lag_seconds > 93600`, yaitu 26 h = `freshness_sla_hours`). Run cepat tidak berarti data segar (mis. sumber berhenti mengirim, atau watermark tidak maju).
2. **Attempt task mencapai 600 s — apa yang terjadi di `run_task()`? Apakah duration SLA 300 s menghentikan run?** `time_limit(600)` (SIGALRM) memunculkan `TaskTimeout`; `_is_transient` menganggapnya transient → RETRY bila masih attempt 1 atau 2 (tunggu 0,5–1,5 s lalu 1–3 s), attempt 3 → FAILED. Duration SLA 300 s tidak menghentikan apa pun: exporter hanya menyalakan flag `msig_pipeline_duration_sla_violation` → alert `PipelineDurationSLAViolated` (warning). SLA mengukur, timeout menghentikan.
3. **Mengapa "script jalan tanpa error" belum bukti pipeline reliable?** Tanpa error ≠ lengkap, tepat waktu, dan terpublikasi. Butuh bukti: status run, rekonsiliasi PASS, freshness, quality gate, dan jejak (log/run_id) yang bisa diinvestigasi.
4. **Istilah "menjalankan batch yang sama lagi tidak menambah duplikat" dan implementasinya?** Idempotency: staging delete-then-insert per run_id, warehouse UPSERT dengan guard `source_updated_at`, publish satu transaksi (role msig_publisher); diuji `test_incremental_rerun_is_idempotent`.

#### Arsitektur monitoring
1. **Mengapa Prometheus tidak di-start ulang tiap run pipeline?** Prometheus adalah persistent service (EXECUTION_LIFECYCLES.md Lifecycle E): ia harus terus scrape, menyimpan riwayat, dan mengevaluasi rule setiap 15 s, juga di antara run. Pipeline adalah proses per batch (Lifecycle D). Start/stop per run memutus riwayat dan membuat alert tidak dievaluasi saat paling dibutuhkan.
2. **Run berakhir FAILED pukul 10:00:00 — kapan PipelineRunFailed firing?** Paling lambat sekitar 10:00:30: hingga 15 s sampai scrape berikutnya membaca status baru dari exporter + hingga 15 s sampai evaluasi rule berikutnya; rule tanpa `for`, jadi langsung firing (tanpa pending). Panel Grafana bisa baru berubah sampai ±45 s (refresh 30 s). Bukti: alert_firing_history.json (PipelineRunFailed firing 07:38:18–07:43:03 UTC).
3. **Siapa yang menghasilkan nilai `msig_pipeline_last_run_success`?** Pipeline hanya menulis status run ke `monitoring.pipeline_runs`. Exporter (`PipelineCollector` di `msig_de/exporter.py`) menghitung nilai saat setiap scrape (SELECT run selesai terakhir sebagai `msig_monitoring_viewer`). Prometheus hanya mengambil dan menyimpan.
4. **Mengapa Prometheus tidak bisa scrape proses task langsung?** Model pull butuh endpoint HTTP yang hidup saat scrape; task batch berumur detik dan sudah selesai. Karena itu state ditulis ke PostgreSQL dan dibaca exporter persisten (Pushgateway tidak dipakai).
5. **Grafana dimatikan semalam — apakah pipeline atau alert Prometheus berhenti?** Tidak. Grafana hanya visualisasi. Pipeline, exporter, Prometheus, dan evaluasi rule tetap jalan; alert tetap terlihat di /alerts Prometheus. Yang hilang hanya tampilan dashboard.

#### Retry, recovery, reconciliation
1. **Retry vs rerun + bukti skenario D.** Retry = otomatis di dalam `run_task()`, run_id sama, attempt + 1, hanya untuk error transient: `inc_20261211T072458_e72dc5` attempt 1 RETRY → attempt 2 SUCCESS. Rerun = run baru setelah penyebab diperbaiki: `inc_20261211T072500_d59574` FAILED (permission denied pada warehouse_publish) → `inc_20261211T072539_be011c` SUCCESS, watermark 2026-07-30 19:54:16+07:00.
2. **Mengapa warehouse_publish dan commit_watermark hanya satu attempt?** Keduanya mengubah state yang dibaca orang/run berikutnya (fakta warehouse, posisi watermark). Kegagalan di sini harus didiagnosis dulu; retry otomatis berisiko menulis ulang atau memajukan watermark sebelum penyebab jelas. Masuk `NO_RETRY` (pipeline.py) dan `NO_RETRY_TASKS` → retries=0 (Airflow); keduanya dijaga sama oleh `test_no_retry_sets_in_sync`.
3. **3 attempts, base 1 s, cap 8 s — total tunggu terlama?** 4,5 s: setelah attempt 1 maks 1 s × 1,5 = 1,5 s; setelah attempt 2 maks 2 s × 1,5 = 3 s; setelah attempt 3 tidak menunggu (FAILED). Cap 8 s tidak pernah tercapai dengan 3 attempt.
4. **Claims staged 17.191, quarantined 374, dups 151 — berapa harus published untuk PASS?** 17.191 − 374 − 151 = 16.666. Bukti step04_full_load_stdout.json: published 16.666, selisih amount 0 → PASS. Syarat lain: jumlah PK distinct raw = staged dan |selisih amount| < 0,01.
5. **Satu metrik ekspor tanpa alert rule — masalah?** Contoh: `msig_pipeline_running_runs` atau `msig_task_retries_total`. Tidak otomatis masalah: metrik untuk konteks/diagnosis, alert hanya untuk kondisi yang butuh tindakan manusia. Diskusikan: `running_runs` > 0 terlalu lama bisa jadi kandidat rule "run macet" (lihat screenshot 'Runs in progress = 1').

#### Ringkasan konsep
1. **Data mentah vs metrik monitoring?** Data mentah = record bisnis (klaim, polis, nasabah) di sumber/warehouse; metrik = angka operasional tentang proses (jumlah baris, durasi, rate, status) tanpa data pribadi.
2. **Kenapa tetap monitoring walau rule DQ lolos?** Rule DQ menilai isi data; reliability menilai apakah proses mengantar data lengkap dan tepat waktu — pipeline bisa gagal, terlambat, atau berhenti walau data benar.
3. **Prometheus vs Grafana?** Prometheus mengumpulkan, menyimpan, meng-query metrik dan mengevaluasi rule; Grafana memvisualisasikan data dari berbagai data source.
4. **Kenapa retry bisa menggandakan data?** Jika task gagal setelah menulis sebagian lalu diulang tanpa unique key/UPSERT/transaksi, baris yang sudah tertulis disisipkan lagi.
5. **Kenapa watermark tidak boleh maju setelah batch gagal?** Run berikutnya akan mulai setelah periode yang gagal, sehingga perubahan itu tidak pernah diproses lagi (data hilang).

### Pertanyaan diskusi di slide/notes (jawaban dipindahkan dari speaker notes)
- **Slide 24 — 'Apa yang berubah bila rule diberi `for: 5m`?'** Kondisi harus bertahan 5 menit (state pending) sebelum firing: mengurangi alarm dari fluktuasi sesaat, tetapi menunda deteksi 5 menit.
- **Slide 25 — alert mana yang boleh membangunkan orang jam 02.00?** Yang mengancam tenggat atau integritas data (PipelineRunFailed, ReconciliationFailed, ExporterDatabaseDown); lainnya cukup jam kerja (HighDuplicateRate, AbnormalBatchVolume).
- **Slide 30 — ekstraksi sukses tetapi rekonsiliasi gagal: watermark boleh maju?** Tidak. `commit_watermark` mensyaratkan warehouse_publish DAN reconciliation SUCCESS; diuji `test_watermark_commit_refused_without_reconciliation`.
- **Slide 32 — kapan cukup threshold statistik tanpa ML?** Saat indikatornya sedikit, pola stabil, dan butuh interpretabilitas (bukti M3: robust seasonal > Isolation Forest).
- (Bonus) **Monitoring vs alerting?** Monitoring merekam dan menampilkan; alerting memberi tahu saat kondisi membutuhkan tindakan.
- (Bonus) **Apa yang divalidasi setelah recovery?** Jumlah baris (rekonsiliasi), total finansial, hasil quality check, freshness, lalu perbarui catatan insiden.

---

## 10. Penjelasan per slide (sama dengan speaker notes)

### Slide 1 — M4 — Pipeline Reliability
_Introduction · CORE · baseline #1 (dipertahankan) · 0,5 menit_

- **TUJUAN:** Membuka M4 sebagai modul penutup Hari 1.
- **KONSEP UTAMA & YANG DIJELASKAN:** M3 memastikan data bisa dipercaya. Tetapi kontrol kualitas itu harus berjalan setiap kali pipeline berjalan, tepat waktu, dan bisa pulih jika gagal. M4 menjawab: bagaimana pipeline beroperasi andal, mendeteksi masalah lebih awal, dan pulih dengan aman? Prinsip modul: 'You cannot reliably operate a pipeline that you cannot observe.'
- **KATA KUNCI YANG DITEKANKAN:** Semua data, skenario, metrik, dan screenshot berasal dari proyek pelatihan SINTETIS, bukan sistem produksi MSIG Life.
- **PERTANYAAN KE PESERTA:** 'Apa yang terakhir kali membuat Anda tidak percaya pada laporan pagi?'
- **TRANSISI:** Mari lihat pertanyaan sentral dan rencana 135 menit.
- **DURASI:** 0,5 menit

### Slide 2 — What you will learn in M4 — and why it matters
_Introduction · CORE · baseline #2 + baru · 2 menit_

- **TUJUAN:** Peserta paham arah modul dan output resmi. Peserta tahu empat hasil belajar M4 dan posisi M4 dalam pipeline end-to-end.
- **PEMBUKA:** 'Di M1 kita memindahkan data, di M3 kita menjaga kualitasnya. Hari ini: bagaimana kita TAHU bahwa semua itu benar-benar terjadi tepat waktu — tanpa menunggu user bisnis komplain?'
- **KONSEP UTAMA & YANG DIJELASKAN:** Silabus resmi tiga butir: monitoring, alerting, incident prevention. Konsep pendukung — observability, metrics, SLI/SLO/SLA, incident management, retry, recovery, AI-assisted monitoring — hanya dipakai untuk mendukung tiga butir itu. Lima kemampuan yang menjadi kerangka: Monitor (tahu apa yang terjadi), Detect (mengenali kegagalan dan perilaku tidak biasa), Alert (memberi tahu orang/sistem yang tepat), Prevent (mengurangi peluang dan dampak insiden), Recover (memulihkan operasi sambil menjaga konsistensi data). Output resmi: Monitoring Dashboard Concept. Bacakan empat tujuan. Tekankan empat pasangan konsep yang sering tertukar (SLA vs timeout, freshness vs durasi, retry vs rerun, metric vs alert) — masing-masing punya slide perbandingan sendiri.
- **PERTANYAAN KE PESERTA:** 'Dari lima kemampuan ini, mana yang paling lemah di tim Anda?' 'Siapa yang pernah tahu pipeline gagal justru dari user bisnis?'
- **TRANSISI:** Mulai dari konteks bisnis: kualitas data saja tidak cukup.
- **DURASI:** 2 menit

### Slide 3 — Reliable data must also arrive — complete and on time
_A. Business Context · CORE · baseline #3–4 · 3 menit_

- **TUJUAN:** Peserta melihat bahwa kualitas data dan reliability adalah dua pertanyaan berbeda. Membangun urgensi dari dampak bisnis, bukan dari tool.
- **KONSEP UTAMA & YANG DIJELASKAN:** M3 menjawab 'apakah datanya benar?'. M4 menjawab 'apakah prosesnya mengantar data benar secara konsisten dan tepat waktu?'. Tiga kasus: run SUCCESS tetapi data salah (itulah sebabnya ada quality gate); data valid tetapi terlambat (laporan pagi sudah dibuka); pipeline gagal padahal data sumber benar. Ceritakan skenario ilustratif: data mart analisis klaim harus terbarui setiap pagi. Database sumber sempat tidak tersedia, ekstraksi gagal, staging tidak lengkap, warehouse tidak terbarui, dashboard bisnis menampilkan data kemarin tanpa tanda peringatan. Dampak: laporan klaim terlambat, keputusan manajemen memakai angka lama, rekonsiliasi keuangan tidak lengkap, investigasi bertambah, tenggat operasional terlewat.
- **CONTOH ASURANSI / PROYEK:** Skenario D proyek: semua task sampai quality gate SUCCESS (gate PASS_WITH_WARNINGS), lalu warehouse_publish gagal. Diagnosis LLM membaca evidence 'permission denied for warehouse.fact_claim' — masalah akses/konfigurasi, bukan masalah data. Bukti proyek yang mirip: pada skenario D, publish gagal secara sengaja. fact_claim tetap 17.820 baris sebelum dan sesudah (tidak ada data setengah jadi), watermark tidak bergerak (2026-07-29 19:51:38+07:00), lalu rerun berhasil. Data tetap benar — tetapi tanpa monitoring dan alert, bisnis tidak tahu datanya terlambat.
- **KATA KUNCI YANG DITEKANKAN:** A failed pipeline is not always caused by poor data quality. Tujuh pertanyaan ini adalah kerangka modul: Monitor menjawab 1, 4; Detect 2, 3; Alert 5; Prevent 6; Recover 7.
- **PERTANYAAN KE PESERTA:** 'Pernahkah run berstatus hijau tetapi angkanya salah?' 'Dari tujuh pertanyaan, mana yang paling sulit dijawab tim Anda hari ini?'
- **MISKONSEPSI UMUM:** 'Kalau DQ lolos, pipeline pasti reliable.'
- **TRANSISI:** Apa arti 'reliable' sebenarnya?
- **DURASI:** 3 menit

### Slide 4 — Reliability: the expected data, on time, every run
_B. Reliability Fundamentals · CORE · baseline #5–6 · 3 menit_

- **TUJUAN:** Peserta bisa mendefinisikan reliability dan membedakan istilah terkait. Peserta mengklasifikasikan kegagalan sebelum memilih respons.
- **KONSEP UTAMA & YANG DIJELASKAN:** Reliability dievaluasi terhadap kebutuhan bisnis, bukan terhadap 'script berjalan'. Bedakan: availability = sistem bisa dijalankan; reliability = sistem mengantar hasil yang benar tepat waktu secara konsisten; resilience = mampu menyerap gangguan; recoverability = mampu kembali ke kondisi benar; fault tolerance = tetap berjalan walau ada komponen gagal. Lima kategori: sumber, pemrosesan, kualitas data, infrastruktur, dependensi. Kategori menentukan respons: error sementara layak di-retry; error deterministik (kolom hilang, logika salah, aturan kritis) harus dihentikan dan diinvestigasi.
- **CONTOH ASURANSI / PROYEK:** Pipeline bisa 'available' tetapi gagal terus (tidak reliable). Sebaliknya, gagal sementara tetapi pulih otomatis tanpa melewati tenggat: skenario D, incremental_extract attempt 1 RETRY lalu attempt 2 SUCCESS — run tetap SUCCESS. Proyek: OperationalError/timeout dianggap transient dan di-retry; kolom kontrak hilang → schema_validation menghentikan run (task ini tidak di-retry); gate FAIL di skenario B → BLOCKED; 'permission denied' saat publish di skenario D → FAILED; exporter tidak bisa membaca DB → alert ExporterDatabaseDown; pada full load evidence, anomaly_inference berjalan tanpa model aktif (NO_ACTIVE_MODEL) — contoh dependensi model.
- **KATA KUNCI YANG DITEKANKAN:** A pipeline is not reliable merely because its scripts run. Different failure categories require different responses.
- **PERTANYAAN KE PESERTA:** 'Pipeline yang gagal sekali lalu pulih tepat waktu: reliable atau tidak?'
- **PERTANYAAN PESERTA & JAWABAN:** 'Apakah credential salah boleh di-retry?' — Tidak; retry hanya menunda dan bisa mengunci akun. Klasifikasikan sebagai non-retryable.
- **MISKONSEPSI UMUM:** 'Availability tinggi = reliable.'
- **TRANSISI:** Untuk mengelola reliability kita harus mengukurnya: SLI, SLO, SLA.
- **DURASI:** 3 menit

### Slide 5 — SLI, SLO, SLA — measure, target, commit
_B. Reliability Fundamentals · CORE · baseline #7 · 2,5 menit_

- **TUJUAN:** Peserta membedakan indikator, target, dan komitmen.
- **KONSEP UTAMA & YANG DIJELASKAN:** SLI adalah ukuran kuantitatif yang didefinisikan teliti. SLO adalah target untuk SLI. SLA adalah perjanjian dengan pengguna yang mencantumkan konsekuensi bila SLO tidak tercapai (Google SRE book). Contoh ilustratif: SLI = persentase hari dataset klaim terpublikasi lengkap sebelum 08.00; SLO = ≥ 99% per kuartal; SLA = komitmen formal ke unit bisnis dengan konsekuensi.
- **MEKANISME TEKNIS:** MTTD = rata-rata selang antara kegagalan mulai dan terdeteksi. MTTR = rata-rata waktu sampai layanan pulih (Recover atau Restore — sepakati definisinya, termasuk titik awal hitungan). Setiap metrik harus punya rumus dan periode pengukuran yang disepakati.
- **CONTOH ASURANSI / PROYEK:** Proyek memakai nama 'SLA' untuk ambang internal: durasi run 300 detik dan freshness 26 jam. Secara konsep ini lebih tepat disebut threshold/SLO internal pelatihan — bukan komitmen MSIG. MTTD/MTTR tidak dihitung otomatis di proyek; bisa diturunkan dari monitoring.incidents (created_at, resolved_at) — konseptual.
- **PERTANYAAN KE PESERTA:** 'Siapa di organisasi Anda yang berhak menetapkan SLO laporan klaim?'
- **MISKONSEPSI UMUM:** 'SLA = target teknis.' SLA adalah komitmen formal; target internal adalah SLO.
- **TRANSISI:** Sebelum mengukur, samakan bahasa: kosakata reliability.
- **DURASI:** 2,5 menit

### Slide 6 — Reliability vocabulary — and where it lives in code
_B. Reliability Fundamentals · CORE · baru · 2,5 menit_

- **TUJUAN:** Peserta punya definisi sederhana untuk enam istilah pertama sebelum dipakai di slide-slide berikutnya. Peserta punya definisi sederhana untuk tujuh istilah berikutnya.
- **PEMBUKA:** 'Sebelum masuk Prometheus, kita samakan bahasa dulu.'
- **KONSEP UTAMA & YANG DIJELASKAN:** Baca kolom tengah (definisi awam), lalu kolom kanan (di mana di proyek). Retry dan backoff diatur config pipeline.retry (max_attempts 3, base_delay 1.0, max_delay 8.0). Timeout 600 s dipaksa oleh time_limit() memakai SIGALRM — hanya di POSIX/main thread; di Windows blok berjalan tanpa batas. Freshness = umur data terbaru yang sudah terbit; idempotency = jalankan ulang tanpa duplikat; reconciliation = membuktikan setiap baris staged tercatat (publish/karantina/duplikat); monitoring = mengumpulkan dan memeriksa sinyal yang sudah diketahui; metric = angka bernama sepanjang waktu; alert = rule di atas metric yang meminta manusia bertindak; incident = masalah terkonfirmasi dengan pemilik, bukti, dan keputusan.
- **CONTOH ASURANSI / PROYEK:** Log JSON nyata ditunjukkan di slide 'One structured log line'. 31 metric family diverifikasi live (curl :9108/metrics, 2026-12-13) dan di observability_verification.json. 10 alert rule di alert_rules.yml.
- **PERTANYAAN KE PESERTA:** 'Mana dari enam istilah ini yang menghentikan proses, mana yang hanya mengukur?' 'Mana yang dihitung oleh pipeline, mana yang dievaluasi oleh Prometheus?'
- **MISKONSEPSI UMUM:** 'SLA = timeout.' Tidak: timeout menghentikan satu attempt, SLA hanya diukur setelah run selesai. 'Setiap alert adalah incident.' Tidak — alert adalah sinyal; incident adalah masalah yang sudah dikonfirmasi dan dicatat di monitoring.incidents.
- **TRANSISI:** Pasangan pertama yang sering tertukar: duration SLA vs task timeout.
- **DURASI:** 2,5 menit

### Slide 7 — Duration SLA vs timeout: one measures, one stops
_B. Reliability Fundamentals · CORE · baru · 2,5 menit_

- **TUJUAN:** Peserta membedakan batas waktu yang DIPAKSA (timeout) dari target yang DIUKUR (duration SLA).
- **PEMBUKA:** 'Kalau SLA 300 detik dan timeout 600 detik, apakah run 420 detik dihentikan?'
- **KONSEP UTAMA & YANG DIJELASKAN:** Timeout berlaku per attempt task: time_limit(600) memasang SIGALRM; bila habis, TaskTimeout dilempar, _is_transient() menganggapnya transient sehingga run_task mencoba lagi bila attempt masih ada. Airflow menambah execution_timeout 10 menit per task. Duration SLA berlaku per run: exporter membandingkan duration_seconds run terakhir dengan 300 dan mengekspor flag 0/1; alert PipelineDurationSLAViolated (warning). Tidak ada yang dihentikan.
- **CONTOH ASURANSI / PROYEK:** Run pelatihan biasanya ±1 detik (incremental) sampai ±46 detik (full load terakhir), jadi alert SLA belum pernah firing di evidence. Angka 420 s ILUSTRATIF.
- **PERTANYAAN KE PESERTA:** 'Kalau satu task macet selamanya, mana yang menyelamatkan kita — SLA atau timeout?'
- **MISKONSEPSI UMUM:** 'Timeout harus lebih kecil dari SLA.' Tidak harus: keduanya mengukur hal berbeda (attempt vs run).
- **TRANSISI:** Pasangan kedua: data yang basi tidak sama dengan run yang lambat.
- **DURASI:** 2,5 menit

### Slide 8 — Freshness vs duration: old data ≠ slow run
_B. Reliability Fundamentals · CORE · baru · 2,5 menit_

- **TUJUAN:** Peserta membedakan freshness (umur data) dari execution duration (lama run).
- **PEMBUKA:** 'Semua run kita selesai dalam 1 menit. Apakah data pasti segar?'
- **KONSEP UTAMA & YANG DIJELASKAN:** Duration = start sampai end satu run (monitoring.pipeline_runs.duration_seconds). Freshness = selisih max(updated_at) source dengan watermark yang sudah di-commit (msig_watermark_source_lag_seconds, ditulis update_metrics), atau now() − committed_at (msig_watermark_age_seconds). Ambang 26 jam = 24 jam jadwal + 2 jam toleransi.
- **CONTOH ASURANSI / PROYEK:** ILUSTRATIF. Di evidence, msig_watermark_source_lag_seconds = 0 untuk 4 tabel (observability_verification.json).
- **PERTANYAAN KE PESERTA:** 'Alert mana yang menangkap kasus Rabu: PipelineDurationSLAViolated atau FreshnessLag?'
- **MISKONSEPSI UMUM:** 'Pipeline cepat = data segar.' Run yang tidak pernah berjalan punya durasi nol dan data yang makin basi.
- **TRANSISI:** Cek pemahaman singkat sebelum masuk monitoring.
- **DURASI:** 2,5 menit

### Slide 9 — Monitoring, observability and the three signals
_C. Monitoring & Observability · CORE · baseline #8–10 · 4 menit_

- **TUJUAN:** Peserta membedakan monitoring dan observability. Peserta tahu kapan memakai metric, log, atau trace. Peserta melihat bahwa monitoring infrastruktur saja tidak cukup.
- **KONSEP UTAMA & YANG DIJELASKAN:** Monitoring menjawab pertanyaan yang sudah kita ketahui sebelumnya (apakah run sukses, berapa lama, berapa baris). Observability adalah kemampuan menyelidiki pertanyaan baru yang belum terpikirkan, memakai bukti yang tersedia (metrics, log, run history). Contoh: dashboard memberi tahu run gagal (monitoring); log terstruktur + task_runs + run_id memungkinkan kita menemukan bahwa penyebabnya 'permission denied' (observability). Metric menjawab 'berapa / seberapa sering / tren'. Log menjawab 'apa yang terjadi tepat di titik itu'. Trace menjawab 'lewat komponen mana saja satu permintaan berjalan'. OpenTelemetry mendefinisikan trace sebagai jalur permintaan, metric sebagai pengukuran saat runtime, log sebagai catatan peristiwa. Lapisan infrastruktur memeriksa mesin; lapisan pipeline memeriksa proses; lapisan data memeriksa hasilnya. Ketiganya saling melengkapi.
- **CONTOH ASURANSI / PROYEK:** Proyek: metric tersimpan di monitoring.metrics dan diekspos ke Prometheus; log JSON tersanitasi (tidak ada email/NIK/API key — dicek governance). Contoh log nyata dari full load: '{"task_id": "quality_gate", "status": "SUCCESS", "message": "Task quality_gate succeeded in 2.71s", "data": {"decision": "PASS_WITH_WARNINGS", ...}}'. Tracing terdistribusi tidak diimplementasikan; korelasi dilakukan dengan run_id dan riwayat task. Proyek fokus pada lapisan pipeline dan data. Lapisan infrastruktur hanya sebagian: kesehatan exporter dan target Prometheus. Tidak ada node exporter untuk CPU/memori/disk — sampaikan sebagai konsep yang perlu ditambahkan di enterprise.
- **KATA KUNCI YANG DITEKANKAN:** Monitoring should be actionable — a metric nobody acts on is noise. Do not call Airflow task history 'distributed tracing'. CPU and memory may be normal while the pipeline delivers incomplete data.
- **PERTANYAAN KE PESERTA:** 'Contoh pertanyaan yang tidak bisa dijawab dashboard Anda hari ini?' 'Lapisan mana yang paling sering terlewat di tim Anda?'
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa error detail tidak disimpan di Prometheus?' — Prometheus untuk angka; teks error dan payload di log/PostgreSQL.
- **MISKONSEPSI UMUM:** 'Punya dashboard berarti sudah observable.' 'Monitoring CPU cukup untuk pipeline data.'
- **TRANSISI:** Sebelum memilih tool: apa yang harus dimonitor?
- **DURASI:** 4 menit

### Slide 10 — One structured log line, read field by field
_C. Monitoring & Observability · CORE · baru · 2 menit_

- **TUJUAN:** Peserta melihat bagaimana log terstruktur dibuat di code dan cara membaca satu baris log nyata.
- **PEMBUKA:** 'Metric memberi tahu ADA masalah; log memberi tahu APA masalahnya.'
- **KONSEP UTAMA & YANG DIJELASKAN:** logging_utils.JsonFormatter.format() menyusun satu dict per event: timestamp UTC, severity, logger, run_id, task_id, stage, status, message — message lewat sanitize_text (secret/PII dibuang). log_event() adalah satu-satunya pintu yang dipakai runtime dan exporter. File: 13_Infrastructure/runtime/logs/<logger>.jsonl + stderr (masuk ke log task Airflow).
- **CONTOH ASURANSI / PROYEK:** Baris nyata dari 11_scenarios_run1.log (skenario D): incremental_extract attempt 1 RETRY karena TransientError [INJECTED] 'connection reset by peer'; host sudah menjadi [REDACTED].
- **PERTANYAAN KE PESERTA:** 'Kalau run gagal jam 02:00, field mana yang Anda pakai untuk mengumpulkan semua log run itu?'
- **MISKONSEPSI UMUM:** 'Log = print().' print tidak punya run_id/status dan tidak disanitasi.
- **TRANSISI:** Tiga lapisan monitoring: infrastruktur, pipeline, data.
- **DURASI:** 2 menit

### Slide 11 — What to monitor: start from the question
_D. What to Monitor · CORE · baseline #11–12, #14 · 4 menit_

- **TUJUAN:** Peserta paham bahwa monitoring dimulai dari kebutuhan, dan metrik bukan data mentah. Peserta mengenali kategori metrik dan nama metrik nyata. Peserta melihat bahwa metrik dihasilkan di setiap tahap, bukan hanya di akhir.
- **KONSEP UTAMA & YANG DIJELASKAN:** Urutan mengajar: (1) pipeline memindahkan data asuransi nyata; (2) kita perlu tahu apakah prosesnya sehat; (3) kita mendefinisikan indikator numerik; (4) indikator itu menjadi metrik monitoring; (5) metrik berbeda dengan record nasabah. Langkah pertama bukan memilih tool, tetapi menjawab pertanyaan kebutuhan. Telusuri enam kategori. Tekankan bahwa nama-nama ini benar-benar ada di exporter proyek (31 metric family pada evidence, tanpa label berkardinalitas tinggi). Metrik AI bersifat operasional: durasi inference, jumlah request LLM per mode, flag anomali — bukan kualitas model. Setiap task dijalankan melalui run_task yang mencatat attempt, status, durasi, rows_in/out, dan error tersanitasi ke monitoring.task_runs, serta menulis task_duration_seconds. Di akhir run, update_metrics merangkum rows_extracted_total, rows_published_total, rows_quarantined_total, duplicates_removed_total, quality_score, watermark_lag_hours.
- **ALASAN FUNDAMENTAL:** Sistem monitoring menyimpan indikator operasional numerik karena murah, cepat diagregasi, dan tidak mengandung data pribadi. Record klaim lengkap tetap di sistem sumber/warehouse dengan kontrol aksesnya sendiri. Visibilitas level task menunjukkan DI MANA masalah terjadi; level pipeline menunjukkan APAKAH tujuan bisnis tercapai.
- **CONTOH ASURANSI / PROYEK:** Satu metrik: 'failures +1'. Satu log: 'database connection timed out'. Satu incident record: 'daily claims pipeline failed during extraction, requires investigation'. Satu laporan validasi: dq_report JSON per run. Masing-masing disimpan di tempat berbeda. Model version tidak dijadikan label Prometheus; disimpan di monitoring.anomaly_results dan registry (tempat yang tepat).
- **KATA KUNCI YANG DITEKANKAN:** Metrics are different from raw business data. Use the project's metric names in the dashboard concept — do not invent new ones.
- **PERTANYAAN KE PESERTA:** 'Metrik apa yang boleh dilihat on-call tanpa akses ke data nasabah?' 'Kategori mana yang belum punya alert di proyek ini?' 'Di checkpoint mana kegagalan skenario D terlihat pertama kali?'
- **MISKONSEPSI UMUM:** 'Lebih banyak label = lebih detail = lebih baik.' (kardinalitas)
- **TRANSISI:** Pertanyaan pembuka bagian berikutnya: bagaimana tahu pipeline sehat tanpa terminal?
- **DURASI:** 4 menit

### Slide 12 — Reconciliation: every staged row accounted for
_D. What to Monitor · CORE · baseline #13 + baru · 4 menit_

- **TUJUAN:** Peserta bisa menulis definisi metrik dan memahami rekonsiliasi. Peserta bisa menulis rumus rekonsiliasi persis seperti di code dan membacanya pada evidence nyata.
- **PEMBUKA:** 'Database bilang INSERT sukses. Bagaimana kita tahu tidak ada baris yang hilang?'
- **KONSEP UTAMA & YANG DIJELASKAN:** Rumus persis dari warehouse.reconcile(): PASS bila published = staged − quarantined − dups, jumlah PK distinct raw = staged, dan |selisih amount| < 0,01. Satu tabel FAIL → RuntimeError → commit_watermark menolak. Baris customers (3.316/10/0/3.306, PASS) ada di evidence yang sama tetapi tidak ditampilkan di slide.
- **MEKANISME TEKNIS:** Rekonsiliasi memastikan setiap baris staged bisa dipertanggungjawabkan: dipublikasikan, dikarantina, atau dibuang sebagai duplikat. Rumus persis dari warehouse.reconcile() ada di slide ini (published = staged − quarantined − dups, ditambah cek PK unik dan selisih amount).
- **CONTOH ASURANSI / PROYEK:** Ilustratif 100.000 = 98.000 + 2.000. Nyata (full load V1 klaim): 17.191 = 374 + 151 + 16.666, selisih 0, PASS. Di Prometheus: msig_reconciliation_last_status = 1 per tabel; alert ReconciliationFailed jika 0. ACTUAL: run full_20261202T064024_9fbede (step04_full_load_stdout.json, juga masih ada di monitoring.reconciliation): claims 17.191 − 374 − 151 = 16.666, selisih 0, PASS. Exporter: msig_reconciliation_last_status{table='claims'} = 1.
- **KATA KUNCI YANG DITEKANKAN:** A successful database write does not prove completeness — reconciliation does.
- **PERTANYAAN KE PESERTA:** 'Apa bedanya status reconciliation 1 dengan INSERT yang sukses?' 'Kalau published 16.665, apa yang terjadi pada watermark?'
- **MISKONSEPSI UMUM:** 'INSERT sukses = data lengkap.' 'source_count harus sama dengan published.' source_count dari watermark_pending disimpan untuk audit tetapi tidak dibandingkan; baris dengan PK NULL dibuang di transform.
- **TRANSISI:** Di mana saja kita mengukur? Checkpoint task dan pipeline.
- **DURASI:** 4 menit

### Slide 13 — Is it healthy? Know it without watching the terminal
_E. Time Series & Prometheus · CORE · baru (+ baseline #16) · 4 menit_

- **TUJUAN:** Membuka bagian Prometheus/Grafana dengan pertanyaan operasional, bukan dengan nama tool. Peserta bisa menggambar rantai observability sebagai Input → Process → Output dan menyebut file penanggung jawab setiap node.
- **PEMBUKA:** Tanyakan persis: 'Bagaimana kita tahu pipeline berjalan baik tanpa membuka terminal setiap saat?'
- **KONSEP UTAMA & YANG DIJELASKAN:** Terminal hanya berguna saat ada orang yang melihat, output hilang saat proses selesai, tidak ada histori, tidak ada yang dibangunkan. Stack monitoring: state di tabel, angka di Prometheus (histori + 10 alert rule dievaluasi tiap 15 detik), panel di Grafana (refresh 30 detik), /alerts untuk hal yang perlu tindakan. (1) Siapa menghasilkan metric: task pipeline — run_task menulis task_runs dan task_duration_seconds, update_metrics menulis rows_*/quality_score/lag ke monitoring.metrics. (2) Disimpan di mana: PostgreSQL monitoring.* (sumber kebenaran), lalu time series di Prometheus. (3) Exporter membaca: custom collector menjalankan SELECT sebagai msig_monitoring_viewer setiap kali /metrics diminta. (4) Prometheus menarik /metrics setiap 15 detik (pull) dan mengevaluasi recording/alert rule setiap 15 detik. (5) Grafana menjalankan PromQL (dan SQL ke MonitoringDB untuk tabel detail) setiap 30 detik. (6) Alert terlihat di Prometheus /alerts; Alertmanager tidak di-deploy.
- **CONTOH ASURANSI / PROYEK:** ACTUAL: alert_firing_history.json mencatat PipelineRunFailed firing 07:38:18–07:43:03 UTC (12 sampel) — terlihat tanpa membaca log.
- **PERTANYAAN KE PESERTA:** 'Siapa di tim Anda yang hari ini menjadi "terminal manusia"?' 'Kalau exporter mati, apa yang dilihat Prometheus? (petunjuk: absent(msig_exporter_db_up))'
- **MISKONSEPSI UMUM:** 'Prometheus membaca database.' Tidak — Prometheus hanya membaca /metrics dari exporter.
- **TRANSISI:** Berapa lama dari run selesai sampai terlihat di alert dan dashboard?
- **DURASI:** 4 menit

### Slide 14 — When does a failed run become visible?
_E. Time Series & Prometheus · CORE · baru · 2,5 menit_

- **TUJUAN:** Peserta memahami /metrics, scrape interval, evaluation interval, refresh, dan menghitung delay.
- **KONSEP UTAMA & YANG DIJELASKAN:** /metrics adalah halaman teks yang dibuat exporter saat diminta (tidak disimpan). scrape_interval 15s = Prometheus menarik halaman itu tiap 15 detik dan menyimpannya sebagai sampel. evaluation_interval 15s = semua rule dihitung ulang tiap 15 detik. Dashboard Grafana refresh 30s. Terburuk: alert ±30 detik (15 + 15) tanpa 'for'; panel ±45 detik (15 + 30).
- **CONTOH ASURANSI / PROYEK:** LAB.md M4.6 Langkah 5 menyebut PipelineRunFailed firing dalam ±30 detik setelah run gagal.
- **PERTANYAAN KE PESERTA:** 'Kalau rule punya for: 10m, kapan paling cepat statusnya firing?'
- **MISKONSEPSI UMUM:** 'Grafana menghitung alert.' Di proyek ini Grafana Alerting tidak dikonfigurasi; alert dari Prometheus.
- **TRANSISI:** Komponen ini berjalan terus — berbeda dengan pipeline.
- **DURASI:** 2,5 menit

### Slide 15 — Services run all day; the pipeline runs per batch
_E. Time Series & Prometheus · CORE · baru + baseline #16 · 4 menit_

- **TUJUAN:** Peserta memahami bahwa exporter, Prometheus, dan Grafana adalah persistent services, bukan bagian pipeline yang dijalankan ulang tiap batch. Peserta memahami mekanisme pengumpulan metrik yang sebenarnya di proyek.
- **KONSEP UTAMA & YANG DIJELASKAN:** Lifecycle D (Operational Pipeline): run dimulai oleh Airflow/CLI, menulis monitoring.*, lalu selesai. Lifecycle E (Persistent Services): service dinyalakan sekali dengan bash 13_Infrastructure/native/observability.sh start dan hidup sampai stop. Restart hanya bila konfigurasi berubah; untuk rule baru cukup curl -X POST http://127.0.0.1:9090/-/reload. Detail: 16_Technical_Documentation/EXECUTION_LIFECYCLES.md §E. Prometheus tidak mengerti tabel asuransi atau script Python; Data Engineer harus mendefinisikan dan menginstrumentasi metrik. Di proyek, task pipeline berumur pendek: begitu selesai, prosesnya hilang. Karena Prometheus menarik (pull) data lewat HTTP, task itu tidak bisa di-scrape. Solusi proyek: task menulis state ke PostgreSQL, lalu exporter persisten mengubah state terbaru menjadi metrik setiap kali di-scrape.
- **ALASAN FUNDAMENTAL:** Pushgateway adalah alternatif untuk batch job level layanan, tetapi dokumentasi Prometheus memperingatkan: ia tidak pernah melupakan series yang di-push dan kehilangan metrik 'up' otomatis. Proyek memilih exporter + database.
- **MEKANISME TEKNIS:** Exporter memakai custom collector: setiap scrape menjalankan query ke monitoring.* dengan role read-only. Jika DB tidak bisa dibaca, exporter tetap melayani dan mengembalikan msig_exporter_db_up = 0 (dipantau alert ExporterDatabaseDown).
- **PERTANYAAN KE PESERTA:** 'Kalau Grafana mati semalam, apakah pipeline berhenti?' 'Apa yang terjadi pada metrik bila task selesai dalam 2 detik dan scrape tiap 15 detik?'
- **MISKONSEPSI UMUM:** 'Tambahkan start Prometheus ke DAG.' Bila Prometheus ikut mati-hidup per batch, kegagalan di luar jam run tidak pernah terlihat dan histori terputus. 'Prometheus bisa scrape script Python setelah selesai.' Tidak bisa.
- **TRANSISI:** Seperti apa satu metrik di dalam Prometheus?
- **DURASI:** 4 menit

### Slide 16 — Time series, metric types and the label rule
_E. Time Series & Prometheus · CORE · baseline #15, #17 · 3,5 menit_

- **TUJUAN:** Peserta paham time-series dan perbedaan dengan database operasional. Peserta membaca struktur metrik dan memilih tipe yang benar.
- **KONSEP UTAMA & YANG DIJELASKAN:** Satu angka hari ini tidak cukup; kita perlu histori untuk melihat tren. Tabel ilustratif: durasi naik 10 → 12 → 15 → 25 menit, padahal volume relatif stabil — tanda degradasi. Uraikan contoh nyata: nama metrik (dengan unit dasar 'seconds'), label pipeline, nilai, dan timestamp yang ditambahkan saat scrape. Label membedakan time series yang berkaitan.
- **ALASAN FUNDAMENTAL:** Database operasional menyimpan entitas bisnis dan transaksi; time-series database menyimpan pengukuran berstempel waktu dan dioptimalkan untuk query rentang waktu dan agregasi. Prometheus sendiri menyatakan tidak cocok bila butuh akurasi 100% (misalnya billing per request). Dokumentasi Prometheus: setiap kombinasi label membuat time series baru; jangan pakai label untuk nilai tak terbatas seperti user ID. Claim ID sebagai label = jutaan series + kebocoran data pribadi.
- **MEKANISME TEKNIS:** Counter hanya naik (atau reset saat proses restart) — cocok untuk total run, kegagalan, retry. Gauge bisa naik-turun — cocok untuk durasi terakhir, lag, jumlah insiden terbuka. Histogram memasukkan observasi ke bucket sehingga distribusi/quantile bisa dihitung; summary menghitung quantile di sisi klien. Proyek hanya memakai counter dan gauge.
- **CONTOH ASURANSI / PROYEK:** Proyek tetap memakai schema PostgreSQL monitoring.* untuk run history, error, rekonsiliasi, dan insiden — detail yang tidak cocok disimpan di Prometheus. Catatan desain: counter proyek dihitung dari count(*) tabel run; jika baris lama dihapus oleh retensi, nilainya bisa turun — PromQL memperlakukannya sebagai reset. Ini detail yang perlu diketahui saat desain retensi.
- **KATA KUNCI YANG DITEKANKAN:** Do not confuse cumulative counters with per-batch gauges.
- **PERTANYAAN KE PESERTA:** 'Kenapa histori durasi lebih berguna daripada angka hari ini?' 'Counter atau gauge: jumlah run SUCCESS? status run terakhir?'
- **MISKONSEPSI UMUM:** 'Prometheus bisa menggantikan warehouse.' 'rate() bisa dipakai untuk gauge.'
- **TRANSISI:** Demo 2: lihat /metrics langsung dari terminal.
- **DURASI:** 3,5 menit

### Slide 17 — Demo 2 — Read the exporter's /metrics
_E. Time Series & Prometheus · CORE · baru · 3 menit_

- **TUJUAN:** Membuktikan langsung bahwa exporter menyajikan angka pipeline dari monitoring.*.
- **PEMBUKA:** Buka terminal di root proyek. Pastikan observability.sh status menunjukkan exporter HTTP 200.
- **KONSEP UTAMA & YANG DIJELASKAN:** Ikuti 7 langkah di slide. Langkah 3 memakai grep agar output pendek; tunjukkan juga baris '# HELP' dan '# TYPE' (gauge/counter). Nilai saat persiapan: last_run_success 1.0, last_run_duration 46.244 (full load 2026-12-13). Angka Anda bisa berbeda — polanya yang sama.
- **CONTOH ASURANSI / PROYEK:** Live 2026-12-13: 31 baris '# TYPE msig_' (sama dengan observability_verification.json).
- **PERTANYAAN KE PESERTA:** 'Kenapa tidak ada label claim_id di output ini?'
- **MISKONSEPSI UMUM:** 'Angka ini disimpan exporter.' Tidak: exporter menghitung ulang dari database setiap request.
- **TRANSISI:** Demo 3: angka yang sama, tetapi dengan histori, di Prometheus UI.
- **DURASI:** 3 menit

### Slide 18 — Prometheus in the project: scrape, store, query
_E. Time Series & Prometheus · CORE · baseline #18 · 4 menit_

- **TUJUAN:** Peserta memahami komponen Prometheus tanpa menghafal sintaks.
- **KONSEP UTAMA & YANG DIJELASKAN:** Komponen: aplikasi terinstrumentasi (pipeline → monitoring DB), exporter, endpoint scrape, konfigurasi scrape, server Prometheus, penyimpanan time-series, PromQL, recording rules (menyimpan hasil query yang sering dipakai), alerting rules. Alertmanager tidak di-deploy di proyek.
- **MEKANISME TEKNIS:** Pull: setiap 15 detik Prometheus mengambil /metrics dari exporter. Recording rule menghitung rasio sukses dan jam sejak sukses terakhir. rate()/increase() hanya untuk counter karena fungsi ini menafsirkan penurunan sebagai reset.
- **CONTOH ASURANSI / PROYEK:** Ambang 93600 detik = 26 jam × 3600 — sama dengan freshness_sla_hours di config.
- **PERTANYAAN KE PESERTA:** 'Kenapa recording rule berguna padahal query-nya bisa ditulis langsung?'
- **MISKONSEPSI UMUM:** 'Recording rule mengirim alert.'
- **TRANSISI:** Demo 3: query yang sama di Prometheus UI.
- **DURASI:** 4 menit

### Slide 19 — Demo 3 — Query Prometheus: series, targets, rules
_E. Time Series & Prometheus · CORE · baru · 3 menit_

- **TUJUAN:** Menunjukkan Prometheus menyimpan histori, memantau target, dan mengevaluasi rule.
- **KONSEP UTAMA & YANG DIJELASKAN:** Ikuti 7 langkah. Di Graph, ubah rentang ke 1 jam agar terlihat garis datar 1. Status → Targets: msig_pipeline_exporter dan prometheus UP (scrape 15s). Alerts: 10 rule bawaan + grup praktikum (kosong sampai peserta memuat rule di M4.5).
- **CONTOH ASURANSI / PROYEK:** Saat persiapan (2026-12-13): OpenCriticalIncident firing (incident kritis terbuka), 9 rule lain inactive. Evidence: screenshots/prometheus_targets.png, prometheus_query.png.
- **PERTANYAAN KE PESERTA:** 'Kalau target exporter DOWN, alert mana yang akan firing setelah 1 menit?'
- **MISKONSEPSI UMUM:** 'Graph Prometheus = dashboard produksi.' UI ini untuk eksplorasi; dashboard untuk on-call ada di Grafana.
- **TRANSISI:** Sekarang lihat bagaimana Grafana menyajikan pertanyaan operasional.
- **DURASI:** 3 menit

### Slide 20 — Grafana: data source → query → panel → dashboard
_F. Grafana & Dashboards · CORE · baseline #19–20 · 3 menit_

- **TUJUAN:** Peserta tidak lagi mencampur Prometheus dan Grafana. Peserta memahami cara kerja dashboard.
- **KONSEP UTAMA & YANG DIJELASKAN:** Analogi: Prometheus adalah sistem pengumpul dan penyimpan metrik; Grafana adalah platform dashboard yang menyajikannya. Batas analogi: Prometheus punya UI query/grafik sederhana dan mengevaluasi alert; Grafana juga bisa membuat alert dan membaca banyak sumber selain Prometheus (di proyek: PostgreSQL). Urutan: (1) metrik sudah ada di data source; (2) Grafana terhubung ke data source; (3) query menghasilkan data; (4) panel mengubahnya menjadi visual dengan unit dan ambang; (5) beberapa panel membentuk dashboard; (6) Data Engineer menafsirkan.
- **CONTOH ASURANSI / PROYEK:** Dashboard proyek dibuat sebagai kode (build_dashboards.py → JSON) dan di-provision otomatis. Kredensial data source diambil dari environment variable — jangan pernah ditampilkan.
- **KATA KUNCI YANG DITEKANKAN:** Airflow orchestrates. Prometheus collects and stores metrics. Grafana visualizes. PostgreSQL keeps detailed history. Not every metric should use the same visualization.
- **PERTANYAAN KE PESERTA:** 'Kalau Grafana mati, apakah alert Prometheus tetap dievaluasi?' 'Visual apa yang cocok untuk tren durasi 7 hari?'
- **MISKONSEPSI UMUM:** 'Grafana menyimpan metrik.' Grafana membaca dari data source. 'Warna hijau/merah tanpa ambang bermakna tetap informatif.'
- **TRANSISI:** Lima dashboard proyek dan prinsip desainnya.
- **DURASI:** 3 menit

### Slide 21 — Five dashboards, one operational question each
_F. Grafana & Dashboards · CORE · baseline #21–22 · 3,5 menit_

- **TUJUAN:** Peserta melihat dashboard nyata dan prinsip desainnya. Peserta bisa membaca dashboard nyata dan mengkritisi desainnya.
- **KONSEP UTAMA & YANG DIJELASKAN:** Setiap dashboard punya satu pertanyaan utama. Pertanyaan yang harus terjawab cepat: sehat? kapan sukses terakhir? data segar? berapa data diproses? ada task gagal? kualitas memburuk? ada anomali? perlu tindakan? Baca panel satu per satu: metrik yang di-query, perilaku normal, perilaku abnormal, tindakan. Rasio sukses 69,4% terlihat rendah karena mencakup run uji kegagalan yang disengaja (pytest_fatal, skenario) — konteks penting sebelum panik.
- **CONTOH ASURANSI / PROYEK:** Evidence verifikasi (observability_verification.json): 49 panel — 40 berbasis Prometheus (semuanya mengembalikan data) dan 9 berbasis PostgreSQL (tabel/riwayat). Insiden dan request LLM di dashboard 5 berasal dari skenario B/D dan lab sebelumnya. Kelemahan desain nyata: panel 'Time since watermark commit' berwarna merah untuk 3,78 menit karena panel tidak diberi ambang — warna tanpa makna menyesatkan. 'Runs in progress = 1' pada saat capture: perlu dicek apakah ada run yang tertinggal berstatus RUNNING.
- **KATA KUNCI YANG DITEKANKAN:** Avoid dashboards with many charts but no operational purpose. Every color must mean something; every panel must lead to an action.
- **PERTANYAAN KE PESERTA:** 'Dashboard mana yang Anda buka pertama jam 08.00?' 'Panel mana yang warnanya menyesatkan, dan bagaimana memperbaikinya?'
- **MISKONSEPSI UMUM:** 'Dashboard bagus = observable.' 'Success ratio 69% berarti pipeline buruk.' (konteks: run uji kegagalan disengaja)
- **TRANSISI:** Demo 4: telusuri satu panel sampai ke query-nya.
- **DURASI:** 3,5 menit

### Slide 22 — Demo 4 — Trace a Grafana panel to its query
_F. Grafana & Dashboards · CORE · baru · 3 menit_

- **TUJUAN:** Menunjukkan panel Grafana hanyalah query tersimpan pada data source.
- **KONSEP UTAMA & YANG DIJELASKAN:** Ikuti 7 langkah. Tunjukkan JSON panel 'Last run success' (type stat, threshold merah < 1, hijau ≥ 1), lalu panel yang sama di UI, lalu Explore dengan PromQL yang sama. Tabel 'Recent pipeline runs' berasal dari MonitoringDB (SQL langsung, login read-only), bukan Prometheus.
- **CONTOH ASURANSI / PROYEK:** Folder Grafana: 'MSIG AI Data Engineering (synthetic)' (provisioning/dashboards). Screenshot evidence: grafana_01_pipeline_overview.png.
- **PERTANYAAN KE PESERTA:** 'Kalau Prometheus mati, panel mana yang masih terisi?'
- **MISKONSEPSI UMUM:** 'Grafana menyimpan metrik.' Grafana hanya menyimpan definisi dashboard.
- **TRANSISI:** Cek pemahaman arsitektur sebelum alerting.
- **DURASI:** 3 menit

### Slide 23 — Metric vs alert: a number vs a rule that calls
_G. Alerting · CORE · baru · 2,5 menit_

- **TUJUAN:** Peserta membedakan metric (diamati) dan alert (rule + state + severity, meminta tindakan).
- **KONSEP UTAMA & YANG DIJELASKAN:** Metric msig_pipeline_last_run_success dibuat exporter, disampel tiap scrape 15 detik, ditampilkan di Grafana. Alert PipelineRunFailed adalah rule expr == 0, severity critical, dievaluasi tiap 15 detik. Tanpa 'for', state langsung firing pada evaluasi pertama kondisi benar. ExporterDatabaseDown memakai for: 1m sehingga pending dulu. Notifikasi keluar tidak ada (Alertmanager tidak di-deploy).
- **PERTANYAAN KE PESERTA:** 'Sebutkan satu metrik yang cukup dilihat di dashboard, tanpa alert.'
- **MISKONSEPSI UMUM:** 'Semua metrik perlu alert.' Itu resep alert fatigue — banyak metrik hanya untuk dashboard atau investigasi.
- **TRANSISI:** Mari bedah anatomi satu alert rule.
- **DURASI:** 2,5 menit

### Slide 24 — Alert rules: anatomy and the ten project rules
_G. Alerting · CORE · baseline #23–24 · 4 menit_

- **TUJUAN:** Peserta bisa membedah alert rule. Peserta mengenali jenis alert dan memilih ambang yang tepat.
- **KONSEP UTAMA & YANG DIJELASKAN:** Komponen alert rule: metrik, kondisi, ambang, interval evaluasi, durasi evaluasi ('for'), severity, tujuan notifikasi, pemilik, instruksi investigasi. Di proyek, owner dan instruksi diletakkan di runbook (link di annotation), bukan di rule. Telusuri 10 alert rule proyek dan kelompokkan ke enam jenis. 'absent()' penting: jika metrik tiba-tiba hilang, itu juga masalah (exporter mati).
- **ALASAN FUNDAMENTAL:** Ambang statis cocok untuk aturan bisnis yang jelas (durasi maksimal, freshness 26 jam). Ambang dinamis/statistik cocok untuk perilaku yang berubah musiman (volume klaim per hari-minggu — M3). ML tidak diperlukan untuk aturan sederhana.
- **MEKANISME TEKNIS:** 'for: 10m' berarti kondisi harus bertahan 10 menit sebelum firing, supaya alert tidak berkedip (flapping). Rule tanpa 'for' aktif pada evaluasi pertama.
- **CONTOH ASURANSI / PROYEK:** Hanya ExporterDatabaseDown yang memakai 'for: 1m' (lihat tabel rule di slide). Rule lain langsung firing — masuk akal untuk status run terakhir, tetapi perlu ditinjau untuk metrik yang berfluktuasi. Di LAB M4.3 peserta menulis rule sendiri; jangan tampilkan solusinya (folder kunci/). AbnormalBatchVolume adalah jembatan M3 → M4: flag dari detektor M3 menjadi alert, dengan severity warning dan pesan 'investigate, do not auto-reject'.
- **PERTANYAAN KE PESERTA:** 'Apa yang berubah bila rule ini diberi for: 5m?' 'Kenapa absent() penting untuk ExporterDatabaseDown?'
- **MISKONSEPSI UMUM:** 'Ambang statis cocok untuk semua metrik.'
- **TRANSISI:** Apa yang terjadi setelah kondisi bernilai benar?
- **DURASI:** 4 menit

### Slide 25 — Alert lifecycle, notification and alert fatigue
_G. Alerting · CORE · baseline #25–26 · 3 menit_

- **TUJUAN:** Peserta paham siklus alert dan tidak mengklaim notifikasi yang tidak ada. Peserta menyadari bahaya alert fatigue.
- **KONSEP UTAMA & YANG DIJELASKAN:** Bedakan empat hal: state evaluasi (pending/firing), pengiriman notifikasi, acknowledgment manusia, dan penyelesaian insiden. Acknowledgment tidak otomatis menyelesaikan insiden. Alert yang terlalu banyak membuat tim berhenti membacanya, sehingga alert kritis terlewat. Setiap alert harus punya severity, pemilik, dan tindakan.
- **MEKANISME TEKNIS:** Prometheus mengevaluasi alerting rule; untuk notifikasi ia bisa mengirim ke Alertmanager yang mengelompokkan, merutekan, menghapus duplikat, dan menyenyapkan alert. Grafana Alerting punya konsep serupa: contact point dan notification policy.
- **CONTOH ASURANSI / PROYEK:** Proyek sengaja tidak mengonfigurasi kanal eksternal (email/Teams/Slack). Alert terlihat di UI Prometheus; notifikasi aplikasi ditulis ke file lokal dan tabel monitoring.alerts. Riwayat nyata: QualityGateFailed, AbnormalBatchVolume, PipelineRunFailed, OpenCriticalIncident pernah firing (alert_firing_history.json). Dashboard anomali menunjukkan 61 anomali menunggu review pada saat capture. Jika antrian review tidak pernah dikosongkan, itu tanda threshold atau proses review perlu dievaluasi (ingat M3: kalibrasi threshold).
- **KATA KUNCI YANG DITEKANKAN:** Do not claim notifications work unless evidence exists. Critical alerts must remain visible and actionable.
- **PERTANYAAN KE PESERTA:** 'Firing berarti sudah ada orang yang tahu?' 'Alert mana di proyek ini yang menurut Anda layak membangunkan orang jam 2 pagi?' (diskusi; pembahasan di Trainer guide §9)
- **MISKONSEPSI UMUM:** 'Firing = notifikasi terkirim.' (Alertmanager tidak di-deploy) 'Lebih banyak alert = lebih aman.'
- **TRANSISI:** Alert bersifat reaktif. Bisakah bertindak lebih awal? Incident prevention.
- **DURASI:** 3 menit

### Slide 26 — Prevention: leading signals and built-in controls
_H. Incident Prevention & Recovery · CORE · baseline #27–28 · 3,5 menit_

- **TUJUAN:** Peserta melihat nilai indikator awal. Peserta melihat kontrol pencegahan konkret.
- **KONSEP UTAMA & YANG DIJELASKAN:** Reaktif: pipeline harian gagal, alert berbunyi, tim merespons. Proaktif: monitoring menunjukkan durasi naik perlahan beberapa hari; tim menyelidiki sebelum tenggat terlewat. Indikator lagging memberi tahu masalah sudah terjadi; indikator leading memberi tanda risiko meningkat. Untuk setiap kontrol jelaskan: kegagalan apa yang ditangani, cara kerja, di mana tempatnya, keterbatasannya. Contoh: timeout mencegah task menggantung selamanya, tetapi timeout terlalu pendek bisa memotong pekerjaan sah.
- **CONTOH ASURANSI / PROYEK:** Di proyek, leading indicator yang tersedia: msig_task_retries_total (frekuensi retry), msig_watermark_source_lag_seconds, quality_score per run. Tren durasi historis per task belum divisualisasikan sebagai time series — ide perbaikan. Diskusi LAB: tiga kontrol yang MENCEGAH (bukan hanya mendeteksi): quality gate yang memblok publikasi, publish atomik, watermark yang hanya dikomit setelah rekonsiliasi.
- **KATA KUNCI YANG DITEKANKAN:** Incident prevention reduces risk but cannot guarantee that failures never happen. Controls that prevent bad data from reaching reports are worth more than alerts after the fact.
- **PERTANYAAN KE PESERTA:** 'Leading indicator apa yang paling murah untuk mulai dipantau?' 'Kontrol mana yang mencegah, mana yang hanya mendeteksi?'
- **MISKONSEPSI UMUM:** 'Pencegahan menjamin nol kegagalan.' 'Timeout panjang selalu lebih aman.'
- **TRANSISI:** Retry sangat berguna — dan berbahaya tanpa idempotency.
- **DURASI:** 3,5 menit

### Slide 27 — Retry backoff with real values: 3 attempts
_H. Incident Prevention & Recovery · CORE · baru (+ baseline #29) · 2,5 menit_

- **TUJUAN:** Peserta menghitung jeda retry nyata dari code + config dan mengonfirmasinya di evidence.
- **PEMBUKA:** 'Config bilang max 8 detik. Pernahkah kita menunggu 8 detik?'
- **KONSEP UTAMA & YANG DIJELASKAN:** delay = min(max_delay 8, base 1 × 2^(i−1)) × (0.5 + random()). Attempt 1 gagal transient → 1 s × jitter = 0,5–1,5 s. Attempt 2 gagal → 2 s × jitter = 1–3 s. Attempt 3 gagal → status FAILED, exception di-raise, tidak menunggu. Cap 8 s baru berlaku pada jeda ke-4 (2³) — tidak pernah tercapai dengan 3 attempt. Total tunggu maksimum 4,5 s. Error non-transient langsung FAILED pada attempt pertama. Kode di slide disederhanakan: kondisi lengkapnya `not _is_transient(exc) or i == max_attempts` (TransientError, TaskTimeout, OperationalError, koneksi invalid). Airflow menambah 1 retry tingkat proses (retry_delay 5 s, exponential, maks 30 s) kecuali untuk task NO_RETRY.
- **CONTOH ASURANSI / PROYEK:** ACTUAL: 11_scenarios_run1.log, run inc_20261202T072747_326287: RETRY 07:27:47.508 → attempt 2 started 07:27:48.622 (1,11 s, di dalam 0,5–1,5 s; termasuk penulisan DB) → SUCCESS. Airflow menambah retries 1 (retry_delay 5 s, exponential, maks 30 s) di level proses — kecuali task NO_RETRY (retries=0).
- **PERTANYAAN KE PESERTA:** 'Kalau max_attempts dinaikkan ke 5, berapa jeda keempat sebelum jitter?'
- **MISKONSEPSI UMUM:** 'max_delay 8 berarti selalu menunggu 8 detik.' Itu batas atas, bukan nilai jeda.
- **TRANSISI:** Lima task tidak pernah mendapat retry otomatis. Kenapa?
- **DURASI:** 2,5 menit

### Slide 28 — NO_RETRY: five tasks get exactly one attempt
_H. Incident Prevention & Recovery · CORE · baru · 2 menit_

- **TUJUAN:** Peserta tahu lima task NO_RETRY dan alasan masing-masing.
- **KONSEP UTAMA & YANG DIJELASKAN:** pipeline.run_single_task memberi retries=1 (satu attempt) untuk task di NO_RETRY; DAG memakai msig_common.NO_RETRY_TASKS → retries=0. test_no_retry_sets_in_sync memastikan kedua set identik. Alasannya: task ini deterministik (schema_validation, reconciliation) atau mengubah state penting (quality_gate, warehouse_publish, commit_watermark). Mengulang tanpa diagnosis bisa menutupi masalah atau mengubah state dua kali.
- **CONTOH ASURANSI / PROYEK:** Skenario D: warehouse_publish FAILED 'permission denied' pada attempt 1 — tidak di-retry; failure path membuat incident, diagnosis LLM, human review.
- **PERTANYAAN KE PESERTA:** 'Task mana di daftar ini yang paling berbahaya bila berjalan dua kali?'
- **MISKONSEPSI UMUM:** 'Lebih aman me-retry semuanya.' Retry pada error data hanya membuang waktu dan menunda eskalasi.
- **TRANSISI:** Lalu apa bedanya retry dengan rerun?
- **DURASI:** 2 menit

### Slide 29 — Retry vs rerun: same run vs a new run after a fix
_H. Incident Prevention & Recovery · CORE · baru + baseline #29 · 2,5 menit_

- **TUJUAN:** Peserta membedakan retry (otomatis, run sama) dan rerun (run baru setelah perbaikan). Peserta tahu kapan retry dan mengapa idempotency wajib.
- **KONSEP UTAMA & YANG DIJELASKAN:** Retry: run_task di dalam task yang sama, run_id sama, attempt +1, hitungan detik, hanya error transient. Rerun: keputusan manusia/scheduler, run_id baru, setelah penyebab diperbaiki; aman karena publish atomik (tidak ada data setengah jadi) dan watermark belum di-commit, sehingga run baru mengambil ulang perubahan yang sama tepat sekali. Retry cocok untuk kegagalan sementara. Parameter: jumlah percobaan, jeda, exponential backoff (jeda berlipat), batas maksimum, kelayakan retry, timeout. Kegagalan deterministik harus dieskalasi, bukan diulang.
- **MEKANISME TEKNIS:** Proyek: jeda = min(8, 1 × 2^(i−1)) × acak(0,5–1,5) — jitter mencegah banyak task mencoba ulang bersamaan. Error diklasifikasikan oleh _is_transient(); kegagalan quality gate adalah exception khusus yang tidak pernah di-retry.
- **CONTOH ASURANSI / PROYEK:** ACTUAL scenario_D.json: transient_run inc_20261211T072458_e72dc5 (attempt 1 RETRY → 2 SUCCESS); fatal_run inc_20261211T072500_d59574 FAILED, watermark tetap 2026-07-29 19:51:38+07:00, fact_claim 17.820 → 17.820; rerun inc_20261211T072539_be011c SUCCESS, fact_claim 17.862, watermark 2026-07-30 19:54:16+07:00. Ilustratif: 10.000 klaim, gagal setelah sebagian tertulis; rerun tanpa proteksi menyisipkan sebagian dua kali. Proyek mencegahnya: staging delete-then-insert per run_id, warehouse UPSERT dengan guard source_updated_at, publish dalam satu transaksi. Test proyek: test_incremental_rerun_is_idempotent.
- **KATA KUNCI YANG DITEKANKAN:** Retry without idempotency can create new data quality problems.
- **PERTANYAAN KE PESERTA:** 'Apa yang harus dicek sebelum menekan tombol rerun?' 'Kenapa retry tanpa idempotency bisa menggandakan baris?'
- **MISKONSEPSI UMUM:** 'Rerun = klik retry di Airflow.' Klik 'clear' pada task memakai run_id yang sama; rerun di LAB M4.6 adalah run baru via step05_incremental_load.py. 'Retry menyelesaikan semua kegagalan.'
- **TRANSISI:** Berapa lama sebenarnya jeda retry? Angka nyata dari code.
- **DURASI:** 2,5 menit

### Slide 30 — Failure, kept watermark, safe rerun — scenario D
_H. Incident Prevention & Recovery · CORE · baseline #30 · 2,5 menit_

- **TUJUAN:** Peserta memahami penanganan watermark yang aman.
- **KONSEP UTAMA & YANG DIJELASKAN:** Ingat M1: watermark adalah penanda sampai mana data sudah diproses. Jika watermark maju padahal publish gagal, data periode itu tidak akan pernah diambil lagi (hilang). Karena itu proyek hanya mengusulkan watermark saat extract, lalu mengkomitnya setelah publish DAN rekonsiliasi berhasil.
- **CONTOH ASURANSI / PROYEK:** Bukti skenario D (scenario_D.json, 2026-12-11): watermark tetap 2026-07-29 19:51:38+07:00 dan fact_claim tetap 17.820 setelah publish gagal; rerun mengekstrak ulang perubahan yang tertahan dan mempublikasikannya tepat sekali (claims 83 = 1 karantina + 82 publish; fact_claim 17.862; watermark 2026-07-30 19:54:16+07:00). LAB M4.6 mereproduksi ini dengan --inject fatal:warehouse_publish.
- **KATA KUNCI YANG DITEKANKAN:** The checkpoint advances only after required processing and publication succeed.
- **PERTANYAAN KE PESERTA:** 'Ekstraksi sukses tetapi rekonsiliasi gagal — watermark boleh maju?'
- **MISKONSEPSI UMUM:** 'Watermark boleh maju bila ekstraksi sukses.'
- **TRANSISI:** Dependensi menentukan apa yang berjalan setelah kegagalan.
- **DURASI:** 2,5 menit

### Slide 31 — Failure path and safe recovery
_H. Incident Prevention & Recovery · CORE · baseline #31–32 · 3,5 menit_

- **TUJUAN:** Peserta paham peran dependency management. Peserta memahami alur insiden dan pemulihan yang memulihkan integritas data.
- **KONSEP UTAMA & YANG DIJELASKAN:** Airflow mengatur dependensi upstream/downstream, retry, task yang di-skip, dan publikasi yang terkontrol. Jika validasi gagal, branch mengarahkan ke jalur blokir, sehingga publish tidak pernah berjalan. Triage: tentukan severity, sistem terdampak, respons. Investigate: metrics, log, hasil validasi, dependensi. Contain: hentikan dampak (misal blokir publikasi). Recover: proses ulang dengan aman. Validate: pastikan pipeline dan data benar. Improve: perbaiki penyebab dan cegah terulang.
- **ALASAN FUNDAMENTAL:** Masalah umum: jalur penanganan kegagalan sukses, lalu DAG terlihat 'hijau' padahal data tidak terpublikasi. Proyek mencegahnya: task mark_run_failed/blocked sengaja keluar dengan kode non-zero agar status DAG jujur.
- **MEKANISME TEKNIS:** RCA: bedakan gejala (dashboard basi), kegagalan langsung (publish tidak selesai), faktor kontribusi (timeout upstream), dan akar masalah (resource database/konektivitas — harus diverifikasi). Penjelasan AI bukan akar masalah yang terkonfirmasi.
- **CONTOH ASURANSI / PROYEK:** Screenshot grid: kolom terakhir menunjukkan run 'dag4_technical_failure' — task gagal (merah), jalur failure (incident_on_failure → … → mark_run_failed) berjalan. Detail AI di DAG dibahas di M5. Runbook proyek: PipelineRunFailed → cek dashboard, monitoring.task_runs, log JSONL, diagnosis LLM; perbaiki penyebab; JANGAN commit watermark manual; jalankan run baru. Detail insiden disimpan di PostgreSQL (bukan label Prometheus).
- **KATA KUNCI YANG DITEKANKAN:** Restarting a job is not recovery. Recovery restores data integrity and business readiness.
- **PERTANYAAN KE PESERTA:** 'Kenapa jalur kegagalan sengaja exit 1?' 'Kapan sebuah alert berubah menjadi incident?'
- **MISKONSEPSI UMUM:** 'DAG hijau = data terbit.' 'Restart job = recovery.'
- **TRANSISI:** Cek pemahaman retry, recovery, dan rekonsiliasi.
- **DURASI:** 3,5 menit

### Slide 32 — AI helps investigate; controls stay essential
_I. AI for Reliability · CORE · baseline #33 · 3,5 menit_

- **TUJUAN:** Peserta tahu di mana AI memberi nilai dan batasnya.
- **KONSEP UTAMA & YANG DIJELASKAN:** AI melengkapi kontrol, tidak menggantikannya. Yang benar-benar ada di proyek: (1) deteksi anomali batch dari M3 yang flag-nya diekspor ke Prometheus dan memicu alert AbnormalBatchVolume; (2) diagnosis insiden oleh LLM pada evidence tersanitasi, output JSON tervalidasi, injeksi prompt di log terdeteksi dan dinetralkan, keputusan tetap di human review. Yang TIDAK ada: model anomali operasional (durasi/retry) dan prediksi kegagalan.
- **ALASAN FUNDAMENTAL:** Mendeteksi perilaku tidak biasa tidak sama dengan memprediksi kapan pipeline gagal. Klaim prediksi butuh pengembangan dan validasi model tersendiri.
- **CONTOH ASURANSI / PROYEK:** Skenario D: LLM menyimpulkan kegagalan publish 'appears to be an access or configuration issue rather than a blocking data-quality rule' — itu hipotesis berbasis evidence, bukan akar masalah terverifikasi. Detail integrasi LLM di M5.
- **KATA KUNCI YANG DITEKANKAN:** AI can improve detection and investigation, but reliable engineering controls remain essential.
- **PERTANYAAN KE PESERTA:** 'Apakah flag anomali berarti data salah?'
- **MISKONSEPSI UMUM:** 'AI memprediksi kegagalan.'
- **TRANSISI:** Semua digabung: arsitektur terintegrasi dan empat skenario.
- **DURASI:** 3,5 menit

### Slide 33 — Four tested scenarios, end to end
_K. Integrated Case · CORE · baseline #34 · 2 menit_

- **TUJUAN:** Peserta melihat semua komponen bekerja bersama.
- **KONSEP UTAMA & YANG DIJELASKAN:** Bedakan lima aliran: data bisnis, orkestrasi, metrik, alert, investigasi. Lalu telusuri skenario.
- **CONTOH ASURANSI / PROYEK:** Skenario A–D semua memenuhi ekspektasinya (4/4, 9/9, 8/8, 10/10; scenario_summary.md, eksekusi 2026-12-11). A: 87 klaim, 0 karantina, 87 publish. C: lonjakan 116 vs baseline 36 dan batch kosong 0 vs baseline 34,5 — keduanya ditandai robust_seasonal (pending review), run tidak diblokir. Durasi abnormal: rule ada (300 s) tetapi tidak dieksekusi.
- **PERTANYAAN KE PESERTA:** 'Skenario mana yang paling mirip dengan masalah di tempat kerja Anda?'
- **MISKONSEPSI UMUM:** 'Satu skenario sukses cukup sebagai bukti.'
- **TRANSISI:** Sekarang Anda menjalankannya: praktik terpandu.
- **DURASI:** 2 menit

### Slide 34 — Knowledge check — six questions
_K. Integrated Case · CORE · baru (gabungan 4 knowledge check) · 5 menit_

- **TUJUAN:** Mengecek pemahaman inti M4 sebelum praktik: freshness vs durasi, timing alert, persistent service, retry vs rerun, rumus rekonsiliasi, watermark.
- **KONSEP UTAMA & YANG DIJELASKAN:** Beri 2–3 menit diskusi berpasangan, lalu minta 2–3 jawaban lisan. Jawaban dan pembahasan ada di M4_Trainer_Teaching_Guide.md §9 (trainer only, tidak ikut paket peserta). Pertanyaan tambahan (kosakata, NO_RETRY, backoff, Grafana mati) juga ada di sana.
- **PERTANYAAN KE PESERTA:** Gunakan enam pertanyaan di slide; minta satu peserta menghitung Q5 di papan.
- **MISKONSEPSI UMUM:** 'Run cepat berarti data segar.' Durasi dan freshness adalah dua sinyal berbeda.
- **TRANSISI:** Sekarang praktik: query, alert, gagal, pulih.
- **DURASI:** 5 menit

### Slide 35 — Guided practice (26 min): query, alert, fail, recover
_L. Guided Practice · CORE · baseline #35 · 26 menit_

- **TUJUAN:** Praktik terpandu yang realistis.
- **KONSEP UTAMA & YANG DIJELASKAN:** LAB.md dirancang 60–75 menit; di kelas tersedia 26 menit di slide ini (Demo 2–4 sudah dibawakan di bagian teori). Jalur Inti (semua OS): M4.2, M4.3, M4.6. Jalur Lengkap (exporter/Prometheus/Grafana native): M4.5 — trainer mendemokan bila peserta tidak bisa menjalankan. Perintah persis ada di LAB.md dan di M4_Trainer_Teaching_Guide.md §4.
- **MEKANISME TEKNIS:** Perintah terverifikasi (LAB.md): python 17_Praktikum/jalankan_sql.py 17_Praktikum/M4_Pipeline_Reliability/latihan/m4_q2_top_dq_rules.sql --tampil; python 17_Praktikum/cek.py M4; bash 13_Infrastructure/native/observability.sh start | status; python 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py; curl -X POST http://127.0.0.1:9090/-/reload; python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject fatal:warehouse_publish; python 04_Data_Engineering_Fundamentals/step05_incremental_load.py.
- **CONTOH ASURANSI / PROYEK:** Expected output menurut LAB.md: top DQ rules didominasi referential integrity (*_EXISTS); run 1 FAILED dengan before.fact_claim_rows = after.fact_claim_rows; rerun SUCCESS dan fact_claim bertambah sekali; PipelineRunFailed firing dalam ±30 detik (Jalur Lengkap). Demo 2–4 sudah ditunjukkan di bagian teori; menit 12–16 dipakai untuk M4.5 (memuat rule).
- **KATA KUNCI YANG DITEKANKAN:** Jangan menampilkan folder kunci/ atau file .env. Grafana dibuka dalam mode viewer.
- **PERTANYAAN KE PESERTA:** 'Siapa yang sudah melihat PipelineRunFailed firing di Prometheus Anda?'
- **MISKONSEPSI UMUM:** 'Jalur Lengkap wajib untuk semua peserta.'
- **TRANSISI:** Output resmi: Monitoring Dashboard Concept.
- **DURASI:** 26 menit

### Slide 36 — Monitoring Dashboard Concept: the module output
_M. Monitoring Dashboard Concept · CORE · baseline #36 · 3 menit_

- **TUJUAN:** Peserta tahu bentuk output resmi dan bisa mengadaptasinya.
- **KONSEP UTAMA & YANG DIJELASKAN:** Konsep dashboard dimulai dari tujuan dan pengguna, lalu pertanyaan operasional, katalog metrik, tata letak lima area, matriks alert, dan arsitektur. Contoh lengkap berbasis proyek ada di M4_Monitoring_Dashboard_Concept.md dan katalog metrik di M4_Monitoring_Metric_Catalog.md. Lembar kerja peserta: latihan/m4_dashboard_konsep.md (cek.py M4).
- **KATA KUNCI YANG DITEKANKAN:** Ambang ilustratif harus diberi label ilustratif; ambang proyek (300 s, 26 jam, 0,1) adalah konfigurasi pelatihan.
- **PERTANYAAN KE PESERTA:** 'Panel mana yang akan Anda buang dari 5 dashboard bawaan, dan kenapa?'
- **MISKONSEPSI UMUM:** 'Semua metrik harus jadi alert.'
- **TRANSISI:** Ringkasan, knowledge check, dan penutup Hari 1.
- **DURASI:** 3 menit

### Slide 37 — Monitor. Detect. Alert. Prevent. Recover.
_N. Summary · CORE · baseline #37 · 3,5 menit_

- **TUJUAN:** Merangkum, menguji pemahaman, dan menutup Hari 1.
- **KONSEP UTAMA & YANG DIJELASKAN:** Ulangi lima kemampuan dalam satu kalimat masing-masing, lalu tutup Hari 1. Knowledge check sudah dilakukan sebelum praktik; bila waktu tersisa, minta peserta menyebut satu metrik dan satu alert yang akan mereka pakai di tim.
- **PERTANYAAN KE PESERTA:** 'Metrik apa yang pertama kali Anda pasang untuk pipeline tim Anda?'
- **TRANSISI:** Hari 1: M1 menunjukkan bagaimana data mengalir; M2 bagaimana AI membantu SQL; M3 bagaimana kualitas data dilindungi; M4 bagaimana pipeline dimonitor dan dijaga andal. Kita sekarang bisa membangun, memvalidasi, dan memonitor pipeline. Pertanyaan Hari 2: bagaimana AI menjadi komponen yang dieksekusi di dalam workflow enterprise otomatis? → M5 — AI in Data Pipeline & Workflow.
- **DURASI:** 3,5 menit

### Slide 38 — References
_References · OPTIONAL_REFERENCE · baseline #38 · 0 menit_

- **TUJUAN:** Sumber yang bisa diverifikasi.
- **KONSEP UTAMA & YANG DIJELASKAN:** Referensi eksternal diperiksa 3 Desember 2026. Tidak perlu dibacakan.
- **PERTANYAAN KE PESERTA:** —
- **TRANSISI:** —
- **DURASI:** 0 menit
