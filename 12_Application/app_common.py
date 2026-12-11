"""Shared helpers for the Streamlit demo (read helpers, banner, guarded actions).

Security: reads use least-privilege roles via SET LOCAL ROLE; there is NO free-text SQL input anywhere.
Writes go only through msig_de.simulator (source schema) or explicit governance reviewer actions.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402
from sqlalchemy import text  # noqa: E402

from msig_de.db import get_engine, role_session  # noqa: E402

BANNER = ("⚠️ **SYNTHETIC DATA — not MSIG production.** Semua data, skenario dan arsitektur adalah sintetis "
          "untuk pelatihan. UI ini hanya demonstrasi, bukan pengganti Airflow / Grafana.")


def page_header(title: str, caption: str = "") -> None:
    """Tampilkan banner SYNTHETIC DATA, judul halaman, dan caption opsional di bagian atas setiap view."""
    st.warning(BANNER)
    st.title(title)
    if caption:
        st.caption(caption)


@st.cache_data(ttl=15, show_spinner=False)
def query(sql: str, params: dict | None = None, role: str | None = "msig_monitoring_viewer") -> pd.DataFrame:
    """Read-only query under a least-privilege role (role=None → owner connection, catalog reads only)."""
    if role:
        with role_session(role) as conn:
            df = pd.read_sql(text(sql), conn, params=params)
    else:
        with get_engine().connect() as conn:
            df = pd.read_sql(text(sql), conn, params=params)
    return _arrow_safe(df)


def _arrow_safe(df: pd.DataFrame) -> pd.DataFrame:
    """JSONB columns can mix dicts/lists/scalars, which Arrow cannot serialize → render them as JSON text."""
    for c in df.columns:
        if df[c].dtype == object and df[c].map(lambda v: isinstance(v, (dict, list))).any():
            df[c] = df[c].map(lambda v: json.dumps(v, default=str) if isinstance(v, (dict, list)) else v)
    return df


def safe_df(sql: str, params: dict | None = None, role: str | None = "msig_monitoring_viewer",
            empty_msg: str = "Belum ada data.") -> pd.DataFrame | None:
    """Jalankan query() dengan degradasi yang ramah UI: error atau hasil kosong tidak membuat halaman crash.

    Returns:
        DataFrame hasil query (bisa kosong, disertai pesan `empty_msg`), atau None bila query gagal —
        misalnya tabel belum dibuat. Hanya nama tipe exception yang ditampilkan, bukan detail SQL/kredensial.
    """
    try:
        df = query(sql, params, role)
    except Exception as exc:  # noqa: BLE001 — graceful UI degradation
        st.error(f"Query gagal / tabel belum tersedia: {type(exc).__name__}")
        return None
    if df.empty:
        st.info(empty_msg)
    return df


def read_json(rel_path: str):
    """Baca file JSON relatif terhadap root proyek; kembalikan None bila file tidak ada atau tidak bisa di-parse."""
    p = ROOT / rel_path
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text())
    except (ValueError, OSError):
        return None


def confirm_button(label: str, key: str, help_text: str = "") -> bool:
    """Write actions require an explicit confirmation checkbox before the button is enabled."""
    ok = st.checkbox(f"Saya mengerti aksi ini menulis ke database sintetis ({label})", key=f"{key}_confirm",
                     help=help_text)
    return st.button(label, key=key, disabled=not ok, type="primary")
