# Catatan Trainer — Praktikum M1–M8

[← Panduan utama](README.md)

> **Catatan:** File ini, folder `kunci/`, dan `buat_paket_peserta.py` **tidak** ikut dalam paket peserta.
> Semua command dijalankan dari root proyek dengan venv aktif.

Isi: 1. Paket peserta · 2. Kebijakan kunci & hint · 3. Jadwal & urutan mengajar · 4. Panduan per modul (konsep, demo,
pertanyaan) · 5. Miskonsepsi umum · 6. Error teknis umum · 7. Recovery & SAFE RESET · 8. Kebijakan LLM / API key ·
9. Fasilitasi workshop M7 · 10. Rubrik penilaian · 11. Hasil verifikasi · 12. Perbaikan dari verifikasi

## 1. Menyiapkan paket untuk peserta

> **Perhatian:** Command ini membuat file ZIP di folder `dist/`. Tidak menyentuh database.

```bash
python 17_Praktikum/buat_paket_peserta.py
python 17_Praktikum/buat_paket_peserta.py --dengan-kunci
```

Command pertama menghasilkan `dist/MSIG_AI_DE_Praktikum_peserta.zip` (tanpa kunci), command kedua
`dist/MSIG_AI_DE_Praktikum_trainer.zip`.

Paket **tidak** memuat: `.env`, venv, data hasil generate, `trainer_only/` (ground truth), runtime, outputs, evidence
trainer (isi `15_Execution_Evidence/` selain README), artefak model, dan khusus paket peserta: folder `kunci/`,
`CATATAN_TRAINER.md`, dan `buat_paket_peserta.py`. Paket ditolak bila pemindai menemukan pola secret
(`sk-or-v1-…`, `sk-ant-…`, `sb_secret_…`). Ukuran ±0,4 MB, 259 file.

Akibatnya: peserta harus membuat evidence sendiri. Di mesin trainer, `cek.py M7` bisa lulus tanpa menjalankan apa pun
karena `15_Execution_Evidence/11_scenarios/scenario_*.json` trainer sudah ada; di laptop peserta file itu baru muncul
setelah `step20_run_end_to_end.py` dijalankan.

Generator data juga menulis `02_Synthetic_Data/trainer_only/` di laptop peserta. Isinya sintetis, tetapi sebaiknya tidak
dibahas sebelum M3/M5 selesai, karena berisi label "jawaban" anomali/risiko.

## 2. Kebijakan kunci jawaban & hint bertahap

- LAB.md **tidak** memuat jawaban siap tempel. Setiap latihan memberi hint bertahap (`<details>` Hint 1 → 2 → 3).
  Hint 3 berupa kerangka/pseudocode, bukan jawaban.
- Jawaban lengkap hanya di `kunci/`, dengan penjelasan: mengapa benar, kesalahan umum, alternatif yang valid.
- Urutan bantuan di kelas: (1) minta peserta membaca pesan error/`cek.py` dan Hint 1; (2) tanyakan apa yang sudah
  dicoba; (3) arahkan ke Hint 2–3; (4) bila masih buntu setelah ±10 menit, tunjukkan potongan kunci di layar trainer,
  **jangan** kirim file kunci. Untuk peserta yang tertinggal jauh, prioritaskan langkah wajib (yang menghasilkan
  data/evidence untuk modul berikutnya); latihan bisa menyusul.
- Lembar kerja Markdown (M1, M4, M6, M7, M8): contoh di `kunci/` adalah contoh isian, bukan satu-satunya jawaban.
  Nilai penalaran dan bukti, bukan kecocokan angka.
- Periksa kunci di mesin trainer:

```bash
python 17_Praktikum/cek.py semua --kunci
```

Baseline mesin trainer: semua lulus kecuali dua pemeriksaan yang bergantung state lingkungan: M3.3 (rule peserta belum
dievaluasi pipeline karena `MSIG_EXTRA_RULES` belum di-set) dan M6.3 (role `msig_lab_auditor` belum dibuat di DB ini).

## 3. Jadwal & urutan mengajar (2 hari)

| Hari | Sesi | Lab | Durasi | Catatan |
|---|---|---|---|---|
| H-3 | email persiapan + `PERSIAPAN.md` | 00 | peserta ±45 mnt | minta screenshot `cek_lingkungan.py` |
| 1 pagi | M1 Fundamentals | create DB, load, full load, incremental, latihan watermark | 90 mnt | |
| 1 pagi | M2 AI-Assisted SQL | + asisten AI peserta | 90 mnt | claude.ai paket gratis cukup untuk alur salin-tempel |
| 1 siang | M3 DQ & Anomaly | | 90 mnt | |
| 1 sore | M4 Reliability | demo trainer Prometheus/Grafana untuk Jalur Inti | 60–75 mnt | |
| 2 pagi | M5 AI Workflow | demo trainer Airflow untuk Jalur Inti | 90 mnt | |
| 2 pagi | M6 Governance | | 60 mnt | |
| 2 siang | M7 Workshop | kelompok | 120 mnt | lihat bagian 9 |
| 2 sore | M8 Presentasi | | 60–90 mnt | lihat `18_M8_Presentation/M8_Trainer_Facilitation_Guide.md` |

Pola setiap modul: **konsep 10–15 menit → demo trainer 5–10 menit → lab peserta → diskusi 5 menit**.

## 4. Panduan per modul

Command di bawah adalah command demo di mesin trainer. Tanda **(write)** = menulis ke database trainer.

### M1 — Fundamentals

- **Konsep sebelum lab:** 5 schema (source, staging, warehouse, monitoring, governance); full vs incremental;
  composite watermark (`updated_at`, pk) dan mengapa di-commit **setelah** publish + reconciliation; idempotency.
- **Demo:** buka `msig_de/pipeline.py` (docstring 19 task), lalu jalankan (write):
  `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --rerun`.
  Tunjukkan `rerun_extracted 0` dan `idempotent true`, lalu Streamlit halaman 4 (*Committed watermarks*).
- **Pertanyaan yang sering muncul:** "Kenapa tidak pakai `max(updated_at)` saja?" (baris dengan timestamp sama bisa
  terlewat → composite pk). "Kalau run gagal di tengah, data hilang?" (tidak; watermark tidak bergerak).

### M2 — AI-Assisted SQL

- **Konsep:** metadata tanpa baris data; grain dan fan-out join; AI menulis, manusia memverifikasi.
- **Demo:** `python 05_AI_Assisted_SQL/step06b_validate_sql_pairs.py` (7 pasangan SQL contoh tetap), lalu
  `python 17_Praktikum/cek.py M2` untuk menunjukkan verifikasi independen sebagai `msig_analyst`.
- **Pertanyaan:** "Apakah step06b memeriksa SQL dari AI saya?" (tidak; lihat bagian 5). "Apakah folder
  `ai_workspace` aman?" (lihat bagian 5: working directory ≠ sandbox).

### M3 — Data Quality & Anomaly

- **Konsep:** profiling (mendeskripsikan) vs rule (memutuskan) vs anomali (memicu investigasi); severity
  WARNING/ERROR/CRITICAL dan eskalasi ERROR → CRITICAL (> 5% dan ≥ 5 baris); robust seasonal vs Isolation Forest.
- **Demo:** Streamlit halaman 6 (rule per run, gate decision) dan halaman 7 (volume vs baseline, skor).
  `06_Data_Quality_Anomaly_Detection/outputs/dq/data_quality_checklist.md`.
- **Pertanyaan:** "Kenapa Isolation Forest kalah dari statistik?" (data harian sedikit, pola musiman; jawaban jujur
  bernilai). "Skor negatif berarti?" (normal).

### M4 — Pipeline Reliability

- **Konsep:** exporter → Prometheus (scrape 15 dtk, rules) → Grafana (2 datasource: Prometheus untuk stat, MonitoringDB
  SQL untuk riwayat); alert mengikuti kondisi terbaru; retry vs NO_RETRY.
- **Demo:** `bash 13_Infrastructure/native/observability.sh status`, lalu (write)
  `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject fatal:warehouse_publish`.
  Buka Prometheus `/alerts` (`PipelineRunFailed`), lalu pulihkan (write) dengan
  `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py`.
- **Pertanyaan:** "Perlukah `build_dashboards.py` dijadwalkan?" (tidak). "Exporter dijalankan kapan?" (service terus berjalan).

### M5 — AI Pipeline Workflow

- **Konsep:** Detect (sebelum gate) / Enrich (setelah gate) / Diagnose (saat gagal); output LLM harus JSON valid
  (pydantic), `human_review_required` selalu true; OFFLINE_MOCK = aturan keyword, bukan LLM.
- **Demo (write):** `step05_incremental_load.py --simulate 1 --inject-source dq_failure` → BLOCKED;
  Streamlit halaman 9 (fakta vs hipotesis); `python 17_Praktikum/jalankan_sql.py 17_Praktikum/M5_AI_Pipeline_Workflow/perbaiki_upstream.sql --tampil`;
  rerun `step05_incremental_load.py`. Airflow: `bash 09_Airflow_Orchestration/airflow.sh status`, Graph view `msig_04_main_ai_pipeline`.
- **Pertanyaan:** "Kenapa LLM tidak langsung memperbaiki data?" (tidak punya akses DB/tool; hanya saran; tanggung jawab manusia).

### M6 — Governance & Security

- **Konsep:** least privilege (7 role NOLOGIN + `SET LOCAL ROLE`), masking vs pseudonimisasi vs redaksi, sanitasi
  payload LLM, audit log.
- **Demo (write: audit log):** `python 10_AI_Governance_Security/step19_execute_governance_checks.py`; tunjukkan operasi
  DENIED. `step19b_retention_and_backup.py` tanpa `--apply` hanya dry-run + backup terverifikasi.
- **Pertanyaan:** "Apakah ini sudah compliant?" (tidak ada klaim compliance; sebutkan celah: `.env`, owner login, tanpa RLS).

### M7 — Workshop & M8 — Presentasi

Lihat bagian 9 dan 10, serta `18_M7_Presentation/M7_Trainer_Workshop_Guide.md` dan
`18_M8_Presentation/M8_Trainer_Facilitation_Guide.md`.

## 5. Miskonsepsi umum (luruskan secara aktif)

| Miskonsepsi | Yang benar |
|---|---|
| Skor Isolation Forest negatif = sangat anomali | score = `-decision_function`; makin tinggi makin aneh, **negatif = normal**; flag bila score > threshold (kuantil 0.95) |
| Anomali = fraud / data harus ditolak | anomali level batch hanya memicu investigasi dan review; tidak memblokir publikasi |
| `step06b_validate_sql_pairs.py` memeriksa SQL buatan AI | step06b hanya memvalidasi 7 pasangan SQL contoh tetap (`pairs.yaml`); SQL AI peserta diperiksa `cek.py M2` |
| Jumlah baris profiling = baseline anomali | profiling mendeskripsikan isi data; baseline anomali = median 4 hari-sama sebelumnya dari `monitoring.batch_metrics` |
| `build_dashboards.py` harus dijadwalkan di Airflow | hanya dijalankan saat desain dashboard berubah; data dashboard selalu live |
| Exporter adalah job yang harus dijalankan berkala | exporter adalah service persisten (:9108) yang meng-query `monitoring.*` setiap kali di-scrape |
| Menjalankan Claude Code di `ai_workspace/` = sandbox | working directory bukan security sandbox; pengaman nyata: metadata tanpa baris data, tanpa credential di folder, GRANT DB, human review |
| Saran LLM yang terstruktur dan VALID pasti benar | VALID hanya berarti formatnya benar; isi bisa keliru (contoh nyata: salah baca 72 vs 149 baris). Human review wajib |
| `quality_gate` SUCCESS = gate lulus | task selesai; keputusannya ada di `gate.json` / `gate_decision` |
| Rerun berbahaya karena bisa dobel | idempotent: watermark + dedup; rerun tanpa perubahan mengekstrak 0 baris |
| Cloud Composer sudah dipakai | hanya rencana adaptasi di `16_Technical_Documentation/airflow_orchestration.md` |
| Split risk model diatur di config | split 2026-01-01 di-hardcode di `risk.train()`; split anomali `anomaly.train_test_split_date` ada di config |

## 6. Error teknis umum

| Gejala | Penyebab | Perbaikan |
|---|---|---|
| `No such file or directory` / `ModuleNotFoundError: msig_de` | command dijalankan dari dalam `latihan/` atau `kunci/` | `cd` ke root proyek; semua path di LAB relatif ke root. (`cek.py` dan `jalankan_sql.py` sendiri pindah ke root otomatis, tetapi skrip `stepXX` tidak) |
| Prompt berubah menjadi `quote>` atau `dquote>` | tanda kutip tidak tertutup saat menempel command | Ctrl+C, tempel ulang satu baris utuh |
| `python` memakai Python sistem | venv belum aktif | aktifkan `.venv` (`source .venv/bin/activate`; Windows `.venv\Scripts\activate`) |
| `connection refused` ke PostgreSQL | service DB mati / `.env` salah | `python 17_Praktikum/00_Persiapan/cek_lingkungan.py` |
| Batch terus BLOCKED | data rusak `dq_failure` belum diperbaiki | `perbaiki_upstream.sql` lalu `step05_incremental_load.py` |
| Grafana kosong | observability mati | `bash 13_Infrastructure/native/observability.sh status` / `start` |
| CLI dan Airflow berjalan bersamaan | dua run berebut watermark yang sama | hentikan salah satu; satu orkestrator per database |
| Karakter rusak di Windows | encoding konsol | skrip praktikum (`cek.py`, `jalankan_sql.py`) memaksa UTF-8 lewat `_labkit.py`; untuk skrip lain set `PYTHONUTF8=1` |

## 7. Recovery & SAFE RESET

### 7.1 Pemulihan ringan di kelas (tanpa reset)

| Situasi | Tindakan |
|---|---|
| Batch BLOCKED karena latihan `dq_failure` | (write) `python 17_Praktikum/jalankan_sql.py 17_Praktikum/M5_AI_Pipeline_Workflow/perbaiki_upstream.sql --tampil`, lalu `python 04_Data_Engineering_Fundamentals/step05_incremental_load.py` |
| Run FAILED karena injeksi | (write) jalankan `step05_incremental_load.py` tanpa `--inject` |
| Peserta tertinggal | jalankan langkah wajib modul sebelumnya; latihan bisa menyusul |
| Model belum aktif (skenario E gagal, risk kosong) | (write) `step11_train_anomaly_model.py --activate` dan `step13_train_claim_risk_model.py --activate` |

### 7.2 SAFE RESET (trainer, **sebelum kelas**)

> **Perhatian:** Prosedur ini **destruktif**. `--reset` men-DROP dan membuat ulang kelima schema proyek (source,
> staging, warehouse, monitoring, governance): semua run, evidence di database, model registry, karantina, review,
> dan audit log hilang. Lakukan di mesin trainer sebelum kelas, bukan di tengah sesi, dan jangan saat DAG Airflow berjalan.

Kondisi DB trainer saat ini: jam simulasi sudah maju ke 2026-08-04 dan berisi hari simulasi berulang 2026-08-02..04
dari integration test serta run `pytest_*` (`pytest_prime`, `pytest_fatal`, `pytest_idempotency`, `pytest_recovery`).
Reset menghapus semuanya. Load ulang mengosongkan `source.simulation_clock`, sehingga simulasi pertama setelah reset
kembali ke hari setelah perubahan source terakhir (histori berakhir 2026-06-30 → hari simulasi pertama 2026-07-01).

Urutan (sama dengan `make db`, `make load`, `make full`, `make train`; lihat `Makefile` dan
`16_Technical_Documentation/step_by_step_execution.md` bagian 2–3):

```bash
.venv/bin/python 03_Database_Setup/step02_create_database_schema.py --reset --bench
.venv/bin/python 13_Infrastructure/native/create_readonly_logins.py
.venv/bin/python 03_Database_Setup/step03_load_source_data.py --version v1 --size medium
.venv/bin/python 04_Data_Engineering_Fundamentals/step04_full_load.py
.venv/bin/python 06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py --activate
.venv/bin/python 08_AI_Integration/step13_train_claim_risk_model.py --activate
```

Expected (dari `step_by_step_execution.md`): load `LOADED total_rows 130760`; full load `SUCCESS` dengan rekonsiliasi
PASS; model robust seasonal test F1 0.889, Isolation Forest 0.333, risk model `logistic_regression`.

Tambahan sesuai kebutuhan:

- Data CSV belum ada: `make data` (generate v1/v2/v3 × small/medium) sebelum load.
- Demo benchmark M2 dan skenario V3 memakai DB bench: (write)
  `.venv/bin/python 03_Database_Setup/step03_load_source_data.py --version v1 --size large --db bench`.
- Folder run lama: `make clean-runtime` menghapus `13_Infrastructure/runtime/runs` dan `logs` (evidence tetap).
- Evidence skenario trainer di `15_Execution_Evidence/11_scenarios/` **tidak** dihapus oleh reset database.
- Role buatan peserta (mis. `msig_lab_auditor`) adalah objek level cluster; periksa dan hapus manual bila perlu.
- Setelah reset jangan jalankan `make test` (integration test menulis data sintetis dan memajukan jam simulasi) pada DB demo.

Verifikasi setelah reset (read-only):

```bash
python 17_Praktikum/cek.py M1
python 17_Praktikum/cek.py semua --kunci
```

Untuk laptop peserta, reset yang sama ada di LAB M1 (create DB `--reset` → load → full load) lalu train model dari M3/M5.

## 8. Kebijakan LLM / API key

- Default peserta: `LLM_MODE=OFFLINE_MOCK`. Semua lab lulus tanpa API key, dan output mock selalu berlabel `[OFFLINE_MOCK]`.
- Untuk REAL_API, **jangan** bagikan key pribadi. Buat **satu key latihan per peserta atau per kelompok** dengan
  **batas kredit**, bagikan hanya saat sesi (bukan lewat email/chat grup permanen), lalu cabut setelah kelas.
  Ingatkan peserta: key masuk ke `.env` saja, tidak ke file yang di-commit atau di-screenshot.
- Uji coba REAL_API (`qwen/qwen3.8-flash` via OpenRouter): prompt M2.2 menghasilkan SQL yang benar di percobaan pertama
  (±13 detik). Diagnosis M5 VALID di percobaan pertama (±49 detik). Di step20, diagnosis B ±73 detik dan D ±38 detik.

## 9. Fasilitasi workshop M7

- **Pembagian:** 3–5 orang per kelompok, satu laptop "driver" (sebaiknya Jalur Lengkap). Peran: driver, investigator
  DQ/anomali, investigator observability/AI, penulis lembar kerja. Tukar driver setiap ±30 menit.
- **Distribusi skenario:** kelompok 1–2 = B, 3–4 = D, 5 = C. Kelompok cepat → G.
- **Disiplin prediksi:** periksa bagian 2 lembar kerja sudah terisi sebelum Tahap 4. Prediksi yang meleset adalah bahan
  diskusi terbaik.
- **Checkpoint trainer:** menit ~20 (insiden sudah terjadi, run_id tercatat), ~60 (investigasi selesai), ~90 (safe rerun
  terbukti), ~110 (`cek.py M7` lulus).
- **Pertanyaan pemantik saat berkeliling:** "Tunjukkan buktinya di layar." "Detektor mana yang menandai, dan apakah
  keduanya sepakat?" "Saran AI mana yang kalian tolak?" "Kalau rerun dijalankan dua kali lagi, apa yang berubah?"
- **Hal yang sering terjadi:** alert Prometheus sudah hilang karena rerun sukses (gunakan tabel SQL/Streamlit);
  diagnosis REAL_API lama (1–2 menit), sehingga kelompok lain bisa memakai OFFLINE_MOCK; database tiap kelompok berbeda
  sehingga angka tidak sama dengan LAB.
- **Demo Airflow inject** (`{"inject": "fatal:warehouse_publish"}` pada `msig_04_main_ai_pipeline`) cukup dilakukan
  trainer sekali di layar; jangan bersamaan dengan run CLI di DB yang sama.

## 10. Rubrik penilaian

- **M1–M6:** `cek.py MX` sebagai syarat minimal (lulus/gagal), ditambah diskusi singkat.
- **M7:** `cek.py M7` lulus + kualitas lembar kerja: setiap tahap berisi angka milik kelompok, fakta vs hipotesis
  dipisahkan, keputusan diterima/ditolak beralasan, enam pemeriksaan safe rerun lengkap. Checklist penerimaan:
  `18_M7_Presentation/M7_Working_Prototype_Acceptance_Checklist.md`.
- **M8:** pilih **satu** sebelum sesi: rubrik 6 kriteria di `M8_Presentasi/LAB.md` (M8.5) atau rubrik 8 kategori
  `18_M8_Presentation/M8_Technical_Assessment_Rubric.md`. Pengurang nilai: klaim komponen konseptual sebagai berjalan,
  tidak menyebut mode LLM, angka disalin dari LAB/kunci.

## 11. Hasil verifikasi (2026-12-03)

Diverifikasi di **macOS** (Apple Silicon, Python 3.11.15, PostgreSQL 16.14) dengan cara yang sama seperti peserta:
paket ZIP diekstrak ke folder baru, venv baru (`pip install -r requirements.txt -c requirements.lock.txt` → versi
identik dengan lock), database baru `msig_lab`, lalu semua lab dijalankan berurutan.

| Modul | Hasil `cek.py` (setelah jawaban ditempel) | Catatan |
|---|---|---|
| 00 | `cek_lingkungan.py` 🎉 | |
| M1 | 11/11 | full load 20 dtk; rekonsiliasi 4/4 PASS; rerun 0 baris |
| M2 | 9/9 | termasuk SQL nyata dari Qwen yang cocok dengan referensi |
| M3 | 10/10 | rule peserta ikut dievaluasi pipeline (11 klaim) |
| M4 | 14/14 (termasuk Jalur Lengkap) | alert `PipelineRunFailed` firing < 40 dtk; rerun memulihkan |
| M5 | 17/17 termasuk DAG | DAG peserta dijalankan dengan `airflow dags test`: 20 task SUCCESS |
| M6 | 17/17 | jawaban "terlalu longgar" terbukti tertangkap |
| M7 | 10/10 · skenario A–G + V3 **39/39** | ±34 detik |
| M8 | 1/1 | |
| **Total** | **89/89** `cek.py semua`, 0 dilewati | jawaban peserta (copas) dan `--kunci` |
| Test suite | exit 0 (94 lulus, 1 skip) | di salinan uji |

Hasil di atas berasal dari versi LAB sebelum penulisan ulang ke format hint bertahap. Pemeriksa `cek.py` tidak berubah;
ulangi `cek.py semua --kunci` setelah setiap revisi LAB/kunci.

**Belum diverifikasi:** instalasi dan eksekusi di **Windows** native dan **Linux/WSL2**. Instruksi sudah disiapkan
(perintah lintas OS lewat `python …`, `.env`, `jalankan_sql.py`, `PYTHONUTF8`, `airflow.sh` membaca password DB),
tetapi belum dijalankan di mesin tersebut. **Sangat disarankan: uji coba `PERSIAPAN.md` + Lab M1 di satu laptop
Windows peserta sebelum hari H.** Airflow UI (`airflow.sh start`) di salinan uji tidak dinyalakan agar tidak bentrok
dengan Airflow trainer. Jalur UI sudah tervalidasi sebelumnya lewat matrix 10/10 di proyek utama.

## 12. Perbaikan yang ditemukan saat verifikasi praktikum

| Temuan | Dampak | Perbaikan |
|---|---|---|
| Log JSON gagal ditulis bila data berisi angka ≥ 10 digit (nominal klaim) | baris log hilang (`--- Logging error ---`), pipeline tetap jalan | `msig_de/logging_utils.py`: sanitasi per nilai, JSON selalu valid |
| Qwen mengembalikan `supporting_evidence` sebagai array | diagnosis REAL_API sering jatuh ke fallback mock | prompt menyebut tipe string; validator menggabungkan list string |
| `step10` setelah rerun kosong menghasilkan checklist "n/a" | checklist M3 tidak informatif | opsi `--run-type FULL` |
| `step20` memakai path venv macOS & nama DB V2 tetap | gagal di Windows / bentrok DB | `sys.executable`; DB V2 = `<LOCAL_DB_NAME>_v2` |
| `observability.sh` dan `airflow.sh` khusus Homebrew & tanpa password | gagal di Linux/WSL | deteksi `GRAFANA_HOME`, password DB dari `.env`, `airflow.sh install` |
