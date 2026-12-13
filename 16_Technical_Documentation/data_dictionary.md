# Data Dictionary — MSIG AI for Data Engineering

Dokumen ini mendeskripsikan **setiap table dan view yang benar-benar ada** di database PostgreSQL proyek, dikelompokkan per schema (`source`, `staging`, `warehouse`, `monitoring`, `governance`). Untuk setiap table dijelaskan purpose, grain, primary key (PK), foreign key (FK), kolom (type, nullable, classification, business definition, allowed values), sumber data, writer (module/function yang menulis), reader, dan downstream usage. Dokumen ini juga memuat ERD, source-to-target mapping, dan cara memverifikasi dictionary terhadap database aktual. Semua data bersifat **SYNTHETIC**.

- **Audience:** Data Engineer baru, trainer, peserta M1–M8, reviewer governance, analis yang menulis SQL ke warehouse.
- **Prerequisites:** Database sudah dibuat dan dimuat (`make db` → `make load` → `make full`; lihat [step_by_step_execution.md](step_by_step_execution.md) dan [EXECUTION_LIFECYCLES.md](EXECUTION_LIFECYCLES.md#b-initial-environment-setup)). Untuk menjalankan query verifikasi: terminal di **repo root**, virtual environment `.venv`.
- **Last verified:** 2026-12-13 (kolom, type, nullability, PK/FK, dan jumlah baris diambil read-only dari `information_schema` / `pg_constraint` pada database lokal; writer/reader diverifikasi dengan grep source code).

> **Definisi singkat istilah yang dipakai di dokumen ini**
> - **Grain** — arti satu baris dalam table (mis. "satu baris = satu klaim per run").
> - **Primary key (PK)** — kolom yang nilainya unik dan tidak NULL untuk setiap baris.
> - **Foreign key (FK)** — kolom yang merujuk PK table lain. "Enforced" = dijaga constraint database; "logical" = hanya relasi bisnis, tidak dijaga database.
> - **Surrogate key** — kunci buatan warehouse (`*_key`, IDENTITY) yang terpisah dari ID sistem sumber.
> - **Writer / Reader** — kode yang menulis (INSERT/UPDATE/COPY/UPSERT) / membaca (SELECT) table.
> - **UPSERT** — `INSERT ... ON CONFLICT DO UPDATE`: insert bila baru, update bila sudah ada.
> - **Classification** — label sensitivitas kolom: `PUBLIC` < `INTERNAL` < `CONFIDENTIAL` < `RESTRICTED`, plus tag `PERSONAL` (berkaitan dengan orang) dan `SENSITIVE` (kategori khusus: kesehatan, finansial).

## Daftar Isi

1. [Data contract vs data dictionary vs actual DB schema vs business glossary](#1-data-contract-vs-data-dictionary-vs-actual-db-schema-vs-business-glossary)
2. [Cara membaca dan memverifikasi dokumen ini](#2-cara-membaca-dan-memverifikasi-dokumen-ini)
3. [Inventaris table per schema](#3-inventaris-table-per-schema)
4. [Entity Relationship Diagram (ERD)](#4-entity-relationship-diagram-erd)
5. [Schema `source`](#5-schema-source)
6. [Schema `staging`](#6-schema-staging)
7. [Schema `warehouse`](#7-schema-warehouse)
8. [Schema `monitoring`](#8-schema-monitoring)
9. [Schema `governance`](#9-schema-governance)
10. [Source-to-target mapping](#10-source-to-target-mapping)
11. [Proses: membangun dan memvalidasi physical schema dari data contract (A–L)](#11-proses-membangun-dan-memvalidasi-physical-schema-dari-data-contract-al)
12. [Discrepancy dan known gaps](#12-discrepancy-dan-known-gaps)

---

## 1. Data contract vs data dictionary vs actual DB schema vs business glossary

Empat artefak ini sering tertukar. Di proyek ini masing-masing punya lokasi dan peran berbeda:

| Artefak | Lokasi di repo | Isi | Siapa yang memakai | Apakah ditegakkan otomatis? |
|---|---|---|---|---|
| **Data contract** | [msig_de/contracts.py](../msig_de/contracts.py) (`TABLES`, `LOAD_ORDER`, `VALID_VALUES`) | Kesepakatan struktur 11 table sistem sumber: nama kolom, type, nullable, classification, deskripsi, PK, business key, FK yang di-enforce | `step02` (generate DDL), `step03` (validasi CSV + registry classification), `msig_de/schema_validation.py` (deteksi schema drift per run), `msig_de/quality.py` (domain values) | **Ya** — schema drift menolak load (`SCHEMA_DRIFT`) dan task `schema_validation` |
| **Data dictionary** | Dokumen ini | Penjelasan *semua* table (bukan hanya source): purpose, grain, writer, reader, lineage, definisi bisnis | Manusia (engineer, trainer, peserta, auditor) | Tidak — dokumentasi; harus diverifikasi ulang terhadap DB (bagian 2) |
| **Actual DB schema** | PostgreSQL `information_schema` / `pg_catalog`; DDL di [03_Database_Setup/sql/](../03_Database_Setup/sql/) dan [streaming/sql/01_stream_tables.sql](../04_Data_Engineering_Fundamentals/streaming/sql/01_stream_tables.sql) | Struktur fisik yang benar-benar ada (type, constraint, index, GRANT) | Database engine, semua kode | **Ya** — constraint PK/FK/UNIQUE/CHECK dan GRANT ditegakkan PostgreSQL |
| **Business glossary** | [business_definitions.md](business_definitions.md) | Arti istilah bisnis dan rumus metrik (approval rate, loss ratio, lapse rate, dll.) | Analis, manajemen, trainer | Tidak — rumus diimplementasikan di [refresh_data_marts.sql](../04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql) |

Hubungan keempatnya:

```mermaid
flowchart LR
    C["Data contract - msig_de/contracts.py"] -->|generate_source_ddl + render_staging_ddl| S["Actual DB schema - source + staging"]
    W["DDL manual - 04_warehouse / 05_monitoring / 06_governance"] --> S2["Actual DB schema - warehouse + monitoring + governance"]
    C -->|register_classification| R["governance.column_classification"]
    S --> D["Data dictionary - dokumen ini"]
    S2 --> D
    R --> D
    G["Business glossary - business_definitions.md"] --> D
```

Penjelasan: hanya schema `source` dan `staging` (`raw_*`, `stg_*`) yang **di-generate dari contract**; schema `warehouse`, `monitoring`, `governance` ditulis sebagai DDL manual. Karena itu perubahan contract otomatis tercermin di source/staging (setelah `step02` dijalankan ulang), tetapi perubahan warehouse harus diubah manual di DDL **dan** di `UPSERTS` [msig_de/warehouse.py](../msig_de/warehouse.py).

## 2. Cara membaca dan memverifikasi dokumen ini

**Konvensi kolom tabel:**

- **Type** ditulis seperti di catalog PostgreSQL (`TIMESTAMPTZ` = `timestamp with time zone`, `DOUBLE` = `double precision`).
- **Nullable**: `N` = NOT NULL, `Y` = boleh NULL.
- **Classification** untuk schema `source` berasal dari contract dan tercatat di registry `governance.column_classification`. Untuk schema lain registry **tidak** berisi baris (registry hanya `schema_name = 'source'`, 117 kolom); label di sana ditandai **(turunan)** = diturunkan dokumen ini dari kolom source asalnya, atau `INTERNAL` untuk metadata teknis. Penegakan akses sesungguhnya dilakukan oleh GRANT di [07_roles_and_grants.sql](../03_Database_Setup/sql/07_roles_and_grants.sql), bukan oleh label.
- **Allowed values** untuk kolom status berasal dari `contracts.VALID_VALUES` (dicek oleh rule DQ) atau dari deskripsi contract. Untuk table non-contract, nilai yang ditulis "teramati" adalah nilai yang ditemukan di database 2026-12-13, bukan constraint.

**Verifikasi ulang terhadap database (read-only).** Jalankan dari repo root dengan `.venv`:

```bash
# Working directory: repo root · Environment: .venv
.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql(\"SELECT table_schema, table_name, table_type FROM information_schema.tables WHERE table_schema IN ('source','staging','warehouse','monitoring','governance') ORDER BY 1,2\").to_string())"
```

Perintah di atas membaca catalog (tidak mengubah apa pun) dan mencetak daftar table/view. **Expected output:** 71 baris — 68 `BASE TABLE` dan 3 `VIEW` (`monitoring.v_quarantine_counts`, `warehouse.v_claims_analyst`, `warehouse.v_customer_masked`). Bila jumlahnya berbeda, bandingkan dengan bagian 3 dan catat discrepancy.

```bash
# Kolom satu table (ganti nilai table_schema / table_name sesuai kebutuhan)
.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql(\"SELECT column_name, data_type, is_nullable, column_default FROM information_schema.columns WHERE table_schema='warehouse' AND table_name='fact_claim' ORDER BY ordinal_position\").to_string())"

# PK / FK / UNIQUE / CHECK semua schema proyek
.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql(\"SELECT n.nspname, c.relname, con.contype, pg_get_constraintdef(con.oid) FROM pg_constraint con JOIN pg_class c ON c.oid=con.conrelid JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname IN ('source','staging','warehouse','monitoring','governance') ORDER BY 1,2,3\").to_string())"
```

`contype`: `p` = primary key, `f` = foreign key, `u` = unique, `c` = check. Snapshot 2026-12-13: 88 constraint.

Visualisasi interaktif yang sama tersedia di **Streamlit → B. Initial Setup → Database Explorer & ERD** (`make app`, http://127.0.0.1:8501).

## 3. Inventaris table per schema

Jumlah baris adalah **snapshot 2026-12-13** di database lokal (setelah full load, ±80 run incremental, skenario workshop). Nilai ini akan berbeda di environment Anda; gunakan sebagai orde besaran, bukan expected value.

**Schema `source`** (13 objek)

| Table | Type | PK | Snapshot baris | Detail |
|---|---|---|---|---|
| `agents` | BASE TABLE | `agent_id` | 90 | [§5.1](#51-sourceagents) |
| `beneficiaries` | BASE TABLE | `beneficiary_id` | 6,536 | [§5.5](#55-sourcebeneficiaries) |
| `claim_assessments` | BASE TABLE | `assessment_id` | 17,071 | [§5.9](#59-sourceclaim_assessments) |
| `claim_investigation_outcomes` | BASE TABLE | `claim_id` | 15,582 | [§5.11](#511-sourceclaim_investigation_outcomes) |
| `claim_settlements` | BASE TABLE | `settlement_id` | 14,852 | [§5.10](#510-sourceclaim_settlements) |
| `claims` | BASE TABLE | `claim_id` | 18,559 | [§5.8](#58-sourceclaims) |
| `customers` | BASE TABLE | `customer_id` | 3,316 | [§5.3](#53-sourcecustomers) |
| `outbox_events` | BASE TABLE | `event_id` | 3,818 | [§5.12](#512-sourceoutbox_events-bukan-bagian-contract) |
| `policies` | BASE TABLE | `policy_id` | 4,200 | [§5.4](#54-sourcepolicies) |
| `premium_payments` | BASE TABLE | `payment_id` | 23,777 | [§5.7](#57-sourcepremium_payments) |
| `premium_schedules` | BASE TABLE | `schedule_id` | 29,987 | [§5.6](#56-sourcepremium_schedules) |
| `products` | BASE TABLE | `product_id` | 12 | [§5.2](#52-sourceproducts) |
| `simulation_clock` | BASE TABLE | `clock_id` | 1 | [§5.13](#513-sourcesimulation_clock-bukan-bagian-contract) |

**Schema `staging`** (28 objek)

| Table | Type | PK | Snapshot baris | Detail |
|---|---|---|---|---|
| `elt_claims_clean` | BASE TABLE | `claim_id` | 0 | [§6.5](#65-stagingelt_claims_clean) |
| `enriched_claims` | BASE TABLE | `run_id, claim_id` | 21,581 | [§6.4](#64-stagingenriched_claims) |
| `quarantine` | BASE TABLE | `quarantine_id` | 6,997 | [§6.3](#63-stagingquarantine) |
| `raw_<table>` (11 table) | BASE TABLE | — (tidak ada) | 405,855 (total) | [§6.1](#61-family-stagingraw_table-11-table) |
| `stg_<table>` (11 table) | BASE TABLE | (`_run_id`, pk contract) | 405,855 (total) | [§6.2](#62-family-stagingstg_table-11-table) |
| `stream_claim_events` | BASE TABLE | `event_id` | 3,983 | [§6.6](#66-table-demo-streaming-stagingstream_-m1) |
| `stream_consumer_offsets` | BASE TABLE | `consumer_group, topic, partition_no` | 6 | [§6.6](#66-table-demo-streaming-stagingstream_-m1) |
| `stream_outbox_relay_progress` | BASE TABLE | `relay_name` | 1 | [§6.6](#66-table-demo-streaming-stagingstream_-m1) |

**Schema `warehouse`** (13 objek)

| Table | Type | PK | Snapshot baris | Detail |
|---|---|---|---|---|
| `dim_agent` | BASE TABLE | `agent_key` | 90 | [§7.2](#72-warehousedim_agent) |
| `dim_customer` | BASE TABLE | `customer_key` | 3,306 | [§7.3](#73-warehousedim_customer) |
| `dim_date` | BASE TABLE | `date_key` | 5,844 | [§7.5](#75-warehousedim_date) |
| `dim_policy` | BASE TABLE | `policy_key` | 4,151 | [§7.4](#74-warehousedim_policy) |
| `dim_product` | BASE TABLE | `product_key` | 12 | [§7.1](#71-warehousedim_product) |
| `fact_claim` | BASE TABLE | `claim_id` | 18,061 | [§7.6](#76-warehousefact_claim) |
| `fact_premium_payment` | BASE TABLE | `payment_id` | 23,321 | [§7.7](#77-warehousefact_premium_payment) |
| `fact_premium_schedule` | BASE TABLE | `schedule_id` | 29,688 | [§7.8](#78-warehousefact_premium_schedule) |
| `mart_claims_monthly` | BASE TABLE | `year_month, product_code, region` | 1,638 | [§7.9](#79-data-mart-warehousemart_) |
| `mart_policy_performance` | BASE TABLE | `product_code, agent_region` | 96 | [§7.9](#79-data-mart-warehousemart_) |
| `mart_premium_collection_monthly` | BASE TABLE | `year_month, product_code, payment_frequency` | 861 | [§7.9](#79-data-mart-warehousemart_) |
| `v_claims_analyst` | VIEW | — | 18,061 | [§7.10](#710-view-masked-untuk-analis) |
| `v_customer_masked` | VIEW | — | 3,306 | [§7.10](#710-view-masked-untuk-analis) |

**Schema `monitoring`** (12 objek)

| Table | Type | PK | Snapshot baris | Detail |
|---|---|---|---|---|
| `alerts` | BASE TABLE | `alert_id` | 870 | [§8.10](#810-monitoringalerts) |
| `anomaly_results` | BASE TABLE | `anomaly_id` | 1,148 | [§8.7](#87-monitoringanomaly_results) |
| `batch_metrics` | BASE TABLE | `batch_date` | 581 | [§8.6](#86-monitoringbatch_metrics) |
| `dq_results` | BASE TABLE | `result_id` | 1,921 | [§8.8](#88-monitoringdq_results) |
| `incidents` | BASE TABLE | `incident_id` | 21 | [§8.11](#811-monitoringincidents) |
| `metrics` | BASE TABLE | `metric_id` | 2,476 | [§8.5](#85-monitoringmetrics) |
| `pipeline_runs` | BASE TABLE | `run_id` | 83 | [§8.1](#81-monitoringpipeline_runs) |
| `reconciliation` | BASE TABLE | `recon_id` | 240 | [§8.9](#89-monitoringreconciliation) |
| `task_runs` | BASE TABLE | `run_id, task_id, attempt` | 1,502 | [§8.2](#82-monitoringtask_runs) |
| `v_quarantine_counts` | VIEW | — | 8 | [§8.12](#812-monitoringv_quarantine_counts-view) |
| `watermark_pending` | BASE TABLE | `run_id, table_name` | 913 | [§8.4](#84-monitoringwatermark_pending) |
| `watermarks` | BASE TABLE | `table_name` | 11 | [§8.3](#83-monitoringwatermarks) |

**Schema `governance`** (5 objek)

| Table | Type | PK | Snapshot baris | Detail |
|---|---|---|---|---|
| `audit_log` | BASE TABLE | `audit_id` | 147 | [§9.2](#92-governanceaudit_log) |
| `column_classification` | BASE TABLE | `schema_name, table_name, column_name` | 117 | [§9.1](#91-governancecolumn_classification) |
| `human_review` | BASE TABLE | `review_id` | 50 | [§9.4](#94-governancehuman_review) |
| `llm_interactions` | BASE TABLE | `interaction_id` | 21 | [§9.5](#95-governancellm_interactions) |
| `model_registry` | BASE TABLE | `model_name, model_version` | 8 | [§9.3](#93-governancemodel_registry) |


## 4. Entity Relationship Diagram (ERD)

### 4.1 ERD schema `source` (sistem operasional sintetis)

Garis tegas (`--`) = FK **enforced** oleh database (hanya 3: `policies.customer_id`, `beneficiaries.policy_id`, `premium_schedules.policy_id`). Garis putus-putus (`..`) = relasi **logical** yang sengaja tidak di-enforce karena mensimulasikan feed pihak ketiga; integritasnya diperiksa oleh rule DQ (mis. `CLM_POLICY_EXISTS`, `PAY_POLICY_EXISTS`, `POL_PRODUCT_CODE_VALID`).

```mermaid
erDiagram
    customers ||--o{ policies : "customer_id (FK enforced)"
    policies ||--o{ beneficiaries : "policy_id (FK enforced)"
    policies ||--o{ premium_schedules : "policy_id (FK enforced)"
    products ||..o{ policies : "product_code (logical)"
    agents ||..o{ policies : "agent_id (logical)"
    premium_schedules ||..o{ premium_payments : "schedule_id (logical)"
    policies ||..o{ premium_payments : "policy_id (logical)"
    policies ||..o{ claims : "policy_id (logical)"
    claims ||..o| claim_assessments : "claim_id (logical)"
    claims ||..o| claim_settlements : "claim_id (logical)"
    claims ||..o| claim_investigation_outcomes : "claim_id (logical)"
    customers {
        int customer_id PK
        varchar customer_code
        varchar national_id
    }
    policies {
        int policy_id PK
        varchar policy_number
        int customer_id FK
        varchar product_code
        int agent_id
    }
    claims {
        int claim_id PK
        varchar claim_number
        int policy_id
        numeric claimed_amount
        varchar claim_status
    }
    premium_payments {
        int payment_id PK
        int schedule_id
        int policy_id
        varchar payment_reference
    }
```

### 4.2 ERD star schema `warehouse`

Star schema = satu table **fact** (angka/peristiwa bisnis) dikelilingi table **dimension** (konteks: siapa, apa, kapan). Semua FK di bawah **enforced** (`REFERENCES`).

```mermaid
erDiagram
    dim_customer ||--o{ dim_policy : customer_key
    dim_product ||--o{ dim_policy : product_key
    dim_agent ||--o{ dim_policy : agent_key
    dim_policy ||--o{ fact_claim : policy_key
    dim_customer ||--o{ fact_claim : customer_key
    dim_product ||--o{ fact_claim : product_key
    dim_agent ||--o{ fact_claim : agent_key
    dim_date ||--o{ fact_claim : "submission_date_key, incident_date_key"
    dim_policy ||--o{ fact_premium_schedule : policy_key
    dim_product ||--o{ fact_premium_schedule : product_key
    dim_date ||--o{ fact_premium_schedule : due_date_key
    dim_policy ||--o{ fact_premium_payment : policy_key
    dim_customer ||--o{ fact_premium_payment : customer_key
    dim_product ||--o{ fact_premium_payment : product_key
    dim_date ||--o{ fact_premium_payment : "payment_date_key, due_date_key"
    fact_claim {
        int claim_id PK
        bigint policy_key FK
        int submission_date_key FK
        numeric claimed_amount
        numeric claim_risk_score
    }
    fact_premium_payment {
        int payment_id PK
        bigint policy_key FK
        numeric paid_amount
        int days_late
    }
    fact_premium_schedule {
        int schedule_id PK
        bigint policy_key FK
        numeric due_amount
    }
    dim_policy {
        bigint policy_key PK
        int policy_id
        bigint customer_key FK
    }
```

Catatan: `fact_premium_payment.schedule_id` **tidak** ber-FK ke `fact_premium_schedule` (dipakai lewat LEFT JOIN saat publish). Data mart (`mart_*`) tidak punya FK — mart adalah hasil agregasi yang dibangun ulang penuh (TRUNCATE + INSERT).

### 4.3 Lineage antar schema (ringkas)

```mermaid
flowchart LR
    CSV["CSV sintetis - 02_Synthetic_Data"] -->|step03 COPY| SRC[("source.*")]
    SIM["msig_de/simulator.py"] -->|INSERT/UPDATE| SRC
    SRC -->|etl.extract + load_raw| RAW[("staging.raw_*")]
    RAW -->|etl.transform| STG[("staging.stg_*")]
    STG -->|quality.evaluate| Q[("staging.quarantine")]
    STG -->|risk.score_run + write_enrichment| ENR[("staging.enriched_claims")]
    STG -->|warehouse.publish UPSERTS| WH[("warehouse dim + fact")]
    ENR --> WH
    WH -->|refresh_data_marts.sql| MART[("warehouse.mart_*")]
    STG -->|anomaly.compute_batch_metrics| BM[("monitoring.batch_metrics")]
    BM -->|anomaly_model.infer| AR[("monitoring.anomaly_results")]
    SRC -->|simulator._outbox| OB[("source.outbox_events")]
    OB -->|streaming producer + consumer| STR[("staging.stream_*")]
```

Detail lineage per task ada di [MASTER Bab 16](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#16-master-data-lineage-dan-data-handoff); worked example satu klaim end-to-end ada di [WORKED_EXAMPLES.md](WORKED_EXAMPLES.md).

## 5. Schema `source`

**Purpose schema:** mensimulasikan database operasional sistem polis/klaim (OLTP). Ini titik awal semua data. Hanya role `msig_source_reader` (baca) dan pemilik DB yang menyentuhnya; pipeline mengekstrak dengan role `msig_staging_processor`.

**Ciri umum 11 table contract** (berlaku untuk 5.1–5.11):

- **Definisi:** [msig_de/contracts.py](../msig_de/contracts.py) `TABLES`; DDL di-generate oleh `generate_source_ddl()` ke [02_source_tables.sql](../03_Database_Setup/sql/02_source_tables.sql) dan dieksekusi `03_Database_Setup/step02_create_database_schema.py`.
- **Index:** setiap table punya `ix_<table>_updated_at_pk (updated_at, <pk>)` untuk ekstraksi incremental composite watermark.
- **Source data:** CSV sintetis `02_Synthetic_Data/output/<versi>/<size>/source/<table>.csv` (`PATHS.dataset_dir`) dari [02_Synthetic_Data/step01_generate_synthetic_data.py](../02_Synthetic_Data/step01_generate_synthetic_data.py) (`msig_de/synthetic.py`).
- **Writer (initial load):** `03_Database_Setup/step03_load_source_data.py::load` — validasi kolom CSV terhadap contract (`schema_validation.validate_columns`), `TRUNCATE` semua table source (termasuk `outbox_events`, `simulation_clock`), lalu `COPY` sesuai `LOAD_ORDER`.
- **Writer (operasional/simulasi):** [msig_de/simulator.py](../msig_de/simulator.py) (detail per table di bawah).
- **Reader utama:** `msig_de/etl.py::extract` (role `msig_staging_processor`, `SELECT ... FROM source.<t> WHERE (updated_at, pk) > (:wm_ts, :wm_pk) AND updated_at <= :upper ORDER BY updated_at, pk`) dan `etl.source_availability` (role `msig_source_reader`).
- **Downstream:** `staging.raw_<t>` → `staging.stg_<t>` (bagian 6).
- **Kolom `created_at` / `updated_at`:** `updated_at` adalah kolom watermark (komponen pertama composite watermark bersama PK).
- **Kolom "Business definition"** dikutip apa adanya (English) dari deskripsi di `contracts.py` agar tetap identik dengan source of truth; untuk kolom ber-domain diberi definisi singkat Bahasa Indonesia. **Allowed values** bertanda (`VALID_VALUES`) berasal dari `contracts.VALID_VALUES` (dipakai rule DQ seperti `POL_STATUS_VALID`, `CLM_STATUS_VALID`, `PAY_STATUS_VALID`, `ASM_DECISION_VALID`); lainnya dari deskripsi contract dan **tidak** dijaga CHECK constraint.

### 5.1 `source.agents`

- **Purpose:** master agen penjualan asuransi. **Grain:** satu baris = satu agen.
- **PK:** `agent_id` · **Business key:** `agent_code` · **FK:** — (direferensikan secara logical oleh `policies.agent_id`).
- **Writer:** hanya `step03 load` (tidak disimulasikan). **Reader:** `etl.extract`; `05_AI_Assisted_SQL/step06c_benchmark_sql.py`; Streamlit (`12_Application/learning/viz.py`).
- **Downstream:** `stg_agents` → `warehouse.dim_agent` → `mart_policy_performance.agent_region`.

| Column | Type | Nullable | Classification | Business definition | Allowed values |
|---|---|---|---|---|---|
| `agent_id` | INTEGER | N | INTERNAL | Surrogate key of agent | — |
| `agent_code` | VARCHAR(20) | N | INTERNAL | Business agent code AGT-##### | — |
| `agent_name` | VARCHAR(120) | Y | CONFIDENTIAL · PERSONAL | Agent full name | — |
| `region` | VARCHAR(40) | Y | INTERNAL | Sales region | — |
| `branch_city` | VARCHAR(60) | Y | INTERNAL | Branch city | — |
| `channel` | VARCHAR(30) | Y | INTERNAL | Saluran distribusi agen | `AGENCY`, `BANCASSURANCE`, `DIGITAL` |
| `hire_date` | DATE | Y | INTERNAL | Agent hire date | — |
| `agent_status` | VARCHAR(20) | Y | INTERNAL | Status agen | `ACTIVE`, `INACTIVE` |
| `created_at` | TIMESTAMPTZ | N | INTERNAL | Row creation time in source | — |
| `updated_at` | TIMESTAMPTZ | N | INTERNAL | Last modification time (watermark column) | — |

### 5.2 `source.products`

- **Purpose:** katalog produk asuransi. **Grain:** satu baris = satu produk.
- **PK:** `product_id` · **Business key:** `product_code` · **FK:** — (direferensikan logical oleh `policies.product_code`; tidak ada FK karena `product_code` di policies berupa free text dari sistem admin).
- **Writer:** hanya `step03 load`. **Reader:** `etl.extract`; Streamlit **D. End-to-End Pipeline Execution → Operasi Asuransi (simulasi)** (`02_operations.py`); `simulator.issue_policy` (membaca `premium_rate`; `ValueError` bila kode tidak dikenal).
- **Downstream:** `stg_products` → `warehouse.dim_product` (business key `product_code` dipakai lookup `dim_policy.product_key`).

| Column | Type | Nullable | Classification | Business definition | Allowed values |
|---|---|---|---|---|---|
| `product_id` | INTEGER | N | PUBLIC | Surrogate key | — |
| `product_code` | VARCHAR(20) | N | PUBLIC | Product code e.g. HS-GOLD | — |
| `product_name` | VARCHAR(120) | N | PUBLIC | Marketing name | — |
| `product_line` | VARCHAR(30) | N | PUBLIC | Lini produk | `LIFE`, `HEALTH`, `CRITICAL_ILLNESS`, `ACCIDENT`, `UNIT_LINK`, `EDUCATION` |
| `coverage_type` | VARCHAR(40) | Y | PUBLIC | Coverage description | — |
| `min_sum_assured` | NUMERIC(18,2) | Y | PUBLIC | Minimum sum assured (IDR) | — |
| `max_sum_assured` | NUMERIC(18,2) | Y | PUBLIC | Maximum sum assured (IDR) | — |
| `premium_rate` | NUMERIC(10,6) | Y | INTERNAL | Annual premium as fraction of sum assured | — |
| `waiting_period_days` | INTEGER | Y | PUBLIC | Waiting period before claims allowed | — |
| `product_status` | VARCHAR(20) | Y | PUBLIC | Status produk | `ACTIVE`, `DISCONTINUED` |
| `created_at` | TIMESTAMPTZ | N | INTERNAL | Row creation time | — |
| `updated_at` | TIMESTAMPTZ | N | INTERNAL | Last modification time | — |

### 5.3 `source.customers`

- **Purpose:** pemegang polis (orang sintetis). **Grain:** satu baris = satu customer record (satu orang bisa punya >1 record → rule `CUS_DUPLICATE_PERSON`).
- **PK:** `customer_id` · **Business key:** `customer_code` · **FK:** — (direferensikan oleh `policies.customer_id`, FK enforced).
- **Writer:** `step03 load`; `simulator.register_customer` (demo operasi). **Reader:** `etl.extract`; `05_AI_Assisted_SQL/step06_extract_metadata.py` (metadata saja, bukan nilai); `step19_execute_governance_checks.py` (uji akses ditolak); `17_Praktikum/cek.py` M6 (uji role auditor ditolak).
- **Downstream:** `stg_customers` → `warehouse.dim_customer` (national_id **tidak** dipublish; diganti `customer_pseudo_id`).
- **Protection rule di registry:** `national_id` = PSEUDONYMIZE; `full_name`, `email`, `phone_number`, `address_line`, `date_of_birth` = MASK; kolom CONFIDENTIAL·PERSONAL = GENERALIZE.

| Column | Type | Nullable | Classification | Business definition | Allowed values |
|---|---|---|---|---|---|
| `customer_id` | INTEGER | N | INTERNAL | Surrogate key | — |
| `customer_code` | VARCHAR(20) | N | INTERNAL | Business customer code CUS-######## | — |
| `full_name` | VARCHAR(120) | Y | RESTRICTED · PERSONAL | Customer full name | — |
| `national_id` | VARCHAR(20) | Y | RESTRICTED · PERSONAL | Synthetic 16-digit national ID (NIK-like) | — |
| `date_of_birth` | DATE | Y | RESTRICTED · PERSONAL | Date of birth | — |
| `gender` | VARCHAR(10) | Y | CONFIDENTIAL · PERSONAL | Jenis kelamin | `M`, `F` |
| `email` | VARCHAR(120) | Y | RESTRICTED · PERSONAL | Email (example.* domains only) | — |
| `phone_number` | VARCHAR(20) | Y | RESTRICTED · PERSONAL | Mobile phone 08xxxxxxxxxx | — |
| `address_line` | VARCHAR(200) | Y | RESTRICTED · PERSONAL | Street address | — |
| `city` | VARCHAR(60) | Y | CONFIDENTIAL · PERSONAL | City | — |
| `province` | VARCHAR(60) | Y | INTERNAL | Province | — |
| `region` | VARCHAR(40) | Y | INTERNAL | Region grouping | — |
| `occupation` | VARCHAR(60) | Y | CONFIDENTIAL · PERSONAL | Occupation | — |
| `income_band` | VARCHAR(20) | Y | CONFIDENTIAL · PERSONAL · SENSITIVE | Income band | — |
| `marital_status` | VARCHAR(20) | Y | CONFIDENTIAL · PERSONAL | Status pernikahan | `SINGLE`, `MARRIED`, `DIVORCED`, `WIDOWED` |
| `registration_date` | DATE | Y | INTERNAL | Customer registration date | — |
| `created_at` | TIMESTAMPTZ | N | INTERNAL | Row creation time | — |
| `updated_at` | TIMESTAMPTZ | N | INTERNAL | Last modification time | — |

### 5.4 `source.policies`

- **Purpose:** polis yang diterbitkan. **Grain:** satu baris = satu polis.
- **PK:** `policy_id` · **Business key:** `policy_number` · **FK enforced:** `customer_id` → `source.customers.customer_id` (`fk_policies_customer_id`). Logical: `product_code` → products, `agent_id` → agents.
- **Writer:** `step03 load`; `simulator.issue_policy`. **Reader:** `etl.extract`; `step06c_benchmark_sql.py`.
- **Downstream:** `stg_policies` → `warehouse.dim_policy`; juga dipakai `risk.load_reference` (sum_assured, start_date) lewat `stg_policies`.

| Column | Type | Nullable | Classification | Business definition | Allowed values |
|---|---|---|---|---|---|
| `policy_id` | INTEGER | N | INTERNAL | Surrogate key | — |
| `policy_number` | VARCHAR(30) | N | CONFIDENTIAL | Business policy number POL-YYYY-######## | — |
| `customer_id` | INTEGER | N | INTERNAL | Policyholder (FK customers) | — |
| `product_code` | VARCHAR(20) | Y | PUBLIC | Product code (validated against products; no FK) | — |
| `agent_id` | INTEGER | Y | INTERNAL | Selling agent | — |
| `application_date` | DATE | Y | INTERNAL | Application date | — |
| `issue_date` | DATE | Y | INTERNAL | Issue date | — |
| `start_date` | DATE | Y | INTERNAL | Coverage start | — |
| `end_date` | DATE | Y | INTERNAL | Coverage end | — |
| `sum_assured` | NUMERIC(18,2) | Y | CONFIDENTIAL | Sum assured (IDR) | — |
| `annual_premium` | NUMERIC(18,2) | Y | CONFIDENTIAL | Annualized premium (IDR) | — |
| `payment_frequency` | VARCHAR(20) | Y | INTERNAL | Frekuensi pembayaran premi | `ANNUAL`, `MONTHLY`, `QUARTERLY`, `SEMI_ANNUAL` (`VALID_VALUES`) |
| `policy_status` | VARCHAR(20) | Y | INTERNAL | Status polis | `ACTIVE`, `LAPSED`, `MATURED`, `TERMINATED` (`VALID_VALUES`) |
| `created_at` | TIMESTAMPTZ | N | INTERNAL | Row creation time | — |
| `updated_at` | TIMESTAMPTZ | N | INTERNAL | Last modification time | — |

### 5.5 `source.beneficiaries`

- **Purpose:** penerima manfaat polis. **Grain:** satu baris = satu beneficiary per polis.
- **PK:** `beneficiary_id` · **FK enforced:** `policy_id` → `source.policies.policy_id` (`fk_beneficiaries_policy_id`).
- **Writer:** hanya `step03 load`. **Reader:** `etl.extract`.
- **Downstream:** `stg_beneficiaries` saja — **tidak dipublish ke warehouse** dan tidak punya custom DQ rule.

| Column | Type | Nullable | Classification | Business definition | Allowed values |
|---|---|---|---|---|---|
| `beneficiary_id` | INTEGER | N | INTERNAL | Surrogate key | — |
| `policy_id` | INTEGER | N | INTERNAL | Policy (FK) | — |
| `full_name` | VARCHAR(120) | Y | RESTRICTED · PERSONAL | Beneficiary name | — |
| `relationship` | VARCHAR(20) | Y | CONFIDENTIAL · PERSONAL | Hubungan beneficiary dengan tertanggung | `SPOUSE`, `CHILD`, `PARENT`, `SIBLING` |
| `share_pct` | NUMERIC(5,2) | Y | CONFIDENTIAL | Benefit share percentage | — |
| `date_of_birth` | DATE | Y | RESTRICTED · PERSONAL | Beneficiary DOB | — |
| `created_at` | TIMESTAMPTZ | N | INTERNAL | Row creation time | — |
| `updated_at` | TIMESTAMPTZ | N | INTERNAL | Last modification time | — |

### 5.6 `source.premium_schedules`

- **Purpose:** jadwal cicilan premi per polis dalam jendela histori. **Grain:** satu baris = satu cicilan (`policy_id`, `installment_no`).
- **PK:** `schedule_id` · **Business key:** (`policy_id`, `installment_no`) · **FK enforced:** `policy_id` → `source.policies.policy_id`.
- **Writer:** `step03 load`; `simulator.simulate_batch` dan `simulator.record_payment` (UPDATE `schedule_status = 'PAID'`, `updated_at`). **Reader:** `etl.extract`; `02_operations.py`.
- **Downstream:** `stg_premium_schedules` → `warehouse.fact_premium_schedule` → `mart_premium_collection_monthly`.

| Column | Type | Nullable | Classification | Business definition | Allowed values |
|---|---|---|---|---|---|
| `schedule_id` | INTEGER | N | INTERNAL | Surrogate key | — |
| `policy_id` | INTEGER | N | INTERNAL | Policy (FK) | — |
| `installment_no` | INTEGER | N | INTERNAL | Installment sequence within window | — |
| `due_date` | DATE | N | INTERNAL | Due date | — |
| `due_amount` | NUMERIC(18,2) | N | CONFIDENTIAL | Amount due (IDR) | — |
| `schedule_status` | VARCHAR(20) | Y | INTERNAL | Status cicilan premi | `PAID`, `OVERDUE`, `PENDING` |
| `created_at` | TIMESTAMPTZ | N | INTERNAL | Row creation time | — |
| `updated_at` | TIMESTAMPTZ | N | INTERNAL | Last modification time | — |

### 5.7 `source.premium_payments`

- **Purpose:** transaksi pembayaran premi dari feed payment gateway. **Grain:** satu baris = satu transaksi pembayaran (duplikat `payment_reference` = kiriman ulang).
- **PK:** `payment_id` · **Business key:** `payment_reference` · **FK:** — (logical ke `premium_schedules.schedule_id` dan `policies.policy_id`, sengaja tidak di-enforce).
- **Writer:** `step03 load`; `simulator.simulate_batch`, `simulator.record_payment`. **Reader:** `etl.extract`; `step06c_benchmark_sql.py`.
- **Downstream:** `stg_premium_payments` → `warehouse.fact_premium_payment`; reconciliation table `premium_payments` (amount `paid_amount`).

| Column | Type | Nullable | Classification | Business definition | Allowed values |
|---|---|---|---|---|---|
| `payment_id` | INTEGER | N | INTERNAL | Surrogate key | — |
| `schedule_id` | INTEGER | Y | INTERNAL | Related schedule (not enforced) | — |
| `policy_id` | INTEGER | Y | INTERNAL | Related policy (not enforced) | — |
| `payment_date` | DATE | Y | INTERNAL | Date paid | — |
| `paid_amount` | NUMERIC(18,2) | Y | CONFIDENTIAL | Amount paid (IDR) | — |
| `payment_method` | VARCHAR(30) | Y | INTERNAL | Metode pembayaran premi | `AUTO_DEBIT`, `VIRTUAL_ACCOUNT`, `CREDIT_CARD`, `E_WALLET` |
| `payment_status` | VARCHAR(20) | Y | INTERNAL | Status transaksi pembayaran | `FAILED`, `REVERSED`, `SUCCESS` (`VALID_VALUES`) |
| `payment_reference` | VARCHAR(40) | Y | CONFIDENTIAL | Gateway reference (duplicates = resent records) | — |
| `created_at` | TIMESTAMPTZ | N | INTERNAL | Row creation time | — |
| `updated_at` | TIMESTAMPTZ | N | INTERNAL | Last modification time | — |

### 5.8 `source.claims`

- **Purpose:** klaim yang masuk lewat feed claims intake. **Grain:** satu baris = satu klaim (versi terkini; status berubah lewat UPDATE yang memajukan `updated_at`).
- **PK:** `claim_id` · **Business key:** `claim_number` · **FK:** — (logical ke `policies.policy_id`, sengaja tidak di-enforce).
- **Writer:** `step03 load`; `simulator.simulate_batch` (INSERT klaim baru, termasuk injeksi skenario `dq_failure`, `volume_spike`, `missing_batch`, `duplicate_surge`, `late_batch`; UPDATE `claim_status`); `simulator.submit_claim`. Remediation (UPDATE nominal/status yang rusak): `11_End_To_End_Workshop/step20_run_end_to_end.py`, `09_Airflow_Orchestration/validate_airflow.py`, `17_Praktikum/M5_AI_Pipeline_Workflow/perbaiki_upstream.sql`.
- **Reader:** `etl.extract`; `etl.source_availability` (freshness `max(updated_at)`); `04_Data_Engineering_Fundamentals/streaming/cdc/debezium_consumer.py`; `step06c_benchmark_sql.py`; `17_Praktikum/cek.py` (M1 row count, M2.4 query benchmark).
- **Downstream:** `stg_claims` → `warehouse.fact_claim`, `monitoring.batch_metrics`, `staging.enriched_claims`; reconciliation table `claims` (amount `claimed_amount`).

| Column | Type | Nullable | Classification | Business definition | Allowed values |
|---|---|---|---|---|---|
| `claim_id` | INTEGER | N | INTERNAL | Surrogate key | — |
| `claim_number` | VARCHAR(30) | N | CONFIDENTIAL | Business claim number CLM-YYYYMMDD-###### | — |
| `policy_id` | INTEGER | Y | INTERNAL | Claimed policy (not enforced) | — |
| `claim_type` | VARCHAR(30) | Y | CONFIDENTIAL · SENSITIVE | Jenis klaim | `ACCIDENT`, `CRITICAL_ILLNESS`, `DEATH`, `DISABILITY`, `HOSPITALIZATION`, `OUTPATIENT`, `SURGERY` (`VALID_VALUES`) |
| `incident_date` | DATE | Y | CONFIDENTIAL | Date of incident | — |
| `submission_date` | DATE | Y | INTERNAL | Business date the claim was submitted | — |
| `claimed_amount` | NUMERIC(18,2) | Y | CONFIDENTIAL | Amount claimed (IDR) | — |
| `diagnosis_code` | VARCHAR(10) | Y | RESTRICTED · PERSONAL · SENSITIVE | ICD-10-like code (health data) | — |
| `hospital_name` | VARCHAR(120) | Y | CONFIDENTIAL | Provider name | — |
| `hospital_city` | VARCHAR(60) | Y | INTERNAL | Provider city | — |
| `claim_status` | VARCHAR(20) | Y | INTERNAL | Status proses klaim | `APPROVED`, `REJECTED`, `SETTLED`, `SUBMITTED`, `UNDER_ASSESSMENT` (`VALID_VALUES`) |
| `created_at` | TIMESTAMPTZ | N | INTERNAL | Time the record reached the source system | — |
| `updated_at` | TIMESTAMPTZ | N | INTERNAL | Last modification time (watermark column) | — |

### 5.9 `source.claim_assessments`

- **Purpose:** keputusan assessment klaim (diharapkan satu per klaim). **Grain:** satu baris = satu assessment.
- **PK:** `assessment_id` · **Business key:** `claim_id` · **FK:** — (logical ke `claims.claim_id`).
- **Writer:** `step03 load`; `simulator.simulate_batch`. **Reader:** `etl.extract`.
- **Downstream:** `stg_claim_assessments` → kolom `assessed_amount`, `decision`, `assessment_date` di `warehouse.fact_claim` (langkah `fact_claim_lifecycle`).

| Column | Type | Nullable | Classification | Business definition | Allowed values |
|---|---|---|---|---|---|
| `assessment_id` | INTEGER | N | INTERNAL | Surrogate key | — |
| `claim_id` | INTEGER | Y | INTERNAL | Assessed claim | — |
| `assessor_code` | VARCHAR(20) | Y | INTERNAL | Assessor code | — |
| `assessment_date` | DATE | Y | INTERNAL | Decision date | — |
| `assessed_amount` | NUMERIC(18,2) | Y | CONFIDENTIAL | Approved amount (IDR) | — |
| `decision` | VARCHAR(20) | Y | INTERNAL | Keputusan assessment | `APPROVED`, `REJECTED` (`VALID_VALUES`) |
| `decision_reason` | VARCHAR(60) | Y | CONFIDENTIAL | Reason code | — |
| `created_at` | TIMESTAMPTZ | N | INTERNAL | Row creation time | — |
| `updated_at` | TIMESTAMPTZ | N | INTERNAL | Last modification time | — |

### 5.10 `source.claim_settlements`

- **Purpose:** pembayaran klaim yang disetujui. **Grain:** satu baris = satu settlement.
- **PK:** `settlement_id` · **Business key:** `claim_id` · **FK:** — (logical ke `claims.claim_id`).
- **Writer:** `step03 load`; `simulator.simulate_batch`. **Reader:** `etl.extract`.
- **Downstream:** `stg_claim_settlements` → `settled_amount`, `settlement_date`, `days_to_settle` di `warehouse.fact_claim`. `bank_account_number` (RESTRICTED·PERSONAL·SENSITIVE, protection EXCLUDE) **tidak** dipublish.

| Column | Type | Nullable | Classification | Business definition | Allowed values |
|---|---|---|---|---|---|
| `settlement_id` | INTEGER | N | INTERNAL | Surrogate key | — |
| `claim_id` | INTEGER | Y | INTERNAL | Settled claim | — |
| `settlement_date` | DATE | Y | INTERNAL | Payment date | — |
| `settled_amount` | NUMERIC(18,2) | Y | CONFIDENTIAL | Amount paid (IDR) | — |
| `settlement_method` | VARCHAR(30) | Y | INTERNAL | Metode pembayaran klaim | `BANK_TRANSFER`, `DIRECT_BILLING` |
| `bank_account_number` | VARCHAR(30) | Y | RESTRICTED · PERSONAL · SENSITIVE | Beneficiary bank account | — |
| `created_at` | TIMESTAMPTZ | N | INTERNAL | Row creation time | — |
| `updated_at` | TIMESTAMPTZ | N | INTERNAL | Last modification time | — |

### 5.11 `source.claim_investigation_outcomes`

- **Purpose:** hasil investigasi khusus historis, baru diketahui beberapa minggu setelah submission. Dipakai sebagai **label** (target) model risiko klaim (sintetis, edukatif).
- **Grain:** satu baris = satu klaim yang diinvestigasi. **PK:** `claim_id` · **FK:** — (logical ke `claims.claim_id`).
- **Writer:** hanya `step03 load`. **Reader:** `etl.extract`.
- **Downstream:** `stg_claim_investigation_outcomes` → dibaca `msig_de/risk.py::train` sebagai label `special_investigation_flag` (dengan `label_cutoff_date`). **Tidak** dipublish ke warehouse dan **dilarang** menjadi fitur (`risk.assert_no_leakage`).

| Column | Type | Nullable | Classification | Business definition | Allowed values |
|---|---|---|---|---|---|
| `claim_id` | INTEGER | N | INTERNAL | Investigated claim | — |
| `outcome_date` | DATE | N | INTERNAL | Date the outcome became known | — |
| `special_investigation_flag` | SMALLINT | N | CONFIDENTIAL | 1 = required special investigation | — |
| `outcome_category` | VARCHAR(40) | Y | CONFIDENTIAL | Kategori hasil investigasi khusus | `CLEARED`, `MISREPRESENTATION`, `INFLATED_BILLING`, `PRE_EXISTING_CONDITION` |
| `created_at` | TIMESTAMPTZ | N | INTERNAL | Row creation time | — |
| `updated_at` | TIMESTAMPTZ | N | INTERNAL | Last modification time | — |

### 5.12 `source.outbox_events` (bukan bagian contract)

- **Purpose:** *transactional outbox* untuk konsep streaming M1 — event bisnis ditulis dalam transaksi yang sama dengan baris bisnis, sehingga tidak terjadi dual-write inconsistency. **Grain:** satu baris = satu event bisnis.
- **PK:** `event_id` (UUID) · **FK:** — · **Index:** `ix_outbox_unpublished (created_at) WHERE published_at IS NULL`.
- **DDL:** `OUTBOX_DDL` di `03_Database_Setup/step02_create_database_schema.py`.
- **Writer:** `msig_de/simulator.py::_outbox` (dipanggil `simulate_batch`, `submit_claim`, `record_payment`); di-TRUNCATE oleh `step03 load`.
- **Reader:** `04_Data_Engineering_Fundamentals/streaming/producer.py::relay_outbox`; `run_streaming_demo.py`; Streamlit **D → Operasi Asuransi (simulasi)**.
- **Downstream:** `staging.stream_claim_events` (via local log / Kafka). Demo **tidak pernah** menulis `published_at` (progres disimpan di `staging.stream_outbox_relay_progress`).

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `event_id` | UUID | N | INTERNAL | UUID event (idempotency key untuk consumer) |
| `aggregate_type` | VARCHAR(40) | N | INTERNAL | Jenis entitas: `claim`, `premium_payment` (teramati); kode juga menulis `customer`, `policy` |
| `aggregate_id` | BIGINT | N | INTERNAL | PK entitas bisnis (claim_id / payment_id) |
| `event_type` | VARCHAR(60) | N | INTERNAL | `ClaimSubmitted`, `ClaimStatusChanged`, `PremiumPaid` (teramati); `CustomerRegistered`, `PolicyIssued` dari `register_customer` / `issue_policy` |
| `schema_version` | SMALLINT | N | INTERNAL | Versi skema payload event (default 1) |
| `payload` | JSONB | N | CONFIDENTIAL (turunan) | Isi event JSON (ringkasan baris bisnis) |
| `created_at` | TIMESTAMPTZ | N | INTERNAL | Waktu event ditulis, satu transaksi dengan baris bisnis |
| `published_at` | TIMESTAMPTZ | Y | INTERNAL | Tidak diisi oleh demo (relay menyimpan progres di `staging.stream_outbox_relay_progress`) |

### 5.13 `source.simulation_clock` (bukan bagian contract)

- **Purpose:** jam bisnis simulasi; setiap batch operasional memajukan satu hari bisnis agar kedatangan data kontinu. **Grain:** tepat satu baris (`CHECK (clock_id = 1)`).
- **PK:** `clock_id`. **DDL:** `OUTBOX_DDL` di step02.
- **Writer:** `simulator.advance_clock` (INSERT pertama kali, lalu UPDATE). **Reader:** `simulator.current_clock`, `simulator._sim_ts`; Streamlit **D → Operasi Asuransi (simulasi)**.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `clock_id` | SMALLINT | N | INTERNAL | Selalu 1 (CHECK clock_id = 1) — tabel satu baris |
| `business_date` | DATE | N | INTERNAL | Hari bisnis simulasi saat ini; maju satu hari tiap `simulator.advance_clock` |
| `updated_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu jam simulasi terakhir dimajukan |

## 6. Schema `staging`

**Purpose schema:** zona kerja per run — landing mentah, data bertipe yang sudah dicek, karantina, hasil enrichment AI, dan table demo streaming. Semua table ditulis role `msig_staging_processor` (GRANT SELECT/INSERT/UPDATE/DELETE/TRUNCATE di seluruh schema `staging`); `msig_publisher` membaca baris valid untuk publish.

### 6.1 Family `staging.raw_<table>` (11 table)

- **Purpose:** *raw zone* / landing — salinan apa adanya hasil ekstraksi satu run. Semua kolom bisnis bertipe `TEXT` (*schema-on-read*: type belum dipaksakan, sehingga nilai rusak tetap bisa disimpan dan diperiksa).
- **Grain:** satu baris = satu baris source yang diekstrak oleh satu run (`_run_id`). Table yang sama dapat berisi baris yang sama dari banyak run.
- **PK:** **tidak ada** PK (hanya index `ix_raw_<t>_run (_run_id)`). **FK:** —.
- **Kolom:** semua kolom contract table `<t>` (urutan sama, type `TEXT`, nullable) + 3 kolom metadata:

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `_run_id` | VARCHAR(80) | N | INTERNAL | Run ID yang mengekstrak baris |
| `_extracted_at` | TIMESTAMPTZ | N | INTERNAL | Waktu landing (default now()) |
| `_source_system` | VARCHAR(40) | Y | INTERNAL | Sistem asal (default `source_db`) |

- **Writer:** `msig_de/etl.py::load_raw` (task `raw_staging`) — `DELETE FROM staging.raw_<t> WHERE _run_id = :r` lalu `COPY` dari landing Parquet `13_Infrastructure/runtime/runs/<run_id>/landing/<t>.parquet` (rerun aman/idempotent per run).
- **Reader:** `etl.transform` (cast ke `stg_<t>`); `warehouse.reconcile` (`count(DISTINCT pk)` = `extracted_count`).
- **Retention:** `10_AI_Governance_Security/step19b_retention_and_backup.py::purge` menghapus baris run lama (default DRY-RUN).

### 6.2 Family `staging.stg_<table>` (11 table)

- **Purpose:** data bertipe dan sudah di-cleanse per run, ditandai status data quality. Ini input untuk DQ, anomaly metrics, risk scoring, dan publish warehouse.
- **Grain:** satu baris = satu record source per run. **PK:** (`_run_id`, `<pk contract>`). **FK:** —.
- **Kolom:** semua kolom contract dengan **type contract** (mis. `NUMERIC(18,2)`, `DATE`), tetapi **semua nullable kecuali PK** (NOT NULL contract tidak dibawa, agar baris rusak tetap tersimpan dan bisa dikarantina) + 5 kolom metadata:

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `_run_id` | VARCHAR(80) | N | INTERNAL | Run ID |
| `_dq_status` | VARCHAR(12) | Y | INTERNAL | `VALID` (default), `WARNING`, `QUARANTINED`, `DUPLICATE` |
| `_dq_issues` | TEXT | Y | INTERNAL | Daftar rule_id yang gagal, dipisah koma (NULL bila tidak ada) |
| `_is_duplicate` | BOOLEAN | Y | INTERNAL | TRUE bila gagal rule action DEDUP |
| `_transformed_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu transform (default now()) |

- **Writer:** `etl.transform` (task `transform`: cast + `cleanse`, isi default `_dq_status='VALID'`); `msig_de/quality.py::evaluate` (dipanggil task `quality_gate` lewat `pipeline.t_quality_gate`: UPDATE `_dq_status`, `_dq_issues`, `_is_duplicate` via temp table `tmp_dq`).
- **Aturan `_dq_status`** (di `quality.evaluate`): rule action `DEDUP` gagal → `DUPLICATE` + `_is_duplicate = TRUE`; action `QUARANTINE` gagal dengan severity di `quarantine_on` (`ERROR`, `CRITICAL`) → `QUARANTINED`; action `FLAG`/`RECORD` gagal dengan severity `WARNING` → `WARNING`. Baris dengan `_dq_status IN ('VALID','WARNING') AND NOT _is_duplicate` adalah baris yang boleh dipublish (konstanta `VALID` di `warehouse.py`).
- **Reader:** `warehouse.publish` (UPSERTS), `warehouse.reconcile`, `anomaly.compute_batch_metrics` (`stg_claims`), `risk.load_reference`/`risk.score_run`/`risk.train`, `pipeline.t_profile`, `pipeline.t_update_metrics`, `gx_suite.run_gx`, `17_Praktikum/cek.py` M3.3.
- **Retention:** `step19b_retention_and_backup.py::purge`.

**Perbedaan per table dalam family `raw_` / `stg_`:**

| Table contract | PK di `stg_` | Jumlah kolom bisnis | Custom DQ rules (`msig_de/quality.py`) | Dipublish ke | Snapshot baris `stg_` |
|---|---|---|---|---|---|
| `agents` | (`_run_id`, `agent_id`) | 10 | 0 | `dim_agent` | 270 |
| `products` | (`_run_id`, `product_id`) | 12 | 0 | `dim_product` | 36 |
| `customers` | (`_run_id`, `customer_id`) | 18 | 6 | `dim_customer` | 9,948 |
| `policies` | (`_run_id`, `policy_id`) | 15 | 7 | `dim_policy` | 12,600 |
| `beneficiaries` | (`_run_id`, `beneficiary_id`) | 8 | 0 | — (tidak dipublish) | 19,608 |
| `premium_schedules` | (`_run_id`, `schedule_id`) | 8 | 1 | `fact_premium_schedule` | 91,701 |
| `premium_payments` | (`_run_id`, `payment_id`) | 10 | 5 | `fact_premium_payment` | 71,301 |
| `claims` | (`_run_id`, `claim_id`) | 13 | 10 | `fact_claim` | 57,887 |
| `claim_assessments` | (`_run_id`, `assessment_id`) | 9 | 2 | `fact_claim` (kolom lifecycle) | 51,204 |
| `claim_settlements` | (`_run_id`, `settlement_id`) | 8 | 2 | `fact_claim` (kolom lifecycle) | 44,554 |
| `claim_investigation_outcomes` | (`_run_id`, `claim_id`) | 6 | 0 | — (label training `risk.train`) | 46,746 |

Penjelasan: `stg_beneficiaries` dan `stg_claim_investigation_outcomes` tidak dipublish ke warehouse. `stg_claim_investigation_outcomes` hanya dipakai sebagai label training model risiko. Table tanpa custom rule tetap diperiksa oleh suite Great Expectations di `msig_de/gx_suite.py` bila suite untuk table tersebut didefinisikan (lihat [data_quality_and_anomaly.md](data_quality_and_anomaly.md)).

### 6.3 `staging.quarantine`

- **Purpose:** menyimpan baris yang ditolak rule DQ (dan penanda batch yang ditahan gate) untuk direview manusia. **Grain:** satu baris = satu (run, table, record, rule) yang gagal; atau satu penanda `*batch*` per run yang di-block.
- **PK:** `quarantine_id` · **UNIQUE:** (`run_id`, `table_name`, `record_pk`, `rule_id`) · **FK:** —.
- **Writer:** `quality.evaluate` (task `quality_gate`; DELETE baris run ini lalu COPY; hanya rule action `QUARANTINE`/`DEDUP` yang memenuhi kebijakan); `pipeline.t_quarantine_batch` (failure path setelah gate FAIL: satu baris `table_name='*batch*'`, `rule_id='QUALITY_GATE_FAIL'`, severity `CRITICAL`, dengan guard `NOT EXISTS`). Review: `msig_governance_reviewer` hanya boleh UPDATE `review_status`, `resolved_at`.
- **Reader:** `step10_validate_data_quality.py` (checklist), `msig_de/llm.py` (agregat untuk evidence), `step19` (uji akses), `step20` (evidence skenario), Streamlit **H → Run ID Traceability** (`learning/evidence.py`). Exporter/Grafana **tidak** membaca table ini langsung — mereka membaca view agregat `monitoring.v_quarantine_counts` karena `record_payload` dapat memuat PII.
- **Retention:** `step19b` purge.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `quarantine_id` | BIGINT | N | INTERNAL | Surrogate key (IDENTITY) |
| `run_id` | VARCHAR(80) | N | INTERNAL | Run ID pipeline (format `<prefix>_<YYYYMMDDTHHMMSS>_<hex6>`, mis. `full_...`, `inc_...`) |
| `table_name` | VARCHAR(60) | N | INTERNAL | Tabel contract asal baris (mis. `claims`) atau `*batch*` untuk penanda batch yang ditahan |
| `record_pk` | BIGINT | Y | INTERNAL | PK baris yang dikarantina; NULL untuk penanda `*batch*` |
| `rule_id` | VARCHAR(80) | N | INTERNAL | Rule yang gagal (mis. `CLM_AMOUNT_POSITIVE`) atau `QUALITY_GATE_FAIL` |
| `severity` | VARCHAR(10) | N | INTERNAL | `WARNING`, `ERROR`, `CRITICAL` (severity efektif setelah eskalasi) |
| `reason` | TEXT | Y | INTERNAL | Deskripsi rule |
| `record_payload` | JSONB | Y | RESTRICTED (turunan: memuat kolom source) | Salinan baris (tanpa kolom `_*`) sebagai JSON — dapat memuat PII mentah |
| `quarantined_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu baris dikarantina |
| `review_status` | VARCHAR(20) | Y | INTERNAL | Default `PENDING_REVIEW`; diubah oleh `msig_governance_reviewer` (GRANT UPDATE kolom ini) |
| `resolved_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu review selesai |

### 6.4 `staging.enriched_claims`

- **Purpose:** hasil **Enrich** (runtime AI): fitur dan skor risiko per klaim per run, sebelum dipublish ke `warehouse.fact_claim`. **Grain:** satu baris = satu klaim per run.
- **PK:** (`run_id`, `claim_id`) · **FK:** —.
- **Writer:** `msig_de/risk.py::write_enrichment` (task `enrich`: DELETE baris run ini, COPY dari `<run_dir>/risk_scores.parquet` yang ditulis `risk.score_run` pada task `claim_risk_classification`). Bila tidak ada model ACTIVE → task sukses dengan status `NO_ACTIVE_MODEL` dan tidak ada skor.
- **Reader:** `warehouse.publish` (UPSERT `fact_claim` LEFT JOIN `enriched_claims` pada `run_id` + `claim_id`); `08_AI_Integration/step14_enrich_claim_data.py`; Streamlit **D → Step 5–13 per Run ID**; `step19b` purge.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `run_id` | VARCHAR(80) | N | INTERNAL | Run ID pipeline (format `<prefix>_<YYYYMMDDTHHMMSS>_<hex6>`, mis. `full_...`, `inc_...`) |
| `claim_id` | INTEGER | N | INTERNAL | Klaim yang diberi skor |
| `claimed_amount` | NUMERIC(18,2) | Y | CONFIDENTIAL (turunan) | Nominal klaim (IDR) dari `stg_claims` |
| `coverage_ratio` | DOUBLE | Y | INTERNAL | claimed_amount / sum_assured polis |
| `policy_tenure_days` | INTEGER | Y | INTERNAL | submission_date − start_date polis (hari) |
| `prior_claim_count` | INTEGER | Y | INTERNAL | Jumlah klaim lebih awal pada polis yang sama |
| `claims_last_365d` | INTEGER | Y | INTERNAL | Jumlah klaim customer yang sama dalam 365 hari sebelum submission |
| `late_payment_ratio` | DOUBLE | Y | INTERNAL | Porsi pembayaran sebelum submission yang telat > 7 hari |
| `missed_payment_count` | INTEGER | Y | INTERNAL | Jadwal jatuh tempo > 30 hari sebelum submission yang belum dibayar |
| `claim_risk_score` | NUMERIC(6,4) | Y | CONFIDENTIAL (turunan) | Probabilitas model `claim_risk_classifier` (0–1) |
| `claim_risk_category` | VARCHAR(10) | Y | CONFIDENTIAL (turunan) | `LOW` (< 0.15), `MEDIUM` (0.15–< 0.30), `HIGH` (≥ 0.30); advisory |
| `model_version` | VARCHAR(40) | Y | INTERNAL | Versi model ACTIVE di `governance.model_registry` |
| `inference_timestamp` | TIMESTAMPTZ | Y | INTERNAL | Waktu scoring |

### 6.5 `staging.elt_claims_clean`

- **Purpose (desain):** table target untuk demo ELT (transformasi di dalam database). **Grain (desain):** satu baris = satu klaim.
- **PK:** `claim_id`. **DDL:** `render_staging_ddl()` di step02.
- **Writer / Reader:** **tidak ada** — grep seluruh repo (2026-12-13) hanya menemukan DDL di step02/`03_staging_tables.sql`. Snapshot: 0 baris. Konsep ELT sesungguhnya didemonstrasikan oleh [refresh_data_marts.sql](../04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql). Lihat bagian 12.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `claim_id` | INTEGER | N | INTERNAL | PK klaim |
| `claim_number` | VARCHAR(30) | Y | INTERNAL | Nomor klaim |
| `policy_id` | INTEGER | Y | INTERNAL | Polis |
| `claim_type` | VARCHAR(30) | Y | INTERNAL | Jenis klaim |
| `incident_date` | DATE | Y | INTERNAL | Tanggal kejadian |
| `submission_date` | DATE | Y | INTERNAL | Tanggal pengajuan |
| `claimed_amount` | NUMERIC(18,2) | Y | INTERNAL | Nominal klaim |
| `claim_status` | VARCHAR(20) | Y | INTERNAL | Status klaim |
| `is_valid` | BOOLEAN | Y | INTERNAL | Flag valid (direncanakan untuk demo ELT) |
| `validation_note` | TEXT | Y | INTERNAL | Catatan validasi |
| `_run_id` | VARCHAR(80) | Y | INTERNAL | Run ID |

### 6.6 Table demo streaming `staging.stream_*` (M1)

DDL: [04_Data_Engineering_Fundamentals/streaming/sql/01_stream_tables.sql](../04_Data_Engineering_Fundamentals/streaming/sql/01_stream_tables.sql), dibuat oleh `consumer.ensure_tables`. Ketiganya ditulis/dibersihkan oleh demo [run_streaming_demo.py](../04_Data_Engineering_Fundamentals/streaming/run_streaming_demo.py) dan **tidak** dipakai pipeline batch.

**`staging.stream_claim_events`** — event yang dikonsumsi dari stream. Grain: satu baris = satu event (idempotent: PK `event_id`, `ON CONFLICT DO NOTHING`). Writer: `streaming/consumer.py` (`INSERT_SQL`). Reader: `run_streaming_demo.py` (cek loss/duplikat/latensi → `15_Execution_Evidence/04_streaming/streaming_demo_results.json`).

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `event_id` | UUID | N | INTERNAL | UUID event (PK; `ON CONFLICT DO NOTHING` = idempotent consumer) |
| `topic` | VARCHAR(120) | N | INTERNAL | `insurance.claims.events` atau `insurance.claims.events.latency` (nilai teramati) |
| `partition_no` | INTEGER | N | INTERNAL | Partisi log lokal |
| `offset_no` | BIGINT | N | INTERNAL | Offset event dalam partisi |
| `event_type` | VARCHAR(60) | N | INTERNAL | Sama dengan outbox (`ClaimSubmitted`, `ClaimStatusChanged`, `PremiumPaid`) |
| `aggregate_type` | VARCHAR(40) | N | INTERNAL | Jenis entitas |
| `aggregate_id` | BIGINT | N | INTERNAL | PK entitas |
| `schema_version` | SMALLINT | N | INTERNAL | Versi skema event |
| `event_timestamp` | TIMESTAMPTZ | N | INTERNAL | Waktu event dibuat di sumber |
| `payload` | JSONB | N | CONFIDENTIAL (turunan) | Isi event JSON |
| `source_system` | VARCHAR(60) | Y | INTERNAL | Sistem asal event |
| `consumed_at` | TIMESTAMPTZ | N | INTERNAL | Waktu consumer menulis baris (clock_timestamp()) |
| `latency_ms` | DOUBLE | Y | INTERNAL | consumed_at − event_timestamp dalam milidetik |

**`staging.stream_consumer_offsets`** — posisi baca consumer. Grain: satu baris = satu (consumer_group, topic, partition). PK komposit tiga kolom tersebut. Writer: `consumer.py::commit`.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `consumer_group` | VARCHAR(80) | N | INTERNAL | Nama consumer group |
| `topic` | VARCHAR(120) | N | INTERNAL | Topic |
| `partition_no` | INTEGER | N | INTERNAL | Partisi |
| `next_offset` | BIGINT | N | INTERNAL | Offset berikutnya yang akan dibaca (commit setelah insert) |
| `updated_at` | TIMESTAMPTZ | N | INTERNAL | Waktu commit offset |

**`staging.stream_outbox_relay_progress`** — progres relay outbox → stream. Grain: satu baris per relay (`outbox_to_stream`). PK `relay_name`. Writer: `streaming/producer.py::relay_outbox`.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `relay_name` | VARCHAR(60) | N | INTERNAL | Nama relay (`outbox_to_stream`) |
| `last_created_at` | TIMESTAMPTZ | Y | INTERNAL | created_at outbox terakhir yang direlay |
| `last_event_id` | UUID | Y | INTERNAL | event_id terakhir yang direlay |
| `relayed_count` | BIGINT | N | INTERNAL | Jumlah event yang sudah direlay |
| `updated_at` | TIMESTAMPTZ | N | INTERNAL | Waktu progres terakhir |

## 7. Schema `warehouse`

**Purpose schema:** star schema untuk analitik dan data mart siap pakai. Ditulis **hanya** oleh role `msig_publisher` (tidak punya akses `source`) dalam **satu transaksi** per run (`warehouse.publish`). Analis (`msig_analyst`) hanya diberi SELECT pada kolom non-RESTRICTED dan view masked.

**Pola umum dimension dan fact:**

- **Writer:** `msig_de/warehouse.py::publish` (task `warehouse_publish`), menjalankan `DIM_DATE_SQL` lalu daftar `UPSERTS` berurutan: `dim_product` → `dim_agent` → `dim_customer` → `dim_policy` → `fact_premium_schedule` → `fact_premium_payment` → `fact_claim` → `fact_claim_lifecycle` (UPDATE). Ditolak (`QualityGateBlocked`) bila gate bukan `PASS`/`PASS_WITH_WARNINGS`.
- **Idempotency:** UPSERT keyed pada natural key source (`product_id`, `customer_id`, `claim_id`, ...) dengan guard `WHERE EXCLUDED.source_updated_at >= <table>.source_updated_at` — versi lama yang datang terlambat tidak menimpa versi baru; rerun run_id yang sama menghasilkan state yang sama.
- **Kolom audit di setiap dim/fact (kecuali `dim_date`):** `source_updated_at`, `loaded_run_id`, `loaded_at`.
- **SCD:** semua dimension adalah **SCD Type 1** (*Slowly Changing Dimension* type 1 = nilai lama ditimpa, tanpa histori).

### 7.1 `warehouse.dim_product`

- **Grain:** satu baris = satu produk. **PK:** `product_key` · **UNIQUE:** `product_id`, `product_code` · **FK:** —.
- **Source:** `staging.stg_products`. **Reader:** UPSERT `dim_policy` (lookup `product_code`), `refresh_data_marts.sql`, `risk.load_reference`, `quality.py` (referensi), Streamlit **D → Klaim Ter-enrich AI**, SQL M2.
- **Catatan:** `premium_rate` (INTERNAL) dari source **tidak** dipublish.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `product_key` | BIGINT | N | INTERNAL | Surrogate key warehouse (IDENTITY) |
| `product_id` | INTEGER | N | INTERNAL | PK source (UNIQUE) |
| `product_code` | VARCHAR(20) | N | INTERNAL | Business key (UNIQUE), mis. `HS-GOLD` |
| `product_name` | VARCHAR(120) | Y | INTERNAL | Nama pemasaran |
| `product_line` | VARCHAR(30) | Y | INTERNAL | `LIFE`, `HEALTH`, `CRITICAL_ILLNESS`, `ACCIDENT`, `UNIT_LINK`, `EDUCATION` |
| `coverage_type` | VARCHAR(40) | Y | INTERNAL | Deskripsi pertanggungan |
| `min_sum_assured` | NUMERIC(18,2) | Y | INTERNAL | Uang pertanggungan minimum (IDR) |
| `max_sum_assured` | NUMERIC(18,2) | Y | INTERNAL | Uang pertanggungan maksimum (IDR) |
| `waiting_period_days` | INTEGER | Y | INTERNAL | Masa tunggu (hari) |
| `product_status` | VARCHAR(20) | Y | INTERNAL | `ACTIVE`, `DISCONTINUED` |
| `source_updated_at` | TIMESTAMPTZ | Y | INTERNAL | updated_at baris source; guard UPSERT (versi lebih lama tidak menimpa) |
| `loaded_run_id` | VARCHAR(80) | Y | INTERNAL | Run ID terakhir yang menulis baris ini (dipakai reconciliation) |
| `loaded_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu baris terakhir ditulis |

### 7.2 `warehouse.dim_agent`

- **Grain:** satu baris = satu agen. **PK:** `agent_key` · **UNIQUE:** `agent_id` · **FK:** —.
- **Source:** `staging.stg_agents`. **Catatan:** `agent_name` (CONFIDENTIAL·PERSONAL) **tidak** dipublish. **Reader:** UPSERT `dim_policy`, `mart_policy_performance`.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `agent_key` | BIGINT | N | INTERNAL | Surrogate key warehouse |
| `agent_id` | INTEGER | N | INTERNAL | PK source (UNIQUE) |
| `agent_code` | VARCHAR(20) | Y | INTERNAL | Kode agen `AGT-#####` |
| `region` | VARCHAR(40) | Y | INTERNAL | Wilayah penjualan |
| `branch_city` | VARCHAR(60) | Y | INTERNAL | Kota cabang |
| `channel` | VARCHAR(30) | Y | INTERNAL | `AGENCY`, `BANCASSURANCE`, `DIGITAL` |
| `hire_date` | DATE | Y | INTERNAL | Tanggal bergabung |
| `agent_status` | VARCHAR(20) | Y | INTERNAL | `ACTIVE`, `INACTIVE` |
| `source_updated_at` | TIMESTAMPTZ | Y | INTERNAL | updated_at baris source; guard UPSERT (versi lebih lama tidak menimpa) |
| `loaded_run_id` | VARCHAR(80) | Y | INTERNAL | Run ID terakhir yang menulis baris ini (dipakai reconciliation) |
| `loaded_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu baris terakhir ditulis |

### 7.3 `warehouse.dim_customer`

- **Grain:** satu baris = satu customer record (`customer_id`). **PK:** `customer_key` · **UNIQUE:** `customer_id` · **FK:** —.
- **Source:** `staging.stg_customers` + token pseudonim dari temp table `tmp_person_token` (dihitung di Python oleh `security.pseudonymize(national_id or customer_code, "PER")` di bawah role `msig_staging_processor`).
- **Tidak dipublish:** `national_id`, `date_of_birth` (diganti `birth_year` + `age_band`), `address_line`, `marital_status`.
- **Akses:** kolom `full_name`, `email`, `phone_number`, `customer_code` **tidak** di-GRANT ke `msig_analyst`; analis memakai `v_customer_masked` / `v_claims_analyst`.
- **Reader:** UPSERT `dim_policy`, `mart_claims_monthly` (region), `risk.load_reference`, `quality.py`, `step19` (uji akses), `step20`, Streamlit **D → Klaim Ter-enrich AI**, `cek.py` M6.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `customer_key` | BIGINT | N | INTERNAL | Surrogate key warehouse |
| `customer_id` | INTEGER | N | INTERNAL | PK source (UNIQUE) |
| `customer_pseudo_id` | VARCHAR(40) | N | CONFIDENTIAL · PERSONAL (pseudonim) | Token pseudonim `PER_<16 hex>` = HMAC-SHA256(national_id, atau customer_code bila national_id kosong; key PSEUDONYM_SALT) |
| `customer_code` | VARCHAR(20) | Y | INTERNAL | Kode customer `CUS-########` |
| `full_name` | VARCHAR(120) | Y | RESTRICTED · PERSONAL | Nama lengkap (tidak di-GRANT ke analyst) |
| `email` | VARCHAR(120) | Y | RESTRICTED · PERSONAL | Email (tidak di-GRANT ke analyst) |
| `phone_number` | VARCHAR(20) | Y | RESTRICTED · PERSONAL | Nomor HP (tidak di-GRANT ke analyst) |
| `gender` | VARCHAR(10) | Y | CONFIDENTIAL · PERSONAL | `M`, `F` |
| `birth_year` | SMALLINT | Y | CONFIDENTIAL · PERSONAL | Tahun lahir (generalisasi dari date_of_birth) |
| `age_band` | VARCHAR(10) | Y | CONFIDENTIAL · PERSONAL | `<30`, `30-44`, `45-59`, `60+`, `UNKNOWN` (dihitung saat publish) |
| `city` | VARCHAR(60) | Y | CONFIDENTIAL · PERSONAL | Kota |
| `province` | VARCHAR(60) | Y | INTERNAL | Provinsi |
| `region` | VARCHAR(40) | Y | INTERNAL | Wilayah |
| `occupation` | VARCHAR(60) | Y | CONFIDENTIAL · PERSONAL | Pekerjaan |
| `income_band` | VARCHAR(20) | Y | CONFIDENTIAL · PERSONAL · SENSITIVE | Kelompok penghasilan |
| `registration_date` | DATE | Y | INTERNAL | Tanggal registrasi |
| `is_duplicate_suspect` | BOOLEAN | Y | INTERNAL | TRUE bila `_dq_issues` memuat `CUS_DUPLICATE_PERSON` (orang sama, customer_id beda) |
| `source_updated_at` | TIMESTAMPTZ | Y | INTERNAL | updated_at baris source; guard UPSERT (versi lebih lama tidak menimpa) |
| `loaded_run_id` | VARCHAR(80) | Y | INTERNAL | Run ID terakhir yang menulis baris ini (dipakai reconciliation) |
| `loaded_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu baris terakhir ditulis |

### 7.4 `warehouse.dim_policy`

- **Grain:** satu baris = satu polis. **PK:** `policy_key` · **UNIQUE:** `policy_id` · **FK enforced:** `customer_key` → `dim_customer`, `product_key` → `dim_product`, `agent_key` → `dim_agent`.
- **Source:** `staging.stg_policies` JOIN `dim_customer` (customer_id) JOIN `dim_product` (product_code) LEFT JOIN `dim_agent` (agent_id). Polis yang customer/produknya tidak ada di dimension **tidak** masuk (INNER JOIN).
- **Reader:** semua UPSERT fact, `refresh_data_marts.sql`, `risk.load_reference`, `quality.py`, SQL M2.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `policy_key` | BIGINT | N | INTERNAL | Surrogate key warehouse |
| `policy_id` | INTEGER | N | INTERNAL | PK source (UNIQUE) |
| `policy_number` | VARCHAR(30) | N | CONFIDENTIAL | Nomor polis `POL-YYYY-########` |
| `customer_key` | BIGINT | Y | INTERNAL | FK → dim_customer |
| `product_key` | BIGINT | Y | INTERNAL | FK → dim_product (lookup via product_code) |
| `agent_key` | BIGINT | Y | INTERNAL | FK → dim_agent (LEFT JOIN; NULL bila agen tidak dikenal) |
| `issue_date` | DATE | Y | INTERNAL | Tanggal terbit |
| `start_date` | DATE | Y | INTERNAL | Mulai pertanggungan |
| `end_date` | DATE | Y | INTERNAL | Akhir pertanggungan |
| `sum_assured` | NUMERIC(18,2) | Y | CONFIDENTIAL | Uang pertanggungan (IDR) |
| `annual_premium` | NUMERIC(18,2) | Y | CONFIDENTIAL | Premi tahunan (IDR) |
| `payment_frequency` | VARCHAR(20) | Y | INTERNAL | `ANNUAL`, `MONTHLY`, `QUARTERLY`, `SEMI_ANNUAL` |
| `policy_status` | VARCHAR(20) | Y | INTERNAL | `ACTIVE`, `LAPSED`, `MATURED`, `TERMINATED` |
| `source_updated_at` | TIMESTAMPTZ | Y | INTERNAL | updated_at baris source; guard UPSERT (versi lebih lama tidak menimpa) |
| `loaded_run_id` | VARCHAR(80) | Y | INTERNAL | Run ID terakhir yang menulis baris ini (dipakai reconciliation) |
| `loaded_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu baris terakhir ditulis |

### 7.5 `warehouse.dim_date`

- **Grain:** satu baris = satu tanggal kalender 2015-01-01 s/d 2030-12-31 (snapshot 5.844 baris). **PK:** `date_key` (`YYYYMMDD`) · **UNIQUE:** `full_date`.
- **Writer:** `warehouse.DIM_DATE_SQL` (`generate_series`, `ON CONFLICT (date_key) DO NOTHING`) di awal setiap `publish`. **Reader:** semua mart, `v_claims_analyst`, contoh SQL M2/dialects.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `date_key` | INTEGER | N | INTERNAL | Kunci `YYYYMMDD` (integer) |
| `full_date` | DATE | N | INTERNAL | Tanggal (UNIQUE), rentang 2015-01-01 s/d 2030-12-31 |
| `year` | SMALLINT | Y | INTERNAL | Tahun |
| `quarter` | SMALLINT | Y | INTERNAL | Kuartal 1–4 |
| `month` | SMALLINT | Y | INTERNAL | Bulan 1–12 |
| `month_name` | VARCHAR(10) | Y | INTERNAL | Nama bulan (English, `to_char Month`) |
| `year_month` | CHAR(7) | Y | INTERNAL | `YYYY-MM` |
| `day_of_month` | SMALLINT | Y | INTERNAL | Tanggal 1–31 |
| `day_of_week` | SMALLINT | Y | INTERNAL | ISO day of week 1 (Senin)–7 (Minggu) |
| `day_name` | VARCHAR(10) | Y | INTERNAL | Nama hari |
| `is_weekend` | BOOLEAN | Y | INTERNAL | TRUE bila ISO dow 6 atau 7 |
| `week_of_year` | SMALLINT | Y | INTERNAL | Minggu ke- (ISO) |

### 7.6 `warehouse.fact_claim`

- **Grain:** satu baris = satu klaim (versi terkini). **PK:** `claim_id` · **UNIQUE:** `claim_number` · **FK enforced:** `policy_key`, `customer_key`, `product_key`, `agent_key`, `submission_date_key`, `incident_date_key`.
- **Source:** `staging.stg_claims` JOIN `dim_policy` LEFT JOIN `staging.enriched_claims`; kolom lifecycle (`assessed_amount`, `decision`, `assessment_date`, `settled_amount`, `settlement_date`, `days_to_settle`) diisi langkah `fact_claim_lifecycle` dari versi VALID terbaru `stg_claim_assessments` / `stg_claim_settlements`.
- **Reader:** `refresh_data_marts.sql` (`mart_claims_monthly`, `mart_policy_performance`), `v_claims_analyst`, `warehouse.reconcile`, `risk.load_reference` (riwayat klaim), `step05_incremental_load.py`, `step14`, `step18`, `step19`, `step20`, Streamlit **D → Klaim Ter-enrich AI**, `cek.py` M2.2 dan M5, contoh SQL [05_AI_Assisted_SQL/sql/wrong_vs_correct/](../05_AI_Assisted_SQL/sql/wrong_vs_correct/).
- **Snapshot kategori risiko:** LOW 11.670 · MEDIUM 5.232 · HIGH 1.159 (2026-12-13).

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `claim_id` | INTEGER | N | INTERNAL | PK = claim_id source (degenerate key) |
| `claim_number` | VARCHAR(30) | N | CONFIDENTIAL | Nomor klaim (UNIQUE) |
| `policy_key` | BIGINT | N | INTERNAL | FK → dim_policy |
| `customer_key` | BIGINT | N | INTERNAL | FK → dim_customer (diambil dari dim_policy) |
| `product_key` | BIGINT | N | INTERNAL | FK → dim_product (dari dim_policy) |
| `agent_key` | BIGINT | Y | INTERNAL | FK → dim_agent (dari dim_policy) |
| `submission_date_key` | INTEGER | N | INTERNAL | FK → dim_date (tanggal pengajuan) |
| `incident_date_key` | INTEGER | Y | INTERNAL | FK → dim_date (tanggal kejadian) |
| `claim_type` | VARCHAR(30) | Y | CONFIDENTIAL · SENSITIVE | Lihat VALID_VALUES `claim_type`; NULL di staging menjadi `UNKNOWN` |
| `claim_status` | VARCHAR(20) | Y | INTERNAL | `APPROVED`, `REJECTED`, `SETTLED`, `SUBMITTED`, `UNDER_ASSESSMENT` |
| `diagnosis_group` | CHAR(1) | Y | CONFIDENTIAL · SENSITIVE (generalisasi) | Huruf pertama diagnosis_code (generalisasi data kesehatan) |
| `claimed_amount` | NUMERIC(18,2) | N | CONFIDENTIAL | Nominal klaim (IDR) |
| `assessed_amount` | NUMERIC(18,2) | Y | CONFIDENTIAL | Nominal disetujui assessment terbaru (fact_claim_lifecycle) |
| `settled_amount` | NUMERIC(18,2) | Y | CONFIDENTIAL | Nominal dibayar settlement terbaru |
| `decision` | VARCHAR(20) | Y | INTERNAL | `APPROVED`, `REJECTED` |
| `assessment_date` | DATE | Y | INTERNAL | Tanggal keputusan |
| `settlement_date` | DATE | Y | INTERNAL | Tanggal pembayaran |
| `days_to_settle` | INTEGER | Y | INTERNAL | settlement_date − tanggal submission |
| `arrival_lag_days` | INTEGER | Y | INTERNAL | Tanggal tiba (created_at, Asia/Jakarta) − submission_date |
| `is_late_arrival` | BOOLEAN | Y | INTERNAL | TRUE bila arrival_lag_days > 3 |
| `claim_risk_score` | NUMERIC(6,4) | Y | CONFIDENTIAL | Skor model risiko (dari staging.enriched_claims); COALESCE dengan nilai lama bila run tanpa skor |
| `claim_risk_category` | VARCHAR(10) | Y | CONFIDENTIAL | `LOW`, `MEDIUM`, `HIGH` (advisory) |
| `risk_model_version` | VARCHAR(40) | Y | INTERNAL | Versi model yang memberi skor |
| `risk_inference_timestamp` | TIMESTAMPTZ | Y | INTERNAL | Waktu scoring |
| `source_updated_at` | TIMESTAMPTZ | Y | INTERNAL | updated_at baris source; guard UPSERT (versi lebih lama tidak menimpa) |
| `loaded_run_id` | VARCHAR(80) | Y | INTERNAL | Run ID terakhir yang menulis baris ini (dipakai reconciliation) |
| `loaded_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu baris terakhir ditulis |

### 7.7 `warehouse.fact_premium_payment`

- **Grain:** satu baris = satu transaksi pembayaran. **PK:** `payment_id` · **UNIQUE:** `payment_reference` · **FK enforced:** `policy_key`, `customer_key`, `product_key`, `payment_date_key`, `due_date_key`.
- **Source:** `staging.stg_premium_payments` JOIN `dim_policy` LEFT JOIN `fact_premium_schedule` (untuk `due_date_key`, `due_amount`, `days_late`). Duplikat `payment_reference` dibuang di staging (rule `PAY_DUPLICATE_REFERENCE`, action DEDUP).
- **Reader:** `mart_premium_collection_monthly`, `mart_policy_performance`, `warehouse.reconcile` (amount `paid_amount`), `risk.load_reference`.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `payment_id` | INTEGER | N | INTERNAL | PK = payment_id source |
| `payment_reference` | VARCHAR(40) | N | CONFIDENTIAL | Referensi gateway (UNIQUE) |
| `policy_key` | BIGINT | N | INTERNAL | FK → dim_policy |
| `customer_key` | BIGINT | N | INTERNAL | FK → dim_customer |
| `product_key` | BIGINT | N | INTERNAL | FK → dim_product |
| `schedule_id` | INTEGER | Y | INTERNAL | Jadwal terkait (tanpa FK) |
| `payment_date_key` | INTEGER | Y | INTERNAL | FK → dim_date (tanggal bayar) |
| `due_date_key` | INTEGER | Y | INTERNAL | FK → dim_date (jatuh tempo, dari fact_premium_schedule) |
| `paid_amount` | NUMERIC(18,2) | N | CONFIDENTIAL | Nominal dibayar (IDR) |
| `due_amount` | NUMERIC(18,2) | Y | CONFIDENTIAL | Nominal jatuh tempo (dari fact_premium_schedule) |
| `days_late` | INTEGER | Y | INTERNAL | payment_date − due_date (hari; negatif = bayar lebih awal) |
| `payment_method` | VARCHAR(30) | Y | INTERNAL | `AUTO_DEBIT`, `VIRTUAL_ACCOUNT`, `CREDIT_CARD`, `E_WALLET` |
| `payment_status` | VARCHAR(20) | Y | INTERNAL | `FAILED`, `REVERSED`, `SUCCESS` |
| `source_updated_at` | TIMESTAMPTZ | Y | INTERNAL | updated_at baris source; guard UPSERT (versi lebih lama tidak menimpa) |
| `loaded_run_id` | VARCHAR(80) | Y | INTERNAL | Run ID terakhir yang menulis baris ini (dipakai reconciliation) |
| `loaded_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu baris terakhir ditulis |

### 7.8 `warehouse.fact_premium_schedule`

- **Grain:** satu baris = satu cicilan. **PK:** `schedule_id` · **FK enforced:** `policy_key`, `product_key`, `due_date_key`.
- **Source:** `staging.stg_premium_schedules` JOIN `dim_policy`. **Reader:** UPSERT `fact_premium_payment`, `mart_premium_collection_monthly`, `risk.load_reference`.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `schedule_id` | INTEGER | N | INTERNAL | PK = schedule_id source |
| `policy_key` | BIGINT | N | INTERNAL | FK → dim_policy |
| `product_key` | BIGINT | N | INTERNAL | FK → dim_product |
| `installment_no` | INTEGER | Y | INTERNAL | Urutan cicilan |
| `due_date_key` | INTEGER | Y | INTERNAL | FK → dim_date |
| `due_amount` | NUMERIC(18,2) | Y | CONFIDENTIAL | Nominal jatuh tempo (IDR) |
| `schedule_status` | VARCHAR(20) | Y | INTERNAL | `PAID`, `OVERDUE`, `PENDING` |
| `source_updated_at` | TIMESTAMPTZ | Y | INTERNAL | updated_at baris source; guard UPSERT (versi lebih lama tidak menimpa) |
| `loaded_run_id` | VARCHAR(80) | Y | INTERNAL | Run ID terakhir yang menulis baris ini (dipakai reconciliation) |
| `loaded_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu baris terakhir ditulis |

### 7.9 Data mart `warehouse.mart_*`

Data mart = table agregat siap pakai untuk pertanyaan bisnis tertentu. Ketiganya dibangun ulang penuh (`TRUNCATE` + `INSERT ... SELECT`) oleh [refresh_data_marts.sql](../04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql), dijalankan `msig_de/warehouse.py::refresh_marts` (task `refresh_data_marts`, role `msig_publisher`). Setiap mart mengagregasi **satu fact pada grain-nya sendiri** lalu join ke dimension kecil, sehingga tidak ada join fact-ke-fact (yang bisa menggandakan baris). Rumus bisnis ada di [business_definitions.md](business_definitions.md). Reader dalam repo: tidak ada kode aplikasi yang membaca mart secara spesifik; mart dibaca ad-hoc (SQL analis, Streamlit **B → Database Explorer & ERD** daftar table) dan jumlah barisnya dilaporkan oleh `refresh_marts`.

**`warehouse.mart_claims_monthly`** — Grain: satu baris = (bulan submission, product_code, region customer). PK (`year_month`, `product_code`, `region`). Source: `fact_claim` + `dim_date` + `dim_product` + `dim_customer`.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `year_month` | CHAR(7) | N | INTERNAL | Bulan submission `YYYY-MM` |
| `product_line` | VARCHAR(30) | Y | INTERNAL | Lini produk |
| `product_code` | VARCHAR(20) | N | INTERNAL | Kode produk |
| `region` | VARCHAR(40) | N | INTERNAL | Wilayah customer (`UNKNOWN` bila NULL) |
| `claim_count` | INTEGER | Y | INTERNAL | Jumlah klaim |
| `settled_count` | INTEGER | Y | INTERNAL | Klaim berstatus SETTLED |
| `rejected_count` | INTEGER | Y | INTERNAL | Klaim berstatus REJECTED |
| `total_claimed` | NUMERIC(20,2) | Y | INTERNAL | Σ claimed_amount |
| `total_settled` | NUMERIC(20,2) | Y | INTERNAL | Σ settled_amount (0 bila tidak ada) |
| `approval_rate` | NUMERIC(6,4) | Y | INTERNAL | (APPROVED+SETTLED) / (APPROVED+SETTLED+REJECTED) |
| `avg_days_to_settle` | NUMERIC(8,2) | Y | INTERNAL | Rata-rata days_to_settle klaim SETTLED |
| `high_risk_count` | INTEGER | Y | INTERNAL | Klaim dengan claim_risk_category = HIGH |
| `refreshed_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu mart dibangun ulang |

**`warehouse.mart_premium_collection_monthly`** — Grain: satu baris = (bulan jatuh tempo, product_code, payment_frequency). PK (`year_month`, `product_code`, `payment_frequency`). Source: `fact_premium_schedule` (status ≠ `PENDING`) + pembayaran `SUCCESS` dari `fact_premium_payment` yang di-pre-aggregate per `schedule_id`.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `year_month` | CHAR(7) | N | INTERNAL | Bulan jatuh tempo |
| `product_code` | VARCHAR(20) | N | INTERNAL | Kode produk |
| `payment_frequency` | VARCHAR(20) | N | INTERNAL | Frekuensi bayar polis |
| `installments_due` | INTEGER | Y | INTERNAL | Jumlah cicilan jatuh tempo (schedule_status ≠ PENDING) |
| `amount_due` | NUMERIC(20,2) | Y | INTERNAL | Σ due_amount |
| `installments_paid` | INTEGER | Y | INTERNAL | Cicilan dengan ≥ 1 pembayaran SUCCESS |
| `amount_collected` | NUMERIC(20,2) | Y | INTERNAL | Σ paid_amount SUCCESS |
| `collection_rate` | NUMERIC(6,4) | Y | INTERNAL | amount_collected / amount_due |
| `avg_days_late` | NUMERIC(8,2) | Y | INTERNAL | Rata-rata days_late (maks per jadwal) |
| `refreshed_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu mart dibangun ulang |

**`warehouse.mart_policy_performance`** — Grain: satu baris = (product_code, region agen). PK (`product_code`, `agent_region`). Source: `dim_policy` + `dim_product` + `dim_agent` + agregat `fact_premium_payment` (SUCCESS) dan `fact_claim` (SETTLED) per polis.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `product_code` | VARCHAR(20) | N | INTERNAL | Kode produk |
| `product_line` | VARCHAR(30) | Y | INTERNAL | Lini produk |
| `agent_region` | VARCHAR(40) | N | INTERNAL | Wilayah agen (`UNKNOWN` bila tanpa agen) |
| `policies_total` | INTEGER | Y | INTERNAL | Jumlah polis |
| `policies_active` | INTEGER | Y | INTERNAL | Polis ACTIVE |
| `policies_lapsed` | INTEGER | Y | INTERNAL | Polis LAPSED |
| `lapse_rate` | NUMERIC(6,4) | Y | INTERNAL | policies_lapsed / policies_total |
| `premium_collected` | NUMERIC(20,2) | Y | INTERNAL | Σ paid_amount SUCCESS (all time) |
| `claims_settled` | NUMERIC(20,2) | Y | INTERNAL | Σ settled_amount klaim SETTLED (all time) |
| `loss_ratio` | NUMERIC(8,4) | Y | INTERNAL | claims_settled / premium_collected |
| `refreshed_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu mart dibangun ulang |

### 7.10 View masked untuk analis

Kedua view dibuat di [07_roles_and_grants.sql](../03_Database_Setup/sql/07_roles_and_grants.sql) dengan `WITH (security_barrier = true)` dan di-GRANT SELECT ke `msig_analyst`. View berjalan dengan hak pemilik, sehingga analis tidak pernah menyentuh kolom PII mentah.

**`warehouse.v_customer_masked`** — Grain: satu baris = satu baris `dim_customer`. Reader: Streamlit **B → Database Explorer & ERD** (role `msig_analyst`), `step06_extract_metadata.py`, `step19`, `cek.py` M6.3 (harus ALLOWED untuk role auditor).

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `customer_key` | BIGINT | Y | INTERNAL | Surrogate key |
| `customer_pseudo_id` | VARCHAR(40) | Y | CONFIDENTIAL · PERSONAL (pseudonim) | Token pseudonim |
| `full_name_masked` | TEXT | Y | CONFIDENTIAL (masked) | Huruf pertama + `***` |
| `email_masked` | TEXT | Y | CONFIDENTIAL (masked) | Huruf pertama + `***@domain` |
| `phone_masked` | TEXT | Y | CONFIDENTIAL (masked) | 4 digit awal + `****` + 2 digit akhir |
| `gender` | VARCHAR(10) | Y | CONFIDENTIAL · PERSONAL | `M`, `F` |
| `age_band` | VARCHAR(10) | Y | CONFIDENTIAL · PERSONAL | Kelompok umur |
| `city` | VARCHAR(60) | Y | CONFIDENTIAL · PERSONAL | Kota |
| `province` | VARCHAR(60) | Y | INTERNAL | Provinsi |
| `region` | VARCHAR(40) | Y | INTERNAL | Wilayah |
| `income_band` | VARCHAR(20) | Y | CONFIDENTIAL · PERSONAL · SENSITIVE | Kelompok penghasilan |

**`warehouse.v_claims_analyst`** — Grain: satu baris = satu baris `fact_claim`. Source: `fact_claim` JOIN `dim_customer`, `dim_product`, `dim_date` (submission). Reader: Streamlit **B → Database Explorer & ERD**, contoh SQL benar `07_sensitive_exposure_correct.sql`.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `claim_number` | VARCHAR(30) | Y | CONFIDENTIAL | Nomor klaim |
| `customer_pseudo_id` | VARCHAR(40) | Y | CONFIDENTIAL · PERSONAL (pseudonim) | Token pseudonim customer |
| `product_code` | VARCHAR(20) | Y | INTERNAL | Kode produk |
| `product_line` | VARCHAR(30) | Y | INTERNAL | Lini produk |
| `region` | VARCHAR(40) | Y | INTERNAL | Wilayah customer |
| `submission_date` | DATE | Y | INTERNAL | Tanggal submission (dari dim_date) |
| `claim_type` | VARCHAR(30) | Y | CONFIDENTIAL · SENSITIVE | Jenis klaim |
| `claim_status` | VARCHAR(20) | Y | INTERNAL | Status klaim |
| `claimed_amount` | NUMERIC(18,2) | Y | CONFIDENTIAL | Nominal klaim |
| `settled_amount` | NUMERIC(18,2) | Y | CONFIDENTIAL | Nominal dibayar |
| `days_to_settle` | INTEGER | Y | INTERNAL | Hari sampai dibayar |
| `claim_risk_category` | VARCHAR(10) | Y | CONFIDENTIAL | Kategori risiko (advisory) |

## 8. Schema `monitoring`

**Purpose schema:** "kotak hitam" pipeline — status run/task, watermark, metrik, hasil DQ, anomali, rekonsiliasi, alert, insiden. Dibaca oleh exporter Prometheus (`msig_de/exporter.py`, role `msig_monitoring_viewer` yang punya SELECT di seluruh schema `monitoring`), Grafana, Streamlit, dan `cek.py`. DDL: [05_monitoring_tables.sql](../03_Database_Setup/sql/05_monitoring_tables.sql).

### 8.1 `monitoring.pipeline_runs`

- **Purpose:** satu catatan per eksekusi pipeline. **Grain:** satu baris = satu run. **PK:** `run_id`.
- **Writer:** `msig_de/runtime.py::start_run` (INSERT status `RUNNING`, dipanggil `pipeline.t_initialize`), `runtime.finish_run` (UPDATE status akhir), `pipeline.t_quality_gate` (UPDATE `gate_decision`).
- **Reader:** exporter, Grafana (`build_dashboards.py`), Streamlit (**A → Overview & Arsitektur**, **D → Pipeline & Rekonsiliasi**, **F → Profiling & Data Quality**, **H → Run ID Traceability**), `09_Airflow_Orchestration/dags/msig_common.py`, banyak step script (`step09`, `step10`, `step14`, `step16`, `step17`, `step19`, `step20`), `cek.py` M1/M4/M6, latihan `m4_q1_success_rate.sql`.
- **Status semantics:** `SUCCESS` = semua main task sukses; `BLOCKED` = gate FAIL (data ditahan, failure path dijalankan); `FAILED` = exception teknis; `RUNNING` = belum selesai/terputus. Snapshot: SUCCESS 61 · FAILED 13 · BLOCKED 8 · RUNNING 1.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `run_id` | VARCHAR(80) | N | INTERNAL | Run ID pipeline (format `<prefix>_<YYYYMMDDTHHMMSS>_<hex6>`, mis. `full_...`, `inc_...`) |
| `pipeline_name` | VARCHAR(60) | N | INTERNAL | Nama pipeline (teramati: `claims_ai_pipeline`) |
| `run_type` | VARCHAR(20) | N | INTERNAL | `FULL`, `INCREMENTAL` |
| `dataset_version` | VARCHAR(10) | Y | INTERNAL | Versi dataset (mis. `v1`) |
| `orchestrator` | VARCHAR(20) | Y | INTERNAL | `python` (default) atau `airflow` |
| `status` | VARCHAR(20) | N | INTERNAL | `RUNNING`, `SUCCESS`, `BLOCKED`, `FAILED` |
| `gate_decision` | VARCHAR(20) | Y | INTERNAL | `PASS`, `PASS_WITH_WARNINGS`, `FAIL` (NULL bila gate belum jalan) |
| `started_at` | TIMESTAMPTZ | N | INTERNAL | Mulai run |
| `ended_at` | TIMESTAMPTZ | Y | INTERNAL | Selesai run |
| `duration_seconds` | NUMERIC(12,3) | Y | INTERNAL | Durasi run |
| `error_summary` | TEXT | Y | INTERNAL | Ringkasan error (run FAILED/BLOCKED) |
| `scenario` | VARCHAR(60) | Y | INTERNAL | Nama skenario workshop (opsional, `--scenario`) |

### 8.2 `monitoring.task_runs`

- **Grain:** satu baris = satu attempt satu task dalam satu run. **PK:** (`run_id`, `task_id`, `attempt`).
- **Writer:** `runtime._task_row` (dipanggil `runtime.run_task` untuk setiap attempt, termasuk RETRY). **Reader:** `warehouse.commit_watermark` (syarat `warehouse_publish` dan `reconciliation` SUCCESS), `incidents._evidence`, `msig_de/llm.py`, exporter, Streamlit **D → Pipeline & Rekonsiliasi** dan **H → Run ID Traceability**, `cek.py` M1 (`incremental_extract.rows_out`).

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `run_id` | VARCHAR(80) | N | INTERNAL | Run ID pipeline (format `<prefix>_<YYYYMMDDTHHMMSS>_<hex6>`, mis. `full_...`, `inc_...`) |
| `task_id` | VARCHAR(60) | N | INTERNAL | Nama task (MAIN_TASKS / FAILURE_TASKS di `msig_de/pipeline.py`) |
| `attempt` | INTEGER | N | INTERNAL | Nomor percobaan (retry menambah attempt) |
| `status` | VARCHAR(20) | N | INTERNAL | `SUCCESS`, `FAILED`, `RETRY` (nilai teramati) |
| `started_at` | TIMESTAMPTZ | N | INTERNAL | Mulai attempt |
| `ended_at` | TIMESTAMPTZ | Y | INTERNAL | Selesai attempt |
| `duration_seconds` | NUMERIC(12,3) | Y | INTERNAL | Durasi attempt |
| `rows_in` | BIGINT | Y | INTERNAL | Baris masuk (bila dilaporkan task) |
| `rows_out` | BIGINT | Y | INTERNAL | Baris keluar (mis. baris diekstrak) |
| `error_message` | TEXT | Y | INTERNAL | Pesan error attempt gagal |

### 8.3 `monitoring.watermarks`

- **Purpose:** composite watermark (`updated_at`, `pk`) yang sudah **di-commit** per table contract. **Grain:** satu baris = satu table contract (snapshot 11 baris). **PK:** `table_name`.
- **Writer:** `warehouse.commit_watermark` (task `commit_watermark`) — hanya bila `warehouse_publish` **dan** `reconciliation` SUCCESS untuk run tersebut; UPSERT hanya bila nilai baru tidak mundur.
- **Reader:** `etl.get_watermark` (batas bawah extract), exporter (metrik freshness/lag), `step05_incremental_load.py`, `step19b`, `step20`, Streamlit **D → Pipeline & Rekonsiliasi**, `cek.py` M1/M4, latihan `m1_watermark.py`, `m4_q3_freshness.sql`, `perbaiki_upstream.sql`.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `table_name` | VARCHAR(60) | N | INTERNAL | Tabel contract |
| `last_updated_at` | TIMESTAMPTZ | N | INTERNAL | Komponen pertama composite watermark (updated_at) |
| `last_pk` | BIGINT | N | INTERNAL | Komponen kedua composite watermark (PK, pemecah ties) |
| `committed_run_id` | VARCHAR(80) | Y | INTERNAL | Run yang meng-commit |
| `committed_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu commit |

### 8.4 `monitoring.watermark_pending`

- **Purpose:** watermark **usulan** satu run (belum berlaku sampai di-commit). **Grain:** satu baris = (run, table contract). **PK:** (`run_id`, `table_name`).
- **Writer:** `etl.extract` (DELETE baris run ini lalu INSERT per table). **Reader:** `warehouse.commit_watermark`, `warehouse.reconcile` (`rows_extracted` → `source_count`), `step05`, Streamlit **D → Step 5–13 per Run ID**.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `run_id` | VARCHAR(80) | N | INTERNAL | Run ID pipeline (format `<prefix>_<YYYYMMDDTHHMMSS>_<hex6>`, mis. `full_...`, `inc_...`) |
| `table_name` | VARCHAR(60) | N | INTERNAL | Tabel contract |
| `low_updated_at` | TIMESTAMPTZ | Y | INTERNAL | Watermark awal (committed) — batas bawah |
| `low_pk` | BIGINT | Y | INTERNAL | PK watermark awal |
| `new_updated_at` | TIMESTAMPTZ | Y | INTERNAL | Watermark usulan (baris terakhir yang diekstrak) |
| `new_pk` | BIGINT | Y | INTERNAL | PK watermark usulan |
| `upper_bound` | TIMESTAMPTZ | Y | INTERNAL | Batas atas ekstraksi = now() − safety_lag_seconds |
| `rows_extracted` | BIGINT | Y | INTERNAL | Jumlah baris diekstrak (dipakai `source_count` di reconciliation) |
| `created_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu dicatat |

### 8.5 `monitoring.metrics`

- **Grain:** satu baris = satu observasi metrik (run, task, nama). **PK:** `metric_id` · Index `ix_metrics_name_time (metric_name, recorded_at DESC)`.
- **Writer:** `runtime.record_metric` (dipanggil task, termasuk `t_update_metrics`, `t_profile`), `incidents.diagnose_latest_incident` (`llm_duration_seconds`). **Reader:** exporter, Streamlit (`learning/evidence.py`, `viz.py`). **Retention:** `step19b` purge (baris lebih lama dari batas retensi).
- **Metrik teramati (top):** `task_duration_seconds`, `watermark_source_lag_seconds`, `completeness_ratio`, `risk_category_count`, `quarantined_records`, `rows_extracted`, `quality_score`, `rows_published_total`, `duplicates_removed_total`, `llm_duration_seconds`, `task_failures_total`, `task_retries_total`.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `metric_id` | BIGINT | N | INTERNAL | Surrogate key |
| `run_id` | VARCHAR(80) | Y | INTERNAL | Run ID pipeline (format `<prefix>_<YYYYMMDDTHHMMSS>_<hex6>`, mis. `full_...`, `inc_...`) |
| `task_id` | VARCHAR(60) | Y | INTERNAL | Task penghasil metrik |
| `metric_name` | VARCHAR(80) | N | INTERNAL | Nama metrik, mis. `task_duration_seconds`, `rows_published_total`, `quality_score` |
| `metric_value` | DOUBLE | Y | INTERNAL | Nilai |
| `unit` | VARCHAR(20) | Y | INTERNAL | Satuan (`s`, `rows`, `ratio`, `h`, ...) |
| `labels` | JSONB | Y | INTERNAL | Label tambahan JSON (default `{}`) |
| `recorded_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu dicatat |

### 8.6 `monitoring.batch_metrics`

- **Purpose:** fitur level batch harian untuk anomaly detection. **Grain:** satu baris = satu hari kedatangan klaim (`batch_date`, Asia/Jakarta). **PK:** `batch_date`.
- **Writer:** `msig_de/anomaly.py::compute_batch_metrics` (task `batch_metrics`; UPSERT; hari tanpa kedatangan diisi `claim_count = 0`). Sumber: versi terbaru setiap klaim di `staging.stg_claims`.
- **Reader:** `anomaly_model.train`/`infer` (fitur IF: `log_count_ratio`, `log_median_ratio`, `missing_rate`, `duplicate_rate`, `invalid_rate`, `late_arrival_rate`), `step11_train_anomaly_model.py`, exporter, Grafana, Streamlit **F → Anomali & Baseline**, latihan `m3_detektor.py`, `cek.py` M3.4.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `batch_date` | DATE | N | INTERNAL | Hari kedatangan klaim (created_at, Asia/Jakarta) — PK |
| `claim_count` | INTEGER | Y | INTERNAL | Jumlah klaim tiba (0 untuk hari kosong) |
| `total_claimed_amount` | NUMERIC(20,2) | Y | INTERNAL | Σ claimed_amount > 0, non-duplikat |
| `mean_claimed_amount` | NUMERIC(18,2) | Y | INTERNAL | Rata-rata claimed_amount (> 0, non-duplikat) |
| `median_claimed_amount` | NUMERIC(18,2) | Y | INTERNAL | Median claimed_amount (> 0, non-duplikat) |
| `missing_rate` | NUMERIC(8,5) | Y | INTERNAL | Porsi klaim tanpa claim_type atau claimed_amount |
| `duplicate_rate` | NUMERIC(8,5) | Y | INTERNAL | Porsi claim_number berulang |
| `invalid_rate` | NUMERIC(8,5) | Y | INTERNAL | Porsi nominal ≤ 0, status di luar domain, atau incident > submission |
| `late_arrival_rate` | NUMERIC(8,5) | Y | INTERNAL | Porsi klaim tiba > 3 hari setelah submission_date |
| `product_volume` | JSONB | Y | INTERNAL | Jumlah klaim per claim_type (JSON) |
| `freshness_hours` | NUMERIC(10,2) | Y | INTERNAL | Jam sejak klaim terakhir tiba |
| `computed_run_id` | VARCHAR(80) | Y | INTERNAL | Run yang menghitung |
| `computed_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu dihitung |

### 8.7 `monitoring.anomaly_results`

- **Purpose:** hasil **Detect** (runtime AI) per batch. **Grain:** satu baris = (batch_date, detector, model_version). **PK:** `anomaly_id` · **UNIQUE:** (`batch_date`, `detector`, `model_version`).
- **Writer:** `msig_de/anomaly_model.py::infer` (task `anomaly_inference`; detector `isolation_forest` hanya bila ada model ACTIVE; `robust_seasonal` selalu). Bila ada anomali, task `pipeline.t_anomaly_inference` memanggil `runtime.raise_alert` (`abnormal_batch_detected`, WARNING). Review: Streamlit **F → Anomali & Baseline** (role `msig_governance_reviewer`, UPDATE `review_status` + audit_log `ANOMALY_REVIEW`).
- **Reader:** `incidents._evidence` (≤ 10 baris), exporter, Grafana, Streamlit, `step12_detect_anomaly.py`, `step20`, `cek.py` M3.6. **Penting:** flag anomali **tidak** memengaruhi Quality Gate.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `anomaly_id` | BIGINT | N | INTERNAL | Surrogate key |
| `batch_date` | DATE | N | INTERNAL | Batch harian yang dinilai |
| `run_id` | VARCHAR(80) | Y | INTERNAL | Run ID pipeline (format `<prefix>_<YYYYMMDDTHHMMSS>_<hex6>`, mis. `full_...`, `inc_...`) |
| `detector` | VARCHAR(40) | N | INTERNAL | `isolation_forest` atau `robust_seasonal` |
| `model_version` | VARCHAR(40) | Y | INTERNAL | Versi model IF atau `rules-v1` untuk robust_seasonal |
| `anomaly_score` | DOUBLE | Y | INTERNAL | Skor (IF: −decision_function, makin tinggi makin aneh; bukan probabilitas) |
| `threshold` | DOUBLE | Y | INTERNAL | Ambang (IF: kuantil 0.95 skor training) |
| `is_anomaly` | BOOLEAN | N | INTERNAL | TRUE bila skor melewati ambang |
| `detected_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu inference |
| `review_status` | VARCHAR(20) | Y | INTERNAL | `PENDING_REVIEW`, `NOT_REQUIRED`, `CONFIRMED_ANOMALY`, `FALSE_POSITIVE`, `EXPECTED_BUSINESS_EVENT` |
| `details` | JSONB | Y | INTERNAL | Detail detektor (JSON) |

### 8.8 `monitoring.dq_results`

- **Grain:** satu baris = satu rule/expectation dievaluasi pada satu table dalam satu run. **PK:** `result_id`.
- **Writer:** `quality.evaluate` (task `quality_gate`; DELETE `rule_engine='CUSTOM'` run ini, lalu INSERT) dan `gx_suite.run_gx` (task `great_expectations`; DELETE `rule_engine='GX'` run ini, lalu INSERT). Kedua sumber digabung `quality.decide_gate`.
- **Reader:** `quality.decide_gate`, `incidents._evidence` (≤ 25 baris), exporter, Streamlit **F → Profiling & Data Quality**, `step10`, `cek.py` M3.3, latihan `m4_q2_top_dq_rules.sql`, `m6_role_auditor.sql`.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `result_id` | BIGINT | N | INTERNAL | Surrogate key |
| `run_id` | VARCHAR(80) | N | INTERNAL | Run ID pipeline (format `<prefix>_<YYYYMMDDTHHMMSS>_<hex6>`, mis. `full_...`, `inc_...`) |
| `table_name` | VARCHAR(60) | Y | INTERNAL | Tabel yang dievaluasi |
| `rule_id` | VARCHAR(80) | Y | INTERNAL | ID rule / expectation |
| `rule_engine` | VARCHAR(20) | Y | INTERNAL | `CUSTOM` (`msig_de/quality.py`) atau `GX` (`msig_de/gx_suite.py`) |
| `severity` | VARCHAR(10) | Y | INTERNAL | `INFO`, `WARNING`, `ERROR`, `CRITICAL` (efektif, setelah eskalasi error-rate) |
| `evaluated_rows` | BIGINT | Y | INTERNAL | Baris dievaluasi |
| `failed_rows` | BIGINT | Y | INTERNAL | Baris gagal |
| `failure_rate` | NUMERIC(8,5) | Y | INTERNAL | failed_rows / evaluated_rows |
| `passed` | BOOLEAN | Y | INTERNAL | TRUE bila failed_rows = 0 |
| `details` | JSONB | Y | INTERNAL | JSON: description, action, base_severity |
| `evaluated_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu evaluasi |

### 8.9 `monitoring.reconciliation`

- **Purpose:** bukti invariant per run untuk 4 table (`warehouse.RECON_TABLES`: customers, policies, premium_payments, claims). **Grain:** satu baris = (run, table). **PK:** `recon_id`.
- **Writer:** `warehouse.reconcile` (task `reconciliation`; DELETE baris run lalu INSERT). PASS bila `extracted_count = staged_count`, `published_count = staged − quarantined − dedup`, dan selisih amount < 0.01; ada FAIL → `RuntimeError`, watermark tidak di-commit.
- **Reader:** exporter, Grafana, Streamlit **D → Pipeline & Rekonsiliasi**, `step04_full_load.py`, `step05_incremental_load.py`, `step20`, `cek.py` M1.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `recon_id` | BIGINT | N | INTERNAL | Surrogate key |
| `run_id` | VARCHAR(80) | N | INTERNAL | Run ID pipeline (format `<prefix>_<YYYYMMDDTHHMMSS>_<hex6>`, mis. `full_...`, `inc_...`) |
| `table_name` | VARCHAR(60) | Y | INTERNAL | `customers`, `policies`, `premium_payments`, `claims` |
| `source_count` | BIGINT | Y | INTERNAL | rows_extracted dari watermark_pending (audit saja, tidak dibandingkan) |
| `extracted_count` | BIGINT | Y | INTERNAL | Distinct PK di raw_<t> |
| `staged_count` | BIGINT | Y | INTERNAL | Baris stg_<t> run ini |
| `quarantined_count` | BIGINT | Y | INTERNAL | Baris `_dq_status = QUARANTINED` |
| `deduplicated_count` | BIGINT | Y | INTERNAL | Baris duplikat non-quarantine |
| `published_count` | BIGINT | Y | INTERNAL | Baris warehouse dengan loaded_run_id = run |
| `source_amount` | NUMERIC(22,2) | Y | INTERNAL | Σ amount valid di staging |
| `published_amount` | NUMERIC(22,2) | Y | INTERNAL | Σ amount di warehouse untuk run |
| `difference` | BIGINT | Y | INTERNAL | published − (staged − quarantined − dedup) |
| `status` | VARCHAR(10) | Y | INTERNAL | `PASS`, `FAIL` |
| `checked_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu cek |

### 8.10 `monitoring.alerts`

- **Grain:** satu baris = satu alert aplikasi. **PK:** `alert_id`.
- **Writer:** `runtime.raise_alert` (`quality_gate_failed` CRITICAL dari `pipeline.t_quality_gate`, `abnormal_batch_detected` WARNING dari `pipeline.t_anomaly_inference`), `incidents.notify` (`incident_notification`). Kode tidak pernah menulis `resolved_at`. (Alert Prometheus di `13_Infrastructure/prometheus/alert_rules.yml` adalah mekanisme terpisah, tidak ditulis ke table ini.)
- **Reader:** exporter, Streamlit **F → System Health & Tools**, `step20`.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `alert_id` | BIGINT | N | INTERNAL | Surrogate key |
| `run_id` | VARCHAR(80) | Y | INTERNAL | Run ID pipeline (format `<prefix>_<YYYYMMDDTHHMMSS>_<hex6>`, mis. `full_...`, `inc_...`) |
| `alert_name` | VARCHAR(80) | Y | INTERNAL | Teramati: `abnormal_batch_detected`, `quality_gate_failed`, `incident_notification` |
| `severity` | VARCHAR(10) | Y | INTERNAL | `WARNING`, `HIGH`, `CRITICAL` (teramati) |
| `message` | TEXT | Y | INTERNAL | Pesan alert |
| `status` | VARCHAR(12) | Y | INTERNAL | Default `FIRING` |
| `created_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu alert |
| `resolved_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu selesai (belum diisi oleh kode) |

### 8.11 `monitoring.incidents`

- **Grain:** satu baris = satu insiden (run gagal atau di-block). **PK:** `incident_id`.
- **Writer:** `incidents.create_incident` (task `create_incident`; severity `CRITICAL` bila gate FAIL, selain itu `HIGH`), `incidents.diagnose_latest_incident` (UPDATE `llm_interaction_id`, status `IN_REVIEW`), `incidents.apply_review_decision` (UPDATE status `RESOLVED`/`OPEN`).
- **Reader:** exporter, Grafana, Streamlit **F → Incident & Human Review**, `cek.py` M5.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `incident_id` | BIGINT | N | INTERNAL | Surrogate key |
| `run_id` | VARCHAR(80) | Y | INTERNAL | Run ID pipeline (format `<prefix>_<YYYYMMDDTHHMMSS>_<hex6>`, mis. `full_...`, `inc_...`) |
| `task_id` | VARCHAR(60) | Y | INTERNAL | Task gagal / `quality_gate` |
| `severity` | VARCHAR(10) | Y | INTERNAL | `HIGH`, `CRITICAL` (teramati) |
| `title` | VARCHAR(200) | Y | INTERNAL | Judul insiden |
| `sanitized_evidence` | JSONB | Y | CONFIDENTIAL (tersanitasi) | Evidence tersanitasi (task_runs, dq_results, anomaly_results, gate, contract, log excerpt) |
| `status` | VARCHAR(20) | Y | INTERNAL | `OPEN` → `IN_REVIEW` (setelah diagnosis) → `RESOLVED` (review APPROVED) / `OPEN` (REJECTED) |
| `llm_interaction_id` | BIGINT | Y | INTERNAL | Rujukan ke governance.llm_interactions (tanpa FK) |
| `created_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu dibuat |
| `resolved_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu resolved |

### 8.12 `monitoring.v_quarantine_counts` (view)

- **Purpose:** agregat karantina tanpa payload PII untuk observability. **Grain:** satu baris = (table_name, review_status).
- **Definisi:** `SELECT table_name, review_status, count(*) FROM staging.quarantine GROUP BY 1, 2` ([07_roles_and_grants.sql](../03_Database_Setup/sql/07_roles_and_grants.sql)); GRANT SELECT ke `msig_monitoring_viewer`, `msig_governance_reviewer`.
- **Reader:** exporter, Grafana, Streamlit **F → Profiling & Data Quality**, `step19` (uji ALLOWED).

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `table_name` | VARCHAR(60) | Y | INTERNAL | Tabel asal |
| `review_status` | VARCHAR(20) | Y | INTERNAL | Status review |
| `records` | BIGINT | Y | INTERNAL | Jumlah baris karantina (agregat; tanpa payload) |

## 9. Schema `governance`

**Purpose schema:** jejak tata kelola — registry klasifikasi, audit, registry model, human review, dan log interaksi LLM. DDL: [06_governance_tables.sql](../03_Database_Setup/sql/06_governance_tables.sql). Dibaca `msig_governance_reviewer` (SELECT seluruh schema); `msig_monitoring_viewer` hanya kolom status `human_review`.

### 9.1 `governance.column_classification`

- **Purpose:** registry klasifikasi kolom (label, bukan penegakan). **Grain:** satu baris = satu kolom. **PK:** (`schema_name`, `table_name`, `column_name`). Snapshot: 117 baris, semuanya `schema_name = 'source'`.
- **Writer:** `03_Database_Setup/step03_load_source_data.py::register_classification` — DELETE baris `source` lalu INSERT dari contract. Aturan `protection_rule`: RESTRICTED+SENSITIVE → `EXCLUDE`; `national_id` → `PSEUDONYMIZE`; RESTRICTED lain → `MASK`; PERSONAL → `GENERALIZE`; selain itu `NONE`. `ai_values_allowed = NOT (personal OR sensitive OR restricted)`.
- **Reader:** Streamlit **G → Governance & Audit**, `step19` (cek cakupan 117 kolom), `12_Application/learning/viz.py`.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `schema_name` | VARCHAR(30) | N | INTERNAL | Schema (saat ini hanya `source`) |
| `table_name` | VARCHAR(60) | N | INTERNAL | Tabel |
| `column_name` | VARCHAR(60) | N | INTERNAL | Kolom |
| `classification` | VARCHAR(20) | Y | INTERNAL | `PUBLIC`, `INTERNAL`, `CONFIDENTIAL`, `RESTRICTED` |
| `is_personal` | BOOLEAN | Y | INTERNAL | Tag PERSONAL |
| `is_sensitive` | BOOLEAN | Y | INTERNAL | Tag SENSITIVE |
| `ai_metadata_allowed` | BOOLEAN | Y | INTERNAL | Nama/tipe boleh dikirim ke AI (selalu TRUE) |
| `ai_values_allowed` | BOOLEAN | Y | INTERNAL | Nilai boleh dikirim ke AI (FALSE bila PERSONAL/SENSITIVE/RESTRICTED) |
| `protection_rule` | VARCHAR(40) | Y | INTERNAL | `NONE`, `GENERALIZE`, `MASK`, `PSEUDONYMIZE`, `EXCLUDE` |
| `description` | TEXT | Y | INTERNAL | Deskripsi dari contract |
| `updated_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu registrasi |

### 9.2 `governance.audit_log`

- **Grain:** satu baris = satu aksi yang diaudit. **PK:** `audit_id`.
- **Writer:** `model_registry.activate` (`MODEL_ACTIVATE`), `incidents.apply_review_decision` (`HUMAN_REVIEW_DECISION`), `step19_execute_governance_checks.py::audit` (`GOVERNANCE_CHECK`), `step19b::purge` (`RETENTION_DRY_RUN`, atau `RETENTION_PURGE` dengan `--apply`), Streamlit `07_anomalies.py` (`ANOMALY_REVIEW`).
- **Reader:** Streamlit **G → Governance & Audit**, `learning/exec_control.py`, `step20`.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `audit_id` | BIGINT | N | INTERNAL | Surrogate key |
| `event_time` | TIMESTAMPTZ | Y | INTERNAL | Waktu event |
| `actor` | VARCHAR(80) | Y | INTERNAL | Pelaku (nama reviewer, `streamlit_ui`, skrip) |
| `db_role` | VARCHAR(60) | Y | INTERNAL | Role DB saat aksi (current_user) |
| `action` | VARCHAR(60) | Y | INTERNAL | Teramati: `GOVERNANCE_CHECK`, `MODEL_ACTIVATE`, `RETENTION_DRY_RUN`; kode juga menulis `HUMAN_REVIEW_DECISION`, `ANOMALY_REVIEW` |
| `object_name` | VARCHAR(160) | Y | INTERNAL | Objek, mis. `human_review:12` |
| `outcome` | VARCHAR(10) | Y | INTERNAL | `ALLOWED`, `DENIED`, `PASS` (teramati) |
| `details` | JSONB | Y | INTERNAL | Detail JSON |

### 9.3 `governance.model_registry`

- **Grain:** satu baris = satu versi model. **PK:** (`model_name`, `model_version`). Lifecycle `CANDIDATE` → `ACTIVE` → `RETIRED`; paling banyak satu ACTIVE per `model_name`.
- **Writer:** `model_registry.save_and_register` (INSERT CANDIDATE, dipanggil `anomaly_model.train` / `risk.train`), `model_registry.activate` (RETIRED-kan ACTIVE lama, ACTIVE-kan versi baru, tulis audit_log).
- **Reader:** `anomaly_model.infer`, `risk.score_run` (memuat model ACTIVE + verifikasi `artifact_sha256`), `training_tasks.py`, `dag_05_model_training.py`, Streamlit **C → Training, Registry & Activation** dan **G → Governance & Audit**, `step19`, `step19b`, `step20`, `cek.py` M3/M5.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `model_name` | VARCHAR(60) | N | INTERNAL | `batch_anomaly_iforest`, `claim_risk_classifier` |
| `model_version` | VARCHAR(40) | N | INTERNAL | `v<YYYYMMDDHHMMSS>` |
| `model_type` | VARCHAR(60) | Y | INTERNAL | `IsolationForest`, `logistic_regression` (teramati); `random_forest` bila menang seleksi di `risk.train` |
| `artifact_path` | TEXT | Y | INTERNAL | Path file `model.joblib` |
| `artifact_sha256` | CHAR(64) | Y | INTERNAL | Hash artefak (integritas) |
| `trained_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu training |
| `training_window` | VARCHAR(60) | Y | INTERNAL | Deskripsi jendela data training |
| `feature_list` | JSONB | Y | INTERNAL | Daftar fitur (JSON) |
| `params` | JSONB | Y | INTERNAL | Hyperparameter (JSON) |
| `metrics` | JSONB | Y | INTERNAL | Metrik evaluasi (JSON) |
| `status` | VARCHAR(12) | Y | INTERNAL | `CANDIDATE` (default) → `ACTIVE` → `RETIRED` |
| `activated_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu aktivasi |
| `activated_by` | VARCHAR(80) | Y | INTERNAL | Pengaktif |
| `notes` | TEXT | Y | INTERNAL | Catatan |

### 9.4 `governance.human_review`

- **Grain:** satu baris = satu item yang menunggu keputusan manusia. **PK:** `review_id`.
- **Writer:** `incidents.request_human_review` (INSERT `INCIDENT`, `LLM_DIAGNOSIS`, `QUARANTINE_BATCH`), `incidents.apply_review_decision` (CLI `.venv/bin/python -m msig_de.incidents review --review-id N --decision APPROVED|REJECTED --reviewer NAME`; role `msig_governance_reviewer` hanya boleh UPDATE `status`, `reviewer`, `decision_notes`, `decided_at`).
- **Reader:** exporter (kolom status saja), Streamlit **F → Incident & Human Review**, `step19`, `step20`, `cek.py` M5.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `review_id` | BIGINT | N | INTERNAL | Surrogate key |
| `item_type` | VARCHAR(30) | Y | INTERNAL | `INCIDENT`, `LLM_DIAGNOSIS`, `QUARANTINE_BATCH` (teramati) |
| `item_ref` | VARCHAR(120) | Y | INTERNAL | Rujukan item (mis. incident_id) |
| `run_id` | VARCHAR(80) | Y | INTERNAL | Run ID pipeline (format `<prefix>_<YYYYMMDDTHHMMSS>_<hex6>`, mis. `full_...`, `inc_...`) |
| `summary` | TEXT | Y | INTERNAL | Ringkasan untuk reviewer |
| `status` | VARCHAR(12) | Y | INTERNAL | `PENDING` (default) → `APPROVED` / `REJECTED` |
| `requested_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu diminta |
| `reviewer` | VARCHAR(80) | Y | INTERNAL | Nama reviewer |
| `decision_notes` | TEXT | Y | INTERNAL | Catatan keputusan (tersanitasi) |
| `decided_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu keputusan |

### 9.5 `governance.llm_interactions`

- **Purpose:** jejak audit setiap diagnosis LLM (**Diagnose**). **Grain:** satu baris = satu panggilan diagnosis untuk satu insiden. **PK:** `interaction_id`.
- **Writer:** `incidents.diagnose_latest_incident` (task `llm_diagnosis`; memanggil `llm.diagnose` → `validate_output`). **Reader:** Streamlit **F → Incident & Human Review**, `step18_validate_ai_output.py`, `step19`, `learning/exec_control.py`, `cek.py` M5 (status VALID terbaru).
- **Snapshot:** OFFLINE_MOCK/mock 12 · REAL_API/openrouter 7 · OFFLINE_MOCK_FALLBACK 2 — semuanya `VALID`.

| Column | Type | Nullable | Classification | Business definition / allowed values |
|---|---|---|---|---|
| `interaction_id` | BIGINT | N | INTERNAL | Surrogate key |
| `run_id` | VARCHAR(80) | Y | INTERNAL | Run ID pipeline (format `<prefix>_<YYYYMMDDTHHMMSS>_<hex6>`, mis. `full_...`, `inc_...`) |
| `incident_id` | BIGINT | Y | INTERNAL | Insiden yang didiagnosis |
| `mode` | VARCHAR(30) | Y | INTERNAL | `OFFLINE_MOCK`, `REAL_API`, `OFFLINE_MOCK_FALLBACK` |
| `provider` | VARCHAR(30) | Y | INTERNAL | `mock`, `openrouter`, `anthropic` |
| `model` | VARCHAR(80) | Y | INTERNAL | Nama model LLM |
| `prompt_sha256` | CHAR(64) | Y | INTERNAL | Hash prompt (audit tanpa menyimpan prompt mentah) |
| `sanitized_input` | JSONB | Y | CONFIDENTIAL (tersanitasi) | Input tersanitasi (JSON) |
| `injection_flags` | JSONB | Y | INTERNAL | Pola prompt injection yang terdeteksi |
| `raw_output` | TEXT | Y | CONFIDENTIAL | Output mentah LLM |
| `parsed_output` | JSONB | Y | CONFIDENTIAL | Output tervalidasi DiagnosisModel (JSON) |
| `validation_status` | VARCHAR(20) | Y | INTERNAL | `VALID` (teramati) atau status gagal validasi |
| `validation_errors` | JSONB | Y | INTERNAL | Error validasi (JSON) |
| `latency_ms` | INTEGER | Y | INTERNAL | Latensi panggilan |
| `input_tokens` | INTEGER | Y | INTERNAL | Token input |
| `output_tokens` | INTEGER | Y | INTERNAL | Token output |
| `attempts` | INTEGER | Y | INTERNAL | Jumlah percobaan |
| `created_at` | TIMESTAMPTZ | Y | INTERNAL | Waktu dicatat |

## 10. Source-to-target mapping

Mapping berikut diturunkan langsung dari SQL `UPSERTS` di [msig_de/warehouse.py](../msig_de/warehouse.py) (diverifikasi 2026-12-13). Semua UPSERT membaca hanya baris `_run_id = :r AND _dq_status IN ('VALID','WARNING') AND NOT _is_duplicate`. Kolom yang tidak disebut **tidak** dipublish.

| Target table.column | Source (staging) | Transformasi / rule |
|---|---|---|
| `dim_product.*` (product_id … product_status) | `stg_products` kolom sama | Copy langsung; `premium_rate` tidak dipublish |
| `dim_product.source_updated_at` | `stg_products.updated_at` | Guard UPSERT |
| `dim_agent.*` (agent_id … agent_status) | `stg_agents` | Copy langsung; `agent_name` tidak dipublish |
| `dim_customer.customer_pseudo_id` | `stg_customers.national_id` (fallback `customer_code`) | `security.pseudonymize(v, "PER")` = `PER_` + 16 hex HMAC-SHA256 (key `PSEUDONYM_SALT`) |
| `dim_customer.customer_code, full_name, email, phone_number, gender, city, province, region, occupation, income_band, registration_date` | `stg_customers` | Copy langsung (akses dibatasi GRANT) |
| `dim_customer.birth_year` | `stg_customers.date_of_birth` | `extract(year FROM date_of_birth)` |
| `dim_customer.age_band` | `stg_customers.date_of_birth` | `<30`, `30-44`, `45-59`, `60+`, `UNKNOWN` (usia saat publish) |
| `dim_customer.is_duplicate_suspect` | `stg_customers._dq_issues` | `LIKE '%CUS_DUPLICATE_PERSON%'` |
| `dim_policy.customer_key / product_key / agent_key` | `stg_policies.customer_id / product_code / agent_id` | Lookup `dim_customer.customer_id`, `dim_product.product_code` (INNER JOIN), `dim_agent.agent_id` (LEFT JOIN) |
| `dim_policy.policy_number, issue_date, start_date, end_date, sum_assured, annual_premium, payment_frequency, policy_status` | `stg_policies` | Copy langsung; `application_date` tidak dipublish |
| `fact_premium_schedule.policy_key, product_key` | `stg_premium_schedules.policy_id` | Lookup `dim_policy` |
| `fact_premium_schedule.due_date_key` | `stg_premium_schedules.due_date` | `to_char(due_date,'YYYYMMDD')::int` |
| `fact_premium_payment.policy_key, customer_key, product_key` | `stg_premium_payments.policy_id` | Lookup `dim_policy` |
| `fact_premium_payment.payment_date_key` | `stg_premium_payments.payment_date` | `YYYYMMDD` |
| `fact_premium_payment.due_date_key, due_amount` | `fact_premium_schedule` via `schedule_id` | LEFT JOIN (NULL bila jadwal tidak ada) |
| `fact_premium_payment.days_late` | `payment_date`, `due_date_key` | `payment_date − to_date(due_date_key)` |
| `fact_claim.policy_key, customer_key, product_key, agent_key` | `stg_claims.policy_id` | Lookup `dim_policy` (INNER JOIN) |
| `fact_claim.submission_date_key / incident_date_key` | `stg_claims.submission_date / incident_date` | `YYYYMMDD` |
| `fact_claim.claim_type` | `stg_claims.claim_type` | `COALESCE(claim_type, 'UNKNOWN')` |
| `fact_claim.diagnosis_group` | `stg_claims.diagnosis_code` | `left(diagnosis_code, 1)` (generalisasi data kesehatan; kode lengkap tidak dipublish) |
| `fact_claim.arrival_lag_days` | `stg_claims.created_at`, `submission_date` | `(created_at AT TIME ZONE 'Asia/Jakarta')::date − submission_date` |
| `fact_claim.is_late_arrival` | sama | `arrival_lag_days > 3` |
| `fact_claim.claim_risk_score, claim_risk_category, risk_model_version, risk_inference_timestamp` | `staging.enriched_claims` (run_id, claim_id) | LEFT JOIN; saat update memakai `COALESCE(baru, lama)` agar skor lama tidak hilang |
| `fact_claim.assessed_amount, decision, assessment_date` | `stg_claim_assessments` | `fact_claim_lifecycle`: versi VALID/WARNING terbaru per klaim (`DISTINCT ON … ORDER BY updated_at DESC`) lintas run |
| `fact_claim.settled_amount, settlement_date` | `stg_claim_settlements` | Sama seperti di atas |
| `fact_claim.days_to_settle` | `settlement_date`, `submission_date_key` | `settlement_date − to_date(submission_date_key)` |
| semua dim/fact `.source_updated_at, loaded_run_id, loaded_at` | `stg_<t>.updated_at`, run_id, `now()` | Audit + reconciliation (`loaded_run_id = run`) |

Kolom source yang **tidak pernah** sampai ke warehouse: `customers.national_id` (hanya sebagai input token), `customers.date_of_birth`, `address_line`, `marital_status`; `agents.agent_name`; `products.premium_rate`; `policies.application_date`; `claims.hospital_name`, `hospital_city`, `diagnosis_code` (hanya huruf pertama); `claim_settlements.bank_account_number`, `settlement_method`; `claim_assessments.assessor_code`, `decision_reason`; seluruh `beneficiaries` dan `claim_investigation_outcomes`.

Mapping versi naratif: [MASTER §9.4 Source-to-Target Mapping](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#94-source-to-target-mapping).

## 11. Proses: membangun dan memvalidasi physical schema dari data contract (A–L)

### A. Business Context

Laporan klaim dan premi MSIG hanya bisa dipercaya bila struktur data di setiap layer diketahui dan konsisten. Bila contract, DDL, dan dokumentasi berbeda, analis bisa memakai kolom yang salah (mis. menjumlahkan klaim duplikat), auditor tidak bisa membuktikan kolom PII terlindungi, dan perubahan sistem sumber (schema drift) lolos tanpa terdeteksi.

### B. Technical Objective

Menghasilkan schema `source` dan `staging` yang identik dengan contract, schema `warehouse`/`monitoring`/`governance` sesuai DDL, registry `governance.column_classification` berisi 117 kolom source, dan dokumen ini yang cocok dengan catalog aktual.

### C. Position in End-to-End Flow

- **Sebelumnya:** konfigurasi (`00_Project_Configuration/config.yaml`, `.env`) dan data contract (Lifecycle A).
- **Saat ini:** `step02` membuat schema/role/GRANT (`make db`, **destruktif** `--reset`), `step03` memuat data + registry (`make load`).
- **Berikutnya:** full load (`make full`) yang mengisi `staging`, `warehouse`, `monitoring`.
- **Mandatory**, dijalankan **sekali per environment** (Lifecycle B). Verifikasi dictionary (bagian 2) boleh dijalankan kapan saja (read-only).

### D. Relevant Files

| File Path | Function/Class | Purpose | Called By |
|---|---|---|---|
| `msig_de/contracts.py` | `TABLES`, `LOAD_ORDER`, `VALID_VALUES`, `generate_source_ddl`, `classification`, `is_sensitive` | Data contract source | step02, step03, `schema_validation.py`, `quality.py` |
| `03_Database_Setup/step02_create_database_schema.py` | `render_staging_ddl`, `OUTBOX_DDL`, `main` | Generate + eksekusi DDL, role, GRANT | `make db` |
| `03_Database_Setup/sql/01…07_*.sql` | — | DDL schema, table, role, GRANT, view | step02 |
| `03_Database_Setup/step03_load_source_data.py` | `load`, `register_classification` | Muat CSV ke source + registry | `make load` |
| `msig_de/schema_validation.py` | `validate_columns`, `validate_dataframe` | Deteksi schema drift | step03, task `schema_validation` |
| `msig_de/warehouse.py` | `UPSERTS`, `DIM_DATE_SQL`, `publish` | Mapping staging → warehouse | task `warehouse_publish` |

### E. Prerequisites

- PostgreSQL berjalan dan `.env` berisi koneksi (jangan dibuka/dibagikan). Cek: `.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql('SELECT 1 AS ok'))"` → satu baris `ok = 1`.
- `.venv` aktif atau dipanggil langsung (`.venv/bin/python`).
- Untuk verifikasi isi: `make full` sudah pernah dijalankan (`monitoring.pipeline_runs` berisi run FULL SUCCESS).

### F. Input

- `msig_de/contracts.py` (11 table, 117 kolom, 3 FK enforced).
- DDL manual `04_warehouse_tables.sql`, `05_monitoring_tables.sql`, `06_governance_tables.sql`, `07_roles_and_grants.sql`.
- CSV `02_Synthetic_Data/output/<versi>/<size>/source/*.csv` (untuk step03).

### G. Processing Logic

1. `generate_source_ddl()` membaca `TABLES` sesuai `LOAD_ORDER`, menulis kolom (`NOT NULL` bila `nullable=False`), `CONSTRAINT pk_<t>`, FK hanya dari `fks`, `COMMENT`, dan index `(updated_at, pk)`. Hanya mengembalikan string.
2. `render_staging_ddl()` membuat `raw_<t>` (semua TEXT + `_run_id`, `_extracted_at`, `_source_system`) dan `stg_<t>` (type contract + `_run_id`, `_dq_status`, `_dq_issues`, `_is_duplicate`, `_transformed_at`, PK `(_run_id, pk)`), ditambah `quarantine`, `enriched_claims`, `elt_claims_clean`.
3. step02 mengeksekusi file SQL 01–07 + `OUTBOX_DDL`.
4. step03 `load` memvalidasi header CSV dengan `validate_columns`; bila ada drift → status `SCHEMA_DRIFT`, tidak ada yang ditulis. Bila lolos → TRUNCATE + COPY, lalu `register_classification` (hanya DB utama) dan `ANALYZE`.

### H. Execution Instructions

1. Buka terminal; `cd` ke repo root.
2. **Jangan** menjalankan `make db` pada database yang sudah berisi data yang ingin dipertahankan (DESTRUKTIF). Untuk dokumentasi cukup verifikasi read-only.
3. Jalankan tiga query verifikasi di [bagian 2](#2-cara-membaca-dan-memverifikasi-dokumen-ini).
4. Jalankan cek registry:

```bash
# Working directory: repo root · Environment: .venv
.venv/bin/python -c "from msig_de.db import read_sql; print(read_sql(\"SELECT schema_name, count(*) n, count(*) FILTER (WHERE protection_rule <> 'NONE') protected FROM governance.column_classification GROUP BY 1\"))"
```

5. Bandingkan hasil dengan bagian 3 (inventaris) dan 9.1.

### I. Output

- 68 table + 3 view di 5 schema (bagian 3); 88 constraint.
- `governance.column_classification`: 117 baris `source`; 18 kolom dengan `protection_rule ≠ NONE` (snapshot).
- Evidence load: `15_Execution_Evidence/03_database/load_report_*.json`.

### J. Validation

| Cek | Expected | Gagal bila |
|---|---|---|
| Jumlah table/view | 71 baris (68 BASE TABLE, 3 VIEW) | Ada table hilang/tambahan → DDL berubah tanpa update dokumen |
| Registry | `schema_name = source`, `n = 117`, `protected = 18` | < 117 → step03 belum jalan atau contract berubah |
| FK source | tepat 3 FK (`fk_policies_customer_id`, `fk_beneficiaries_policy_id`, `fk_premium_schedules_policy_id`) | Lebih/kurang → contract `fks` berubah |
| Kolom `stg_<t>` = kolom contract + 5 metadata | Untuk 11 table | Beda → step02 belum dijalankan ulang setelah contract berubah |

Automated: `.venv/bin/python -m pytest 14_Testing/tests -m "not integration" -q` (antara lain `14_Testing/tests/test_unit_schema_dq.py` untuk contract/schema validation); `python 17_Praktikum/cek.py M1` memeriksa source terisi, full load, rekonsiliasi, watermark.

### K. Troubleshooting

| Gejala | Root cause | Diagnosis | Perbaikan |
|---|---|---|---|
| `relation "warehouse.xxx" does not exist` | Schema belum dibuat / DB salah | Query bagian 2 | Jalankan Lifecycle B (`make db` → `make load`) di DB yang benar |
| step03 mengembalikan `SCHEMA_DRIFT` | Header CSV ≠ contract (mis. dataset V3) | Baca field `drift` di output step03 | Pakai dataset yang sesuai contract, atau ubah contract lalu `step02` ulang (Lifecycle A) |
| Registry kosong | `register_classification` dilewati (DB benchmark, `db_name` diisi) | Query registry di H.4 | Jalankan `make load` untuk DB utama |
| `permission denied` saat analis query `dim_customer.full_name` | Perilaku yang benar (kolom RESTRICTED tidak di-GRANT) | — | Pakai `warehouse.v_customer_masked` |

### L. Next Step

Lanjut ke full load (`make full`, task `initialize` … `finalize`; lihat [step_by_step_execution.md](step_by_step_execution.md)). Output proses ini (schema kosong + `source.*` terisi + registry) menjadi input `etl.extract`.

## 12. Discrepancy dan known gaps

| # | Temuan | Dampak | Status |
|---|---|---|---|
| 1 | `staging.elt_claims_clean` dibuat step02 tetapi tidak ditulis/dibaca kode mana pun (0 baris) | Table "yatim"; dapat membingungkan peserta | Didokumentasikan; kode tidak diubah |
| 2 | Registry `governance.column_classification` hanya mencakup schema `source` | Klasifikasi warehouse/monitoring/governance hanya turunan dokumentasi (ditandai "(turunan)") | Known limitation |
| 3 | `staging.quarantine.record_payload` menyimpan baris lengkap termasuk PII | Akses table ini harus dibatasi; observability memakai `v_quarantine_counts` | Didokumentasikan |
| 4 | Versi dokumen sebelumnya menulis `customer_pseudo_id = HMAC-SHA256(national_id, PSEUDONYM_SALT)` | Kurang tepat: format `PER_` + 16 hex, fallback `customer_code` bila national_id kosong | Diperbaiki |
| 5 | Versi sebelumnya menaruh nilai domain berformat `A \| B` tanpa escape di tabel Markdown (merusak kolom tabel) dan tidak mendokumentasikan staging/monitoring/governance per kolom | Tabel rusak / tidak lengkap | Diperbaiki |
| 6 | `monitoring.alerts.resolved_at` dan `source.outbox_events.published_at` tidak pernah diisi kode | Kolom selalu NULL | Didokumentasikan |
| 7 | Data mart tidak dibaca kode aplikasi spesifik (hanya ad-hoc / DB Explorer) | Tidak ada validasi otomatis isi mart selain jumlah baris di `refresh_marts` | Didokumentasikan |
