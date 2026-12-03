# Catatan Trainer — Praktikum M1–M8

## 1. Menyiapkan paket untuk peserta

```bash
python 17_Praktikum/buat_paket_peserta.py                 # dist/MSIG_AI_DE_Praktikum_peserta.zip (tanpa kunci)
python 17_Praktikum/buat_paket_peserta.py --dengan-kunci  # dist/MSIG_AI_DE_Praktikum_trainer.zip
```
Paket **tidak** memuat: `.env`, venv, data hasil generate, `trainer_only/` (ground truth), runtime, outputs, evidence
trainer, artefak model, dan folder `kunci/` (khusus paket peserta). Paket ditolak bila pemindai menemukan pola secret
(`sk-or-v1-…`, `sk-ant-…`, `sb_secret_…`). Ukuran ±0,4 MB, 259 file.

Catatan: generator data juga menulis `02_Synthetic_Data/trainer_only/` di laptop peserta. Isinya sintetis, tetapi
sebaiknya tidak dibahas sebelum M3/M5 selesai, karena berisi label "jawaban" anomali/risiko.

## 2. Kunci jawaban

- LAB.md sudah memuat **kode untuk ditempel** dalam blok lipat (`<details>`), karena format pelatihan "copas lalu jalankan".
  Dorong peserta mencoba 5–10 menit dulu.
- `kunci/` berisi file lengkap, termasuk contoh isian lembar kerja (`m1_arsitektur.md`, `m4_dashboard_konsep.md`,
  `m6_governance_checklist.md`, `m7_lembar_kerja_kelompok.md`, `m8_kerangka_presentasi.md`).
- Periksa kunci di mesin trainer: `python 17_Praktikum/cek.py semua --kunci`.

## 3. Jadwal yang disarankan (2 hari)

| Hari | Sesi | Lab | Durasi |
|---|---|---|---|
| H-3 | email persiapan + `PERSIAPAN.md` | 00 | peserta ±45 mnt |
| 1 pagi | M1 Fundamentals | Langkah 1–6 + latihan | 90 mnt |
| 1 pagi | M2 AI-Assisted SQL | + asisten AI peserta | 90 mnt |
| 1 siang | M3 DQ & Anomaly | | 90 mnt |
| 1 sore | M4 Reliability | demo trainer Prometheus/Grafana untuk Jalur Inti | 60–75 mnt |
| 2 pagi | M5 AI Workflow | demo trainer Airflow untuk Jalur Inti | 90 mnt |
| 2 pagi | M6 Governance | | 60 mnt |
| 2 siang | M7 Workshop | kelompok | 120 mnt |
| 2 sore | M8 Presentasi | | 60 mnt |

## 4. Kebijakan LLM / API key

- Default peserta: `LLM_MODE=OFFLINE_MOCK`. Semua lab lulus tanpa API key, dan output mock selalu berlabel `[OFFLINE_MOCK]`.
- Untuk demo REAL_API, **jangan** bagikan key pribadi. Buat key latihan terpisah dengan **batas kredit**, bagikan hanya
  saat sesi, lalu cabut setelah kelas.
- Uji coba REAL_API (`qwen/qwen3.8-flash` via OpenRouter): prompt M2.2 menghasilkan SQL yang benar di percobaan pertama
  (±13 detik). Diagnosis M5 VALID di percobaan pertama (±49 detik).

## 5. Hasil verifikasi (2026-12-03)

Diverifikasi di **macOS** (Apple Silicon, Python 3.11.15, PostgreSQL 16.14) dengan cara yang sama seperti peserta:
paket ZIP diekstrak ke folder baru, venv baru (`pip install -r requirements.txt -c requirements.lock.txt` → versi
identik dengan lock), database baru `msig_lab`, lalu semua lab dijalankan berurutan.

| Modul | Hasil `cek.py` (setelah jawaban ditempel) | Catatan |
|---|---|---|
| 00 | `cek_lingkungan.py` 🎉 | |
| M1 | 11/11 | full load 20 dtk; rekonsiliasi 4/4 PASS; rerun 0 baris |
| M2 | 9/9 | termasuk SQL nyata dari Qwen yang cocok dengan referensi |
| M3 | 10/10 | rule peserta ikut dievaluasi pipeline (11 klaim) |
| M4 | 14/14 (termasuk Jalur Lengkap) | alert `PipelineRunFailed` firing < 40 dtk; rerun memulihkan |
| M5 | 17/17 termasuk DAG | DAG peserta dijalankan dengan `airflow dags test`: 20 task SUCCESS |
| M6 | 17/17 | jawaban "terlalu longgar" terbukti tertangkap |
| M7 | 10/10 · skenario A–G + V3 **39/39** | ±34 detik |
| M8 | 1/1 | |
| **Total** | **89/89** `cek.py semua`, 0 dilewati | jawaban peserta (copas) dan `--kunci` |
| Test suite | exit 0 (94 lulus, 1 skip) | di salinan uji |

**Belum diverifikasi:** instalasi dan eksekusi di **Windows** native dan **Linux/WSL2**. Instruksi sudah disiapkan
(perintah lintas OS lewat `python …`, `.env`, `jalankan_sql.py`, `PYTHONUTF8`, `airflow.sh` membaca password DB),
tetapi belum dijalankan di mesin tersebut. **Sangat disarankan: uji coba `PERSIAPAN.md` + Lab M1 di satu laptop
Windows peserta sebelum hari H.** Airflow UI (`airflow.sh start`) di salinan uji tidak dinyalakan agar tidak bentrok
dengan Airflow trainer. Jalur UI sudah tervalidasi sebelumnya lewat matrix 10/10 di proyek utama.

## 6. Perbaikan yang ditemukan saat verifikasi praktikum

| Temuan | Dampak | Perbaikan |
|---|---|---|
| Log JSON gagal ditulis bila data berisi angka ≥ 10 digit (nominal klaim) | baris log hilang (`--- Logging error ---`), pipeline tetap jalan | `msig_de/logging_utils.py`: sanitasi per nilai, JSON selalu valid |
| Qwen mengembalikan `supporting_evidence` sebagai array | diagnosis REAL_API sering jatuh ke fallback mock | prompt menyebut tipe string; validator menggabungkan list string |
| `step10` setelah rerun kosong menghasilkan checklist "n/a" | checklist M3 tidak informatif | opsi `--run-type FULL` |
| `step20` memakai path venv macOS & nama DB V2 tetap | gagal di Windows / bentrok DB | `sys.executable`; DB V2 = `<LOCAL_DB_NAME>_v2` |
| `observability.sh` dan `airflow.sh` khusus Homebrew & tanpa password | gagal di Linux/WSL | deteksi `GRAFANA_HOME`, password DB dari `.env`, `airflow.sh install` |

## 7. Reset dan pemulihan cepat di kelas

| Situasi | Perintah |
|---|---|
| DB peserta kacau | ulangi Lab M1 Langkah 2–4 (`--reset`), lalu M3 Langkah 3 dan M5 Langkah 1 untuk model |
| Batch terus BLOCKED | Lab M5 Langkah 5 (`perbaiki_upstream.sql`) |
| Peserta tertinggal | jalankan langkah wajib modul sebelumnya. Latihan copas bisa menyusul |
