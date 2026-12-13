# 02 — Generator Data Asuransi Sintetis (Modul M1, M3, M7)

> Semua data **SINTETIS** untuk training. Tidak ada data nasabah asli.

## Tujuan
Menghasilkan dataset relasional asuransi yang **reproducible** (≥12 bulan: 2025-01-01 s/d 2026-06-30) dengan pola
musiman dan **masalah kualitas yang sengaja diinjeksi dan terdokumentasi**. Dataset ini menjadi input seluruh
pipeline (M1), bahan latihan data quality & anomaly detection (M3), dan skenario workshop end-to-end (M7).

## Prasyarat
- `.venv` sudah dibuat (`make setup`).
- `00_Project_Configuration/config.yaml` berisi seed, size, dan history window (sudah tersedia).
- **Tidak butuh database** — step01 hanya menulis file CSV.

Posisi dalam urutan bootstrap: **step01** (folder ini) → step02 → step03 (`03_Database_Setup`) → step04 (`04_...`)
→ step11 (`06_...`) → step13 (`08_AI_Integration`).

## Isi folder

| Path | Fungsi |
|---|---|
| `step01_generate_synthetic_data.py` | Generator (logika di `msig_de/synthetic.py`, deterministik per seed) |
| `output/<v>/<size>/source/*.csv` | 11 tabel source hasil generate (yang dimuat ke DB) |
| `output/<v>/<size>/manifest.json` | jumlah baris + sha256 per file |
| `trainer_only/<v>/<size>/` | **ground truth khusus trainer** — tidak untuk peserta |

**Versi dataset**

| Versi | Seed | Tujuan |
|---|---|---|
| V1 | 42 | guided learning |
| V2 | 2025 | capstone: schema sama, pola berbeda (health-heavy, Sumatra-heavy, puncak Q3, mix anomali lain) |
| V3 | 7 | eksplorasi: schema drift terkontrol (claims +`claim_channel`, `claimed_amount`→`claim_amount` teks "IDR 1,234,000", payments +`currency_code`, customers −`marital_status`, product line baru SHARIA_HEALTH) |

**Ukuran dataset**

| Size | Baris (V1) |
|---|---|
| small | 13,026 |
| medium | 130,760 |
| large | 1,308,338 |

## Cara menjalankan
Dari root proyek. Script ini dijalankan **manual / via `make`**, tidak dipanggil otomatis oleh pipeline.

```bash
# semua versi v1/v2/v3 × small/medium (large hanya bila diminta)
.venv/bin/python 02_Synthetic_Data/step01_generate_synthetic_data.py --all
# satu kombinasi saja (pilihan --version: v1|v2|v3, --size: small|medium|large)
.venv/bin/python 02_Synthetic_Data/step01_generate_synthetic_data.py --version v1 --size medium
# dataset besar untuk benchmark SQL (M2)
.venv/bin/python 02_Synthetic_Data/step01_generate_synthetic_data.py --version v1 --size large
```

Setara dengan target `make`:

```bash
make data          # = step01 --all
make data-large    # = step01 --version v1 --size large
```

Bila `--version/--size` tidak diberikan, dipakai env `DATASET_VERSION/DATASET_SIZE`, lalu default `config.yaml` (v1/medium).

## Output yang diharapkan
- `output/<v>/<size>/source/*.csv` (11 tabel: customers, products, agents, policies, beneficiaries,
  premium_schedules, premium_payments, claims, claim_assessments, claim_settlements, claim_investigation_outcomes)
  + `manifest.json` (rows, sha256).
- **Trainer-only**: `trainer_only/<v>/<size>/` — `injected_issues.csv`, `daily_anomaly_labels.csv`,
  `claim_risk_ground_truth.csv`, (V3) `schema_drift_manifest.csv`. Ground truth **tidak pernah** dimuat ke DB,
  tidak dipakai sebagai input model, dan tidak untuk peserta.
- Log terstruktur: `13_Infrastructure/runtime/logs/step01.jsonl`.

**Masalah yang diinjeksi**: missing value, duplicate (customer, claim resend, payment), format invalid (email/phone),
tanggal invalid (DOB masa depan, end<start, incident>submission), amount invalid (negatif/nol/>10× SA), orphan FK,
status invalid, product code salah, missing batch, late batch, volume spike/drop, amount shift, duplicate surge,
gradual drift. Label risiko probabilistik (tanpa leakage trivial). Semua timestamp dipotong di history_end (snapshot).

**Validasi** (determinism, V1≠V2, issues ada, V3 drift):

```bash
.venv/bin/python -m pytest 14_Testing/tests/test_unit_synthetic.py -q
```

## Istilah penting
- **Synthetic data** — data buatan yang meniru struktur & pola data asli tanpa berisi data orang sungguhan.
- **Seed / reproducible** — seed sama → output identik byte-per-byte (dicek lewat sha256 di `manifest.json`).
- **Injected issue** — cacat data yang sengaja dimasukkan agar bisa dideteksi oleh aturan DQ (folder 06).
- **Ground truth** — "kunci jawaban" (mana yang benar-benar cacat/anomali/berisiko); hanya untuk evaluasi trainer.
- **Schema drift** — perubahan struktur kolom antar versi (V3); loader di folder 03 akan menolaknya.
- **Seasonality** — pola berulang menurut waktu (mis. puncak klaim pada kuartal tertentu).
- **Leakage** — fitur yang "membocorkan" label sehingga model tampak bagus secara palsu.

## Troubleshooting
| Gejala | Solusi |
|---|---|
| `invalid choice` untuk `--version/--size` | gunakan `v1|v2|v3` dan `small|medium|large` |
| Generate `large` lama / disk penuh | `large` hanya perlu untuk benchmark M2; cukup `small/medium` untuk latihan |

Data dictionary: [../16_Technical_Documentation/data_dictionary.md](../16_Technical_Documentation/data_dictionary.md),
ERD: [../01_Architecture/erd.md](../01_Architecture/erd.md).

## Selanjutnya → `03_Database_Setup`
Buat schema database (step02) lalu muat CSV ini ke schema `source` (step03).
