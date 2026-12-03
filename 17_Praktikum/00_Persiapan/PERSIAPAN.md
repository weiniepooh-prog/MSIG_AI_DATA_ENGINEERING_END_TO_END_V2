# 00 — Persiapan Laptop (lakukan SEBELUM hari pertama)

Target: dalam ±45 menit laptop siap menjalankan **Jalur Inti**. Jalur Lengkap opsional.

| Kebutuhan | Versi | Catatan |
|---|---|---|
| Python | **3.11.x** | versi lain belum diuji |
| PostgreSQL | **16** (14+ boleh) | lokal, user yang boleh `CREATE ROLE` (mis. `postgres`) |
| Ruang disk | ≥ 3 GB | library ±1,5 GB + data sintetis |
| Internet | saat install saja | praktikum berjalan offline. Tanpa API key, LLM memakai mode `OFFLINE_MOCK` |

---

## Langkah 1 — Install Python 3.11 dan PostgreSQL 16

<details><summary><b>Windows 10/11</b></summary>

1. Python: unduh **Python 3.11 (64-bit)** dari python.org. Saat install centang **"Add python.exe to PATH"**.
2. PostgreSQL: unduh installer **PostgreSQL 16** (EDB) dari postgresql.org. Catat **password user `postgres`**,
   port tetap `5432`. Komponen *Stack Builder* tidak perlu.
3. Aktifkan mode UTF-8 Python (sekali saja, lalu **buka terminal baru**):
   ```powershell
   setx PYTHONUTF8 1
   ```
4. PowerShell memblokir skrip aktivasi venv? Jalankan sekali:
   `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`
</details>

<details><summary><b>macOS (Homebrew)</b></summary>

```bash
brew install python@3.11 postgresql@16
brew services start postgresql@16
```
User DB = user macOS Anda (tanpa password). Biarkan `LOCAL_DB_USER`/`LOCAL_DB_PASSWORD` kosong di `.env`.
</details>

<details><summary><b>Linux / WSL2 (Ubuntu 22.04 / 24.04)</b></summary>

```bash
sudo add-apt-repository -y ppa:deadsnakes/ppa
sudo apt update && sudo apt install -y python3.11 python3.11-venv postgresql postgresql-contrib
sudo service postgresql start
sudo -u postgres psql -c "ALTER USER postgres PASSWORD 'ganti_password_lokal';"
```
Di `.env` isi `LOCAL_DB_USER=postgres` dan `LOCAL_DB_PASSWORD=ganti_password_lokal`.
WSL2 di Windows: `wsl --install -d Ubuntu` (PowerShell admin), restart, lalu jalankan perintah di atas di Ubuntu.
</details>

## Langkah 2 — Ekstrak paket proyek

Ekstrak `MSIG_AI_DE_Praktikum_peserta.zip` dari trainer ke folder **tanpa spasi dan pendek**, misalnya
`C:\latihan\` atau `~/latihan/`, lalu masuk ke folder proyek:

```bash
cd MSIG_AI_DATA_ENGINEERING_END_TO_END_V2
```

## Langkah 3 — Virtualenv dan library

macOS / Linux / WSL2:
```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
python -m pip install -r requirements.txt -c requirements.lock.txt
python -m pip install -e .
```

Windows (PowerShell):
```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -U pip
python -m pip install -r requirements.txt -c requirements.lock.txt
python -m pip install -e .
```

`-c requirements.lock.txt` mengunci versi persis yang dipakai saat uji coba. Unduhan ±1,5 GB, jadi waktunya
5–15 menit tergantung internet. **Setiap kali membuka terminal baru, aktifkan venv lagi** (baris `activate`).

## Langkah 4 — Buat `.env`

```bash
cp .env.example .env          # Windows PowerShell: Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
```

Buka `.env` di editor, lalu isi:

| Variabel | Isi |
|---|---|
| `LOCAL_DB_NAME` | biarkan `msig_ai_de` |
| `LOCAL_DB_USER` / `LOCAL_DB_PASSWORD` | Windows & Linux: `postgres` + password Anda. macOS Homebrew: kosongkan |
| `PSEUDONYM_SALT` | tempel hasil perintah `token_hex` di atas |
| `GRAFANA_PG_PASSWORD`, `GRAFANA_ADMIN_PASSWORD`, `AIRFLOW_ADMIN_PASSWORD` | password lokal bebas, mis. hasil `token_hex(12)` |
| `LLM_MODE` | biarkan `OFFLINE_MOCK`. Ubah ke `REAL_API` hanya jika trainer membagikan key latihan |

`.env` berisi rahasia. **Jangan** dikirim ke chat, email, atau repository.

## Langkah 5 — Cek kesiapan

```bash
python 17_Praktikum/00_Persiapan/cek_lingkungan.py
```

Output yang diharapkan (contoh dari uji coba di macOS):
```
== Wajib (Jalur Inti) ==
✅ Python 3.11.x — 3.11.15
✅ Menjalankan dari virtualenv proyek — …/.venv
✅ Library terpasang — semua OK
✅ File .env ada — .env
✅ Variabel .env wajib terisi — OK
✅ Koneksi PostgreSQL — server 16.14 (Homebrew)
✅ PostgreSQL versi 14+ — 16.14 (Homebrew)
✅ User DB boleh membuat role (untuk least-privilege lab)
✅ Ruang disk ≥ 3 GB — 108.1 GB bebas
...
🎉 Laptop siap untuk Jalur Inti. Lanjut ke 17_Praktikum/M1_Fundamentals/LAB.md
```

Pesan seperti `DeprecationWarning`, `Upgrade to ydata-sdk`, atau `[PostHog] api_key is empty` **normal**. Itu
berasal dari library dan tidak memengaruhi hasil.

---

## Jalur Lengkap (opsional, macOS / Linux / WSL2)

| Tool | macOS | Ubuntu / WSL2 |
|---|---|---|
| Prometheus + promtool | `brew install prometheus` | `sudo apt install -y prometheus` lalu `sudo systemctl disable --now prometheus` (kita jalankan sendiri di port 9090) |
| Grafana | `brew install grafana` | ikuti repo apt resmi Grafana (grafana.com/docs → Install on Debian/Ubuntu), lalu **jangan** jalankan service-nya |
| Airflow 2.10.5 | `bash 09_Airflow_Orchestration/airflow.sh install` | sama |

Airflow dipasang di venv terpisah `.venv-airflow` (dependensinya sendiri), lalu:
```bash
bash 09_Airflow_Orchestration/airflow.sh init     # buat DB metadata airflow_meta + user admin
```
Airflow **tidak berjalan native di Windows**. Peserta Windows memakai WSL2 atau mengikuti demo trainer.

## Masalah umum

| Gejala | Penyebab / solusi |
|---|---|
| `python3.11: command not found` | Windows pakai `py -3.11`. Linux: install dari deadsnakes (Langkah 1) |
| `password authentication failed` | `LOCAL_DB_USER`/`LOCAL_DB_PASSWORD` di `.env` salah |
| `connection refused` port 5432 | PostgreSQL belum jalan: macOS `brew services start postgresql@16`, Linux `sudo service postgresql start`, Windows: Services → postgresql-x64-16 → Start |
| `UnicodeDecodeError` / `charmap` (Windows) | `setx PYTHONUTF8 1` lalu buka terminal baru |
| `ModuleNotFoundError: msig_de` | venv belum aktif, atau `pip install -e .` belum dijalankan |
| `User DB boleh membuat role` ❌ | pakai user superuser lokal (`postgres`) di `.env` |
