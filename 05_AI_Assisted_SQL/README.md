# 05 — AI-Assisted SQL Engineering (Modul M2)

> Semua data **sintetis** untuk training. Tidak merepresentasikan data, arsitektur, atau kebijakan produksi MSIG.

## Tujuan
Menunjukkan cara memakai AI assistant (Claude Code) untuk **menulis, me-review, dan mengoptimasi SQL** secara aman:
AI hanya melihat **metadata yang sudah disetujui** dan **statistik agregat**, tidak pernah raw records, credential,
atau akses database. Semua klaim performa diukur (benchmark), bukan diasumsikan.

## Secure workflow

```text
Internal DB ──► approved metadata extractor (step06, role msig_metadata_preparer: catalog only)
            ──► security review (allowlist, hapus comment/host/DB name, leak check otomatis)
            ──► sanitized JSON (ai_workspace/approved_metadata/)
            ──► isolated AI workspace (Claude Code, deny .env / outputs / psql / network)
            ──► SQL generation (prompts/*.md → ai_workspace/generated_sql/)
            ──► human review (checklist di bawah + step06b pola kesalahan)
            ──► internal SQL execution (manusia, role msig_analyst: read-only, kolom PII tidak di-grant)
```

Kontrol ditegakkan oleh **permission**, bukan hanya prompt: role database (`msig_metadata_preparer` tidak bisa SELECT
baris; `msig_analyst` tidak bisa membaca `full_name/email/phone_number`), `.claude/settings.json` (deny Read/Bash), dan
tidak ada credential di folder `ai_workspace/`.

## Struktur

| Path | Isi |
|---|---|
| `step06_extract_metadata.py` | SQLAlchemy Inspector → schema, PK, FK, unique, index, relasi, dialect (internal + approved) |
| `step06b_validate_sql_pairs.py` | Eksekusi 7 pasangan SQL salah vs benar + referensi independen |
| `step06c_benchmark_sql.py` | Benchmark baseline vs optimized di DB benchmark (≈1.3 juta baris) + EXPLAIN ANALYZE |
| `step06d_run_dialect_examples.py` | Eksekusi contoh dialek PostgreSQL |
| `step07_sample_data.py` | Sampling internal read-only + masking / synthetic substitution |
| `step07b_profile_for_ai.py` | Profil internal + ringkasan statistik AI-approved (rare-value suppression) |
| `sql_safety.py` | Kebijakan kolom KEEP / MASK / GENERALIZE / EXCLUDE dari classification registry |
| `prompts/` | 6 prompt siap-copy + `_common_context.md` |
| `sql/wrong_vs_correct/` | SQL salah & benar + `pairs.yaml` (penjelasan + reference query) |
| `dialects/` | PostgreSQL (EXECUTED), Oracle & BigQuery (REFERENCE ONLY, NOT EXECUTED) |
| `ai_workspace/` | Satu-satunya folder yang boleh dibuka AI |
| `outputs/internal/` | Metadata lengkap, profil detail, sample — **INTERNAL ONLY** |

## Prasyarat
1. Database sudah di-setup dan full load sudah jalan (warehouse terisi):
   `.venv/bin/python 03_Database_Setup/step02_create_database_schema.py --bench` lalu pipeline full load
   (`.venv/bin/python 04_Data_Engineering_Fundamentals/step04_full_load.py` atau `make full`).
2. Untuk benchmark, load dataset large ke DB benchmark (aman, terpisah dari DB utama):
   `.venv/bin/python 03_Database_Setup/step03_load_source_data.py --version v1 --size large --db bench`

## Perintah (jalankan dari root project di terminal VS Code)

```bash
.venv/bin/python 05_AI_Assisted_SQL/step06_extract_metadata.py          # metadata internal + approved
.venv/bin/python 05_AI_Assisted_SQL/step07_sample_data.py --rows 200    # sample internal (masking)
.venv/bin/python 05_AI_Assisted_SQL/step07_sample_data.py --synthetic   # sample dengan synthetic substitution
.venv/bin/python 05_AI_Assisted_SQL/step07b_profile_for_ai.py           # profil internal + AI-approved
.venv/bin/python 05_AI_Assisted_SQL/step06b_validate_sql_pairs.py       # SQL salah vs benar
.venv/bin/python 05_AI_Assisted_SQL/step06c_benchmark_sql.py --runs 5   # benchmark terukur
.venv/bin/python 05_AI_Assisted_SQL/step06d_run_dialect_examples.py     # dialek PostgreSQL
.venv/bin/python -m pytest 14_Testing/tests/test_sql_*.py -v             # validasi otomatis
```

Memakai AI workspace:
```bash
cd 05_AI_Assisted_SQL/ai_workspace && claude
# paste isi prompts/_common_context.md + salah satu prompt, simpan hasil ke generated_sql/
```

## Input / Output

| Script | Input | Output |
|---|---|---|
| step06 | catalog `source`, `warehouse` | `outputs/internal/*`, `ai_workspace/approved_metadata/database_schema.json/.md`, `table_relationships.json`, `metadata_extraction_report.json` |
| step07 | `source.*` (role `msig_source_reader`) | `outputs/internal/samples/*.csv`, `sampling_report.json` |
| step07b | `source.*` | `outputs/internal/data_profile_internal.json`, `ai_workspace/approved_metadata/data_profile_ai_approved.json` |
| step06b | `warehouse.*` (role `msig_analyst`) | `15_Execution_Evidence/05_sql/sql_pairs_validation.json/.md` |
| step06c | DB `msig_ai_de_bench` | `15_Execution_Evidence/05_sql/benchmark_results.json/.md`, `plans/*.json` |
| step06d | `warehouse.*` | `15_Execution_Evidence/05_sql/dialect_examples_postgresql.json` |

## Hasil yang diharapkan (aktual tercatat di 15_Execution_Evidence/05_sql/)
- `metadata_extraction_report.json`: `status=PASS`, `row_access_check` = `DENIED`, `post_export_leak_check=CLEAN`.
- 7/7 pasangan SQL `PASS`: query benar = referensi independen; query salah berbeda (mis. fan-out +553%).
- Benchmark: semua kasus `logically_equivalent=true`; speed-up hanya diklaim jika terukur
  (kasus B3 sengaja dilaporkan **tanpa** perbaikan karena planner PostgreSQL sudah mengoptimasi).

## Checklist human review untuk SQL dari AI
1. Hanya objek/kolom dari approved schema? Tidak ada kolom PII?
2. Grain jelas? Tidak ada join fact-to-fact tanpa pre-aggregation?
3. NULL: `COALESCE` / `IS DISTINCT FROM` / `NULLIF` pada pembagian?
4. Filter tanggal: half-open range, time zone eksplisit, tanpa fungsi pada kolom yang difilter?
5. `DISTINCT` hanya pada business key, bukan pada measure?
6. Hasil diverifikasi dengan reference query (total = total fact)?
7. Dijalankan dengan role read-only (`msig_analyst`) — bukan owner.

## Istilah penting
- **Approved metadata** — metadata (schema, kolom, PK/FK, index) yang sudah disaring & di-review sebelum boleh dilihat AI.
- **Sanitized / AI-approved profile** — statistik agregat tanpa raw record; nilai langka disembunyikan (*rare-value suppression*).
- **Masking / synthetic substitution** — menyamarkan nilai sensitif, atau menggantinya dengan nilai sintetis.
- **KEEP / MASK / GENERALIZE / EXCLUDE** — kebijakan per kolom di `sql_safety.py` berdasarkan classification registry.
- **Fan-out** — join yang menggandakan baris (mis. fact-to-fact) sehingga total membengkak.
- **Grain** — arti satu baris hasil query; harus jelas sebelum agregasi.
- **EXPLAIN ANALYZE** — rencana eksekusi + waktu aktual dari PostgreSQL; dasar klaim optimasi.
- **Logically equivalent** — query baseline dan optimized menghasilkan data yang sama persis.
- **Dialect** — variasi SQL antar engine (PostgreSQL, Oracle, BigQuery).

## Common errors & troubleshooting
| Gejala | Penyebab | Solusi |
|---|---|---|
| `permission denied for table ...` saat step06 SELECT | Memang disengaja (role metadata-only) | Bukan error; lihat `row_access_check` |
| `Benchmark DB not loaded with v1/large` | DB benchmark kosong | Jalankan step03 `--size large --db bench` |
| Test `skipped: warehouse empty` | Full load belum jalan | Jalankan pipeline full load |
| `permission denied for column full_name` | Query mengakses PII sebagai analyst | Pakai `warehouse.v_customer_masked` / `customer_pseudo_id` |
| Timing benchmark berbeda tiap mesin | Cache, hardware | Bandingkan rasio, bukan angka absolut |

## Selanjutnya → `06_Data_Quality_Anomaly_Detection`
`06_Data_Quality_Anomaly_Detection` — profiling (YData), deterministic rules (Great Expectations) dan ML anomaly detection.
