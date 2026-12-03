# M7 — Lembar Kerja Kelompok: End-to-End Workshop

Kelompok: TODO · Anggota: TODO · Skenario yang dipilih: TODO (B / C / D, atau G untuk capstone)

> Alur: **prediksi dulu → jalankan → amati bukti → diagnosis → perbaikan → rerun aman**.
> Hapus semua kata TODO setelah diisi. Cek: `python 17_Praktikum/cek.py M7`

## 1. Masalah bisnis

Dalam 2–3 kalimat: apa dampaknya bagi unit klaim / keuangan jika masalah di skenario ini lolos ke laporan? TODO

## 2. Prediksi SEBELUM menjalankan (jangan diubah setelah run!)

| Pertanyaan | Prediksi kami |
|---|---|
| Status run pertama (SUCCESS / BLOCKED / FAILED)? | TODO |
| Apakah watermark maju? | TODO |
| Apakah ada data yang masuk warehouse? | TODO |
| Alert / insiden apa yang muncul? | TODO |

## 3. Hasil aktual (dari `15_Execution_Evidence/11_scenarios/scenario_<X>.json` dan `scenario_summary.md`)

| Ekspektasi (dari file JSON) | Lulus? | Nilai aktual |
|---|---|---|
| TODO | TODO | TODO |
| TODO | TODO | TODO |
| TODO | TODO | TODO |

Apakah prediksi kelompok tepat? Apa yang mengejutkan? TODO

## 4. Diagnosis (peran AI + manusia)

- Ringkasan diagnosis LLM (atau OFFLINE_MOCK) — tulis `mode`-nya: TODO
- Apakah diagnosis LLM masuk akal? Bagian mana yang **hipotesis**, bukan fakta? TODO
- Keputusan human reviewer kelompok (approve / reject / perlu investigasi lanjut) + alasan: TODO

## 5. Perbaikan & rerun aman

- Perbaikan yang dilakukan (di skenario B: upstream fix; di D: rerun setelah error) : TODO
- Bukti rerun tidak menggandakan data (angka fact_claim vs distinct claim_number): TODO
- Bukti watermark baru maju setelah sukses: TODO

## 6. Prototipe kelompok (minimal 1 modifikasi milik sendiri)

Pilih minimal satu dan tunjukkan buktinya:
- [ ] rule DQ baru (M3) aktif dan muncul di `monitoring.dq_results`
- [ ] alert rule baru (M4) terbaca Prometheus
- [ ] DAG latihan (M5) berhasil dijalankan di Airflow
- [ ] role auditor (M6) dipakai untuk membaca hasil
- [ ] lainnya: ____

Modifikasi yang kami buat + bukti (path file / screenshot / output): TODO
