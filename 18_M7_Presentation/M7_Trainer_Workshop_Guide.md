# M7 — End-to-End Project (Workshop) · Trainer Workshop Guide

**Program:** Applied AI Enterprise Training Program — AI for Data Engineering (MSIG Life × MAXY Academy)
**Sesi:** Hari 2 · 13.00–14.30 · 90 menit · Output: **Working Prototype**
**Deck:** `M7_End_To_End_Project_Workshop_MSIG.pptx` (25 slide: 24 CORE + 1 referensi opsional)
**Materi praktik yang dipakai (sudah ada, tidak dibuat ulang):** `17_Praktikum/M7_Workshop/LAB.md` · `17_Praktikum/M7_Workshop/latihan/m7_lembar_kerja_kelompok.md` · `11_End_To_End_Workshop/step20_run_end_to_end.py` · `17_Praktikum/cek.py`

> Semua data, arsitektur, dan hasil adalah proyek pelatihan sintetis — bukan lingkungan produksi MSIG. Angka referensi berasal dari run trainer (`15_Execution_Evidence/`), bukan hasil peserta.

## 1. Tujuan sesi
Peserta (berkelompok 3–5, satu laptop berjalan per kelompok) membangun dan memvalidasi **satu skenario end-to-end** di atas aplikasi yang sudah ada: ingest → SQL → data quality → DETECT → ENRICH → DIAGNOSE → orkestrasi → monitoring → governance → aplikasi → uji skenario → bukti untuk M8.
Definisi *working prototype*: **berjalan, tervalidasi, teramati, ter-govern** — dan keterbatasannya bisa dijelaskan.

## 2. Aturan keamanan (dibacakan di awal)
- Jangan membuka, menampilkan, atau menyalin isi `.env`, kunci API, password, connection string. `cek_lingkungan.py` hanya melaporkan *ada/tidak*.
- Jangan tampilkan `kunci/` atau `02_Synthetic_Data/trainer_only/` di layar.
- Jangan mengubah kode sumber aplikasi. Modifikasi kelompok (opsional) hanya pada opsi yang disediakan LAB (aturan DQ, alert, task DAG, role, prompt) di salinan kerja, dan dicatat di lembar kerja.
- Jangan mengirim data proyek ke layanan AI eksternal. Asisten AI di langkah 2 hanya diberi metadata.
- Jangan menyambung ke sistem produksi; jangan menjalankan uji keamanan terhadap produksi.
- Mode LLM default `OFFLINE_MOCK`. `REAL_API` hanya dengan kunci trainer dan dilabeli jelas. Output mock **tidak** membuktikan penalaran LLM.

## 3. Persiapan trainer (H-1 dan 60 menit sebelum sesi)
| Kapan | Tindakan | Perintah / file | Bukti siap |
|---|---|---|---|
| H-1 | Pastikan lingkungan tiap laptop kelompok | `python 17_Praktikum/00_Persiapan/cek_lingkungan.py` | semua ✅ |
| H-1 | Bootstrap data & model (oleh fasilitator) | step02 `--reset --bench` → `create_readonly_logins.py` → step03 → step04 → step11 `--activate` → step13 `--activate` | `python 17_Praktikum/cek.py semua` hijau untuk M1, M3, M5 |
| H-1 | Siapkan bukti cadangan | `15_Execution_Evidence/11_scenarios/scenario_*.json`, `scenario_summary.md`, screenshot di `15_Execution_Evidence/screenshots/` dan `12_application/screenshots/` | file terbuka tanpa error |
| H-60 menit | Full track (opsional, Linux/macOS/WSL2) | `bash 09_Airflow_Orchestration/airflow.sh start` · `bash 13_Infrastructure/native/observability.sh start` | `airflow.sh status`, `observability.sh status` UP; port 8080/9090/3000/9108 |
| H-30 menit | Aplikasi | `streamlit run 12_Application/app.py --server.port 8501 --server.address 127.0.0.1` | 12 halaman terbuka |
| H-15 menit | Pembagian skenario | Kelompok 1–2 → B · 3–4 → D · 5 → C · kelompok cepat → G | ditulis di papan |

Catatan: screenshot `prometheus_alerts.png` memperlihatkan path lokal dengan nama pengguna — jangan ditampilkan.

## 4. Alur sesi 90 menit
| Waktu | Menit | Slide | Tahap | Aktivitas peserta | Aktivitas trainer |
|---|---|---|---|---|---|
| 13.00 | 5 | 1–4 | UNDERSTAND | menentukan skenario kelompok, menulis prediksi | membingkai masalah bisnis & output |
| 13.05 | 8 | 5–7 | DESIGN | menunjuk posisi skenario di arsitektur | menjelaskan alur, gate, 3 peran AI |
| 13.13 | 2 | 8 | PREPARE | menjalankan `cek_lingkungan.py` | memeriksa laptop merah |
| 13.15 | 5 | 9 | PREPARE | membagi peran | menjelaskan loop & batas waktu |
| 13.20 | 15 | 10–12 | BUILD & EXECUTE | langkah 1–3 | keliling meja, cek checkpoint |
| 13.35 | 19 | 13–15 | BUILD & EXECUTE | DETECT, ENRICH, DIAGNOSE | memeriksa label mode LLM, fakta vs hipotesis |
| 13.54 | 16 | 16–17 | ORCHESTRATE & MONITOR | DAG (full track) atau runner; menjawab 6 pertanyaan monitoring | demo Airflow/Grafana atau bukti rekaman |
| 14.10 | 10 | 18–20 | TEST & VALIDATE | governance, aplikasi, `step20 --scenarios <X>` | mengingatkan: referensi ≠ hasil kelompok |
| 14.20 | 7 | 21–23 | DEMONSTRATE | mengisi acceptance & lembar kerja | menegakkan "no evidence, no Passed" |
| 14.27 | 3 | 24 | DEMONSTRATE | menyiapkan bahan M8 | menutup, transisi ke M8 (14.45) |
| — | 0 | 25 | Referensi | — | opsional |

**Realitas waktu:** `LAB.md` memperkirakan ±120 menit. Jalur inti (satu skenario + bukti + lembar kerja) muat dalam 90 menit; modifikasi kelompok, G dan V3 adalah opsional/lanjutan. Waktu eksekusi referensi: A 2,7 s; B 138,2 s (termasuk panggilan LLM nyata); D 54,7 s; G 23,9 s — B dengan REAL_API paling lama, jalankan lebih awal.

## 5. Jalur inti vs jalur penuh
| Komponen | Core track (semua laptop) | Full track (opsional) |
|---|---|---|
| Orkestrasi | runner Python `step20_run_end_to_end.py` (task sama) | Airflow DAG `msig_04_main_ai_pipeline` via `af_api.py trigger ... --wait` |
| Monitoring | halaman Streamlit 4, 6, 9, 11 + tabel `monitoring.*` | Prometheus (10 aturan alert) + Grafana (5 dashboard) |
| LLM | `OFFLINE_MOCK` (berlabel) | `REAL_API` dengan kunci trainer |
| Windows | runner Python | Airflow butuh WSL2 — atau tunjukkan bukti rekaman |

Jangan menjalankan DAG dan runner Python bersamaan pada database yang sama (`max_active_runs=1`).

## 6. Checkpoint fasilitator (keliling meja)
1. Prediksi tertulis **sebelum** run (LAB langkah 1).
2. Langkah 1: `rerun_extracted = 0`, `idempotent = true`.
3. Langkah 3: keputusan gate sesuai kebijakan; untuk B: CRITICAL → BLOCKED, 28 baris karantina (referensi).
4. DETECT: kelompok C menyadari detektor statistik mem-flag, Isolation Forest tidak.
5. DIAGNOSE: mode LLM tertulis; fakta dibedakan dari hipotesis; keputusan manusia tertulis.
6. Status task `quality_gate` SUCCESS ≠ keputusan PASS — kelompok bisa menjelaskan.
7. Lembar kerja memakai status: Passed / Failed / Partially passed / Not executed / Not applicable / Evidence unavailable.
8. `python 17_Praktikum/cek.py M7` dijalankan di akhir.

## 7. Diferensiasi kelompok
- **Cepat:** lanjut ke skenario G (dataset V2, DB terpisah) atau satu modifikasi dari daftar LAB.
- **Tertinggal:** pakai `scenario_<X>.json` rekaman sebagai bukti dan beri label *RECORDED*; fokus pada interpretasi.
- **Laptop gagal:** gabungkan dengan kelompok lain; peran governance & evidence tetap bisa dikerjakan dari bukti rekaman.

## 8. Hal yang harus disampaikan jujur
- 39/39 ekspektasi adalah hasil implementasi trainer, bukan hasil peserta.
- Isolation Forest tidak mem-flag dua anomali skenario C; detektor statistik (robust_seasonal) yang mem-flag.
- Klaim historis yang dimuat sebelum model aktif tetap `NOT_SCORED`.
- Aksi tulis di aplikasi Streamlit: terimplementasi, tidak dieksekusi dalam pengujian (render 27 tes lulus).
- Supabase terblokir kredensial; Docker/Kafka tidak dijalankan; Composer ilustratif.
- Menyelesaikan workshop **bukan** bukti kepatuhan regulasi dan prototipe **bukan** siap produksi.

## 9. Speaker notes per slide (Bahasa Indonesia — sama dengan notes di PPTX)

### Slide 1 — M7 — End-to-End Project (Workshop)
_Understand · 0,5 menit · CORE_

- **TUJUAN:** Membuka workshop M7.
- **YANG DIJELASKAN TRAINER:** M7 adalah workshop, bukan kuliah. Kita tidak membangun aplikasi baru. Kita menjalankan, memeriksa, menguji, dan membuktikan satu prototipe terintegrasi yang sudah ada di proyek pelatihan. Prinsipnya: prototipe yang bekerja bukan sekadar aplikasi yang jalan, tetapi solusi yang data, output AI, workflow, kontrol, dan batasannya bisa dijelaskan dan divalidasi.
- **DURASI:** 0,5 menit
- **TRANSISI:** Apa tujuan dan output hari ini.

### Slide 2 — Today's output: a working, governed prototype
_Understand · 1,5 menit · CORE_

- **TUJUAN:** Peserta paham apa yang harus dihasilkan dalam 90 menit.
- **YANG DIJELASKAN TRAINER:** Output resmi M7 adalah Working Prototype. Ukurannya empat: berjalan (working), terbukti dengan expected vs actual (validated), terlihat lewat run history, metrik, dan alert (observable), serta memiliki kontrol dan celah yang dinyatakan jujur (governed). Tujuh tahap workshop mengikuti urutan ketergantungan nyata pipeline.
- **KONEKSI MODUL SEBELUMNYA:** Semua modul M1–M6 dipakai; M8 nanti mempresentasikan hasil ini.
- **AKSI PESERTA:** Bentuk kelompok 3–5 orang; cukup satu laptop yang menjalankan (sebaiknya yang sudah siap Jalur Lengkap).
- **PANDUAN FASILITATOR TEKNIS:** Pastikan tiap kelompok punya satu laptop dengan database lab yang sudah di-bootstrap (Lab M1–M5).
- **DURASI:** 1,5 menit
- **TRANSISI:** Skenario bisnisnya.

### Slide 3 — A life insurer needs trusted claims data — fast, observable and safe
_Understand · 1,5 menit · CORE_

- **TUJUAN:** Mulai dari masalah bisnis.
- **YANG DIJELASKAN TRAINER:** Perusahaan asuransi jiwa dan kesehatan hipotetis menerima data operasional harian: polis, premi, klaim, penilaian, dan pembayaran klaim. Masalah yang sering terjadi direproduksi oleh skenario workshop: feed klaim rusak (B), volume aneh atau batch hilang (C), kegagalan teknis dengan log berisi teks injeksi (D), kebutuhan prioritas klaim (E), permintaan auditor (F), dataset versi baru (G), dan perubahan skema (V3).
- **AKSI PESERTA:** Pilih skenario. Rekomendasi LAB: kelompok 1–2 skenario B, 3–4 skenario D, 5 skenario C; yang cepat lanjut ke G.
- **PANDUAN FASILITATOR TEKNIS:** Catat skenario tiap kelompok di papan.
- **DURASI:** 1,5 menit
- **TRANSISI:** Kebutuhan bisnis dipetakan ke kemampuan teknis.

### Slide 4 — Every business need maps to a capability that already exists
_Understand · 1,5 menit · CORE_

- **TUJUAN:** Peserta melihat bahwa setiap kebutuhan sudah punya komponen.
- **YANG DIJELASKAN TRAINER:** Semua kemampuan di kanan sudah diimplementasikan dan diuji di proyek referensi trainer. Yang wajib hari ini: menjalankan satu skenario lengkap, mengumpulkan bukti, dan mengisi lembar kerja. Airflow UI dan Grafana adalah Jalur Lengkap (opsional, tidak berjalan native di Windows).
- **DURASI:** 1,5 menit
- **TRANSISI:** Arsitektur lengkapnya.

### Slide 5 — One pipeline: data flow, quality gate, three AI roles, controls around it
_Design · 4 menit · CORE_

- **TUJUAN:** Peserta memahami alur sebelum menjalankan.
- **YANG DIJELASKAN TRAINER:** Urutan penjelasan: masalah bisnis → data sumber → alur data → checkpoint kualitas → titik inferensi AI → orkestrasi dan monitoring → governance. Jalur utama menerbitkan data hanya bila quality gate PASS. DETECT berjalan sebelum gate sebagai bukti tambahan (tidak memblokir). ENRICH hanya untuk batch yang lolos. DIAGNOSE berjalan di jalur gagal: gate FAIL (BLOCKED) atau task gagal (FAILED).
- **KONEKSI MODUL SEBELUMNYA:** M1 alur data; M3 DQ dan gate; M5 AI dan DAG; M6 kontrol.
- **CARA MEMBACA VISUAL:** Tiga jalur: hijau = publish, amber = diblokir oleh gate, merah = kegagalan teknis. Warna AI: biru DETECT, hijau ENRICH, ungu DIAGNOSE.
- **DURASI:** 4 menit
- **TRANSISI:** Teknologi dan pemetaan kurikulum.

### Slide 6 — Technology stack and where each module shows up
_Design · 2 menit · CORE_

- **TUJUAN:** Peserta tahu teknologi yang benar-benar dipakai.
- **YANG DIJELASKAN TRAINER:** Aplikasi demo memakai Streamlit (terverifikasi di 12_Application). Database yang dieksekusi adalah PostgreSQL 16 lokal; target Supabase sudah dikodekan tetapi terblokir kredensial. Docker Compose hanya divalidasi statis. Cloud Composer hanya ilustratif. LLM REAL_API memakai OpenRouter; mode default lab OFFLINE_MOCK.
- **KONEKSI MODUL SEBELUMNYA:** M1 arsitektur, M2 SQL + asisten AI, M3 DQ + anomali, M4 monitoring, M5 AI + Airflow, M6 governance, M7 integrasi, M8 presentasi.
- **DURASI:** 2 menit
- **TRANSISI:** Struktur data dan folder.

### Slide 7 — Five schemas and the folders you will touch
_Design · 2 menit · CORE_

- **TUJUAN:** Peserta tahu di mana data dan file berada.
- **YANG DIJELASKAN TRAINER:** Lima schema memisahkan tanggung jawab: source (sistem operasional sintetis), staging (data mentah, data bersih, quarantine), warehouse (star schema dan mart), monitoring (run, kualitas, anomali, rekonsiliasi, watermark, insiden), governance (registry model, interaksi LLM, review, audit, klasifikasi). Grain fact_claim adalah satu baris per claim_number; skor risiko disimpan di baris yang sama beserta versi model dan waktu inferensi.
- **PANDUAN FASILITATOR TEKNIS:** Jangan buka .env di layar.
- **DURASI:** 2 menit
- **TRANSISI:** Cek kesiapan lingkungan.

### Slide 8 — Readiness check: green before you start
_Prepare · 2 menit · CORE_

- **TUJUAN:** Tidak ada kelompok yang mulai dengan lingkungan rusak.
- **YANG DIJELASKAN TRAINER:** Instalasi dan bootstrap dilakukan SEBELUM workshop. Di kelas cukup menjalankan pemeriksa kesiapan. Bila ada yang merah, fasilitator memperbaiki atau kelompok memakai fallback (bukti rekaman).
- **AKSI PESERTA:** Jalankan `python 17_Praktikum/00_Persiapan/cek_lingkungan.py`. Pesan DeprecationWarning, 'Upgrade to ydata-sdk', atau '[PostHog] api_key is empty' normal.
- **PANDUAN FASILITATOR TEKNIS:** Masalah umum: password authentication failed (cek user/password di .env tanpa menampilkannya), connection refused (start PostgreSQL), ModuleNotFoundError msig_de (venv belum aktif / pip install -e .), Windows UnicodeDecodeError (setx PYTHONUTF8 1).
- **OUTPUT YANG DIHARAPKAN:** Semua item Jalur Inti ✅.
- **DURASI:** 2 menit
- **TRANSISI:** Peta eksekusi workshop.

### Slide 9 — Workshop roadmap: predict, run, observe, decide, prove
_Prepare · 5 menit · CORE_

- **TUJUAN:** Peserta tahu urutan dan pembagian peran.
- **YANG DIJELASKAN TRAINER:** Jalur inti mengikuti urutan ketergantungan pipeline. Langkah 1–7 bisa dijalankan sebagai perintah terpisah atau sekaligus lewat skenario step20. Prediksi dulu sebelum menjalankan — pelajaran terbesar datang dari prediksi yang meleset.
- **AKSI PESERTA:** Isi bagian 1 dan 2 lembar kerja (prediksi) 5 menit.
- **PANDUAN FASILITATOR TEKNIS:** LAB.md memperkirakan ±120 menit; dalam 90 menit, modifikasi kelompok dan skenario G/V3 menjadi opsional. Jangan jalankan runner Python dan DAG Airflow bersamaan pada DB yang sama.
- **DURASI:** 5 menit
- **TRANSISI:** Langkah 1: ingestion.

### Slide 10 — Step 1 — Ingest a new business day incrementally
_Build & Execute · 5 menit · CORE_

- **TUJUAN:** Membuktikan ingestion inkremental dan idempoten.
- **YANG DIJELASKAN TRAINER:** Perintah mensimulasikan satu hari bisnis baru lalu menjalankan pipeline dua kali. Run pertama mengambil klaim baru dan klaim yang berubah; fact_claim hanya bertambah sebanyak klaim baru karena update tidak menambah baris. Rerun mengambil 0 baris — itulah idempoten. Watermark di-commit setelah publish dan rekonsiliasi sukses.
- **KONEKSI MODUL SEBELUMNYA:** M1 — full vs incremental, watermark, idempotency.
- **OUTPUT YANG DIHARAPKAN:** Angka referensi LAB (bisa berbeda di laptop peserta karena kondisi DB): 39 klaim baru, 40 update, 16.666 → 16.705, rerun 0.
- **CHECKPOINT VALIDASI:** rerun_extracted = 0, idempotent = true, status SUCCESS.
- **MASALAH UMUM & PENANGANAN AMAN:** 'Refusing to commit watermark' = publish/rekonsiliasi belum SUCCESS; perbaiki penyebab lalu run baru. Angka berbeda dari LAB bukan kegagalan — bandingkan relatif terhadap 'before'.
- **DURASI:** 5 menit
- **TRANSISI:** Langkah 2: SQL transformation.

### Slide 11 — Step 2 — Check the SQL: grain first, then joins, then numbers
_Build & Execute · 5 menit · CORE_

- **TUJUAN:** Memastikan transformasi SQL benar sebelum dipercaya.
- **YANG DIJELASKAN TRAINER:** Jangan mengubah kode bersama. Peserta meninjau query yang ada dengan bantuan AI hanya dari metadata yang disetujui. Fokus: grain, kondisi join, perhitungan bisnis, dan jumlah baris. Join one-to-many yang salah diagregasi menggandakan nilai klaim.
- **KONEKSI MODUL SEBELUMNYA:** M2 — AI-assisted SQL, metadata aman, wrong vs correct.
- **PANDUAN FASILITATOR TEKNIS:** Jika peserta ingin mengubah SQL, lakukan hanya di file latihan atau database lab, bukan di file proyek bersama.
- **CHECKPOINT VALIDASI:** Validator melaporkan pasangan sesuai harapan; peserta bisa menyatakan grain mart yang ditinjau.
- **DURASI:** 5 menit
- **TRANSISI:** Langkah 3: data quality.

### Slide 12 — Step 3 — Data quality decides what may be published
_Build & Execute · 5 menit · CORE_

- **TUJUAN:** Peserta membaca keputusan quality gate.
- **YANG DIJELASKAN TRAINER:** Aturan deterministik menilai setiap batch. CRITICAL memblokir publikasi, ERROR mengarantina baris, WARNING diizinkan. Bila tingkat error melebihi 5 persen, dinaikkan menjadi CRITICAL. Pada skenario B referensi, empat rule kritis gagal, 28 record dikarantina, tidak ada yang dipublikasikan, watermark tidak maju. Catatan penting dari diagnosis LLM skenario B: task quality_gate berstatus SUCCESS tetapi keputusan gate FAIL — eksekusi task yang sukses tidak berarti data diterima.
- **KONEKSI MODUL SEBELUMNYA:** M3 — profiling, rule, severity, quarantine, gate.
- **CHECKPOINT VALIDASI:** Keputusan gate sesuai kebijakan; quarantine terlihat (agregat) di Streamlit atau monitoring.
- **MASALAH UMUM & PENANGANAN AMAN:** Gate FAIL berulang = cacat di source belum diperbaiki; lihat staging.quarantine (payload berisi PII — gunakan view agregat), perbaiki upstream lalu rerun.
- **DURASI:** 5 menit
- **TRANSISI:** Langkah 4A: DETECT.

### Slide 13 — Step 4A — DETECT flags unusual batches for investigation
_Build & Execute · 5 menit · CORE_

- **TUJUAN:** Peserta menjalankan DETECT dan membaca hasilnya dengan jujur.
- **YANG DIJELASKAN TRAINER:** DETECT memakai metrik batch per hari. Pada skenario C referensi, lonjakan 116 klaim dibanding baseline musiman 22 dan batch hilang (0 vs 17) ditandai oleh detektor statistik robust_seasonal, tetapi tidak oleh Isolation Forest. Ini konsisten dengan known_limitations: baseline statistik yang tepat bisa mengalahkan ML. Anomali tidak memblokir publikasi; statusnya PENDING_REVIEW dan alert dibuat.
- **KONEKSI MODUL SEBELUMNYA:** M3 — anomali statistik vs ML; M5 — DETECT sebagai task.
- **CHECKPOINT VALIDASI:** Model yang dipakai adalah versi ACTIVE; ada baris anomaly_results; keputusan = investigasi.
- **MASALAH UMUM & PENANGANAN AMAN:** NO_ACTIVE_MODEL = model belum diaktifkan (jalankan step11 --activate sebelum workshop). Jangan retrain di jalur inti.
- **DURASI:** 5 menit
- **TRANSISI:** Langkah 4B: ENRICH.

### Slide 14 — Step 4B — ENRICH adds an advisory risk score
_Build & Execute · 6 menit · CORE_

- **TUJUAN:** Peserta melihat output ENRICH dan memvalidasinya.
- **YANG DIJELASKAN TRAINER:** ENRICH menghitung skor risiko untuk klaim valid dari batch yang lolos gate. Setiap baris fact_claim mendapat skor, kategori, versi model, dan waktu inferensi. Pada skenario E referensi 80 klaim diberi skor: 10 HIGH, 20 MEDIUM, 50 LOW, dengan versi model ACTIVE. Klaim historis yang dimuat sebelum model aktif berstatus NOT_SCORED — bukan error. Skor hanya untuk prioritas analitis; tidak pernah mengubah status klaim.
- **KONEKSI MODUL SEBELUMNYA:** M5 — ENRICH; M6 — advisory, pseudonim.
- **CHECKPOINT VALIDASI:** Versi model di fact_claim sama dengan versi ACTIVE di governance.model_registry; customer tampil sebagai customer_pseudo_id.
- **MASALAH UMUM & PENANGANAN AMAN:** Tidak ada skor baru = batch BLOCKED atau model tidak aktif; cek status run dan registry.
- **DURASI:** 6 menit
- **TRANSISI:** Langkah 4C: DIAGNOSE.

### Slide 15 — Step 4C — DIAGNOSE drafts; a human decides
_Build & Execute · 8 menit · CORE_

- **TUJUAN:** Peserta memakai LLM sebagai asisten investigasi, bukan pengambil keputusan.
- **YANG DIJELASKAN TRAINER:** Konteks insiden disanitasi di kode sebelum dikirim. Output wajib JSON terstruktur dan divalidasi; human_review_required selalu true. Mode default lab adalah OFFLINE_MOCK — selalu diberi label dan tidak membuktikan penalaran LLM. Bukti REAL_API tersedia di skenario B dan D referensi. Diagnosis tidak pernah menyembunyikan status asli: run tetap BLOCKED atau FAILED.
- **KONEKSI MODUL SEBELUMNYA:** M5 — DIAGNOSE; M6 — sanitasi, prompt injection, output validation.
- **AKSI PESERTA:** Di lembar kerja, tandai mana fakta (observed_evidence) dan mana hipotesis (possible_root_causes). Ada hipotesis keliru? Putuskan: approve remediation, reject, atau investigasi lanjut, beserta alasan.
- **PANDUAN FASILITATOR TEKNIS:** REAL_API hanya dengan key latihan dari trainer; jangan menampilkan key. Latensi 36–135 detik — jalankan sambil kelompok membaca evidence.
- **CHECKPOINT VALIDASI:** validation_status VALID; mode tercatat (REAL_API / OFFLINE_MOCK / FALLBACK); keputusan manusia tertulis.
- **MASALAH UMUM & PENANGANAN AMAN:** Selalu OFFLINE_MOCK_FALLBACK = API gagal atau key tidak ada; lanjutkan dengan mock berlabel atau tunjukkan bukti REAL_API dari scenario_B.json.
- **DURASI:** 8 menit
- **TRANSISI:** Langkah 5: orkestrasi.

### Slide 16 — Step 5 — Airflow runs the same tasks as one workflow
_Orchestrate & Monitor · 9 menit · CORE_

- **TUJUAN:** Peserta melihat semua langkah sebagai satu workflow.
- **YANG DIJELASKAN TRAINER:** DAG msig_04_main_ai_pipeline menjalankan task yang sama dengan langkah 1–4. profile, great_expectations, dan batch_metrics berjalan paralel setelah transform; anomaly_inference bergantung pada batch_metrics; semua bertemu di quality_gate. gate_branch memilih jalur publish atau jalur blocked. Jalur kegagalan memakai trigger rule one_failed. max_active_runs=1 mencegah dua run bersamaan.
- **KONEKSI MODUL SEBELUMNYA:** M5 — DAG, branching, trigger rule; M4 — retry.
- **AKSI DEMO TRAINER:** Jalur Lengkap: `bash 09_Airflow_Orchestration/airflow.sh start`, buka UI (password dari .env, jangan ditampilkan), trigger lewat af_api. Untuk melihat jalur gagal: Trigger DAG w/ config `{"inject": "fatal:warehouse_publish"}`.
- **PANDUAN FASILITATOR TEKNIS:** Airflow tidak berjalan native di Windows → WSL2 atau tunjukkan screenshot. Jangan jalankan DAG dan runner Python bersamaan pada DB yang sama. DAG tidak muncul: tunggu ±30 detik; `bash 09_Airflow_Orchestration/airflow.sh cli dags list-import-errors`.
- **CHECKPOINT VALIDASI:** Task jalur PASS sukses, jalur lain skipped; reconciliation PASS; commit_watermark sukses.
- **DURASI:** 9 menit
- **TRANSISI:** Langkah 6: monitoring.

### Slide 17 — Step 6 — Monitoring: did it run, is data fresh, act?
_Orchestrate & Monitor · 7 menit · CORE_

- **TUJUAN:** Monitoring dipakai untuk keputusan, bukan sekadar grafik.
- **YANG DIJELASKAN TRAINER:** Jawab enam pertanyaan: apakah run sukses, apakah data terbaru sudah terbit, apakah semua record terhitung (rekonsiliasi), adakah error kritis, adakah task AI gagal, perlukah investigasi. Jalur Inti memakai Streamlit dan tabel monitoring; Jalur Lengkap memakai Prometheus dan Grafana.
- **KONEKSI MODUL SEBELUMNYA:** M4 — metrik, alert, dashboard.
- **CARA MEMBACA VISUAL:** Screenshot Grafana referensi: overview pipeline dan dashboard AI & incidents (misalnya LLM requests per mode, antrean human review). Itu bukti referensi trainer.
- **PANDUAN FASILITATOR TEKNIS:** Port terpakai (8080/9090/3000/9108/8501): `lsof -iTCP:<port> -sTCP:LISTEN` lalu hentikan proses lama atau `observability.sh stop`. Grafana tanpa data: jalankan step15 lalu refresh.
- **CHECKPOINT VALIDASI:** Kelompok menjawab enam pertanyaan dengan angka atau screenshot.
- **DURASI:** 7 menit
- **TRANSISI:** Langkah 7: governance.

### Slide 18 — Step 7 — Governance: verify controls, not just list them
_Test & Validate · 3 menit · CORE_

- **TUJUAN:** Membuktikan kontrol governance pada prototipe.
- **YANG DIJELASKAN TRAINER:** step19 menjalankan 36 pemeriksaan di database lab, termasuk 23 uji hak akses. Hasil referensi 36/36 PASS. Lalu isi checklist M6: kontrol yang ada, yang terverifikasi, yang belum, dan celah. Ingat: menyelesaikan workshop tidak membuktikan kepatuhan regulasi.
- **KONEKSI MODUL SEBELUMNYA:** M6 — governance checklist.
- **CHECKPOINT VALIDASI:** Laporan PASS; minimal tiga baris checklist berisi bukti.
- **MASALAH UMUM & PENANGANAN AMAN:** Exit 5 = ada pemeriksaan gagal; baca laporan, jangan dianggap lulus.
- **DURASI:** 3 menit
- **TRANSISI:** Aplikasi Streamlit.

### Slide 19 — The app shows the pipeline's results — it is not the pipeline
_Test & Validate · 2 menit · CORE_

- **TUJUAN:** Peserta memakai aplikasi untuk melihat hasil, dan tahu batasnya.
- **YANG DIJELASKAN TRAINER:** Aplikasi Streamlit membaca hasil yang tersimpan di database dan artefak. Ia juga bisa memicu run dan injeksi skenario (dengan checkbox konfirmasi), tetapi aksi tulis belum dieksekusi dalam pengujian — hanya render halaman yang diuji (27 tes). Aplikasi yang tampil baik tidak membuktikan setiap komponen pipeline andal; bukti tetap dari run, rekonsiliasi, dan uji skenario.
- **KONEKSI MODUL SEBELUMNYA:** Semua modul; halaman 1 berisi peta M1–M8.
- **PANDUAN FASILITATOR TEKNIS:** Halaman 1 menampilkan 'Dokumen 01_Architecture belum tersedia' pada screenshot referensi — keterbatasan kecil, bukan error pipeline. Halaman 11 DOWN = layanan Jalur Lengkap belum start.
- **DURASI:** 2 menit
- **TRANSISI:** Uji skenario.

### Slide 20 — Test normal and abnormal behaviour — predict, run, compare
_Test & Validate · 5 menit · CORE_

- **TUJUAN:** Menguji perilaku normal dan abnormal secara terukur.
- **YANG DIJELASKAN TRAINER:** step20 menjalankan skenario yang reproducible dan menulis setiap ekspektasi dengan status lulus dan nilai aktual. Hasil referensi trainer 39/39 — itu bukan hasil kelompok. Kelompok menjalankan A (normal) dan satu skenario abnormal, lalu membandingkan dengan prediksi.
- **AKSI PESERTA:** Jalankan `python 11_End_To_End_Workshop/step20_run_end_to_end.py --scenarios A B` (ganti B sesuai skenario). Untuk G: buat data V2 dulu (`python 02_Synthetic_Data/step01_generate_synthetic_data.py --version v2 --size medium`), G memakai database terpisah dan ±23 detik.
- **PANDUAN FASILITATOR TEKNIS:** Skenario mengubah data sintetis (hari bisnis baru). Bila hasil 'aneh', itu bahan diskusi. Reset database: Lab M1 Langkah 2–4. B dan D dengan REAL_API butuh 1–2 menit per diagnosis.
- **CHECKPOINT VALIDASI:** `python 17_Praktikum/cek.py M7` → skenario dijalankan, ekspektasi terpenuhi, lembar kerja terisi.
- **MASALAH UMUM & PENANGANAN AMAN:** Exit 6 = ada ekspektasi gagal → baca scenario_<X>.json bagian checks; jangan laporkan sebagai lulus.
- **DURASI:** 5 menit
- **TRANSISI:** Kriteria penerimaan prototipe.

### Slide 21 — Acceptance: never 'passed' without evidence
_Demonstrate · 4 menit · CORE_

- **TUJUAN:** Penerimaan prototipe berbasis bukti.
- **YANG DIJELASKAN TRAINER:** Lima area penerimaan. Status 'Passed' hanya bila ada bukti (file, angka, screenshot). Bedakan fungsi aplikasi, implementasi teknis yang tervalidasi, kesiapan workshop, dan kesiapan produksi. Prototipe edukatif tidak otomatis siap produksi.
- **CHECKPOINT VALIDASI:** Trainer memeriksa acak satu baris 'Passed' per kelompok.
- **DURASI:** 4 menit
- **TRANSISI:** Deliverable untuk M8.

### Slide 22 — Hand-over for M8: six short evidence blocks
_Demonstrate · 2 menit · CORE_

- **TUJUAN:** Kelompok siap untuk M8 tanpa dokumentasi berlebihan.
- **YANG DIJELASKAN TRAINER:** Enam blok singkat. Cukup lembar kerja M7, file JSON skenario, dan 2–3 screenshot. Semua akan dipindah ke template presentasi M8.
- **DURASI:** 2 menit
- **TRANSISI:** Troubleshooting dan fallback.

### Slide 23 — When something breaks: diagnose safely, fall back honestly
_Demonstrate · 1 menit · CORE_

- **TUJUAN:** Workshop tetap berjalan saat lingkungan bermasalah.
- **YANG DIJELASKAN TRAINER:** Masalah yang paling sering dan penanganannya diambil dari troubleshooting.md dan PERSIAPAN.md proyek. Jika komponen opsional tidak tersedia, pakai bukti rekaman berlabel; jangan pernah menyebutnya eksekusi live.
- **PANDUAN FASILITATOR TEKNIS:** Eskalasi: setelah satu kali coba ulang gagal, fasilitator mengambil alih; bila >5 menit, pindahkan kelompok ke fallback. Jangan menampilkan .env saat memperbaiki koneksi.
- **DURASI:** 1 menit (rujukan selama workshop)
- **TRANSISI:** Ringkasan dan persiapan M8.

### Slide 24 — What you built and validated — and what M8 will ask
_Demonstrate · 3 menit · CORE_

- **TUJUAN:** Menutup M7 dan menyiapkan M8.
- **YANG DIJELASKAN TRAINER:** Rangkum enam kemampuan yang sudah dijalankan dan divalidasi. Output resmi: Working Prototype. Di M8 setiap kelompok menjelaskan masalah, solusi, arsitektur, AI, demo, bukti uji, governance, keterbatasan, lalu menerima feedback.
- **DURASI:** 3 menit
- **TRANSISI:** Istirahat, lalu M8 — Presentation & Discussion pukul 14.45.

### Slide 25 — References
_References · 0 menit · OPSIONAL_

- **TUJUAN:** Daftar rujukan.
- **YANG DIJELASKAN TRAINER:** Semua fakta implementasi berasal dari proyek. Dokumentasi resmi hanya mendukung mekanisme (DAG, trigger rule, alert, profiling, validasi).
- **DURASI:** 0 menit (opsional)
- **TRANSISI:** Akhir deck.
