# Trainer Guide — Streamlit Learning Dashboard

> Untuk trainer MSIG AI for Data Engineering. Semua data SYNTHETIC.

## 1. Mengaktifkan Trainer Mode
Pilih **salah satu** cara:

| Situasi | Cara | Keamanan |
|---|---|---|
| Laptop trainer, satu pengguna | Isi `MSIG_TRAINER_LOCAL=1` di `.env`, jalankan Streamlit di `127.0.0.1` (default `.streamlit/config.toml`) | Hanya berlaku bila server terikat ke loopback; otomatis ditolak bila tidak |
| Satu instance dipakai bersama peserta | Jalankan `.venv/bin/python 12_Application/make_trainer_hash.py`, tempel baris output (berkutip tunggal) ke `.env` sebagai `MSIG_TRAINER_PASSWORD_HASH` | Login password di sidebar; status disimpan di sisi server per sesi; maksimal 5 percobaan per sesi |
| Peserta di laptop masing-masing | Bagikan paket peserta (`python 17_Praktikum/buat_paket_peserta.py`) | `kunci/`, `CATATAN_TRAINER.md`, `trainer_only/` tidak ikut sama sekali |

Restart Streamlit setelah mengubah `.env`. Di sidebar: **Masuk Trainer Mode**. Gunakan **Preview Participant** untuk melihat tampilan peserta (hanya tampilan, bukan kontrol keamanan).

## 2. Apa yang terbuka di Trainer Mode
- **E · Workshop**: tab 🧑‍🏫 Trainer berisi file `kunci/`, checker terhadap `kunci/` (`cek.py <M> --kunci`), dan `CATATAN_TRAINER.md`.
- **E · M2 SQL Validation**: pilihan sumber SQL `kunci/`, teks SQL referensi independen, SQL benar dan referensi setiap pasangan wrong-vs-correct.
- **C · Training**: metrics lengkap, termasuk evaluasi terhadap ground truth `trainer_only`, plus plot anomali.
- **H · Kontrol Eksekusi** (dengan checkbox konfirmasi): pipeline INCREMENTAL, governance checks (step19), skenario M7 A–F (B dan D = failure injection).
- Tombol tulis di halaman lama (Operasi, Pipeline, Skenario, review anomali/incident).

## 3. Alur demo yang disarankan
1. **A · Arsitektur Interaktif**: Lifecycle 1 (logical vs actual), Lifecycle 2 (dua model), Lifecycle 3 (pilih Run ID, lalu pilih node `quality_gate`).
2. **B · Step 1–4**: config aktif, contract → DDL, catalog DB, row count.
3. **D · Step 5–13**: pilih run FULL, lalu run INCREMENTAL; bandingkan watermark pending dan committed.
4. **H · Kontrol Eksekusi → Skenario B**: gate FAIL → **F · Step 14** (incident → diagnosis → human review) → **F · Incident & Human Review** untuk approve/reject.
5. **E · M2**: jalankan SQL peserta → bandingkan → tab ③ untuk menunjukkan batasan checker (SQL tukar grup tetap LULUS di cek dasar).

## 4. Yang sengaja TIDAK ada tombolnya
Jalankan di terminal, dengan persetujuan:
- reset DB (`make db`);
- retraining/aktivasi model (`make train`);
- start/stop observability/Airflow;
- retensi `--apply`;
- skenario G/V3.

## 5. Troubleshooting
| Gejala | Solusi |
|---|---|
| "Trainer Mode tidak tersedia" | `.env` belum berisi `MSIG_TRAINER_LOCAL=1` / `MSIG_TRAINER_PASSWORD_HASH`, atau server tidak di 127.0.0.1 |
| Tombol eksekusi abu-abu, ada status RUNNING | Grup lock sedang dipakai sesi lain; tunggu. Lock basi (proses mati) dibersihkan otomatis |
| BLOCKED "Pipeline lain masih RUNNING" | Ada `monitoring.pipeline_runs` berstatus RUNNING kurang dari 3 jam (mis. Airflow). Tunggu sampai selesai |
| Status modul NOT RUN | Checker belum dijalankan dari Streamlit; klik ▶ di tab Validasi |
| Riwayat eksekusi | `13_Infrastructure/runtime/app/exec_history.jsonl` (output tersanitasi) |
