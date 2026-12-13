# 15 — Execution Evidence: Bukti Eksekusi Nyata (Modul M1–M8)

> Indeks evidence **asli** dari eksekusi pada 2026-12-02 s/d 2026-12-03 (macOS arm64, PostgreSQL 16.14, data sintetis).
> Log tersanitasi (tanpa secret/PII). Ringkasan: [../16_Technical_Documentation/technical_validation_report.md](../16_Technical_Documentation/technical_validation_report.md).

## Tujuan

- Menunjukkan bahwa setiap klaim di dokumentasi didukung output eksekusi nyata (JSON, log, screenshot) — bukan angka karangan.
- Menjadi pembanding: peserta menjalankan step yang sama lalu mencocokkan hasilnya dengan evidence di sini.

## Prasyarat

- Tidak ada untuk **membaca** evidence.
- Untuk **menghasilkan ulang** evidence: bootstrap selesai (`make bootstrap`), lalu jalankan step terkait
  (lihat [../16_Technical_Documentation/step_by_step_execution.md](../16_Technical_Documentation/step_by_step_execution.md)).

> **Catatan: evidence di-regenerate oleh run.** Banyak script menulis file baru bertimestamp ke folder ini
> (mis. `04_fundamentals/full_load_full_<ts>.json`, `incremental_inc_<ts>.json`, `10_governance/retention_backup_<ts>.json`)
> atau menimpa file yang ada (mis. `11_scenarios/scenario_*.json`, `scenario_summary.md`, `03_database/load_report_*.json`).
> Karena itu bisa ada file lebih baru (mis. bertanggal **2026-12-11**) di samping evidence 2026-12-02. Setiap peserta akan
> menghasilkan evidence **miliknya sendiri**; angka bisa sedikit berbeda (timestamp, run id), pola hasilnya harus sama.

## Isi folder

| Folder / file | Isi |
|---|---|
| `03_database/schema_setup_report.json` | objek per schema & role setelah step02 |
| `03_database/load_report_*.json` | load V1 medium (130,760), V2 medium (127,602), V1 large ke bench (1,308,338), V3 → SCHEMA_DRIFT |
| `04_fundamentals/full_load_*.json`, `step04_full_load_stdout.json`, `step04_full_load.log` | full load + reconciliation |
| `04_fundamentals/incremental_*.json` | incremental + idempotency rerun, watermark sebelum/sesudah |
| `04_streaming/` | demo LOCAL_LOG (relay, crash/restart, replay, dedup, DLQ, latency), sample Debezium, pytest log |
| `05_sql/` | metadata extraction report, profil, SQL pairs, benchmark (`benchmark_results.md/json`, `plans/` EXPLAIN ANALYZE), dialect PostgreSQL, pytest log |
| `06_dq_anomaly/step11_train_anomaly.json` | evaluasi detector V1 (model aktif) |
| `07_reliability/observability_verification.json` | exporter families, target Prometheus, PromQL, rules, alerts, datasource & panel Grafana |
| `07_reliability/alert_firing_history.json` | alert yang benar-benar firing |
| `08_ai/step13_train_claim_risk.json` | evaluasi risk model V1 (model aktif) |
| `09_airflow/dag_discovery.json`, `airflow_validation_matrix.json` | discovery 5 DAG + 10 run matrix |
| `09_airflow/<dag_id>/<run_id>/` | `run_summary.json` + log per task/try (tersanitasi) |
| `09_airflow_validation_stdout.log` / `_stderr.log` | output validate_airflow.py |
| `10_governance/retention_backup_<ts>.json` | hasil step19b: retensi (dry-run/apply) + backup `pg_dump` terverifikasi |
| `11_scenarios/scenario_{A..G,V3}.json`, `scenario_summary.md`, `11_scenarios_run*.log` | skenario end-to-end (summary hanya invocation terakhir) |
| `12_application/` | pytest AppTest, smoke log, `screenshots/` Streamlit (5) |
| `14_testing/` | `pytest_full_suite.log` (2026-12-02, 95 passed — sebelum test praktikum), `pytest_full_after_praktikum.log` (2026-12-03, **107 passed**), `pytest_per_file.txt` (snapshot 2026-12-02), `pytest_summary.txt` (hitungan per file 107 test + run unit 57 passed, 2026-12-12) |
| `screenshots/` | Airflow (DAG list, graph, grid), Grafana (5 dashboard), Prometheus (alerts, query, targets) |

Evidence lain di luar folder ini: `06_Data_Quality_Anomaly_Detection/outputs/` (HTML profiling, DQ checklist, plot anomali), `10_AI_Governance_Security/outputs/` (36/36), tabel DB `monitoring.*` dan `governance.*`.

## Cara menjalankan

Evidence dihasilkan oleh script di folder lain; perintah (dari **root project**) yang mengisi folder ini antara lain:

```bash
.venv/bin/python 04_Data_Engineering_Fundamentals/step04_full_load.py                     # → 04_fundamentals/full_load_*.json
.venv/bin/python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --rerun   # → 04_fundamentals/incremental_*.json
.venv/bin/python 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py              # → 07_reliability/
.venv/bin/python 10_AI_Governance_Security/step19b_retention_and_backup.py               # → 10_governance/
.venv/bin/python 11_End_To_End_Workshop/step20_run_end_to_end.py --scenarios A B C D E F G V3   # → 11_scenarios/
.venv/bin/python 13_Infrastructure/capture_tool_screenshots.py                           # → screenshots/ (service harus hidup)
.venv/bin/python -m pytest 14_Testing/tests -q -p no:warnings                            # bandingkan dengan 14_testing/
```

Untuk sekadar memeriksa evidence (read-only):

```bash
cat 15_Execution_Evidence/11_scenarios/scenario_summary.md
cat 15_Execution_Evidence/14_testing/pytest_summary.txt
ls -t 15_Execution_Evidence/04_fundamentals/          # file terbaru di atas
```

## Output yang diharapkan

- Test (snapshot 2026-12-03): **107 test** (57 unit/statis + 50 integration); full suite `107 passed`. Suite saat ini (2026-12-13) berisi 185 test: non-integration `95 passed, 90 deselected`; integration (menulis DB) belum dijalankan ulang — lihat `16_Technical_Documentation/technical_validation_report.md`.
- Skenario: A 4/4, B 9/9, C 8/8, D 10/10, E 2/2, F 3/3, G 2/2, V3 1/1.
- Governance: 36/36; Airflow: 5 DAG, 0 import error.
- Full load V1: `SUCCESS`, reconciliation PASS 4/4 tabel.

## Istilah penting

| Istilah | Arti singkat |
|---|---|
| Evidence | Artefak output nyata yang membuktikan sebuah klaim |
| Run id | ID unik per eksekusi pipeline (muncul di nama file evidence) |
| Tersanitasi | Secret/PII dihapus dari log sebelum disimpan |
| Reconciliation | Pencocokan jumlah baris source vs published (+ quarantined/dedup) |
| Reproducibility | Run ulang dengan seed sama → pola hasil sama |

## Selanjutnya →

[16_Technical_Documentation](../16_Technical_Documentation/README.md) — dokumentasi teknis lengkap (runbook, katalog script, mapping kurikulum).
