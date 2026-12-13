"""step19b_retention_and_backup.py — Data retention purge + database backup/restore check (M6: retention & recovery).

Objective : Enforce the retention policy (config.yaml › retention) on run-scoped working data and take a
            restorable backup of the training database.
Logic     : 0) unless --no-backup: check pg_dump/pg_restore exist, take + verify the backup FIRST; with --apply a
               failed backup aborts the purge (nothing is deleted)
            1) list staging runs older than staging_run_days → delete their raw_*/stg_*/quarantine/enriched rows
               (NEVER warehouse facts, watermarks, audit log or model registry); DRY-RUN by default
            2) delete runtime run folders older than runtime_run_folder_days
            3) pg_dump (custom format) → 13_Infrastructure/runtime/backups/ (gitignored); verify the archive with
               pg_restore --list; keep the newest `keep_backups` files
Output    : governance.audit_log rows + 15_Execution_Evidence/10_governance/retention_backup_<ts>.json
Command   : python 10_AI_Governance_Security/step19b_retention_and_backup.py            (dry-run + backup)
            python 10_AI_Governance_Security/step19b_retention_and_backup.py --apply    (purge for real)
Restore   : createdb msig_ai_de_restore && pg_restore -d msig_ai_de_restore <backup.dump>
"""
from __future__ import annotations

import argparse
import getpass
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone

from sqlalchemy import text

from msig_de.config import CFG, PATHS, env
from msig_de.contracts import LOAD_ORDER
from msig_de.db import get_engine

RET = CFG["retention"]
BACKUPS = PATHS.runtime / "backups"


def purge(apply: bool) -> dict:
    """Terapkan kebijakan retensi pada data kerja per-run (DRY-RUN kecuali `apply` True).

    Menghitung (dan bila apply, menghapus) baris raw_/stg_/quarantine/enriched milik run lebih tua dari
    staging_run_days, monitoring.metrics lama, serta folder runtime/runs lama. Warehouse, watermark, audit log
    dan model registry TIDAK pernah dihapus. Selalu menulis satu baris governance.audit_log.
    """
    cutoff = datetime.now(timezone.utc) - timedelta(days=RET["staging_run_days"])
    with get_engine().begin() as c:
        runs = [r[0] for r in c.execute(text("SELECT run_id FROM monitoring.pipeline_runs WHERE started_at < :c"),
                                       {"c": cutoff})]
        counts = {}
        for t in LOAD_ORDER:
            for prefix in ("raw", "stg"):
                n = c.execute(text(f"SELECT count(*) FROM staging.{prefix}_{t} WHERE _run_id = ANY(:r)"), {"r": runs}).scalar()
                counts[f"{prefix}_{t}"] = n
                if apply and n:
                    c.execute(text(f"DELETE FROM staging.{prefix}_{t} WHERE _run_id = ANY(:r)"), {"r": runs})
        for tbl, col in (("staging.quarantine", "run_id"), ("staging.enriched_claims", "run_id")):
            counts[tbl] = c.execute(text(f"SELECT count(*) FROM {tbl} WHERE {col} = ANY(:r)"), {"r": runs}).scalar()
            if apply and counts[tbl]:
                c.execute(text(f"DELETE FROM {tbl} WHERE {col} = ANY(:r)"), {"r": runs})
        mcut = datetime.now(timezone.utc) - timedelta(days=RET["monitoring_metrics_days"])
        counts["monitoring.metrics"] = c.execute(text("SELECT count(*) FROM monitoring.metrics WHERE recorded_at < :c"),
                                                 {"c": mcut}).scalar()
        if apply and counts["monitoring.metrics"]:
            c.execute(text("DELETE FROM monitoring.metrics WHERE recorded_at < :c"), {"c": mcut})
        c.execute(text("""INSERT INTO governance.audit_log (actor, db_role, action, object_name, outcome, details)
                          VALUES (:a, current_user, :act, 'staging/runtime retention', 'ALLOWED', CAST(:d AS JSONB))"""),
                  {"a": getpass.getuser(), "act": "RETENTION_PURGE" if apply else "RETENTION_DRY_RUN",
                   "d": json.dumps({"cutoff": cutoff.isoformat(), "runs": len(runs), "rows": counts})})
    folders = []
    fcut = time.time() - RET["runtime_run_folder_days"] * 86400
    for d in (PATHS.runtime / "runs").glob("*"):
        if d.is_dir() and d.stat().st_mtime < fcut:
            folders.append(d.name)
            if apply:
                shutil.rmtree(d)
    return {"mode": "APPLY" if apply else "DRY_RUN", "cutoff": cutoff.isoformat(), "runs_eligible": len(runs),
            "rows_eligible": counts, "run_folders_eligible": len(folders),
            "never_purged": ["warehouse.*", "monitoring.watermarks", "governance.audit_log", "governance.model_registry"]}


def backup() -> dict:
    """Buat backup database dengan pg_dump (format custom) ke runtime/backups dan verifikasi dengan pg_restore --list.

    Hanya `keep_backups` file terbaru yang disimpan (rotasi). Mengembalikan status, ukuran, durasi, dan jumlah entri TOC.
    """
    BACKUPS.mkdir(parents=True, exist_ok=True)
    db = env("LOCAL_DB_NAME", "msig_ai_de")
    path = BACKUPS / f"{db}_{datetime.now():%Y%m%dT%H%M%S}.dump"
    t0 = time.time()
    # connect to the same server as the pipeline (host/port/user from .env); password via PGPASSWORD env only,
    # never on the command line
    conn_args = ["-h", env("LOCAL_DB_HOST", "localhost"), "-p", str(env("LOCAL_DB_PORT", "5432"))]
    if env("LOCAL_DB_USER"):
        conn_args += ["-U", env("LOCAL_DB_USER")]
    child_env = {**os.environ, **({"PGPASSWORD": env("LOCAL_DB_PASSWORD")} if env("LOCAL_DB_PASSWORD") else {})}
    p = subprocess.run(["pg_dump", "-Fc", *conn_args, "-d", db, "-f", str(path)], capture_output=True, text=True,
                       env=child_env)
    if p.returncode:
        return {"status": "FAILED", "error": p.stderr[-500:]}
    lst = subprocess.run(["pg_restore", "--list", str(path)], capture_output=True, text=True)
    entries = [ln for ln in lst.stdout.splitlines() if ln and not ln.startswith(";")]
    old = sorted(BACKUPS.glob(f"{db}_*.dump"))[:-RET["keep_backups"]]
    for f in old:
        f.unlink()
    return {"status": "OK", "file": str(path.relative_to(PATHS.root)), "size_mb": round(path.stat().st_size / 1e6, 2),
            "seconds": round(time.time() - t0, 1), "toc_entries": len(entries),
            "tables_in_archive": sum(" TABLE DATA " in e for e in entries), "rotated_out": len(old)}


def main() -> None:
    """Entry point CLI: jalankan purge retensi (--apply untuk benar-benar menghapus) lalu backup (kecuali --no-backup).

    Hasil ditulis ke evidence 10_governance/retention_backup_<timestamp>.json.
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--no-backup", action="store_true")
    a = ap.parse_args()
    res = {}
    if not a.no_backup:
        # check tools BEFORE touching anything (previously a missing pg_dump crashed after the purge committed)
        missing = [t for t in ("pg_dump", "pg_restore") if shutil.which(t) is None]
        if missing:
            sys.exit(f"{missing} not found in PATH. Install PostgreSQL client tools, or rerun with --no-backup "
                     "(retention then runs WITHOUT a fresh backup). Nothing was purged.")
        # backup first, so an --apply purge always has a verified restore point
        res["backup"] = backup()
        if a.apply and res["backup"].get("status") != "OK":
            sys.exit(f"Backup failed, purge aborted (nothing deleted): {res['backup'].get('error', '')[:300]}")
    res["retention"] = purge(a.apply)
    out = PATHS.evidence / "10_governance"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"retention_backup_{datetime.now():%Y%m%dT%H%M%S}.json").write_text(json.dumps(res, indent=2, default=str))
    print(json.dumps(res, indent=2, default=str))


if __name__ == "__main__":
    main()
