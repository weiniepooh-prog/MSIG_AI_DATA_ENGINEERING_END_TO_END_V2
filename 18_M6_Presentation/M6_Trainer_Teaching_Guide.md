# M6 — AI Governance & Security · Panduan Mengajar Trainer

Modul: Day 2 · M6 · 10.15–11.45 (90 menit) · Applied AI Enterprise Training Program — AI for Data Engineering · MSIG Life × MAXY Academy
Deck: `M6_AI_Governance_and_Security_MSIG.pptx` (35 slide; speaker notes identik dengan bagian 11 dokumen ini).

> Semua data, role, uji, dan skenario berasal dari proyek pelatihan SINTETIS. Materi ini **bukan** arsitektur keamanan MSIG Life, bukan kebijakan tata kelola MSIG, dan bukan status kepatuhan regulasi MSIG. Hasil 36/36 PASS hanya berlaku untuk database latihan lokal (PostgreSQL 16). Jangan membuka atau menampilkan `.env`, kredensial, folder `kunci/`, atau `02_Synthetic_Data/trainer_only/`. Jangan menjalankan uji keamanan terhadap sistem produksi. Bahan regulasi adalah orientasi, bukan nasihat hukum.

## 1. Prinsip mengajar

**"Security is not only about preventing unauthorized access. It is also about controlling authorized access, AI behavior, data usage, and downstream actions."**

Jangan mulai dari undang-undang atau framework. Mulai dari pipeline yang sudah dibangun di M1–M5, tandai aset dan titik risiko, lalu ajarkan kontrol. Untuk setiap kontrol pakai pola: apa yang dilindungi → apa yang bisa salah → mengapa penting → kontrol → cara kerja → lokasi implementasi → penanggung jawab → cara uji → bukti → risiko residual.

Selalu bedakan: kebijakan vs kontrol terimplementasi · terimplementasi vs teruji · uji kontrol vs asesmen kepatuhan formal · validasi format output AI vs verifikasi fakta · rekomendasi AI vs aksi yang diotorisasi.

## 2. Alur cerita lengkap

1. **Konteks** (slide 1–3): dari M5 ke M6; sembilan titik risiko pada pipeline proyek.
2. **Fondasi** (4–5): governance vs security vs privacy vs compliance; data vs AI governance; CIA; aset → ancaman → kerentanan → risiko → kontrol → uji → bukti; inherent vs residual.
3. **Pilar 1 — Data Privacy** (6–11): klasifikasi 117 kolom; privasi di sepanjang siklus hidup + minimasi; teknik perlindungan; sebelum-sesudah; asisten AI coding; sanitasi LLM.
4. **Pilar 2 — Access Control** (12–15): autentikasi vs otorisasi; matriks RBAC 7 role; least privilege dibuktikan dengan uji DENIED (36/36); read-only, kolom vs baris (RLS tidak ada), SoD, pemisahan lingkungan.
5. **Secrets** (16–17): hardcoded vs .env vs secret manager; Airflow secrets backend; siklus hidup rahasia; enkripsi.
6. **Pilar 3 — AI Risk** (18–21): risiko khas AI dan siklus hidup; risk register + heatmap (ilustratif); prompt injection; validasi output vs verifikasi fakta.
7. **ML governance & oversight** (22–24): inventaris & persetujuan model, joblib; fairness (belum diuji); rekomendasi AI vs keputusan.
8. **Audit & framework** (25–27): metrik vs audit trail; risk → control → test → evidence; regulasi & standar.
9. **Integrasi & praktik** (28–31): arsitektur terintegrasi; tujuh skenario; jembatan LAB; praktik terbimbing.
10. **Governance Checklist** (32) → **ringkasan + knowledge check + transisi M7** (33).

## 3. Alokasi waktu

| Bagian | Slide | Menit |
|---|---|---:|
| Introduction | 1–3 | 5 |
| B. Fundamentals | 4–5 | 3 |
| C. Pillar 1 — Data Privacy | 6–11 | 15 |
| D. Pillar 2 — Access Control | 12–15 | 12 |
| E. Secrets & Secure Configuration | 16–17 | 8 |
| F. Pillar 3 — AI Risk Mitigation | 18–19 | 6 |
| G. Generative AI Security | 20–21 | 6 |
| H. ML Governance & Human Oversight | 22–24 | 8 |
| J. Auditability & Frameworks | 25–27 | 7 |
| L. Integrated Secure Architecture | 28 | 3 |
| M. Scenarios | 29 | 3 |
| N. Practical Bridge | 30–31 | 9 |
| O. Governance Checklist | 32 | 3 |
| P. Summary | 33 | 2 |
| References | 34 | 0 |
| Appendix | 35 | 0 |
| **Total** | | **90** |

Pemetaan ke alokasi master prompt: konteks 8 · privasi 15 · akses 12 · secrets 8 · AI risk/GenAI 12 · ML governance/oversight 8 · audit/framework 7 · praktik 15 · checklist/KC 5 = 90.

Jika terlambat: ringkas slide 8 (cukup baris masking, pseudonymization, anonymization), slide 17 (cukup urutan lookup Airflow), slide 23 (satu kalimat: fairness belum diuji); di praktik cukup jalankan step19 sebagai demo trainer dan Latihan M6.3 menjadi pekerjaan rumah.

## 4. Panduan demonstrasi & praktik (15 menit) — perintah dari LAB.md / README

| Menit | Kegiatan | Perintah / file | Yang ditunjukkan | Bukti / ekspektasi |
|---|---|---|---|---|
| sebelum kelas | Trainer menjalankan pemeriksaan | `python 10_AI_Governance_Security/step19_execute_governance_checks.py` | 36 pemeriksaan; laporan JSON & MD; baris audit_log | 36/36 PASS; exit code 5 bila ada FAIL |
| 0–2 | Baca tugas | `17_Praktikum/M6_Governance_Security/LAB.md` (Latihan M6.3) | role auditor, deny by default | — |
| 2–9 | Tulis SQL | `latihan/m6_role_auditor.sql` | USAGE + SELECT hanya pada objek yang dibutuhkan; tanpa GRANT ALL | — |
| 9–12 | Jalankan & cek | `python 17_Praktikum/jalankan_sql.py 17_Praktikum/M6_Governance_Security/latihan/m6_role_auditor.sql` lalu `python 17_Praktikum/cek.py M6` | checker menandai grant terlalu luas | cek M6.3 lulus |
| 12–15 | Checklist | `latihan/m6_governance_checklist.md` / `M6_Governance_Checklist.md` | isi 3 baris: kontrol, uji, bukti, status, residual | status jujur |
| opsional (trainer) | Retensi & backup | `python 10_AI_Governance_Security/step19b_retention_and_backup.py` | retensi DRY_RUN; backup bila pg_dump ada | 0 baris eligible; restore test |
| pekerjaan rumah | M6.4, M6.5 | `latihan/m6_privasi.py`; checklist bagian D | mask_email, mask_phone, redaksi_teks; "apa yang belum cukup untuk produksi" | `python 17_Praktikum/cek.py M6` |

Catatan: LAB.md menulis `python`; README memakai `.venv/bin/python`. Gunakan interpreter lingkungan virtual proyek. Jangan menampilkan kunci jawaban (`kunci/`).

## 5. Fondasi yang perlu dikuasai trainer

### 5.1 Fakta proyek (terverifikasi dari file dan evidence)
- **Klasifikasi** (`msig_de/contracts.py`, `register_classification`): 117 kolom — INTERNAL 73, CONFIDENTIAL 24, PUBLIC 10, RESTRICTED 10; tag PERSONAL 17, SENSITIVE 4 (income_band, claim_type, diagnosis_code, bank_account_number). Aturan: EXCLUDE (restricted+sensitive), PSEUDONYMIZE (national_id), MASK (restricted), GENERALIZE (personal), NONE. `ai_metadata_allowed` selalu true; `ai_values_allowed` false untuk personal/sensitive/restricted.
- **Role** (`03_Database_Setup/sql/07_roles_and_grants.sql`): 7 role NOLOGIN; REVOKE ALL sebelum grant; analyst punya SELECT per kolom pada dim_customer + view masked; tidak ada RLS; tidak ada ALTER DEFAULT PRIVILEGES.
- **Sesi** (`msig_de/db.py`): aplikasi login sebagai owner lalu `SET LOCAL ROLE` dalam transaksi; role dicek terhadap allow-list. Grafana: login terpisah `msig_grafana_reader` (CONNECTION LIMIT 5, password dari env).
- **Perlindungan** (`msig_de/security.py`): HMAC-SHA256 pseudonymize dengan PSEUDONYM_SALT (menolak salt kosong); mask_email/phone/name/id; pola SECRET, PII, INJECTION.
- **Asisten AI coding**: role msig_metadata_preparer (USAGE saja); 24 objek, 299 kolom, 28 relasi; 11 komentar dan kolom restricted dihapus; 0 record mentah; leak check CLEAN. `.claude/settings.json` deny/allow (izin alat sisi klien).
- **Pemeriksaan** (`step19`): 36 cek (23 privilege + 13 proteksi/registry/higiene) → 36/36 PASS; uji tulis di-rollback; hasil ke governance.audit_log; exit 5 bila FAIL.
- **Retensi & backup** (`step19b`): retensi DRY_RUN (cutoff 2026-11-02, 0 eligible); backup 19,82 MB, 68 tabel; restore ke database uji menghasilkan jumlah baris identik untuk tiga tabel lalu database uji dihapus.
- **Model registry**: dua model ACTIVE dengan SHA-256 cocok; tepat satu ACTIVE per model; aktivasi menulis audit_log.

### 5.2 Rujukan eksternal (terverifikasi; lihat M6_Reference_Register.md)
- UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi — data pribadi spesifik meliputi antara lain data dan informasi kesehatan; pemberitahuan tertulis kegagalan pelindungan paling lambat 3×24 jam kepada subjek data dan lembaga.
- POJK 4/POJK.05/2021 (manajemen risiko TI untuk LJK Nonbank, termasuk asuransi) + SEOJK 22/SEOJK.05/2021; POJK 22 Tahun 2023 (pelindungan konsumen, termasuk pelindungan aset, privasi, dan data konsumen).
- OJK Tata Kelola Kecerdasan Artifisial Perbankan Indonesia (April 2025) — untuk perbankan; bukan kewajiban asuransi.
- NIST AI 100-1 (AI RMF 1.0) + NIST AI 600-1 (GenAI Profile); ISO/IEC 27001:2022, 42001:2023, 23894:2023; OWASP Top 10 for LLM Applications 2025.
- PostgreSQL: superuser dan BYPASSRLS selalu melewati RLS; pemilik tabel biasanya juga. Supabase: kunci service_role/secret melewati RLS — hanya untuk backend.
- Airflow: bila secrets backend alternatif diaktifkan, dicari pertama, lalu environment variable, lalu metastore.
- joblib: `joblib.load` berbasis pickle dan dapat mengeksekusi kode; jangan memuat file dari sumber tidak tepercaya.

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

- Supabase **BLOCKED_BY_CREDENTIALS**; semua eksekusi di PostgreSQL 16 lokal. **Tidak ada RLS** dan **tidak ada default privileges**.
- Aplikasi login sebagai **owner/admin** lalu SET LOCAL ROLE — risiko residual signifikan.
- PII mentah masih ada di `warehouse.dim_customer` (dilindungi grant kolom, tidak dihapus).
- Pseudonim memakai salt di `.env` → masih data pribadi.
- `.env` bukan vault enterprise; Secret Manager / Vault **ILLUSTRATIVE_ONLY**.
- Deny rules asisten AI adalah izin alat sisi klien, bukan isolasi OS.
- **claim_type** ber-tag SENSITIVE tetapi menjadi fitur model; **tidak ada uji fairness**.
- Retensi hanya **DRY_RUN**; masa simpan log LLM dan audit log **belum ditetapkan**; audit log tidak dilindungi dari perubahan admin.
- Catatan YAML (recovery: "backup/restore procedure not implemented") **bertentangan** dengan evidence restore terverifikasi — inkonsistensi dokumentasi.
- Tidak ada bukti TLS ke database atau enkripsi disk di lingkungan lokal.
- Tidak ada penilaian risiko formal — semua rating di register **ilustratif**.
- Persetujuan model adalah langkah script, bukan sign-off formal.
- Antrean human review tidak memiliki SLA/eskalasi (35 pending pada screenshot M5).
- LAB.md ±60 menit vs slot praktik 15 menit.
- Baris contoh dan log mentah di slide fiktif.

## 9. Pertanyaan knowledge check dan jawaban

1. **Autentikasi vs otorisasi?** Autentikasi membuktikan identitas (password, kunci, SSO, MFA). Otorisasi menentukan izin identitas itu atas objek (role → permission).
2. **Mengapa read-only tidak menghilangkan risiko privasi?** Pembaca read-only tetap dapat melihat dan menyalin data pribadi; kerahasiaan butuh pembatasan kolom/baris, masking, minimasi.
3. **Apakah data pseudonim anonim?** Tidak. Pemegang salt/kunci dapat menghubungkan kembali; tetap data pribadi.
4. **Mengapa JSON valid bukan bukti kebenaran?** Schema hanya memeriksa struktur; isi harus diverifikasi terhadap bukti run (contoh LAB: 1 dari 3 hipotesis benar).
5. **Bolehkah skor risiko tinggi otomatis menolak klaim?** Tidak. Skor advisory; keputusan mengikuti kebijakan, bukti, wewenang manusia, dan mempertimbangkan risiko fairness.
6. (Cadangan) **Mengapa .env bukan solusi enterprise?** Tidak ada kontrol akses per identitas, audit, versi, rotasi, pencabutan terpusat.
7. (Cadangan) **Inherent vs residual?** Sebelum vs sesudah kontrol; residual harus diterima pemilik risiko.
8. (Cadangan) **Bukti apa yang menunjukkan kontrol bekerja?** Uji yang dapat diulang dengan input, harapan, hasil aktual, waktu, pelaku — misalnya laporan step19 + audit_log.
9. (Cadangan) **Mengapa inventaris AI perlu?** Tidak bisa mengatur, menilai risiko, atau menunjuk pemilik untuk AI yang tidak terdaftar.
10. (Cadangan) **Mengapa rekomendasi AI divalidasi sebelum dieksekusi?** Output bisa salah, mengada-ada, atau hasil injeksi; LLM tidak memiliki wewenang bertindak.

## 10. Pertanyaan peserta yang mungkin muncul

- *"Apakah 36/36 PASS berarti sistem aman?"* — Berarti 36 skenario yang diuji berperilaku sesuai harapan di database lokal. Jalur owner/admin, RLS, Supabase, dan produksi tidak diuji.
- *"Bolehkah kami pakai LLM eksternal untuk data klaim?"* — Hanya setelah tujuan, klasifikasi, minimasi, persetujuan vendor, kontrak pemrosesan, dan tinjauan transfer data; default proyek: tidak mengirim data pribadi.
- *"Apakah aturan AI OJK untuk bank berlaku bagi asuransi?"* — Tidak sebagai kewajiban; bisa menjadi referensi praktik. Rujukan asuransi: POJK 4/POJK.05/2021 dan POJK 22/2023; konfirmasi ke tim compliance.
- *"Kalau API key terlanjur ditempel di chat AI?"* — Cabut dan rotasi segera; catat insiden.
- *"Kenapa reviewer tidak boleh mengubah ringkasan LLM?"* — Menjaga integritas bukti: keputusan manusia dicatat terpisah dari output AI.

---

## 11. Penjelasan per slide (sama dengan speaker notes)

### Slide 1 — M6 — AI Governance & Security
_Introduction · CORE · 0,5 menit_

- **TUJUAN:** Membuka modul M6.
- **KONSEP UTAMA & YANG DIJELASKAN:** Di M5 AI sudah menjadi task yang dieksekusi di dalam pipeline: DETECT, ENRICH, DIAGNOSE. Begitu AI ikut bekerja di dalam pipeline, muncul pertanyaan baru: data apa yang boleh dilihat AI, siapa yang boleh menjalankan apa, dan bagaimana kita membuktikan bahwa kontrolnya benar-benar bekerja. Modul ini menjawab dengan tiga pilar: Data Privacy, Access Control, AI Risk Mitigation.
- **KATA KUNCI YANG DITEKANKAN:** Semua contoh berasal dari proyek pelatihan SINTETIS. Ini bukan arsitektur keamanan MSIG Life, bukan kebijakan tata kelola MSIG, dan bukan status kepatuhan regulasi MSIG. Hasil uji keamanan yang ditampilkan hanya berlaku untuk lingkungan latihan lokal.
- **TRANSISI:** Kita sambungkan dulu M1–M5 ke pertanyaan M6.
- **DURASI:** 0,5 menit

### Slide 2 — From AI-enhanced pipeline to governed AI pipeline
_Introduction · CORE · 1,5 menit_

- **TUJUAN:** Peserta tahu arah modul, kerangka berpikir, dan output resmi.
- **KONSEP UTAMA & YANG DIJELASKAN:** M1–M4 membangun pipeline yang benar, berkualitas, dan andal. M2 memakai AI untuk menulis SQL. M5 memasukkan AI ke eksekusi pipeline. M6 bertanya: bagaimana pipeline yang memakai AI tetap aman, terkendali, dapat diaudit, dan bertanggung jawab? Alur cerita modul: kenali aset → pahami risiko → lindungi data sensitif → kendalikan akses → amankan integrasi AI → validasi output AI → atur keputusan → jaga jejak audit → buktikan kontrol bekerja.
- **ALASAN FUNDAMENTAL:** Kita sengaja tidak mulai dari undang-undang atau framework. Peserta Data Engineer perlu memahami risiko dan kontrol teknis lebih dulu; regulasi dan standar kemudian dipetakan ke kontrol yang sudah dipahami.
- **KATA KUNCI YANG DITEKANKAN:** Silabus resmi: data privacy, access control, mitigation strategy. Output resmi: Governance Checklist. Praktik terbimbing 15 menit; LAB lengkap M6 ±60 menit sehingga sebagian menjadi pekerjaan rumah.
- **TRANSISI:** Mari tandai titik risiko pada pipeline yang sudah kita bangun.
- **DURASI:** 1,5 menit

### Slide 3 — Every stage of an AI-enhanced pipeline creates a new exposure
_Introduction · CORE · 3 menit_

- **TUJUAN:** Peserta melihat bahwa risiko muncul di banyak titik, bukan hanya di model AI.
- **KONSEP UTAMA & YANG DIJELASKAN:** Ini pipeline yang sama dengan M1–M5. Tandai di mana data sensitif berada, siapa yang mengakses, di mana kredensial dipakai, dan di mana data keluar ke layanan AI. R1: source dan staging berisi data pribadi mentah (nama, NIK sintetis, email, telepon, alamat). R2: login database yang terlalu kuat bisa membaca semuanya. R3: password atau API key tersimpan di kode, config, atau log. R4: asisten AI coding di M2 hanya boleh melihat metadata yang disetujui, bukan data. R5: log error bisa memuat email, ID, atau password sebelum dikirim ke LLM. R6: isi log bisa berisi instruksi jahat (prompt injection). R7: file model joblib bisa diganti atau tidak disetujui. R8: skor risiko klaim dianggap keputusan bisnis. R9: tanpa jejak audit, kita tidak bisa membuktikan apa yang terjadi.
- **CONTOH ASURANSI / PROYEK:** Dalam asuransi jiwa dan kesehatan, satu klaim bisa memuat identitas pemegang polis, kode diagnosis, nomor rekening untuk pembayaran manfaat, dan data penerima manfaat. Kebocoran di salah satu titik berdampak pada nasabah, bukan hanya sistem.
- **KATA KUNCI YANG DITEKANKAN:** AI does not only add a model. It adds new data flows, new identities, new external boundaries, and new decisions.
- **MISKONSEPSI UMUM:** 'Keamanan AI = keamanan model.' Sebagian besar risiko justru ada di data yang masuk, akses, kredensial, dan cara output dipakai.
- **TRANSISI:** Supaya diskusi risiko konsisten, kita sepakati istilahnya dulu.
- **DURASI:** 3 menit

### Slide 4 — Governance, security, privacy and compliance are different jobs
_B. Fundamentals · CORE · 1,5 menit_

- **TUJUAN:** Peserta membedakan empat konsep yang sering tercampur.
- **KONSEP UTAMA & YANG DIJELASKAN:** Data governance mengatur data: siapa pemiliknya, klasifikasinya, kualitasnya, alurnya, siapa boleh akses, berapa lama disimpan. AI governance menambahkan hal khusus AI: inventaris sistem AI, penggunaan yang disetujui dan yang dilarang, penilaian risiko, validasi dan persetujuan model, kontrol output, pengawasan manusia, dan akuntabilitas. Governance menentukan aturan dan pengambil keputusan. Security melindungi kerahasiaan, integritas, ketersediaan dari ancaman. Privacy memastikan data pribadi dipakai secara sah, terbatas, dan sesuai tujuan. Compliance adalah pembuktian bahwa kewajiban yang berlaku dipenuhi, biasanya lewat asesmen formal.
- **CONTOH ASURANSI / PROYEK:** Satu aset: kolom email nasabah. Governance: email berklasifikasi RESTRICTED dan pemilik data menetapkan siapa boleh melihat. Security: role analyst tidak diberi hak SELECT pada kolom email. Privacy: email tidak dipakai untuk tujuan di luar layanan, dan tidak dikirim ke LLM. Compliance: auditor memeriksa kebijakan, bukti uji, dan proses — bukan hanya script.
- **KATA KUNCI YANG DITEKANKAN:** Policy is not a control. A control is not proven until it is tested.
- **MISKONSEPSI UMUM:** 'Kalau aman berarti patuh.' Keamanan teknis adalah salah satu bukti, bukan kepatuhan itu sendiri.
- **TRANSISI:** Kosakata risiko berikut kita pakai di setiap slide.
- **DURASI:** 1,5 menit

### Slide 5 — Asset → threat → vulnerability → risk → control → residual risk
_B. Fundamentals · CORE · 1,5 menit_

- **TUJUAN:** Peserta punya satu kerangka risiko untuk seluruh modul.
- **KONSEP UTAMA & YANG DIJELASKAN:** CIA: Confidentiality = data hanya dilihat pihak yang berhak. Integrity = data dan output AI tidak diubah tanpa wewenang. Availability = pipeline dan layanan tersedia, atau gagal dengan aman. Rantai risiko: aset yang dilindungi → ancaman (siapa/apa yang bisa merugikan) → kerentanan (kelemahan yang dimanfaatkan) → risiko (kemungkinan × dampak) → kontrol → uji kontrol → bukti → risiko residual.
- **POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual):** Contoh: dilindungi = kolom email/identitas nasabah; risiko = analyst membaca PII; kontrol = column-level GRANT + view v_customer_masked; lokasi = 03_Database_Setup/sql/07_roles_and_grants.sql; penanggung jawab = data owner + DBA; uji = step19 mencoba SELECT email sebagai msig_analyst; bukti = governance_check_report.json 'permission denied for table dim_customer'; risiko residual = aplikasi login sebagai owner/admin lalu SET LOCAL ROLE, sehingga kode yang salah tetap bisa membaca semuanya.
- **ISTILAH PENTING:** Inherent risk: risiko sebelum kontrol. Residual risk: risiko yang tersisa setelah kontrol; harus diterima (risk acceptance) oleh pemilik risiko, bukan oleh engineer sendirian.
- **KATA KUNCI YANG DITEKANKAN:** Angka pada bar inherent vs residual hanya ILUSTRASI. Proyek tidak memiliki penilaian risiko formal.
- **TRANSISI:** Pilar 1: privasi. Mulai dari mengenali data sensitif.
- **DURASI:** 1,5 menit

### Slide 6 — You cannot protect data you have not classified
_C. Pillar 1 — Data Privacy · CORE · 3 menit_

- **TUJUAN:** Peserta memahami klasifikasi sebagai dasar semua kontrol privasi.
- **KONSEP UTAMA & YANG DIJELASKAN:** Proyek memakai empat tingkat: PUBLIC, INTERNAL, CONFIDENTIAL, RESTRICTED, ditambah tag PERSONAL (data pribadi) dan SENSITIVE. Setiap kolom diberi aturan perlindungan otomatis: EXCLUDE bila restricted dan sensitif (diagnosis_code, bank_account_number), PSEUDONYMIZE untuk national_id, MASK untuk restricted lain, GENERALIZE untuk data pribadi (misal umur → age_band), NONE untuk lainnya. Dua flag untuk AI: metadata kolom boleh dibagikan ke AI, tetapi nilai kolom pribadi/sensitif/restricted tidak boleh.
- **POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual):** Dilindungi: 117 kolom sumber. Risiko: kolom sensitif diperlakukan seperti data biasa. Kontrol: klasifikasi di kode (contracts.py) dan tabel governance.column_classification. Penanggung jawab: data owner menetapkan, Data Engineer mengimplementasikan. Uji: step19 memeriksa cakupan 117/117 kolom. Bukti: governance_check_report.json. Residual: klasifikasi dibuat untuk dataset latihan; di perusahaan harus disetujui pemilik data dan ditinjau berkala.
- **CONTOH ASURANSI / PROYEK:** Diskusi: claim_type berklasifikasi SENSITIVE (jenis klaim bisa mengungkap kondisi kesehatan), tetapi dipakai sebagai fitur model ENRICH. Ini keputusan tata kelola yang perlu dicatat dan dikaji (lihat slide fairness).
- **KATA KUNCI YANG DITEKANKAN:** national_id di sini adalah nomor sintetis mirip NIK. Jangan pernah memakai NIK asli di latihan.
- **MISKONSEPSI UMUM:** 'Klasifikasi cukup sekali.' Kolom baru, tujuan baru, atau use case AI baru menuntut klasifikasi ulang.
- **TRANSISI:** Klasifikasi menjawab 'apa'. Siklus hidup menjawab 'di mana' data harus dilindungi.
- **DURASI:** 3 menit

### Slide 7 — Privacy must hold at every stage — and AI needs less data
_C. Pillar 1 — Data Privacy · CORE · 2 menit_

- **TUJUAN:** Peserta melihat privasi sebagai kontrol berlapis di seluruh pipeline.
- **KONSEP UTAMA & YANG DIJELASKAN:** Data pribadi harus dilindungi di setiap tahap, bukan hanya di database akhir. Prinsip minimasi data: ambil dan kirim hanya yang dibutuhkan. Pembatasan tujuan: data dikumpulkan untuk layanan polis dan klaim, bukan otomatis boleh dipakai untuk eksperimen AI. Untuk AI, sering cukup pola: model risiko tidak butuh nama atau email; LLM untuk diagnosis insiden tidak butuh identitas nasabah, cukup kode error dan statistik.
- **CONTOH ASURANSI / PROYEK:** Dalam proyek: warehouse memakai customer_pseudo_id; diagnosis_code diringkas menjadi diagnosis_group (huruf pertama); profiling untuk AI memakai agregasi dan rare-value suppression k=10. Backup berhasil dan restore diverifikasi pada database uji (identik untuk tiga tabel), tetapi retensi baru DRY_RUN (0 baris eligible) dan masa simpan log LLM serta audit log belum ditetapkan.
- **KATA KUNCI YANG DITEKANKAN:** Retention executed as DRY_RUN only — it is not a production retention policy.
- **MISKONSEPSI UMUM:** 'Data di warehouse aman karena internal.' Internal tetap butuh kontrol; banyak insiden berasal dari akses internal berlebih.
- **PERTANYAAN PESERTA & JAWABAN:** T: Catatan YAML mengatakan backup/restore belum diimplementasikan, tapi evidence menunjukkan restore terverifikasi? J: Benar, ada inkonsistensi dokumentasi. Bukti eksekusi (retention_backup_*.json) lebih kuat daripada catatan; inkonsistensi itu sendiri adalah temuan tata kelola dokumentasi.
- **TRANSISI:** Teknik perlindungan mana yang cocok untuk kebutuhan mana?
- **DURASI:** 2 menit

### Slide 8 — Masking, pseudonymization and anonymization are not the same
_C. Pillar 1 — Data Privacy · CORE · 3 menit_

- **TUJUAN:** Peserta tidak menganggap semua teknik setara.
- **KONSEP UTAMA & YANG DIJELASKAN:** Masking menyembunyikan sebagian nilai saat ditampilkan; aslinya tetap ada. Redaction menghapus bagian sensitif dari teks. Pseudonymization mengganti identitas dengan kode tetap; proyek memakai HMAC-SHA256 dengan PSEUDONYM_SALT sehingga hasilnya konsisten untuk join, dan fungsi menolak berjalan bila salt kosong. Tokenization memakai brankas pemetaan; tidak ada di proyek. Anonymization berarti identitas tidak bisa dipulihkan secara wajar; di proyek hanya berlaku pada profil agregat untuk AI. Encryption melindungi data saat disimpan/dikirim, tetapi pengguna berwenang tetap melihat data asli. Hashing satu arah, tetapi nilai yang mudah ditebak (nomor HP) bisa dicoba satu per satu bila tanpa kunci rahasia.
- **MEKANISME TEKNIS:** pseudonymize(value, prefix): HMAC-SHA256(salt, value) → 16 karakter hex pertama → prefix 'PER_'. Uji deterministik di step19: input sama menghasilkan token sama.
- **KATA KUNCI YANG DITEKANKAN:** Pseudonymized data is still personal data. Whoever holds the salt can re-link it.
- **MISKONSEPSI UMUM:** 'Sudah di-hash berarti anonim.' Hash tanpa kunci rahasia pada data ber-entropi rendah bisa ditebak; hash dengan kunci tetap pseudonim.
- **PERTANYAAN PESERTA & JAWABAN:** T: Apakah data pseudonim boleh dikirim ke LLM eksternal? J: Tetap data pribadi. Perlu tujuan yang sah, persetujuan internal, dan minimasi. Default proyek: tidak dikirim.
- **TRANSISI:** Lihat sebelum-sesudah pada data proyek.
- **DURASI:** 3 menit

### Slide 9 — Before and after: the analyst sees what the task needs
_C. Pillar 1 — Data Privacy · CORE · 2 menit_

- **TUJUAN:** Peserta melihat hasil kontrol yang sudah diuji, bukan hanya konsep.
- **KONSEP UTAMA & YANG DIJELASKAN:** Baris contoh di slide adalah fiktif. Kolom kiri: data mentah di source. Tengah: view v_customer_masked untuk analyst. Kanan: warehouse memakai pseudonim dan generalisasi. Hasil uji step19: tidak ada nilai mentah pada 50 baris yang diperiksa dari view masked; fungsi mask_email menghasilkan 'b***@example.com'; 3306 pelanggan di warehouse memiliki pseudonim; query email oleh analyst ditolak.
- **KATA KUNCI YANG DITEKANKAN:** Masking at the view does not remove raw values from the table. Protection relies on the column grant.
- **MISKONSEPSI UMUM:** 'Karena ada view masked, tabel sudah aman.' Tanpa pencabutan hak akses ke tabel asli, view hanya kosmetik. Di proyek, analyst memang hanya diberi SELECT per kolom non-PII.
- **PERTANYAAN PESERTA & JAWABAN:** T: Siapa yang masih bisa melihat email asli? J: Owner/admin database dan role yang diberi hak (misal staging processor di jalur proses). Itu harus didokumentasikan sebagai risiko residual.
- **TRANSISI:** Prinsip yang sama berlaku untuk asisten AI coding di M2.
- **DURASI:** 2 menit

### Slide 10 — AI coding assistants get approved metadata — never data or secrets
_C. Pillar 1 — Data Privacy · CORE · 2,5 menit_

- **TUJUAN:** Peserta tahu cara memberi konteks ke asisten AI tanpa membocorkan data.
- **KONSEP UTAMA & YANG DIJELASKAN:** Asisten AI coding perlu memahami skema, bukan isi data. Proyek membuat lingkungan AI terkendali: ekstraksi metadata memakai role msig_metadata_preparer yang hanya punya USAGE (bisa melihat struktur, tidak bisa membaca baris), menghapus komentar dan kolom restricted, tidak menyertakan host atau nama database, dan memeriksa kebocoran setelah ekspor. Folder kerja AI diberi aturan deny untuk membaca .env, data sintetis, output, dan runtime, serta melarang menjalankan psql, curl, python, dan WebFetch.
- **POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual):** Dilindungi: data dan kredensial. Risiko: asisten AI membaca .env atau data lalu mengirimnya ke penyedia. Kontrol: metadata disetujui + deny rules. Uji: row_access_check DENIED, leak check CLEAN. Bukti: metadata_extraction_report.json. Residual: aturan deny adalah izin alat di sisi klien; pengguna bisa mengubahnya, dan tidak setara isolasi sistem operasi/container. 'Install lokal' juga tidak berarti 'inferensi lokal': prompt tetap dikirim ke penyedia model.
- **KATA KUNCI YANG DITEKANKAN:** Do not paste real data, connection strings or keys into any AI prompt. If a secret is pasted, rotate it.
- **MISKONSEPSI UMUM:** 'Asisten AI berjalan di laptop saya, jadi datanya tidak keluar.' Alat terpasang lokal, tetapi model berjalan di server penyedia.
- **TRANSISI:** Model ML dan LLM butuh aturan data tersendiri.
- **DURASI:** 2,5 menit

### Slide 11 — Sanitize in code before any data reaches an LLM
_C. Pillar 1 — Data Privacy · CORE · 2,5 menit_

- **TUJUAN:** Peserta tahu bahwa sanitasi harus dipaksakan oleh kode.
- **KONSEP UTAMA & YANG DIJELASKAN:** Untuk ML: fitur model ENRICH adalah perilaku klaim dan pembayaran, tanpa identitas. Untuk GenAI: konteks insiden melewati empat tahap sebelum dikirim: hapus pola rahasia, hapus pola data pribadi, deteksi dan netralkan instruksi injeksi, batasi ukuran, lalu bungkus log sebagai data tidak terpercaya. Contoh mentah vs tersanitasi di slide adalah fiktif.
- **POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual):** Dilindungi: PII dan kredensial di log. Risiko: LLM eksternal menerima dan menyimpan data. Kontrol: sanitasi berbasis kode + minimasi konteks. Uji: step19 'AI payload sanitized redacted=True, flags=2'; 'structured logs contain no emails/IDs/API keys'. Residual: regex bisa melewatkan format baru (nama orang dalam teks bebas tidak selalu terdeteksi); penyedia LLM eksternal adalah batas kepercayaan — di perusahaan butuh persetujuan vendor, kontrak pemrosesan data, dan tinjauan transfer data.
- **KATA KUNCI YANG DITEKANKAN:** Do not ask the LLM to remove sensitive data. Remove it before the prompt.
- **MISKONSEPSI UMUM:** 'Kami menambahkan instruksi: jangan ulangi data pribadi.' Instruksi tidak mencegah data terkirim; data sudah berada di penyedia.
- **TRANSISI:** Pilar 2: siapa boleh mengakses apa.
- **DURASI:** 2,5 menit

### Slide 12 — Authentication: who you are. Authorization: what you may do.
_D. Pillar 2 — Access Control · CORE · 2 menit_

- **TUJUAN:** Peserta membedakan autentikasi dan otorisasi, serta akun manusia vs layanan.
- **KONSEP UTAMA & YANG DIJELASKAN:** Autentikasi menjawab 'siapa kamu' (password, kunci, SSO, MFA). Otorisasi menjawab 'apa yang boleh kamu lakukan'. Identity bisa manusia atau layanan. Role adalah kumpulan izin; permission adalah hak atas objek (SELECT pada tabel X). Di proyek, tujuh role dibuat NOLOGIN — tidak bisa login, hanya membawa izin. Aplikasi login sebagai owner lalu menjalankan SET LOCAL ROLE ke role tugas di dalam transaksi; role dicek terhadap daftar yang diizinkan. Grafana memakai login terpisah msig_grafana_reader dengan password dari environment variable, tidak pernah dicetak.
- **POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual):** Residual: karena aplikasi login sebagai owner/admin, SET LOCAL ROLE adalah pembatasan sukarela oleh kode. Di produksi, setiap layanan sebaiknya punya login sendiri dengan hak minimum, tanpa hak owner.
- **KATA KUNCI YANG DITEKANKAN:** Shared admin credentials destroy accountability: you cannot tell who did what.
- **MISKONSEPSI UMUM:** 'Sudah pakai password kuat berarti aman.' Password kuat hanya autentikasi; tanpa otorisasi sempit, akun sah tetap bisa membaca semuanya.
- **TRANSISI:** Bagaimana role dirancang?
- **DURASI:** 2 menit

### Slide 13 — Each pipeline role gets only the permissions its task needs
_D. Pillar 2 — Access Control · CORE · 3 menit_

- **TUJUAN:** Peserta mampu membaca matriks izin dan alasannya.
- **KONSEP UTAMA & YANG DIJELASKAN:** Setiap role mengikuti tugas di pipeline. source_reader hanya membaca source. staging_processor membaca source, menulis staging dan monitoring, membaca warehouse untuk join, dan boleh INSERT ke audit_log, human_review, llm_interactions. publisher membaca staging dan menulis warehouse, tidak menyentuh source. analyst membaca warehouse dan mart, tetapi pada dim_customer hanya kolom non-PII, plus view masked. monitoring_viewer membaca metrik monitoring, view agregat quarantine, dan sebagian kolom human_review. governance_reviewer memutuskan review dan menutup insiden, tidak bisa menulis ulang ringkasan atau membaca warehouse. metadata_preparer hanya USAGE: melihat struktur, tidak membaca baris.
- **ALASAN FUNDAMENTAL:** Pemisahan role membatasi dampak bila satu identitas disalahgunakan (blast radius).
- **KATA KUNCI YANG DITEKANKAN:** Role design follows tasks, not job titles.
- **MISKONSEPSI UMUM:** 'Data Engineer butuh akses penuh supaya cepat.' Akses penuh untuk eksplorasi di dev; jalur produksi memakai role tugas.
- **TRANSISI:** Apakah grant ini benar-benar berlaku? Kita uji.
- **DURASI:** 3 menit

### Slide 14 — Least privilege is proven by DENIED tests, not by grant scripts
_D. Pillar 2 — Access Control · CORE · 3 menit_

- **TUJUAN:** Peserta paham bahwa kontrol akses dibuktikan lewat uji negatif.
- **KONSEP UTAMA & YANG DIJELASKAN:** Script grant hanya menyatakan niat. Bukti datang dari uji: berganti role, mencoba operasi, dan memeriksa apakah hasilnya sesuai harapan. Uji yang paling penting adalah yang diharapkan DITOLAK. Uji tulis dijalankan dalam transaksi yang di-rollback agar tidak mengubah data. Hasilnya dicatat ke governance.audit_log; bila ada yang gagal, script keluar dengan kode 5 sehingga pipeline/CI bisa berhenti.
- **CONTOH ASURANSI / PROYEK:** Contoh: monitoring_viewer membaca run history (ALLOWED) tetapi mencoba membaca prompt LLM ditolak — karena prompt bisa memuat konteks insiden. governance_reviewer boleh memutuskan review, tetapi tidak boleh menulis ulang ringkasan LLM.
- **KATA KUNCI YANG DITEKANKAN:** 36/36 PASS was executed on the local training database. It is not evidence about Supabase or any MSIG system.
- **MISKONSEPSI UMUM:** 'Kalau uji lulus semua berarti tidak ada risiko.' Uji hanya membuktikan skenario yang diuji. Login owner, default privileges, dan RLS tidak diuji karena tidak dikonfigurasi.
- **TRANSISI:** Akses read-only belum menyelesaikan masalah privasi.
- **DURASI:** 3 menit

### Slide 15 — Read-only is not confidential: restrict columns, rows and duties
_D. Pillar 2 — Access Control · CORE · 4 menit_

- **TUJUAN:** Peserta tidak menyamakan read-only dengan aman.
- **KONSEP UTAMA & YANG DIJELASKAN:** Read-only hanya mencegah perubahan; pembaca read-only tetap bisa menyalin seluruh data pribadi. Pembatasan kolom menyembunyikan kolom sensitif (sudah ada di proyek). Pembatasan baris (Row-Level Security) menyaring baris per pengguna atau peran, misalnya hanya klaim cabang tertentu — tidak diimplementasikan di proyek. Di PostgreSQL, superuser, role dengan BYPASSRLS, dan biasanya pemilik tabel melewati RLS. Di Supabase, kunci service_role/secret melewati RLS sehingga hanya boleh dipakai di backend, dan menambah policy tanpa mencabut grant tidak cukup.
- **POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual):** Separation of duties: pihak yang memproses tidak sekaligus menyetujui; reviewer tidak bisa mengubah output model. Environment separation: dev, test, dan prod memakai kredensial berbeda; data produksi tidak dipakai untuk latihan. Residual di proyek: tidak ada RLS, tidak ada default privileges, satu database lokal untuk semua tahap latihan.
- **KATA KUNCI YANG DITEKANKAN:** Do not claim that Supabase access is protected by RLS. In this project RLS is not configured.
- **PERTANYAAN PESERTA & JAWABAN:** T: Bagaimana cara mengujinya? J: Login sebagai role, query baris di luar cakupan, harapkan 0 baris; uji juga jalur API dan kunci service.
- **TRANSISI:** Akses butuh kredensial. Kredensial adalah rahasia.
- **DURASI:** 4 menit

### Slide 16 — Secrets belong at runtime, not in code, prompts or Git
_E. Secrets & Secure Configuration · CORE · 4 menit_

- **TUJUAN:** Peserta memahami tempat yang benar untuk rahasia.
- **KONSEP UTAMA & YANG DIJELASKAN:** Rahasia adalah nilai yang memberi akses: password database, API key, token, private key, connection string, dan juga salt pseudonimisasi. Kesalahan umum: menulisnya di kode, notebook, prompt AI, commit Git, atau log. Proyek memakai .env lokal yang di-gitignore dengan izin file 600; .env.example hanya berisi nama variabel tanpa nilai; SQLAlchemy hide_parameters=True agar parameter tidak muncul di pesan error. Batas .env: teks biasa di disk, tidak ada log akses, tidak ada rotasi otomatis, mudah tersalin. Secret manager enterprise menambahkan kontrol akses IAM, log audit, versi, dan rotasi.
- **POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual):** Uji di step19: 'no real keys committed' dan '.env gitignored, .env.example placeholders only' PASS. Residual: .env tetap file teks; backend enterprise hanya ilustratif; tidak ada log siapa membaca rahasia.
- **KATA KUNCI YANG DITEKANKAN:** If a secret was pasted into chat, a prompt or a commit: rotate it. Deleting the message is not enough.
- **MISKONSEPSI UMUM:** '.env aman karena tidak di-commit.' Itu baru mencegah satu jalur kebocoran.
- **PERTANYAAN PESERTA & JAWABAN:** T: Mengapa .env bukan solusi enterprise lengkap? J: Tidak ada kontrol akses per identitas, audit, versi, rotasi, atau pencabutan terpusat.
- **TRANSISI:** Bagaimana Airflow mengambil rahasia, dan bagaimana siklus hidup rahasia dikelola?
- **DURASI:** 4 menit

### Slide 17 — Airflow should fetch credentials at runtime from a secrets backend
_E. Secrets & Secure Configuration · CORE · 4 menit_

- **TUJUAN:** Peserta tahu pola pengambilan rahasia saat runtime.
- **KONSEP UTAMA & YANG DIJELASKAN:** Airflow mencari connection dan variable berurutan: backend rahasia alternatif bila dikonfigurasi, lalu environment variable, lalu database metastore. Proyek lokal memakai environment variable AIRFLOW_CONN_*. Di lingkungan enterprise, bagian [secrets] backend bisa diarahkan ke Google Secret Manager atau HashiCorp Vault sehingga task mengambil kredensial saat runtime dan aksesnya tercatat. Siklus hidup rahasia: buat, simpan, beri akses, gunakan, rotasi, cabut, audit. Bila bocor: cabut dan rotasi dulu, baru investigasi.
- **POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual):** Enkripsi saat transit (TLS) dan saat tersimpan (disk, database, backup) melindungi dari penyadapan dan pencurian media, tetapi tidak dari pengguna berwenang yang membaca data. Di proyek lokal, bukti TLS ke database dan enkripsi disk tidak ada — tandai sebagai 'evidence unavailable', bukan 'implemented'.
- **KATA KUNCI YANG DITEKANKAN:** Backend configuration shown is ILLUSTRATIVE. Do not describe it as implemented.
- **MISKONSEPSI UMUM:** 'Data terenkripsi berarti privasi terjaga.' Enkripsi tidak membatasi siapa yang berwenang membaca.
- **TRANSISI:** Pilar 3: risiko yang berasal dari AI itu sendiri.
- **DURASI:** 4 menit

### Slide 18 — AI adds risks that traditional controls do not cover
_F. Pillar 3 — AI Risk Mitigation · CORE · 3 menit_

- **TUJUAN:** Peserta paham kenapa AI butuh kontrol tambahan.
- **KONSEP UTAMA & YANG DIJELASKAN:** Risiko tradisional tetap ada: akses tidak sah, injeksi SQL, salah konfigurasi, gangguan layanan. AI menambah risiko karena perilakunya bergantung pada data dan probabilistik: bias data latih, kebocoran fitur, drift, prediksi salah, ketergantungan berlebihan, serta risiko khusus LLM seperti prompt injection, pengungkapan data sensitif, halusinasi, penanganan output yang tidak aman, dan agensi berlebih. Risiko ini muncul di setiap tahap siklus hidup, bukan hanya saat model dipakai.
- **ALASAN FUNDAMENTAL:** NIST AI RMF menyusun manajemen risiko AI dalam empat fungsi: GOVERN, MAP, MEASURE, MANAGE. Profil GenAI (NIST AI 600-1) menambahkan risiko khas AI generatif.
- **KATA KUNCI YANG DITEKANKAN:** AI risk management is continuous; it does not end at deployment.
- **TRANSISI:** Risiko ini dicatat dalam register.
- **DURASI:** 3 menit

### Slide 19 — A risk register links each AI risk to an owner, a control and evidence
_F. Pillar 3 — AI Risk Mitigation · CORE · 3 menit_

- **TUJUAN:** Peserta mampu menyusun dan membaca risk register AI.
- **KONSEP UTAMA & YANG DIJELASKAN:** Register mengikat setiap risiko pada sistem AI, penyebab, dampak, kontrol, cara uji, bukti, pemilik, dan risiko residual. Heatmap menunjukkan perpindahan dari risiko bawaan ke risiko residual setelah kontrol.
- **CONTOH ASURANSI / PROYEK:** Baris ENRICH: 'skor risiko dipakai menolak klaim'. Kontrol: skor bersifat advisory, keputusan klaim tetap proses manusia. Bukti proyek: dokumentasi dan desain pipeline (tidak ada aksi otomatis). Residual: pengguna downstream tetap bisa salah menafsirkan skor — perlu pelatihan dan label.
- **KATA KUNCI YANG DITEKANKAN:** Semua nilai likelihood, impact, dan rating di slide dan dokumen register adalah ILUSTRASI untuk latihan. Proyek tidak memiliki penilaian risiko formal, dan nilai ini tidak mewakili MSIG.
- **MISKONSEPSI UMUM:** 'Register cukup dibuat sekali untuk audit.' Register adalah dokumen hidup yang ditinjau saat model, data, atau penggunaan berubah.
- **TRANSISI:** Ancaman paling khas GenAI: prompt injection.
- **DURASI:** 3 menit

### Slide 20 — Treat logs and documents as untrusted data, never as instructions
_G. Generative AI Security · CORE · 3 menit_

- **TUJUAN:** Peserta paham prompt injection dan mitigasi berlapis.
- **KONSEP UTAMA & YANG DIJELASKAN:** Prompt injection terjadi ketika teks yang seharusnya data diperlakukan model sebagai instruksi. Pada DIAGNOSE, sumber paling mungkin adalah isi log atau data error yang ikut dikirim (injeksi tidak langsung). Pertahanan berlapis: kirim sesedikit mungkin, hapus rahasia dan PII, netralkan pola injeksi yang dikenal, bungkus log sebagai data tidak terpercaya, jangan beri LLM akses tool atau database, paksa output JSON terstruktur yang divalidasi, dan wajibkan review manusia.
- **POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual):** Bukti: skenario D dengan REAL_API, dua pola injeksi dinetralkan, output valid. Residual: daftar pola tidak lengkap dan model dapat tetap terpengaruh; karena itu batas utama adalah LLM tidak memiliki kewenangan untuk bertindak.
- **KATA KUNCI YANG DITEKANKAN:** The strongest prompt-injection control is limiting what the model is allowed to do.
- **MISKONSEPSI UMUM:** 'Cukup tulis di system prompt: abaikan instruksi dari log.' Itu membantu tetapi bukan kontrol yang dapat diandalkan.
- **TRANSISI:** Tanpa serangan pun, output LLM harus divalidasi.
- **DURASI:** 3 menit

### Slide 21 — Valid JSON is not a correct answer: validate format, then verify facts
_G. Generative AI Security · CORE · 3 menit_

- **TUJUAN:** Peserta membedakan validasi format dan verifikasi kebenaran.
- **KONSEP UTAMA & YANG DIJELASKAN:** Validasi teknis memastikan bentuk output: JSON bisa dibaca, field wajib ada, nilai severity sah, saran SQL destruktif ditandai dan tidak dijalankan, dan human_review_required selalu true. Validasi ini tidak membuktikan bahwa analisis benar. Verifikasi fakta dilakukan manusia dengan membandingkan hipotesis terhadap bukti run. Pada uji coba LAB dengan REAL_API, dari tiga hipotesis hanya satu yang benar; dua lainnya salah tetapi terdengar meyakinkan.
- **POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual):** Excessive agency dicegah karena LLM tidak punya akses database, tool, atau jalur tulis. Kegagalan layanan: 3 percobaan, lalu fallback mock berlabel; insiden tetap tercatat. Residual: reviewer bisa terlalu percaya (automation bias); antrean review bisa menumpuk (pada saat screenshot dashboard M5, 35 human review masih pending).
- **KATA KUNCI YANG DITEKANKAN:** Never execute an AI recommendation directly. Validate, verify, then authorize.
- **PERTANYAAN PESERTA & JAWABAN:** T: Mengapa JSON valid bukan bukti benar? J: Schema hanya mengecek struktur. Isi bisa salah, mengada-ada, atau menyesatkan.
- **TRANSISI:** Pilar 3 juga mencakup model ML klasik.
- **DURASI:** 3 menit

### Slide 22 — Only an approved, versioned, hash-verified model may run
_H. ML Governance & Human Oversight · CORE · 3 menit_

- **TUJUAN:** Peserta paham inventaris model dan alur persetujuan.
- **KONSEP UTAMA & YANG DIJELASKAN:** Inventaris AI menjawab: model apa yang berjalan, versi berapa, siapa pemiliknya, dan statusnya. Di proyek, registry menyimpan versi, hash SHA-256 artefak, status, dan waktu aktivasi. Model baru berstatus CANDIDATE; aktivasi mencatat ke audit_log. Sebelum load, hash dibandingkan; bila beda, pipeline berhenti (fail-closed).
- **ALASAN FUNDAMENTAL:** Dokumentasi joblib memperingatkan bahwa joblib.load berbasis pickle dapat mengeksekusi kode Python arbitrer, sehingga tidak boleh memuat file dari sumber tidak tepercaya. Verifikasi hash melindungi integritas artefak.
- **POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual):** Uji step19: tepat satu ACTIVE per model; hash artefak cocok. Residual: persetujuan masih langkah teknis, bukan persetujuan formal pemilik model; belum ada validasi independen; hash di database yang sama bisa diubah oleh admin.
- **KATA KUNCI YANG DITEKANKAN:** An AI inventory is the starting point of AI governance: you cannot govern what you have not listed.
- **PERTANYAAN PESERTA & JAWABAN:** T: Mengapa inventaris AI perlu? J: Tanpa daftar sistem AI, kita tidak tahu apa yang harus dinilai risikonya, siapa pemiliknya, dan model mana yang berjalan.
- **TRANSISI:** Model yang disetujui tetap bisa tidak adil atau disalahgunakan.
- **DURASI:** 3 menit

### Slide 23 — Insurance AI must be checked for unfair and unexplained outcomes
_H. ML Governance & Human Oversight · CORE · 2 menit_

- **TUJUAN:** Peserta melihat aspek keadilan sebagai bagian tata kelola model.
- **KONSEP UTAMA & YANG DIJELASKAN:** Risiko model mencakup skor salah, drift, dan penggunaan di luar tujuan. Pada model risiko klaim edukatif, claim_type diklasifikasikan SENSITIVE karena jenis klaim dapat mengungkap kondisi kesehatan, namun dipakai sebagai fitur. Ini tidak otomatis salah, tetapi harus diputuskan secara sadar: apakah fitur relevan, apakah ada alternatif, dan apakah dampaknya diuji per segmen.
- **KATA KUNCI YANG DITEKANKAN:** Proyek TIDAK melakukan uji fairness. Jangan menyatakan model adil atau tidak adil; nyatakan bahwa ini belum diuji.
- **MISKONSEPSI UMUM:** 'Kalau tidak memakai atribut sensitif, model pasti adil.' Variabel proksi bisa membawa informasi yang sama.
- **PERTANYAAN PESERTA & JAWABAN:** T: Bolehkah skor risiko tinggi menjadi alasan menolak klaim? J: Tidak. Skor bersifat advisory; keputusan klaim mengikuti kebijakan, bukti, dan wewenang manusia.
- **TRANSISI:** Siapa yang memutuskan: model atau manusia?
- **DURASI:** 2 menit

### Slide 24 — AI recommends; a policy or a person decides
_H. ML Governance & Human Oversight · CORE · 3 menit_

- **TUJUAN:** Peserta paham batas antara rekomendasi AI dan keputusan.
- **KONSEP UTAMA & YANG DIJELASKAN:** Output AI adalah masukan, bukan keputusan. Di proyek, kebijakan deterministik menentukan aksi: aturan kualitas kritis yang gagal selalu memblokir publikasi walaupun model anomali normal; flag anomali tidak memblokir tetapi memicu review; skor risiko klaim hanya informasi. Human-in-the-loop: manusia menyetujui sebelum aksi; human-on-the-loop: manusia memantau dan bisa intervensi; human-in-command: manusia berwenang menghentikan sistem.
- **POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual):** Bukti: tabel human_review dengan kolom keputusan; role governance_reviewer hanya bisa UPDATE kolom keputusan (uji 'rewrite summary DENIED'). Residual: antrean review belum tentu diselesaikan; tidak ada SLA review; tidak ada eskalasi otomatis.
- **KATA KUNCI YANG DITEKANKAN:** A high claim risk score must never automatically reject a claim.
- **TRANSISI:** Bagaimana kita membuktikan kemudian apa yang terjadi?
- **DURASI:** 3 menit

### Slide 25 — Metrics tell you something is wrong; audit trails tell you who did what
_J. Auditability & Frameworks · CORE · 2,5 menit_

- **TUJUAN:** Peserta membedakan monitoring dan audit trail.
- **KONSEP UTAMA & YANG DIJELASKAN:** Metrik monitoring adalah angka agregat untuk mendeteksi masalah cepat; tidak menyimpan siapa melakukan apa. Audit trail adalah catatan kejadian dengan pelaku, role, aksi, objek, hasil, dan detail. Ketertelusuran output AI berarti dari satu skor kita bisa kembali ke run, versi model dan hash, batch input, hasil validasi, keputusan kebijakan, dan keputusan manusia.
- **POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual):** Residual: audit log berada di database yang sama dan bisa diubah admin; masa simpan belum ditetapkan; tidak semua aksi baca tercatat (PostgreSQL tidak mencatat SELECT secara default).
- **KATA KUNCI YANG DITEKANKAN:** An audit trail that administrators can silently edit is weak evidence.
- **TRANSISI:** Dari bukti ke pembuktian: risk → control → test → evidence.
- **DURASI:** 2,5 menit

### Slide 26 — A control counts only when a test produces evidence
_J. Auditability & Frameworks · CORE · 2 menit_

- **TUJUAN:** Peserta bisa membuktikan kontrol, bukan hanya mengklaim.
- **KONSEP UTAMA & YANG DIJELASKAN:** Setiap kontrol harus punya rantai: risiko yang ditangani, kontrol, cara uji, dan bukti. Tangga status: kebijakan tertulis, diimplementasikan, dijalankan, diuji, bukti disimpan, dinilai independen. File YAML proyek memakai lima status. Contoh: klasifikasi, proteksi, akses AI, least privilege, rahasia, versi model = IMPLEMENTED_AND_TESTED; human oversight, audit, insiden, retensi = IMPLEMENTED_AND_EXECUTED; backend rahasia enterprise = ILLUSTRATIVE_ONLY.
- **KATA KUNCI YANG DITEKANKAN:** Do not mark a control effective because a configuration file exists. Do not claim that completing the checklist proves regulatory compliance.
- **PERTANYAAN PESERTA & JAWABAN:** T: Bukti apa yang menunjukkan kontrol bekerja? J: Hasil uji yang dapat diulang, dengan input, hasil yang diharapkan, hasil aktual, waktu, dan pelaku — misalnya laporan step19 dan audit_log.
- **TRANSISI:** Di mana posisi regulasi dan standar?
- **DURASI:** 2 menit

### Slide 27 — Regulations and frameworks map onto controls you already know
_J. Auditability & Frameworks · CORE · 2,5 menit_

- **TUJUAN:** Peserta mengenal rujukan utama tanpa ceramah hukum.
- **KONSEP UTAMA & YANG DIJELASKAN:** UU 27/2022 tentang Pelindungan Data Pribadi membedakan data pribadi umum dan spesifik; data kesehatan termasuk spesifik — relevan untuk diagnosis klaim. UU ini mewajibkan pemberitahuan tertulis kepada subjek data dan lembaga paling lambat 3×24 jam bila terjadi kegagalan pelindungan data pribadi. Untuk perusahaan asuransi, POJK 4/POJK.05/2021 mengatur manajemen risiko teknologi informasi bagi lembaga jasa keuangan nonbank, dirinci SEOJK 22/SEOJK.05/2021. POJK 22 Tahun 2023 mengatur pelindungan konsumen, termasuk pelindungan aset, privasi, dan data konsumen. Panduan Tata Kelola Kecerdasan Artifisial dari OJK (April 2025) ditujukan untuk perbankan; bisa menjadi referensi praktik, bukan kewajiban bagi asuransi. NIST AI RMF dan profil GenAI bersifat sukarela. ISO/IEC 27001 untuk sistem manajemen keamanan informasi, 42001 untuk sistem manajemen AI, 23894 untuk panduan manajemen risiko AI.
- **KATA KUNCI YANG DITEKANKAN:** Ini orientasi, bukan nasihat hukum. Nomor pasal dan status berlaku harus diverifikasi tim legal/compliance. Pemenuhan checklist ini tidak membuktikan kepatuhan regulasi. Jangan menerapkan aturan perbankan ke asuransi.
- **MISKONSEPSI UMUM:** 'Sertifikasi ISO berarti AI kita aman.' Sertifikasi menilai sistem manajemen, bukan menjamin setiap model aman.
- **TRANSISI:** Sekarang semua kontrol kita satukan dalam satu arsitektur.
- **DURASI:** 2,5 menit

### Slide 28 — One pipeline, controls at every boundary
_L. Integrated Secure Architecture · CORE · 3 menit_

- **TUJUAN:** Peserta melihat kontrol sebagai satu sistem berlapis.
- **KONSEP UTAMA & YANG DIJELASKAN:** Jalur utama data dan jalur diagnosis digambar terpisah. Setiap batas kepercayaan (database, layanan eksternal LLM, manusia) punya kontrol. Warna status: hijau = diuji, biru = dijalankan, ungu = ilustratif, abu = belum diimplementasikan atau bukti tidak tersedia.
- **KATA KUNCI YANG DITEKANKAN:** Do not read conceptual controls (vault, encryption, RLS) as implemented. Their status is shown on the slide.
- **TRANSISI:** Uji arsitektur ini dengan skenario.
- **DURASI:** 3 menit

### Slide 29 — Seven scenarios: trigger, control, evidence
_M. Scenarios · CORE · 3 menit_

- **TUJUAN:** Peserta menerapkan kontrol pada situasi nyata.
- **KONSEP UTAMA & YANG DIJELASKAN:** Tiap kartu: pemicu, kontrol yang bekerja, hasil, bukti, dan risiko residual. A: asisten AI meminta contoh data — ditolak oleh desain, hanya metadata. B: analyst mencoba membaca email — permission denied. C: log berisi email dan password — disanitasi sebelum ke LLM. D: LLM mengembalikan JSON rusak — ditolak dan di-retry. E: LLM memberi akar masalah yang meyakinkan tetapi salah — manusia memverifikasi. F: artefak model berubah — hash tidak cocok, pipeline berhenti. G: API LLM tidak tersedia — fallback berlabel, insiden tetap ada.
- **KATA KUNCI YANG DITEKANKAN:** Every scenario must end with evidence, not with 'we trust the system'.
- **MISKONSEPSI UMUM:** 'Fallback mock berarti diagnosis tetap ada.' Mock berbasis aturan sederhana dan selalu diberi label; itu bukan penalaran LLM.
- **TRANSISI:** Sekarang verifikasi sendiri di lab.
- **DURASI:** 3 menit

### Slide 30 — The lab runs real checks on the local training database
_N. Practical Bridge · CORE · 4 menit_

- **TUJUAN:** Peserta tahu file dan perintah yang benar untuk praktik.
- **KONSEP UTAMA & YANG DIJELASKAN:** Tujuh demo memetakan konsep ke file nyata. Jalankan step19 untuk menjalankan 36 pemeriksaan tata kelola terhadap database latihan lokal; hasilnya laporan JSON dan ringkasan markdown, serta baris audit di governance.audit_log. step19b menjalankan retensi mode DRY_RUN dan membuat backup bila pg_dump tersedia.
- **CONTOH ASURANSI / PROYEK:** Bila pg_dump tidak tersedia di laptop peserta, step19b tetap menunjukkan retensi DRY_RUN; backup bisa didemokan trainer.
- **KATA KUNCI YANG DITEKANKAN:** Jalankan hanya di database latihan lokal. Jangan membuka atau menampilkan isi .env. Jangan menjalankan uji keamanan terhadap sistem produksi. Folder kunci jawaban tidak ditampilkan ke peserta.
- **TRANSISI:** Giliran Anda: tugas terbimbing 15 menit.
- **DURASI:** 4 menit

### Slide 31 — Guided practice: design a least-privilege auditor role and prove it
_N. Practical Bridge · CORE · 5 menit_

- **TUJUAN:** Peserta mempraktikkan least privilege dan pembuktian.
- **KONSEP UTAMA & YANG DIJELASKAN:** 0–2 menit: baca tugas. 2–9 menit: lengkapi m6_role_auditor.sql — role baru, tanpa hak default, beri USAGE dan SELECT hanya pada objek yang dibutuhkan auditor. 9–12 menit: jalankan jalankan_sql.py lalu cek.py M6. 12–15 menit: isi tiga baris checklist (kontrol, uji, bukti, status, residual).
- **KATA KUNCI YANG DITEKANKAN:** LAB lengkap ±60 menit; di slot 15 menit hanya Latihan M6.3 + pengisian checklist. M6.4 dan M6.5 menjadi pekerjaan rumah. Jangan tampilkan folder kunci.
- **MISKONSEPSI UMUM:** 'GRANT SELECT ON ALL TABLES lebih praktis.' Checker akan menandainya sebagai terlalu luas; auditor tidak perlu membaca PII.
- **PERTANYAAN PESERTA & JAWABAN:** T: Bagaimana membuktikan role sudah benar? J: Uji positif (yang dibutuhkan ALLOWED) dan uji negatif (email, source, prompt LLM DENIED).
- **TRANSISI:** Satukan semuanya dalam Governance Checklist.
- **DURASI:** 5 menit

### Slide 32 — Governance Checklist: test, evidence, owner, status, residual
_O. Governance Checklist · CORE · 3 menit_

- **TUJUAN:** Peserta memahami dan dapat memakai output resmi M6.
- **KONSEP UTAMA & YANG DIJELASKAN:** Checklist dibagi sembilan area dari identifikasi use case AI sampai monitoring dan insiden. Setiap baris wajib punya risiko, kontrol, implementasi, metode uji, bukti, pemilik, status, dan risiko residual. Contoh terisi menunjukkan bahwa sebagian kontrol sudah diuji, dan sebagian lain jujur ditandai belum diimplementasikan.
- **KATA KUNCI YANG DITEKANKAN:** A completed checklist is a management tool, not a compliance certificate. Status 'implemented and tested' requires reproducible evidence.
- **TRANSISI:** Ringkasan dan jembatan ke M7.
- **DURASI:** 3 menit

### Slide 33 — Secure AI controls authorized access, AI behaviour and actions
_P. Summary · CORE · 2 menit_

- **TUJUAN:** Menutup modul, mengecek pemahaman, dan masuk ke M7.
- **KONSEP UTAMA & YANG DIJELASKAN:** Tiga pilar: privasi data, kontrol akses, mitigasi risiko AI, dihubungkan oleh tata kelola, pengawasan manusia, auditabilitas, monitoring, dan perbaikan berkelanjutan. Keamanan bukan hanya mencegah akses tidak sah, tetapi juga mengendalikan akses yang sah, perilaku AI, penggunaan data, dan aksi hilir.
- **PERTANYAAN PESERTA & JAWABAN:** JAWABAN KNOWLEDGE CHECK. (1) Autentikasi vs otorisasi: autentikasi membuktikan identitas; otorisasi menentukan izin atas objek setelah identitas terbukti. (2) Mengapa read-only tidak menghilangkan risiko privasi: pembaca read-only tetap bisa melihat dan menyalin data pribadi; kerahasiaan butuh pembatasan kolom/baris, masking, dan minimasi. (3) Apakah data pseudonim anonim: tidak; pemegang kunci/salt dapat menghubungkan kembali, jadi tetap data pribadi. (4) Mengapa JSON valid bukan bukti kebenaran: schema hanya memeriksa struktur; isi harus diverifikasi terhadap bukti oleh manusia. (5) Bolehkah skor risiko tinggi otomatis menolak klaim: tidak; skor advisory, keputusan mengikuti kebijakan, bukti, dan wewenang manusia, serta harus mempertimbangkan risiko fairness. Cadangan: inherent vs residual = sebelum vs sesudah kontrol; bukti kontrol = hasil uji yang dapat diulang dan tercatat.
- **TRANSISI:** Kita sudah bisa membangun, memvalidasi, memonitor, mengintegrasikan, dan mengatur pipeline yang memakai AI. Tantangan berikutnya adalah menyatukan semuanya dalam satu solusi yang berjalan: M7 — End-to-End Project (Workshop).
- **DURASI:** 2 menit

### Slide 34 — References
_References · CORE · 0 menit_

- **TUJUAN:** Daftar rujukan.
- **KONSEP UTAMA & YANG DIJELASKAN:** Rujukan diverifikasi dari sumber resmi (JDIH, ojk.go.id, peraturan.go.id, nist.gov, iso.org, owasp, dokumentasi resmi vendor). Detail di M6_Reference_Register.md.
- **KATA KUNCI YANG DITEKANKAN:** Status regulasi dapat berubah; verifikasi ulang sebelum dipakai untuk keputusan.
- **TRANSISI:** Slide opsional berikut berisi pemetaan framework ke kontrol.
- **DURASI:** 0 menit

### Slide 35 — Optional: framework-to-control mapping
_Appendix · OPTIONAL_REFERENCE · 0 menit_

- **TUJUAN:** Referensi opsional untuk peserta yang bertanya hubungan kontrol dan framework.
- **KONSEP UTAMA & YANG DIJELASKAN:** Tabel ini menghubungkan kontrol teknis M6 ke rujukan. Ini orientasi untuk diskusi, bukan pemetaan kepatuhan yang sudah diasesmen.
- **KATA KUNCI YANG DITEKANKAN:** Not a compliance mapping. Legal and compliance teams own the interpretation.
- **TRANSISI:** Akhir deck.
- **DURASI:** 0 menit (opsional)
