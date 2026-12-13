"""Page H1 — Run ID traceability: semua evidence yang berkaitan dengan SATU run (tidak dicampur run lain)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st  # noqa: E402

from app_common import page_header  # noqa: E402
from learning import evidence as E  # noqa: E402
from learning import status as S  # noqa: E402
from learning.catalog import TASK_TO_STEP  # noqa: E402
from learning.render import evidence_label, run_selector, status_legend  # noqa: E402

page_header("H. Execution History & Evidence — per Run ID",
            "Pilih Run ID: status, task, durasi, rows, DQ, anomali, gate, publikasi, rekonsiliasi, watermark, "
            "incident, diagnosis LLM. Bagian bertanda CURRENT STATE bukan output historis run tersebut.")
status_legend()
with st.expander("Daftar run (monitoring.pipeline_runs)"):
    try:
        st.dataframe(E.runs(), hide_index=True, width="stretch", height=260)
    except Exception as exc:  # noqa: BLE001
        st.error(type(exc).__name__)
run = run_selector("trace_run")
if not run:
    st.stop()
row = E.run_row(run) or {}
c = st.columns(5)
c[0].markdown("**Status**<br>" + S.label(S.from_db(row.get("status"))), unsafe_allow_html=True)
c[1].metric("Mode", str(row.get("run_type")))
c[2].metric("Gate", str(row.get("gate_decision") or "—"))
c[3].metric("Durasi (s)", f"{float(row.get('duration_seconds') or 0):.1f}")
c[4].metric("Orchestrator", str(row.get("orchestrator")))
st.caption(f"Mulai {row.get('started_at')} · selesai {row.get('ended_at')} · scenario {row.get('scenario') or '-'}")
if row.get("error_summary"):
    st.error(f"Error summary (tersanitasi): {row['error_summary']}")

evidence_label("run")
sections = [
    ("Task execution (monitoring.task_runs)", E.tasks),
    ("Data quality results", E.dq),
    ("Quarantine (agregat)", E.quarantine_summary),
    ("Anomaly results (dihitung pada run ini)", E.anomalies),
    ("Risk enrichment (agregat)", E.enriched_summary),
    ("Reconciliation", E.reconciliation),
    ("Watermark pending", E.watermark_pending),
    ("Incidents", E.incidents),
    ("LLM diagnosis", lambda r: E.llm(r).drop(columns=["sanitized_input"], errors="ignore")),
    ("Human review", E.reviews),
    ("Alerts", E.alerts),
    ("Metrics", E.metrics),
]
tk = E.tasks(run)
if not tk.empty:
    tk = tk.assign(status_baku=tk.status.map(S.from_db), step=tk.task_id.map(lambda t: TASK_TO_STEP.get(t)))
    st.markdown("**Execution timeline**")
    st.bar_chart(tk.groupby("task_id", sort=False)["duration_s"].sum())
for title, fn in sections:
    try:
        df = tk if fn is E.tasks else fn(run)
    except Exception as exc:  # noqa: BLE001
        st.warning(f"{title}: tidak terbaca ({type(exc).__name__})")
        continue
    with st.expander(f"{title} — {len(df)} baris", expanded=fn is E.tasks):
        if df.empty:
            st.caption(f"{S.NO_EVIDENCE} untuk run ini.")
        else:
            st.dataframe(df, hide_index=True, width="stretch")
files = E.run_files(run)
with st.expander(f"File artefak run ({len(files)}) — 13_Infrastructure/runtime/runs/{run}/"):
    if not files:
        st.caption("Folder run tidak ada (run Airflow di mesin lain, atau sudah dipurge retensi 30 hari).")
    for f in files:
        if f.endswith(".json"):
            if st.toggle(f, key=f"rf_{f}"):
                st.json(E.run_file(run, f[:-5]), expanded=False)
        else:
            st.caption(f"{f} (Parquet/folder — tidak ditampilkan; landing berisi data mentah)")
evidence_label("current")
with st.expander("Watermark yang masih di-commit oleh run ini & baris warehouse loaded_run_id"):
    st.dataframe(E.watermark_committed_by(run), hide_index=True, width="stretch")
    st.dataframe(E.warehouse_counts(run), hide_index=True, width="stretch")
