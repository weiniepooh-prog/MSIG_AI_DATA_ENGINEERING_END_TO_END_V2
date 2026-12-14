"""translate_deck.py — buat versi Bahasa Indonesia (`<deck>_ID.pptx`) dari deck English hasil build.

Prinsip: layout, shape, urutan, dan nomor slide IDENTIK dengan versi English; hanya teks paragraf yang diganti
memakai kamus `18_Mx_Presentation/build/id_translations.json` ({teks English: teks Indonesia}). Speaker notes tidak
diubah (sudah Bahasa Indonesia). Paragraf kode (semua run berfont monospace), angka, path, dan teks tanpa huruf
tidak diterjemahkan.

Format paragraf direpresentasikan dengan markup ringan agar bold/kode tetap terjaga:
  **teks tebal**  dan  `teks kode`  (run Menlo/Consolas). Terjemahan HARUS mempertahankan markup yang sama
  (boleh dipindah posisinya), dan istilah teknis/nama file/function/tabel/perintah tetap English.

Pemakaian (repo root, python3 sistem):
  # 1) ekstrak/perbarui kamus (entri baru bernilai null; entri lama dipertahankan; entri yang tak dipakai dibuang
  #    ke bagian "_unused" agar terlihat)
  python3 18_Presentation_Tools/translate_deck.py extract 18_M3_Presentation/<deck>.pptx 18_M3_Presentation/build/id_translations.json
  # 2) isi semua nilai null di JSON (Bahasa Indonesia profesional), lalu terapkan
  python3 18_Presentation_Tools/translate_deck.py apply 18_M3_Presentation/<deck>.pptx 18_M3_Presentation/build/id_translations.json \
      18_M3_Presentation/<deck>_ID.pptx
`apply` gagal (exit 1) bila ada paragraf yang belum diterjemahkan, kecuali --allow-missing.
Dari build_Mx.py panggil `build_id(english_path, json_path, id_path)`.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from pptx import Presentation

META_KEYS = {"_readme", "_unused"}  # kunci metadata JSON (bukan teks slide)
MONO = {"menlo", "consolas", "courier new", "monaco", "source code pro"}
SKIP_RE = re.compile(r"^[\s\d.,:;%/×x+\-–—→←↑↓|()#*'\"<>=_\[\]{}≥≤±·•▶]*$")


def _is_mono(run) -> bool:
    return (run.font.name or "").lower() in MONO


def _paragraphs(prs):
    """Yield (slide_no, paragraph) untuk semua text frame & sel tabel (termasuk group), tanpa notes."""
    def walk(shapes):
        for sh in shapes:
            if sh.shape_type == 6:
                yield from walk(sh.shapes)
                continue
            if sh.has_text_frame:
                yield from sh.text_frame.paragraphs
            if getattr(sh, "has_table", False) and sh.has_table:
                for row in sh.table.rows:
                    for cell in row.cells:
                        yield from cell.text_frame.paragraphs
    for i, s in enumerate(prs.slides, 1):
        for p in walk(s.shapes):
            yield i, p


def encode(p) -> str | None:
    """Paragraf → string bermarkup, atau None bila tidak perlu diterjemahkan."""
    runs = [r for r in p.runs if r.text]
    if not runs:
        return None
    if all(_is_mono(r) for r in runs):
        return None  # blok kode / perintah
    text = "".join(r.text for r in runs)
    if SKIP_RE.match(text) or not re.search(r"[A-Za-z]{2,}", text):
        return None
    out = []
    for r in runs:
        t = r.text
        if _is_mono(r):
            out.append(f"`{t}`")
        elif r.font.bold and not all(x.font.bold for x in runs):
            out.append(f"**{t}**")
        else:
            out.append(t)
    s = "".join(out)
    s = s.replace("****", "").replace("``", "")
    return s


def _segments(s: str):
    for part in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", s):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            yield part[2:-2], "bold"
        elif part.startswith("`") and part.endswith("`"):
            yield part[1:-1], "code"
        else:
            yield part, "plain"


def apply_to_paragraph(p, translated: str) -> None:
    """Tulis ulang run paragraf: format run non-kode pertama sebagai basis; segmen bold/kode diberi format sesuai."""
    runs = [r for r in p.runs]
    base = next((r for r in runs if r.text and not _is_mono(r)), runs[0])
    code_src = next((r for r in runs if _is_mono(r)), None)
    all_bold = all(r.font.bold for r in runs if r.text and not _is_mono(r))
    base_xml = base._r
    parent = base_xml.getparent()
    anchor = runs[0]._r
    import copy as _copy
    new = []
    for text, kind in _segments(translated):
        src = code_src if (kind == "code" and code_src is not None) else base
        el = _copy.deepcopy(src._r)
        new.append((el, text, kind))
    for el, text, kind in new:
        anchor.addprevious(el)
    for r in runs:
        r._r.getparent().remove(r._r)
    from pptx.text.text import _Run
    for el, text, kind in new:
        run = _Run(el, p)
        run.text = text
        if kind == "code":
            if code_src is None:
                run.font.name = "Menlo"
        elif kind == "bold":
            run.font.bold = True
        else:
            run.font.bold = True if all_bold else (base.font.bold if base.font.bold is not None else None)
            if not all_bold and base.font.bold:
                run.font.bold = False


def extract(deck: Path, js: Path) -> dict:
    """Kumpulkan teks unik deck ke JSON (pertahankan terjemahan lama)."""
    prs = Presentation(str(deck))
    old = json.loads(js.read_text(encoding="utf-8")) if js.exists() else {}
    unused_old = old.pop("_unused", {}) if isinstance(old.get("_unused"), dict) else {}
    pool = {**unused_old, **{k: v for k, v in old.items() if k not in META_KEYS}}
    found = []
    for _, p in _paragraphs(prs):
        e = encode(p)
        if e and e not in found:
            found.append(e)
    data = {"_readme": "Kamus terjemahan EN→ID untuk translate_deck.py. Isi nilai null. Pertahankan markup **…** "
                       "dan `…`; istilah teknis, nama file/function/tabel/perintah tetap English."}
    for k in found:
        data[k] = pool.get(k)
    unused = {k: v for k, v in pool.items() if k not in data and v}
    if unused:
        data["_unused"] = unused
    js.parent.mkdir(parents=True, exist_ok=True)
    js.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    missing = sum(1 for k in found if not data[k])
    print(f"{len(found)} paragraf unik; {missing} belum diterjemahkan → {js}")
    return data


def build_id(deck: str | Path, js: str | Path, out: str | Path, allow_missing: bool = False) -> int:
    """Terapkan kamus ke deck English dan simpan versi ID. Kembalikan jumlah paragraf yang belum diterjemahkan."""
    deck, js, out = Path(deck), Path(js), Path(out)
    tr = {k: v for k, v in json.loads(js.read_text(encoding="utf-8")).items() if k not in META_KEYS}
    prs = Presentation(str(deck))
    missing = {}
    for sno, p in _paragraphs(prs):
        e = encode(p)
        if not e:
            continue
        t = tr.get(e)
        if not t:
            missing.setdefault(e, sno)
            continue
        if t != e:
            apply_to_paragraph(p, t)
    if missing and not allow_missing:
        for e, sno in list(missing.items())[:15]:
            print(f"  belum diterjemahkan (slide {sno}): {e[:90]!r}")
        raise SystemExit(f"{len(missing)} paragraf belum diterjemahkan — jalankan `extract` lalu isi {js}")
    prs.save(str(out))
    print(f"ID deck → {out} ({len(missing)} paragraf belum diterjemahkan)")
    return len(missing)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("extract")
    e.add_argument("deck")
    e.add_argument("json")
    a_ = sub.add_parser("apply")
    a_.add_argument("deck")
    a_.add_argument("json")
    a_.add_argument("out")
    a_.add_argument("--allow-missing", action="store_true")
    a = ap.parse_args()
    if a.cmd == "extract":
        extract(Path(a.deck), Path(a.json))
    else:
        build_id(a.deck, a.json, a.out, a.allow_missing)
    return 0


if __name__ == "__main__":
    sys.exit(main())
