# 00 — Persiapan Laptop (lakukan SEBELUM hari pertama)
[← Panduan utama](../README.md) · [Modul berikutnya →](../M1_Fundamentals/LAB.md)

> **Estimasi waktu:** ±45 menit · **Hasil akhir:** laptop siap menjalankan **Jalur Inti**. Jalur Lengkap opsional.

| Kebutuhan | Versi | Catatan |
|---|---|---|
| Python | **3.11.x** | versi lain belum diuji |
| PostgreSQL | **16** (14+ boleh) | lokal, user yang boleh `CREATE ROLE` (mis. `postgres`) |
| Ruang disk | ≥ 3 GB | library ±1,5 GB + data sintetis |
| VS Code | terbaru | editor + terminal; lihat Langkah 6 |
| Akun AI | claude.ai (gratis cukup) | untuk Lab M2; Claude Code di VS Code opsional (berbayar) |
| Internet | saat install, dan saat memakai asisten AI | pipeline berjalan offline. Tanpa API key, LLM memakai mode `OFFLINE_MOCK` |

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

> **Perhatian:** `.env` berisi rahasia. **Jangan** dikirim ke chat, email, atau repository.

## Langkah 5 — Cek kesiapan

```bash
python 17_Praktikum/00_Persiapan/cek_lingkungan.py
```

> **Expected output:** contoh dari uji coba di macOS (versi dan ruang disk Anda akan berbeda):

```text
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

> **Catatan:** pesan seperti `DeprecationWarning`, `Upgrade to ydata-sdk`, atau `[PostHog] api_key is empty`
> **normal**. Itu berasal dari library dan tidak memengaruhi hasil.

## Langkah 6 — VS Code dan asisten AI (untuk Lab M2)

1. Download dan install **VS Code** (gratis) dari **https://code.visualstudio.com/download**:

   <details><summary><b>Windows</b></summary>

   Pilih **Windows → User Installer (x64)**. Saat install centang **"Add to PATH"** dan
   **"Add 'Open with Code' action"**. Buka terminal baru setelahnya.
   </details>

   <details><summary><b>macOS</b></summary>

   Pilih **Mac → Universal**, ekstrak, lalu seret **Visual Studio Code.app** ke folder **Applications**
   (atau `brew install --cask visual-studio-code`). Agar perintah `code` bisa dipakai di terminal: buka VS Code →
   `Cmd+Shift+P` → **Shell Command: Install 'code' command in PATH**.
   </details>

   <details><summary><b>Linux / WSL2</b></summary>

   Ubuntu: unduh paket **.deb** lalu `sudo apt install ./code_*.deb`. **WSL2:** install VS Code di **Windows**, lalu
   install extension **WSL** (Microsoft). Dari terminal Ubuntu, `code .` membuka proyek di VS Code Windows.
   </details>

   Cek: `code --version` di terminal menampilkan nomor versi.
2. Install extension **Python** (Microsoft): panel **Extensions** (`Cmd/Ctrl+Shift+X`) → cari "Python" → **Install**.
3. Buka proyek: **File → Open Folder…** → pilih folder `MSIG_AI_DATA_ENGINEERING_END_TO_END_V2`.
4. Pilih interpreter: `Cmd/Ctrl+Shift+P` → **Python: Select Interpreter** → pilih yang ada `.venv`.

Untuk asisten AI, pilih **salah satu**:

| Opsi | Biaya | Cukup untuk |
|---|---|---|
| **A. claude.ai di browser** (atau AI chat lain) | paket gratis cukup | seluruh praktikum M2 (alurnya salin-tempel prompt) |
| **B. Claude Code di VS Code** | butuh paket Claude berbayar atau API key Anthropic | opsional: AI bekerja langsung di folder proyek |

**Opsi A** tidak perlu disiapkan apa-apa. Cukup login ke claude.ai sebelum kelas.

**Opsi B — memasang Claude Code:**
1. Di VS Code buka panel **Extensions** (`Cmd/Ctrl+Shift+X`), cari **Claude Code** dengan publisher **Anthropic**, klik **Install**.
2. Buka panel Claude dari ikon Claude di editor/sidebar, lalu **login** dengan akun Claude Anda dan ikuti petunjuk di browser.
3. **Untuk Lab M2, buka folder AI yang terisolasi di window baru**, bukan root proyek:
   **File → Open Folder…** → `05_AI_Assisted_SQL/ai_workspace`, atau dari terminal:
   ```bash
   code 05_AI_Assisted_SQL/ai_workspace
   ```
   Claude Code memakai folder yang dibuka sebagai batas kerja dan membaca aturan dari
   `ai_workspace/.claude/settings.json`: dilarang membaca `.env`, `outputs/`, dan data sintetis, serta dilarang menjalankan
   `psql`/`python`/`curl`.

   > **Catatan:** aturan itu hanya berlaku bila folder `ai_workspace` yang dibuka sebagai working folder. Folder
   > kerja saja bukan security sandbox; pengaman utamanya adalah metadata tanpa data, tidak ada credential di folder
   > itu, dan GRANT database (dijelaskan di Lab M2).
4. Cek aturan aktif: di panel Claude ketik `/permissions`, lalu pastikan daftar *deny* muncul.

> **Perhatian:** untuk kedua opsi, jangan pernah menempel isi `.env`, password, atau hasil `SELECT *` data ke AI. Yang boleh
> ditempel hanya prompt dari `buat_prompt.py` (struktur tabel, sudah dicek bebas PII). SQL dari AI **selalu** diperiksa
> dengan `python 17_Praktikum/cek.py M2` sebelum dipercaya.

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
> **Catatan:** Airflow **tidak berjalan native di Windows**. Peserta Windows memakai WSL2 atau mengikuti demo trainer.

## Masalah umum

| Gejala | Penyebab / solusi |
|---|---|
| `python3.11: command not found` | Windows pakai `py -3.11`. Linux: install dari deadsnakes (Langkah 1) |
| `password authentication failed` | `LOCAL_DB_USER`/`LOCAL_DB_PASSWORD` di `.env` salah |
| `connection refused` port 5432 | PostgreSQL belum jalan: macOS `brew services start postgresql@16`, Linux `sudo service postgresql start`, Windows: Services → postgresql-x64-16 → Start |
| `UnicodeDecodeError` / `charmap` (Windows) | `setx PYTHONUTF8 1` lalu buka terminal baru |
| `ModuleNotFoundError: msig_de` | venv belum aktif, atau `pip install -e .` belum dijalankan |
| `User DB boleh membuat role` gagal | pakai user superuser lokal (`postgres`) di `.env` |

---

Setelah `cek_lingkungan.py` menampilkan "Laptop siap", lanjut ke [M1 — Data Engineering Fundamentals →](../M1_Fundamentals/LAB.md).
