# QA Report Praktikum (Desember 2026)

Dokumen trainer. Tidak ikut paket peserta.

Status:
- **PASS** — dieksekusi dan hasilnya sesuai.
- **STATIC VERIFIED** — diperiksa terhadap source code/evidence, tidak dieksekusi (biasanya karena menulis DB).
- **NOT TESTED** — belum dijalankan.
- **BLOCKED** — butuh state atau persetujuan yang belum ada.

Selama QA **tidak ada** command yang menulis database, memanggil LLM API, atau mengubah infrastruktur yang
dijalankan. Yang dieksekusi: `cek.py` (read-only), `jalankan_sql.py` untuk file SELECT, `psql` SELECT,
`buat_prompt.py`, `promtool check rules`, `observability.sh status`, `py_compile`, parser YAML, dan pemeriksa link.

## Hasil validator (setelah perubahan vs baseline sebelum perubahan)

| Perintah | Baseline | Setelah | Keterangan |
|---|---|---|---|
| `cek.py semua --kunci` | semua lulus kecuali 2 | identik (ringkasan per modul sama) | 2 gagal karena state lingkungan: M3.3 (`MSIG_EXTRA_RULES` belum dijalankan di pipeline), M6.3 (role `msig_lab_auditor` belum dibuat) |
| `cek.py semua` (latihan) | gagal di bagian yang belum dikerjakan | identik (ringkasan per modul sama) | Jumlah baris TODO di lembar kerja bertambah karena penanda terstruktur baru |

## Pemeriksaan statis

| Pemeriksaan | Hasil |
|---|---|
| Link relatif di semua `.md` di `17_Praktikum` | 0 rusak |
| Link dari dokumen peserta ke file yang dikeluarkan dari paket peserta | 0 (link M8 ke bahan trainer diganti teks) |
| Code fence seimbang dan berlabel bahasa | semua file OK |
| Blok Mermaid diawali tipe diagram yang valid | semua OK (tidak ada renderer Mermaid lokal; belum dirender) |
| `py_compile` semua `.py` di `17_Praktikum` | OK |
| `yaml.safe_load` semua `.yml` di `17_Praktikum` | OK |
| Kata "TODO" di folder `kunci/` | 0 |
| Filter paket peserta (`termasuk()` diuji langsung, tanpa membuat ZIP) | 0 file kunci/trainer bocor; 9 slide `.pptx` tetap ikut |

## Per exercise

| Modul | Exercise | Instruksi | File reference | Command | Expected output | Kunci | Validation | Status |
|---|---|---|---|---|---|---|---|---|
| Persiapan | — | ditinjau | link OK | `cek_lingkungan.py` dijalankan sebelumnya | baris akhir cocok dengan source | — | — | PASS |
| M1 | M1.1 | ditinjau | ada | step01–03 tidak dijalankan (menulis) | cocok dengan format print dan evidence | — | cek "Data source dimuat" ✅ | STATIC VERIFIED |
| M1 | M1.2 | ditinjau | ada | step04 tidak dijalankan | dari evidence full load | — | cek ✅ | STATIC VERIFIED |
| M1 | M1.3 | ditinjau | ada | step05 / streaming tidak dijalankan | dari evidence | — | cek ✅ | STATIC VERIFIED |
| M1 | M1.4 | ditinjau | ada | `cek.py M1` / `--kunci` | sesuai | ada | latihan gagal, kunci lulus | PASS |
| M1 | M1.5 | ditinjau | ada | `cek.py M1` | "terisi" | ada | latihan gagal, kunci lulus | PASS |
| M2 | M2.1 | ditinjau | ada | step06/07b tidak dijalankan (menulis file) | cocok dengan report yang ada | — | cek ✅ | STATIC VERIFIED |
| M2 | M2.2 | ditinjau | ada | `buat_prompt.py`, `jalankan_sql.py --tampil` | sesuai | ada | latihan gagal, kunci lulus | PASS (langkah bertanya ke AI tidak diuji) |
| M2 | M2.3 | ditinjau | ada | `jalankan_sql.py --tampil` | sesuai | ada | latihan gagal, kunci lulus | PASS (step06b STATIC VERIFIED) |
| M2 | M2.4 | ditinjau | ada | `EXPLAIN ANALYZE` pada salinan scratchpad | Seq Scan vs Index Scan nyata | ada | latihan gagal, kunci lulus | PASS |
| M3 | M3.1 | ditinjau | ada | step08 tidak dijalankan | dari source + profile_summary | — | cek ✅ | STATIC VERIFIED |
| M3 | M3.2 | ditinjau | ada | step10 tidak dijalankan | gate dikonfirmasi lewat SELECT | — | cek ✅ | STATIC VERIFIED |
| M3 | M3.3 | ditinjau | ada | step05 + step10 tidak dijalankan | dari source | ada | logika rule lulus; baris "ikut pipeline" gagal di kunci (state) | BLOCKED (butuh DB write) |
| M3 | M3.4 | ditinjau | ada | `cek.py M3` | sesuai | ada | latihan gagal, kunci lulus | PASS |
| M3 | M3.5 | ditinjau | ada | step11 tidak dijalankan | dari output JSON yang ada | — | cek ✅ | STATIC VERIFIED |
| M3 | M3.6 | ditinjau | ada | step12 tidak dijalankan | dari source | — | cek ✅ | STATIC VERIFIED |
| M4 | M4.2 | ditinjau | ada | `jalankan_sql.py --tampil` (kunci) | output nyata | ada | latihan gagal, kunci lulus | PASS |
| M4 | M4.3 | ditinjau | ada | `promtool check rules` | SUCCESS | ada | latihan gagal, kunci lulus | PASS |
| M4 | M4.5 | ditinjau | ada | `observability.sh status` dijalankan; start/reload/step15 tidak | status nyata; jumlah metric dari `/metrics` | — | cek ⏭️ rule belum dimuat | PASS (status) / NOT TESTED (start, reload) |
| M4 | M4.6 | ditinjau | ada | step05 inject/rerun tidak dijalankan | dari source | — | — | STATIC VERIFIED |
| M4 | M4.4 | ditinjau | ada | `cek.py M4` | "terisi" | ada | latihan gagal, kunci lulus | PASS |
| M5 | M5.1 | ditinjau | ada | step13 tidak dijalankan | dari evaluation JSON | — | cek ✅ | STATIC VERIFIED |
| M5 | M5.2 | ditinjau | ada | step05 + step14 tidak dijalankan | dari source | — | cek ✅ | STATIC VERIFIED |
| M5 | M5.3 | ditinjau | ada | `cek.py M5` | sesuai | ada | latihan gagal, kunci lulus | PASS |
| M5 | M5.4 | ditinjau | ada | inject/diagnose/review/rerun tidak dijalankan | dari source + record DB yang ada | — | cek ✅ | STATIC VERIFIED |
| M5 | M5.5 | ditinjau | ada | `cek.py M5` (DagBag, read-only) | sesuai | ada | latihan gagal, kunci lulus | PASS (run DAG nyata NOT TESTED) |
| M6 | M6.1 | ditinjau | ada | step19 tidak dijalankan (menulis audit_log) | dari report yang ada | — | cek ✅ | STATIC VERIFIED |
| M6 | M6.2 | ditinjau | ada | step19b tidak dijalankan | dari evidence | — | — | STATIC VERIFIED |
| M6 | M6.3 | ditinjau | ada | SQL tidak dijalankan (DDL) | dari source | ada | kunci gagal "role ada" (state) | BLOCKED (butuh DDL) |
| M6 | M6.4 | ditinjau | ada | `cek.py M6` | sesuai | ada | latihan gagal, kunci lulus | PASS |
| M6 | M6.5 | ditinjau | ada | `cek.py M6` | "terisi" | ada | latihan gagal, kunci lulus | PASS |
| M7 | M7.1–M7.14 | ditinjau | ada | step05/step20/perbaiki_upstream tidak dijalankan; query SELECT dijalankan | dari evidence `scenario_*.json` + SELECT | ada | kunci lulus 10/10 | STATIC VERIFIED (alur manual belum pernah dieksekusi ujung ke ujung) |
| M8 | M8.1–M8.5 | ditinjau | ada | `cek.py M8` | "terisi" | ada | latihan gagal, kunci lulus | PASS (cek) / STATIC VERIFIED (isi) |
| Trainer | SAFE RESET | ditinjau | ada | tidak dijalankan (destruktif) | dari Makefile & step_by_step_execution.md | — | — | STATIC VERIFIED |

## Yang perlu diuji trainer sebelum kelas

1. Satu kali dry-run penuh setelah SAFE RESET (lihat `CATATAN_TRAINER.md`): M1 → M8 dengan file `latihan/` diisi.
   Ini akan mengubah status STATIC VERIFIED menjadi PASS dan memastikan M3.3 dan M6.3 lulus.
2. Alur manual M7 (M7.3–M7.12) belum pernah dieksekusi ujung ke ujung.
3. Render diagram Mermaid di VS Code Markdown Preview.
4. Langkah bertanya ke AI di M2.2 (claude.ai) dan mode `REAL_API` di M5.
