"""Source data contract — single source of truth for the synthetic operational schema.

Each column: (name, postgres_type, nullable, classification, description)
Classification levels (see 10_AI_Governance_Security):
  PUBLIC, INTERNAL, CONFIDENTIAL, RESTRICTED  (sensitivity tiers)
  plus tags: PERSONAL (identifies/relates to a person), SENSITIVE (special category: health, financial)
Used by: DDL generation, schema validation (drift detection), data dictionary, classification registry,
metadata allowlists for AI-assisted SQL.

Design note (synthetic legacy system): some transactional feeds (claims, payments, assessments,
settlements) intentionally have NO enforced foreign keys and NO CHECK constraints, simulating
third-party intake feeds. This lets the pipeline detect referential-integrity and status problems.
"""
from __future__ import annotations

C = "CONFIDENTIAL"
I = "INTERNAL"
P = "PUBLIC"
R = "RESTRICTED"

TABLES: dict[str, dict] = {
    "agents": {
        "description": "Insurance sales agents (synthetic).",
        "pk": ["agent_id"], "business_key": ["agent_code"], "fks": {},
        "columns": [
            ("agent_id", "INTEGER", False, I, "Surrogate key of agent"),
            ("agent_code", "VARCHAR(20)", False, I, "Business agent code AGT-#####"),
            ("agent_name", "VARCHAR(120)", True, C + "|PERSONAL", "Agent full name"),
            ("region", "VARCHAR(40)", True, I, "Sales region"),
            ("branch_city", "VARCHAR(60)", True, I, "Branch city"),
            ("channel", "VARCHAR(30)", True, I, "AGENCY | BANCASSURANCE | DIGITAL"),
            ("hire_date", "DATE", True, I, "Agent hire date"),
            ("agent_status", "VARCHAR(20)", True, I, "ACTIVE | INACTIVE"),
            ("created_at", "TIMESTAMPTZ", False, I, "Row creation time in source"),
            ("updated_at", "TIMESTAMPTZ", False, I, "Last modification time (watermark column)"),
        ],
    },
    "products": {
        "description": "Insurance product catalogue (synthetic).",
        "pk": ["product_id"], "business_key": ["product_code"], "fks": {},
        "columns": [
            ("product_id", "INTEGER", False, P, "Surrogate key"),
            ("product_code", "VARCHAR(20)", False, P, "Product code e.g. HS-GOLD"),
            ("product_name", "VARCHAR(120)", False, P, "Marketing name"),
            ("product_line", "VARCHAR(30)", False, P, "LIFE | HEALTH | CRITICAL_ILLNESS | ACCIDENT | UNIT_LINK | EDUCATION"),
            ("coverage_type", "VARCHAR(40)", True, P, "Coverage description"),
            ("min_sum_assured", "NUMERIC(18,2)", True, P, "Minimum sum assured (IDR)"),
            ("max_sum_assured", "NUMERIC(18,2)", True, P, "Maximum sum assured (IDR)"),
            ("premium_rate", "NUMERIC(10,6)", True, I, "Annual premium as fraction of sum assured"),
            ("waiting_period_days", "INTEGER", True, P, "Waiting period before claims allowed"),
            ("product_status", "VARCHAR(20)", True, P, "ACTIVE | DISCONTINUED"),
            ("created_at", "TIMESTAMPTZ", False, I, "Row creation time"),
            ("updated_at", "TIMESTAMPTZ", False, I, "Last modification time"),
        ],
    },
    "customers": {
        "description": "Policyholders (synthetic persons; any resemblance is coincidental).",
        "pk": ["customer_id"], "business_key": ["customer_code"], "fks": {},
        "columns": [
            ("customer_id", "INTEGER", False, I, "Surrogate key"),
            ("customer_code", "VARCHAR(20)", False, I, "Business customer code CUS-########"),
            ("full_name", "VARCHAR(120)", True, R + "|PERSONAL", "Customer full name"),
            ("national_id", "VARCHAR(20)", True, R + "|PERSONAL", "Synthetic 16-digit national ID (NIK-like)"),
            ("date_of_birth", "DATE", True, R + "|PERSONAL", "Date of birth"),
            ("gender", "VARCHAR(10)", True, C + "|PERSONAL", "M | F"),
            ("email", "VARCHAR(120)", True, R + "|PERSONAL", "Email (example.* domains only)"),
            ("phone_number", "VARCHAR(20)", True, R + "|PERSONAL", "Mobile phone 08xxxxxxxxxx"),
            ("address_line", "VARCHAR(200)", True, R + "|PERSONAL", "Street address"),
            ("city", "VARCHAR(60)", True, C + "|PERSONAL", "City"),
            ("province", "VARCHAR(60)", True, I, "Province"),
            ("region", "VARCHAR(40)", True, I, "Region grouping"),
            ("occupation", "VARCHAR(60)", True, C + "|PERSONAL", "Occupation"),
            ("income_band", "VARCHAR(20)", True, C + "|PERSONAL|SENSITIVE", "Income band"),
            ("marital_status", "VARCHAR(20)", True, C + "|PERSONAL", "SINGLE | MARRIED | DIVORCED | WIDOWED"),
            ("registration_date", "DATE", True, I, "Customer registration date"),
            ("created_at", "TIMESTAMPTZ", False, I, "Row creation time"),
            ("updated_at", "TIMESTAMPTZ", False, I, "Last modification time"),
        ],
    },
    "policies": {
        "description": "Issued insurance policies. product_code is free text from the admin system (no FK).",
        "pk": ["policy_id"], "business_key": ["policy_number"],
        "fks": {"customer_id": "customers.customer_id"},
        "columns": [
            ("policy_id", "INTEGER", False, I, "Surrogate key"),
            ("policy_number", "VARCHAR(30)", False, C, "Business policy number POL-YYYY-########"),
            ("customer_id", "INTEGER", False, I, "Policyholder (FK customers)"),
            ("product_code", "VARCHAR(20)", True, P, "Product code (validated against products; no FK)"),
            ("agent_id", "INTEGER", True, I, "Selling agent"),
            ("application_date", "DATE", True, I, "Application date"),
            ("issue_date", "DATE", True, I, "Issue date"),
            ("start_date", "DATE", True, I, "Coverage start"),
            ("end_date", "DATE", True, I, "Coverage end"),
            ("sum_assured", "NUMERIC(18,2)", True, C, "Sum assured (IDR)"),
            ("annual_premium", "NUMERIC(18,2)", True, C, "Annualized premium (IDR)"),
            ("payment_frequency", "VARCHAR(20)", True, I, "MONTHLY | QUARTERLY | SEMI_ANNUAL | ANNUAL"),
            ("policy_status", "VARCHAR(20)", True, I, "ACTIVE | LAPSED | TERMINATED | MATURED"),
            ("created_at", "TIMESTAMPTZ", False, I, "Row creation time"),
            ("updated_at", "TIMESTAMPTZ", False, I, "Last modification time"),
        ],
    },
    "beneficiaries": {
        "description": "Policy beneficiaries.",
        "pk": ["beneficiary_id"], "business_key": ["beneficiary_id"],
        "fks": {"policy_id": "policies.policy_id"},
        "columns": [
            ("beneficiary_id", "INTEGER", False, I, "Surrogate key"),
            ("policy_id", "INTEGER", False, I, "Policy (FK)"),
            ("full_name", "VARCHAR(120)", True, R + "|PERSONAL", "Beneficiary name"),
            ("relationship", "VARCHAR(20)", True, C + "|PERSONAL", "SPOUSE | CHILD | PARENT | SIBLING"),
            ("share_pct", "NUMERIC(5,2)", True, C, "Benefit share percentage"),
            ("date_of_birth", "DATE", True, R + "|PERSONAL", "Beneficiary DOB"),
            ("created_at", "TIMESTAMPTZ", False, I, "Row creation time"),
            ("updated_at", "TIMESTAMPTZ", False, I, "Last modification time"),
        ],
    },
    "premium_schedules": {
        "description": "Premium installments due per policy within the history window.",
        "pk": ["schedule_id"], "business_key": ["policy_id", "installment_no"],
        "fks": {"policy_id": "policies.policy_id"},
        "columns": [
            ("schedule_id", "INTEGER", False, I, "Surrogate key"),
            ("policy_id", "INTEGER", False, I, "Policy (FK)"),
            ("installment_no", "INTEGER", False, I, "Installment sequence within window"),
            ("due_date", "DATE", False, I, "Due date"),
            ("due_amount", "NUMERIC(18,2)", False, C, "Amount due (IDR)"),
            ("schedule_status", "VARCHAR(20)", True, I, "PAID | OVERDUE | PENDING"),
            ("created_at", "TIMESTAMPTZ", False, I, "Row creation time"),
            ("updated_at", "TIMESTAMPTZ", False, I, "Last modification time"),
        ],
    },
    "premium_payments": {
        "description": "Premium payment transactions from the payment gateway feed (no FK enforced).",
        "pk": ["payment_id"], "business_key": ["payment_reference"], "fks": {},
        "columns": [
            ("payment_id", "INTEGER", False, I, "Surrogate key"),
            ("schedule_id", "INTEGER", True, I, "Related schedule (not enforced)"),
            ("policy_id", "INTEGER", True, I, "Related policy (not enforced)"),
            ("payment_date", "DATE", True, I, "Date paid"),
            ("paid_amount", "NUMERIC(18,2)", True, C, "Amount paid (IDR)"),
            ("payment_method", "VARCHAR(30)", True, I, "AUTO_DEBIT | VIRTUAL_ACCOUNT | CREDIT_CARD | E_WALLET"),
            ("payment_status", "VARCHAR(20)", True, I, "SUCCESS | FAILED | REVERSED"),
            ("payment_reference", "VARCHAR(40)", True, C, "Gateway reference (duplicates = resent records)"),
            ("created_at", "TIMESTAMPTZ", False, I, "Row creation time"),
            ("updated_at", "TIMESTAMPTZ", False, I, "Last modification time"),
        ],
    },
    "claims": {
        "description": "Claims submitted via the claims intake feed (no FK to policies enforced).",
        "pk": ["claim_id"], "business_key": ["claim_number"], "fks": {},
        "columns": [
            ("claim_id", "INTEGER", False, I, "Surrogate key"),
            ("claim_number", "VARCHAR(30)", False, C, "Business claim number CLM-YYYYMMDD-######"),
            ("policy_id", "INTEGER", True, I, "Claimed policy (not enforced)"),
            ("claim_type", "VARCHAR(30)", True, C + "|SENSITIVE",
             "HOSPITALIZATION | OUTPATIENT | SURGERY | CRITICAL_ILLNESS | DEATH | ACCIDENT | DISABILITY"),
            ("incident_date", "DATE", True, C, "Date of incident"),
            ("submission_date", "DATE", True, I, "Business date the claim was submitted"),
            ("claimed_amount", "NUMERIC(18,2)", True, C, "Amount claimed (IDR)"),
            ("diagnosis_code", "VARCHAR(10)", True, R + "|PERSONAL|SENSITIVE", "ICD-10-like code (health data)"),
            ("hospital_name", "VARCHAR(120)", True, C, "Provider name"),
            ("hospital_city", "VARCHAR(60)", True, I, "Provider city"),
            ("claim_status", "VARCHAR(20)", True, I,
             "SUBMITTED | UNDER_ASSESSMENT | APPROVED | REJECTED | SETTLED"),
            ("created_at", "TIMESTAMPTZ", False, I, "Time the record reached the source system"),
            ("updated_at", "TIMESTAMPTZ", False, I, "Last modification time (watermark column)"),
        ],
    },
    "claim_assessments": {
        "description": "Assessment decisions for claims (one per claim expected).",
        "pk": ["assessment_id"], "business_key": ["claim_id"], "fks": {},
        "columns": [
            ("assessment_id", "INTEGER", False, I, "Surrogate key"),
            ("claim_id", "INTEGER", True, I, "Assessed claim"),
            ("assessor_code", "VARCHAR(20)", True, I, "Assessor code"),
            ("assessment_date", "DATE", True, I, "Decision date"),
            ("assessed_amount", "NUMERIC(18,2)", True, C, "Approved amount (IDR)"),
            ("decision", "VARCHAR(20)", True, I, "APPROVED | REJECTED"),
            ("decision_reason", "VARCHAR(60)", True, C, "Reason code"),
            ("created_at", "TIMESTAMPTZ", False, I, "Row creation time"),
            ("updated_at", "TIMESTAMPTZ", False, I, "Last modification time"),
        ],
    },
    "claim_settlements": {
        "description": "Payments of approved claims.",
        "pk": ["settlement_id"], "business_key": ["claim_id"], "fks": {},
        "columns": [
            ("settlement_id", "INTEGER", False, I, "Surrogate key"),
            ("claim_id", "INTEGER", True, I, "Settled claim"),
            ("settlement_date", "DATE", True, I, "Payment date"),
            ("settled_amount", "NUMERIC(18,2)", True, C, "Amount paid (IDR)"),
            ("settlement_method", "VARCHAR(30)", True, I, "BANK_TRANSFER | DIRECT_BILLING"),
            ("bank_account_number", "VARCHAR(30)", True, R + "|PERSONAL|SENSITIVE", "Beneficiary bank account"),
            ("created_at", "TIMESTAMPTZ", False, I, "Row creation time"),
            ("updated_at", "TIMESTAMPTZ", False, I, "Last modification time"),
        ],
    },
    "claim_investigation_outcomes": {
        "description": ("Historical special-investigation outcomes. Known only weeks after submission; "
                        "used as the (synthetic, educational) label for the claim risk model."),
        "pk": ["claim_id"], "business_key": ["claim_id"], "fks": {},
        "columns": [
            ("claim_id", "INTEGER", False, I, "Investigated claim"),
            ("outcome_date", "DATE", False, I, "Date the outcome became known"),
            ("special_investigation_flag", "SMALLINT", False, C, "1 = required special investigation"),
            ("outcome_category", "VARCHAR(40)", True, C, "CLEARED | MISREPRESENTATION | INFLATED_BILLING | PRE_EXISTING_CONDITION"),
            ("created_at", "TIMESTAMPTZ", False, I, "Row creation time"),
            ("updated_at", "TIMESTAMPTZ", False, I, "Last modification time"),
        ],
    },
}

LOAD_ORDER = ["agents", "products", "customers", "policies", "beneficiaries", "premium_schedules",
              "premium_payments", "claims", "claim_assessments", "claim_settlements",
              "claim_investigation_outcomes"]

VALID_VALUES = {
    "policy_status": {"ACTIVE", "LAPSED", "TERMINATED", "MATURED"},
    "claim_status": {"SUBMITTED", "UNDER_ASSESSMENT", "APPROVED", "REJECTED", "SETTLED"},
    "claim_type": {"HOSPITALIZATION", "OUTPATIENT", "SURGERY", "CRITICAL_ILLNESS", "DEATH", "ACCIDENT", "DISABILITY"},
    "payment_frequency": {"MONTHLY", "QUARTERLY", "SEMI_ANNUAL", "ANNUAL"},
    "payment_status": {"SUCCESS", "FAILED", "REVERSED"},
    "decision": {"APPROVED", "REJECTED"},
}


def column_names(table: str) -> list[str]:
    """Daftar nama kolom tabel `table` sesuai urutan di data contract."""
    return [c[0] for c in TABLES[table]["columns"]]


def column_types(table: str) -> dict[str, str]:
    """Mapping nama kolom -> tipe PostgreSQL (mis. 'NUMERIC(18,2)') untuk tabel `table`."""
    return {c[0]: c[1] for c in TABLES[table]["columns"]}


def classification(table: str) -> dict[str, str]:
    """Mapping nama kolom -> label klasifikasi (mis. 'RESTRICTED|PERSONAL') untuk tabel `table`."""
    return {c[0]: c[3] for c in TABLES[table]["columns"]}


def is_sensitive(table: str, column: str) -> bool:
    """True bila kolom sensitif: klasifikasi diawali RESTRICTED, atau bertag PERSONAL/SENSITIVE.

    Kolom yang tidak ada di contract dianggap tidak sensitif (klasifikasinya dianggap string kosong).
    """
    cls = classification(table).get(column, "")
    return cls.startswith("RESTRICTED") or "PERSONAL" in cls or "SENSITIVE" in cls


def generate_source_ddl() -> str:
    """Render CREATE TABLE statements for the source schema from the contract.

    Urutan tabel mengikuti LOAD_ORDER. Tiap tabel mendapat PRIMARY KEY, FOREIGN KEY (hanya yang tercantum di
    `fks`), COMMENT, dan index (updated_at, kolom pk pertama) untuk extract incremental berbasis watermark.
    Hanya mengembalikan string SQL; tidak mengeksekusinya.
    """
    out = ["-- GENERATED from msig_de/contracts.py by 03_Database_Setup/step02_create_database_schema.py",
           "-- Source = simulated operational system (synthetic).", ""]
    for t in LOAD_ORDER:
        spec = TABLES[t]
        lines = []
        for name, typ, nullable, _cls, _desc in spec["columns"]:
            lines.append(f"    {name} {typ}{'' if nullable else ' NOT NULL'}")
        lines.append(f"    CONSTRAINT pk_{t} PRIMARY KEY ({', '.join(spec['pk'])})")
        for col, ref in spec["fks"].items():
            rt, rc = ref.split(".")
            lines.append(f"    CONSTRAINT fk_{t}_{col} FOREIGN KEY ({col}) REFERENCES source.{rt}({rc})")
        out.append(f"CREATE TABLE IF NOT EXISTS source.{t} (\n" + ",\n".join(lines) + "\n);")
        out.append(f"COMMENT ON TABLE source.{t} IS '{spec['description'].replace(chr(39), chr(39)*2)}';")
        out.append(f"CREATE INDEX IF NOT EXISTS ix_{t}_updated_at_pk ON source.{t} (updated_at, {spec['pk'][0]});")
        out.append("")
    return "\n".join(out)
