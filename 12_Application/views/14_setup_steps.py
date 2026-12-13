"""Page B — Initial Setup: Step 1 Configuration, 2 Data Contract, 3 Database Setup, 4 Synthetic Data & Loading.

Setup bersifat current state (bukan per run). Perintah setup yang destruktif (step02 --reset) TIDAK disediakan
sebagai tombol; hanya ditampilkan sebagai entry point untuk dijalankan trainer di terminal.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app_common import page_header  # noqa: E402
from learning.render import steps_page  # noqa: E402

page_header("B. Initial Setup — Step 1–4",
            "Proses sebelum pipeline bisa berjalan. Urutan aktual: make setup → data → db → load → full → train "
            "(lihat Arsitektur Interaktif, Lifecycle 1).")
steps_page([1, 2, 3, 4], with_run=False, key="setup")
