# Lab M3 — Data Quality & Anomaly Detection

**Topik:** data profiling, aturan kualitas data, quality gate, deteksi anomali dengan statistik dan ML
**Output yang diharapkan:** *Data quality checklist*, yaitu `06_Data_Quality_Anomaly_Detection/outputs/dq/data_quality_checklist.md`
yang memuat **rule buatan Anda sendiri**
**Waktu:** ±90 menit · **Jalur:** Inti (semua OS)

## Tujuan

1. Membedakan **profiling** (menggambarkan data), **rules** (memutuskan valid/tidak), dan **anomali** (memicu investigasi).
2. Memahami kebijakan severity: `WARNING` dipublish dan dicatat, `ERROR` dikarantina, `CRITICAL` memblok batch.
3. Menambah rule DQ baru yang **benar-benar dievaluasi pipeline**.
4. Menulis detektor anomali **tanpa look-ahead**, lalu membandingkannya dengan Isolation Forest secara jujur.

Prasyarat: Lab M1 selesai.

---

## Langkah 1 — Profiling dengan YData

```bash
python 06_Data_Quality_Anomaly_Detection/step08_profile_data.py --mode minimal
python 06_Data_Quality_Anomaly_Detection/step08_profile_data.py --mode full --tables claims --sample 8000
```
Output yang diharapkan (±15 detik):
```
claims: claims_minimal.html (17230 rows, 2 alerts)
policies: policies_minimal.html (4200 rows, 3 alerts)
premium_payments: premium_payments_minimal.html (20000 rows, 2 alerts)
customers: customers_minimal.html (3316 rows, 4 alerts)
claims: claims_full.html (8000 rows, 2 alerts)
```
Buka `06_Data_Quality_Anomaly_Detection/outputs/profiling/claims_full.html` di browser. Kolom `RESTRICTED`
(nama, NIK, email, diagnosis) **sengaja tidak diprofil**. Profiling pun bisa membocorkan PII lewat nilai yang
paling sering muncul.

## Langkah 2 — Great Expectations + custom rules + quality gate

```bash
python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py --run-type FULL
```
```
"run_id": "full_20261202T230924_061b8e",
"gate": "PASS_WITH_WARNINGS",
"critical": [],
"quarantined": 2241,
"checklist": "outputs/dq/data_quality_checklist.md"
```
Buka `06_Data_Quality_Anomaly_Detection/outputs/dq/data_quality_checklist.md`. Cuplikan:
```
| CUS_DOB_VALID        | customers | ERROR   | QUARANTINE | date_of_birth not in future, age <= 100 | 10  | ❌ fail |
| CLM_AMOUNT_POSITIVE  | claims    | ERROR   | QUARANTINE | claimed_amount > 0                       | 52  | ❌ fail |
| CLM_DUPLICATE_CLAIM_NUMBER | claims | WARNING | DEDUP   | claim_number unique (resent records removed) | 153 | ❌ fail |
| CLM_AMOUNT_ABOVE_SA_WARN | claims | WARNING | RECORD    | claimed_amount > 1.1 x sum_assured       | 193 | ❌ fail |
```
**Konsep:** banyak rule gagal, tetapi gate tetap `PASS_WITH_WARNINGS`. Baris ERROR dikarantina satu per satu, dan
batch hanya diblok bila ada **CRITICAL**. ERROR otomatis naik menjadi CRITICAL bila tingkat gagalnya > 5% (dan
≥ 5 baris). Artinya masalahnya sistemik, bukan sekadar beberapa baris rusak. Ini dibuktikan di M5.

## Langkah 3 — Latih model anomali (Isolation Forest) dan bandingkan dengan statistik

```bash
python 06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py --activate
```
Ringkasan evaluasi pada **periode test** (hari-hari setelah 2026-03-01, belum pernah dilihat model):

| Detektor | Precision | Recall | F1 |
|---|---|---|---|
| Isolation Forest (ML) | 0.50 | 0.25 | **0.333** |
| moving-average z-score | 1.00 | 0.25 | 0.400 |
| robust seasonal (median + MAD per hari-minggu) | 0.80 | 1.00 | **0.889** |

**Jujur pada data:** di sini detektor statistik sederhana yang paham pola mingguan **mengalahkan** ML. AI bukan
otomatis lebih baik. Model disimpan di registry dengan hash SHA-256 dan diaktifkan secara terkontrol (`--activate`).

## Langkah 4 — Jalankan inference anomali

```bash
python 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py
```
```
"scored_dates": 547,
"rows_out": 1080,
"anomalies": [{"batch_date": "2025-02-05", "detector": "robust_seasonal", "score": 4.10}, ...]
```
Setiap anomali berstatus `PENDING_REVIEW`. Anomali **memicu investigasi**, tidak otomatis menolak data.

---

## Latihan M3.3 — Rule DQ baru masuk pipeline (copas)

**Kebutuhan bisnis:** unit klaim ingin tahu klaim yang **dilaporkan lebih dari 14 hari** setelah kejadian. Ini bukan
data salah, jadi severity-nya `WARNING` dan action-nya `RECORD` (tetap dipublish, tetapi dicatat).

File: `latihan/m3_rule_baru.py`. Lengkapi `check=` (fungsi yang mengembalikan `True` pada baris yang **gagal**).

<details><summary>▶ Kode untuk ditempel (ganti baris <code>check=...</code>)</summary>

```python
        # selisih hari; baris dengan tanggal NULL menghasilkan NaN → dianggap tidak gagal (rule lain menangani NULL)
        check=lambda d, r: (pd.to_datetime(d["submission_date"]) - pd.to_datetime(d["incident_date"])).dt.days > 14,
```
</details>

**Aktifkan rule di pipeline.** Tambahkan baris ini di akhir file `.env` (caranya sama di semua OS):
```
MSIG_EXTRA_RULES=17_Praktikum/M3_Data_Quality_Anomaly/latihan/m3_rule_baru.py
```
Lalu jalankan 1 hari bisnis baru dan buat ulang checklist untuk run terbaru:
```bash
python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1
python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py
```
Di checklist sekarang muncul rule Anda:
```
| CLM_LATE_REPORTING | claims | WARNING | RECORD | claim dilaporkan > 14 hari setelah incident_date | 11 | ❌ fail |
```
Gate run tersebut tetap `PASS_WITH_WARNINGS`, dan ke-11 klaim tetap masuk warehouse.

## Latihan M3.4 — Detektor anomali tanpa look-ahead (copas)

File: `latihan/m3_detektor.py`. Versi awal menghitung rata-rata dari **seluruh** data, termasuk hari-hari setelah
hari yang dinilai. Ini *look-ahead*: hasilnya terlihat bagus saat diuji, tetapi tidak mungkin terjadi di produksi.

<details><summary>▶ Kode untuk ditempel (ganti 2 baris <code>out["rata_rata"]</code> dan <code>out["std"]</code>)</summary>

```python
    sebelumnya = cnt.shift(1).rolling(window, min_periods=window)   # shift(1): hari ini TIDAK ikut baseline
    out["rata_rata"] = sebelumnya.mean()
    out["std"] = sebelumnya.std().replace(0, np.nan)                  # std 0 → tidak bisa dibagi
```
</details>

Cek semua latihan M3:
```bash
python 17_Praktikum/cek.py M3
```
Hasil uji coba setelah semua ditempel:
```
✅ Latihan M3.3: hasil rule benar pada data staging — gagal: 11 baris · seharusnya 11 (dari 78, run inc_..._bada5c)
✅ Latihan M3.3: rule ikut dievaluasi pipeline (monitoring.dq_results) — 1 baris hasil
✅ Latihan M3.4: hari anomali sesuai — Anda: 10 hari · seharusnya 10 hari
✅ Latihan M3.4: tanpa look-ahead (masa depan tidak memengaruhi masa lalu)
   hari anomali (z-score MA, window 7): 2025-03-17, 2025-05-18, 2025-08-11, ...
Ringkasan M3 Data Quality & Anomaly Detection: 10 lulus, 0 gagal, 0 dilewati
```
Pemeriksa menguji look-ahead dengan mengubah hari **terakhir** menjadi ekstrem. Hasil hari-hari sebelumnya tidak boleh
berubah.

## Output modul: Data quality checklist

Checklist Anda ada di `06_Data_Quality_Anomaly_Detection/outputs/dq/data_quality_checklist.md`. Untuk presentasi,
tandai 3 rule yang menurut Anda paling penting bagi bisnis, dan jelaskan alasan severity-nya.

## Diskusi

1. Kapan sebuah kondisi pantas menjadi `ERROR` (dikarantina), dan kapan cukup `WARNING`? Beri contoh dari klaim.
2. Kenapa ML kalah di sini? Data apa yang dibutuhkan agar Isolation Forest lebih berguna?
3. Siapa yang meninjau anomali `PENDING_REVIEW` di organisasi Anda, dan dalam berapa jam?

## Troubleshooting

| Gejala | Solusi |
|---|---|
| `rule ikut dievaluasi pipeline` ❌ | baris `MSIG_EXTRA_RULES=...` belum ada di `.env`, atau incremental belum dijalankan setelahnya |
| `Rule id ... sudah dipakai` | ganti `rule_id` agar unik |
| Checklist berisi "n/a (no rows)" | run terakhir tidak membawa data baru. Pakai `--run-type FULL` atau `--simulate 1` dulu |
