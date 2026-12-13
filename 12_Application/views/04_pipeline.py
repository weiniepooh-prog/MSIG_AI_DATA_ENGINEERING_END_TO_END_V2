"""Page 4 — Full/incremental pipeline, task timeline, watermarks, reconciliation."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st  # noqa: E402

from app_common import confirm_button, page_header, query, safe_df  # noqa: E402

page_header("Pipeline & Rekonsiliasi", "Menjalankan pipeline Python yang sama dengan DAG Airflow (19 task). "
            "Untuk orkestrasi produksi gunakan Airflow — halaman ini hanya demo.")
c1, c2 = st.columns(2)
with c1:
    mode = st.radio("Mode", ["INCREMENTAL", "FULL"], horizontal=True)
with c2:
    if confirm_button(f"Run {mode} pipeline", "run_pipe", "Menulis ke staging/warehouse/monitoring"):
        from learning.exec_control import exclusive, pipeline_running_in_db
        from msig_de.pipeline import run_pipeline
        busy = pipeline_running_in_db()
        if busy:
            st.error(f"Pipeline lain masih RUNNING ({busy}) — duplicate execution dicegah.")
        else:
            with exclusive("pipeline", f"UI run {mode}") as got:
                if not got:
                    st.error("Pipeline sedang dijalankan dari sesi lain — duplicate execution dicegah.")
                else:
                    with st.spinner("Pipeline berjalan…"):
                        res = run_pipeline(mode, scenario="streamlit_ui")
                    query.clear()
                    (st.success if res["status"] == "SUCCESS" else st.error)(f"{res['run_id']}: {res['status']}")
                    st.json(res)

runs = safe_df("SELECT run_id, run_type, orchestrator, scenario, status, gate_decision, started_at, "
               "round(duration_seconds, 1) AS duration_s FROM monitoring.pipeline_runs ORDER BY started_at DESC LIMIT 30")
if runs is not None and not runs.empty:
    st.subheader("Pipeline runs")
    st.dataframe(runs, hide_index=True, width="stretch")
    rid = st.selectbox("Pilih run", runs["run_id"])
    st.subheader("Task timeline")
    tasks = safe_df("SELECT task_id, attempt, status, started_at, round(duration_seconds, 2) AS duration_s, rows_in, "
                    "rows_out, left(error_message, 200) AS error FROM monitoring.task_runs WHERE run_id = :r "
                    "ORDER BY started_at", {"r": rid})
    if tasks is not None and not tasks.empty:
        st.bar_chart(tasks.groupby("task_id", sort=False)["duration_s"].sum())
        st.dataframe(tasks, hide_index=True, width="stretch")
    st.subheader("Reconciliation (extracted = published + quarantined + duplicates)")
    rec = safe_df("SELECT table_name, source_count, extracted_count, staged_count, quarantined_count, "
                  "deduplicated_count, published_count, difference, status FROM monitoring.reconciliation "
                  "WHERE run_id = :r", {"r": rid}, empty_msg="Run ini belum/tidak sampai tahap reconciliation.")
    if rec is not None and not rec.empty:
        st.dataframe(rec, hide_index=True, width="stretch")
st.subheader("Committed watermarks (composite: updated_at, pk)")
wm = safe_df("SELECT table_name, last_updated_at, last_pk, committed_run_id, committed_at FROM monitoring.watermarks "
             "ORDER BY 1")
if wm is not None and not wm.empty:
    st.dataframe(wm, hide_index=True, width="stretch")
