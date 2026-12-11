# msig_de — peta modul

`msig_de` adalah library Python bersama untuk proyek ini. Script bernomor (step01, step05, step13, …),
DAG Airflow, test, dan aplikasi Streamlit meng-import dari sini, sehingga logika inti hanya ditulis sekali.

File sengaja dibiarkan datar (tanpa subfolder) karena banyak script dan materi yang merujuk path
`msig_de/<nama>.py`. Pengelompokan di bawah ini hanya untuk membantu membaca.

## Alur data

```
synthetic / simulator ──► source ──► etl ──► quality ──► warehouse
                                      │         │            │
                         schema_validation   gx_suite    risk (ENRICH)
                                                │
                       runtime · exporter · anomaly (DETECT) · incidents + llm (DIAGNOSE)

Diatur oleh: contracts (definisi tabel) · security (privasi) · config · db (role)
```

## 1. Fondasi — dipakai oleh semua modul lain

| File | Isi |
|---|---|
| `config.py` | Memuat `config.yaml` dan variabel environment; pilihan dataset (v1/v2/v3, small/medium/large) |
| `db.py` | Koneksi database (SQLAlchemy); `role_session` untuk berpindah ke role least-privilege seperti `msig_source_reader` |
| `contracts.py` | Data contract: definisi tabel, kolom, tipe, klasifikasi, urutan load. Satu sumber kebenaran |
| `logging_utils.py` | Log JSON terstruktur yang otomatis dibersihkan dari PII |
| `security.py` | Redaksi, masking, pseudonimisasi, filter prompt injection |

## 2. Data sumber — membuat data sintetis

| File | Isi |
|---|---|
| `synthetic.py` | Generator data asuransi sintetis yang reproducible (customers → policies → premiums → claims), termasuk label risiko dan ground truth khusus trainer |
| `simulator.py` | Menambah aktivitas baru ke schema `source`, seolah sistem operasional sedang berjalan |

## 3. Pipeline ETL — source → staging → warehouse (M1–M4)

| File | Isi |
|---|---|
| `etl.py` | Extract dari `source` → `staging.raw_*` → transformasi bertipe ke `staging.stg_*` |
| `schema_validation.py` | Deteksi schema drift terhadap data contract |
| `quality.py` | Aturan data quality, karantina, dan gate publikasi (M3) |
| `gx_suite.py` | Validasi batch dengan Great Expectations |
| `warehouse.py` | Publikasi star schema, refresh data mart, rekonsiliasi, watermark |
| `pipeline.py` | Pipeline utama + CLI yang dipanggil Airflow |
| `runtime.py` | Run registry, retry, timeout, metrik per task |

## 4. Monitoring — kesehatan pipeline (M4)

| File | Isi |
|---|---|
| `exporter.py` | Exporter Prometheus untuk telemetri pipeline |
| `anomaly.py` | Metrik per batch harian + detektor statistik |
| `anomaly_model.py` | **DETECT** — Isolation Forest, *unsupervised* (tanpa label), per batch harian |

## 5. AI — model dan LLM (M5)

| File | Isi |
|---|---|
| `risk.py` | **ENRICH** — classifier risiko klaim, *supervised* (label `special_investigation_flag`), per klaim. Hanya saran, tidak pernah menyetujui/menolak klaim |
| `llm.py` | **DIAGNOSE** — antarmuka LLM untuk diagnosis insiden, tidak terikat satu provider |
| `incidents.py` | Alur insiden: bukti tersanitasi → diagnosis LLM → review manusia → notifikasi |
| `model_registry.py` | Registry model (`governance.model_registry`) dan aktivasi terkontrol |
| `training_tasks.py` | Task untuk DAG training model yang terpisah |

## Dua model ML

| | `risk.py` (ENRICH) | `anomaly_model.py` (DETECT) |
|---|---|---|
| Tipe | Supervised | Unsupervised |
| Label saat training | `special_investigation_flag` | Tidak ada |
| Yang dinilai | Klaim | Batch data harian |
| Algoritma | Logistic Regression (vs Random Forest) | Isolation Forest |
| Ground truth `trainer_only/` | Hanya evaluasi | Hanya evaluasi |
