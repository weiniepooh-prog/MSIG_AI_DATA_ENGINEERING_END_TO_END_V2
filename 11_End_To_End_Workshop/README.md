# 11 — End-to-End Workshop: Skenario A–G + V3 (Modul M7)

## Tujuan
Menyatukan semua modul (M1–M6) dalam **skenario yang bisa diulang** dengan *expected vs actual*. Setiap skenario mengajarkan satu perilaku penting sistem data produksi: batch normal terpublikasi dengan watermark yang benar (A), data buruk diblokir lalu dipulihkan dengan aman (B), anomali diinvestigasi bukan ditolak (C), kegagalan teknis ditangani tanpa publikasi parsial (D), AI enrichment tetap advisory (E), kontrol keamanan terbukti (F), pipeline yang sama bekerja pada dataset lain (G), dan perubahan schema ditolak (V3).

## Prasyarat
- Bootstrap V1: step02 → step03 → step04 → step11 `--activate` → step13 `--activate` (atau `make bootstrap`).
- Dataset sintetis v2 & v3 sudah dibangkitkan (`make data` = `02_Synthetic_Data/step01_generate_synthetic_data.py --all`) — dipakai skenario G dan V3.
- DB benchmark sudah dibuat (`03_Database_Setup/step02_create_database_schema.py --bench`; `make db` juga melakukannya tetapi **me-reset** schema proyek) — dipakai skenario V3.
- User DB boleh membuat database: skenario G membuat/mereset DB terpisah `msig_ai_de_v2` (`<LOCAL_DB_NAME>_v2`), sehingga DB V1 tidak tersentuh.
- PostgreSQL hidup; `.env` berisi `PSEUDONYM_SALT` dan pengaturan LLM. Mode LLM dari `.env` (B dan D memakai REAL_API bila dikonfigurasi; ±1–2 menit per diagnosis; tanpa key → OFFLINE_MOCK).
- **Skenario mengubah data sintetis** (simulasi hari bisnis baru, injeksi cacat, perbaikan upstream). Jangan jalankan bersamaan dengan DAG Airflow pada DB yang sama.

## Isi folder
| File | Fungsi |
|---|---|
| `step20_run_end_to_end.py` | menjalankan skenario terpilih (default: semua), memeriksa ekspektasi, menyimpan evidence per skenario + ringkasan |

### Daftar skenario
| Skenario | Apa yang terjadi | Yang dipelajari | Hasil |
|---|---|---|---|
| **A** | batch normal → publish + watermark | run SUCCESS, watermark maju, rekonsiliasi PASS, tanpa double counting | 4/4 |
| **B** | DQ failure sistemik (`dq_failure`) → quarantine/block, incident, LLM, review; upstream fix → rerun | quality gate FAIL memblokir publish **dan** commit watermark, sehingga data yang ditahan ikut terpublikasi setelah perbaikan | 9/9 |
| **C** | volume spike & missing batch → alert & review (tidak diblokir) | anomali statistik = sinyal investigasi (human review + alert), bukan alasan menolak data | 8/8 |
| **D** | transient retry; fatal publish → FAILED, diagnosis, rerun aman | retry otomatis untuk error sementara; publish atomik (tidak ada publikasi parsial); prompt injection di log terdeteksi; safe rerun tanpa duplikat | 10/10 |
| **E** | AI risk enrichment advisory | klaim mendapat skor/kategori/versi model/timestamp; versi = versi ACTIVE di registry | 2/2 |
| **F** | security denial, masking, payload, audit | menjalankan step19: semua cek governance lulus, ≥10 operasi ditolak, audit tertulis | 3/3 |
| **G** | V2 capstone di DB terpisah `msig_ai_de_v2` dengan pipeline yang sama | kode yang sama (setup → load → full load → train → incremental) berjalan pada dataset lain | 2/2 |
| **V3** | schema drift ditolak | loader mendeteksi `SCHEMA_DRIFT` dan menolak load (exit 2) — data kontrak dilindungi | 1/1 |

## Cara menjalankan
Dari root project:
```bash
# semua skenario (sama dengan: make scenarios)
.venv/bin/python 11_End_To_End_Workshop/step20_run_end_to_end.py --scenarios A B C D E F G V3

# sebagian saja, mis. untuk sesi kelas
.venv/bin/python 11_End_To_End_Workshop/step20_run_end_to_end.py --scenarios A B
```
Nama skenario yang valid: `A B C D E F G V3`. Satu skenario yang error dicatat sebagai ekspektasi gagal lalu skenario berikutnya tetap dijalankan.

## Output yang diharapkan
- Di layar, per skenario: `Scenario A: 4/4 expectations met (…s)`; ekspektasi yang gagal ditampilkan dengan tanda ✗.
- `15_Execution_Evidence/11_scenarios/scenario_<X>.json` (detail: run, rekonsiliasi, watermark sebelum/sesudah, diagnosis, cek) + `scenario_summary.md` (dibangun ulang dari **semua** `scenario_*.json` yang ada, jadi menjalankan sebagian skenario tetap menghasilkan ringkasan lengkap).
- Exit code **0** bila semua ekspektasi terpenuhi, **6** bila ada yang gagal. Hasil tervalidasi: **39/39 ekspektasi terpenuhi**.
- Hasil skenario juga terlihat di Streamlit (`12_Application`) dan Grafana (`07_Pipeline_Reliability`).

## Istilah penting
| Istilah | Penjelasan |
|---|---|
| **Expected vs actual** | setiap skenario punya daftar ekspektasi tertulis; lulus hanya bila hasil nyata sama |
| **Quality gate / BLOCKED** | keputusan PASS/FAIL setelah cek DQ; FAIL → run BLOCKED, tidak ada publish |
| **Quarantine** | baris tidak valid disisihkan ke `staging.quarantine`, tidak masuk warehouse |
| **Guarded watermark** | watermark hanya di-commit setelah publish + rekonsiliasi sukses; saat blocked/failed tidak bergerak, sehingga data yang tertahan tidak hilang |
| **Safe rerun / idempotent** | menjalankan ulang tidak membuat duplikat (`claim_number` tetap unik) |
| **Transient vs fatal error** | transient (koneksi putus) → retry otomatis; fatal (permission denied) → run FAILED + incident |
| **Atomic publish** | publish all-or-nothing: gagal di tengah → tidak ada data parsial di warehouse |
| **Reconciliation** | extracted = published + quarantined + duplicates; selisih ≠ 0 → FAIL |
| **Schema drift** | struktur data source berubah dari kontrak (kolom hilang/baru/tipe berubah) |
| **Human-in-the-loop** | incident, anomali, dan diagnosis LLM selalu menunggu review manusia |

## Troubleshooting
| Gejala | Penyebab / solusi |
|---|---|
| Exit 6 | baca baris ✗ di layar dan `scenario_<X>.json`; pastikan bootstrap & model aktif |
| B/D gagal pada "validated LLM diagnosis" | cek API key / mode LLM; coba `LLM_MODE=OFFLINE_MOCK` di `.env` |
| G gagal | dataset v2 belum dibangkitkan atau user DB tidak boleh `CREATE DATABASE` |
| V3 gagal | dataset v3 atau DB bench belum ada (`make data`, `step02_create_database_schema.py --bench`) |
| E: tidak ada klaim ter-enrich | belum ada model risiko ACTIVE (step13 `--activate`) |

Validasi lengkap: [../16_Technical_Documentation/technical_validation_report.md](../16_Technical_Documentation/technical_validation_report.md).

## Selanjutnya → `12_Application`
