"""Page 11 — System health & links to the real tools."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import requests  # noqa: E402
import streamlit as st  # noqa: E402

from app_common import page_header, safe_df  # noqa: E402

page_header("System Health & Tools", "Status layanan lokal. Dashboard & DAG sebenarnya ada di Grafana / Airflow.")
SERVICES = [("Prometheus exporter", "http://127.0.0.1:9108/metrics", "http://127.0.0.1:9108/metrics"),
            ("Prometheus", "http://127.0.0.1:9090/-/healthy", "http://localhost:9090/alerts"),
            ("Grafana", "http://127.0.0.1:3000/api/health", "http://localhost:3000"),
            ("Airflow", "http://127.0.0.1:8080/health", "http://localhost:8080")]


@st.cache_data(ttl=10, show_spinner=False)
def probe(url: str) -> str:
    """Cek endpoint health satu layanan dan kembalikan status teks: UP, DEGRADED, atau DOWN.

    Di-cache 10 detik dan timeout 2 detik agar halaman tetap cepat walau layanan mati.
    """
    try:
        r = requests.get(url, timeout=2)
        return f"UP (HTTP {r.status_code})" if r.ok else f"DEGRADED (HTTP {r.status_code})"
    except requests.RequestException:
        return "DOWN / not running"


cols = st.columns(len(SERVICES))
for col, (name, health, link) in zip(cols, SERVICES):
    s = probe(health)
    col.metric(name, s.split(" ")[0])
    col.caption(s)
    col.markdown(f"[Buka]({link})")
db = safe_df("SELECT now() AS db_time, current_setting('server_version') AS version")
st.metric("PostgreSQL", "UP" if db is not None and not db.empty else "DOWN")
st.subheader("Grafana dashboards")
for uid, title in [("msig-pipeline-overview", "1. Pipeline Overview"), ("msig-data-quality", "2. Data Quality"),
                   ("msig-anomalies", "3. Anomaly Detection"), ("msig-freshness-reliability", "4. Freshness & Reliability"),
                   ("msig-ai-incidents", "5. AI & Incident Monitoring")]:
    st.markdown(f"- [{title}](http://localhost:3000/d/{uid})")
st.subheader("Airflow DAGs")
for d in ("msig_01_basic_etl", "msig_02_incremental_watermark", "msig_03_data_quality", "msig_04_main_ai_pipeline",
          "msig_05_model_training"):
    st.markdown(f"- [{d}](http://localhost:8080/dags/{d}/grid)")
st.subheader("Alert aplikasi yang FIRING")
al = safe_df("SELECT alert_name, severity, count(*) AS n, max(created_at) AS last_seen FROM monitoring.alerts "
             "WHERE status = 'FIRING' GROUP BY 1, 2 ORDER BY last_seen DESC", empty_msg="Tidak ada alert.")
if al is not None and not al.empty:
    st.dataframe(al, hide_index=True, width="stretch")
