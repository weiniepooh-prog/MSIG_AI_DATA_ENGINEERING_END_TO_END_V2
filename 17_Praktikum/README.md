# Praktikum — AI for Data Engineering (MSIG Life × MAXY Academy)

Panduan praktikum **modul per modul** (M1–M8) di atas proyek ini. Peserta menjalankan pipeline nyata langkah demi
langkah, **menyalin-tempel (copas)** potongan kode inti ke file latihan, lalu memeriksa hasilnya sendiri dengan
satu perintah.

> ⚠️ Semua data, skenario, dan arsitektur **sintetis**. Tidak merepresentasikan sistem atau data MSIG Life.

## Cara kerja setiap lab

```
LAB.md (baca & copas perintah)  →  latihan/ (tempel kode di bagian TODO)  →  python 17_Praktikum/cek.py M<n>
```

1. Buka `M<n>_.../LAB.md` dan ikuti langkahnya **berurutan**. Setiap perintah bisa langsung di-copas.
2. Setiap lab punya bagian **Latihan**. Coba kerjakan dulu sendiri di file `latihan/`. Jika waktu habis, buka blok
   "▶ Kode untuk ditempel" di LAB.md, salin, lalu tempel menggantikan bagian `TODO`.
3. Jalankan pemeriksa: `python 17_Praktikum/cek.py M1`. Hasilnya ✅ lulus, ❌ gagal (selalu dengan petunjuk), atau
   ⏭️ dilewati (tidak berlaku di jalur/OS Anda).
4. Output yang ditulis di LAB.md adalah output **asli** dari uji coba di lingkungan bersih. Angka Anda bisa sedikit
   berbeda bila urutan langkah berbeda. Pemeriksa menghitung jawaban yang benar dari data **Anda sendiri**.

## Dua jalur (laptop campuran Windows / macOS / Linux)

| | **Jalur Inti** (wajib, semua OS) | **Jalur Lengkap** (opsional) |
|---|---|---|
| Butuh | Python 3.11 + PostgreSQL 16 | + Prometheus, Grafana, Apache Airflow |
| OS | Windows, macOS, Linux | macOS, Linux, **Windows lewat WSL2** |
| M1–M3, M6–M8 | penuh | penuh |
| M4 Reliability | query monitoring, alert rule, konsep dashboard | + Prometheus/Grafana nyata, alert *firing* |
| M5 AI workflow | pipeline + AI dijalankan lewat Python, guardrail LLM | + DAG Airflow buatan sendiri |

Peserta Jalur Inti tetap melihat Prometheus/Grafana/Airflow lewat **demo trainer** di M4/M5.

## Peta modul

| Modul | Lab | Yang dikerjakan peserta | Output yang diharapkan | Waktu |
|---|---|---|---|---|
| — | [00_Persiapan](00_Persiapan/PERSIAPAN.md) | install, `.env`, `cek_lingkungan.py` | laptop siap | sebelum kelas |
| M1 | [Data Engineering Fundamentals](M1_Fundamentals/LAB.md) | generate data → full load → incremental + rerun → streaming; latihan **composite watermark** | **Pipeline architecture overview** (`m1_arsitektur.md`) | 90 mnt |
| M2 | [AI-Assisted SQL Engineering](M2_AI_Assisted_SQL/LAB.md) | metadata aman → prompt AI → review SQL AI; perbaiki 3 SQL salah; optimasi index | **Optimized SQL patterns** | 90 mnt |
| M3 | [Data Quality & Anomaly Detection](M3_Data_Quality_Anomaly/LAB.md) | YData profiling, GX + rules, quality gate; **rule DQ baru** masuk pipeline; detektor anomali | **Data quality checklist** | 90 mnt |
| M4 | [Pipeline Reliability](M4_Pipeline_Reliability/LAB.md) | query monitoring, **alert rule** Prometheus, picu kegagalan → alert → rerun aman | **Monitoring dashboard concept** | 60–75 mnt |
| M5 | [AI in Data Pipeline & Workflow](M5_AI_Pipeline_Workflow/LAB.md) | Detect/Enrich/Diagnose; gate FAIL → insiden → diagnosis LLM → human review → perbaikan; **guardrail LLM**; **DAG** | **AI-enhanced workflow** | 90 mnt |
| M6 | [AI Governance & Security](M6_Governance_Security/LAB.md) | 36 governance checks, **role least-privilege**, masking & redaksi, backup | **Governance checklist** | 60 mnt |
| M7 | [End-to-End Workshop](M7_Workshop/LAB.md) | kelompok: skenario A–G, prediksi → jalankan → diagnosis → perbaikan + 1 modifikasi sendiri | **Working prototype** | 120 mnt |
| M8 | [Presentation & Discussion](M8_Presentasi/LAB.md) | presentasi 7 menit + diskusi, berbasis bukti | **Final presentation** | 60 mnt |

## Konvensi perintah

- Semua perintah dijalankan dari **root proyek** dengan **venv aktif**, jadi `python` = Python proyek di semua OS.
- Path ditulis dengan `/`. Python menerima `/` juga di Windows (PowerShell / CMD).
- Pengaturan yang biasanya berupa *environment variable* ditaruh di file `.env`, supaya caranya sama di semua OS.
- Perintah bertanda **[Jalur Lengkap]** memakai `bash` (macOS/Linux/WSL2).

## File penting

| File | Fungsi |
|---|---|
| `17_Praktikum/cek.py` | pemeriksa otomatis per modul (`M1` … `M8`, atau `semua`) |
| `17_Praktikum/jalankan_sql.py` | menjalankan file `.sql` ke DB praktikum (pengganti `psql`, jalan di Windows) |
| `17_Praktikum/00_Persiapan/cek_lingkungan.py` | cek kesiapan laptop |
| `17_Praktikum/<modul>/latihan/` | file yang Anda edit |
| `17_Praktikum/CATATAN_TRAINER.md` | (trainer) paket peserta, kunci, waktu, hasil verifikasi |
