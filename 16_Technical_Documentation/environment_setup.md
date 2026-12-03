# Environment Setup

> Diuji pada macOS 26.5.1 (arm64), Python 3.11.15 (Homebrew), PostgreSQL 16.14. Docker **tidak** terpasang → semua layanan dijalankan **native**.

## 1. Prasyarat

| Komponen | macOS | Linux (Ubuntu) | Windows |
|---|---|---|---|
| Python 3.11 | `brew install python@3.11` | `sudo apt install python3.11 python3.11-venv` | Gunakan **WSL2 Ubuntu**, lalu ikuti kolom Linux |
| PostgreSQL 16 | `brew install postgresql@16 && brew services start postgresql@16` | `sudo apt install postgresql-16` | WSL2 |
| Prometheus, Grafana (opsional, M4) | `brew install prometheus grafana` | paket resmi / tarball | WSL2 |
| Google Chrome (opsional, screenshot) | sudah ada | `google-chrome` | — |

User PostgreSQL yang menjalankan setup memerlukan hak `CREATEDB` + `CREATEROLE` (role aplikasi `msig_*` bersifat cluster-wide). Di Supabase cukup user `postgres` project training.

## 2. Virtualenv

```bash
cd MSIG_AI_DATA_ENGINEERING_END_TO_END_V2
python3.11 -m venv .venv
.venv/bin/pip install -r requirements.txt        # versi terkunci: requirements.lock.txt
.venv/bin/pip install -e .                       # package msig_de (importable)

# Airflow di venv TERPISAH (dependency Airflow dipin oleh constraints resmi)
python3.11 -m venv .venv-airflow
.venv-airflow/bin/pip install "apache-airflow[postgres]==2.10.5" \
  --constraint https://raw.githubusercontent.com/apache/airflow/constraints-2.10.5/constraints-3.11.txt
```

Task Airflow menjalankan kode pipeline melalui `BashOperator` dengan `.venv/bin/python` → Airflow dan pipeline tidak saling bentrok versi (pandas/sklearn/GX).

## 3. Konfigurasi `.env`

```bash
cp .env.example .env      # .env di-gitignore, chmod 600
```

Isi minimal mode lokal: `DB_TARGET=LOCAL`, `PSEUDONYM_SALT` (`python -c "import secrets;print(secrets.token_hex(32))"`), `LLM_MODE=OFFLINE_MOCK`. Untuk REAL_API isi `OPENROUTER_API_KEY` (atau `ANTHROPIC_API_KEY` + `LLM_PROVIDER=anthropic`). Untuk observability/Airflow: `GRAFANA_PG_PASSWORD`, `GRAFANA_ADMIN_PASSWORD`, `AIRFLOW_ADMIN_PASSWORD` (generate lokal). Detail: [configuration_reference.md](configuration_reference.md).

## 4. Mode

| Mode | Yang dibutuhkan | Yang bisa didemokan |
|---|---|---|
| **Lightweight core** | PostgreSQL + `.venv` | M1, M2, M3, M5 (Detect/Enrich, Diagnose OFFLINE_MOCK), M6, M7 skenario A–G via `step20`, Streamlit |
| **Full native** | + Prometheus, Grafana, `.venv-airflow` | + M4 dashboards/alerts, M5 Airflow DAGs |
| **Docker** (tidak dijalankan di mesin ini) | Docker Compose | `13_Infrastructure/docker/README.md` (profiles core/airflow/observability/app/streaming/cdc) |

## 5. Workaround Airflow di macOS (wajib di macOS, tidak perlu di Linux/Docker/Composer)

Semua diterapkan otomatis oleh `bash 09_Airflow_Orchestration/airflow.sh init|start`:

| Gejala | Penyebab (terbukti via faulthandler) | Perbaikan |
|---|---|---|
| Worker gunicorn webserver/log-server `SIGSEGV` terus-menerus | C-extension `setproctitle` (1.3.4 constraint maupun 1.3.8) crash di proses hasil fork pada macOS 26 | `09_Airflow_Orchestration/macos_workaround/setproctitle_shim.py` dipasang sebagai `setproctitle.py` no-op di `.venv-airflow` (judul proses hanya kosmetik) |
| Task `queued` selamanya; log scheduler `'QueuedLocalWorker' object has no attribute 'wrapper'` | macOS default multiprocessing `spawn`; LocalExecutor Airflow 2.10 butuh `fork` | `macos_workaround/msig_macos_fork.py` + file `.pth` → `multiprocessing.set_start_method("fork")` saat interpreter start (sitecustomize Homebrew menimpa `sitecustomize.py`) |
| Crash ObjC / proxy lookup setelah fork | Objective-C runtime fork safety | env `OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES`, `NO_PROXY=*`, `PGGSSENCMODE=disable` |

## 6. Verifikasi cepat

```bash
pg_isready
.venv/bin/python -c "import msig_de, sqlalchemy, great_expectations, sklearn; print('ok')"
bash 13_Infrastructure/native/observability.sh status
bash 09_Airflow_Orchestration/airflow.sh status
```
