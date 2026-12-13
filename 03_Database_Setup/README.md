# 03 — Database, Schema, Roles (Modul M1, M6)

> Semua data **SINTETIS** untuk training.

## Tujuan
Menginisialisasi database yang diotorisasi (PostgreSQL lokal, atau project Supabase khusus training) dengan
**5 schema** dan **role least-privilege sejak awal**, lalu memuat dataset sintetis ke schema `source`.
Penting karena keamanan (M6) dimulai saat setup — bukan ditambahkan di akhir — dan semua stage berikutnya
membaca/menulis ke schema yang dibuat di sini.

## Prasyarat
- **PostgreSQL 16 hidup** dan bisa diakses: `brew services start postgresql@16`, cek dengan `pg_isready`.
  User PostgreSQL yang dipakai butuh hak `CREATEDB` + `CREATEROLE` (role `msig_*` bersifat cluster-wide).
- **`.env` sudah diisi** (salin dari `.env.example`): `DB_TARGET=LOCAL`, `LOCAL_DB_HOST`, `LOCAL_DB_PORT`,
  `LOCAL_DB_NAME`, `LOCAL_DB_USER`, `LOCAL_DB_PASSWORD`, `PSEUDONYM_SALT`. Untuk Supabase: `DB_TARGET=SUPABASE` + `SUPABASE_DB_URL`.
  Untuk `make db`, isi juga `GRAFANA_PG_PASSWORD` (dipakai `create_readonly_logins.py`).
- **step01 sudah dijalankan** (`02_Synthetic_Data`): CSV ada di `02_Synthetic_Data/output/<v>/<size>/source/`.

Urutan bootstrap: step01 → **step02 → step03** (folder ini) → step04 (`04_...`) → step11 → step13.

## Isi folder

| File | Isi |
|---|---|
| `sql/01_create_schemas.sql` | source, staging, warehouse, monitoring, governance (+ REVOKE PUBLIC) |
| `sql/02_source_tables.sql`, `sql/03_staging_tables.sql` | **di-generate** dari `msig_de/contracts.py` oleh step02 (jangan diedit manual) |
| `sql/04_warehouse_tables.sql` | star schema + marts |
| `sql/05_monitoring_tables.sql`, `sql/06_governance_tables.sql` | telemetry, registry, audit |
| `sql/07_roles_and_grants.sql` | 7 role `msig_*` (NOLOGIN), column grants, masked views, view agregat quarantine |
| `step02_create_database_schema.py` | buat DB (LOCAL), terapkan SQL berurutan, verifikasi jumlah objek, laporan |
| `step03_load_source_data.py` | cek kontrak schema CSV (tolak drift), TRUNCATE + COPY CSV ke `source`, classification registry |

## Cara menjalankan
Dari root proyek. Kedua script dijalankan **manual / via `make`** (tidak dipanggil otomatis oleh pipeline).

```bash
# 1) buat DB + 5 schema + roles + grants; --reset = DROP 5 schema project dulu; --bench = buat juga DB benchmark
.venv/bin/python 03_Database_Setup/step02_create_database_schema.py --reset --bench
# 2) muat dataset ke schema source (DB utama)
.venv/bin/python 03_Database_Setup/step03_load_source_data.py --version v1 --size medium
# (opsional, M2) muat dataset large ke DB benchmark msig_ai_de_bench
.venv/bin/python 03_Database_Setup/step03_load_source_data.py --version v1 --size large --db bench   # benchmark M2
```

Argumen: step02 `[--reset] [--bench]`; step03 `--version v1|v2|v3`, `--size small|medium|large`,
`--db primary|bench` (default `primary`). Tanpa `--version/--size` dipakai env `DATASET_VERSION/DATASET_SIZE` lalu `config.yaml`.

Setara dengan target `make`:

```bash
make db                                # step02 --reset --bench + 13_Infrastructure/native/create_readonly_logins.py
make load                              # step03 --version v1 --size medium (default)
make load VERSION=v2 SIZE=small        # pilih dataset lain
```

**Catatan**: `--reset` (dan `make db`) menghapus 5 schema project — semua data di dalamnya hilang (data sintetis saja).
Setelah load ulang, jalankan ulang full load (step04) agar warehouse sesuai dengan source baru.

## Output yang diharapkan
- **step02**: objek per schema source 13 / staging 25 / warehouse 13 / monitoring 12 / governance 5; file
  `sql/02_source_tables.sql` dan `sql/03_staging_tables.sql` di-render ulang; laporan
  `15_Execution_Evidence/03_database/schema_setup_report.json`.
- **step03**: `LOADED total_rows 130760` (V1 medium); `governance.column_classification` terisi; laporan
  `15_Execution_Evidence/03_database/load_report_<v>_<size>_<db>.json`. Contoh ringkas:

  ```json
  {"status": "LOADED", "version": "v1", "size": "medium", "database": "primary",
   "total_rows": 130760, "classified_columns": 117}
  ```
- V3 → `SCHEMA_DRIFT` exit 2 (perilaku yang diharapkan: loader menolak data yang tidak sesuai kontrak).

**Evidence**: `15_Execution_Evidence/03_database/`.
**Supabase**: `DB_TARGET=SUPABASE` + `SUPABASE_DB_URL` (tidak membuat database; schema dibuat di DB `postgres`).

## Istilah penting
- **Schema** — "folder" logis di dalam database. Lima schema: `source` (simulasi sistem operasional), `staging` (raw + typed per run), `warehouse` (star schema + marts), `monitoring` (telemetri run), `governance` (registry, audit).
- **DDL** — perintah SQL pembuat struktur (`CREATE TABLE`, `CREATE VIEW`…).
- **Data contract** — definisi kolom/tipe resmi di `msig_de/contracts.py`; DDL source/staging di-generate dari sini.
- **Role / grant** — identitas akses di PostgreSQL dan hak yang diberikan padanya (sampai level kolom).
- **Least privilege** — setiap stage hanya punya hak minimum (mis. `msig_analyst` tidak bisa membaca kolom PII).
- **Masked view** — view yang menyembunyikan/menyamarkan kolom sensitif.
- **Classification registry** — daftar klasifikasi tiap kolom (mis. RESTRICTED) di `governance.column_classification`.
- **Schema drift** — struktur CSV berbeda dari kontrak; ditolak dengan exit code 2.
- **COPY** — perintah PostgreSQL untuk bulk-load CSV dengan cepat.

## Troubleshooting
| Gejala | Solusi |
|---|---|
| `connection refused` / `could not connect to server` | `pg_isready`; `brew services start postgresql@16` |
| `Required environment variable ... is not set` | buat `.env` dari `.env.example` lalu isi |
| `role "msig_..." does not exist` / permission denied | jalankan step02; setelah tabel baru, terapkan ulang grants: `psql -d msig_ai_de -f 03_Database_Setup/sql/07_roles_and_grants.sql` |
| `DB_TARGET=SUPABASE but SUPABASE_DB_URL is empty` | isi Session pooler URI; key REST bukan kredensial Postgres |
| `SCHEMA_DRIFT` exit 2 saat load V3 | perilaku yang diharapkan (V3 = eksplorasi drift) |
| `FileNotFoundError` saat step03 | jalankan step01 dulu untuk versi/size tersebut |

Lebih lengkap: [../16_Technical_Documentation/troubleshooting.md](../16_Technical_Documentation/troubleshooting.md).
Lihat juga [../01_Architecture/data_flow_and_security_boundaries.md](../01_Architecture/data_flow_and_security_boundaries.md) (materi M6).

## Selanjutnya → `04_Data_Engineering_Fundamentals`
Jalankan full load pertama (step04) untuk mengisi `staging` dan `warehouse`.
