"""Page A2 — Interactive end-to-end architecture: 3 execution lifecycles (setup, training, operational pipeline).

Lifecycle 3 dibangun dari msig_de.pipeline (MAIN_TASKS/FAILURE_TASKS) + dependensi DAG 04, lalu diwarnai dengan
status task dari Run ID terpilih. Pilih node untuk membuka technical detail (15-section) dan output aktual.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st  # noqa: E402

from app_common import page_header  # noqa: E402
from learning import evidence as E  # noqa: E402
from learning import status as S  # noqa: E402
from learning import viz  # noqa: E402
from learning.catalog import SETUP_ACTUAL, SETUP_LOGICAL, STEPS, TASK_TO_STEP, TRAINING, pipeline_edges  # noqa: E402
from learning.render import run_selector, status_legend, step_card  # noqa: E402

page_header("Arsitektur Interaktif — 3 Execution Lifecycle",
            "Pilih node untuk membuka 15-section technical detail dan output aktual. Lifecycle 3 diambil dari source "
            "code (msig_de/pipeline.py + DAG 04), bukan digambar manual.")
COLOR = {S.SUCCESS: "#c8e6c9", S.FAILED: "#ffcdd2", S.BLOCKED: "#ffe0b2", S.RUNNING: "#bbdefb", S.SKIPPED: "#eeeeee",
         S.NOT_RUN: "#fafafa", S.NO_EVIDENCE: "#ede7f6"}


def q(s: str) -> str:
    return '"' + s.replace('"', "'") + '"'


tab1, tab2, tab3 = st.tabs(["Lifecycle 1 — Initial Setup", "Lifecycle 2 — Model Training",
                            "Lifecycle 3 — Operational Pipeline"])

with tab1:
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Logical development sequence** (cara memahami sistem)")
        dot = "digraph{rankdir=TB;node[shape=box,style=rounded];" + "->".join(q(x) for x in SETUP_LOGICAL) + "}"
        st.graphviz_chart(dot)
    with c2:
        st.markdown("**Actual execution sequence** (perintah yang benar-benar dijalankan, `make bootstrap`)")
        sel = st.session_state.get("arch_setup", SETUP_ACTUAL[0][0])
        nodes = "".join(f'{n}[label={q(lbl + chr(10) + cmd)}{",style=filled,fillcolor=gold" if n == sel else ""}];'
                        for n, lbl, cmd, _ in SETUP_ACTUAL)
        dot = ("digraph{rankdir=TB;node[shape=box,style=rounded];" + nodes +
               "->".join(n for n, *_ in SETUP_ACTUAL) + "}")
        st.graphviz_chart(dot)
    st.caption("Perbedaan: secara logika configuration & contract dipahami lebih dulu, tetapi keduanya tidak "
               "'dijalankan' — mereka di-import oleh setiap script. Urutan aktual dimulai dari environment, "
               "data sintetis dibuat SEBELUM schema, dan model baru bisa dilatih SETELAH full load pertama "
               "(batch_metrics & label tersedia). Full load pertama berjalan dengan NO_ACTIVE_MODEL.")
    pick = st.selectbox("Pilih node", [n for n, *_ in SETUP_ACTUAL], key="arch_setup",
                        format_func=lambda n: next(lbl for k, lbl, *_ in SETUP_ACTUAL if k == n))
    step = next(s for k, _l, _c, s in SETUP_ACTUAL if k == pick)
    if step:
        step_card(step)
        viz.show(step, None)
    else:
        st.info("Node ini dijelaskan di Lifecycle 2 (tab berikutnya).")

with tab2:
    st.markdown("Dua model terpisah: **Batch Anomaly Detection** (satu skor per HARI) dan **Claim Risk "
                "Classification** (satu skor per KLAIM). Entry point: `step11_train_anomaly_model.py --activate`, "
                "`step13_train_claim_risk_model.py --activate`, atau DAG 05 (`training_tasks`).")
    which = st.radio("Model", ["anomaly", "risk"], horizontal=True, key="arch_model",
                     format_func=lambda m: "Batch Anomaly (Isolation Forest)" if m == "anomaly" else "Claim Risk (LR vs RF)")
    stages = TRAINING[which]
    pick = st.session_state.get("arch_train", stages[0][0])
    nodes = "".join(f'n{i}[label={q(s + chr(10) + d[:48])}{",style=filled,fillcolor=gold" if s == pick else ""}];'
                    for i, (s, d, _f) in enumerate(stages))
    st.graphviz_chart("digraph{rankdir=LR;node[shape=box,style=rounded,fontsize=10];" + nodes +
                      "->".join(f"n{i}" for i in range(len(stages))) + "}")
    pick = st.selectbox("Pilih node", [s for s, _d, _f in stages], key="arch_train")
    s, d, f = next(x for x in stages if x[0] == pick)
    st.markdown(f"**{s}** — {d}  \nFunction: `{f}`")
    from app_common import query
    try:
        reg = query("SELECT model_name, model_version, model_type, status, trained_at, activated_at, training_window "
                    "FROM governance.model_registry ORDER BY trained_at DESC LIMIT 20", None, "msig_governance_reviewer")
        st.markdown("**Evidence: governance.model_registry (current state)**")
        st.dataframe(reg, hide_index=True, width="stretch")
    except Exception as exc:  # noqa: BLE001
        st.error(f"Registry tidak terbaca: {type(exc).__name__}")
    st.caption("Detail training lengkap: halaman 'C. Model Development & Training'.")

with tab3:
    run = run_selector("arch_run")
    nodes, edges = pipeline_edges()
    tasks = [n for n in nodes if n in TASK_TO_STEP]
    stat = E.task_status_map(run, tasks) if run else {t: S.NO_EVIDENCE for t in tasks}
    if run:
        gb = E.run_file(run, "gate") or {}
        stat["gate_branch"] = S.SUCCESS if gb.get("decision") else S.NOT_RUN
    status_legend()
    pick = st.session_state.get("arch_task", "quality_gate")
    parts = ["digraph{rankdir=LR;node[shape=box,style=\"rounded,filled\",fontsize=10];"]
    for n in nodes:
        fill = COLOR.get(stat.get(n, ""), "#ffffff")
        pen = ",penwidth=3,color=goldenrod" if n == pick else ""
        lbl = n + (f"\\n{stat[n]}" if n in stat else "")
        shape = ",shape=diamond" if n == "gate_branch" else (",shape=oval" if n.startswith(("finish", "any")) else "")
        parts.append(f'{q(n)}[label="{lbl}",fillcolor="{fill}"{pen}{shape}];')
    for a, b, lbl in edges:
        style = ",style=dashed,color=red" if lbl in ("FAIL", "one_failed") else ""
        parts.append(f'{q(a)}->{q(b)}[label={q(lbl)},fontsize=9{style}];')
    parts.append("}")
    st.graphviz_chart("".join(parts), width="stretch")
    st.caption("profile, great_expectations, batch_metrics paralel setelah transform (DAG 04); run_pipeline lokal "
               "menjalankannya berurutan. Cabang FAIL → status BLOCKED; exception task mana pun → failure path "
               "(trigger_rule one_failed) → status FAILED. Flag anomali TIDAK memengaruhi gate.")
    pick = st.selectbox("Pilih node (task)", tasks, index=tasks.index(pick) if pick in tasks else 0, key="arch_task")
    sid = TASK_TO_STEP[pick]
    if run:
        tk = E.tasks(run)
        rows = tk[tk.task_id == pick] if not tk.empty else tk
        st.markdown(f"**Task `{pick}` pada {run}:** {S.label(stat.get(pick, S.NO_EVIDENCE))}")
        if not rows.empty:
            st.dataframe(rows, hide_index=True, width="stretch")
    step_card(sid, {pick: stat.get(pick, S.NO_EVIDENCE)})
    st.markdown(f"#### Output aktual — Step {sid}: {STEPS[sid]['name']}")
    viz.show(sid, run)
