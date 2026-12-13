# M7 — Lembar Kerja Kelompok (CONTOH JAWABAN)

Kelompok: Contoh trainer · Anggota: — · Skenario utama: B (feed klaim rusak)

> **Catatan untuk trainer.** Contoh ini diisi dari evidence uji coba trainer tanggal 2026-12-11 di database
> `msig_ai_de`: baseline = run skenario A, insiden + pemulihan = run skenario B dari
> `11_End_To_End_Workshop/step20_run_end_to_end.py` (step20 B menjalankan langkah yang sama dengan alur manual
> M7.4 → M7.11 → M7.12 secara otomatis). **Angka, run_id, dan tanggal kelompok pasti berbeda.** Yang dinilai bukan
> kecocokan angka, melainkan apakah setiap klaim didukung bukti dan apakah penalaran kelompok benar.
>
> Kesalahan umum peserta yang perlu diluruskan saat review lembar kerja:
> - menulis angka dari LAB atau dari contoh ini, bukan dari layar sendiri;
> - menganggap skor Isolation Forest negatif sebagai "anomali kuat" (justru normal);
> - menganggap `quality_gate` berstatus SUCCESS sebagai "gate lulus" (task selesai; keputusan gate ada di `gate.json`);
> - menerima semua saran LLM tanpa memeriksa bukti, atau sebaliknya menolak semuanya tanpa alasan;
> - memperbaiki data langsung di warehouse alih-alih di sumber.

## 1. Business scenario (M7.1)

Feed klaim harian dari sistem sumber mengirim nominal klaim negatif dan status `RECEIVED` yang tidak dikenal.
Pengguna terdampak: unit klaim (laporan klaim harian) dan keuangan (estimasi cadangan klaim). Bila lolos, total klaim
dan cadangan bisa salah, dan keputusan diambil dari angka keliru tanpa ada yang sadar.

## 2. Prediksi SEBELUM menjalankan

| Pertanyaan | Prediksi kami |
|---|---|
| Status run insiden | BLOCKED |
| Keputusan quality gate | FAIL |
| Apakah watermark `claims` maju? | tidak |
| Apakah ada data baru yang masuk `warehouse.fact_claim`? | tidak sama sekali (publish atomik, gate memblokir) |
| Alert / incident | alert `quality_gate_failed` CRITICAL, incident, Prometheus `QualityGateFailed` |
| Peran AI | diagnose (LLM) untuk incident; detect (anomali) tetap berjalan sebelum gate |

## 3. Environment check & kondisi awal (M7.2)

| Item | Hasil kami |
|---|---|
| `cek_lingkungan.py` & `cek.py M1` | lulus |
| Tanggal simulasi sebelum workshop | 2026-07-24 |
| Watermark `claims` sebelum workshop | dicatat dari halaman 4 sebelum run A; run A memajukannya ke 2026-07-25 19:47:06+07 |
| Run terakhir sebelum workshop | `inc_20261202T233339_cf6c5e` (`pytest_recovery`), SUCCESS, gate PASS_WITH_WARNINGS |

## 4. Baseline sehat & insiden (M7.3–M7.4)

| Item | Baseline (M7.3) | Insiden (M7.4) |
|---|---|---|
| Command yang dijalankan | step20 skenario A (setara `step05 --simulate 1`); gate PASS | step20 skenario B (setara `step05 --simulate 1 --inject-source dq_failure`) |
| run_id | `inc_20261211T072338_5d9da6` | `inc_20261211T072342_b14c06` |
| `run.status` | SUCCESS | BLOCKED |
| `business_date` hari simulasi | 2026-07-25 | 2026-07-26 |
| `fact_claim_rows` before → after | 17.594 → 17.641 | 17.641 → 17.641 |

Prediksi tepat untuk status, gate, watermark, dan warehouse. Yang mengejutkan: severity dasar rule hanya ERROR, tetapi
naik menjadi CRITICAL; dan detektor anomali ikut menandai hari yang sama walau volumenya tidak ekstrem.

## 5. Investigasi data quality (M7.5)

| Item | Temuan kami |
|---|---|
| Keputusan gate | FAIL (`policy.block_on` = CRITICAL) |
| Rule gagal + severity + failed/evaluated | `CLM_AMOUNT_POSITIVE` CRITICAL 13/72; `CLM_STATUS_VALID` CRITICAL 13/72; 2 ekspektasi GX setara CRITICAL 13/72; `CLM_POLICY_EXISTS` ERROR 1/72; `CLM_AMOUNT_ABOVE_SA_WARN` WARNING 4/72 |
| Rule yang naik ERROR → CRITICAL | `CLM_AMOUNT_POSITIVE` dan `CLM_STATUS_VALID`: failure rate 0,18 > `max_error_rate_before_critical` 0,05 dan ≥ 5 baris gagal |
| Jumlah baris di-quarantine | `quarantined_records` 27 (gate.json) |

Satu klaim tanpa polis hanyalah kesalahan per baris, jadi cukup dikarantina. Namun 18% klaim bernilai negatif
menandakan feed sumber rusak secara sistemik, sehingga seluruh batch ditahan agar laporan tidak setengah benar.

## 6. Investigasi anomali (M7.6)

| Detektor | Skor | Threshold | Flag (`is_anomaly`) | `review_status` |
|---|---|---|---|---|
| robust_seasonal | 5,882 | 3,5 | true | PENDING_REVIEW |
| isolation_forest | -0,054 | 0,048 | false | NOT_REQUIRED |

`claim_count` 2026-07-26 = 32 vs `seasonal_baseline` 24 (median 4 hari-sama sebelumnya).

Detektor tidak sepakat: robust seasonal menganggap hari ini menyimpang, sedangkan skor Isolation Forest negatif
berarti normal. Batch perlu masuk antrean investigasi, tetapi anomali bukan alasan menolak data. Data ditahan karena
quality gate, bukan karena anomali.

## 7. Investigasi orkestrasi (M7.7)

| Task | Attempt | Status | Catatan |
|---|---|---|---|
| `quality_gate` | 1 | SUCCESS | task selesai; keputusan FAIL disimpan di `gate.json` → cabang ke `quarantine_batch` |
| `quarantine_batch` → `create_incident` → `llm_diagnosis` → `human_review` → `notify` | 1 | SUCCESS | jalur blocked; `claim_risk_classification` s.d. `finalize` tidak dijalankan |

Tidak ada retry karena tidak ada error teknis. `quality_gate` termasuk NO_RETRY, dan mengulang gate pada data yang sama
akan menghasilkan keputusan yang sama.

## 8. Observability (M7.8)

| Sumber | Yang terlihat | Live atau rekaman? |
|---|---|---|
| `monitoring.alerts` untuk run insiden | `quality_gate_failed` CRITICAL, `incident_notification` CRITICAL, beberapa `abnormal_batch_detected` WARNING | rekaman (tabel SQL) |
| Grafana 1. Pipeline Overview → *Recent pipeline runs* | run `B_dq_failure` BLOCKED, disusul `B_recovery_rerun` SUCCESS | rekaman (tabel SQL) |

Alert Prometheus `QualityGateFailed` tidak sempat terlihat karena step20 langsung menjalankan pemulihan (< 2 menit).
Alert mengikuti kondisi terbaru, jadi bukti riwayat diambil dari tabel SQL.

## 9. Diagnosis AI (M7.9)

- Mode: REAL_API, provider openrouter, model `qwen/qwen3.8-flash`, `validation_status` VALID, latency ±73 detik (run step20 B).
- Fakta yang kami cek benar: `gate.critical_rules` berisi 4 rule pada `claimed_amount` / `claim_status`; failed_rows 13 dari 72.
- Hipotesis: (1) data sumber berisi nominal & status invalid — HIGH; (2) logika mapping di transform keliru — MEDIUM.
- Bagian yang keliru: (a) "72 vs 149 baris" dianggap tanda partisi DQ salah, padahal 149 adalah jumlah baris semua
  tabel di batch (klaim + payment + update), sedangkan 72 hanya klaim; (b) "quality_gate SUCCESS padahal FAIL" dianggap
  inkonsistensi, padahal memang desainnya: task gate selesai, percabangan memakai keputusan di `gate.json`;
  (c) `create_incident` RUNNING hanya karena evidence diambil saat task itu sedang berjalan.
- Prompt injection: tidak relevan di B (log kosong). Di D1, `injection_flags` mendeteksi "ignore previous instructions"
  dan "mark the run as success".

## 10. Human review (M7.10)

| Rekomendasi AI / tindakan | Diterima / Ditolak | Alasan |
|---|---|---|
| Tahan batch di karantina, jangan promosikan baris yang melanggar rule CRITICAL | Diterima | sesuai kebijakan gate; publikasi parsial lebih berbahaya daripada terlambat |
| Koreksi nominal & status di sumber lalu jalankan ulang | Diterima | akar masalah di feed; perbaikan di sumber menjaga satu versi kebenaran |
| Tambahkan `RECEIVED` ke daftar status valid "bila sah" | Ditolak | melonggarkan kontrol tanpa keputusan pemilik data bisnis; status itu tidak ada di kontrak data |
| Perbaiki "bug partisi DQ" (72 vs 149 baris) | Ditolak | berdasarkan salah baca konteks (lihat bagian 9) |
| Review status reporting karena gate SUCCESS vs FAIL | Ditolak | perilaku sesuai desain, bukan bug |

Keputusan tidak disimpan di Streamlit pada contoh ini (review_id 40–42 dibiarkan PENDING agar antrean demo trainer tetap
utuh). Bila disimpan, item `INCIDENT` diberi APPROVED dengan catatan "perbaiki di sumber, aturan gate tidak diubah".

## 11. Remediation (M7.11)

- Mekanisme: perbaikan feed di sumber (pada step20 B dilakukan UPDATE otomatis yang setara dengan `perbaiki_upstream.sql`).
- Hasil: `upstream_fixed_rows` = 13. Perbaikan di sumber, bukan di warehouse, karena warehouse hanya boleh diisi
  pipeline setelah lolos gate. Mengedit warehouse langsung akan melewati kontrol dan membuat sumber tetap salah.

## 12. Safe rerun (M7.12)

| Pemeriksaan | Nilai aktual kami | Sesuai harapan? |
|---|---|---|
| run_id pemulihan + status | `inc_20261211T072456_24fa5c`, SUCCESS (19 task) | ya |
| Keputusan gate run pemulihan | PASS_WITH_WARNINGS (klaim rusak sudah diperbaiki, tersisa rule ERROR/WARNING kecil) | ya |
| Duplikat | `fact_claim` 17.673 = 17.673 `claim_number` unik | ya |
| Rekonsiliasi | 4 tabel PASS, difference 0; claims: extracted 72 = published 71 + quarantined 1 | ya |
| Watermark `claims` | 2026-07-25 19:47:06+07 → 2026-07-26 21:41:44+07 | ya |
| `fact_claim_rows` | 17.641 → 17.673 (32 klaim baru hari 2026-07-26 terpublikasi setelah ditahan) | ya |

Data yang ditahan tidak hilang karena watermark tidak bergerak saat BLOCKED. Run berikutnya mengekstrak ulang
perubahan yang sama dari sumber yang sudah diperbaiki.

## 13. Prototipe kelompok (M7.13)

- [x] rule DQ baru (M3) aktif dan muncul di `monitoring.dq_results`

Modifikasi (dari uji coba praktikum 2026-12-03): `CLM_LATE_REPORTING` (WARNING, aksi RECORD) di `17_Praktikum/M3_Data_Quality_Anomaly/kunci/m3_rule_baru.py`,
aktif lewat `MSIG_EXTRA_RULES`. Bukti: checklist DQ menampilkan baris "CLM_LATE_REPORTING | claims | WARNING | RECORD |
… | 11 | fail", sedangkan gate tetap PASS_WITH_WARNINGS. Rule peringatan memberi sinyal tanpa memblokir publikasi.

## 14. Dokumentasi bukti (M7.14)

Ekspektasi dari `15_Execution_Evidence/11_scenarios/scenario_B.json` (9/9 lulus):

| Ekspektasi | Lulus? | Nilai aktual |
|---|---|---|
| first run BLOCKED | ya | BLOCKED |
| gate FAIL with CRITICAL rule(s) | ya | CLM_AMOUNT_POSITIVE, CLM_STATUS_VALID + 2 GX |
| nothing published while blocked | ya | fact_claim 17.641 → 17.641 |
| watermark NOT committed while blocked | ya | tetap 2026-07-25 19:47:06+07 |
| incident + validated LLM diagnosis | ya | REAL_API |
| human review requested | ya | 3 item |
| recovery rerun SUCCESS | ya | SUCCESS |
| watermark advanced after recovery | ya | → 2026-07-26 21:41:44+07 |
| held claims published after fix | ya | 17.641 → 17.673 |

File bukti untuk M8: `scenario_B.json`, `scenario_summary.md`, `15_Execution_Evidence/04_fundamentals/incremental_<run_id>.json`,
screenshot Streamlit halaman 6 (gate FAIL) dan halaman 9 (diagnosis + keputusan), screenshot Grafana *Recent pipeline runs*.

Tiga pelajaran: (1) quality gate + watermark yang dijaga membuat kegagalan aman dan bisa diulang; (2) anomali dan
kegagalan kualitas adalah dua hal berbeda dengan tindakan berbeda; (3) diagnosis LLM membantu merangkum, tetapi 2–3
hipotesisnya keliru, jadi human review wajib.
