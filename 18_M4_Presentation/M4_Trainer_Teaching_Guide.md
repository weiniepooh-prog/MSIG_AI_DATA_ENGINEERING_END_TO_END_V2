# M4 — Pipeline Reliability · Panduan Mengajar Trainer

Modul: Day 1 · M4 · 14.45–17.00 (135 menit) · Applied AI Enterprise Training Program — AI for Data Engineering · MSIG Life × MAXY Academy
Deck: `M4_Pipeline_Reliability_MSIG.pptx` (38 slide; speaker notes identik dengan bagian 10 dokumen ini).

> Semua data, skenario, metrik, ambang, dan screenshot berasal dari proyek pelatihan SINTETIS. Jangan menyebutnya sebagai lingkungan produksi MSIG Life. Jangan membuka file `.env`, folder `kunci/`, atau `02_Synthetic_Data/trainer_only/` di proyektor. Grafana dibuka dalam mode viewer anonim.

## 1. Prinsip mengajar

**"You cannot reliably operate a pipeline that you cannot observe."**

Jangan membuka modul dengan Prometheus atau Grafana. Urutan wajib: dampak bisnis → definisi reliability → apa yang dimonitor → bagaimana metrik dihasilkan → bagaimana dikumpulkan dan disimpan (Prometheus) → bagaimana divisualisasikan (Grafana) → deteksi → alert → pencegahan → pemulihan → peningkatan. AI dibahas paling akhir sebagai peningkatan, bukan pengganti kontrol rekayasa.

Pembeda yang harus selalu jelas: konsep fundamental · contoh ilustratif (badge ILLUSTRATIVE) · implementasi yang ada · hasil eksekusi tervalidasi (EXECUTED) · konsep yang tidak diimplementasikan (CONCEPT ONLY).

## 2. Alur cerita lengkap

1. **Konteks bisnis** (slide 3–4): kualitas data ≠ reliability; skenario data mart klaim basi; tujuh pertanyaan reliability.
2. **Fondasi reliability** (5–7): definisi dan istilah terkait; lima kategori kegagalan dengan respons berbeda; SLI/SLO/SLA, MTTD/MTTR.
3. **Monitoring & observability** (8–10): monitoring vs observability dan loop umpan balik; metrics/logs/traces (tracing tidak ada); tiga lapisan monitoring.
4. **Apa yang dimonitor** (11–14): kebutuhan dulu; data mentah ≠ metadata ≠ metrik; enam kategori metrik dengan nama nyata; definisi metrik + rekonsiliasi 17.191 = 374 + 151 + 16.666; checkpoint di setiap tahap.
5. **Time series & Prometheus** (15–18): time-series vs OLTP; jalur exporter persisten (bukan scrape task yang sudah selesai; Pushgateway tidak dipakai); anatomi dan tipe metrik + kardinalitas; konfigurasi, rule, PromQL, bukti.
6. **Grafana** (19–22): peran tiap tool; query → panel → dashboard; lima dashboard; membaca dashboard nyata dan kelemahan desainnya.
7. **Alerting** (23–26): anatomi rule; enam jenis kondisi (10 rule nyata); siklus alert dan apa yang tidak di-deploy; alert fatigue dan eskalasi.
8. **Pencegahan & pemulihan** (27–32): leading vs lagging; kontrol pencegahan; retry + idempotency; watermark (bukti skenario D); DAG dan status jujur; insiden, RCA, pemulihan aman.
9. **AI** (33): yang diimplementasikan vs konseptual; batas.
10. **Kasus terintegrasi** (34) → **praktik terpandu** (35) → **Monitoring Dashboard Concept** (36) → **ringkasan, knowledge check, penutup Hari 1, jembatan ke M5** (37).

## 3. Alokasi waktu

| Bagian | Slide | Menit |
|---|---|---:|
| Introduction | 1–2 | 1,5 |
| A. Business Context | 3–4 | 3,5 |
| B. Reliability Fundamentals | 5–7 | 5 |
| C. Monitoring & Observability | 8–10 | 10 |
| D. What to Monitor | 11–14 | 15 |
| E. Time Series & Prometheus | 15–18 | 15 |
| F. Grafana & Dashboards | 19–22 | 10 |
| G. Alerting | 23–26 | 10 |
| H. Incident Prevention & Recovery | 27–32 | 15 |
| I. AI for Reliability | 33 | 5 |
| K. Integrated Case | 34 | 3 |
| L. Guided Practice | 35 | 32 |
| M. Monitoring Dashboard Concept | 36 | 4 |
| N. Summary | 37 | 6 |
| References | 38 | 0 |
| **Total** | | **135** |

Pemetaan ke alokasi master prompt: bisnis + fondasi 10 · monitoring/observability 10 · metrik + checkpoint 15 · Prometheus 15 · Grafana 10 · alerting 10 · pencegahan + pemulihan 15 · AI 5 · kasus terintegrasi + praktik 35 · dashboard concept + ringkasan 10.

Jika terlambat: ringkas slide 10 (lapisan) dan 15 (time series) menjadi satu kalimat masing-masing; pada praktik, jalankan hanya Jalur Inti (Langkah 1, 2, 5) dan tunjukkan Jalur Lengkap dari screenshot di slide 18, 22, 25.

## 4. Panduan demonstrasi dan praktik (32 menit)

| Menit | Aktivitas | Siapa | Perintah / file (terverifikasi di LAB.md) | Yang ditunjukkan |
|---|---|---|---|---|
| 0–8 | Demo 1 + Latihan M4.2 · SQL monitoring | Trainer → peserta | `python 17_Praktikum/jalankan_sql.py 17_Praktikum/M4_Pipeline_Reliability/latihan/m4_q2_top_dq_rules.sql --tampil` (juga m4_q1_success_rate.sql, m4_q3_freshness.sql) | rule DQ teratas semuanya referential integrity (ASM_CLAIM_EXISTS 357, …) |
| 8–14 | Latihan M4.3 · alert rule | Peserta | lengkapi rule `StaleWarehouseData` di latihan; `python 17_Praktikum/cek.py M4` | `msig_watermark_age_seconds > 26 * 3600`, `for: 10m`, severity warning |
| 14–20 | Demo 2–4 · exporter, Prometheus, Grafana, muat rule | Trainer (Jalur Lengkap) | `bash 13_Infrastructure/native/observability.sh start` / `status`; `python 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py`; salin rule ke `13_Infrastructure/prometheus/praktikum_rules.yml`; `curl -X POST http://127.0.0.1:9090/-/reload` | /metrics (31 family), target UP, dashboard 1 dan 4, rule praktikum muncul di /alerts |
| 20–28 | Demo 5 · gagal dan pulih | Semua | `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject fatal:warehouse_publish` lalu `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py` | run FAILED; fact_claim tetap (uji LAB.md: 16.743); watermark tidak maju; PipelineRunFailed firing ±30–40 detik (Jalur Lengkap); rerun SUCCESS (16.743 → 16.774), alert hilang |
| 28–32 | Latihan M4.4 dimulai + Demo 6 | Peserta + trainer | `latihan/m4_dashboard_konsep.md` | tunjukkan flag anomali di dashboard 3; konsep 5 panel diselesaikan setelah kelas |

Catatan: LAB.md dirancang 60–75 menit; slot 32 menit. Jalur Inti (semua OS): Langkah 1, 2, 5. Jalur Lengkap (exporter/Prometheus/Grafana native): Langkah 3, 4, 6 — trainer mendemokan bila lingkungan peserta tidak mendukung.

Persiapan sebelum kelas: Lab M1–M3 selesai; `.venv/bin/python 13_Infrastructure/native/create_readonly_logins.py`; `bash 13_Infrastructure/native/observability.sh start`; buka Grafana 127.0.0.1:3000 (viewer) dan Prometheus 127.0.0.1:9090. Jangan menampilkan isi `.env` atau string koneksi data source.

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

## 9. Pertanyaan knowledge check dan jawaban

1. **Data mentah vs metrik monitoring?** Data mentah = record bisnis (klaim, polis, nasabah) di sumber/warehouse; metrik = angka operasional tentang proses (jumlah baris, durasi, rate, status) tanpa data pribadi.
2. **Kenapa tetap monitoring walau rule DQ lolos?** Rule DQ menilai isi data; reliability menilai apakah proses mengantar data lengkap dan tepat waktu — pipeline bisa gagal, terlambat, atau berhenti walau data benar.
3. **Prometheus vs Grafana?** Prometheus mengumpulkan, menyimpan, meng-query metrik dan mengevaluasi rule; Grafana memvisualisasikan data dari berbagai data source.
4. **Kenapa retry bisa menggandakan data?** Jika task gagal setelah menulis sebagian lalu diulang tanpa unique key/UPSERT/transaksi, baris yang sudah tertulis disisipkan lagi.
5. **Kenapa watermark tidak boleh maju setelah batch gagal?** Run berikutnya akan mulai setelah periode yang gagal, sehingga perubahan itu tidak pernah diproses lagi (data hilang).
6. (Bonus) **Monitoring vs alerting?** Monitoring merekam dan menampilkan; alerting memberi tahu saat kondisi membutuhkan tindakan.
7. (Bonus) **Kapan threshold statistik cukup tanpa ML?** Indikator sedikit, pola stabil, interpretabilitas penting.
8. (Bonus) **Apa yang divalidasi setelah recovery?** Jumlah baris (rekonsiliasi), total finansial, hasil quality check, freshness, lalu perbarui catatan insiden.

---

## 10. Penjelasan per slide (sama dengan speaker notes)

### Slide 1 — M4 — Pipeline Reliability
_Introduction · CORE · 0,5 menit_

- **TUJUAN:** Membuka M4 sebagai modul penutup Hari 1.
- **KONSEP UTAMA & YANG DIJELASKAN:** M3 memastikan data bisa dipercaya. Tetapi kontrol kualitas itu harus berjalan setiap kali pipeline berjalan, tepat waktu, dan bisa pulih jika gagal. M4 menjawab: bagaimana pipeline beroperasi andal, mendeteksi masalah lebih awal, dan pulih dengan aman? Prinsip modul: 'You cannot reliably operate a pipeline that you cannot observe.'
- **KATA KUNCI YANG DITEKANKAN:** Semua data, skenario, metrik, dan screenshot berasal dari proyek pelatihan SINTETIS, bukan sistem produksi MSIG Life.
- **TRANSISI:** Mari lihat pertanyaan sentral dan rencana 135 menit.
- **DURASI:** 0,5 menit

### Slide 2 — How do we keep a pipeline reliable — and prove it?
_Introduction · CORE · 1 menit_

- **TUJUAN:** Peserta paham arah modul dan output resmi.
- **KONSEP UTAMA & YANG DIJELASKAN:** Silabus resmi tiga butir: monitoring, alerting, incident prevention. Konsep pendukung — observability, metrics, SLI/SLO/SLA, incident management, retry, recovery, AI-assisted monitoring — hanya dipakai untuk mendukung tiga butir itu. Lima kemampuan yang menjadi kerangka: Monitor (tahu apa yang terjadi), Detect (mengenali kegagalan dan perilaku tidak biasa), Alert (memberi tahu orang/sistem yang tepat), Prevent (mengurangi peluang dan dampak insiden), Recover (memulihkan operasi sambil menjaga konsistensi data). Output resmi: Monitoring Dashboard Concept.
- **CARA MEMBACA VISUAL:** Time bar: konsep ±90 menit, praktik terpandu 35 menit, dashboard concept + ringkasan 10 menit.
- **TRANSISI:** Kita mulai dari hubungan M3 dan M4.
- **DURASI:** 1 menit

### Slide 3 — Trustworthy data is not enough — it must arrive reliably
_A. Business Context · CORE · 1,5 menit_

- **TUJUAN:** Peserta melihat bahwa kualitas data dan reliability adalah dua pertanyaan berbeda.
- **KONSEP UTAMA & YANG DIJELASKAN:** M3 menjawab 'apakah datanya benar?'. M4 menjawab 'apakah prosesnya mengantar data benar secara konsisten dan tepat waktu?'. Tiga kasus: run SUCCESS tetapi data salah (itulah sebabnya ada quality gate); data valid tetapi terlambat (laporan pagi sudah dibuka); pipeline gagal padahal data sumber benar.
- **CONTOH ASURANSI / PROYEK:** Skenario D proyek: semua task sampai quality gate SUCCESS (gate PASS_WITH_WARNINGS), lalu warehouse_publish gagal. Diagnosis LLM membaca evidence 'permission denied for warehouse.fact_claim' — masalah akses/konfigurasi, bukan masalah data.
- **KATA KUNCI YANG DITEKANKAN:** A failed pipeline is not always caused by poor data quality.
- **TRANSISI:** Seperti apa kegagalan dari sudut pandang bisnis?
- **DURASI:** 1,5 menit

### Slide 4 — Insurance scenario: the morning claims mart is stale
_A. Business Context · CORE · 2 menit_

- **TUJUAN:** Membangun urgensi dari dampak bisnis, bukan dari tool.
- **KONSEP UTAMA & YANG DIJELASKAN:** Ceritakan skenario ilustratif: data mart analisis klaim harus terbarui setiap pagi. Database sumber sempat tidak tersedia, ekstraksi gagal, staging tidak lengkap, warehouse tidak terbarui, dashboard bisnis menampilkan data kemarin tanpa tanda peringatan. Dampak: laporan klaim terlambat, keputusan manajemen memakai angka lama, rekonsiliasi keuangan tidak lengkap, investigasi bertambah, tenggat operasional terlewat.
- **CONTOH ASURANSI / PROYEK:** Bukti proyek yang mirip: pada skenario D, publish gagal secara sengaja. fact_claim tetap 17.069 baris sebelum dan sesudah (tidak ada data setengah jadi), watermark tidak bergerak (2026-07-10 19:51:38+07:00), lalu rerun berhasil. Data tetap benar — tetapi tanpa monitoring dan alert, bisnis tidak tahu datanya terlambat.
- **KATA KUNCI YANG DITEKANKAN:** Tujuh pertanyaan ini adalah kerangka modul: Monitor menjawab 1, 4; Detect 2, 3; Alert 5; Prevent 6; Recover 7.
- **TRANSISI:** Apa arti 'reliable' sebenarnya?
- **DURASI:** 2 menit

### Slide 5 — Reliability = expected data, on time, within requirements
_B. Reliability Fundamentals · CORE · 1,5 menit_

- **TUJUAN:** Peserta bisa mendefinisikan reliability dan membedakan istilah terkait.
- **KONSEP UTAMA & YANG DIJELASKAN:** Reliability dievaluasi terhadap kebutuhan bisnis, bukan terhadap 'script berjalan'. Bedakan: availability = sistem bisa dijalankan; reliability = sistem mengantar hasil yang benar tepat waktu secara konsisten; resilience = mampu menyerap gangguan; recoverability = mampu kembali ke kondisi benar; fault tolerance = tetap berjalan walau ada komponen gagal.
- **CONTOH ASURANSI / PROYEK:** Pipeline bisa 'available' tetapi gagal terus (tidak reliable). Sebaliknya, gagal sementara tetapi pulih otomatis tanpa melewati tenggat: skenario D, incremental_extract attempt 1 RETRY lalu attempt 2 SUCCESS — run tetap SUCCESS.
- **KATA KUNCI YANG DITEKANKAN:** A pipeline is not reliable merely because its scripts run.
- **TRANSISI:** Mengapa pipeline gagal?
- **DURASI:** 1,5 menit

### Slide 6 — Five failure categories — and each needs a different response
_B. Reliability Fundamentals · CORE · 1,5 menit_

- **TUJUAN:** Peserta mengklasifikasikan kegagalan sebelum memilih respons.
- **KONSEP UTAMA & YANG DIJELASKAN:** Lima kategori: sumber, pemrosesan, kualitas data, infrastruktur, dependensi. Kategori menentukan respons: error sementara layak di-retry; error deterministik (kolom hilang, logika salah, aturan kritis) harus dihentikan dan diinvestigasi.
- **CONTOH ASURANSI / PROYEK:** Proyek: OperationalError/timeout dianggap transient dan di-retry; kolom kontrak hilang → schema_validation menghentikan run (task ini tidak di-retry); gate FAIL di skenario B → BLOCKED; 'permission denied' saat publish di skenario D → FAILED; exporter tidak bisa membaca DB → alert ExporterDatabaseDown; pada full load evidence, anomaly_inference berjalan tanpa model aktif (NO_ACTIVE_MODEL) — contoh dependensi model.
- **KATA KUNCI YANG DITEKANKAN:** Different failure categories require different responses.
- **PERTANYAAN PESERTA & JAWABAN:** 'Apakah credential salah boleh di-retry?' — Tidak; retry hanya menunda dan bisa mengunci akun. Klasifikasikan sebagai non-retryable.
- **TRANSISI:** Untuk mengelola reliability kita harus mengukurnya: SLI, SLO, SLA.
- **DURASI:** 1,5 menit

### Slide 7 — SLI, SLO, SLA — measure, target, commit
_B. Reliability Fundamentals · CORE · 2 menit_

- **TUJUAN:** Peserta membedakan indikator, target, dan komitmen.
- **KONSEP UTAMA & YANG DIJELASKAN:** SLI adalah ukuran kuantitatif yang didefinisikan teliti. SLO adalah target untuk SLI. SLA adalah perjanjian dengan pengguna yang mencantumkan konsekuensi bila SLO tidak tercapai (Google SRE book). Contoh ilustratif: SLI = persentase hari dataset klaim terpublikasi lengkap sebelum 08.00; SLO = ≥ 99% per kuartal; SLA = komitmen formal ke unit bisnis dengan konsekuensi.
- **MEKANISME TEKNIS:** MTTD = rata-rata selang antara kegagalan mulai dan terdeteksi. MTTR = rata-rata waktu sampai layanan pulih (Recover atau Restore — sepakati definisinya, termasuk titik awal hitungan). Setiap metrik harus punya rumus dan periode pengukuran yang disepakati.
- **CONTOH ASURANSI / PROYEK:** Proyek memakai nama 'SLA' untuk ambang internal: durasi run 300 detik dan freshness 26 jam. Secara konsep ini lebih tepat disebut threshold/SLO internal pelatihan — bukan komitmen MSIG. MTTD/MTTR tidak dihitung otomatis di proyek; bisa diturunkan dari monitoring.incidents (created_at, resolved_at) — konseptual.
- **MISKONSEPSI UMUM:** 'SLA = target teknis.' SLA adalah komitmen formal; target internal adalah SLO.
- **TRANSISI:** Bagaimana kita mengamati semua ini? Monitoring dan observability.
- **DURASI:** 2 menit

### Slide 8 — Monitoring tracks the known; observability explains the unknown
_C. Monitoring & Observability · CORE · 3 menit_

- **TUJUAN:** Peserta membedakan monitoring dan observability.
- **KONSEP UTAMA & YANG DIJELASKAN:** Monitoring menjawab pertanyaan yang sudah kita ketahui sebelumnya (apakah run sukses, berapa lama, berapa baris). Observability adalah kemampuan menyelidiki pertanyaan baru yang belum terpikirkan, memakai bukti yang tersedia (metrics, log, run history). Contoh: dashboard memberi tahu run gagal (monitoring); log terstruktur + task_runs + run_id memungkinkan kita menemukan bahwa penyebabnya 'permission denied' (observability).
- **CARA MEMBACA VISUAL:** Loop umpan balik: eksekusi menghasilkan telemetry, dimonitor, terdeteksi, menjadi alert, diinvestigasi, dipulihkan, lalu diperbaiki agar tidak terulang.
- **KATA KUNCI YANG DITEKANKAN:** Monitoring should be actionable — a metric nobody acts on is noise.
- **MISKONSEPSI UMUM:** 'Punya dashboard berarti sudah observable.'
- **TRANSISI:** Bukti apa yang kita punya? Metrics, logs, traces.
- **DURASI:** 3 menit

### Slide 9 — Metrics, logs and traces answer different questions
_C. Monitoring & Observability · CORE · 3,5 menit_

- **TUJUAN:** Peserta tahu kapan memakai metric, log, atau trace.
- **KONSEP UTAMA & YANG DIJELASKAN:** Metric menjawab 'berapa / seberapa sering / tren'. Log menjawab 'apa yang terjadi tepat di titik itu'. Trace menjawab 'lewat komponen mana saja satu permintaan berjalan'. OpenTelemetry mendefinisikan trace sebagai jalur permintaan, metric sebagai pengukuran saat runtime, log sebagai catatan peristiwa.
- **CONTOH ASURANSI / PROYEK:** Proyek: metric tersimpan di monitoring.metrics dan diekspos ke Prometheus; log JSON tersanitasi (tidak ada email/NIK/API key — dicek governance). Contoh log nyata dari full load: '{"task_id": "quality_gate", "status": "SUCCESS", "message": "Task quality_gate succeeded in 2.71s", "data": {"decision": "PASS_WITH_WARNINGS", ...}}'. Tracing terdistribusi tidak diimplementasikan; korelasi dilakukan dengan run_id dan riwayat task.
- **KATA KUNCI YANG DITEKANKAN:** Do not call Airflow task history 'distributed tracing'.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kenapa error detail tidak disimpan di Prometheus?' — Prometheus untuk angka; teks error dan payload di log/PostgreSQL.
- **TRANSISI:** Tiga lapisan monitoring: infrastruktur, pipeline, data.
- **DURASI:** 3,5 menit

### Slide 10 — Infrastructure monitoring, pipeline monitoring, data observability
_C. Monitoring & Observability · CORE · 3,5 menit_

- **TUJUAN:** Peserta melihat bahwa monitoring infrastruktur saja tidak cukup.
- **KONSEP UTAMA & YANG DIJELASKAN:** Lapisan infrastruktur memeriksa mesin; lapisan pipeline memeriksa proses; lapisan data memeriksa hasilnya. Ketiganya saling melengkapi.
- **CONTOH ASURANSI / PROYEK:** Proyek fokus pada lapisan pipeline dan data. Lapisan infrastruktur hanya sebagian: kesehatan exporter dan target Prometheus. Tidak ada node exporter untuk CPU/memori/disk — sampaikan sebagai konsep yang perlu ditambahkan di enterprise.
- **KATA KUNCI YANG DITEKANKAN:** CPU and memory may be normal while the pipeline delivers incomplete data.
- **TRANSISI:** Sebelum memilih tool: apa yang harus dimonitor?
- **DURASI:** 3,5 menit

### Slide 11 — Start from requirements; monitor numbers about the data
_D. What to Monitor · CORE · 4 menit_

- **TUJUAN:** Peserta paham bahwa monitoring dimulai dari kebutuhan, dan metrik bukan data mentah.
- **KONSEP UTAMA & YANG DIJELASKAN:** Urutan mengajar: (1) pipeline memindahkan data asuransi nyata; (2) kita perlu tahu apakah prosesnya sehat; (3) kita mendefinisikan indikator numerik; (4) indikator itu menjadi metrik monitoring; (5) metrik berbeda dengan record nasabah. Langkah pertama bukan memilih tool, tetapi menjawab pertanyaan kebutuhan.
- **ALASAN FUNDAMENTAL:** Sistem monitoring menyimpan indikator operasional numerik karena murah, cepat diagregasi, dan tidak mengandung data pribadi. Record klaim lengkap tetap di sistem sumber/warehouse dengan kontrol aksesnya sendiri.
- **CONTOH ASURANSI / PROYEK:** Satu metrik: 'failures +1'. Satu log: 'database connection timed out'. Satu incident record: 'daily claims pipeline failed during extraction, requires investigation'. Satu laporan validasi: dq_report JSON per run. Masing-masing disimpan di tempat berbeda.
- **KATA KUNCI YANG DITEKANKAN:** Metrics are different from raw business data.
- **TRANSISI:** Kategori metrik apa yang kita butuhkan?
- **DURASI:** 4 menit

### Slide 12 — Six metric categories — mapped to the 31 exported metric families
_D. What to Monitor · CORE · 4 menit_

- **TUJUAN:** Peserta mengenali kategori metrik dan nama metrik nyata.
- **KONSEP UTAMA & YANG DIJELASKAN:** Telusuri enam kategori. Tekankan bahwa nama-nama ini benar-benar ada di exporter proyek (31 metric family pada evidence, tanpa label berkardinalitas tinggi). Metrik AI bersifat operasional: durasi inference, jumlah request LLM per mode, flag anomali — bukan kualitas model.
- **CONTOH ASURANSI / PROYEK:** Model version tidak dijadikan label Prometheus; disimpan di monitoring.anomaly_results dan registry (tempat yang tepat).
- **KATA KUNCI YANG DITEKANKAN:** Use the project's metric names in the dashboard concept — do not invent new ones.
- **TRANSISI:** Setiap metrik butuh definisi; rekonsiliasi adalah yang paling penting.
- **DURASI:** 4 menit

### Slide 13 — A metric needs a definition — reconciliation as the worked example
_D. What to Monitor · CORE · 3,5 menit_

- **TUJUAN:** Peserta bisa menulis definisi metrik dan memahami rekonsiliasi.
- **KONSEP UTAMA & YANG DIJELASKAN:** Tanpa definisi, dua orang bisa menghitung 'records processed' dengan cara berbeda. Isi kartu definisi: nama, tujuan bisnis, rumus, unit, sumber, frekuensi, perilaku normal, ambang, pemilik, tindakan.
- **MEKANISME TEKNIS:** Rekonsiliasi memastikan setiap baris yang diekstrak bisa dipertanggungjawabkan: dipublikasikan, dikarantina, atau dibuang sebagai duplikat. Jika selisih ≠ 0, ada baris yang hilang atau ganda.
- **CONTOH ASURANSI / PROYEK:** Ilustratif 100.000 = 98.000 + 2.000. Nyata (full load V1 klaim): 17.191 = 374 + 151 + 16.666, selisih 0, PASS. Di Prometheus: msig_reconciliation_last_status = 1 per tabel; alert ReconciliationFailed jika 0.
- **KATA KUNCI YANG DITEKANKAN:** A successful database write does not prove completeness — reconciliation does.
- **TRANSISI:** Di mana kita mengukur? Monitoring checkpoints.
- **DURASI:** 3,5 menit

### Slide 14 — Monitoring checkpoints at task level and pipeline level
_D. What to Monitor · CORE · 3,5 menit_

- **TUJUAN:** Peserta melihat bahwa metrik dihasilkan di setiap tahap, bukan hanya di akhir.
- **KONSEP UTAMA & YANG DIJELASKAN:** Setiap task dijalankan melalui run_task yang mencatat attempt, status, durasi, rows_in/out, dan error tersanitasi ke monitoring.task_runs, serta menulis task_duration_seconds. Di akhir run, update_metrics merangkum rows_extracted_total, rows_published_total, rows_quarantined_total, duplicates_removed_total, quality_score, watermark_lag_hours.
- **ALASAN FUNDAMENTAL:** Visibilitas level task menunjukkan DI MANA masalah terjadi; level pipeline menunjukkan APAKAH tujuan bisnis tercapai.
- **TRANSISI:** Sekarang mekanismenya: time-series data dan Prometheus.
- **DURASI:** 3,5 menit

### Slide 15 — Time-series data: the history that makes trends visible
_E. Time Series & Prometheus · CORE · 3,5 menit_

- **TUJUAN:** Peserta paham time-series dan perbedaan dengan database operasional.
- **KONSEP UTAMA & YANG DIJELASKAN:** Satu angka hari ini tidak cukup; kita perlu histori untuk melihat tren. Tabel ilustratif: durasi naik 10 → 12 → 15 → 25 menit, padahal volume relatif stabil — tanda degradasi.
- **ALASAN FUNDAMENTAL:** Database operasional menyimpan entitas bisnis dan transaksi; time-series database menyimpan pengukuran berstempel waktu dan dioptimalkan untuk query rentang waktu dan agregasi. Prometheus sendiri menyatakan tidak cocok bila butuh akurasi 100% (misalnya billing per request).
- **CONTOH ASURANSI / PROYEK:** Proyek tetap memakai schema PostgreSQL monitoring.* untuk run history, error, rekonsiliasi, dan insiden — detail yang tidak cocok disimpan di Prometheus.
- **TRANSISI:** Bagaimana metrik pipeline sampai ke Prometheus?
- **DURASI:** 3,5 menit

### Slide 16 — How pipeline metrics reach Prometheus: a persistent exporter
_E. Time Series & Prometheus · CORE · 4 menit_

- **TUJUAN:** Peserta memahami mekanisme pengumpulan metrik yang sebenarnya di proyek.
- **KONSEP UTAMA & YANG DIJELASKAN:** Prometheus tidak mengerti tabel asuransi atau script Python; Data Engineer harus mendefinisikan dan menginstrumentasi metrik. Di proyek, task pipeline berumur pendek: begitu selesai, prosesnya hilang. Karena Prometheus menarik (pull) data lewat HTTP, task itu tidak bisa di-scrape. Solusi proyek: task menulis state ke PostgreSQL, lalu exporter persisten mengubah state terbaru menjadi metrik setiap kali di-scrape.
- **ALASAN FUNDAMENTAL:** Pushgateway adalah alternatif untuk batch job level layanan, tetapi dokumentasi Prometheus memperingatkan: ia tidak pernah melupakan series yang di-push dan kehilangan metrik 'up' otomatis. Proyek memilih exporter + database.
- **MEKANISME TEKNIS:** Exporter memakai custom collector: setiap scrape menjalankan query ke monitoring.* dengan role read-only. Jika DB tidak bisa dibaca, exporter tetap melayani dan mengembalikan msig_exporter_db_up = 0 (dipantau alert ExporterDatabaseDown).
- **MISKONSEPSI UMUM:** 'Prometheus bisa scrape script Python setelah selesai.' Tidak bisa.
- **TRANSISI:** Seperti apa satu metrik di dalam Prometheus?
- **DURASI:** 4 menit

### Slide 17 — Metric anatomy, metric types and the cardinality rule
_E. Time Series & Prometheus · CORE · 4 menit_

- **TUJUAN:** Peserta membaca struktur metrik dan memilih tipe yang benar.
- **KONSEP UTAMA & YANG DIJELASKAN:** Uraikan contoh nyata: nama metrik (dengan unit dasar 'seconds'), label pipeline, nilai, dan timestamp yang ditambahkan saat scrape. Label membedakan time series yang berkaitan.
- **ALASAN FUNDAMENTAL:** Dokumentasi Prometheus: setiap kombinasi label membuat time series baru; jangan pakai label untuk nilai tak terbatas seperti user ID. Claim ID sebagai label = jutaan series + kebocoran data pribadi.
- **MEKANISME TEKNIS:** Counter hanya naik (atau reset saat proses restart) — cocok untuk total run, kegagalan, retry. Gauge bisa naik-turun — cocok untuk durasi terakhir, lag, jumlah insiden terbuka. Histogram memasukkan observasi ke bucket sehingga distribusi/quantile bisa dihitung; summary menghitung quantile di sisi klien. Proyek hanya memakai counter dan gauge.
- **CONTOH ASURANSI / PROYEK:** Catatan desain: counter proyek dihitung dari count(*) tabel run; jika baris lama dihapus oleh retensi, nilainya bisa turun — PromQL memperlakukannya sebagai reset. Ini detail yang perlu diketahui saat desain retensi.
- **KATA KUNCI YANG DITEKANKAN:** Do not confuse cumulative counters with per-batch gauges.
- **TRANSISI:** Bagaimana Prometheus dikonfigurasi dan di-query di proyek.
- **DURASI:** 4 menit

### Slide 18 — Prometheus in the project: scrape, store, query, evaluate
_E. Time Series & Prometheus · CORE · 3,5 menit_

- **TUJUAN:** Peserta memahami komponen Prometheus tanpa menghafal sintaks.
- **KONSEP UTAMA & YANG DIJELASKAN:** Komponen: aplikasi terinstrumentasi (pipeline → monitoring DB), exporter, endpoint scrape, konfigurasi scrape, server Prometheus, penyimpanan time-series, PromQL, recording rules (menyimpan hasil query yang sering dipakai), alerting rules. Alertmanager tidak di-deploy di proyek.
- **MEKANISME TEKNIS:** Pull: setiap 15 detik Prometheus mengambil /metrics dari exporter. Recording rule menghitung rasio sukses dan jam sejak sukses terakhir. rate()/increase() hanya untuk counter karena fungsi ini menafsirkan penurunan sebagai reset.
- **CARA MEMBACA VISUAL:** Screenshot nyata: target msig_pipeline_exporter dan prometheus UP; query msig_batch_metric{metric="claim_count"} = 37 (pada saat capture).
- **CONTOH ASURANSI / PROYEK:** Ambang 93600 detik = 26 jam × 3600 — sama dengan freshness_sla_hours di config.
- **TRANSISI:** Prometheus menyimpan dan mengevaluasi; Grafana menyajikan. Apa bedanya?
- **DURASI:** 3,5 menit

### Slide 19 — Tool roles: orchestrate, process, store, collect, visualise
_F. Grafana & Dashboards · CORE · 2,5 menit_

- **TUJUAN:** Peserta tidak lagi mencampur Prometheus dan Grafana.
- **KONSEP UTAMA & YANG DIJELASKAN:** Analogi: Prometheus adalah sistem pengumpul dan penyimpan metrik; Grafana adalah platform dashboard yang menyajikannya. Batas analogi: Prometheus punya UI query/grafik sederhana dan mengevaluasi alert; Grafana juga bisa membuat alert dan membaca banyak sumber selain Prometheus (di proyek: PostgreSQL).
- **KATA KUNCI YANG DITEKANKAN:** Airflow orchestrates. Prometheus collects and stores metrics. Grafana visualizes. PostgreSQL keeps detailed history.
- **MISKONSEPSI UMUM:** 'Grafana menyimpan metrik.' Grafana membaca dari data source.
- **TRANSISI:** Bagaimana query menjadi panel?
- **DURASI:** 2,5 menit

### Slide 20 — From query to panel to dashboard — choose the right visual
_F. Grafana & Dashboards · CORE · 2,5 menit_

- **TUJUAN:** Peserta memahami cara kerja dashboard.
- **KONSEP UTAMA & YANG DIJELASKAN:** Urutan: (1) metrik sudah ada di data source; (2) Grafana terhubung ke data source; (3) query menghasilkan data; (4) panel mengubahnya menjadi visual dengan unit dan ambang; (5) beberapa panel membentuk dashboard; (6) Data Engineer menafsirkan.
- **CONTOH ASURANSI / PROYEK:** Dashboard proyek dibuat sebagai kode (build_dashboards.py → JSON) dan di-provision otomatis. Kredensial data source diambil dari environment variable — jangan pernah ditampilkan.
- **KATA KUNCI YANG DITEKANKAN:** Not every metric should use the same visualization.
- **TRANSISI:** Lima dashboard proyek dan prinsip desainnya.
- **DURASI:** 2,5 menit

### Slide 21 — Five implemented dashboards answer five operational questions
_F. Grafana & Dashboards · CORE · 2 menit_

- **TUJUAN:** Peserta melihat dashboard nyata dan prinsip desainnya.
- **KONSEP UTAMA & YANG DIJELASKAN:** Setiap dashboard punya satu pertanyaan utama. Pertanyaan yang harus terjawab cepat: sehat? kapan sukses terakhir? data segar? berapa data diproses? ada task gagal? kualitas memburuk? ada anomali? perlu tindakan?
- **CONTOH ASURANSI / PROYEK:** Evidence verifikasi (observability_verification.json): 49 panel — 40 berbasis Prometheus (semuanya mengembalikan data) dan 9 berbasis PostgreSQL (tabel/riwayat). Insiden dan request LLM di dashboard 5 berasal dari skenario B/D dan lab sebelumnya.
- **KATA KUNCI YANG DITEKANKAN:** Avoid dashboards with many charts but no operational purpose.
- **TRANSISI:** Mari baca satu dashboard dengan benar.
- **DURASI:** 2 menit

### Slide 22 — Reading the actual Pipeline Overview and Freshness dashboards
_F. Grafana & Dashboards · CORE · 3 menit_

- **TUJUAN:** Peserta bisa membaca dashboard nyata dan mengkritisi desainnya.
- **KONSEP UTAMA & YANG DIJELASKAN:** Baca panel satu per satu: metrik yang di-query, perilaku normal, perilaku abnormal, tindakan. Rasio sukses 69,4% terlihat rendah karena mencakup run uji kegagalan yang disengaja (pytest_fatal, skenario) — konteks penting sebelum panik.
- **CONTOH ASURANSI / PROYEK:** Kelemahan desain nyata: panel 'Time since watermark commit' berwarna merah untuk 3,78 menit karena panel tidak diberi ambang — warna tanpa makna menyesatkan. 'Runs in progress = 1' pada saat capture: perlu dicek apakah ada run yang tertinggal berstatus RUNNING.
- **KATA KUNCI YANG DITEKANKAN:** Every color must mean something; every panel must lead to an action.
- **TRANSISI:** Dashboard butuh orang yang menonton. Alert tidak.
- **DURASI:** 3 menit

### Slide 23 — Monitoring observes, alerting calls someone: rule anatomy
_G. Alerting · CORE · 3 menit_

- **TUJUAN:** Peserta bisa membedah alert rule.
- **KONSEP UTAMA & YANG DIJELASKAN:** Komponen alert rule: metrik, kondisi, ambang, interval evaluasi, durasi evaluasi ('for'), severity, tujuan notifikasi, pemilik, instruksi investigasi. Di proyek, owner dan instruksi diletakkan di runbook (link di annotation), bukan di rule.
- **MEKANISME TEKNIS:** 'for: 10m' berarti kondisi harus bertahan 10 menit sebelum firing, supaya alert tidak berkedip (flapping). Rule tanpa 'for' aktif pada evaluasi pertama.
- **CONTOH ASURANSI / PROYEK:** Hanya ExporterDatabaseDown yang memakai 'for: 1m'. Rule lain langsung firing — masuk akal untuk kondisi status run terakhir, tetapi perlu ditinjau untuk metrik yang berfluktuasi.
- **TRANSISI:** Kondisi apa saja yang layak di-alert?
- **DURASI:** 3 menit

### Slide 24 — Six kinds of alert conditions — all present in the project
_G. Alerting · CORE · 2,5 menit_

- **TUJUAN:** Peserta mengenali jenis alert dan memilih ambang yang tepat.
- **KONSEP UTAMA & YANG DIJELASKAN:** Telusuri 10 alert rule proyek dan kelompokkan ke enam jenis. 'absent()' penting: jika metrik tiba-tiba hilang, itu juga masalah (exporter mati).
- **ALASAN FUNDAMENTAL:** Ambang statis cocok untuk aturan bisnis yang jelas (durasi maksimal, freshness 26 jam). Ambang dinamis/statistik cocok untuk perilaku yang berubah musiman (volume klaim per hari-minggu — M3). ML tidak diperlukan untuk aturan sederhana.
- **CONTOH ASURANSI / PROYEK:** AbnormalBatchVolume adalah jembatan M3 → M4: flag dari detektor M3 menjadi alert, dengan severity warning dan pesan 'investigate, do not auto-reject'.
- **TRANSISI:** Apa yang terjadi setelah kondisi bernilai benar?
- **DURASI:** 2,5 menit

### Slide 25 — Alert lifecycle — and what is (not) deployed for notification
_G. Alerting · CORE · 2,5 menit_

- **TUJUAN:** Peserta paham siklus alert dan tidak mengklaim notifikasi yang tidak ada.
- **KONSEP UTAMA & YANG DIJELASKAN:** Bedakan empat hal: state evaluasi (pending/firing), pengiriman notifikasi, acknowledgment manusia, dan penyelesaian insiden. Acknowledgment tidak otomatis menyelesaikan insiden.
- **MEKANISME TEKNIS:** Prometheus mengevaluasi alerting rule; untuk notifikasi ia bisa mengirim ke Alertmanager yang mengelompokkan, merutekan, menghapus duplikat, dan menyenyapkan alert. Grafana Alerting punya konsep serupa: contact point dan notification policy.
- **CONTOH ASURANSI / PROYEK:** Proyek sengaja tidak mengonfigurasi kanal eksternal (email/Teams/Slack). Alert terlihat di UI Prometheus; notifikasi aplikasi ditulis ke file lokal dan tabel monitoring.alerts. Riwayat nyata: QualityGateFailed, AbnormalBatchVolume, PipelineRunFailed, OpenCriticalIncident pernah firing (alert_firing_history.json).
- **KATA KUNCI YANG DITEKANKAN:** Do not claim notifications work unless evidence exists.
- **TRANSISI:** Terlalu banyak alert sama berbahayanya dengan terlalu sedikit.
- **DURASI:** 2,5 menit

### Slide 26 — Alert fatigue, routing and escalation
_G. Alerting · CORE · 2 menit_

- **TUJUAN:** Peserta menyadari bahaya alert fatigue.
- **KONSEP UTAMA & YANG DIJELASKAN:** Alert yang terlalu banyak membuat tim berhenti membacanya, sehingga alert kritis terlewat. Setiap alert harus punya severity, pemilik, dan tindakan.
- **CONTOH ASURANSI / PROYEK:** Dashboard anomali menunjukkan 61 anomali menunggu review pada saat capture. Jika antrian review tidak pernah dikosongkan, itu tanda threshold atau proses review perlu dievaluasi (ingat M3: kalibrasi threshold).
- **KATA KUNCI YANG DITEKANKAN:** Critical alerts must remain visible and actionable.
- **PERTANYAAN PESERTA & JAWABAN:** Diskusi LAB: alert mana yang harus membangunkan orang jam 2 pagi? Jawaban yang baik: yang mengancam tenggat atau integritas data (PipelineRunFailed, ReconciliationFailed, ExporterDatabaseDown); yang lain cukup jam kerja (HighDuplicateRate, AbnormalBatchVolume).
- **TRANSISI:** Alert bersifat reaktif. Bisakah bertindak lebih awal? Incident prevention.
- **DURASI:** 2 menit

### Slide 27 — From reactive to proactive: watch leading indicators
_H. Incident Prevention & Recovery · CORE · 2,5 menit_

- **TUJUAN:** Peserta melihat nilai indikator awal.
- **KONSEP UTAMA & YANG DIJELASKAN:** Reaktif: pipeline harian gagal, alert berbunyi, tim merespons. Proaktif: monitoring menunjukkan durasi naik perlahan beberapa hari; tim menyelidiki sebelum tenggat terlewat. Indikator lagging memberi tahu masalah sudah terjadi; indikator leading memberi tanda risiko meningkat.
- **CARA MEMBACA VISUAL:** Grafik ilustratif: durasi naik dari 10 ke 24 menit; garis peringatan 20 menit, batas 30 menit.
- **CONTOH ASURANSI / PROYEK:** Di proyek, leading indicator yang tersedia: msig_task_retries_total (frekuensi retry), msig_watermark_source_lag_seconds, quality_score per run. Tren durasi historis per task belum divisualisasikan sebagai time series — ide perbaikan.
- **KATA KUNCI YANG DITEKANKAN:** Incident prevention reduces risk but cannot guarantee that failures never happen.
- **TRANSISI:** Kontrol rekayasa apa yang mencegah insiden?
- **DURASI:** 2,5 menit

### Slide 28 — Preventive engineering controls built into the project
_H. Incident Prevention & Recovery · CORE · 2 menit_

- **TUJUAN:** Peserta melihat kontrol pencegahan konkret.
- **KONSEP UTAMA & YANG DIJELASKAN:** Untuk setiap kontrol jelaskan: kegagalan apa yang ditangani, cara kerja, di mana tempatnya, keterbatasannya. Contoh: timeout mencegah task menggantung selamanya, tetapi timeout terlalu pendek bisa memotong pekerjaan sah.
- **CONTOH ASURANSI / PROYEK:** Diskusi LAB: tiga kontrol yang MENCEGAH (bukan hanya mendeteksi): quality gate yang memblok publikasi, publish atomik, watermark yang hanya dikomit setelah rekonsiliasi.
- **KATA KUNCI YANG DITEKANKAN:** Controls that prevent bad data from reaching reports are worth more than alerts after the fact.
- **TRANSISI:** Retry sangat berguna — dan berbahaya tanpa idempotency.
- **DURASI:** 2 menit

### Slide 29 — Retry only what is retryable — and make reruns idempotent
_H. Incident Prevention & Recovery · CORE · 3 menit_

- **TUJUAN:** Peserta tahu kapan retry dan mengapa idempotency wajib.
- **KONSEP UTAMA & YANG DIJELASKAN:** Retry cocok untuk kegagalan sementara. Parameter: jumlah percobaan, jeda, exponential backoff (jeda berlipat), batas maksimum, kelayakan retry, timeout. Kegagalan deterministik harus dieskalasi, bukan diulang.
- **MEKANISME TEKNIS:** Proyek: jeda = min(8, 1 × 2^(i−1)) × acak(0,5–1,5) — jitter mencegah banyak task mencoba ulang bersamaan. Error diklasifikasikan oleh _is_transient(); kegagalan quality gate adalah exception khusus yang tidak pernah di-retry.
- **CONTOH ASURANSI / PROYEK:** Ilustratif: 10.000 klaim, gagal setelah sebagian tertulis; rerun tanpa proteksi menyisipkan sebagian dua kali. Proyek mencegahnya: staging delete-then-insert per run_id, warehouse UPSERT dengan guard source_updated_at, publish dalam satu transaksi. Test proyek: test_incremental_rerun_is_idempotent.
- **KATA KUNCI YANG DITEKANKAN:** Retry without idempotency can create new data quality problems.
- **TRANSISI:** Watermark menentukan data apa yang diproses berikutnya — jaga agar aman.
- **DURASI:** 3 menit

### Slide 30 — Failure, preserved watermark, safe rerun — proven in scenario D
_H. Incident Prevention & Recovery · CORE · 3 menit_

- **TUJUAN:** Peserta memahami penanganan watermark yang aman.
- **KONSEP UTAMA & YANG DIJELASKAN:** Ingat M1: watermark adalah penanda sampai mana data sudah diproses. Jika watermark maju padahal publish gagal, data periode itu tidak akan pernah diambil lagi (hilang). Karena itu proyek hanya mengusulkan watermark saat extract, lalu mengkomitnya setelah publish DAN rekonsiliasi berhasil.
- **CONTOH ASURANSI / PROYEK:** Bukti skenario D: watermark tetap 2026-07-10 19:51:38+07:00, fact_claim tetap 17.069; rerun mengekstrak ulang perubahan yang tertahan dan mempublikasikannya tepat sekali (83 klaim = 1 karantina + 82 publish). LAB Langkah 5 mereproduksi ini dengan --inject fatal:warehouse_publish.
- **KATA KUNCI YANG DITEKANKAN:** The checkpoint advances only after required processing and publication succeed.
- **TRANSISI:** Dependensi menentukan apa yang berjalan setelah kegagalan.
- **DURASI:** 3 menit

### Slide 31 — Dependencies isolate failures — the final status must tell the truth
_H. Incident Prevention & Recovery · CORE · 2 menit_

- **TUJUAN:** Peserta paham peran dependency management.
- **KONSEP UTAMA & YANG DIJELASKAN:** Airflow mengatur dependensi upstream/downstream, retry, task yang di-skip, dan publikasi yang terkontrol. Jika validasi gagal, branch mengarahkan ke jalur blokir, sehingga publish tidak pernah berjalan.
- **ALASAN FUNDAMENTAL:** Masalah umum: jalur penanganan kegagalan sukses, lalu DAG terlihat 'hijau' padahal data tidak terpublikasi. Proyek mencegahnya: task mark_run_failed/blocked sengaja keluar dengan kode non-zero agar status DAG jujur.
- **CONTOH ASURANSI / PROYEK:** Screenshot grid: kolom terakhir menunjukkan run 'dag4_technical_failure' — task gagal (merah), jalur failure (incident_on_failure → … → mark_run_failed) berjalan. Detail AI di DAG dibahas di M5.
- **TRANSISI:** Saat terjadi masalah: incident management dan pemulihan aman.
- **DURASI:** 2 menit

### Slide 32 — Incident lifecycle, root cause analysis and safe recovery
_H. Incident Prevention & Recovery · CORE · 2,5 menit_

- **TUJUAN:** Peserta memahami alur insiden dan pemulihan yang memulihkan integritas data.
- **KONSEP UTAMA & YANG DIJELASKAN:** Triage: tentukan severity, sistem terdampak, respons. Investigate: metrics, log, hasil validasi, dependensi. Contain: hentikan dampak (misal blokir publikasi). Recover: proses ulang dengan aman. Validate: pastikan pipeline dan data benar. Improve: perbaiki penyebab dan cegah terulang.
- **MEKANISME TEKNIS:** RCA: bedakan gejala (dashboard basi), kegagalan langsung (publish tidak selesai), faktor kontribusi (timeout upstream), dan akar masalah (resource database/konektivitas — harus diverifikasi). Penjelasan AI bukan akar masalah yang terkonfirmasi.
- **CONTOH ASURANSI / PROYEK:** Runbook proyek: PipelineRunFailed → cek dashboard, monitoring.task_runs, log JSONL, diagnosis LLM; perbaiki penyebab; JANGAN commit watermark manual; jalankan run baru. Detail insiden disimpan di PostgreSQL (bukan label Prometheus).
- **KATA KUNCI YANG DITEKANKAN:** Restarting a job is not recovery. Recovery restores data integrity and business readiness.
- **TRANSISI:** Di mana AI membantu — dan di mana AI tidak boleh memutuskan?
- **DURASI:** 2,5 menit

### Slide 33 — AI helps detect and investigate; controls remain essential
_I. AI for Reliability · CORE · 5 menit_

- **TUJUAN:** Peserta tahu di mana AI memberi nilai dan batasnya.
- **KONSEP UTAMA & YANG DIJELASKAN:** AI melengkapi kontrol, tidak menggantikannya. Yang benar-benar ada di proyek: (1) deteksi anomali batch dari M3 yang flag-nya diekspor ke Prometheus dan memicu alert AbnormalBatchVolume; (2) diagnosis insiden oleh LLM pada evidence tersanitasi, output JSON tervalidasi, injeksi prompt di log terdeteksi dan dinetralkan, keputusan tetap di human review. Yang TIDAK ada: model anomali operasional (durasi/retry) dan prediksi kegagalan.
- **ALASAN FUNDAMENTAL:** Mendeteksi perilaku tidak biasa tidak sama dengan memprediksi kapan pipeline gagal. Klaim prediksi butuh pengembangan dan validasi model tersendiri.
- **CONTOH ASURANSI / PROYEK:** Skenario D: LLM menyimpulkan kegagalan publish 'appears to be an access or configuration issue rather than a blocking data-quality rule' — itu hipotesis berbasis evidence, bukan akar masalah terverifikasi. Detail integrasi LLM di M5.
- **KATA KUNCI YANG DITEKANKAN:** AI can improve detection and investigation, but reliable engineering controls remain essential.
- **PERTANYAAN PESERTA & JAWABAN:** 'Kapan cukup threshold statistik tanpa ML?' — Saat indikatornya sedikit, pola stabil, dan butuh interpretabilitas (bukti M3: robust seasonal > IF).
- **TRANSISI:** Semua digabung: arsitektur terintegrasi dan empat skenario.
- **DURASI:** 5 menit

### Slide 34 — Integrated observability architecture and tested scenarios
_K. Integrated Case · CORE · 3 menit_

- **TUJUAN:** Peserta melihat semua komponen bekerja bersama.
- **KONSEP UTAMA & YANG DIJELASKAN:** Bedakan lima aliran agar diagram tidak membingungkan: data bisnis, orkestrasi, metrik, alert, investigasi. Lalu telusuri skenario.
- **CONTOH ASURANSI / PROYEK:** Skenario A–D semua memenuhi ekspektasinya (4/4, 9/9, 8/8, 10/10). Skenario durasi abnormal tidak dieksekusi; rule PipelineDurationSLAViolated ada (300 detik) tetapi run pelatihan berlangsung ±1 detik — sampaikan sebagai konsep.
- **TRANSISI:** Sekarang Anda menjalankannya: praktik terpandu.
- **DURASI:** 3 menit

### Slide 35 — Guided practice (32 minutes): query, alert, fail, recover
_L. Guided Practice · CORE · 32 menit_

- **TUJUAN:** Praktik terpandu yang realistis.
- **KONSEP UTAMA & YANG DIJELASKAN:** LAB.md dirancang 60–75 menit; slot 32 menit. Jalur Inti (semua OS): Langkah 1, 2, 5. Jalur Lengkap (exporter/Prometheus/Grafana): Langkah 3, 4, 6 — trainer mendemokan bila peserta tidak bisa menjalankan.
- **MEKANISME TEKNIS:** Perintah terverifikasi (LAB.md): python 17_Praktikum/jalankan_sql.py 17_Praktikum/M4_Pipeline_Reliability/latihan/m4_q2_top_dq_rules.sql --tampil; python 17_Praktikum/cek.py M4; bash 13_Infrastructure/native/observability.sh start | status; python 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py; curl -X POST http://127.0.0.1:9090/-/reload; python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject fatal:warehouse_publish; python 04_Data_Engineering_Fundamentals/step05_incremental_load.py.
- **CONTOH ASURANSI / PROYEK:** Hasil uji LAB.md: top DQ rules semuanya referential integrity (ASM_CLAIM_EXISTS 357, …); fact_claim 16.743 sebelum dan sesudah run gagal, 16.774 setelah rerun; PipelineRunFailed firing ±30–40 detik setelah kegagalan (Jalur Lengkap).
- **KATA KUNCI YANG DITEKANKAN:** Jangan menampilkan folder kunci/ atau file .env. Grafana dibuka dalam mode viewer.
- **TRANSISI:** Output resmi: Monitoring Dashboard Concept.
- **DURASI:** 32 menit

### Slide 36 — Monitoring Dashboard Concept: questions, metrics, layout, alerts
_M. Monitoring Dashboard Concept · CORE · 4 menit_

- **TUJUAN:** Peserta tahu bentuk output resmi dan bisa mengadaptasinya.
- **KONSEP UTAMA & YANG DIJELASKAN:** Konsep dashboard dimulai dari tujuan dan pengguna, lalu pertanyaan operasional, katalog metrik, tata letak lima area, matriks alert, dan arsitektur. Contoh lengkap berbasis proyek ada di M4_Monitoring_Dashboard_Concept.md dan katalog metrik di M4_Monitoring_Metric_Catalog.md. Lembar kerja peserta: latihan/m4_dashboard_konsep.md (cek.py M4).
- **KATA KUNCI YANG DITEKANKAN:** Ambang ilustratif harus diberi label ilustratif; ambang proyek (300 s, 26 jam, 0,1) adalah konfigurasi pelatihan.
- **TRANSISI:** Ringkasan, knowledge check, dan penutup Hari 1.
- **DURASI:** 4 menit

### Slide 37 — Monitor. Detect. Alert. Prevent. Recover.
_N. Summary · CORE · 6 menit_

- **TUJUAN:** Merangkum, menguji pemahaman, dan menutup Hari 1.
- **KONSEP UTAMA & YANG DIJELASKAN:** Jawaban yang disarankan: (1) Data mentah = record bisnis (klaim, nasabah); metrik = angka operasional tentang proses (jumlah baris, durasi, rate) tanpa data pribadi. (2) Rule DQ lolos tidak menjamin data tiba tepat waktu, lengkap, atau pipeline tidak gagal; reliability mengukur proses. (3) Prometheus mengumpulkan, menyimpan, meng-query metrik dan mengevaluasi rule; Grafana memvisualisasikan data dari berbagai sumber. (4) Jika task gagal setelah menulis sebagian lalu diulang tanpa unique key/UPSERT/transaksi, sebagian baris tertulis dua kali. (5) Jika watermark maju setelah batch gagal, data periode itu tidak akan pernah diambil lagi. Bonus: (6) monitoring merekam, alerting memberi tahu saat perlu tindakan; (7) threshold statistik cukup bila indikator sedikit dan pola stabil; (8) setelah recovery validasi jumlah baris, total finansial, kualitas, freshness, dan perbarui insiden.
- **CARA MEMBACA VISUAL:** Tampilkan pertanyaan, beri waktu 1–2 menit, lalu konfirmasi.
- **TRANSISI:** Hari 1: M1 menunjukkan bagaimana data mengalir; M2 bagaimana AI membantu SQL; M3 bagaimana kualitas data dilindungi; M4 bagaimana pipeline dimonitor dan dijaga andal. Kita sekarang bisa membangun, memvalidasi, dan memonitor pipeline. Pertanyaan Hari 2: bagaimana AI menjadi komponen yang dieksekusi di dalam workflow enterprise otomatis? → M5 — AI in Data Pipeline & Workflow.
- **DURASI:** 6 menit

### Slide 38 — References
_References · OPTIONAL_REFERENCE · 0 menit_

- **TUJUAN:** Sumber yang bisa diverifikasi.
- **KONSEP UTAMA & YANG DIJELASKAN:** Referensi eksternal diperiksa 3 Desember 2026. Tidak perlu dibacakan.
- **TRANSISI:** —
- **DURASI:** 0 menit
