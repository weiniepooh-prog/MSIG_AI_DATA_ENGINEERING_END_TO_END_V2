"""Page 2 — Synthetic insurance operations (writes ONLY to the source schema via msig_de.simulator)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from datetime import date  # noqa: E402

import streamlit as st  # noqa: E402

from app_common import can_write, confirm_button, page_header, safe_df  # noqa: E402

page_header("Operasi Asuransi (SIMULASI)", "Semua aksi di halaman ini menulis data SINTETIS ke schema source "
            "(+ transactional outbox) melalui msig_de.simulator. Pipeline akan memprosesnya pada incremental run.")
WRITER = can_write()
if not WRITER:
    st.info("🔒 Form di halaman ini menulis database: hanya aktif di Trainer Mode (atau MSIG_ALLOW_PARTICIPANT_WRITES=1 "
            "untuk DB lokal peserta sendiri).")
clock = safe_df("SELECT business_date FROM source.simulation_clock", role="msig_source_reader")
if clock is not None and not clock.empty:
    st.metric("Simulation clock (business date)", str(clock.iloc[0, 0]))

t1, t2, t3, t4, t5 = st.tabs(["Register customer", "Issue policy", "Submit claim", "Record payment",
                              "Simulate business day"])
with t1:
    with st.form("cust"):
        name = st.text_input("Nama lengkap (sintetis)", "Budi Sintetis")
        gender = st.selectbox("Gender", ["M", "F"])
        dob = st.date_input("Tanggal lahir", date(1990, 1, 1), min_value=date(1930, 1, 1))
        city = st.text_input("Kota", "Jakarta Selatan")
        email = st.text_input("Email (gunakan domain example.com)", "budi.sintetis@example.com")
        ok = st.checkbox("Konfirmasi: tulis customer sintetis ke source")
        if st.form_submit_button("Register", disabled=not WRITER) and ok and WRITER:
            from msig_de.simulator import register_customer
            cid = register_customer(name, gender, dob, city, "DKI Jakarta", "JABODETABEK", email, "081200000000")
            st.success(f"Customer sintetis dibuat: customer_id={cid}")
with t2:
    prods = safe_df("SELECT product_code FROM source.products ORDER BY 1", role="msig_source_reader")
    with st.form("pol"):
        cid = st.number_input("customer_id", min_value=1, value=1, step=1)
        prod = st.selectbox("Produk", list(prods["product_code"]) if prods is not None and not prods.empty else ["HS-GOLD"])
        sa = st.number_input("Sum assured (IDR)", min_value=10_000_000, value=200_000_000, step=10_000_000)
        freq = st.selectbox("Frekuensi", ["MONTHLY", "QUARTERLY", "SEMI_ANNUAL", "ANNUAL"])
        ok = st.checkbox("Konfirmasi: terbitkan polis sintetis")
        if st.form_submit_button("Issue policy") and ok and WRITER:
            from msig_de.simulator import issue_policy
            st.success(f"Polis dibuat: policy_id={issue_policy(int(cid), prod, float(sa), freq)}")
with t3:
    with st.form("clm"):
        pid = st.number_input("policy_id", min_value=1, value=1, step=1)
        ctype = st.selectbox("Claim type", ["HOSPITALIZATION", "OUTPATIENT", "SURGERY", "CRITICAL_ILLNESS",
                                            "ACCIDENT", "DISABILITY", "DEATH"])
        amt = st.number_input("Claimed amount (IDR)", min_value=0, value=7_500_000, step=500_000)
        ok = st.checkbox("Konfirmasi: ajukan klaim sintetis")
        if st.form_submit_button("Submit claim") and ok and WRITER:
            from msig_de.simulator import submit_claim
            st.success(f"Klaim dibuat: claim_id={submit_claim(int(pid), ctype, float(amt))}")
with t4:
    due = safe_df("SELECT schedule_id, policy_id, due_date, due_amount FROM source.premium_schedules "
                  "WHERE schedule_status IN ('PENDING','OVERDUE') ORDER BY due_date LIMIT 20", role="msig_source_reader")
    if due is not None and not due.empty:
        st.dataframe(due, hide_index=True, width="stretch")
    with st.form("pay"):
        sid = st.number_input("schedule_id", min_value=1, value=int(due.iloc[0, 0]) if due is not None and not due.empty else 1)
        amount = st.number_input("Amount (IDR)", min_value=0.0, value=float(due.iloc[0, 3]) if due is not None and not due.empty else 100000.0)
        ok = st.checkbox("Konfirmasi: catat pembayaran sintetis")
        if st.form_submit_button("Record payment") and ok and WRITER:
            from msig_de.simulator import record_payment
            st.success(f"Payment dibuat: payment_id={record_payment(int(sid), float(amount))}")
with t5:
    st.write("Mensimulasikan satu hari bisnis: klaim baru, perubahan status, pembayaran premi.")
    inj = st.selectbox("Injeksi (opsional, skenario pelatihan)", ["(none)", "volume_spike", "missing_batch",
                                                                   "duplicate_surge", "late_batch", "dq_failure"])
    if confirm_button("Simulate 1 business day", "sim_day"):
        from msig_de.simulator import simulate_batch
        st.json(simulate_batch(inject=None if inj == "(none)" else inj))
st.subheader("Outbox events terbaru (transactional outbox)")
ob = safe_df("SELECT event_type, aggregate_type, aggregate_id, schema_version, created_at, published_at "
             "FROM source.outbox_events ORDER BY created_at DESC LIMIT 15", role="msig_source_reader")
if ob is not None and not ob.empty:
    st.dataframe(ob, hide_index=True, width="stretch")
