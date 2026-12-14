"""gen_docs_M5.py — sinkronkan bagian per-slide di M5_Slide_Storyboard.md dan M5_Trainer_Teaching_Guide.md (§11)
dengan deck English hasil build_M5.py (judul, section, footer Source, speaker notes).

Pemakaian (repo root): python3 18_M5_Presentation/build/gen_docs_M5.py
- Storyboard: header + tabel ringkas + satu blok per slide ditulis ulang seluruhnya.
- Trainer guide: hanya bagian '## 11.' sampai akhir file yang ditulis ulang; §1–§10 dipertahankan (diedit manual).
Tidak menulis jawaban knowledge check ke Storyboard (jawaban hanya di Trainer Guide §9).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from pptx import Presentation

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "18_Presentation_Tools"))
from msig_deck import slide_title  # noqa: E402

DIR = ROOT / "18_M5_Presentation"
DECK = DIR / "M5_AI_in_Data_Pipeline_and_Workflow_MSIG.pptx"
FIELDS = ["TUJUAN", "PEMBUKA", "PENJELASAN", "CONTOH", "TANYA PESERTA", "MISKONSEPSI", "TRANSISI", "DURASI"]


def parse_notes(text: str) -> dict:
    """Pecah speaker notes berformat 'LABEL: isi' menjadi dict per label."""
    out, pat = {}, re.compile(r"^(%s): " % "|".join(map(re.escape, FIELDS)), re.M)
    parts = pat.split(text)
    for i in range(1, len(parts) - 1, 2):
        out[parts[i]] = parts[i + 1].strip()
    return out


def slide_info(prs):
    """Kumpulkan judul, section, source, isi demo, dan notes per slide."""
    rows = []
    for i, s in enumerate(prs.slides, 1):
        title = slide_title(s).replace("\n", " ")
        section, source, texts = "", "", []
        for sh in s.shapes:
            if not sh.has_text_frame:
                continue
            t = sh.text_frame.text.strip()
            if not t:
                continue
            if t.startswith("Source:"):
                source = t[len("Source:"):].strip()
            elif sh.top is not None and sh.top < 914400 * 0.45 and t.isupper() is True and not section:
                section = t
            texts.append(t)
        notes = parse_notes(s.notes_slide.notes_text_frame.text) if s.has_notes_slide else {}
        rows.append(dict(no=i, title=title, section=section or ("INTRODUCTION" if i == 1 else ""),
                         source=source, notes=notes, texts=texts))
    return rows


def status(r) -> str:
    """Status ajar: OPTIONAL_REFERENCE untuk referensi, OPTIONAL untuk Demo 3, selain itu CORE."""
    if r["title"] == "References":
        return "OPTIONAL_REFERENCE"
    if r["title"].startswith("Demo 3"):
        return "OPTIONAL"
    return "CORE"


def minutes(r) -> str:
    d = r["notes"].get("DURASI", "—")
    return d.replace(" menit", "").strip()


def demo_lines(r) -> tuple[str, str]:
    """Untuk slide demo/praktik: ringkasan langkah dan output yang diharapkan dari teks slide."""
    if r["title"].startswith("Demo"):
        steps = [t for t in r["texts"] if re.match(r"^\d ", t)]
        return ("Langkah 1–7 di slide (" + " · ".join(steps) + ")" if steps else "lihat slide",
                "lihat baris '5 Validate' dan '6 Interpret' di slide; checker `python 17_Praktikum/cek.py M5`")
    if r["title"].startswith("Guided practice"):
        return ("tabel 0–15 menit di slide (perintah dari LAB.md)", "kolom 'Look for' di slide")
    return ("—", "—")


def storyboard(rows) -> str:
    total = 0.0
    for r in rows:
        m = re.match(r"([\d,]+)", minutes(r))
        if m and status(r) == "CORE":
            total += float(m.group(1).replace(",", "."))
    head = f"""# M5 — AI in Data Pipeline & Workflow · Slide Storyboard

Deck: `M5_AI_in_Data_Pipeline_and_Workflow_MSIG.pptx` (English) dan `M5_AI_in_Data_Pipeline_and_Workflow_MSIG_ID.pptx`
(Bahasa Indonesia, layout dan nomor slide identik; notes sama) · {len(rows)} slide · 16:9 · rencana 90 menit
(termasuk slot praktik 15 menit). Bagian per-slide di bawah dihasilkan oleh `build/gen_docs_M5.py` dari deck + speaker notes.

Alur: pipeline konvensional → fondasi AI → siklus hidup model → tiga use case (DETECT · ENRICH · DIAGNOSE, masing-masing
dengan use-case card: masalah, pendekatan, input, model, pemrosesan, output, tabel tujuan, keterlibatan manusia,
keterbatasan, diagram IPO) → orkestrasi Airflow (DAG 04 aktual) → reliabilitas & monitoring → Cloud Composer (konsep)
→ demo dan praktik terpandu → AI-Enhanced Workflow → ringkasan.

Status: **CORE** = wajib diajarkan · **OPTIONAL** = bila waktu cukup · **OPTIONAL_REFERENCE** = 0 menit live.
Chip konteks di slide: ACTUAL EVIDENCE · ILLUSTRATIVE · VS CODE · TERMINAL / CLI · STREAMLIT UI · AIRFLOW UI.
Knowledge check (slide 35, enam pertanyaan; pertanyaan cadangan di notes): jawaban hanya di `M5_Trainer_Teaching_Guide.md` §9.

| # | Judul | Section | Status | Menit |
|---|---|---|---|---|
"""
    body = "".join(f"| {r['no']} | {r['title']} | {r['section']} | {status(r)} | {minutes(r)} |\n" for r in rows)
    body += f"| | **Total CORE** | | | **{str(total).replace('.0', '').replace('.', ',')}** |\n\n---\n"
    blocks = []
    for r in rows:
        n = r["notes"]
        demo, expected = demo_lines(r)
        blocks.append(f"""
## Slide {r['no']} — {r['title']}

- **Section:** {r['section']} · **Status:** {status(r)} · **Durasi:** {n.get('DURASI', '—')}
- **Tujuan pembelajaran:** {n.get('TUJUAN', '—')}
- **Penjelasan:** {n.get('PENJELASAN', '—')}
- **Contoh:** {n.get('CONTOH', '—')}
- **Sumber:** {r['source'] or '—'}
- **Demo:** {demo}
- **Output yang diharapkan:** {expected}
- **Pertanyaan ke peserta:** {n.get('TANYA PESERTA', '—')}
- **Transisi:** {n.get('TRANSISI', '—')}
""")
    return head + body + "".join(blocks)


def trainer_section(rows) -> str:
    out = ["## 11. Penjelasan per slide (sama dengan speaker notes; berlaku untuk deck English dan _ID)\n"]
    for r in rows:
        n = r["notes"]
        out.append(f"\n### Slide {r['no']} — {r['title']}\n_{r['section']} · {status(r)} · {n.get('DURASI', '—')}_\n\n")
        for f in FIELDS:
            if f in n:
                out.append(f"- **{f}:** {n[f]}\n")
    return "".join(out)


def main() -> None:
    rows = slide_info(Presentation(str(DECK)))
    (DIR / "M5_Slide_Storyboard.md").write_text(storyboard(rows), encoding="utf-8")
    tg = DIR / "M5_Trainer_Teaching_Guide.md"
    text = tg.read_text(encoding="utf-8")
    cut = text.index("## 11.")
    tg.write_text(text[:cut] + trainer_section(rows), encoding="utf-8")
    print(f"storyboard + trainer guide §11: {len(rows)} slides")


if __name__ == "__main__":
    main()
