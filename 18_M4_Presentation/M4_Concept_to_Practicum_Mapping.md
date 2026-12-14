# M4 — Pemetaan Konsep ke Praktikum

Praktikum: `17_Praktikum/M4_Pipeline_Reliability/LAB.md` (dirancang 60–75 menit). Di kelas tersedia **26 menit** di slide 35, ditambah Demo 2–4 (slide 17, 19, 22) yang sudah dibawakan di bagian teori. Nomor slide berlaku untuk `M4_Pipeline_Reliability_MSIG.pptx` dan `M4_Pipeline_Reliability_MSIG_ID.pptx` (38 slide, urutan identik).

- **Jalur Inti** (semua OS): M4.2, M4.3, M4.6.
- **Jalur Lengkap** (exporter / Prometheus / Grafana native): M4.5 — trainer mendemokan bila lingkungan peserta tidak mendukung.

Perintah diambil dari LAB.md dan `07_Pipeline_Reliability/README.md`.

> Proyek pelatihan sintetis. Jangan membuka `.env`, `kunci/`, atau `02_Synthetic_Data/trainer_only/` di proyektor. Kunci jawaban hanya untuk trainer.

## 1. Konsep → slide → praktikum → bukti

| Konsep | Slide | Aktivitas praktikum | File / perintah | Yang diamati (EXPECTED OUTPUT) | Bukti |
|---|---|---|---|---|---|
| Metadata monitoring vs data mentah | 11 | Latihan M4.2 | `latihan/m4_q1_success_rate.sql` via `python 17_Praktikum/jalankan_sql.py … --tampil` | success rate dihitung dari `monitoring.pipeline_runs` | LAB.md |
| Metrik kualitas / DQ rules | 11–12 | Latihan M4.2 | `latihan/m4_q2_top_dq_rules.sql` | rule gagal teratas didominasi referential integrity (*_EXISTS) | LAB.md |
| Freshness | 8, 11 | Latihan M4.2 | `latihan/m4_q3_freshness.sql` | umur watermark per tabel | LAB.md |
| Anatomi alert rule (`expr`, `for`, severity) | 23–24 | Latihan M4.3 | lengkapi rule `StaleWarehouseData` di `latihan/m4_alert_rule.yml`; `python 17_Praktikum/cek.py M4` | checker lulus (solusi: Trainer guide) | LAB.md |
| Jalur exporter (task singkat, model pull) | 13, 15 | M4.5 (Jalur Lengkap) | `.venv/bin/python 13_Infrastructure/native/create_readonly_logins.py`; `bash 13_Infrastructure/native/observability.sh start` / `status`; `127.0.0.1:9108/metrics` | 31 metric family, label terbatas | observability_verification.json |
| Scrape Prometheus, PromQL, rules | 14, 16–19 | M4.5 (Jalur Lengkap) | `python 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py` | 2/2 target UP, 14/14 rule OK, nilai PromQL | observability_verification.json; screenshot prometheus_targets/query |
| Panel dan dashboard Grafana | 20–22 | M4.5 (Jalur Lengkap) | Grafana `127.0.0.1:3000` (viewer anonim) — dashboard 1 dan 4 | panel berisi data; tafsir normal/abnormal | screenshot grafana_01, grafana_04 |
| Memuat rule ke Prometheus | 24–25 | M4.5 (Jalur Lengkap) | salin rule ke `13_Infrastructure/prometheus/praktikum_rules.yml`; `curl -X POST http://127.0.0.1:9090/-/reload` | rule terlihat di /alerts (inactive/pending) | LAB.md |
| Deteksi kegagalan, publish atomik, keamanan watermark | 28–30 | Latihan M4.6 (inti) | `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject fatal:warehouse_publish` | run FAILED; fact_claim sebelum = sesudah; watermark tidak maju | LAB.md; scenario_D.json (17.820 → 17.820) |
| Siklus alert | 14, 25 | M4.6 (Jalur Lengkap) | Prometheus /alerts | PipelineRunFailed firing dalam ±30 detik setelah kegagalan | LAB.md; alert_firing_history.json |
| Pemulihan aman / rerun idempotent | 29–31 | Latihan M4.6 (inti) | `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py` | SUCCESS, fact_claim bertambah tepat sekali; alert hilang | LAB.md; scenario_D.json (17.862) |
| Deteksi berbantuan AI | 32 | Demo 6 | dashboard 3 Anomaly Detection | flag dan antrean pending review | screenshot grafana_03 |
| Monitoring Dashboard Concept | 36 | Latihan M4.4 (mulai di kelas, selesai setelahnya) | `latihan/m4_dashboard_konsep.md` | konsep 5 panel, alert vs dashboard, pencegahan | `M4_Monitoring_Dashboard_Concept.md` (contoh) |

## 2. Konsep tanpa hands-on (demo atau penjelasan saja)

| Konsep | Slide | Alasan | Yang ditunjukkan |
|---|---|---|---|
| SLI/SLO/SLA, MTTD/MTTR | 5 | tidak dihitung di proyek | contoh ilustratif; ide turunan dari `monitoring.incidents` |
| Duration SLA vs timeout, freshness vs duration | 7–8 | konsep | timeline ilustratif dengan nilai config nyata (300 s, 600 s, 26 h) |
| Log dan observability | 9–10 | waktu | satu baris log JSON nyata; `13_Infrastructure/runtime/logs/*.jsonl` |
| Retry dengan backoff, NO_RETRY | 27–28 | sudah ada bukti | log: RETRY → attempt 2 setelah 1,11 s; daftar NO_RETRY di `pipeline.py` |
| Jalur kegagalan Airflow | 31 | lab Airflow ada di M5 | penjelasan DAG (`mark_run_failed`, trigger_rule one_failed) |
| Insiden + diagnosis LLM | 30–32 | detail di M5 | insiden skenario D dan hipotesisnya |
| Alertmanager, kanal notifikasi, tracing, Pushgateway, histogram | 9, 16, 25 | tidak diimplementasikan | konsep saja — sampaikan terus terang |

## 3. Pembagian waktu praktik (26 menit, slide 35)

| Menit | Blok | Jalur |
|---|---|---|
| 0–7 | Demo 1 + Latihan M4.2 | inti |
| 7–12 | Latihan M4.3 | inti |
| 12–16 | Latihan M4.5 (memuat rule) | lengkap |
| 16–23 | Demo 5 / Latihan M4.6 gagal dan pulih | inti (+ tampilan alert di jalur lengkap) |
| 23–26 | Latihan M4.4 dimulai + Demo 6 | inti |

## 4. Cek capaian belajar

| Capaian | Diverifikasi di |
|---|---|
| Menjelaskan reliability, SLI/SLO/SLA | slide 4–6; knowledge check slide 34 |
| Membedakan duration SLA vs timeout, freshness vs duration | slide 7–8; knowledge check Q1 |
| Membedakan data mentah / metrik / log / insiden | slide 9–11 |
| Menjelaskan bagaimana metrik sampai ke Prometheus | slide 13–15; Demo 2; knowledge check Q2–Q3 |
| Membedakan Prometheus dan Grafana | slide 20 |
| Menulis alert rule | Latihan M4.3 |
| Menjelaskan retry vs rerun, idempotency, keamanan watermark | slide 27–30; Latihan M4.6; knowledge check Q4–Q6 |
| Merancang Monitoring Dashboard Concept | slide 36; Latihan M4.4 |
