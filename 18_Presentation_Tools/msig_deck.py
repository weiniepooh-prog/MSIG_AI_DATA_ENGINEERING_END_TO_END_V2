"""msig_deck.py — toolkit bersama untuk enhancement deck M1–M8 (python-pptx).

Tujuan: semua perubahan deck dapat di-*regenerate*. Setiap modul punya skrip
`18_Mx_Presentation/build/build_Mx.py` yang:
  1. membuka baseline `18_Mx_Presentation/build/baseline/<deck>.pptx` (salinan deck sebelum enhancement),
  2. memperbaiki teks/notes slide lama, menyisipkan slide baru dengan helper di file ini,
  3. menyimpan hasil ke nama file deck resmi di `18_Mx_Presentation/`.
Jadi edit manual di PowerPoint TIDAK dipakai sebagai sumber; ubah skrip build lalu jalankan ulang.

Gaya mengikuti tema MSIG yang sudah ada: kanvas 16:9 (13.333 x 7.5 in), Calibri, judul 30 pt warna tema tx2,
label section 11 pt accent2, footer "Source:" 10 pt italic abu-abu, area konten x 0.6–12.7 in, y 1.3–6.55 in.

Konvensi visual node (dipakai di semua diagram, lihat NODE_KINDS + add_legend):
  database (silinder biru) · script (kotak bulat teal) · config (kertas amber) · model (hexagon ungu) ·
  service (kotak hijau, garis tebal) · schedule (predefined-process navy) · human (diamond merah) ·
  file (dokumen abu-abu) · ui (kotak biru garis putus-putus).

Kebutuhan: python-pptx >= 1.0 (`python3 -m pip install python-pptx`). Tidak memakai .venv project.
"""
from __future__ import annotations

import copy
import re
from pathlib import Path
from typing import Iterable, Sequence

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]

C = {
    "navy": "0B1F3A", "ink": "1F2933", "blue": "1F6FB2", "teal": "0E8F8A", "green": "2E8B57",
    "amber": "C98A12", "red": "C0392B", "purple": "6B4FBB", "grey": "5B6B7B", "light": "F7F9FB",
    "lt_blue": "E6F0FA", "lt_teal": "E8F6F5", "lt_amber": "FBF1DD", "lt_purple": "EEEAF8", "lt_green": "EAF5EE",
    "lt_red": "FBE9E7", "lt_grey": "F3F6FA", "white": "FFFFFF", "code_bg": "0F1B2D", "code_fg": "E6EDF3",
    "code_hl": "FFD479", "code_dim": "8FA3B8",
}

# kind -> (shape, fill, line, line_width_pt, dashed, label)
NODE_KINDS = {
    "database": (MSO_SHAPE.CAN, "lt_blue", "blue", 1.5, False, "Database / table"),
    "script": (MSO_SHAPE.ROUNDED_RECTANGLE, "lt_teal", "teal", 1.5, False, "Python script / function"),
    "config": (MSO_SHAPE.FOLDED_CORNER, "lt_amber", "amber", 1.5, False, "Configuration"),
    "model": (MSO_SHAPE.HEXAGON, "lt_purple", "purple", 1.5, False, "AI / ML model"),
    "service": (MSO_SHAPE.RECTANGLE, "lt_green", "green", 3.0, False, "Persistent service"),
    "schedule": (MSO_SHAPE.FLOWCHART_PREDEFINED_PROCESS, "lt_grey", "navy", 1.5, False, "Scheduled task (Airflow)"),
    "human": (MSO_SHAPE.DIAMOND, "lt_red", "red", 1.5, False, "Human decision"),
    "file": (MSO_SHAPE.FLOWCHART_DOCUMENT, "white", "grey", 1.25, False, "File / artifact"),
    "ui": (MSO_SHAPE.ROUNDED_RECTANGLE, "white", "blue", 1.5, True, "User interface"),
}

# label konteks eksekusi (spec §12)
CONTEXT_CHIPS = {
    "TERMINAL / CLI": "navy", "VS CODE": "blue", "DATABASE CLIENT": "teal", "STREAMLIT UI": "red",
    "AIRFLOW UI": "green", "PROMETHEUS UI": "amber", "GRAFANA UI": "purple", "BROWSER": "grey",
}

EVIDENCE_TAGS = {  # spec §10: jangan campur kategori
    "ACTUAL EVIDENCE": "green", "ILLUSTRATIVE EXAMPLE": "amber", "SIMULATED RESULT": "purple",
    "EXPECTED OUTPUT": "blue",
}

X0, CONTENT_W, Y0, Y_MAX = 0.6, 12.1, 1.3, 6.55
MONO = "Menlo"


def rgb(name_or_hex: str) -> RGBColor:
    """Ubah nama warna di C atau hex 'RRGGBB' menjadi RGBColor."""
    return RGBColor.from_string(C.get(name_or_hex, name_or_hex))


# --------------------------------------------------------------------------------------------- deck
class Deck:
    """Pembungkus Presentation dengan helper untuk menyisipkan slide bergaya MSIG.

    Input: path baseline .pptx. Output: file .pptx via save(). Slide baru dibuat dengan layout CONTENT dan
    dipindahkan ke posisi yang diminta; nomor slide memakai placeholder layout sehingga otomatis mengikuti urutan.
    """

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.prs = Presentation(str(self.path))
        self.layouts = {l.name: l for l in self.prs.slide_layouts}
        # elemen placeholder nomor slide (berisi field slidenum) dari slide baseline, untuk disalin ke slide baru
        self._sldnum = next((copy.deepcopy(sh._element) for sl in self.prs.slides for sh in sl.shapes
                             if sh.is_placeholder and sh.placeholder_format.type == 13), None)

    # ---- posisi & pencarian
    @property
    def slides(self):
        return list(self.prs.slides)

    def index_of(self, title_startswith: str) -> int:
        """Kembalikan index (0-based) slide pertama yang judulnya diawali teks tsb; ValueError bila tak ada."""
        for i, s in enumerate(self.prs.slides):
            if slide_title(s).strip().startswith(title_startswith):
                return i
        raise ValueError(f"slide dengan judul '{title_startswith}…' tidak ditemukan")

    def find(self, title_startswith: str):
        """Kembalikan objek slide yang judulnya diawali teks tsb."""
        return self.slides[self.index_of(title_startswith)]

    def move(self, slide, new_index: int) -> None:
        """Pindahkan slide ke posisi new_index (0-based) dengan mengurutkan ulang sldIdLst."""
        lst = self.prs.slides._sldIdLst
        ids = list(lst)
        for el in ids:
            if self.prs.slides.part.related_part(el.get(qn("r:id"))) is slide.part:
                lst.remove(el)
                lst.insert(new_index, el)
                return
        raise ValueError("slide tidak ditemukan di deck")

    def delete(self, slide) -> None:
        """Hapus slide dari urutan deck (hanya untuk slide yang benar-benar digantikan)."""
        lst = self.prs.slides._sldIdLst
        for el in list(lst):
            if self.prs.slides.part.related_part(el.get(qn("r:id"))) is slide.part:
                self.prs.part.drop_rel(el.get(qn("r:id")))
                lst.remove(el)
                # cegah nama part ganda (slideN.xml) saat slide baru ditambahkan setelah delete
                self.prs.part.rename_slide_parts([e.get(qn("r:id")) for e in lst])
                return

    # ---- pembuatan slide
    def new_slide(self, title: str, section: str, *, source: str | None = None, at: int | None = None,
                  after: str | None = None, title_size: int = 30):
        """Buat slide CONTENT baru.

        title  : headline satu pesan utama (≤ ~70 karakter agar muat satu baris pada 30 pt).
        section: label kecil di atas judul, mis. 'E. WATERMARK'.
        source : teks footer 'Source: …' (file project / referensi). None = tanpa footer.
        at     : index tujuan (0-based); after: sisipkan setelah slide yang judulnya diawali teks ini.
        """
        s = self.prs.slides.add_slide(self.layouts["CONTENT"])
        tph = [ph for ph in s.placeholders if ph.placeholder_format.type == 1][0]
        tph.text_frame.text = title
        r = tph.text_frame.paragraphs[0].runs[0]
        r.font.size, r.font.bold = Pt(title_size), True
        _scheme_color(r, "tx2")
        if self._sldnum is not None and not any(sh.is_placeholder and sh.placeholder_format.type == 13
                                                for sh in s.shapes):
            s.shapes._spTree.append(copy.deepcopy(self._sldnum))  # nomor slide otomatis (field slidenum)
        add_text(s, X0, 0.2, 9.0, 0.28, section.upper(), size=11, bold=True, scheme="accent2", spacing=100)
        if source:
            add_text(s, X0, 6.68, CONTENT_W, 0.32, f"Source: {source}", size=10, italic=True, color="grey")
        if after is not None:
            at = self.index_of(after) + 1
        if at is not None:
            self.move(s, at)
        return s

    def save(self, path: str | Path) -> Path:
        """Simpan deck ke path dan kembalikan Path-nya."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.prs.save(str(path))
        return path


# --------------------------------------------------------------------------------------------- teks
def _scheme_color(run, scheme: str) -> None:
    rPr = run._r.get_or_add_rPr()
    for el in rPr.findall(qn("a:solidFill")):
        rPr.remove(el)
    sf = etree.SubElement(rPr, qn("a:solidFill"))
    etree.SubElement(sf, qn("a:schemeClr"), val=scheme)
    # solidFill harus sebelum latin/ea/cs agar XML valid
    for tag in ("a:latin", "a:ea", "a:cs"):
        for el in rPr.findall(qn(tag)):
            rPr.remove(el)
            rPr.append(el)


def _fmt_run(run, *, size=None, bold=None, italic=None, color=None, scheme=None, font=None, spacing=None):
    f = run.font
    if size:
        f.size = Pt(size)
    if bold is not None:
        f.bold = bold
    if italic is not None:
        f.italic = italic
    if font:
        f.name = font
    if scheme:
        _scheme_color(run, scheme)
    elif color:
        f.color.rgb = rgb(color)
    if spacing:
        run._r.get_or_add_rPr().set("spc", str(spacing))


def _parse_rich(text: str):
    """Markup ringan: **tebal**, `kode`. Kembalikan list (teks, bold, code)."""
    out = []
    for part in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", text):
        if not part:
            continue
        if part.startswith("**"):
            out.append((part[2:-2], True, False))
        elif part.startswith("`"):
            out.append((part[1:-1], False, True))
        else:
            out.append((part, False, False))
    return out


def add_text(slide, x, y, w, h, text: str | Sequence[str], *, size=20, bold=False, italic=False, color="ink",
             scheme=None, fill=None, line=None, align="l", anchor="t", bullets=False, spacing=None,
             font=None, rounded=False, inset=0.0, para_space=4, line_spacing=None):
    """Tambah text box. `text` boleh string (baris dipisah '\\n') atau list baris.

    Markup per baris: **tebal**, `kode` (Menlo). bullets=True menambah '•'. Ukuran dalam pt; posisi dalam inch.
    Kembalikan shape-nya.
    """
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    if fill or line or rounded:
        sh = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
        if rounded:
            sh.adjustments[0] = 0.08
        if fill:
            sh.fill.solid()
            sh.fill.fore_color.rgb = rgb(fill)
        else:
            sh.fill.background()
        if line:
            sh.line.color.rgb = rgb(line)
            sh.line.width = Pt(1.25)
        else:
            sh.line.fill.background()
        sh.shadow.inherit = False
    else:
        sh = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = sh.text_frame
    tf.word_wrap = True
    ins = Inches(inset if inset else (0.12 if (fill or line) else 0))
    tf.margin_left = tf.margin_right = ins
    tf.margin_top = tf.margin_bottom = Inches(inset if inset else (0.06 if (fill or line) else 0))
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    lines = text.split("\n") if isinstance(text, str) else list(text)
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        p.space_after = Pt(para_space)
        if line_spacing:
            p.line_spacing = line_spacing
        segs = _parse_rich(ln)
        if bullets and ln.strip():
            segs = [("•  ", False, False)] + segs
        if not segs:
            segs = [("", False, False)]
        for seg, b, code in segs:
            r = p.add_run()
            r.text = seg
            _fmt_run(r, size=size, bold=bold or b, italic=italic, color=color, scheme=scheme,
                     font=MONO if code else font, spacing=spacing)
    return sh


def add_card(slide, x, y, w, h, title: str, body: str | Sequence[str], *, accent="blue", fill="light",
             title_size=18, body_size=16, bullets=False):
    """Kartu: header berwarna + isi. Dipakai untuk konsep, perbandingan, input/output."""
    add_text(slide, x, y, w, h, "", fill=fill, rounded=True)
    add_text(slide, x, y, w, 0.5, title, size=title_size, bold=True, color="white", fill=accent, anchor="m",
             rounded=True)
    return add_text(slide, x + 0.15, y + 0.6, w - 0.3, h - 0.7, body, size=body_size, bullets=bullets)


def add_callout(slide, text: str, *, y=5.85, h=0.65, fill="navy", color="white", size=18, x=X0, w=CONTENT_W):
    """Kotak pesan kunci di bawah slide (gaya 'takeaway bar' deck lama)."""
    return add_text(slide, x, y, w, h, text, size=size, bold=True, color=color, fill=fill, align="c",
                    anchor="m", rounded=True)


def add_chip(slide, x, y, label: str, *, color=None, w=None, size=12):
    """Chip label kecil, mis. konteks eksekusi 'TERMINAL / CLI' atau tag evidence 'ACTUAL EVIDENCE'."""
    color = color or CONTEXT_CHIPS.get(label) or EVIDENCE_TAGS.get(label) or "grey"
    w = w or max(1.2, 0.11 * len(label) + 0.35)
    return add_text(slide, x, y, w, 0.32, label, size=size, bold=True, color="white", fill=color, align="c",
                    anchor="m", rounded=True, inset=0.04)


# --------------------------------------------------------------------------------------------- kode
def add_code(slide, x, y, w, h, code: str, *, highlight: Iterable[int] = (), size=16, header: str | None = None,
             first_line: int | None = None):
    """Blok kode gelap. highlight = nomor baris (1-based, relatif terhadap blok) yang disorot kuning tebal
    dengan penanda '▶'; baris lain diredupkan bila ada highlight. header mis. 'msig_de/etl.py · extract()'.
    first_line: bila diisi, tampilkan nomor baris asli file di kiri.
    """
    hl = set(highlight)
    lines0 = code.rstrip("\n").split("\n")
    gutter = (5 if first_line else 0) + (2 if (hl or first_line) else 0)
    max_chars = int((w - 0.24) * 72 / (size * 0.6))
    too_long = [ln for ln in lines0 if len(ln) + gutter > max_chars]
    if too_long:  # kode yang terbungkus sulit dibaca → potong/sederhanakan snippet atau perlebar box
        raise ValueError(f"baris kode > {max_chars - gutter} karakter untuk w={w}in @ {size}pt: {too_long[0]!r}")
    top = y
    if header:
        add_text(slide, x, y, w, 0.38, header, size=12, bold=True, color="white", fill="navy", anchor="m",
                 font=MONO, inset=0.08)
        top = y + 0.38
    sh = add_text(slide, x, top, w, h - (top - y), "", fill="code_bg", inset=0.12)
    tf = sh.text_frame
    lines = code.rstrip("\n").split("\n")
    for i, ln in enumerate(lines, 1):
        p = tf.paragraphs[0] if i == 1 else tf.add_paragraph()
        p.space_after = Pt(0)
        mark = "▶ " if i in hl else "  "
        num = f"{first_line + i - 1:>4} " if first_line else ""
        r = p.add_run()
        r.text = f"{num}{mark}{ln}" if hl or first_line else ln
        col = "code_hl" if i in hl else ("code_dim" if hl else "code_fg")
        _fmt_run(r, size=size, bold=i in hl, color=col, font=MONO)
    return sh


# --------------------------------------------------------------------------------------------- tabel
def add_table(slide, x, y, w, rows: Sequence[Sequence[str]], *, col_w: Sequence[float] | None = None,
              size=16, header_fill="navy", row_h=0.42, zebra=True, highlight_rows: Iterable[int] = (),
              highlight_fill="lt_amber", header_size=None):
    """Tabel sederhana; rows[0] = header. highlight_rows = index baris data (1-based) yang disorot."""
    nr, nc = len(rows), len(rows[0])
    gs = slide.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(row_h * nr))
    tbl = gs.table
    col_w = col_w or [w / nc] * nc
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Inches(cw)
    hls = set(highlight_rows)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(row_h)
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            cell.margin_left = cell.margin_right = Inches(0.08)
            cell.margin_top = cell.margin_bottom = Inches(0.03)
            tf = cell.text_frame
            tf.word_wrap = True
            tf.paragraphs[0].text = ""
            for k, (seg, b, code) in enumerate(_parse_rich(str(val)) or [("", False, False)]):
                r = tf.paragraphs[0].add_run()
                r.text = seg
                _fmt_run(r, size=(header_size or size) if i == 0 else size, bold=(i == 0) or b,
                         color="white" if i == 0 else "ink", font=MONO if code else None)
            cell.fill.solid()
            if i == 0:
                cell.fill.fore_color.rgb = rgb(header_fill)
            elif i in hls:
                cell.fill.fore_color.rgb = rgb(highlight_fill)
            else:
                cell.fill.fore_color.rgb = rgb("lt_grey" if (zebra and i % 2 == 0) else "white")
    return gs


# --------------------------------------------------------------------------------------------- diagram
def add_node(slide, x, y, w, h, kind: str, label: str, sub: str | None = None, *, size=15, sub_size=12):
    """Node diagram dengan bentuk/warna sesuai NODE_KINDS. sub = file/function penanggung jawab (Menlo)."""
    shp, fill, line, lw, dashed, _ = NODE_KINDS[kind]
    sh = slide.shapes.add_shape(shp, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = rgb(fill)
    sh.line.color.rgb = rgb(line)
    sh.line.width = Pt(lw)
    if dashed:
        ln = sh.line._get_or_add_ln()
        etree.SubElement(ln, qn("a:prstDash"), val="dash")
    sh.shadow.inherit = False
    tf = sh.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.06)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    _fmt_run(r, size=size, bold=True, color="ink")
    if sub:
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        r2 = p2.add_run()
        r2.text = sub
        _fmt_run(r2, size=sub_size, color="grey", font=MONO)
    return sh


def add_arrow(slide, x1, y1, x2, y2, *, color="grey", width=2.0, label: str | None = None, label_size=12,
              dashed=False):
    """Panah lurus dari (x1,y1) ke (x2,y2) inch, dengan label opsional di tengah."""
    cn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    cn.line.color.rgb = rgb(color)
    cn.line.width = Pt(width)
    ln = cn.line._get_or_add_ln()
    if dashed:
        etree.SubElement(ln, qn("a:prstDash"), val="dash")
    etree.SubElement(ln, qn("a:tailEnd"), type="triangle", w="med", len="med")
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        add_text(slide, mx - 0.9, my - 0.34, 1.8, 0.3, label, size=label_size, italic=True, color="grey",
                 align="c")
    return cn


def connect(slide, a, b, **kw):
    """Panah dari sisi kanan shape a ke sisi kiri shape b (atau bawah→atas bila b di bawah a)."""
    ax, ay, aw, ah = (Emu(v).inches for v in (a.left, a.top, a.width, a.height))
    bx, by, bw, bh = (Emu(v).inches for v in (b.left, b.top, b.width, b.height))
    if bx >= ax + aw - 0.01:
        return add_arrow(slide, ax + aw, ay + ah / 2, bx, by + bh / 2, **kw)
    if by >= ay + ah - 0.01:
        return add_arrow(slide, ax + aw / 2, ay + ah, bx + bw / 2, by, **kw)
    if bx + bw <= ax + 0.01:
        return add_arrow(slide, ax, ay + ah / 2, bx + bw, by + bh / 2, **kw)
    return add_arrow(slide, ax + aw / 2, ay, bx + bw / 2, by + bh, **kw)


def add_flow(slide, nodes: Sequence[tuple], *, y=2.2, h=1.25, x0=X0, total_w=CONTENT_W, gap=0.45,
             labels: Sequence[str | None] | None = None, size=15, sub_size=12):
    """Alur horizontal Input → Process → Output. nodes = [(kind, label, sub), ...]. labels = teks di panah.
    Kembalikan list shape node."""
    n = len(nodes)
    w = (total_w - gap * (n - 1)) / n
    shapes = []
    for i, nd in enumerate(nodes):
        kind, label, sub = (list(nd) + [None])[:3]
        shapes.append(add_node(slide, x0 + i * (w + gap), y, w, h, kind, label, sub, size=size, sub_size=sub_size))
    for i in range(n - 1):
        connect(slide, shapes[i], shapes[i + 1], label=(labels[i] if labels and i < len(labels) else None))
    return shapes


def add_legend(slide, kinds: Sequence[str], *, y=6.25, x=X0, size=11):
    """Legenda bentuk node (spec §8: bedakan database/script/config/model/service/schedule/human)."""
    cx, cy = x, y
    for k in kinds:
        lbl = NODE_KINDS[k][5]
        lw = 0.075 * len(lbl) * size / 11 + 0.15
        if cx + 0.38 + lw > X0 + CONTENT_W:  # bungkus ke baris berikutnya
            cx, cy = x, cy + 0.32
        add_node(slide, cx, cy, 0.32, 0.26, k, "", size=6)
        add_text(slide, cx + 0.38, cy, lw, 0.26, lbl, size=size, color="grey", anchor="m")
        cx += 0.38 + lw + 0.25


# --------------------------------------------------------------------------------------------- pola slide
def demo_slide(deck: Deck, title: str, section: str, *, objective: str, prerequisite: str,
               steps: Sequence[tuple[str, str, str]], source: str | None = None, at=None, after=None,
               size=18):
    """Slide demo terstruktur (spec §11). steps = [(label_langkah, CONTEXT_CHIP, instruksi)], mis.
    ('Step 3 — Execute', 'TERMINAL / CLI', '`.venv/bin/python -m msig_de.pipeline run --mode INCREMENTAL`').
    Maks 7 langkah; bila lebih, pecah menjadi dua slide.
    """
    s = deck.new_slide(title, section, source=source, at=at, after=after)
    add_text(s, X0, 1.3, 6.0, 0.62, f"**Demo objective:** {objective}", size=16, fill="lt_blue", rounded=True,
             anchor="m")
    add_text(s, 6.75, 1.3, 5.95, 0.62, f"**Prerequisite:** {prerequisite}", size=16, fill="lt_amber",
             rounded=True, anchor="m")
    top, row = 2.05, min(0.62, (Y_MAX - 2.05) / max(1, len(steps)))
    for i, (lab, chip, instr) in enumerate(steps):
        yy = top + i * row
        add_text(s, X0, yy, 2.15, row - 0.06, lab, size=size, bold=True, color="white", fill="teal", anchor="m",
                 rounded=True, inset=0.06)
        add_chip(s, 2.85, yy + (row - 0.38) / 2, chip, w=1.95, size=11)
        add_text(s, 4.9, yy, 7.8, row - 0.06, instr, size=size, anchor="m", fill="light", inset=0.08)
    return s


def knowledge_check_slide(deck: Deck, title: str, section: str, questions: Sequence[str], *, at=None,
                          after=None, note="Answers and discussion: see the module Trainer Teaching Guide (trainer only)."):
    """Slide knowledge check — HANYA pertanyaan. Jawaban ditaruh di *Trainer*.md (tidak ikut paket peserta),
    karena .pptx termasuk speaker notes ikut dibagikan ke peserta."""
    s = deck.new_slide(title, section, at=at, after=after)
    for i, q in enumerate(questions[:6]):
        yy = 1.35 + i * 0.82
        add_text(s, X0, yy, 0.62, 0.66, f"Q{i + 1}", size=20, bold=True, color="white", fill="purple",
                 align="c", anchor="m", rounded=True)
        add_text(s, 1.35, yy, 11.35, 0.66, q, size=19, anchor="m", fill="light", inset=0.1)
    add_text(s, X0, 6.32, CONTENT_W, 0.3, note, size=12, italic=True, color="grey")
    return s


# --------------------------------------------------------------------------------------------- notes & teks lama
def set_notes(slide, text: str) -> None:
    """Ganti speaker notes slide. Notes ikut paket peserta → jangan taruh kunci jawaban di sini."""
    slide.notes_slide.notes_text_frame.text = text.strip()


def slide_title(slide) -> str:
    """Judul slide (placeholder title), '' bila tidak ada."""
    for ph in slide.placeholders:
        if ph.placeholder_format.type in (1, 3):
            return ph.text_frame.text
    return ""


def replace_in_slide(slide, old: str, new: str, *, count_required: int | None = None) -> int:
    """Ganti teks per paragraf (termasuk sel tabel), mempertahankan format run pertama paragraf.

    Mengembalikan jumlah paragraf yang berubah; bila count_required diisi dan tidak cocok → AssertionError,
    supaya skrip build gagal keras ketika baseline berubah (tidak diam-diam melewatkan koreksi).
    """
    n = 0
    for p in _all_paragraphs(slide):
        full = "".join(r.text for r in p.runs)
        if old in full:
            new_full = full.replace(old, new)
            runs = p.runs
            runs[0].text = new_full
            for r in runs[1:]:
                r._r.getparent().remove(r._r)
            n += 1
    if count_required is not None:
        assert n == count_required, f"replace '{old[:40]}' di slide '{slide_title(slide)[:40]}': {n} ≠ {count_required}"
    return n


def _all_paragraphs(slide):
    for sh in slide.shapes:
        yield from _shape_paragraphs(sh)


def _shape_paragraphs(sh):
    if sh.shape_type == 6:  # group
        for s in sh.shapes:
            yield from _shape_paragraphs(s)
    if sh.has_text_frame:
        yield from sh.text_frame.paragraphs
    if getattr(sh, "has_table", False) and sh.has_table:
        for row in sh.table.rows:
            for cell in row.cells:
                yield from cell.text_frame.paragraphs


def slide_text(slide) -> str:
    """Semua teks slide (untuk pencarian/QA)."""
    return "\n".join("".join(r.text for r in p.runs) for p in _all_paragraphs(slide))


def bump_min_font(slide, min_pt: float, *, skip_footer=True) -> int:
    """Naikkan run yang < min_pt menjadi min_pt (kecuali footer 'Source:' dan nomor slide). Hati-hati: bisa
    menyebabkan overflow → wajib render & cek visual. Kembalikan jumlah run yang diubah."""
    n = 0
    for sh in slide.shapes:
        if skip_footer and sh.has_text_frame and sh.text_frame.text.startswith("Source:"):
            continue
        for p in _shape_paragraphs(sh):
            for r in p.runs:
                if r.font.size is not None and r.font.size.pt < min_pt:
                    r.font.size = Pt(min_pt)
                    n += 1
    return n
