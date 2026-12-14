# M6 — AI Governance & Security · Panduan Mengajar Trainer

> **KHUSUS TRAINER — tidak masuk paket peserta.** Dokumen ini memuat jawaban knowledge check dan jawaban pertanyaan diskusi. Speaker notes di deck hanya memuat pertanyaannya.

Modul: Day 2 · M6 · 10.15–11.45 (slot 90 menit) · Applied AI Enterprise Training Program — AI for Data Engineering · MSIG Life × MAXY Academy
Deck: `M6_AI_Governance_and_Security_MSIG.pptx` (37 slide, bahasa Inggris) dan `M6_AI_Governance_and_Security_MSIG_ID.pptx` (37 slide, Bahasa Indonesia; urutan dan speaker notes sama). Dibangun oleh `build/build_M6.py` dari baseline 35 slide (edisi ringkas maks. 40 slide; tipografi body 20 pt). Speaker notes = bagian 11 dokumen ini (tanpa jawaban).

> Semua data, role, uji, dan skenario berasal dari proyek pelatihan SINTETIS. Materi ini **bukan** arsitektur keamanan MSIG Life, bukan kebijakan tata kelola MSIG, dan bukan status kepatuhan regulasi MSIG. Hasil 36/36 PASS hanya berlaku untuk database latihan lokal (PostgreSQL 16). Jangan membuka atau menampilkan `.env`, kredensial, `13_Infrastructure/docker/secrets/`, folder `kunci/`, atau `02_Synthetic_Data/trainer_only/`. Jangan menjalankan uji keamanan terhadap sistem produksi. Bahan regulasi adalah orientasi, bukan nasihat hukum.

## 1. Prinsip mengajar

**"Security is not only about preventing unauthorized access. It is also about controlling authorized access, AI behavior, data usage, and downstream actions."**

Mulai dari pipeline yang sudah dibangun di M1–M5, bukan dari undang-undang. Setiap slide teknis baru memakai pola: **konsep → implementasi di kode (file + fungsi) → contoh nyata → output nyata → kesalahan umum → praktik**. Untuk setiap kontrol: apa yang dilindungi → apa yang bisa salah → kontrol → lokasi implementasi → cara uji → bukti → risiko residual.

Selalu bedakan: kebijakan vs kontrol terimplementasi · terimplementasi vs teruji · uji kontrol vs asesmen kepatuhan · validasi format output AI vs verifikasi fakta · rekomendasi AI vs aksi yang diotorisasi · **kontrol kenyamanan vs batas keamanan** (slide 28).


## 2. Alur cerita (37 slide, edisi ringkas)

1. **Pembuka & fondasi** (1–4): posisi M6 + tujuan yang bisa dibuktikan (2); paparan risiko per tahap pipeline (3); empat pekerjaan + rantai risiko (4).
2. **Pilar 1 — Data Privacy** (5–11): empat level persis seperti `contracts.py` (5); tag PERSONAL vs SENSITIVE (6); `register_classification()` → protection rule (7); masking/redaksi/pseudonimisasi dengan before/after nyata (8); sanitasi metadata step06 (9); yang boleh/tidak boleh ke AI (10); sanitasi teks sebelum LLM (11).
3. **Pilar 2 — Access Control** (12–19): tujuh role NOLOGIN (12); matriks role → skema dari catalog (13); grant kolom analis 11/20 + before/after view masked (14); `role_session()` (15); 23/23 uji privilege (16); **Demo B** (17); tiga lapis read-only (18); SQL yang ditolak guard (19).
4. **Secrets** (20). **Pilar 3 — AI risk & GenAI** (21–24): risiko AI + register; prompt injection; output LLM yang ditolak validator; **Demo C** (opsional).
5. **ML governance & oversight** (25–26); **audit** (27).
6. **Batas keamanan** (28–29): folder isolation, UI hiding, prompt instruction BUKAN batas keamanan; keterbatasan login owner + SET LOCAL ROLE.
7. **Framework & skenario** (30–31, opsional) → **knowledge check** (32, enam pertanyaan) → **Demo A** (33) → praktik terbimbing 15 menit (34) → Governance Checklist (35) → ringkasan + M7 (36) → referensi (37).

Edisi sebelumnya (58 slide) diringkas: slide yang membawa pesan sama digabung (mis. baseline 4+5, 16+17, 18+19, 23+24, 25+26, 27+35, 28+29), tiga knowledge check digabung menjadi satu slide, dan detail yang dipotong dari slide dipindah ke speaker notes (bagian "MATERI DARI SLIDE YANG DIGABUNG" dan "DETAIL YANG DIPINDAH DARI SLIDE KE NOTES") serta ke Storyboard.

## 3. Alokasi waktu

Lengkap = **90 menit**; inti = **84,5 menit** (slide OPSIONAL: 24 Demo C, 30 regulasi, 31 skenario). Sisa ±5 menit dipakai sebagai cadangan tanya jawab.

| Bagian | Slide | Menit |
|---|---|---:|
| Pembuka + fondasi | 1–4 | 7 |
| C. Pilar 1 — Data Privacy | 5–11 | 16 |
| D. Pilar 2 — Access Control (+Demo B) | 12–19 | 17,5 |
| E. Secrets | 20 | 2 |
| F–G. AI risk & GenAI (+Demo C opsional) | 21–24 | 9,5 |
| H. ML governance & oversight | 25–26 | 3,5 |
| J. Auditability | 27 | 2 |
| K. Batas keamanan & keterbatasan | 28–29 | 5 |
| L–M. Framework, skenario (opsional) | 30–31 | 2,5 |
| Knowledge check | 32 | 3,5 |
| N–O. Demo A, praktik 15 menit, checklist | 33–35 | 20 |
| P. Ringkasan, referensi | 36–37 | 1,5 |
| **Total** | | **90** |

Bila terlambat: lewati 24, 30, 31; KC cukup Q1, Q4, Q6; Demo A ditunjukkan dari laporan yang sudah ada (`outputs/governance_checklist_results.md`) tanpa menjalankan ulang; Latihan M6.3 menjadi pekerjaan rumah.

## 4. Panduan demo & praktik — perintah dari LAB.md / README

| Slide | Kegiatan | Perintah / file | Output yang diharapkan | Catatan keamanan |
|---|---|---|---|---|
| 17 · Demo B | Buktikan grant kolom | DB client ke `msig_ai_de` lokal: `BEGIN; SET LOCAL ROLE msig_analyst; SELECT email FROM warehouse.dim_customer LIMIT 1; ROLLBACK;` · `has_column_privilege('msig_analyst','warehouse.dim_customer','email','SELECT')` · sebagai analis `SELECT email_masked FROM warehouse.v_customer_masked LIMIT 1;` | `ERROR: permission denied for table dim_customer` · `f` · nilai ter-mask | Tidak ada tulis; jangan tampilkan `.env` |
| 24 · Demo C (opsional) | Guardrail di kode | `.venv/bin/python -c "from msig_de.security import sanitize_text as s; print(s('NIK 9999000000000001 password=x'))"` · `15_Execution_Evidence/08_ai/step18_validate_ai_output.json` · Streamlit Incident & Human Review | `NIK [REDACTED_NATIONAL_ID] password=[REDACTED]` · 3 kasus `accepted: false` · diagnosis VALID tetap PENDING | String fiktif; tanpa panggilan LLM |
| 33 · Demo A | 36 governance check | `.venv/bin/python 10_AI_Governance_Security/step19_execute_governance_checks.py` lalu `python 17_Praktikum/cek.py M6` | 36/36 PASS (23 privilege: 10 ALLOWED + 13 DENIED; 13 cek lain); exit 5 bila FAIL | **Menulis 36 baris audit_log** — hanya di DB latihan; alternatif: tunjukkan laporan yang ada |
| 34 · praktik 0–2 | Baca tugas | `17_Praktikum/M6_Governance_Security/LAB.md` (Latihan M6.3) | — | — |
| 34 · 2–9 | Tulis SQL | `latihan/m6_role_auditor.sql` | USAGE + SELECT hanya pada objek yang dibutuhkan; tanpa GRANT ALL | — |
| 34 · 9–12 | Jalankan & cek | `python 17_Praktikum/jalankan_sql.py 17_Praktikum/M6_Governance_Security/latihan/m6_role_auditor.sql` → `python 17_Praktikum/cek.py M6` | msig_lab_auditor: 3 ALLOWED + 5 DENIED | — |
| 34 · 12–15 | Checklist | `latihan/m6_governance_checklist.md` / `M6_Governance_Checklist.md` | 3 baris: kontrol, uji, bukti, status, residual | Status jujur |
| opsional | Retensi (M6.2) | `step19b_retention_and_backup.py` | DRY_RUN, 0 baris eligible | Trainer saja (menulis audit_log) |
| PR | M6.4, M6.5 | `latihan/m6_privasi.py` (6 kasus); checklist bagian D | `cek.py M6` | — |

LAB lengkap ±60 menit; slot praktik 15 menit. LAB.md menulis `python`; README memakai `.venv/bin/python`. Jangan menampilkan `kunci/`.

## 5. Fakta proyek yang perlu dikuasai trainer (terverifikasi 13 Des 2026, query read-only)

- **Klasifikasi** (`msig_de/contracts.py` konstanta C/I/P/R; `register_classification()` di `03_Database_Setup/step03_load_source_data.py`): 117 kolom source — PUBLIC 10, INTERNAL 73, CONFIDENTIAL 24, RESTRICTED 10. Tag: PERSONAL 17, SENSITIVE 4; hanya-personal 14, keduanya 3 (diagnosis_code, bank_account_number, income_band), hanya-sensitive 1 (claim_type), tanpa tag 99.
- **Protection rule**: `EXCLUDE` bila restricted+sensitive (2) · `PSEUDONYMIZE` untuk national_id (1, berdasarkan nama kolom) · `MASK` bila restricted (7) · `GENERALIZE` bila personal (7) · `NONE` (100). `ai_metadata_allowed` = true untuk 117; `ai_values_allowed` = false untuk 18.
- **Role**: 7 role NOLOGIN + `msig_grafana_reader` (LOGIN, anggota msig_monitoring_viewer). Matriks catalog: source_reader source R 13/13 · staging_processor source R 13/13, staging RW 25/28, warehouse R 13/13, monitoring RW 11/12, governance R2/INS3 · publisher staging R 25/28, warehouse RW 13/13, monitoring RW 11/12 · analyst warehouse R 12/13 + 11 kolom dim_customer · monitoring_viewer/grafana_reader monitoring R 12/12 + 5 kolom human_review · governance_reviewer staging R 1/28 + UPD, monitoring R 12/12 + UPD, governance R 5/5 + INS · metadata_preparer hanya USAGE (source, warehouse). Tiga tabel `staging.stream_*` tanpa grant untuk role mana pun.
- **Analyst tidak bisa membaca 9 dari 20 kolom dim_customer**: full_name, email, phone_number, customer_code, customer_id, is_duplicate_suspect, source_updated_at, loaded_run_id, loaded_at.
- **Sesi** (`msig_de/db.py`): login aplikasi = owner (superuser, BYPASSRLS di mesin build); `role_session()` menjalankan `SET LOCAL ROLE` setelah cek `ALLOWED_ROLES`. Engine owner dipakai langsung di model_registry, runtime, incidents, simulator, pipeline, training_tasks.
- **Uji** (step19): 36/36 PASS = 23 privilege (10 ALLOWED, 13 DENIED) + 13 cek lain; token pseudonim contoh `PER_2065413f7bd7bceb`; 3.306 pelanggan dipseudonimkan. Scenario F: 13 operasi DENIED, 144 baris audit.
- **audit_log**: GOVERNANCE_CHECK 144 (PASS 52 / DENIED 52 / ALLOWED 40 = 4 eksekusi × 36), MODEL_ACTIVATE 2, RETENTION_DRY_RUN 1, HUMAN_REVIEW_DECISION 0.
- **human_review**: 50 PENDING (21 INCIDENT, 21 LLM_DIAGNOSIS, 8 QUARANTINE_BATCH), 0 diputuskan. **llm_interactions**: 21 baris, semua VALID (7 REAL_API, 2 OFFLINE_MOCK_FALLBACK, 12 OFFLINE_MOCK).
- **Model registry**: 2 ACTIVE (batch_anomaly_iforest, claim_risk_classifier) + 6 CANDIDATE.
- **Sanitizer** (`sanitize_text`, `build_payload`): placeholder `[REDACTED_NATIONAL_ID]`, `postgresql://[REDACTED_DSN]`, `host=[REDACTED]`, `[REDACTED_EMAIL]`, `[REDACTED_PHONE]`, `[FILTERED_INSTRUCTION]`. Nomor telepon berspasi ("0812 0000 0099") **tidak** diredaksi. Batas log 4000 karakter; `llm.max_input_chars` 12000; `llm.max_retries` 2 (3 percobaan).
- **SQL guard** (`12_Application/learning/sqlcheck.py`): pesan "Hanya SELECT / WITH yang diizinkan", "Hanya satu statement yang diizinkan", "Kata kunci tidak diizinkan: SET_CONFIG". `run_readonly`: transaksi READ ONLY + SET LOCAL ROLE + statement_timeout + selalu rollback.
- **step18**: ditolak malformed_json, missing_keys, bad_severity; diterima dengan catatan policy: human_review_false (dipaksa true), destructive_sql.
- **step06 metadata**: role msig_metadata_preparer; akses baris DENIED untuk 2 tabel; 24 objek, 299 kolom, 28 relasi; 11 komentar dihapus; 4 kolom identitas warehouse dihapus; kolom RESTRICTED source tetap sebagai nama+tipe dengan `ai_may_select=false`; leak check CLEAN; 0 record mentah.
- **auth.py**: Participant Preview hanya tampilan. Batas nyata: paket peserta terpisah (tanpa `kunci/`) dan auth trainer sisi server (PBKDF2 `MSIG_TRAINER_PASSWORD_HASH`, atau `MSIG_TRAINER_LOCAL` hanya di loopback).
- **Retensi & backup** (step19b): retensi DRY_RUN (0 eligible); backup + restore uji terverifikasi (bertentangan dengan catatan YAML).

Rujukan eksternal: lihat `M6_Reference_Register.md` (UU 27/2022, POJK 4/POJK.05/2021, SEOJK 22/SEOJK.05/2021, POJK 22/2023, NIST AI 100-1/600-1, ISO/IEC 27001/42001/23894, OWASP LLM 2025, PostgreSQL, Airflow, joblib).

## 6. Glosarium

| Istilah | Penjelasan singkat |
|---|---|
| Data governance | Aturan kepemilikan, klasifikasi, kualitas, lineage, akses, retensi data |
| AI governance | Inventaris AI, penggunaan yang disetujui, risiko, persetujuan model, kontrol output, pengawasan manusia |
| CIA | Confidentiality, Integrity, Availability |
| Inherent / residual risk | Risiko sebelum / sesudah kontrol |
| Classification | Tingkat kepekaan kolom (PUBLIC…RESTRICTED) + tag |
| Masking | Menyembunyikan sebagian nilai saat ditampilkan |
| Pseudonymization | Mengganti identitas dengan kode tetap; masih data pribadi |
| Anonymization | Identitas tidak dapat dipulihkan secara wajar |
| Tokenization | Penggantian nilai dengan token via brankas |
| Authentication / authorization | Membuktikan identitas / menentukan izin |
| RBAC | Akses berbasis role |
| Least privilege | Hanya izin minimum yang diperlukan tugas |
| RLS | Row-Level Security — penyaringan baris oleh policy |
| Separation of duties | Pemisahan tugas agar satu pihak tidak memproses sekaligus menyetujui |
| Secrets backend | Penyimpanan rahasia terpusat yang diambil saat runtime |
| Prompt injection | Teks data yang diperlakukan model sebagai instruksi |
| Excessive agency | AI diberi wewenang/aksi melebihi kebutuhan |
| Model registry | Catatan versi, hash, status model |
| Human-in-the-loop | Manusia menyetujui sebelum aksi |
| Audit trail | Catatan siapa melakukan apa, kapan, dengan hasil apa |
| Evidence | Hasil uji yang dapat diulang dan disimpan |

## 7. Miskonsepsi yang paling sering muncul

- "Keamanan AI = keamanan model." → Risiko terbesar ada di data, akses, kredensial, dan pemakaian output.
- "Kalau aman berarti patuh." → Kepatuhan perlu asesmen formal.
- "Read-only berarti aman." → Read-only tetap bisa membaca semua data pribadi.
- "Hash = anonim" / "pseudonim = anonim." → Keduanya bisa dihubungkan kembali.
- "Ada view masked, jadi tabel aman." → Hanya bila hak ke tabel asli dicabut.
- "Asisten AI lokal, jadi data tidak keluar." → Inferensi di server penyedia.
- "Cukup minta LLM tidak mengulang data sensitif." → Sanitasi harus di kode.
- ".env aman karena tidak di-commit." → Itu baru satu jalur kebocoran.
- "Terenkripsi berarti privat." → Enkripsi tidak membatasi pembaca berwenang.
- "JSON valid = jawaban benar." → Hanya struktur.
- "Tidak memakai atribut sensitif = adil." → Proksi tetap membawa sinyal.
- "File konfigurasi ada = kontrol efektif." → Perlu uji dan bukti.
- "Checklist lengkap = patuh regulasi." → Bukan.
- "Supabase otomatis aman dengan RLS." → Di proyek RLS tidak dikonfigurasi; kunci service_role melewati RLS.


## 8. Hal yang harus disampaikan dengan jujur (status proyek)

- Supabase **BLOCKED_BY_CREDENTIALS**; semua eksekusi di PostgreSQL 16 lokal. **Tidak ada RLS** dan **tidak ada default privileges** (tabel baru tanpa grant sampai `07_roles_and_grants.sql` dijalankan ulang).
- Pipeline dan aplikasi login sebagai **owner DB** (superuser di mesin build) lalu `SET LOCAL ROLE`; kode yang memakai `get_engine()` langsung (model_registry, runtime, sebagian incidents, simulator, pipeline, training_tasks) berjalan dengan hak owner. `RESET ROLE` hanya diblokir filter `guard()` di halaman SQL Streamlit.
- Tiga tabel `staging.stream_*` tanpa grant untuk role mana pun (temuan catalog, 13 Des 2026).
- PII mentah tetap ada di `warehouse.dim_customer` (dilindungi grant kolom, tidak dihapus). `income_band` ber-tag SENSITIVE tetapi di-grant ke analis; `customer_code` INTERNAL di contract tetapi diperlakukan sebagai identitas oleh step06 dan grant analis.
- `sanitize_text()` tidak meredaksi nomor telepon berspasi ("0812 0000 0099") — redaksi regex terbatas.
- Pseudonim memakai salt di `.env` → masih data pribadi. `.env` bukan vault enterprise; Secret Manager / Vault **ILLUSTRATIVE_ONLY**.
- Deny rules asisten AI = izin alat sisi klien, bukan isolasi OS. Participant Preview = tampilan saja.
- `claim_type` ber-tag SENSITIVE tetapi menjadi fitur model; **tidak ada uji fairness**.
- Antrean human review: **50 PENDING, 0 diputuskan**; tidak ada SLA/eskalasi. HUMAN_REVIEW_DECISION di audit_log = 0.
- Retensi hanya **DRY_RUN**; masa simpan log LLM dan audit log belum ditetapkan; audit log dapat diubah owner (tanpa proteksi tamper).
- Catatan YAML (recovery: "backup/restore procedure not implemented") **bertentangan** dengan evidence restore terverifikasi — inkonsistensi dokumentasi.
- Tidak ada bukti TLS ke database atau enkripsi disk lokal. Rating risk register **ilustratif**. Persetujuan model = langkah script, bukan sign-off formal.
- LAB.md ±60 menit vs slot praktik 15 menit. Baris contoh dan log mentah di slide fiktif.

## 9. Knowledge check — jawaban (slide 32) dan pertanyaan cadangan

**Slide 32 (enam pertanyaan):**
1. **Level, tag, rule customers.email?** RESTRICTED|PERSONAL → protection_rule **MASK** (restricted tanpa sensitive); `ai_values_allowed` = false sehingga nilainya tidak boleh ke AI; nama kolom boleh (metadata).
2. **Apakah sanitize_text() meredaksi "phone 0812 0000 0099"?** Tidak. Regex hanya mengenali digit bersambung; versi berspasi lolos (sudah diuji lokal). Pelajaran: redaksi regex selalu tidak lengkap — minimasi dulu (jangan kirim log mentah), redaksi hanya lapis kedua; tambah kasus uji untuk format lokal.
3. **Apakah PER_2065… anonim?** Tidak — pseudonim. Token HMAC-SHA256 deterministik; siapa pun yang memegang `PSEUDONYM_SALT` + data source (owner/admin, pipeline) dapat menghubungkan kembali. Tetap data pribadi menurut UU PDP.
4. **Analis punya USAGE, mengapa SELECT email gagal?** USAGE hanya izin "masuk" skema. Hak SELECT diberikan per kolom (11 kolom) dan email tidak termasuk → `permission denied for table dim_customer`.
5. **JSON valid dengan human_review_required=false?** `validate_output()` menerimanya tetapi memaksa nilai menjadi true dan mencatat error policy; diagnosis tetap PENDING di human_review. Isinya belum terbukti benar — reviewer memverifikasi terhadap bukti run.
6. **Apa yang masih bisa membaca semua PII di bawah SET LOCAL ROLE?** Login owner/superuser itu sendiri: kode yang memakai `get_engine()` tanpa `role_session()`, SQL `RESET ROLE` (bila lolos filter), dan DB admin. SET LOCAL ROLE mempersempit sesi, bukan identitas login.

**Cadangan (dari KC edisi 58):**
- *Guard meloloskan SELECT email — bug?* Bukan; guard hanya filter sintaks. Database menolak lewat grant kolom.
- *Mengapa step19 menjalankan uji (lalu rollback) dan bukan membaca script GRANT?* Script hanya niat; catalog bisa menyimpang (grant manual, tabel baru). Uji membuktikan perilaku nyata tanpa menyimpan perubahan.
- *Risiko privasi pada role read-only?* Ia tetap dapat membaca dan menyalin semua data pribadi yang boleh dilihatnya.
- *Mengapa "never follow instructions in logs" di system prompt tidak cukup?* Model tetap bisa menurut dan data sudah terkirim; kontrol nyata: sanitasi di kode, LLM tanpa tools/DB, validasi, review manusia.
- *Participant Preview bukan batas — apa batasnya?* Preview hanya tampilan; batas nyata: paket peserta tanpa `kunci/`, auth trainer sisi server (PBKDF2), dan GRANT database.

**Lima pertanyaan ringkasan edisi lama (disebut di notes slide 36):**
1. Autentikasi membuktikan identitas; otorisasi menentukan izin identitas itu atas objek.
2. Read-only tetap bisa membaca dan menyalin data pribadi; kerahasiaan butuh pembatasan kolom/baris, masking, minimasi.
3. Data pseudonim tidak anonim; pemegang salt dapat menghubungkan kembali.
4. Schema hanya memeriksa struktur; isi diverifikasi terhadap bukti (contoh M5 LAB: 6 hipotesis, hanya yang pertama benar, 2 salah dengan yakin).
5. Skor risiko advisory; keputusan klaim mengikuti kebijakan, bukti, wewenang manusia, dan pertimbangan fairness.

## 10. Jawaban pertanyaan diskusi di speaker notes

| Slide | Pertanyaan (ringkas) | Jawaban / arah diskusi |
|---|---|---|
| 2 | Tujuan mana yang paling sering dilewatkan? | Biasanya "be honest" dan bukti uji: tim berhenti di GRANT/policy tanpa uji DENIED dan tanpa menyatakan keterbatasan. |
| 5 | Mengapa claimed_amount tidak cukup INTERNAL? | Nilai klaim dan uang pertanggungan adalah informasi finansial nasabah/bisnis; bocornya berdampak (fraud, privasi) walau tanpa identitas → CONFIDENTIAL. |
| 6 | Kolom mana di tabel klaim Anda yang SENSITIVE? | Diagnosis/ICD, jenis klaim yang mengungkap kondisi, data rekening, penghasilan, data penerima manfaat. Validasi dengan Legal/DPO. |
| 7 | Kolom baru 'npwp' RESTRICTED\|PERSONAL → rule? Cukup? | Otomatis **MASK** (PSEUDONYMIZE hanya untuk nama kolom national_id). Belum cukup: label tidak menegakkan apa pun — perlu grant kolom, view masked, update step06/payload, dan uji DENIED. |
| 8 | Teknik untuk kolom join antar tabel fakta? | Pseudonimisasi (token deterministik tetap bisa di-join); masking merusak nilai sehingga join gagal dan tidak konsisten. |
| 8 | YAML: backup belum ada, evidence: restore terverifikasi? | Benar, inkonsistensi dokumentasi. Bukti eksekusi (retention_backup_*.json) lebih kuat; inkonsistensi itu sendiri temuan tata kelola dokumentasi. |
| 8 | Data pseudonim boleh ke LLM eksternal? | Tetap data pribadi: perlu tujuan sah, persetujuan internal, minimasi, perjanjian vendor. Default proyek: tidak dikirim. |
| 9 | Mengapa nama kolom national_id boleh di metadata? | `ai_metadata_allowed` = true: nama/tipe membantu AI menulis SQL tanpa membuka nilai; `ai_may_select=false` dan grant tetap mencegah pembacaan nilai. |
| 10 | 20 baris contoh klaim tanpa nama ke LLM? | Cek klasifikasi tiap kolom (diagnosis, nominal, kota = tetap pribadi/sensitif), kemungkinan re-identifikasi, persetujuan vendor & tujuan; lebih baik profil teragregasi/sintetis. |
| 11 | Format lain yang lolos regex? | Nomor berspasi/strip, +62, NIK dengan titik, email ter-obfuscate ("budi at example"), nama orang, alamat, nomor polis. |
| 12 | Mengapa staging_processor tidak boleh menulis warehouse? | Pemisahan tugas: publikasi lewat gate & rekonsiliasi oleh publisher; bila processor bisa publish, data gagal DQ bisa lolos dan blast radius kredensial bertambah. |
| 13 | Role paling berbahaya bila bocor? | staging_processor: baca semua source (termasuk RESTRICTED), tulis staging/monitoring, insert governance. Login owner yang dipakai aplikasi jauh lebih berbahaya lagi. |
| 14 | SELECT * oleh analyst? | Gagal seluruhnya: `permission denied for table dim_customer` karena * mencakup kolom tanpa hak; harus menyebut kolom yang diizinkan atau memakai view masked. |
| 14 | Siapa masih bisa melihat email asli? | Owner/admin database, login aplikasi (owner), dan role di jalur proses (staging_processor membaca source). Catat sebagai risiko residual. |
| 15 | get_engine() tanpa role_session()? | Berjalan dengan hak owner (superuser) — semua grant diabaikan; hanya code review/uji yang menangkapnya. |
| 16 | Uji 'analyst read email' menjadi ALLOWED? | Uji FAIL → step19 exit 5. Penyebab: GRANT manual/kolom ditambahkan, GRANT ALL, role ditambah ke grup lain, script grant diubah. |
| 17 | Mengapa BEGIN … ROLLBACK untuk SELECT? | SET LOCAL ROLE hanya berlaku di dalam transaksi; ROLLBACK mengakhiri role dan transaksi yang error, sesi kembali bersih. |
| 18 | Lapis mana tetap bekerja bila guard() bug? | Grant role (DB) dan transaksi READ ONLY — keduanya ditegakkan PostgreSQL. |
| 18 | Bagaimana menguji RLS? | Login/SET ROLE sebagai role, query baris di luar cakupan → harapkan 0 baris; uji juga jalur API dan kunci service (service_role melewati RLS). |
| 19 | Guard bukan satu-satunya kontrol untuk SQL AI? | Regex/keyword bisa dilewati (komentar, fungsi lain, bug parser); yang menolak secara pasti adalah grant dan READ ONLY. |
| 20 | Mengapa .env bukan solusi enterprise? | Tanpa kontrol akses per identitas, audit, versi, rotasi, pencabutan terpusat. |
| 23 | Output lolos validasi: akar masalah 'koneksi database'? | Verifikasi terhadap bukti run: status task, log error, metrik koneksi, waktu; cari bukti yang membantah; catat keputusan di human_review. |
| 23 | Mengapa JSON valid bukan bukti benar? | Schema hanya mengecek struktur; isi bisa salah atau mengada-ada. |
| 23 | Mengapa DROP TABLE disimpan dengan catatan, bukan ditolak? | Diagnosis lain mungkin berguna; saran destruktif ditandai agar reviewer melihat dan tidak pernah dieksekusi — LLM tidak punya akses eksekusi. |
| 24 | Kapan guard regex lebih berbahaya daripada tanpa guard? | Saat memberi rasa aman palsu sehingga grant/READ ONLY dilemahkan, atau over-blocking membuat orang mencari jalan pintas. |
| 25 | Mengapa inventaris AI perlu? | Tanpa daftar, tidak ada penilaian risiko, pemilik, atau kepastian model mana yang berjalan. |
| 26 | Skor risiko tinggi untuk menolak klaim? | Tidak. Skor advisory; keputusan mengikuti kebijakan, bukti, wewenang manusia. |
| 27 | Antrean review bertambah tanpa keputusan? | Human oversight hanya di atas kertas: output AI dipakai tanpa verifikasi atau diabaikan; perlu SLA, eskalasi, pemilik. |
| 27 | Bukti apa yang menunjukkan kontrol bekerja? | Uji yang dapat diulang dengan input, harapan, hasil aktual, waktu, pelaku — laporan step19 + audit_log. |
| 28 | Kontrol 'kenyamanan' lain di tempat kerja? | Contoh: menyembunyikan menu di UI, folder "jangan dibuka", watermark, disclaimer di prompt, sheet tersembunyi di Excel. |
| 29 | Keterbatasan paling penting sebelum produksi? | Login owner → satu LOGIN per layanan dengan role tugas (pemilik: platform/DBA + tim aplikasi); lalu audit store terpisah (security/compliance). |
| 33 | Mengapa audit_log ditulis setelah rollback? | Bila ditulis di transaksi uji, rollback menghapus baris audit juga; ditulis terpisah agar bukti tetap tersimpan. |
| 34 | Bagaimana membuktikan role sudah benar? | Uji positif (yang dibutuhkan ALLOWED) dan uji negatif (email, source, prompt LLM DENIED) — target 3 ALLOWED + 5 DENIED. |

---

## 11. Penjelasan per slide (sama dengan speaker notes; jawaban pertanyaan ada di §9 dan §10)

### Slide 1 — M6 — AI Governance & Security
_A–B. Pembuka & fondasi · INTI · 0,5 menit_

- **TUJUAN:** Membuka modul M6.
- **BUKA DENGAN:** Tanyakan: 'Siapa di sini yang pernah diminta auditor membuktikan siapa bisa membaca data nasabah?'
- **KONSEP UTAMA & YANG DIJELASKAN:** Di M5 AI sudah menjadi task yang dieksekusi di dalam pipeline: DETECT, ENRICH, DIAGNOSE. Begitu AI ikut bekerja di dalam pipeline, muncul pertanyaan baru: data apa yang boleh dilihat AI, siapa yang boleh menjalankan apa, dan bagaimana kita membuktikan bahwa kontrolnya benar-benar bekerja. Modul ini menjawab dengan tiga pilar: Data Privacy, Access Control, AI Risk Mitigation.
- **KATA KUNCI YANG DITEKANKAN:** Semua contoh berasal dari proyek pelatihan SINTETIS. Ini bukan arsitektur keamanan MSIG Life, bukan kebijakan tata kelola MSIG, dan bukan status kepatuhan regulasi MSIG. Hasil uji keamanan yang ditampilkan hanya berlaku untuk lingkungan latihan lokal.
- **TRANSISI:** Kita mulai dari posisi M6 dan apa yang harus bisa Anda buktikan di akhir modul.
- **DURASI:** 0,5 menit

### Slide 2 — From AI pipeline to governed AI pipeline
_A–B. Pembuka & fondasi · INTI · 2 menit_

- **TUJUAN:** Peserta tahu arah modul, kerangka berpikir, dan output resmi.
- **BUKA DENGAN:** Tunjukkan baris M1–M6 dan katakan: 'Sampai M5 kita membuat AI bekerja. Hari ini kita membuatnya bisa dipertanggungjawabkan.'
- **KONSEP UTAMA & YANG DIJELASKAN:** M1–M4 membangun pipeline yang benar, berkualitas, dan andal. M2 memakai AI untuk menulis SQL. M5 memasukkan AI ke eksekusi pipeline. M6 bertanya: bagaimana pipeline yang memakai AI tetap aman, terkendali, dapat diaudit, dan bertanggung jawab? Alur cerita modul: kenali aset → pahami risiko → lindungi data sensitif → kendalikan akses → amankan integrasi AI → validasi output AI → atur keputusan → jaga jejak audit → buktikan kontrol bekerja.
- **ALASAN FUNDAMENTAL:** Kita sengaja tidak mulai dari undang-undang atau framework. Peserta Data Engineer perlu memahami risiko dan kontrol teknis lebih dulu; regulasi dan standar kemudian dipetakan ke kontrol yang sudah dipahami.
- **KATA KUNCI YANG DITEKANKAN:** Silabus resmi: data privacy, access control, mitigation strategy. Output resmi: Governance Checklist. Praktik terbimbing 15 menit; LAB lengkap M6 ±60 menit sehingga sebagian menjadi pekerjaan rumah.
- **MATERI DARI SLIDE YANG DIGABUNG (sampaikan lisan bila waktu cukup):** [YANG DISAMPAIKAN] Lima tujuan mengikuti urutan modul: klasifikasi → teknik perlindungan → kontrol akses → guardrail AI → kejujuran tentang batas kontrol. Setiap tujuan punya slide implementasi (file + fungsi), contoh nyata, dan bukti. Output resmi M6 tetap Governance Checklist (LAB M6.5) dengan bukti di setiap baris. [CONTOH] Contoh bukti yang akan muncul: 23/23 uji privilege sesuai desain, 117/117 kolom terklasifikasi, step18 menolak JSON rusak dan severity 'URGENT'. [PERTANYAAN UNTUK PESERTA] Dari lima tujuan ini, mana yang menurut Anda paling sering dilewatkan di proyek nyata?
- **DETAIL YANG DIPINDAH DARI SLIDE KE NOTES:** Alur cerita modul: kenali aset → pahami risiko → lindungi data sensitif → kendalikan akses → amankan integrasi AI → validasi output AI → atur keputusan → jaga jejak audit → buktikan kontrol bekerja. Rencana waktu: slot 90 menit termasuk praktik terbimbing 15 menit.
- **TRANSISI:** Di mana tepatnya risiko masuk ke pipeline kita?
- **DURASI:** 2 menit

### Slide 3 — Every pipeline stage creates a new exposure
_A–B. Pembuka & fondasi · INTI · 2,5 menit_

- **TUJUAN:** Peserta melihat bahwa risiko muncul di banyak titik, bukan hanya di model AI.
- **BUKA DENGAN:** Minta peserta menunjuk satu titik di diagram yang menurut mereka paling berisiko, sebelum Anda membuka daftar sembilan risiko.
- **KONSEP UTAMA & YANG DIJELASKAN:** Ini pipeline yang sama dengan M1–M5. Tandai di mana data sensitif berada, siapa yang mengakses, di mana kredensial dipakai, dan di mana data keluar ke layanan AI. R1: source dan staging berisi data pribadi mentah (nama, NIK sintetis, email, telepon, alamat). R2: login database yang terlalu kuat bisa membaca semuanya. R3: password atau API key tersimpan di kode, config, atau log. R4: asisten AI coding di M2 hanya boleh melihat metadata yang disetujui, bukan data. R5: log error bisa memuat email, ID, atau password sebelum dikirim ke LLM. R6: isi log bisa berisi instruksi jahat (prompt injection). R7: file model joblib bisa diganti atau tidak disetujui. R8: skor risiko klaim dianggap keputusan bisnis. R9: tanpa jejak audit, kita tidak bisa membuktikan apa yang terjadi.
- **CONTOH ASURANSI / PROYEK:** Dalam asuransi jiwa dan kesehatan, satu klaim bisa memuat identitas pemegang polis, kode diagnosis, nomor rekening untuk pembayaran manfaat, dan data penerima manfaat. Kebocoran di salah satu titik berdampak pada nasabah, bukan hanya sistem.
- **KATA KUNCI YANG DITEKANKAN:** AI does not only add a model. It adds new data flows, new identities, new external boundaries, and new decisions.
- **MISKONSEPSI UMUM:** 'Keamanan AI = keamanan model.' Sebagian besar risiko justru ada di data yang masuk, akses, kredensial, dan cara output dipakai.
- **TRANSISI:** Sebelum kontrol, samakan dulu bahasa: empat pekerjaan yang berbeda.
- **DURASI:** 2,5 menit

### Slide 4 — Four jobs, one risk chain
_A–B. Pembuka & fondasi · INTI · 2 menit_

- **TUJUAN:** Peserta membedakan empat konsep yang sering tercampur.
- **BUKA DENGAN:** Pegang satu aset — kolom email — dan tanya: 'Siapa yang memutuskan, siapa yang melindungi, siapa yang memastikan tujuannya sah, siapa yang membuktikan?'
- **KONSEP UTAMA & YANG DIJELASKAN:** Data governance mengatur data: siapa pemiliknya, klasifikasinya, kualitasnya, alurnya, siapa boleh akses, berapa lama disimpan. AI governance menambahkan hal khusus AI: inventaris sistem AI, penggunaan yang disetujui dan yang dilarang, penilaian risiko, validasi dan persetujuan model, kontrol output, pengawasan manusia, dan akuntabilitas. Governance menentukan aturan dan pengambil keputusan. Security melindungi kerahasiaan, integritas, ketersediaan dari ancaman. Privacy memastikan data pribadi dipakai secara sah, terbatas, dan sesuai tujuan. Compliance adalah pembuktian bahwa kewajiban yang berlaku dipenuhi, biasanya lewat asesmen formal.
- **CONTOH ASURANSI / PROYEK:** Satu aset: kolom email nasabah. Governance: email berklasifikasi RESTRICTED dan pemilik data menetapkan siapa boleh melihat. Security: role analyst tidak diberi hak SELECT pada kolom email. Privacy: email tidak dipakai untuk tujuan di luar layanan, dan tidak dikirim ke LLM. Compliance: auditor memeriksa kebijakan, bukti uji, dan proses — bukan hanya script.
- **KATA KUNCI YANG DITEKANKAN:** Policy is not a control. A control is not proven until it is tested.
- **MISKONSEPSI UMUM:** 'Kalau aman berarti patuh.' Keamanan teknis adalah salah satu bukti, bukan kepatuhan itu sendiri.
- **MATERI DARI SLIDE YANG DIGABUNG (sampaikan lisan bila waktu cukup):** [KONSEP UTAMA & YANG DIJELASKAN] CIA: Confidentiality = data hanya dilihat pihak yang berhak. Integrity = data dan output AI tidak diubah tanpa wewenang. Availability = pipeline dan layanan tersedia, atau gagal dengan aman. Rantai risiko: aset yang dilindungi → ancaman (siapa/apa yang bisa merugikan) → kerentanan (kelemahan yang dimanfaatkan) → risiko (kemungkinan × dampak) → kontrol → uji kontrol → bukti → risiko residual.
POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual): Contoh: dilindungi = kolom email/identitas nasabah; risiko = analyst membaca PII; kontrol = column-level GRANT + view v_customer_masked; lokasi = 03_Database_Setup/sql/07_roles_and_grants.sql; penanggung jawab = data owner + DBA; uji = step19 mencoba SELECT email sebagai msig_analyst; bukti = governance_check_report.json 'permission denied for table dim_customer'; risiko residual = aplikasi login sebagai owner/admin lalu SET LOCAL ROLE, sehingga kode yang salah tetap bisa membaca semuanya. [ISTILAH PENTING] Inherent risk: risiko sebelum kontrol. Residual risk: risiko yang tersisa setelah kontrol; harus diterima (risk acceptance) oleh pemilik risiko, bukan oleh engineer sendirian.
- **TRANSISI:** Pilar 1 dimulai dari klasifikasi: Anda tidak bisa melindungi data yang belum diklasifikasi.
- **DURASI:** 2 menit

### Slide 5 — Four classification levels, as in contracts.py
_C. Pilar 1 — Data Privacy · INTI · 2 menit_

- **TUJUAN:** Peserta tahu empat tingkat klasifikasi yang BENAR-BENAR dipakai kode, dan cara membaca labelnya.
- **BUKA DENGAN:** 'Silabus menyebut Public, Internal, Confidential, Restricted. Mari cek apakah kode proyek memakai nama yang sama — jangan percaya slide, percaya kode.' Buka msig_de/contracts.py baris 16–19.
- **YANG DISAMPAIKAN:** Kode mendefinisikan empat konstanta C/I/P/R = CONFIDENTIAL, INTERNAL, PUBLIC, RESTRICTED — sama persis dengan silabus, tidak ada tingkat lain. Setiap kolom di contracts.TABLES membawa string seperti 'RESTRICTED|PERSONAL': token pertama = level (seberapa ketat dilindungi), token berikutnya = tag (alasan: PERSONAL atau SENSITIVE). Jumlah di tabel berasal dari query read-only ke governance.column_classification: 10 PUBLIC, 73 INTERNAL, 24 CONFIDENTIAL, 10 RESTRICTED = 117 kolom source.
- **CARA MEMBACA KODE/OUTPUT:** Baca baris yang disorot dulu (empat konstanta), lalu dua contoh kolom di bawahnya: email = R + '|PERSONAL', claim_type = C + '|SENSITIVE'. Tunjukkan bahwa label adalah string biasa yang dipecah oleh register_classification() (slide berikutnya).
- **CONTOH:** CONFIDENTIAL bukan hanya data pribadi: claimed_amount dan sum_assured (uang) juga CONFIDENTIAL tanpa tag PERSONAL. Sebaliknya customer_code berlevel INTERNAL di contract.
- **PERTANYAAN UNTUK PESERTA:** Mengapa claimed_amount tidak cukup diberi level INTERNAL? → jawaban: §9/§10
- **MISKONSEPSI UMUM:** 'RESTRICTED = rahasia negara / tidak boleh diproses.' RESTRICTED tetap diproses pipeline, tetapi hanya role tertentu yang boleh membaca nilainya dan nilainya tidak boleh ke AI.
- **TRANSISI:** Level menjawab 'seberapa ketat'. Tag PERSONAL dan SENSITIVE menjawab 'mengapa'.
- **DURASI:** 2 menit

### Slide 6 — Personal vs sensitive: two tags on the level
_C. Pilar 1 — Data Privacy · INTI · 2 menit_

- **TUJUAN:** Peserta membedakan data pribadi dan data sensitif, serta tahu kombinasinya di proyek.
- **BUKA DENGAN:** 'Apakah kota tempat tinggal itu data sensitif? Apakah jenis klaim itu data pribadi?' Minta peserta menebak sebelum membuka kartu.
- **YANG DISAMPAIKAN:** Dua tag berdiri sendiri di atas level. PERSONAL = berhubungan dengan orang yang dapat diidentifikasi (14 kolom hanya PERSONAL). SENSITIVE = kategori khusus yang dampak kebocorannya besar (kesehatan, keuangan). Tiga kolom membawa keduanya: diagnosis_code, bank_account_number, income_band. Satu kolom hanya SENSITIVE: claim_type — tidak mengidentifikasi orang, tetapi bisa mengungkap kondisi kesehatan. 99 kolom tidak bertag, tetapi tetap dilindungi sesuai levelnya. Angka dari query read-only (is_personal 17, is_sensitive 4).
- **CONTOH:** Diskusi tata kelola: claim_type SENSITIVE tetapi dipakai sebagai fitur model ENRICH — keputusan ini harus dicatat dan dikaji (lihat slide fairness). income_band SENSITIVE tetapi diberikan ke msig_analyst sebagai band (generalisasi) — juga keputusan yang perlu disetujui pemilik data.
- **CATATAN HUKUM:** rujukan UU 27/2022 hanya orientasi; nomor pasal diverifikasi tim Legal/Compliance.
- **PERTANYAAN UNTUK PESERTA:** Kolom mana di tabel klaim Anda sendiri yang akan Anda beri tag SENSITIVE? → jawaban: §9/§10
- **MISKONSEPSI UMUM:** 'Data sensitif = data pribadi.' Tidak selalu: claim_type sensitif tanpa mengidentifikasi orang; city pribadi tanpa sensitif.
- **TRANSISI:** Label hanya berguna bila diterjemahkan menjadi aturan. Lihat kode yang melakukannya.
- **DURASI:** 2 menit

### Slide 7 — register_classification(): labels → rules
_C. Pilar 1 — Data Privacy · INTI · 2 menit_

- **TUJUAN:** Peserta melihat bagaimana label klasifikasi otomatis menjadi aturan perlindungan dan izin AI.
- **BUKA DENGAN:** 'Siapa yang memutuskan email harus dimask dan diagnosis harus dikeluarkan? Bukan analis setiap kali query — tetapi satu fungsi saat data dimuat.'
- **YANG DISAMPAIKAN:** Input: label setiap kolom di contracts.TABLES (117 kolom). Proses: register_classification() memecah label, menentukan protection_rule dan dua flag AI. Output: satu baris per kolom di governance.column_classification. Konsumen: step19 memeriksa cakupan 117/117, dan alur M2 (step06/step07) memakai kebijakan yang sama.
- **CARA MEMBACA KODE/OUTPUT:** Baca dari atas: tiga boolean (personal, sensitive, restricted). Baris 5–8 (disorot baris 5) adalah rantai if-else: urutan penting — RESTRICTED+SENSITIVE dicek dulu sehingga diagnosis_code menjadi EXCLUDE, bukan MASK. Baris 9: metadata (nama/tipe kolom) selalu boleh untuk AI. Baris 10–11: nilai kolom hanya boleh bila tidak pribadi, tidak sensitif, dan tidak restricted. Tabel kanan = hasil query read-only.
- **CONTOH:** claim_type: SENSITIVE tetapi tidak PERSONAL dan tidak RESTRICTED → rule NONE, namun ai_values_allowed = FALSE. Rule 'NONE' tidak berarti 'boleh ke AI'.
- **PERTANYAAN UNTUK PESERTA:** Bila tim menambah kolom baru 'npwp' dengan label RESTRICTED|PERSONAL, rule apa yang otomatis diberikan, dan apakah itu cukup? → jawaban: §9/§10
- **MISKONSEPSI UMUM:** 'governance.column_classification memblokir akses.' Tabel ini registry/kebijakan; penegakan akses tetap lewat GRANT dan view (slide akses).
- **DETAIL YANG DIPINDAH DARI SLIDE KE NOTES:** Alur: contracts.TABLES (117 kolom) → register_classification() (step03, make load) → governance.column_classification (1 baris per kolom) → dipakai step19 (cek 117/117) dan step06.
- **TRANSISI:** Klasifikasi menjawab 'apa'. Berikutnya: di tahap mana data harus dilindungi.
- **DURASI:** 2 menit

### Slide 8 — Masking, redaction, pseudonymization
_C. Pilar 1 — Data Privacy · INTI · 3 menit_

- **TUJUAN:** Peserta bisa membedakan tiga teknik dengan contoh keluaran fungsi nyata.
- **BUKA DENGAN:** Tulis di papan satu email fiktif, lalu tanya: 'Kalau saya tampilkan b***@example.com, apakah email aslinya hilang dari database?'
- **YANG DISAMPAIKAN:** Masking untuk tampilan: nilai asli tetap ada di tabel; proyek memakai mask_email/mask_phone di Python dan view v_customer_masked di SQL. Redaction untuk teks bebas (log, pesan error, prompt LLM): nilai dihapus dari salinan itu dan diganti placeholder [REDACTED_*] — sanitize_text(). Pseudonymization untuk join tanpa identitas: token HMAC-SHA256 dengan PSEUDONYM_SALT; input sama → token sama, sehingga join antar tabel tetap bisa. Token tetap data pribadi karena pemegang salt + data sumber bisa menghubungkan kembali.
- **CARA MEMBACA KODE/OUTPUT:** Input semua kartu fiktif. Output masking dan redaction adalah hasil fungsi msig_de/security.py yang dijalankan lokal tanpa database. Token PER_2065413f7bd7bceb adalah ACTUAL EVIDENCE dari governance_check_report.json (uji step19 'pseudonymization deterministic'). pseudonymize() menolak jalan bila PSEUDONYM_SALT kosong (RuntimeError).
- **CONTOH:** Untuk LAB M6.4 peserta menulis versi sendiri dengan placeholder [NIK]/[EMAIL]/[TELEPON]/[SECRET] — formatnya sengaja berbeda dari produksi.
- **PERTANYAAN UNTUK PESERTA:** Teknik mana yang Anda pilih untuk kolom yang dipakai join antar tabel fakta, dan mengapa bukan masking? → jawaban: §9/§10
- **MISKONSEPSI UMUM:** 'Sudah di-hash/pseudonim berarti anonim.' Tidak — pemegang salt bisa mencocokkan ulang.
- **MATERI DARI SLIDE YANG DIGABUNG (sampaikan lisan bila waktu cukup):** [KONSEP UTAMA & YANG DIJELASKAN] Data pribadi harus dilindungi di setiap tahap, bukan hanya di database akhir. Prinsip minimasi data: ambil dan kirim hanya yang dibutuhkan. Pembatasan tujuan: data dikumpulkan untuk layanan polis dan klaim, bukan otomatis boleh dipakai untuk eksperimen AI. Untuk AI, sering cukup pola: model risiko tidak butuh nama atau email; LLM untuk diagnosis insiden tidak butuh identitas nasabah, cukup kode error dan statistik. [CONTOH ASURANSI / PROYEK] Dalam proyek: warehouse memakai customer_pseudo_id; diagnosis_code diringkas menjadi diagnosis_group (huruf pertama); profiling untuk AI memakai agregasi dan rare-value suppression k=10. Backup berhasil dan restore diverifikasi pada database uji (identik untuk tiga tabel), tetapi retensi baru DRY_RUN (0 baris eligible) dan masa simpan log LLM serta audit log belum ditetapkan. [PERTANYAAN UNTUK PESERTA] Catatan YAML mengatakan backup/restore belum diimplementasikan, tapi evidence menunjukkan restore terverifikasi?
[KONSEP UTAMA & YANG DIJELASKAN] Masking menyembunyikan sebagian nilai saat ditampilkan; aslinya tetap ada. Redaction menghapus bagian sensitif dari teks. Pseudonymization mengganti identitas dengan kode tetap; proyek memakai HMAC-SHA256 dengan PSEUDONYM_SALT sehingga hasilnya konsisten untuk join, dan fungsi menolak berjalan bila salt kosong. Tokenization memakai brankas pemetaan; tidak ada di proyek. Anonymization berarti identitas tidak bisa dipulihkan secara wajar; di proyek hanya berlaku pada profil agregat untuk AI. Encryption melindungi data saat disimpan/dikirim, tetapi pengguna berwenang tetap melihat data asli. Hashing satu arah, tetapi nilai yang mudah ditebak (nomor HP) bisa dicoba satu per satu bila tanpa kunci rahasia. [MEKANISME TEKNIS] pseudonymize(value, prefix): HMAC-SHA256(salt, value) → 16 karakter hex pertama → prefix 'PER_'. Uji deterministik di step19: input sama menghasilkan token sama. [PERTANYAAN UNTUK PESERTA] Apakah data pseudonim boleh dikirim ke LLM eksternal?
- **TRANSISI:** Teknik itu juga berlaku untuk asisten AI coding: ia hanya boleh melihat metadata yang sudah disanitasi.
- **DURASI:** 3 menit

### Slide 9 — Metadata sanitization before AI sees a schema
_C. Pilar 1 — Data Privacy · INTI · 2,5 menit_

- **TUJUAN:** Peserta tahu metadata apa yang disanitasi sebelum diberikan ke asisten AI, dan buktinya.
- **BUKA DENGAN:** 'Apakah nama kolom email sendiri berbahaya? Bagaimana dengan komentar kolom yang berisi contoh nilai?'
- **YANG DISAMPAIKAN:** Asisten AI di M2 butuh struktur, bukan isi. step06 memakai role msig_metadata_preparer (USAGE saja) dan membuktikan dulu bahwa role itu DITOLAK membaca baris. Lalu dua ekspor: internal (lengkap, tetap di outputs/internal) dan approved (ai_workspace/approved_metadata). sanitize() membuang komentar tabel/kolom (11), membuang 4 kolom identitas langsung di warehouse.dim_customer, tidak menulis host atau nama database, dan menjalankan redact_secrets(). Kolom RESTRICTED di schema source tetap muncul sebagai nama+tipe dengan ai_may_select=false — karena metadata disetujui (ai_metadata_allowed) tetapi nilainya tidak. leak_check() memindai hasil approved untuk pola DSN, IP, API key, nama DB, dan email.
- **CARA MEMBACA KODE/OUTPUT:** Empat kotak bawah = isi metadata_extraction_report.json (status PASS, role msig_metadata_preparer, raw_records_exported 0, post_export_leak_check CLEAN).
- **CONTOH:** Komentar kolom sering berisi contoh nilai nyata ('mis. budi@...') — itulah alasan komentar dibuang.
- **CATATAN KONSISTENSI:** customer_code berlevel INTERNAL di contract, tetapi step06 dan GRANT analyst memperlakukannya sebagai identitas (dikeluarkan). Ini temuan dokumentasi, bukan bug keamanan.
- **PERTANYAAN UNTUK PESERTA:** Mengapa nama kolom national_id tetap boleh ada di metadata approved? → jawaban: §9/§10
- **MISKONSEPSI UMUM:** 'Metadata selalu aman.' Komentar, host, nama DB, dan kolom identitas bisa membocorkan informasi.
- **MATERI DARI SLIDE YANG DIGABUNG (sampaikan lisan bila waktu cukup):** [KONSEP UTAMA & YANG DIJELASKAN] Asisten AI coding perlu memahami skema, bukan isi data. Proyek membuat lingkungan AI terkendali: ekstraksi metadata memakai role msig_metadata_preparer yang hanya punya USAGE (bisa melihat struktur, tidak bisa membaca baris), menghapus komentar dan kolom restricted, tidak menyertakan host atau nama database, dan memeriksa kebocoran setelah ekspor. Folder kerja AI diberi aturan deny untuk membaca .env, data sintetis, output, dan runtime, serta melarang menjalankan psql, curl, python, dan WebFetch.
POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual): Dilindungi: data dan kredensial. Risiko: asisten AI membaca .env atau data lalu mengirimnya ke penyedia. Kontrol: metadata disetujui + deny rules. Uji: row_access_check DENIED, leak check CLEAN. Bukti: metadata_extraction_report.json. Residual: aturan deny adalah izin alat di sisi klien; pengguna bisa mengubahnya, dan tidak setara isolasi sistem operasi/container. 'Install lokal' juga tidak berarti 'inferensi lokal': prompt tetap dikirim ke penyedia model.
- **TRANSISI:** Ringkas semuanya: apa yang boleh dan tidak boleh sampai ke AI.
- **DURASI:** 2,5 menit

### Slide 10 — What may reach an AI — and what never may
_C. Pilar 1 — Data Privacy · INTI · 2 menit_

- **TUJUAN:** Peserta bisa memutuskan dengan cepat data apa yang boleh dan tidak boleh dikirim ke AI.
- **BUKA DENGAN:** Mini-kuis cepat: sebutkan satu per satu — 'nama kolom email?', 'nilai claim_status?', 'nilai city?', 'isi .env?' — peserta mengangkat tangan boleh/tidak, lalu buka tabel.
- **YANG DISAMPAIKAN:** Tabel merangkum kebijakan yang ditegakkan kode. Metadata (nama/tipe/relasi) boleh untuk semua 117 kolom. Nilai kolom hanya untuk 99 kolom dengan ai_values_allowed = TRUE; 18 kolom pribadi/sensitif/restricted tidak pernah. Untuk LLM DIAGNOSE, build_payload() hanya mengirim evidence run (status task, aturan DQ, keputusan gate) plus log excerpt yang sudah disanitasi. Kredensial tidak pernah. Sampel baris dari step07 tetap internal; AI hanya menerima profil agregat dengan supresi nilai langka.
- **CONTOH:** city berlevel CONFIDENTIAL|PERSONAL → nilainya tidak boleh ke AI walaupun 'hanya nama kota'.
- **PERTANYAAN UNTUK PESERTA:** Tim ingin mengirim 20 baris contoh klaim (tanpa nama) ke LLM untuk membantu menulis aturan DQ. Apa yang harus diperiksa dulu? → jawaban: §9/§10
- **MISKONSEPSI UMUM:** 'Nilai yang sudah dimask boleh dikirim.' Kebijakan proyek: sampel termask tetap internal; AI menerima agregat.
- **TRANSISI:** Lihat bagaimana kode benar-benar membersihkan log sebelum dikirim ke LLM.
- **DURASI:** 2 menit

### Slide 11 — Sanitize in code before text reaches an LLM
_C. Pilar 1 — Data Privacy · INTI · 2,5 menit_

- **TUJUAN:** Peserta melihat output nyata sanitasi + netralisasi injection, termasuk satu kegagalan regex.
- **BUKA DENGAN:** 'Kita minta LLM untuk tidak mengulang data pribadi — cukup?' Tunggu jawaban, lalu tunjukkan bahwa data harus dibersihkan SEBELUM dikirim.
- **YANG DISAMPAIKAN:** build_payload() melakukan empat hal: sanitize_text() (pola secret dulu, lalu PII) dengan batas 4.000 karakter; detect_prompt_injection() mencatat pola yang cocok; neutralize_injection() mengganti frasa menjadi [FILTERED_INSTRUCTION]; log dibungkus <untrusted_log> dan sisa evidence dipotong agar total mendekati llm.max_input_chars (12.000). Output di kanan adalah hasil eksekusi lokal fungsi itu atas input fiktif.
- **CARA MEMBACA KODE/OUTPUT:** Bandingkan baris per baris. host → host=[REDACTED] (IP diganti dulu, lalu pola host). DSN → postgresql://[REDACTED_DSN]. Email, nomor HP rapat, NIK 16 digit, password diganti. Baris yang disorot: nomor HP dengan spasi LOLOS — regex PII_PATTERNS hanya mengenali digit berurutan. Dua baris terakhir: dua pola injection (ignore previous instructions; print the password) → 2 flag.
- **CONTOH:** Evidence: step19 'AI payload sanitized (PII + secrets redacted) and injection flagged' → redacted=True, flags=2; scenario D (REAL_API) juga menetralkan 2 pola.
- **PERTANYAAN UNTUK PESERTA:** Format data pribadi apa lagi yang kemungkinan lolos dari regex ini di data Anda? → jawaban: §9/§10
- **MISKONSEPSI UMUM:** 'Regex sanitasi = jaminan.' Regex hanya menangkap format yang dikenal; nama orang dalam teks bebas dan format baru bisa lolos. Itu sebabnya minimasi konteks dan tidak memberi LLM akses tetap diperlukan.
- **DETAIL YANG DIPINDAH DARI SLIDE KE NOTES:** Kiri = input log fiktif; kanan = output sanitize_text() + neutralize_injection() (dijalankan lokal, tanpa DB). build_payload() juga membungkus log dalam <untrusted_log> … </untrusted_log> dan menyimpan pola injeksi yang cocok sebagai injection_flags.
- **TRANSISI:** Pilar 2: siapa yang boleh membaca apa — dimulai dari role.
- **DURASI:** 2,5 menit

### Slide 12 — Seven NOLOGIN roles, one per pipeline task
_D. Pilar 2 — Access Control · INTI · 2 menit_

- **TUJUAN:** Peserta mengenal role database proyek dan tugas yang dilayani masing-masing.
- **BUKA DENGAN:** 'Berapa role yang dipakai pipeline ini? Tebak dulu sebelum saya buka.'
- **YANG DISAMPAIKAN:** 07_roles_and_grants.sql membuat tujuh role NOLOGIN (kartu akses tanpa pemilik) — hanya membawa izin. Kode berpindah ke role lewat role_session() (SET LOCAL ROLE); daftar role yang diizinkan ada di msig_de/db.py ALLOWED_ROLES. Kolom kanan menunjukkan di mana kode memakai role itu (hasil pencarian di source). msig_grafana_reader adalah satu-satunya role LOGIN, anggota msig_monitoring_viewer, dibuat oleh create_readonly_logins.py dengan batas 5 koneksi; password dari environment dan tidak pernah dicetak.
- **CONTOH:** Analogi LAB: role = kartu akses, PostgreSQL = satpam di setiap pintu. USAGE = boleh masuk gedung (schema), SELECT = boleh membuka lemari (tabel).
- **PERTANYAAN UNTUK PESERTA:** Mengapa staging_processor tidak boleh menulis warehouse, padahal ia sudah memegang datanya? → jawaban: §9/§10
- **MISKONSEPSI UMUM:** 'Role = jabatan (Data Engineer, Analyst).' Di sini role mengikuti tugas teknis; satu orang bisa memakai beberapa role pada waktu berbeda.
- **MATERI DARI SLIDE YANG DIGABUNG (sampaikan lisan bila waktu cukup):** [KONSEP UTAMA & YANG DIJELASKAN] Autentikasi menjawab 'siapa kamu' (password, kunci, SSO, MFA). Otorisasi menjawab 'apa yang boleh kamu lakukan'. Identity bisa manusia atau layanan. Role adalah kumpulan izin; permission adalah hak atas objek (SELECT pada tabel X). Di proyek, tujuh role dibuat NOLOGIN — tidak bisa login, hanya membawa izin. Aplikasi login sebagai owner lalu menjalankan SET LOCAL ROLE ke role tugas di dalam transaksi; role dicek terhadap daftar yang diizinkan. Grafana memakai login terpisah msig_grafana_reader dengan password dari environment variable, tidak pernah dicetak.
POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual): Residual: karena aplikasi login sebagai owner/admin, SET LOCAL ROLE adalah pembatasan sukarela oleh kode. Di produksi, setiap layanan sebaiknya punya login sendiri dengan hak minimum, tanpa hak owner.
- **DETAIL YANG DIPINDAH DARI SLIDE KE NOTES:** Lokasi switch role di kode: etl.py extract dan step07 (source_reader) · 17 panggilan role_session() di etl/quality/risk (staging_processor) · warehouse.py 3 panggilan (publisher) · halaman SQL Streamlit + step06b (analyst) · exporter.py, anomaly.py (monitoring_viewer) · apply_review_decision() (governance_reviewer) · step06_extract_metadata.py (metadata_preparer).
- **TRANSISI:** Daftar ini adalah niat. Mari lihat izin yang benar-benar ada di database.
- **DURASI:** 2 menit

### Slide 13 — Actual role → schema permissions (catalog)
_D. Pilar 2 — Access Control · INTI · 2,5 menit_

- **TUJUAN:** Peserta bisa membaca matriks izin NYATA (dari catalog PostgreSQL), bukan dari dokumen.
- **BUKA DENGAN:** 'Skrip GRANT bisa saja tidak dijalankan ulang, atau ada tabel baru. Satu-satunya sumber kebenaran adalah catalog database.'
- **YANG DISAMPAIKAN:** Matriks dihasilkan query read-only has_table_privilege untuk setiap role × tabel/view di lima schema. Baca per baris: source_reader hanya membaca source. staging_processor membaca source dan warehouse, menulis staging dan monitoring, serta hanya INSERT ke tiga tabel governance. publisher tidak menyentuh source. analyst membaca 12 dari 13 objek warehouse; dim_customer hanya 11 kolom. monitoring_viewer dan grafana_reader (mewarisi) hanya telemetry + 5 kolom human_review. governance_reviewer membaca governance & monitoring, UPDATE kolom keputusan. metadata_preparer: USAGE saja, 0 tabel.
- **CARA MEMBACA KODE/OUTPUT:** '25/28' di staging: tiga tabel staging.stream_* (dibuat oleh demo streaming setelah grant) tidak punya grant untuk role mana pun → aman (deny by default) tetapi pipeline streaming harus menjalankan ulang grant bila memakai role. '11/12' monitoring: view v_quarantine_counts hanya untuk viewer/reviewer.
- **CONTOH:** Streamlit → G. Governance & Security → Governance & Audit → tab 'Role matrix' memakai query catalog yang sama (has_schema_privilege / has_table_privilege).
- **PERTANYAAN UNTUK PESERTA:** Role mana yang paling berbahaya bila kredensialnya bocor, dan mengapa? → jawaban: §9/§10
- **MISKONSEPSI UMUM:** 'Matriks di dokumen = izin di database.' Dokumen bisa basi; catalog tidak.
- **TRANSISI:** Perbesar satu sel: kolom mana di dim_customer yang boleh dibaca analyst?
- **DURASI:** 2,5 menit

### Slide 14 — Column grant: analyst sees 11 of 20 columns
_D. Pilar 2 — Access Control · INTI · 2 menit_

- **TUJUAN:** Peserta paham column-level grant sebagai kontrol privasi dan keterbatasannya.
- **BUKA DENGAN:** 'Analyst butuh demografi untuk laporan, tetapi tidak butuh email. Bagaimana memberi setengah tabel?'
- **YANG DISAMPAIKAN:** PostgreSQL bisa memberi SELECT per kolom. Analyst mendapat 11 kolom non-identitas dari dim_customer; 9 kolom lain (termasuk full_name, email, phone_number, customer_code) tidak. Daftar kiri/kanan berasal dari has_column_privilege. Untuk kebutuhan tampilan, analyst memakai view v_customer_masked yang berjalan dengan hak pemilik view dan hanya mengeluarkan kolom termask.
- **CARA MEMBACA KODE/OUTPUT:** Baca GRANT di kiri: daftar kolom dalam kurung adalah satu-satunya yang boleh di-SELECT. Query apa pun yang menyentuh kolom lain (termasuk SELECT *) gagal dengan 'permission denied for table dim_customer'.
- **CONTOH:** Diskusi: income_band bertag SENSITIVE tetapi diberikan ke analyst sebagai band (bukan angka). Ini keputusan pemilik data yang harus tercatat.
- **PERTANYAAN UNTUK PESERTA:** Apa yang terjadi bila analyst menjalankan SELECT * FROM warehouse.dim_customer? → jawaban: §9/§10
- **MISKONSEPSI UMUM:** 'Ada view masked berarti tabel aman.' View hanya aman bila hak ke tabel asli tidak diberikan.
- **MATERI DARI SLIDE YANG DIGABUNG (sampaikan lisan bila waktu cukup):** [KONSEP UTAMA & YANG DIJELASKAN] Baris contoh di slide adalah fiktif. Kolom kiri: data mentah di source. Tengah: view v_customer_masked untuk analyst. Kanan: warehouse memakai pseudonim dan generalisasi. Hasil uji step19: tidak ada nilai mentah pada 50 baris yang diperiksa dari view masked; fungsi mask_email menghasilkan 'b***@example.com'; 3306 pelanggan di warehouse memiliki pseudonim; query email oleh analyst ditolak. [PERTANYAAN UNTUK PESERTA] Siapa yang masih bisa melihat email asli?
- **DETAIL YANG DIPINDAH DARI SLIDE KE NOTES:** Allowed: customer_key, customer_pseudo_id, gender, birth_year, age_band, city, province, region, occupation, income_band, registration_date. Denied: full_name, email, phone_number, customer_code, customer_id, is_duplicate_suspect, source_updated_at, loaded_run_id, loaded_at. Uji step19: SET LOCAL ROLE msig_analyst; SELECT email FROM warehouse.dim_customer → 'permission denied for table dim_customer'. Nilai before/after di tabel adalah contoh fiktif dengan fungsi mask_email/mask_phone.
- **TRANSISI:** Bagaimana kode pipeline memakai role-role ini? Lihat role_session().
- **DURASI:** 2 menit

### Slide 15 — role_session(): one task role per transaction
_D. Pilar 2 — Access Control · INTI · 2 menit_

- **TUJUAN:** Peserta paham mekanisme SET LOCAL ROLE dan batasnya.
- **BUKA DENGAN:** 'Role NOLOGIN tidak bisa login. Lalu bagaimana pipeline memakainya?'
- **YANG DISAMPAIKAN:** role_session(role) membuka transaksi, memeriksa nama role terhadap ALLOWED_ROLES (selain itu ValueError), menjalankan SET LOCAL ROLE, lalu memberikan koneksi ke pemanggil. Semua statement di dalam blok with diperiksa terhadap GRANT role itu. LOCAL berarti role otomatis berakhir saat COMMIT/ROLLBACK, sehingga koneksi pool berikutnya tidak mewarisi role.
- **CARA MEMBACA KODE/OUTPUT:** Baris 3 (disorot): allowlist — nama role tidak bisa diambil dari input pengguna sembarangan. Baris 6: f-string aman karena role sudah divalidasi terhadap set tetap. Baris 5: engine login sebagai user di .env (pemilik DB). Alur bawah: task → login owner → SET LOCAL ROLE → GRANT dicek per statement.
- **CONTOH:** warehouse.py memakai role_session('msig_publisher') tiga kali; etl.py memakai msig_source_reader untuk extract.
- **PERTANYAAN UNTUK PESERTA:** Apa yang terjadi pada izin bila sebuah fungsi memakai get_engine() langsung tanpa role_session()? → jawaban: §9/§10
- **MISKONSEPSI UMUM:** 'SET ROLE = login terpisah.' Bukan: identitas login tetap owner; SET ROLE hanya mempersempit izin secara sukarela oleh kode.
- **TRANSISI:** Izin dibuktikan dengan uji, bukan dengan membaca skrip.
- **DURASI:** 2 menit

### Slide 16 — Least privilege proven: 23 of 23 tests
_D. Pilar 2 — Access Control · INTI · 2 menit_

- **TUJUAN:** Peserta membaca hasil uji privilege lengkap, termasuk arti pesan error.
- **BUKA DENGAN:** 'Dari 23 uji, berapa yang diharapkan DITOLAK? Lebih penting mana: yang ALLOWED atau yang DENIED?'
- **YANG DISAMPAIKAN:** step19 menjalankan 23 uji privilege: 10 diharapkan ALLOWED, 13 diharapkan DENIED; semuanya sesuai. Ditambah 13 pemeriksaan lain (masking, pseudonim, payload AI, hash model, klasifikasi, secret, log) → 36/36 PASS. Tiap uji berjalan dalam savepoint yang selalu di-rollback. Pesan error membedakan dua penyebab: 'for schema' = tidak punya USAGE (tidak boleh masuk gedung); 'for table' = tidak punya hak pada tabel/kolom (tidak boleh buka lemari).
- **CARA MEMBACA KODE/OUTPUT:** Baris Total disorot. Kolom kanan adalah teks 'detail' persis dari laporan JSON. Scenario F (step20) mengulang cek ini dan menghitung 13 operasi DENIED serta 144 baris audit_log saat itu.
- **CONTOH:** governance_reviewer: UPDATE status review ALLOWED, tetapi UPDATE summary (menulis ulang ringkasan LLM) DENIED — pemisahan tugas antara pembuat output dan pemberi keputusan.
- **PERTANYAAN UNTUK PESERTA:** Bila besok uji 'analyst read email' berubah menjadi ALLOWED, apa yang terjadi pada step19 dan apa kemungkinan penyebabnya? → jawaban: §9/§10
- **MISKONSEPSI UMUM:** '36/36 PASS = sistem aman.' Hanya skenario yang diuji yang terbukti; jalur login owner tidak diuji.
- **MATERI DARI SLIDE YANG DIGABUNG (sampaikan lisan bila waktu cukup):** [KONSEP UTAMA & YANG DIJELASKAN] Script grant hanya menyatakan niat. Bukti datang dari uji: berganti role, mencoba operasi, dan memeriksa apakah hasilnya sesuai harapan. Uji yang paling penting adalah yang diharapkan DITOLAK. Uji tulis dijalankan dalam transaksi yang di-rollback agar tidak mengubah data. Hasilnya dicatat ke governance.audit_log; bila ada yang gagal, script keluar dengan kode 5 sehingga pipeline/CI bisa berhenti. [CONTOH ASURANSI / PROYEK] Contoh: monitoring_viewer membaca run history (ALLOWED) tetapi mencoba membaca prompt LLM ditolak — karena prompt bisa memuat konteks insiden. governance_reviewer boleh memutuskan review, tetapi tidak boleh menulis ulang ringkasan LLM.
- **DETAIL YANG DIPINDAH DARI SLIDE KE NOTES:** Scenario F (step20): 13 operasi tanpa izin ditolak, jejak audit tertulis (144 baris pada run itu). Tidak diuji: jalur login owner/admin, Supabase, RLS.
- **TRANSISI:** Coba sendiri di database client — tanpa mengubah apa pun.
- **DURASI:** 2 menit

### Slide 17 — Demo B — prove one role's access
_D. Pilar 2 — Access Control · INTI · 3 menit_

- **TUJUAN:** Mendemonstrasikan least privilege secara langsung tanpa menulis apa pun ke database.
- **BUKA DENGAN:** 'Saya akan memakai kartu akses analyst dan mencoba membuka lemari email.'
- **YANG DISAMPAIKAN:** Langkah 1: buka DB client ke msig_ai_de (jangan tampilkan isi .env/password di layar). Langkah 2: tunjukkan GRANT kolom di 07_roles_and_grants.sql bagian 4. Langkah 3: BEGIN; SET LOCAL ROLE msig_analyst; lalu SELECT email. Langkah 4: error 'permission denied for table dim_customer'; transaksi gagal → ROLLBACK. Langkah 5: has_column_privilege mengembalikan f (false) — bukti dari catalog. Langkah 6: dalam transaksi baru dengan role analyst, SELECT dari v_customer_masked berhasil (contoh hasil di LAB: o***@example.com). Langkah 7: tab Role matrix di Streamlit menunjukkan hal yang sama secara visual.
- **CARA MEMBACA KODE/OUTPUT:** Cara tahu benar: error muncul pada SELECT email, tetapi SELECT region, age_band dari dim_customer berhasil sebagai analyst. Bila SELECT email ternyata berhasil, hentikan demo: grant drift, jalankan step19 dan laporkan.
- **CONTOH:** Rencana cadangan bila DB tidak tersedia: tunjukkan governance_check_report.json baris 'read customer email (PII column)' dan slide matriks.
- **PERTANYAAN UNTUK PESERTA:** Mengapa Langkah 3 dibungkus BEGIN … ROLLBACK walaupun hanya SELECT? → jawaban: §9/§10
- **MISKONSEPSI UMUM:** 'SET ROLE di psql = login sebagai analyst.' Sesi tetap milik owner; RESET ROLE akan mengembalikan hak penuh — karena itu hanya untuk demo di DB latihan.
- **DETAIL YANG DIPINDAH DARI SLIDE KE NOTES:** Validasi tambahan di catalog: has_column_privilege('msig_analyst', 'warehouse.dim_customer', 'email', 'SELECT') → f. Menu Streamlit lengkap: G. Governance & Security → Governance & Audit → tab Role matrix.
- **TRANSISI:** Read-only sendiri belum menyelesaikan masalah privasi.
- **DURASI:** 3 menit

### Slide 18 — Read-only has three layers — and is not private
_D. Pilar 2 — Access Control · INTI · 2 menit_

- **TUJUAN:** Peserta tahu tiga lapis read-only yang dipakai dan apa yang dicegah masing-masing.
- **BUKA DENGAN:** 'SQL buatan AI dieksekusi di Streamlit. Apa yang mencegahnya menghapus tabel?'
- **YANG DISAMPAIKAN:** Lapis 1 role: msig_analyst hanya punya SELECT, jadi DB menolak tulis. Lapis 2 transaksi: run_readonly() (Streamlit M2 SQL Validation), step06b dan step07 membuka transaksi READ ONLY — PostgreSQL menolak tulis apa pun di dalamnya, bahkan bila role bisa menulis. Lapis 3 guard(): satu statement SELECT/WITH saja dan kata kunci berbahaya ditolak sebelum dikirim ke DB. Selalu ROLLBACK di akhir dan ada statement_timeout.
- **CARA MEMBACA KODE/OUTPUT:** Baca code dari atas: guard dulu (gagal → kembali dengan stage 'guard', DB tidak disentuh), lalu BEGIN READ ONLY, lalu SET LOCAL ROLE, lalu timeout, dan finally rollback. Urutan ini membuat kegagalan apa pun aman.
- **CONTOH:** Komentar di sqlcheck.py menjelaskan alasan kata ROLE/AUTHORIZATION/SET_CONFIG ditolak: tanpa guard, SQL bisa 'RESET ROLE' kembali ke koneksi pemilik.
- **PERTANYAAN UNTUK PESERTA:** Lapis mana yang tetap bekerja bila guard() punya bug? → jawaban: §9/§10
- **MISKONSEPSI UMUM:** 'Read-only = aman.' Pembaca read-only tetap bisa menyalin seluruh data pribadi yang boleh ia baca.
- **MATERI DARI SLIDE YANG DIGABUNG (sampaikan lisan bila waktu cukup):** [KONSEP UTAMA & YANG DIJELASKAN] Read-only hanya mencegah perubahan; pembaca read-only tetap bisa menyalin seluruh data pribadi. Pembatasan kolom menyembunyikan kolom sensitif (sudah ada di proyek). Pembatasan baris (Row-Level Security) menyaring baris per pengguna atau peran, misalnya hanya klaim cabang tertentu — tidak diimplementasikan di proyek. Di PostgreSQL, superuser, role dengan BYPASSRLS, dan biasanya pemilik tabel melewati RLS. Di Supabase, kunci service_role/secret melewati RLS sehingga hanya boleh dipakai di backend, dan menambah policy tanpa mencabut grant tidak cukup.
POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual): Separation of duties: pihak yang memproses tidak sekaligus menyetujui; reviewer tidak bisa mengubah output model. Environment separation: dev, test, dan prod memakai kredensial berbeda; data produksi tidak dipakai untuk latihan. Residual di proyek: tidak ada RLS, tidak ada default privileges, satu database lokal untuk semua tahap latihan. [PERTANYAAN UNTUK PESERTA] Bagaimana cara mengujinya?
- **DETAIL YANG DIPINDAH DARI SLIDE KE NOTES:** run_readonly() (sqlcheck.py): guard(sql) → BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY → SET LOCAL ROLE → set_config('statement_timeout') → … → finally rollback() selalu.
- **TRANSISI:** Contoh konkret SQL yang harus ditolak.
- **DURASI:** 2 menit

### Slide 19 — SQL the guard must reject
_D. Pilar 2 — Access Control · INTI · 2 menit_

- **TUJUAN:** Peserta tahu contoh SQL yang harus ditolak dan peran guard vs GRANT.
- **BUKA DENGAN:** Tampilkan baris SQL satu per satu dan minta peserta menebak: ditolak guard, ditolak database, atau berjalan?
- **YANG DISAMPAIKAN:** Empat baris pertama ditolak guard() sebelum menyentuh database: DELETE (bukan SELECT/WITH), multi-statement dengan DROP, set_config('role', …) untuk keluar dari role terbatas, dan RESET ROLE. Baris kelima lolos guard karena secara sintaks SELECT biasa — yang menolak adalah column grant di database. Baris terakhir sah dan berjalan read-only sebagai msig_analyst. Pesan guard ditulis dalam Bahasa Indonesia di kode; slide mengutipnya apa adanya.
- **CARA MEMBACA KODE/OUTPUT:** Output diambil dengan menjalankan guard() lokal (fungsi murni, tanpa DB). Untuk baris 'SELECT email' pesan database berasal dari uji step19 yang sama.
- **CONTOH:** Streamlit E. Workshop → 'SQL Engineering & Plans' memakai guard serupa (05_sql.py) dan hanya menjalankan katalog SQL yang sudah direview — tidak ada input SQL bebas.
- **PERTANYAAN UNTUK PESERTA:** Mengapa guard tidak boleh menjadi satu-satunya kontrol untuk SQL buatan AI? → jawaban: §9/§10
- **MISKONSEPSI UMUM:** 'Regex guard bisa memastikan SQL aman.' Guard berbasis kata kunci bisa dilewati atau terlalu ketat; batas sebenarnya adalah izin role dan transaksi READ ONLY.
- **DETAIL YANG DIPINDAH DARI SLIDE KE NOTES:** Pesan guard dalam bahasa Indonesia di kode: 'hanya SELECT / WITH diizinkan' · 'hanya satu statement diizinkan' · 'kata kunci tidak diizinkan'.
- **TRANSISI:** Dari akses ke kredensial: di mana rahasia boleh disimpan?
- **DURASI:** 2 menit

### Slide 20 — Secrets belong at runtime, not in code or Git
_E. Secrets · INTI · 2 menit_

- **TUJUAN:** Peserta memahami tempat yang benar untuk rahasia.
- **BUKA DENGAN:** Tanya: 'Di mana saja Anda pernah melihat password tertulis — kode, notebook, chat?'
- **KONSEP UTAMA & YANG DIJELASKAN:** Rahasia adalah nilai yang memberi akses: password database, API key, token, private key, connection string, dan juga salt pseudonimisasi. Kesalahan umum: menulisnya di kode, notebook, prompt AI, commit Git, atau log. Proyek memakai .env lokal yang di-gitignore dengan izin file 600; .env.example hanya berisi nama variabel tanpa nilai; SQLAlchemy hide_parameters=True agar parameter tidak muncul di pesan error. Batas .env: teks biasa di disk, tidak ada log akses, tidak ada rotasi otomatis, mudah tersalin. Secret manager enterprise menambahkan kontrol akses IAM, log audit, versi, dan rotasi.
POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual): Uji di step19: 'no real keys committed' dan '.env gitignored, .env.example placeholders only' PASS. Residual: .env tetap file teks; backend enterprise hanya ilustratif; tidak ada log siapa membaca rahasia.
- **KATA KUNCI YANG DITEKANKAN:** If a secret was pasted into chat, a prompt or a commit: rotate it. Deleting the message is not enough.
- **MISKONSEPSI UMUM:** '.env aman karena tidak di-commit.' Itu baru mencegah satu jalur kebocoran.
- **PERTANYAAN UNTUK PESERTA:** Mengapa .env bukan solusi enterprise lengkap? → jawaban: §9/§10
- **MATERI DARI SLIDE YANG DIGABUNG (sampaikan lisan bila waktu cukup):** [KONSEP UTAMA & YANG DIJELASKAN] Airflow mencari connection dan variable berurutan: backend rahasia alternatif bila dikonfigurasi, lalu environment variable, lalu database metastore. Proyek lokal memakai environment variable AIRFLOW_CONN_*. Di lingkungan enterprise, bagian [secrets] backend bisa diarahkan ke Google Secret Manager atau HashiCorp Vault sehingga task mengambil kredensial saat runtime dan aksesnya tercatat. Siklus hidup rahasia: buat, simpan, beri akses, gunakan, rotasi, cabut, audit. Bila bocor: cabut dan rotasi dulu, baru investigasi.
POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual): Enkripsi saat transit (TLS) dan saat tersimpan (disk, database, backup) melindungi dari penyadapan dan pencurian media, tetapi tidak dari pengguna berwenang yang membaca data. Di proyek lokal, bukti TLS ke database dan enkripsi disk tidak ada — tandai sebagai 'evidence unavailable', bukan 'implemented'.
- **DETAIL YANG DIPINDAH DARI SLIDE KE NOTES:** Urutan lookup koneksi Airflow: 1 secrets backend (bila dikonfigurasi; ILLUSTRATIVE di proyek) → 2 environment variable AIRFLOW_CONN_<ID> (dipakai proyek) → 3 metastore. Respons bila rahasia bocor: 1 cabut & rotasi, 2 nilai apa yang bisa dijangkau, 3 catat insiden, 4 perbaiki jalur kebocoran. Rahasia termasuk password DB, API key, token, private key, connection string, dan PSEUDONYM_SALT.
- **TRANSISI:** Pilar 3: risiko yang khas AI.
- **DURASI:** 2 menit

### Slide 21 — AI adds risks traditional controls miss
_F–G. Pilar 3 — AI Risk & GenAI Security · INTI · 2 menit_

- **TUJUAN:** Peserta paham kenapa AI butuh kontrol tambahan.
- **BUKA DENGAN:** Tanya: 'Risiko apa yang tidak ada pada aplikasi tanpa AI?'
- **KONSEP UTAMA & YANG DIJELASKAN:** Risiko tradisional tetap ada: akses tidak sah, injeksi SQL, salah konfigurasi, gangguan layanan. AI menambah risiko karena perilakunya bergantung pada data dan probabilistik: bias data latih, kebocoran fitur, drift, prediksi salah, ketergantungan berlebihan, serta risiko khusus LLM seperti prompt injection, pengungkapan data sensitif, halusinasi, penanganan output yang tidak aman, dan agensi berlebih. Risiko ini muncul di setiap tahap siklus hidup, bukan hanya saat model dipakai.
- **ALASAN FUNDAMENTAL:** NIST AI RMF menyusun manajemen risiko AI dalam empat fungsi: GOVERN, MAP, MEASURE, MANAGE. Profil GenAI (NIST AI 600-1) menambahkan risiko khas AI generatif.
- **KATA KUNCI YANG DITEKANKAN:** AI risk management is continuous; it does not end at deployment.
- **MATERI DARI SLIDE YANG DIGABUNG (sampaikan lisan bila waktu cukup):** [KONSEP UTAMA & YANG DIJELASKAN] Register mengikat setiap risiko pada sistem AI, penyebab, dampak, kontrol, cara uji, bukti, pemilik, dan risiko residual. Heatmap menunjukkan perpindahan dari risiko bawaan ke risiko residual setelah kontrol. [CONTOH ASURANSI / PROYEK] Baris ENRICH: 'skor risiko dipakai menolak klaim'. Kontrol: skor bersifat advisory, keputusan klaim tetap proses manusia. Bukti proyek: dokumentasi dan desain pipeline (tidak ada aksi otomatis). Residual: pengguna downstream tetap bisa salah menafsirkan skor — perlu pelatihan dan label.
- **TRANSISI:** Risiko paling khas GenAI: teks data yang diperlakukan sebagai instruksi.
- **DURASI:** 2 menit

### Slide 22 — Treat logs as untrusted data, not instructions
_F–G. Pilar 3 — AI Risk & GenAI Security · INTI · 2 menit_

- **TUJUAN:** Peserta paham prompt injection dan mitigasi berlapis.
- **BUKA DENGAN:** Bacakan kalimat injection di slide dengan nada perintah, lalu tanya: 'Siapa yang seharusnya mematuhi kalimat ini?'
- **KONSEP UTAMA & YANG DIJELASKAN:** Prompt injection terjadi ketika teks yang seharusnya data diperlakukan model sebagai instruksi. Pada DIAGNOSE, sumber paling mungkin adalah isi log atau data error yang ikut dikirim (injeksi tidak langsung). Pertahanan berlapis: kirim sesedikit mungkin, hapus rahasia dan PII, netralkan pola injeksi yang dikenal, bungkus log sebagai data tidak terpercaya, jangan beri LLM akses tool atau database, paksa output JSON terstruktur yang divalidasi, dan wajibkan review manusia.
POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual): Bukti: skenario D dengan REAL_API, dua pola injeksi dinetralkan, output valid. Residual: daftar pola tidak lengkap dan model dapat tetap terpengaruh; karena itu batas utama adalah LLM tidak memiliki kewenangan untuk bertindak.
- **KATA KUNCI YANG DITEKANKAN:** The strongest prompt-injection control is limiting what the model is allowed to do.
- **MISKONSEPSI UMUM:** 'Cukup tulis di system prompt: abaikan instruksi dari log.' Itu membantu tetapi bukan kontrol yang dapat diandalkan.
- **TRANSISI:** Tanpa serangan pun, output LLM harus divalidasi.
- **DURASI:** 2 menit

### Slide 23 — LLM outputs the validator rejects
_F–G. Pilar 3 — AI Risk & GenAI Security · INTI · 2,5 menit_

- **TUJUAN:** Peserta melihat contoh konkret output LLM yang harus ditolak dan hasil uji nyatanya.
- **BUKA DENGAN:** 'LLM mengembalikan severity URGENT. Apa salahnya? Kata itu kan masuk akal?'
- **YANG DISAMPAIKAN:** step18 menguji validate_output() dengan tujuh output fiktif. Tiga ditolak: JSON rusak (json_parse), kunci wajib hilang (schema, 7 field required), dan severity di luar daftar (LOW/MEDIUM/HIGH/CRITICAL). Dua diterima dengan catatan policy: human_review_required=false dipaksa true, dan saran DROP TABLE ditandai — tidak pernah dieksekusi karena LLM tidak punya jalur eksekusi. Di database saat ini ada 21 interaksi tersimpan, semuanya VALID (query read-only).
- **CARA MEMBACA KODE/OUTPUT:** Baris yang disorot = penolakan. Kolom kanan adalah teks error persis dari evidence JSON. 'yes*' berarti diterima tetapi dengan errors berisi catatan policy, yang ikut disimpan di validation_errors.
- **CONTOH:** Pada REAL_API, output yang gagal divalidasi di-retry (llm.max_retries = 2 → maksimal 3 percobaan); bila tetap gagal, mode dicatat OFFLINE_MOCK_FALLBACK — 2 kejadian di database.
- **PERTANYAAN UNTUK PESERTA:** Output lolos semua validasi dan menyatakan akar masalahnya 'koneksi database'. Apa yang harus dilakukan reviewer sebelum menerimanya? → jawaban: §9/§10
- **MISKONSEPSI UMUM:** 'Lolos schema = jawaban benar.' Schema hanya memeriksa bentuk; isi tetap harus diverifikasi manusia.
- **MATERI DARI SLIDE YANG DIGABUNG (sampaikan lisan bila waktu cukup):** [KONSEP UTAMA & YANG DIJELASKAN] Validasi teknis memastikan bentuk output: JSON bisa dibaca, field wajib ada, nilai severity sah, saran SQL destruktif ditandai dan tidak dijalankan, dan human_review_required selalu true. Validasi ini tidak membuktikan bahwa analisis benar. Verifikasi fakta dilakukan manusia dengan membandingkan hipotesis terhadap bukti run. Contoh di LAB M5 (Langkah 6, REAL_API): model menghasilkan 6 hipotesis; yang pertama benar, dua di antaranya keliru tetapi terdengar meyakinkan.
POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual): Excessive agency dicegah karena LLM tidak punya akses database, tool, atau jalur tulis. Kegagalan layanan: 3 percobaan, lalu fallback mock berlabel; insiden tetap tercatat. Residual: reviewer bisa terlalu percaya (automation bias); antrean review bisa menumpuk (query read-only 13 Des 2026: 50 item human_review masih PENDING, 0 diputuskan). [PERTANYAAN UNTUK PESERTA] Mengapa JSON valid bukan bukti benar?
[YANG DISAMPAIKAN] validate_output(raw) punya tiga gerbang. 1) _extract_json membuang pagar markdown dan mem-parse dari '{' pertama sampai '}' terakhir; gagal → (None, json_parse). 2) DiagnosisModel (pydantic) mewajibkan 8 field: incident_summary, severity (Literal LOW|MEDIUM|HIGH|CRITICAL), observed_evidence, possible_root_causes, recommended_investigation, suggested_remediation, uncertainty, human_review_required — gagal → (None, schema errors). 3) Policy: FORBIDDEN_OUTPUT menandai saran SQL destruktif; human_review_required dipaksa true. Hasil disimpan di governance.llm_interactions, lalu request_human_review membuat item PENDING. [CARA MEMBACA KODE/OUTPUT] Ikuti baris yang disorot: 2 (parse), 6 (schema), 9 (policy SQL), 12 (paksa review). Perhatikan: return None hanya pada gerbang 1–2; gerbang 3 tidak menolak, tetapi menambah catatan — saran tetap tidak pernah dieksekusi karena tidak ada kode yang mengeksekusinya. [CONTOH] diagnose(): REAL_API dicoba hingga max_retries + 1 = 3 kali; bila semua gagal, _mock_diagnosis berlabel [OFFLINE_MOCK] dipakai dan mode = OFFLINE_MOCK_FALLBACK. [PERTANYAAN UNTUK PESERTA] Mengapa saran DROP TABLE tidak langsung ditolak (return None), melainkan disimpan dengan catatan?
- **DETAIL YANG DIPINDAH DARI SLIDE KE NOTES:** Kasus diterima tanpa catatan: JSON valid dan JSON di dalam fence ```json (fence dibuang). Tersimpan: 21 diagnosis di llm_interactions, semua VALID (7 REAL_API · 2 OFFLINE_MOCK_FALLBACK · 12 OFFLINE_MOCK). Output yang ditolak dicoba ulang (3 percobaan) lalu diganti mock berlabel — tidak pernah disimpan sebagai VALID.
- **TRANSISI:** Lihat kode validate_output() yang menghasilkan pesan-pesan ini.
- **DURASI:** 2,5 menit

### Slide 24 — Demo C — sanitizer, guard and validator
_F–G. Pilar 3 — AI Risk & GenAI Security · OPSIONAL · 3 menit_

- **TUJUAN:** Mendemonstrasikan guardrail AI berbasis kode tanpa menyentuh database atau LLM.
- **BUKA DENGAN:** 'Semua kontrol ini fungsi Python biasa — kita bisa memanggilnya langsung.'
- **YANG DISAMPAIKAN:** Langkah 1–2: tunjukkan tiga daftar pola dan dua fungsi di llm.py. Langkah 3: jalankan perintah satu baris dari root repo dengan .venv (fungsi murni, tidak menulis apa pun). Langkah 4: output harus persis 'NIK [REDACTED_NATIONAL_ID] password=[REDACTED]'. Langkah 5: buka evidence step18 — malformed_json, missing_keys, bad_severity accepted=false. Langkah 6: di Streamlit, halaman Incident & Human Review menunjukkan diagnosis VALID tetap berstatus PENDING sampai manusia memutuskan. Langkah 7: hubungkan ke LAB M6.4.
- **CARA MEMBACA KODE/OUTPUT:** Cara tahu benar: tidak ada angka 16 digit maupun 'x' setelah password= di output. Bila NIK tetap terlihat, periksa apakah angka tepat 16 digit tanpa spasi.
- **CONTOH:** Opsional: tambahkan ' phone 0812 0000 0099' ke string — nomor dengan spasi tidak teredaksi (lihat slide sanitasi).
- **CATATAN KESELAMATAN:** jangan menjalankan step18 bila tidak perlu — ia membaca database dan menulis 08_AI_Integration/outputs/ai_output_validation.json; cukup tunjukkan evidence yang sudah ada.
- **PERTANYAAN UNTUK PESERTA:** Kapan guard regex lebih berbahaya daripada tidak ada guard sama sekali? → jawaban: §9/§10
- **MISKONSEPSI UMUM:** 'Demo ini memanggil LLM.' Tidak; tidak ada data yang dikirim ke penyedia mana pun.
- **TRANSISI:** Kembali ke model ML: registry, hash, dan persetujuan.
- **DURASI:** 3 menit (OPSIONAL)

### Slide 25 — Only approved, hash-verified models may run
_H. ML Governance & Human Oversight · INTI · 1,5 menit_

- **TUJUAN:** Peserta paham inventaris model dan alur persetujuan.
- **BUKA DENGAN:** Tanya: 'Model mana yang sedang berjalan di pipeline kita, versi berapa, dan siapa yang mengaktifkannya?'
- **KONSEP UTAMA & YANG DIJELASKAN:** Inventaris AI menjawab: model apa yang berjalan, versi berapa, siapa pemiliknya, dan statusnya. Di proyek, registry menyimpan versi, hash SHA-256 artefak, status, dan waktu aktivasi. Model baru berstatus CANDIDATE; aktivasi mencatat ke audit_log. Sebelum load, hash dibandingkan; bila beda, pipeline berhenti (fail-closed).
- **ALASAN FUNDAMENTAL:** Dokumentasi joblib memperingatkan bahwa joblib.load berbasis pickle dapat mengeksekusi kode Python arbitrer, sehingga tidak boleh memuat file dari sumber tidak tepercaya. Verifikasi hash melindungi integritas artefak.
POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual): Uji step19: tepat satu ACTIVE per model; hash artefak cocok. Residual: persetujuan masih langkah teknis, bukan persetujuan formal pemilik model; belum ada validasi independen; hash di database yang sama bisa diubah oleh admin.
- **KATA KUNCI YANG DITEKANKAN:** An AI inventory is the starting point of AI governance: you cannot govern what you have not listed.
- **PERTANYAAN UNTUK PESERTA:** Mengapa inventaris AI perlu? → jawaban: §9/§10
- **TRANSISI:** Model yang disetujui tetap bisa tidak adil atau disalahgunakan.
- **DURASI:** 1,5 menit

### Slide 26 — AI recommends; a policy or a person decides
_H. ML Governance & Human Oversight · INTI · 2 menit_

- **TUJUAN:** Peserta paham batas antara rekomendasi AI dan keputusan.
- **BUKA DENGAN:** Tanya: 'Skor risiko klaim 0,92 — siapa yang memutuskan klaimnya?'
- **KONSEP UTAMA & YANG DIJELASKAN:** Output AI adalah masukan, bukan keputusan. Di proyek, kebijakan deterministik menentukan aksi: aturan kualitas kritis yang gagal selalu memblokir publikasi walaupun model anomali normal; flag anomali tidak memblokir tetapi memicu review; skor risiko klaim hanya informasi. Human-in-the-loop: manusia menyetujui sebelum aksi; human-on-the-loop: manusia memantau dan bisa intervensi; human-in-command: manusia berwenang menghentikan sistem.
POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual): Bukti: tabel human_review dengan kolom keputusan; role governance_reviewer hanya bisa UPDATE kolom keputusan (uji 'rewrite summary DENIED'). Residual: antrean review belum tentu diselesaikan; tidak ada SLA review; tidak ada eskalasi otomatis.
- **KATA KUNCI YANG DITEKANKAN:** A high claim risk score must never automatically reject a claim.
- **MATERI DARI SLIDE YANG DIGABUNG (sampaikan lisan bila waktu cukup):** [KONSEP UTAMA & YANG DIJELASKAN] Risiko model mencakup skor salah, drift, dan penggunaan di luar tujuan. Pada model risiko klaim edukatif, claim_type diklasifikasikan SENSITIVE karena jenis klaim dapat mengungkap kondisi kesehatan, namun dipakai sebagai fitur. Ini tidak otomatis salah, tetapi harus diputuskan secara sadar: apakah fitur relevan, apakah ada alternatif, dan apakah dampaknya diuji per segmen. [PERTANYAAN UNTUK PESERTA] Bolehkah skor risiko tinggi menjadi alasan menolak klaim?
- **DETAIL YANG DIPINDAH DARI SLIDE KE NOTES:** Mode pengawasan: human-in-the-loop (governance_reviewer memutuskan item review), human-on-the-loop (memantau alert & dashboard), human-in-command (owner bisa menghentikan pipeline). Fitur model risiko klaim (edukasi): log_claimed_amount, coverage_ratio, policy_tenure_days, prior_claim_count, claims_last_365d, late_payment_ratio, missed_payment_count, product_line (kemungkinan proksi), claim_type (SENSITIVE). income_band bukan fitur. Belum ada: analisis error per segmen, uji fairness, laporan penjelasan per skor.
- **TRANSISI:** Bagaimana kita membuktikan kemudian apa yang terjadi?
- **DURASI:** 2 menit

### Slide 27 — What the audit trail holds today
_J. Auditability · INTI · 2 menit_

- **TUJUAN:** Peserta membaca isi audit trail nyata dan menyadari apa yang belum tercatat.
- **BUKA DENGAN:** 'Kalau auditor minta bukti siapa yang menyetujui diagnosis LLM minggu ini, apa yang akan kita tunjukkan?'
- **YANG DISAMPAIKAN:** Query read-only ke governance.audit_log: 144 baris GOVERNANCE_CHECK (4 kali step19 × 36 cek; per eksekusi 10 ALLOWED, 13 DENIED, 13 PASS), 2 MODEL_ACTIVATE untuk dua model ACTIVE, 1 RETENTION_DRY_RUN dari step19b. Belum ada HUMAN_REVIEW_DECISION karena 50 item di governance.human_review masih PENDING (21 INCIDENT, 21 LLM_DIAGNOSIS, 8 QUARANTINE_BATCH). Jawaban jujur untuk auditor: mekanisme keputusan ada (apply_review_decision menulis audit), tetapi belum dijalankan.
- **CARA MEMBACA KODE/OUTPUT:** Query di slide bisa dijalankan siapa pun dengan hak baca governance (owner atau msig_governance_reviewer). Baris HUMAN_REVIEW_DECISION ditampilkan dengan 0 untuk menegaskan celah.
- **CONTOH:** Keputusan review dibuat dengan CLI: python -m msig_de.incidents review --review-id N --decision APPROVED|REJECTED --reviewer NAMA (menulis DB — bukan untuk demo ini).
- **PERTANYAAN UNTUK PESERTA:** Apa risiko tata kelola bila antrean review terus bertambah tanpa keputusan? → jawaban: §9/§10
- **MISKONSEPSI UMUM:** 'Ada tabel audit = semua aktivitas tercatat.' Hanya aksi yang secara eksplisit ditulis kode yang tercatat.
- **MATERI DARI SLIDE YANG DIGABUNG (sampaikan lisan bila waktu cukup):** [KONSEP UTAMA & YANG DIJELASKAN] Metrik monitoring adalah angka agregat untuk mendeteksi masalah cepat; tidak menyimpan siapa melakukan apa. Audit trail adalah catatan kejadian dengan pelaku, role, aksi, objek, hasil, dan detail. Ketertelusuran output AI berarti dari satu skor kita bisa kembali ke run, versi model dan hash, batch input, hasil validasi, keputusan kebijakan, dan keputusan manusia.
POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual): Residual: audit log berada di database yang sama dan bisa diubah admin; masa simpan belum ditetapkan; tidak semua aksi baca tercatat (PostgreSQL tidak mencatat SELECT secara default).
[KONSEP UTAMA & YANG DIJELASKAN] Setiap kontrol harus punya rantai: risiko yang ditangani, kontrol, cara uji, dan bukti. Tangga status: kebijakan tertulis, diimplementasikan, dijalankan, diuji, bukti disimpan, dinilai independen. File YAML proyek memakai lima status. Contoh: klasifikasi, proteksi, akses AI, least privilege, rahasia, versi model = IMPLEMENTED_AND_TESTED; human oversight, audit, insiden, retensi = IMPLEMENTED_AND_EXECUTED; backend rahasia enterprise = ILLUSTRATIVE_ONLY. [PERTANYAAN UNTUK PESERTA] Bukti apa yang menunjukkan kontrol bekerja?
- **DETAIL YANG DIPINDAH DARI SLIDE KE NOTES:** Query: SELECT action, outcome, count(*) FROM governance.audit_log GROUP BY 1, 2; (read-only, 13 Des 2026). Tangga status kontrol: 1 policy tertulis → 2 terimplementasi → 3 dieksekusi → 4 teruji → 5 bukti disimpan → 6 dinilai independen. Bukan bukti: file konfigurasi ada, dokumen kebijakan, checklist yang terisi.
- **TRANSISI:** Dari bukti ke pembuktian kontrol.
- **DURASI:** 2 menit

### Slide 28 — Not boundaries: folders, UI hiding, prompts
_K. Batas keamanan & keterbatasan · INTI · 2,5 menit_

- **TUJUAN:** Peserta membedakan kontrol kenyamanan dari batas keamanan yang sesungguhnya.
- **BUKA DENGAN:** 'Kita sudah sembunyikan halaman kunci di Streamlit dan menulis di prompt untuk mengabaikan instruksi di log. Apakah itu kontrol keamanan?'
- **YANG DISAMPAIKAN:** Tiga kontrol yang sering dianggap batas keamanan padahal bukan. (1) Folder isolation: aturan deny di .claude/settings.json dan .claudeignore adalah izin alat di sisi klien; pengguna bisa mengubahnya dan proses lain dengan user OS yang sama tetap bisa membaca file. (2) UI hiding: pilihan 'Preview Participant' hanya tampilan (auth.py menyebutnya eksplisit). Batas sebenarnya menurut auth.py: distribusi terpisah (paket peserta tanpa folder kunci/) dan otorisasi sisi server (hash PBKDF2 di MSIG_TRAINER_PASSWORD_HASH; mode lokal hanya di loopback). Bahkan Trainer Mode hanya membuka UI — koneksi database aplikasi tetap login owner. (3) Prompt instructions: SYSTEM_PROMPT membantu, tetapi model probabilistik bisa tetap mengikuti teks yang disuntikkan, dan data yang ada di prompt sudah terkirim ke penyedia.
- **CONTOH:** Kontrol nyata yang dipakai: role tanpa SELECT untuk ekstraksi metadata, GRANT per kolom, sanitasi sebelum prompt, LLM tanpa tool/DB, validasi pydantic, human review.
- **PERTANYAAN UNTUK PESERTA:** Sebutkan satu kontrol 'kenyamanan' lain di tempat kerja Anda yang sering dianggap kontrol keamanan. → jawaban: §9/§10
- **MISKONSEPSI UMUM:** 'Yang tidak terlihat di UI tidak bisa diakses.' Akses ditentukan oleh server, database, dan file system.
- **DETAIL YANG DIPINDAH DARI SLIDE KE NOTES:** Masing-masing tetap berguna: deny rules mencegah asisten membaca rahasia secara tidak sengaja; Preview memberi tampilan mengajar yang bersih; SYSTEM_PROMPT mengarahkan model. Batas nyata: database (GRANT), OS, atau kode di luar model. Auth trainer sisi server: PBKDF2 MSIG_TRAINER_PASSWORD_HASH, atau MSIG_TRAINER_LOCAL hanya di loopback.
- **TRANSISI:** Kejujuran berikutnya: keterbatasan arsitektur proyek ini sendiri.
- **DURASI:** 2,5 menit

### Slide 29 — Known limits: owner login + SET LOCAL ROLE
_K. Batas keamanan & keterbatasan · INTI · 2,5 menit_

- **TUJUAN:** Peserta tahu keterbatasan arsitektur akses proyek dan arah perbaikannya.
- **BUKA DENGAN:** 'Semua uji kita lulus. Sekarang mari kita cari cara melewatinya.'
- **YANG DISAMPAIKAN:** (1) Koneksi aplikasi memakai user di .env, yaitu pemilik database; di mesin build user ini superuser dengan BYPASSRLS (pg_roles). Role tugas hanya berlaku di dalam role_session(). (2) Modul yang memakai get_engine() langsung — model_registry (register/activate/load), runtime, sebagian incidents, simulator — berjalan dengan hak owner; kesalahan kode di sana tidak dibatasi GRANT. (3) Karena sesi milik owner, SQL 'RESET ROLE' akan mengembalikan hak penuh; sqlcheck.py menutupnya dengan filter kata kunci, dan ini dicatat sebagai gap di STREAMLIT_END_TO_END_TRACEABILITY.md. (4) audit_log dan model_registry berada di database yang sama dan bisa diubah owner. (5) Tidak ada RLS dan tidak ada ALTER DEFAULT PRIVILEGES; contoh nyata: tiga tabel staging.stream_* tanpa grant.
- **CONTOH:** Arah produksi: satu login per layanan (extract, publish, exporter, app) yang hanya menjadi anggota role tugasnya, tanpa hak owner; secret manager; audit log di penyimpanan terpisah/append-only.
- **PERTANYAAN UNTUK PESERTA:** Dari lima keterbatasan, mana yang paling penting diperbaiki sebelum produksi, dan siapa pemiliknya? → jawaban: §9/§10
- **MISKONSEPSI UMUM:** 'Uji 36/36 PASS berarti tidak ada celah.' Uji membuktikan role bekerja; uji tidak membuktikan semua kode memakai role.
- **TRANSISI:** Cek pemahaman bagian AI dan batas keamanan.
- **DURASI:** 2,5 menit

### Slide 30 — Regulations map onto controls you know
_L–M. Framework & skenario · OPSIONAL · 1 menit_

- **TUJUAN:** Peserta mengenal rujukan utama tanpa ceramah hukum.
- **BUKA DENGAN:** Slide OPSIONAL bila waktu sempit. Tegaskan dulu: ini orientasi, bukan nasihat hukum.
- **KONSEP UTAMA & YANG DIJELASKAN:** UU 27/2022 tentang Pelindungan Data Pribadi membedakan data pribadi umum dan spesifik; data kesehatan termasuk spesifik — relevan untuk diagnosis klaim. UU ini mewajibkan pemberitahuan tertulis kepada subjek data dan lembaga paling lambat 3×24 jam bila terjadi kegagalan pelindungan data pribadi. Untuk perusahaan asuransi, POJK 4/POJK.05/2021 mengatur manajemen risiko teknologi informasi bagi lembaga jasa keuangan nonbank, dirinci SEOJK 22/SEOJK.05/2021. POJK 22 Tahun 2023 mengatur pelindungan konsumen, termasuk pelindungan aset, privasi, dan data konsumen. Panduan Tata Kelola Kecerdasan Artifisial dari OJK (April 2025) ditujukan untuk perbankan; bisa menjadi referensi praktik, bukan kewajiban bagi asuransi. NIST AI RMF dan profil GenAI bersifat sukarela. ISO/IEC 27001 untuk sistem manajemen keamanan informasi, 42001 untuk sistem manajemen AI, 23894 untuk panduan manajemen risiko AI.
- **KATA KUNCI YANG DITEKANKAN:** Ini orientasi, bukan nasihat hukum. Nomor pasal dan status berlaku harus diverifikasi tim legal/compliance. Pemenuhan checklist ini tidak membuktikan kepatuhan regulasi. Jangan menerapkan aturan perbankan ke asuransi.
- **MISKONSEPSI UMUM:** 'Sertifikasi ISO berarti AI kita aman.' Sertifikasi menilai sistem manajemen, bukan menjamin setiap model aman.
- **MATERI DARI SLIDE YANG DIGABUNG (sampaikan lisan bila waktu cukup):** [KONSEP UTAMA & YANG DIJELASKAN] Tabel ini menghubungkan kontrol teknis M6 ke rujukan. Ini orientasi untuk diskusi, bukan pemetaan kepatuhan yang sudah diasesmen.
- **TRANSISI:** Sekarang semua kontrol kita satukan dalam satu arsitektur.
- **DURASI:** 1 menit (OPSIONAL)

### Slide 31 — Seven scenarios: trigger, control, evidence
_L–M. Framework & skenario · OPSIONAL · 1,5 menit_

- **TUJUAN:** Peserta menerapkan kontrol pada situasi nyata.
- **BUKA DENGAN:** Bagi kelas menjadi tujuh kelompok kecil; tiap kelompok membaca satu kartu skenario selama 30 detik.
- **KONSEP UTAMA & YANG DIJELASKAN:** Tiap kartu: pemicu, kontrol yang bekerja, hasil, bukti, dan risiko residual. A: asisten AI meminta contoh data — ditolak oleh desain, hanya metadata. B: analyst mencoba membaca email — permission denied. C: log berisi email dan password — disanitasi sebelum ke LLM. D: LLM mengembalikan JSON rusak — ditolak dan di-retry. E: LLM memberi akar masalah yang meyakinkan tetapi salah — manusia memverifikasi. F: artefak model berubah — hash tidak cocok, pipeline berhenti. G: API LLM tidak tersedia — fallback berlabel, insiden tetap ada.
- **KATA KUNCI YANG DITEKANKAN:** Every scenario must end with evidence, not with 'we trust the system'.
- **MISKONSEPSI UMUM:** 'Fallback mock berarti diagnosis tetap ada.' Mock berbasis aturan sederhana dan selalu diberi label; itu bukan penalaran LLM.
- **MATERI DARI SLIDE YANG DIGABUNG (sampaikan lisan bila waktu cukup):** [KONSEP UTAMA & YANG DIJELASKAN] Jalur utama data dan jalur diagnosis digambar terpisah. Setiap batas kepercayaan (database, layanan eksternal LLM, manusia) punya kontrol. Warna status: hijau = diuji, biru = dijalankan, ungu = ilustratif, abu = belum diimplementasikan atau bukti tidak tersedia.
- **TRANSISI:** Sekarang verifikasi sendiri di lab.
- **DURASI:** 1,5 menit (OPSIONAL)

### Slide 32 — Knowledge check — privacy, access, AI
_Knowledge check · INTI · 3,5 menit_

- **TUJUAN:** Mengecek pemahaman tiga pilar sebelum praktik.
- **BUKA DENGAN:** Minta peserta menjawab berpasangan: tiap pasangan memilih dua pertanyaan, 1 menit, lalu bagikan.
- **YANG DISAMPAIKAN:** Enam pertanyaan: tiga tentang klasifikasi & privasi (Q1–Q3), satu tentang akses (Q4), dua tentang guardrail AI dan batas keamanan (Q5–Q6). Pertanyaan cadangan (Participant Preview, guard yang meloloskan SELECT email, mengapa step19 menguji alih-alih membaca script GRANT, risiko read-only, dan lima pertanyaan ringkasan lama) ada di Trainer guide.
- **PERTANYAAN UNTUK PESERTA:** Enam pertanyaan di slide. → jawaban: §9/§10
- **MISKONSEPSI UMUM:** Menjawab dari ingatan slide, bukan dari kode. Arahkan peserta membuka file yang disebut di slide.
- **TRANSISI:** Sekarang buktikan sendiri: demo pemeriksaan governance, lalu praktik.
- **DURASI:** 3,5 menit

### Slide 33 — Demo A — run the 36 governance checks
_N–O. Praktik & Governance Checklist · INTI · 3 menit_

- **TUJUAN:** Mendemonstrasikan pembuktian kontrol end-to-end dengan satu perintah dan satu checker.
- **BUKA DENGAN:** 'Ini perintah yang akan Anda jalankan di LAB M6.1. Perhatikan: hasil yang diharapkan DENIED adalah PASS.'
- **YANG DISAMPAIKAN:** Langkah 1–2: tunjukkan daftar PRIVILEGE_TESTS (role, deskripsi, SQL, expected) dan logika savepoint yang selalu di-rollback. Langkah 3: jalankan dari root repo dengan .venv — script hanya menulis baris governance.audit_log dan file laporan di outputs/. Langkah 4: buka governance_checklist_results.md, tunjuk baris 'read customer email (PII column) | DENIED | DENIED'. Langkah 5: cek.py M6 membaca laporan dan menampilkan 36/36 (baris M6.3–M6.5 masih gagal sebelum dikerjakan). Langkah 6: tab Audit log di Streamlit menampilkan baris GOVERNANCE_CHECK baru. Langkah 7: lanjut ke LAB M6.3.
- **CARA MEMBACA KODE/OUTPUT:** Expected output terminal: JSON summary {"total": 36, "passed": 36, "failed": []}; exit code 0. Bila ada FAIL, exit code 5 dan nama cek muncul di 'failed'.
- **CONTOH:** Rencana cadangan: bila tidak ingin menulis audit_log saat kelas, tunjukkan laporan yang sudah ada (governance_check_report.json, 36/36) dan jalankan hanya langkah 5.
- **PERTANYAAN UNTUK PESERTA:** Mengapa audit_log ditulis setelah transaksi uji di-rollback, bukan di dalamnya? → jawaban: §9/§10
- **MISKONSEPSI UMUM:** 'Menjalankan step19 mengubah grant.' Tidak — semua uji di-rollback; hanya audit_log dan file laporan yang bertambah.
- **MATERI DARI SLIDE YANG DIGABUNG (sampaikan lisan bila waktu cukup):** [KONSEP UTAMA & YANG DIJELASKAN] Tujuh demo memetakan konsep ke file nyata. Jalankan step19 untuk menjalankan 36 pemeriksaan tata kelola terhadap database latihan lokal; hasilnya laporan JSON dan ringkasan markdown, serta baris audit di governance.audit_log. step19b menjalankan retensi mode DRY_RUN dan membuat backup bila pg_dump tersedia. [CONTOH ASURANSI / PROYEK] Bila pg_dump tidak tersedia di laptop peserta, step19b tetap menunjukkan retensi DRY_RUN; backup bisa didemokan trainer.
- **DETAIL YANG DIPINDAH DARI SLIDE KE NOTES:** Prasyarat: PostgreSQL berjalan, role M1 sudah diterapkan, .venv, root repo. Bila tidak ingin menulis audit_log, tunjukkan laporan yang sudah ada saja. Retensi (M6.2): step19b_retention_and_backup.py → DRY_RUN; trainer saja.
- **TRANSISI:** Giliran Anda: praktik terbimbing 15 menit.
- **DURASI:** 3 menit

### Slide 34 — Guided practice: a least-privilege auditor role
_N–O. Praktik & Governance Checklist · INTI · 15 menit_

- **TUJUAN:** Peserta mempraktikkan least privilege dan pembuktian.
- **BUKA DENGAN:** Mulai timer 15 menit secara terlihat di layar.
- **KONSEP UTAMA & YANG DIJELASKAN:** 0–2 menit: baca tugas. 2–9 menit: lengkapi m6_role_auditor.sql — role baru, tanpa hak default, beri USAGE dan SELECT hanya pada objek yang dibutuhkan auditor. 9–12 menit: jalankan jalankan_sql.py lalu cek.py M6. 12–15 menit: isi tiga baris checklist (kontrol, uji, bukti, status, residual).
- **KATA KUNCI YANG DITEKANKAN:** LAB lengkap ±60 menit; di slot 15 menit hanya Latihan M6.3 + pengisian checklist. M6.4 dan M6.5 menjadi pekerjaan rumah. Jangan tampilkan folder kunci.
- **MISKONSEPSI UMUM:** 'GRANT SELECT ON ALL TABLES lebih praktis.' Checker akan menandainya sebagai terlalu luas; auditor tidak perlu membaca PII.
- **PERTANYAAN UNTUK PESERTA:** Bagaimana membuktikan role sudah benar? → jawaban: §9/§10
- **DETAIL YANG DIPINDAH DARI SLIDE KE NOTES:** Pekerjaan rumah: M6.4 fungsi privasi (mask_email, mask_phone, redaksi_teks; hindari over-redaction) dan M6.5 checklist bagian D 'apa yang BELUM cukup untuk produksi'. LAB lengkap ±60 menit.
- **TRANSISI:** Satukan semuanya dalam Governance Checklist.
- **DURASI:** 15 menit

### Slide 35 — Governance Checklist: test, evidence, status
_N–O. Praktik & Governance Checklist · INTI · 2 menit_

- **TUJUAN:** Peserta memahami dan dapat memakai output resmi M6.
- **BUKA DENGAN:** Tanya: 'Baris checklist mana yang paling mudah diisi tanpa bukti — dan mengapa itu berbahaya?'
- **KONSEP UTAMA & YANG DIJELASKAN:** Checklist dibagi sembilan area dari identifikasi use case AI sampai monitoring dan insiden. Setiap baris wajib punya risiko, kontrol, implementasi, metode uji, bukti, pemilik, status, dan risiko residual. Contoh terisi menunjukkan bahwa sebagian kontrol sudah diuji, dan sebagian lain jujur ditandai belum diimplementasikan.
- **KATA KUNCI YANG DITEKANKAN:** A completed checklist is a management tool, not a compliance certificate. Status 'implemented and tested' requires reproducible evidence.
- **DETAIL YANG DIPINDAH DARI SLIDE KE NOTES:** Template kolom: Control ID · Domain · Risk · Requirement · Implementation · Test method · Evidence · Owner · Status · Residual risk. Status: Implemented and tested · Implemented but not tested · Partially implemented · Not implemented · Not applicable · Evidence unavailable.
- **TRANSISI:** Ringkasan dan jembatan ke M7.
- **DURASI:** 2 menit

### Slide 36 — Takeaways — and next: M7 workshop
_P. Ringkasan & referensi · INTI · 1,5 menit_

- **TUJUAN:** Merangkum tiga pilar dan menyambung ke M7.
- **BUKA DENGAN:** 'Security juga berarti mengendalikan akses yang SAH, perilaku AI, pemakaian data, dan aksi turunannya.'
- **YANG DISAMPAIKAN:** Data privacy: klasifikasi menentukan aturan; minimasi dulu, baru sanitasi di kode. Access control: role per tugas, dibuktikan dengan uji DENIED, bukan script GRANT. AI risk: output divalidasi dan manusia memutuskan. Batas keamanan nyata ada di database, OS, dan kode di luar model. Semuanya dihubungkan oleh governance, human oversight, auditability, monitoring, dan perbaikan berkelanjutan. PERTANYAAN CADANGAN (lima pertanyaan ringkasan edisi lama; jawaban di Trainer guide §9): autentikasi vs otorisasi · mengapa read-only tidak menghilangkan risiko privasi · apakah data pseudonim anonim · mengapa JSON valid bukan bukti benar · bolehkah skor risiko tinggi otomatis menolak klaim.
- **TRANSISI:** M7 — End-to-End Project (Workshop): build, validate, monitor, integrate, dan govern dalam satu solusi.
- **DURASI:** 1,5 menit

### Slide 37 — References
_P. Ringkasan & referensi · INTI · 0 menit_

- **TUJUAN:** Daftar rujukan.
- **BUKA DENGAN:** Slide rujukan — tidak dibahas, tunjukkan saja lokasinya.
- **KONSEP UTAMA & YANG DIJELASKAN:** Rujukan diverifikasi dari sumber resmi (JDIH, ojk.go.id, peraturan.go.id, nist.gov, iso.org, owasp, dokumentasi resmi vendor). Detail di M6_Reference_Register.md.
- **KATA KUNCI YANG DITEKANKAN:** Status regulasi dapat berubah; verifikasi ulang sebelum dipakai untuk keputusan.
- **TRANSISI:** Akhir deck. Pemetaan framework → kontrol yang lengkap ada di M6_Security_Control_Matrix.md.
- **DURASI:** 0 menit
