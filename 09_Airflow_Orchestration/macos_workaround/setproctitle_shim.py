"""macOS-only shim for the `setproctitle` C extension (Airflow venv only).

Observed on macOS 26 + Python 3.11: setproctitle (1.3.4 constraint and 1.3.8) segfaults inside forked
gunicorn workers (Airflow webserver / log server) and LocalExecutor children
(faulthandler: gunicorn/util.py _setproctitle). Process titles are cosmetic, so on macOS we install this
no-op module instead. Linux / Docker / Cloud Composer keep the real package.
"""
_title = ""


def setproctitle(title: str) -> None:
    global _title
    _title = str(title)


def getproctitle() -> str:
    return _title


def setthreadtitle(title: str) -> None:  # API parity
    pass


def getthreadtitle() -> str:
    return ""
