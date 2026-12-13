"""Eksekusi command ALLOWLIST dari Streamlit.

Prinsip keamanan:
  * Tidak ada shell (subprocess dengan list argv, shell=False) dan tidak ada input bebas: setiap parameter
    dipilih dari enumerasi tetap lalu divalidasi ulang di build_argv().
  * Eksekusi hanya terjadi pada klik tombol (Streamlit mengembalikan True untuk st.button hanya pada rerun
    tepat setelah klik) — refresh/rerun halaman TIDAK menjalankan ulang command.
  * Lock file per grup (O_CREAT|O_EXCL) mencegah duplicate/concurrent execution lintas sesi; lock basi (PID
    mati) dibersihkan otomatis. Grup "pipeline" juga menolak bila monitoring.pipeline_runs masih RUNNING
    (mis. Airflow sedang jalan).
  * Command yang menulis database / retrain / failure injection: trainer_only=True + konfirmasi eksplisit.
  * stdout/stderr disanitasi (msig_de.security.sanitize_text: secret, PII, path user) sebelum ditampilkan
    dan sebelum disimpan ke riwayat 13_Infrastructure/runtime/app/exec_history.jsonl (gitignored).
"""
from __future__ import annotations

import contextlib
import json
import os
import subprocess
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from app_common import ROOT

PY = str(Path(sys.executable))
RUNTIME = ROOT / "13_Infrastructure" / "runtime" / "app"
LOCKS = RUNTIME / "locks"
HISTORY = RUNTIME / "exec_history.jsonl"
CEK_OUT = RUNTIME / "cek"
MODULES = ["M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8"]
SCENARIOS = ["A", "B", "C", "D", "E", "F"]   # G/V3 butuh database v2 terpisah → hanya lewat CLI
MAX_OUT = 20_000


@dataclass(frozen=True)
class Command:
    """Satu entri allowlist. `params` = nama parameter → daftar nilai yang diizinkan."""
    id: str
    label: str
    script: tuple[str, ...]
    description: str
    prerequisite: str
    destination: str
    lock_group: str
    writes_db: bool = False
    trainer_only: bool = False
    timeout: int = 600
    params: dict = field(default_factory=dict)
    env_note: str = ".venv proyek (Python 3.11) + .env berisi kredensial DB lokal (tidak ditampilkan)"


COMMANDS: dict[str, Command] = {c.id: c for c in [
    Command("env_check", "Cek lingkungan (Langkah 0)", ("17_Praktikum/00_Persiapan/cek_lingkungan.py",),
            "Memeriksa Python, library, .env (tanpa mencetak nilai), koneksi PostgreSQL, tool Jalur Lengkap.",
            "—", "stdout saja", "check", timeout=120),
    Command("cek_latihan", "Checker praktikum — folder latihan/", ("17_Praktikum/cek.py",),
            "Menjalankan cek.py (source of truth penilaian) terhadap hasil kerja peserta. Read-only / ROLLBACK.",
            "Database sudah di-setup; file latihan sudah dikerjakan.",
            "stdout + JSON 13_Infrastructure/runtime/app/cek/<modul>_latihan.json", "cek",
            timeout=900, params={"modul": MODULES + ["semua"]}),
    Command("cek_kunci", "Checker praktikum — folder kunci/ (trainer)", ("17_Praktikum/cek.py",),
            "Memvalidasi kunci jawaban dengan checker yang sama. Read-only / ROLLBACK.",
            "Paket trainer (folder kunci/ ada).",
            "stdout + JSON 13_Infrastructure/runtime/app/cek/<modul>_kunci.json", "cek",
            trainer_only=True, timeout=900, params={"modul": MODULES + ["semua"]}),
    Command("sql_pairs", "Validasi wrong vs correct SQL (step06b)", ("05_AI_Assisted_SQL/step06b_validate_sql_pairs.py",),
            "Menjalankan 7 pasangan SQL salah/benar sebagai msig_analyst dalam satu transaksi READ ONLY.",
            "Warehouse sudah terisi (full load).",
            "15_Execution_Evidence/05_sql/sql_pairs_validation.json + .md", "sql", timeout=300),
    Command("metadata", "Ekstrak metadata aman untuk AI (step06)", ("05_AI_Assisted_SQL/step06_extract_metadata.py",),
            "SQLAlchemy Inspector sebagai msig_metadata_preparer (catalog saja); tulis export internal + approved.",
            "Schema database sudah dibuat.",
            "05_AI_Assisted_SQL/outputs/internal/ + ai_workspace/approved_metadata/", "metadata", timeout=300),
    Command("validate_ai", "Validasi output LLM (step18)", ("08_AI_Integration/step18_validate_ai_output.py",),
            "Validasi ulang output di governance.llm_interactions + kasus adversarial; tanpa memanggil LLM.",
            "Minimal satu diagnosis tersimpan (opsional).",
            "08_AI_Integration/outputs/ai_output_validation.json", "ai", timeout=300),
    Command("obs_status", "Status observability stack", ("bash", "13_Infrastructure/native/observability.sh", "status"),
            "Hanya MEMBACA status exporter/Prometheus/Grafana (tidak start/stop service).",
            "—", "stdout saja", "check", timeout=60),
    Command("pipeline_incremental", "Jalankan pipeline INCREMENTAL", ("-m", "msig_de.pipeline", "run", "--mode", "INCREMENTAL",
                                                                     "--scenario", "streamlit_exec"),
            "19-task pipeline lokal (entry point yang sama dengan DAG 04 per task).",
            "Full load pernah sukses; model aktif (opsional, tanpa model → NO_ACTIVE_MODEL).",
            "staging.*, warehouse.*, monitoring.* (pipeline_runs, task_runs, dq_results, …)", "pipeline",
            writes_db=True, trainer_only=True, timeout=1800),
    Command("governance", "Governance checks (step19)", ("10_AI_Governance_Security/step19_execute_governance_checks.py",),
            "Uji allow/deny per role, masking, hygiene secret/log. Menulis governance.audit_log.",
            "Roles & grants sudah dibuat (step02).",
            "governance.audit_log + 15_Execution_Evidence/10_governance/", "governance",
            writes_db=True, trainer_only=True, timeout=600),
    Command("scenario", "Skenario workshop M7 (step20)", ("11_End_To_End_Workshop/step20_run_end_to_end.py", "--scenarios"),
            "Menjalankan satu skenario A–F (B dan D = failure injection terkontrol).",
            "Bootstrap lengkap (data → db → load → full → train).",
            "source.* (sintetis), seluruh schema pipeline, 15_Execution_Evidence/11_scenarios/scenario_<X>.json",
            "pipeline", writes_db=True, trainer_only=True, timeout=3600, params={"scenario": SCENARIOS}),
]}


def build_argv(cmd: Command, values: dict | None = None) -> list[str]:
    """Bangun argv final dari allowlist. Nilai parameter wajib ada di enumerasi Command.params."""
    values = values or {}
    for k, v in values.items():
        if k not in cmd.params or v not in cmd.params[k]:
            raise ValueError(f"Parameter tidak diizinkan: {k}={v!r}")
    for k in cmd.params:
        if k not in values:
            raise ValueError(f"Parameter wajib belum dipilih: {k}")
    script = list(cmd.script)
    argv = script if script[0] == "bash" else [PY, *script]
    if cmd.id in ("cek_latihan", "cek_kunci"):
        m = values["modul"]
        out = CEK_OUT / f"{m}_{'kunci' if cmd.id == 'cek_kunci' else 'latihan'}.json"
        argv += [m] + (["--kunci"] if cmd.id == "cek_kunci" else []) + ["--json", str(out)]
    elif cmd.id == "scenario":
        argv += [values["scenario"]]
    return argv


def display_command(argv: list[str]) -> str:
    """Command yang ditampilkan ke pengguna: path Python/ROOT diringkas agar tidak membocorkan path lokal."""
    out = []
    for a in argv:
        a = a.replace(PY, ".venv/bin/python").replace(str(ROOT) + os.sep, "")
        out.append(a)
    return " ".join(out)


# ------------------------------------------------------------------------------------------------- locks
def _pid_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def lock_info(group: str) -> dict | None:
    """Info lock aktif untuk grup, atau None. Lock dengan PID yang sudah mati dihapus (stale)."""
    p = LOCKS / f"{group}.lock"
    if not p.exists():
        return None
    try:
        info = json.loads(p.read_text())
    except (ValueError, OSError):
        info = {}
    if not info.get("pid") or not _pid_alive(int(info["pid"])):
        with contextlib.suppress(OSError):
            p.unlink()
        return None
    return info


def pipeline_running_in_db() -> str | None:
    """run_id pipeline yang masih RUNNING (dimulai < 3 jam lalu) di monitoring.pipeline_runs, atau None."""
    try:
        from msig_de.db import scalar
        return scalar("SELECT run_id FROM monitoring.pipeline_runs WHERE status = 'RUNNING' "
                      "AND started_at > now() - interval '3 hours' ORDER BY started_at DESC LIMIT 1")
    except Exception:  # noqa: BLE001
        return None


@contextlib.contextmanager
def exclusive(group: str, label: str):
    """Ambil lock grup secara atomik. Yield True bila didapat, False bila sedang dipakai (tidak menunggu)."""
    LOCKS.mkdir(parents=True, exist_ok=True)
    p = LOCKS / f"{group}.lock"
    lock_info(group)  # bersihkan lock basi
    try:
        fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        yield False
        return
    with os.fdopen(fd, "w") as f:
        json.dump({"pid": os.getpid(), "label": label,
                   "started_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}, f)
    try:
        yield True
    finally:
        with contextlib.suppress(OSError):
            p.unlink()


# --------------------------------------------------------------------------------------------- execution
def _sanitize(s: str) -> str:
    from msig_de.security import sanitize_text
    s = (s or "").replace(str(ROOT) + os.sep, "")
    if len(s) > MAX_OUT:
        s = "…(dipotong, bagian awal)…\n" + s[-MAX_OUT:]
    return sanitize_text(s, max_chars=MAX_OUT + 100)


def run(cmd: Command, values: dict | None, actor: str) -> dict:
    """Jalankan satu command allowlist secara sinkron. Return dict status/stdout/stderr/exit_code.

    Status: SUCCESS (exit 0), FAILED (exit ≠ 0 / timeout), BLOCKED (lock/run lain sedang berjalan).
    """
    argv = build_argv(cmd, values)
    res = {"command_id": cmd.id, "command": display_command(argv), "cwd": ".", "actor": actor,
           "started_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "writes_db": cmd.writes_db}
    if cmd.lock_group == "pipeline":
        busy = pipeline_running_in_db()
        if busy:
            res.update(status="BLOCKED", exit_code=None, stdout="",
                       stderr=f"Pipeline lain masih RUNNING di monitoring.pipeline_runs: {busy}")
            _append_history(res)
            return res
    with exclusive(cmd.lock_group, cmd.label) as got:
        if not got:
            info = lock_info(cmd.lock_group) or {}
            res.update(status="BLOCKED", exit_code=None, stdout="",
                       stderr=f"Grup '{cmd.lock_group}' sedang menjalankan: {info.get('label', '?')} "
                              f"(mulai {info.get('started_at', '?')}). Duplicate execution dicegah.")
            _append_history(res)
            return res
        CEK_OUT.mkdir(parents=True, exist_ok=True)
        t0 = time.time()
        env = dict(os.environ, PYTHONIOENCODING="utf-8")
        try:
            p = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, timeout=cmd.timeout, env=env,
                               shell=False)  # noqa: S603 — argv dari allowlist
            res.update(status="SUCCESS" if p.returncode == 0 else "FAILED", exit_code=p.returncode,
                       stdout=_sanitize(p.stdout), stderr=_sanitize(p.stderr))
        except subprocess.TimeoutExpired as exc:
            res.update(status="FAILED", exit_code=None, stdout=_sanitize(exc.stdout or ""),
                       stderr=f"Timeout setelah {cmd.timeout} detik")
        res["duration_s"] = round(time.time() - t0, 1)
    _append_history(res)
    return res


def _append_history(res: dict) -> None:
    RUNTIME.mkdir(parents=True, exist_ok=True)
    slim = {k: v for k, v in res.items() if k not in ("stdout", "stderr")}
    slim["stdout_tail"] = (res.get("stdout") or "")[-2000:]
    slim["stderr_tail"] = (res.get("stderr") or "")[-2000:]
    with HISTORY.open("a", encoding="utf-8") as f:
        f.write(json.dumps(slim, default=str) + "\n")


def history(limit: int = 50) -> list[dict]:
    """Riwayat eksekusi dari Streamlit (terbaru dulu)."""
    if not HISTORY.exists():
        return []
    rows = []
    for line in HISTORY.read_text(encoding="utf-8").splitlines()[-limit:]:
        with contextlib.suppress(ValueError):
            rows.append(json.loads(line))
    return rows[::-1]
