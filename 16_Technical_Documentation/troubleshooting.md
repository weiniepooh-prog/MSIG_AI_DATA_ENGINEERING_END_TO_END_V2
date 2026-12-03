# Troubleshooting

## A. Masalah nyata yang ditemui saat build (dan perbaikannya)

| Gejala | Penyebab | Perbaikan (file) |
|---|---|---|
| `TypeError: immutabledict is not a sequence` saat menjalankan file SQL | psycopg2 menganggap `%` di `LIKE '%@%'` sebagai placeholder | eksekusi via raw DBAPI cursor tanpa parameter (`msig_de/db.py::run_sql_file`) |
| `ResolutionImpossible` pip | great_expectations 1.x butuh `pandas<2.2` | range pandas `>=2.1,<2.3` → terpasang 2.1.4 |
| `No module named 'pkg_resources'` (ydata) | setuptools ≥81 menghapus `pkg_resources` | `setuptools<81` di `requirements.txt` |
| ydata full mode `'float' object has no attribute 'ndim'` | inkompatibilitas chi-square scipy/ydata; `NUMERIC` datang sebagai `Decimal` | konversi Decimal→float + `chi_squared_threshold: 0.0` (`step08_profile_data.py`) |
| Airflow webserver worker `SIGSEGV` | `setproctitle` C-extension crash setelah fork (macOS 26) | shim no-op + env fork-safety (`09_Airflow_Orchestration/macos_workaround/`, `airflow.sh`) |
| Task Airflow `queued` selamanya; `'QueuedLocalWorker' object has no attribute 'wrapper'` | macOS default `spawn` | `.pth` hook memaksa `fork` (`msig_macos_fork.py`) |
| `Address already in use :8793` | log-server Airflow yatim | `airflow.sh stop` membersihkan port 8080 & 8793 |
| Grafana gagal start: `dashboards.yml ... did not find expected ','` | interpolasi `${VAR}` di flow mapping YAML `{...}` | pakai block style YAML |
| Diagnosis LLM selalu `OFFLINE_MOCK_FALLBACK` | reasoning model memakai `max_tokens=2000` → JSON terpotong | `max_tokens=8000`, `reasoning.effort=low`, cek `finish_reason` (`msig_de/llm.py`) |
| `permission denied for table reconciliation` | grant publisher kurang `DELETE` (rewrite per run) — **ditangkap jalur incident** | tambah DELETE monitoring untuk `msig_publisher` (`07_roles_and_grants.sql`) |
| Semua payment/person dianggap duplicate pada rerun | rule membandingkan dengan referensi warehouse tanpa memeriksa id yang sama | duplicate = key sama **dengan id berbeda** (`msig_de/quality.py`) |
| False positive anomali Juli–Agustus 2026 | arrival tail pasca-histori (hanya late arrival) | snapshot as-of history_end + simulation clock (`msig_de/synthetic.py`, `msig_de/simulator.py`) |
| `[PostHog] analytics` di log | telemetry Great Expectations | `GX_ANALYTICS_ENABLED=False` (`msig_de/__init__.py`) |
| `~/airflow` muncul di home | perintah Airflow tanpa `AIRFLOW_HOME` | selalu lewat `airflow.sh` |

## B. Error umum

| Gejala | Cek / solusi |
|---|---|
| `connection refused` / `could not connect to server` | `pg_isready`; `brew services start postgresql@16` |
| `role "msig_..." does not exist` / permission denied pada semua query | jalankan `03_Database_Setup/step02_create_database_schema.py` (grants harus diterapkan ulang setelah tabel baru: `psql -d msig_ai_de -f 03_Database_Setup/sql/07_roles_and_grants.sql`) |
| `Required environment variable ... is not set` | buat `.env` dari `.env.example` |
| `PSEUDONYM_SALT is not set` | generate salt (lihat `environment_setup.md`) |
| `DB_TARGET=SUPABASE but SUPABASE_DB_URL is empty` | isi Session pooler URI; key REST bukan kredensial Postgres |
| `SCHEMA_DRIFT` exit 2 saat load V3 | perilaku yang diharapkan (V3 = eksplorasi drift) |
| `Refusing to commit watermark` | publish/reconciliation run tsb. belum SUCCESS — perbaiki penyebab, jalankan run baru (watermark lama tetap) |
| Port 8080/9090/3000/9108/8501 terpakai | `lsof -iTCP:<port> -sTCP:LISTEN`; hentikan proses lama atau `observability.sh stop` / `airflow.sh stop` |
| Gate FAIL berulang | cacat data di source belum diperbaiki; lihat `staging.quarantine`, perbaiki upstream lalu rerun |
| Dua pipeline run bersamaan memberi hasil aneh | jangan jalankan Python runner dan DAG Airflow bersamaan pada DB yang sama (state watermark bersama); DAG memakai `max_active_runs=1` |
