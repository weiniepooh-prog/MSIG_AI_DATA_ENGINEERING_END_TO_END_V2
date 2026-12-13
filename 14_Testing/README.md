# 14 — Testing: Automated Test Suite (Modul M1–M7)

> Test suite lintas modul: unit (M1/M3/M5/M6), SQL (M2), streaming (M1), infra statis (M4), Airflow (M5),
> Streamlit (demo M7/M8), dan regression praktikum. Semua data **SINTETIS**.

## Tujuan

- Membuktikan setiap komponen bekerja sesuai klaim di dokumentasi (bukan sekadar "script jalan").
- Membedakan **unit test** (cepat, tanpa tulis DB) dan **integration test** (DB nyata, memodifikasi data sintetis).
- Menjadi jaring pengaman (regression) setelah peserta mengubah kode di praktikum.

## Prasyarat

- `.venv` terpasang (`make setup`), `pip install -e .`.
- Untuk integration test: PostgreSQL training hidup dan bootstrap sudah selesai (`make bootstrap`: data → db → load → full load → train).
  Bila DB tidak terjangkau, test bertanda `needs_db` otomatis **di-skip**.
- `test_airflow_dags.py` memakai virtualenv Airflow (`09_Airflow_Orchestration`, lihat `airflow.sh init`).
- `conftest.py` memaksa `LLM_MODE=OFFLINE_MOCK` → test **tidak** memanggil API LLM berbayar.

## Isi folder

Total **107 test** di 13 file (`--collect-only`, 2026-12-12): **57 unit/statis** + **50 integration** (`@pytest.mark.integration`).

| File | Jenis | Tujuan singkat | Tests |
|---|---|---|---|
| `conftest.py` | fixture | paksa `OFFLINE_MOCK`, penanda `needs_db` (skip bila DB mati) | — |
| `test_unit_synthetic.py` | unit | determinism per seed, V1≠V2 (schema sama), issue ter-inject & ground truth terpisah, V3 schema drift | 4 |
| `test_unit_security.py` | unit | redaksi secret/PII, deteksi & netralisasi prompt injection, pseudonymization, masking | 4 |
| `test_unit_schema_dq.py` | unit | schema drift (missing = breaking, added = warning), type violation, rules DQ, duplicate rule | 4 |
| `test_unit_ai.py` | unit | structured output LLM, label OFFLINE_MOCK, larangan leakage, fitur as-of, anomaly tanpa look-ahead, confusion matrix | 6 |
| `test_unit_praktikum_fixes.py` | unit/regression | bug yang ditemukan saat verifikasi `17_Praktikum` (log JSON angka besar, evidence LLM list), hook `extra_rules`, kelengkapan file lab per modul, paket peserta tanpa secret/key | 12 |
| `test_integration_pipeline.py` | integration | idempotency rerun, failed publish → watermark tetap → recovery, watermark guard, permission denied per role, cardinality label exporter | 8 |
| `test_airflow_dags.py` | statis (venv Airflow) | DagBag tanpa import error & 5 DAG, struktur & trigger rules main DAG | 2 |
| `test_sql_correctness.py` | integration (read-only) | M2: SQL salah vs benar terhadap referensi independen, fan-out, kolom sensitif ditolak, contoh dialect | 16 |
| `test_sql_secure_metadata.py` | unit (artefak) | M2/M6: metadata approved tanpa kolom restricted/connection detail, profil AI tersanitasi, sampling masking, isolasi workspace | 7 |
| `test_streaming_local_log.py` | unit + integration | offset monoton, partisi per key, replay/corrupt line, kontrak v1/v2; crash/restart, dedup, DLQ (DB) | 6 |
| `test_streaming_debezium_parser.py` | unit | parser envelope Debezium (op, tombstone, pesan invalid), apply idempoten & berurutan | 4 |
| `test_docker_compose_static.py` | statis | profile ada, image ter-pin, healthcheck, tanpa secret inline, port loopback, metadata DB Airflow terpisah | 7 |
| `test_app_pages.py` | integration (read-only) | Streamlit AppTest: semua halaman render, tombol tulis terkunci sampai konfirmasi, tanpa input SQL bebas | 27 |

## Cara menjalankan

Dari **root project**:

```bash
.venv/bin/python -m pytest 14_Testing/tests -q -m "not integration" -p no:warnings   # cepat, tanpa tulis DB (= make test-unit)
.venv/bin/python -m pytest 14_Testing/tests -q -p no:warnings                         # full suite (= make test); integration MENULIS data sintetis
.venv/bin/python -m pytest 14_Testing/tests --collect-only -q                         # hitung test per file
.venv/bin/python -m pytest 14_Testing/tests/test_sql_correctness.py -v                # satu file
```

Jangan menjalankan full suite bersamaan dengan DAG Airflow (keduanya menjalankan pipeline di DB yang sama).

## Output yang diharapkan

- Unit/statis: `57 passed, 50 deselected` (diverifikasi 2026-12-12).
- Full suite: `107 passed` — evidence `15_Execution_Evidence/14_testing/pytest_full_after_praktikum.log` (2026-12-03, rc=0).
  Ringkasan & hitungan per file: `15_Execution_Evidence/14_testing/pytest_summary.txt`.
- Catatan historis: run 2026-12-02 = 95 passed (sebelum `test_unit_praktikum_fixes.py` ditambahkan, +12).

## Istilah penting

| Istilah | Arti singkat |
|---|---|
| Unit test | Menguji satu fungsi secara terisolasi, tanpa DB/service |
| Integration test | Menguji beberapa komponen bersama terhadap PostgreSQL nyata |
| Marker (`-m`) | Label test; `-m "not integration"` melewati test integrasi |
| Fixture | Penyedia data/objek untuk test (mis. `tmp_path`, `engine`) |
| Regression test | Test yang mengunci bug yang pernah ditemukan agar tidak muncul lagi |
| AppTest | Utilitas Streamlit untuk menjalankan halaman tanpa browser |
| Idempotency | Rerun tanpa data baru menghasilkan state yang sama |

## Troubleshooting

| Gejala | Solusi |
|---|---|
| Banyak test `skipped` | DB tidak terjangkau → nyalakan PostgreSQL, cek `.env` |
| `test_airflow_dags` gagal | venv Airflow belum dibuat → `bash 09_Airflow_Orchestration/airflow.sh init` |
| `test_sql_correctness` gagal hasil kosong | warehouse belum terisi → jalankan full load |
| Integration test gagal setelah praktikum | jalankan ulang bootstrap atau `step04_full_load.py`, lalu ulangi |

## Selanjutnya →

[15_Execution_Evidence](../15_Execution_Evidence/README.md) — bukti eksekusi nyata (log, JSON, screenshot).
