"""Page A3 — Complete technical walkthrough (dibaca dari MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) + struktur proyek."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from app_common import ROOT, page_header  # noqa: E402
from learning.render import WALKTHROUGH_REL, walkthrough_chapters, walkthrough_section  # noqa: E402

page_header("A. Technical Walkthrough & Struktur Proyek",
            f"Sumber: {WALKTHROUGH_REL} (dibaca langsung dari disk, selalu versi terbaru).")
t1, t2, t3 = st.tabs(["Walkthrough per bab", "Struktur direktori", "Batch job vs persistent service"])
with t1:
    ch = walkthrough_chapters()
    if not ch:
        st.warning("Dokumen walkthrough tidak ditemukan.")
    else:
        sel = st.selectbox("Bab", ch, key="wt_ch")
        txt = walkthrough_section(sel) or ""
        st.caption(f"{txt.count(chr(10)):,} baris · diagram Mermaid tampil sebagai kode")
        st.markdown(txt[:120000])
with t2:
    rows = []
    for p in sorted(ROOT.iterdir()):
        if p.is_dir() and p.name[:2].isdigit() or p.name in ("msig_de",):
            readme = p / "README.md"
            first = ""
            if readme.exists():
                first = next((ln.strip("# ").strip() for ln in readme.read_text(encoding="utf-8").splitlines() if ln.startswith("#")), "")
            rows.append({"folder": p.name, "README": first, "file .py": len(list(p.glob("*.py")))})
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
with t3:
    st.dataframe(pd.DataFrame([
        ("Batch job", "step01–step20, msig_de.pipeline run/task, cek.py", "Jalan → selesai → exit code", "Manual / Airflow"),
        ("Batch job (terjadwal)", "DAG 01–05 di Airflow", "Satu DAG run = beberapa task batch", "Airflow scheduler"),
        ("Persistent service", "PostgreSQL", "Selalu hidup", "native / Docker"),
        ("Persistent service", "Exporter :9108, Prometheus :9090, Grafana :3000", "Selalu hidup; pull-based",
         "observability.sh start"),
        ("Persistent service", "Airflow webserver/scheduler :8080", "Selalu hidup", "airflow.sh start"),
        ("Persistent service", "Streamlit :8501 (UI ini)", "Selalu hidup", "make app"),
    ], columns=["Jenis", "Komponen", "Siklus hidup", "Cara start"]), hide_index=True, width="stretch")
