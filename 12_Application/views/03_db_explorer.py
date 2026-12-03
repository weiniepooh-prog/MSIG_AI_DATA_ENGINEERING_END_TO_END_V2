"""Page 3 — Database explorer & ERD (catalog counts, contract ERD, masked samples)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st  # noqa: E402

from app_common import page_header, safe_df  # noqa: E402
from msig_de.contracts import LOAD_ORDER, TABLES  # noqa: E402

page_header("Database Explorer & ERD", "Estimasi row count dari pg_class (catalog) — tanpa membaca baris data.")
df = safe_df("""SELECT n.nspname AS schema, c.relname AS table_name, c.reltuples::bigint AS approx_rows,
                       CASE c.relkind WHEN 'r' THEN 'table' WHEN 'v' THEN 'view' END AS kind
                FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
                WHERE n.nspname IN ('source','staging','warehouse','monitoring','governance') AND c.relkind IN ('r','v')
                ORDER BY 1, 2""", role="msig_metadata_preparer")
if df is not None and not df.empty:
    sch = st.multiselect("Schema", sorted(df["schema"].unique()), default=sorted(df["schema"].unique()))
    st.dataframe(df[df["schema"].isin(sch)], hide_index=True, width="stretch")

st.subheader("ERD — source (dari data contract msig_de/contracts.py)")
lines = ["erDiagram"]
for t in LOAD_ORDER:
    cols = "\n".join(f"        {c[1].split('(')[0].replace(' ', '_')} {c[0]}" for c in TABLES[t]["columns"][:8])
    lines.append(f"    {t} {{\n{cols}\n    }}")
rels = [("customers", "policies", "customer_id"), ("policies", "beneficiaries", "policy_id"),
        ("policies", "premium_schedules", "policy_id"), ("premium_schedules", "premium_payments", "schedule_id"),
        ("policies", "claims", "policy_id"), ("claims", "claim_assessments", "claim_id"),
        ("claims", "claim_settlements", "claim_id"), ("claims", "claim_investigation_outcomes", "claim_id"),
        ("agents", "policies", "agent_id"), ("products", "policies", "product_code")]
lines += [f'    {a} ||--o{{ {b} : "{k}"' for a, b, k in rels]
st.code("\n".join(lines), language="mermaid")
st.caption("Tempel ke https://mermaid.live untuk render. Kolom ditampilkan maks 8 per tabel.")
st.subheader("Star schema (warehouse)")
st.code("""dim_customer ─┐   dim_product ─┐   dim_agent ─┐   dim_date ─┐
              └── dim_policy ──┴── fact_claim (1 baris / claim_number) ┘
                         └── fact_premium_payment (1 baris / payment_reference)
                         └── fact_premium_schedule (1 baris / installment)""", language="text")

st.subheader("Sampel ter-masking (approved views, role msig_analyst)")
c1, c2 = st.columns(2)
with c1:
    st.caption("warehouse.v_customer_masked")
    d = safe_df("SELECT * FROM warehouse.v_customer_masked ORDER BY customer_key LIMIT 10", role="msig_analyst")
    if d is not None:
        st.dataframe(d, hide_index=True, width="stretch")
with c2:
    st.caption("warehouse.v_claims_analyst")
    d = safe_df("SELECT * FROM warehouse.v_claims_analyst ORDER BY submission_date DESC LIMIT 10", role="msig_analyst")
    if d is not None:
        st.dataframe(d, hide_index=True, width="stretch")
