# M4 — Monitoring Dashboard Concept (lembar kerja)

Nama / kelompok: TODO

> Rancang dashboard untuk **tim on-call data engineering** klaim asuransi. Gunakan metrik yang benar-benar ada
> (lihat http://localhost:9108/metrics atau output Langkah 3) dan query SQL Latihan M4.2.
> Hapus semua kata TODO setelah diisi. Cek: `python 17_Praktikum/cek.py M4`.

## 1. Pertanyaan yang harus dijawab dashboard dalam < 30 detik

1. Apakah run terakhir sukses? → panel: TODO
2. Apakah data di warehouse masih segar? → panel: TODO
3. Apakah ada masalah kualitas data / quarantine yang naik? → panel: TODO
4. Apakah volume batch hari ini normal? → panel: TODO

## 2. Daftar panel

| # | Panel | Sumber (metrik Prometheus / SQL) | Visualisasi | Ambang (hijau/kuning/merah) | Siapa yang bertindak |
|---|---|---|---|---|---|
| 1 | Status run terakhir | `msig_pipeline_last_run_success` | Stat | 1 = hijau, 0 = merah | on-call DE |
| 2 | Umur watermark | TODO | TODO | TODO | TODO |
| 3 | Baris gagal DQ per severity | TODO | TODO | TODO | TODO |
| 4 | Volume klaim per hari + flag anomali | TODO | TODO | TODO | TODO |
| 5 | (bebas) | TODO | TODO | TODO | TODO |

## 3. Alert vs dashboard

Mana yang harus jadi **alert** (membangunkan orang) dan mana yang cukup **dilihat di dashboard**? Jelaskan 1 contoh
masing-masing: TODO

## 4. Mencegah insiden (bukan hanya mendeteksi)

Sebutkan 2 kontrol di pipeline ini yang MENCEGAH data buruk sampai ke laporan bisnis: TODO
