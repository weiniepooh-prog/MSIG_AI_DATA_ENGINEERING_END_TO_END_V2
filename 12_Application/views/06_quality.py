"""Page 6 — Profiling & data quality / quarantine."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st  # noqa: E402
import streamlit.components.v1 as components  # noqa: E402

from app_common import ROOT, page_header, read_json, safe_df  # noqa: E402

page_header("Profiling & Data Quality", "Profiling mendeskripsikan data; rules memutuskan valid/tidak; "
            "anomali statistik hanya memicu investigasi.")
runs = safe_df("SELECT DISTINCT run_id, max(evaluated_at) AS t FROM monitoring.dq_results GROUP BY 1 ORDER BY t DESC LIMIT 30")
if runs is not None and not runs.empty:
    rid = st.selectbox("Run", runs["run_id"])
    res = safe_df("SELECT rule_engine, table_name, rule_id, severity, evaluated_rows, failed_rows, failure_rate, passed "
                  "FROM monitoring.dq_results WHERE run_id = :r ORDER BY passed, severity, failed_rows DESC", {"r": rid})
    if res is not None and not res.empty:
        c = st.columns(4)
        c[0].metric("Rules/expectations", len(res))
        c[1].metric("Failed", int((~res["passed"]).sum()))
        c[2].metric("GX failed", int(((res["rule_engine"] == "GX") & ~res["passed"]).sum()))
        c[3].metric("CRITICAL failed", int(((res["severity"] == "CRITICAL") & ~res["passed"]).sum()))
        engine = st.radio("Engine", ["ALL", "CUSTOM", "GX"], horizontal=True)
        st.dataframe(res if engine == "ALL" else res[res["rule_engine"] == engine], hide_index=True,
                     width="stretch")
    gate = safe_df("SELECT gate_decision FROM monitoring.pipeline_runs WHERE run_id = :r", {"r": rid})
    if gate is not None and not gate.empty:
        st.metric("Gate decision", str(gate.iloc[0, 0]))
st.subheader("Quarantine (agregat — payload PII tidak ditampilkan)")
q = safe_df("SELECT table_name, review_status, records FROM monitoring.v_quarantine_counts ORDER BY records DESC")
if q is not None and not q.empty:
    st.bar_chart(q.groupby("table_name")["records"].sum())
    st.dataframe(q, hide_index=True, width="stretch")
st.subheader("Laporan YData Profiling")
prof = ROOT / "06_Data_Quality_Anomaly_Detection" / "outputs" / "profiling"
reports = sorted(prof.glob("*.html")) if prof.exists() else []
if reports:
    sel = st.selectbox("Report", [r.name for r in reports])
    st.caption(f"File: {prof.relative_to(ROOT) / sel} (kolom RESTRICTED dikecualikan sebelum profiling)")
    if st.checkbox("Tampilkan report (embed)"):
        components.html((prof / sel).read_text(), height=800, scrolling=True)
else:
    st.info("Belum ada report — jalankan 06_Data_Quality_Anomaly_Detection/step08_profile_data.py")
summary = read_json("06_Data_Quality_Anomaly_Detection/outputs/profiling/profile_summary_minimal.json")
if summary:
    st.json(summary)
chk = ROOT / "06_Data_Quality_Anomaly_Detection/outputs/dq/data_quality_checklist.md"
if chk.exists():
    with st.expander("Data quality checklist (generated)"):
        st.markdown(chk.read_text())
