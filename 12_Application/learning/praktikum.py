"""Integrasi praktikum M1–M8: isi diambil dari LAB.md (tidak diduplikasi), penilaian dari cek.py (--json).

Tidak ada PASS/FAIL yang di-hardcode: status modul hanya berasal dari file JSON yang ditulis cek.py
(13_Infrastructure/runtime/app/cek/<modul>_<folder>.json). Belum pernah dijalankan → NOT RUN.
"""
from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path

from app_common import ROOT

from learning import status as S
from learning.exec_control import CEK_OUT

PRAKTIKUM = ROOT / "17_Praktikum"
MODUL = {
    "M1": ("M1_Fundamentals", "Data Engineering Fundamentals"),
    "M2": ("M2_AI_Assisted_SQL", "AI-Assisted SQL Engineering"),
    "M3": ("M3_Data_Quality_Anomaly", "Data Quality & Anomaly Detection"),
    "M4": ("M4_Pipeline_Reliability", "Pipeline Reliability"),
    "M5": ("M5_AI_Pipeline_Workflow", "AI in Data Pipeline & Workflow"),
    "M6": ("M6_Governance_Security", "AI Governance & Security"),
    "M7": ("M7_Workshop", "End-to-End Workshop"),
    "M8": ("M8_Presentasi", "Presentation & Discussion"),
}
_H2 = re.compile(r"^## (\d+)\. (.+)$")
_H3 = re.compile(r"^### (.+)$")


def module_dir(m: str) -> Path:
    """Folder modul praktikum, mis. 17_Praktikum/M2_AI_Assisted_SQL."""
    return PRAKTIKUM / MODUL[m][0]


def parse_lab(m: str) -> dict:
    """Pecah LAB.md menjadi {'title', 'sections': {nomor: (judul, isi)}, 'exercises': [(judul, isi)]}.

    Struktur LAB.md seragam: '## 1. Gambaran Umum' … '## 10. Modul Berikutnya'; latihan berupa '### Mx.y — …'
    di bawah '## 7. Urutan Latihan'. Isi dikembalikan apa adanya (markdown).
    """
    p = module_dir(m) / "LAB.md"
    if not p.exists():
        return {"title": MODUL[m][1], "sections": {}, "exercises": [], "missing": True}
    lines = p.read_text(encoding="utf-8").splitlines()
    title = next((ln[2:].strip() for ln in lines if ln.startswith("# ")), MODUL[m][1])
    sections: dict[int, list] = {}
    exercises: list[list] = []
    cur_sec, cur_ex, in_code = None, None, False
    for ln in lines:
        if ln.startswith("```"):
            in_code = not in_code
        m2 = None if in_code else _H2.match(ln)
        if m2:
            cur_sec = int(m2.group(1))
            sections[cur_sec] = [m2.group(2).strip(), []]
            cur_ex = None
            continue
        m3 = None if in_code else _H3.match(ln)
        if m3 and cur_sec == 7 and re.match(rf"{m}\.\d+", m3.group(1)):
            cur_ex = [m3.group(1).strip(), []]
            exercises.append(cur_ex)
            continue
        if cur_ex is not None:
            cur_ex[1].append(ln)
        elif cur_sec is not None:
            sections[cur_sec][1].append(ln)
    return {"title": title,
            "sections": {k: (v[0], "\n".join(v[1]).strip()) for k, v in sections.items()},
            "exercises": [(t, "\n".join(b).strip()) for t, b in exercises], "missing": False}


def files_of(m: str, folder: str) -> list[Path]:
    """File di latihan/ atau kunci/ modul (kunci/ tidak ada di paket peserta)."""
    d = module_dir(m) / folder
    return sorted(p for p in d.glob("*") if p.is_file()) if d.exists() else []


def todo_count(p: Path) -> int:
    """Jumlah baris yang masih memuat penanda TODO (sama dengan _labkit.masih_todo)."""
    try:
        return sum(1 for ln in p.read_text(encoding="utf-8").splitlines() if "TODO" in ln)
    except (OSError, UnicodeDecodeError):
        return 0


def cek_result(m: str, folder: str = "latihan") -> dict | None:
    """Hasil cek.py terakhir untuk modul (atau 'semua'), ditambah waktu file. None bila belum pernah dijalankan."""
    p = CEK_OUT / f"{m}_{folder}.json"
    if not p.exists():
        return None
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return None
    data["_checked_at"] = datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
    return data


def module_status(m: str, folder: str = "latihan") -> str:
    """Status modul dari hasil checker: SUCCESS (0 gagal), FAILED (ada gagal), NOT RUN (belum dicek).

    Hasil 'semua' dipakai bila lebih baru dan memuat laporan modul ini.
    """
    cand = [r for r in (cek_result(m, folder), cek_result("semua", folder)) if r]
    if not cand:
        return S.NOT_RUN
    prefix = f"{m} "
    for r in sorted(cand, key=lambda r: r["_checked_at"], reverse=True):
        reps = [lp for lp in r.get("laporan", []) if lp["judul"].startswith(prefix)]
        if reps:
            gagal = sum(lp["ringkasan"]["GAGAL"] for lp in reps)
            lulus = sum(lp["ringkasan"]["LULUS"] for lp in reps)
            if gagal:
                return S.FAILED
            return S.SUCCESS if lulus else S.SKIPPED
    return S.NOT_RUN
