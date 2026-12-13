"""Komponen tampilan bersama: kartu step 15-section, badge status, viewer source code, potongan walkthrough."""
from __future__ import annotations

import ast
import re
from functools import lru_cache

import streamlit as st

from app_common import ROOT

from learning import status as S
from learning.catalog import SECTIONS, STEPS

WALKTHROUGH = ROOT / "16_Technical_Documentation" / "MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md"
WALKTHROUGH_REL = "16_Technical_Documentation/MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md"


def badge(status: str) -> None:
    """Tampilkan satu badge status baku."""
    st.markdown(S.label(status))


def status_legend() -> None:
    """Legenda 7 status (dengan aturan SUCCESS butuh evidence)."""
    st.caption(" · ".join(S.label(s) for s in S.STATUSES) +
               "  — SUCCESS hanya bila ada evidence eksekusi aktual.")


def step_card(step_id: int, statuses: dict[str, str] | None = None) -> None:
    """Kartu 15-section untuk satu step (Mandatory Standard), + status task bila Run ID dipilih."""
    s = STEPS[step_id]
    st.subheader(f"Step {step_id} — {s['name']}")
    if statuses:
        st.markdown("**Status task pada Run ID terpilih:** " +
                    " ".join(f"`{t}` {S.label(v)}" for t, v in statuses.items()))
    rows = []
    for key, title in SECTIONS:
        val = s[key]
        if key == "source":
            val = "<br>".join(f"<code>{f}</code> → {fn}" for f, fn in val)
        elif key == "entry":
            val = f"<code>{val}</code>"
        rows.append(f"<tr><td style='white-space:nowrap;vertical-align:top'><b>{title}</b></td><td>{val}</td></tr>")
    st.markdown("<table style='width:100%'>" + "".join(rows) + "</table>", unsafe_allow_html=True)
    with st.expander("📘 Referensi dokumentasi & source code"):
        st.caption(f"{WALKTHROUGH_REL} → section “{s['doc']}”")
        sec = walkthrough_section(s["doc"])
        if sec:
            if st.toggle("Tampilkan isi section walkthrough", key=f"doc_{step_id}"):
                st.markdown(sec[:30000])
        else:
            st.warning("Section dokumentasi tidak ditemukan (dokumen belum ada atau judul berubah).")
        source_viewer(s["source"], key=f"src_{step_id}")


@lru_cache(maxsize=1)
def _walkthrough_lines() -> tuple[str, ...]:
    return tuple(WALKTHROUGH.read_text(encoding="utf-8").splitlines()) if WALKTHROUGH.exists() else ()


def walkthrough_section(heading: str) -> str | None:
    """Ambil isi satu section walkthrough (dari judul sampai judul berlevel sama/lebih tinggi berikutnya)."""
    lines = _walkthrough_lines()
    start, level, in_code = None, 0, False
    for i, ln in enumerate(lines):
        if ln.startswith("```"):
            in_code = not in_code
        if in_code:
            continue
        m = re.match(r"^(#{1,4}) (.+)$", ln)
        if not m:
            continue
        if start is None and m.group(2).strip() == heading:
            start, level = i, len(m.group(1))
        elif start is not None and len(m.group(1)) <= level:
            return "\n".join(lines[start:i])
    return "\n".join(lines[start:]) if start is not None else None


def walkthrough_chapters() -> list[str]:
    """Judul bab (##) walkthrough."""
    out, in_code = [], False
    for ln in _walkthrough_lines():
        if ln.startswith("```"):
            in_code = not in_code
        elif not in_code and ln.startswith("## ") and not ln.startswith("## Daftar Isi"):
            out.append(ln[3:].strip())
    return out


def function_source(rel_file: str, name: str) -> tuple[str, int] | None:
    """Source satu function/class top-level (atau method Class.method) via AST. Return (kode, baris_awal)."""
    p = ROOT / rel_file
    if not p.exists() or p.suffix != ".py":
        return None
    src = p.read_text(encoding="utf-8")
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return None
    lines = src.splitlines()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.name == name:
            return "\n".join(lines[node.lineno - 1:node.end_lineno]), node.lineno
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == name for t in node.targets):
            return "\n".join(lines[node.lineno - 1:node.end_lineno]), node.lineno
        if isinstance(node, ast.AnnAssign) and getattr(node.target, "id", None) == name:
            return "\n".join(lines[node.lineno - 1:node.end_lineno]), node.lineno
    return None


def source_viewer(sources: list[tuple[str, str]], key: str) -> None:
    """Pilih file + function lalu tampilkan source aktual (dibaca dari disk saat ini, dengan nomor baris)."""
    opts = []
    for f, fns in sources:
        for fn in [x.strip() for x in fns.split(",")]:
            name = fn.split(" ")[0].split("(")[0]
            if name and name not in ("—",) and (ROOT / f).suffix == ".py":
                opts.append((f, name))
    if not opts:
        return
    sel = st.selectbox("Source code aktual", opts, format_func=lambda o: f"{o[0]} → {o[1]}", key=key)
    res = function_source(*sel)
    if res:
        code, line = res
        st.caption(f"{sel[0]} baris {line}–{line + code.count(chr(10))}")
        st.code(code[:20000], language="python")
    else:
        st.info("Definisi tidak ditemukan sebagai function/class/assignment top-level (mungkin method atau nama berubah).")


def evidence_label(kind: str) -> None:
    """Label asal evidence: 'run' (terikat Run ID) atau 'current' (state saat ini, bukan historis run)."""
    if kind == "run":
        st.caption("🧾 Evidence historis — difilter ke Run ID terpilih.")
    else:
        st.caption("📍 CURRENT STATE / latest available evidence — bukan output historis Run ID terpilih.")


def run_selector(key: str = "run_id") -> str | None:
    """Run ID selector bersama (pilihan disimpan di session_state agar konsisten antarhalaman)."""
    from learning import evidence as E
    try:
        df = E.runs()
    except Exception as exc:  # noqa: BLE001
        st.error(f"monitoring.pipeline_runs tidak bisa dibaca: {type(exc).__name__}")
        return None
    if df.empty:
        st.info("Belum ada run di monitoring.pipeline_runs — status semua step: EVIDENCE NOT AVAILABLE.")
        return None
    ids = list(df["run_id"])
    cur = st.session_state.get("_selected_run")
    idx = ids.index(cur) if cur in ids else 0
    labels = {r.run_id: f"{r.run_id} · {r.status} · gate={r.gate_decision} · {r.scenario or '-'}"
              for r in df.itertuples()}
    rid = st.selectbox("Run ID", ids, index=idx, format_func=lambda r: labels[r], key=key)
    st.session_state["_selected_run"] = rid
    return rid


def steps_page(step_ids: list[int], with_run: bool, key: str) -> None:
    """Halaman berisi beberapa step: pilih step → kartu 15-section + output aktual (opsional Run ID)."""
    from learning import evidence as E
    from learning import viz
    run = run_selector(f"{key}_run") if with_run else None
    if with_run:
        status_legend()
        if run:
            row = E.run_row(run) or {}
            c = st.columns(4)
            c[0].markdown("**Run status**<br>" + S.label(S.from_db(row.get("status"))), unsafe_allow_html=True)
            c[1].metric("Gate", str(row.get("gate_decision") or "—"))
            c[2].metric("Durasi (s)", f"{float(row.get('duration_seconds') or 0):.1f}")
            c[3].metric("Scenario", str(row.get("scenario") or "—"))
    sid = st.radio("Step", step_ids, horizontal=True, key=f"{key}_step",
                   format_func=lambda i: f"{i}. {STEPS[i]['name']}")
    statuses = E.task_status_map(run, STEPS[sid]["tasks"]) if (run and STEPS[sid]["tasks"]) else None
    left, right = st.columns([5, 7])
    with left:
        step_card(sid, statuses)
    with right:
        st.markdown(f"#### Output aktual — Step {sid}")
        viz.show(sid, run)


def exec_panel(cmd_id: str, values: dict | None = None, key: str | None = None) -> dict | None:
    """Panel satu command allowlist: command, cwd, env, prasyarat, tujuan output, tombol, hasil.

    Tombol hanya aktif bila: (trainer_only → Trainer Mode terotorisasi) dan (writes_db → konfirmasi dicentang
    dan can_write()). Hasil disimpan di session_state agar tetap terlihat setelah rerun TANPA eksekusi ulang.
    """
    from learning import auth
    from learning import exec_control as X
    cmd = X.COMMANDS[cmd_id]
    key = key or f"x_{cmd_id}"
    try:
        argv = X.build_argv(cmd, values)
        shown = X.display_command(argv)
    except ValueError as exc:
        st.error(str(exc))
        return None
    with st.container(border=True):
        st.markdown(f"**{cmd.label}** — {cmd.description}")
        st.code(shown, language="bash")
        c = st.columns(3)
        c[0].caption(f"Working directory: root proyek (`.`)\n\nEnvironment: {cmd.env_note}")
        c[1].caption(f"Prerequisite: {cmd.prerequisite}")
        c[2].caption(f"Output destination: {cmd.destination}" + ("\n\n⚠️ MENULIS DATABASE" if cmd.writes_db else ""))
        busy = X.lock_info(cmd.lock_group)
        if busy:
            st.markdown(f"{S.label(S.RUNNING)} grup `{cmd.lock_group}`: {busy.get('label')} sejak {busy.get('started_at')}")
        allowed, reason = True, ""
        if cmd.trainer_only and not auth.is_trainer():
            allowed, reason = False, "Hanya Trainer Mode (otorisasi sisi server)."
        elif cmd.writes_db and not auth.can_write():
            allowed, reason = False, "Aksi tulis dibatasi untuk trainer terotorisasi."
        ok = True
        if cmd.writes_db and allowed:
            ok = st.checkbox(f"Saya mengerti aksi ini menulis ke database sintetis ({cmd.label})", key=f"{key}_confirm")
        if reason:
            st.caption(f"🔒 {reason}")
        clicked = st.button(f"▶ Jalankan: {cmd.label}", key=key, disabled=not (allowed and ok) or bool(busy),
                            type="primary" if cmd.writes_db else "secondary")
        if clicked:
            actor = "trainer" if auth.is_trainer() else "participant"
            with st.spinner(f"{S.RUNNING} — {shown}"):
                res = X.run(cmd, values, actor)
            st.session_state[f"{key}_result"] = res
            from app_common import query
            query.clear()
            st.rerun()   # segarkan status di seluruh halaman; hasil tetap di session_state, tanpa eksekusi ulang
        res = st.session_state.get(f"{key}_result")
        if res and res.get("command") == shown:
            show_exec_result(res)
            return res
    return None


def show_exec_result(res: dict) -> None:
    """Status, exit code, durasi, stdout, stderr dari satu eksekusi."""
    c = st.columns(4)
    c[0].markdown("**Status**<br>" + S.label(res.get("status", S.NO_EVIDENCE)), unsafe_allow_html=True)
    c[1].metric("Exit code", "—" if res.get("exit_code") is None else res["exit_code"])
    c[2].metric("Durasi (s)", res.get("duration_s", "—"))
    c[3].metric("Mulai (UTC)", str(res.get("started_at", ""))[11:19])
    with st.expander("Standard output", expanded=res.get("status") != "SUCCESS"):
        st.code(res.get("stdout") or "(kosong)", language="text")
    if res.get("stderr"):
        with st.expander("Standard error", expanded=res.get("status") in ("FAILED", "BLOCKED")):
            st.code(res["stderr"], language="text")
