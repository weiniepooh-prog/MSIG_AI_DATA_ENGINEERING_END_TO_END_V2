# Audit Praktikum (sebelum penyempurnaan, Desember 2026)

Dokumen trainer. Tidak ikut paket peserta (`buat_paket_peserta.py`).

Severity: **CRITICAL** peserta tidak dapat menyelesaikan latihan · **HIGH** dapat menghasilkan hasil/pemahaman
salah · **MEDIUM** kurang jelas/lengkap · **LOW** format/usability. Kolom terakhir: **Diperbaiki**, **Sebagian**,
atau **Usulan** (butuh persetujuan, lihat bagian akhir).

## Temuan lintas modul

| Modul | Exercise ID | Permasalahan | Dampak terhadap peserta | Severity | Rekomendasi | Status |
|---|---|---|---|---|---|---|
| Semua | — | Jawaban lengkap tersedia di LAB.md lewat blok "Kode untuk ditempel" (M1.4, M2.2–M2.4, M3.3, M3.4, M4.2, M4.3, M5.3, M5.5, M6.3, M6.4) | Latihan bisa diselesaikan dengan copas tanpa berpikir | CRITICAL | Hint bertahap 1–3; solusi hanya di `kunci/` | Diperbaiki |
| Semua | — | Command yang menulis DB (step02 `--reset`, step03, step05 `--simulate/--inject`, step10–14, step17, step20, SQL M6.3, `perbaiki_upstream.sql`) tanpa peringatan | Peserta mengubah/menghapus state DB tanpa sadar | HIGH | Callout `Perhatian` + baris "Database impact" per exercise | Diperbaiki |
| Semua | — | Angka expected output basi (DB sudah maju beberapa hari simulasi) | Peserta mengira hasilnya salah | MEDIUM | Expected behavior, atau label "contoh — angka Anda akan berbeda" | Diperbaiki |
| Semua | — | Struktur LAB tidak seragam; tidak ada konsep dasar, daftar file, prerequisite, checklist, navigasi | Peserta menebak urutan dan file | MEDIUM | Template LAB seragam (bagian 1–10) | Diperbaiki |
| Semua | — | Petunjuk `cek.py` merujuk "LAB Mx Langkah n" (penomoran lama) | Petunjuk error tidak cocok dengan LAB | LOW | Ganti ke exercise ID | Diperbaiki |
| Semua | — | Tidak dijelaskan bahwa command harus dari root; error umum (`cd` ke `kunci/`, kutip nyasar → `quote>`, venv) | Peserta macet di hal teknis | MEDIUM | Troubleshooting di README dan LAB | Diperbaiki |
| M1, M4, M7, M8 | M1.5, M4.4, M7, M8 | Baris instruksi lembar kerja memuat kata "TODO", sehingga lembar yang sudah terisi tetap GAGAL di `cek.py` | Peserta tidak bisa lulus walau sudah mengisi | HIGH | Ubah kata menjadi "penanda tugas" | Diperbaiki |
| Paket | — | `buat_paket_peserta.py` menyertakan Trainer Guide, Presentation_QA, bank soal, scorecard di `18_*`, dan folder `Claude outputs/` | Bahan trainer bocor ke peserta | HIGH | Tambah pengecualian | Diperbaiki |
| Paket | M2.3 | `05_AI_Assisted_SQL/sql/wrong_vs_correct/*_correct.sql` ikut paket dan berisi jawaban M2.3 | Jawaban tersedia | MEDIUM | Diterima (dibutuhkan step06b), atau dikeluarkan dan step06b dijalankan trainer | Usulan |
| README | — | README lama tidak menjelaskan arsitektur, jenis komponen (job vs service vs training), atau persiapan VS Code | Model mental pipeline keliru | MEDIUM | README master baru | Diperbaiki |

## Per modul

| Modul | Exercise ID | Permasalahan | Dampak terhadap peserta | Severity | Rekomendasi | Status |
|---|---|---|---|---|---|---|
| Persiapan | — | Belum ada petunjuk VS Code dan asisten AI; ai_workspace terkesan sandbox | Peserta tidak siap untuk M2; keamanan dilebih-lebihkan | LOW | Langkah 6 + catatan | Diperbaiki |
| M1 | M1.4 | Latihan merujuk "LAB.md Langkah 4" yang bukan materi watermark | Rujukan salah | MEDIUM | Rujuk ke exercise M1.4 | Diperbaiki |
| M1 | M1.3 | Demo streaming menulis/mereset `staging.stream_*` tanpa keterangan | Dampak DB tidak jelas | LOW | Database impact | Diperbaiki |
| M2 | semua | Tidak dibedakan SQL contoh salah-vs-benar (step06b) dan SQL buatan AI (`cek.py M2`) | Peserta mengira step06b memeriksa SQL AI | HIGH | Tabel perbandingan di Konsep Dasar | Diperbaiki |
| M2 | M2.1 | Inspector, role `msig_metadata_preparer`, profil AI (step07b), sample internal (step07), ai_workspace bukan sandbox, grant kolom `msig_analyst` tidak dijelaskan | Kontrol privasi tidak dipahami | HIGH | Konsep dasar + exercise M2.1 | Diperbaiki |
| M2 | M2.2–M2.4 | Tidak ada cara menulis SQL di VS Code dan mengujinya; tidak dijelaskan `jalankan_sql.py` berjalan sebagai pemilik DB dan COMMIT | Bingung saat `jalankan_sql` lolos tetapi `cek.py` permission denied | HIGH | Blok "cara kerja SQL" + Perhatian | Diperbaiki |
| M3 | — | Lapisan Data Contract / schema validation / GX / custom rules / config / quarantine / gate tercampur | Tidak jelas siapa yang memutuskan | MEDIUM | Tabel lapisan | Diperbaiki |
| M3 | M3.1, M3.5 | Tanda skor Isolation Forest, threshold, flag; alert YData; row count profiling dianggap baseline | Interpretasi keliru | MEDIUM | Konsep 3.2–3.3 | Diperbaiki |
| M3 | M3.3 | Hook `MSIG_EXTRA_RULES` tetap aktif di M4/M5/M7; file rule rusak menggagalkan quality_gate | Pipeline modul berikutnya gagal tanpa sebab jelas | MEDIUM | Dijelaskan + cara menonaktifkan | Diperbaiki |
| M3 | M3.4 | Komentar latihan hampir berisi jawaban | Jawaban bocor | LOW | TODO terstruktur | Diperbaiki |
| M4 | header | Menyebut "Langkah 6" yang tidak ada | Bingung | MEDIUM | Dihapus | Diperbaiki |
| M4 | M4.6 | "Warehouse tidak berubah karena publish atomik" padahal injeksi terjadi sebelum transaksi publish | Penjelasan tidak akurat | LOW | Dijelaskan dengan benar | Diperbaiki |
| M4 | M4.5 | Petunjuk/komentar merujuk `alert_rules.yml` "Langkah 5", padahal yang benar `praktikum_rules.yml` | Mengedit file salah | MEDIUM | Perbaiki petunjuk `cek.py` dan komentar YAML | Diperbaiki |
| M4 | — | Rantai observability (exporter persisten, scrape 15s, recording vs alert rule, 2 datasource Grafana, `build_dashboards.py`) tidak dijelaskan | Tidak paham siapa menghasilkan/menyimpan/membaca metric | MEDIUM | Konsep + diagram | Diperbaiki |
| M5 | semua | Training vs inference, artefak, alur insiden, DAG/pipeline/task/service, retry/NO_RETRY, commit watermark, OFFLINE_MOCK vs REAL_API, kenapa LLM tanpa akses tulis | Pemahaman konsep lemah | HIGH | Konsep dasar | Diperbaiki |
| M6 | M6.3 | REVOKE disarankan sebagai SQL inline lewat `jalankan_sql.py` (yang hanya menerima file) | Peserta tidak bisa membatalkan | HIGH | Blok reset REVOKE di file SQL | Diperbaiki |
| M6 | M6.3 | Tidak dijelaskan bahwa menjalankan SQL = DDL/GRANT, siapa pembuat role, cara uji SET ROLE | Perubahan DB tanpa sadar | HIGH | Penjelasan + Perhatian | Diperbaiki |
| M6 | M6.2 | Troubleshooting "tanpa pg_dump retensi tetap jalan" tidak akurat (script crash) | Menyesatkan | MEDIUM | Pakai `--no-backup` di LAB; perbaikan kode diusulkan | Sebagian |
| M7 | — | Hanya "jalankan step20 lalu baca JSON"; tidak ada investigasi bertahap | Insiden tidak dialami | HIGH | 14 tahap simulasi end-to-end | Diperbaiki |
| M7 | Tahap prompt LLM | Menyuruh mengedit `msig_de/llm.py` | Kode inti rusak | MEDIUM | Hanya di salinan kerja dengan izin trainer | Diperbaiki |
| M8 | — | Kerangka 6 bagian; tanpa durasi, checklist bukti, implemented vs future, contoh pertanyaan | Risiko klaim berlebihan (mis. Composer) | HIGH | 17 bagian + rubrik | Diperbaiki |
| Trainer | — | Tidak ada skrip demo, miskonsepsi, error umum, prosedur SAFE RESET | Trainer berimprovisasi | HIGH | CATATAN_TRAINER ditulis ulang | Diperbaiki |

## Usulan yang membutuhkan persetujuan (belum dikerjakan)

| # | File | Masalah | Usulan | Risiko |
|---|---|---|---|---|
| 1 | `buat_paket_peserta.py` / `05_AI_Assisted_SQL/sql/wrong_vs_correct/` | Jawaban M2.3 ikut paket | Terima, atau keluarkan `02/03/05_*_correct.sql` dan jadikan step06b demo trainer | step06b peserta tidak bisa jalan bila dikeluarkan |
| 2 | `17_Praktikum/jalankan_sql.py` | Berjalan sebagai pemilik DB dan selalu COMMIT | Opsi `--sebagai <role> --readonly` (SET LOCAL ROLE + READ ONLY + ROLLBACK), default tetap | Rendah |
| 3 | `17_Praktikum/cek.py` (M2.4) | Bila peserta meninggalkan `EXPLAIN`, pesan gagal membingungkan | Deteksi `EXPLAIN` di awal file, beri pesan jelas | Rendah |
| 4 | `17_Praktikum/cek.py` (M7) | Meluluskan semua `scenario_*.json` yang ada, termasuk sisa lama | Cek run_id ada di DB peserta | Rendah, mengubah baseline |
| 5 | **[DIPERBAIKI 2026-12-13]** `11_End_To_End_Workshop/step20_run_end_to_end.py` (scenario B) | UPDATE perbaikan upstream tanpa filter watermark, ikut mengubah klaim historis | Samakan dengan filter di `perbaiki_upstream.sql` | Sedang (perilaku skenario) |
| 6 | **[DIPERBAIKI 2026-12-13]** `msig_de/llm.py` `_mock_diagnosis` | Heuristik "quality_gate" hampir selalu cocok, jadi mock menyalahkan DQ untuk kegagalan teknis | Pakai `evidence["gate"]["decision"] == "FAIL"` | Sedang; LAB M5 memakai perilaku ini sebagai contoh "AI bisa salah" |
| 7 | **[DIPERBAIKI 2026-12-13]** `09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py` | Task NO_RETRY tetap mendapat `retries: 1` level Airflow | `pipeline_task(name, retries=0)` untuk task itu | Sedang (orkestrasi) |
| 8 | **[DIPERBAIKI 2026-12-13]** `10_AI_Governance_Security/step19b_retention_and_backup.py` | Crash bila `pg_dump` tidak ada | Tangkap FileNotFoundError, laporkan `FAILED` | Rendah |
| 9 | **[DIPERBAIKI 2026-12-13]** `msig_de/quality.py` `load_extra_rules` | Error file rule peserta tidak menyebut nama file | Pesan error menyebut path | Rendah |
| 10 | **[DIPERBAIKI 2026-12-13]** `05_AI_Assisted_SQL/ai_workspace/README.md` | Menyebut "satu-satunya folder" dan "deny Read di luar", padahal settings hanya deny path tertentu | Nyatakan bukan sandbox | Nol (dokumen) |
| 11 | `18_M3/M4/M5_Presentation/*` | Masih mengutip nomor langkah lama dan angka basi | Sinkronkan dengan LAB baru | Nol (dokumen) |
