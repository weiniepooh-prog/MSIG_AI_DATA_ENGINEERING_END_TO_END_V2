# M8 — Presentation & Discussion · Panduan Fasilitasi Trainer

**Sesi**
- Day 2 · M8 · 14.45–16.15 (90 menit)
- Applied AI Enterprise Training Program — AI for Data Engineering · MSIG Life × MAXY Academy

**Silabus dan output**
- Silabus resmi: *Share results and receive feedback*.
- Output resmi: **Final Presentation**.

**Batas sesi:** Wrap-up & Next Steps (16.15–17.00) adalah sesi terpisah. Jangan dipakai untuk M8.

**File yang dipakai**
- Deck trainer: `M8_Presentation_and_Discussion_MSIG.pptx` (15 slide). Speaker notes-nya sama dengan bagian 10 dokumen ini.
- Template kelompok: `M8_Participant_Final_Presentation_Template.pptx` (8 slide).
- Scorecard: `M8_Participant_Evaluation_Scorecard.xlsx`.

> **Prinsip:** *Do not only show what you built. Explain why you built it, demonstrate how it works, prove what has been validated, and identify what must improve.*
>
> **Peringatan:**
> - Angka referensi trainer (39/39 ekspektasi skenario, 107 tes lulus, praktikum 89/89 di macOS) **bukan** pencapaian peserta.
> - Jangan menampilkan `.env`, kredensial, data sensitif, atau folder `kunci/`.

## 1. Tujuan sesi

Peserta mampu:
- mengomunikasikan solusi dari masalah bisnis sampai bukti;
- mendemonstrasikan prototipe beserta perilakunya saat gagal;
- menyajikan bukti validasi (expected vs actual);
- menjelaskan nilai dan batas AI;
- menyebut kontrol governance serta celahnya;
- menerima dan memprioritaskan feedback;
- melihat jarak antara prototipe dan produksi.

## 2. Persiapan trainer (sebelum 14.45)

1. Pastikan setiap kelompok punya file lembar kerja M7 (`17_Praktikum/M7_Workshop/latihan/m7_lembar_kerja_kelompok.md`) dan bukti skenario (`15_Execution_Evidence/11_scenarios/scenario_<X>.json`). Status cepat bisa dicek dengan `python 17_Praktikum/cek.py semua`.
2. **Pilih satu rubrik** dan beri tahu peserta di slide 9:
   - **A — rubrik usulan 8 kategori** (deck + scorecard Excel); atau
   - **B — rubrik 6 kriteria di `17_Praktikum/M8_Presentasi/LAB.md`** (bobot 15/25/20/20/10/10).

   Pemetaan kedua rubrik ada di `M8_Technical_Assessment_Rubric.md` §6.
3. Konfirmasi ke MAXY apakah target ≥ 4,0 dari 5 berlaku. Target ini tidak ditemukan di materi proyek; sel C16 di sheet Weights bisa diubah.
4. Buka scorecard, isi ID kelompok, dan biarkan semua skor kosong.
5. Siapkan cadangan bukti untuk demo, yaitu screenshot di `15_Execution_Evidence/screenshots/` dan `12_application/screenshots/`.

## 3. Jadwal 90 menit

| Waktu | Kegiatan | Slide |
|---|---|---|
| 14.45–14.55 | Briefing & kriteria (10) | 1–9 |
| 14.55–15.35 | Presentasi & demo kelompok (40) | template kelompok |
| 15.35–15.55 | Pertanyaan teknis (20) | 10 |
| 15.55–16.10 | Evaluasi & feedback (15) | 11–13 |
| 16.10–16.15 | Penutup & transisi (5) | 14 |

**Opsi jadwal per jumlah kelompok** (blok presentasi + diskusi memakai 40 + 20 menit):

| Kelompok | Presentasi | Diskusi | Catatan |
|---|---|---|---|
| 4 | 10 mnt | 5 mnt | default prompt |
| 5 | 8 mnt | 4 mnt | |
| 6 | ≈ 7 mnt | 3 mnt | dekat default LAB (7 + 5) |
| 7+ | lightning 5 mnt | demo terpilih (2–3 kelompok) | semua kelompok tetap tampil |

Dengan jadwal LAB (7 menit presentasi + 5 menit diskusi = 12 menit per kelompok), 60 menit cukup untuk **5 kelompok**.

## 4. Instruksi presentasi kelompok

- Gunakan 8 slide di template. Kerangka 6 bagian di LAB juga setara.
- Mulai dari masalah bisnis, bukan daftar tools.
- Setiap klaim wajib disertai angka, path file, atau screenshot.
- Tandai komponen dengan status: diimplementasikan & dijalankan, konseptual, atau mock.
- Sebutkan mode LLM: REAL_API, OFFLINE_MOCK, atau tidak dijalankan.
- Sertakan satu skenario kegagalan.
- Pisahkan dengan jelas apa yang sudah dibangun dan apa yang masih usulan.

## 5. Panduan demonstrasi

**Urutan demo:** skenario → perilaku yang diharapkan → input → jalankan/tunjukkan → output → makna → bukti → keterbatasan.

| Langkah | Komponen | Bukti di proyek | Status referensi |
|---|---|---|---|
| Data sintetis | generator V1/V2/V3 | `02_Synthetic_Data/output/*/manifest.json` | IMPLEMENTED_AND_TESTED |
| Eksekusi pipeline | `11_End_To_End_Workshop/step20_run_end_to_end.py --scenarios <X>` | `scenario_<X>.json` | referensi 39/39 |
| Hasil DQ | gate, quarantine (agregat) | `monitoring.dq_results`; halaman Streamlit "Profiling & Data Quality" | IMPLEMENTED_AND_TESTED |
| Hasil AI | anomali, skor risiko, diagnosis LLM | halaman 7, 8, 9 Streamlit; `llm_interactions` | REAL_API dieksekusi (B/D); mock berlabel |
| Monitoring | Grafana 5 dashboard, Prometheus 10 alert rule | `15_Execution_Evidence/screenshots/` | IMPLEMENTED_AND_EXECUTED |
| Aplikasi | Streamlit 12 halaman | `12_Application/README.md`; `12_application/screenshots/` | render diuji; aksi tulis tidak dieksekusi |
| Governance | 36 pemeriksaan | `10_AI_Governance_Security/outputs/governance_check_report.json` | 36/36 |

**Yang boleh dijalankan live** (hanya langkah singkat):
- `python 11_End_To_End_Workshop/step20_run_end_to_end.py --scenarios B`
  - Di lingkungan bersih ±1,4 detik.
  - Di ringkasan skenario 138 detik, karena LLM REAL_API dengan latensi 36–135 detik per diagnosis.
- Membuka satu halaman Streamlit: `streamlit run 12_Application/app.py --server.port 8501 --server.address 127.0.0.1`.

**Yang cukup ditunjukkan dari bukti rekaman:** proses panjang seperti DAG Airflow lengkap dan dashboard Grafana.

### Rencana cadangan (kontingensi)

| Masalah | Tindakan | Catatan penilaian |
|---|---|---|
| Laptop/DB kelompok bermasalah | tampilkan `scenario_<X>.json`, screenshot, atau log | tandai **RECORDED EVIDENCE** |
| API LLM tidak tersedia | jalankan OFFLINE_MOCK dan sebut labelnya | jangan dipenalti; jangan beri kredit REAL_API |
| Airflow tidak jalan (Windows) | jalankan runner Python atau tunjukkan screenshot DAG | catat status eksekusi |
| Waktu habis | hentikan di menit batas; lanjutkan di blok diskusi | komunikasi waktu masuk kategori E8 |

## 6. Pertanyaan teknis

Lihat `M8_Technical_Discussion_Question_Bank.md` untuk pertanyaan lengkap dan arah jawaban.

- Pilih 2–3 pertanyaan per kelompok sesuai skenarionya.
- Selalu tindak lanjuti dengan "tunjukkan buktinya".

## 7. Proses penilaian

**Urutan penilaian per kelompok:**
1. Pahami pendekatan kelompok.
2. Bandingkan dengan kebutuhan.
3. Periksa bukti eksekusi.
4. Catat kekuatan dan celah.
5. Nilai penalarannya.
6. Isi skor 1–5 per kategori beserta buktinya.

**Hal yang perlu dijaga:**
- Catat pemahaman (kolom "Understanding demonstrated") **terpisah** dari status eksekusi.
- Jangan memberi skor tinggi karena tampilan aplikasi referensi.
- Jangan memberi kredit eksekusi untuk hal yang tidak dijalankan.
- Kode referensi yang tidak diubah atau dijalankan kelompok bukan kontribusi kelompok.
- Skor akhir dihitung otomatis: Σ(skor × bobot).

## 8. Proses feedback

- Gunakan empat bagian: kekuatan → celah teramati → rekomendasi → prioritas (Critical/High/Medium/Low).
- Klasifikasikan setiap poin: cacat terkonfirmasi, risiko potensial, trade-off arsitektur, atau peningkatan opsional.
- Preferensi pribadi tidak boleh disajikan sebagai cacat.
- Gunakan `M8_Project_Feedback_Template.md`. Untuk jarak ke produksi, gunakan `M8_Production_Readiness_Gap_Analysis.md`.

## 9. Batas modul

- M8 menilai dan mendiskusikan hasil. M8 tidak mengajarkan ulang M1–M6 dan tidak membangun aplikasi baru.
- Rencana aksi pribadi, post-assessment, dan prioritas implementasi dibahas di Wrap-up & Next Steps.

## 10. Penjelasan per slide (sama dengan speaker notes)

### Slide 1 — M8 — Presentation & Discussion
_Opening · 0,5 menit_

- **TUJUAN:** Membuka sesi M8 dan menetapkan ekspektasi.
- **YANG DIJELASKAN TRAINER:** M8 bukan kuliah baru dan bukan workshop membangun aplikasi. Hari ini setiap kelompok menunjukkan apa yang sudah dibangun di M7, menjelaskan alasannya, membuktikan hasilnya, lalu menerima masukan. Prinsipnya: jangan hanya menunjukkan apa yang dibangun; jelaskan mengapa, demonstrasikan cara kerjanya, buktikan apa yang sudah divalidasi, dan sebutkan apa yang harus diperbaiki.
- **INSTRUKSI FASILITASI:** Sebutkan jam selesai 16.15. Wrap-up & Next Steps adalah sesi terpisah 16.15–17.00, jadi refleksi pribadi dan rencana aksi tidak dibahas di M8.
- **DURASI:** 0,5 menit
- **TRANSISI:** Kita lihat dulu perjalanan M1 sampai M7.

### Slide 2 — From eight modules to one working prototype
_Opening · 1 menit_

- **TUJUAN:** Peserta melihat bahwa M8 merangkai semua output modul.
- **YANG DIJELASKAN TRAINER:** Setiap modul menghasilkan output yang sekarang menjadi bukti: arsitektur M1, SQL M2, checklist kualitas data M3, konsep dashboard M4, AI-enhanced workflow M5, governance checklist M6, dan lembar kerja skenario M7. Kelompok tidak membuat materi baru; mereka merangkai bukti yang sudah ada.
- **CARA MEMBACA VISUAL:** Kotak bawah menunjukkan output tiap modul. Panah berujung di Final Presentation.
- **PANDUAN EVALUASI:** Bedakan dengan tegas: angka 39/39 ekspektasi skenario dan 107 tes lulus adalah hasil IMPLEMENTASI REFERENSI trainer, bukan pencapaian peserta. Nilai kelompok hanya berdasarkan bukti kelompok itu sendiri.
- **MISKONSEPSI UMUM:** 'Karena referensi sudah 39/39, semua kelompok otomatis berhasil.' Salah — tiap kelompok menjalankan di laptop dan database masing-masing.
- **DURASI:** 1 menit
- **TRANSISI:** Apa yang diharapkan dari sesi ini?

### Slide 3 — Show it, explain it, prove it — in 90 minutes
_Opening · 1,5 menit_

- **TUJUAN:** Menetapkan standar presentasi dan jadwal.
- **YANG DIJELASKAN TRAINER:** Showing = menampilkan layar. Explaining = menjelaskan arsitektur, mekanisme, dan keputusan. Validating = membuktikan dengan data bahwa sistem berperilaku sesuai yang diharapkan. Penilaian menuntut ketiganya.
- **INSTRUKSI FASILITASI:** Tanyakan jumlah kelompok, lalu pilih baris jadwal. Tunjuk satu peserta sebagai timekeeper dengan kartu sisa 2 menit. Jika ada 7 kelompok atau lebih, pakai lightning talk 5 menit dan pilih 2–3 demo saja; pastikan setiap kelompok tetap tampil. Total tetap 90 menit.
- **TANGGUNG JAWAB PESERTA:** Siap presentasi sesuai urutan; laptop demo sudah terbuka di bukti yang akan ditunjukkan.
- **PANDUAN EVALUASI:** Bila demo live gagal, kelompok boleh memakai screenshot, log, atau scenario_<X>.json — dicatat sebagai 'recorded evidence', bukan 'live execution'. Jangan memotong nilai hanya karena layanan eksternal opsional (misalnya API LLM) tidak tersedia, tetapi jangan memberi kredit eksekusi untuk hal yang tidak dijalankan.
- **DURASI:** 1,5 menit
- **TRANSISI:** Struktur presentasi setiap kelompok.

### Slide 4 — Eight slides, one storyline: problem to improvement
_Participant Presentation · 2 menit_

- **TUJUAN:** Kelompok tahu persis apa yang harus disajikan.
- **YANG DIJELASKAN TRAINER:** Mulai dari masalah bisnis, bukan daftar teknologi. Slide 2 menandai komponen yang benar-benar diimplementasikan dan yang hanya konseptual (misalnya Cloud Composer). Slide 4 wajib membedakan eksekusi nyata, bukti referensi, dan penjelasan konseptual, serta mode LLM REAL_API vs OFFLINE_MOCK. Slide 7 berisi tabel expected vs actual. Slide 8 memisahkan yang sudah dibangun dan yang hanya usulan.
- **INSTRUKSI FASILITASI:** Template 8 slide disediakan; kerangka 6 bagian di LAB.md juga boleh dipakai (setara, slide 3 dan 5 digabung).
- **TANGGUNG JAWAB PESERTA:** Mengisi template dengan bukti dari folder latihan masing-masing; menghapus semua placeholder.
- **MISKONSEPSI UMUM:** 'Lebih banyak tools = lebih bagus.' Penilaian tidak menghitung jumlah teknologi.
- **DURASI:** 2 menit
- **TRANSISI:** Bagaimana melakukan demo yang efektif.

### Slide 5 — Demonstrate behaviour, not navigation
_Participant Presentation · 1,5 menit_

- **TUJUAN:** Demo kelompok fokus pada perilaku sistem dan maknanya.
- **YANG DIJELASKAN TRAINER:** Delapan langkah demo: skenario bisnis, perilaku yang diharapkan, input, jalankan atau tunjukkan workflow terverifikasi, output, makna output, bukti validasi, keterbatasan. Jangan menghabiskan waktu menelusuri kode. Jangan menjalankan ulang pipeline panjang saat presentasi. Contoh live yang aman: `python 11_End_To_End_Workshop/step20_run_end_to_end.py --scenarios B` (di referensi trainer sekitar 1–2 detik pada lingkungan bersih, bisa lebih lama dengan LLM REAL_API) atau membuka satu halaman Streamlit.
- **CARA MEMBACA VISUAL:** Tiga screenshot adalah bukti REFERENSI dari proyek trainer: grid DAG msig_04_main_ai_pipeline di Airflow, dashboard Grafana pipeline overview, dan halaman Pipeline & Rekonsiliasi di Streamlit. Gunakan untuk menunjukkan seperti apa bukti yang baik; jangan dianggap hasil kelompok.
- **TANGGUNG JAWAB PESERTA:** Menyiapkan satu demo normal dan satu demo kegagalan (misalnya skenario B feed klaim rusak atau D kegagalan teknis).
- **PANDUAN EVALUASI:** Kelompok yang menjelaskan perilaku saat gagal (deteksi, bukti, kebijakan, lanjut/berhenti, pemulihan) menunjukkan pemahaman lebih dalam daripada yang hanya menunjukkan run sukses.
- **MISKONSEPSI UMUM:** 'Dashboard yang menarik = sistem yang benar.' Dashboard hanya menampilkan; validasi memerlukan expected vs actual.
- **DURASI:** 1,5 menit
- **TRANSISI:** Bagaimana menjelaskan peran AI.

### Slide 6 — Explain why AI is there — and when it is not needed
_Participant Presentation · 1 menit_

- **TUJUAN:** Kelompok menilai AI secara jujur, bukan sebagai hiasan.
- **YANG DIJELASKAN TRAINER:** DETECT mencari pola tidak biasa yang tidak tertangkap aturan tetap; outputnya skor anomali dan keputusannya investigasi. Fakta penting dari proyek: pada test window, baseline statistik robust seasonal mengalahkan Isolation Forest (F1 0,889 vs 0,333) — pelajaran bahwa statistik yang tepat bisa cukup. ENRICH menghasilkan skor risiko klaim yang hanya bersifat advisory (ROC-AUC sekitar 0,67, data sintetis). DIAGNOSE memakai LLM untuk hipotesis akar masalah dari konteks tersanitasi; mode REAL_API dan OFFLINE_MOCK harus disebutkan; latensi 36–135 detik sehingga tidak cocok untuk jalur sinkron kritis.
- **PANDUAN EVALUASI:** Jangan memberi nilai lebih karena kelompok memakai lebih banyak model. Nilai lebih untuk kelompok yang tahu kapan AI tidak perlu dan yang menunjukkan contoh AI keliru beserta kontrolnya.
- **PERTANYAAN DISKUSI & ARAH JAWABAN:** 'Kapan Anda TIDAK memakai AI?' Arah jawaban: bila aturan deterministik sudah menangkap masalah (misalnya klaim negatif), bila data sedikit atau label tidak ada, bila keputusan harus dapat dijelaskan penuh, atau bila latensi LLM tidak dapat diterima.
- **MISKONSEPSI UMUM:** 'Mock membuktikan integrasi LLM.' Mock hanya menguji alur dan harus diberi label.
- **DURASI:** 1 menit
- **TRANSISI:** Dari klaim ke bukti.

### Slide 7 — A claim becomes a conclusion only through a test and evidence
_Validation & Evaluation · 1,5 menit_

- **TUJUAN:** Peserta membedakan klaim, observasi, hasil uji, bukti, dan kesimpulan tervalidasi.
- **YANG DIJELASKAN TRAINER:** Klaim adalah pernyataan. Observasi adalah apa yang terlihat. Hasil uji adalah perbandingan dengan ekspektasi. Bukti adalah artefak yang dapat diperiksa ulang (JSON skenario, log, tabel monitoring). Kesimpulan tervalidasi dibatasi pada skenario yang diuji. Satu uji yang lulus tidak membuktikan kebenaran untuk semua kemungkinan.
- **CARA MEMBACA VISUAL:** Baris referensi pada matriks adalah hasil trainer (skenario B 9/9); baris kelompok kosong dan diisi saat presentasi.
- **PANDUAN EVALUASI:** Uji yang gagal tetapi dilaporkan jujur dengan analisis penyebab dan tindakan korektif layak dinilai baik pada kategori validasi. Laporan 'lulus' tanpa bukti dinilai rendah.
- **PERTANYAAN DISKUSI & ARAH JAWABAN:** 'Apa bukti bahwa rerun tidak menggandakan data?' Arah jawaban: run ulang memuat 0 baris baru, watermark tidak maju saat publish gagal (skenario D), rekonsiliasi PASS.
- **DURASI:** 1,5 menit
- **TRANSISI:** Kerangka penilaian.

### Slide 8 — Eight areas: value, correctness, AI, reliability, governance
_Validation & Evaluation · 0,5 menit_

- **TUJUAN:** Peserta tahu apa yang dinilai.
- **YANG DIJELASKAN TRAINER:** Penilaian mencakup seluruh siklus: nilai bisnis, arsitektur, SQL dan kualitas data, AI, reliabilitas, governance, bukti prototipe, dan komunikasi. Penampilan visual atau jumlah teknologi tidak menjadi kriteria.
- **PANDUAN EVALUASI:** Detail deskriptor per kategori ada di M8_Technical_Assessment_Rubric.md. Kerangka ini usulan instruksional; prinsip eksternal (NIST AI RMF, ML Test Score) hanya mendukung gagasan validasi dan akuntabilitas, bukan bobotnya.
- **DURASI:** 0,5 menit
- **TRANSISI:** Bobot dan perhitungan skor.

### Slide 9 — Weighted score out of 5 — proposed rubric
_Validation & Evaluation · 0,5 menit_

- **TUJUAN:** Penilaian transparan dan dapat dihitung ulang.
- **YANG DIJELASKAN TRAINER:** Skor akhir = jumlah (skor kategori × bobot). Contoh ilustratif menghasilkan 4,30 dari 5. Angka ini contoh, bukan nilai peserta mana pun. Bobot adalah usulan instruksional dari master prompt M8, bukan dari framework eksternal.
- **INSTRUKSI FASILITASI:** Sebelum sesi, putuskan satu rubrik: rubrik 8 kategori ini (scorecard Excel tersedia) atau rubrik 6 kriteria di LAB.md (bobot 15/25/20/20/10/10). Pemetaan keduanya ada di dokumen rubrik. Target minimal 4,0 hanya dipakai bila dikonfirmasi silabus resmi MAXY — tidak ditemukan di materi proyek.
- **PANDUAN EVALUASI:** Isi scorecard saat presentasi; skor tetap kosong sampai penilaian nyata. Catat pemahaman dan status eksekusi secara terpisah. Jangan memberi skor tinggi hanya karena aplikasi referensi terlihat bagus.
- **DURASI:** 0,5 menit (lalu 40 menit presentasi kelompok)
- **TRANSISI:** Mulai presentasi kelompok. Setelah semua tampil, kita masuk sesi pertanyaan teknis.

### Slide 10 — Questions that test engineering reasoning, not memory
_Discussion · 20 menit_

- **TUJUAN:** Menguji penalaran teknis, bukan hafalan istilah atau sintaks.
- **YANG DIJELASKAN TRAINER:** Pilih 2–3 pertanyaan per kelompok sesuai skenario mereka. Selalu lanjutkan dengan 'tunjukkan buktinya'.
- **PANDUAN EVALUASI:** Catat kualitas jawaban di kolom catatan scorecard (kategori terkait), bukan skor terpisah.
- **PERTANYAAN DISKUSI & ARAH JAWABAN:** Arah jawaban singkat: (1) Staging memisahkan data mentah dari hasil transformasi, memungkinkan validasi dan quarantine sebelum publish. (2) Rerun aman karena composite watermark dan idempotency: watermark hanya maju setelah publish sukses; rerun memuat 0 baris. (3) Verifikasi SQL AI: uji dengan data, cek grain (satu baris per klaim/polis), bandingkan jumlah dengan rekonsiliasi; join one-to-many yang salah agregasi menggandakan nilai. (4) Rule kritis gagal → gate FAIL → batch BLOCKED, quarantine, insiden. (5) Anomali ≠ data salah: lonjakan bisa nyata (kampanye); perlu investigasi. (6) DETECT memakai ML karena pola volume bervariasi; tetapi baseline statistik di proyek lebih baik — jawaban jujur bernilai. (7) LLM untuk DIAGNOSE karena merangkum konteks teks tidak terstruktur; output advisory, divalidasi, direview. (8) AI gagal → kebijakan: DETECT jatuh ke detektor statistik; LLM fallback berlabel; skor invalid → tidak publish. (9) Prometheus menyimpan dan mengevaluasi metrik/alert; Grafana memvisualisasikan. (10) Jangan pernah ke prompt: kredensial, NIK, email, telepon, diagnosis, nomor rekening. (11) Residual: login aplikasi owner/admin, tidak ada RLS, .env bukan vault. (12) Skala 100×: partisi, inkremental, warehouse kolumnar, worker terdistribusi; near-real-time: CDC/stream (di proyek Kafka/Debezium belum dieksekusi). (13) Composer: DAG perlu adaptasi (secret backend, path, dependency, IAM).
- **CATATAN FEEDBACK:** Jika kelompok tidak tahu, ubah menjadi pertanyaan untuk kelompok lain atau jadikan rekomendasi perbaikan — bukan penalti berat.
- **DURASI:** 20 menit (diskusi lintas kelompok)
- **TRANSISI:** Mengubah jawaban dan temuan menjadi feedback yang bisa ditindaklanjuti.

### Slide 11 — Feedback that is specific, evidenced and prioritised
_Feedback · 5 menit_

- **TUJUAN:** Feedback berguna untuk perbaikan nyata.
- **YANG DIJELASKAN TRAINER:** Mulai dari kekuatan yang spesifik, lalu celah yang teramati beserta buktinya, rekomendasi yang konkret, dan prioritas. Bedakan cacat terkonfirmasi, risiko potensial, trade-off arsitektur, dan peningkatan opsional.
- **INSTRUKSI FASILITASI:** Contoh baris: Area AI · Observasi: hipotesis LLM diterima tanpa verifikasi · Bukti: lembar kerja M7 tidak berisi pengecekan run history · Rekomendasi: tandai fakta vs hipotesis dan verifikasi terhadap dq_results · Prioritas: High (potential risk).
- **CATATAN FEEDBACK:** Jangan menyajikan preferensi pribadi (misalnya 'saya lebih suka dbt') sebagai cacat. Sebut sebagai trade-off atau opsi.
- **DURASI:** 5 menit (± 2–3 menit feedback per kelompok dalam blok 15 menit)
- **TRANSISI:** Seberapa jauh prototipe ini dari produksi?

### Slide 12 — A working prototype is not a production system
_Feedback · 5 menit_

- **TUJUAN:** Peserta paham jarak antara prototipe edukatif dan sistem produksi.
- **YANG DIJELASKAN TRAINER:** Prototipe membuktikan konsep pada data sintetis dan skala terbatas. Kebutuhan produksi bergantung pada kekritisan bisnis, kewajiban regulasi, risiko, skala, dan standar organisasi — tidak semua sistem butuh kontrol yang sama. Celah nyata dari proyek ditampilkan apa adanya.
- **PANDUAN EVALUASI:** Kelompok yang menyebut celah produksi secara spesifik dan realistis menunjukkan kematangan. Jangan menganggap dokumen gap analysis sebagai sertifikasi kesiapan produksi.
- **PERTANYAAN DISKUSI & ARAH JAWABAN:** 'Komponen mana yang butuh high availability?' Arah jawaban: database warehouse, scheduler/orkestrator, metadata DB Airflow, monitoring/alerting; LLM bukan jalur kritis karena advisory.
- **DURASI:** 5 menit
- **TRANSISI:** Peluang penerapan di organisasi.

### Slide 13 — Opportunities: start from the problem, not the model
_Feedback · 5 menit_

- **TUJUAN:** Menghubungkan hasil pelatihan ke peluang nyata secara kritis.
- **YANG DIJELASKAN TRAINER:** Semua contoh bersifat hipotetis; kita tidak mengasumsikan sistem, prioritas, atau masalah internal MSIG. Setiap ide disaring dengan tujuh pertanyaan, terutama 'apakah AI benar-benar perlu?'. Banyak masalah cukup diselesaikan dengan aturan atau SQL yang baik.
- **INSTRUKSI FASILITASI:** Batasi 5 menit. Rencana aksi pribadi dan prioritas implementasi dibahas di Wrap-up & Next Steps (16.15–17.00), bukan di sini.
- **PERTANYAAN DISKUSI & ARAH JAWABAN:** 'Di mana Anda TIDAK akan memakai AI?' (pertanyaan pemantik LAB). Arah jawaban: keputusan yang butuh kepastian penuh, aturan bisnis yang jelas, data yang tidak tersedia atau tidak boleh dipakai.
- **DURASI:** 5 menit
- **TRANSISI:** Ringkasan dan transisi ke Wrap-up.

### Slide 14 — Final Presentation delivered — and what improves next
_Close · 5 menit_

- **TUJUAN:** Menutup M8 dan menyerahkan ke sesi Wrap-up.
- **YANG DIJELASKAN TRAINER:** Rangkum: kelompok telah menjelaskan masalah, mendemonstrasikan solusi, membuktikan hasil, menerima evaluasi, mendiskusikan keputusan, dan menyusun perbaikan. Output resmi M8 — Final Presentation — terkumpul.
- **INSTRUKSI FASILITASI:** Kumpulkan file presentasi kelompok dan scorecard. Jangan memulai refleksi pribadi atau rencana aksi — itu milik sesi Wrap-up & Next Steps pukul 16.15.
- **DURASI:** 5 menit
- **TRANSISI:** Masuk ke sesi terpisah Wrap-up & Next Steps (16.15–17.00).

### Slide 15 — References
_References · 0 menit_

- **TUJUAN:** Daftar rujukan.
- **YANG DIJELASKAN TRAINER:** Rujukan eksternal hanya mendukung prinsip evaluasi (validasi, kualitas, akuntabilitas). Bobot rubrik adalah usulan instruksional.
- **DURASI:** 0 menit (opsional)
- **TRANSISI:** Akhir deck.
