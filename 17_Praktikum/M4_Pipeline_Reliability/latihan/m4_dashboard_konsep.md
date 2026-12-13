# M4 — Monitoring Dashboard Concept (lembar kerja, Exercise M4.4)

Nama / kelompok: TODO

> Rancang dashboard untuk **tim on-call data engineering** klaim asuransi. Gunakan metrik yang benar-benar ada
> (lihat http://127.0.0.1:9108/metrics bila exporter hidup, atau `msig_de/exporter.py`) dan query SQL Exercise M4.2.
> Setiap bagian bertanda `TODO M4.4-xx`. Ganti semua `TODO` dengan jawaban Anda, termasuk penanda di judul bagian.
> Cek dari root proyek: `python 17_Praktikum/cek.py M4` (lulus bila tidak ada lagi penanda tugas di file ini).

## 1. Pertanyaan yang harus dijawab dashboard dalam < 30 detik (TODO M4.4-01)

Untuk tiap pertanyaan, sebut panel dan metrik/SQL-nya.

1. Apakah run terakhir sukses? → panel: TODO
2. Apakah data di warehouse masih segar? → panel: TODO
3. Apakah ada masalah kualitas data / quarantine yang naik? → panel: TODO
4. Apakah volume batch hari ini normal? → panel: TODO

## 2. Daftar panel (TODO M4.4-02)

Baris 1 sudah dicontohkan. Untuk tiap panel tentukan sumber (metrik Prometheus untuk angka terkini, atau SQL ke
`monitoring.*` untuk riwayat/tabel detail), visualisasi, ambang warna, dan siapa yang bertindak.

| # | Panel | Sumber (metrik Prometheus / SQL) | Visualisasi | Ambang (hijau/kuning/merah) | Siapa yang bertindak |
|---|---|---|---|---|---|
| 1 | Status run terakhir | `msig_pipeline_last_run_success` | Stat | 1 = hijau, 0 = merah | on-call DE |
| 2 | Umur watermark | TODO | TODO | TODO | TODO |
| 3 | Baris gagal DQ per severity | TODO | TODO | TODO | TODO |
| 4 | Volume klaim per hari + flag anomali | TODO | TODO | TODO | TODO |
| 5 | (bebas) | TODO | TODO | TODO | TODO |

## 3. Alert vs dashboard (TODO M4.4-03)

Mana yang harus jadi **alert** (membangunkan orang) dan mana yang cukup **dilihat di dashboard**? Jelaskan 1 contoh
masing-masing: TODO

## 4. Mencegah insiden, bukan hanya mendeteksi (TODO M4.4-04)

Sebutkan 2 kontrol di pipeline ini yang MENCEGAH data buruk sampai ke laporan bisnis: TODO
