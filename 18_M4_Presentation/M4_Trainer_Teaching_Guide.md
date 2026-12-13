# M4 — Pipeline Reliability · Panduan Mengajar Trainer

Modul: Day 1 · M4 · 14.45–17.00 (135 menit) · Applied AI Enterprise Training Program — AI for Data Engineering · MSIG Life × MAXY Academy
Deck: `M4_Pipeline_Reliability_MSIG.pptx` (59 slide, English) dan `M4_Pipeline_Reliability_MSIG_ID.pptx` (teks slide Bahasa Indonesia, layout dan nomor slide identik). Speaker notes identik dengan bagian 10 dokumen ini.

> **TRAINER ONLY.** Dokumen ini tidak ikut paket peserta karena memuat jawaban knowledge check (§9) dan kunci latihan (§4). Semua data, skenario, metrik, ambang, dan screenshot berasal dari proyek pelatihan SINTETIS. Jangan membuka `.env`, folder `kunci/`, atau `02_Synthetic_Data/trainer_only/` di proyektor. Grafana dibuka dalam mode viewer anonim.

## 1. Prinsip mengajar

**"You cannot reliably operate a pipeline that you cannot observe."**

Jangan membuka modul dengan Prometheus atau Grafana. Urutan wajib: dampak bisnis → definisi reliability → apa yang dimonitor → bagaimana metrik dihasilkan → bagaimana dikumpulkan dan disimpan (Prometheus) → bagaimana divisualisasikan (Grafana) → deteksi → alert → pencegahan → pemulihan → peningkatan. AI dibahas paling akhir sebagai peningkatan, bukan pengganti kontrol rekayasa.

Pembeda yang harus selalu jelas: konsep fundamental · contoh ilustratif (badge ILLUSTRATIVE) · implementasi yang ada · hasil eksekusi tervalidasi (EXECUTED) · konsep yang tidak diimplementasikan (CONCEPT ONLY).


## 2. Alur cerita lengkap

1. **Introduction** (slide 1–3): pertanyaan sentral, rencana 135 menit, empat tujuan belajar dan posisi M4 dalam pipeline (IPO strip).
2. **A. Business Context** (slide 4–5): kualitas data ≠ reliability; skenario claims mart basi; tujuh pertanyaan reliability.
3. **B. Reliability Fundamentals** (slide 6–13): definisi, lima kategori kegagalan, SLI/SLO/SLA; kosakata (2 slide); perbandingan duration SLA vs task timeout dan freshness vs durasi (timeline); knowledge check 1.
4. **C. Monitoring & Observability** (slide 14–17): monitoring vs observability; metrics/logs/traces; baris log nyata 11_scenarios_run1.log; tiga lapisan monitoring.
5. **D. What To Monitor** (slide 18–22): kebutuhan dulu; enam kategori metrik (31 family); definisi metrik; rumus reconcile() dari kode + bukti 17.191 − 374 − 151 = 16.666; checkpoint.
6. **E. Time Series & Prometheus** (slide 23–32): pertanyaan pembuka 'bagaimana tahu pipeline sehat tanpa menatap terminal?'; arsitektur IPO pipeline → monitoring.* → exporter → Prometheus → Grafana → alert; timeline 15 + 15 + 30 s; persistent service ≠ pipeline per batch (Lifecycle E); time series; exporter; anatomi metrik; Demo 2 (/metrics); Prometheus; Demo 3 (Prometheus UI).
7. **F. Grafana & Dashboards** (slide 33–38): peran tool; query → panel → dashboard; lima dashboard; membaca dashboard nyata; Demo 4 (panel Grafana); knowledge check 2.
8. **G. Alerting** (slide 39–43): metric vs alert (timeline); anatomi rule (contoh `for: 1m` ExporterDatabaseDown); enam jenis kondisi; siklus alert dan yang tidak di-deploy; alert fatigue.
9. **H. Incident Prevention & Recovery** (slide 44–53): leading vs lagging; kontrol pencegahan; retry + idempotency; backoff dengan nilai nyata; NO_RETRY; retry vs rerun; watermark (skenario D); DAG; insiden dan RCA; knowledge check 3.
10. **I. AI For Reliability** (slide 54–54): yang diimplementasikan vs konsep; batas AI.
11. **K. Integrated Case** (slide 55–55): empat skenario teruji (A–D) + durasi abnormal (konsep).
12. **L. Guided Practice** (slide 56–56): blok praktik 32 menit (26 menit di slide 56 + Demo 2–4 yang sudah dibawakan).
13. **M. Monitoring Dashboard Concept** (slide 57–57): output resmi modul.
14. **N. Summary** (slide 58–58): ringkasan, knowledge check penutup, jembatan ke M5.
15. **References** (slide 59–59): referensi (opsional, 0 menit).

## 3. Alokasi waktu

| Bagian | Slide | Menit |
|---|---|---:|
| Introduction | 1–3 | 2,5 |
| A. Business Context | 4–5 | 3 |
| B. Reliability Fundamentals | 6–13 | 12 |
| C. Monitoring & Observability | 14–17 | 7,5 |
| D. What To Monitor | 18–22 | 10,5 |
| E. Time Series & Prometheus | 23–32 | 23 |
| F. Grafana & Dashboards | 33–38 | 10,5 |
| G. Alerting | 39–43 | 9 |
| H. Incident Prevention & Recovery | 44–53 | 18 |
| I. AI For Reliability | 54 | 4 |
| K. Integrated Case | 55 | 2 |
| L. Guided Practice | 56 | 26 |
| M. Monitoring Dashboard Concept | 57 | 3 |
| N. Summary | 58 | 4 |
| References | 59 | 0 |
| **Total** | | **135** |

Menit per slide ada di §10 dan di baris DURASI pada speaker notes. Jika terlambat: ringkas slide 17 (lapisan monitoring) dan 27 (time series) menjadi satu kalimat; pada praktik jalankan hanya Jalur Inti (Langkah 1, 2, 5); Demo 2–4 bisa diganti screenshot di slide 31, 36, 42.

## 4. Panduan demonstrasi dan praktik (blok 32 menit)

Demo 2 (slide 30), Demo 3 (slide 32), dan Demo 4 (slide 37) dibawakan di bagian teori (total 7,5 menit). Slide 56 memakai 26 menit sisanya.

| Menit | Aktivitas | Siapa | Perintah / file (terverifikasi di LAB.md) | Yang ditunjukkan (EXPECTED OUTPUT) |
|---|---|---|---|---|
| 0–8 | Demo 1 + Latihan M4.2 · SQL monitoring | Trainer → peserta | `python 17_Praktikum/jalankan_sql.py 17_Praktikum/M4_Pipeline_Reliability/latihan/m4_q2_top_dq_rules.sql --tampil` (juga m4_q1_success_rate.sql, m4_q3_freshness.sql) | rule DQ teratas didominasi referential integrity (*_EXISTS); angka persis bergantung pada data lokal |
| 8–14 | Latihan M4.3 · alert rule | Peserta | lengkapi rule `StaleWarehouseData` di `latihan/m4_alert_rule.yml`; `python 17_Praktikum/cek.py M4` | **Kunci (trainer only):** `msig_watermark_age_seconds > 26*3600`, `for: 10m`, severity warning |
| 14–20 | Latihan M4.5 · muat rule (Demo 2–4 sudah ditunjukkan) | Trainer (Jalur Lengkap) | `bash 13_Infrastructure/native/observability.sh start` / `status`; `python 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py`; salin rule ke `13_Infrastructure/prometheus/praktikum_rules.yml`; `curl -X POST http://127.0.0.1:9090/-/reload` | 31 family di /metrics, target UP, rule praktikum muncul di /alerts |
| 20–28 | Demo 5 · gagal dan pulih (Latihan M4.6) | Semua | `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject fatal:warehouse_publish` lalu tanpa flag | run FAILED; fact_claim sebelum = sesudah; watermark tidak maju; PipelineRunFailed firing dalam ±30 detik (Jalur Lengkap); rerun SUCCESS, fact_claim bertambah sekali, alert hilang setelah scrape+evaluasi berikutnya |
| 28–32 | Latihan M4.4 dimulai + Demo 6 | Peserta + trainer | `latihan/m4_dashboard_konsep.md` | flag anomali di dashboard 3; konsep 5 panel diselesaikan setelah kelas |

Catatan: angka lama di versi sebelumnya (ASM_CLAIM_EXISTS 357; fact_claim 16.743 → 16.774) tidak lagi ada di LAB.md dan dihapus. Bukti skenario D terbaru (2026-12-11): fact_claim 17.820 → 17.820 saat gagal, 17.862 setelah rerun.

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
- LAB.md 60–75 menit vs slot praktik 32 menit.


## 9. Pertanyaan knowledge check dan jawaban (TRAINER ONLY)

### Knowledge check 1 — slide 13 (istilah reliability)
1. **Run 45 s tetapi claims mart menampilkan data dua hari lalu — duration SLA atau freshness?** Freshness. Durasi 45 s jauh di bawah `duration_sla_seconds` 300, jadi duration SLA diam. Yang menangkap adalah freshness: alert `FreshnessLag` (`msig_watermark_source_lag_seconds > 93600`, yaitu 26 h = `freshness_sla_hours`). Run cepat tidak berarti data segar (mis. sumber berhenti mengirim, atau watermark tidak maju).
2. **Attempt task mencapai 600 s — apa yang terjadi di `run_task()`? Apakah duration SLA 300 s menghentikan run?** `time_limit(600)` (SIGALRM) memunculkan `TaskTimeout`; `_is_transient` menganggapnya transient → RETRY bila masih attempt 1 atau 2 (tunggu 0,5–1,5 s lalu 1–3 s), attempt 3 → FAILED. Duration SLA 300 s tidak menghentikan apa pun: exporter hanya menyalakan flag `msig_pipeline_duration_sla_violation` → alert `PipelineDurationSLAViolated` (warning). SLA mengukur, timeout menghentikan.
3. **Mengapa "script jalan tanpa error" belum bukti pipeline reliable?** Tanpa error ≠ lengkap, tepat waktu, dan terpublikasi. Butuh bukti: status run, rekonsiliasi PASS, freshness, quality gate, dan jejak (log/run_id) yang bisa diinvestigasi.
4. **Istilah "menjalankan batch yang sama lagi tidak menambah duplikat" dan implementasinya?** Idempotency: staging delete-then-insert per run_id, warehouse UPSERT dengan guard `source_updated_at`, publish satu transaksi (role msig_publisher); diuji `test_incremental_rerun_is_idempotent`.

### Knowledge check 2 — slide 38 (arsitektur monitoring)
1. **Mengapa Prometheus tidak di-start ulang tiap run pipeline?** Prometheus adalah persistent service (EXECUTION_LIFECYCLES.md Lifecycle E): ia harus terus scrape, menyimpan riwayat, dan mengevaluasi rule setiap 15 s, juga di antara run. Pipeline adalah proses per batch (Lifecycle D). Start/stop per run memutus riwayat dan membuat alert tidak dievaluasi saat paling dibutuhkan.
2. **Run berakhir FAILED pukul 10:00:00 — kapan PipelineRunFailed firing?** Paling lambat sekitar 10:00:30: hingga 15 s sampai scrape berikutnya membaca status baru dari exporter + hingga 15 s sampai evaluasi rule berikutnya; rule tanpa `for`, jadi langsung firing (tanpa pending). Panel Grafana bisa baru berubah sampai ±45 s (refresh 30 s). Bukti: alert_firing_history.json (PipelineRunFailed firing 07:38:18–07:43:03 UTC).
3. **Siapa yang menghasilkan nilai `msig_pipeline_last_run_success`?** Pipeline hanya menulis status run ke `monitoring.pipeline_runs`. Exporter (`PipelineCollector` di `msig_de/exporter.py`) menghitung nilai saat setiap scrape (SELECT run selesai terakhir sebagai `msig_monitoring_viewer`). Prometheus hanya mengambil dan menyimpan.
4. **Mengapa Prometheus tidak bisa scrape proses task langsung?** Model pull butuh endpoint HTTP yang hidup saat scrape; task batch berumur detik dan sudah selesai. Karena itu state ditulis ke PostgreSQL dan dibaca exporter persisten (Pushgateway tidak dipakai).
5. **Grafana dimatikan semalam — apakah pipeline atau alert Prometheus berhenti?** Tidak. Grafana hanya visualisasi. Pipeline, exporter, Prometheus, dan evaluasi rule tetap jalan; alert tetap terlihat di /alerts Prometheus. Yang hilang hanya tampilan dashboard.

### Knowledge check 3 — slide 53 (retry, recovery, reconciliation)
1. **Retry vs rerun + bukti skenario D.** Retry = otomatis di dalam `run_task()`, run_id sama, attempt + 1, hanya untuk error transient: `inc_20261211T072458_e72dc5` attempt 1 RETRY → attempt 2 SUCCESS. Rerun = run baru setelah penyebab diperbaiki: `inc_20261211T072500_d59574` FAILED (permission denied pada warehouse_publish) → `inc_20261211T072539_be011c` SUCCESS, watermark 2026-07-30 19:54:16+07:00.
2. **Mengapa warehouse_publish dan commit_watermark hanya satu attempt?** Keduanya mengubah state yang dibaca orang/run berikutnya (fakta warehouse, posisi watermark). Kegagalan di sini harus didiagnosis dulu; retry otomatis berisiko menulis ulang atau memajukan watermark sebelum penyebab jelas. Masuk `NO_RETRY` (pipeline.py) dan `NO_RETRY_TASKS` → retries=0 (Airflow); keduanya dijaga sama oleh `test_no_retry_sets_in_sync`.
3. **3 attempts, base 1 s, cap 8 s — total tunggu terlama?** 4,5 s: setelah attempt 1 maks 1 s × 1,5 = 1,5 s; setelah attempt 2 maks 2 s × 1,5 = 3 s; setelah attempt 3 tidak menunggu (FAILED). Cap 8 s tidak pernah tercapai dengan 3 attempt.
4. **Claims staged 17.191, quarantined 374, dups 151 — berapa harus published untuk PASS?** 17.191 − 374 − 151 = 16.666. Bukti step04_full_load_stdout.json: published 16.666, selisih amount 0 → PASS. Syarat lain: jumlah PK distinct raw = staged dan |selisih amount| < 0,01.
5. **Satu metrik ekspor tanpa alert rule — masalah?** Contoh: `msig_pipeline_running_runs` atau `msig_task_retries_total`. Tidak otomatis masalah: metrik untuk konteks/diagnosis, alert hanya untuk kondisi yang butuh tindakan manusia. Diskusikan: `running_runs` > 0 terlalu lama bisa jadi kandidat rule "run macet" (lihat screenshot 'Runs in progress = 1').

### Knowledge check penutup — slide 58
1. **Data mentah vs metrik monitoring?** Data mentah = record bisnis (klaim, polis, nasabah) di sumber/warehouse; metrik = angka operasional tentang proses (jumlah baris, durasi, rate, status) tanpa data pribadi.
2. **Kenapa tetap monitoring walau rule DQ lolos?** Rule DQ menilai isi data; reliability menilai apakah proses mengantar data lengkap dan tepat waktu — pipeline bisa gagal, terlambat, atau berhenti walau data benar.
3. **Prometheus vs Grafana?** Prometheus mengumpulkan, menyimpan, meng-query metrik dan mengevaluasi rule; Grafana memvisualisasikan data dari berbagai data source.
4. **Kenapa retry bisa menggandakan data?** Jika task gagal setelah menulis sebagian lalu diulang tanpa unique key/UPSERT/transaksi, baris yang sudah tertulis disisipkan lagi.
5. **Kenapa watermark tidak boleh maju setelah batch gagal?** Run berikutnya akan mulai setelah periode yang gagal, sehingga perubahan itu tidak pernah diproses lagi (data hilang).

### Pertanyaan diskusi di slide/notes (jawaban dipindahkan dari speaker notes)
- **Slide 40 — 'Apa yang berubah bila rule diberi `for: 5m`?'** Kondisi harus bertahan 5 menit (state pending) sebelum firing: mengurangi alarm dari fluktuasi sesaat, tetapi menunda deteksi 5 menit.
- **Slide 43 — alert mana yang boleh membangunkan orang jam 02.00?** Yang mengancam tenggat atau integritas data (PipelineRunFailed, ReconciliationFailed, ExporterDatabaseDown); lainnya cukup jam kerja (HighDuplicateRate, AbnormalBatchVolume).
- **Slide 50 — ekstraksi sukses tetapi rekonsiliasi gagal: watermark boleh maju?** Tidak. `commit_watermark` mensyaratkan warehouse_publish DAN reconciliation SUCCESS; diuji `test_watermark_commit_refused_without_reconciliation`.
- **Slide 54 — kapan cukup threshold statistik tanpa ML?** Saat indikatornya sedikit, pola stabil, dan butuh interpretabilitas (bukti M3: robust seasonal > Isolation Forest).
- (Bonus) **Monitoring vs alerting?** Monitoring merekam dan menampilkan; alerting memberi tahu saat kondisi membutuhkan tindakan.
- (Bonus) **Apa yang divalidasi setelah recovery?** Jumlah baris (rekonsiliasi), total finansial, hasil quality check, freshness, lalu perbarui catatan insiden.

---

## 10. Penjelasan per slide (sama dengan speaker notes)

### Slide 1 — M4 — Pipeline Reliability
_Introduction · CORE · lama #1 · 0,5 menit_

- **TUJUAN:** Membuka M4 sebagai modul penutup Hari 1.
- **KONSEP UTAMA & YANG DIJELASKAN:** M3 memastikan data bisa dipercaya. Tetapi kontrol kualitas itu harus berjalan setiap kali pipeline berjalan, tepat waktu, dan bisa pulih jika gagal. M4 menjawab: bagaimana pipeline beroperasi andal, mendeteksi masalah lebih awal, dan pulih dengan aman? Prinsip modul: 'You cannot reliably operate a pipeline that you cannot observe.'
- **KATA KUNCI YANG DITEKANKAN:** Semua data, skenario, metrik, dan screenshot berasal dari proyek pelatihan SINTETIS, bukan sistem produksi MSIG Life.
- **PERTANYAAN KE PESERTA:** 'Apa yang terakhir kali membuat Anda tidak percaya pada laporan pagi?'
- **TRANSISI:** Mari lihat pertanyaan sentral dan rencana 135 menit.
- **DURASI:** 0,5 menit

### Slide 2 — How do we keep a pipeline reliable — and prove it?
_Introduction · CORE · lama #2 · 1 menit_

- **TUJUAN:** Peserta paham arah modul dan output resmi.
- **KONSEP UTAMA & YANG DIJELASKAN:** Silabus resmi tiga butir: monitoring, alerting, incident prevention. Konsep pendukung — observability, metrics, SLI/SLO/SLA, incident management, retry, recovery, AI-assisted monitoring — hanya dipakai untuk mendukung tiga butir itu. Lima kemampuan yang menjadi kerangka: Monitor (tahu apa yang terjadi), Detect (mengenali kegagalan dan perilaku tidak biasa), Alert (memberi tahu orang/sistem yang tepat), Prevent (mengurangi peluang dan dampak insiden), Recover (memulihkan operasi sambil menjaga konsistensi data). Output resmi: Monitoring Dashboard Concept.
- **CARA MEMBACA VISUAL:** Time bar: konsep ±90 menit, praktik terpandu 35 menit, dashboard concept + ringkasan 10 menit.
- **PERTANYAAN KE PESERTA:** 'Dari lima kemampuan ini, mana yang paling lemah di tim Anda?'
- **TRANSISI:** Apa yang akan bisa Anda lakukan di akhir M4 — dan di mana posisinya dalam pipeline.
- **DURASI:** 1 menit

### Slide 3 — What you will learn — and where M4 sits in the pipeline
_Introduction · CORE · BARU · 1 menit_

- **TUJUAN:** Peserta tahu empat hasil belajar M4 dan posisi M4 dalam pipeline end-to-end.
- **PEMBUKA:** 'Di M1 kita memindahkan data, di M3 kita menjaga kualitasnya. Hari ini: bagaimana kita TAHU bahwa semua itu benar-benar terjadi tepat waktu — tanpa menunggu user bisnis komplain?'
- **KONSEP UTAMA & YANG DIJELASKAN:** Bacakan empat tujuan. Tekankan empat pasangan konsep yang sering tertukar (SLA vs timeout, freshness vs durasi, retry vs rerun, metric vs alert) — masing-masing punya slide perbandingan sendiri.
- **CARA MEMBACA VISUAL:** Strip bawah: bentuk node mengikuti legenda (kotak teal = script Python, silinder = database, kotak hijau tebal = persistent service). Pita kuning menandai fokus M4: publish + rekonsiliasi, tabel monitoring, dan rantai observability.
- **PERTANYAAN KE PESERTA:** 'Siapa yang pernah tahu pipeline gagal justru dari user bisnis?'
- **TRANSISI:** Mulai dari konteks bisnis: kualitas data saja tidak cukup.
- **DURASI:** 1 menit

### Slide 4 — Trustworthy data is not enough — it must arrive reliably
_A. Business Context · CORE · lama #3 · 1 menit_

- **TUJUAN:** Peserta melihat bahwa kualitas data dan reliability adalah dua pertanyaan berbeda.
- **KONSEP UTAMA & YANG DIJELASKAN:** M3 menjawab 'apakah datanya benar?'. M4 menjawab 'apakah prosesnya mengantar data benar secara konsisten dan tepat waktu?'. Tiga kasus: run SUCCESS tetapi data salah (itulah sebabnya ada quality gate); data valid tetapi terlambat (laporan pagi sudah dibuka); pipeline gagal padahal data sumber benar.
- **CONTOH ASURANSI / PROYEK:** Skenario D proyek: semua task sampai quality gate SUCCESS (gate PASS_WITH_WARNINGS), lalu warehouse_publish gagal. Diagnosis LLM membaca evidence 'permission denied for warehouse.fact_claim' — masalah akses/konfigurasi, bukan masalah data.
- **KATA KUNCI YANG DITEKANKAN:** A failed pipeline is not always caused by poor data quality.
- **PERTANYAAN KE PESERTA:** 'Pernahkah run berstatus hijau tetapi angkanya salah?'
- **MISKONSEPSI UMUM:** 'Kalau DQ lolos, pipeline pasti reliable.'
- **TRANSISI:** Seperti apa kegagalan dari sudut pandang bisnis?
- **DURASI:** 1 menit

### Slide 5 — Insurance scenario: the morning claims mart is stale
_A. Business Context · CORE · lama #4 · 2 menit_

- **TUJUAN:** Membangun urgensi dari dampak bisnis, bukan dari tool.
- **KONSEP UTAMA & YANG DIJELASKAN:** Ceritakan skenario ilustratif: data mart analisis klaim harus terbarui setiap pagi. Database sumber sempat tidak tersedia, ekstraksi gagal, staging tidak lengkap, warehouse tidak terbarui, dashboard bisnis menampilkan data kemarin tanpa tanda peringatan. Dampak: laporan klaim terlambat, keputusan manajemen memakai angka lama, rekonsiliasi keuangan tidak lengkap, investigasi bertambah, tenggat operasional terlewat.
- **CONTOH ASURANSI / PROYEK:** Bukti proyek yang mirip: pada skenario D, publish gagal secara sengaja. fact_claim tetap 17.820 baris sebelum dan sesudah (tidak ada data setengah jadi), watermark tidak bergerak (2026-07-29 19:51:38+07:00), lalu rerun berhasil. Data tetap benar — tetapi tanpa monitoring dan alert, bisnis tidak tahu datanya terlambat.
- **KATA KUNCI YANG DITEKANKAN:** Tujuh pertanyaan ini adalah kerangka modul: Monitor menjawab 1, 4; Detect 2, 3; Alert 5; Prevent 6; Recover 7.
- **PERTANYAAN KE PESERTA:** 'Dari tujuh pertanyaan, mana yang paling sulit dijawab tim Anda hari ini?'
- **TRANSISI:** Apa arti 'reliable' sebenarnya?
- **DURASI:** 2 menit

### Slide 6 — Reliability = expected data, on time, within requirements
_B. Reliability Fundamentals · CORE · lama #5 · 1 menit_

- **TUJUAN:** Peserta bisa mendefinisikan reliability dan membedakan istilah terkait.
- **KONSEP UTAMA & YANG DIJELASKAN:** Reliability dievaluasi terhadap kebutuhan bisnis, bukan terhadap 'script berjalan'. Bedakan: availability = sistem bisa dijalankan; reliability = sistem mengantar hasil yang benar tepat waktu secara konsisten; resilience = mampu menyerap gangguan; recoverability = mampu kembali ke kondisi benar; fault tolerance = tetap berjalan walau ada komponen gagal.
- **CONTOH ASURANSI / PROYEK:** Pipeline bisa 'available' tetapi gagal terus (tidak reliable). Sebaliknya, gagal sementara tetapi pulih otomatis tanpa melewati tenggat: skenario D, incremental_extract attempt 1 RETRY lalu attempt 2 SUCCESS — run tetap SUCCESS.
- **KATA KUNCI YANG DITEKANKAN:** A pipeline is not reliable merely because its scripts run.
- **PERTANYAAN KE PESERTA:** 'Pipeline yang gagal sekali lalu pulih tepat waktu: reliable atau tidak?'
- **MISKONSEPSI UMUM:** 'Availability tinggi = reliable.'
- **TRANSISI:** Mengapa pipeline gagal?
- **DURASI:** 1 menit

### Slide 7 — Five failure categories — and each needs a different response
_B. Reliability Fundamentals · CORE · lama #6 · 1 menit_

- **TUJUAN:** Peserta mengklasifikasikan kegagalan sebelum memilih respons.
- **KONSEP UTAMA & YANG DIJELASKAN:** Lima kategori: sumber, pemrosesan, kualitas data, infrastruktur, dependensi. Kategori menentukan respons: error sementara layak di-retry; error deterministik (kolom hilang, logika salah, aturan kritis) harus dihentikan dan diinvestigasi.
- **CONTOH ASURANSI / PROYEK:** Proyek: OperationalError/timeout dianggap transient dan di-retry; kolom kontrak hilang → schema_validation menghentikan run (task ini tidak di-retry); gate FAIL di skenario B → BLOCKED; 'permission denied' saat publish di skenario D → FAILED; exporter tidak bisa membaca DB → alert ExporterDatabaseDown; pada full load evidence, anomaly_inference berjalan tanpa model aktif (NO_ACTIVE_MODEL) — contoh dependensi model.
- **KATA KUNCI YANG DITEKANKAN:** Different failure categories require different responses.
- **PERTANYAAN PESERTA & JAWABAN:** 'Apakah credential salah boleh di-retry?' — Tidak; retry hanya menunda dan bisa mengunci akun. Klasifikasikan sebagai non-retryable.
- **TRANSISI:** Untuk mengelola reliability kita harus mengukurnya: SLI, SLO, SLA.
- **DURASI:** 1 menit

### Slide 8 — SLI, SLO, SLA — measure, target, commit
_B. Reliability Fundamentals · CORE · lama #7 · 1,5 menit_

- **TUJUAN:** Peserta membedakan indikator, target, dan komitmen.
- **KONSEP UTAMA & YANG DIJELASKAN:** SLI adalah ukuran kuantitatif yang didefinisikan teliti. SLO adalah target untuk SLI. SLA adalah perjanjian dengan pengguna yang mencantumkan konsekuensi bila SLO tidak tercapai (Google SRE book). Contoh ilustratif: SLI = persentase hari dataset klaim terpublikasi lengkap sebelum 08.00; SLO = ≥ 99% per kuartal; SLA = komitmen formal ke unit bisnis dengan konsekuensi.
- **MEKANISME TEKNIS:** MTTD = rata-rata selang antara kegagalan mulai dan terdeteksi. MTTR = rata-rata waktu sampai layanan pulih (Recover atau Restore — sepakati definisinya, termasuk titik awal hitungan). Setiap metrik harus punya rumus dan periode pengukuran yang disepakati.
- **CONTOH ASURANSI / PROYEK:** Proyek memakai nama 'SLA' untuk ambang internal: durasi run 300 detik dan freshness 26 jam. Secara konsep ini lebih tepat disebut threshold/SLO internal pelatihan — bukan komitmen MSIG. MTTD/MTTR tidak dihitung otomatis di proyek; bisa diturunkan dari monitoring.incidents (created_at, resolved_at) — konseptual.
- **PERTANYAAN KE PESERTA:** 'Siapa di organisasi Anda yang berhak menetapkan SLO laporan klaim?'
- **MISKONSEPSI UMUM:** 'SLA = target teknis.' SLA adalah komitmen formal; target internal adalah SLO.
- **TRANSISI:** Sebelum mengukur, samakan bahasa: kosakata reliability.
- **DURASI:** 1,5 menit

### Slide 9 — Reliability vocabulary (1/2): from logging to duration SLA
_B. Reliability Fundamentals · CORE · BARU · 1,5 menit_

- **TUJUAN:** Peserta punya definisi sederhana untuk enam istilah pertama sebelum dipakai di slide berikutnya.
- **PEMBUKA:** 'Sebelum masuk Prometheus, kita samakan bahasa dulu.'
- **KONSEP UTAMA & YANG DIJELASKAN:** Baca kolom tengah (definisi awam), lalu kolom kanan (di mana di proyek). Retry dan backoff diatur config pipeline.retry (max_attempts 3, base_delay 1.0, max_delay 8.0). Timeout 600 s dipaksa oleh time_limit() memakai SIGALRM — hanya di POSIX/main thread; di Windows blok berjalan tanpa batas.
- **CONTOH ASURANSI / PROYEK:** Log JSON nyata ditunjukkan di slide 'Logging in code'.
- **PERTANYAAN KE PESERTA:** 'Mana dari enam istilah ini yang menghentikan proses, mana yang hanya mengukur?'
- **MISKONSEPSI UMUM:** 'SLA = timeout.' Tidak: timeout menghentikan satu attempt, SLA hanya diukur setelah run selesai.
- **TRANSISI:** Tujuh istilah berikutnya: dari freshness sampai incident.
- **DURASI:** 1,5 menit

### Slide 10 — Reliability vocabulary (2/2): from freshness to incident
_B. Reliability Fundamentals · CORE · BARU · 1,5 menit_

- **TUJUAN:** Peserta punya definisi sederhana untuk tujuh istilah berikutnya.
- **KONSEP UTAMA & YANG DIJELASKAN:** Freshness = umur data terbaru yang sudah terbit; idempotency = jalankan ulang tanpa duplikat; reconciliation = membuktikan setiap baris staged tercatat (publish/karantina/duplikat); monitoring = mengumpulkan dan memeriksa sinyal yang sudah diketahui; metric = angka bernama sepanjang waktu; alert = rule di atas metric yang meminta manusia bertindak; incident = masalah terkonfirmasi dengan pemilik, bukti, dan keputusan.
- **CONTOH ASURANSI / PROYEK:** 31 metric family diverifikasi live (curl :9108/metrics, 2026-12-13) dan di observability_verification.json. 10 alert rule di alert_rules.yml.
- **PERTANYAAN KE PESERTA:** 'Mana yang dihitung oleh pipeline, mana yang dievaluasi oleh Prometheus?'
- **MISKONSEPSI UMUM:** 'Setiap alert adalah incident.' Tidak — alert adalah sinyal; incident adalah masalah yang sudah dikonfirmasi dan dicatat di monitoring.incidents.
- **TRANSISI:** Pasangan pertama yang sering tertukar: duration SLA vs task timeout.
- **DURASI:** 1,5 menit

### Slide 11 — Duration SLA vs task timeout: one measures, the other stops
_B. Reliability Fundamentals · CORE · BARU · 2 menit_

- **TUJUAN:** Peserta membedakan batas waktu yang DIPAKSA (timeout) dari target yang DIUKUR (duration SLA).
- **PEMBUKA:** 'Kalau SLA 300 detik dan timeout 600 detik, apakah run 420 detik dihentikan?'
- **KONSEP UTAMA & YANG DIJELASKAN:** Timeout berlaku per attempt task: time_limit(600) memasang SIGALRM; bila habis, TaskTimeout dilempar, _is_transient() menganggapnya transient sehingga run_task mencoba lagi bila attempt masih ada. Airflow menambah execution_timeout 10 menit per task. Duration SLA berlaku per run: exporter membandingkan duration_seconds run terakhir dengan 300 dan mengekspor flag 0/1; alert PipelineDurationSLAViolated (warning). Tidak ada yang dihentikan.
- **CARA MEMBACA VISUAL:** Timeline ilustratif: empat task, masing-masing < 600 s, total 420 s. Garis kuning 300 s terlewati (SLA), garis merah 600 s tidak pernah tercapai oleh satu task pun.
- **CONTOH ASURANSI / PROYEK:** Run pelatihan biasanya ±1 detik (incremental) sampai ±46 detik (full load terakhir), jadi alert SLA belum pernah firing di evidence. Angka 420 s ILUSTRATIF.
- **PERTANYAAN KE PESERTA:** 'Kalau satu task macet selamanya, mana yang menyelamatkan kita — SLA atau timeout?'
- **MISKONSEPSI UMUM:** 'Timeout harus lebih kecil dari SLA.' Tidak harus: keduanya mengukur hal berbeda (attempt vs run).
- **TRANSISI:** Pasangan kedua: data yang basi tidak sama dengan run yang lambat.
- **DURASI:** 2 menit

### Slide 12 — Data freshness vs execution duration: old data ≠ slow run
_B. Reliability Fundamentals · CORE · BARU · 2 menit_

- **TUJUAN:** Peserta membedakan freshness (umur data) dari execution duration (lama run).
- **PEMBUKA:** 'Semua run kita selesai dalam 1 menit. Apakah data pasti segar?'
- **KONSEP UTAMA & YANG DIJELASKAN:** Duration = start sampai end satu run (monitoring.pipeline_runs.duration_seconds). Freshness = selisih max(updated_at) source dengan watermark yang sudah di-commit (msig_watermark_source_lag_seconds, ditulis update_metrics), atau now() − committed_at (msig_watermark_age_seconds). Ambang 26 jam = 24 jam jadwal + 2 jam toleransi.
- **CARA MEMBACA VISUAL:** Segitiga = umur data: naik dari 0 setelah run sukses, turun ke 0 saat run sukses berikutnya. Rabu run tidak jalan → segitiga Selasa–Kamis naik sampai 48 jam dan melewati garis merah 26 jam pada Rabu ±04:00, padahal setiap run hanya 1 menit.
- **CONTOH ASURANSI / PROYEK:** ILUSTRATIF. Di evidence, msig_watermark_source_lag_seconds = 0 untuk 4 tabel (observability_verification.json).
- **PERTANYAAN KE PESERTA:** 'Alert mana yang menangkap kasus Rabu: PipelineDurationSLAViolated atau FreshnessLag?'
- **MISKONSEPSI UMUM:** 'Pipeline cepat = data segar.' Run yang tidak pernah berjalan punya durasi nol dan data yang makin basi.
- **TRANSISI:** Cek pemahaman singkat sebelum masuk monitoring.
- **DURASI:** 2 menit

### Slide 13 — Knowledge check 1 — reliability terms
_B. Reliability Fundamentals · CORE · BARU · 1,5 menit_

- **TUJUAN:** Mengecek pemahaman istilah dan dua perbandingan pertama.
- **KONSEP UTAMA & YANG DIJELASKAN:** Beri 2 menit diskusi berpasangan, lalu minta 2–3 jawaban. Jawaban dan pembahasan ada di M4_Trainer_Teaching_Guide.md §9 (tidak ditampilkan ke peserta).
- **TRANSISI:** Monitoring vs observability: apa bedanya?
- **DURASI:** 1,5 menit

### Slide 14 — Monitoring tracks the known; observability explains the unknown
_C. Monitoring & Observability · CORE · lama #8 · 2,5 menit_

- **TUJUAN:** Peserta membedakan monitoring dan observability.
- **KONSEP UTAMA & YANG DIJELASKAN:** Monitoring menjawab pertanyaan yang sudah kita ketahui sebelumnya (apakah run sukses, berapa lama, berapa baris). Observability adalah kemampuan menyelidiki pertanyaan baru yang belum terpikirkan, memakai bukti yang tersedia (metrics, log, run history). Contoh: dashboard memberi tahu run gagal (monitoring); log terstruktur + task_runs + run_id memungkinkan kita menemukan bahwa penyebabnya 'permission denied' (observability).
- **CARA MEMBACA VISUAL:** Loop umpan balik: eksekusi menghasilkan telemetry, dimonitor, terdeteksi, menjadi alert, diinvestigasi, dipulihkan, lalu diperbaiki agar tidak terulang.
- **KATA KUNCI YANG DITEKANKAN:** Monitoring should be actionable — a metric nobody acts on is noise.
- **PERTANYAAN KE PESERTA:** 'Contoh pertanyaan yang tidak bisa dijawab dashboard Anda hari ini?'
- **MISKONSEPSI UMUM:** 'Punya dashboard berarti sudah observable.'
- **TRANSISI:** Bukti apa yang kita punya? Metrics, logs, traces.
- **DURASI:** 2,5 menit

### Slide 15 — Metrics, logs and traces answer different questions
_C. Monitoring & Observability · CORE · lama #9 · 2,5 menit_

- **TUJUAN:** Peserta tahu kapan memakai metric, log, atau trace.
- **KONSEP UTAMA & YANG DIJELASKAN:** Metric menjawab 'berapa / seberapa sering / tren'. Log menjawab 'apa yang terjadi tepat di titik itu'. Trace menjawab 'lewat komponen mana saja satu permintaan berjalan'. OpenTelemetry mendefinisikan trace sebagai jalur permintaan, metric sebagai pengukuran saat runtime, log sebagai catatan peristiwa.
- **CONTOH ASURANSI / PROYEK:** Proyek: metric tersimpan di monitoring.metrics dan diekspos ke Prometheus; log JSON tersanitasi (tidak ada email/NIK/API key — dicek governance). Contoh log nyata dari full load: '{"task_id": "quality_gate", "status": "SUCCESS", "message": "Task quality_gate succeeded in 2.71s", "data": {"decision": "PASS_WITH_WARNINGS", ...}}'. Tracing terdistribusi tidak diimplementasikan; korelasi dilakukan dengan run_id dan riwayat task.
- **KATA KUNCI YANG DITEKANKAN:** Do not call Airflow task history 'distributed tracing'.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa error detail tidak disimpan di Prometheus?' — Prometheus untuk angka; teks error dan payload di log/PostgreSQL.
- **TRANSISI:** Bagaimana log dibuat di code proyek?
- **DURASI:** 2,5 menit

### Slide 16 — Logging in code: one sanitized JSON line per event
_C. Monitoring & Observability · CORE · BARU · 1,5 menit_

- **TUJUAN:** Peserta melihat bagaimana log terstruktur dibuat di code dan cara membaca satu baris log nyata.
- **PEMBUKA:** 'Metric memberi tahu ADA masalah; log memberi tahu APA masalahnya.'
- **KONSEP UTAMA & YANG DIJELASKAN:** logging_utils.JsonFormatter.format() menyusun satu dict per event: timestamp UTC, severity, logger, run_id, task_id, stage, status, message — message lewat sanitize_text (secret/PII dibuang). log_event() adalah satu-satunya pintu yang dipakai runtime dan exporter. File: 13_Infrastructure/runtime/logs/<logger>.jsonl + stderr (masuk ke log task Airflow).
- **CARA MEMBACA VISUAL:** Baca code dari atas: baris yang disorot = run_id (kunci korelasi), status, dan sanitize_text. Tabel kanan memecah satu baris nyata menjadi field.
- **CONTOH ASURANSI / PROYEK:** Baris nyata dari 11_scenarios_run1.log (skenario D): incremental_extract attempt 1 RETRY karena TransientError [INJECTED] 'connection reset by peer'; host sudah menjadi [REDACTED].
- **PERTANYAAN KE PESERTA:** 'Kalau run gagal jam 02:00, field mana yang Anda pakai untuk mengumpulkan semua log run itu?'
- **MISKONSEPSI UMUM:** 'Log = print().' print tidak punya run_id/status dan tidak disanitasi.
- **TRANSISI:** Tiga lapisan monitoring: infrastruktur, pipeline, data.
- **DURASI:** 1,5 menit

### Slide 17 — Infrastructure monitoring, pipeline monitoring, data observability
_C. Monitoring & Observability · CORE · lama #10 · 1 menit_

- **TUJUAN:** Peserta melihat bahwa monitoring infrastruktur saja tidak cukup.
- **KONSEP UTAMA & YANG DIJELASKAN:** Lapisan infrastruktur memeriksa mesin; lapisan pipeline memeriksa proses; lapisan data memeriksa hasilnya. Ketiganya saling melengkapi.
- **CONTOH ASURANSI / PROYEK:** Proyek fokus pada lapisan pipeline dan data. Lapisan infrastruktur hanya sebagian: kesehatan exporter dan target Prometheus. Tidak ada node exporter untuk CPU/memori/disk — sampaikan sebagai konsep yang perlu ditambahkan di enterprise.
- **KATA KUNCI YANG DITEKANKAN:** CPU and memory may be normal while the pipeline delivers incomplete data.
- **PERTANYAAN KE PESERTA:** 'Lapisan mana yang paling sering terlewat di tim Anda?'
- **MISKONSEPSI UMUM:** 'Monitoring CPU cukup untuk pipeline data.'
- **TRANSISI:** Sebelum memilih tool: apa yang harus dimonitor?
- **DURASI:** 1 menit

### Slide 18 — Start from requirements; monitor numbers about the data
_D. What To Monitor · CORE · lama #11 · 2,5 menit_

- **TUJUAN:** Peserta paham bahwa monitoring dimulai dari kebutuhan, dan metrik bukan data mentah.
- **KONSEP UTAMA & YANG DIJELASKAN:** Urutan mengajar: (1) pipeline memindahkan data asuransi nyata; (2) kita perlu tahu apakah prosesnya sehat; (3) kita mendefinisikan indikator numerik; (4) indikator itu menjadi metrik monitoring; (5) metrik berbeda dengan record nasabah. Langkah pertama bukan memilih tool, tetapi menjawab pertanyaan kebutuhan.
- **ALASAN FUNDAMENTAL:** Sistem monitoring menyimpan indikator operasional numerik karena murah, cepat diagregasi, dan tidak mengandung data pribadi. Record klaim lengkap tetap di sistem sumber/warehouse dengan kontrol aksesnya sendiri.
- **CONTOH ASURANSI / PROYEK:** Satu metrik: 'failures +1'. Satu log: 'database connection timed out'. Satu incident record: 'daily claims pipeline failed during extraction, requires investigation'. Satu laporan validasi: dq_report JSON per run. Masing-masing disimpan di tempat berbeda.
- **KATA KUNCI YANG DITEKANKAN:** Metrics are different from raw business data.
- **PERTANYAAN KE PESERTA:** 'Metrik apa yang boleh dilihat on-call tanpa akses ke data nasabah?'
- **TRANSISI:** Kategori metrik apa yang kita butuhkan?
- **DURASI:** 2,5 menit

### Slide 19 — Six metric categories — mapped to the 31 exported metric families
_D. What To Monitor · CORE · lama #12 · 3 menit_

- **TUJUAN:** Peserta mengenali kategori metrik dan nama metrik nyata.
- **KONSEP UTAMA & YANG DIJELASKAN:** Telusuri enam kategori. Tekankan bahwa nama-nama ini benar-benar ada di exporter proyek (31 metric family pada evidence, tanpa label berkardinalitas tinggi). Metrik AI bersifat operasional: durasi inference, jumlah request LLM per mode, flag anomali — bukan kualitas model.
- **CONTOH ASURANSI / PROYEK:** Model version tidak dijadikan label Prometheus; disimpan di monitoring.anomaly_results dan registry (tempat yang tepat).
- **KATA KUNCI YANG DITEKANKAN:** Use the project's metric names in the dashboard concept — do not invent new ones.
- **PERTANYAAN KE PESERTA:** 'Kategori mana yang belum punya alert di proyek ini?'
- **MISKONSEPSI UMUM:** 'Lebih banyak label = lebih detail = lebih baik.' (kardinalitas)
- **TRANSISI:** Setiap metrik butuh definisi; rekonsiliasi adalah yang paling penting.
- **DURASI:** 3 menit

### Slide 20 — A metric needs a definition — reconciliation as the worked example
_D. What To Monitor · CORE · lama #13 · 1,5 menit_

- **TUJUAN:** Peserta bisa menulis definisi metrik dan memahami rekonsiliasi.
- **KONSEP UTAMA & YANG DIJELASKAN:** Tanpa definisi, dua orang bisa menghitung 'records processed' dengan cara berbeda. Isi kartu definisi: nama, tujuan bisnis, rumus, unit, sumber, frekuensi, perilaku normal, ambang, pemilik, tindakan.
- **MEKANISME TEKNIS:** Rekonsiliasi memastikan setiap baris staged bisa dipertanggungjawabkan: dipublikasikan, dikarantina, atau dibuang sebagai duplikat. Rumus persis dari warehouse.reconcile() ada di slide berikutnya (published = staged − quarantined − dups, ditambah cek PK unik dan selisih amount).
- **CONTOH ASURANSI / PROYEK:** Ilustratif 100.000 = 98.000 + 2.000. Nyata (full load V1 klaim): 17.191 = 374 + 151 + 16.666, selisih 0, PASS. Di Prometheus: msig_reconciliation_last_status = 1 per tabel; alert ReconciliationFailed jika 0.
- **KATA KUNCI YANG DITEKANKAN:** A successful database write does not prove completeness — reconciliation does.
- **PERTANYAAN KE PESERTA:** 'Apa bedanya status reconciliation 1 dengan INSERT yang sukses?'
- **MISKONSEPSI UMUM:** 'INSERT sukses = data lengkap.'
- **TRANSISI:** Bagaimana rumus itu ditulis di code, dan apa angka nyatanya?
- **DURASI:** 1,5 menit

### Slide 21 — Reconciliation in code: published = staged − quarantined − dups
_D. What To Monitor · CORE · BARU · 2 menit_

- **TUJUAN:** Peserta bisa menulis rumus rekonsiliasi persis seperti di code dan membacanya pada evidence nyata.
- **PEMBUKA:** 'Database bilang INSERT sukses. Bagaimana kita tahu tidak ada baris yang hilang?'
- **KONSEP UTAMA & YANG DIJELASKAN:** warehouse.reconcile() per tabel (customers, policies, premium_payments, claims): PASS hanya bila (1) published = staged − quarantined − dups, (2) jumlah PK unik di raw = staged, dan (3) selisih total amount < 0.01. Satu tabel FAIL → RuntimeError → task reconciliation FAILED → commit_watermark menolak (ia memeriksa publish + reconciliation SUCCESS di monitoring.task_runs).
- **CARA MEMBACA VISUAL:** Code disederhanakan (nama variabel diringkas; aslinya memakai dict s['staged'] dll.). Baris 1 dan 4 disorot: rumus dan syarat PASS. Tabel bawah: evidence full load 2026-12-02, baris claims disorot.
- **CONTOH ASURANSI / PROYEK:** ACTUAL: run full_20261202T064024_9fbede (step04_full_load_stdout.json, juga masih ada di monitoring.reconciliation): claims 17.191 − 374 − 151 = 16.666, selisih 0, PASS. Exporter: msig_reconciliation_last_status{table='claims'} = 1.
- **PERTANYAAN KE PESERTA:** 'Kalau published 16.665, apa yang terjadi pada watermark?'
- **MISKONSEPSI UMUM:** 'source_count harus sama dengan published.' source_count dari watermark_pending disimpan untuk audit tetapi tidak dibandingkan; baris dengan PK NULL dibuang di transform.
- **TRANSISI:** Di mana saja kita mengukur? Checkpoint task dan pipeline.
- **DURASI:** 2 menit

### Slide 22 — Monitoring checkpoints at task level and pipeline level
_D. What To Monitor · CORE · lama #14 · 1,5 menit_

- **TUJUAN:** Peserta melihat bahwa metrik dihasilkan di setiap tahap, bukan hanya di akhir.
- **KONSEP UTAMA & YANG DIJELASKAN:** Setiap task dijalankan melalui run_task yang mencatat attempt, status, durasi, rows_in/out, dan error tersanitasi ke monitoring.task_runs, serta menulis task_duration_seconds. Di akhir run, update_metrics merangkum rows_extracted_total, rows_published_total, rows_quarantined_total, duplicates_removed_total, quality_score, watermark_lag_hours.
- **ALASAN FUNDAMENTAL:** Visibilitas level task menunjukkan DI MANA masalah terjadi; level pipeline menunjukkan APAKAH tujuan bisnis tercapai.
- **PERTANYAAN KE PESERTA:** 'Di checkpoint mana kegagalan skenario D terlihat pertama kali?'
- **TRANSISI:** Pertanyaan pembuka bagian berikutnya: bagaimana tahu pipeline sehat tanpa terminal?
- **DURASI:** 1,5 menit

### Slide 23 — How do we know it is healthy without watching the terminal?
_E. Time Series & Prometheus · CORE · BARU · 1 menit_

- **TUJUAN:** Membuka bagian Prometheus/Grafana dengan pertanyaan operasional, bukan dengan nama tool.
- **PEMBUKA:** Tanyakan persis: 'Bagaimana kita tahu pipeline berjalan baik tanpa membuka terminal setiap saat?'
- **KONSEP UTAMA & YANG DIJELASKAN:** Terminal hanya berguna saat ada orang yang melihat, output hilang saat proses selesai, tidak ada histori, tidak ada yang dibangunkan. Stack monitoring: state di tabel, angka di Prometheus (histori + 10 alert rule dievaluasi tiap 15 detik), panel di Grafana (refresh 30 detik), /alerts untuk hal yang perlu tindakan.
- **CONTOH ASURANSI / PROYEK:** ACTUAL: alert_firing_history.json mencatat PipelineRunFailed firing 07:38:18–07:43:03 UTC (12 sampel) — terlihat tanpa membaca log.
- **PERTANYAAN KE PESERTA:** 'Siapa di tim Anda yang hari ini menjadi "terminal manusia"?'
- **TRANSISI:** Arsitektur yang membuat ini mungkin — dan siapa menjalankan apa.
- **DURASI:** 1 menit

### Slide 24 — Observability architecture: from pipeline task to alert
_E. Time Series & Prometheus · CORE · BARU · 2,5 menit_

- **TUJUAN:** Peserta bisa menggambar rantai observability sebagai Input → Process → Output dan menyebut file penanggung jawab setiap node.
- **KONSEP UTAMA & YANG DIJELASKAN:** (1) Siapa menghasilkan metric: task pipeline — run_task menulis task_runs dan task_duration_seconds, update_metrics menulis rows_*/quality_score/lag ke monitoring.metrics. (2) Disimpan di mana: PostgreSQL monitoring.* (sumber kebenaran), lalu time series di Prometheus. (3) Exporter membaca: custom collector menjalankan SELECT sebagai msig_monitoring_viewer setiap kali /metrics diminta. (4) Prometheus menarik /metrics setiap 15 detik (pull) dan mengevaluasi recording/alert rule setiap 15 detik. (5) Grafana menjalankan PromQL (dan SQL ke MonitoringDB untuk tabel detail) setiap 30 detik. (6) Alert terlihat di Prometheus /alerts; Alertmanager tidak di-deploy.
- **CARA MEMBACA VISUAL:** Ikuti panah kiri ke kanan; label panah = operasi (INSERT, SELECT on scrape, HTTP pull, PromQL). Kertas kuning = file konfigurasi; kotak putus-putus = UI. Teks miring di bawah node = siapa yang menjalankan (per batch vs persistent).
- **PERTANYAAN KE PESERTA:** 'Kalau exporter mati, apa yang dilihat Prometheus? (petunjuk: absent(msig_exporter_db_up))'
- **MISKONSEPSI UMUM:** 'Prometheus membaca database.' Tidak — Prometheus hanya membaca /metrics dari exporter.
- **TRANSISI:** Berapa lama dari run selesai sampai terlihat di alert dan dashboard?
- **DURASI:** 2,5 menit

### Slide 25 — When does a finished run become visible? 15 s + 15 s + 30 s
_E. Time Series & Prometheus · CORE · BARU · 2 menit_

- **TUJUAN:** Peserta memahami /metrics, scrape interval, evaluation interval, refresh, dan menghitung delay.
- **KONSEP UTAMA & YANG DIJELASKAN:** /metrics adalah halaman teks yang dibuat exporter saat diminta (tidak disimpan). scrape_interval 15s = Prometheus menarik halaman itu tiap 15 detik dan menyimpannya sebagai sampel. evaluation_interval 15s = semua rule dihitung ulang tiap 15 detik. Dashboard Grafana refresh 30s. Terburuk: alert ±30 detik (15 + 15) tanpa 'for'; panel ±45 detik (15 + 30).
- **CARA MEMBACA VISUAL:** Titik di timeline = kejadian; teks di atasnya = batas waktu terburuk. Bukan hasil pengukuran — diturunkan dari konfigurasi (EXPECTED OUTPUT).
- **CONTOH ASURANSI / PROYEK:** LAB.md M4.6 Langkah 5 menyebut PipelineRunFailed firing dalam ±30 detik setelah run gagal.
- **PERTANYAAN KE PESERTA:** 'Kalau rule punya for: 10m, kapan paling cepat statusnya firing?'
- **MISKONSEPSI UMUM:** 'Grafana menghitung alert.' Di proyek ini Grafana Alerting tidak dikonfigurasi; alert dari Prometheus.
- **TRANSISI:** Komponen ini berjalan terus — berbeda dengan pipeline.
- **DURASI:** 2 menit

### Slide 26 — Services run all day; the pipeline runs per batch
_E. Time Series & Prometheus · CORE · BARU · 1,5 menit_

- **TUJUAN:** Peserta memahami bahwa exporter, Prometheus, dan Grafana adalah persistent services, bukan bagian pipeline yang dijalankan ulang tiap batch.
- **KONSEP UTAMA & YANG DIJELASKAN:** Lifecycle D (Operational Pipeline): run dimulai oleh Airflow/CLI, menulis monitoring.*, lalu selesai. Lifecycle E (Persistent Services): service dinyalakan sekali dengan bash 13_Infrastructure/native/observability.sh start dan hidup sampai stop. Restart hanya bila konfigurasi berubah; untuk rule baru cukup curl -X POST http://127.0.0.1:9090/-/reload. Detail: 16_Technical_Documentation/EXECUTION_LIFECYCLES.md §E.
- **CARA MEMBACA VISUAL:** Lajur atas: kotak teal pendek = run per batch. Lajur bawah: bar hijau penuh = service yang sudah hidup sebelum run pertama.
- **PERTANYAAN KE PESERTA:** 'Kalau Grafana mati semalam, apakah pipeline berhenti?'
- **MISKONSEPSI UMUM:** 'Tambahkan start Prometheus ke DAG.' Bila Prometheus ikut mati-hidup per batch, kegagalan di luar jam run tidak pernah terlihat dan histori terputus.
- **TRANSISI:** Seperti apa satu time series dan kenapa data mart tidak cocok untuk ini?
- **DURASI:** 1,5 menit

### Slide 27 — Time-series data: the history that makes trends visible
_E. Time Series & Prometheus · CORE · lama #15 · 2 menit_

- **TUJUAN:** Peserta paham time-series dan perbedaan dengan database operasional.
- **KONSEP UTAMA & YANG DIJELASKAN:** Satu angka hari ini tidak cukup; kita perlu histori untuk melihat tren. Tabel ilustratif: durasi naik 10 → 12 → 15 → 25 menit, padahal volume relatif stabil — tanda degradasi.
- **ALASAN FUNDAMENTAL:** Database operasional menyimpan entitas bisnis dan transaksi; time-series database menyimpan pengukuran berstempel waktu dan dioptimalkan untuk query rentang waktu dan agregasi. Prometheus sendiri menyatakan tidak cocok bila butuh akurasi 100% (misalnya billing per request).
- **CONTOH ASURANSI / PROYEK:** Proyek tetap memakai schema PostgreSQL monitoring.* untuk run history, error, rekonsiliasi, dan insiden — detail yang tidak cocok disimpan di Prometheus.
- **PERTANYAAN KE PESERTA:** 'Kenapa histori durasi lebih berguna daripada angka hari ini?'
- **MISKONSEPSI UMUM:** 'Prometheus bisa menggantikan warehouse.'
- **TRANSISI:** Bagaimana metrik pipeline sampai ke Prometheus?
- **DURASI:** 2 menit

### Slide 28 — How pipeline metrics reach Prometheus: a persistent exporter
_E. Time Series & Prometheus · CORE · lama #16 · 3 menit_

- **TUJUAN:** Peserta memahami mekanisme pengumpulan metrik yang sebenarnya di proyek.
- **KONSEP UTAMA & YANG DIJELASKAN:** Prometheus tidak mengerti tabel asuransi atau script Python; Data Engineer harus mendefinisikan dan menginstrumentasi metrik. Di proyek, task pipeline berumur pendek: begitu selesai, prosesnya hilang. Karena Prometheus menarik (pull) data lewat HTTP, task itu tidak bisa di-scrape. Solusi proyek: task menulis state ke PostgreSQL, lalu exporter persisten mengubah state terbaru menjadi metrik setiap kali di-scrape.
- **ALASAN FUNDAMENTAL:** Pushgateway adalah alternatif untuk batch job level layanan, tetapi dokumentasi Prometheus memperingatkan: ia tidak pernah melupakan series yang di-push dan kehilangan metrik 'up' otomatis. Proyek memilih exporter + database.
- **MEKANISME TEKNIS:** Exporter memakai custom collector: setiap scrape menjalankan query ke monitoring.* dengan role read-only. Jika DB tidak bisa dibaca, exporter tetap melayani dan mengembalikan msig_exporter_db_up = 0 (dipantau alert ExporterDatabaseDown).
- **PERTANYAAN KE PESERTA:** 'Apa yang terjadi pada metrik bila task selesai dalam 2 detik dan scrape tiap 15 detik?'
- **MISKONSEPSI UMUM:** 'Prometheus bisa scrape script Python setelah selesai.' Tidak bisa.
- **TRANSISI:** Seperti apa satu metrik di dalam Prometheus?
- **DURASI:** 3 menit

### Slide 29 — Metric anatomy, metric types and the cardinality rule
_E. Time Series & Prometheus · CORE · lama #17 · 3 menit_

- **TUJUAN:** Peserta membaca struktur metrik dan memilih tipe yang benar.
- **KONSEP UTAMA & YANG DIJELASKAN:** Uraikan contoh nyata: nama metrik (dengan unit dasar 'seconds'), label pipeline, nilai, dan timestamp yang ditambahkan saat scrape. Label membedakan time series yang berkaitan.
- **ALASAN FUNDAMENTAL:** Dokumentasi Prometheus: setiap kombinasi label membuat time series baru; jangan pakai label untuk nilai tak terbatas seperti user ID. Claim ID sebagai label = jutaan series + kebocoran data pribadi.
- **MEKANISME TEKNIS:** Counter hanya naik (atau reset saat proses restart) — cocok untuk total run, kegagalan, retry. Gauge bisa naik-turun — cocok untuk durasi terakhir, lag, jumlah insiden terbuka. Histogram memasukkan observasi ke bucket sehingga distribusi/quantile bisa dihitung; summary menghitung quantile di sisi klien. Proyek hanya memakai counter dan gauge.
- **CONTOH ASURANSI / PROYEK:** Catatan desain: counter proyek dihitung dari count(*) tabel run; jika baris lama dihapus oleh retensi, nilainya bisa turun — PromQL memperlakukannya sebagai reset. Ini detail yang perlu diketahui saat desain retensi.
- **KATA KUNCI YANG DITEKANKAN:** Do not confuse cumulative counters with per-batch gauges.
- **PERTANYAAN KE PESERTA:** 'Counter atau gauge: jumlah run SUCCESS? status run terakhir?'
- **MISKONSEPSI UMUM:** 'rate() bisa dipakai untuk gauge.'
- **TRANSISI:** Demo 2: lihat /metrics langsung dari terminal.
- **DURASI:** 3 menit

### Slide 30 — Demo 2 — Read the exporter's /metrics in the terminal
_E. Time Series & Prometheus · CORE · BARU · 2,5 menit_

- **TUJUAN:** Membuktikan langsung bahwa exporter menyajikan angka pipeline dari monitoring.*.
- **PEMBUKA:** Buka terminal di root proyek. Pastikan observability.sh status menunjukkan exporter HTTP 200.
- **KONSEP UTAMA & YANG DIJELASKAN:** Ikuti 7 langkah di slide. Langkah 3 memakai grep agar output pendek; tunjukkan juga baris '# HELP' dan '# TYPE' (gauge/counter). Nilai saat persiapan: last_run_success 1.0, last_run_duration 46.244 (full load 2026-12-13). Angka Anda bisa berbeda — polanya yang sama.
- **CONTOH ASURANSI / PROYEK:** Live 2026-12-13: 31 baris '# TYPE msig_' (sama dengan observability_verification.json).
- **PERTANYAAN KE PESERTA:** 'Kenapa tidak ada label claim_id di output ini?'
- **MISKONSEPSI UMUM:** 'Angka ini disimpan exporter.' Tidak: exporter menghitung ulang dari database setiap request.
- **TRANSISI:** Demo 3: angka yang sama, tetapi dengan histori, di Prometheus UI.
- **DURASI:** 2,5 menit

### Slide 31 — Prometheus in the project: scrape, store, query, evaluate
_E. Time Series & Prometheus · CORE · lama #18 · 3 menit_

- **TUJUAN:** Peserta memahami komponen Prometheus tanpa menghafal sintaks.
- **KONSEP UTAMA & YANG DIJELASKAN:** Komponen: aplikasi terinstrumentasi (pipeline → monitoring DB), exporter, endpoint scrape, konfigurasi scrape, server Prometheus, penyimpanan time-series, PromQL, recording rules (menyimpan hasil query yang sering dipakai), alerting rules. Alertmanager tidak di-deploy di proyek.
- **MEKANISME TEKNIS:** Pull: setiap 15 detik Prometheus mengambil /metrics dari exporter. Recording rule menghitung rasio sukses dan jam sejak sukses terakhir. rate()/increase() hanya untuk counter karena fungsi ini menafsirkan penurunan sebagai reset.
- **CARA MEMBACA VISUAL:** Screenshot nyata: target msig_pipeline_exporter dan prometheus UP; query msig_batch_metric{metric="claim_count"} = 37 (pada saat capture).
- **CONTOH ASURANSI / PROYEK:** Ambang 93600 detik = 26 jam × 3600 — sama dengan freshness_sla_hours di config.
- **PERTANYAAN KE PESERTA:** 'Kenapa recording rule berguna padahal query-nya bisa ditulis langsung?'
- **MISKONSEPSI UMUM:** 'Recording rule mengirim alert.'
- **TRANSISI:** Demo 3: query yang sama di Prometheus UI.
- **DURASI:** 3 menit

### Slide 32 — Demo 3 — Query Prometheus: series, targets and rules
_E. Time Series & Prometheus · CORE · BARU · 2,5 menit_

- **TUJUAN:** Menunjukkan Prometheus menyimpan histori, memantau target, dan mengevaluasi rule.
- **KONSEP UTAMA & YANG DIJELASKAN:** Ikuti 7 langkah. Di Graph, ubah rentang ke 1 jam agar terlihat garis datar 1. Status → Targets: msig_pipeline_exporter dan prometheus UP (scrape 15s). Alerts: 10 rule bawaan + grup praktikum (kosong sampai peserta memuat rule di M4.5).
- **CONTOH ASURANSI / PROYEK:** Saat persiapan (2026-12-13): OpenCriticalIncident firing (incident kritis terbuka), 9 rule lain inactive. Evidence: screenshots/prometheus_targets.png, prometheus_query.png.
- **PERTANYAAN KE PESERTA:** 'Kalau target exporter DOWN, alert mana yang akan firing setelah 1 menit?'
- **MISKONSEPSI UMUM:** 'Graph Prometheus = dashboard produksi.' UI ini untuk eksplorasi; dashboard untuk on-call ada di Grafana.
- **TRANSISI:** Sekarang lihat bagaimana Grafana menyajikan pertanyaan operasional.
- **DURASI:** 2,5 menit

### Slide 33 — Tool roles: orchestrate, process, store, collect, visualise
_F. Grafana & Dashboards · CORE · lama #19 · 1 menit_

- **TUJUAN:** Peserta tidak lagi mencampur Prometheus dan Grafana.
- **KONSEP UTAMA & YANG DIJELASKAN:** Analogi: Prometheus adalah sistem pengumpul dan penyimpan metrik; Grafana adalah platform dashboard yang menyajikannya. Batas analogi: Prometheus punya UI query/grafik sederhana dan mengevaluasi alert; Grafana juga bisa membuat alert dan membaca banyak sumber selain Prometheus (di proyek: PostgreSQL).
- **KATA KUNCI YANG DITEKANKAN:** Airflow orchestrates. Prometheus collects and stores metrics. Grafana visualizes. PostgreSQL keeps detailed history.
- **PERTANYAAN KE PESERTA:** 'Kalau Grafana mati, apakah alert Prometheus tetap dievaluasi?'
- **MISKONSEPSI UMUM:** 'Grafana menyimpan metrik.' Grafana membaca dari data source.
- **TRANSISI:** Bagaimana query menjadi panel?
- **DURASI:** 1 menit

### Slide 34 — From query to panel to dashboard — choose the right visual
_F. Grafana & Dashboards · CORE · lama #20 · 1,5 menit_

- **TUJUAN:** Peserta memahami cara kerja dashboard.
- **KONSEP UTAMA & YANG DIJELASKAN:** Urutan: (1) metrik sudah ada di data source; (2) Grafana terhubung ke data source; (3) query menghasilkan data; (4) panel mengubahnya menjadi visual dengan unit dan ambang; (5) beberapa panel membentuk dashboard; (6) Data Engineer menafsirkan.
- **CONTOH ASURANSI / PROYEK:** Dashboard proyek dibuat sebagai kode (build_dashboards.py → JSON) dan di-provision otomatis. Kredensial data source diambil dari environment variable — jangan pernah ditampilkan.
- **KATA KUNCI YANG DITEKANKAN:** Not every metric should use the same visualization.
- **PERTANYAAN KE PESERTA:** 'Visual apa yang cocok untuk tren durasi 7 hari?'
- **MISKONSEPSI UMUM:** 'Warna hijau/merah tanpa ambang bermakna tetap informatif.'
- **TRANSISI:** Lima dashboard proyek dan prinsip desainnya.
- **DURASI:** 1,5 menit

### Slide 35 — Five implemented dashboards answer five operational questions
_F. Grafana & Dashboards · CORE · lama #21 · 2 menit_

- **TUJUAN:** Peserta melihat dashboard nyata dan prinsip desainnya.
- **KONSEP UTAMA & YANG DIJELASKAN:** Setiap dashboard punya satu pertanyaan utama. Pertanyaan yang harus terjawab cepat: sehat? kapan sukses terakhir? data segar? berapa data diproses? ada task gagal? kualitas memburuk? ada anomali? perlu tindakan?
- **CONTOH ASURANSI / PROYEK:** Evidence verifikasi (observability_verification.json): 49 panel — 40 berbasis Prometheus (semuanya mengembalikan data) dan 9 berbasis PostgreSQL (tabel/riwayat). Insiden dan request LLM di dashboard 5 berasal dari skenario B/D dan lab sebelumnya.
- **KATA KUNCI YANG DITEKANKAN:** Avoid dashboards with many charts but no operational purpose.
- **PERTANYAAN KE PESERTA:** 'Dashboard mana yang Anda buka pertama jam 08.00?'
- **MISKONSEPSI UMUM:** 'Dashboard bagus = observable.'
- **TRANSISI:** Mari baca satu dashboard dengan benar.
- **DURASI:** 2 menit

### Slide 36 — Reading the actual Pipeline Overview and Freshness dashboards
_F. Grafana & Dashboards · CORE · lama #22 · 2 menit_

- **TUJUAN:** Peserta bisa membaca dashboard nyata dan mengkritisi desainnya.
- **KONSEP UTAMA & YANG DIJELASKAN:** Baca panel satu per satu: metrik yang di-query, perilaku normal, perilaku abnormal, tindakan. Rasio sukses 69,4% terlihat rendah karena mencakup run uji kegagalan yang disengaja (pytest_fatal, skenario) — konteks penting sebelum panik.
- **CONTOH ASURANSI / PROYEK:** Kelemahan desain nyata: panel 'Time since watermark commit' berwarna merah untuk 3,78 menit karena panel tidak diberi ambang — warna tanpa makna menyesatkan. 'Runs in progress = 1' pada saat capture: perlu dicek apakah ada run yang tertinggal berstatus RUNNING.
- **KATA KUNCI YANG DITEKANKAN:** Every color must mean something; every panel must lead to an action.
- **PERTANYAAN KE PESERTA:** 'Panel mana yang warnanya menyesatkan, dan bagaimana memperbaikinya?'
- **MISKONSEPSI UMUM:** 'Success ratio 69% berarti pipeline buruk.' (konteks: run uji kegagalan disengaja)
- **TRANSISI:** Demo 4: telusuri satu panel sampai ke query-nya.
- **DURASI:** 2 menit

### Slide 37 — Demo 4 — Read a Grafana panel and trace it to its query
_F. Grafana & Dashboards · CORE · BARU · 2,5 menit_

- **TUJUAN:** Menunjukkan panel Grafana hanyalah query tersimpan pada data source.
- **KONSEP UTAMA & YANG DIJELASKAN:** Ikuti 7 langkah. Tunjukkan JSON panel 'Last run success' (type stat, threshold merah < 1, hijau ≥ 1), lalu panel yang sama di UI, lalu Explore dengan PromQL yang sama. Tabel 'Recent pipeline runs' berasal dari MonitoringDB (SQL langsung, login read-only), bukan Prometheus.
- **CONTOH ASURANSI / PROYEK:** Folder Grafana: 'MSIG AI Data Engineering (synthetic)' (provisioning/dashboards). Screenshot evidence: grafana_01_pipeline_overview.png.
- **PERTANYAAN KE PESERTA:** 'Kalau Prometheus mati, panel mana yang masih terisi?'
- **MISKONSEPSI UMUM:** 'Grafana menyimpan metrik.' Grafana hanya menyimpan definisi dashboard.
- **TRANSISI:** Cek pemahaman arsitektur sebelum alerting.
- **DURASI:** 2,5 menit

### Slide 38 — Knowledge check 2 — monitoring architecture
_F. Grafana & Dashboards · CORE · BARU · 1,5 menit_

- **TUJUAN:** Mengecek pemahaman rantai observability, persistensi, dan timing.
- **KONSEP UTAMA & YANG DIJELASKAN:** Diskusi 2 menit. Jawaban di M4_Trainer_Teaching_Guide.md §9 (trainer only).
- **TRANSISI:** Metric vs alert: kapan sebuah angka memanggil manusia?
- **DURASI:** 1,5 menit

### Slide 39 — Metric vs alert: a number over time vs a rule that calls someone
_G. Alerting · CORE · BARU · 1,5 menit_

- **TUJUAN:** Peserta membedakan metric (diamati) dan alert (rule + state + severity, meminta tindakan).
- **KONSEP UTAMA & YANG DIJELASKAN:** Metric msig_pipeline_last_run_success dibuat exporter, disampel tiap scrape 15 detik, ditampilkan di Grafana. Alert PipelineRunFailed adalah rule expr == 0, severity critical, dievaluasi tiap 15 detik. Tanpa 'for', state langsung firing pada evaluasi pertama kondisi benar. ExporterDatabaseDown memakai for: 1m sehingga pending dulu. Notifikasi keluar tidak ada (Alertmanager tidak di-deploy).
- **CARA MEMBACA VISUAL:** Baris atas: nilai metrik tiap 15 detik (ILUSTRATIF). Baris bawah: state alert. Saat nilai kembali 1, alert kembali inactive (resolved).
- **PERTANYAAN KE PESERTA:** 'Sebutkan satu metrik yang cukup dilihat di dashboard, tanpa alert.'
- **MISKONSEPSI UMUM:** 'Semua metrik perlu alert.' Itu resep alert fatigue — banyak metrik hanya untuk dashboard atau investigasi.
- **TRANSISI:** Mari bedah anatomi satu alert rule.
- **DURASI:** 1,5 menit

### Slide 40 — Monitoring observes, alerting calls someone: rule anatomy
_G. Alerting · CORE · lama #23 · 2 menit_

- **TUJUAN:** Peserta bisa membedah alert rule.
- **KONSEP UTAMA & YANG DIJELASKAN:** Komponen alert rule: metrik, kondisi, ambang, interval evaluasi, durasi evaluasi ('for'), severity, tujuan notifikasi, pemilik, instruksi investigasi. Di proyek, owner dan instruksi diletakkan di runbook (link di annotation), bukan di rule.
- **MEKANISME TEKNIS:** 'for: 10m' berarti kondisi harus bertahan 10 menit sebelum firing, supaya alert tidak berkedip (flapping). Rule tanpa 'for' aktif pada evaluasi pertama.
- **CONTOH ASURANSI / PROYEK:** Hanya ExporterDatabaseDown yang memakai 'for: 1m' (kotak hijau di slide). Rule lain langsung firing — masuk akal untuk status run terakhir, tetapi perlu ditinjau untuk metrik yang berfluktuasi. Di LAB M4.3 peserta menulis rule sendiri; jangan tampilkan solusinya (folder kunci/).
- **PERTANYAAN KE PESERTA:** 'Apa yang berubah bila rule ini diberi for: 5m?'
- **TRANSISI:** Kondisi apa saja yang layak di-alert?
- **DURASI:** 2 menit

### Slide 41 — Six kinds of alert conditions — all present in the project
_G. Alerting · CORE · lama #24 · 2 menit_

- **TUJUAN:** Peserta mengenali jenis alert dan memilih ambang yang tepat.
- **KONSEP UTAMA & YANG DIJELASKAN:** Telusuri 10 alert rule proyek dan kelompokkan ke enam jenis. 'absent()' penting: jika metrik tiba-tiba hilang, itu juga masalah (exporter mati).
- **ALASAN FUNDAMENTAL:** Ambang statis cocok untuk aturan bisnis yang jelas (durasi maksimal, freshness 26 jam). Ambang dinamis/statistik cocok untuk perilaku yang berubah musiman (volume klaim per hari-minggu — M3). ML tidak diperlukan untuk aturan sederhana.
- **CONTOH ASURANSI / PROYEK:** AbnormalBatchVolume adalah jembatan M3 → M4: flag dari detektor M3 menjadi alert, dengan severity warning dan pesan 'investigate, do not auto-reject'.
- **PERTANYAAN KE PESERTA:** 'Kenapa absent() penting untuk ExporterDatabaseDown?'
- **MISKONSEPSI UMUM:** 'Ambang statis cocok untuk semua metrik.'
- **TRANSISI:** Apa yang terjadi setelah kondisi bernilai benar?
- **DURASI:** 2 menit

### Slide 42 — Alert lifecycle — and what is (not) deployed for notification
_G. Alerting · CORE · lama #25 · 2 menit_

- **TUJUAN:** Peserta paham siklus alert dan tidak mengklaim notifikasi yang tidak ada.
- **KONSEP UTAMA & YANG DIJELASKAN:** Bedakan empat hal: state evaluasi (pending/firing), pengiriman notifikasi, acknowledgment manusia, dan penyelesaian insiden. Acknowledgment tidak otomatis menyelesaikan insiden.
- **MEKANISME TEKNIS:** Prometheus mengevaluasi alerting rule; untuk notifikasi ia bisa mengirim ke Alertmanager yang mengelompokkan, merutekan, menghapus duplikat, dan menyenyapkan alert. Grafana Alerting punya konsep serupa: contact point dan notification policy.
- **CONTOH ASURANSI / PROYEK:** Proyek sengaja tidak mengonfigurasi kanal eksternal (email/Teams/Slack). Alert terlihat di UI Prometheus; notifikasi aplikasi ditulis ke file lokal dan tabel monitoring.alerts. Riwayat nyata: QualityGateFailed, AbnormalBatchVolume, PipelineRunFailed, OpenCriticalIncident pernah firing (alert_firing_history.json).
- **KATA KUNCI YANG DITEKANKAN:** Do not claim notifications work unless evidence exists.
- **PERTANYAAN KE PESERTA:** 'Firing berarti sudah ada orang yang tahu?'
- **MISKONSEPSI UMUM:** 'Firing = notifikasi terkirim.' (Alertmanager tidak di-deploy)
- **TRANSISI:** Terlalu banyak alert sama berbahayanya dengan terlalu sedikit.
- **DURASI:** 2 menit

### Slide 43 — Alert fatigue, routing and escalation
_G. Alerting · CORE · lama #26 · 1,5 menit_

- **TUJUAN:** Peserta menyadari bahaya alert fatigue.
- **KONSEP UTAMA & YANG DIJELASKAN:** Alert yang terlalu banyak membuat tim berhenti membacanya, sehingga alert kritis terlewat. Setiap alert harus punya severity, pemilik, dan tindakan.
- **CONTOH ASURANSI / PROYEK:** Dashboard anomali menunjukkan 61 anomali menunggu review pada saat capture. Jika antrian review tidak pernah dikosongkan, itu tanda threshold atau proses review perlu dievaluasi (ingat M3: kalibrasi threshold).
- **KATA KUNCI YANG DITEKANKAN:** Critical alerts must remain visible and actionable.
- **PERTANYAAN KE PESERTA:** 'Alert mana di proyek ini yang menurut Anda layak membangunkan orang jam 2 pagi?' (diskusi; pembahasan di Trainer guide §9)
- **MISKONSEPSI UMUM:** 'Lebih banyak alert = lebih aman.'
- **TRANSISI:** Alert bersifat reaktif. Bisakah bertindak lebih awal? Incident prevention.
- **DURASI:** 1,5 menit

### Slide 44 — From reactive to proactive: watch leading indicators
_H. Incident Prevention & Recovery · CORE · lama #27 · 2 menit_

- **TUJUAN:** Peserta melihat nilai indikator awal.
- **KONSEP UTAMA & YANG DIJELASKAN:** Reaktif: pipeline harian gagal, alert berbunyi, tim merespons. Proaktif: monitoring menunjukkan durasi naik perlahan beberapa hari; tim menyelidiki sebelum tenggat terlewat. Indikator lagging memberi tahu masalah sudah terjadi; indikator leading memberi tanda risiko meningkat.
- **CARA MEMBACA VISUAL:** Grafik ilustratif: durasi naik dari 10 ke 24 menit; garis peringatan 20 menit, batas 30 menit.
- **CONTOH ASURANSI / PROYEK:** Di proyek, leading indicator yang tersedia: msig_task_retries_total (frekuensi retry), msig_watermark_source_lag_seconds, quality_score per run. Tren durasi historis per task belum divisualisasikan sebagai time series — ide perbaikan.
- **KATA KUNCI YANG DITEKANKAN:** Incident prevention reduces risk but cannot guarantee that failures never happen.
- **PERTANYAAN KE PESERTA:** 'Leading indicator apa yang paling murah untuk mulai dipantau?'
- **MISKONSEPSI UMUM:** 'Pencegahan menjamin nol kegagalan.'
- **TRANSISI:** Kontrol rekayasa apa yang mencegah insiden?
- **DURASI:** 2 menit

### Slide 45 — Preventive engineering controls built into the project
_H. Incident Prevention & Recovery · CORE · lama #28 · 2 menit_

- **TUJUAN:** Peserta melihat kontrol pencegahan konkret.
- **KONSEP UTAMA & YANG DIJELASKAN:** Untuk setiap kontrol jelaskan: kegagalan apa yang ditangani, cara kerja, di mana tempatnya, keterbatasannya. Contoh: timeout mencegah task menggantung selamanya, tetapi timeout terlalu pendek bisa memotong pekerjaan sah.
- **CONTOH ASURANSI / PROYEK:** Diskusi LAB: tiga kontrol yang MENCEGAH (bukan hanya mendeteksi): quality gate yang memblok publikasi, publish atomik, watermark yang hanya dikomit setelah rekonsiliasi.
- **KATA KUNCI YANG DITEKANKAN:** Controls that prevent bad data from reaching reports are worth more than alerts after the fact.
- **PERTANYAAN KE PESERTA:** 'Kontrol mana yang mencegah, mana yang hanya mendeteksi?'
- **MISKONSEPSI UMUM:** 'Timeout panjang selalu lebih aman.'
- **TRANSISI:** Retry sangat berguna — dan berbahaya tanpa idempotency.
- **DURASI:** 2 menit

### Slide 46 — Retry only what is retryable — and make reruns idempotent
_H. Incident Prevention & Recovery · CORE · lama #29 · 1,5 menit_

- **TUJUAN:** Peserta tahu kapan retry dan mengapa idempotency wajib.
- **KONSEP UTAMA & YANG DIJELASKAN:** Retry cocok untuk kegagalan sementara. Parameter: jumlah percobaan, jeda, exponential backoff (jeda berlipat), batas maksimum, kelayakan retry, timeout. Kegagalan deterministik harus dieskalasi, bukan diulang.
- **MEKANISME TEKNIS:** Proyek: jeda = min(8, 1 × 2^(i−1)) × acak(0,5–1,5) — jitter mencegah banyak task mencoba ulang bersamaan. Error diklasifikasikan oleh _is_transient(); kegagalan quality gate adalah exception khusus yang tidak pernah di-retry.
- **CONTOH ASURANSI / PROYEK:** Ilustratif: 10.000 klaim, gagal setelah sebagian tertulis; rerun tanpa proteksi menyisipkan sebagian dua kali. Proyek mencegahnya: staging delete-then-insert per run_id, warehouse UPSERT dengan guard source_updated_at, publish dalam satu transaksi. Test proyek: test_incremental_rerun_is_idempotent.
- **KATA KUNCI YANG DITEKANKAN:** Retry without idempotency can create new data quality problems.
- **PERTANYAAN KE PESERTA:** 'Kenapa retry tanpa idempotency bisa menggandakan baris?'
- **MISKONSEPSI UMUM:** 'Retry menyelesaikan semua kegagalan.'
- **TRANSISI:** Berapa lama sebenarnya jeda retry? Angka nyata dari code.
- **DURASI:** 1,5 menit

### Slide 47 — Retry backoff with real values: 3 attempts, 1 s base, 8 s cap
_H. Incident Prevention & Recovery · CORE · BARU · 2 menit_

- **TUJUAN:** Peserta menghitung jeda retry nyata dari code + config dan mengonfirmasinya di evidence.
- **PEMBUKA:** 'Config bilang max 8 detik. Pernahkah kita menunggu 8 detik?'
- **KONSEP UTAMA & YANG DIJELASKAN:** delay = min(max_delay 8, base 1 × 2^(i−1)) × (0.5 + random()). Attempt 1 gagal transient → 1 s × jitter = 0,5–1,5 s. Attempt 2 gagal → 2 s × jitter = 1–3 s. Attempt 3 gagal → status FAILED, exception di-raise, tidak menunggu. Cap 8 s baru berlaku pada jeda ke-4 (2³) — tidak pernah tercapai dengan 3 attempt. Total tunggu maksimum 4,5 s. Error non-transient langsung FAILED pada attempt pertama.
- **CARA MEMBACA VISUAL:** Code disederhanakan: aslinya membaca rcfg['max_delay_seconds'] dan rcfg['base_delay_seconds'] dari config dan mencatat task_runs + metrik task_retries_total sebelum sleep.
- **CONTOH ASURANSI / PROYEK:** ACTUAL: 11_scenarios_run1.log, run inc_20261202T072747_326287: RETRY 07:27:47.508 → attempt 2 started 07:27:48.622 (1,11 s, di dalam 0,5–1,5 s; termasuk penulisan DB) → SUCCESS. Airflow menambah retries 1 (retry_delay 5 s, exponential, maks 30 s) di level proses — kecuali task NO_RETRY (retries=0).
- **PERTANYAAN KE PESERTA:** 'Kalau max_attempts dinaikkan ke 5, berapa jeda keempat sebelum jitter?'
- **MISKONSEPSI UMUM:** 'max_delay 8 berarti selalu menunggu 8 detik.' Itu batas atas, bukan nilai jeda.
- **TRANSISI:** Lima task tidak pernah mendapat retry otomatis. Kenapa?
- **DURASI:** 2 menit

### Slide 48 — NO_RETRY: five tasks get exactly one attempt — and why
_H. Incident Prevention & Recovery · CORE · BARU · 1,5 menit_

- **TUJUAN:** Peserta tahu lima task NO_RETRY dan alasan masing-masing.
- **KONSEP UTAMA & YANG DIJELASKAN:** pipeline.run_single_task memberi retries=1 (satu attempt) untuk task di NO_RETRY; DAG memakai msig_common.NO_RETRY_TASKS → retries=0. test_no_retry_sets_in_sync memastikan kedua set identik. Alasannya: task ini deterministik (schema_validation, reconciliation) atau mengubah state penting (quality_gate, warehouse_publish, commit_watermark). Mengulang tanpa diagnosis bisa menutupi masalah atau mengubah state dua kali.
- **CONTOH ASURANSI / PROYEK:** Skenario D: warehouse_publish FAILED 'permission denied' pada attempt 1 — tidak di-retry; failure path membuat incident, diagnosis LLM, human review.
- **PERTANYAAN KE PESERTA:** 'Task mana di daftar ini yang paling berbahaya bila berjalan dua kali?'
- **MISKONSEPSI UMUM:** 'Lebih aman me-retry semuanya.' Retry pada error data hanya membuang waktu dan menunda eskalasi.
- **TRANSISI:** Lalu apa bedanya retry dengan rerun?
- **DURASI:** 1,5 menit

### Slide 49 — Retry vs rerun: same run in seconds vs new run after a fix
_H. Incident Prevention & Recovery · CORE · BARU · 2 menit_

- **TUJUAN:** Peserta membedakan retry (otomatis, run sama) dan rerun (run baru setelah perbaikan).
- **KONSEP UTAMA & YANG DIJELASKAN:** Retry: run_task di dalam task yang sama, run_id sama, attempt +1, hitungan detik, hanya error transient. Rerun: keputusan manusia/scheduler, run_id baru, setelah penyebab diperbaiki; aman karena publish atomik (tidak ada data setengah jadi) dan watermark belum di-commit, sehingga run baru mengambil ulang perubahan yang sama tepat sekali.
- **CARA MEMBACA VISUAL:** Lajur atas = satu run dengan dua attempt. Lajur bawah = dua run berbeda dihubungkan oleh incident dan human review.
- **CONTOH ASURANSI / PROYEK:** ACTUAL scenario_D.json: transient_run inc_20261211T072458_e72dc5 (attempt 1 RETRY → 2 SUCCESS); fatal_run inc_20261211T072500_d59574 FAILED, watermark tetap 2026-07-29 19:51:38+07:00, fact_claim 17.820 → 17.820; rerun inc_20261211T072539_be011c SUCCESS, fact_claim 17.862, watermark 2026-07-30 19:54:16+07:00.
- **PERTANYAAN KE PESERTA:** 'Apa yang harus dicek sebelum menekan tombol rerun?'
- **MISKONSEPSI UMUM:** 'Rerun = klik retry di Airflow.' Klik 'clear' pada task memakai run_id yang sama; rerun di LAB M4.6 adalah run baru via step05_incremental_load.py.
- **TRANSISI:** Bukti lengkap skenario D: watermark yang dijaga.
- **DURASI:** 2 menit

### Slide 50 — Failure, preserved watermark, safe rerun — proven in scenario D
_H. Incident Prevention & Recovery · CORE · lama #30 · 2 menit_

- **TUJUAN:** Peserta memahami penanganan watermark yang aman.
- **KONSEP UTAMA & YANG DIJELASKAN:** Ingat M1: watermark adalah penanda sampai mana data sudah diproses. Jika watermark maju padahal publish gagal, data periode itu tidak akan pernah diambil lagi (hilang). Karena itu proyek hanya mengusulkan watermark saat extract, lalu mengkomitnya setelah publish DAN rekonsiliasi berhasil.
- **CONTOH ASURANSI / PROYEK:** Bukti skenario D (scenario_D.json, 2026-12-11): watermark tetap 2026-07-29 19:51:38+07:00 dan fact_claim tetap 17.820 setelah publish gagal; rerun mengekstrak ulang perubahan yang tertahan dan mempublikasikannya tepat sekali (claims 83 = 1 karantina + 82 publish; fact_claim 17.862; watermark 2026-07-30 19:54:16+07:00). LAB M4.6 mereproduksi ini dengan --inject fatal:warehouse_publish.
- **KATA KUNCI YANG DITEKANKAN:** The checkpoint advances only after required processing and publication succeed.
- **PERTANYAAN KE PESERTA:** 'Ekstraksi sukses tetapi rekonsiliasi gagal — watermark boleh maju?'
- **MISKONSEPSI UMUM:** 'Watermark boleh maju bila ekstraksi sukses.'
- **TRANSISI:** Dependensi menentukan apa yang berjalan setelah kegagalan.
- **DURASI:** 2 menit

### Slide 51 — Dependencies isolate failures — the final status must tell the truth
_H. Incident Prevention & Recovery · CORE · lama #31 · 1,5 menit_

- **TUJUAN:** Peserta paham peran dependency management.
- **KONSEP UTAMA & YANG DIJELASKAN:** Airflow mengatur dependensi upstream/downstream, retry, task yang di-skip, dan publikasi yang terkontrol. Jika validasi gagal, branch mengarahkan ke jalur blokir, sehingga publish tidak pernah berjalan.
- **ALASAN FUNDAMENTAL:** Masalah umum: jalur penanganan kegagalan sukses, lalu DAG terlihat 'hijau' padahal data tidak terpublikasi. Proyek mencegahnya: task mark_run_failed/blocked sengaja keluar dengan kode non-zero agar status DAG jujur.
- **CONTOH ASURANSI / PROYEK:** Screenshot grid: kolom terakhir menunjukkan run 'dag4_technical_failure' — task gagal (merah), jalur failure (incident_on_failure → … → mark_run_failed) berjalan. Detail AI di DAG dibahas di M5.
- **PERTANYAAN KE PESERTA:** 'Kenapa jalur kegagalan sengaja exit 1?'
- **MISKONSEPSI UMUM:** 'DAG hijau = data terbit.'
- **TRANSISI:** Saat terjadi masalah: incident management dan pemulihan aman.
- **DURASI:** 1,5 menit

### Slide 52 — Incident lifecycle, root cause analysis and safe recovery
_H. Incident Prevention & Recovery · CORE · lama #32 · 2 menit_

- **TUJUAN:** Peserta memahami alur insiden dan pemulihan yang memulihkan integritas data.
- **KONSEP UTAMA & YANG DIJELASKAN:** Triage: tentukan severity, sistem terdampak, respons. Investigate: metrics, log, hasil validasi, dependensi. Contain: hentikan dampak (misal blokir publikasi). Recover: proses ulang dengan aman. Validate: pastikan pipeline dan data benar. Improve: perbaiki penyebab dan cegah terulang.
- **MEKANISME TEKNIS:** RCA: bedakan gejala (dashboard basi), kegagalan langsung (publish tidak selesai), faktor kontribusi (timeout upstream), dan akar masalah (resource database/konektivitas — harus diverifikasi). Penjelasan AI bukan akar masalah yang terkonfirmasi.
- **CONTOH ASURANSI / PROYEK:** Runbook proyek: PipelineRunFailed → cek dashboard, monitoring.task_runs, log JSONL, diagnosis LLM; perbaiki penyebab; JANGAN commit watermark manual; jalankan run baru. Detail insiden disimpan di PostgreSQL (bukan label Prometheus).
- **KATA KUNCI YANG DITEKANKAN:** Restarting a job is not recovery. Recovery restores data integrity and business readiness.
- **PERTANYAAN KE PESERTA:** 'Kapan sebuah alert berubah menjadi incident?'
- **MISKONSEPSI UMUM:** 'Restart job = recovery.'
- **TRANSISI:** Cek pemahaman retry, recovery, dan rekonsiliasi.
- **DURASI:** 2 menit

### Slide 53 — Knowledge check 3 — retry, recovery and reconciliation
_H. Incident Prevention & Recovery · CORE · BARU · 1,5 menit_

- **TUJUAN:** Mengecek pemahaman retry/rerun, NO_RETRY, perhitungan backoff, dan rekonsiliasi.
- **KONSEP UTAMA & YANG DIJELASKAN:** Diskusi 2–3 menit; minta satu peserta menghitung backoff di papan. Jawaban di M4_Trainer_Teaching_Guide.md §9 (trainer only).
- **TRANSISI:** AI membantu deteksi dan investigasi — tetapi kontrol tetap utama.
- **DURASI:** 1,5 menit

### Slide 54 — AI helps detect and investigate; controls remain essential
_I. AI For Reliability · CORE · lama #33 · 4 menit_

- **TUJUAN:** Peserta tahu di mana AI memberi nilai dan batasnya.
- **KONSEP UTAMA & YANG DIJELASKAN:** AI melengkapi kontrol, tidak menggantikannya. Yang benar-benar ada di proyek: (1) deteksi anomali batch dari M3 yang flag-nya diekspor ke Prometheus dan memicu alert AbnormalBatchVolume; (2) diagnosis insiden oleh LLM pada evidence tersanitasi, output JSON tervalidasi, injeksi prompt di log terdeteksi dan dinetralkan, keputusan tetap di human review. Yang TIDAK ada: model anomali operasional (durasi/retry) dan prediksi kegagalan.
- **ALASAN FUNDAMENTAL:** Mendeteksi perilaku tidak biasa tidak sama dengan memprediksi kapan pipeline gagal. Klaim prediksi butuh pengembangan dan validasi model tersendiri.
- **CONTOH ASURANSI / PROYEK:** Skenario D: LLM menyimpulkan kegagalan publish 'appears to be an access or configuration issue rather than a blocking data-quality rule' — itu hipotesis berbasis evidence, bukan akar masalah terverifikasi. Detail integrasi LLM di M5.
- **KATA KUNCI YANG DITEKANKAN:** AI can improve detection and investigation, but reliable engineering controls remain essential.
- **PERTANYAAN KE PESERTA:** 'Apakah flag anomali berarti data salah?'
- **MISKONSEPSI UMUM:** 'AI memprediksi kegagalan.'
- **TRANSISI:** Semua digabung: arsitektur terintegrasi dan empat skenario.
- **DURASI:** 4 menit

### Slide 55 — Integrated observability architecture and tested scenarios
_K. Integrated Case · CORE · lama #34 · 2 menit_

- **TUJUAN:** Peserta melihat semua komponen bekerja bersama.
- **KONSEP UTAMA & YANG DIJELASKAN:** Bedakan lima aliran agar diagram tidak membingungkan: data bisnis, orkestrasi, metrik, alert, investigasi. Lalu telusuri skenario.
- **CONTOH ASURANSI / PROYEK:** Skenario A–D semua memenuhi ekspektasinya (4/4, 9/9, 8/8, 10/10; scenario_summary.md, eksekusi 2026-12-11). A: 87 klaim, 0 karantina, 87 publish. C: lonjakan 116 vs baseline 36 dan batch kosong 0 vs baseline 34,5 — keduanya ditandai robust_seasonal (pending review), run tidak diblokir. Durasi abnormal: rule ada (300 s) tetapi tidak dieksekusi.
- **PERTANYAAN KE PESERTA:** 'Skenario mana yang paling mirip dengan masalah di tempat kerja Anda?'
- **MISKONSEPSI UMUM:** 'Satu skenario sukses cukup sebagai bukti.'
- **TRANSISI:** Sekarang Anda menjalankannya: praktik terpandu.
- **DURASI:** 2 menit

### Slide 56 — Guided practice (32 minutes): query, alert, fail, recover
_L. Guided Practice · CORE · lama #35 · 26 menit_

- **TUJUAN:** Praktik terpandu yang realistis.
- **KONSEP UTAMA & YANG DIJELASKAN:** LAB.md dirancang 60–75 menit; blok praktik 32 menit = 26 menit di slide ini + Demo 2–4 yang sudah dibawakan di slide 30, 32, 37. Jalur Inti (semua OS): Langkah 1, 2, 5. Jalur Lengkap (exporter/Prometheus/Grafana): Langkah 3, 4, 6 — trainer mendemokan bila peserta tidak bisa menjalankan.
- **MEKANISME TEKNIS:** Perintah terverifikasi (LAB.md): python 17_Praktikum/jalankan_sql.py 17_Praktikum/M4_Pipeline_Reliability/latihan/m4_q2_top_dq_rules.sql --tampil; python 17_Praktikum/cek.py M4; bash 13_Infrastructure/native/observability.sh start | status; python 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py; curl -X POST http://127.0.0.1:9090/-/reload; python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject fatal:warehouse_publish; python 04_Data_Engineering_Fundamentals/step05_incremental_load.py.
- **CONTOH ASURANSI / PROYEK:** Expected output menurut LAB.md: top DQ rules didominasi referential integrity (*_EXISTS); run 1 FAILED dengan before.fact_claim_rows = after.fact_claim_rows; rerun SUCCESS dan fact_claim bertambah sekali; PipelineRunFailed firing dalam ±30 detik (Jalur Lengkap). Demo 2–4 sudah ditunjukkan di slide masing-masing, sehingga menit 14–20 dipakai peserta untuk M4.5 (memuat rule).
- **KATA KUNCI YANG DITEKANKAN:** Jangan menampilkan folder kunci/ atau file .env. Grafana dibuka dalam mode viewer.
- **PERTANYAAN KE PESERTA:** 'Siapa yang sudah melihat PipelineRunFailed firing di Prometheus Anda?'
- **MISKONSEPSI UMUM:** 'Jalur Lengkap wajib untuk semua peserta.'
- **TRANSISI:** Output resmi: Monitoring Dashboard Concept.
- **DURASI:** 26 menit

### Slide 57 — Monitoring Dashboard Concept: questions, metrics, layout, alerts
_M. Monitoring Dashboard Concept · CORE · lama #36 · 3 menit_

- **TUJUAN:** Peserta tahu bentuk output resmi dan bisa mengadaptasinya.
- **KONSEP UTAMA & YANG DIJELASKAN:** Konsep dashboard dimulai dari tujuan dan pengguna, lalu pertanyaan operasional, katalog metrik, tata letak lima area, matriks alert, dan arsitektur. Contoh lengkap berbasis proyek ada di M4_Monitoring_Dashboard_Concept.md dan katalog metrik di M4_Monitoring_Metric_Catalog.md. Lembar kerja peserta: latihan/m4_dashboard_konsep.md (cek.py M4).
- **KATA KUNCI YANG DITEKANKAN:** Ambang ilustratif harus diberi label ilustratif; ambang proyek (300 s, 26 jam, 0,1) adalah konfigurasi pelatihan.
- **PERTANYAAN KE PESERTA:** 'Panel mana yang akan Anda buang dari 5 dashboard bawaan, dan kenapa?'
- **MISKONSEPSI UMUM:** 'Semua metrik harus jadi alert.'
- **TRANSISI:** Ringkasan, knowledge check, dan penutup Hari 1.
- **DURASI:** 3 menit

### Slide 58 — Monitor. Detect. Alert. Prevent. Recover.
_N. Summary · CORE · lama #37 · 4 menit_

- **TUJUAN:** Merangkum, menguji pemahaman, dan menutup Hari 1.
- **KONSEP UTAMA & YANG DIJELASKAN:** Rangkum lima kemampuan: monitor, detect, alert, prevent, recover. Beri 1–2 menit untuk lima pertanyaan knowledge check di slide; konfirmasi jawaban lisan peserta. Kunci jawaban dan pembahasan ada di M4_Trainer_Teaching_Guide.md §9 (trainer only, tidak ikut paket peserta).
- **PERTANYAAN KE PESERTA:** Gunakan lima pertanyaan di slide; minta jawaban lisan singkat.
- **TRANSISI:** Hari 1: M1 menunjukkan bagaimana data mengalir; M2 bagaimana AI membantu SQL; M3 bagaimana kualitas data dilindungi; M4 bagaimana pipeline dimonitor dan dijaga andal. Kita sekarang bisa membangun, memvalidasi, dan memonitor pipeline. Pertanyaan Hari 2: bagaimana AI menjadi komponen yang dieksekusi di dalam workflow enterprise otomatis? → M5 — AI in Data Pipeline & Workflow.
- **DURASI:** 4 menit

### Slide 59 — References
_References · OPTIONAL_REFERENCE · lama #38 · 0 menit_

- **TUJUAN:** Sumber yang bisa diverifikasi.
- **KONSEP UTAMA & YANG DIJELASKAN:** Referensi eksternal diperiksa 3 Desember 2026. Tidak perlu dibacakan.
- **PERTANYAAN KE PESERTA:** —
- **TRANSISI:** —
- **DURASI:** 0 menit
