# M4 — Pipeline Reliability · Slide Storyboard

Deck: `M4_Pipeline_Reliability_MSIG.pptx` (English) + `M4_Pipeline_Reliability_MSIG_ID.pptx` (Bahasa Indonesia, layout identik) · 59 slide · 16:9 · 135 menit (termasuk blok praktik 32 menit). Dibangun ulang oleh `build/build_M4.py` dari baseline 38 slide.

Storyline: Business Impact → Pipeline Failure → Define Reliability → What to Monitor → Generate Metrics → Collect & Store → Visualize → Detect → Alert → Prevent → Recover → Improve. Output resmi: **Monitoring Dashboard Concept**.

Urutan wajib: dampak bisnis sebelum tool · metrik sebelum Prometheus · Prometheus sebelum Grafana · monitoring sebelum alerting · AI terakhir.

Label bukti di slide: ACTUAL EVIDENCE / EXECUTED (bukti proyek) · ILLUSTRATIVE EXAMPLE (angka contoh) · SIMULATED RESULT · EXPECTED OUTPUT (menurut LAB.md) · CONCEPT ONLY. Context chips (VS CODE, TERMINAL / CLI, PROMETHEUS UI, GRAFANA UI) menandai tempat demo.

Jawaban knowledge check dan diskusi TIDAK ada di storyboard ini (paket peserta) — lihat `M4_Trainer_Teaching_Guide.md` §9 (trainer only).

| # | Title (slide, English) | Section | Asal | Status | Menit |
|---|---|---|---|---|---:|
| 1 | M4 — Pipeline Reliability | Introduction | lama #1 | CORE | 0,5 |
| 2 | How do we keep a pipeline reliable — and prove it? | Introduction | lama #2 | CORE | 1 |
| 3 | What you will learn — and where M4 sits in the pipeline | Introduction | BARU | CORE | 1 |
| 4 | Trustworthy data is not enough — it must arrive reliably | A. Business Context | lama #3 | CORE | 1 |
| 5 | Insurance scenario: the morning claims mart is stale | A. Business Context | lama #4 | CORE | 2 |
| 6 | Reliability = expected data, on time, within requirements | B. Reliability Fundamentals | lama #5 | CORE | 1 |
| 7 | Five failure categories — and each needs a different response | B. Reliability Fundamentals | lama #6 | CORE | 1 |
| 8 | SLI, SLO, SLA — measure, target, commit | B. Reliability Fundamentals | lama #7 | CORE | 1,5 |
| 9 | Reliability vocabulary (1/2): from logging to duration SLA | B. Reliability Fundamentals | BARU | CORE | 1,5 |
| 10 | Reliability vocabulary (2/2): from freshness to incident | B. Reliability Fundamentals | BARU | CORE | 1,5 |
| 11 | Duration SLA vs task timeout: one measures, the other stops | B. Reliability Fundamentals | BARU | CORE | 2 |
| 12 | Data freshness vs execution duration: old data ≠ slow run | B. Reliability Fundamentals | BARU | CORE | 2 |
| 13 | Knowledge check 1 — reliability terms | B. Reliability Fundamentals | BARU | CORE | 1,5 |
| 14 | Monitoring tracks the known; observability explains the unknown | C. Monitoring & Observability | lama #8 | CORE | 2,5 |
| 15 | Metrics, logs and traces answer different questions | C. Monitoring & Observability | lama #9 | CORE | 2,5 |
| 16 | Logging in code: one sanitized JSON line per event | C. Monitoring & Observability | BARU | CORE | 1,5 |
| 17 | Infrastructure monitoring, pipeline monitoring, data observability | C. Monitoring & Observability | lama #10 | CORE | 1 |
| 18 | Start from requirements; monitor numbers about the data | D. What To Monitor | lama #11 | CORE | 2,5 |
| 19 | Six metric categories — mapped to the 31 exported metric families | D. What To Monitor | lama #12 | CORE | 3 |
| 20 | A metric needs a definition — reconciliation as the worked example | D. What To Monitor | lama #13 | CORE | 1,5 |
| 21 | Reconciliation in code: published = staged − quarantined − dups | D. What To Monitor | BARU | CORE | 2 |
| 22 | Monitoring checkpoints at task level and pipeline level | D. What To Monitor | lama #14 | CORE | 1,5 |
| 23 | How do we know it is healthy without watching the terminal? | E. Time Series & Prometheus | BARU | CORE | 1 |
| 24 | Observability architecture: from pipeline task to alert | E. Time Series & Prometheus | BARU | CORE | 2,5 |
| 25 | When does a finished run become visible? 15 s + 15 s + 30 s | E. Time Series & Prometheus | BARU | CORE | 2 |
| 26 | Services run all day; the pipeline runs per batch | E. Time Series & Prometheus | BARU | CORE | 1,5 |
| 27 | Time-series data: the history that makes trends visible | E. Time Series & Prometheus | lama #15 | CORE | 2 |
| 28 | How pipeline metrics reach Prometheus: a persistent exporter | E. Time Series & Prometheus | lama #16 | CORE | 3 |
| 29 | Metric anatomy, metric types and the cardinality rule | E. Time Series & Prometheus | lama #17 | CORE | 3 |
| 30 | Demo 2 — Read the exporter's /metrics in the terminal | E. Time Series & Prometheus | BARU | CORE | 2,5 |
| 31 | Prometheus in the project: scrape, store, query, evaluate | E. Time Series & Prometheus | lama #18 | CORE | 3 |
| 32 | Demo 3 — Query Prometheus: series, targets and rules | E. Time Series & Prometheus | BARU | CORE | 2,5 |
| 33 | Tool roles: orchestrate, process, store, collect, visualise | F. Grafana & Dashboards | lama #19 | CORE | 1 |
| 34 | From query to panel to dashboard — choose the right visual | F. Grafana & Dashboards | lama #20 | CORE | 1,5 |
| 35 | Five implemented dashboards answer five operational questions | F. Grafana & Dashboards | lama #21 | CORE | 2 |
| 36 | Reading the actual Pipeline Overview and Freshness dashboards | F. Grafana & Dashboards | lama #22 | CORE | 2 |
| 37 | Demo 4 — Read a Grafana panel and trace it to its query | F. Grafana & Dashboards | BARU | CORE | 2,5 |
| 38 | Knowledge check 2 — monitoring architecture | F. Grafana & Dashboards | BARU | CORE | 1,5 |
| 39 | Metric vs alert: a number over time vs a rule that calls someone | G. Alerting | BARU | CORE | 1,5 |
| 40 | Monitoring observes, alerting calls someone: rule anatomy | G. Alerting | lama #23 | CORE | 2 |
| 41 | Six kinds of alert conditions — all present in the project | G. Alerting | lama #24 | CORE | 2 |
| 42 | Alert lifecycle — and what is (not) deployed for notification | G. Alerting | lama #25 | CORE | 2 |
| 43 | Alert fatigue, routing and escalation | G. Alerting | lama #26 | CORE | 1,5 |
| 44 | From reactive to proactive: watch leading indicators | H. Incident Prevention & Recovery | lama #27 | CORE | 2 |
| 45 | Preventive engineering controls built into the project | H. Incident Prevention & Recovery | lama #28 | CORE | 2 |
| 46 | Retry only what is retryable — and make reruns idempotent | H. Incident Prevention & Recovery | lama #29 | CORE | 1,5 |
| 47 | Retry backoff with real values: 3 attempts, 1 s base, 8 s cap | H. Incident Prevention & Recovery | BARU | CORE | 2 |
| 48 | NO_RETRY: five tasks get exactly one attempt — and why | H. Incident Prevention & Recovery | BARU | CORE | 1,5 |
| 49 | Retry vs rerun: same run in seconds vs new run after a fix | H. Incident Prevention & Recovery | BARU | CORE | 2 |
| 50 | Failure, preserved watermark, safe rerun — proven in scenario D | H. Incident Prevention & Recovery | lama #30 | CORE | 2 |
| 51 | Dependencies isolate failures — the final status must tell the truth | H. Incident Prevention & Recovery | lama #31 | CORE | 1,5 |
| 52 | Incident lifecycle, root cause analysis and safe recovery | H. Incident Prevention & Recovery | lama #32 | CORE | 2 |
| 53 | Knowledge check 3 — retry, recovery and reconciliation | H. Incident Prevention & Recovery | BARU | CORE | 1,5 |
| 54 | AI helps detect and investigate; controls remain essential | I. AI For Reliability | lama #33 | CORE | 4 |
| 55 | Integrated observability architecture and tested scenarios | K. Integrated Case | lama #34 | CORE | 2 |
| 56 | Guided practice (32 minutes): query, alert, fail, recover | L. Guided Practice | lama #35 | CORE | 26 |
| 57 | Monitoring Dashboard Concept: questions, metrics, layout, alerts | M. Monitoring Dashboard Concept | lama #36 | CORE | 3 |
| 58 | Monitor. Detect. Alert. Prevent. Recover. | N. Summary | lama #37 | CORE | 4 |
| 59 | References | References | lama #38 | OPTIONAL_REFERENCE | 0 |
| | **Total** | | | | **135** |

---

## Slide 1 — M4 — Pipeline Reliability

- **Section:** Introduction · **Status:** CORE · **Asal:** lama #1 · **Durasi:** 0,5 menit
- **Tujuan:** Membuka M4 sebagai modul penutup Hari 1.
- **Penjelasan:** M3 memastikan data bisa dipercaya. Tetapi kontrol kualitas itu harus berjalan setiap kali pipeline berjalan, tepat waktu, dan bisa pulih jika gagal. M4 menjawab: bagaimana pipeline beroperasi andal, mendeteksi masalah lebih awal, dan pulih dengan aman? Prinsip modul: 'You cannot reliably operate a pipeline that you cannot observe.'
- **Sumber:** —
- **Contoh:** —
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Apa yang terakhir kali membuat Anda tidak percaya pada laporan pagi?' (pembahasan: lihat Trainer guide)
- **Dokumen:** — · **LAB:** —
- **Transisi:** Mari lihat pertanyaan sentral dan rencana 135 menit.

## Slide 2 — How do we keep a pipeline reliable — and prove it?

- **Section:** Introduction · **Status:** CORE · **Asal:** lama #2 · **Durasi:** 1 menit
- **Tujuan:** Peserta paham arah modul dan output resmi.
- **Penjelasan:** Silabus resmi tiga butir: monitoring, alerting, incident prevention. Konsep pendukung — observability, metrics, SLI/SLO/SLA, incident management, retry, recovery, AI-assisted monitoring — hanya dipakai untuk mendukung tiga butir itu. Lima kemampuan yang menjadi kerangka: Monitor (tahu apa yang terjadi), Detect (mengenali kegagalan dan perilaku tidak biasa), Alert (memberi tahu orang/sistem yang tepat), Prevent (mengurangi peluang dan dampak insiden), Recover (memulihkan operasi sambil menjaga konsistensi data). Output resmi: Monitoring Dashboard Concept.
- **Visual:** Time bar: konsep ±90 menit, praktik terpandu 35 menit, dashboard concept + ringkasan 10 menit.
- **Sumber:** Official M4 syllabus (MSIG × MAXY): monitoring; alerting; incident prevention
- **Contoh:** —
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Dari lima kemampuan ini, mana yang paling lemah di tim Anda?' (pembahasan: lihat Trainer guide)
- **Dokumen:** 16_Technical_Documentation/reliability_and_observability.md §1–2 · **LAB:** LAB.md §1–2
- **Transisi:** Apa yang akan bisa Anda lakukan di akhir M4 — dan di mana posisinya dalam pipeline.

## Slide 3 — What you will learn — and where M4 sits in the pipeline

- **Section:** Introduction · **Status:** CORE · **Asal:** BARU · **Durasi:** 1 menit
- **Tujuan:** Peserta tahu empat hasil belajar M4 dan posisi M4 dalam pipeline end-to-end.
- **Penjelasan:** Bacakan empat tujuan. Tekankan empat pasangan konsep yang sering tertukar (SLA vs timeout, freshness vs durasi, retry vs rerun, metric vs alert) — masing-masing punya slide perbandingan sendiri.
- **Visual:** Objective list + 5-node IPO strip with node-kind legend.
- **Sumber:** 17_Praktikum/M4_Pipeline_Reliability/LAB.md §2; msig_de/pipeline.py (MAIN_TASKS); 16_Technical_Documentation/EXECUTION_LIFECYCLES.md
- **Contoh:** —
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Siapa yang pernah tahu pipeline gagal justru dari user bisnis?' (pembahasan: lihat Trainer guide)
- **Dokumen:** 16_Technical_Documentation/reliability_and_observability.md §1–2 · **LAB:** LAB.md §2 Tujuan Pembelajaran
- **Transisi:** Mulai dari konteks bisnis: kualitas data saja tidak cukup.

## Slide 4 — Trustworthy data is not enough — it must arrive reliably

- **Section:** A. Business Context · **Status:** CORE · **Asal:** lama #3 · **Durasi:** 1 menit
- **Tujuan:** Peserta melihat bahwa kualitas data dan reliability adalah dua pertanyaan berbeda.
- **Penjelasan:** M3 menjawab 'apakah datanya benar?'. M4 menjawab 'apakah prosesnya mengantar data benar secara konsisten dan tepat waktu?'. Tiga kasus: run SUCCESS tetapi data salah (itulah sebabnya ada quality gate); data valid tetapi terlambat (laporan pagi sudah dibuka); pipeline gagal padahal data sumber benar.
- **Sumber:** Project: 15_Execution_Evidence/11_scenarios/scenario_D.json
- **Contoh:** Skenario D proyek: semua task sampai quality gate SUCCESS (gate PASS_WITH_WARNINGS), lalu warehouse_publish gagal. Diagnosis LLM membaca evidence 'permission denied for warehouse.fact_claim' — masalah akses/konfigurasi, bukan masalah data.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Pernahkah run berstatus hijau tetapi angkanya salah?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Kalau DQ lolos, pipeline pasti reliable.'
- **Dokumen:** 16_Technical_Documentation/reliability_and_observability.md §3.A · **LAB:** LAB.md §1
- **Transisi:** Seperti apa kegagalan dari sudut pandang bisnis?

## Slide 5 — Insurance scenario: the morning claims mart is stale

- **Section:** A. Business Context · **Status:** CORE · **Asal:** lama #4 · **Durasi:** 2 menit
- **Tujuan:** Membangun urgensi dari dampak bisnis, bukan dari tool.
- **Penjelasan:** Ceritakan skenario ilustratif: data mart analisis klaim harus terbarui setiap pagi. Database sumber sempat tidak tersedia, ekstraksi gagal, staging tidak lengkap, warehouse tidak terbarui, dashboard bisnis menampilkan data kemarin tanpa tanda peringatan. Dampak: laporan klaim terlambat, keputusan manajemen memakai angka lama, rekonsiliasi keuangan tidak lengkap, investigasi bertambah, tenggat operasional terlewat.
- **Sumber:** Illustrative scenario; project evidence: 15_Execution_Evidence/11_scenarios/scenario_D.json
- **Contoh:** Bukti proyek yang mirip: pada skenario D, publish gagal secara sengaja. fact_claim tetap 17.820 baris sebelum dan sesudah (tidak ada data setengah jadi), watermark tidak bergerak (2026-07-29 19:51:38+07:00), lalu rerun berhasil. Data tetap benar — tetapi tanpa monitoring dan alert, bisnis tidak tahu datanya terlambat.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Dari tujuh pertanyaan, mana yang paling sulit dijawab tim Anda hari ini?' (pembahasan: lihat Trainer guide)
- **Dokumen:** 16_Technical_Documentation/reliability_and_observability.md §3.A · **LAB:** LAB.md §1
- **Transisi:** Apa arti 'reliable' sebenarnya?

## Slide 6 — Reliability = expected data, on time, within requirements

- **Section:** B. Reliability Fundamentals · **Status:** CORE · **Asal:** lama #5 · **Durasi:** 1 menit
- **Tujuan:** Peserta bisa mendefinisikan reliability dan membedakan istilah terkait.
- **Penjelasan:** Reliability dievaluasi terhadap kebutuhan bisnis, bukan terhadap 'script berjalan'. Bedakan: availability = sistem bisa dijalankan; reliability = sistem mengantar hasil yang benar tepat waktu secara konsisten; resilience = mampu menyerap gangguan; recoverability = mampu kembali ke kondisi benar; fault tolerance = tetap berjalan walau ada komponen gagal.
- **Sumber:** Beyer et al. (2016) Site Reliability Engineering; project: scenario_D.json
- **Contoh:** Pipeline bisa 'available' tetapi gagal terus (tidak reliable). Sebaliknya, gagal sementara tetapi pulih otomatis tanpa melewati tenggat: skenario D, incremental_extract attempt 1 RETRY lalu attempt 2 SUCCESS — run tetap SUCCESS.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Pipeline yang gagal sekali lalu pulih tepat waktu: reliable atau tidak?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Availability tinggi = reliable.'
- **Dokumen:** reliability_and_observability.md §2, §3.G (G.2 retry/timeout, G.3 SLA) · **LAB:** LAB.md §3
- **Transisi:** Mengapa pipeline gagal?

## Slide 7 — Five failure categories — and each needs a different response

- **Section:** B. Reliability Fundamentals · **Status:** CORE · **Asal:** lama #6 · **Durasi:** 1 menit
- **Tujuan:** Peserta mengklasifikasikan kegagalan sebelum memilih respons.
- **Penjelasan:** Lima kategori: sumber, pemrosesan, kualitas data, infrastruktur, dependensi. Kategori menentukan respons: error sementara layak di-retry; error deterministik (kolom hilang, logika salah, aturan kritis) harus dihentikan dan diinvestigasi.
- **Sumber:** Project: msig_de/runtime.py (_is_transient), msig_de/pipeline.py, scenario_B.json, scenario_D.json, 13_Infrastructure/prometheus/alert_rules.yml
- **Contoh:** Proyek: OperationalError/timeout dianggap transient dan di-retry; kolom kontrak hilang → schema_validation menghentikan run (task ini tidak di-retry); gate FAIL di skenario B → BLOCKED; 'permission denied' saat publish di skenario D → FAILED; exporter tidak bisa membaca DB → alert ExporterDatabaseDown; pada full load evidence, anomaly_inference berjalan tanpa model aktif (NO_ACTIVE_MODEL) — contoh dependensi model.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** pertanyaan umum peserta: lihat speaker notes. (pembahasan: lihat Trainer guide)
- **Dokumen:** reliability_and_observability.md §2, §3.G (G.2 retry/timeout, G.3 SLA) · **LAB:** LAB.md §3
- **Transisi:** Untuk mengelola reliability kita harus mengukurnya: SLI, SLO, SLA.

## Slide 8 — SLI, SLO, SLA — measure, target, commit

- **Section:** B. Reliability Fundamentals · **Status:** CORE · **Asal:** lama #7 · **Durasi:** 1,5 menit
- **Tujuan:** Peserta membedakan indikator, target, dan komitmen.
- **Penjelasan:** SLI adalah ukuran kuantitatif yang didefinisikan teliti. SLO adalah target untuk SLI. SLA adalah perjanjian dengan pengguna yang mencantumkan konsekuensi bila SLO tidak tercapai (Google SRE book). Contoh ilustratif: SLI = persentase hari dataset klaim terpublikasi lengkap sebelum 08.00; SLO = ≥ 99% per kuartal; SLA = komitmen formal ke unit bisnis dengan konsekuensi.
- **Sumber:** Beyer et al. (2016) SRE, ch. 4 Service Level Objectives; Beyer et al. (2018) The Site Reliability Workbook, ch. 2; project: config.yaml › pipeline
- **Contoh:** Proyek memakai nama 'SLA' untuk ambang internal: durasi run 300 detik dan freshness 26 jam. Secara konsep ini lebih tepat disebut threshold/SLO internal pelatihan — bukan komitmen MSIG. MTTD/MTTR tidak dihitung otomatis di proyek; bisa diturunkan dari monitoring.incidents (created_at, resolved_at) — konseptual.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Siapa di organisasi Anda yang berhak menetapkan SLO laporan klaim?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'SLA = target teknis.' SLA adalah komitmen formal; target internal adalah SLO.
- **Dokumen:** reliability_and_observability.md §2, §3.G (G.2 retry/timeout, G.3 SLA) · **LAB:** LAB.md §3
- **Transisi:** Sebelum mengukur, samakan bahasa: kosakata reliability.

## Slide 9 — Reliability vocabulary (1/2): from logging to duration SLA

- **Section:** B. Reliability Fundamentals · **Status:** CORE · **Asal:** BARU · **Durasi:** 1,5 menit
- **Tujuan:** Peserta punya definisi sederhana untuk enam istilah pertama sebelum dipakai di slide berikutnya.
- **Penjelasan:** Baca kolom tengah (definisi awam), lalu kolom kanan (di mana di proyek). Retry dan backoff diatur config pipeline.retry (max_attempts 3, base_delay 1.0, max_delay 8.0). Timeout 600 s dipaksa oleh time_limit() memakai SIGALRM — hanya di POSIX/main thread; di Windows blok berjalan tanpa batas.
- **Visual:** 3-column glossary table.
- **Sumber:** msig_de/runtime.py (run_task, time_limit); msig_de/logging_utils.py; config.yaml › pipeline; msig_de/exporter.py
- **Contoh:** Log JSON nyata ditunjukkan di slide 'Logging in code'.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Mana dari enam istilah ini yang menghentikan proses, mana yang hanya mengukur?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'SLA = timeout.' Tidak: timeout menghentikan satu attempt, SLA hanya diukur setelah run selesai.
- **Dokumen:** reliability_and_observability.md §2, §3.G (G.2 retry/timeout, G.3 SLA) · **LAB:** LAB.md §3
- **Transisi:** Tujuh istilah berikutnya: dari freshness sampai incident.

## Slide 10 — Reliability vocabulary (2/2): from freshness to incident

- **Section:** B. Reliability Fundamentals · **Status:** CORE · **Asal:** BARU · **Durasi:** 1,5 menit
- **Tujuan:** Peserta punya definisi sederhana untuk tujuh istilah berikutnya.
- **Penjelasan:** Freshness = umur data terbaru yang sudah terbit; idempotency = jalankan ulang tanpa duplikat; reconciliation = membuktikan setiap baris staged tercatat (publish/karantina/duplikat); monitoring = mengumpulkan dan memeriksa sinyal yang sudah diketahui; metric = angka bernama sepanjang waktu; alert = rule di atas metric yang meminta manusia bertindak; incident = masalah terkonfirmasi dengan pemilik, bukti, dan keputusan.
- **Visual:** 3-column glossary table.
- **Sumber:** config.yaml › pipeline.freshness_sla_hours; msig_de/warehouse.py (reconcile); msig_de/exporter.py; 13_Infrastructure/prometheus/alert_rules.yml; msig_de/incidents.py
- **Contoh:** 31 metric family diverifikasi live (curl :9108/metrics, 2026-12-13) dan di observability_verification.json. 10 alert rule di alert_rules.yml.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Mana yang dihitung oleh pipeline, mana yang dievaluasi oleh Prometheus?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Setiap alert adalah incident.' Tidak — alert adalah sinyal; incident adalah masalah yang sudah dikonfirmasi dan dicatat di monitoring.incidents.
- **Dokumen:** reliability_and_observability.md §2, §3.G (G.2 retry/timeout, G.3 SLA) · **LAB:** LAB.md §3
- **Transisi:** Pasangan pertama yang sering tertukar: duration SLA vs task timeout.

## Slide 11 — Duration SLA vs task timeout: one measures, the other stops

- **Section:** B. Reliability Fundamentals · **Status:** CORE · **Asal:** BARU · **Durasi:** 2 menit
- **Tujuan:** Peserta membedakan batas waktu yang DIPAKSA (timeout) dari target yang DIUKUR (duration SLA).
- **Penjelasan:** Timeout berlaku per attempt task: time_limit(600) memasang SIGALRM; bila habis, TaskTimeout dilempar, _is_transient() menganggapnya transient sehingga run_task mencoba lagi bila attempt masih ada. Airflow menambah execution_timeout 10 menit per task. Duration SLA berlaku per run: exporter membandingkan duration_seconds run terakhir dengan 300 dan mengekspor flag 0/1; alert PipelineDurationSLAViolated (warning). Tidak ada yang dihentikan.
- **Visual:** Two cards + illustrative timeline with 300 s and 600 s markers.
- **Sumber:** config.yaml › pipeline.task_timeout_seconds 600, duration_sla_seconds 300; msig_de/runtime.py (time_limit, _is_transient); msig_de/exporter.py; alert_rules.yml (PipelineDurationSLAViolated); msig_common.py
- **Contoh:** Run pelatihan biasanya ±1 detik (incremental) sampai ±46 detik (full load terakhir), jadi alert SLA belum pernah firing di evidence. Angka 420 s ILUSTRATIF.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Kalau satu task macet selamanya, mana yang menyelamatkan kita — SLA atau timeout?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Timeout harus lebih kecil dari SLA.' Tidak harus: keduanya mengukur hal berbeda (attempt vs run).
- **Dokumen:** reliability_and_observability.md §2, §3.G (G.2 retry/timeout, G.3 SLA) · **LAB:** LAB.md §3
- **Transisi:** Pasangan kedua: data yang basi tidak sama dengan run yang lambat.

## Slide 12 — Data freshness vs execution duration: old data ≠ slow run

- **Section:** B. Reliability Fundamentals · **Status:** CORE · **Asal:** BARU · **Durasi:** 2 menit
- **Tujuan:** Peserta membedakan freshness (umur data) dari execution duration (lama run).
- **Penjelasan:** Duration = start sampai end satu run (monitoring.pipeline_runs.duration_seconds). Freshness = selisih max(updated_at) source dengan watermark yang sudah di-commit (msig_watermark_source_lag_seconds, ditulis update_metrics), atau now() − committed_at (msig_watermark_age_seconds). Ambang 26 jam = 24 jam jadwal + 2 jam toleransi.
- **Visual:** Two cards + sawtooth data-age timeline with 26 h threshold.
- **Sumber:** msig_de/exporter.py (watermark_source_lag_seconds, watermark_age_seconds, pipeline_last_run_duration_seconds); msig_de/pipeline.py (t_update_metrics); config.yaml › freshness_sla_hours 26; alert_rules.yml (FreshnessLag)
- **Contoh:** ILUSTRATIF. Di evidence, msig_watermark_source_lag_seconds = 0 untuk 4 tabel (observability_verification.json).
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Alert mana yang menangkap kasus Rabu: PipelineDurationSLAViolated atau FreshnessLag?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Pipeline cepat = data segar.' Run yang tidak pernah berjalan punya durasi nol dan data yang makin basi.
- **Dokumen:** reliability_and_observability.md §2, §3.G (G.2 retry/timeout, G.3 SLA) · **LAB:** LAB.md §3.3, M4.2 q3
- **Transisi:** Cek pemahaman singkat sebelum masuk monitoring.

## Slide 13 — Knowledge check 1 — reliability terms

- **Section:** B. Reliability Fundamentals · **Status:** CORE · **Asal:** BARU · **Durasi:** 1,5 menit
- **Tujuan:** Mengecek pemahaman istilah dan dua perbandingan pertama.
- **Penjelasan:** Beri 2 menit diskusi berpasangan, lalu minta 2–3 jawaban. Jawaban dan pembahasan ada di M4_Trainer_Teaching_Guide.md §9 (tidak ditampilkan ke peserta).
- **Visual:** Question list.
- **Sumber:** —
- **Contoh:** —
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** Pertanyaan knowledge check ada di slide; jawaban → lihat Trainer guide §9.
- **Dokumen:** reliability_and_observability.md §2, §3.G (G.2 retry/timeout, G.3 SLA) · **LAB:** LAB.md §3
- **Transisi:** Monitoring vs observability: apa bedanya?

## Slide 14 — Monitoring tracks the known; observability explains the unknown

- **Section:** C. Monitoring & Observability · **Status:** CORE · **Asal:** lama #8 · **Durasi:** 2,5 menit
- **Tujuan:** Peserta membedakan monitoring dan observability.
- **Penjelasan:** Monitoring menjawab pertanyaan yang sudah kita ketahui sebelumnya (apakah run sukses, berapa lama, berapa baris). Observability adalah kemampuan menyelidiki pertanyaan baru yang belum terpikirkan, memakai bukti yang tersedia (metrics, log, run history). Contoh: dashboard memberi tahu run gagal (monitoring); log terstruktur + task_runs + run_id memungkinkan kita menemukan bahwa penyebabnya 'permission denied' (observability).
- **Visual:** Loop umpan balik: eksekusi menghasilkan telemetry, dimonitor, terdeteksi, menjadi alert, diinvestigasi, dipulihkan, lalu diperbaiki agar tidak terulang.
- **Sumber:** Beyer et al. (2018) SRE Workbook, ch. 4 Monitoring; OpenTelemetry docs — Signals
- **Contoh:** —
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Contoh pertanyaan yang tidak bisa dijawab dashboard Anda hari ini?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Punya dashboard berarti sudah observable.'
- **Dokumen:** reliability_and_observability.md §2, §3.G.1 (logging) · **LAB:** LAB.md §3.1
- **Transisi:** Bukti apa yang kita punya? Metrics, logs, traces.

## Slide 15 — Metrics, logs and traces answer different questions

- **Section:** C. Monitoring & Observability · **Status:** CORE · **Asal:** lama #9 · **Durasi:** 2,5 menit
- **Tujuan:** Peserta tahu kapan memakai metric, log, atau trace.
- **Penjelasan:** Metric menjawab 'berapa / seberapa sering / tren'. Log menjawab 'apa yang terjadi tepat di titik itu'. Trace menjawab 'lewat komponen mana saja satu permintaan berjalan'. OpenTelemetry mendefinisikan trace sebagai jalur permintaan, metric sebagai pengukuran saat runtime, log sebagai catatan peristiwa.
- **Sumber:** OpenTelemetry docs — Signals; project: msig_de/logging_utils.py, msig_de/runtime.py, 15_Execution_Evidence/04_fundamentals/step04_full_load.log
- **Contoh:** Proyek: metric tersimpan di monitoring.metrics dan diekspos ke Prometheus; log JSON tersanitasi (tidak ada email/NIK/API key — dicek governance). Contoh log nyata dari full load: '{"task_id": "quality_gate", "status": "SUCCESS", "message": "Task quality_gate succeeded in 2.71s", "data": {"decision": "PASS_WITH_WARNINGS", ...}}'. Tracing terdistribusi tidak diimplementasikan; korelasi dilakukan dengan run_id dan riwayat task.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** pertanyaan umum peserta: lihat speaker notes. (pembahasan: lihat Trainer guide)
- **Dokumen:** reliability_and_observability.md §2, §3.G.1 (logging) · **LAB:** LAB.md §3.1
- **Transisi:** Bagaimana log dibuat di code proyek?

## Slide 16 — Logging in code: one sanitized JSON line per event

- **Section:** C. Monitoring & Observability · **Status:** CORE · **Asal:** BARU · **Durasi:** 1,5 menit
- **Tujuan:** Peserta melihat bagaimana log terstruktur dibuat di code dan cara membaca satu baris log nyata.
- **Penjelasan:** logging_utils.JsonFormatter.format() menyusun satu dict per event: timestamp UTC, severity, logger, run_id, task_id, stage, status, message — message lewat sanitize_text (secret/PII dibuang). log_event() adalah satu-satunya pintu yang dipakai runtime dan exporter. File: 13_Infrastructure/runtime/logs/<logger>.jsonl + stderr (masuk ke log task Airflow).
- **Visual:** Code excerpt + actual log line broken into fields.
- **Sumber:** msig_de/logging_utils.py (JsonFormatter.format, log_event); msig_de/runtime.py (run_task); 15_Execution_Evidence/11_scenarios_run1.log (run inc_20261202T072747_326287)
- **Contoh:** Baris nyata dari 11_scenarios_run1.log (skenario D): incremental_extract attempt 1 RETRY karena TransientError [INJECTED] 'connection reset by peer'; host sudah menjadi [REDACTED].
- **Instruksi demo:** Buka baris log aktual di `15_Execution_Evidence/11_scenarios/11_scenarios_run1.log` (VS CODE); lokasi log runtime `13_Infrastructure/runtime/logs/`.
- **Expected output:** Satu baris JSON per event dengan run_id, task_id, attempt, status (ACTUAL EVIDENCE).
- **Pertanyaan umum:** 'Kalau run gagal jam 02:00, field mana yang Anda pakai untuk mengumpulkan semua log run itu?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Log = print().' print tidak punya run_id/status dan tidak disanitasi.
- **Dokumen:** reliability_and_observability.md §2, §3.G.1 (logging) · **LAB:** LAB.md §3.1
- **Transisi:** Tiga lapisan monitoring: infrastruktur, pipeline, data.

## Slide 17 — Infrastructure monitoring, pipeline monitoring, data observability

- **Section:** C. Monitoring & Observability · **Status:** CORE · **Asal:** lama #10 · **Durasi:** 1 menit
- **Tujuan:** Peserta melihat bahwa monitoring infrastruktur saja tidak cukup.
- **Penjelasan:** Lapisan infrastruktur memeriksa mesin; lapisan pipeline memeriksa proses; lapisan data memeriksa hasilnya. Ketiganya saling melengkapi.
- **Sumber:** Project: msig_de/exporter.py; 16_Technical_Documentation/reliability_and_observability.md
- **Contoh:** Proyek fokus pada lapisan pipeline dan data. Lapisan infrastruktur hanya sebagian: kesehatan exporter dan target Prometheus. Tidak ada node exporter untuk CPU/memori/disk — sampaikan sebagai konsep yang perlu ditambahkan di enterprise.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Lapisan mana yang paling sering terlewat di tim Anda?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Monitoring CPU cukup untuk pipeline data.'
- **Dokumen:** reliability_and_observability.md §2, §3.G.1 (logging) · **LAB:** LAB.md §3.1
- **Transisi:** Sebelum memilih tool: apa yang harus dimonitor?

## Slide 18 — Start from requirements; monitor numbers about the data

- **Section:** D. What To Monitor · **Status:** CORE · **Asal:** lama #11 · **Durasi:** 2,5 menit
- **Tujuan:** Peserta paham bahwa monitoring dimulai dari kebutuhan, dan metrik bukan data mentah.
- **Penjelasan:** Urutan mengajar: (1) pipeline memindahkan data asuransi nyata; (2) kita perlu tahu apakah prosesnya sehat; (3) kita mendefinisikan indikator numerik; (4) indikator itu menjadi metrik monitoring; (5) metrik berbeda dengan record nasabah. Langkah pertama bukan memilih tool, tetapi menjawab pertanyaan kebutuhan.
- **Sumber:** Project: 03_Database_Setup/sql/05_monitoring_tables.sql; msig_de/exporter.py
- **Contoh:** Satu metrik: 'failures +1'. Satu log: 'database connection timed out'. Satu incident record: 'daily claims pipeline failed during extraction, requires investigation'. Satu laporan validasi: dq_report JSON per run. Masing-masing disimpan di tempat berbeda.
- **Instruksi demo:** Demo 1 (bagian praktik, menit 0–8): `python 17_Praktikum/jalankan_sql.py 17_Praktikum/M4_Pipeline_Reliability/latihan/m4_q2_top_dq_rules.sql --tampil` (TERMINAL / CLI).
- **Expected output:** Tabel rule DQ teratas; didominasi referential integrity (*_EXISTS) — EXPECTED OUTPUT menurut LAB.md M4.2.
- **Pertanyaan umum:** 'Metrik apa yang boleh dilihat on-call tanpa akses ke data nasabah?' (pembahasan: lihat Trainer guide)
- **Dokumen:** M4_Monitoring_Metric_Catalog.md; reliability_and_observability.md §3.G.5 · **LAB:** LAB.md M4.2 (SQL monitoring)
- **Transisi:** Kategori metrik apa yang kita butuhkan?

## Slide 19 — Six metric categories — mapped to the 31 exported metric families

- **Section:** D. What To Monitor · **Status:** CORE · **Asal:** lama #12 · **Durasi:** 3 menit
- **Tujuan:** Peserta mengenali kategori metrik dan nama metrik nyata.
- **Penjelasan:** Telusuri enam kategori. Tekankan bahwa nama-nama ini benar-benar ada di exporter proyek (31 metric family pada evidence, tanpa label berkardinalitas tinggi). Metrik AI bersifat operasional: durasi inference, jumlah request LLM per mode, flag anomali — bukan kualitas model.
- **Sumber:** Project: msig_de/exporter.py; 15_Execution_Evidence/07_reliability/observability_verification.json
- **Contoh:** Model version tidak dijadikan label Prometheus; disimpan di monitoring.anomaly_results dan registry (tempat yang tepat).
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Kategori mana yang belum punya alert di proyek ini?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Lebih banyak label = lebih detail = lebih baik.' (kardinalitas)
- **Dokumen:** M4_Monitoring_Metric_Catalog.md; reliability_and_observability.md §3.G.5 · **LAB:** LAB.md M4.2 (SQL monitoring)
- **Transisi:** Setiap metrik butuh definisi; rekonsiliasi adalah yang paling penting.

## Slide 20 — A metric needs a definition — reconciliation as the worked example

- **Section:** D. What To Monitor · **Status:** CORE · **Asal:** lama #13 · **Durasi:** 1,5 menit
- **Tujuan:** Peserta bisa menulis definisi metrik dan memahami rekonsiliasi.
- **Penjelasan:** Tanpa definisi, dua orang bisa menghitung 'records processed' dengan cara berbeda. Isi kartu definisi: nama, tujuan bisnis, rumus, unit, sumber, frekuensi, perilaku normal, ambang, pemilik, tindakan.
- **Sumber:** Project: msig_de/warehouse.py (reconcile) via pipeline.py; 15_Execution_Evidence/04_fundamentals/step04_full_load_stdout.json
- **Contoh:** Ilustratif 100.000 = 98.000 + 2.000. Nyata (full load V1 klaim): 17.191 = 374 + 151 + 16.666, selisih 0, PASS. Di Prometheus: msig_reconciliation_last_status = 1 per tabel; alert ReconciliationFailed jika 0.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Apa bedanya status reconciliation 1 dengan INSERT yang sukses?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'INSERT sukses = data lengkap.'
- **Dokumen:** M4_Monitoring_Metric_Catalog.md; reliability_and_observability.md §3.G.5 · **LAB:** LAB.md M4.2 (SQL monitoring)
- **Transisi:** Bagaimana rumus itu ditulis di code, dan apa angka nyatanya?

## Slide 21 — Reconciliation in code: published = staged − quarantined − dups

- **Section:** D. What To Monitor · **Status:** CORE · **Asal:** BARU · **Durasi:** 2 menit
- **Tujuan:** Peserta bisa menulis rumus rekonsiliasi persis seperti di code dan membacanya pada evidence nyata.
- **Penjelasan:** warehouse.reconcile() per tabel (customers, policies, premium_payments, claims): PASS hanya bila (1) published = staged − quarantined − dups, (2) jumlah PK unik di raw = staged, dan (3) selisih total amount < 0.01. Satu tabel FAIL → RuntimeError → task reconciliation FAILED → commit_watermark menolak (ia memeriksa publish + reconciliation SUCCESS di monitoring.task_runs).
- **Visual:** Code excerpt + term card + evidence table.
- **Sumber:** msig_de/warehouse.py (reconcile, commit_watermark); 15_Execution_Evidence/04_fundamentals/step04_full_load_stdout.json (run full_20261202T064024_9fbede; same rows in monitoring.reconciliation)
- **Contoh:** ACTUAL: run full_20261202T064024_9fbede (step04_full_load_stdout.json, juga masih ada di monitoring.reconciliation): claims 17.191 − 374 − 151 = 16.666, selisih 0, PASS. Exporter: msig_reconciliation_last_status{table='claims'} = 1.
- **Instruksi demo:** Tunjukkan `msig_de/warehouse.py` → `reconcile()` (VS CODE); opsional SELECT read-only pada `monitoring.reconciliation`.
- **Expected output:** claims 17.191 − 374 − 151 = 16.666, diff 0 → PASS (ACTUAL EVIDENCE step04_full_load_stdout.json).
- **Pertanyaan umum:** 'Kalau published 16.665, apa yang terjadi pada watermark?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'source_count harus sama dengan published.' source_count dari watermark_pending disimpan untuk audit tetapi tidak dibandingkan; baris dengan PK NULL dibuang di transform.
- **Dokumen:** reliability_and_observability.md §3.G.5 (Reconciliation) · **LAB:** M4.6 (rerun reconciliation)
- **Transisi:** Di mana saja kita mengukur? Checkpoint task dan pipeline.

## Slide 22 — Monitoring checkpoints at task level and pipeline level

- **Section:** D. What To Monitor · **Status:** CORE · **Asal:** lama #14 · **Durasi:** 1,5 menit
- **Tujuan:** Peserta melihat bahwa metrik dihasilkan di setiap tahap, bukan hanya di akhir.
- **Penjelasan:** Setiap task dijalankan melalui run_task yang mencatat attempt, status, durasi, rows_in/out, dan error tersanitasi ke monitoring.task_runs, serta menulis task_duration_seconds. Di akhir run, update_metrics merangkum rows_extracted_total, rows_published_total, rows_quarantined_total, duplicates_removed_total, quality_score, watermark_lag_hours.
- **Sumber:** Project: msig_de/pipeline.py (MAIN_TASKS, t_update_metrics); msig_de/runtime.py (run_task)
- **Contoh:** —
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Di checkpoint mana kegagalan skenario D terlihat pertama kali?' (pembahasan: lihat Trainer guide)
- **Dokumen:** M4_Monitoring_Metric_Catalog.md; reliability_and_observability.md §3.G.5 · **LAB:** LAB.md M4.2 (SQL monitoring)
- **Transisi:** Pertanyaan pembuka bagian berikutnya: bagaimana tahu pipeline sehat tanpa terminal?

## Slide 23 — How do we know it is healthy without watching the terminal?

- **Section:** E. Time Series & Prometheus · **Status:** CORE · **Asal:** BARU · **Durasi:** 1 menit
- **Tujuan:** Membuka bagian Prometheus/Grafana dengan pertanyaan operasional, bukan dengan nama tool.
- **Penjelasan:** Terminal hanya berguna saat ada orang yang melihat, output hilang saat proses selesai, tidak ada histori, tidak ada yang dibangunkan. Stack monitoring: state di tabel, angka di Prometheus (histori + 10 alert rule dievaluasi tiap 15 detik), panel di Grafana (refresh 30 detik), /alerts untuk hal yang perlu tindakan.
- **Visual:** Question banner + two contrast cards + evidence strip.
- **Sumber:** 15_Execution_Evidence/07_reliability/alert_firing_history.json; 11_scenarios_run1.log; 13_Infrastructure/prometheus/prometheus.yml; 13_Infrastructure/grafana/dashboards/*.json
- **Contoh:** ACTUAL: alert_firing_history.json mencatat PipelineRunFailed firing 07:38:18–07:43:03 UTC (12 sampel) — terlihat tanpa membaca log.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Siapa di tim Anda yang hari ini menjadi "terminal manusia"?' (pembahasan: lihat Trainer guide)
- **Dokumen:** M4_Monitoring_Metric_Catalog.md; EXECUTION_LIFECYCLES.md §E (Persistent Services) · **LAB:** LAB.md §1 (on-call story)
- **Transisi:** Arsitektur yang membuat ini mungkin — dan siapa menjalankan apa.

## Slide 24 — Observability architecture: from pipeline task to alert

- **Section:** E. Time Series & Prometheus · **Status:** CORE · **Asal:** BARU · **Durasi:** 2,5 menit
- **Tujuan:** Peserta bisa menggambar rantai observability sebagai Input → Process → Output dan menyebut file penanggung jawab setiap node.
- **Penjelasan:** (1) Siapa menghasilkan metric: task pipeline — run_task menulis task_runs dan task_duration_seconds, update_metrics menulis rows_*/quality_score/lag ke monitoring.metrics. (2) Disimpan di mana: PostgreSQL monitoring.* (sumber kebenaran), lalu time series di Prometheus. (3) Exporter membaca: custom collector menjalankan SELECT sebagai msig_monitoring_viewer setiap kali /metrics diminta. (4) Prometheus menarik /metrics setiap 15 detik (pull) dan mengevaluasi recording/alert rule setiap 15 detik. (5) Grafana menjalankan PromQL (dan SQL ke MonitoringDB untuk tabel detail) setiap 30 detik. (6) Alert terlihat di Prometheus /alerts; Alertmanager tidak di-deploy.
- **Visual:** IPO diagram with node kinds (script, database, service, config, ui) + legend.
- **Sumber:** msig_de/runtime.py (record_metric); msig_de/pipeline.py (t_update_metrics); msig_de/exporter.py; 13_Infrastructure/prometheus/{prometheus.yml, alert_rules.yml, recording_rules.yml}; 13_Infrastructure/grafana/dashboards/*.json
- **Contoh:** —
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Kalau exporter mati, apa yang dilihat Prometheus? (petunjuk: absent(msig_exporter_db_up))' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Prometheus membaca database.' Tidak — Prometheus hanya membaca /metrics dari exporter.
- **Dokumen:** EXECUTION_LIFECYCLES.md §E; M4_Monitoring_Metric_Catalog.md · **LAB:** LAB.md §3.2
- **Transisi:** Berapa lama dari run selesai sampai terlihat di alert dan dashboard?

## Slide 25 — When does a finished run become visible? 15 s + 15 s + 30 s

- **Section:** E. Time Series & Prometheus · **Status:** CORE · **Asal:** BARU · **Durasi:** 2 menit
- **Tujuan:** Peserta memahami /metrics, scrape interval, evaluation interval, refresh, dan menghitung delay.
- **Penjelasan:** /metrics adalah halaman teks yang dibuat exporter saat diminta (tidak disimpan). scrape_interval 15s = Prometheus menarik halaman itu tiap 15 detik dan menyimpannya sebagai sampel. evaluation_interval 15s = semua rule dihitung ulang tiap 15 detik. Dashboard Grafana refresh 30s. Terburuk: alert ±30 detik (15 + 15) tanpa 'for'; panel ±45 detik (15 + 30).
- **Visual:** Four definition cards + timeline from run end to alert/panel.
- **Sumber:** 13_Infrastructure/prometheus/prometheus.yml (scrape_interval 15s, evaluation_interval 15s); 13_Infrastructure/grafana/dashboards/*.json (refresh 30s); msig_de/exporter.py; LAB.md M4.6 Langkah 5
- **Contoh:** LAB.md M4.6 Langkah 5 menyebut PipelineRunFailed firing dalam ±30 detik setelah run gagal.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Kalau rule punya for: 10m, kapan paling cepat statusnya firing?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Grafana menghitung alert.' Di proyek ini Grafana Alerting tidak dikonfigurasi; alert dari Prometheus.
- **Dokumen:** M4_Monitoring_Metric_Catalog.md; EXECUTION_LIFECYCLES.md §E (Persistent Services) · **LAB:** LAB.md M4.6 Langkah 5 (±30 detik)
- **Transisi:** Komponen ini berjalan terus — berbeda dengan pipeline.

## Slide 26 — Services run all day; the pipeline runs per batch

- **Section:** E. Time Series & Prometheus · **Status:** CORE · **Asal:** BARU · **Durasi:** 1,5 menit
- **Tujuan:** Peserta memahami bahwa exporter, Prometheus, dan Grafana adalah persistent services, bukan bagian pipeline yang dijalankan ulang tiap batch.
- **Penjelasan:** Lifecycle D (Operational Pipeline): run dimulai oleh Airflow/CLI, menulis monitoring.*, lalu selesai. Lifecycle E (Persistent Services): service dinyalakan sekali dengan bash 13_Infrastructure/native/observability.sh start dan hidup sampai stop. Restart hanya bila konfigurasi berubah; untuk rule baru cukup curl -X POST http://127.0.0.1:9090/-/reload. Detail: 16_Technical_Documentation/EXECUTION_LIFECYCLES.md §E.
- **Visual:** Two-lane day timeline + comparison table.
- **Sumber:** 16_Technical_Documentation/EXECUTION_LIFECYCLES.md §D Operational Pipeline, §E Persistent Services; 13_Infrastructure/native/observability.sh; msig_de/pipeline.py
- **Contoh:** —
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Kalau Grafana mati semalam, apakah pipeline berhenti?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Tambahkan start Prometheus ke DAG.' Bila Prometheus ikut mati-hidup per batch, kegagalan di luar jam run tidak pernah terlihat dan histori terputus.
- **Dokumen:** 16_Technical_Documentation/EXECUTION_LIFECYCLES.md §E (Persistent Services) vs §D (Operational Pipeline) · **LAB:** LAB.md M4.5 Langkah 4
- **Transisi:** Seperti apa satu time series dan kenapa data mart tidak cocok untuk ini?

## Slide 27 — Time-series data: the history that makes trends visible

- **Section:** E. Time Series & Prometheus · **Status:** CORE · **Asal:** lama #15 · **Durasi:** 2 menit
- **Tujuan:** Peserta paham time-series dan perbedaan dengan database operasional.
- **Penjelasan:** Satu angka hari ini tidak cukup; kita perlu histori untuk melihat tren. Tabel ilustratif: durasi naik 10 → 12 → 15 → 25 menit, padahal volume relatif stabil — tanda degradasi.
- **Sumber:** Prometheus docs — Overview
- **Contoh:** Proyek tetap memakai schema PostgreSQL monitoring.* untuk run history, error, rekonsiliasi, dan insiden — detail yang tidak cocok disimpan di Prometheus.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Kenapa histori durasi lebih berguna daripada angka hari ini?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Prometheus bisa menggantikan warehouse.'
- **Dokumen:** M4_Monitoring_Metric_Catalog.md; EXECUTION_LIFECYCLES.md §E (Persistent Services) · **LAB:** LAB.md §3.2, M4.5
- **Transisi:** Bagaimana metrik pipeline sampai ke Prometheus?

## Slide 28 — How pipeline metrics reach Prometheus: a persistent exporter

- **Section:** E. Time Series & Prometheus · **Status:** CORE · **Asal:** lama #16 · **Durasi:** 3 menit
- **Tujuan:** Peserta memahami mekanisme pengumpulan metrik yang sebenarnya di proyek.
- **Penjelasan:** Prometheus tidak mengerti tabel asuransi atau script Python; Data Engineer harus mendefinisikan dan menginstrumentasi metrik. Di proyek, task pipeline berumur pendek: begitu selesai, prosesnya hilang. Karena Prometheus menarik (pull) data lewat HTTP, task itu tidak bisa di-scrape. Solusi proyek: task menulis state ke PostgreSQL, lalu exporter persisten mengubah state terbaru menjadi metrik setiap kali di-scrape.
- **Sumber:** Prometheus docs — Overview; When to use the Pushgateway; project: msig_de/exporter.py; 13_Infrastructure/prometheus/prometheus.yml
- **Contoh:** —
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Apa yang terjadi pada metrik bila task selesai dalam 2 detik dan scrape tiap 15 detik?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Prometheus bisa scrape script Python setelah selesai.' Tidak bisa.
- **Dokumen:** EXECUTION_LIFECYCLES.md §E; msig_de/exporter.py · **LAB:** LAB.md §3.2, M4.5
- **Transisi:** Seperti apa satu metrik di dalam Prometheus?

## Slide 29 — Metric anatomy, metric types and the cardinality rule

- **Section:** E. Time Series & Prometheus · **Status:** CORE · **Asal:** lama #17 · **Durasi:** 3 menit
- **Tujuan:** Peserta membaca struktur metrik dan memilih tipe yang benar.
- **Penjelasan:** Uraikan contoh nyata: nama metrik (dengan unit dasar 'seconds'), label pipeline, nilai, dan timestamp yang ditambahkan saat scrape. Label membedakan time series yang berkaitan.
- **Sumber:** Prometheus docs — Metric types; Metric and label naming; project: 14_Testing/tests/test_integration_pipeline.py::test_exporter_metrics_have_bounded_labels
- **Contoh:** Catatan desain: counter proyek dihitung dari count(*) tabel run; jika baris lama dihapus oleh retensi, nilainya bisa turun — PromQL memperlakukannya sebagai reset. Ini detail yang perlu diketahui saat desain retensi.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Counter atau gauge: jumlah run SUCCESS? status run terakhir?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'rate() bisa dipakai untuk gauge.'
- **Dokumen:** M4_Monitoring_Metric_Catalog.md; EXECUTION_LIFECYCLES.md §E (Persistent Services) · **LAB:** LAB.md §3.2, M4.5
- **Transisi:** Demo 2: lihat /metrics langsung dari terminal.

## Slide 30 — Demo 2 — Read the exporter's /metrics in the terminal

- **Section:** E. Time Series & Prometheus · **Status:** CORE · **Asal:** BARU · **Durasi:** 2,5 menit
- **Tujuan:** Membuktikan langsung bahwa exporter menyajikan angka pipeline dari monitoring.*.
- **Penjelasan:** Ikuti 7 langkah di slide. Langkah 3 memakai grep agar output pendek; tunjukkan juga baris '# HELP' dan '# TYPE' (gauge/counter). Nilai saat persiapan: last_run_success 1.0, last_run_duration 46.244 (full load 2026-12-13). Angka Anda bisa berbeda — polanya yang sama.
- **Visual:** Demo 7-step format with context chips.
- **Sumber:** msig_de/exporter.py; observability_verification.json (31 families); live check 2026-12-13
- **Contoh:** Live 2026-12-13: 31 baris '# TYPE msig_' (sama dengan observability_verification.json).
- **Instruksi demo:** Demo 2: `bash 13_Infrastructure/native/observability.sh status`; `curl -s 127.0.0.1:9108/metrics | grep -c '^# TYPE msig_'`; `curl -s 127.0.0.1:9108/metrics | grep msig_pipeline_last_run_success` (TERMINAL / CLI).
- **Expected output:** 31 family `msig_`; `msig_pipeline_last_run_success{pipeline="claims_ai_pipeline"} 1.0` bila run terakhir SUCCESS (EXPECTED OUTPUT; terverifikasi 2026-12-13).
- **Pertanyaan umum:** 'Kenapa tidak ada label claim_id di output ini?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Angka ini disimpan exporter.' Tidak: exporter menghitung ulang dari database setiap request.
- **Dokumen:** M4_Monitoring_Metric_Catalog.md; EXECUTION_LIFECYCLES.md §E (Persistent Services) · **LAB:** LAB.md M4.5 Langkah 5
- **Transisi:** Demo 3: angka yang sama, tetapi dengan histori, di Prometheus UI.

## Slide 31 — Prometheus in the project: scrape, store, query, evaluate

- **Section:** E. Time Series & Prometheus · **Status:** CORE · **Asal:** lama #18 · **Durasi:** 3 menit
- **Tujuan:** Peserta memahami komponen Prometheus tanpa menghafal sintaks.
- **Penjelasan:** Komponen: aplikasi terinstrumentasi (pipeline → monitoring DB), exporter, endpoint scrape, konfigurasi scrape, server Prometheus, penyimpanan time-series, PromQL, recording rules (menyimpan hasil query yang sering dipakai), alerting rules. Alertmanager tidak di-deploy di proyek.
- **Visual:** Screenshot nyata: target msig_pipeline_exporter dan prometheus UP; query msig_batch_metric{metric="claim_count"} = 37 (pada saat capture).
- **Sumber:** Prometheus docs — Overview; Understanding metric types (rate on counters); project: 13_Infrastructure/prometheus/*.yml; 15_Execution_Evidence/screenshots/prometheus_targets.png, prometheus_query.png
- **Contoh:** Ambang 93600 detik = 26 jam × 3600 — sama dengan freshness_sla_hours di config.
- **Instruksi demo:** Buka `13_Infrastructure/prometheus/prometheus.yml` dan rule files (VS CODE); Status → Targets di Prometheus UI.
- **Expected output:** Target msig_pipeline_exporter dan prometheus UP (screenshot prometheus_targets.png).
- **Pertanyaan umum:** 'Kenapa recording rule berguna padahal query-nya bisa ditulis langsung?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Recording rule mengirim alert.'
- **Dokumen:** M4_Monitoring_Metric_Catalog.md; EXECUTION_LIFECYCLES.md §E (Persistent Services) · **LAB:** LAB.md §3.2, M4.5
- **Transisi:** Demo 3: query yang sama di Prometheus UI.

## Slide 32 — Demo 3 — Query Prometheus: series, targets and rules

- **Section:** E. Time Series & Prometheus · **Status:** CORE · **Asal:** BARU · **Durasi:** 2,5 menit
- **Tujuan:** Menunjukkan Prometheus menyimpan histori, memantau target, dan mengevaluasi rule.
- **Penjelasan:** Ikuti 7 langkah. Di Graph, ubah rentang ke 1 jam agar terlihat garis datar 1. Status → Targets: msig_pipeline_exporter dan prometheus UP (scrape 15s). Alerts: 10 rule bawaan + grup praktikum (kosong sampai peserta memuat rule di M4.5).
- **Visual:** Demo 7-step format.
- **Sumber:** 13_Infrastructure/prometheus/*.yml; observability_verification.json; screenshots/prometheus_targets.png, prometheus_query.png
- **Contoh:** Saat persiapan (2026-12-13): OpenCriticalIncident firing (incident kritis terbuka), 9 rule lain inactive. Evidence: screenshots/prometheus_targets.png, prometheus_query.png.
- **Instruksi demo:** Demo 3: http://127.0.0.1:9090 → Query `msig_pipeline_last_run_success` → Execute → Graph 1 h; Status → Targets; Alerts (PROMETHEUS UI). Validasi: `curl '127.0.0.1:9090/api/v1/query?query=msig_pipeline_last_run_success'`.
- **Expected output:** Targets 2/2 UP; 10 alerting rules + grup praktikum; nilai "1" (EXPECTED OUTPUT).
- **Pertanyaan umum:** 'Kalau target exporter DOWN, alert mana yang akan firing setelah 1 menit?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Graph Prometheus = dashboard produksi.' UI ini untuk eksplorasi; dashboard untuk on-call ada di Grafana.
- **Dokumen:** M4_Monitoring_Metric_Catalog.md; EXECUTION_LIFECYCLES.md §E (Persistent Services) · **LAB:** LAB.md M4.5 Langkah 5
- **Transisi:** Sekarang lihat bagaimana Grafana menyajikan pertanyaan operasional.

## Slide 33 — Tool roles: orchestrate, process, store, collect, visualise

- **Section:** F. Grafana & Dashboards · **Status:** CORE · **Asal:** lama #19 · **Durasi:** 1 menit
- **Tujuan:** Peserta tidak lagi mencampur Prometheus dan Grafana.
- **Penjelasan:** Analogi: Prometheus adalah sistem pengumpul dan penyimpan metrik; Grafana adalah platform dashboard yang menyajikannya. Batas analogi: Prometheus punya UI query/grafik sederhana dan mengevaluasi alert; Grafana juga bisa membuat alert dan membaca banyak sumber selain Prometheus (di proyek: PostgreSQL).
- **Sumber:** Prometheus docs — Overview; Grafana docs — Dashboards overview, Alerting fundamentals; project: 13_Infrastructure/grafana/provisioning/datasources/datasources.yml
- **Contoh:** —
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Kalau Grafana mati, apakah alert Prometheus tetap dievaluasi?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Grafana menyimpan metrik.' Grafana membaca dari data source.
- **Dokumen:** M4_Monitoring_Dashboard_Concept.md · **LAB:** LAB.md M4.5 Langkah 5; M4.4
- **Transisi:** Bagaimana query menjadi panel?

## Slide 34 — From query to panel to dashboard — choose the right visual

- **Section:** F. Grafana & Dashboards · **Status:** CORE · **Asal:** lama #20 · **Durasi:** 1,5 menit
- **Tujuan:** Peserta memahami cara kerja dashboard.
- **Penjelasan:** Urutan: (1) metrik sudah ada di data source; (2) Grafana terhubung ke data source; (3) query menghasilkan data; (4) panel mengubahnya menjadi visual dengan unit dan ambang; (5) beberapa panel membentuk dashboard; (6) Data Engineer menafsirkan.
- **Sumber:** Grafana docs — Dashboards overview; project: 13_Infrastructure/grafana/dashboards/01_pipeline_overview.json; build_dashboards.py
- **Contoh:** Dashboard proyek dibuat sebagai kode (build_dashboards.py → JSON) dan di-provision otomatis. Kredensial data source diambil dari environment variable — jangan pernah ditampilkan.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Visual apa yang cocok untuk tren durasi 7 hari?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Warna hijau/merah tanpa ambang bermakna tetap informatif.'
- **Dokumen:** M4_Monitoring_Dashboard_Concept.md · **LAB:** LAB.md M4.5 Langkah 5; M4.4
- **Transisi:** Lima dashboard proyek dan prinsip desainnya.

## Slide 35 — Five implemented dashboards answer five operational questions

- **Section:** F. Grafana & Dashboards · **Status:** CORE · **Asal:** lama #21 · **Durasi:** 2 menit
- **Tujuan:** Peserta melihat dashboard nyata dan prinsip desainnya.
- **Penjelasan:** Setiap dashboard punya satu pertanyaan utama. Pertanyaan yang harus terjawab cepat: sehat? kapan sukses terakhir? data segar? berapa data diproses? ada task gagal? kualitas memburuk? ada anomali? perlu tindakan?
- **Sumber:** Project: 13_Infrastructure/grafana/dashboards/*.json; 15_Execution_Evidence/screenshots/grafana_0*.png; observability_verification.json
- **Contoh:** Evidence verifikasi (observability_verification.json): 49 panel — 40 berbasis Prometheus (semuanya mengembalikan data) dan 9 berbasis PostgreSQL (tabel/riwayat). Insiden dan request LLM di dashboard 5 berasal dari skenario B/D dan lab sebelumnya.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Dashboard mana yang Anda buka pertama jam 08.00?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Dashboard bagus = observable.'
- **Dokumen:** M4_Monitoring_Dashboard_Concept.md · **LAB:** LAB.md M4.5 Langkah 5; M4.4
- **Transisi:** Mari baca satu dashboard dengan benar.

## Slide 36 — Reading the actual Pipeline Overview and Freshness dashboards

- **Section:** F. Grafana & Dashboards · **Status:** CORE · **Asal:** lama #22 · **Durasi:** 2 menit
- **Tujuan:** Peserta bisa membaca dashboard nyata dan mengkritisi desainnya.
- **Penjelasan:** Baca panel satu per satu: metrik yang di-query, perilaku normal, perilaku abnormal, tindakan. Rasio sukses 69,4% terlihat rendah karena mencakup run uji kegagalan yang disengaja (pytest_fatal, skenario) — konteks penting sebelum panik.
- **Sumber:** Project: 15_Execution_Evidence/screenshots/grafana_01_pipeline_overview.png, grafana_04_freshness_reliability.png
- **Contoh:** Kelemahan desain nyata: panel 'Time since watermark commit' berwarna merah untuk 3,78 menit karena panel tidak diberi ambang — warna tanpa makna menyesatkan. 'Runs in progress = 1' pada saat capture: perlu dicek apakah ada run yang tertinggal berstatus RUNNING.
- **Instruksi demo:** Buka dashboard 1 dan 4 di Grafana (GRAFANA UI), mode viewer.
- **Expected output:** Panel sesuai screenshot grafana_01/04 (ACTUAL EVIDENCE saat capture).
- **Pertanyaan umum:** 'Panel mana yang warnanya menyesatkan, dan bagaimana memperbaikinya?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Success ratio 69% berarti pipeline buruk.' (konteks: run uji kegagalan disengaja)
- **Dokumen:** M4_Monitoring_Dashboard_Concept.md · **LAB:** LAB.md M4.5 Langkah 5; M4.4
- **Transisi:** Demo 4: telusuri satu panel sampai ke query-nya.

## Slide 37 — Demo 4 — Read a Grafana panel and trace it to its query

- **Section:** F. Grafana & Dashboards · **Status:** CORE · **Asal:** BARU · **Durasi:** 2,5 menit
- **Tujuan:** Menunjukkan panel Grafana hanyalah query tersimpan pada data source.
- **Penjelasan:** Ikuti 7 langkah. Tunjukkan JSON panel 'Last run success' (type stat, threshold merah < 1, hijau ≥ 1), lalu panel yang sama di UI, lalu Explore dengan PromQL yang sama. Tabel 'Recent pipeline runs' berasal dari MonitoringDB (SQL langsung, login read-only), bukan Prometheus.
- **Visual:** Demo 7-step format.
- **Sumber:** 13_Infrastructure/grafana/dashboards/01_pipeline_overview.json; provisioning/dashboards; screenshots/grafana_01_pipeline_overview.png
- **Contoh:** Folder Grafana: 'MSIG AI Data Engineering (synthetic)' (provisioning/dashboards). Screenshot evidence: grafana_01_pipeline_overview.png.
- **Instruksi demo:** Demo 4: buka `13_Infrastructure/grafana/dashboards/01_pipeline_overview.json` (VS CODE) → Grafana http://127.0.0.1:3000 → folder "MSIG AI Data Engineering (synthetic)" → 1. Pipeline Overview → panel menu → Explore (GRAFANA UI).
- **Expected output:** Stat "Last run success" = 1 (hijau); query sama dengan Demo 3; refresh 30 s.
- **Pertanyaan umum:** 'Kalau Prometheus mati, panel mana yang masih terisi?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Grafana menyimpan metrik.' Grafana hanya menyimpan definisi dashboard.
- **Dokumen:** M4_Monitoring_Dashboard_Concept.md · **LAB:** LAB.md M4.5 Langkah 5
- **Transisi:** Cek pemahaman arsitektur sebelum alerting.

## Slide 38 — Knowledge check 2 — monitoring architecture

- **Section:** F. Grafana & Dashboards · **Status:** CORE · **Asal:** BARU · **Durasi:** 1,5 menit
- **Tujuan:** Mengecek pemahaman rantai observability, persistensi, dan timing.
- **Penjelasan:** Diskusi 2 menit. Jawaban di M4_Trainer_Teaching_Guide.md §9 (trainer only).
- **Visual:** Question list.
- **Sumber:** —
- **Contoh:** —
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** Pertanyaan knowledge check ada di slide; jawaban → lihat Trainer guide §9.
- **Dokumen:** M4_Monitoring_Dashboard_Concept.md · **LAB:** LAB.md M4.5 Pertanyaan Pemahaman
- **Transisi:** Metric vs alert: kapan sebuah angka memanggil manusia?

## Slide 39 — Metric vs alert: a number over time vs a rule that calls someone

- **Section:** G. Alerting · **Status:** CORE · **Asal:** BARU · **Durasi:** 1,5 menit
- **Tujuan:** Peserta membedakan metric (diamati) dan alert (rule + state + severity, meminta tindakan).
- **Penjelasan:** Metric msig_pipeline_last_run_success dibuat exporter, disampel tiap scrape 15 detik, ditampilkan di Grafana. Alert PipelineRunFailed adalah rule expr == 0, severity critical, dievaluasi tiap 15 detik. Tanpa 'for', state langsung firing pada evaluasi pertama kondisi benar. ExporterDatabaseDown memakai for: 1m sehingga pending dulu. Notifikasi keluar tidak ada (Alertmanager tidak di-deploy).
- **Visual:** Two cards + sample/state timeline.
- **Sumber:** msig_de/exporter.py; 13_Infrastructure/prometheus/alert_rules.yml (PipelineRunFailed, ExporterDatabaseDown); prometheus.yml evaluation_interval 15s
- **Contoh:** —
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Sebutkan satu metrik yang cukup dilihat di dashboard, tanpa alert.' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Semua metrik perlu alert.' Itu resep alert fatigue — banyak metrik hanya untuk dashboard atau investigasi.
- **Dokumen:** M4_Monitoring_Dashboard_Concept.md (alert matrix); 16_Technical_Documentation/runbook_incidents.md · **LAB:** LAB.md M4.3
- **Transisi:** Mari bedah anatomi satu alert rule.

## Slide 40 — Monitoring observes, alerting calls someone: rule anatomy

- **Section:** G. Alerting · **Status:** CORE · **Asal:** lama #23 · **Durasi:** 2 menit
- **Tujuan:** Peserta bisa membedah alert rule.
- **Penjelasan:** Komponen alert rule: metrik, kondisi, ambang, interval evaluasi, durasi evaluasi ('for'), severity, tujuan notifikasi, pemilik, instruksi investigasi. Di proyek, owner dan instruksi diletakkan di runbook (link di annotation), bukan di rule.
- **Sumber:** Prometheus docs — Alerting rules; project: 13_Infrastructure/prometheus/alert_rules.yml; LAB.md M4.3 (you write your own rule)
- **Contoh:** Hanya ExporterDatabaseDown yang memakai 'for: 1m' (kotak hijau di slide). Rule lain langsung firing — masuk akal untuk status run terakhir, tetapi perlu ditinjau untuk metrik yang berfluktuasi. Di LAB M4.3 peserta menulis rule sendiri; jangan tampilkan solusinya (folder kunci/).
- **Instruksi demo:** Buka `13_Infrastructure/prometheus/alert_rules.yml` (VS CODE) dan /alerts (PROMETHEUS UI).
- **Expected output:** 10 rule; status inactive/firing sesuai kondisi saat itu.
- **Pertanyaan umum:** 'Apa yang berubah bila rule ini diberi for: 5m?' (pembahasan: lihat Trainer guide)
- **Dokumen:** M4_Monitoring_Dashboard_Concept.md (alert matrix); 16_Technical_Documentation/runbook_incidents.md · **LAB:** LAB.md M4.3
- **Transisi:** Kondisi apa saja yang layak di-alert?

## Slide 41 — Six kinds of alert conditions — all present in the project

- **Section:** G. Alerting · **Status:** CORE · **Asal:** lama #24 · **Durasi:** 2 menit
- **Tujuan:** Peserta mengenali jenis alert dan memilih ambang yang tepat.
- **Penjelasan:** Telusuri 10 alert rule proyek dan kelompokkan ke enam jenis. 'absent()' penting: jika metrik tiba-tiba hilang, itu juga masalah (exporter mati).
- **Sumber:** Project: 13_Infrastructure/prometheus/alert_rules.yml; 16_Technical_Documentation/reliability_and_observability.md §4
- **Contoh:** AbnormalBatchVolume adalah jembatan M3 → M4: flag dari detektor M3 menjadi alert, dengan severity warning dan pesan 'investigate, do not auto-reject'.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Kenapa absent() penting untuk ExporterDatabaseDown?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Ambang statis cocok untuk semua metrik.'
- **Dokumen:** M4_Monitoring_Dashboard_Concept.md (alert matrix); 16_Technical_Documentation/runbook_incidents.md · **LAB:** LAB.md M4.3
- **Transisi:** Apa yang terjadi setelah kondisi bernilai benar?

## Slide 42 — Alert lifecycle — and what is (not) deployed for notification

- **Section:** G. Alerting · **Status:** CORE · **Asal:** lama #25 · **Durasi:** 2 menit
- **Tujuan:** Peserta paham siklus alert dan tidak mengklaim notifikasi yang tidak ada.
- **Penjelasan:** Bedakan empat hal: state evaluasi (pending/firing), pengiriman notifikasi, acknowledgment manusia, dan penyelesaian insiden. Acknowledgment tidak otomatis menyelesaikan insiden.
- **Sumber:** Prometheus docs — Alerting rules; Grafana docs — Alerting fundamentals (v13.3); project: alert_rules.yml; 15_Execution_Evidence/07_reliability/alert_firing_history.json; screenshots/prometheus_alerts.png
- **Contoh:** Proyek sengaja tidak mengonfigurasi kanal eksternal (email/Teams/Slack). Alert terlihat di UI Prometheus; notifikasi aplikasi ditulis ke file lokal dan tabel monitoring.alerts. Riwayat nyata: QualityGateFailed, AbnormalBatchVolume, PipelineRunFailed, OpenCriticalIncident pernah firing (alert_firing_history.json).
- **Instruksi demo:** Buka http://127.0.0.1:9090/alerts (PROMETHEUS UI).
- **Expected output:** Daftar 10 rule; saat capture FIRING 1 (OpenCriticalIncident).
- **Pertanyaan umum:** 'Firing berarti sudah ada orang yang tahu?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Firing = notifikasi terkirim.' (Alertmanager tidak di-deploy)
- **Dokumen:** M4_Monitoring_Dashboard_Concept.md (alert matrix); 16_Technical_Documentation/runbook_incidents.md · **LAB:** LAB.md M4.3
- **Transisi:** Terlalu banyak alert sama berbahayanya dengan terlalu sedikit.

## Slide 43 — Alert fatigue, routing and escalation

- **Section:** G. Alerting · **Status:** CORE · **Asal:** lama #26 · **Durasi:** 1,5 menit
- **Tujuan:** Peserta menyadari bahaya alert fatigue.
- **Penjelasan:** Alert yang terlalu banyak membuat tim berhenti membacanya, sehingga alert kritis terlewat. Setiap alert harus punya severity, pemilik, dan tindakan.
- **Sumber:** Beyer et al. (2018) SRE Workbook, ch. 5 Alerting on SLOs; project: 16_Technical_Documentation/runbook_incidents.md; screenshots/grafana_03_anomalies.png
- **Contoh:** Dashboard anomali menunjukkan 61 anomali menunggu review pada saat capture. Jika antrian review tidak pernah dikosongkan, itu tanda threshold atau proses review perlu dievaluasi (ingat M3: kalibrasi threshold).
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Alert mana di proyek ini yang menurut Anda layak membangunkan orang jam 2 pagi?' (diskusi; pembahasan di Trainer guide §9) (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Lebih banyak alert = lebih aman.'
- **Dokumen:** M4_Monitoring_Dashboard_Concept.md (alert matrix); 16_Technical_Documentation/runbook_incidents.md · **LAB:** LAB.md M4.3
- **Transisi:** Alert bersifat reaktif. Bisakah bertindak lebih awal? Incident prevention.

## Slide 44 — From reactive to proactive: watch leading indicators

- **Section:** H. Incident Prevention & Recovery · **Status:** CORE · **Asal:** lama #27 · **Durasi:** 2 menit
- **Tujuan:** Peserta melihat nilai indikator awal.
- **Penjelasan:** Reaktif: pipeline harian gagal, alert berbunyi, tim merespons. Proaktif: monitoring menunjukkan durasi naik perlahan beberapa hari; tim menyelidiki sebelum tenggat terlewat. Indikator lagging memberi tahu masalah sudah terjadi; indikator leading memberi tanda risiko meningkat.
- **Visual:** Grafik ilustratif: durasi naik dari 10 ke 24 menit; garis peringatan 20 menit, batas 30 menit.
- **Sumber:** Beyer et al. (2016) SRE, ch. 6 Monitoring Distributed Systems; illustrative data
- **Contoh:** Di proyek, leading indicator yang tersedia: msig_task_retries_total (frekuensi retry), msig_watermark_source_lag_seconds, quality_score per run. Tren durasi historis per task belum divisualisasikan sebagai time series — ide perbaikan.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Leading indicator apa yang paling murah untuk mulai dipantau?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Pencegahan menjamin nol kegagalan.'
- **Dokumen:** reliability_and_observability.md §3.G.2–G.6; runbook_incidents.md · **LAB:** LAB.md M4.6
- **Transisi:** Kontrol rekayasa apa yang mencegah insiden?

## Slide 45 — Preventive engineering controls built into the project

- **Section:** H. Incident Prevention & Recovery · **Status:** CORE · **Asal:** lama #28 · **Durasi:** 2 menit
- **Tujuan:** Peserta melihat kontrol pencegahan konkret.
- **Penjelasan:** Untuk setiap kontrol jelaskan: kegagalan apa yang ditangani, cara kerja, di mana tempatnya, keterbatasannya. Contoh: timeout mencegah task menggantung selamanya, tetapi timeout terlalu pendek bisa memotong pekerjaan sah.
- **Sumber:** Project: 16_Technical_Documentation/reliability_and_observability.md §1; msig_de/runtime.py; config.yaml › pipeline
- **Contoh:** Diskusi LAB: tiga kontrol yang MENCEGAH (bukan hanya mendeteksi): quality gate yang memblok publikasi, publish atomik, watermark yang hanya dikomit setelah rekonsiliasi.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Kontrol mana yang mencegah, mana yang hanya mendeteksi?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Timeout panjang selalu lebih aman.'
- **Dokumen:** reliability_and_observability.md §3.G.2–G.6; runbook_incidents.md · **LAB:** LAB.md M4.6
- **Transisi:** Retry sangat berguna — dan berbahaya tanpa idempotency.

## Slide 46 — Retry only what is retryable — and make reruns idempotent

- **Section:** H. Incident Prevention & Recovery · **Status:** CORE · **Asal:** lama #29 · **Durasi:** 1,5 menit
- **Tujuan:** Peserta tahu kapan retry dan mengapa idempotency wajib.
- **Penjelasan:** Retry cocok untuk kegagalan sementara. Parameter: jumlah percobaan, jeda, exponential backoff (jeda berlipat), batas maksimum, kelayakan retry, timeout. Kegagalan deterministik harus dieskalasi, bukan diulang.
- **Sumber:** Airflow 2.10.5 docs — Tasks (retries, execution_timeout); project: msig_de/runtime.py (run_task, _is_transient); 09_Airflow_Orchestration/dags/msig_common.py; scenario_D.json
- **Contoh:** Ilustratif: 10.000 klaim, gagal setelah sebagian tertulis; rerun tanpa proteksi menyisipkan sebagian dua kali. Proyek mencegahnya: staging delete-then-insert per run_id, warehouse UPSERT dengan guard source_updated_at, publish dalam satu transaksi. Test proyek: test_incremental_rerun_is_idempotent.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Kenapa retry tanpa idempotency bisa menggandakan baris?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Retry menyelesaikan semua kegagalan.'
- **Dokumen:** reliability_and_observability.md §3.G.2–G.6; runbook_incidents.md · **LAB:** LAB.md M4.6
- **Transisi:** Berapa lama sebenarnya jeda retry? Angka nyata dari code.

## Slide 47 — Retry backoff with real values: 3 attempts, 1 s base, 8 s cap

- **Section:** H. Incident Prevention & Recovery · **Status:** CORE · **Asal:** BARU · **Durasi:** 2 menit
- **Tujuan:** Peserta menghitung jeda retry nyata dari code + config dan mengonfirmasinya di evidence.
- **Penjelasan:** delay = min(max_delay 8, base 1 × 2^(i−1)) × (0.5 + random()). Attempt 1 gagal transient → 1 s × jitter = 0,5–1,5 s. Attempt 2 gagal → 2 s × jitter = 1–3 s. Attempt 3 gagal → status FAILED, exception di-raise, tidak menunggu. Cap 8 s baru berlaku pada jeda ke-4 (2³) — tidak pernah tercapai dengan 3 attempt. Total tunggu maksimum 4,5 s. Error non-transient langsung FAILED pada attempt pertama.
- **Visual:** Code excerpt + value table + evidence strip.
- **Sumber:** msig_de/runtime.py (run_task, _is_transient, time_limit); config.yaml › pipeline.retry; 15_Execution_Evidence/11_scenarios_run1.log (inc_20261202T072747_326287); 09_Airflow_Orchestration/dags/msig_common.py (DEFAULT_ARGS)
- **Contoh:** ACTUAL: 11_scenarios_run1.log, run inc_20261202T072747_326287: RETRY 07:27:47.508 → attempt 2 started 07:27:48.622 (1,11 s, di dalam 0,5–1,5 s; termasuk penulisan DB) → SUCCESS. Airflow menambah retries 1 (retry_delay 5 s, exponential, maks 30 s) di level proses — kecuali task NO_RETRY (retries=0).
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Kalau max_attempts dinaikkan ke 5, berapa jeda keempat sebelum jitter?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'max_delay 8 berarti selalu menunggu 8 detik.' Itu batas atas, bukan nilai jeda.
- **Dokumen:** reliability_and_observability.md §3.G.2 (retry dan timeout) · **LAB:** LAB.md M4.6
- **Transisi:** Lima task tidak pernah mendapat retry otomatis. Kenapa?

## Slide 48 — NO_RETRY: five tasks get exactly one attempt — and why

- **Section:** H. Incident Prevention & Recovery · **Status:** CORE · **Asal:** BARU · **Durasi:** 1,5 menit
- **Tujuan:** Peserta tahu lima task NO_RETRY dan alasan masing-masing.
- **Penjelasan:** pipeline.run_single_task memberi retries=1 (satu attempt) untuk task di NO_RETRY; DAG memakai msig_common.NO_RETRY_TASKS → retries=0. test_no_retry_sets_in_sync memastikan kedua set identik. Alasannya: task ini deterministik (schema_validation, reconciliation) atau mengubah state penting (quality_gate, warehouse_publish, commit_watermark). Mengulang tanpa diagnosis bisa menutupi masalah atau mengubah state dua kali.
- **Visual:** Code line + 3-column table.
- **Sumber:** msig_de/pipeline.py (NO_RETRY, run_single_task); 09_Airflow_Orchestration/dags/msig_common.py (NO_RETRY_TASKS → retries=0); 14_Testing/tests/test_airflow_dags.py::test_no_retry_sets_in_sync
- **Contoh:** Skenario D: warehouse_publish FAILED 'permission denied' pada attempt 1 — tidak di-retry; failure path membuat incident, diagnosis LLM, human review.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Task mana di daftar ini yang paling berbahaya bila berjalan dua kali?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Lebih aman me-retry semuanya.' Retry pada error data hanya membuang waktu dan menunda eskalasi.
- **Dokumen:** reliability_and_observability.md §3.G.2 · **LAB:** LAB.md M4.6 Langkah 2
- **Transisi:** Lalu apa bedanya retry dengan rerun?

## Slide 49 — Retry vs rerun: same run in seconds vs new run after a fix

- **Section:** H. Incident Prevention & Recovery · **Status:** CORE · **Asal:** BARU · **Durasi:** 2 menit
- **Tujuan:** Peserta membedakan retry (otomatis, run sama) dan rerun (run baru setelah perbaikan).
- **Penjelasan:** Retry: run_task di dalam task yang sama, run_id sama, attempt +1, hitungan detik, hanya error transient. Rerun: keputusan manusia/scheduler, run_id baru, setelah penyebab diperbaiki; aman karena publish atomik (tidak ada data setengah jadi) dan watermark belum di-commit, sehingga run baru mengambil ulang perubahan yang sama tepat sekali.
- **Visual:** Comparison table + two-lane timeline.
- **Sumber:** 15_Execution_Evidence/11_scenarios/scenario_D.json (transient_run, fatal_run, rerun); msig_de/runtime.py; msig_de/warehouse.py (commit_watermark); 04_Data_Engineering_Fundamentals/step05_incremental_load.py
- **Contoh:** ACTUAL scenario_D.json: transient_run inc_20261211T072458_e72dc5 (attempt 1 RETRY → 2 SUCCESS); fatal_run inc_20261211T072500_d59574 FAILED, watermark tetap 2026-07-29 19:51:38+07:00, fact_claim 17.820 → 17.820; rerun inc_20261211T072539_be011c SUCCESS, fact_claim 17.862, watermark 2026-07-30 19:54:16+07:00.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Apa yang harus dicek sebelum menekan tombol rerun?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Rerun = klik retry di Airflow.' Klik 'clear' pada task memakai run_id yang sama; rerun di LAB M4.6 adalah run baru via step05_incremental_load.py.
- **Dokumen:** reliability_and_observability.md §3.G.2–G.6; runbook_incidents.md · **LAB:** LAB.md M4.6
- **Transisi:** Bukti lengkap skenario D: watermark yang dijaga.

## Slide 50 — Failure, preserved watermark, safe rerun — proven in scenario D

- **Section:** H. Incident Prevention & Recovery · **Status:** CORE · **Asal:** lama #30 · **Durasi:** 2 menit
- **Tujuan:** Peserta memahami penanganan watermark yang aman.
- **Penjelasan:** Ingat M1: watermark adalah penanda sampai mana data sudah diproses. Jika watermark maju padahal publish gagal, data periode itu tidak akan pernah diambil lagi (hilang). Karena itu proyek hanya mengusulkan watermark saat extract, lalu mengkomitnya setelah publish DAN rekonsiliasi berhasil.
- **Sumber:** Project: 15_Execution_Evidence/11_scenarios/scenario_D.json; 14_Testing/tests/test_integration_pipeline.py; 16_Technical_Documentation/reliability_and_observability.md
- **Contoh:** Bukti skenario D (scenario_D.json, 2026-12-11): watermark tetap 2026-07-29 19:51:38+07:00 dan fact_claim tetap 17.820 setelah publish gagal; rerun mengekstrak ulang perubahan yang tertahan dan mempublikasikannya tepat sekali (claims 83 = 1 karantina + 82 publish; fact_claim 17.862; watermark 2026-07-30 19:54:16+07:00). LAB M4.6 mereproduksi ini dengan --inject fatal:warehouse_publish.
- **Instruksi demo:** Demo 5 (bagian praktik, menit 20–28): `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject fatal:warehouse_publish`, lalu tanpa flag (TERMINAL / CLI).
- **Expected output:** Run 1 FAILED, fact_claim sebelum = sesudah, watermark tidak maju; rerun SUCCESS, fact_claim bertambah sekali (EXPECTED OUTPUT LAB.md M4.6).
- **Pertanyaan umum:** 'Ekstraksi sukses tetapi rekonsiliasi gagal — watermark boleh maju?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Watermark boleh maju bila ekstraksi sukses.'
- **Dokumen:** reliability_and_observability.md §3.G.6 (Watermark) · **LAB:** LAB.md M4.6
- **Transisi:** Dependensi menentukan apa yang berjalan setelah kegagalan.

## Slide 51 — Dependencies isolate failures — the final status must tell the truth

- **Section:** H. Incident Prevention & Recovery · **Status:** CORE · **Asal:** lama #31 · **Durasi:** 1,5 menit
- **Tujuan:** Peserta paham peran dependency management.
- **Penjelasan:** Airflow mengatur dependensi upstream/downstream, retry, task yang di-skip, dan publikasi yang terkontrol. Jika validasi gagal, branch mengarahkan ke jalur blokir, sehingga publish tidak pernah berjalan.
- **Sumber:** Project: 09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py; 15_Execution_Evidence/screenshots/airflow_main_dag_graph.png; Airflow docs — Tasks
- **Contoh:** Screenshot grid: kolom terakhir menunjukkan run 'dag4_technical_failure' — task gagal (merah), jalur failure (incident_on_failure → … → mark_run_failed) berjalan. Detail AI di DAG dibahas di M5.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Kenapa jalur kegagalan sengaja exit 1?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'DAG hijau = data terbit.'
- **Dokumen:** reliability_and_observability.md §3.G.2–G.6; runbook_incidents.md · **LAB:** LAB.md M4.6
- **Transisi:** Saat terjadi masalah: incident management dan pemulihan aman.

## Slide 52 — Incident lifecycle, root cause analysis and safe recovery

- **Section:** H. Incident Prevention & Recovery · **Status:** CORE · **Asal:** lama #32 · **Durasi:** 2 menit
- **Tujuan:** Peserta memahami alur insiden dan pemulihan yang memulihkan integritas data.
- **Penjelasan:** Triage: tentukan severity, sistem terdampak, respons. Investigate: metrics, log, hasil validasi, dependensi. Contain: hentikan dampak (misal blokir publikasi). Recover: proses ulang dengan aman. Validate: pastikan pipeline dan data benar. Improve: perbaiki penyebab dan cegah terulang.
- **Sumber:** Beyer et al. (2018) SRE Workbook, ch. 9 Incident Response, ch. 10 Postmortem Culture; project: 03_Database_Setup/sql/05_monitoring_tables.sql; runbook_incidents.md
- **Contoh:** Runbook proyek: PipelineRunFailed → cek dashboard, monitoring.task_runs, log JSONL, diagnosis LLM; perbaiki penyebab; JANGAN commit watermark manual; jalankan run baru. Detail insiden disimpan di PostgreSQL (bukan label Prometheus).
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Kapan sebuah alert berubah menjadi incident?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Restart job = recovery.'
- **Dokumen:** reliability_and_observability.md §3.G.2–G.6; runbook_incidents.md · **LAB:** LAB.md M4.6
- **Transisi:** Cek pemahaman retry, recovery, dan rekonsiliasi.

## Slide 53 — Knowledge check 3 — retry, recovery and reconciliation

- **Section:** H. Incident Prevention & Recovery · **Status:** CORE · **Asal:** BARU · **Durasi:** 1,5 menit
- **Tujuan:** Mengecek pemahaman retry/rerun, NO_RETRY, perhitungan backoff, dan rekonsiliasi.
- **Penjelasan:** Diskusi 2–3 menit; minta satu peserta menghitung backoff di papan. Jawaban di M4_Trainer_Teaching_Guide.md §9 (trainer only).
- **Visual:** Question list.
- **Sumber:** —
- **Contoh:** —
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** Pertanyaan knowledge check ada di slide; jawaban → lihat Trainer guide §9.
- **Dokumen:** reliability_and_observability.md §3.G.2–G.6; runbook_incidents.md · **LAB:** LAB.md M4.6 Pertanyaan Pemahaman
- **Transisi:** AI membantu deteksi dan investigasi — tetapi kontrol tetap utama.

## Slide 54 — AI helps detect and investigate; controls remain essential

- **Section:** I. AI For Reliability · **Status:** CORE · **Asal:** lama #33 · **Durasi:** 4 menit
- **Tujuan:** Peserta tahu di mana AI memberi nilai dan batasnya.
- **Penjelasan:** AI melengkapi kontrol, tidak menggantikannya. Yang benar-benar ada di proyek: (1) deteksi anomali batch dari M3 yang flag-nya diekspor ke Prometheus dan memicu alert AbnormalBatchVolume; (2) diagnosis insiden oleh LLM pada evidence tersanitasi, output JSON tervalidasi, injeksi prompt di log terdeteksi dan dinetralkan, keputusan tetap di human review. Yang TIDAK ada: model anomali operasional (durasi/retry) dan prediksi kegagalan.
- **Sumber:** Liu et al. (2008); Chandola et al. (2009); project: msig_de/anomaly_model.py, msig_de/incidents.py, scenario_D.json; PROJECT_STATUS.md
- **Contoh:** Skenario D: LLM menyimpulkan kegagalan publish 'appears to be an access or configuration issue rather than a blocking data-quality rule' — itu hipotesis berbasis evidence, bukan akar masalah terverifikasi. Detail integrasi LLM di M5.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Apakah flag anomali berarti data salah?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'AI memprediksi kegagalan.'
- **Dokumen:** PROJECT_STATUS.md; reliability_and_observability.md §3.G.7 · **LAB:** — (M3/M5)
- **Transisi:** Semua digabung: arsitektur terintegrasi dan empat skenario.

## Slide 55 — Integrated observability architecture and tested scenarios

- **Section:** K. Integrated Case · **Status:** CORE · **Asal:** lama #34 · **Durasi:** 2 menit
- **Tujuan:** Peserta melihat semua komponen bekerja bersama.
- **Penjelasan:** Bedakan lima aliran agar diagram tidak membingungkan: data bisnis, orkestrasi, metrik, alert, investigasi. Lalu telusuri skenario.
- **Sumber:** Project: 15_Execution_Evidence/11_scenarios/scenario_A–D.json, scenario_summary.md; alert_firing_history.json
- **Contoh:** Skenario A–D semua memenuhi ekspektasinya (4/4, 9/9, 8/8, 10/10; scenario_summary.md, eksekusi 2026-12-11). A: 87 klaim, 0 karantina, 87 publish. C: lonjakan 116 vs baseline 36 dan batch kosong 0 vs baseline 34,5 — keduanya ditandai robust_seasonal (pending review), run tidak diblokir. Durasi abnormal: rule ada (300 s) tetapi tidak dieksekusi.
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** 'Skenario mana yang paling mirip dengan masalah di tempat kerja Anda?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Satu skenario sukses cukup sebagai bukti.'
- **Dokumen:** 15_Execution_Evidence/11_scenarios/scenario_summary.md · **LAB:** LAB.md M4.6
- **Transisi:** Sekarang Anda menjalankannya: praktik terpandu.

## Slide 56 — Guided practice (32 minutes): query, alert, fail, recover

- **Section:** L. Guided Practice · **Status:** CORE · **Asal:** lama #35 · **Durasi:** 26 menit
- **Tujuan:** Praktik terpandu yang realistis.
- **Penjelasan:** LAB.md dirancang 60–75 menit; blok praktik 32 menit = 26 menit di slide ini + Demo 2–4 yang sudah dibawakan di slide 30, 32, 37. Jalur Inti (semua OS): Langkah 1, 2, 5. Jalur Lengkap (exporter/Prometheus/Grafana): Langkah 3, 4, 6 — trainer mendemokan bila peserta tidak bisa menjalankan.
- **Sumber:** Project: 17_Praktikum/M4_Pipeline_Reliability/LAB.md; latihan/*; 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py; 13_Infrastructure/native/observability.sh
- **Contoh:** Expected output menurut LAB.md: top DQ rules didominasi referential integrity (*_EXISTS); run 1 FAILED dengan before.fact_claim_rows = after.fact_claim_rows; rerun SUCCESS dan fact_claim bertambah sekali; PipelineRunFailed firing dalam ±30 detik (Jalur Lengkap). Demo 2–4 sudah ditunjukkan di slide masing-masing, sehingga menit 14–20 dipakai peserta untuk M4.5 (memuat rule).
- **Instruksi demo:** Ikuti tabel di slide (Jalur Inti: Langkah 1, 2, 5; Jalur Lengkap: 3, 4, 6). Perintah persis ada di LAB.md.
- **Expected output:** Lihat kolom Expected di slide; `python 17_Praktikum/cek.py M4` lulus.
- **Pertanyaan umum:** 'Siapa yang sudah melihat PipelineRunFailed firing di Prometheus Anda?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Jalur Lengkap wajib untuk semua peserta.'
- **Dokumen:** 17_Praktikum/M4_Pipeline_Reliability/LAB.md §7 · **LAB:** LAB.md §7 (M4.2, M4.3, M4.5, M4.6, M4.4)
- **Transisi:** Output resmi: Monitoring Dashboard Concept.

## Slide 57 — Monitoring Dashboard Concept: questions, metrics, layout, alerts

- **Section:** M. Monitoring Dashboard Concept · **Status:** CORE · **Asal:** lama #36 · **Durasi:** 3 menit
- **Tujuan:** Peserta tahu bentuk output resmi dan bisa mengadaptasinya.
- **Penjelasan:** Konsep dashboard dimulai dari tujuan dan pengguna, lalu pertanyaan operasional, katalog metrik, tata letak lima area, matriks alert, dan arsitektur. Contoh lengkap berbasis proyek ada di M4_Monitoring_Dashboard_Concept.md dan katalog metrik di M4_Monitoring_Metric_Catalog.md. Lembar kerja peserta: latihan/m4_dashboard_konsep.md (cek.py M4).
- **Sumber:** Project: 13_Infrastructure/grafana/dashboards/*.json; alert_rules.yml; M4_Monitoring_Dashboard_Concept.md; 17_Praktikum/M4_Pipeline_Reliability/latihan/m4_dashboard_konsep.md
- **Contoh:** —
- **Instruksi demo:** Mulai Latihan M4.4 `17_Praktikum/M4_Pipeline_Reliability/latihan/m4_dashboard_konsep.md` (VS CODE).
- **Expected output:** Draf konsep 5 panel (diselesaikan setelah kelas).
- **Pertanyaan umum:** 'Panel mana yang akan Anda buang dari 5 dashboard bawaan, dan kenapa?' (pembahasan: lihat Trainer guide) · Miskonsepsi: 'Semua metrik harus jadi alert.'
- **Dokumen:** M4_Monitoring_Dashboard_Concept.md; M4_Monitoring_Metric_Catalog.md · **LAB:** LAB.md M4.4
- **Transisi:** Ringkasan, knowledge check, dan penutup Hari 1.

## Slide 58 — Monitor. Detect. Alert. Prevent. Recover.

- **Section:** N. Summary · **Status:** CORE · **Asal:** lama #37 · **Durasi:** 4 menit
- **Tujuan:** Merangkum, menguji pemahaman, dan menutup Hari 1.
- **Penjelasan:** Rangkum lima kemampuan: monitor, detect, alert, prevent, recover. Beri 1–2 menit untuk lima pertanyaan knowledge check di slide; konfirmasi jawaban lisan peserta. Kunci jawaban dan pembahasan ada di M4_Trainer_Teaching_Guide.md §9 (trainer only, tidak ikut paket peserta).
- **Sumber:** —
- **Contoh:** —
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** Gunakan lima pertanyaan di slide; minta jawaban lisan singkat. (pembahasan: lihat Trainer guide)
- **Dokumen:** M4_Trainer_Teaching_Guide.md (trainer only) · **LAB:** LAB.md completion checklist
- **Transisi:** Hari 1: M1 menunjukkan bagaimana data mengalir; M2 bagaimana AI membantu SQL; M3 bagaimana kualitas data dilindungi; M4 bagaimana pipeline dimonitor dan dijaga andal. Kita sekarang bisa membangun, memvalidasi, dan memonitor pipeline. Pertanyaan Hari 2: bagaimana AI menjadi komponen yang dieksekusi di dalam workflow enterprise otomatis? → M5 — AI in Data Pipeline & Workflow.

## Slide 59 — References

- **Section:** References · **Status:** OPTIONAL_REFERENCE · **Asal:** lama #38 · **Durasi:** 0 menit
- **Tujuan:** Sumber yang bisa diverifikasi.
- **Penjelasan:** Referensi eksternal diperiksa 3 Desember 2026. Tidak perlu dibacakan.
- **Sumber:** See M4_Reference_Register.md
- **Contoh:** —
- **Instruksi demo:** —
- **Expected output:** —
- **Pertanyaan umum:** —
- **Dokumen:** M4_Reference_Register.md · **LAB:** —
- **Transisi:** —
