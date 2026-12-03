"""MSIG AI Data Engineering — Streamlit demonstration app (SYNTHETIC DATA).

Run: .venv/bin/streamlit run 12_Application/app.py --server.port 8501 --server.address 127.0.0.1
"""
import streamlit as st

st.set_page_config(page_title="MSIG AI-DE Demo (synthetic)", page_icon="🛡️", layout="wide")
PAGES = [
    ("01_overview.py", "1. Overview & Arsitektur", "🏠"),
    ("02_operations.py", "2. Operasi Asuransi (simulasi)", "🧾"),
    ("03_db_explorer.py", "3. Database Explorer & ERD", "🗄️"),
    ("04_pipeline.py", "4. Pipeline & Rekonsiliasi", "⚙️"),
    ("05_sql.py", "5. SQL Engineering & Plans", "🧮"),
    ("06_quality.py", "6. Profiling & Data Quality", "✅"),
    ("07_anomalies.py", "7. Anomali & Baseline", "📈"),
    ("08_ai_claims.py", "8. Klaim Ter-enrich AI", "🤖"),
    ("09_incidents.py", "9. Incident & Human Review", "🚨"),
    ("10_governance.py", "10. Governance & Audit", "🔐"),
    ("11_health.py", "11. System Health & Tools", "🩺"),
    ("12_scenarios.py", "12. Kontrol Skenario Aman", "🎛️"),
]
# paths relative to this main script (Streamlit resolves st.Page files against the entrypoint directory)
nav = st.navigation([st.Page(f"views/{f}", title=t, icon=i, url_path=f[3:-3], default=(n == 0))
                     for n, (f, t, i) in enumerate(PAGES)])
st.sidebar.caption("SYNTHETIC DATA — not MSIG production")
nav.run()
