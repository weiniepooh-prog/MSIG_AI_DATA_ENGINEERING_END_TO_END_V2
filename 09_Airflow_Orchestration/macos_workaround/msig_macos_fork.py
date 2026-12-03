"""macOS-only (Airflow venv): Python defaults to the 'spawn' start method on macOS, but Airflow 2.10's
LocalExecutor workers (QueuedLocalWorker) cannot be pickled for spawn ("no attribute 'wrapper'").
Force 'fork' at interpreter start-up. Linux already defaults to fork; Docker/Composer are unaffected."""
import multiprocessing
import sys

if sys.platform == "darwin":
    try:
        multiprocessing.set_start_method("fork", force=True)
    except RuntimeError:
        pass
