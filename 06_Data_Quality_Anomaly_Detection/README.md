# 06 — Data Quality & Anomaly Detection (Modul M3)

> Semua data **SINTETIS** untuk training.

## Tujuan
Memisahkan tiga hal yang sering tercampur: **profiling** (mendeskripsikan data), **deterministic rules**
(memutuskan valid/tidak valid + quarantine + quality gate), dan **anomaly detection** (statistik + ML) yang hanya
memicu **investigasi, bukan penolakan**. Dengan pemisahan ini, data buruk diblokir secara eksplisit dan bisa
diaudit, sementara pola aneh tetap ditinjau manusia.

## Prasyarat
- PostgreSQL hidup dan `.env` terisi; step02 + step03 sudah dijalankan (lihat folder 03).
- **step04 (full load) sudah SUCCESS** — `staging.stg_*` dan `monitoring.batch_metrics` terisi. Semua script di
  folder ini membaca hasil run pipeline; tanpa step04 tidak ada data untuk diprofil/divalidasi/dilatih.
- step11 memakai ground truth trainer-only dari step01 (`02_Synthetic_Data/trainer_only/...`) **hanya untuk evaluasi**.
- **step11 dengan `--activate` sebelum step12**: step12 memakai model Isolation Forest yang berstatus ACTIVE.
  Tanpa model aktif, step12 hanya menulis detektor `robust_seasonal` dengan `model_version = NO_ACTIVE_MODEL`.

Urutan bootstrap: step01 → step02 → step03 → step04 → **step11** (folder ini, `make train`) → step13 (`08_AI_Integration`).
step08, step09, step10, step12 dijalankan kemudian sesuai kebutuhan latihan.

## Isi folder

| Script | Fungsi | Output |
|---|---|---|
| `step08_profile_data.py` | YData Profiling minimal/full (kolom RESTRICTED dikecualikan) | `outputs/profiling/<table>_<mode>.html`, `profile_summary_<mode>.json` |
| `step09_transform_data.py` | jalankan ulang transform raw → typed (casting, cleansing, dedup versi) untuk satu run | `staging.stg_*` untuk run tsb. + ringkasan JSON |
| `step10_validate_data_quality.py` | GX + 33 rules + quarantine + gate + checklist | `monitoring.dq_results`, `staging.quarantine`, `outputs/dq/dq_report_<run>.json`, `outputs/dq/data_quality_checklist.md` (official M3 output) |
| `step11_train_anomaly_model.py` | train/evaluate Isolation Forest + detektor statistik | `08_AI_Integration/models/batch_anomaly_iforest/<version>/`, `governance.model_registry`, `outputs/anomaly/` |
| `step12_detect_anomaly.py` | inference rutin (terpisah dari training) | `monitoring.anomaly_results` |
| `outputs/` | hasil profiling (`profiling/`), DQ (`dq/`), evaluasi anomaly (`anomaly/`) | — |

## Cara menjalankan
Dari root proyek. **Catatan penting**: transform, Great Expectations, quality gate, batch metrics, dan anomaly
inference sudah dijalankan **otomatis** di dalam pipeline step04/step05 (dan DAG Airflow). Script di folder ini
menjalankan tahap tersebut **secara terpisah** untuk belajar, debug, atau menghasilkan laporan (HTML/checklist).

**1) Profiling (step08)**
```bash
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step08_profile_data.py --mode minimal
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step08_profile_data.py --mode full --tables claims policies --sample 8000
```
Argumen: `--mode minimal|full` (default `minimal`), `--tables` (default `claims policies premium_payments customers`),
`--sample N` (default 20000). Target `make profile` menjalankan `--mode minimal` (4 tabel default) lalu
`--mode full --tables claims --sample 8000` — **hanya claims** untuk mode full. Untuk profil full `policies`
juga, jalankan perintah kedua di atas secara manual.

**2) Transform ulang satu run (step09)** — opsional. Pipeline sudah menjalankan task `transform` otomatis, jadi
step09 dipakai untuk: (a) mendemokan casting/cleansing (trim/upper/synonym mapping/normalisasi telepon) dan
dedup versi dalam batch secara terpisah, atau (b) debug — mis. setelah mengubah aturan cleansing di
`msig_de/etl.py`, transform ulang run yang sama lalu validasi ulang.
```bash
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step09_transform_data.py --run-id <RUN_ID>
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step09_transform_data.py      # tanpa --run-id = run terbaru
```
Butuh `staging.raw_*` milik run tersebut (dibuat oleh step04/05 atau Airflow). Aman diulang: `staging.stg_*`
untuk run itu dihapus lalu ditulis ulang. Setelah step09, jalankan step10 untuk run yang sama (dan, bila perlu,
`04_Data_Engineering_Fundamentals/step16_publish_warehouse.py --run-id <RUN_ID>` untuk publish ulang).

**3) Validasi DQ (step10)** — `make dq`
```bash
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py                     # run terbaru
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py --run-type FULL     # run FULL terbaru
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py --run-id <RUN_ID>
```

**4) Training model anomaly (step11)** — `make train` (juga melatih model risk step13 di folder 08)
```bash
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py --activate
```
Tanpa `--activate`, versi baru hanya didaftarkan di registry tanpa menggantikan model ACTIVE (controlled activation).

**5) Deteksi anomaly (step12)** — `make detect`
```bash
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py                       # semua batch
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py --dates 2026-07-03     # tanggal tertentu
```
Argumen: `--dates YYYY-MM-DD ...` (default semua batch), `--run-id` (untuk traceability).

## Output yang diharapkan
- Profiling: `outputs/profiling/claims_minimal.html`, `claims_full.html`, …, `profile_summary_minimal.json`,
  `profile_summary_full.json` — tanpa kolom identitas langsung (RESTRICTED dikecualikan).
- DQ: `outputs/dq/data_quality_checklist.md` berisi `Run: <run_id> — gate decision: PASS | PASS_WITH_WARNINGS | FAIL`
  + tabel rule (severity, action, failed rows, result); detail di `monitoring.dq_results`.
- Anomaly: **robust seasonal F1 test 0.889 vs Isolation Forest 0.333 (V1)**. Anomali → investigasi, bukan penolakan.
  Model tersimpan di `08_AI_Integration/models/batch_anomaly_iforest/<version>/` (`model.joblib` + `metadata.json`),
  evaluasi di `outputs/anomaly/anomaly_model_evaluation.json`, `anomaly_training_scores.csv`, `anomaly_detection_plot.png`.
- step12: ringkasan JSON batch yang ter-flag; baris di `monitoring.anomaly_results` (score, flag, model_version,
  detection timestamp, review status).

**Catatan**: `outputs/anomaly/anomaly_model_evaluation.json` mencerminkan training **terakhir** (bisa V2/DAG 5);
evidence V1: `15_Execution_Evidence/06_dq_anomaly/`.

## Istilah penting
- **Profiling** — deskripsi statistik data (completeness, uniqueness, distribusi, korelasi). Nilai aneh ≠ otomatis invalid.
- **Deterministic rule** — aturan pasti (mis. amount tidak boleh negatif) dengan severity INFO/WARNING/ERROR/CRITICAL.
- **Great Expectations (GX)** — library validasi level batch (expectation suite).
- **Quarantine** — baris yang gagal rule dipisahkan ke `staging.quarantine`, tidak dipublish.
- **Quality gate** — keputusan PASS / PASS_WITH_WARNINGS / FAIL; FAIL memblokir publish ke warehouse.
- **Batch metrics** — metrik harian per batch (volume, amount, duplikat…) di `monitoring.batch_metrics`; input model anomaly.
- **Isolation Forest** — model ML unsupervised yang mengisolasi titik "aneh".
- **Robust seasonal detector** — detektor statistik yang memperhitungkan pola musiman (median/MAD), lebih tahan outlier.
- **Precision / recall / F1** — metrik evaluasi deteksi terhadap ground truth trainer-only.
- **Model registry / ACTIVE** — daftar versi model di `governance.model_registry`; hanya satu versi ACTIVE yang dipakai inference.

## Troubleshooting
| Gejala | Solusi |
|---|---|
| Tidak ada run / data kosong saat step08–10 | jalankan step04 (full load) dulu |
| step12 menulis `NO_ACTIVE_MODEL` | jalankan `step11_train_anomaly_model.py --activate` |
| Gate FAIL berulang | cacat data di source belum diperbaiki; lihat `staging.quarantine`, perbaiki upstream lalu rerun |
| Hasil evaluasi berbeda dari evidence V1 | file evaluasi menyimpan training terakhir (mungkin V2) — bandingkan dengan `15_Execution_Evidence/06_dq_anomaly/` |

Detail: [../16_Technical_Documentation/data_quality_and_anomaly.md](../16_Technical_Documentation/data_quality_and_anomaly.md).
Error lain: [../16_Technical_Documentation/troubleshooting.md](../16_Technical_Documentation/troubleshooting.md).

## Selanjutnya → `07_Pipeline_Reliability`
