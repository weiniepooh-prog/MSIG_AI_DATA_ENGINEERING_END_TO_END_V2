"""macOS-only shim for the `setproctitle` C extension (Airflow venv only).

Observed on macOS 26 + Python 3.11: setproctitle (1.3.4 constraint and 1.3.8) segfaults inside forked
gunicorn workers (Airflow webserver / log server) and LocalExecutor children
(faulthandler: gunicorn/util.py _setproctitle). Process titles are cosmetic, so on macOS we install this
no-op module instead. Linux / Docker / Cloud Composer keep the real package.
"""
_title = ""


def setproctitle(title: str) -> None:
    """No-op pengganti setproctitle: hanya menyimpan judul di variabel modul (tanpa memanggil C extension)."""
    global _title
    _title = str(title)


def getproctitle() -> str:
    """Kembalikan judul terakhir yang disimpan oleh setproctitle shim."""
    return _title


def setthreadtitle(title: str) -> None:  # API parity
    """No-op; disediakan hanya agar API sama dengan paket setproctitle asli."""
    pass


def getthreadtitle() -> str:
    """Selalu mengembalikan string kosong (API parity dengan paket asli)."""
    return ""
