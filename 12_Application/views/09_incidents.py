"""Page 9 — Incidents, LLM diagnosis (REAL_API vs OFFLINE_MOCK) and human review."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import json  # noqa: E402

import streamlit as st  # noqa: E402
from sqlalchemy import text  # noqa: E402

from app_common import confirm_button, page_header, query, safe_df  # noqa: E402
from msig_de.db import role_session  # noqa: E402

page_header("Incident & Human Review", "Diagnosis LLM hanya berbasis evidence yang sudah disanitasi. "
            "Hipotesis ≠ fakta. Tidak ada remediasi otomatis.")
inc = safe_df("SELECT incident_id, run_id, task_id, severity, title, status, llm_interaction_id, created_at "
              "FROM monitoring.incidents ORDER BY created_at DESC LIMIT 50", empty_msg="Belum ada incident.")
if inc is not None and not inc.empty:
    st.dataframe(inc, hide_index=True, width="stretch")
llm = safe_df("SELECT interaction_id, run_id, incident_id, mode, provider, model, validation_status, latency_ms, "
              "attempts, injection_flags, parsed_output, created_at FROM governance.llm_interactions "
              "ORDER BY created_at DESC LIMIT 30", role="msig_governance_reviewer", empty_msg="Belum ada diagnosis LLM.")
if llm is not None and not llm.empty:
    st.subheader("Diagnosis LLM")
    iid = st.selectbox("interaction_id", llm["interaction_id"])
    r = llm[llm["interaction_id"] == iid].iloc[0]
    label = {"REAL_API": "🟢 REAL_API (panggilan model nyata)", "OFFLINE_MOCK": "🟡 OFFLINE_MOCK (rule-based, bukan LLM)",
             "OFFLINE_MOCK_FALLBACK": "🟠 OFFLINE_MOCK_FALLBACK (API gagal → mock)"}.get(r["mode"], r["mode"])
    c = st.columns(4)
    c[0].markdown(f"**Mode:** {label}")
    c[1].markdown(f"**Model:** {r['model']}")
    c[2].markdown(f"**Validation:** {r['validation_status']}")
    c[3].markdown(f"**Latency:** {r['latency_ms']} ms")
    flags = r["injection_flags"]
    flags = json.loads(flags) if isinstance(flags, str) else (flags or [])
    if flags:
        st.warning(f"Prompt-injection terdeteksi & dinetralkan: {flags}")
    d = r["parsed_output"] if isinstance(r["parsed_output"], dict) else json.loads(r["parsed_output"] or "{}")
    if d:
        st.markdown(f"**Summary:** {d.get('incident_summary')}  \n**Severity:** {d.get('severity')}")
        cc = st.columns(2)
        cc[0].markdown("**Observed evidence (fakta)**\n" + "\n".join(f"- {x}" for x in d.get("observed_evidence", [])))
        cc[1].markdown("**Possible root causes (hipotesis)**\n" + "\n".join(
            f"- [{x.get('likelihood')}] {x.get('hypothesis')}" for x in d.get("possible_root_causes", [])))
        st.markdown("**Recommended investigation**\n" + "\n".join(f"- {x}" for x in d.get("recommended_investigation", [])))
        st.markdown("**Suggested remediation (butuh keputusan manusia)**\n" + "\n".join(
            f"- {x}" for x in d.get("suggested_remediation", [])))
        st.caption(f"Uncertainty: {d.get('uncertainty')} — human_review_required: {d.get('human_review_required')}")
st.subheader("Antrian human review")
hr = safe_df("SELECT review_id, item_type, item_ref, run_id, summary, status, requested_at, reviewer, decided_at "
             "FROM governance.human_review ORDER BY requested_at DESC LIMIT 100", role="msig_governance_reviewer",
             empty_msg="Antrian kosong.")
if hr is not None and not hr.empty:
    st.dataframe(hr, hide_index=True, width="stretch")
    pend = hr[hr["status"] == "PENDING"]
    if not pend.empty:
        rid = st.selectbox("review_id", pend["review_id"])
        dec = st.radio("Keputusan", ["APPROVED", "REJECTED"], horizontal=True)
        reviewer = st.text_input("Reviewer", "trainer")
        notes = st.text_area("Catatan keputusan", "")
        if confirm_button("Simpan keputusan", "hr_decide"):
            with role_session("msig_governance_reviewer") as conn:
                conn.execute(text("UPDATE governance.human_review SET status = :s, reviewer = :rv, decision_notes = :n, "
                                  "decided_at = now() WHERE review_id = :i"),
                             {"s": dec, "rv": reviewer, "n": notes, "i": int(rid)})
                conn.execute(text("INSERT INTO governance.audit_log (actor, db_role, action, object_name, outcome, details) "
                                  "VALUES (:a, current_user, 'HUMAN_REVIEW_DECISION', :o, 'ALLOWED', CAST(:d AS JSONB))"),
                             {"a": reviewer, "o": f"human_review:{rid}", "d": json.dumps({"decision": dec})})
            query.clear()
            st.success("Keputusan tersimpan + audit log.")
