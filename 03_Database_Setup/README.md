# 03_Database_Setup — Database, schema, roles

**Objective**: inisialisasi DB yang diotorisasi (lokal atau Supabase training) dengan 5 schema dan role least-privilege sejak awal. **Module**: M1, M6.

| File | Isi |
|---|---|
| `sql/01_create_schemas.sql` | source, staging, warehouse, monitoring, governance (+ REVOKE PUBLIC) |
| `sql/02_source_tables.sql`, `sql/03_staging_tables.sql` | **di-generate** dari `msig_de/contracts.py` oleh step02 |
| `sql/04_warehouse_tables.sql` | star schema + marts |
| `sql/05_monitoring_tables.sql`, `sql/06_governance_tables.sql` | telemetry, registry, audit |
| `sql/07_roles_and_grants.sql` | 7 role `msig_*`, column grants, masked views, view agregat quarantine |
| `step02_create_database_schema.py` | buat DB (LOCAL), terapkan SQL, laporan |
| `step03_load_source_data.py` | COPY CSV ke source, classification registry, tolak drift |

```bash
.venv/bin/python 03_Database_Setup/step02_create_database_schema.py --reset --bench
.venv/bin/python 03_Database_Setup/step03_load_source_data.py --version v1 --size medium
.venv/bin/python 03_Database_Setup/step03_load_source_data.py --version v1 --size large --db bench   # benchmark M2
```
**Expected**: objek per schema source 13 / staging 25 / warehouse 13 / monitoring 12 / governance 5; `LOADED total_rows 130760`. V3 → `SCHEMA_DRIFT` exit 2.
**Evidence**: `15_Execution_Evidence/03_database/`. **Supabase**: `DB_TARGET=SUPABASE` + `SUPABASE_DB_URL` (tidak membuat database; schema di DB `postgres`). **Catatan**: `--reset` menghapus 5 schema project (data sintetis saja).
Lihat [../01_Architecture/data_flow_and_security_boundaries.md](../01_Architecture/data_flow_and_security_boundaries.md). Next: `04_Data_Engineering_Fundamentals`.
