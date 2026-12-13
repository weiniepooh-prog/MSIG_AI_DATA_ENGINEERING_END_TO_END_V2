# Environment Setup

Dokumen ini menjelaskan cara menyiapkan environment teknis proyek MSIG AI for Data Engineering dari laptop/server
kosong sampai semua komponen (PostgreSQL, Python `.venv`, Airflow `.venv-airflow`, Prometheus, Grafana, Streamlit)
siap dipakai. Fokusnya **Lifecycle B — Initial Environment Setup** (bagian instalasi) dan **Lifecycle E — Persistent
Services** (cara start/stop/cek service). Urutan eksekusi data (generate → db → load → full load → training) ada di
[step_by_step_execution.md](step_by_step_execution.md); dokumen ini berhenti saat environment siap.

**Audience:** Data Engineer baru, trainer yang menyiapkan laptop/kelas, tim operasional/handover.

**Prerequisites:** akses terminal (macOS/Linux/WSL2, atau PowerShell untuk Windows native jalur inti), hak install
paket, koneksi internet saat instalasi (±1,5 GB library Python), user PostgreSQL yang boleh `CREATE DATABASE` dan
`CREATE ROLE`.

**Last verified:** 2026-12-13

> **Status verifikasi ringkas.** Mesin build: macOS 26.5 (Darwin 25.5.0, arm64), Python 3.11.15 (Homebrew),
> PostgreSQL 16.14 (Homebrew), Prometheus 3.16.0, Grafana 13.3.2, Apache Airflow 2.10.5 di `.venv-airflow`.
> Native mode = **EXECUTION VERIFIED** (health check 2026-12-13: exporter :9108, Prometheus :9090, Grafana :3000,
> Airflow :8080, Streamlit :8501 semuanya HTTP 200). Linux/WSL2 = **STATIC VERIFIED** (perintah diambil dari
> [PERSIAPAN.md](../17_Praktikum/00_Persiapan/PERSIAPAN.md) dan skrip `.sh` yang mendukung Linux, tidak dijalankan di
> mesin build). Windows native = **STATIC VERIFIED** (jalur inti saja). Docker mode = **BLOCKED** (Docker daemon tidak berjalan di mesin build
> (CLI 29.8.0 terpasang per 2026-12-13, tetapi `docker info` gagal); file Compose hanya divalidasi statis oleh `14_Testing/tests/test_docker_compose_static.py`).

---

## Daftar Isi

1. [Istilah dasar](#1-istilah-dasar)
2. [Posisi dalam lifecycle](#2-posisi-dalam-lifecycle)
3. [System requirements](#3-system-requirements)
4. [Deployment mode dan dukungan OS](#4-deployment-mode-dan-dukungan-os)
5. [Proses E1 — Install paket sistem per OS](#5-proses-e1--install-paket-sistem-per-os)
6. [Proses E2 — Python virtual environment .venv](#6-proses-e2--python-virtual-environment-venv)
7. [Proses E3 — Environment variables .env](#7-proses-e3--environment-variables-env)
8. [Proses E4 — PostgreSQL dan database proyek](#8-proses-e4--postgresql-dan-database-proyek)
9. [Proses E5 — Airflow environment .venv-airflow](#9-proses-e5--airflow-environment-venv-airflow)
10. [Proses E6 — Prometheus, Grafana dan metrics exporter](#10-proses-e6--prometheus-grafana-dan-metrics-exporter)
11. [Proses E7 — Streamlit](#11-proses-e7--streamlit)
12. [Proses E8 — Docker mode (BLOCKED di mesin build)](#12-proses-e8--docker-mode-blocked-di-mesin-build)
13. [Service startup dan shutdown](#13-service-startup-dan-shutdown)
14. [Connectivity verification](#14-connectivity-verification)
15. [Common installation errors](#15-common-installation-errors)
16. [Checklist environment siap](#16-checklist-environment-siap)

---

## 1. Istilah dasar

| Istilah | Definisi singkat |
|---|---|
| **Virtual environment (venv)** | Folder berisi interpreter Python + library khusus proyek, terpisah dari Python sistem. Proyek ini memakai dua: `.venv` (pipeline, Streamlit, test) dan `.venv-airflow` (Apache Airflow saja). |
| **`.env`** | File teks lokal berisi pasangan `NAMA=nilai` untuk rahasia (password, API key, salt). Di-gitignore, tidak pernah di-commit, tidak pernah dibagikan. Template-nya `.env.example`. |
| **Native mode** | Semua service dijalankan langsung sebagai proses di OS (Homebrew/apt binaries), tanpa container. Ini jalur yang benar-benar dieksekusi di mesin build. |
| **Docker Compose profile** | Kelompok service di `docker-compose.yml` yang bisa dinyalakan bersama (`--profile core`, `--profile airflow`, ...). |
| **Metadata DB Airflow** | Database PostgreSQL terpisah (`airflow_meta`) tempat Airflow menyimpan status DAG run/task; bukan database bisnis `msig_ai_de`. |
| **Metrics exporter** | Proses Python persisten (`msig_de/exporter.py`) yang membuka endpoint HTTP `/metrics` di port 9108 untuk di-*scrape* (ditarik) Prometheus. |
| **Persistent service** | Proses yang berjalan terus (database, Airflow scheduler/webserver, exporter, Prometheus, Grafana, Streamlit), berbeda dengan **batch job** (skrip yang jalan lalu selesai, mis. `step04_full_load.py`) dan **scheduled task** (batch job yang dipicu jadwal Airflow). |
| **Editable install (`pip install -e .`)** | Memasang package `msig_de/` dari folder proyek sehingga `import msig_de` berfungsi dari folder mana pun dan perubahan kode langsung terpakai. |

## 2. Posisi dalam lifecycle

Lifecycle A–F didefinisikan di [EXECUTION_LIFECYCLES.md](EXECUTION_LIFECYCLES.md). Dokumen ini mencakup:

```mermaid
flowchart LR
  E1[E1 Paket sistem · Python 3.11, PostgreSQL 16] --> E2[E2 .venv · requirements.txt + msig_de]
  E2 --> E3[E3 .env · dari .env.example]
  E3 --> E4[E4 PostgreSQL siap · pg_isready]
  E4 --> RB[Runbook B: make data, db, load · step_by_step_execution.md]
  E3 --> E5[E5 .venv-airflow · opsional]
  E3 --> E6[E6 Prometheus + Grafana · opsional]
  E2 --> E7[E7 Streamlit]
  RB --> SVC[Lifecycle E · start persistent services]
  E5 --> SVC
  E6 --> SVC
  E7 --> SVC
```

| Komponen | Lifecycle | Jenis | Wajib? | Frekuensi |
|---|---|---|---|---|
| Python 3.11 + `.venv` | B | instalasi | Wajib | sekali per mesin |
| `.env` | B | konfigurasi | Wajib | sekali; diubah bila rahasia berganti |
| PostgreSQL 16 | B (install), E (service) | persistent service | Wajib | berjalan terus |
| `.venv-airflow` + Airflow scheduler/webserver | B (install), E (service) | persistent service | Opsional (M5 orchestration) | berjalan terus saat kelas/demo |
| Exporter + Prometheus + Grafana | B (install), E (service) | persistent service | Opsional (M4 monitoring) | berjalan terus saat kelas/demo |
| Streamlit | E | persistent service | Opsional (UI belajar) | berjalan terus saat dipakai |

## 3. System requirements

| Komponen | Versi yang diverifikasi | Minimum yang didukung | Sumber |
|---|---|---|---|
| OS | macOS 26.5 arm64 (EXECUTION VERIFIED) | macOS, Ubuntu 22.04/24.04, Windows 10/11 + WSL2 | [PERSIAPAN.md](../17_Praktikum/00_Persiapan/PERSIAPAN.md) |
| Python | 3.11.15 | **3.11.x** (target `make setup`: `python3.11`; `pyproject.toml` menulis `requires-python = ">=3.10"`, tetapi versi selain 3.11 belum diuji dan `cek_lingkungan.py` mewajibkan 3.11) | `Makefile`, `pyproject.toml`, `17_Praktikum/00_Persiapan/cek_lingkungan.py` |
| PostgreSQL | 16.14 | 14+ (dicek `cek_lingkungan.py`) | `cek_lingkungan.py` |
| Apache Airflow | 2.10.5 (`apache-airflow[postgres]`) | persis 2.10.5 + constraints resmi Python 3.11 | `requirements-airflow.txt`, `09_Airflow_Orchestration/airflow.sh install` |
| Prometheus | 3.16.0 (Homebrew) | Docker image ter-pin `prom/prometheus:v3.1.0` | `13_Infrastructure/docker/README.md` |
| Grafana | 13.3.2 (Homebrew) | Docker image ter-pin `grafana/grafana-oss:11.4.0` (dashboard JSON schemaVersion 39) | `13_Infrastructure/docker/README.md` |
| Ruang disk | — | ≥ 3 GB (library ±1,5 GB + data sintetis) | `cek_lingkungan.py` |
| Hak database | user dengan `rolsuper` atau `rolcreaterole`, plus `CREATEDB` | — | `cek_lingkungan.py` (cek `rolsuper OR rolcreaterole`), `step02_create_database_schema.py::create_database_if_missing` |
| Google Chrome | opsional | hanya untuk `12_Application/capture_screenshots.py` dan `13_Infrastructure/capture_tool_screenshots.py` | docstring skrip |

Library Python inti (`requirements.txt`, versi persis di `requirements.lock.txt`): pandas `>=2.1,<2.3`,
numpy 1.26.4, SQLAlchemy 2.0.36, psycopg2-binary 2.9.10, pydantic 2.10.6, scikit-learn 1.5.2, great_expectations
`>=1.3,<1.7`, ydata-profiling `>=4.12,<4.17`, prometheus-client 0.21.1, streamlit `>=1.41,<1.50`, anthropic `>=0.49`,
pytest 8.3.4, `setuptools<81` (ydata-profiling 4.16 masih butuh `pkg_resources`). Penjelasan per library ada di
[library_reference.md](library_reference.md).

## 4. Deployment mode dan dukungan OS

| Mode | Yang dibutuhkan | Modul yang bisa dijalankan | Status di mesin build |
|---|---|---|---|
| **Lightweight core** | PostgreSQL + `.venv` + `.env` | M1, M2, M3, M5 (detect/enrich/diagnose OFFLINE_MOCK), M6, M7 skenario via `step20`, Streamlit | EXECUTION VERIFIED |
| **Full native** | Core + `.venv-airflow` + Prometheus + Grafana | + M4 dashboard/alert, M5 Airflow DAG | EXECUTION VERIFIED |
| **Docker Compose** | Docker Engine + Compose v2 | Profile `core`, `airflow`, `observability`, `app`, `streaming`, `cdc` | **BLOCKED** (Docker daemon tidak berjalan) |

| OS | Jalur inti (core) | Jalur lengkap (Airflow, Prometheus, Grafana) | Catatan |
|---|---|---|---|
| macOS (Homebrew) | Ya | Ya | Airflow butuh workaround macOS yang dipasang otomatis oleh `airflow.sh init` (lihat §9). |
| Linux (Ubuntu 22.04/24.04) | Ya | Ya | `airflow.sh` dan `observability.sh` mendeteksi Linux (Grafana home default `/usr/share/grafana`). |
| Windows + WSL2 Ubuntu | Ya | Ya (di dalam WSL2) | Ikuti semua instruksi Linux **di terminal Ubuntu WSL2**. |
| Windows native (PowerShell) | Ya, tanpa `make` | **Tidak** | `Makefile`, `airflow.sh`, `observability.sh` butuh `bash`; jalankan skrip Python langsung dengan `.venv\Scripts\python`. |

> **Penting:** Jangan mencampur perintah antar-OS. Setiap blok perintah di bawah diberi label OS. Semua perintah
> dijalankan dari **root proyek** `MSIG_AI_DATA_ENGINEERING_END_TO_END_V2/` kecuali disebut lain.

---

## 5. Proses E1 — Install paket sistem per OS

**A. Business context.** Pipeline klaim asuransi sintetis membutuhkan database relasional (PostgreSQL) dan Python
3.11 yang sama di semua laptop peserta agar hasil (row count, model, evidence) dapat direproduksi. Tanpa versi yang
seragam, library seperti great_expectations dan ydata-profiling gagal di-install atau berperilaku berbeda.

**B. Technical objective.** Tersedia perintah `python3.11` (atau `py -3.11` di Windows), server PostgreSQL 16 yang
menerima koneksi di port 5432, dan (opsional) binary `prometheus` serta `grafana`/`grafana-server` di `PATH`.

**C. Position.** Proses pertama Lifecycle B. Sebelumnya: tidak ada. Berikutnya: E2 (`.venv`). Mandatory untuk Python
dan PostgreSQL; Prometheus/Grafana opsional. Dijalankan sekali per mesin.

**D. Relevant files.**

| File Path | Function/Class | Purpose | Called By |
|---|---|---|---|
| `17_Praktikum/00_Persiapan/PERSIAPAN.md` | — | Instruksi instalasi per OS untuk peserta | dibaca manual |
| `17_Praktikum/00_Persiapan/cek_lingkungan.py` | top-level script (fungsi `cek`) | Memeriksa Python, library, `.env`, PostgreSQL, tool opsional | dijalankan manual |

**E. Prerequisites.** Hak administrator/sudo; internet. Cek: `brew --version` (macOS) atau `sudo -v` (Linux).

**F. Input.** Tidak ada input data; hanya package manager OS.

**G. Processing logic.** Package manager memasang binary. `brew services start postgresql@16` (macOS) dan
`sudo service postgresql start` (Linux) mendaftarkan PostgreSQL sebagai service OS yang otomatis berjalan.

**H. Execution instructions.**

macOS (Homebrew) — terminal, folder bebas:

```bash
brew install python@3.11 postgresql@16
brew services start postgresql@16
# Opsional, jalur lengkap (M4):
brew install prometheus grafana
```

Di macOS Homebrew, user database = user macOS Anda tanpa password; biarkan `LOCAL_DB_USER`/`LOCAL_DB_PASSWORD`
kosong di `.env` (lihat §7). `msig_de/db.py::database_url` memakai `getpass.getuser()` bila `LOCAL_DB_USER` kosong.

Linux (Ubuntu 22.04/24.04) atau WSL2 Ubuntu — terminal Ubuntu:

```bash
sudo add-apt-repository -y ppa:deadsnakes/ppa
sudo apt update && sudo apt install -y python3.11 python3.11-venv postgresql postgresql-contrib
sudo service postgresql start
sudo -u postgres psql -c "ALTER USER postgres PASSWORD 'ganti_password_lokal';"
# Opsional, jalur lengkap (M4): Prometheus dari apt lalu matikan service bawaan (kita jalankan sendiri di :9090)
sudo apt install -y prometheus
sudo systemctl disable --now prometheus
# Grafana: ikuti repo apt resmi Grafana (grafana.com/docs -> Install on Debian/Ubuntu); JANGAN jalankan service-nya.
```

Lalu isi `LOCAL_DB_USER=postgres` dan `LOCAL_DB_PASSWORD=<password yang Anda set>` di `.env`. Ganti
`ganti_password_lokal` dengan password lokal Anda sendiri.

Windows + WSL2 — PowerShell sebagai Administrator, sekali saja:

```powershell
wsl --install -d Ubuntu
```

Restart, buka aplikasi **Ubuntu**, lalu jalankan blok Linux di atas di dalam Ubuntu.

Windows native (jalur inti saja):
1. Install **Python 3.11 (64-bit)** dari python.org, centang **"Add python.exe to PATH"**.
2. Install **PostgreSQL 16** (installer EDB) dari postgresql.org; catat password user `postgres`; port `5432`.
3. Aktifkan UTF-8 lalu buka terminal baru:

```powershell
setx PYTHONUTF8 1
```

4. Bila PowerShell memblokir aktivasi venv: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

**I. Output.** Binary `python3.11`, `psql`, `pg_isready`, `pg_dump`, (opsional) `prometheus`, `grafana`.

**J. Validation.**

```bash
python3.11 --version          # expected: Python 3.11.x
psql --version                # expected: psql (PostgreSQL) 16.x
pg_isready                    # expected: ... accepting connections
prometheus --version | head -1   # opsional; mesin build: prometheus, version 3.16.0
grafana --version                # opsional; mesin build: grafana version 13.3.2
```

Output aktual mesin build (2026-12-13): `Python 3.11.15`, `psql (PostgreSQL) 16.14 (Homebrew)`,
`/tmp:5432 - accepting connections`.

**K. Troubleshooting.** `pg_isready` → `no response`: jalankan `brew services start postgresql@16` (macOS) atau
`sudo service postgresql start` (Linux). `python3.11: command not found`: pastikan PATH Homebrew
(`/opt/homebrew/bin`) aktif atau paket `python3.11` terpasang. Detail lain di §15.

**L. Next step.** Proses E2 — buat `.venv`.

---

## 6. Proses E2 — Python virtual environment .venv

**A. Business context.** Semua pipeline, training, Streamlit, checker praktikum, dan test memakai satu set library
dengan versi terkunci. Venv mencegah konflik dengan Python sistem dan dengan Airflow (yang punya constraint versi
sendiri).

**B. Technical objective.** Folder `.venv/` berisi Python 3.11 + semua paket di `requirements.txt`, dan package
`msig_de` terpasang editable.

**C. Position.** Setelah E1, sebelum E3. Mandatory. Sekali per mesin (ulangi bila `requirements.txt` berubah).

**D. Relevant files.**

| File Path | Function/Class | Purpose | Called By |
|---|---|---|---|
| `Makefile` | target `setup` | Membuat `.venv`, install requirements, `pip install -e .`, salin `.env.example` → `.env` bila belum ada | `make setup` |
| `requirements.txt` | — | Dependency inti (range/pin) | `pip install -r` |
| `requirements.lock.txt` | — | Versi persis hasil uji coba (101 baris) | `pip install -c` (constraint) |
| `pyproject.toml` | `[project] name = "msig-de"` | Definisi package `msig_de` + konfigurasi pytest (marker `integration`) | `pip install -e .` |

**E. Prerequisites.** `python3.11 --version` sukses; internet.

**F. Input.** `requirements.txt`, `requirements.lock.txt`, `pyproject.toml`.

**G. Processing logic.** `make setup` menjalankan (diverifikasi dengan `make -n setup`):

```bash
python3.11 -m venv .venv && .venv/bin/python -m pip install -U pip && .venv/bin/python -m pip install -r requirements.txt && .venv/bin/python -m pip install -e .
test -f .env || (cp .env.example .env && echo "Created .env from .env.example — fill it locally")
```

Penjelasan: (1) `python3.11 -m venv .venv` membuat interpreter terisolasi; (2) upgrade pip; (3) install dependency
dari `requirements.txt`; (4) `pip install -e .` membaca `pyproject.toml` dan memasang package `msig_de*` secara
editable; (5) bila `.env` belum ada, salin dari template (tidak menimpa `.env` yang sudah ada). Side effect: folder
`.venv/` dan `msig_de.egg-info/`. Error pip menghentikan rantai `&&`.

**H. Execution instructions.**

macOS / Linux / WSL2 — root proyek:

```bash
cd MSIG_AI_DATA_ENGINEERING_END_TO_END_V2
make setup
```

Alternatif tanpa `make` tetapi dengan versi terkunci persis (dipakai di praktikum):

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
python -m pip install -r requirements.txt -c requirements.lock.txt
python -m pip install -e .
```

Windows native (PowerShell) — root proyek:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -U pip
python -m pip install -r requirements.txt -c requirements.lock.txt
python -m pip install -e .
Copy-Item .env.example .env
```

Unduhan ±1,5 GB; 5–15 menit. Konvensi dokumentasi: perintah ditulis dengan path eksplisit `.venv/bin/python`
(tidak perlu `activate`). Bila venv sudah di-`activate`, `python` sama dengan `.venv/bin/python`. Di Windows ganti
`.venv/bin/python` dengan `.venv\Scripts\python`.

**I. Output.** `.venv/`, `msig_de.egg-info/`, `.env` (bila belum ada).

**J. Validation.**

```bash
.venv/bin/python --version
.venv/bin/python -c "import msig_de, sqlalchemy, great_expectations, sklearn, streamlit; print('ok')"
.venv/bin/python -m pytest 14_Testing/tests -q -m "not integration" -p no:cacheprovider
```

Expected: `Python 3.11.x`, `ok`, lalu unit test lulus. Hasil aktual 2026-12-13: **95 passed, 90 deselected**
(test bertanda `integration` dilewati; tidak menulis DB). Unit test tidak butuh database.

**K. Troubleshooting.**

| Gejala | Penyebab | Perbaikan |
|---|---|---|
| `ResolutionImpossible` | Kombinasi versi pandas/GX tidak cocok | Pakai `-c requirements.lock.txt`; jangan menaikkan pandas di luar `>=2.1,<2.3` |
| `No module named 'pkg_resources'` | setuptools ≥81 | `.venv/bin/python -m pip install "setuptools<81"` |
| `ModuleNotFoundError: msig_de` | `pip install -e .` belum jalan atau venv lain aktif | `.venv/bin/python -m pip install -e .` |
| `make: python3.11: No such file` | Python 3.11 tidak di PATH | Kembali ke E1 |

**L. Next step.** Proses E3 — isi `.env`.

---

## 7. Proses E3 — Environment variables .env

**A. Business context.** Rahasia (password DB, salt pseudonymization, API key LLM) tidak boleh ada di kode atau
`config.yaml`. Memisahkan rahasia ke `.env` adalah praktik governance M6: konfigurasi non-rahasia di
`00_Project_Configuration/config.yaml`, rahasia hanya dari environment.

**B. Technical objective.** File `.env` di root proyek berisi semua variabel yang dibutuhkan mode yang dipakai, dibaca
otomatis oleh `msig_de/config.py` (`load_dotenv(PROJECT_ROOT / ".env", override=False)`) dan oleh skrip bash
(`set -a; source "$ROOT/.env"; set +a` di `airflow.sh` dan `observability.sh`).

**C. Position.** Setelah E2, sebelum E4–E7 dan sebelum seluruh runbook. Mandatory. Sekali; diubah saat rahasia/mode
berganti.

**D. Relevant files.**

| File Path | Function/Class | Purpose | Called By |
|---|---|---|---|
| `.env.example` | — | Template nama variabel (tanpa nilai rahasia) | disalin manual / `make setup` |
| `.env` | — | Nilai lokal (gitignored). **Jangan dibuka di layar bersama, jangan dikirim.** | semua komponen |
| `msig_de/config.py` | `env()`, `load_dotenv` | Membaca env; `required=True` → `RuntimeError("Required environment variable ... is not set (see .env.example)")` | seluruh `msig_de` |
| `msig_de/db.py` | `database_url()` | Menyusun URL DB dari `DB_TARGET` + `LOCAL_DB_*` / `SUPABASE_DB_URL` (tidak pernah di-log) | `get_engine()` |
| `13_Infrastructure/docker/.env.docker.example` | — | Variabel tambahan khusus Docker | Docker mode |

**E. Prerequisites.** `.env` sudah ada (`make setup` atau `cp .env.example .env`).

**F. Input — daftar variabel (nama saja, dari `.env.example`).**

| Variabel | Dipakai oleh | Wajib? | Nilai contoh/aturan |
|---|---|---|---|
| `DB_TARGET` | `msig_de/db.py` | Ya | `LOCAL` (default) atau `SUPABASE` (project training khusus) |
| `LOCAL_DB_HOST`, `LOCAL_DB_PORT`, `LOCAL_DB_NAME` | `db.py`, `airflow.sh`, `observability.sh` | Ya untuk LOCAL | `localhost`, `5432`, `msig_ai_de` |
| `LOCAL_DB_USER`, `LOCAL_DB_PASSWORD` | `db.py`, `airflow.sh` | macOS Homebrew: kosong; Linux/Windows: isi | kosong → user OS |
| `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY`, `SUPABASE_DB_URL` | `db.py` (hanya `SUPABASE_DB_URL` untuk koneksi Postgres) | Hanya bila `DB_TARGET=SUPABASE` | Session pooler URI; key REST bukan kredensial Postgres |
| `PSEUDONYM_SALT` | `msig_de/security.py` (HMAC pseudonymization) | Ya | hasil `python -c "import secrets;print(secrets.token_hex(32))"` |
| `MSIG_EXTRA_RULES` | `msig_de/quality.py::load_extra_rules` | Opsional (praktikum M3) | path file rule peserta |
| `LLM_MODE` | `msig_de/llm.py` | Ya | `OFFLINE_MOCK` (default) atau `REAL_API` |
| `LLM_PROVIDER`, `LLM_MODEL` | `llm.py` | Bila `REAL_API` | `openrouter` atau `anthropic` |
| `OPENROUTER_API_KEY`, `ANTHROPIC_API_KEY` | `llm.py` | Bila `REAL_API` sesuai provider | jangan pernah dicetak |
| `EXPORTER_PORT` | `msig_de/exporter.py` | Opsional | default `9108` (config `observability.exporter_port`) |
| `PROMETHEUS_URL`, `GRAFANA_URL` | Informasional saja di native mode: `observability.sh` menimpa `PROMETHEUS_URL=http://localhost:9090` untuk datasource Grafana; `GRAFANA_URL` tidak dibaca kode. `step15` dan halaman Streamlit health memakai URL hard-coded `127.0.0.1:9090/3000/9108` | Opsional | `http://localhost:9090`, `http://localhost:3000` |
| `GRAFANA_PG_USER`, `GRAFANA_PG_PASSWORD` | Grafana datasource (`13_Infrastructure/grafana/provisioning/datasources/datasources.yml`), `airflow.sh` (connection `AIRFLOW_CONN_MSIG_MONITORING_DB`); `create_readonly_logins.py` hanya membaca `GRAFANA_PG_PASSWORD` (nama role hard-coded `msig_grafana_reader`) | Ya bila M4/Airflow; `cek_lingkungan.py` mewajibkan `GRAFANA_PG_PASSWORD` | user `msig_grafana_reader` |
| `GRAFANA_ADMIN_PASSWORD` | `observability.sh` → `GF_SECURITY_ADMIN_PASSWORD`; `step15_collect_pipeline_metrics.py` (auth API Grafana user `admin`) | Ya bila M4 | password lokal |
| `AIRFLOW_ADMIN_PASSWORD` | `airflow.sh init` (user `admin`), `af_api.py` | Ya bila M5 Airflow | password lokal |
| `MSIG_TRAINER_PASSWORD_HASH` | `12_Application/learning/auth.py` | Opsional | hasil `12_Application/make_trainer_hash.py` |
| `MSIG_TRAINER_LOCAL` | `auth.py` | Opsional (laptop trainer, server 127.0.0.1) | `1` |
| `MSIG_ALLOW_PARTICIPANT_WRITES` | Streamlit (aksi tulis di Participant Mode) | Opsional (DB lokal peserta saja) | `1` |

Variabel yang dibaca kode tetapi **tidak** ada di `.env.example` (opsional, override): `DATASET_VERSION`,
`DATASET_SIZE` (`msig_de/config.py::dataset_selection`), `WATERMARK_STRATEGY` (`msig_de/etl.py`, diset oleh
`step05 --strategy`), `GRAFANA_HOME` (`observability.sh`, lokasi home Grafana non-standar). Konfigurasi non-rahasia
lengkap ada di [configuration_reference.md](configuration_reference.md).

**G. Processing logic.** `load_dotenv(..., override=False)` artinya variabel yang sudah diset di shell **menang**
atas nilai di `.env`. `env(name, default, required)` mengembalikan nilai atau default dan tidak pernah me-log nilai.
Skrip bash memakai `source .env`, jadi `.env` harus berupa sintaks shell valid (`NAMA=nilai`, nilai berspasi dikutip;
`MSIG_TRAINER_PASSWORD_HASH` wajib dikutip tunggal karena berisi `$`).

**H. Execution instructions.**

1. Root proyek, `.venv` sudah ada.
2. Buat file bila belum ada: macOS/Linux/WSL2 `cp .env.example .env` · Windows `Copy-Item .env.example .env`.
3. Buat salt dan password lokal (output ini rahasia; tempel langsung ke `.env` di editor, jangan ke chat):

```bash
.venv/bin/python -c "import secrets; print(secrets.token_hex(32))"   # untuk PSEUDONYM_SALT
.venv/bin/python -c "import secrets; print(secrets.token_hex(12))"   # untuk GRAFANA_PG_PASSWORD, GRAFANA_ADMIN_PASSWORD, AIRFLOW_ADMIN_PASSWORD
```

4. Buka `.env` di editor lokal, isi variabel sesuai tabel F. Mode minimal: `DB_TARGET=LOCAL`, `LOCAL_DB_*`,
   `PSEUDONYM_SALT`, `LLM_MODE=OFFLINE_MOCK`, `GRAFANA_PG_PASSWORD`.
5. macOS/Linux: batasi akses file `chmod 600 .env`.
6. (Opsional Trainer Mode Streamlit) `.venv/bin/python 12_Application/make_trainer_hash.py` → salin baris output ke
   `.env` dengan kutip tunggal.

**I. Output.** `.env` terisi. Tidak ada output database.

**J. Validation.** Jangan mencetak `.env`. Gunakan checker yang hanya melaporkan nama variabel kosong:

```bash
.venv/bin/python 17_Praktikum/00_Persiapan/cek_lingkungan.py
```

Expected (baris relevan): `✅ File .env ada — .env` dan `✅ Variabel .env wajib terisi — OK`. Checker memeriksa
`LOCAL_DB_NAME`, `PSEUDONYM_SALT`, `GRAFANA_PG_PASSWORD` tidak kosong dan tidak berisi `<placeholder>`.

**K. Troubleshooting.** `Required environment variable X is not set` → isi X di `.env`. `DB_TARGET=SUPABASE but
SUPABASE_DB_URL is empty` → isi Session pooler URI atau kembali ke `DB_TARGET=LOCAL`. `observability.sh` gagal
`.env: No such file` → `.env` wajib ada karena skrip bash memakai `set -euo pipefail`.

**L. Next step.** Proses E4 — pastikan PostgreSQL menerima koneksi dengan kredensial `.env`.

---

## 8. Proses E4 — PostgreSQL dan database proyek

**A. Business context.** Semua tahap pipeline (source simulasi, staging, warehouse, monitoring, governance) disimpan
di satu database PostgreSQL dengan lima schema terpisah dan role least-privilege. Tanpa database yang benar, tidak
ada tahap yang bisa berjalan.

**B. Technical objective.** Server PostgreSQL menerima koneksi dari user di `.env`, dan user itu boleh membuat
database dan role. Pembuatan database/schema itu sendiri dilakukan di runbook (`make db`).

**C. Position.** Setelah E3. Berikutnya: runbook B4 `make db`
([step_by_step_execution.md](step_by_step_execution.md#b4--make-db-buat-database-schema-role-destruktif)).
Mandatory. Service berjalan terus (Lifecycle E).

**D. Relevant files.**

| File Path | Function/Class | Purpose | Called By |
|---|---|---|---|
| `msig_de/db.py` | `database_url`, `get_engine`, `role_session`, `read_sql` | Koneksi SQLAlchemy, `statement_timeout` 120000 ms (`config.yaml › database.statement_timeout_ms`), SET LOCAL ROLE | semua skrip |
| `03_Database_Setup/step02_create_database_schema.py` | `create_database_if_missing`, `apply_schema` | Membuat DB (LOCAL), 5 schema, tabel, role, grant | `make db` |
| `00_Project_Configuration/config.yaml` | `database.*` | `benchmark_db_name: msig_ai_de_bench`, `airflow_meta_db_name: airflow_meta` | `step02`, `airflow.sh` (nama hard-coded `airflow_meta`) |

**E. Prerequisites.** `pg_isready` sukses; `.env` berisi `LOCAL_DB_*`.

**F. Input.** Kredensial dari `.env`. Database yang akan ada setelah runbook: `msig_ai_de` (utama), `msig_ai_de_bench`
(benchmark SQL M2, dibuat `step02 --bench`), `airflow_meta` (metadata Airflow, dibuat `airflow.sh init`),
`msig_ai_de_v2` (dibuat oleh skenario G di `step20_run_end_to_end.py`).

**G. Processing logic.** Pengecekan koneksi memakai `msig_de.db.read_sql`, yang membuka engine dari `database_url()`
lalu menjalankan query read-only.

**H. Execution instructions.**

1. Root proyek, `.venv` siap, `.env` terisi.
2. Cek server: `pg_isready`.
3. Cek koneksi dan hak user (read-only):

```bash
.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql('SELECT current_user, version()'))"
.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql(\"SELECT rolname, rolsuper, rolcreaterole, rolcreatedb FROM pg_roles WHERE rolname = current_user\"))"
```

4. Bila database `msig_ai_de` belum ada, perintah pertama gagal `database "msig_ai_de" does not exist`. Itu normal
   sebelum runbook; `step02` membuatnya via koneksi ke DB maintenance `postgres`.

**I. Output.** Tidak ada perubahan state (query SELECT saja).

**J. Validation.** Expected: satu baris dengan `current_user` = user Anda; kolom `rolcreaterole`/`rolsuper` = True dan
`rolcreatedb` = True. Setelah runbook B4, verifikasi schema:

```bash
.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql(\"SELECT table_schema, count(*) FROM information_schema.tables WHERE table_schema IN ('source','staging','warehouse','monitoring','governance') GROUP BY 1 ORDER BY 1\"))"
```

Expected sesaat setelah `step02` (evidence `15_Execution_Evidence/03_database/schema_setup_report.json`):
governance 5, monitoring 12, source 13, staging 25, warehouse 13. Di mesin build saat ini staging = 28 karena demo
streaming menambah `staging.stream_claim_events`, `staging.stream_consumer_offsets`,
`staging.stream_outbox_relay_progress` (`04_Data_Engineering_Fundamentals/streaming/sql/01_stream_tables.sql`).

**K. Troubleshooting.** `connection refused` → service belum start. `password authentication failed` → cek
`LOCAL_DB_USER`/`LOCAL_DB_PASSWORD`. `permission denied to create role` → beri user hak `CREATEROLE` (mis.
`ALTER ROLE <user> CREATEROLE CREATEDB;` dijalankan oleh superuser) atau pakai user `postgres`.

**L. Next step.** Lanjut ke runbook Lifecycle B (`make data` → `make db` → `make load`), atau siapkan service opsional
E5–E7 terlebih dahulu.

---

## 9. Proses E5 — Airflow environment .venv-airflow

**A. Business context.** Airflow mengorkestrasi pipeline harian (DAG `msig_04_main_ai_pipeline`), incremental per
jam, DQ, dan training mingguan. Airflow memiliki ratusan dependency ter-pin yang bentrok dengan pandas/sklearn/GX
pipeline, sehingga dipasang di venv terpisah.

**B. Technical objective.** `.venv-airflow/` berisi `apache-airflow[postgres]==2.10.5` dengan constraint resmi;
metadata DB `airflow_meta` termigrasi; user `admin` dibuat; scheduler + webserver dapat berjalan di
`http://127.0.0.1:8080`.

**C. Position.** Setelah E3 dan setelah DB utama + login Grafana siap (karena `airflow.sh` membentuk connection
`AIRFLOW_CONN_MSIG_MONITORING_DB` dari `GRAFANA_PG_USER`/`GRAFANA_PG_PASSWORD`). Opsional (M5). Install & init sekali;
start/stop setiap sesi.

**D. Relevant files.**

| File Path | Function/Class | Purpose | Called By |
|---|---|---|---|
| `09_Airflow_Orchestration/airflow.sh` | subcommand `install`, `init`, `start`, `stop`, `status`, `cli` | Wrapper native Airflow, menyetel semua env `AIRFLOW__*` | `make airflow-init/start/stop`, manual |
| `requirements-airflow.txt` | — | Mencatat versi Airflow + perintah constraint | dokumentasi |
| `09_Airflow_Orchestration/dags/msig_common.py` | `PY`, `PROJECT`, `NO_RETRY_TASKS` | DAG memanggil `.venv/bin/python` proyek (bukan `.venv-airflow`) | semua DAG |
| `09_Airflow_Orchestration/macos_workaround/setproctitle_shim.py`, `msig_macos_fork.py` | — | Workaround crash macOS | `airflow.sh init` (Darwin saja) |

**E. Prerequisites.** `.env` berisi `AIRFLOW_ADMIN_PASSWORD`, `GRAFANA_PG_USER`, `GRAFANA_PG_PASSWORD`; `psql` dan
`createdb` di PATH; `.venv` proyek sudah ada (DAG menjalankan task dengan `.venv/bin/python`).

**F. Input.** Env dari `.env`; folder DAG `09_Airflow_Orchestration/dags`.

**G. Processing logic (isi `airflow.sh`, diverifikasi dari kode).**
- Selalu: `source .env`; `AIRFLOW_HOME=09_Airflow_Orchestration/airflow_home`; `MSIG_PROJECT_ROOT=<root>`;
  `AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=postgresql+psycopg2://<user>@<host>:<port>/airflow_meta`;
  `AIRFLOW__CORE__EXECUTOR=LocalExecutor`; `AIRFLOW__CORE__DAGS_FOLDER=09_Airflow_Orchestration/dags`;
  `LOAD_EXAMPLES=False`; `PARALLELISM=8`; `DAGS_ARE_PAUSED_AT_CREATION=True`; webserver `127.0.0.1:8080`;
  `AIRFLOW__API__AUTH_BACKENDS=basic_auth,session`; macOS env `OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES`,
  `NO_PROXY=*`, `PGGSSENCMODE=disable`, `AIRFLOW__CORE__MP_START_METHOD=fork`.
- `install`: `python3.11 -m venv .venv-airflow` lalu `pip install "apache-airflow[postgres]==2.10.5" --constraint
  https://raw.githubusercontent.com/apache/airflow/constraints-2.10.5/constraints-3.11.txt`.
- `init`: (Darwin saja) uninstall `setproctitle`, salin shim no-op dan hook `.pth` yang memaksa multiprocessing
  `fork`; buat DB `airflow_meta` bila belum ada (`psql` + `createdb`); `airflow db migrate`; buat user `admin` role
  Admin bila belum ada (password dari `AIRFLOW_ADMIN_PASSWORD`).
- `start`: `nohup airflow scheduler` dan `nohup airflow webserver` di background; PID ke `airflow_home/pids/`, log ke
  `airflow_home/logs/scheduler.out` dan `webserver.out`.
- `stop`: kill PID, bersihkan listener port 8080 dan 8793, `pkill -f .venv-airflow/bin/airflow`.
- `status`: `curl -s http://127.0.0.1:8080/health`.
- `cli ...`: meneruskan argumen ke `airflow` dengan env yang benar (gunakan ini, bukan `airflow` langsung, agar tidak
  muncul `~/airflow`).

**H. Execution instructions.** macOS / Linux / WSL2, root proyek:

```bash
bash 09_Airflow_Orchestration/airflow.sh install     # sekali; ±beberapa menit
bash 09_Airflow_Orchestration/airflow.sh init        # sekali (= make airflow-init)
bash 09_Airflow_Orchestration/airflow.sh start       # setiap sesi (= make airflow-start)
bash 09_Airflow_Orchestration/airflow.sh status
```

Windows native: tidak didukung; gunakan WSL2.

**I. Output.** `.venv-airflow/`, `09_Airflow_Orchestration/airflow_home/` (config, logs, pids), database
`airflow_meta`, user Airflow `admin`.

**J. Validation.**

```bash
.venv-airflow/bin/pip show apache-airflow | grep Version     # expected: Version: 2.10.5
bash 09_Airflow_Orchestration/airflow.sh status
bash 09_Airflow_Orchestration/airflow.sh cli dags list-import-errors
```

Expected `status` (aktual 2026-12-13): JSON dengan `"metadatabase": {"status": "healthy"}` dan
`"scheduler": {... "status": "healthy"}`; `dag_processor` dan `triggerer` bernilai `null` (tidak dipakai). UI:
`http://127.0.0.1:8080`, login `admin` + `AIRFLOW_ADMIN_PASSWORD`. Lima DAG harus terlihat (`msig_01_basic_etl` …
`msig_05_model_training`) dan semuanya **paused** setelah dibuat. Detail DAG: [airflow_orchestration.md](airflow_orchestration.md).

**K. Troubleshooting.**

| Gejala | Penyebab | Perbaikan |
|---|---|---|
| Worker gunicorn `SIGSEGV` berulang (macOS) | C-extension `setproctitle` crash di proses hasil fork | Jalankan ulang `airflow.sh init` (memasang shim) |
| Task `queued` selamanya; `'QueuedLocalWorker' object has no attribute 'wrapper'` | macOS default `spawn` | `airflow.sh init` memasang hook `.pth` `fork` |
| `Address already in use :8793` | log-server yatim | `bash 09_Airflow_Orchestration/airflow.sh stop` |
| Folder `~/airflow` muncul | perintah `airflow` dijalankan tanpa `AIRFLOW_HOME` | Selalu lewat `airflow.sh cli ...` |
| `webserver not reachable` | service belum start atau crash | lihat `09_Airflow_Orchestration/airflow_home/logs/webserver.out` |

**L. Next step.** Trigger DAG di runbook E
([step_by_step_execution.md](step_by_step_execution.md#e4--trigger-dag-utama-lewat-rest-api)).

---

## 10. Proses E6 — Prometheus, Grafana dan metrics exporter

**A. Business context.** Tim data harus tahu kapan pipeline gagal, lambat, atau datanya basi (freshness) tanpa
membuka database. Exporter mengubah tabel monitoring menjadi metric Prometheus; Prometheus menyimpan time-series dan
mengevaluasi alert; Grafana menampilkan dashboard.

**B. Technical objective.** Tiga proses lokal berjalan: exporter `127.0.0.1:9108`, Prometheus `127.0.0.1:9090`
(scrape + evaluation interval 15s, `13_Infrastructure/prometheus/prometheus.yml`), Grafana `127.0.0.1:3000` dengan
datasource dan 5 dashboard ter-provision.

**C. Position.** Setelah DB utama ada dan login `msig_grafana_reader` dibuat (`make db` menjalankan
`13_Infrastructure/native/create_readonly_logins.py`). Opsional (M4). Persistent service.

**D. Relevant files.**

| File Path | Function/Class | Purpose | Called By |
|---|---|---|---|
| `13_Infrastructure/native/observability.sh` | `start_one`, case `start/stop/status` | Menjalankan 3 proses sebagai child project-local | `make obs-start/obs-stop/obs-status` |
| `msig_de/exporter.py` | `PipelineCollector`, `main()` | Exporter (pull) `start_http_server(port, addr="127.0.0.1")` | `observability.sh start` |
| `13_Infrastructure/prometheus/prometheus.yml`, `alert_rules.yml`, `recording_rules.yml`, `praktikum_rules.yml` | — | Scrape config + rules | Prometheus |
| `13_Infrastructure/grafana/provisioning/`, `13_Infrastructure/grafana/dashboards/*.json` | — | Datasource + dashboard provisioning | Grafana |
| `13_Infrastructure/grafana/build_dashboards.py` | top-level script | Generate ulang 5 dashboard JSON | `make dashboards` |
| `13_Infrastructure/native/create_readonly_logins.py` | top-level script | `CREATE/ALTER ROLE msig_grafana_reader LOGIN ... CONNECTION LIMIT 5`, `GRANT msig_monitoring_viewer` | `make db` |
| `07_Pipeline_Reliability/step15_collect_pipeline_metrics.py` | — | Verifikasi stack live → evidence | `make obs-verify` |

**E. Prerequisites.** Binary `prometheus` dan `grafana` (atau `grafana-server`) di PATH; `.env` berisi
`GRAFANA_ADMIN_PASSWORD`, `GRAFANA_PG_PASSWORD`; role `msig_grafana_reader` ada:

```bash
.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql(\"SELECT rolname, rolcanlogin FROM pg_roles WHERE rolname = 'msig_grafana_reader'\"))"
```

**F. Input.** Tabel `monitoring.*` (dibaca exporter dan datasource Grafana `MonitoringDB`).

**G. Processing logic (`observability.sh start`).** `source .env`; buat folder `13_Infrastructure/runtime/{pids,logs,
prometheus,grafana}`; `start_one` menolak start ganda bila PID masih hidup; jalankan (1) `.venv/bin/python -m
msig_de.exporter`; (2) `prometheus --config.file=13_Infrastructure/prometheus/prometheus.yml
--storage.tsdb.path=13_Infrastructure/runtime/prometheus --web.listen-address=127.0.0.1:9090 --web.enable-lifecycle`;
(3) Grafana dengan home `GRAFANA_HOME` > `brew --prefix grafana`/share/grafana > `/usr/share/grafana`, env
`GF_PATHS_PROVISIONING=13_Infrastructure/grafana/provisioning`, bind `127.0.0.1:3000`, admin password dari
`GRAFANA_ADMIN_PASSWORD`, anonymous Viewer aktif, `GRAFANA_PG_DB=${LOCAL_DB_NAME:-msig_ai_de}`. Log tiap proses di
`13_Infrastructure/runtime/logs/<nama>.out`.

**H. Execution instructions.** macOS / Linux / WSL2, root proyek:

```bash
bash 13_Infrastructure/native/observability.sh start    # = make obs-start
bash 13_Infrastructure/native/observability.sh status   # = make obs-status
```

**I. Output.** 3 proses + PID file di `13_Infrastructure/runtime/pids/`; TSDB di `13_Infrastructure/runtime/prometheus`.

**J. Validation.** `status` expected (aktual 2026-12-13):

```text
exporter: HTTP 200 (http://127.0.0.1:9108/metrics)
prometheus: HTTP 200 (http://127.0.0.1:9090/-/healthy)
grafana: HTTP 200 (http://127.0.0.1:3000/api/health)
```

Verifikasi end-to-end (scrape, rules, alert, datasource, dashboard) dengan `make obs-verify` → evidence
`15_Execution_Evidence/07_reliability/observability_verification.json` (key: `exporter`, `prometheus_targets`,
`promql`, `rules`, `alerts`, `grafana_health`, `grafana_datasources`, `dashboards`). Detail metric dan alert:
[reliability_and_observability.md](reliability_and_observability.md).

**K. Troubleshooting.** `HTTP 000` → proses tidak hidup; baca `13_Infrastructure/runtime/logs/<nama>.out`. Grafana
gagal dengan error provisioning → cek `GRAFANA_HOME`/lokasi Homebrew. Datasource MonitoringDB error auth → jalankan
ulang `.venv/bin/python 13_Infrastructure/native/create_readonly_logins.py` (menyetel ulang password dari `.env`).
Port terpakai → `lsof -iTCP:9090 -sTCP:LISTEN`.

**L. Next step.** Jalankan pipeline (runbook D) agar metric berisi data, lalu buka Grafana.

---

## 11. Proses E7 — Streamlit

**A. Business context.** UI belajar untuk trainer dan peserta: menelusuri setup, training, pipeline per Run ID,
workshop, monitoring, governance, dan evidence tanpa menulis SQL.

**B. Technical objective.** Aplikasi `12_Application/app.py` berjalan di `http://127.0.0.1:8501`.

**C. Position.** Setelah E2/E3 dan idealnya setelah runbook D (agar ada data). Opsional. Persistent service
(foreground).

**D. Relevant files.**

| File Path | Function/Class | Purpose | Called By |
|---|---|---|---|
| `12_Application/app.py` | `SECTIONS`, `st.navigation` | Entry point, 8 section A–H | `make app` |
| `12_Application/app_common.py` | helper | Read helper, banner, guarded actions | views |
| `12_Application/learning/auth.py` | `HASH_ENV`, `LOCAL_ENV` | Trainer Mode server-side | app |
| `12_Application/make_trainer_hash.py` | — | Membuat `MSIG_TRAINER_PASSWORD_HASH` (PBKDF2-SHA256) | manual |

**E. Prerequisites.** `.venv` dengan streamlit; DB berisi data (opsional untuk halaman statis).

**F. Input.** Database (read), `15_Execution_Evidence/`, file docs.

**G. Processing logic.** `streamlit run` mengeksekusi `app.py`, yang membangun navigasi dari `SECTIONS` dan merender
halaman di `12_Application/views/`. Trainer Mode hanya terbuka bila password cocok dengan hash di
`MSIG_TRAINER_PASSWORD_HASH`, atau `MSIG_TRAINER_LOCAL=1` saat server di loopback.

**H. Execution instructions.** Root proyek:

```bash
make app
# setara (macOS/Linux/WSL2):
.venv/bin/streamlit run 12_Application/app.py --server.port 8501 --server.address 127.0.0.1
```

Windows native: `.venv\Scripts\streamlit run 12_Application/app.py --server.port 8501 --server.address 127.0.0.1`.
Stop: tekan `Ctrl+C` di terminal tersebut.

**I. Output.** Web UI di port 8501 (hanya loopback).

**J. Validation.** `curl -s http://127.0.0.1:8501/_stcore/health` → expected `ok` (aktual 2026-12-13: `ok`).
Sidebar menampilkan section A. System Overview … H. Execution History & Evidence. Peta halaman ↔ proses:
[STREAMLIT_END_TO_END_TRACEABILITY.md](STREAMLIT_END_TO_END_TRACEABILITY.md).

**K. Troubleshooting.** `Port 8501 is already in use` → instance lain berjalan; hentikan (`lsof -iTCP:8501
-sTCP:LISTEN`) atau pakai port lain. Halaman kosong → pipeline belum dijalankan.

**L. Next step.** Gunakan section B–H sesuai runbook.

---

## 12. Proses E8 — Docker mode (BLOCKED di mesin build)

**A. Business context.** Docker Compose memberi environment identik untuk tim yang tidak bisa memasang Homebrew/apt,
dan diperlukan untuk demo Kafka/Debezium (profile `streaming`, `cdc`).

**B. Technical objective.** Menjalankan service per profile dari `13_Infrastructure/docker/docker-compose.yml`.

**C. Position.** Alternatif terhadap E4–E7 native. Opsional. **Status: BLOCKED** — Docker daemon tidak berjalan di mesin build (CLI 29.8.0 terpasang per 2026-12-13, tetapi `docker info` gagal); file hanya divalidasi statis (`14_Testing/tests/test_docker_compose_static.py`). Perintah di bawah **NOT
TESTED**.

**D. Relevant files.** `13_Infrastructure/docker/docker-compose.yml`, `Dockerfile`, `Dockerfile.airflow`,
`exporter_entrypoint.py` (exporter bind `0.0.0.0:9108` di container), `initdb/99_create_logins.sh`,
`prometheus/prometheus.docker.yml`, `.env.docker.example`, `13_Infrastructure/docker/README.md`.

**E. Prerequisites.** Docker Engine + Compose v2; variabel tambahan dari `13_Infrastructure/docker/.env.docker.example`
ditambahkan ke `.env`: `POSTGRES_USER`, `POSTGRES_PASSWORD`, `AIRFLOW_DB_PASSWORD`, `AIRFLOW_FERNET_KEY`,
`AIRFLOW_ADMIN_PASSWORD`, `GRAFANA_PG_USER`, `GRAFANA_PG_PASSWORD`, `GRAFANA_ADMIN_PASSWORD`, `PSEUDONYM_SALT`,
`CDC_DB_USER`, `CDC_DB_PASSWORD`.

**F. Input.** `.env` + image ter-pin (`postgres:16.6`, `apache/airflow:2.10.5-python3.11`, `prom/prometheus:v3.1.0`,
`grafana/grafana-oss:11.4.0`, `apache/kafka:3.9.0`, `provectuslabs/kafka-ui:v0.7.2`,
`quay.io/debezium/connect:2.7.3.Final`, `python:3.11-slim`).

**G. Processing logic.** Profile `core` = `postgres` + `bootstrap` (generate → load → full load); `airflow` =
`airflow-db` (metadata DB terpisah), `airflow-init`, `airflow-webserver`, `airflow-scheduler`; `observability` =
`exporter`, `prometheus`, `grafana`; `app` = `streamlit`; `streaming` = `kafka`, `kafka-ui`; `cdc` = `postgres-cdc`,
`kafka`, `debezium-connect`. Venv proyek di container berada di named volume `msig_venv` (`.venv` host macOS tidak
bisa dipakai di Linux).

**H. Execution instructions (NOT TESTED).** Root proyek, mesin dengan Docker:

```bash
docker compose --env-file .env -f 13_Infrastructure/docker/docker-compose.yml --profile core up -d
docker compose --env-file .env -f 13_Infrastructure/docker/docker-compose.yml --profile core --profile observability up -d
docker compose --env-file .env -f 13_Infrastructure/docker/docker-compose.yml --profile airflow up -d
docker compose -f 13_Infrastructure/docker/docker-compose.yml ps
docker compose -f 13_Infrastructure/docker/docker-compose.yml --profile core --profile observability down   # stop, volume tetap
```

> **Peringatan:** `docker compose ... down -v` menghapus semua named volume (database ikut hilang). Hanya untuk
> environment latihan milik sendiri.

**I. Output.** Container per profile; UI tetap bind ke `127.0.0.1` (Airflow :8080, Grafana :3000, Prometheus :9090,
Streamlit :8501, Kafka UI :8085, Kafka Connect :8083, exporter :9108).

**J. Validation (NOT TESTED).** `docker compose ... ps` menunjukkan service `healthy`; health URL sama dengan §14.

**K. Troubleshooting.** Compose gagal cepat `variable is not set` → variabel wajib (`${VAR:?}`) belum diisi.

**L. Next step.** Sama dengan native: runbook D dan seterusnya.

---

## 13. Service startup dan shutdown

| Service | Start | Stop | Status | Port | Log | Jenis |
|---|---|---|---|---|---|---|
| PostgreSQL (macOS) | `brew services start postgresql@16` | `brew services stop postgresql@16` | `pg_isready` | 5432 | Homebrew log | persistent |
| PostgreSQL (Linux/WSL2) | `sudo service postgresql start` | `sudo service postgresql stop` | `pg_isready` | 5432 | `/var/log/postgresql/` | persistent |
| Exporter + Prometheus + Grafana | `make obs-start` | `make obs-stop` | `make obs-status` | 9108 / 9090 / 3000 | `13_Infrastructure/runtime/logs/{exporter,prometheus,grafana}.out` | persistent |
| Airflow scheduler + webserver | `make airflow-start` | `make airflow-stop` | `bash 09_Airflow_Orchestration/airflow.sh status` | 8080 (+ log server 8793) | `09_Airflow_Orchestration/airflow_home/logs/` | persistent |
| Streamlit | `make app` (foreground) | `Ctrl+C` | `curl -s http://127.0.0.1:8501/_stcore/health` | 8501 | terminal | persistent |

Target `obs-stop`, `obs-status`, `airflow-start`, `airflow-stop` ada di `Makefile` tetapi tidak muncul di `make help`
(tidak punya komentar `##`).

Urutan start yang disarankan: PostgreSQL → observability → Airflow → Streamlit. Urutan stop: kebalikannya:

```bash
bash 09_Airflow_Orchestration/airflow.sh stop
bash 13_Infrastructure/native/observability.sh stop
# Streamlit: Ctrl+C di terminalnya
# PostgreSQL biasanya dibiarkan berjalan
```

> **Penting:** Jangan menjalankan runner Python (`step04`/`step05`/`msig_de.pipeline run`) bersamaan dengan DAG
> Airflow pada database yang sama; keduanya berbagi state watermark. DAG utama memakai `max_active_runs=1`.

## 14. Connectivity verification

Semua perintah dari root proyek, read-only.

```bash
pg_isready
.venv/bin/python -c "from msig_de.db import read_sql, describe_target; print(describe_target()); print(read_sql('SELECT 1 AS ok'))"
bash 13_Infrastructure/native/observability.sh status
bash 09_Airflow_Orchestration/airflow.sh status
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8501/_stcore/health
.venv/bin/python 17_Praktikum/00_Persiapan/cek_lingkungan.py
```

| Cek | Expected | Hasil 2026-12-13 |
|---|---|---|
| `pg_isready` | `accepting connections` | `/tmp:5432 - accepting connections` |
| `describe_target()` | `LOCAL PostgreSQL db=msig_ai_de` | EXECUTION VERIFIED |
| exporter `/metrics` | HTTP 200 | 200 |
| Prometheus `/-/healthy` | HTTP 200 | 200 |
| Grafana `/api/health` | HTTP 200 | 200 |
| Airflow `/health` | HTTP 200, scheduler `healthy` | 200, healthy |
| Streamlit `/_stcore/health` | `ok` | ok |
| `cek_lingkungan.py` | semua baris wajib ✅, exit 0 | semua ✅ (wajib + opsional) |

Interpretasi `cek_lingkungan.py`: bila ada pemeriksaan wajib gagal, skrip mencetak `❌ N pemeriksaan wajib gagal` dan
exit code 1. Pesan `DeprecationWarning`, `Upgrade to ydata-sdk`, `[PostHog] api_key is empty` normal (berasal dari
library).

## 15. Common installation errors

| Gejala | Root cause | Cara memeriksa | Perbaikan | Re-validasi |
|---|---|---|---|---|
| `connection refused` / `could not connect to server` | PostgreSQL belum berjalan | `pg_isready` | macOS `brew services start postgresql@16`; Linux `sudo service postgresql start` | `pg_isready` |
| `role "<user>" does not exist` (Linux) | user OS tidak punya role PG | `sudo -u postgres psql -c '\du'` | isi `LOCAL_DB_USER=postgres` + password di `.env` | §8 langkah 3 |
| `permission denied to create role` saat `make db` | user tanpa `CREATEROLE` | query `pg_roles` di §8 | pakai superuser lokal atau `ALTER ROLE ... CREATEROLE CREATEDB` | ulangi `make db` (lihat peringatan runbook) |
| `ResolutionImpossible` (pip) | konflik versi | output pip | `pip install -r requirements.txt -c requirements.lock.txt` | import test §6 J |
| `No module named 'pkg_resources'` | setuptools ≥81 | `.venv/bin/pip show setuptools` | `pip install "setuptools<81"` | import ydata_profiling |
| `Required environment variable ... is not set` | `.env` belum terisi | `cek_lingkungan.py` | isi `.env` | `cek_lingkungan.py` |
| `DB_TARGET=SUPABASE but SUPABASE_DB_URL is empty` | mode Supabase tanpa URI | — | isi URI atau `DB_TARGET=LOCAL` | §14 |
| Airflow `SIGSEGV` / task `queued` selamanya (macOS) | setproctitle / spawn | `airflow_home/logs/*.out` | `bash 09_Airflow_Orchestration/airflow.sh init` | `airflow.sh status` |
| `Address already in use` 8080/8793/9090/3000/9108/8501 | proses lama | `lsof -iTCP:<port> -sTCP:LISTEN` | `airflow.sh stop` / `observability.sh stop` / kill PID | status command |
| `grafana: command not found` | Grafana belum di-install atau bernama `grafana-server` | `command -v grafana grafana-server` | install Grafana; skrip mendukung kedua nama | `observability.sh status` |
| PowerShell: `running scripts is disabled` | execution policy | — | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` | aktivasi venv |
| `UnicodeEncodeError` di Windows | console non-UTF-8 | — | `setx PYTHONUTF8 1`, buka terminal baru | jalankan ulang skrip |

Masalah runtime (bukan instalasi) ada di [troubleshooting.md](troubleshooting.md) dan
[runbook_incidents.md](runbook_incidents.md).

## 16. Checklist environment siap

- [ ] `python3.11 --version` = 3.11.x
- [ ] `pg_isready` = accepting connections
- [ ] `.venv/bin/python -c "import msig_de"` sukses
- [ ] `.env` ada dan `cek_lingkungan.py` melaporkan semua pemeriksaan wajib ✅
- [ ] Unit test `-m "not integration"` lulus
- [ ] (Jalur lengkap) `observability.sh status` 3× HTTP 200 — setelah `make db` membuat `msig_grafana_reader`
- [ ] (Jalur lengkap) `airflow.sh status` scheduler `healthy`
- [ ] (UI) Streamlit `/_stcore/health` = `ok`

Lanjut ke [step_by_step_execution.md](step_by_step_execution.md) untuk Lifecycle B (data + database), C (training),
D (pipeline), E (service), dan F (workshop).
