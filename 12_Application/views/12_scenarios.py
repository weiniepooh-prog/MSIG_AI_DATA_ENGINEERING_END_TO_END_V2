"""Page 12 — Safe scenario controls (synthetic source injections and pipeline failure injection)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st  # noqa: E402

from app_common import confirm_button, page_header, query  # noqa: E402

page_header("Kontrol Skenario Aman (SIMULASI)", "Injeksi hanya menulis ke schema source SINTETIS atau menjalankan "
            "pipeline dengan failure injection yang terkontrol. Lihat 11_End_To_End_Workshop untuk skenario A–G.")
SCEN = {
    "dq_failure": "B — ~35% klaim bernilai negatif / status invalid → eskalasi CRITICAL → gate FAIL → quarantine + block",
    "volume_spike": "C — volume 4x → anomaly flag + alert (publikasi tetap jalan)",
    "missing_batch": "C — 0 klaim pada hari bisnis → missing batch",
    "duplicate_surge": "C — 20% klaim dikirim ulang → dedup + duplicate rate tinggi",
    "late_batch": "Late-arriving data — submission_date mundur 8–30 hari",
}
st.subheader("1) Injeksi data di source + incremental run")
choice = st.selectbox("Skenario data", list(SCEN))
st.caption(SCEN[choice])
run_after = st.checkbox("Langsung jalankan INCREMENTAL pipeline setelah simulasi", value=True)
if confirm_button("Jalankan skenario data", "scen_data"):
    from learning.exec_control import exclusive
    from msig_de.simulator import simulate_batch
    with exclusive("pipeline", f"UI scenario {choice}") as got:
        if not got:
            st.error("Pipeline/skenario lain sedang berjalan — duplicate execution dicegah.")
        else:
            st.json(simulate_batch(inject=choice))
            if run_after:
                from msig_de.pipeline import run_pipeline
                with st.spinner("Pipeline berjalan…"):
                    st.json(run_pipeline("INCREMENTAL", scenario=f"ui_{choice}"))
    query.clear()
st.subheader("2) Failure injection pada pipeline (skenario D)")
kind = st.radio("Jenis", ["transient", "fatal"], horizontal=True,
                help="transient = gagal sekali lalu retry sukses; fatal = gagal → incident → LLM diagnosis → review")
task = st.selectbox("Task", ["incremental_extract", "transform", "warehouse_publish", "reconciliation"])
if confirm_button("Jalankan pipeline dengan failure injection", "scen_fail"):
    from learning.exec_control import exclusive
    from msig_de.pipeline import run_pipeline
    from msig_de.simulator import simulate_batch
    with exclusive("pipeline", f"UI inject {kind}:{task}") as got:
        if not got:
            st.error("Pipeline/skenario lain sedang berjalan — duplicate execution dicegah.")
        else:
            simulate_batch()
            with st.spinner("Pipeline berjalan…"):
                st.json(run_pipeline("INCREMENTAL", scenario=f"ui_inject_{kind}_{task}", inject=f"{kind}:{task}"))
    query.clear()
st.info("Setelah skenario, cek halaman 4 (runs), 6 (quality), 7 (anomali), 9 (incident) dan Grafana.")
