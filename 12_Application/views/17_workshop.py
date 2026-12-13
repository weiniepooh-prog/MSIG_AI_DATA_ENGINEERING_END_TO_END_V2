"""Page E1 — Workshop M1–M8: isi dari LAB.md, penilaian dari cek.py (source of truth, via --json).

Participant Mode: objective, konteks, prasyarat, file yang dibuka/diedit, TODO, command, hasil checker + petunjuk.
Trainer Mode (otorisasi sisi server): + isi kunci/, checker terhadap kunci/, CATATAN_TRAINER.md.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from app_common import ROOT, page_header  # noqa: E402
from learning import praktikum as P  # noqa: E402
from learning import status as S  # noqa: E402
from learning.auth import answer_keys_present, is_trainer, trainer_only  # noqa: E402
from learning.render import exec_panel  # noqa: E402

page_header("E. Workshop M1–M8 — Learning Journey",
            "Isi diambil langsung dari 17_Praktikum/<modul>/LAB.md. PASS/FAIL hanya dari cek.py — tidak ada status "
            "yang di-hardcode. Belum dicek = NOT RUN.")

# progress semua modul
prog = [{"Modul": m, "Topik": t, "Status (cek.py latihan/)": P.module_status(m), "Dicek": (P.cek_result(m) or {}).get("_checked_at", "—")}
        for m, (_d, t) in P.MODUL.items()]
with st.expander("📊 Progress status semua modul (dari hasil cek.py terakhir)", expanded=False):
    st.markdown("\n".join(f"- **{r['Modul']}** {r['Topik']} — {S.label(r['Status (cek.py latihan/)'])} · {r['Dicek']}"
                          for r in prog))

m = st.selectbox("Modul", list(P.MODUL), format_func=lambda k: f"{k} — {P.MODUL[k][1]}", key="ws_mod")
lab = P.parse_lab(m)
if lab["missing"]:
    st.error(f"LAB.md untuk {m} tidak ditemukan.")
    st.stop()
st.markdown(f"### {lab['title']}")
st.markdown(f"Status checker: {S.label(P.module_status(m))}")
sec = lab["sections"]


def show_sec(n: int) -> None:
    if n in sec:
        st.markdown(f"#### {n}. {sec[n][0]}")
        st.markdown(sec[n][1])


t_obj, t_files, t_ex, t_val, t_trainer = st.tabs(["🎯 Objective & konteks", "📁 Prasyarat & file", "🧪 Urutan latihan",
                                                  "✅ Validasi (cek.py)", "🧑‍🏫 Trainer"])
with t_obj:
    for n in (1, 2, 4):
        show_sec(n)
with t_files:
    show_sec(5)
    show_sec(6)
    st.markdown("#### File latihan Anda (`latihan/`)")
    files = P.files_of(m, "latihan")
    if files:
        st.dataframe(pd.DataFrame([{"file": str(f.relative_to(ROOT)), "baris TODO": P.todo_count(f),
                                    "status": "perlu diisi" if P.todo_count(f) else "tidak ada TODO"} for f in files]),
                     hide_index=True, width="stretch")
        f = st.selectbox("Lihat isi file latihan", files, format_func=lambda p: p.name, key="ws_file")
        lang = {"sql": "sql", ".py": "python", "yml": "yaml", "aml": "yaml"}.get(f.suffix[-3:], "markdown")
        st.code(f.read_text(encoding="utf-8")[:20000], language=lang)
        todo = [f"L{i}: {ln.strip()}" for i, ln in enumerate(f.read_text(encoding="utf-8").splitlines(), 1) if "TODO" in ln]
        if todo:
            st.caption("Baris TODO: " + " · ".join(todo[:12]))
    else:
        st.info("Folder latihan/ tidak berisi file.")
with t_ex:
    st.markdown(f"#### 7. {sec.get(7, ('Urutan Latihan', ''))[0]}")
    st.markdown(sec.get(7, ("", ""))[1])
    for title, body in lab["exercises"]:
        with st.expander(title):
            st.markdown(body)
    show_sec(9)
    show_sec(10)
with t_val:
    st.markdown("Command yang sama dengan terminal: `python 17_Praktikum/cek.py " + m + "`. Checker hanya MEMBACA "
                "database (READ ONLY / ROLLBACK).")
    exec_panel("cek_latihan", {"modul": m}, key=f"cek_lat_{m}")
    res = P.cek_result(m)
    if res:
        st.markdown(f"**Hasil checker terakhir** ({res['_checked_at']}, target {res.get('target', '?')}, exit code "
                    f"{res.get('exit_code')})")
        for lp in res.get("laporan", []):
            r = lp["ringkasan"]
            st.markdown(f"**{lp['judul']}** — {r['LULUS']} lulus · {r['GAGAL']} gagal · {r['LEWATI']} dilewati")
            for it in lp["items"]:
                stt = S.from_cek(it["status"])
                line = f"{S.label(stt)} {it['nama']}" + (f" — {it['detail']}" if it["detail"] else "")
                st.markdown(line)
                if it["status"] == "GAGAL" and it["petunjuk"]:
                    st.caption(f"↳ petunjuk: {it['petunjuk']}")
    else:
        st.info(f"{S.label(S.NOT_RUN)} Checker belum pernah dijalankan dari Streamlit untuk {m}.")
    st.markdown("#### Troubleshooting")
    tro = [(t, b) for t, b in lab["exercises"] if "Troubleshooting" in b or "troubleshooting" in b.lower()]
    found = False
    for t, b in tro:
        idx = b.lower().find("troubleshooting")
        with st.expander(f"Troubleshooting — {t}"):
            st.markdown(b[idx - 5 if idx > 5 else 0:][:6000])
            found = True
    if not found:
        st.caption("Lihat bagian Troubleshooting di tiap exercise LAB.md.")
with t_trainer:
    if not answer_keys_present():
        st.info("Paket peserta: folder kunci/ tidak ada di disk. Konten jawaban tidak tersedia di instance ini.")
    elif trainer_only("Kunci jawaban, checker kunci/, dan catatan trainer"):
        keys = P.files_of(m, "kunci")
        if keys:
            k = st.selectbox("File kunci", keys, format_func=lambda p: p.name, key="ws_key")
            st.code(k.read_text(encoding="utf-8")[:20000],
                    language="sql" if k.suffix == ".sql" else ("python" if k.suffix == ".py" else "markdown"))
        exec_panel("cek_kunci", {"modul": m}, key=f"cek_kunci_{m}")
        rk = P.cek_result(m, "kunci")
        if rk:
            for lp in rk.get("laporan", []):
                st.markdown(f"**{lp['judul']}** (kunci/) — {lp['ringkasan']}")
                for it in lp["items"]:
                    st.markdown(f"{S.label(S.from_cek(it['status']))} {it['nama']} — {it['detail']}")
        notes = ROOT / "17_Praktikum" / "CATATAN_TRAINER.md"
        if notes.exists() and is_trainer():
            with st.expander("CATATAN_TRAINER.md"):
                st.markdown(notes.read_text(encoding="utf-8")[:30000])
