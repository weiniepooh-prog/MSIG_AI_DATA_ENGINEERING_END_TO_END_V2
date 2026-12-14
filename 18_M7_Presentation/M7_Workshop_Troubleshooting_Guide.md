# M7 — Workshop Troubleshooting Guide

**Sumber utama:** `16_Technical_Documentation/troubleshooting.md` (tabel operasional) dan `17_Praktikum/00_Persiapan/PERSIAPAN.md` (masalah umum). Panduan ini hanya mengurutkan entri yang relevan untuk sesi 90 menit dan menambahkan tangga fallback.

**Prinsip aman**
- Baca pesan error; jangan membuka atau menampilkan isi `.env`, kunci, atau connection string untuk "mengecek".
- Coba sekali, lalu panggil fasilitator. Jangan mengubah kode sumber aplikasi untuk "memperbaiki" error.
- Jangan menyambung ke produksi; jangan mengirim log/data ke layanan AI eksternal untuk diagnosis.
- Fallback selalu diberi label **RECORDED** — tidak pernah disebut "live".

## 1. Triage cepat (60 detik)
1. `python 17_Praktikum/00_Persiapan/cek_lingkungan.py` — mana yang ❌?
2. `python 17_Praktikum/cek.py semua` — modul mana yang belum siap?
3. Error di exercise LAB tertentu (M7.x) → cari di tabel §2.
4. Lebih dari 5 menit macet → tangga fallback §4.

## 2. Gejala → cek / solusi (operasional)
| Gejala | LAB | Cek / solusi aman | Sumber |
|---|---|---|---|
| `connection refused` / `could not connect to server` | semua | `pg_isready`; nyalakan layanan PostgreSQL (macOS: `brew services start postgresql@16`) | troubleshooting.md |
| `role "msig_..." does not exist` / permission denied | semua | fasilitator menjalankan `03_Database_Setup/step02_create_database_schema.py` | troubleshooting.md |
| `Required environment variable ... is not set` | semua | buat `.env` dari `.env.example` (fasilitator; nilai tidak ditampilkan) | troubleshooting.md |
| `PSEUDONYM_SALT is not set` | M7.9, app | generate salt sesuai `environment_setup.md` (fasilitator) | troubleshooting.md |
| `Refusing to commit watermark` | M7.3, M7.12 | publish/rekonsiliasi run itu belum SUCCESS — perbaiki penyebab, jalankan run baru; watermark lama tetap | troubleshooting.md |
| Gate FAIL berulang | M7.5, M7.12 | cacat data source belum diperbaiki; lihat agregat karantina, perbaiki upstream lalu rerun | troubleshooting.md |
| `SCHEMA_DRIFT` exit 2 saat load V3 | step20 V3 | perilaku yang diharapkan — bukan error | troubleshooting.md |
| Port 8080/9090/3000/9108/8501 terpakai | M7.7–M7.8, app | `lsof -iTCP:<port> -sTCP:LISTEN`; hentikan proses lama atau `observability.sh stop` / `airflow.sh stop` | troubleshooting.md |
| `Address already in use :8793` | M7.7 | log-server Airflow yatim; `airflow.sh stop` membersihkan 8080 & 8793 | troubleshooting.md |
| Dua pipeline run bersamaan memberi hasil aneh | M7.7 | jangan jalankan runner Python dan DAG bersamaan pada DB yang sama (`max_active_runs=1`) | troubleshooting.md |
| Task Airflow `queued` selamanya (macOS) | M7.7 | jalankan Airflow hanya lewat `airflow.sh` (hook fork sudah disediakan) | troubleshooting.md |
| Diagnosis LLM selalu `OFFLINE_MOCK_FALLBACK` | M7.9 | cek kunci/akses API (fasilitator); lanjutkan dengan OFFLINE_MOCK berlabel | troubleshooting.md |
| `[PostHog] analytics` / DeprecationWarning di log | semua | normal, abaikan | troubleshooting.md, PERSIAPAN.md |
| `~/airflow` muncul di home | M7.7 | selalu jalankan perintah Airflow lewat `airflow.sh` | troubleshooting.md |
| Halaman app "Query gagal / tabel belum tersedia" | app | jalankan step02 dan step04 | 12_Application/README.md |
| System Health & Tools (LAB hal. 11 lama) DOWN | M7.8 | start `observability.sh` / `airflow.sh` (full track) | 12_Application/README.md |
| Exit code 6 dari `step20_run_end_to_end.py` | M7.14 | ada expectation gagal — buka `scenario_<X>.json`, catat sebagai Failed/Partially passed dengan bukti | 11_End_To_End_Workshop/README.md |

## 2b. Masalah khusus LAB M7 (dari `17_Praktikum/M7_Workshop/LAB.md` → Troubleshooting; slide 34)
| Gejala | LAB | Cek / solusi aman |
|---|---|---|
| Prompt berubah jadi `quote>` | semua | tanda kutip tidak tertutup → Ctrl+C, tempel ulang |
| `ModuleNotFoundError: msig_de` / file tidak ditemukan | semua | terminal di `latihan/` atau `kunci/` → `cd` ke root proyek; aktifkan `.venv` |
| Skenario B tidak BLOCKED | M7.4 | rasio gagal < 5 % atau < 5 baris (acak) → ulangi M7.4 B, atau pakai `step20 --scenarios B` |
| `klaim_diperbaiki` = 0 | M7.11 | tidak ada klaim rusak di atas watermark → pastikan M7.4 B sudah dijalankan dan belum diperbaiki |
| Rerun tetap BLOCKED | M7.12 | perbaikan upstream belum dijalankan → M7.11 lalu ulangi M7.12 |
| step20 exit 6 | M7.14 | ada ekspektasi gagal → baca baris ✗ dan `actual` di `scenario_<X>.json` |
| B/D gagal "validated LLM diagnosis" | M7.9 | mode/key LLM bermasalah → `LLM_MODE=OFFLINE_MOCK` (fasilitator; jangan tampilkan `.env`) |
| Streamlit "Antrian kosong" | M7.10 | belum ada run B/D → kerjakan M7.4 |

## 3. Masalah khusus lingkungan
| Situasi | Penanganan |
|---|---|
| Windows tanpa WSL2 | Airflow tidak berjalan native → pakai runner Python (`step20`) atau bukti rekaman |
| Supabase | terblokir kredensial di proyek — gunakan PostgreSQL lokal |
| Docker/Kafka | tidak dijalankan di proyek — tidak dipakai di workshop |
| Laptop lambat | jalankan skenario B lebih awal (diagnosis REAL_API 1–2 menit; acuan trainer 73,5 s di B) |

## 4. Tangga fallback
| Tingkat | Pakai | Label di lembar kerja |
|---|---|---|
| 1 | Run live penuh (DAG/Grafana) | LIVE |
| 2 | Runner Python (`step20_run_end_to_end.py`) sebagai pengganti Airflow | LIVE (runner) |
| 3 | `OFFLINE_MOCK` untuk DIAGNOSE | LIVE · MOCK LLM |
| 4 | `15_Execution_Evidence/11_scenarios/scenario_<X>.json` rekaman trainer | RECORDED |
| 5 | Screenshot referensi (`15_Execution_Evidence/screenshots/`, `12_application/screenshots/`) | RECORDED (screenshot) |

Jangan tampilkan `prometheus_alerts.png` (memuat path lokal dengan nama pengguna).

## 5. Eskalasi
- Lebih dari 5 menit macet di satu exercise → fasilitator.
- Laptop tidak pulih → gabung kelompok lain; peran governance & evidence tetap berjalan dari bukti rekaman.
- Semua kejadian dicatat di lembar kerja bagian M7.11–M7.12 (perbaikan & rerun) sebagai pembelajaran, bukan disembunyikan.
