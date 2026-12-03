# ERD — schema `source` (operational simulation, SYNTHETIC)

Sumber kebenaran: `msig_de/contracts.py` (DDL di-generate ke `03_Database_Setup/sql/02_source_tables.sql`).
Feed transaksional (claims, payments, assessments, settlements) **sengaja tanpa FK/CHECK** untuk mensimulasikan feed pihak ketiga, sehingga pipeline bisa mendeteksi orphan, invalid status, dan duplicate.

```mermaid
erDiagram
  customers ||--o{ policies : "customer_id (FK enforced)"
  policies ||--o{ beneficiaries : "policy_id (FK enforced)"
  policies ||--o{ premium_schedules : "policy_id (FK enforced)"
  premium_schedules |o..o{ premium_payments : "schedule_id (NO FK (gateway feed))"
  policies |o..o{ premium_payments : "policy_id (NO FK (gateway feed))"
  policies |o..o{ claims : "policy_id (NO FK (claims intake feed))"
  claims |o..o{ claim_assessments : "claim_id (NO FK)"
  claims |o..o{ claim_settlements : "claim_id (NO FK)"
  claims |o..o{ claim_investigation_outcomes : "claim_id (NO FK (label, known later))"
  agents |o..o{ policies : "agent_id (NO FK)"
  products |o..o{ policies : "product_code (NO FK (free text))"
  agents {
    integer agent_id PK
    varchar agent_code
    varchar agent_name
    varchar region
    varchar branch_city
    varchar channel
    date hire_date
    varchar agent_status
    timestamptz created_at
    timestamptz updated_at
  }
  products {
    integer product_id PK
    varchar product_code
    varchar product_name
    varchar product_line
    varchar coverage_type
    numeric min_sum_assured
    numeric max_sum_assured
    numeric premium_rate
    integer waiting_period_days
    varchar product_status
    timestamptz created_at
    timestamptz updated_at
  }
  customers {
    integer customer_id PK
    varchar customer_code
    varchar full_name
    varchar national_id
    date date_of_birth
    varchar gender
    varchar email
    varchar phone_number
    varchar address_line
    varchar city
    varchar province
    varchar region
    varchar occupation
    varchar income_band
    varchar marital_status
    date registration_date
    timestamptz created_at
    timestamptz updated_at
  }
  policies {
    integer policy_id PK
    varchar policy_number
    integer customer_id FK
    varchar product_code
    integer agent_id
    date application_date
    date issue_date
    date start_date
    date end_date
    numeric sum_assured
    numeric annual_premium
    varchar payment_frequency
    varchar policy_status
    timestamptz created_at
    timestamptz updated_at
  }
  beneficiaries {
    integer beneficiary_id PK
    integer policy_id FK
    varchar full_name
    varchar relationship
    numeric share_pct
    date date_of_birth
    timestamptz created_at
    timestamptz updated_at
  }
  premium_schedules {
    integer schedule_id PK
    integer policy_id FK
    integer installment_no
    date due_date
    numeric due_amount
    varchar schedule_status
    timestamptz created_at
    timestamptz updated_at
  }
  premium_payments {
    integer payment_id PK
    integer schedule_id
    integer policy_id
    date payment_date
    numeric paid_amount
    varchar payment_method
    varchar payment_status
    varchar payment_reference
    timestamptz created_at
    timestamptz updated_at
  }
  claims {
    integer claim_id PK
    varchar claim_number
    integer policy_id
    varchar claim_type
    date incident_date
    date submission_date
    numeric claimed_amount
    varchar diagnosis_code
    varchar hospital_name
    varchar hospital_city
    varchar claim_status
    timestamptz created_at
    timestamptz updated_at
  }
  claim_assessments {
    integer assessment_id PK
    integer claim_id
    varchar assessor_code
    date assessment_date
    numeric assessed_amount
    varchar decision
    varchar decision_reason
    timestamptz created_at
    timestamptz updated_at
  }
  claim_settlements {
    integer settlement_id PK
    integer claim_id
    date settlement_date
    numeric settled_amount
    varchar settlement_method
    varchar bank_account_number
    timestamptz created_at
    timestamptz updated_at
  }
  claim_investigation_outcomes {
    integer claim_id PK
    date outcome_date
    smallint special_investigation_flag
    varchar outcome_category
    timestamptz created_at
    timestamptz updated_at
  }
```

| Relasi | Enforcement | Dampak DQ |
|---|---|---|
| customers → policies via `customer_id` | FK enforced | — |
| policies → beneficiaries via `policy_id` | FK enforced | — |
| policies → premium_schedules via `policy_id` | FK enforced | — |
| premium_schedules → premium_payments via `schedule_id` | NO FK (gateway feed) | diperiksa oleh rule DQ (quarantine jika orphan) |
| policies → premium_payments via `policy_id` | NO FK (gateway feed) | diperiksa oleh rule DQ (quarantine jika orphan) |
| policies → claims via `policy_id` | NO FK (claims intake feed) | diperiksa oleh rule DQ (quarantine jika orphan) |
| claims → claim_assessments via `claim_id` | NO FK | diperiksa oleh rule DQ (quarantine jika orphan) |
| claims → claim_settlements via `claim_id` | NO FK | diperiksa oleh rule DQ (quarantine jika orphan) |
| claims → claim_investigation_outcomes via `claim_id` | NO FK (label, known later) | diperiksa oleh rule DQ (quarantine jika orphan) |
| agents → policies via `agent_id` | NO FK | diperiksa oleh rule DQ (quarantine jika orphan) |
| products → policies via `product_code` | NO FK (free text) | diperiksa oleh rule DQ (quarantine jika orphan) |

Tabel tambahan: `source.outbox_events` (transactional outbox, event_id UUID PK) dan `source.simulation_clock` (business date simulator).
