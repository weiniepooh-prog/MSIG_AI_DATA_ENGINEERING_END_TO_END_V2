# Lab M7 — End-to-End Project (Workshop Kelompok)

**Topik:** membangun solusi sederhana dari skenario nyata
**Output yang diharapkan:** *Working prototype*, yaitu pipeline kelompok yang menjalankan satu skenario lengkap
**ditambah minimal satu modifikasi milik kelompok sendiri** (dari M3/M4/M5/M6), berikut buktinya
**Waktu:** ±120 menit · **Kelompok:** 3–5 orang, cukup **satu laptop yang menjalankan** (sebaiknya Jalur Lengkap bila ada)

## Alur kerja kelompok

```
1. Pilih skenario → 2. PREDIKSI dulu → 3. Jalankan → 4. Amati bukti → 5. Diagnosis (AI + manusia)
→ 6. Perbaikan & rerun aman → 7. Modifikasi milik kelompok → 8. Isi lembar kerja
```

## Pilihan skenario

| Skenario | Masalah bisnis | Yang akan Anda lihat | Ekspektasi |
|---|---|---|---|
| **A** batch normal | operasional harian | publish, watermark maju, rekonsiliasi PASS | 4 |
| **B** feed klaim rusak | klaim negatif & status asing dari sistem sumber | gate FAIL → quarantine → insiden → diagnosis LLM → human review → perbaikan upstream → rerun | 9 |
| **C** volume aneh | lonjakan klaim (116 vs baseline 29) & batch hilang (0 vs baseline 22) | anomali **diinvestigasi, tidak ditolak**; alert; review | 8 |
| **D** kegagalan teknis | timeout jaringan & publish gagal, log berisi *prompt injection* | retry otomatis; FAILED tanpa data setengah jadi; injeksi dinetralkan; rerun tanpa duplikat | 10 |
| **E** prioritas klaim | tim klaim ingin tahu klaim berisiko | skor risiko + versi model di warehouse (advisory) | 2 |
| **F** audit keamanan | auditor minta bukti kontrol akses | 36 checks, operasi ditolak, audit trail | 3 |
| **G** capstone | dataset V2 (pola berbeda) di database terpisah | pipeline **yang sama** memproses data baru tanpa diubah | 2 |

Rekomendasi: kelompok 1–2 ambil **B**, kelompok 3–4 ambil **D**, kelompok 5 ambil **C**. Kelompok yang cepat lanjut ke **G**.

---

## Langkah 1 — Prediksi (5 menit, JANGAN dilewati)

Buka `latihan/m7_lembar_kerja_kelompok.md`, isi bagian 1 dan 2 (**prediksi**) sebelum menjalankan apa pun.

## Langkah 2 — Jalankan skenario

```bash
python 11_End_To_End_Workshop/step20_run_end_to_end.py --scenarios B
```
Ganti `B` dengan skenario kelompok. Untuk **G** dan **V3**, buat datanya dulu:
```bash
python 02_Synthetic_Data/step01_generate_synthetic_data.py --version v2 --size medium
python 02_Synthetic_Data/step01_generate_synthetic_data.py --version v3 --size small
python 11_End_To_End_Workshop/step20_run_end_to_end.py --scenarios G V3
```
Hasil uji coba semua skenario di lingkungan bersih (total ±34 detik):
```
| Scenario | Expectations met | Seconds |
| A  | 4/4   | 2.4  |
| B  | 9/9   | 1.4  |
| C  | 8/8   | 1.8  |
| D  | 10/10 | 3.5  |
| E  | 2/2   | 0.0  |
| F  | 3/3   | 1.5  |
| G  | 2/2   | 22.9 |
| V3 | 1/1   | 0.4  |
```

## Langkah 3 — Amati bukti

| Di mana | Apa |
|---|---|
| `15_Execution_Evidence/11_scenarios/scenario_<X>.json` | setiap ekspektasi: `expectation`, `passed`, `actual` |
| `15_Execution_Evidence/11_scenarios/scenario_summary.md` | ringkasan semua skenario yang pernah dijalankan |
| Aplikasi demo Streamlit | `streamlit run 12_Application/app.py --server.port 8501 --server.address 127.0.0.1` → http://127.0.0.1:8501 (Runs, Data Quality, Anomalies, Incidents, Governance, …) |
| **[Jalur Lengkap]** Grafana / Prometheus | dashboard MSIG, halaman *Alerts* (B → `QualityGateFailed`, D → `PipelineRunFailed`) |
| **[Jalur Lengkap]** Airflow | *Trigger DAG w/ config* pada `msig_04_main_ai_pipeline` dengan `{"inject": "fatal:warehouse_publish"}` untuk melihat jalur `one_failed` di Graph view |

## Langkah 4 — Diagnosis dan keputusan manusia

- Skenario B/D: baca `llm_diagnosis` di JSON skenario (atau `python 08_AI_Integration/step17_analyze_incident.py`).
- Tandai mana **fakta** (`observed_evidence`) dan mana **hipotesis** (`possible_root_causes`). Apakah ada hipotesis keliru?
- Putuskan sebagai reviewer: *approve remediation / reject / investigasi lanjut*. Tulis alasannya di lembar kerja.

## Langkah 5 — Modifikasi milik kelompok (inti "prototype")

Pilih minimal satu, lalu tunjukkan buktinya:

| Modifikasi | Cara | Bukti |
|---|---|---|
| Rule DQ baru | rule kelompok sendiri di `m3_rule_baru.py` (mis. klaim `DEATH` tanpa `hospital_name` = INFO) | baris rule di `monitoring.dq_results` / checklist |
| Alert baru | expr baru di `praktikum_rules.yml` (mis. `msig_quarantine_records > 100`) | rule terlihat di Prometheus *Rules* |
| DAG kelompok | DAG M5 + 1 task tambahan (mis. `notify` setelah `finalize`) | Graph view / `dags test` sukses |
| Role baru | role `msig_lab_<nama>` dengan uji allow/deny | output `cek.py M6` versi kelompok |
| Prompt LLM (butuh API key dari trainer) | ubah `SYSTEM_PROMPT` di `msig_de/llm.py` agar isi diagnosis berbahasa Indonesia (nama key JSON tetap), lalu `python 08_AI_Integration/step17_analyze_incident.py --mode REAL_API` | `validation_status: VALID` dan isi berbahasa Indonesia |

## Langkah 6 — Cek

```bash
python 17_Praktikum/cek.py M7
```
```
✅ Minimal satu skenario dijalankan — scenario_B
✅ scenario_B: ekspektasi terpenuhi — 9/9
✅ Lembar kerja kelompok (m7_lembar_kerja_kelompok.md) — terisi
```

## Tips fasilitator

- Skenario dijalankan di atas kondisi database kelompok. Kalau ada yang "aneh", itu bahan diskusi, bukan kegagalan.
  Database bisa di-reset dengan Lab M1 Langkah 2–4.
- Dorong kelompok membandingkan prediksi dengan hasil. Bagian yang paling banyak pelajarannya adalah prediksi
  yang **meleset**.
