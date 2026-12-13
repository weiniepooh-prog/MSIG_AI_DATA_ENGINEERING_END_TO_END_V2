"""Page F — Step 14 Incident Management & LLM Diagnosis, Step 15 Monitoring & Observability (per Run ID)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app_common import page_header  # noqa: E402
from learning.render import steps_page  # noqa: E402

page_header("F. Incident, LLM Diagnosis & Observability — Step 14–15",
            "Pilih Run ID yang FAILED/BLOCKED untuk melihat incident → diagnosis LLM → human review. Status "
            "service observability dicek langsung (HTTP) saat halaman dibuka.")
steps_page([14, 15], with_run=True, key="mon")
