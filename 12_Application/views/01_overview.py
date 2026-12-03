"""Page 1 — Project overview & architecture."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st  # noqa: E402

from app_common import ROOT, page_header, safe_df  # noqa: E402

page_header("Overview & Arsitektur", "AI-Enabled Insurance Claims Data Engineering Platform — MAXY Academy training")
st.markdown("""
**Tiga peran AI yang berbeda**
- **AI-Assisted Data Engineering** — copilot saat development (Claude Code menulis/mereview SQL dari *approved metadata*).
- **AI-Enabled Data Pipeline** — kecerdasan saat runtime: *Detect* (Isolation Forest), *Enrich* (claim risk score).
- **AI-Powered DataOps** — monitoring & *incident diagnosis* dengan LLM (output JSON tervalidasi, human review).

Orkestrasi (Airflow), retry, dan quality gate **bukan AI** — itu otomasi konvensional.
""")
MODULES = [
    ("M1 Data Engineering Fundamentals", "Full/incremental load, watermark, ETL vs ELT, star schema", "04_Data_Engineering_Fundamentals"),
    ("M2 AI-Assisted SQL Engineering", "Metadata extractor, prompts, wrong vs correct SQL, benchmark", "05_AI_Assisted_SQL"),
    ("M3 Data Quality & Anomaly Detection", "YData, Great Expectations, rules, quarantine, IForest", "06_Data_Quality_Anomaly_Detection"),
    ("M4 Pipeline Reliability", "Retry, reconciliation, Prometheus exporter, Grafana", "07_Pipeline_Reliability / 13_Infrastructure"),
    ("M5 AI in Data Pipeline & Workflow", "Detect / Enrich / Diagnose + Airflow DAGs", "08_AI_Integration / 09_Airflow_Orchestration"),
    ("M6 AI Governance & Security", "Classification, masking, least privilege, audit", "10_AI_Governance_Security"),
    ("M7 End-to-End Workshop", "Skenario A–G", "11_End_To_End_Workshop"),
    ("M8 Presentation & Discussion", "Hasil & diskusi (fase berikutnya)", "16_Technical_Documentation"),
]
st.subheader("Peta modul (curriculum → code)")
st.table([{"Module": m, "Implementasi": d, "Folder": f} for m, d, f in MODULES])
st.subheader("Alur data")
st.code("""source (operasional sintetis) --extract(watermark)--> landing parquet --> staging.raw_* (TEXT)
  --> staging.stg_* (typed, cleansed) --> [profile | Great Expectations | batch metrics -> anomaly]
  --> quality gate --(PASS)--> risk classification --> enrich --> warehouse (star schema) --> marts
  --> reconciliation --> commit watermark --> metrics (Prometheus exporter -> Grafana)
  --(FAIL)--> quarantine --> incident --> LLM diagnosis (sanitized) --> human review --> notify""", language="text")
arch = ROOT / "01_Architecture"
docs = sorted(arch.glob("*.md")) if arch.exists() else []
if docs:
    sel = st.selectbox("Dokumen arsitektur", [d.name for d in docs])
    st.markdown((arch / sel).read_text()[:20000])
else:
    st.info("Dokumen 01_Architecture belum tersedia.")
st.subheader("Status run terakhir")
df = safe_df("SELECT run_id, run_type, orchestrator, scenario, status, gate_decision, started_at "
             "FROM monitoring.pipeline_runs ORDER BY started_at DESC LIMIT 5")
if df is not None and not df.empty:
    st.dataframe(df, width="stretch", hide_index=True)
