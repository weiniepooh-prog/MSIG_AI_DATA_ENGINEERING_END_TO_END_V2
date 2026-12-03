# M7 — Presentation QA

Deck: `M7_End_To_End_Project_Workshop_MSIG.pptx` · 25 slide (24 CORE + 1 referensi opsional) · total 90 menit · LAYOUT_WIDE 13,33 × 7,5 in.

## 1. Technical QA
| Cek | Hasil |
|---|---|
| `validate.py` (skema, relasi, content type) | PASSED |
| Struktur | theme + layout master + 8 section (Understand, Design, Prepare, Build & Execute, Orchestrate & Monitor, Test & Validate, Demonstrate, References) |
| Speaker notes | 25/25 slide berisi notes Bahasa Indonesia (tujuan, penjelasan, koneksi modul, aksi peserta/trainer, output, checkpoint, masalah umum, durasi, transisi) |
| Editabilitas | semua diagram (arsitektur, DAG, loop, alur) adalah shape asli PowerPoint; screenshot hanya sebagai referensi |
| Render | semua 25 slide dirender (LibreOffice → PDF → JPG) dan diperiksa visual |

## 2. Execution QA (fakta vs proyek)
| Item | Diverifikasi terhadap |
|---|---|
| Semua perintah di slide | README/LAB proyek dan inventaris modul M1–M6 (tidak ada perintah baru) |
| `--run-type FULL` pada step10 | inventaris M3 |
| Kolom `fact_claim` (claim_risk_score, claim_risk_category, risk_model_version, risk_inference_timestamp) | `03_Database_Setup/sql/` (diperbaiki saat QA; sebelumnya nama kolom ditebak) |
| Kolom `monitoring.anomaly_results` (detector, anomaly_score, is_anomaly, review_status) | `05_monitoring_tables.sql` |
| Expectation & angka skenario A–V3 (39/39, waktu, jumlah baris) | `15_Execution_Evidence/11_scenarios/scenario_*.json` |
| Nama task DAG & jalur PASS/FAIL/one_failed | `dag_04_main_ai_pipeline.py` (inventaris) |
| 12 halaman app & kontrol keamanan | `12_Application/README.md` |
| Troubleshooting | `16_Technical_Documentation/troubleshooting.md` |

Dihapus saat QA: contoh baris klaim "sebelum/sesudah" dengan nilai skor rekaan (diganti tabel struktur kolom); screenshot Airflow kecil yang menutupi lane DAG (dirujuk di notes).

## 3. Instructional QA
| Cek | Hasil |
|---|---|
| Tujuh tahap UNDERSTAND → DEMONSTRATE | ada, berurutan, berlabel di setiap slide |
| Slide langkah memakai Objective / Input / Action / Expected / Validation | slide 10–15 (strip); 16–18 setara (perintah + checkpoint + takeaway) |
| Prediksi sebelum run | slide 9, 20; worksheet §2 |
| Pembedaan referensi trainer vs hasil kelompok | slide 20 (kolom "Your group"), 21 (AC-REF), badge TRAINER REFERENCE pada screenshot |
| Kejujuran AI | mock ≠ penalaran LLM (15); advisory (14); Isolation Forest tidak mem-flag C (13); task SUCCESS ≠ keputusan PASS (12) |
| Batas klaim | slide 18 & 21: workshop ≠ kepatuhan, prototipe ≠ siap produksi |

## 4. Citation QA
- Setiap slide konten memuat baris *Source:* ke artefak proyek; dokumentasi resmi hanya di slide 25 dan `M7_Reference_Register.md` §D.
- Slide 18 merujuk `M6_Governance_Checklist.md` — file ini ada di `18_M6_Presentation/` (deliverable M6), bukan di root proyek.

## 5. Visual QA
| Masalah ditemukan | Perbaikan |
|---|---|
| Judul slide 2, 14, 15, 16, 17 membungkus 2 baris | judul dipersingkat |
| Label "daily feed (simulation clock)" terpotong (3) | diperpendek |
| Tabel stack keluar batas bawah (6) | font 12 pt, rowH 0,38 |
| Loop kelompok tumpang tindih; label "minutes" menimpa angka (9) | tata letak elips; label dipindah ke "Brief (min)" |
| Perintah DIAGNOSE meluber dari kotak (15) | baris dipecah, tinggi kotak ACTION dinaikkan |
| Node DAG menabrak judul; screenshot menutupi lane PASS (16) | diagram digeser turun; screenshot dihapus dari slide |
| Judul kartu rata kiri sementara isi rata tengah (21, 22, 24) | `breakLine` per run agar perataan konsisten |

## 6. Keamanan
- Tidak ada isi `.env`, kunci, password, connection string di slide/notes/dokumen.
- Tidak ada materi dari `kunci/` atau `trainer_only/` (hanya disebut sebagai "jangan ditampilkan").
- `prometheus_alerts.png` tidak dipakai (memuat path lokal dengan nama pengguna).
- Footer setiap slide: "Synthetic training project — not MSIG production data or architecture".

## 7. Keterbatasan & keputusan terbuka
1. **Font:** teks isi 12–16 pt; tabel, kode, dan node DAG 10–12,5 pt. Di bawah 18–24 pt yang lazim untuk ruang kelas — konsisten dengan M6/M8. Bila ruangan besar, slide padat (6, 7, 16, 20, 23) sebaiknya dibagikan juga sebagai handout.
2. **Durasi:** `LAB.md` ±120 menit vs slot 90 menit. Deck memotong ke jalur inti; modifikasi kelompok, G, V3 opsional.
3. **Modifikasi kelompok:** lembar kerja resmi §6 menulis "minimal 1 modifikasi milik sendiri", sedangkan deck menjadikannya *stretch*. Trainer perlu memutuskan: wajib (butuh ±20–30 menit ekstra) atau opsional.
4. **Bukti referensi:** 39/39 adalah run trainer; belum ada hasil peserta.
5. **Airflow & Grafana** tidak native di Windows (butuh WSL2); core track memakai runner Python.
6. **Aksi tulis aplikasi** belum dieksekusi dalam pengujian.
7. Font tema Calibri dirender LibreOffice dengan pengganti berlebar sama (Carlito) — tetap periksa sekali di PowerPoint sebelum sesi.
