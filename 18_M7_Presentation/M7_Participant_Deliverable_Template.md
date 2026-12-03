# M7 — Participant Deliverable Template (handover ke M8)

> **Tidak menggantikan** lembar kerja resmi `17_Praktikum/M7_Workshop/latihan/m7_lembar_kerja_kelompok.md` — isi lembar kerja itu dulu. Template ini hanya merangkum bukti menjadi enam blok (O1–O6) yang langsung dipindahkan ke `M8_Participant_Final_Presentation_Template.pptx`.
> Data sintetis. Jangan menempelkan isi `.env`, kunci, password, atau payload karantina. Status "Passed" hanya dengan bukti.

**Kelompok:** ______ **Anggota & peran:** ______ **Skenario:** ______ **Track:** Core / Full **Mode LLM:** OFFLINE_MOCK / REAL_API

## Pemetaan ke lembar kerja resmi
| Blok | Sumber di lembar kerja | Slide M8 |
|---|---|---|
| O1 | §1 Masalah bisnis | Problem & solution |
| O2 | §3 Hasil aktual | Working implementation |
| O3 | §2 Prediksi + §3 Hasil aktual | Validation evidence |
| O4 | §4 Diagnosis + checklist governance | Governance |
| O5 | §5 Perbaikan & rerun | Demo |
| O6 | §6 Prototipe kelompok + refleksi | Limitations & improvements |

## O1 — Solution overview
- Masalah bisnis (1 kalimat): ______
- Komponen yang dipakai (centang): ☐ ingest ☐ SQL/marts ☐ DQ gate ☐ DETECT ☐ ENRICH ☐ DIAGNOSE ☐ DAG/runner ☐ monitoring ☐ governance ☐ app
- Posisi skenario di arsitektur (task/jalur DAG): ______

## O2 — Execution evidence
| Langkah | Perintah yang dijalankan | Output kunci | Path bukti | Status |
|---|---|---|---|---|
| Ingestion | | | | |
| SQL | | | | |
| Data quality | | | | |
| AI (DETECT/ENRICH/DIAGNOSE) | | | | |
| Workflow | | | | |
| Monitoring | | | | |
| Application | | | | |

## O3 — Scenario results
| Expectation | Prediksi | Aktual | Bukti (`scenario_<X>.json` / screenshot) | Status |
|---|---|---|---|---|
| | | | | |
| | | | | |
| | | | | |

Jika memakai bukti rekaman trainer, tulis **RECORDED** — bukan "live".

## O4 — Governance
| Kontrol | Cara diverifikasi | Hasil | Celah yang tersisa |
|---|---|---|---|
| Rahasia tidak terekspos | | | |
| Konteks LLM tersanitasi | | | |
| Akses (role) | | | |
| Audit trail | | | |
| Human review | | | |

## O5 — Demo talking points (maks. 5 poin, 7–8 menit total di M8)
1. Alur: ______
2. Nilai AI (dan batasnya): ______
3. Kegagalan yang terjadi dan bagaimana dikendalikan: ______
4. Kontrol yang terbukti: ______
5. Bukti yang akan ditunjukkan (live / RECORDED): ______

## O6 — Lessons & next steps
- Tantangan: ______
- Keterbatasan (data, model, monitoring, governance): ______
- Modifikasi kelompok (jika ada) dan hasilnya: ______
- Perbaikan yang diusulkan sebelum produksi: ______

## Ceklis penyerahan
☐ Lembar kerja resmi terisi ☐ `scenario_<X>.json` tersimpan ☐ 2–3 screenshot tanpa rahasia/username ☐ Mode LLM dilabeli ☐ `python 17_Praktikum/cek.py M7` dijalankan ☐ Blok O1–O6 siap dipindah ke template M8
