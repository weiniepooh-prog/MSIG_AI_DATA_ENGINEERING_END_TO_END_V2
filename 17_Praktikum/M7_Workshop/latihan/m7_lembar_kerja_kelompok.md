# M7 — Lembar Kerja Kelompok: Simulasi Insiden End-to-End

Kelompok: TODO · Anggota: TODO · Skenario utama: TODO (B / C1 / C2 / C3 / D1 / D2)

> Alur: **prediksi → baseline → insiden → investigasi → keputusan manusia → perbaikan → safe rerun → bukti**.
> Tulis **angka dan run_id dari layar Anda sendiri**, bukan dari contoh di LAB. Setiap bagian sesuai satu tahap
> (M7.1–M7.14) di `LAB.md`. Ganti semua penanda tugas (placeholder) dengan isian Anda. Cek: `python 17_Praktikum/cek.py M7`

## 1. Business scenario (M7.1)

Dalam 2–3 kalimat: siapa pengguna laporan yang terdampak, dan apa akibatnya bila masalah ini lolos ke laporan klaim? TODO

## 2. Prediksi SEBELUM menjalankan (jangan diubah setelah run)

| Pertanyaan | Prediksi kami |
|---|---|
| Status run insiden (SUCCESS / BLOCKED / FAILED)? | TODO |
| Keputusan quality gate (PASS / PASS_WITH_WARNINGS / FAIL)? | TODO |
| Apakah watermark `claims` maju? | TODO |
| Apakah ada data baru yang masuk `warehouse.fact_claim`? | TODO |
| Alert / incident apa yang muncul? | TODO |
| Apa peran AI di insiden ini (detect / diagnose / tidak ada)? | TODO |

## 3. Environment check & kondisi awal (M7.2)

| Item | Hasil kami |
|---|---|
| `cek_lingkungan.py` & `cek.py M1` (lulus / catatan) | TODO |
| Tanggal simulasi (`business_date`) sebelum workshop | TODO |
| Watermark `claims` sebelum workshop | TODO |
| Run terakhir sebelum workshop (run_id, status) | TODO |

## 4. Baseline sehat & insiden (M7.3–M7.4)

| Item | Baseline (M7.3) | Insiden (M7.4) |
|---|---|---|
| Command yang dijalankan | TODO | TODO |
| run_id | TODO | TODO |
| `run.status` | TODO | TODO |
| `business_date` hari simulasi | TODO | TODO |
| `fact_claim_rows` before → after | TODO | TODO |

Bandingkan dengan prediksi bagian 2: mana yang tepat, mana yang meleset, dan mengapa? TODO

## 5. Investigasi data quality (M7.5)

| Item | Temuan kami |
|---|---|
| Keputusan gate (`gate.json` / halaman 6) | TODO |
| Rule yang gagal + severity + failed_rows / evaluated_rows | TODO |
| Rule yang naik dari ERROR ke CRITICAL (bila ada) dan alasannya | TODO |
| Jumlah baris di-quarantine | TODO |

Penjelasan keputusan gate dengan kata-kata kelompok sendiri: TODO

## 6. Investigasi anomali (M7.6)

| Detektor | Skor | Threshold | Flag (`is_anomaly`) | `review_status` |
|---|---|---|---|---|
| robust_seasonal | TODO | TODO | TODO | TODO |
| isolation_forest | TODO | TODO | TODO | TODO |

`claim_count` hari insiden vs hari normal (baseline): TODO

Apakah batch ini perlu diinvestigasi? Apakah ada alasan untuk menolak datanya? TODO

## 7. Investigasi orkestrasi (M7.7)

| Task | Attempt | Status | Catatan / potongan error (tanpa data sensitif) |
|---|---|---|---|
| TODO | TODO | TODO | TODO |

Mengapa task ini di-retry / tidak di-retry? Jalur mana yang diambil setelahnya? TODO

## 8. Observability (M7.8)

| Sumber (Grafana panel / Prometheus alert / Streamlit) | Yang terlihat | Live atau rekaman? |
|---|---|---|
| TODO | TODO | TODO |
| TODO | TODO | TODO |

## 9. Diagnosis AI (M7.9)

- Mode diagnosis (OFFLINE_MOCK / REAL_API) dan sumbernya (run_id kami / run kelompok lain / step20): TODO
- Dua **fakta** (observed evidence) yang kami cek benar: TODO
- Dua **hipotesis** (possible root causes): TODO
- Bagian yang menurut kami keliru atau tidak didukung bukti, dan buktinya: TODO
- Prompt injection terdeteksi? (ya / tidak / tidak relevan): TODO

## 10. Human review (M7.10)

| Rekomendasi AI / tindakan yang diusulkan | Diterima / Ditolak | Alasan |
|---|---|---|
| TODO | TODO | TODO |
| TODO | TODO | TODO |
| TODO | TODO | TODO |

Keputusan disimpan di Streamlit? (ya: review_id / tidak, hanya dicatat di sini): TODO

## 11. Remediation (M7.11)

- Mekanisme yang dipakai (perbaikan sumber / rerun tanpa injeksi / tidak ada perbaikan data): TODO
- Hasil (mis. jumlah `klaim_diperbaiki`) dan alasan perbaikan dilakukan di tempat itu: TODO

## 12. Safe rerun (M7.12)

| Pemeriksaan | Nilai aktual kami | Sesuai harapan? |
|---|---|---|
| run_id pemulihan + `run.status` | TODO | TODO |
| Keputusan gate run pemulihan | TODO | TODO |
| `rerun_extracted` / `idempotent`; `fact_claim` vs `claim_number` unik | TODO | TODO |
| Rekonsiliasi (status + difference per tabel) | TODO | TODO |
| Watermark `claims` sebelum → sesudah, `committed_run_id` | TODO | TODO |
| `fact_claim_rows` before → after | TODO | TODO |

## 13. Prototipe kelompok (M7.13)

Pilih minimal satu:
- [ ] rule DQ baru (M3) aktif dan muncul di `monitoring.dq_results`
- [ ] alert rule baru (M4) terbaca Prometheus
- [ ] DAG latihan (M5) + task tambahan berhasil dijalankan
- [ ] role baru (M6) dengan uji allow/deny
- [ ] lainnya: ____

Modifikasi yang kami buat, file yang diubah, dan buktinya (output / screenshot): TODO

## 14. Dokumentasi bukti (M7.14)

Ekspektasi dari `15_Execution_Evidence/11_scenarios/scenario_<X>.json`:

| Ekspektasi (`expectation`) | Lulus? (`passed`) | Nilai aktual (`actual`, ringkas) |
|---|---|---|
| TODO | TODO | TODO |
| TODO | TODO | TODO |
| TODO | TODO | TODO |

Daftar file bukti yang akan dipakai di M8 (path / nama screenshot): TODO

Tiga pelajaran terpenting kelompok dari workshop ini: TODO
