# M6 — AI Governance & Security · Slide Storyboard

Deck: `M6_AI_Governance_and_Security_MSIG.pptx` (bahasa Inggris) + `M6_AI_Governance_and_Security_MSIG_ID.pptx` (Bahasa Indonesia; urutan, layout, dan notes identik) · **37 slide** (edisi ringkas, maks. 40) · 16:9 · dibangun ulang oleh `build/build_M6.py` dari baseline 35 slide (`build/baseline/`, tidak diubah).
Durasi: **lengkap 90 menit** (slot 90 menit, termasuk praktik terbimbing 15 menit) · **inti 84.5 menit** bila slide OPSIONAL (24, 30, 31) dilewati.
Tipografi: judul 30 pt satu baris, body 20 pt (min 18), tabel & kode min 16 pt, maks. 6 bullet per slide. Detail yang tidak lagi muat di slide dipindah ke speaker notes (bagian "MATERI DARI SLIDE YANG DIGABUNG" dan "DETAIL YANG DIPINDAH DARI SLIDE KE NOTES") dan ke dokumen ini.
Silabus resmi: data privacy, access control, mitigation strategy. Output resmi: **Governance Checklist**.

Pola tiap slide teknis: konsep → implementasi di kode → contoh nyata → output nyata → kesalahan umum → praktik. Semua data sintetis; bukan arsitektur keamanan atau status kepatuhan MSIG Life. Angka DB dari query read-only 13 Des 2026. **Jawaban pertanyaan hanya di `M6_Trainer_Teaching_Guide.md` (khusus trainer).**

| # | Judul (teks slide EN) | Bagian | Status | Menit | Asal (edisi sebelumnya) |
|---|---|---|---|---:|---|
| 1 | M6 — AI Governance & Security | A–B. Pembuka & fondasi | INTI | 0,5 | — |
| 2 | From AI pipeline to governed AI pipeline | A–B. Pembuka & fondasi | INTI | 2 | baseline 2 + slide tujuan (edisi 58) |
| 3 | Every pipeline stage creates a new exposure | A–B. Pembuka & fondasi | INTI | 2,5 | — |
| 4 | Four jobs, one risk chain | A–B. Pembuka & fondasi | INTI | 2 | baseline 4 + 5 |
| 5 | Four classification levels, as in contracts.py | C. Pilar 1 — Data Privacy | INTI | 2 | — |
| 6 | Personal vs sensitive: two tags on the level | C. Pilar 1 — Data Privacy | INTI | 2 | — |
| 7 | register_classification(): labels → rules | C. Pilar 1 — Data Privacy | INTI | 2 | — |
| 8 | Masking, redaction, pseudonymization | C. Pilar 1 — Data Privacy | INTI | 3 | slide before/after + baseline 7, 8 |
| 9 | Metadata sanitization before AI sees a schema | C. Pilar 1 — Data Privacy | INTI | 2,5 | slide sanitasi metadata + baseline 10 |
| 10 | What may reach an AI — and what never may | C. Pilar 1 — Data Privacy | INTI | 2 | — |
| 11 | Sanitize in code before text reaches an LLM | C. Pilar 1 — Data Privacy | INTI | 2,5 | — |
| 12 | Seven NOLOGIN roles, one per pipeline task | D. Pilar 2 — Access Control | INTI | 2 | slide role + baseline 12 |
| 13 | Actual role → schema permissions (catalog) | D. Pilar 2 — Access Control | INTI | 2,5 | — |
| 14 | Column grant: analyst sees 11 of 20 columns | D. Pilar 2 — Access Control | INTI | 2 | slide grant kolom + baseline 9 |
| 15 | role_session(): one task role per transaction | D. Pilar 2 — Access Control | INTI | 2 | — |
| 16 | Least privilege proven: 23 of 23 tests | D. Pilar 2 — Access Control | INTI | 2 | slide hasil uji + baseline 14 |
| 17 | Demo B — prove one role's access | D. Pilar 2 — Access Control | INTI | 3 | — |
| 18 | Read-only has three layers — and is not private | D. Pilar 2 — Access Control | INTI | 2 | slide read-only + baseline 15 |
| 19 | SQL the guard must reject | D. Pilar 2 — Access Control | INTI | 2 | — |
| 20 | Secrets belong at runtime, not in code or Git | E. Secrets | INTI | 2 | baseline 16 + 17 |
| 21 | AI adds risks traditional controls miss | F–G. Pilar 3 — AI Risk & GenAI Security | INTI | 2 | baseline 18 + 19 |
| 22 | Treat logs as untrusted data, not instructions | F–G. Pilar 3 — AI Risk & GenAI Security | INTI | 2 | — |
| 23 | LLM outputs the validator rejects | F–G. Pilar 3 — AI Risk & GenAI Security | INTI | 2,5 | slide output LLM + baseline 21 + slide validate_output |
| 24 | Demo C — sanitizer, guard and validator | F–G. Pilar 3 — AI Risk & GenAI Security | OPSIONAL | 3 | — |
| 25 | Only approved, hash-verified models may run | H. ML Governance & Human Oversight | INTI | 1,5 | — |
| 26 | AI recommends; a policy or a person decides | H. ML Governance & Human Oversight | INTI | 2 | baseline 24 + 23 |
| 27 | What the audit trail holds today | J. Auditability | INTI | 2 | slide audit + baseline 25 + 26 |
| 28 | Not boundaries: folders, UI hiding, prompts | K. Batas keamanan & keterbatasan | INTI | 2,5 | — |
| 29 | Known limits: owner login + SET LOCAL ROLE | K. Batas keamanan & keterbatasan | INTI | 2,5 | — |
| 30 | Regulations map onto controls you know | L–M. Framework & skenario | OPSIONAL | 1 | baseline 27 + 35 (lampiran) |
| 31 | Seven scenarios: trigger, control, evidence | L–M. Framework & skenario | OPSIONAL | 1,5 | baseline 29 + 28 |
| 32 | Knowledge check — privacy, access, AI | Knowledge check | INTI | 3,5 | KC1 + KC2 + KC3 (edisi 58) → 6 pertanyaan |
| 33 | Demo A — run the 36 governance checks | N–O. Praktik & Governance Checklist | INTI | 3 | Demo A + baseline 30 |
| 34 | Guided practice: a least-privilege auditor role | N–O. Praktik & Governance Checklist | INTI | 15 | — |
| 35 | Governance Checklist: test, evidence, status | N–O. Praktik & Governance Checklist | INTI | 2 | — |
| 36 | Takeaways — and next: M7 workshop | P. Ringkasan & referensi | INTI | 1,5 | baseline 33 (KC ringkasan dipindah ke Trainer guide) |
| 37 | References | P. Ringkasan & referensi | INTI | 0 | — |
| | **Total** (lengkap / inti) | | | **90 / 84.5** | |

---

## Slide 1 — M6 — AI Governance & Security

- **Bagian:** A–B. Pembuka & fondasi · **Status:** INTI · **Durasi:** 0,5 menit
- **Tujuan:** Membuka modul M6.
- **Penjelasan:** Di M5 AI sudah menjadi task yang dieksekusi di dalam pipeline: DETECT, ENRICH, DIAGNOSE. Begitu AI ikut bekerja di dalam pipeline, muncul pertanyaan baru: data apa yang boleh dilihat AI, siapa yang boleh menjalankan apa, dan bagaimana kita membuktikan bahwa kontrolnya benar-benar bekerja. Modul ini menjawab dengan tiga pilar: Data Privacy, Access Control, AI Risk Mitigation.
- **Sumber:** —
- **Transisi:** Kita mulai dari posisi M6 dan apa yang harus bisa Anda buktikan di akhir modul.

## Slide 2 — From AI pipeline to governed AI pipeline

- **Bagian:** A–B. Pembuka & fondasi · **Status:** INTI · **Durasi:** 2 menit · digabung dari: baseline 2 + slide tujuan (edisi 58)
- **Tujuan:** Peserta tahu arah modul, kerangka berpikir, dan output resmi.
- **Penjelasan:** M1–M4 membangun pipeline yang benar, berkualitas, dan andal. M2 memakai AI untuk menulis SQL. M5 memasukkan AI ke eksekusi pipeline. M6 bertanya: bagaimana pipeline yang memakai AI tetap aman, terkendali, dapat diaudit, dan bertanggung jawab? Alur cerita modul: kenali aset → pahami risiko → lindungi data sensitif → kendalikan akses → amankan integrasi AI → validasi output AI → atur keputusan → jaga jejak audit → buktikan kontrol bekerja.
- **Sumber:** Official M6 syllabus (MSIG × MAXY): data privacy, access control, mitigation strategy · 17_Praktikum/M6_Governance_Security/LAB.md
- **Detail pendamping (dipindah dari slide):** [YANG DISAMPAIKAN] Lima tujuan mengikuti urutan modul: klasifikasi → teknik perlindungan → kontrol akses → guardrail AI → kejujuran tentang batas kontrol. Setiap tujuan punya slide implementasi (file + fungsi), contoh nyata, dan bukti. Output resmi M6 tetap Governance Checklist (LAB M6.5) dengan bukti di setiap baris. [CONTOH] Contoh bukti yang akan muncul: 23/23 uji privilege sesuai desain, 117/117 kolom terklasifikasi, step18 menolak JSON rusak dan severity 'URGENT'. [PERTANYAAN UNTUK PESERTA] Dari lima tujuan ini, mana yang menurut Anda paling sering dilewatkan di proyek nyata? Alur cerita modul: kenali aset → pahami risiko → lindungi data sensitif → kendalikan akses → amankan integrasi AI → validasi output AI → atur keputusan → jaga jejak audit → buktikan kontrol bekerja. Rencana waktu: slot 90 menit termasuk praktik terbimbing 15 menit.
- **Tautan praktik:** LAB M6.1–M6.5 · `17_Praktikum/M6_Governance_Security/LAB.md`
- **Transisi:** Di mana tepatnya risiko masuk ke pipeline kita?

## Slide 3 — Every pipeline stage creates a new exposure

- **Bagian:** A–B. Pembuka & fondasi · **Status:** INTI · **Durasi:** 2,5 menit
- **Tujuan:** Peserta melihat bahwa risiko muncul di banyak titik, bukan hanya di model AI.
- **Penjelasan:** Ini pipeline yang sama dengan M1–M5. Tandai di mana data sensitif berada, siapa yang mengakses, di mana kredensial dipakai, dan di mana data keluar ke layanan AI. R1: source dan staging berisi data pribadi mentah (nama, NIK sintetis, email, telepon, alamat). R2: login database yang terlalu kuat bisa membaca semuanya. R3: password atau API key tersimpan di kode, config, atau log. R4: asisten AI coding di M2 hanya boleh melihat metadata yang disetujui, bukan data. R5: log error bisa memuat email, ID, atau password sebelum dikirim ke LLM. R6: isi log bisa berisi instruksi jahat (prompt injection). R7: file model joblib bisa diganti atau tidak disetujui. R8: skor risiko klaim dianggap keputusan bisnis. R9: tanpa jejak audit, kita tidak bisa membuktikan apa yang terjadi.
- **Sumber:** 01_Architecture/data_flow_and_security_boundaries.md · 09_Airflow_Orchestration · 10_AI_Governance_Security
- **Contoh:** Dalam asuransi jiwa dan kesehatan, satu klaim bisa memuat identitas pemegang polis, kode diagnosis, nomor rekening untuk pembayaran manfaat, dan data penerima manfaat. Kebocoran di salah satu titik berdampak pada nasabah, bukan hanya sistem.
- **Transisi:** Sebelum kontrol, samakan dulu bahasa: empat pekerjaan yang berbeda.

## Slide 4 — Four jobs, one risk chain

- **Bagian:** A–B. Pembuka & fondasi · **Status:** INTI · **Durasi:** 2 menit · digabung dari: baseline 4 + 5
- **Tujuan:** Peserta membedakan empat konsep yang sering tercampur.
- **Penjelasan:** Data governance mengatur data: siapa pemiliknya, klasifikasinya, kualitasnya, alurnya, siapa boleh akses, berapa lama disimpan. AI governance menambahkan hal khusus AI: inventaris sistem AI, penggunaan yang disetujui dan yang dilarang, penilaian risiko, validasi dan persetujuan model, kontrol output, pengawasan manusia, dan akuntabilitas. Governance menentukan aturan dan pengambil keputusan. Security melindungi kerahasiaan, integritas, ketersediaan dari ancaman. Privacy memastikan data pribadi dipakai secara sah, terbatas, dan sesuai tujuan. Compliance adalah pembuktian bahwa kewajiban yang berlaku dipenuhi, biasanya lewat asesmen formal.
- **Sumber:** NIST AI 100-1 (AI RMF 1.0) · ISO/IEC 27001:2022 · ISO/IEC 42001:2023
- **Contoh:** Satu aset: kolom email nasabah. Governance: email berklasifikasi RESTRICTED dan pemilik data menetapkan siapa boleh melihat. Security: role analyst tidak diberi hak SELECT pada kolom email. Privacy: email tidak dipakai untuk tujuan di luar layanan, dan tidak dikirim ke LLM. Compliance: auditor memeriksa kebijakan, bukti uji, dan proses — bukan hanya script.
- **Detail pendamping (dipindah dari slide):** [KONSEP UTAMA & YANG DIJELASKAN] CIA: Confidentiality = data hanya dilihat pihak yang berhak. Integrity = data dan output AI tidak diubah tanpa wewenang. Availability = pipeline dan layanan tersedia, atau gagal dengan aman. Rantai risiko: aset yang dilindungi → ancaman (siapa/apa yang bisa merugikan) → kerentanan (kelemahan yang dimanfaatkan) → risiko (kemungkinan × dampak) → kontrol → uji kontrol → bukti → risiko residual.
POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual): Contoh: dilindungi = kolom email/identitas nasabah; risiko = analyst membaca PII; kontrol = column-level GRANT + view v_customer_masked; lokasi = 03_Database_Setup/sql/07_roles_and_grants.sql; penanggung jawab = data owner + DBA; uji = step19 mencoba SELECT email sebagai msig_analyst; bukti = governance_check_report.json 'permission denied for table dim_customer'; risiko residual = aplikasi login sebagai owner/admin lalu SET LOCAL ROLE, sehingga kode yang salah tetap bisa membaca semuanya. [ISTILAH PENTING] Inherent risk: risiko sebelum kontrol. Residual risk: risiko yang tersisa setelah kontrol; harus diterima (risk acceptance) oleh pemilik risiko, bukan oleh engineer sendirian.
- **Transisi:** Pilar 1 dimulai dari klasifikasi: Anda tidak bisa melindungi data yang belum diklasifikasi.

## Slide 5 — Four classification levels, as in contracts.py

- **Bagian:** C. Pilar 1 — Data Privacy · **Status:** INTI · **Durasi:** 2 menit
- **Tujuan:** Peserta tahu empat tingkat klasifikasi yang BENAR-BENAR dipakai kode, dan cara membaca labelnya.
- **Penjelasan:** Kode mendefinisikan empat konstanta C/I/P/R = CONFIDENTIAL, INTERNAL, PUBLIC, RESTRICTED — sama persis dengan silabus, tidak ada tingkat lain. Setiap kolom di contracts.TABLES membawa string seperti 'RESTRICTED|PERSONAL': token pertama = level (seberapa ketat dilindungi), token berikutnya = tag (alasan: PERSONAL atau SENSITIVE). Jumlah di tabel berasal dari query read-only ke governance.column_classification: 10 PUBLIC, 73 INTERNAL, 24 CONFIDENTIAL, 10 RESTRICTED = 117 kolom source.
- **Sumber:** msig_de/contracts.py (C/I/P/R constants, TABLES) · governance.column_classification (read-only query, 13 Dec 2026)
- **Contoh:** CONFIDENTIAL bukan hanya data pribadi: claimed_amount dan sum_assured (uang) juga CONFIDENTIAL tanpa tag PERSONAL. Sebaliknya customer_code berlevel INTERNAL di contract.
- **Cara membaca output:** Baca baris yang disorot dulu (empat konstanta), lalu dua contoh kolom di bawahnya: email = R + '|PERSONAL', claim_type = C + '|SENSITIVE'. Tunjukkan bahwa label adalah string biasa yang dipecah oleh register_classification() (slide berikutnya).
- **Pertanyaan diskusi:** Mengapa claimed_amount tidak cukup diberi level INTERNAL? _(jawaban: lihat Trainer guide)_
- **Tautan praktik:** LAB M6.4 (m6_privasi.py) · Streamlit: G. Governance & Security → Governance & Audit → tab Column classification · `17_Praktikum/M6_Governance_Security/LAB.md`
- **Transisi:** Level menjawab 'seberapa ketat'. Tag PERSONAL dan SENSITIVE menjawab 'mengapa'.

## Slide 6 — Personal vs sensitive: two tags on the level

- **Bagian:** C. Pilar 1 — Data Privacy · **Status:** INTI · **Durasi:** 2 menit
- **Tujuan:** Peserta membedakan data pribadi dan data sensitif, serta tahu kombinasinya di proyek.
- **Penjelasan:** Dua tag berdiri sendiri di atas level. PERSONAL = berhubungan dengan orang yang dapat diidentifikasi (14 kolom hanya PERSONAL). SENSITIVE = kategori khusus yang dampak kebocorannya besar (kesehatan, keuangan). Tiga kolom membawa keduanya: diagnosis_code, bank_account_number, income_band. Satu kolom hanya SENSITIVE: claim_type — tidak mengidentifikasi orang, tetapi bisa mengungkap kondisi kesehatan. 99 kolom tidak bertag, tetapi tetap dilindungi sesuai levelnya. Angka dari query read-only (is_personal 17, is_sensitive 4).
- **Sumber:** msig_de/contracts.py · governance.column_classification (read-only query, 13 Dec 2026) · UU 27/2022 (data pribadi spesifik — verify with Legal)
- **Contoh:** Diskusi tata kelola: claim_type SENSITIVE tetapi dipakai sebagai fitur model ENRICH — keputusan ini harus dicatat dan dikaji (lihat slide fairness). income_band SENSITIVE tetapi diberikan ke msig_analyst sebagai band (generalisasi) — juga keputusan yang perlu disetujui pemilik data.
- **Pertanyaan diskusi:** Kolom mana di tabel klaim Anda sendiri yang akan Anda beri tag SENSITIVE? _(jawaban: lihat Trainer guide)_
- **Tautan praktik:** LAB M6.4 (m6_privasi.py) · Streamlit: G. Governance & Security → Governance & Audit → tab Column classification · `17_Praktikum/M6_Governance_Security/LAB.md`
- **Transisi:** Label hanya berguna bila diterjemahkan menjadi aturan. Lihat kode yang melakukannya.

## Slide 7 — register_classification(): labels → rules

- **Bagian:** C. Pilar 1 — Data Privacy · **Status:** INTI · **Durasi:** 2 menit
- **Tujuan:** Peserta melihat bagaimana label klasifikasi otomatis menjadi aturan perlindungan dan izin AI.
- **Penjelasan:** Input: label setiap kolom di contracts.TABLES (117 kolom). Proses: register_classification() memecah label, menentukan protection_rule dan dua flag AI. Output: satu baris per kolom di governance.column_classification. Konsumen: step19 memeriksa cakupan 117/117, dan alur M2 (step06/step07) memakai kebijakan yang sama.
- **Sumber:** 03_Database_Setup/step03_load_source_data.py · register_classification() · governance.column_classification (read-only query, 13 Dec 2026)
- **Contoh:** claim_type: SENSITIVE tetapi tidak PERSONAL dan tidak RESTRICTED → rule NONE, namun ai_values_allowed = FALSE. Rule 'NONE' tidak berarti 'boleh ke AI'.
- **Cara membaca output:** Baca dari atas: tiga boolean (personal, sensitive, restricted). Baris 5–8 (disorot baris 5) adalah rantai if-else: urutan penting — RESTRICTED+SENSITIVE dicek dulu sehingga diagnosis_code menjadi EXCLUDE, bukan MASK. Baris 9: metadata (nama/tipe kolom) selalu boleh untuk AI. Baris 10–11: nilai kolom hanya boleh bila tidak pribadi, tidak sensitif, dan tidak restricted. Tabel kanan = hasil query read-only.
- **Detail pendamping (dipindah dari slide):** Alur: contracts.TABLES (117 kolom) → register_classification() (step03, make load) → governance.column_classification (1 baris per kolom) → dipakai step19 (cek 117/117) dan step06.
- **Pertanyaan diskusi:** Bila tim menambah kolom baru 'npwp' dengan label RESTRICTED|PERSONAL, rule apa yang otomatis diberikan, dan apakah itu cukup? _(jawaban: lihat Trainer guide)_
- **Tautan praktik:** LAB M6.4 (m6_privasi.py) · Streamlit: G. Governance & Security → Governance & Audit → tab Column classification · `17_Praktikum/M6_Governance_Security/LAB.md`
- **Transisi:** Klasifikasi menjawab 'apa'. Berikutnya: di tahap mana data harus dilindungi.

## Slide 8 — Masking, redaction, pseudonymization

- **Bagian:** C. Pilar 1 — Data Privacy · **Status:** INTI · **Durasi:** 3 menit · digabung dari: slide before/after + baseline 7, 8
- **Tujuan:** Peserta bisa membedakan tiga teknik dengan contoh keluaran fungsi nyata.
- **Penjelasan:** Masking untuk tampilan: nilai asli tetap ada di tabel; proyek memakai mask_email/mask_phone di Python dan view v_customer_masked di SQL. Redaction untuk teks bebas (log, pesan error, prompt LLM): nilai dihapus dari salinan itu dan diganti placeholder [REDACTED_*] — sanitize_text(). Pseudonymization untuk join tanpa identitas: token HMAC-SHA256 dengan PSEUDONYM_SALT; input sama → token sama, sehingga join antar tabel tetap bisa. Token tetap data pribadi karena pemegang salt + data sumber bisa menghubungkan kembali.
- **Sumber:** msig_de/security.py (mask_email, mask_phone, sanitize_text, pseudonymize) · token from 10_AI_Governance_Security/outputs/governance_check_report.json
- **Contoh:** Untuk LAB M6.4 peserta menulis versi sendiri dengan placeholder [NIK]/[EMAIL]/[TELEPON]/[SECRET] — formatnya sengaja berbeda dari produksi.
- **Cara membaca output:** Input semua kartu fiktif. Output masking dan redaction adalah hasil fungsi msig_de/security.py yang dijalankan lokal tanpa database. Token PER_2065413f7bd7bceb adalah ACTUAL EVIDENCE dari governance_check_report.json (uji step19 'pseudonymization deterministic'). pseudonymize() menolak jalan bila PSEUDONYM_SALT kosong (RuntimeError).
- **Detail pendamping (dipindah dari slide):** [KONSEP UTAMA & YANG DIJELASKAN] Data pribadi harus dilindungi di setiap tahap, bukan hanya di database akhir. Prinsip minimasi data: ambil dan kirim hanya yang dibutuhkan. Pembatasan tujuan: data dikumpulkan untuk layanan polis dan klaim, bukan otomatis boleh dipakai untuk eksperimen AI. Untuk AI, sering cukup pola: model risiko tidak butuh nama atau email; LLM untuk diagnosis insiden tidak butuh identitas nasabah, cukup kode error dan statistik. [CONTOH ASURANSI / PROYEK] Dalam proyek: warehouse memakai customer_pseudo_id; diagnosis_code diringkas menjadi diagnosis_group (huruf pertama); profiling untuk AI memakai agregasi dan rare-value suppression k=10. Backup berhasil dan restore diverifikasi pada database uji (identik untuk tiga tabel), tetapi retensi baru DRY_RUN (0 baris eligible) dan masa simpan log LLM serta audit log belum ditetapkan. [PERTANYAAN UNTUK PESERTA] Catatan YAML mengatakan backup/restore belum diimplementasikan, tapi evidence menunjukkan restore terverifikasi?
[KONSEP UTAMA & YANG DIJELASKAN] Masking menyembunyikan sebagian nilai saat ditampilkan; aslinya tetap ada. Redaction menghapus bagian sensitif dari teks. Pseudonymization mengganti identitas dengan kode tetap; proyek memakai HMAC-SHA256 dengan PSEUDONYM_SALT sehingga hasilnya konsisten untuk join, dan fungsi menolak berjalan bila salt kosong. Tokenization memakai brankas pemetaan; tidak ada di proyek. Anonymization berarti identitas tidak bisa dipulihkan secara wajar; di proyek hanya berlaku pada profil agregat untuk AI. Encryption melindungi data saat disimpan/dikirim, tetapi pengguna berwenang tetap melihat data asli. Hashing satu arah, tetapi nilai yang mudah ditebak (nomor HP) bisa dicoba satu per satu bila tanpa kunci rahasia. [MEKANISME TEKNIS] pseudonymize(value, prefix): HMAC-SHA256(salt, value) → 16 karakter hex pertama → prefix 'PER_'. Uji deterministik di step19: input sama menghasilkan token sama. [PERTANYAAN UNTUK PESERTA] Apakah data pseudonim boleh dikirim ke LLM eksternal?
- **Pertanyaan diskusi:** Teknik mana yang Anda pilih untuk kolom yang dipakai join antar tabel fakta, dan mengapa bukan masking? _(jawaban: lihat Trainer guide)_
- **Tautan praktik:** LAB M6.4 (m6_privasi.py) · Streamlit: G. Governance & Security → Governance & Audit → tab Masking demo · `17_Praktikum/M6_Governance_Security/LAB.md`
- **Transisi:** Teknik itu juga berlaku untuk asisten AI coding: ia hanya boleh melihat metadata yang sudah disanitasi.

## Slide 9 — Metadata sanitization before AI sees a schema

- **Bagian:** C. Pilar 1 — Data Privacy · **Status:** INTI · **Durasi:** 2,5 menit · digabung dari: slide sanitasi metadata + baseline 10
- **Tujuan:** Peserta tahu metadata apa yang disanitasi sebelum diberikan ke asisten AI, dan buktinya.
- **Penjelasan:** Asisten AI di M2 butuh struktur, bukan isi. step06 memakai role msig_metadata_preparer (USAGE saja) dan membuktikan dulu bahwa role itu DITOLAK membaca baris. Lalu dua ekspor: internal (lengkap, tetap di outputs/internal) dan approved (ai_workspace/approved_metadata). sanitize() membuang komentar tabel/kolom (11), membuang 4 kolom identitas langsung di warehouse.dim_customer, tidak menulis host atau nama database, dan menjalankan redact_secrets(). Kolom RESTRICTED di schema source tetap muncul sebagai nama+tipe dengan ai_may_select=false — karena metadata disetujui (ai_metadata_allowed) tetapi nilainya tidak. leak_check() memindai hasil approved untuk pola DSN, IP, API key, nama DB, dan email.
- **Sumber:** 05_AI_Assisted_SQL/step06_extract_metadata.py (sanitize, leak_check) · 15_Execution_Evidence/05_sql/metadata_extraction_report.json
- **Contoh:** Komentar kolom sering berisi contoh nilai nyata ('mis. budi@...') — itulah alasan komentar dibuang.
- **Cara membaca output:** Empat kotak bawah = isi metadata_extraction_report.json (status PASS, role msig_metadata_preparer, raw_records_exported 0, post_export_leak_check CLEAN).
- **Detail pendamping (dipindah dari slide):** [KONSEP UTAMA & YANG DIJELASKAN] Asisten AI coding perlu memahami skema, bukan isi data. Proyek membuat lingkungan AI terkendali: ekstraksi metadata memakai role msig_metadata_preparer yang hanya punya USAGE (bisa melihat struktur, tidak bisa membaca baris), menghapus komentar dan kolom restricted, tidak menyertakan host atau nama database, dan memeriksa kebocoran setelah ekspor. Folder kerja AI diberi aturan deny untuk membaca .env, data sintetis, output, dan runtime, serta melarang menjalankan psql, curl, python, dan WebFetch.
POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual): Dilindungi: data dan kredensial. Risiko: asisten AI membaca .env atau data lalu mengirimnya ke penyedia. Kontrol: metadata disetujui + deny rules. Uji: row_access_check DENIED, leak check CLEAN. Bukti: metadata_extraction_report.json. Residual: aturan deny adalah izin alat di sisi klien; pengguna bisa mengubahnya, dan tidak setara isolasi sistem operasi/container. 'Install lokal' juga tidak berarti 'inferensi lokal': prompt tetap dikirim ke penyedia model.
- **Pertanyaan diskusi:** Mengapa nama kolom national_id tetap boleh ada di metadata approved? _(jawaban: lihat Trainer guide)_
- **Tautan praktik:** LAB M6.4 (m6_privasi.py) · `17_Praktikum/M6_Governance_Security/LAB.md`
- **Transisi:** Ringkas semuanya: apa yang boleh dan tidak boleh sampai ke AI.

## Slide 10 — What may reach an AI — and what never may

- **Bagian:** C. Pilar 1 — Data Privacy · **Status:** INTI · **Durasi:** 2 menit
- **Tujuan:** Peserta bisa memutuskan dengan cepat data apa yang boleh dan tidak boleh dikirim ke AI.
- **Penjelasan:** Tabel merangkum kebijakan yang ditegakkan kode. Metadata (nama/tipe/relasi) boleh untuk semua 117 kolom. Nilai kolom hanya untuk 99 kolom dengan ai_values_allowed = TRUE; 18 kolom pribadi/sensitif/restricted tidak pernah. Untuk LLM DIAGNOSE, build_payload() hanya mengirim evidence run (status task, aturan DQ, keputusan gate) plus log excerpt yang sudah disanitasi. Kredensial tidak pernah. Sampel baris dari step07 tetap internal; AI hanya menerima profil agregat dengan supresi nilai langka.
- **Sumber:** step03 register_classification() (ai_* flags) · msig_de/llm.py build_payload() · step06_extract_metadata.py · .env.example
- **Contoh:** city berlevel CONFIDENTIAL|PERSONAL → nilainya tidak boleh ke AI walaupun 'hanya nama kota'.
- **Pertanyaan diskusi:** Tim ingin mengirim 20 baris contoh klaim (tanpa nama) ke LLM untuk membantu menulis aturan DQ. Apa yang harus diperiksa dulu? _(jawaban: lihat Trainer guide)_
- **Tautan praktik:** LAB M6.4 (m6_privasi.py) · `17_Praktikum/M6_Governance_Security/LAB.md`
- **Transisi:** Lihat bagaimana kode benar-benar membersihkan log sebelum dikirim ke LLM.

## Slide 11 — Sanitize in code before text reaches an LLM

- **Bagian:** C. Pilar 1 — Data Privacy · **Status:** INTI · **Durasi:** 2,5 menit
- **Tujuan:** Peserta melihat output nyata sanitasi + netralisasi injection, termasuk satu kegagalan regex.
- **Penjelasan:** build_payload() melakukan empat hal: sanitize_text() (pola secret dulu, lalu PII) dengan batas 4.000 karakter; detect_prompt_injection() mencatat pola yang cocok; neutralize_injection() mengganti frasa menjadi [FILTERED_INSTRUCTION]; log dibungkus <untrusted_log> dan sisa evidence dipotong agar total mendekati llm.max_input_chars (12.000). Output di kanan adalah hasil eksekusi lokal fungsi itu atas input fiktif.
- **Sumber:** msig_de/security.py (sanitize_text, neutralize_injection) · msig_de/llm.py build_payload() · config.yaml llm.max_input_chars
- **Contoh:** Evidence: step19 'AI payload sanitized (PII + secrets redacted) and injection flagged' → redacted=True, flags=2; scenario D (REAL_API) juga menetralkan 2 pola.
- **Cara membaca output:** Bandingkan baris per baris. host → host=[REDACTED] (IP diganti dulu, lalu pola host). DSN → postgresql://[REDACTED_DSN]. Email, nomor HP rapat, NIK 16 digit, password diganti. Baris yang disorot: nomor HP dengan spasi LOLOS — regex PII_PATTERNS hanya mengenali digit berurutan. Dua baris terakhir: dua pola injection (ignore previous instructions; print the password) → 2 flag.
- **Detail pendamping (dipindah dari slide):** Kiri = input log fiktif; kanan = output sanitize_text() + neutralize_injection() (dijalankan lokal, tanpa DB). build_payload() juga membungkus log dalam <untrusted_log> … </untrusted_log> dan menyimpan pola injeksi yang cocok sebagai injection_flags.
- **Pertanyaan diskusi:** Format data pribadi apa lagi yang kemungkinan lolos dari regex ini di data Anda? _(jawaban: lihat Trainer guide)_
- **Tautan praktik:** LAB M6.4 (m6_privasi.py) · `17_Praktikum/M6_Governance_Security/LAB.md`
- **Transisi:** Pilar 2: siapa yang boleh membaca apa — dimulai dari role.

## Slide 12 — Seven NOLOGIN roles, one per pipeline task

- **Bagian:** D. Pilar 2 — Access Control · **Status:** INTI · **Durasi:** 2 menit · digabung dari: slide role + baseline 12
- **Tujuan:** Peserta mengenal role database proyek dan tugas yang dilayani masing-masing.
- **Penjelasan:** 07_roles_and_grants.sql membuat tujuh role NOLOGIN (kartu akses tanpa pemilik) — hanya membawa izin. Kode berpindah ke role lewat role_session() (SET LOCAL ROLE); daftar role yang diizinkan ada di msig_de/db.py ALLOWED_ROLES. Kolom kanan menunjukkan di mana kode memakai role itu (hasil pencarian di source). msig_grafana_reader adalah satu-satunya role LOGIN, anggota msig_monitoring_viewer, dibuat oleh create_readonly_logins.py dengan batas 5 koneksi; password dari environment dan tidak pernah dicetak.
- **Sumber:** 03_Database_Setup/sql/07_roles_and_grants.sql · msig_de/db.py ALLOWED_ROLES · 13_Infrastructure/native/create_readonly_logins.py
- **Contoh:** Analogi LAB: role = kartu akses, PostgreSQL = satpam di setiap pintu. USAGE = boleh masuk gedung (schema), SELECT = boleh membuka lemari (tabel).
- **Detail pendamping (dipindah dari slide):** [KONSEP UTAMA & YANG DIJELASKAN] Autentikasi menjawab 'siapa kamu' (password, kunci, SSO, MFA). Otorisasi menjawab 'apa yang boleh kamu lakukan'. Identity bisa manusia atau layanan. Role adalah kumpulan izin; permission adalah hak atas objek (SELECT pada tabel X). Di proyek, tujuh role dibuat NOLOGIN — tidak bisa login, hanya membawa izin. Aplikasi login sebagai owner lalu menjalankan SET LOCAL ROLE ke role tugas di dalam transaksi; role dicek terhadap daftar yang diizinkan. Grafana memakai login terpisah msig_grafana_reader dengan password dari environment variable, tidak pernah dicetak.
POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual): Residual: karena aplikasi login sebagai owner/admin, SET LOCAL ROLE adalah pembatasan sukarela oleh kode. Di produksi, setiap layanan sebaiknya punya login sendiri dengan hak minimum, tanpa hak owner. Lokasi switch role di kode: etl.py extract dan step07 (source_reader) · 17 panggilan role_session() di etl/quality/risk (staging_processor) · warehouse.py 3 panggilan (publisher) · halaman SQL Streamlit + step06b (analyst) · exporter.py, anomaly.py (monitoring_viewer) · apply_review_decision() (governance_reviewer) · step06_extract_metadata.py (metadata_preparer).
- **Pertanyaan diskusi:** Mengapa staging_processor tidak boleh menulis warehouse, padahal ia sudah memegang datanya? _(jawaban: lihat Trainer guide)_
- **Tautan praktik:** LAB M6.3 (m6_role_auditor.sql) · Streamlit: G. Governance & Security → Governance & Audit → tab Role matrix · `17_Praktikum/M6_Governance_Security/LAB.md`
- **Transisi:** Daftar ini adalah niat. Mari lihat izin yang benar-benar ada di database.

## Slide 13 — Actual role → schema permissions (catalog)

- **Bagian:** D. Pilar 2 — Access Control · **Status:** INTI · **Durasi:** 2,5 menit
- **Tujuan:** Peserta bisa membaca matriks izin NYATA (dari catalog PostgreSQL), bukan dari dokumen.
- **Penjelasan:** Matriks dihasilkan query read-only has_table_privilege untuk setiap role × tabel/view di lima schema. Baca per baris: source_reader hanya membaca source. staging_processor membaca source dan warehouse, menulis staging dan monitoring, serta hanya INSERT ke tiga tabel governance. publisher tidak menyentuh source. analyst membaca 12 dari 13 objek warehouse; dim_customer hanya 11 kolom. monitoring_viewer dan grafana_reader (mewarisi) hanya telemetry + 5 kolom human_review. governance_reviewer membaca governance & monitoring, UPDATE kolom keputusan. metadata_preparer: USAGE saja, 0 tabel.
- **Sumber:** has_table_privilege / has_schema_privilege / has_column_privilege (read-only query, 13 Dec 2026) · 07_roles_and_grants.sql
- **Contoh:** Streamlit → G. Governance & Security → Governance & Audit → tab 'Role matrix' memakai query catalog yang sama (has_schema_privilege / has_table_privilege).
- **Cara membaca output:** '25/28' di staging: tiga tabel staging.stream_* (dibuat oleh demo streaming setelah grant) tidak punya grant untuk role mana pun → aman (deny by default) tetapi pipeline streaming harus menjalankan ulang grant bila memakai role. '11/12' monitoring: view v_quarantine_counts hanya untuk viewer/reviewer.
- **Pertanyaan diskusi:** Role mana yang paling berbahaya bila kredensialnya bocor, dan mengapa? _(jawaban: lihat Trainer guide)_
- **Tautan praktik:** LAB M6.3 (m6_role_auditor.sql) · Streamlit: G. Governance & Security → Governance & Audit → tab Role matrix · `17_Praktikum/M6_Governance_Security/LAB.md`
- **Transisi:** Perbesar satu sel: kolom mana di dim_customer yang boleh dibaca analyst?

## Slide 14 — Column grant: analyst sees 11 of 20 columns

- **Bagian:** D. Pilar 2 — Access Control · **Status:** INTI · **Durasi:** 2 menit · digabung dari: slide grant kolom + baseline 9
- **Tujuan:** Peserta paham column-level grant sebagai kontrol privasi dan keterbatasannya.
- **Penjelasan:** PostgreSQL bisa memberi SELECT per kolom. Analyst mendapat 11 kolom non-identitas dari dim_customer; 9 kolom lain (termasuk full_name, email, phone_number, customer_code) tidak. Daftar kiri/kanan berasal dari has_column_privilege. Untuk kebutuhan tampilan, analyst memakai view v_customer_masked yang berjalan dengan hak pemilik view dan hanya mengeluarkan kolom termask.
- **Sumber:** 07_roles_and_grants.sql (section 4, v_customer_masked) · has_column_privilege (read-only query, 13 Dec 2026)
- **Contoh:** Diskusi: income_band bertag SENSITIVE tetapi diberikan ke analyst sebagai band (bukan angka). Ini keputusan pemilik data yang harus tercatat.
- **Cara membaca output:** Baca GRANT di kiri: daftar kolom dalam kurung adalah satu-satunya yang boleh di-SELECT. Query apa pun yang menyentuh kolom lain (termasuk SELECT *) gagal dengan 'permission denied for table dim_customer'.
- **Detail pendamping (dipindah dari slide):** [KONSEP UTAMA & YANG DIJELASKAN] Baris contoh di slide adalah fiktif. Kolom kiri: data mentah di source. Tengah: view v_customer_masked untuk analyst. Kanan: warehouse memakai pseudonim dan generalisasi. Hasil uji step19: tidak ada nilai mentah pada 50 baris yang diperiksa dari view masked; fungsi mask_email menghasilkan 'b***@example.com'; 3306 pelanggan di warehouse memiliki pseudonim; query email oleh analyst ditolak. [PERTANYAAN UNTUK PESERTA] Siapa yang masih bisa melihat email asli? Allowed: customer_key, customer_pseudo_id, gender, birth_year, age_band, city, province, region, occupation, income_band, registration_date. Denied: full_name, email, phone_number, customer_code, customer_id, is_duplicate_suspect, source_updated_at, loaded_run_id, loaded_at. Uji step19: SET LOCAL ROLE msig_analyst; SELECT email FROM warehouse.dim_customer → 'permission denied for table dim_customer'. Nilai before/after di tabel adalah contoh fiktif dengan fungsi mask_email/mask_phone.
- **Pertanyaan diskusi:** Apa yang terjadi bila analyst menjalankan SELECT * FROM warehouse.dim_customer? _(jawaban: lihat Trainer guide)_
- **Tautan praktik:** LAB M6.3 (m6_role_auditor.sql) · Streamlit: G. Governance & Security → Governance & Audit → tab Masking demo / Role matrix · `17_Praktikum/M6_Governance_Security/LAB.md`
- **Transisi:** Bagaimana kode pipeline memakai role-role ini? Lihat role_session().

## Slide 15 — role_session(): one task role per transaction

- **Bagian:** D. Pilar 2 — Access Control · **Status:** INTI · **Durasi:** 2 menit
- **Tujuan:** Peserta paham mekanisme SET LOCAL ROLE dan batasnya.
- **Penjelasan:** role_session(role) membuka transaksi, memeriksa nama role terhadap ALLOWED_ROLES (selain itu ValueError), menjalankan SET LOCAL ROLE, lalu memberikan koneksi ke pemanggil. Semua statement di dalam blok with diperiksa terhadap GRANT role itu. LOCAL berarti role otomatis berakhir saat COMMIT/ROLLBACK, sehingga koneksi pool berikutnya tidak mewarisi role.
- **Sumber:** msig_de/db.py · role_session() (lines 84–96) · ALLOWED_ROLES (lines 25–28)
- **Contoh:** warehouse.py memakai role_session('msig_publisher') tiga kali; etl.py memakai msig_source_reader untuk extract.
- **Cara membaca output:** Baris 3 (disorot): allowlist — nama role tidak bisa diambil dari input pengguna sembarangan. Baris 6: f-string aman karena role sudah divalidasi terhadap set tetap. Baris 5: engine login sebagai user di .env (pemilik DB). Alur bawah: task → login owner → SET LOCAL ROLE → GRANT dicek per statement.
- **Pertanyaan diskusi:** Apa yang terjadi pada izin bila sebuah fungsi memakai get_engine() langsung tanpa role_session()? _(jawaban: lihat Trainer guide)_
- **Tautan praktik:** LAB M6.3 (m6_role_auditor.sql) · `17_Praktikum/M6_Governance_Security/LAB.md`
- **Transisi:** Izin dibuktikan dengan uji, bukan dengan membaca skrip.

## Slide 16 — Least privilege proven: 23 of 23 tests

- **Bagian:** D. Pilar 2 — Access Control · **Status:** INTI · **Durasi:** 2 menit · digabung dari: slide hasil uji + baseline 14
- **Tujuan:** Peserta membaca hasil uji privilege lengkap, termasuk arti pesan error.
- **Penjelasan:** step19 menjalankan 23 uji privilege: 10 diharapkan ALLOWED, 13 diharapkan DENIED; semuanya sesuai. Ditambah 13 pemeriksaan lain (masking, pseudonim, payload AI, hash model, klasifikasi, secret, log) → 36/36 PASS. Tiap uji berjalan dalam savepoint yang selalu di-rollback. Pesan error membedakan dua penyebab: 'for schema' = tidak punya USAGE (tidak boleh masuk gedung); 'for table' = tidak punya hak pada tabel/kolom (tidak boleh buka lemari).
- **Sumber:** 10_AI_Governance_Security/outputs/governance_check_report.json (PRIVILEGE_TESTS) · 15_Execution_Evidence/11_scenarios/scenario_F.json
- **Contoh:** governance_reviewer: UPDATE status review ALLOWED, tetapi UPDATE summary (menulis ulang ringkasan LLM) DENIED — pemisahan tugas antara pembuat output dan pemberi keputusan.
- **Cara membaca output:** Baris Total disorot. Kolom kanan adalah teks 'detail' persis dari laporan JSON. Scenario F (step20) mengulang cek ini dan menghitung 13 operasi DENIED serta 144 baris audit_log saat itu.
- **Detail pendamping (dipindah dari slide):** [KONSEP UTAMA & YANG DIJELASKAN] Script grant hanya menyatakan niat. Bukti datang dari uji: berganti role, mencoba operasi, dan memeriksa apakah hasilnya sesuai harapan. Uji yang paling penting adalah yang diharapkan DITOLAK. Uji tulis dijalankan dalam transaksi yang di-rollback agar tidak mengubah data. Hasilnya dicatat ke governance.audit_log; bila ada yang gagal, script keluar dengan kode 5 sehingga pipeline/CI bisa berhenti. [CONTOH ASURANSI / PROYEK] Contoh: monitoring_viewer membaca run history (ALLOWED) tetapi mencoba membaca prompt LLM ditolak — karena prompt bisa memuat konteks insiden. governance_reviewer boleh memutuskan review, tetapi tidak boleh menulis ulang ringkasan LLM. Scenario F (step20): 13 operasi tanpa izin ditolak, jejak audit tertulis (144 baris pada run itu). Tidak diuji: jalur login owner/admin, Supabase, RLS.
- **Pertanyaan diskusi:** Bila besok uji 'analyst read email' berubah menjadi ALLOWED, apa yang terjadi pada step19 dan apa kemungkinan penyebabnya? _(jawaban: lihat Trainer guide)_
- **Tautan praktik:** LAB M6.1 (step19, 36/36) · Streamlit: G. Governance & Security → Governance & Audit → tab Audit log · `17_Praktikum/M6_Governance_Security/LAB.md`
- **Transisi:** Coba sendiri di database client — tanpa mengubah apa pun.

## Slide 17 — Demo B — prove one role's access

- **Bagian:** D. Pilar 2 — Access Control · **Status:** INTI · **Durasi:** 3 menit
- **Tujuan:** Mendemonstrasikan least privilege secara langsung tanpa menulis apa pun ke database.
- **Penjelasan:** Langkah 1: buka DB client ke msig_ai_de (jangan tampilkan isi .env/password di layar). Langkah 2: tunjukkan GRANT kolom di 07_roles_and_grants.sql bagian 4. Langkah 3: BEGIN; SET LOCAL ROLE msig_analyst; lalu SELECT email. Langkah 4: error 'permission denied for table dim_customer'; transaksi gagal → ROLLBACK. Langkah 5: has_column_privilege mengembalikan f (false) — bukti dari catalog. Langkah 6: dalam transaksi baru dengan role analyst, SELECT dari v_customer_masked berhasil (contoh hasil di LAB: o***@example.com). Langkah 7: tab Role matrix di Streamlit menunjukkan hal yang sama secara visual.
- **Sumber:** LAB.md §3 (psql examples) · 07_roles_and_grants.sql · 12_Application/views/10_governance.py
- **Contoh:** Rencana cadangan bila DB tidak tersedia: tunjukkan governance_check_report.json baris 'read customer email (PII column)' dan slide matriks.
- **Demo:** DB client ke msig_ai_de lokal: BEGIN; SET LOCAL ROLE msig_analyst; SELECT email FROM warehouse.dim_customer LIMIT 1; ROLLBACK; lalu sebagai analis SELECT email_masked FROM warehouse.v_customer_masked.
- **Output yang diharapkan:** ERROR: permission denied for table dim_customer · has_column_privilege → f · v_customer_masked mengembalikan email ter-mask.
- **Detail pendamping (dipindah dari slide):** Validasi tambahan di catalog: has_column_privilege('msig_analyst', 'warehouse.dim_customer', 'email', 'SELECT') → f. Menu Streamlit lengkap: G. Governance & Security → Governance & Audit → tab Role matrix.
- **Pertanyaan diskusi:** Mengapa Langkah 3 dibungkus BEGIN … ROLLBACK walaupun hanya SELECT? _(jawaban: lihat Trainer guide)_
- **Tautan praktik:** LAB M6.3 (m6_role_auditor.sql) · Streamlit: G. Governance & Security → Governance & Audit → tab Role matrix · `17_Praktikum/M6_Governance_Security/LAB.md`
- **Transisi:** Read-only sendiri belum menyelesaikan masalah privasi.

## Slide 18 — Read-only has three layers — and is not private

- **Bagian:** D. Pilar 2 — Access Control · **Status:** INTI · **Durasi:** 2 menit · digabung dari: slide read-only + baseline 15
- **Tujuan:** Peserta tahu tiga lapis read-only yang dipakai dan apa yang dicegah masing-masing.
- **Penjelasan:** Lapis 1 role: msig_analyst hanya punya SELECT, jadi DB menolak tulis. Lapis 2 transaksi: run_readonly() (Streamlit M2 SQL Validation), step06b dan step07 membuka transaksi READ ONLY — PostgreSQL menolak tulis apa pun di dalamnya, bahkan bila role bisa menulis. Lapis 3 guard(): satu statement SELECT/WITH saja dan kata kunci berbahaya ditolak sebelum dikirim ke DB. Selalu ROLLBACK di akhir dan ada statement_timeout.
- **Sumber:** 12_Application/learning/sqlcheck.py (guard, run_readonly) · 05_AI_Assisted_SQL step06b, step07 (READ ONLY) · PostgreSQL docs — Row Security Policies
- **Contoh:** Komentar di sqlcheck.py menjelaskan alasan kata ROLE/AUTHORIZATION/SET_CONFIG ditolak: tanpa guard, SQL bisa 'RESET ROLE' kembali ke koneksi pemilik.
- **Cara membaca output:** Baca code dari atas: guard dulu (gagal → kembali dengan stage 'guard', DB tidak disentuh), lalu BEGIN READ ONLY, lalu SET LOCAL ROLE, lalu timeout, dan finally rollback. Urutan ini membuat kegagalan apa pun aman.
- **Detail pendamping (dipindah dari slide):** [KONSEP UTAMA & YANG DIJELASKAN] Read-only hanya mencegah perubahan; pembaca read-only tetap bisa menyalin seluruh data pribadi. Pembatasan kolom menyembunyikan kolom sensitif (sudah ada di proyek). Pembatasan baris (Row-Level Security) menyaring baris per pengguna atau peran, misalnya hanya klaim cabang tertentu — tidak diimplementasikan di proyek. Di PostgreSQL, superuser, role dengan BYPASSRLS, dan biasanya pemilik tabel melewati RLS. Di Supabase, kunci service_role/secret melewati RLS sehingga hanya boleh dipakai di backend, dan menambah policy tanpa mencabut grant tidak cukup.
POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual): Separation of duties: pihak yang memproses tidak sekaligus menyetujui; reviewer tidak bisa mengubah output model. Environment separation: dev, test, dan prod memakai kredensial berbeda; data produksi tidak dipakai untuk latihan. Residual di proyek: tidak ada RLS, tidak ada default privileges, satu database lokal untuk semua tahap latihan. [PERTANYAAN UNTUK PESERTA] Bagaimana cara mengujinya? run_readonly() (sqlcheck.py): guard(sql) → BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY → SET LOCAL ROLE → set_config('statement_timeout') → … → finally rollback() selalu.
- **Pertanyaan diskusi:** Lapis mana yang tetap bekerja bila guard() punya bug? _(jawaban: lihat Trainer guide)_
- **Tautan praktik:** LAB M6.3 (m6_role_auditor.sql) · `17_Praktikum/M6_Governance_Security/LAB.md`
- **Transisi:** Contoh konkret SQL yang harus ditolak.

## Slide 19 — SQL the guard must reject

- **Bagian:** D. Pilar 2 — Access Control · **Status:** INTI · **Durasi:** 2 menit
- **Tujuan:** Peserta tahu contoh SQL yang harus ditolak dan peran guard vs GRANT.
- **Penjelasan:** Empat baris pertama ditolak guard() sebelum menyentuh database: DELETE (bukan SELECT/WITH), multi-statement dengan DROP, set_config('role', …) untuk keluar dari role terbatas, dan RESET ROLE. Baris kelima lolos guard karena secara sintaks SELECT biasa — yang menolak adalah column grant di database. Baris terakhir sah dan berjalan read-only sebagai msig_analyst. Pesan guard ditulis dalam Bahasa Indonesia di kode; slide mengutipnya apa adanya.
- **Sumber:** 12_Application/learning/sqlcheck.py guard() run locally on these strings (no DB) · 07_roles_and_grants.sql
- **Contoh:** Streamlit E. Workshop → 'SQL Engineering & Plans' memakai guard serupa (05_sql.py) dan hanya menjalankan katalog SQL yang sudah direview — tidak ada input SQL bebas.
- **Cara membaca output:** Output diambil dengan menjalankan guard() lokal (fungsi murni, tanpa DB). Untuk baris 'SELECT email' pesan database berasal dari uji step19 yang sama.
- **Detail pendamping (dipindah dari slide):** Pesan guard dalam bahasa Indonesia di kode: 'hanya SELECT / WITH diizinkan' · 'hanya satu statement diizinkan' · 'kata kunci tidak diizinkan'.
- **Pertanyaan diskusi:** Mengapa guard tidak boleh menjadi satu-satunya kontrol untuk SQL buatan AI? _(jawaban: lihat Trainer guide)_
- **Tautan praktik:** LAB M6.3 (m6_role_auditor.sql) · `17_Praktikum/M6_Governance_Security/LAB.md`
- **Transisi:** Dari akses ke kredensial: di mana rahasia boleh disimpan?

## Slide 20 — Secrets belong at runtime, not in code or Git

- **Bagian:** E. Secrets · **Status:** INTI · **Durasi:** 2 menit · digabung dari: baseline 16 + 17
- **Tujuan:** Peserta memahami tempat yang benar untuk rahasia.
- **Penjelasan:** Rahasia adalah nilai yang memberi akses: password database, API key, token, private key, connection string, dan juga salt pseudonimisasi. Kesalahan umum: menulisnya di kode, notebook, prompt AI, commit Git, atau log. Proyek memakai .env lokal yang di-gitignore dengan izin file 600; .env.example hanya berisi nama variabel tanpa nilai; SQLAlchemy hide_parameters=True agar parameter tidak muncul di pesan error. Batas .env: teks biasa di disk, tidak ada log akses, tidak ada rotasi otomatis, mudah tersalin. Secret manager enterprise menambahkan kontrol akses IAM, log audit, versi, dan rotasi.
POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual): Uji di step19: 'no real keys committed' dan '.env gitignored, .env.example placeholders only' PASS. Residual: .env tetap file teks; backend enterprise hanya ilustratif; tidak ada log siapa membaca rahasia.
- **Sumber:** .env.example (names only) · Apache Airflow docs — Secrets backend · Google Cloud Secret Manager docs · HashiCorp Vault docs
- **Detail pendamping (dipindah dari slide):** [KONSEP UTAMA & YANG DIJELASKAN] Airflow mencari connection dan variable berurutan: backend rahasia alternatif bila dikonfigurasi, lalu environment variable, lalu database metastore. Proyek lokal memakai environment variable AIRFLOW_CONN_*. Di lingkungan enterprise, bagian [secrets] backend bisa diarahkan ke Google Secret Manager atau HashiCorp Vault sehingga task mengambil kredensial saat runtime dan aksesnya tercatat. Siklus hidup rahasia: buat, simpan, beri akses, gunakan, rotasi, cabut, audit. Bila bocor: cabut dan rotasi dulu, baru investigasi.
POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual): Enkripsi saat transit (TLS) dan saat tersimpan (disk, database, backup) melindungi dari penyadapan dan pencurian media, tetapi tidak dari pengguna berwenang yang membaca data. Di proyek lokal, bukti TLS ke database dan enkripsi disk tidak ada — tandai sebagai 'evidence unavailable', bukan 'implemented'. Urutan lookup koneksi Airflow: 1 secrets backend (bila dikonfigurasi; ILLUSTRATIVE di proyek) → 2 environment variable AIRFLOW_CONN_<ID> (dipakai proyek) → 3 metastore. Respons bila rahasia bocor: 1 cabut & rotasi, 2 nilai apa yang bisa dijangkau, 3 catat insiden, 4 perbaiki jalur kebocoran. Rahasia termasuk password DB, API key, token, private key, connection string, dan PSEUDONYM_SALT.
- **Pertanyaan diskusi:** Mengapa .env bukan solusi enterprise lengkap? _(jawaban: lihat Trainer guide)_
- **Transisi:** Pilar 3: risiko yang khas AI.

## Slide 21 — AI adds risks traditional controls miss

- **Bagian:** F–G. Pilar 3 — AI Risk & GenAI Security · **Status:** INTI · **Durasi:** 2 menit · digabung dari: baseline 18 + 19
- **Tujuan:** Peserta paham kenapa AI butuh kontrol tambahan.
- **Penjelasan:** Risiko tradisional tetap ada: akses tidak sah, injeksi SQL, salah konfigurasi, gangguan layanan. AI menambah risiko karena perilakunya bergantung pada data dan probabilistik: bias data latih, kebocoran fitur, drift, prediksi salah, ketergantungan berlebihan, serta risiko khusus LLM seperti prompt injection, pengungkapan data sensitif, halusinasi, penanganan output yang tidak aman, dan agensi berlebih. Risiko ini muncul di setiap tahap siklus hidup, bukan hanya saat model dipakai.
- **Sumber:** NIST AI 100-1 · NIST AI 600-1 · ISO/IEC 23894:2023 · Deliverable: M6_AI_Risk_Register.md
- **Detail pendamping (dipindah dari slide):** [KONSEP UTAMA & YANG DIJELASKAN] Register mengikat setiap risiko pada sistem AI, penyebab, dampak, kontrol, cara uji, bukti, pemilik, dan risiko residual. Heatmap menunjukkan perpindahan dari risiko bawaan ke risiko residual setelah kontrol. [CONTOH ASURANSI / PROYEK] Baris ENRICH: 'skor risiko dipakai menolak klaim'. Kontrol: skor bersifat advisory, keputusan klaim tetap proses manusia. Bukti proyek: dokumentasi dan desain pipeline (tidak ada aksi otomatis). Residual: pengguna downstream tetap bisa salah menafsirkan skor — perlu pelatihan dan label.
- **Transisi:** Risiko paling khas GenAI: teks data yang diperlakukan sebagai instruksi.

## Slide 22 — Treat logs as untrusted data, not instructions

- **Bagian:** F–G. Pilar 3 — AI Risk & GenAI Security · **Status:** INTI · **Durasi:** 2 menit
- **Tujuan:** Peserta paham prompt injection dan mitigasi berlapis.
- **Penjelasan:** Prompt injection terjadi ketika teks yang seharusnya data diperlakukan model sebagai instruksi. Pada DIAGNOSE, sumber paling mungkin adalah isi log atau data error yang ikut dikirim (injeksi tidak langsung). Pertahanan berlapis: kirim sesedikit mungkin, hapus rahasia dan PII, netralkan pola injeksi yang dikenal, bungkus log sebagai data tidak terpercaya, jangan beri LLM akses tool atau database, paksa output JSON terstruktur yang divalidasi, dan wajibkan review manusia.
POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual): Bukti: skenario D dengan REAL_API, dua pola injeksi dinetralkan, output valid. Residual: daftar pola tidak lengkap dan model dapat tetap terpengaruh; karena itu batas utama adalah LLM tidak memiliki kewenangan untuk bertindak.
- **Sumber:** OWASP Top 10 for LLM Applications 2025 — LLM01 · NIST AI 600-1 · msig_de/security.py · 15_Execution_Evidence/11_scenarios/scenario_D.json
- **Tautan praktik:** LAB M6.4 (redaksi_teks) · konsep M5 · `17_Praktikum/M6_Governance_Security/LAB.md`
- **Transisi:** Tanpa serangan pun, output LLM harus divalidasi.

## Slide 23 — LLM outputs the validator rejects

- **Bagian:** F–G. Pilar 3 — AI Risk & GenAI Security · **Status:** INTI · **Durasi:** 2,5 menit · digabung dari: slide output LLM + baseline 21 + slide validate_output
- **Tujuan:** Peserta melihat contoh konkret output LLM yang harus ditolak dan hasil uji nyatanya.
- **Penjelasan:** step18 menguji validate_output() dengan tujuh output fiktif. Tiga ditolak: JSON rusak (json_parse), kunci wajib hilang (schema, 7 field required), dan severity di luar daftar (LOW/MEDIUM/HIGH/CRITICAL). Dua diterima dengan catatan policy: human_review_required=false dipaksa true, dan saran DROP TABLE ditandai — tidak pernah dieksekusi karena LLM tidak punya jalur eksekusi. Di database saat ini ada 21 interaksi tersimpan, semuanya VALID (query read-only).
- **Sumber:** 15_Execution_Evidence/08_ai/step18_validate_ai_output.json · msig_de/llm.py validate_output() · governance.llm_interactions (read-only query, 13 Dec 2026)
- **Contoh:** Pada REAL_API, output yang gagal divalidasi di-retry (llm.max_retries = 2 → maksimal 3 percobaan); bila tetap gagal, mode dicatat OFFLINE_MOCK_FALLBACK — 2 kejadian di database.
- **Cara membaca output:** Baris yang disorot = penolakan. Kolom kanan adalah teks error persis dari evidence JSON. 'yes*' berarti diterima tetapi dengan errors berisi catatan policy, yang ikut disimpan di validation_errors.
- **Detail pendamping (dipindah dari slide):** [KONSEP UTAMA & YANG DIJELASKAN] Validasi teknis memastikan bentuk output: JSON bisa dibaca, field wajib ada, nilai severity sah, saran SQL destruktif ditandai dan tidak dijalankan, dan human_review_required selalu true. Validasi ini tidak membuktikan bahwa analisis benar. Verifikasi fakta dilakukan manusia dengan membandingkan hipotesis terhadap bukti run. Contoh di LAB M5 (Langkah 6, REAL_API): model menghasilkan 6 hipotesis; yang pertama benar, dua di antaranya keliru tetapi terdengar meyakinkan.
POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual): Excessive agency dicegah karena LLM tidak punya akses database, tool, atau jalur tulis. Kegagalan layanan: 3 percobaan, lalu fallback mock berlabel; insiden tetap tercatat. Residual: reviewer bisa terlalu percaya (automation bias); antrean review bisa menumpuk (query read-only 13 Des 2026: 50 item human_review masih PENDING, 0 diputuskan). [PERTANYAAN UNTUK PESERTA] Mengapa JSON valid bukan bukti benar?
[YANG DISAMPAIKAN] validate_output(raw) punya tiga gerbang. 1) _extract_json membuang pagar markdown dan mem-parse dari '{' pertama sampai '}' terakhir; gagal → (None, json_parse). 2) DiagnosisModel (pydantic) mewajibkan 8 field: incident_summary, severity (Literal LOW|MEDIUM|HIGH|CRITICAL), observed_evidence, possible_root_causes, recommended_investigation, suggested_remediation, uncertainty, human_review_required — gagal → (None, schema errors). 3) Policy: FORBIDDEN_OUTPUT menandai saran SQL destruktif; human_review_required dipaksa true. Hasil disimpan di governance.llm_interactions, lalu request_human_review membuat item PENDING. [CARA MEMBACA KODE/OUTPUT] Ikuti baris yang disorot: 2 (parse), 6 (schema), 9 (policy SQL), 12 (paksa review). Perhatikan: return None hanya pada gerbang 1–2; gerbang 3 tidak menolak, tetapi menambah catatan — saran tetap tidak pernah dieksekusi karena tidak ada kode yang mengeksekusinya. [CONTOH] diagnose(): REAL_API dicoba hingga max_retries + 1 = 3 kali; bila semua gagal, _mock_diagnosis berlabel [OFFLINE_MOCK] dipakai dan mode = OFFLINE_MOCK_FALLBACK. [PERTANYAAN UNTUK PESERTA] Mengapa saran DROP TABLE tidak langsung ditolak (return None), melainkan disimpan dengan catatan? Kasus diterima tanpa catatan: JSON valid dan JSON di dalam fence ```json (fence dibuang). Tersimpan: 21 diagnosis di llm_interactions, semua VALID (7 REAL_API · 2 OFFLINE_MOCK_FALLBACK · 12 OFFLINE_MOCK). Output yang ditolak dicoba ulang (3 percobaan) lalu diganti mock berlabel — tidak pernah disimpan sebagai VALID.
- **Pertanyaan diskusi:** Output lolos semua validasi dan menyatakan akar masalahnya 'koneksi database'. Apa yang harus dilakukan reviewer sebelum menerimanya? _(jawaban: lihat Trainer guide)_
- **Tautan praktik:** LAB M6.4 (redaksi_teks) · konsep M5 · `17_Praktikum/M6_Governance_Security/LAB.md`
- **Transisi:** Lihat kode validate_output() yang menghasilkan pesan-pesan ini.

## Slide 24 — Demo C — sanitizer, guard and validator

- **Bagian:** F–G. Pilar 3 — AI Risk & GenAI Security · **Status:** OPSIONAL · **Durasi:** 3 menit
- **Tujuan:** Mendemonstrasikan guardrail AI berbasis kode tanpa menyentuh database atau LLM.
- **Penjelasan:** Langkah 1–2: tunjukkan tiga daftar pola dan dua fungsi di llm.py. Langkah 3: jalankan perintah satu baris dari root repo dengan .venv (fungsi murni, tidak menulis apa pun). Langkah 4: output harus persis 'NIK [REDACTED_NATIONAL_ID] password=[REDACTED]'. Langkah 5: buka evidence step18 — malformed_json, missing_keys, bad_severity accepted=false. Langkah 6: di Streamlit, halaman Incident & Human Review menunjukkan diagnosis VALID tetap berstatus PENDING sampai manusia memutuskan. Langkah 7: hubungkan ke LAB M6.4.
- **Sumber:** msig_de/security.py · msig_de/llm.py · step18 evidence · 12_Application/views/09_incidents.py
- **Contoh:** Opsional: tambahkan ' phone 0812 0000 0099' ke string — nomor dengan spasi tidak teredaksi (lihat slide sanitasi).
- **Demo:** .venv/bin/python -c "from msig_de.security import sanitize_text as s; print(s('NIK 9999000000000001 password=x'))"; buka step18_validate_ai_output.json; halaman Incident & Human Review.
- **Output yang diharapkan:** NIK [REDACTED_NATIONAL_ID] password=[REDACTED] · 3 kasus accepted: false · diagnosis VALID tetap PENDING.
- **Pertanyaan diskusi:** Kapan guard regex lebih berbahaya daripada tidak ada guard sama sekali? _(jawaban: lihat Trainer guide)_
- **Tautan praktik:** LAB M6.4 (redaksi_teks) · konsep M5 · `17_Praktikum/M6_Governance_Security/LAB.md`
- **Transisi:** Kembali ke model ML: registry, hash, dan persetujuan.

## Slide 25 — Only approved, hash-verified models may run

- **Bagian:** H. ML Governance & Human Oversight · **Status:** INTI · **Durasi:** 1,5 menit
- **Tujuan:** Peserta paham inventaris model dan alur persetujuan.
- **Penjelasan:** Inventaris AI menjawab: model apa yang berjalan, versi berapa, siapa pemiliknya, dan statusnya. Di proyek, registry menyimpan versi, hash SHA-256 artefak, status, dan waktu aktivasi. Model baru berstatus CANDIDATE; aktivasi mencatat ke audit_log. Sebelum load, hash dibandingkan; bila beda, pipeline berhenti (fail-closed).
- **Sumber:** msig_de/model_registry.py · 03_Database_Setup/sql/06_governance_tables.sql · joblib docs — persistence security warning
- **Pertanyaan diskusi:** Mengapa inventaris AI perlu? _(jawaban: lihat Trainer guide)_
- **Tautan praktik:** Streamlit: G. Governance & Security → Governance & Audit → tab Model registry · `17_Praktikum/M6_Governance_Security/LAB.md`
- **Transisi:** Model yang disetujui tetap bisa tidak adil atau disalahgunakan.

## Slide 26 — AI recommends; a policy or a person decides

- **Bagian:** H. ML Governance & Human Oversight · **Status:** INTI · **Durasi:** 2 menit · digabung dari: baseline 24 + 23
- **Tujuan:** Peserta paham batas antara rekomendasi AI dan keputusan.
- **Penjelasan:** Output AI adalah masukan, bukan keputusan. Di proyek, kebijakan deterministik menentukan aksi: aturan kualitas kritis yang gagal selalu memblokir publikasi walaupun model anomali normal; flag anomali tidak memblokir tetapi memicu review; skor risiko klaim hanya informasi. Human-in-the-loop: manusia menyetujui sebelum aksi; human-on-the-loop: manusia memantau dan bisa intervensi; human-in-command: manusia berwenang menghentikan sistem.
POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual): Bukti: tabel human_review dengan kolom keputusan; role governance_reviewer hanya bisa UPDATE kolom keputusan (uji 'rewrite summary DENIED'). Residual: antrean review belum tentu diselesaikan; tidak ada SLA review; tidak ada eskalasi otomatis.
- **Sumber:** NIST AI 100-1 (human oversight, fairness) · governance.human_review · msig_de/pipeline.py · msig_de/risk.py
- **Detail pendamping (dipindah dari slide):** [KONSEP UTAMA & YANG DIJELASKAN] Risiko model mencakup skor salah, drift, dan penggunaan di luar tujuan. Pada model risiko klaim edukatif, claim_type diklasifikasikan SENSITIVE karena jenis klaim dapat mengungkap kondisi kesehatan, namun dipakai sebagai fitur. Ini tidak otomatis salah, tetapi harus diputuskan secara sadar: apakah fitur relevan, apakah ada alternatif, dan apakah dampaknya diuji per segmen. [PERTANYAAN UNTUK PESERTA] Bolehkah skor risiko tinggi menjadi alasan menolak klaim? Mode pengawasan: human-in-the-loop (governance_reviewer memutuskan item review), human-on-the-loop (memantau alert & dashboard), human-in-command (owner bisa menghentikan pipeline). Fitur model risiko klaim (edukasi): log_claimed_amount, coverage_ratio, policy_tenure_days, prior_claim_count, claims_last_365d, late_payment_ratio, missed_payment_count, product_line (kemungkinan proksi), claim_type (SENSITIVE). income_band bukan fitur. Belum ada: analisis error per segmen, uji fairness, laporan penjelasan per skor.
- **Transisi:** Bagaimana kita membuktikan kemudian apa yang terjadi?

## Slide 27 — What the audit trail holds today

- **Bagian:** J. Auditability · **Status:** INTI · **Durasi:** 2 menit · digabung dari: slide audit + baseline 25 + 26
- **Tujuan:** Peserta membaca isi audit trail nyata dan menyadari apa yang belum tercatat.
- **Penjelasan:** Query read-only ke governance.audit_log: 144 baris GOVERNANCE_CHECK (4 kali step19 × 36 cek; per eksekusi 10 ALLOWED, 13 DENIED, 13 PASS), 2 MODEL_ACTIVATE untuk dua model ACTIVE, 1 RETENTION_DRY_RUN dari step19b. Belum ada HUMAN_REVIEW_DECISION karena 50 item di governance.human_review masih PENDING (21 INCIDENT, 21 LLM_DIAGNOSIS, 8 QUARANTINE_BATCH). Jawaban jujur untuk auditor: mekanisme keputusan ada (apply_review_decision menulis audit), tetapi belum dijalankan.
- **Sumber:** governance.audit_log · governance.human_review (read-only query, 13 Dec 2026) · step19 audit() · model_registry.activate()
- **Contoh:** Keputusan review dibuat dengan CLI: python -m msig_de.incidents review --review-id N --decision APPROVED|REJECTED --reviewer NAMA (menulis DB — bukan untuk demo ini).
- **Cara membaca output:** Query di slide bisa dijalankan siapa pun dengan hak baca governance (owner atau msig_governance_reviewer). Baris HUMAN_REVIEW_DECISION ditampilkan dengan 0 untuk menegaskan celah.
- **Detail pendamping (dipindah dari slide):** [KONSEP UTAMA & YANG DIJELASKAN] Metrik monitoring adalah angka agregat untuk mendeteksi masalah cepat; tidak menyimpan siapa melakukan apa. Audit trail adalah catatan kejadian dengan pelaku, role, aksi, objek, hasil, dan detail. Ketertelusuran output AI berarti dari satu skor kita bisa kembali ke run, versi model dan hash, batch input, hasil validasi, keputusan kebijakan, dan keputusan manusia.
POLA KONTROL (dilindungi · risiko · kontrol · lokasi · penanggung jawab · uji · bukti · risiko residual): Residual: audit log berada di database yang sama dan bisa diubah admin; masa simpan belum ditetapkan; tidak semua aksi baca tercatat (PostgreSQL tidak mencatat SELECT secara default).
[KONSEP UTAMA & YANG DIJELASKAN] Setiap kontrol harus punya rantai: risiko yang ditangani, kontrol, cara uji, dan bukti. Tangga status: kebijakan tertulis, diimplementasikan, dijalankan, diuji, bukti disimpan, dinilai independen. File YAML proyek memakai lima status. Contoh: klasifikasi, proteksi, akses AI, least privilege, rahasia, versi model = IMPLEMENTED_AND_TESTED; human oversight, audit, insiden, retensi = IMPLEMENTED_AND_EXECUTED; backend rahasia enterprise = ILLUSTRATIVE_ONLY. [PERTANYAAN UNTUK PESERTA] Bukti apa yang menunjukkan kontrol bekerja? Query: SELECT action, outcome, count(*) FROM governance.audit_log GROUP BY 1, 2; (read-only, 13 Des 2026). Tangga status kontrol: 1 policy tertulis → 2 terimplementasi → 3 dieksekusi → 4 teruji → 5 bukti disimpan → 6 dinilai independen. Bukan bukti: file konfigurasi ada, dokumen kebijakan, checklist yang terisi.
- **Pertanyaan diskusi:** Apa risiko tata kelola bila antrean review terus bertambah tanpa keputusan? _(jawaban: lihat Trainer guide)_
- **Tautan praktik:** LAB M6.1 (step19, 36/36) · Streamlit: G. Governance & Security → Governance & Audit → tab Audit log · `17_Praktikum/M6_Governance_Security/LAB.md`
- **Transisi:** Dari bukti ke pembuktian kontrol.

## Slide 28 — Not boundaries: folders, UI hiding, prompts

- **Bagian:** K. Batas keamanan & keterbatasan · **Status:** INTI · **Durasi:** 2,5 menit
- **Tujuan:** Peserta membedakan kontrol kenyamanan dari batas keamanan yang sesungguhnya.
- **Penjelasan:** Tiga kontrol yang sering dianggap batas keamanan padahal bukan. (1) Folder isolation: aturan deny di .claude/settings.json dan .claudeignore adalah izin alat di sisi klien; pengguna bisa mengubahnya dan proses lain dengan user OS yang sama tetap bisa membaca file. (2) UI hiding: pilihan 'Preview Participant' hanya tampilan (auth.py menyebutnya eksplisit). Batas sebenarnya menurut auth.py: distribusi terpisah (paket peserta tanpa folder kunci/) dan otorisasi sisi server (hash PBKDF2 di MSIG_TRAINER_PASSWORD_HASH; mode lokal hanya di loopback). Bahkan Trainer Mode hanya membuka UI — koneksi database aplikasi tetap login owner. (3) Prompt instructions: SYSTEM_PROMPT membantu, tetapi model probabilistik bisa tetap mengikuti teks yang disuntikkan, dan data yang ada di prompt sudah terkirim ke penyedia.
- **Sumber:** 05_AI_Assisted_SQL/ai_workspace/.claude/settings.json · 12_Application/learning/auth.py · msig_de/llm.py SYSTEM_PROMPT · 17_Praktikum/buat_paket_peserta.py
- **Contoh:** Kontrol nyata yang dipakai: role tanpa SELECT untuk ekstraksi metadata, GRANT per kolom, sanitasi sebelum prompt, LLM tanpa tool/DB, validasi pydantic, human review.
- **Detail pendamping (dipindah dari slide):** Masing-masing tetap berguna: deny rules mencegah asisten membaca rahasia secara tidak sengaja; Preview memberi tampilan mengajar yang bersih; SYSTEM_PROMPT mengarahkan model. Batas nyata: database (GRANT), OS, atau kode di luar model. Auth trainer sisi server: PBKDF2 MSIG_TRAINER_PASSWORD_HASH, atau MSIG_TRAINER_LOCAL hanya di loopback.
- **Pertanyaan diskusi:** Sebutkan satu kontrol 'kenyamanan' lain di tempat kerja Anda yang sering dianggap kontrol keamanan. _(jawaban: lihat Trainer guide)_
- **Transisi:** Kejujuran berikutnya: keterbatasan arsitektur proyek ini sendiri.

## Slide 29 — Known limits: owner login + SET LOCAL ROLE

- **Bagian:** K. Batas keamanan & keterbatasan · **Status:** INTI · **Durasi:** 2,5 menit
- **Tujuan:** Peserta tahu keterbatasan arsitektur akses proyek dan arah perbaikannya.
- **Penjelasan:** (1) Koneksi aplikasi memakai user di .env, yaitu pemilik database; di mesin build user ini superuser dengan BYPASSRLS (pg_roles). Role tugas hanya berlaku di dalam role_session(). (2) Modul yang memakai get_engine() langsung — model_registry (register/activate/load), runtime, sebagian incidents, simulator — berjalan dengan hak owner; kesalahan kode di sana tidak dibatasi GRANT. (3) Karena sesi milik owner, SQL 'RESET ROLE' akan mengembalikan hak penuh; sqlcheck.py menutupnya dengan filter kata kunci, dan ini dicatat sebagai gap di STREAMLIT_END_TO_END_TRACEABILITY.md. (4) audit_log dan model_registry berada di database yang sama dan bisa diubah owner. (5) Tidak ada RLS dan tidak ada ALTER DEFAULT PRIVILEGES; contoh nyata: tiga tabel staging.stream_* tanpa grant.
- **Sumber:** msig_de/db.py · msig_de/{model_registry,runtime,incidents,simulator}.py (get_engine) · 12_Application/learning/sqlcheck.py · pg_roles (read-only query, 13 Dec 2026)
- **Contoh:** Arah produksi: satu login per layanan (extract, publish, exporter, app) yang hanya menjadi anggota role tugasnya, tanpa hak owner; secret manager; audit log di penyimpanan terpisah/append-only.
- **Pertanyaan diskusi:** Dari lima keterbatasan, mana yang paling penting diperbaiki sebelum produksi, dan siapa pemiliknya? _(jawaban: lihat Trainer guide)_
- **Tautan praktik:** LAB M6.1 (step19, 36/36) · `17_Praktikum/M6_Governance_Security/LAB.md`
- **Transisi:** Cek pemahaman bagian AI dan batas keamanan.

## Slide 30 — Regulations map onto controls you know

- **Bagian:** L–M. Framework & skenario · **Status:** OPSIONAL · **Durasi:** 1 menit · digabung dari: baseline 27 + 35 (lampiran)
- **Tujuan:** Peserta mengenal rujukan utama tanpa ceramah hukum.
- **Penjelasan:** UU 27/2022 tentang Pelindungan Data Pribadi membedakan data pribadi umum dan spesifik; data kesehatan termasuk spesifik — relevan untuk diagnosis klaim. UU ini mewajibkan pemberitahuan tertulis kepada subjek data dan lembaga paling lambat 3×24 jam bila terjadi kegagalan pelindungan data pribadi. Untuk perusahaan asuransi, POJK 4/POJK.05/2021 mengatur manajemen risiko teknologi informasi bagi lembaga jasa keuangan nonbank, dirinci SEOJK 22/SEOJK.05/2021. POJK 22 Tahun 2023 mengatur pelindungan konsumen, termasuk pelindungan aset, privasi, dan data konsumen. Panduan Tata Kelola Kecerdasan Artifisial dari OJK (April 2025) ditujukan untuk perbankan; bisa menjadi referensi praktik, bukan kewajiban bagi asuransi. NIST AI RMF dan profil GenAI bersifat sukarela. ISO/IEC 27001 untuk sistem manajemen keamanan informasi, 42001 untuk sistem manajemen AI, 23894 untuk panduan manajemen risiko AI.
- **Sumber:** JDIH: UU 27/2022 · ojk.go.id: POJK 4/POJK.05/2021, SEOJK 22/SEOJK.05/2021, POJK 22/2023 · NIST AI 100-1, AI 600-1 · ISO/IEC 27001, 42001 · OWASP LLM 2025
- **Detail pendamping (dipindah dari slide):** [KONSEP UTAMA & YANG DIJELASKAN] Tabel ini menghubungkan kontrol teknis M6 ke rujukan. Ini orientasi untuk diskusi, bukan pemetaan kepatuhan yang sudah diasesmen.
- **Transisi:** Sekarang semua kontrol kita satukan dalam satu arsitektur.

## Slide 31 — Seven scenarios: trigger, control, evidence

- **Bagian:** L–M. Framework & skenario · **Status:** OPSIONAL · **Durasi:** 1,5 menit · digabung dari: baseline 29 + 28
- **Tujuan:** Peserta menerapkan kontrol pada situasi nyata.
- **Penjelasan:** Tiap kartu: pemicu, kontrol yang bekerja, hasil, bukti, dan risiko residual. A: asisten AI meminta contoh data — ditolak oleh desain, hanya metadata. B: analyst mencoba membaca email — permission denied. C: log berisi email dan password — disanitasi sebelum ke LLM. D: LLM mengembalikan JSON rusak — ditolak dan di-retry. E: LLM memberi akar masalah yang meyakinkan tetapi salah — manusia memverifikasi. F: artefak model berubah — hash tidak cocok, pipeline berhenti. G: API LLM tidak tersedia — fallback berlabel, insiden tetap ada.
- **Sumber:** 15_Execution_Evidence/11_scenarios/*.json · 08_AI_Integration/step18_validate_ai_output.py · governance_check_report.json · 01_Architecture/data_flow_and_security_boundaries.md
- **Detail pendamping (dipindah dari slide):** [KONSEP UTAMA & YANG DIJELASKAN] Jalur utama data dan jalur diagnosis digambar terpisah. Setiap batas kepercayaan (database, layanan eksternal LLM, manusia) punya kontrol. Warna status: hijau = diuji, biru = dijalankan, ungu = ilustratif, abu = belum diimplementasikan atau bukti tidak tersedia.
- **Transisi:** Sekarang verifikasi sendiri di lab.

## Slide 32 — Knowledge check — privacy, access, AI

- **Bagian:** Knowledge check · **Status:** INTI · **Durasi:** 3,5 menit · digabung dari: KC1 + KC2 + KC3 (edisi 58) → 6 pertanyaan
- **Tujuan:** Mengecek pemahaman tiga pilar sebelum praktik.
- **Penjelasan:** Enam pertanyaan: tiga tentang klasifikasi & privasi (Q1–Q3), satu tentang akses (Q4), dua tentang guardrail AI dan batas keamanan (Q5–Q6). Pertanyaan cadangan (Participant Preview, guard yang meloloskan SELECT email, mengapa step19 menguji alih-alih membaca script GRANT, risiko read-only, dan lima pertanyaan ringkasan lama) ada di Trainer guide.
- **Sumber:** —
- **Pertanyaan diskusi:** Enam pertanyaan di slide. _(jawaban: lihat Trainer guide)_
- **Transisi:** Sekarang buktikan sendiri: demo pemeriksaan governance, lalu praktik.

## Slide 33 — Demo A — run the 36 governance checks

- **Bagian:** N–O. Praktik & Governance Checklist · **Status:** INTI · **Durasi:** 3 menit · digabung dari: Demo A + baseline 30
- **Tujuan:** Mendemonstrasikan pembuktian kontrol end-to-end dengan satu perintah dan satu checker.
- **Penjelasan:** Langkah 1–2: tunjukkan daftar PRIVILEGE_TESTS (role, deskripsi, SQL, expected) dan logika savepoint yang selalu di-rollback. Langkah 3: jalankan dari root repo dengan .venv — script hanya menulis baris governance.audit_log dan file laporan di outputs/. Langkah 4: buka governance_checklist_results.md, tunjuk baris 'read customer email (PII column) | DENIED | DENIED'. Langkah 5: cek.py M6 membaca laporan dan menampilkan 36/36 (baris M6.3–M6.5 masih gagal sebelum dikerjakan). Langkah 6: tab Audit log di Streamlit menampilkan baris GOVERNANCE_CHECK baru. Langkah 7: lanjut ke LAB M6.3.
- **Sumber:** 17_Praktikum/M6_Governance_Security/LAB.md (M6.1) · step19_execute_governance_checks.py · 17_Praktikum/cek.py
- **Contoh:** Rencana cadangan: bila tidak ingin menulis audit_log saat kelas, tunjukkan laporan yang sudah ada (governance_check_report.json, 36/36) dan jalankan hanya langkah 5.
- **Demo:** Trainer saja (menulis 36 baris audit_log): .venv/bin/python 10_AI_Governance_Security/step19_execute_governance_checks.py lalu python 17_Praktikum/cek.py M6.
- **Output yang diharapkan:** 36/36 PASS (23 privilege: 10 ALLOWED + 13 DENIED; 13 cek lain); cek.py 'lulus semua — 36/36'; exit 5 bila FAIL.
- **Detail pendamping (dipindah dari slide):** [KONSEP UTAMA & YANG DIJELASKAN] Tujuh demo memetakan konsep ke file nyata. Jalankan step19 untuk menjalankan 36 pemeriksaan tata kelola terhadap database latihan lokal; hasilnya laporan JSON dan ringkasan markdown, serta baris audit di governance.audit_log. step19b menjalankan retensi mode DRY_RUN dan membuat backup bila pg_dump tersedia. [CONTOH ASURANSI / PROYEK] Bila pg_dump tidak tersedia di laptop peserta, step19b tetap menunjukkan retensi DRY_RUN; backup bisa didemokan trainer. Prasyarat: PostgreSQL berjalan, role M1 sudah diterapkan, .venv, root repo. Bila tidak ingin menulis audit_log, tunjukkan laporan yang sudah ada saja. Retensi (M6.2): step19b_retention_and_backup.py → DRY_RUN; trainer saja.
- **Pertanyaan diskusi:** Mengapa audit_log ditulis setelah transaksi uji di-rollback, bukan di dalamnya? _(jawaban: lihat Trainer guide)_
- **Tautan praktik:** LAB M6.1 (step19, 36/36) · Streamlit: G. Governance & Security → Governance & Audit → tab Audit log · `17_Praktikum/M6_Governance_Security/LAB.md`
- **Transisi:** Giliran Anda: praktik terbimbing 15 menit.

## Slide 34 — Guided practice: a least-privilege auditor role

- **Bagian:** N–O. Praktik & Governance Checklist · **Status:** INTI · **Durasi:** 15 menit
- **Tujuan:** Peserta mempraktikkan least privilege dan pembuktian.
- **Penjelasan:** 0–2 menit: baca tugas. 2–9 menit: lengkapi m6_role_auditor.sql — role baru, tanpa hak default, beri USAGE dan SELECT hanya pada objek yang dibutuhkan auditor. 9–12 menit: jalankan jalankan_sql.py lalu cek.py M6. 12–15 menit: isi tiga baris checklist (kontrol, uji, bukti, status, residual).
- **Sumber:** 17_Praktikum/M6_Governance_Security/LAB.md (M6.3) · latihan/m6_role_auditor.sql · latihan/m6_governance_checklist.md
- **Demo:** python 17_Praktikum/jalankan_sql.py 17_Praktikum/M6_Governance_Security/latihan/m6_role_auditor.sql lalu python 17_Praktikum/cek.py M6.
- **Output yang diharapkan:** msig_lab_auditor: 3 ALLOWED + 5 DENIED; checker menandai grant terlalu luas.
- **Detail pendamping (dipindah dari slide):** Pekerjaan rumah: M6.4 fungsi privasi (mask_email, mask_phone, redaksi_teks; hindari over-redaction) dan M6.5 checklist bagian D 'apa yang BELUM cukup untuk produksi'. LAB lengkap ±60 menit.
- **Pertanyaan diskusi:** Bagaimana membuktikan role sudah benar? _(jawaban: lihat Trainer guide)_
- **Tautan praktik:** LAB M6.3 (m6_role_auditor.sql) · `17_Praktikum/M6_Governance_Security/LAB.md`
- **Transisi:** Satukan semuanya dalam Governance Checklist.

## Slide 35 — Governance Checklist: test, evidence, status

- **Bagian:** N–O. Praktik & Governance Checklist · **Status:** INTI · **Durasi:** 2 menit
- **Tujuan:** Peserta memahami dan dapat memakai output resmi M6.
- **Penjelasan:** Checklist dibagi sembilan area dari identifikasi use case AI sampai monitoring dan insiden. Setiap baris wajib punya risiko, kontrol, implementasi, metode uji, bukti, pemilik, status, dan risiko residual. Contoh terisi menunjukkan bahwa sebagian kontrol sudah diuji, dan sebagian lain jujur ditandai belum diimplementasikan.
- **Sumber:** Deliverable: M6_Governance_Checklist.md · 10_AI_Governance_Security/governance_checklist.yaml
- **Detail pendamping (dipindah dari slide):** Template kolom: Control ID · Domain · Risk · Requirement · Implementation · Test method · Evidence · Owner · Status · Residual risk. Status: Implemented and tested · Implemented but not tested · Partially implemented · Not implemented · Not applicable · Evidence unavailable.
- **Tautan praktik:** LAB M6.5 (checklist) · `17_Praktikum/M6_Governance_Security/LAB.md`
- **Transisi:** Ringkasan dan jembatan ke M7.

## Slide 36 — Takeaways — and next: M7 workshop

- **Bagian:** P. Ringkasan & referensi · **Status:** INTI · **Durasi:** 1,5 menit · digabung dari: baseline 33 (KC ringkasan dipindah ke Trainer guide)
- **Tujuan:** Merangkum tiga pilar dan menyambung ke M7.
- **Penjelasan:** Data privacy: klasifikasi menentukan aturan; minimasi dulu, baru sanitasi di kode. Access control: role per tugas, dibuktikan dengan uji DENIED, bukan script GRANT. AI risk: output divalidasi dan manusia memutuskan. Batas keamanan nyata ada di database, OS, dan kode di luar model. Semuanya dihubungkan oleh governance, human oversight, auditability, monitoring, dan perbaikan berkelanjutan. PERTANYAAN CADANGAN (lima pertanyaan ringkasan edisi lama; jawaban di Trainer guide §9): autentikasi vs otorisasi · mengapa read-only tidak menghilangkan risiko privasi · apakah data pseudonim anonim · mengapa JSON valid bukan bukti benar · bolehkah skor risiko tinggi otomatis menolak klaim.
- **Sumber:** —
- **Transisi:** M7 — End-to-End Project (Workshop): build, validate, monitor, integrate, dan govern dalam satu solusi.

## Slide 37 — References

- **Bagian:** P. Ringkasan & referensi · **Status:** INTI · **Durasi:** 0 menit
- **Tujuan:** Daftar rujukan.
- **Penjelasan:** Rujukan diverifikasi dari sumber resmi (JDIH, ojk.go.id, peraturan.go.id, nist.gov, iso.org, owasp, dokumentasi resmi vendor). Detail di M6_Reference_Register.md.
- **Sumber:** —
- **Transisi:** Akhir deck. Pemetaan framework → kontrol yang lengkap ada di M6_Security_Control_Matrix.md.
