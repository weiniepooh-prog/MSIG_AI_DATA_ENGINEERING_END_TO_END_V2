# Lab M4 — Pipeline Reliability

**Topik:** monitoring, alerting, dan pencegahan insiden
**Output yang diharapkan:** *Monitoring dashboard concept* (`latihan/m4_dashboard_konsep.md`) + 3 query monitoring + 1 alert rule
**Waktu:** 60–75 menit · **Jalur:** Langkah 1–2 dan 5 = Inti (semua OS) · Langkah 3–4 dan 6 = **[Jalur Lengkap]**

## Tujuan

1. Menjawab pertanyaan on-call dengan **SQL di tabel monitoring**: apakah sukses, apakah segar, apa yang rusak.
2. Memahami mengapa pipeline butuh **exporter** (task berumur pendek, sedangkan Prometheus *pull*).
3. Menulis **alert rule** yang mencegah laporan basi sampai ke user bisnis.
4. Membuktikan bahwa publish gagal **tidak** memajukan watermark dan **tidak** menulis setengah data, lalu rerun aman.

Prasyarat: Lab M1 dan M3 selesai.

---

## Langkah 1 — Monitoring dengan SQL (Latihan M4.2, copas)

Tabel `monitoring.*` adalah "kotak hitam" pipeline: `pipeline_runs`, `task_runs`, `dq_results`, `watermarks`,
`reconciliation`, `alerts`, `incidents`. Tulis 3 query di `latihan/`. Pemeriksa menjalankannya sebagai
`msig_monitoring_viewer` (read-only).

<details><summary>▶ Kode untuk ditempel: <code>m4_q1_success_rate.sql</code></summary>

```sql
-- FILTER menghitung subset tanpa subquery; NULLIF mencegah pembagian dengan nol.
SELECT run_type,
       count(*)                                     AS total_run,
       count(*) FILTER (WHERE status = 'SUCCESS')   AS run_sukses,
       round(100.0 * count(*) FILTER (WHERE status = 'SUCCESS') / NULLIF(count(*), 0), 1) AS success_rate_pct
FROM monitoring.pipeline_runs
GROUP BY run_type
ORDER BY run_type;
```
</details>

<details><summary>▶ Kode untuk ditempel: <code>m4_q2_top_dq_rules.sql</code></summary>

```sql
SELECT rule_id, table_name, sum(failed_rows) AS total_failed_rows
FROM monitoring.dq_results
WHERE severity IN ('ERROR', 'CRITICAL')
GROUP BY rule_id, table_name
ORDER BY total_failed_rows DESC, rule_id
LIMIT 5;
```
</details>

<details><summary>▶ Kode untuk ditempel: <code>m4_q3_freshness.sql</code></summary>

```sql
-- extract(epoch FROM interval) = detik; /3600 = jam. Exporter menghitung hal yang sama untuk Prometheus.
SELECT table_name,
       last_updated_at,
       round((extract(epoch FROM now() - committed_at) / 3600)::numeric, 1) AS umur_jam
FROM monitoring.watermarks
ORDER BY table_name;
```
</details>

Lihat hasilnya:
```bash
python 17_Praktikum/jalankan_sql.py 17_Praktikum/M4_Pipeline_Reliability/latihan/m4_q2_top_dq_rules.sql --tampil
```
```
rule_id | table_name | total_failed_rows
ASM_CLAIM_EXISTS | claim_assessments | 357
SET_CLAIM_EXISTS | claim_settlements | 304
SCH_POLICY_EXISTS | premium_schedules | 299
PAY_SCHEDULE_EXISTS | premium_payments | 267
PAY_POLICY_EXISTS | premium_payments | 222
```
Rule teratas semuanya **referential integrity** (anak tanpa induk). Ini temuan yang bisa dibawa ke tim sistem sumber.

## Langkah 2 — Alert rule Prometheus (Latihan M4.3, copas)

Kebutuhan: pipeline berjalan harian. Jika watermark tabel mana pun **tidak maju > 26 jam**, tim harus tahu
**sebelum** user bisnis membuka laporan basi. File: `latihan/m4_alert_rule.yml`.

<details><summary>▶ Kode untuk ditempel (ganti bagian <code>expr</code>, <code>severity</code>, <code>summary</code>)</summary>

```yaml
groups:
  - name: msig_praktikum
    rules:
      - alert: StaleWarehouseData
        expr: msig_watermark_age_seconds > 26 * 3600
        for: 10m
        labels:
          severity: warning
        annotations:
          summary: "Watermark {{ $labels.table }} tidak maju > 26 jam — cek DAG harian & source availability"
```
</details>

`for: 10m` berarti kondisi harus bertahan 10 menit sebelum alert *firing*, supaya alert tidak berkedip (*flapping*).

```bash
python 17_Praktikum/cek.py M4
```
Bagian Jalur Inti yang diharapkan:
```
✅ Latihan M4.2 m4_q1_success_rate.sql — 2 baris
✅ Latihan M4.2 m4_q2_top_dq_rules.sql — 5 baris
✅ Latihan M4.2 m4_q3_freshness.sql — 11 baris
✅ Latihan M4.3: YAML valid & field lengkap — StaleWarehouseData
✅ Latihan M4.3: metrik di expr benar-benar ada di exporter — msig_watermark_age_seconds
✅ Latihan M4.3: ambang = 26 jam — 93600 detik
⏭️  Prometheus — dilewati: tidak berjalan (Jalur Lengkap)
```

## Langkah 3 — [Jalur Lengkap] Nyalakan exporter, Prometheus, Grafana

```bash
bash 13_Infrastructure/native/observability.sh start
bash 13_Infrastructure/native/observability.sh status
```
```
exporter: HTTP 200 (http://127.0.0.1:9108/metrics)
prometheus: HTTP 200 (http://127.0.0.1:9090/-/healthy)
grafana: HTTP 200 (http://127.0.0.1:3000/api/health)
```
Peserta Windows tanpa WSL tetap bisa menjalankan **exporter** saja:
`python -m msig_de.exporter`, lalu buka http://127.0.0.1:9108/metrics di browser (31 metric family `msig_*`).

Verifikasi otomatis:
```bash
python 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py
```
```
"exporter_families": 31, "targets_up": 2, "rules_ok": 14,
"datasources": [["MonitoringDB", "OK"], ["Prometheus", "OK"]],
"dashboards": [["1. Pipeline Overview", "8/8 prom panels with data"], ["2. Data Quality", "8/8 ..."], ...]
```
Panel dashboard 5 (*AI & Incident*) baru terisi penuh setelah Lab M5, karena insiden dan LLM belum ada.

Buka Grafana http://127.0.0.1:3000 (tanpa login, mode viewer) → Dashboards → folder **MSIG AI Data Engineering (synthetic)**.

## Langkah 4 — [Jalur Lengkap] Muat alert rule Anda ke Prometheus

Salin **seluruh isi** `latihan/m4_alert_rule.yml` ke `13_Infrastructure/prometheus/praktikum_rules.yml`
(menggantikan `groups: []`), lalu reload:
```bash
curl -X POST http://127.0.0.1:9090/-/reload
python 17_Praktikum/cek.py M4
```
```
✅ Prometheus: semua target UP — 2/2 UP
✅ Prometheus: expr alert Anda valid (PromQL) — 0 seri cocok saat ini
✅ Prometheus: rule StaleWarehouseData dimuat
✅ Grafana aktif — http://127.0.0.1:3000
```
"0 seri cocok" artinya expr valid, tetapi watermark Anda masih segar, jadi alert tidak aktif. Itulah yang diharapkan.

## Langkah 5 — Picu kegagalan teknis lalu rerun aman (semua jalur)

Simulasikan 1 hari bisnis dan **gagalkan** task publish secara sengaja:
```bash
python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject fatal:warehouse_publish
```
Yang diharapkan (cuplikan):
```
"run": {"run_id": "inc_..._96ad75", "status": "FAILED", ...},
"before": {"fact_claim_rows": 16743, ...},
"after":  {"fact_claim_rows": 16743, ...}
```
- Run **FAILED**, tetapi warehouse **tidak berubah sama sekali**: publish berjalan dalam satu transaksi atomik.
- Watermark **tidak maju**. Insiden, diagnosis LLM (mode `OFFLINE_MOCK`), dan permintaan *human review* dibuat otomatis.
- **[Jalur Lengkap]** dalam ±30–40 detik Prometheus → *Alerts* menampilkan `PipelineRunFailed` **firing** (critical).

Rerun tanpa perbaikan apa pun (error tadi bersifat sementara):
```bash
python 04_Data_Engineering_Fundamentals/step05_incremental_load.py
```
```
"run": {"status": "SUCCESS", ...},
"before": {"fact_claim_rows": 16743, ...},
"after":  {"fact_claim_rows": 16774, ...}
```
Perubahan yang tertahan terpublish **tepat sekali** (tanpa duplikat), dan alert reda dengan sendirinya.

## Latihan M4.4 — Monitoring dashboard concept (output modul)

Isi `latihan/m4_dashboard_konsep.md` untuk tim on-call: panel apa, metrik/SQL apa, ambang apa, siapa yang bertindak.
Hapus semua `TODO`, lalu `python 17_Praktikum/cek.py M4` → semua ✅.

## Diskusi

1. Alert mana yang harus membangunkan orang jam 2 pagi? Mana yang cukup dilihat esok hari?
2. Kenapa label metrik **tidak boleh** berisi claim_id atau nama nasabah? (petunjuk: kardinalitas + privasi)
3. Sebutkan 3 kontrol di pipeline ini yang **mencegah** insiden, bukan hanya mendeteksinya.

## Troubleshooting

| Gejala | Solusi |
|---|---|
| Grafana gagal start: `could not find config defaults` (Linux) | Grafana terpasang di lokasi non-standar: tambahkan `GRAFANA_HOME=<folder share/grafana>` di `.env` (default `/usr/share/grafana`) |
| Port 9090/3000 sudah dipakai | service bawaan apt masih jalan: `sudo systemctl stop prometheus grafana-server` |
| Reload Prometheus gagal | YAML di `praktikum_rules.yml` tidak valid. Cek dengan `promtool check rules <file>` |
| Hentikan semua | `bash 13_Infrastructure/native/observability.sh stop` |
