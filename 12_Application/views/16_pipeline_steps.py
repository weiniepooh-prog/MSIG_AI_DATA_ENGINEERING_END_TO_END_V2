"""Page D — End-to-End Pipeline Execution: Step 5–13 dengan Run ID selector (evidence tidak dicampur antar run)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st  # noqa: E402

from app_common import page_header  # noqa: E402
from learning.render import steps_page  # noqa: E402

page_header("D. Pipeline Execution — Step 5–13 per Run ID",
            "Full load vs incremental, schema validation, profiling, DQ, anomaly, gate, risk, warehouse, "
            "reconciliation & watermark. Semua output difilter ke Run ID terpilih kecuali yang diberi label "
            "CURRENT STATE.")
st.caption("Untuk menjalankan pipeline: halaman 'Pipeline & Rekonsiliasi' atau 'Kontrol Eksekusi' (Trainer Mode).")
steps_page([5, 6, 7, 8, 9, 10, 11, 12, 13], with_run=True, key="pipe")
