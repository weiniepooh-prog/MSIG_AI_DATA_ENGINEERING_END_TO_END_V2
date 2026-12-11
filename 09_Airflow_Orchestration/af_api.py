"""Small Airflow REST API client for triggering DAGs and collecting validation evidence.

Commands (from project root, Airflow running):
  python 09_Airflow_Orchestration/af_api.py dags                         # discovery + import errors
  python 09_Airflow_Orchestration/af_api.py trigger DAG_ID [--conf '{..}'] [--run-id ID] [--wait]
  python 09_Airflow_Orchestration/af_api.py evidence DAG_ID RUN_ID        # task states + logs → 15_Execution_Evidence/09_airflow
Credentials: AIRFLOW_ADMIN_PASSWORD from .env (never printed).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone

import requests

from msig_de.config import PATHS, env
from msig_de.security import sanitize_text

BASE = "http://127.0.0.1:8080/api/v1"
OUT = PATHS.evidence / "09_airflow"


def _s() -> requests.Session:
    """Buat requests.Session dengan basic auth admin Airflow (password dari .env, tidak pernah dicetak)."""
    s = requests.Session()
    s.auth = ("admin", env("AIRFLOW_ADMIN_PASSWORD", required=True))
    return s


def dags() -> dict:
    """Ambil daftar DAG (status pause, schedule, tag) dan import error dari Airflow REST API.

    Import error kosong berarti semua file DAG berhasil di-parse oleh Airflow.
    """
    s = _s()
    d = s.get(f"{BASE}/dags", params={"limit": 50}).json()
    errs = s.get(f"{BASE}/importErrors").json()
    return {"dags": [{"dag_id": x["dag_id"], "is_paused": x["is_paused"], "schedule": x.get("schedule_interval"),
                      "tags": [t["name"] for t in x.get("tags", [])]} for x in d.get("dags", [])],
            "import_errors": errs.get("import_errors", [])}


def trigger(dag_id: str, conf: dict, run_id: str | None = None, unpause: bool = True) -> dict:
    """Picu DAG run baru dengan `conf` dan `run_id` (default manual__<timestamp UTC>).

    Bila `unpause` True, DAG di-unpause dulu agar run benar-benar dijalankan scheduler.
    Mengembalikan respons JSON DAG run; error HTTP dilempar via raise_for_status.
    """
    s = _s()
    if unpause:
        s.patch(f"{BASE}/dags/{dag_id}", json={"is_paused": False}, params={"update_mask": "is_paused"})
    body = {"conf": conf, "dag_run_id": run_id or f"manual__{datetime.now(timezone.utc):%Y%m%dT%H%M%S}"}
    r = s.post(f"{BASE}/dags/{dag_id}/dagRuns", json=body)
    r.raise_for_status()
    return r.json()


def wait(dag_id: str, run_id: str, timeout: int = 900) -> str:
    """Polling status DAG run tiap 5 detik sampai success/failed atau `timeout` detik habis.

    Mengembalikan "success", "failed", atau "timeout".
    """
    s = _s()
    t0 = time.time()
    while time.time() - t0 < timeout:
        st = s.get(f"{BASE}/dags/{dag_id}/dagRuns/{run_id}").json().get("state")
        if st in ("success", "failed"):
            return st
        time.sleep(5)
    return "timeout"


def evidence(dag_id: str, run_id: str) -> dict:
    """Kumpulkan bukti satu DAG run: state run, state/durasi/try tiap task, dan log tiap percobaan.

    Log disanitasi (sanitize_text) sebelum ditulis ke 15_Execution_Evidence/09_airflow/<dag>/<run>/,
    bersama run_summary.json. Task skipped/removed/tanpa state tidak diambil log-nya.
    """
    s = _s()
    run = s.get(f"{BASE}/dags/{dag_id}/dagRuns/{run_id}").json()
    tis = s.get(f"{BASE}/dags/{dag_id}/dagRuns/{run_id}/taskInstances", params={"limit": 100}).json()["task_instances"]
    tasks = sorted(({"task_id": t["task_id"], "state": t["state"], "try_number": t["try_number"],
                     "duration_s": round(t["duration"] or 0, 2), "operator": t["operator"],
                     "start": t["start_date"]} for t in tis), key=lambda x: x["start"] or "~")
    folder = OUT / dag_id / run_id
    folder.mkdir(parents=True, exist_ok=True)
    for t in tis:
        for attempt in range(1, (t["try_number"] or 1) + 1):
            if t["state"] in (None, "skipped", "removed"):
                continue
            lg = s.get(f"{BASE}/dags/{dag_id}/dagRuns/{run_id}/taskInstances/{t['task_id']}/logs/{attempt}",
                       headers={"Accept": "text/plain"})
            if lg.ok:
                (folder / f"{t['task_id']}__try{attempt}.log").write_text(sanitize_text(lg.text))
    out = {"dag_id": dag_id, "run_id": run_id, "state": run.get("state"), "conf": run.get("conf"),
           "run_type": run.get("run_type"), "start": run.get("start_date"), "end": run.get("end_date"), "tasks": tasks}
    (folder / "run_summary.json").write_text(json.dumps(out, indent=2))
    return out


def main() -> None:
    """Entry point CLI dengan sub-command dags / trigger / evidence.

    `dags` menulis dag_discovery.json; `trigger --wait` menunggu selesai lalu mengumpulkan evidence
    dan keluar dengan exit code 4 bila run tidak success.
    """
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("dags")
    t = sub.add_parser("trigger")
    t.add_argument("dag_id")
    t.add_argument("--conf", default="{}")
    t.add_argument("--run-id")
    t.add_argument("--wait", action="store_true")
    e = sub.add_parser("evidence")
    e.add_argument("dag_id")
    e.add_argument("run_id")
    a = ap.parse_args()
    if a.cmd == "dags":
        res = dags()
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "dag_discovery.json").write_text(json.dumps(res, indent=2))
    elif a.cmd == "trigger":
        res = trigger(a.dag_id, json.loads(a.conf), a.run_id)
        if a.wait:
            res = {"final_state": wait(a.dag_id, res["dag_run_id"]), **evidence(a.dag_id, res["dag_run_id"])}
    else:
        res = evidence(a.dag_id, a.run_id)
    print(json.dumps(res, indent=2, default=str))
    if a.cmd == "trigger" and a.wait and res.get("final_state") != "success":
        sys.exit(4)


if __name__ == "__main__":
    main()
