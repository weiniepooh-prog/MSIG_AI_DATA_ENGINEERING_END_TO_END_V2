"""lint_deck.py — pemeriksaan statis deck .pptx (pelengkap visual QA, BUKAN pengganti).

Memeriksa per slide: shape keluar kanvas, perkiraan text overflow, run < ukuran minimum, slide tanpa judul,
speaker notes kosong, notes yang mengandung pola kunci jawaban, dan path file project yang tidak ada.

Pemakaian (repo root):
    python3 18_Presentation_Tools/lint_deck.py 18_M3_Presentation/M3_Data_Quality_and_Anomaly_Detection_MSIG.pptx \
        [--min-body 14] [--json out.json]
Exit 1 bila ada ERROR. Perkiraan overflow bersifat heuristik → tetap wajib render (render_deck.py) dan cek PNG.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

from pptx import Presentation
from pptx.util import Emu

ROOT = Path(__file__).resolve().parents[1]
PATH_RE = re.compile(r"(?<![\w/.])((?:msig_de|0\d_[A-Za-z_]+|1\d_[A-Za-z_]+|12_Application|17_Praktikum)"
                     r"/[\w./-]+\.(?:py|sql|yaml|yml|md|json|sh|toml))")
ANSWER_RE = re.compile(r"(?i)kunci jawaban:|jawaban benar:|answer key:|solusi lengkap:")


def _paras(sh):
    if sh.shape_type == 6:
        for s in sh.shapes:
            yield from _paras(s)
        return
    if sh.has_text_frame:
        yield sh, sh.text_frame
    if getattr(sh, "has_table", False) and sh.has_table:
        for row in sh.table.rows:
            for cell in row.cells:
                yield sh, cell.text_frame


def est_overflow(sh) -> float:
    """Rasio tinggi teks perkiraan / tinggi box (>1.05 → kemungkinan overflow). Lebar karakter ≈ 0.5 × size."""
    if not sh.has_text_frame or not sh.text_frame.text.strip() or sh.height == 0:
        return 0.0
    if sh.is_placeholder and sh.placeholder_format.type == 13:  # nomor slide
        return 0.0
    tf = sh.text_frame
    w_pt = Emu(sh.width - (tf.margin_left or 0) - (tf.margin_right or 0)).pt
    h_pt = Emu(sh.height - (tf.margin_top or 0) - (tf.margin_bottom or 0)).pt
    if w_pt <= 0 or h_pt <= 0:
        return 0.0
    total = 0.0
    for p in tf.paragraphs:
        txt = "".join(r.text for r in p.runs)
        size = max([r.font.size.pt for r in p.runs if r.font.size] or [18])
        mono = any((r.font.name or "").lower() in ("menlo", "consolas", "courier new") for r in p.runs)
        cw = size * (0.6 if mono else 0.47)
        lines = max(1, math.ceil(len(txt) * cw / w_pt)) if (tf.word_wrap is not False) else 1
        total += lines * size * 1.2
    return total / h_pt


def lint(path: Path, min_body: float) -> list[dict]:
    """Kembalikan list temuan {slide, level, msg}."""
    prs = Presentation(str(path))
    W, H = prs.slide_width, prs.slide_height
    out = []
    for i, s in enumerate(prs.slides, 1):
        def add(level, msg):
            out.append({"slide": i, "level": level, "msg": msg})
        title = next((ph.text_frame.text for ph in s.placeholders if ph.placeholder_format.type in (1, 3)), "")
        if not title.strip():
            add("WARN", "slide tanpa judul")
        notes = s.notes_slide.notes_text_frame.text if s.has_notes_slide else ""
        if len(notes.strip()) < 40:
            add("WARN", "speaker notes kosong/terlalu pendek")
        if ANSWER_RE.search(notes):
            add("ERROR", "notes tampak berisi kunci jawaban (notes ikut paket peserta)")
        small = set()
        for sh in s.shapes:
            if sh.left is not None and (sh.left < 0 or sh.top < 0 or sh.left + sh.width > W + 9525
                                        or sh.top + sh.height > H + 9525):
                add("ERROR", f"shape '{sh.name}' keluar kanvas")
            r = est_overflow(sh) if sh.has_text_frame else 0
            if r > 1.15:
                add("WARN", f"kemungkinan overflow ({r:.2f}×) '{sh.text_frame.text[:40]!r}'")
            for _, tf in _paras(sh):
                if tf.text.startswith("Source:"):
                    continue
                for p in tf.paragraphs:
                    for run in p.runs:
                        if run.font.size and run.font.size.pt < min_body and run.text.strip():
                            small.add(run.font.size.pt)
        if small:
            add("INFO", f"run < {min_body} pt: {sorted(small)}")
        alltext = "\n".join(tf.text for sh in s.shapes for _, tf in _paras(sh)) + "\n" + notes
        for m in set(PATH_RE.findall(alltext)):
            if not (ROOT / m).exists():
                add("ERROR", f"path tidak ada di repo: {m}")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pptx", nargs="+")
    ap.add_argument("--min-body", type=float, default=14)
    ap.add_argument("--json")
    a = ap.parse_args()
    allf, rc = {}, 0
    for f in a.pptx:
        res = lint(Path(f), a.min_body)
        allf[f] = res
        n = {lv: sum(r["level"] == lv for r in res) for lv in ("ERROR", "WARN", "INFO")}
        print(f"== {f}: {n}")
        for r in res:
            if r["level"] != "INFO":
                print(f"  slide {r['slide']:>2} {r['level']}: {r['msg']}")
        rc |= n["ERROR"] > 0
    if a.json:
        Path(a.json).write_text(json.dumps(allf, indent=1, ensure_ascii=False))
    return int(rc)


if __name__ == "__main__":
    sys.exit(main())
