"""MSIG AI Data Engineering — Streamlit learning dashboard (SYNTHETIC DATA).

Run: .venv/bin/streamlit run 12_Application/app.py --server.port 8501 --server.address 127.0.0.1

Navigasi A–H (System Overview → Execution History). Mode Trainer/Participant dipilih di sidebar; konten trainer
dilindungi otorisasi sisi server (learning/auth.py) dan distribusi terpisah (paket peserta tanpa kunci/).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st  # noqa: E402

st.set_page_config(page_title="MSIG AI-DE Learning (synthetic)", page_icon="🛡️", layout="wide")

from learning.auth import sidebar_mode_selector  # noqa: E402

SECTIONS = {
    "A. System Overview": [
        ("01_overview.py", "Overview & Arsitektur", "🏠"),
        ("13_architecture.py", "Arsitektur Interaktif (3 lifecycle)", "🧭"),
        ("22_walkthrough.py", "Technical Walkthrough & Struktur", "📘"),
    ],
    "B. Initial Setup": [
        ("14_setup_steps.py", "Step 1–4: Config → Source Loading", "🧱"),
        ("03_db_explorer.py", "Database Explorer & ERD", "🗄️"),
    ],
    "C. Model Development & Training": [
        ("15_training.py", "Training, Registry & Activation", "🧠"),
    ],
    "D. End-to-End Pipeline Execution": [
        ("16_pipeline_steps.py", "Step 5–13 per Run ID", "🔁"),
        ("04_pipeline.py", "Pipeline & Rekonsiliasi", "⚙️"),
        ("02_operations.py", "Operasi Asuransi (simulasi)", "🧾"),
        ("08_ai_claims.py", "Klaim Ter-enrich AI", "🤖"),
        ("12_scenarios.py", "Kontrol Skenario Aman", "🎛️"),
    ],
    "E. Workshop M1–M8": [
        ("17_workshop.py", "Modul M1–M8 + cek.py", "🎓"),
        ("18_m2_sql_validation.py", "M2 AI-SQL Validation", "🧪"),
        ("05_sql.py", "SQL Engineering & Plans", "🧮"),
    ],
    "F. Monitoring & Observability": [
        ("19_monitoring_steps.py", "Step 14–15: Incident & Observability", "📡"),
        ("06_quality.py", "Profiling & Data Quality", "✅"),
        ("07_anomalies.py", "Anomali & Baseline", "📈"),
        ("09_incidents.py", "Incident & Human Review", "🚨"),
        ("11_health.py", "System Health & Tools", "🩺"),
    ],
    "G. Governance & Security": [
        ("10_governance.py", "Governance & Audit", "🔐"),
    ],
    "H. Execution History & Evidence": [
        ("20_run_trace.py", "Run ID Traceability", "🧾"),
        ("21_exec_control.py", "Kontrol Eksekusi (allowlist)", "▶️"),
    ],
}
# paths relative to this main script (Streamlit resolves st.Page files against the entrypoint directory)
nav = st.navigation({sec: [st.Page(f"views/{f}", title=t, icon=i, url_path=f[3:-3],
                                   default=(f == "01_overview.py")) for f, t, i in pages]
                     for sec, pages in SECTIONS.items()})
sidebar_mode_selector()
st.sidebar.caption("SYNTHETIC DATA — not MSIG production")
nav.run()
