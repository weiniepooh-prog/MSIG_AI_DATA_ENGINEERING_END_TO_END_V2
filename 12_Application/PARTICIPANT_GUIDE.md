# Participant Guide — Streamlit Learning Dashboard

> Untuk peserta workshop. Semua data SYNTHETIC.

## 1. Menjalankan
```bash
.venv/bin/streamlit run 12_Application/app.py --server.port 8501 --server.address 127.0.0.1
```
Lalu buka `http://127.0.0.1:8501`. Anda otomatis berada di **Participant Mode**.

## 2. Cara belajar per modul (E · Workshop M1–M8)
1. Pilih modul.
2. Tab **🎯 Objective & konteks**: apa yang dipelajari dan posisinya dalam pipeline.
3. Tab **📁 Prasyarat & file**: file yang dibuka/diedit; baris **TODO** ditampilkan.
4. Tab **🧪 Urutan latihan**: langkah lengkap dari LAB.md (sama dengan file di repo).
5. Kerjakan di editor, lalu tab **✅ Validasi** → **▶ Jalankan** (sama dengan `python 17_Praktikum/cek.py <M>`).
6. Baca hasil: 🟢 SUCCESS (LULUS) / 🔴 FAILED (GAGAL, lengkap dengan petunjuk) / ⏭️ SKIPPED (tidak berlaku di jalur Anda).

Status hanya berasal dari checker. Belum dicek = ⚪ NOT RUN.

## 3. M2 (AI-Assisted SQL)
Buka **E · M2 AI-SQL Validation**. Tempel SQL dari AI ke `latihan/m2_sql_dari_ai.sql`, lalu klik **Jalankan**. SQL berjalan sebagai `msig_analyst` (read-only, timeout 15 detik). `permission denied` berarti AI memakai kolom/tabel yang tidak diizinkan. SQL Anda tidak harus sama dengan referensi; yang harus benar adalah **outputnya**. Tab ③ menunjukkan pemeriksaan tambahan (per product_line).

## 4. Memahami pipeline
- **A · Arsitektur Interaktif**: pilih node untuk melihat script, function, input, output, dan validasinya.
- **D · Step 5–13**: pilih **Run ID** untuk melihat output aktual run tersebut.
- **H · Run ID Traceability**: semua evidence satu run.

Label 🧾 = evidence historis run terpilih. 📍 = current state.

## 5. Arti status
⚪ NOT RUN · 🔵 RUNNING · 🟢 SUCCESS · 🔴 FAILED · 🟠 BLOCKED · ⏭️ SKIPPED · ❔ EVIDENCE NOT AVAILABLE

## 6. Yang tidak tersedia untuk peserta
Kunci jawaban, SQL referensi lengkap, dan aksi yang menulis database. Bila Anda memakai database lokal sendiri dan trainer mengizinkan, isi `MSIG_ALLOW_PARTICIPANT_WRITES=1` di `.env` untuk mengaktifkan form simulasi.
