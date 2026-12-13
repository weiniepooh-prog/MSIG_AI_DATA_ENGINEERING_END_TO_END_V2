"""Page H2 — Kontrol eksekusi allowlist + riwayat eksekusi dari Streamlit.

Tidak ada shell bebas. Command read-only boleh untuk semua; command yang menulis DB / failure injection hanya Trainer
Mode + konfirmasi. Lock per grup mencegah duplicate/concurrent run; refresh halaman tidak mengeksekusi ulang.
Sengaja TIDAK disediakan: reset database (step02 --reset), retraining/aktivasi model, start/stop service, retensi
--apply — semua itu dijalankan trainer di terminal.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from app_common import page_header  # noqa: E402
from learning import exec_control as X  # noqa: E402
from learning.render import exec_panel, status_legend  # noqa: E402

page_header("H. Kontrol Eksekusi (allowlist)",
            "Setiap tombol menjalankan entry point yang SAMA dengan terminal. Ditampilkan: command, working directory, "
            "environment, prasyarat, status, stdout, stderr, exit code, dan tujuan output.")
status_legend()
st.caption("Tidak tersedia di UI (jalankan di terminal dengan persetujuan): reset DB `step02 --reset`, retraining/aktivasi "
           "model `step11/step13 --activate`, start/stop observability/Airflow, retensi `--apply`, skenario G/V3.")
ro = [c for c in X.COMMANDS.values() if not c.writes_db and not c.trainer_only]
tr = [c for c in X.COMMANDS.values() if c.trainer_only]
t1, t2, t3 = st.tabs(["Read-only (semua pengguna)", "Trainer (menulis DB / kunci)", "Riwayat eksekusi"])
with t1:
    for c in ro:
        vals = {k: st.selectbox(k, v, key=f"ec_{c.id}_{k}") for k, v in c.params.items()}
        exec_panel(c.id, vals or None, key=f"ec_{c.id}")
with t2:
    for c in tr:
        vals = {k: st.selectbox(k, v, key=f"ec_{c.id}_{k}") for k, v in c.params.items()}
        exec_panel(c.id, vals or None, key=f"ec_{c.id}")
with t3:
    h = X.history(100)
    if not h:
        st.info("Belum ada eksekusi dari Streamlit.")
    else:
        st.dataframe(pd.DataFrame(h)[["started_at", "command_id", "command", "actor", "status", "exit_code", "duration_s",
                                      "writes_db"]], hide_index=True, width="stretch")
        i = st.number_input("Detail baris ke-", 0, len(h) - 1, 0, key="hist_i")
        st.code(h[i].get("stdout_tail") or "(stdout kosong)", language="text")
        if h[i].get("stderr_tail"):
            st.code(h[i]["stderr_tail"], language="text")
    st.caption(f"Disimpan di {X.HISTORY.relative_to(X.ROOT)} (gitignored, output tersanitasi).")
