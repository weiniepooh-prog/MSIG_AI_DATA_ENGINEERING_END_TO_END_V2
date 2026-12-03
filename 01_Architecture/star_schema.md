# Star Schema `warehouse` (SYNTHETIC)

DDL: `03_Database_Setup/sql/04_warehouse_tables.sql` · Publish logic: `msig_de/warehouse.py` · Marts (ELT SQL): `04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql`

```mermaid
erDiagram
  dim_date ||--o{ fact_claim : submission_date_key
  dim_customer ||--o{ fact_claim : customer_key
  dim_product ||--o{ fact_claim : product_key
  dim_agent |o--o{ fact_claim : agent_key
  dim_policy ||--o{ fact_claim : policy_key
  dim_policy ||--o{ fact_premium_payment : policy_key
  dim_customer ||--o{ fact_premium_payment : customer_key
  dim_product ||--o{ fact_premium_payment : product_key
  dim_date ||--o{ fact_premium_payment : payment_date_key
  dim_policy ||--o{ fact_premium_schedule : policy_key
  dim_date ||--o{ fact_premium_schedule : due_date_key
  dim_customer ||--o{ dim_policy : customer_key
  dim_product ||--o{ dim_policy : product_key
  dim_agent |o--o{ dim_policy : agent_key
```

## Grain

| Tabel | Grain (satu baris =) | Natural/business key | Catatan |
|---|---|---|---|
| `fact_claim` | satu klaim unik | `claim_id` (PK) + `claim_number` (UNIQUE) | resend duplicate dibuang oleh rule `CLM_DUPLICATE_CLAIM_NUMBER`; assessment/settlement terbaru di-merge ke baris yang sama |
| `fact_premium_payment` | satu transaksi pembayaran (SUCCESS/FAILED/REVERSED) | `payment_id` + `payment_reference` (UNIQUE) | |
| `fact_premium_schedule` | satu cicilan jatuh tempo | `schedule_id` | tabel tambahan agar collection rate bisa menghitung cicilan yang **tidak** dibayar |
| `dim_*` | SCD Type 1 (overwrite) | id sumber UNIQUE, surrogate key IDENTITY | upsert hanya jika `source_updated_at` lebih baru |

## Pencegahan double counting

1. **UNIQUE business key** di fakta (`claim_number`, `payment_reference`) — duplicate dari feed tidak bisa masuk.
2. **Tidak ada fact-to-fact join** di mart. Setiap mart mengagregasi satu fakta pada grain-nya sendiri, lalu join ke dimensi kecil. Pembayaran di-*pre-aggregate* per `schedule_id` sebelum di-join ke schedule (`WITH paid AS ...`).
3. Bukti: pasangan SQL salah vs benar `05_AI_Assisted_SQL/sql/wrong_vs_correct/02_many_to_many_fanout_*.sql` — query salah menggelembung **+552.8%** (lihat `15_Execution_Evidence/05_sql/`).
4. Reconciliation per run: `extracted = published + quarantined + duplicates` (`monitoring.reconciliation`).

## Data marts & business definitions

| Mart | Grain | Definisi |
|---|---|---|
| `mart_claims_monthly` | year_month × product_code × region | `approval_rate` = (APPROVED+SETTLED) / (APPROVED+SETTLED+REJECTED); `avg_days_to_settle` = rata-rata (settlement_date − submission_date) untuk SETTLED; `high_risk_count` = klaim dengan `claim_risk_category='HIGH'` (advisory) |
| `mart_premium_collection_monthly` | due year_month × product_code × payment_frequency | `collection_rate` = amount collected (SUCCESS) / amount due; schedule `PENDING` dikecualikan |
| `mart_policy_performance` | product_code × agent_region | `lapse_rate` = LAPSED / total policy; `loss_ratio` = settled claims / premium collected (all-time) |

Snapshot saat dokumentasi ditulis (DB `msig_ai_de`, read-only query): `fact_claim` 17,372 baris; `fact_premium_payment` 22,817; `dim_customer` 3,306; `dim_policy` 4,151; `mart_claims_monthly` 1,589 baris. Angka bertambah setiap kali skenario incremental dijalankan.
