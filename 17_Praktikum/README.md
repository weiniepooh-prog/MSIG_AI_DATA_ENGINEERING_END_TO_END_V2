# Panduan Praktikum MSIG AI for Data Engineering

Mulai dari halaman ini. Setelah itu buka `LAB.md` modul yang sedang dikerjakan, dan ikuti urutannya.

> **Catatan:** Semua data, skenario, dan arsitektur bersifat **sintetis**. Tidak merepresentasikan sistem atau data
> MSIG Life.

## 1. Tentang Praktikum

**Tujuan.** Anda membangun dan mengoperasikan sebuah **Data Pipeline** klaim asuransi dari ujung ke ujung, lalu
menambahkan AI di tempat yang tepat: membantu menulis SQL, mendeteksi anomali, memberi skor risiko klaim, dan
mendiagnosis insiden, dengan manusia tetap memegang keputusan.

**Business scenario.** Sebuah perusahaan asuransi jiwa dan kesehatan mencatat nasabah, polis, jadwal premi,
pembayaran, dan klaim di sistem operasional. Tim data harus memindahkan data itu ke **Data Warehouse** setiap hari
dengan aman, memastikan kualitasnya, mendeteksi hal yang tidak biasa, dan tahu lebih dulu kalau pipeline bermasalah.

**Dataset.** Data sintetis dibuat oleh `02_Synthetic_Data/step01_generate_synthetic_data.py`. Riwayatnya
1 Jan 2025–30 Jun 2026. Setelah itu, setiap simulasi menambah satu "hari bisnis" baru (tabel
`source.simulation_clock`). Di dalamnya sengaja disisipkan masalah: duplikat, data tanpa induk, lonjakan volume,
dan pergeseran nominal bertahap (*drift*).

**Setelah pelatihan, Anda mampu:**

- Menjalankan full load dan **Incremental Loading** yang aman diulang (idempoten).
- Memakai AI untuk menulis SQL tanpa membocorkan data, lalu memverifikasi hasilnya.
- Menerapkan **Data Quality**, **Quality Gate**, dan **Anomaly Detection**.
- Memantau pipeline dengan **Metrics**, **Alert**, dan **Dashboard**.
- Menggunakan LLM untuk diagnosis insiden dengan **Human-in-the-Loop**.
- Menerapkan **Least Privilege**, **Masking**, dan **Redaction**.

## 2. End-to-End Architecture

```mermaid
flowchart LR
    SRC[(Source DB<br/>schema source)] -->|SQLAlchemy| EXT[incremental_extract<br/>+ Watermark]
    EXT --> SV[schema_validation<br/>Data Contract]
    SV --> STG[raw_staging + transform<br/>schema staging]
    STG --> DQ[profile + Great Expectations<br/>+ custom rules]
    DQ --> AN[batch_metrics +<br/>anomaly_inference]
    AN --> GATE{quality_gate}
    GATE -->|PASS / WARN| RISK[claim_risk_classification<br/>+ enrich]
    RISK --> DW[(warehouse_publish<br/>Data Warehouse + Data Mart)]
    DW --> REC[reconciliation] --> WM[commit_watermark]
    GATE -->|FAIL| QUAR[quarantine_batch] --> INC[create_incident] --> LLM[llm_diagnosis] --> HR[human_review]
    EXT & DQ & AN & GATE & DW & INC -.tulis.-> MON[(MonitoringDB<br/>schema monitoring)]
    MON --> EXP[Exporter :9108] --> PROM[Prometheus :9090] --> GRAF[Grafana :3000]
    MON -.SQL langsung.-> GRAF
```

Komponen di atas **tidak semuanya** task Airflow. Bedakan jenisnya:

| Jenis | Contoh di proyek ini | Kapan berjalan |
|---|---|---|
| One-time setup | `step01` generate data, `step02` schema + role, `step03` load source | Sekali di awal (atau saat reset) |
| Model training | `step11_train_anomaly_model.py`, `step13_train_claim_risk_model.py` | Sesekali: manual, atau DAG `msig_05_model_training` (mingguan, kandidat model tidak otomatis aktif) |
| Scheduled pipeline job | 19 task di `msig_de/pipeline.py`, dijalankan DAG `msig_04_main_ai_pipeline` | Terjadwal (harian), atau manual |
| Runtime inference | `anomaly_inference`, `claim_risk_classification` di dalam pipeline | Setiap kali pipeline berjalan |
| Always-running service | Exporter, Prometheus, Grafana, Airflow scheduler/webserver, Streamlit | Hidup terus di background |
| Manual human review | Keputusan atas anomali dan diagnosis LLM (Streamlit halaman 7 dan 9) | Saat ada antrean review |

Logika pipeline ada di paket `msig_de/`. Airflow hanya memanggil `python -m msig_de.pipeline task <task_id>`,
sehingga pipeline yang sama bisa dijalankan dari Python, Streamlit, atau Airflow.

## 3. Cara Menggunakan Praktikum

Setiap modul punya satu `LAB.md`, folder `latihan/` (file yang Anda kerjakan), dan pemeriksa otomatis.

1. Baca `LAB.md` modul dari atas.
2. Pahami tujuan dan konsep dasarnya.
3. Periksa prerequisite.
4. Buka file di folder `latihan/` yang disebut LAB.
5. Lengkapi bagian bertanda `TODO` (ada exercise ID, misalnya `TODO M4.2-01`).
6. Jalankan command yang diberikan, **dari root proyek**.
7. Amati dan pahami output-nya.
8. Jalankan validation: `python 17_Praktikum/cek.py M<nomor>`.
9. Jawab pertanyaan pemahaman.
10. Lanjut ke exercise berikutnya.

> **Catatan:** Folder `kunci/` adalah solusi referensi untuk trainer dan **tidak ada** di paket peserta. Kalau buntu,
> buka hint bertahap di LAB.md, lalu minta trainer menunjukkan solusinya.

**Arti hasil `cek.py`:** `✅` lulus · `❌` gagal (selalu disertai petunjuk) · `⏭️` dilewati (tidak berlaku di jalur
atau OS Anda). Pemeriksa membandingkan hasil Anda dengan perhitungan referensi dari data **Anda sendiri**, jadi
query tidak harus sama persis dengan solusi, yang penting hasilnya benar.

## 4. Persiapan Environment

Instalasi lengkap ada di [00_Persiapan/PERSIAPAN.md](00_Persiapan/PERSIAPAN.md). Ringkasnya:

1. **Buka proyek di VS Code:** File → Open Folder → pilih folder `MSIG_AI_DATA_ENGINEERING_END_TO_END_V2`.
2. **Buka terminal:** menu Terminal → New Terminal. Terminal otomatis berada di root proyek.
3. **Pastikan working directory:** prompt terminal harus diakhiri nama folder proyek, bukan `kunci` atau `latihan`.
4. **Aktifkan virtual environment** setiap membuka terminal baru:

   ```bash
   source .venv/bin/activate
   ```

   Windows PowerShell: `.venv\Scripts\Activate.ps1`.
5. **Periksa semuanya sekaligus** (Python, library, `.env` tanpa menampilkan isinya, koneksi PostgreSQL, tool opsional):

   ```bash
   python 17_Praktikum/00_Persiapan/cek_lingkungan.py
   ```

   > **Expected output:** baris terakhir `Laptop siap untuk Jalur Inti`.
6. **Dataset dan database** disiapkan di Lab M1 (generate data, buat schema, load source).

**Dua jalur:**

| | Jalur Inti (wajib, semua OS) | Jalur Lengkap (opsional) |
|---|---|---|
| Butuh | Python 3.11 + PostgreSQL 16 | + Prometheus, Grafana, Apache Airflow |
| OS | Windows, macOS, Linux | macOS, Linux, Windows lewat WSL2 |
| M4 | query monitoring, alert rule, konsep dashboard | + Prometheus/Grafana nyata, alert *firing* |
| M5 | pipeline + AI lewat Python, guardrail LLM | + DAG Airflow buatan sendiri |

Praktikum memakai mode **native** (program terpasang langsung di laptop). Service Jalur Lengkap dinyalakan dengan
`bash 13_Infrastructure/native/observability.sh start` dan `bash 09_Airflow_Orchestration/airflow.sh start`.
Repo juga punya konfigurasi Docker di `13_Infrastructure/docker/`, tetapi praktikum tidak memakainya.
**Jangan mencampur** mode native dan Docker di laptop yang sama, karena port-nya bentrok (5432, 9090, 3000, 8080).

**LLM.** Tanpa API key, LLM berjalan dalam mode `OFFLINE_MOCK` (aturan keyword, bukan LLM sungguhan), dan
seluruh praktikum tetap bisa diselesaikan. Untuk mode `REAL_API`, trainer akan membagikan key latihan pribadi.
Simpan hanya di `.env` dan jangan pernah ditempel ke chat.

## 5. Learning Roadmap

| Modul | Materi | Tujuan | Prerequisite | Hasil akhir | Estimasi |
|---|---|---|---|---|---|
| — | [Persiapan](00_Persiapan/PERSIAPAN.md) | Laptop siap | — | `cek_lingkungan.py` lulus | sebelum kelas |
| M1 | [Data Engineering Fundamentals](M1_Fundamentals/LAB.md) | Full load, incremental, idempotensi, streaming | Persiapan | Pipeline architecture overview | 90 menit |
| M2 | [AI-Assisted SQL Engineering](M2_AI_Assisted_SQL/LAB.md) | Menulis, me-review, dan mengoptimasi SQL dengan AI secara aman | M1 | Optimized SQL patterns | 90 menit |
| M3 | [Data Quality & Anomaly Detection](M3_Data_Quality_Anomaly/LAB.md) | Profiling, rule DQ, Quality Gate, detektor anomali | M1 | Data quality checklist | 90 menit |
| M4 | [Pipeline Reliability](M4_Pipeline_Reliability/LAB.md) | Monitoring, Alert, rerun aman | M1, M3 | Monitoring dashboard concept | 60–75 menit |
| M5 | [AI in Data Pipeline & Workflow](M5_AI_Pipeline_Workflow/LAB.md) | Risk scoring, diagnosis LLM, human review, DAG | M1, M3, M4 | AI-enhanced workflow | 90 menit |
| M6 | [AI Governance & Security](M6_Governance_Security/LAB.md) | Least Privilege, Masking, Redaction, audit | M1, M5 | Governance checklist | 60 menit |
| M7 | [End-to-End Workshop](M7_Workshop/LAB.md) | Simulasi insiden ujung ke ujung secara berkelompok | M1–M6 | Working prototype + evidence | 120 menit |
| M8 | [Presentation & Discussion](M8_Presentasi/LAB.md) | Presentasi berbasis bukti | M7 | Final presentation | 60 menit |

Alur belajarnya bersambung: M1 membangun pipeline, M2 memakai warehouse hasil M1, M3 menambah penjaga kualitas,
M4 memantau semuanya, M5 menambah AI, M6 memastikan semua itu aman, M7 menyatukannya dalam satu insiden, dan M8
mempresentasikan buktinya.

## 6. Progress Checklist

Centang sendiri setelah `cek.py` untuk modul itu lulus.

- [ ] Persiapan — `cek_lingkungan.py` lulus
- [ ] M1 — `python 17_Praktikum/cek.py M1`
- [ ] M2 — `python 17_Praktikum/cek.py M2`
- [ ] M3 — `python 17_Praktikum/cek.py M3`
- [ ] M4 — `python 17_Praktikum/cek.py M4`
- [ ] M5 — `python 17_Praktikum/cek.py M5`
- [ ] M6 — `python 17_Praktikum/cek.py M6`
- [ ] M7 — `python 17_Praktikum/cek.py M7`
- [ ] M8 — `python 17_Praktikum/cek.py M8`

Daftar exercise per modul ada di bagian **7. Urutan Latihan** pada setiap `LAB.md`.

## 7. Troubleshooting Umum

| Gejala | Penyebab | Cara memperbaiki |
|---|---|---|
| `can't open file '.../kunci/17_Praktikum/...'` | Command dijalankan dari dalam folder `kunci/` atau `latihan/` | Kembali ke root: `cd` ke folder proyek, lalu ulangi |
| Terminal menampilkan `quote>` dan menunggu | Ada tanda kutip `'` atau `"` yang tidak ditutup | Tekan `Ctrl+C`, ketik ulang command tanpa kutip nyasar |
| `ModuleNotFoundError: msig_de` | venv belum aktif, atau `pip install -e .` belum dijalankan | `source .venv/bin/activate`, lalu cek lagi |
| `password authentication failed` / `connection refused` | `.env` salah, atau PostgreSQL belum jalan | Lihat tabel "Masalah umum" di [PERSIAPAN.md](00_Persiapan/PERSIAPAN.md) |
| `permission denied for table ...` saat latihan SQL | Query memakai tabel atau kolom yang tidak diizinkan untuk role pemeriksa | Pakai hanya tabel yang disebut di komentar file latihan |
| Angka Anda berbeda dari contoh di LAB | Isi DB setiap peserta berbeda (urutan langkah, jumlah simulasi) | Normal. `cek.py` menghitung jawaban dari DB Anda sendiri |
| `cek.py` menampilkan `⏭️` | Bagian itu tidak berlaku di jalur atau OS Anda | Bukan error. Lanjutkan |
| Pesan `DeprecationWarning`, `[PostHog] api_key is empty` | Peringatan dari library | Abaikan, tidak memengaruhi hasil |

## 8. File Pendukung

| File | Fungsi |
|---|---|
| [cek.py](cek.py) | Pemeriksa otomatis: `python 17_Praktikum/cek.py M1` … `M8`, atau `semua` |
| [jalankan_sql.py](jalankan_sql.py) | Menjalankan file `.sql` ke DB praktikum (pengganti `psql`); tambah `--tampil` untuk melihat hasil SELECT |
| [_labkit.py](_labkit.py) | Utilitas internal untuk `cek.py` dan script lab (path, laporan, pembaca file). Tidak perlu dibuka |
| [00_Persiapan/cek_lingkungan.py](00_Persiapan/cek_lingkungan.py) | Cek kesiapan laptop |
| `<modul>/latihan/` | File yang Anda kerjakan |

**Konvensi command:** semua command dijalankan dari root proyek dengan venv aktif, sehingga `python` berarti Python
proyek di semua OS. Path ditulis dengan `/` (juga berlaku di PowerShell). Command bertanda **[Jalur Lengkap]**
memakai `bash` (macOS/Linux/WSL2).
