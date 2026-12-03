"""Page 10 — Governance & audit (classification, audit log, model registry, role matrix, masking demo)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st  # noqa: E402

from app_common import page_header, safe_df  # noqa: E402
from msig_de.security import mask_email, mask_id, mask_name, mask_phone, pseudonymize, sanitize_text  # noqa: E402

page_header("Governance & Audit", "Klasifikasi kolom, least-privilege roles, audit, model registry, masking.")
t1, t2, t3, t4, t5 = st.tabs(["Column classification", "Role matrix", "Audit log", "Model registry", "Masking demo"])
with t1:
    cc = safe_df("SELECT schema_name, table_name, column_name, classification, is_personal, is_sensitive, "
                 "ai_metadata_allowed, ai_values_allowed, protection_rule FROM governance.column_classification "
                 "ORDER BY 2, 3", role="msig_governance_reviewer")
    if cc is not None and not cc.empty:
        st.bar_chart(cc.groupby("classification").size())
        st.dataframe(cc, hide_index=True, width="stretch")
with t2:
    st.caption("Hak akses per role aplikasi pada schema (dari pg catalog: has_schema_privilege / has_table_privilege).")
    rm = safe_df("""SELECT r.rolname AS role, s.nspname AS schema,
                           has_schema_privilege(r.rolname, s.nspname, 'USAGE') AS usage,
                           (SELECT count(*) FROM pg_class c WHERE c.relnamespace = s.oid AND c.relkind IN ('r','v')
                              AND has_table_privilege(r.rolname, c.oid, 'SELECT')) AS selectable_tables,
                           (SELECT count(*) FROM pg_class c WHERE c.relnamespace = s.oid AND c.relkind = 'r'
                              AND has_table_privilege(r.rolname, c.oid, 'INSERT')) AS insertable_tables
                    FROM pg_roles r CROSS JOIN pg_namespace s
                    WHERE r.rolname LIKE 'msig_%' AND s.nspname IN ('source','staging','warehouse','monitoring','governance')
                    ORDER BY 1, 2""", role=None)
    if rm is not None and not rm.empty:
        st.dataframe(rm.pivot(index="role", columns="schema", values="selectable_tables"), width="stretch")
        with st.expander("Detail (usage / select / insert)"):
            st.dataframe(rm, hide_index=True, width="stretch")
with t3:
    al = safe_df("SELECT audit_id, event_time, actor, db_role, action, object_name, outcome, details "
                 "FROM governance.audit_log ORDER BY event_time DESC LIMIT 200", role="msig_governance_reviewer",
                 empty_msg="Audit log kosong.")
    if al is not None and not al.empty:
        st.dataframe(al, hide_index=True, width="stretch")
with t4:
    mr = safe_df("SELECT model_name, model_version, model_type, status, trained_at, training_window, activated_at, "
                 "activated_by, artifact_sha256 FROM governance.model_registry ORDER BY trained_at DESC",
                 role="msig_governance_reviewer")
    if mr is not None and not mr.empty:
        st.dataframe(mr, hide_index=True, width="stretch")
with t5:
    st.caption("Contoh string SINTETIS. Masking = tampilan; pseudonymization = token HMAC (masih data pribadi); "
               "anonymization = agregasi/suppression.")
    name = st.text_input("Nama", "Budi Santoso")
    email = st.text_input("Email", "budi.santoso@example.com")
    phone = st.text_input("Phone", "081234567890")
    nik = st.text_input("National ID (sintetis)", "3171012345678901")
    rows = [{"field": "name", "masked": mask_name(name)}, {"field": "email", "masked": mask_email(email)},
            {"field": "phone", "masked": mask_phone(phone)}, {"field": "national_id", "masked": mask_id(nik)}]
    try:
        rows.append({"field": "national_id → pseudonym", "masked": pseudonymize(nik, "PER")})
    except RuntimeError:
        rows.append({"field": "national_id → pseudonym", "masked": "(PSEUDONYM_SALT belum diset)"})
    st.table(rows)
    log = st.text_area("Log line (untrusted) → sanitized",
                       f"ERROR for {email} phone {phone} password=hunter2 host=10.1.2.3")
    st.code(sanitize_text(log), language="text")
