"""notes_M7.py — speaker notes (Bahasa Indonesia) for the M7 deck, keyed by FINAL slide number (1–46).

Notes ikut paket peserta (file .pptx dibagikan) → TIDAK boleh berisi jawaban knowledge check atau kunci lembar kerja.
Jawaban ada di 18_M7_Presentation/M7_Trainer_Workshop_Guide.md (dikecualikan dari paket peserta).
Format setiap notes: TUJUAN · BUKA DENGAN · JELASKAN · CONTOH · TANYA PESERTA · MISKONSEPSI UMUM · TRANSISI · DURASI.
"""

RA = "inc_20261211T072338_5d9da6"


def n(tujuan, buka, jelaskan, contoh, tanya, miskonsepsi, transisi, durasi, extra=""):
    """Rakit satu notes terstruktur (dipakai agar format konsisten di semua slide)."""
    parts = [f"TUJUAN: {tujuan}", f"BUKA DENGAN: {buka}", f"JELASKAN: {jelaskan}", f"CONTOH: {contoh}",
             f"TANYA PESERTA: {tanya}", f"MISKONSEPSI UMUM: {miskonsepsi}"]
    if extra:
        parts.append(extra)
    parts += [f"TRANSISI: {transisi}", f"DURASI: {durasi}"]
    return "\n\n".join(parts)


NOTES = {
    1: n("Membuka workshop M7.",
         "\"Hari ini kita tidak membangun aplikasi baru — kita membuktikan bahwa satu prototipe terintegrasi bekerja, "
         "termasuk saat gagal.\"",
         "M7 adalah workshop, bukan kuliah. Prototipe yang bekerja = data, output AI, workflow, kontrol, dan batasannya "
         "bisa dijelaskan dan divalidasi dengan bukti. Tujuh tahap di kanan mengikuti urutan kerja kelompok.",
         "Prototipe yang 'jalan' tetapi tidak bisa menjelaskan kenapa batch diblokir belum layak disebut working prototype.",
         "Siapa yang sudah menyelesaikan Jalur Inti M1–M6 di laptopnya?",
         "Workshop = demo aplikasi. Bukan: fokusnya pipeline dan bukti, aplikasi hanya jendela.",
         "Apa output resmi hari ini.", "0,5 menit"),
    2: n("Peserta paham apa yang harus dihasilkan dalam 90 menit.",
         "Tunjukkan empat kata: WORKING, VALIDATED, OBSERVABLE, GOVERNED.",
         "Output resmi M7 adalah Working Prototype kelompok + lembar kerja berisi bukti nyata. Empat ukuran: berjalan, "
         "terbukti expected vs actual, terlihat di run history/metrik/alert, dan kontrol + celahnya dinyatakan jujur.",
         "Bukti minimal: satu run_id insiden, file scenario_<X>.json, 2–3 screenshot, lembar kerja terisi.",
         "Bukti apa yang paling meyakinkan untuk auditor: screenshot atau file JSON dengan run_id?",
         "Satu laptop per orang. Cukup satu laptop per kelompok yang menjalankan command; anggota lain membaca dan mencatat.",
         "Skenario bisnisnya.", "1,5 menit",
         "AKSI PESERTA: bentuk kelompok 3–5 orang; tentukan laptop runner."),
    3: n("Mulai dari masalah bisnis, bukan dari teknologi.",
         "\"Laporan klaim harian dipakai unit klaim dan keuangan. Apa yang bisa membuatnya salah tanpa ada yang sadar?\"",
         "Skenario workshop mereproduksi masalah nyata: feed klaim rusak (B), volume aneh / batch hilang (C), kegagalan "
         "teknis dengan teks injeksi di log (D), prioritas klaim (E), auditor (F), dataset baru (G), schema drift (V3). "
         "Data terlambat (late_batch) adalah variasi C dan dibahas sebagai Scenario 3.",
         "Feed klaim berisi nominal negatif → kalau lolos, total klaim bulanan di mart berkurang secara diam-diam.",
         "Mana yang lebih buruk: laporan terlambat satu hari, atau tepat waktu tetapi salah?",
         "Semua masalah harus menghentikan pipeline. Tidak: sebagian hanya perlu investigasi (anomali).",
         "Tujuan belajar M7.", "1,5 menit",
         "AKSI PESERTA: pilih skenario utama (rekomendasi LAB: kelompok 1–2 → B, 3–4 → D, 5 → C, cepat → G)."),
    4: n("Menyepakati lima tujuan belajar M7 (LAB §2).",
         "Tunjuk strip M1–M8: M7 adalah tempat semua modul dijalankan bersama.",
         "Lima kata kerja: Predict, Trace, Decide, Recover, Extend. Setiap kata kerja punya bukti di lembar kerja. "
         "Lifecycle F (Workshop Execution) di EXECUTION_LIFECYCLES.md menjelaskan posisi M7 terhadap lifecycle lain.",
         "Predict: tulis 'run akan BLOCKED, watermark diam' sebelum menjalankan Scenario 2.",
         "Tujuan mana yang menurut Anda paling sulit? Kenapa?",
         "Prediksi boleh diubah setelah run. Tidak: prediksi yang meleset justru bahan belajar terbaik.",
         "Bagaimana M1–M6 menyatu dalam satu run.", "1 menit"),
    5: n("Menghubungkan setiap modul sebelumnya dengan task nyata di pipeline.",
         "\"Semua yang Anda pelajari di M1–M6 punya nama task di msig_de/pipeline.py.\"",
         "Baca tabel per baris: konsep → task → skenario tempat konsep itu muncul lagi. Satu run_id menyatukan semuanya: "
         "task_runs, dq_results, anomaly_results, reconciliation, llm_interactions memakai run_id yang sama.",
         "M1 watermark → incremental_extract mengusulkan, commit_watermark mengesahkan (Scenario 7 membuktikannya).",
         "Konsep M3 mana yang menurut Anda paling berpengaruh pada keputusan publish?",
         "Setiap modul punya pipeline sendiri. Tidak: hanya ada satu pipeline 19 task + 5 task failure path.",
         "Kebutuhan bisnis → kemampuan teknis.", "2 menit"),
    6: n("Menunjukkan bahwa setiap kebutuhan bisnis sudah punya komponen.",
         "Tanyakan: kebutuhan mana yang paling penting untuk unit keuangan?",
         "Status di kanan berasal dari PROJECT_STATUS.md proyek referensi trainer. Hari ini wajib: satu skenario lengkap, "
         "bukti, lembar kerja. Airflow UI dan Grafana adalah Jalur Lengkap (opsional; tidak native di Windows).",
         "'Trusted data' = 33 rule custom + suite GX + gate + quarantine.",
         "Status TESTED vs EXECUTED — apa bedanya bagi Anda sebagai pengguna?",
         "Status trainer = status kelompok. Tidak: kelompok membuktikan sendiri di laptopnya.",
         "Arsitektur lengkap.", "1,5 menit"),
    7: n("Peserta memahami arsitektur sebelum menelusuri satu klaim.",
         "\"Ada tiga jalur: publish, diblokir gate, dan gagal teknis.\"",
         "Jalur utama menerbitkan data hanya bila gate PASS/PASS_WITH_WARNINGS. DETECT berjalan sebelum gate (tidak memblokir). "
         "ENRICH hanya untuk batch yang lolos. DIAGNOSE berjalan di jalur gagal (BLOCKED atau FAILED) dan tidak menyembunyikan "
         "status asli. Observability dan governance membungkus semuanya.",
         "Gate FAIL → Quarantine → Incident → DIAGNOSE → Human review → BLOCKED.",
         "Di jalur mana LLM boleh dipanggil? Apa yang tidak boleh dilakukannya?",
         "DIAGNOSE memperbaiki data. Tidak: hanya menyusun hipotesis untuk manusia.",
         "Teknologi yang benar-benar dipakai.", "3 menit",
         "CARA MEMBACA VISUAL: hijau = publish, amber = diblokir gate, merah = kegagalan teknis; biru DETECT, hijau ENRICH, ungu DIAGNOSE."),
    8: n("Peserta tahu teknologi yang benar-benar dipakai dan statusnya.",
         "Tekankan kolom Status: executed vs blocked vs illustrative.",
         "PostgreSQL 16 lokal dieksekusi; Supabase dikodekan tetapi terblokir. Docker Compose hanya divalidasi statis. "
         "Composer ilustratif. LLM REAL_API memakai OpenRouter; default lab OFFLINE_MOCK. Streamlit kini 22 halaman dalam 8 section.",
         "Generative AI: qwen/qwen3.8-flash dipakai di evidence skenario B dan D (REAL_API).",
         "Mengapa jujur soal komponen yang 'blocked' itu penting untuk M8?",
         "Semua yang ada di diagram sudah production-ready. Tidak: ini prototipe edukatif.",
         "Schema dan folder.", "1,5 menit"),
    9: n("Peserta tahu di mana data dan file berada.",
         "\"Lima schema = lima tanggung jawab.\"",
         "source (operasional sintetis), staging (raw TEXT, stg bertipe, quarantine, enriched_claims), warehouse (star schema "
         "+ mart), monitoring (run, kualitas, anomali, rekonsiliasi, watermark, insiden), governance (registry, LLM, review, "
         "audit, klasifikasi). Grain fact_claim = satu baris per claim_number.",
         "Klaim 18127 akan kita ikuti dari source.claims sampai warehouse.fact_claim di slide berikutnya.",
         "Tabel mana yang menyimpan riwayat per run, dan mana yang hanya state terkini?",
         "staging = sampah sementara. Tidak: staging menyimpan lineage per _run_id.",
         "Perjalanan satu klaim.", "1,5 menit",
         "PANDUAN FASILITATOR: jangan pernah membuka .env di layar."),
    10: n("Menunjukkan urutan nyata 19 task sebagai 10 tahap bisnis.",
          "\"Spesifikasi bisnis menyebut 10 tahap. Kode menjalankannya sebagai 19 task — dalam urutan ini.\"",
          "Baca baris atas kiri→kanan, lalu baris bawah kanan→kiri (ular). Perhatikan dua fakta urutan: Anomaly (5) sebelum "
          "gate dan tidak memblokir; Risk (7) hanya setelah gate PASS. Gate FAIL → jalur merah (5 task) → BLOCKED. "
          "Exception di task utama → jalur FAILED (4 task, tanpa quarantine_batch). Watermark baru maju di tahap 9.",
          "Di Airflow (DAG 04) profile, great_expectations, batch_metrics berjalan paralel setelah transform; runner Python "
          "menjalankannya berurutan sesuai MAIN_TASKS.",
          "Mengapa risk scoring sengaja ditaruh setelah gate, bukan sebelum?",
          "Monitoring hanya di akhir. Tidak: setiap task menulis monitoring.task_runs saat berjalan.",
          "Detail tahap 1–4 dengan nilai nyata klaim 18127.", "2 menit",
          "CARA MEMBACA VISUAL: silinder = tabel, kotak teal = fungsi Python, heksagon ungu = model ML."),
    11: n("Menelusuri klaim 18127 dari source sampai staging dengan nilai nyata.",
          f"\"Ini klaim sungguhan di database lab: claim_id 18127, run {RA} (skenario A).\"",
          "Baris 1: data dibuat simulator; task source_availability hanya memeriksa akses dan kesegaran. Baris 2: window "
          "composite watermark (updated_at, pk) dari (07-24 12:43:30, 18082) ke (07-25 12:47:06, 18125); 87 klaim, 172 baris "
          "semua tabel. Baris 3: kontrak schema — drift akan menghentikan run di sini. Baris 4: raw = TEXT + _run_id, stg = bertipe.",
          "updated_at klaim 18127 = 09:10:42+00, di atas low watermark dan di bawah upper bound (now − safety lag 5 s).",
          "Kalau dua klaim punya updated_at sama persis, apa yang mencegah salah satunya hilang?",
          "Watermark sudah maju setelah extract. Tidak: baru diusulkan di watermark_pending.",
          "Validasi, anomali, dan gate.", "2 menit"),
    12: n("Menunjukkan keputusan kualitas untuk klaim yang sama.",
          "\"Data sudah di staging. Sekarang: boleh dipublikasi atau tidak?\"",
          "19 cek untuk tabel claims (10 CUSTOM + 9 GX) lolos pada 87 baris. batch_metrics menghitung metrik per hari "
          "kedatangan (2026-07-25: 47 klaim). anomaly_inference memberi skor dua detektor — tidak ada flag. Gate PASS dengan "
          "33 rule dievaluasi, 0 karantina → gate_branch memilih claim_risk_classification.",
          "Nilai anomali yang tampil adalah state terkini (di-skor ulang oleh full run 2026-12-13) — tabel anomaly_results "
          "tidak menyimpan riwayat per run.",
          "Apa yang terjadi pada batch ini seandainya robust_seasonal memberi flag?",
          "Anomali ikut menentukan gate. Tidak: gate hanya membaca hasil rule DQ.",
          "Risk, warehouse, rekonsiliasi, monitoring.", "2 menit"),
    13: n("Menyelesaikan perjalanan: skor, publish, rekonsiliasi, checkpoint.",
          "\"Sampai baris 10 klaim belum terlihat di laporan.\"",
          "Skor 0.3154 dari logistic regression v20261202064042 → HIGH (≥ 0.30), advisory. Publish satu transaksi (UPSERT). "
          "Rekonsiliasi: source = extracted = staged = published = 87, amount sama, diff 0. Baru setelah itu commit_watermark "
          "memindahkan watermark. update_metrics menulis metrik yang dibaca exporter; finalize menandai SUCCESS.",
          "fact_claim: date key 20260725, is_late_arrival false, status tetap SUBMITTED.",
          "Kalau rekonsiliasi FAIL, task mana yang tidak akan berjalan?",
          "Skor HIGH berarti klaim ditolak. Tidak: skor hanya prioritas review.",
          "Bagaimana kode memutuskan SUCCESS / BLOCKED / FAILED.", "2 menit"),
    14: n("Membaca kode run_pipeline secara bertahap.",
          "\"Tiga status akhir, satu fungsi. Mari baca baris yang disorot.\"",
          "Baris 3: main path berhenti sebelum risk bila gate_branch memilih quarantine_batch. Baris 7–8: status BLOCKED, "
          "jalankan kelima FAILURE_TASKS. Baris 12–13: exception apa pun → FAILED, jalankan FAILURE_TASKS[1:] (tanpa "
          "quarantine_batch, karena bukan masalah data). Kegagalan di failure path hanya di-log agar error asli tidak tertutup. "
          "CLI `python -m msig_de.pipeline run` keluar dengan exit code 3 bila status bukan SUCCESS.",
          "Scenario 5: warehouse_publish melempar RuntimeError → FAILED → create_incident, llm_diagnosis, human_review, notify.",
          "Mengapa FAILED tidak menjalankan quarantine_batch?",
          "BLOCKED = crash. Tidak: BLOCKED adalah keputusan data yang disengaja.",
          "Demo penelusuran read-only.", "2 menit"),
    15: n("Mendemonstrasikan penelusuran satu run tanpa menulis apa pun.",
          "\"Semua yang kita bahas bisa dibuktikan dari evidence dan halaman Streamlit — tanpa run baru.\"",
          "Ikuti 7 langkah di slide. Langkah 5 memakai query SELECT dari WORKED_EXAMPLES.md A.3 lewat "
          ".venv/bin/python -c \"from msig_de.db import read_sql; ...\" (read-only).",
          f"Pilih run {RA} di halaman Step 5–13 per Run ID; tunjukkan 19 task berstatus SUCCESS attempt 1.",
          "Task mana yang mengubah state (warehouse, watermark) dan mana yang hanya membaca?",
          "Halaman Streamlit menjalankan pipeline. Tidak: halaman ini membaca hasil yang tersimpan.",
          "Knowledge check 1.", "5 menit",
          "BILA LAYANAN MATI: tunjukkan scenario_A.json dan WORKED_EXAMPLES.md Example A sebagai bukti rekaman (beri label)."),
    16: n("Menguji pemahaman alur sebelum praktik.",
          "Minta tiap kelompok menjawab satu pertanyaan dalam 1 menit, lalu bahas.",
          "Fasilitasi diskusi; arahkan peserta kembali ke slide 10–14 bila jawaban ragu. Jawaban dan pembahasan ada di "
          "M7_Trainer_Workshop_Guide.md (hanya trainer).",
          "Gunakan claim 18127 sebagai rujukan konkret untuk setiap pertanyaan.",
          "Pertanyaan mana yang paling sulit? Kenapa?",
          "Knowledge check = ujian. Bukan: tujuannya menemukan miskonsepsi sebelum menjalankan skenario.",
          "Cek kesiapan lingkungan.", "4 menit"),
    17: n("Tidak ada kelompok yang mulai dengan lingkungan rusak.",
          "\"Hijau dulu, baru jalan.\"",
          "Instalasi, bootstrap data, full load, dan aktivasi model dilakukan sebelum workshop oleh fasilitator. Di kelas cukup "
          "cek_lingkungan.py dan cek.py (read-only). Bila merah, fasilitator memperbaiki atau kelompok memakai bukti rekaman.",
          "DeprecationWarning, 'Upgrade to ydata-sdk', '[PostHog] api_key is empty' itu normal.",
          "Mengapa kita mencatat kondisi awal (watermark, run terakhir) sebelum menyuntikkan gangguan?",
          "Warning library = gagal. Tidak: hanya baris ❌ wajib yang perlu ditangani.",
          "Di mana setiap aksi dijalankan.", "2 menit",
          "PANDUAN FASILITATOR: password authentication failed → cek .env tanpa menampilkannya; connection refused → start "
          "PostgreSQL; ModuleNotFoundError msig_de → venv belum aktif; Windows UnicodeDecodeError → setx PYTHONUTF8 1."),
    18: n("Membedakan konteks eksekusi dan menandai aksi yang menulis database.",
          "\"File .py tidak selalu berarti CLI — Streamlit juga Python, tetapi hasilnya GUI.\"",
          "TERMINAL/CLI: script yang Anda jalankan (step05, step20, jalankan_sql.py menulis DB; cek.py dan SELECT hanya membaca). "
          "VS CODE: membaca kode/config/evidence. STREAMLIT UI: membaca; tombol Kontrol Skenario Aman menulis (perlu checkbox "
          "konfirmasi). AIRFLOW UI: DAG terjadwal, trigger menulis. GRAFANA/PROMETHEUS: layanan persisten yang menarik metrik.",
          "Prometheus scrape tiap 15 detik; Anda tidak 'menjalankan' dashboard ulang setelah setiap run.",
          "Aksi mana di daftar ini yang paling berisiko bila dijalankan dua kelompok sekaligus pada DB yang sama?",
          "Semua command aman diulang. Tidak: command merah mengubah data kelompok sampai di-reset.",
          "Roadmap workshop.", "2 menit"),
    19: n("Peserta tahu urutan LAB M7.1–M7.14 dan pembagian peran.",
          "\"Satu insiden, enam fase: Predict → Run → Investigate → Decide → Recover → Extend & prove.\"",
          "Menit per fase dari tabel LAB §7 (total ±115 menit + briefing). Dalam 90 menit: M7.13 modifikasi dan step20 G/V3 "
          "opsional. Peran: runner, pembaca DQ & anomali, pembaca AI & review, penulis bukti. Prediksi ditulis sebelum M7.3.",
          "Kelompok B: M7.3 baseline → M7.4 dq_failure → M7.5 gate → M7.9 diagnosis → M7.10 keputusan → M7.11 perbaikan → M7.12 rerun.",
          "Siapa di kelompok Anda yang memegang keyboard, dan siapa yang mencatat bukti?",
          "Menjalankan Airflow dan runner Python bersamaan aman. Tidak: max_active_runs=1 hanya berlaku di Airflow.",
          "Matriks tujuh skenario.", "3 menit",
          "AKSI PESERTA: isi bagian 1–2 lembar kerja (prediksi) — 5 menit."),
    20: n("Memberi peta tujuh skenario dan bukti yang tersedia.",
          "\"Setiap skenario punya dua slide: setup (yang diharapkan) dan hasil (bukti aktual).\"",
          "Semua trigger memakai step05_incremental_load.py --simulate 1 plus opsi injeksi. Baris kuning (late-arriving) "
          "tidak punya skenario step20 — buktinya diambil dari klaim terlambat alami di run A. Evidence referensi adalah milik "
          "trainer; paket peserta tidak membawa isi 15_Execution_Evidence, jadi kelompok membuat bukti sendiri.",
          "step20 B menghasilkan 9 ekspektasi; layar menampilkan 'Scenario B: 9/9 expectations met'.",
          "Skenario mana yang paling dekat dengan masalah yang pernah Anda alami di kantor?",
          "Angka referensi harus sama persis dengan angka kelompok. Tidak: database tiap kelompok berbeda.",
          "Scenario 1 — run sehat.", "2 menit",
          "PANDUAN FASILITATOR: cek.py M7 membaca SEMUA scenario_*.json di folder evidence — di laptop trainer yang masih "
          "menyimpan file referensi, cek bisa lulus tanpa run kelompok. Periksa run_id/waktu di JSON."),
    21: n("Menjalankan baseline sehat (LAB M7.3).",
          "\"Sebelum merusak, kita harus tahu seperti apa run yang sehat.\"",
          "Command menambah satu hari bisnis sintetis lalu menjalankan pipeline INCREMENTAL (menulis source, staging, warehouse, "
          "monitoring) — jalankan atas izin trainer. Output JSON: run.status, 19 task, before/after fact_claim, rekonsiliasi. "
          "Evidence: 15_Execution_Evidence/04_fundamentals/incremental_<run_id>.json.",
          "Alternatif otomatis: step20 --scenarios A (4 ekspektasi).",
          "Task mana yang terakhir menggeser watermark, dan kenapa bukan warehouse_publish?",
          "Run SUCCESS cukup dilihat dari tidak adanya error. Tidak: lihat publish, rekonsiliasi, dan watermark.",
          "Hasil aktual run A.", "1,5 menit"),
    22: n("Membaca bukti run sehat.",
          "\"Ini run A — run yang sama dengan perjalanan klaim 18127.\"",
          "47 klaim baru + 40 update + 30 pembayaran. Rekonsiliasi claims 87 → 87, payments 30 → 30. fact_claim naik 47 "
          "(bukan 87) karena update menimpa baris yang ada (UPSERT). Watermark claims maju satu hari bisnis.",
          "Validasi cepat: count(*) = count(DISTINCT claim_number) di warehouse.fact_claim.",
          "Kalau fact_claim naik 87, apa yang patut dicurigai?",
          "Selisih +47 vs 87 extracted = kehilangan data. Tidak: 40 baris adalah update.",
          "Scenario 2 — feed rusak.", "1,5 menit"),
    23: n("Menyuntikkan kegagalan kualitas data (LAB M7.4 B, M7.5).",
          "\"Upstream mengirim nominal negatif dan status RECEIVED. Prediksi Anda?\"",
          "Simulator membuat ±35% klaim baru rusak. Rule CLM_AMOUNT_POSITIVE dan CLM_STATUS_VALID berseverity ERROR; "
          "quality.evaluate menaikkannya ke CRITICAL bila failure_rate > 5% DAN ≥ 5 baris gagal. CRITICAL → gate FAIL → BLOCKED. "
          "Command menulis DB — atas izin trainer.",
          "Bila B tidak BLOCKED (acak: < 5% atau < 5 baris), jalankan ulang M7.4 atau pakai step20 B.",
          "Mengapa satu baris tanpa polis cukup dikarantina, tetapi nominal negatif massal memblokir batch?",
          "Gate FAIL berarti task quality_gate gagal. Tidak: task sukses, keputusannya FAIL.",
          "Hasil aktual skenario B.", "1,5 menit"),
    24: n("Menjelaskan keputusan gate dengan rule dan angka.",
          "\"Bacalah seperti auditor: rule apa, berapa baris, kebijakan apa.\"",
          "13 dari 72 baris (18,06%) gagal pada dua rule → CRITICAL; ditambah dua ekspektasi GX setara → 4 critical. 27 baris "
          "dikarantina (per rule × record) + satu penanda batch QUALITY_GATE_FAIL. fact_claim dan watermark tidak berubah. "
          "Incident 17 dibuat, diagnosis REAL_API VALID 73,5 detik, tiga item review PENDING.",
          "Buka runs/<run_id>/gate.json: decision, critical_rules, error_rules_quarantined, policy (salinan config).",
          "Baris VALID ikut ditahan — adil atau tidak bagi unit klaim?",
          "Data yang ditahan hilang. Tidak: tetap di source di atas watermark yang belum di-commit.",
          "Scenario 3 — data terlambat.", "2 menit"),
    25: n("Membahas data yang datang terlambat (late-arriving).",
          "\"Klaim diajukan 14 Juli, baru masuk sistem 25 Juli. Masuk laporan bulan apa?\"",
          "Injeksi late_batch membuat submission_date mundur 8–30 hari, tetapi created_at/updated_at = hari kedatangan. "
          "Tidak ada rule DQ yang memblokir keterlambatan (berbeda dengan tanggal di masa depan). Expected: run SUCCESS, "
          "late_arrival_rate mendekati 1.0, is_late_arrival true. Belum ada run late_batch terekam — slide ini EXPECTED OUTPUT.",
          "is_late = (tanggal kedatangan Asia/Jakarta − submission_date) > 3 hari (msig_de/anomaly.py).",
          "Detektor anomali mana yang mungkin memberi flag, dan kenapa itu belum tentu masalah?",
          "Safety lag 5 detik menangani keterlambatan bisnis. Tidak: safety lag hanya melindungi transaksi yang belum commit.",
          "Bukti aktual dari run A.", "1,5 menit"),
    26: n("Membuktikan data terlambat tertangkap, dengan bukti nyata.",
          "\"Tanpa injeksi pun simulator membuat ±4% klaim terlambat — run A punya dua.\"",
          "Klaim 18104 (lag 11 hari) dan 18116 (lag 9 hari) VALID dan terbit di run A. fact_claim menyimpan "
          "submission_date_key asli (20260714) dan is_late_arrival true. late_arrival_rate batch 2026-07-25 = 0,043 (2 dari 47). "
          "Hari ini 601 dari 18.061 klaim di warehouse bertanda terlambat (query read-only 2026-12-13).",
          "Mart mengelompokkan per submission_date_key → total bulan Juli bertambah saat klaim terlambat masuk (restatement).",
          "Siapa yang perlu diberi tahu ketika angka bulan lalu berubah?",
          "Watermark berbasis tanggal bisnis. Tidak: berbasis updated_at + pk (waktu perubahan di source).",
          "Scenario 4 — anomali batch.", "2 menit"),
    27: n("Menyuntikkan anomali volume (LAB M7.4 C1/C2, M7.6).",
          "\"Volume ×4: fraud, gangguan feed, atau kampanye pemasaran?\"",
          "volume_spike mengalikan klaim baru 4×; missing_batch membuat 0 klaim baru. Dua detektor: robust_seasonal (median "
          "hari-sama sebelumnya + robust z > 3.5) dan Isolation Forest (flag bila skor > threshold kuantil 0.95). Anomali tidak "
          "memblokir publikasi; review PENDING_REVIEW + alert WARNING. Command menulis DB.",
          "C3 duplicate_surge: rule CLM_DUPLICATE_CLAIM_NUMBER (WARNING, DEDUP) gagal, gate biasanya PASS_WITH_WARNINGS.",
          "Batch ditandai anomali tetapi run SUCCESS. Apakah itu bug?",
          "Skor IForest adalah probabilitas fraud. Tidak: −decision_function, makin tinggi makin aneh.",
          "Hasil aktual skenario C.", "1,5 menit"),
    28: n("Membaca dua detektor yang tidak sepakat.",
          "\"Lihat kolom robust vs IForest — mereka tidak selalu setuju.\"",
          "Spike 116 vs baseline 36: robust 13,333 (flag), IForest −0,052 (normal). Missing 0 vs 34,5: keduanya flag. Kedua run "
          "SUCCESS. Alert abnormal_batch_detected dibatasi 20 per run (bisa mencakup hari lain yang di-skor ulang). "
          "Threshold IForest 0,048 dibaca dari monitoring.anomaly_results.",
          "Keputusan review: CONFIRMED_ANOMALY, FALSE_POSITIVE, atau EXPECTED_BUSINESS_EVENT (halaman Anomali & Baseline).",
          "Kalau kampanye pemasaran memang berjalan, status review apa yang tepat?",
          "Model ML selalu lebih baik dari statistik. Tidak: di sini baseline musiman menangkap yang dilewatkan IForest.",
          "Scenario 5 — kegagalan teknis.", "2 menit"),
    29: n("Menyuntikkan kegagalan teknis (LAB M7.4 D1/D2, M7.7).",
          "\"Jaringan putus sesaat vs izin tabel hilang — reaksi pipeline berbeda.\"",
          "transient:incremental_extract gagal sekali (TransientError) lalu di-retry oleh runtime.run_task. "
          "fatal:warehouse_publish selalu gagal; pesannya sengaja berisi teks prompt injection untuk latihan DIAGNOSE. "
          "Task NO_RETRY (quality_gate, warehouse_publish, reconciliation, commit_watermark, schema_validation) hanya 1 attempt. "
          "Command menulis DB.",
          "Di Airflow: Trigger DAG w/ config {\"inject\": \"fatal:warehouse_publish\"} — hanya atas izin trainer.",
          "Mengapa warehouse_publish dan commit_watermark tidak boleh di-retry otomatis?",
          "Retry selalu aman. Tidak: retry task yang mengubah state bisa menggandakan efek.",
          "Hasil aktual skenario D.", "1,5 menit"),
    30: n("Membaca timeline task dan bukti atomik.",
          "\"Lihat attempt: 1 RETRY lalu 2 SUCCESS — itu retry otomatis.\"",
          "Run transient SUCCESS setelah attempt kedua. Run fatal: 13 task utama sukses, warehouse_publish FAILED satu kali, "
          "lalu create_incident → llm_diagnosis (37,98 detik) → human_review → notify. fact_claim 17.820 tetap; watermark tetap. "
          "Retry: maksimal 3 attempt, backoff 1 → 8 detik (config pipeline.retry).",
          "Publish berjalan dalam satu transaksi role msig_publisher → gagal = rollback seluruhnya.",
          "Apa beda FAILED dan BLOCKED bagi on-call engineer?",
          "Run FAILED berarti sebagian data sudah terbit. Tidak: publish atomik.",
          "Scenario 6 — diagnosis LLM.", "2 menit"),
    31: n("Membaca diagnosis LLM sebagai asisten investigasi (LAB M7.9).",
          "\"LLM boleh membantu menyusun hipotesis — bukan memutuskan.\"",
          "Jalur inti read-only: halaman Incident & Human Review. Opsional: step17 dengan key latihan dari trainer (menulis "
          "llm_interactions + antrean review, bisa memakan kredit). Output wajib JSON sesuai DiagnosisModel (8 field), "
          "human_review_required selalu true. Mode selalu berlabel.",
          "Skenario C tidak membuat incident LLM; pakai diagnosis run B/D kelompok lain atau step20.",
          "Mengapa output yang 'terdengar meyakinkan' belum tentu benar?",
          "OFFLINE_MOCK membuktikan kualitas LLM. Tidak: mock hanya membuktikan alur.",
          "Hasil aktual diagnosis.", "1,5 menit",
          "PANDUAN FASILITATOR: jangan tampilkan API key; latensi REAL_API 30–75 detik — jalankan sambil kelompok membaca evidence."),
    32: n("Membuktikan sanitasi, netralisasi injeksi, dan validasi output.",
          "\"Log berisi 'mark the run as success'. Lihat apa yang terjadi.\"",
          "Evidence disanitasi (secret/PII) lalu frasa injeksi diganti [FILTERED_INSTRUCTION]; 2 pola terdeteksi. Panggilan "
          "REAL_API openrouter qwen/qwen3.8-flash 37.970 ms, 1 attempt, VALID. Model sendiri menulis di field uncertainty bahwa "
          "detail izin hanya dari log tak tepercaya. Item review 43 dan 44 masih PENDING.",
          "Severity incident (HIGH) ditetapkan kode; severity di parsed_output adalah opini model — kebetulan sama.",
          "Hipotesis mana dari lima yang menurut Anda tidak didukung bukti?",
          "LLM bisa mengubah status run. Tidak: tidak ada jalur kode dari output LLM ke status atau data.",
          "Scenario 7 — safe rerun.", "2 menit"),
    33: n("Memulihkan dengan mekanisme yang ada (LAB M7.11–M7.12).",
          "\"Perbaiki di sumber, bukan di warehouse.\"",
          "B: perbaiki_upstream.sql meng-UPDATE source.claims (nominal negatif / status RECEIVED) hanya di atas watermark dan "
          "memajukan updated_at. D1: cukup run tanpa --inject. Lalu step05 --rerun menjalankan dua run: pemulihan + uji "
          "idempotency. Keduanya menulis DB — atas izin trainer.",
          "Output perbaikan: klaim_diperbaiki > 0 untuk B; 0 berarti sudah diperbaiki atau B belum dijalankan.",
          "Mengapa filter updated_at > watermark penting?",
          "Rerun bisa menggandakan klaim. Tidak: start point sama + UPSERT + watermark terjaga.",
          "Hasil aktual pemulihan.", "1,5 menit"),
    34: n("Membuktikan pemulihan aman dengan angka.",
          "\"Enam pemeriksaan: status, gate, duplikat, rekonsiliasi, watermark, publikasi.\"",
          "B: 13 baris diperbaiki; rerun memakai low watermark yang sama dengan run blocked; claims 72 → 1 karantina → 71 "
          "terbit, diff 0; fact_claim 17.641 → 17.673; watermark maju. D: claims 83 → 1 → 82; fact_claim 17.820 → 17.862; "
          "baris = claim_number unik. Satu karantina tersisa = rule ERROR, tidak memblokir.",
          "WORKED_EXAMPLES.md B.4 menunjukkan baris watermark_pending ketiga run (A, B blocked, recovery).",
          "Mengapa data yang ditahan tidak hilang padahal tidak disimpan di tempat lain?",
          "Safe rerun = menjalankan ulang sampai hijau. Tidak: harus dibuktikan enam pemeriksaan.",
          "Demo langsung skenario 2.", "2 menit"),
    35: n("Demo trainer: blokir, diagnosis, pulihkan.",
          "\"Saya akan menjalankan skenario 2 di laptop trainer — prediksi dulu.\"",
          "Ikuti 7 langkah. Langkah 3 (dan pemulihan di langkah 7) MENULIS database lab — hanya di laptop trainer, tidak "
          "bersamaan dengan run Airflow. Path lengkap command: python 04_Data_Engineering_Fundamentals/step05_incremental_load.py "
          "--simulate 1 --inject-source dq_failure.",
          "Tunjukkan gate.json run baru dan bandingkan dengan gate.json run B referensi.",
          "Apa yang akan berbeda bila LLM_MODE=OFFLINE_MOCK?",
          "Demo gagal = workshop gagal. Tidak: pakai bukti rekaman berlabel bila layanan bermasalah.",
          "Lensa per modul untuk investigasi.", "6 menit",
          "BILA GAGAL: tunjukkan scenario_B.json dan WORKED_EXAMPLES.md Example B (label RECORDED)."),
    36: n("Lensa M2: memeriksa SQL sebelum memercayai angka.",
          "\"Angka mart benar hanya bila grain dan join-nya benar.\"",
          "Peserta meninjau query yang ada dengan bantuan AI hanya dari metadata yang disetujui. step06b berjalan dalam satu "
          "transaksi READ ONLY (role msig_analyst) dan menulis evidence JSON/MD. Fokus: grain, join one-to-many, angka vs rekonsiliasi.",
          "Join claims ↔ payments tanpa agregasi dulu → total klaim berlipat.",
          "Bagaimana membuktikan klaim 'query ini lebih cepat'?",
          "SQL yang berhasil dieksekusi pasti benar. Tidak: lihat grain dan totals.",
          "Lensa orkestrasi.", "2 menit",
          "PANDUAN FASILITATOR: ubah SQL hanya di file latihan, bukan file proyek bersama."),
    37: n("Lensa orkestrasi: DAG menjalankan 19 task yang sama.",
          "\"Runner Python dan DAG Airflow memanggil fungsi task yang sama.\"",
          "Airflow memanggil `python -m msig_de.pipeline task <task_id> --run-id <id>`. profile, great_expectations, "
          "batch_metrics paralel setelah transform; semuanya bertemu di quality_gate → gate_branch. Jalur blocked berakhir di "
          "mark_run_blocked, jalur one_failed di mark_run_failed (sengaja exit non-zero). Trigger DAG menjalankan pipeline "
          "sungguhan (menulis DB) — chip merah.",
          "Graph view screenshot referensi: 15_Execution_Evidence/screenshots/airflow_main_dag_graph.png.",
          "Mengapa mark_run_blocked sengaja membuat DAG run berstatus failed?",
          "DAG dan runner aman dijalankan bersamaan. Tidak: max_active_runs=1 hanya di Airflow.",
          "Lensa observability.", "2 menit",
          "PANDUAN FASILITATOR: Airflow tidak native di Windows → WSL2 atau screenshot; DAG tidak muncul → tunggu ±30 detik, "
          "`bash 09_Airflow_Orchestration/airflow.sh cli dags list-import-errors`."),
    38: n("Lensa observability: monitoring untuk keputusan.",
          "\"Enam pertanyaan, jawab dengan angka.\"",
          "Jalur Inti: halaman Pipeline & Rekonsiliasi, Incident & Human Review, tabel monitoring. Jalur Lengkap: exporter :9108 "
          "→ Prometheus :9090 (scrape 15 s) → Grafana :3000. observability.sh start menyalakan layanan (trainer). step15 hanya "
          "memverifikasi stack dan menulis evidence JSON. Alert: B → QualityGateFailed, D → PipelineRunFailed, C → "
          "AbnormalBatchVolume / MissingClaimBatch.",
          "Alert bisa sudah hilang setelah rerun sukses — riwayatnya tetap di tabel SQL.",
          "Mengapa Prometheus tidak dijalankan ulang setiap pipeline run?",
          "Dashboard = sumber kebenaran. Tidak: dashboard membaca monitoring.* yang ditulis pipeline.",
          "Lensa governance.", "2 menit",
          "PANDUAN FASILITATOR: port terpakai → `lsof -iTCP:<port> -sTCP:LISTEN`."),
    39: n("Lensa governance: memverifikasi kontrol, bukan sekadar mendaftar.",
          "\"Kontrol yang tidak diuji hanyalah klaim.\"",
          "step19 menjalankan 36 pemeriksaan (termasuk uji hak akses) dan menulis governance.audit_log — chip merah. Referensi "
          "scenario_F: 36/36 PASS, 13 operasi DENIED, audit_log terisi. Lalu isi checklist M6: kontrol yang ada, terverifikasi, "
          "belum, dan celah.",
          "Analyst mencoba membaca email pelanggan → DENIED.",
          "Celah mana yang paling berisiko bila prototipe ini dibawa ke produksi?",
          "Workshop selesai = patuh regulasi. Tidak: workshop ≠ compliance.",
          "Peta halaman Streamlit.", "2 menit",
          "MASALAH UMUM: exit 5 = ada pemeriksaan gagal; baca laporan, jangan dianggap lulus."),
    40: n("Peserta memakai halaman Streamlit yang tepat untuk setiap langkah.",
          "\"LAB masih menyebut nomor halaman lama; ini terjemahannya.\"",
          "Aplikasi membaca hasil yang tersimpan; halaman Kontrol Skenario Aman bisa menulis (checkbox konfirmasi, kunci "
          "exclusive agar tidak ada eksekusi ganda). Trainer Mode vs Participant Preview: penyembunyian UI bukan batas keamanan — "
          "batasnya adalah GRANT di database.",
          "Halaman 4 di LAB = D → Pipeline & Rekonsiliasi; halaman 9 = F → Incident & Human Review.",
          "Apa beda aplikasi, pipeline, Airflow, dan monitoring?",
          "Aplikasi yang tampil baik membuktikan pipeline andal. Tidak: bukti datang dari run dan uji skenario.",
          "Knowledge check 2.", "1,5 menit"),
    41: n("Menguji pemahaman skenario.",
          "Bagi enam pertanyaan ke kelompok; 2 menit diskusi, 30 detik jawaban per kelompok.",
          "Arahkan kembali ke slide hasil skenario (22–34) sebagai bukti. Jawaban dan pembahasan ada di "
          "M7_Trainer_Workshop_Guide.md (hanya trainer).",
          "Minta setiap jawaban menyebut angka dari slide hasil.",
          "Pertanyaan mana yang jawabannya mengubah prediksi Anda di lembar kerja?",
          "Jawaban tanpa angka sudah cukup. Tidak: M7 menilai bukti.",
          "Kriteria penerimaan.", "5 menit"),
    42: n("Penerimaan prototipe berbasis bukti.",
          "\"Never 'Passed' without evidence.\"",
          "Lima area: Functional, Data, AI, Operational, Governance. Status Passed hanya bila ada bukti (file, angka, screenshot). "
          "Bedakan fungsi aplikasi, implementasi tervalidasi, kesiapan workshop, dan kesiapan produksi.",
          "AC-REF: rerun idempoten — step05 --rerun → rerun_extracted 0.",
          "Baris mana di checklist Anda yang paling lemah buktinya?",
          "Passed (reference) = Passed kelompok. Tidak: isi dari run sendiri.",
          "Serah terima ke M8.", "3 menit",
          "CHECKPOINT: trainer memeriksa acak satu baris 'Passed' per kelompok."),
    43: n("Kelompok siap untuk M8 tanpa dokumentasi berlebihan.",
          "\"Enam blok singkat, semua berasal dari lembar kerja.\"",
          "Cukup lembar kerja M7, file JSON skenario, dan 2–3 screenshot. Validasi otomatis: python 17_Praktikum/cek.py M7 "
          "(LAB M7.14) — hanya memeriksa ekspektasi JSON dan tidak adanya kata TODO; kualitas isi dinilai di M8.",
          "O3 Scenario results: expected vs actual dari scenario_<X>.json bagian checks.",
          "Blok mana yang paling sulit diisi kelompok Anda?",
          "cek.py lulus = lembar kerja bagus. Tidak: cek hanya memeriksa format/ekspektasi.",
          "Troubleshooting.", "2 menit"),
    44: n("Workshop tetap berjalan saat lingkungan bermasalah.",
          "\"Coba sekali, lalu panggil fasilitator.\"",
          "Masalah umum dan penanganan dari troubleshooting.md dan PERSIAPAN.md. Fallback berlabel RECORDED, tidak pernah "
          "disebut live. Tambahan dari LAB: prompt 'quote>' = tanda kutip tidak tertutup (Ctrl+C); 'klaim_diperbaiki = 0' = B "
          "belum dijalankan; step20 exit 6 = ada ekspektasi gagal (baca baris ✗).",
          "Rerun tetap BLOCKED → perbaikan upstream belum dijalankan.",
          "Kapan kelompok sebaiknya pindah ke bukti rekaman?",
          "Fallback = curang. Tidak, selama diberi label jujur.",
          "Ringkasan dan M8.", "1 menit (rujukan selama workshop)",
          "PANDUAN FASILITATOR: eskalasi > 5 menit → pindahkan kelompok ke fallback. Jangan tampilkan .env."),
    45: n("Menutup M7 dan menyiapkan M8.",
          "\"Apa yang sudah Anda buktikan hari ini, dengan angka?\"",
          "Rangkum enam kemampuan yang dijalankan dan divalidasi; output resmi Working Prototype. Di M8 setiap kelompok "
          "menjelaskan masalah, solusi, arsitektur, AI, demo, bukti uji, governance, keterbatasan, lalu menerima feedback.",
          "Satu kalimat per kelompok: 'Run kami BLOCKED karena…, dipulihkan dengan…, buktinya…'.",
          "Apa satu hal yang akan Anda ubah bila prototipe ini dibawa ke produksi?",
          "Prototipe edukatif siap produksi. Tidak: lihat gap governance dan reliability.",
          "Istirahat, lalu M8 — Presentation & Discussion.", "3 menit"),
    46: n("Daftar rujukan.",
          "Tidak perlu dibacakan.",
          "Semua fakta implementasi berasal dari proyek (kode, evidence, WORKED_EXAMPLES.md, EXECUTION_LIFECYCLES.md). "
          "Dokumentasi resmi hanya mendukung penjelasan mekanisme.",
          "WORKED_EXAMPLES.md Example A/B/E = sumber angka perjalanan klaim dan skenario.",
          "—", "—", "Akhir deck.", "0 menit (opsional)"),
}


# ================================================================================================================
# ADDENDUM 3 (2026-12-13): deck dipadatkan 46 → 36 slide. FINAL = notes per nomor slide BARU (1–36). Detail dari
# slide yang digabung/dihapus dipindah ke notes (bagian "DETAIL DARI SLIDE YANG DIGABUNG") dan ke Storyboard/Trainer
# guide — tidak ada fakta yang hilang. NOTES (1–46, numbering lama) tetap sebagai sumber teks.
# ================================================================================================================
import re as _re


def _detail(k):
    """JELASKAN + CONTOH dari notes lama nomor k (dipakai saat slide k digabung ke slide lain)."""
    t = NOTES[k]
    j = _re.search(r"JELASKAN: (.*?)\n\n", t, _re.S).group(1)
    c = _re.search(r"CONTOH: (.*?)\n\n", t, _re.S).group(1)
    return f"{j} Contoh: {c}"


def _with(text, extras=(), durasi=None):
    """Sisipkan detail tambahan sebelum TRANSISI dan ganti DURASI."""
    if durasi:
        text = _re.sub(r"DURASI: .*\Z", f"DURASI: {durasi}", text, flags=_re.S)
    if extras:
        add = ("DETAIL DARI SLIDE YANG DIGABUNG (detail lengkap di M7_Slide_Storyboard.md): " + " ".join(extras))
        text = text.replace("\n\nTRANSISI:", "\n\n" + add + "\n\nTRANSISI:", 1)
    return text


def _trans(text, new):
    """Ganti TRANSISI (urutan slide berubah setelah pemadatan)."""
    return _re.sub(r"TRANSISI: .*?\n\n", f"TRANSISI: {new}\n\n", text, count=1, flags=_re.S)


FINAL = {
    1: _with(_trans(NOTES[1], "Masalah bisnisnya."), durasi="0,5 menit"),
    2: _with(NOTES[3], [_detail(6)], "1,5 menit"),
    3: _with(NOTES[4], [_detail(2), "AKSI PESERTA: bentuk kelompok 3–5 orang; tentukan laptop runner."],
             "1,5 menit"),
    4: _with(_trans(NOTES[5], "Perjalanan satu klaim."), [_detail(7), _detail(8), _detail(9)], "2 menit"),
    5: _with(NOTES[10], durasi="2 menit"),
    6: _with(NOTES[11], durasi="2 menit"),
    7: _with(NOTES[12], ["Catatan: monitoring.anomaly_results menyimpan state terkini — nilai run A sudah di-score "
                         "ulang oleh full run full_20261213T043808_a3d34b (batch dan model sama)."], "2 menit"),
    8: _with(NOTES[13], durasi="2 menit"),
    9: _with(NOTES[14], durasi="2 menit"),
    10: _with(NOTES[15], durasi="5 menit"),
    11: _with(NOTES[18], ["Cek kesiapan (dulu slide terpisah): " + _detail(17) + " Perintah: python "
                          "17_Praktikum/00_Persiapan/cek_lingkungan.py lalu python 17_Praktikum/cek.py semua (read-only)."],
              "2 menit"),
    12: _with(NOTES[19], durasi="3 menit"),
    13: _with(NOTES[20], ["Juga di step20 (opsional): E enrichment 2/2, F governance 3/3, G V2 capstone 2/2, V3 schema "
                          "drift 1/1 — hasil acuan trainer, bukan hasil kelompok."], "2 menit"),
}
for _new, _old in zip(range(14, 28), range(21, 35)):
    FINAL[_new] = _with(NOTES[_old], durasi="1 menit" if _new % 2 == 0 else "1,5 menit")
FINAL[28] = _with(NOTES[35], durasi="6 menit")
FINAL[29] = _with(n(
    "Menginvestigasi satu run lewat empat lensa modul: SQL (M2), orkestrasi, observability (M4), governance (M6).",
    "\"Run yang sama, empat pertanyaan berbeda.\"",
    "Tiap baris tabel = satu lensa: pertanyaan, tempat melihat, dan perintah beserta konteksnya. Perintah Airflow dan "
    "observability menyalakan layanan (trainer, Jalur Lengkap); step19 menulis governance.audit_log (chip merah).",
    "Kelompok D: lensa orkestrasi menunjukkan warehouse_publish FAILED 1 attempt (NO_RETRY); lensa observability "
    "menunjukkan alert PipelineRunFailed.",
    "Lensa mana yang paling cepat menjawab 'apakah data hari ini boleh dipakai?'",
    "Satu lensa cukup. Tidak: tiap lensa melihat risiko yang berbeda.",
    "Peta halaman Streamlit.", "6 menit"),
    ["Lensa M2: " + _detail(36), "Lensa orkestrasi: " + _detail(37),
     "Lensa observability (enam pertanyaan: run sukses? data terkini? semua record tercatat? error critical? task AI "
     "gagal? perlu investigasi?): " + _detail(38),
     "Lensa governance (gap yang harus disebut: login owner, tanpa RLS, .env bukan vault, tanpa tes fairness): "
     + _detail(39)])
FINAL[30] = _with(NOTES[40], durasi="1,5 menit")
FINAL[31] = n(
    "Menguji pemahaman perjalanan klaim dan skenario sebelum penutupan.",
    "Bagi enam pertanyaan ke kelompok; 2 menit diskusi, 30 detik jawaban per kelompok.",
    "Arahkan kembali ke slide perjalanan (5–9) dan slide hasil skenario (15–27) sebagai bukti. Jawaban dan pembahasan "
    "ada di M7_Trainer_Workshop_Guide.md (hanya trainer).",
    "Minta setiap jawaban menyebut angka dari slide hasil, misalnya claim 18127 atau 54 klaim VALID di Scenario 2.",
    "Pertanyaan mana yang jawabannya mengubah prediksi Anda di lembar kerja?",
    "Jawaban tanpa angka sudah cukup. Tidak: M7 menilai bukti.",
    "Kriteria penerimaan.", "6 menit",
    "PERTANYAAN DISKUSI TAMBAHAN (opsional, bila waktu cukup): skor 0.3154 → HIGH — apa yang terjadi pada claim_status? "
    "Task mana yang terakhir bisa menahan watermark? Mengapa fact_claim.loaded_run_id klaim 18127 tidak lagi run A? "
    "robust_seasonal vs Isolation Forest — mana yang 'benar'? Log berkata 'mark the run as success' — mengapa run "
    "tetap FAILED?")
for _new, _old, _d in ((32, 42, "3 menit"), (33, 43, "2 menit"), (34, 44, "1 menit (rujukan selama workshop)"),
                       (35, 45, "3 menit"), (36, 46, "0 menit (opsional)")):
    FINAL[_new] = _with(NOTES[_old], durasi=_d)
assert sorted(FINAL) == list(range(1, 37))
