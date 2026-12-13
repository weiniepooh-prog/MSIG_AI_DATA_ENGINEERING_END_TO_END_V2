# M8 — Final Presentation & Discussion

[← Panduan utama](../README.md) · [← Modul sebelumnya](../M7_Workshop/LAB.md) · Modul berikutnya: — (modul terakhir)

> **Estimasi waktu:** ±60–90 menit (persiapan 25 menit + presentasi & diskusi) · **Tingkat kesulitan:** menengah · **Prerequisite:** M7 selesai (`cek.py M7` lulus) · **Hasil akhir:** kerangka presentasi berbasis bukti (`latihan/m8_kerangka_presentasi.md`) + presentasi kelompok

## 1. Gambaran Umum

M8 menutup pelatihan. Setiap kelompok mempresentasikan apa yang dibangun dan dibuktikan di M1–M7, dari masalah bisnis
sampai pertimbangan bila dibawa ke produksi. Aturannya satu: **setiap klaim harus didukung bukti** (angka, path file,
screenshot, output command).

Business problem: manajemen tidak butuh daftar tools, melainkan jawaban atas pertanyaan "apakah laporan klaim kita bisa
dipercaya, apa yang terjadi bila ada masalah, dan apa yang masih kurang untuk produksi?".

## 2. Tujuan Pembelajaran

1. Menyusun cerita teknis yang runtut dari masalah bisnis sampai rencana produksi.
2. Menunjukkan bukti untuk setiap klaim, termasuk prediksi vs hasil aktual dari M7.
3. Memisahkan dengan jujur **kemampuan yang sudah diimplementasikan** dari **perbaikan di masa depan**.
4. Menjelaskan peran AI beserta batasannya, termasuk contoh AI yang keliru.
5. Menjawab pertanyaan teknis dan menerima feedback.

## 3. Konsep Dasar

- **Evidence-based claim:** klaim yang bisa diperiksa orang lain, misalnya "rerun tidak menggandakan data: `fact_claim`
  17.673 = 17.673 `claim_number` unik (`scenario_B.json`)", bukan "pipeline kami aman".
- **Implemented vs conceptual:** komponen yang benar-benar dijalankan di laptop/DB kelompok berbeda dengan yang hanya
  dirancang. Contoh: Airflow lokal dijalankan; Cloud Composer **hanya rencana adaptasi** di
  [`16_Technical_Documentation/airflow_orchestration.md`](../../16_Technical_Documentation/airflow_orchestration.md), tidak di-deploy.
- **Mode LLM:** selalu sebutkan REAL_API, OFFLINE_MOCK (aturan keyword, bukan LLM), atau tidak dijalankan.
- **Live vs rekaman:** beri label pada screenshot/demo: diambil langsung saat sesi atau rekaman sebelumnya.

## 4. Posisi dalam End-to-End Pipeline

```mermaid
flowchart LR
    M1[M1 fundamentals] --> M7[M7 workshop insiden]
    M2[M2 SQL dan AI] --> M7
    M3[M3 DQ dan anomali] --> M7
    M4[M4 reliability] --> M7
    M5[M5 AI workflow] --> M7
    M6[M6 governance] --> M7
    M7 --> M8[M8 presentasi berbasis bukti]
    style M8 fill:#fff3c4
```

## 5. Prerequisite

- [ ] `python 17_Praktikum/cek.py M7` lulus.
- [ ] Lembar kerja M7 (`M7_Workshop/latihan/m7_lembar_kerja_kelompok.md`) terisi dengan angka kelompok sendiri.
- [ ] Trainer sudah mengumumkan rubrik yang dipakai (bagian 7, M8.5) dan durasi per kelompok.

```bash
python 17_Praktikum/cek.py semua
```

> **Catatan:** `cek.py` hanya membaca (database dan file); aman dijalankan kapan saja.

## 6. Daftar File yang Digunakan

| File | Fungsi | Tindakan peserta |
|---|---|---|
| [`latihan/m8_kerangka_presentasi.md`](latihan/m8_kerangka_presentasi.md) | kerangka 17 bagian presentasi (diperiksa `cek.py M8`) | EDIT |
| [`M7_Workshop/latihan/m7_lembar_kerja_kelompok.md`](../M7_Workshop/latihan/m7_lembar_kerja_kelompok.md) | sumber utama bukti skenario | READ |
| [`M1_Fundamentals/latihan/m1_arsitektur.md`](../M1_Fundamentals/latihan/m1_arsitektur.md) | diagram arsitektur | READ |
| [`M6_Governance_Security/latihan/m6_governance_checklist.md`](../M6_Governance_Security/latihan/m6_governance_checklist.md) | kontrol governance + celah | READ |
| [`18_M8_Presentation/M8_Participant_Final_Presentation_Template.pptx`](../../18_M8_Presentation/M8_Participant_Final_Presentation_Template.pptx) | template slide kelompok (opsional) | REFERENCE |
| [`18_M8_Presentation/M8_Technical_Assessment_Rubric.md`](../../18_M8_Presentation/M8_Technical_Assessment_Rubric.md) | rubrik 8 kategori (alternatif) | REFERENCE |
| [`18_M8_Presentation/M8_Production_Readiness_Gap_Analysis.md`](../../18_M8_Presentation/M8_Production_Readiness_Gap_Analysis.md) | gap ke produksi (Part B = template kelompok) | REFERENCE |
| [`18_M8_Presentation/M8_Project_Feedback_Template.md`](../../18_M8_Presentation/M8_Project_Feedback_Template.md) | format feedback | REFERENCE |
| [`cek.py`](../cek.py) | pemeriksa otomatis | VALIDATE, DO NOT EDIT |

## 7. Urutan Latihan

| Exercise ID | Judul | Aktivitas | Estimasi |
|---|---|---|---|
| M8.1 | Kumpulkan bukti | READ, RUN read-only | 10 mnt |
| M8.2 | Isi kerangka 17 bagian | EDIT | 15 mnt |
| M8.3 | Implemented vs future improvements | EDIT | (bagian dari M8.2) |
| M8.4 | Presentasi & diskusi | presentasi | 7–10 mnt + 3–5 mnt per kelompok |
| M8.5 | Penilaian & feedback | rubrik | selama sesi |

Semua exercise M8 tidak menulis ke database.

---

### M8.1 — Kumpulkan bukti

**Tujuan.** Mengumpulkan bukti dari M1–M7 sebelum menulis slide.

| Informasi | |
|---|---|
| Database impact | Read-only |
| Expected result | checklist bukti di bawah tercentang (atau ditandai "tidak ada" dengan jujur) |

**Checklist bukti.**

| Bagian | Bukti | Sumber |
|---|---|---|
| Arsitektur | diagram mermaid | `M1_Fundamentals/latihan/m1_arsitektur.md` |
| Data engineering | full load + incremental + rerun 0 baris | output `cek.py M1`, `15_Execution_Evidence/04_fundamentals/` |
| SQL & AI | SQL buatan AI + hasil verifikasi independen | `M2_AI_Assisted_SQL/latihan/m2_sql_dari_ai.sql` + output `cek.py M2` |
| Data quality | rule gagal, keputusan gate, quarantine | `06_Data_Quality_Anomaly_Detection/outputs/dq/data_quality_checklist.md`, Streamlit halaman 6 |
| Anomali | skor, threshold, flag | Streamlit halaman 7, lembar kerja M7 bagian 6 |
| Monitoring | panel + alert | `M4_Pipeline_Reliability/latihan/m4_dashboard_konsep.md`, screenshot Grafana (Jalur Lengkap) |
| AI workflow | diagnosis LLM (mode!) + keputusan manusia | lembar kerja M7 bagian 9–10, `scenario_<X>.json` (`llm`, `llm_diagnosis`) |
| Governance | kontrol + celah | `M6_Governance_Security/latihan/m6_governance_checklist.md`, output `cek.py M6` |
| Skenario | ekspektasi vs aktual | `15_Execution_Evidence/11_scenarios/scenario_<X>.json`, `scenario_summary.md` |
| Modifikasi kelompok | file + bukti | lembar kerja M7 bagian 13 |

```bash
python 17_Praktikum/cek.py semua
```

**Kriteria selesai.** Setiap baris checklist punya bukti, atau ditandai "tidak dikerjakan".

---

### M8.2 — Isi kerangka 17 bagian

**Tujuan.** Menyusun alur presentasi dari masalah bisnis sampai pertimbangan produksi.

| Informasi | |
|---|---|
| File yang diedit | `latihan/m8_kerangka_presentasi.md` |
| Database impact | None |

**Struktur dan estimasi durasi** (presentasi 10 menit; untuk 7 menit, gabungkan bagian bertanda *):

| No | Bagian | Durasi | Bukti minimal |
|---|---|---|---|
| 1 | Business problem | 30 dtk | dampak bagi unit klaim / keuangan |
| 2 | Tujuan & kriteria keberhasilan | 20 dtk | ukuran keberhasilan yang bisa diperiksa |
| 3 | Arsitektur end-to-end | 45 dtk | diagram M1, komponen implemented vs konseptual ditandai |
| 4 | Data & model data* | 20 dtk | dataset sintetis, schema source → staging → warehouse |
| 5 | Ingestion: full, incremental, watermark, idempotency | 40 dtk | rerun 0 baris, watermark sebelum/sesudah |
| 6 | AI-assisted SQL | 30 dtk | contoh SQL AI + verifikasi; satu kesalahan AI yang tertangkap |
| 7 | Data quality & quality gate | 40 dtk | rule gagal, severity, keputusan gate |
| 8 | Anomaly detection* | 30 dtk | skor, threshold, flag; anomali ≠ penolakan |
| 9 | Orkestrasi* | 30 dtk | urutan task, retry/no-retry, DAG (bila ada) |
| 10 | Observability | 30 dtk | panel/alert atau tabel monitoring |
| 11 | AI integration: risk enrichment & diagnosis LLM | 45 dtk | mode LLM, fakta vs hipotesis, skor risiko advisory |
| 12 | Governance & security | 40 dtk | 3 kontrol + 1 celah jujur |
| 13 | Demo skenario M7: prediksi vs aktual, remediation, safe rerun | 90 dtk | `scenario_<X>.json` + lembar kerja M7 |
| 14 | Testing & validasi* | 20 dtk | output `cek.py`, ekspektasi step20 |
| 15 | Lessons learned & keterbatasan | 30 dtk | yang belum berhasil, risiko |
| 16 | Future improvements | 20 dtk | prioritas perbaikan |
| 17 | Production deployment considerations | 40 dtk | gap ke produksi (lihat Gap Analysis Part B) |

Total ±10 menit. Satu bagian tidak harus satu slide; 17 bagian bisa dipadatkan menjadi 8–10 slide.

<details><summary>Hint 1</summary>Mulai dari bagian 13 (demo skenario). Itulah inti presentasi; bagian lain menjelaskan mengapa hasilnya seperti itu.</details>
<details><summary>Hint 2</summary>Untuk setiap bagian, tulis satu kalimat klaim lalu satu bukti. Bila tidak ada bukti, ubah klaimnya menjadi "belum diverifikasi".</details>
<details><summary>Hint 3</summary>Pola per bagian: <em>Klaim</em> → <em>Bukti (angka/path/screenshot)</em> → <em>Makna bagi bisnis</em> → <em>Batasan</em>.</details>

Jika masih buntu setelah Hint 3, minta trainer menunjukkan solusi referensi.

**Kriteria selesai.** Semua 17 bagian terisi, tidak ada kata `TODO`.

---

### M8.3 — Implemented vs future improvements

**Tujuan.** Tidak mengklaim berlebihan. Tabel di bawah adalah status **proyek referensi trainer** (sumber:
[`PROJECT_STATUS.md`](../../PROJECT_STATUS.md), [`M8_Production_Readiness_Gap_Analysis.md`](../../18_M8_Presentation/M8_Production_Readiness_Gap_Analysis.md)).
Kelompok menyesuaikan dengan apa yang **benar-benar dijalankan** di laptopnya.

| Diimplementasikan & dijalankan | Belum / hanya rencana (future improvement) |
|---|---|
| Pipeline 19 task, composite watermark, safe rerun | Cloud Composer: rencana adaptasi, **tidak di-deploy** |
| 33 rule custom + ekspektasi GX, quality gate, quarantine | Rule disepakati dengan pemilik data bisnis (saat ini dirancang untuk data sintetis) |
| Robust seasonal + Isolation Forest (batch), risk model advisory | Validasi model independen, fairness testing, drift monitoring |
| Diagnosis LLM tervalidasi (REAL_API via OpenRouter pernah dijalankan; default OFFLINE_MOCK) | Provider Anthropic belum dijalankan; review vendor & privasi |
| 7 role least privilege, 36 governance checks, masking, audit log | Login per service, secret manager (saat ini `.env`), RLS |
| Prometheus + Grafana lokal (5 dashboard), alert terlihat di UI | Alertmanager receiver / on-call, HA, TLS |
| Airflow 2.10.5 lokal, 5 DAG | Orkestrator managed / HA |
| Streaming lokal (event log + outbox relay) | Kafka / Debezium / Docker: terblokir infrastruktur |
| Praktikum terverifikasi di macOS | Windows / Linux belum dijalankan |

**Kriteria selesai.** Bagian 15–17 kerangka memuat minimal dua item dari kolom kanan yang relevan bagi kelompok.

---

### M8.4 — Presentasi & diskusi

**Tujuan.** Menyampaikan cerita berbasis bukti dan menjawab pertanyaan.

| Jumlah kelompok | Presentasi | Diskusi | Catatan |
|---|---|---|---|
| 4 | 10 mnt | 5 mnt | struktur 17 bagian penuh |
| 5–6 | 7 mnt | 3–5 mnt | gabungkan bagian bertanda * |
| 7+ | 5 mnt | demo 2–3 kelompok terpilih | fokus bagian 1, 3, 13, 17 |

Detail jadwal 90 menit dipegang trainer (panduan fasilitasi M8).

**Contoh pertanyaan trainer** (bank pertanyaan lengkap dipegang trainer):

1. Bagaimana Anda tahu rerun tidak menggandakan data? Tunjukkan buktinya.
2. Mengapa watermark di-commit setelah reconciliation, bukan setelah extract?
3. Batch ditandai anomali tetapi tetap dipublikasi. Mengapa itu benar?
4. Skor Isolation Forest Anda negatif. Apa artinya?
5. Satu saran LLM yang Anda tolak: apa dan mengapa?
6. Apa yang tidak boleh masuk ke prompt LLM, dan bagaimana proyek mencegahnya?
7. SQL buatan AI terlihat benar. Bagaimana Anda memverifikasi grain dan join-nya?
8. Apa yang berubah bila data 100× lebih besar, atau dibutuhkan near-real-time?
9. Apa yang perlu dilakukan sebelum DAG ini berjalan di Cloud Composer?
10. Kontrol governance mana yang paling sulit diterapkan di organisasi Anda?

**Kriteria selesai.** Presentasi selesai dalam waktu; minimal dua pertanyaan dijawab dengan merujuk bukti.

---

### M8.5 — Penilaian & feedback

**Rubrik LAB** (dipakai trainer dan kelompok lain; skala 1–5):

| Kriteria | Bobot | 1 (kurang) | 3 (cukup) | 5 (sangat baik) |
|---|---|---|---|---|
| Pemahaman masalah bisnis | 15% | tidak jelas | jelas | jelas + dampak terukur |
| Bukti teknis | 25% | klaim tanpa bukti | ada output | prediksi vs aktual + angka |
| Peran AI & batasannya | 20% | AI dianggap selalu benar | menyebut batasan | menunjukkan contoh AI keliru + kontrolnya |
| Governance & keamanan | 20% | tidak dibahas | kontrol disebut | kontrol + celah yang jujur |
| Modifikasi kelompok | 10% | tidak ada | ada | ada + terverifikasi |
| Komunikasi | 10% | melebihi waktu | tepat waktu | tepat waktu + menjawab pertanyaan |

Alternatif 8 kategori (E1–E8) beserta pemetaannya ke rubrik ini:
[`M8_Technical_Assessment_Rubric.md`](../../18_M8_Presentation/M8_Technical_Assessment_Rubric.md). Trainer memilih
**satu** rubrik sebelum sesi.

Pengurang nilai yang selalu berlaku: mengklaim komponen konseptual (mis. Cloud Composer) sebagai sudah berjalan; tidak
menyebut mode LLM; menyajikan angka dari LAB/kunci sebagai hasil sendiri.

Feedback ditulis dengan format [`M8_Project_Feedback_Template.md`](../../18_M8_Presentation/M8_Project_Feedback_Template.md):
spesifik, berbasis bukti, diprioritaskan.

### Validasi

```bash
python 17_Praktikum/cek.py M8
```

> **Expected output:**

```text
✅ Kerangka presentasi (m8_kerangka_presentasi.md) — terisi
```

`FAIL` dengan pesan "… baris masih TODO" berarti masih ada bagian yang belum diisi. `cek.py M8` hanya memeriksa
kelengkapan; kualitas isi dinilai dengan rubrik.

### Troubleshooting

| Gejala | Kemungkinan penyebab | Cara memeriksa | Cara memperbaiki |
|---|---|---|---|
| `cek.py M8` masih FAIL | ada kata `TODO` tersisa | cari "TODO" di file | isi bagian tersebut |
| `cek.py` tidak ditemukan | terminal di dalam `latihan/` | `pwd` | kembali ke root proyek |
| Tidak ada `scenario_<X>.json` | step20 belum dijalankan | `cek.py M7` | kerjakan M7.14 |
| Angka di slide berbeda dengan DB | angka disalin dari LAB/contoh | bandingkan dengan lembar kerja M7 | pakai angka kelompok sendiri |

## 8. Ringkasan Modul

Kelompok menyusun dan menyampaikan presentasi 17 bagian berbasis bukti, memisahkan yang sudah diimplementasikan dari
rencana, dan menerima feedback. Tidak ada perubahan pada database atau sistem; satu-satunya file yang diubah adalah
kerangka presentasi.

## 9. Completion Checklist

- [ ] Checklist bukti M8.1 lengkap
- [ ] Kerangka 17 bagian terisi (`cek.py M8` lulus)
- [ ] Bagian implemented vs future jujur; Cloud Composer tidak diklaim berjalan
- [ ] Presentasi selesai dan feedback dicatat

## 10. Modul Berikutnya

Tidak ada — M8 adalah penutup. Kembali ke [panduan utama](../README.md) untuk ringkasan seluruh praktikum.
