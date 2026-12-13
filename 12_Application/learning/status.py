"""Status baku untuk seluruh halaman learning dashboard.

Aturan: SUCCESS hanya dipakai bila ada evidence eksekusi aktual (baris di monitoring.* atau file output).
Tidak ada evidence → EVIDENCE NOT AVAILABLE, bukan SUCCESS.
"""
from __future__ import annotations

NOT_RUN = "NOT RUN"
RUNNING = "RUNNING"
SUCCESS = "SUCCESS"
FAILED = "FAILED"
BLOCKED = "BLOCKED"
SKIPPED = "SKIPPED"
NO_EVIDENCE = "EVIDENCE NOT AVAILABLE"

STATUSES = {
    NOT_RUN: ("⚪", "gray"),
    RUNNING: ("🔵", "blue"),
    SUCCESS: ("🟢", "green"),
    FAILED: ("🔴", "red"),
    BLOCKED: ("🟠", "orange"),
    SKIPPED: ("⏭️", "gray"),
    NO_EVIDENCE: ("❔", "violet"),
}

# status mentah di monitoring.task_runs / pipeline_runs → status baku
_DB_MAP = {
    "SUCCESS": SUCCESS, "FAILED": FAILED, "BLOCKED": BLOCKED, "RUNNING": RUNNING,
    "SKIPPED": SKIPPED, "RETRY": RUNNING,
}
# hasil cek.py (Laporan) → status baku
_CEK_MAP = {"LULUS": SUCCESS, "GAGAL": FAILED, "LEWATI": SKIPPED}


def from_db(raw: str | None) -> str:
    """Petakan status dari tabel monitoring ke status baku; None/kosong → EVIDENCE NOT AVAILABLE."""
    if not raw:
        return NO_EVIDENCE
    return _DB_MAP.get(str(raw).upper(), NO_EVIDENCE)


def from_cek(raw: str) -> str:
    """Petakan status Laporan cek.py (LULUS/GAGAL/LEWATI) ke status baku."""
    return _CEK_MAP.get(raw, NO_EVIDENCE)


def label(status: str) -> str:
    """Teks badge markdown Streamlit, mis. ':green-badge[🟢 SUCCESS]'."""
    icon, color = STATUSES.get(status, STATUSES[NO_EVIDENCE])
    return f":{color}-badge[{icon} {status}]"


def task_status(rows: list[dict], run_status: str | None) -> str:
    """Status akhir satu task dari baris-baris monitoring.task_runs (attempt terakhir menang).

    - tidak ada baris dan run sudah selesai → NOT RUN (task tidak dieksekusi pada run itu, mis. cabang lain);
    - tidak ada baris dan run masih RUNNING → NOT RUN juga (belum sampai);
    - tidak ada run sama sekali → EVIDENCE NOT AVAILABLE.
    """
    if run_status is None:
        return NO_EVIDENCE
    if not rows:
        return NOT_RUN
    last = sorted(rows, key=lambda r: (r.get("attempt") or 0))[-1]
    return from_db(last.get("status"))
