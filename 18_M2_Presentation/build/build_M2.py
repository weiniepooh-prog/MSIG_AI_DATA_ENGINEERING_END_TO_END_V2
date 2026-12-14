"""build_M2.py — regenerate deck M2 (AI-Assisted SQL Engineering), versi ringkas ≤ 40 slide (GUIDE ADDENDUM 3).

Input : 18_M2_Presentation/build/baseline/M2_AI_Assisted_SQL_Engineering_MSIG.pptx (template + cover; JANGAN diubah)
        18_M2_Presentation/build/notes_v59.json (speaker notes versi 59 slide, dibekukan; sumber notes gabungan)
        18_M2_Presentation/build/id_translations.json (kamus EN→ID untuk deck _ID)
Output: 18_M2_Presentation/M2_AI_Assisted_SQL_Engineering_MSIG.pptx     (English slide text, notes Bahasa Indonesia)
        18_M2_Presentation/M2_AI_Assisted_SQL_Engineering_MSIG_ID.pptx  (Bahasa Indonesia, layout & nomor slide identik)
Jalankan dari root repo (python3 sistem, python-pptx >= 1.0):
    python3 18_M2_Presentation/build/build_M2.py

Desain:
  * Hanya cover baseline yang dipertahankan (ukuran font dirapikan); semua slide konten dibangun ulang dengan sistem
    tipografi satu: judul 30 pt satu baris (≤ 55 karakter), body 18–20 pt, tabel & kode ≥ 16 pt, label/chip/source
    10–12 pt. Tidak ada teks lain < 16 pt.
  * Setiap text box dan tabel melewati fit-check statis (lebar karakter Calibri ≈ 0,5 × size, Menlo 0,6 × size,
    tinggi baris 1,2 × size). Build GAGAL bila perkiraan teks melebihi box — pengganti render (render dimatikan).
  * Detail yang tidak lagi tampil di slide dipindah ke speaker notes (dirakit dari notes_v59.json) dan ke
    M2_Slide_Storyboard.md / M2_Trainer_Teaching_Guide.md.
  * Isi spec §9 M2 tetap: metadata pipeline (IPO), restricted execution, executes ≠ correct, 7 kasus ILLUSTRATIVE
    (bukan kunci), cek.py M2 (alur, kode, output nyata, keterbatasan jujur), Streamlit per-group, 3 demo, 1 knowledge
    check (jawaban hanya di M2_Trainer_Teaching_Guide.md).
"""
from __future__ import annotations

import copy
import json
import math
import re
import sys
from pathlib import Path

from pptx.util import Pt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "18_Presentation_Tools"))

from msig_deck import (X0, CONTENT_W, Deck, add_chip, add_code, add_legend, add_node,  # noqa: E402
                       add_table, add_text, connect, set_notes)

BASE = HERE / "baseline" / "M2_AI_Assisted_SQL_Engineering_MSIG.pptx"
OUT = ROOT / "18_M2_Presentation" / "M2_AI_Assisted_SQL_Engineering_MSIG.pptx"
ID_PATH = ROOT / "18_M2_Presentation" / "M2_AI_Assisted_SQL_Engineering_MSIG_ID.pptx"
N59 = json.loads((HERE / "notes_v59.json").read_text())

YB = 6.55          # batas bawah area konten
TITLE_MAX = 55     # karakter judul (satu baris @30 pt)

SEC = {"I": "INTRODUCTION", "A": "A. BUSINESS CONTEXT", "B": "B. SQL ENGINEERING FUNDAMENTALS",
       "C": "C. GENERATIVE AI FOR SQL", "D": "D. SECURE DATABASE UNDERSTANDING", "E": "E. WRITE — GENERATE SQL",
       "F": "F. REVIEW — EXECUTES ≠ CORRECT", "FV": "F. REVIEW — VALIDATE SQL",
       "G": "G. OPTIMIZE — IMPROVE WITH EVIDENCE", "H": "H. POSTGRESQL, ORACLE, BIGQUERY",
       "J": "J. PRACTICAL BRIDGE", "K": "K. SUMMARY", "R": "REFERENCES"}
OPT = "   ·   OPTIONAL"

# menit per slide (urutan final, 1-based) — total 75
MIN = {1: .5, 2: 1.5, 3: 1.5, 4: 1.5, 5: 1.5, 6: 2, 7: 2, 8: 1.5, 9: 2, 10: 1.5, 11: 1.5, 12: 2, 13: 1.5, 14: 1.5,
       15: 3, 16: 1, 17: 1.5, 18: 1.5, 19: .5, 20: .5, 21: .5, 22: 1.5, 23: 1.5, 24: 1.5, 25: 1.5, 26: 1, 27: 2.5,
       28: 1.5, 29: 3, 30: 2, 31: 2, 32: 1, 33: 1.5, 34: 1, 35: 4, 36: 8, 37: 3, 38: 5, 39: 3, 40: 0}
assert abs(sum(MIN.values()) - 75) < 1e-9, sum(MIN.values())


# ============================================================================================ fit-check statis
FIT_ERRORS: list[str] = []


def check(ok: bool, msg: str) -> None:
    """Kumpulkan pelanggaran fit; build() gagal di akhir bila ada (semua pelanggaran terlihat sekaligus)."""
    if not ok:
        FIT_ERRORS.append(msg)


def _plain(t: str) -> str:
    return re.sub(r"\*\*|`", "", t)


def text_height(text, w, size, *, bold=False, mono=False, para_space=4, bullets=False) -> float:
    """Perkiraan tinggi (inch) teks yang dibungkus pada lebar w (inch)."""
    cw = size * (0.6 if mono else (0.53 if bold else 0.5)) / 72
    per = max(1, int(w / cw))
    paras = text.split("\n") if isinstance(text, str) else list(text)
    n = 0
    for p in paras:
        ln = len(_plain(p)) + (3 if bullets and p.strip() else 0)
        n += max(1, math.ceil(ln / per))
    return n * size * 1.2 / 72 + (len(paras) - 1) * para_space / 72


def T(s, x, y, w, h, text, size=20, *, bold=False, fill=None, line=None, rounded=False, inset=0.0, bullets=False,
      mono=False, **kw):
    """add_text + assert muat (gagal keras bila tidak)."""
    boxed = bool(fill or line or rounded)
    ix = inset if inset else (0.12 if boxed else 0.0)
    iy = inset if inset else (0.06 if boxed else 0.0)
    need = text_height(text, w - 2 * ix, size, bold=bold, mono=mono, bullets=bullets)
    check(need <= h - 2 * iy + 1e-6, f"TEKS TIDAK MUAT ({need:.2f} > {h - 2 * iy:.2f} in): {str(text)[:70]!r}")
    assert size >= 16, f"font {size} < 16: {str(text)[:50]!r}"
    check(y + h <= 7.0 and x + w <= 12.75, f"di luar area: {str(text)[:40]!r}")
    return add_text(s, x, y, w, h, text, size=size, bold=bold, fill=fill, line=line, rounded=rounded, inset=inset,
                    bullets=bullets, font="Menlo" if mono else None, **kw)


def TB(s, x, y, w, rows, *, col_w=None, size=16, row_h=0.42, ymax=YB + 0.03, **kw) -> float:
    """add_table + perkiraan tinggi baris (sel dibungkus) → assert bawah tabel ≤ ymax. Kembalikan y bawah."""
    col_w = col_w or [w / len(rows[0])] * len(rows[0])
    assert abs(sum(col_w) - w) < 0.02, f"col_w {sum(col_w):.2f} ≠ w {w}"
    total = 0.0
    for i, r in enumerate(rows):
        hh = row_h
        for j, v in enumerate(r):
            need = text_height(str(v), col_w[j] - 0.16, size, bold=(i == 0), mono="`" in str(v)) + 0.08
            hh = max(hh, need)
        total += hh
    bottom = y + total
    check(bottom <= ymax, f"TABEL TERLALU TINGGI (bawah {bottom:.2f}): {rows[0]}")
    add_table(s, x, y, w, rows, col_w=col_w, size=size, row_h=row_h, **kw)
    return bottom


def CODE(s, x, y, w, code, *, highlight=(), size=16, ymax=YB + 0.03) -> float:
    """add_code (cek lebar baris di toolkit) + cek tinggi. Kembalikan y bawah."""
    n = len(code.rstrip("\n").split("\n"))
    h = 0.24 + n * size * 1.2 / 72
    check(y + h <= ymax, f"KODE TERLALU TINGGI (bawah {y + h:.2f}): {code[:40]!r}")
    add_code(s, x, y, w, h, code, highlight=highlight, size=size)
    return y + h


def CARD(s, x, y, w, h, title, body, *, accent="blue", fill="light", tsize=20, bsize=18, bullets=False):
    """Kartu: header warna + isi; isi di-fit-check."""
    add_text(s, x, y, w, h, "", fill=fill, rounded=True)
    T(s, x, y, w, 0.5, title, tsize, bold=True, color="white", fill=accent, anchor="m", rounded=True, inset=0.06)
    T(s, x + 0.15, y + 0.6, w - 0.3, h - 0.7, body, bsize, bullets=bullets)


def CALLOUT(s, text, *, y=5.85, h=0.65, fill="navy", color="white", size=18, x=X0, w=CONTENT_W):
    return T(s, x, y, w, h, text, size, bold=True, color=color, fill=fill, align="c", anchor="m", rounded=True)


def chips(s, labels, y=0.12):
    """Chip konteks/evidence rata kanan di baris label section (11 pt, dikecualikan dari aturan 16 pt)."""
    x = 12.7
    for lab in reversed(labels):
        w = max(1.2, 0.105 * len(lab) + 0.35)
        x -= w
        add_chip(s, x, y, lab, w=w, size=11)
        x -= 0.1


def strip(s, x, y, w, text, fill, h=0.4):
    return T(s, x, y, w, h, text, 16, bold=True, color="white", fill=fill, anchor="m", inset=0.05)


# ============================================================================================ notes
def fmt_min(m: float) -> str:
    return f"{m:g}".replace(".", ",")


def compose(n: int, tujuan: str, srcs: list[int], transisi: str, extra: str = "") -> str:
    """Notes slide n: TUJUAN baru + isi notes v59 (tanpa VISUAL/TUJUAN/TRANSISI/DURASI lama) + TRANSISI + DURASI."""
    parts = [f"TUJUAN: {tujuan}"]
    if len(srcs) > 1:
        parts.append("Slide ini merangkum materi: " + "; ".join(N59[str(k)]["title"] for k in srcs) +
                     ". Detail yang tidak lagi tampil di slide ada di notes ini dan di M2_Slide_Storyboard.md.")
    for k in srcs:
        body = [ln for ln in N59[str(k)]["notes"].split("\n")
                if not re.match(r"\s*(TUJUAN|VISUAL|TRANSISI|DURASI)\s*:", ln)]
        txt = re.sub(r"\n{3,}", "\n\n", "\n".join(body).strip())
        if not txt:
            continue
        parts.append((f"[{N59[str(k)]['title']}]\n" if len(srcs) > 1 else "") + txt)
    if extra:
        parts.append(extra.strip())
    parts.append(f"TRANSISI: {transisi}")
    parts.append(f"DURASI: {fmt_min(MIN[n])} menit")
    return "\n\n".join(parts)


_ORDER: list = []


def new(d: Deck, title: str, section: str, source: str | None = None):
    FIT_ERRORS.append(f"@@{len(_ORDER) + 1} {title}")
    assert len(title) <= TITLE_MAX, f"judul > {TITLE_MAX} karakter: {title!r} ({len(title)})"
    s = d.new_slide(title, section, source=source)
    _ORDER.append(s)
    return s


# ============================================================================================ pola slide
def case_slide(d, n, title, *, question, tables, wrong_sql, wrong_hl, wrong_res, wrong_note, right_sql, right_hl,
               right_res, right_note, evidence, source, optional=False, src59=None, transisi=""):
    """Kasus 'executes ≠ correct' (ILLUSTRATIVE): kiri pertanyaan + sample tables; kanan SQL/hasil salah & benar."""
    s = new(d, title, SEC["F"] + (OPT if optional else ""), source)
    lw = 3.7
    strip(s, X0, 1.35, lw, "Business question", "blue")
    qh = text_height(question, lw - 0.24, 18) + 0.14
    T(s, X0, 1.77, lw, qh, question, 18, fill="lt_blue", anchor="m")
    y = 1.77 + qh + 0.1
    add_chip(s, X0, y, "ILLUSTRATIVE EXAMPLE", w=2.45, size=11)
    y += 0.42
    for tab in tables:
        items = tab["items"] if tab.get("side_by_side") else [tab]
        x, bot = X0, y
        for t in items:
            T(s, x, y, t["w"], 0.3, t["name"], 16, mono=True, color="grey")
            bot = max(bot, TB(s, x, y + 0.3, t["w"], t["rows"], col_w=t.get("col_w"), size=16, row_h=0.34))
            x += t["w"] + 0.2
        y = bot + 0.1
    eh = text_height(evidence, lw - 0.24, 16) + 0.14
    check(y + eh <= YB + 0.02, f"kiri kasus terlalu tinggi: {y + eh:.2f}")
    T(s, X0, y, lw, eh, evidence, 16, fill="lt_amber", rounded=True, anchor="m")
    xc, wc, xr, wr = 4.5, 5.3, 9.9, 2.8

    def res_h(rows, note):
        return 0.08 + 0.35 * len(rows) + 0.08 + text_height(note, wr - 0.16, 16) + 0.06

    yw = 1.35
    hw = max(0.24 + len(wrong_sql.split("\n")) * 0.267, res_h(wrong_res, wrong_note))
    strip(s, xc, yw, wc, "✗  Wrong SQL — runs without any error", "red")
    strip(s, xr, yw, wr, "Wrong result", "red")
    add_code(s, xc, yw + 0.4, wc, hw, wrong_sql, highlight=wrong_hl, size=16)
    _result(s, xr, yw + 0.4, wr, hw, wrong_res, wrong_note, "lt_red")
    yr = yw + 0.4 + hw + 0.12
    hr = max(0.24 + len(right_sql.split("\n")) * 0.267, res_h(right_res, right_note))
    strip(s, xc, yr, wc, "✓  Correct SQL", "green")
    strip(s, xr, yr, wr, "Correct result", "green")
    add_code(s, xc, yr + 0.4, wc, hr, right_sql, highlight=right_hl, size=16)
    _result(s, xr, yr + 0.4, wr, hr, right_res, right_note, "lt_green")
    check(yr + 0.4 + hr <= YB + 0.03, f"kanan kasus terlalu tinggi: {yr + 0.4 + hr:.2f} ({title})")
    set_notes(s, compose(n, f"Peserta mengenali pola '{title.split('·')[1].strip()}' dengan menghitung sendiri tabel "
                            "sampel kecil (ILLUSTRATIVE, bukan data proyek dan bukan kunci).", src59, transisi))
    return s


def _result(s, x, y, w, h, rows, note, fill):
    add_text(s, x, y, w, h, "", fill=fill)
    W = w - 0.16
    need = [max(len(str(r[j])) * 16 * (0.53 if i == 0 else 0.5) / 72 for i, r in enumerate(rows)) + 0.2
            for j in range(len(rows[0]))]
    extra = max(0.0, W - sum(need))
    cw = [k + extra * k / sum(need) for k in need]
    cw[-1] = W - sum(cw[:-1])
    bot = TB(s, x + 0.08, y + 0.08, w - 0.16, rows, col_w=cw, size=16, row_h=0.34, header_fill="grey")
    T(s, x + 0.08, bot + 0.06, w - 0.16, y + h - bot - 0.08, note, 16)


def demo(d, n, title, objective, prerequisite, steps, source, notes_src, tujuan, transisi, extra=""):
    """Slide demo (spec §11) dengan font ≥ 16 pt: maks 6 langkah, tiap instruksi ≤ 2 baris."""
    assert len(steps) <= 6
    s = new(d, title, SEC["J"], source)
    T(s, X0, 1.35, 5.95, 0.72, f"**Demo objective:** {objective}", 16, fill="lt_blue", rounded=True, anchor="m",
      inset=0.07)
    T(s, 6.75, 1.35, 5.95, 0.72, f"**Prerequisite:** {prerequisite}", 16, fill="lt_amber", rounded=True,
      anchor="m", inset=0.07)
    top = 2.2
    row = (YB - top) / len(steps)
    for i, (lab, chip, instr) in enumerate(steps):
        yy = top + i * row
        T(s, X0, yy, 2.15, row - 0.07, lab, 16, bold=True, color="white", fill="teal", anchor="m", rounded=True,
          inset=0.05)
        add_chip(s, 2.85, yy + (row - 0.07 - 0.32) / 2, chip, w=1.95, size=11)
        T(s, 4.9, yy, 7.8, row - 0.07, instr, 16, anchor="m", fill="light", inset=0.05)
    set_notes(s, compose(n, tujuan, notes_src, transisi, extra))
    return s


# ============================================================================================ build
def build() -> Path:
    d = Deck(BASE)
    base = d.slides
    cover = base[0]
    numtpl = next(ph for ph in base[1].placeholders if ph.placeholder_format.type == 13)
    numtpl_el = copy.deepcopy(numtpl._element)
    _ORDER.clear()
    _ORDER.append(cover)

    # ------------------------------------------------------------------ 1 cover (baseline, tipografi dirapikan)
    for sh in cover.shapes:
        if not sh.has_text_frame:
            continue
        t = sh.text_frame.text
        for p in sh.text_frame.paragraphs:
            for r in p.runs:
                if t.startswith("APPLIED AI"):
                    r.font.size = Pt(12)
                elif t.startswith("Day 1"):
                    r.font.size = Pt(16)
        if t.startswith("All data, scenarios"):
            p = sh.text_frame.paragraphs[0]
            p.runs[0].text = ("All data, scenarios and architecture are SYNTHETIC, for training only — not MSIG Life "
                              "production data, systems or policies.")
            for r in p.runs[1:]:
                r._r.getparent().remove(r._r)
            p.runs[0].font.size = Pt(16)
    set_notes(cover, compose(1, "Membuka M2 dan membingkai pertanyaan sentral.", [1],
                             "Dari judul ke tujuan dan posisi modul."))

    # ------------------------------------------------------------------ 2 objectives + position
    s = new(d, "M2 objectives: WRITE, REVIEW and OPTIMIZE SQL with AI", SEC["I"],
            "Official M2 syllabus (MSIG × MAXY); 17_Praktikum/M2_AI_Assisted_SQL/LAB.md")
    T(s, X0, 1.35, CONTENT_W, 0.95, "How can Data Engineers use AI to write SQL faster — without losing correctness, "
      "performance, security or privacy?", 20, bold=True, fill="lt_blue", anchor="m", rounded=True)
    for i, (t, b, acc) in enumerate([("WRITE", "Generate SQL from requirements and approved metadata", "purple"),
                                     ("REVIEW", "Prove the result: joins, grain, NULL, dates, privacy", "blue"),
                                     ("OPTIMIZE", "Read plans, measure, keep the same result", "green")]):
        CARD(s, X0 + i * 4.1, 2.5, 3.9, 1.75, t, b, accent=acc)
    for i, (t, c) in enumerate([("Correct", "green"), ("Efficient", "blue"), ("Secure", "red"), ("Reliable", "teal")]):
        T(s, X0 + i * 2.05, 4.5, 1.9, 0.55, t, 18, bold=True, color="white", fill=c, align="c", anchor="m",
          rounded=True)
    T(s, 8.85, 4.5, 3.85, 0.55, "Output: **Optimized SQL Patterns**", 18, anchor="m")
    T(s, X0, 5.35, CONTENT_W, 0.75, "Day 1 · 10.45–12.00 · after M1 (pipeline), before M3 (data quality) · "
      "55 min concepts + 20 min hands-on", 18, color="grey", anchor="m")
    set_notes(s, compose(2, "Peserta tahu arah modul, empat prinsip, output resmi, dan posisi M2 di hari pertama.",
                         [2], "Mulai dari masalah bisnis: di mana SQL berada dalam pipeline?"))

    # ------------------------------------------------------------------ 3 SQL in pipeline + business case
    s = new(d, "SQL in every pipeline stage: the claims mart case", SEC["A"],
            "Project: 01_Architecture/architecture_overview.md; 04_Data_Engineering_Fundamentals/sql/"
            "refresh_data_marts.sql; 05_AI_Assisted_SQL/prompts/01–06")
    TB(s, X0, 1.35, 6.3, [["Stage", "SQL job"], ["Source / ingestion", "incremental extract (watermark)"],
                          ["Staging", "cast, cleanse, standardize"], ["Transformation", "integration joins, rules"],
                          ["Data quality", "validation queries, quality gate"],
                          ["Warehouse", "idempotent upsert / publish"], ["Data mart", "ELT aggregation"],
                          ["Analytics", "reporting, features"]], col_w=[2.5, 3.8])
    CARD(s, 7.15, 1.35, 5.55, 3.4, "Business case: claims data mart",
         ["Claims by product & region", "Settlement trends", "Premium reconciliation, policy status",
          "Privacy-safe customer view", "Build mart_claims_monthly"], accent="teal", bullets=True)
    CALLOUT(s, "An error early in the pipeline flows into every report downstream.")
    set_notes(s, compose(3, "Menunjukkan SQL sebagai alat inti di setiap tahap pipeline dan memperkenalkan kasus "
                            "bisnis Claims Analysis Data Mart.", [3, 4],
                         "Bagaimana SQL biasanya dikembangkan, dan di mana AI membantu?"))

    # ------------------------------------------------------------------ 4 AI drafts, engineer accountable
    s = new(d, "AI drafts the SQL; the engineer stays accountable", SEC["C"],
            "Li et al. (2023) BIRD; Yu et al. (2018) Spider; Reis & Housley (2022); Project: sql/wrong_vs_correct/"
            "pairs.yaml")
    nodes = [("file", "Question + business definitions"), ("model", "LLM: probabilistic, limited context"),
             ("file", "SQL draft + explanation")]
    xs = [X0, X0 + 4.25, X0 + 8.5]
    shp = [add_node(s, x, 1.4, 3.6, 1.1, k, lab, size=16) for x, (k, lab) in zip(xs, nodes)]
    for a, b in zip(shp, shp[1:]):
        connect(s, a, b)
    CARD(s, X0, 2.85, 5.95, 2.55, "AI can help", ["Draft SQL, tests and docs", "Explain schemas and plans",
                                                  "Give a second-opinion review"], accent="green", bullets=True)
    CARD(s, 6.75, 2.85, 5.95, 2.55, "Typical AI mistakes", ["Hallucinated tables or columns",
                                                           "Wrong JOIN, grain or business rule",
                                                           "Sensitive columns in the output"],
         accent="red", bullets=True)
    CALLOUT(s, "AI knows our schema only from the context we give it.")
    set_notes(s, compose(4, "Peserta memahami cara LLM menghasilkan usulan SQL, di mana AI membantu, dan kesalahan "
                            "khasnya.", [5, 10, 12], "Sebelum meminta AI, kita butuh spesifikasi yang jelas."))

    # ------------------------------------------------------------------ 5 spec
    s = new(d, "From business question to SQL specification", SEC["B"],
            "Project: 05_AI_Assisted_SQL/prompts/01_claims_by_product_region.md")
    T(s, X0, 1.35, 4.4, 1.9, "**Prompt 01:** \"For each month of 2026, product line and customer region: claims, "
      "claimed, settled and approval rate.\"", 18, fill="lt_blue", rounded=True, anchor="m")
    T(s, X0, 3.45, 4.4, 0.4, "Column names cannot tell AI:", 18, bold=True)
    T(s, X0, 3.9, 4.4, 1.6, ["which statuses count as approved", "how to treat a NULL settled amount",
                             "which date defines the month"], 18, bullets=True)
    TB(s, 5.2, 1.35, 7.5, [["Item", "Specification"],
                           ["Tables", "fact_claim, dim_date, dim_product, dim_customer (region)"],
                           ["Approval rate", "(APPROVED + SETTLED) ÷ (APPROVED + SETTLED + REJECTED); NULL if 0"],
                           ["Joins", "fact → dimensions on surrogate keys (N:1); no fact-to-fact"],
                           ["Filter", "claim month in 2026 via submission_date_key"],
                           ["Grain", "year_month × product_line × region"],
                           ["Check", "sum(claim_count) = 2026 claims in fact_claim"]], col_w=[1.9, 5.6])
    set_notes(s, compose(5, "Peserta bisa menurunkan spesifikasi SQL (tabel, definisi, join, filter, grain, cek) "
                            "dari pertanyaan bisnis.", [7], "Join aman atau tidak ditentukan oleh key dan kardinalitas."))

    # ------------------------------------------------------------------ 6 keys, cardinality, grain
    s = new(d, "Keys, cardinality and grain decide the number", SEC["B"],
            "Kimball & Ross (2013); Project: ai_workspace/approved_metadata/table_relationships.json; "
            "15_Execution_Evidence/05_sql/sql_pairs_validation.md (pair 02)")
    chips(s, ["ILLUSTRATIVE EXAMPLE", "ACTUAL EVIDENCE"])
    TB(s, X0, 1.35, 6.5, [["Concept", "In the warehouse"], ["Primary key", "one unique row: claim_id"],
                          ["Foreign key", "fact → each dimension = N:1"],
                          ["Business key", "claim_number, payment_reference"],
                          ["Cardinality N:M", "claims × payments via policy"],
                          ["Grain", "what one row means: 1 row per claim"]], col_w=[2.3, 4.2])
    T(s, 7.4, 1.35, 5.3, 1.75, "**Illustration:** 1 claim of 10,000,000 joined to 3 assessments → SUM = "
      "30,000,000 ✗", 18, fill="lt_amber", rounded=True, anchor="m")
    T(s, 7.4, 3.3, 5.3, 1.75, "**Project pair 02:** fact-to-fact join → total claimed **+552.79 %**, no error "
      "raised", 18, fill="lt_green", rounded=True, anchor="m")
    CALLOUT(s, "Syntactically correct SQL does not guarantee a correct business result.")
    set_notes(s, compose(6, "Peserta memahami primary/foreign/business key, kardinalitas, dan grain — serta "
                            "mengapa join yang salah menggandakan angka.", [8, 9],
                         "AI hanya tahu skema dari konteks — siapa memberi konteks, dan apa yang boleh AI lakukan?"))

    # ------------------------------------------------------------------ 7 context not access
    s = new(d, "Context, not access: where the AI sits", SEC["C"],
            "OWASP LLM02:2025; Claude Code docs — Settings, Data usage; Project: ai_workspace/.claude/settings.json, "
            "ai_workspace/README.md")
    CARD(s, X0, 1.35, 6.0, 1.95, "Internal data environment", ["Database, credentials (.env), raw rows",
                                                              "Runs SQL as msig_analyst, validates"],
         accent="navy", bullets=True)
    CARD(s, X0, 3.5, 6.0, 1.95, "Controlled AI workspace", ["Approved metadata + prompts only",
                                                           "Claude Code drafts SQL → human review"],
         accent="purple", bullets=True)
    TB(s, 6.9, 1.35, 5.8, [["The AI may…", "Rule"], ["generate SQL from context", "allowed"],
                           ["read approved files", "allowed"], ["execute SQL", "denied (no psql, no credentials)"],
                           ["read query results", "avoid: may hold customer data"],
                           ["modify database objects", "never"]], col_w=[2.6, 3.2])
    CALLOUT(s, "Read-only prevents changes, not disclosure. Local VS Code ≠ local LLM.")
    set_notes(s, compose(7, "Peserta memahami batas akses AI: konteks yang disetujui, bukan akses ke database.",
                         [11, 19], "Konteks itu dimulai dari metadata — apa bedanya dengan data?"))

    # ------------------------------------------------------------------ 8 metadata vs data
    s = new(d, "Metadata is structure; actual data is records", SEC["D"],
            "Project: ai_workspace/approved_metadata/database_schema.json; 05_AI_Assisted_SQL/sql_safety.py; "
            "data_profile_ai_approved.json")
    TB(s, X0, 1.35, 6.0, [["Metadata item", "Example (approved schema)"], ["Table", "warehouse.fact_claim"],
                          ["Column + type", "claimed_amount NUMERIC(18, 2)"], ["Primary key", "claim_id"],
                          ["Foreign key", "customer_key → dim_customer"], ["Unique", "claim_number"],
                          ["Index", "ix_fact_claim_sub_date"]], col_w=[2.2, 3.8])
    TB(s, 6.9, 1.35, 5.8, [["Actual data", "Policy"], ["Names, email, phone", "MASK"],
                           ["Identity numbers", "MASK"], ["Diagnosis codes", "EXCLUDE"],
                           ["Bank accounts", "EXCLUDE"], ["Claim transactions", "KEEP (internal)"]],
       col_w=[3.2, 2.6])
    CALLOUT(s, "Metadata can be sensitive too: comments and host/DB names are removed before AI use.",
            y=5.0, h=0.65)
    T(s, X0, 5.85, CONTENT_W, 0.6, "Profiling adds aggregated statistics only (rare values suppressed, k = 10).",
      18, color="grey")
    set_notes(s, compose(8, "Peserta membedakan metadata (struktur) dari data aktual (record), dan tahu bahwa "
                            "profil agregat pun disanitasi.", [13, 18],
                         "Bagaimana metadata itu mengalir dari katalog ke prompt?"))

    # ------------------------------------------------------------------ 9 metadata pipeline IPO
    s = new(d, "The metadata pipeline: catalog to AI prompt", SEC["D"],
            "Project: 05_AI_Assisted_SQL/step06_extract_metadata.py; 17_Praktikum/M2_AI_Assisted_SQL/buat_prompt.py; "
            "15_Execution_Evidence/05_sql/metadata_extraction_report.json")
    chips(s, ["TERMINAL / CLI", "ACTUAL EVIDENCE"])
    labels = [("database", "Live catalog"), ("script", "Inspector"), ("file", "Internal metadata"),
              ("script", "Sanitization"), ("file", "Approved metadata"), ("script", "Prompt builder")]
    nw, gap = 1.75, 0.32
    shp = [add_node(s, X0 + i * (nw + gap), 1.4, nw, 0.95, k, lab, size=16) for i, (k, lab) in enumerate(labels)]
    for a, b in zip(shp, shp[1:]):
        connect(s, a, b)
    TB(s, X0, 2.6, CONTENT_W, [["Step", "What happens (evidence 2026-12-13)"],
                               ["Inspector", "catalog-only role msig_metadata_preparer; row SELECT → DENIED ×2"],
                               ["Internal metadata", "full copy with comments + identity columns — never for AI"],
                               ["Sanitization", "allowlist, drop 11 comments + 4 identity columns, redact secrets"],
                               ["Approved metadata", "24 objects · 299 columns · 28 relationships · leak check CLEAN"],
                               ["Prompt builder", "buat_prompt.py: 3 tables only; a person pastes it into the AI"]],
       col_w=[2.6, 9.5])
    CALLOUT(s, "No script calls an AI; the AI never connects to the database.", y=5.4, h=0.6)
    add_legend(s, ["database", "script", "file"], y=6.15, size=11)
    set_notes(s, compose(9, "Peserta melihat seluruh pipeline metadata sebagai Input → Process → Output: siapa "
                            "menjalankan apa, dan salinan mana yang boleh sampai ke AI.", [14],
                         "Langkah pertama: Inspector — dan bukti bahwa database menolak akses baris."))

    # ------------------------------------------------------------------ 10 inspector
    s = new(d, "Inspector: the database itself refuses row access", SEC["D"],
            "SQLAlchemy 2.0 docs — Reflecting Database Objects; Project: 05_AI_Assisted_SQL/step06_extract_metadata.py "
            "— extract(); metadata_extraction_report.json")
    chips(s, ["VS CODE", "ACTUAL EVIDENCE"])
    code = ("conn.execute(text(f\"SET LOCAL ROLE {ROLE}\"))\n"
            "access = denied_row_access(conn)\n"
            "insp = inspect(conn)\n"
            "insp.get_columns(t, schema=s)\n"
            "insp.get_pk_constraint(t, schema=s)\n"
            "insp.get_foreign_keys(t, schema=s)\n"
            "insp.get_indexes(t, schema=s)\n"
            "trans.rollback()  # nothing kept")
    bot = CODE(s, X0, 1.35, 6.75, code, highlight=[1, 2, 8])
    T(s, X0, bot + 0.08, 6.75, 0.35, "step06_extract_metadata.py · extract() (simplified)", 16, color="grey",
      italic=True)
    TB(s, 7.6, 1.35, 5.1, [["Report check", "Result"], ["status", "PASS"], ["row access: source.customers", "DENIED"],
                           ["row access: fact_claim", "DENIED"], ["objects / columns / rel.", "24 / 299 / 28"],
                           ["raw records exported", "0"], ["post-export leak check", "CLEAN"]], col_w=[3.3, 1.8])
    CALLOUT(s, "The database refuses row access — not just the code.")
    set_notes(s, compose(10, "Peserta memahami ekstraksi metadata yang aman dengan SQLAlchemy Inspector di bawah "
                             "role khusus katalog.", [15], "Apa yang berubah antara salinan internal dan approved?"))

    # ------------------------------------------------------------------ 11 sanitization + approved JSON
    s = new(d, "Sanitization: internal copy vs approved copy", SEC["D"],
            "Project: step06_extract_metadata.py — sanitize(), leak_check(); msig_de/security.py — redact_secrets(); "
            "ai_workspace/approved_metadata/database_schema.json")
    chips(s, ["VS CODE", "ACTUAL EVIDENCE"])
    TB(s, X0, 1.35, CONTENT_W, [["Item", "Internal copy", "Approved copy (AI)"],
                                ["table / column comments", "kept", "removed (11)"],
                                ["full_name, email, phone_number, customer_code", "kept", "removed (4)"],
                                ["sensitive source columns", "full detail", "name only, ai_may_select: false"],
                                ["host, DB name, DSN", "—", "not included"],
                                ["post-export leak_check()", "—", "CLEAN"]], col_w=[5.6, 2.4, 4.1])
    T(s, X0, 4.3, CONTENT_W, 0.95, "**Approved JSON gives the AI:** columns + types, keys, relationships, grain and "
      "usage rules (masked views, no fact-to-fact joins, PostgreSQL 16).", 18, fill="lt_blue", rounded=True,
      anchor="m")
    CALLOUT(s, "Sanitize the context, not only the output. Re-run step06 when the schema changes.")
    set_notes(s, compose(11, "Peserta tahu persis apa yang dibuang sanitize() dan apa isi JSON approved.", [16, 17],
                         "Konteks sudah aman. Bagaimana SQL-nya dijalankan dengan aman?"))

    # ------------------------------------------------------------------ 12 restricted execution
    s = new(d, "Restricted execution: role, read-only, timeout", SEC["D"],
            "Project: 17_Praktikum/cek.py — jalankan_readonly(); 12_Application/learning/sqlcheck.py — guard(), "
            "run_readonly(); msig_de/db.py — get_engine(); config.yaml")
    chips(s, ["VS CODE", "ACTUAL EVIDENCE"])
    bot = TB(s, X0, 1.35, 6.1, [["Layer", "In the project"], ["Read-only transaction", "BEGIN … READ ONLY"],
                                ["Least privilege", "SET LOCAL ROLE msig_analyst"],
                                ["statement_timeout", "120 s engine · 15 s Streamlit"],
                                ["Always ROLLBACK", "rollback() in finally"],
                                ["One SELECT / WITH", "sqlcheck.guard(), Streamlit only"]], col_w=[2.5, 3.6])
    code = ("cur.execute(\"BEGIN ISOLATION LEVEL \"\n"
            "  \"REPEATABLE READ READ ONLY\")\n"
            "cur.execute(f\"SET LOCAL ROLE {role}\")\n"
            "cur.execute(sql)\n"
            "rows = cur.fetchall()\n"
            "…\n"
            "finally:\n"
            "    raw.rollback()")
    cb = CODE(s, 6.9, 1.35, 5.8, code, highlight=[1, 3, 8])
    T(s, 6.9, cb + 0.05, 5.8, 0.35, "cek.py · jalankan_readonly() (excerpt)", 16, color="grey", italic=True)
    T(s, X0, max(bot, cb + 0.4) + 0.12, CONTENT_W, 0.65, "**Actual (2026-12-13):** full_name → permission denied "
      "for table · source.claims → permission denied for schema", 18, anchor="m")
    CALLOUT(s, "These layers stop damage and disclosure — they do NOT prove the numbers are right.", fill="red")
    set_notes(s, compose(12, "Peserta memahami lapisan eksekusi terbatas (role, READ ONLY, timeout, ROLLBACK, guard) "
                             "dan batasnya.", [20, 21], "Sekarang kita menulis SQL: seperti apa prompt yang baik?"))

    # ------------------------------------------------------------------ 13 prompt anatomy
    s = new(d, "Anatomy of an engineering prompt", SEC["E"],
            "Project: 05_AI_Assisted_SQL/prompts/_common_context.md; prompts/01_claims_by_product_region.md; "
            "05_AI_Assisted_SQL/README.md")
    TB(s, X0, 1.35, CONTENT_W, [["Part", "Project example"],
                                ["Role & objective", "help a data engineer: claims, claimed, settled, approval rate"],
                                ["Dialect & metadata", "PostgreSQL 16 · use ONLY objects in database_schema.json"],
                                ["Relationships & grain", "1 row per claim · never join two facts row-to-row"],
                                ["Business rules", "approval rate = APPROVED or SETTLED ÷ decided claims"],
                                ["Security", "never select identifiers · use v_customer_masked"],
                                ["Performance & checks", "half-open ranges · sum(claim_count) = 2026 count"]],
       col_w=[3.2, 8.9])
    CALLOUT(s, "Only 1 of 10 workflow steps is 'ask the AI' — the rest is engineering.", y=5.0)
    set_notes(s, compose(13, "Peserta mengenali bagian-bagian prompt engineering dan workflow 10 langkah.",
                         [23, 24, 27], "Bandingkan prompt lemah dan prompt terstruktur."))

    # ------------------------------------------------------------------ 14 weak vs structured
    s = new(d, "Weak prompt vs structured prompt", SEC["E"], "Project: prompts/_common_context.md, prompts/01")
    CARD(s, X0, 1.35, 5.0, 4.2, "Weak prompt", "\"Create a SQL query for insurance claims.\"\n\nAI may assume any "
         "schema or dialect, its own approval-rate rule, and customer names in the output.", accent="red",
         fill="lt_red")
    CARD(s, 5.8, 1.35, 6.9, 4.2, "Structured prompt", "\"Using only the approved metadata, write one PostgreSQL 16 "
         "query: 2026, per year_month × product_line × region — claim count, claimed, settled (NULL = 0), approval "
         "rate. Claim grain; no fact-to-fact joins; half-open dates; no identifiers. Explain your assumptions.\"",
         accent="green", fill="lt_green")
    CALLOUT(s, "Still human: approve rules · review · run read-only · reconcile totals")
    set_notes(s, compose(14, "Peserta melihat apa yang hilang dari prompt lemah dan apa yang tetap butuh manusia.",
                         [25], "Contoh: SQL ala AI yang jalan dan tampak benar — tapi salah."))

    # ------------------------------------------------------------------ 15 worked example
    s = new(d, "Worked example: runs, looks right — and is wrong", SEC["E"],
            "Project: 16_Technical_Documentation/WORKED_EXAMPLES.md (Example D); LAB.md (M2.2); "
            "12_Application/learning/sqlcheck.py — m22_basic(); read-only run 2026-12-13")
    chips(s, ["ILLUSTRATIVE EXAMPLE", "ACTUAL EVIDENCE"])
    T(s, X0, 1.35, CONTENT_W, 0.8, "**Lab M2.2 question:** claims **submitted** in 2026 — claim count and total "
      "claimed per product_line.", 18, fill="lt_blue", rounded=True, anchor="m")
    sql = ("SELECT pr.product_line,\n"
           "       count(*) AS claim_count,\n"
           "       sum(f.claimed_amount)\n"
           "         AS total_claimed\n"
           "FROM warehouse.fact_claim f\n"
           "JOIN warehouse.dim_product pr\n"
           "  ON pr.product_key = f.product_key\n"
           "WHERE f.incident_date_key >= 20260101\n"
           "  AND f.incident_date_key <  20270101\n"
           "GROUP BY pr.product_line;")
    cb = CODE(s, X0, 2.3, 5.6, sql, highlight=[8, 9])
    TB(s, 6.45, 2.3, 2.9, [["product_line", "claims"], ["ACCIDENT", "835"], ["CRITICAL_ILLNESS", "498"],
                           ["EDUCATION", "159"], ["HEALTH", "4,248"], ["LIFE", "637"], ["UNIT_LINK", "470"]],
       col_w=[2.05, 0.85], row_h=0.38)
    T(s, 9.55, 2.3, 3.15, 2.75, "**No error, 6 rows, right columns.**\n\nBut it filters the incident date; the "
      "question asks for submission.", 18, fill="lt_amber", rounded=True)
    TB(s, X0, cb + 0.08, CONTENT_W, [["Grand-total check (cek_m2 logic)", "AI SQL", "Reference", "Status"],
                                     ["claim count", "6,847", "7,176", "FAIL"],
                                     ["total claimed", "1,004,292,685,005", "1,040,874,385,005", "FAIL"]],
       col_w=[4.3, 3.2, 3.2, 1.4], row_h=0.36, highlight_rows=[1, 2], highlight_fill="lt_red")
    set_notes(s, compose(15, "Peserta melihat SQL ala AI (ILLUSTRATIVE) yang jalan, tampak benar, tetapi salah "
                             "kolom tanggal — dan cek grand total yang menangkapnya.", [26],
                         "Ini satu contoh. Ada tujuh pola yang sama-sama jalan tanpa error."))

    # ------------------------------------------------------------------ 16 seven cases overview
    s = new(d, "Executes ≠ correct: seven cases, one pattern", SEC["F"],
            "Cases: illustrative sample tables. Project counterparts: sql/wrong_vs_correct/pairs.yaml; "
            "15_Execution_Evidence/05_sql/sql_pairs_validation.md")
    steps = [("Question", "blue"), ("Wrong SQL", "red"), ("Wrong result", "red"), ("Correct SQL", "green"),
             ("Correct result", "green")]
    bw = (CONTENT_W - 4 * 0.3) / 5
    for i, (t, c) in enumerate(steps):
        T(s, X0 + i * (bw + 0.3), 1.35, bw, 0.6, t, 18, bold=True, color="white", fill=c, align="c", anchor="m",
          rounded=True)
    cases = [("1 INNER vs LEFT", "rows without a match vanish"), ("2 Fan-out", "two facts multiply rows"),
             ("3 Duplicates", "DISTINCT on a value"), ("4 Aggregation", "average of averages"),
             ("5 NULL", "aggregates skip NULL"), ("6 Date filter", "BETWEEN drops a day"),
             ("7 Sensitive data", "right total, leaked names")]
    cw_, chh = (CONTENT_W - 3 * 0.2) / 4, 1.45
    for i, (t, b) in enumerate(cases):
        x = X0 + (i % 4) * (cw_ + 0.2)
        y = 2.3 + (i // 4) * (chh + 0.2)
        T(s, x, y, cw_, chh, f"**{t}**\n{b}", 18, fill="light", rounded=True, anchor="m")
    T(s, X0 + 3 * (cw_ + 0.2), 2.3 + chh + 0.2, cw_, chh, "The database checks syntax and privileges only.", 18,
      bold=True, color="white", fill="red", rounded=True, anchor="m")
    T(s, X0, 5.75, CONTENT_W, 0.6, "Each case uses a tiny ILLUSTRATIVE table, so you can count the rows yourself.",
      18, color="grey", align="c")
    set_notes(s, compose(16, "Peserta tahu enam jenis kebenaran dan pola lima langkah yang dipakai di tujuh kasus.",
                         [28, 29], "Kasus 1: INNER vs LEFT JOIN."))

    # ------------------------------------------------------------------ 17–23 seven cases
    src = "Illustrative sample data (not project data); counterpart: 15_Execution_Evidence/05_sql/" \
          "sql_pairs_validation.md, pair "
    case_slide(d, 17, "Case 1 · INNER vs LEFT JOIN: rows vanish",
               question="Average claims per policy — over **all** policies, incl. those with no claim.",
               tables=[{"side_by_side": True, "items": [
                   {"name": "policies", "w": 1.3, "rows": [["policy"], ["P1"], ["P2"], ["P3"], ["P4"]]},
                   {"name": "claims", "w": 2.2, "rows": [["claim", "policy"], ["C1", "P1"], ["C2", "P1"],
                                                         ["C3", "P2"], ["C4", "P3"]]}]}],
               wrong_sql=("SELECT count(c.claim)::numeric\n"
                          "     / count(DISTINCT p.policy)\n"
                          "       AS avg_claims\n"
                          "FROM policies p\n"
                          "JOIN claims c\n"
                          "  ON c.policy = p.policy;"),
               wrong_hl=[5], wrong_res=[["avg_claims"], ["1.33"]], wrong_note="4 ÷ 3: P4 silently dropped.",
               right_sql=("SELECT count(c.claim)::numeric\n"
                          "     / count(DISTINCT p.policy)\n"
                          "       AS avg_claims\n"
                          "FROM policies p\n"
                          "LEFT JOIN claims c\n"
                          "  ON c.policy = p.policy;"),
               right_hl=[5], right_res=[["avg_claims"], ["1.00"]], right_note="4 ÷ 4: start FROM the full side.",
               evidence="**Pair 01** (warehouse): policies 4,151 → 3,139, −24.38 %.", source=src + "01",
               src59=[30], transisi="Kasus 2: fan-out many-to-many.")
    case_slide(d, 18, "Case 2 · Fan-out: joining two facts",
               question="Policy P1: total claimed and total premium paid.",
               tables=[{"side_by_side": True, "items": [
                   {"name": "claims", "w": 1.75, "col_w": [0.8, 0.95],
                    "rows": [["policy", "claimed"], ["P1", "100"], ["P1", "50"]]},
                   {"name": "payments", "w": 1.75, "col_w": [0.8, 0.95],
                    "rows": [["policy", "paid"], ["P1", "10"], ["P1", "10"], ["P1", "10"]]}]}],
               wrong_sql=("SELECT sum(c.claimed) AS claimed,\n"
                          "       sum(y.paid)    AS paid\n"
                          "FROM claims c JOIN payments y\n"
                          "  ON y.policy = c.policy\n"
                          "WHERE c.policy = 'P1';"),
               wrong_hl=[3, 4], wrong_res=[["claimed", "paid"], ["450", "60"]],
               wrong_note="6 joined rows: claims 3×, payments 2×.",
               right_sql=("WITH c AS (\n"
                          "  SELECT policy, sum(claimed) AS s\n"
                          "  FROM claims GROUP BY policy),\n"
                          "y AS (\n"
                          "  SELECT policy, sum(paid) AS s\n"
                          "  FROM payments GROUP BY policy)\n"
                          "SELECT c.s AS claimed, y.s AS paid\n"
                          "FROM c JOIN y USING (policy)\n"
                          "WHERE policy = 'P1';"),
               right_hl=[3, 6, 8], right_res=[["claimed", "paid"], ["150", "30"]],
               right_note="Aggregate each fact, then join.",
               evidence="**Pair 02** (warehouse): total claimed +552.79 %, no error.", source=src + "02",
               src59=[31], transisi="Kasus 3: duplikat dan DISTINCT.")
    case_slide(d, 19, "Case 3 · Duplicates: DISTINCT on a measure",
               question="Total claimed, each claim once. The feed sent **C2 twice**.",
               tables=[{"name": "claims_raw", "w": 2.6, "rows": [["claim", "claimed"], ["C1", "100"], ["C2", "100"],
                                                                 ["C2", "100"], ["C3", "50"]]}],
               wrong_sql=("SELECT sum(DISTINCT claimed)\n"
                          "       AS total\n"
                          "FROM claims_raw;"),
               wrong_hl=[1], wrong_res=[["total"], ["150"]], wrong_note="Values {100, 50}: C2 lost.",
               right_sql=("SELECT sum(claimed) AS total\n"
                          "FROM (SELECT DISTINCT\n"
                          "        claim, claimed\n"
                          "      FROM claims_raw) d;"),
               right_hl=[2, 3], right_res=[["total"], ["250"]], right_note="De-duplicate on the key, then sum.",
               evidence="**Pair 06**: DISTINCT on claimed_amount, −7.76 %.", source=src + "06", optional=True,
               src59=[32], transisi="Kasus 4: rata-rata dari rata-rata.")
    case_slide(d, 20, "Case 4 · Average of averages",
               question="Average claimed amount **per claim**, over all claims.",
               tables=[{"name": "claims", "w": 3.3, "col_w": [0.95, 1.1, 1.25],
                        "rows": [["claim", "region", "claimed"], ["C1", "JKT", "100"], ["C2", "JKT", "100"],
                                 ["C3", "JKT", "100"], ["C4", "SBY", "500"]]}],
               wrong_sql=("SELECT avg(region_avg) AS avg_amt\n"
                          "FROM (SELECT region,\n"
                          "        avg(claimed) AS region_avg\n"
                          "      FROM claims\n"
                          "      GROUP BY region) r;"),
               wrong_hl=[1, 3], wrong_res=[["avg_amt"], ["300"]], wrong_note="(100 + 500) ÷ 2 ignores size.",
               right_sql=("SELECT avg(claimed) AS avg_amt\n"
                          "FROM claims;"),
               right_hl=[1], right_res=[["avg_amt"], ["200"]], right_note="Base grain: 800 ÷ 4.",
               evidence="**Pair 04**: average of averages, +192.15 %.", source=src + "04", optional=True,
               src59=[33], transisi="Kasus 5: NULL.")
    case_slide(d, 21, "Case 5 · NULL: aggregates skip NULLs",
               question="Average payout per claim so far; unsettled claims paid **nothing** (NULL).",
               tables=[{"name": "claims", "w": 2.6, "rows": [["claim", "settled"], ["C1", "100"], ["C2", "200"],
                                                             ["C3", "NULL"], ["C4", "NULL"]]}],
               wrong_sql=("SELECT avg(settled) AS avg_payout\n"
                          "FROM claims;"),
               wrong_hl=[1], wrong_res=[["avg_payout"], ["150"]], wrong_note="avg() skips NULL: 300 ÷ 2.",
               right_sql=("SELECT avg(COALESCE(settled, 0))\n"
                          "       AS avg_payout\n"
                          "FROM claims;"),
               right_hl=[1], right_res=[["avg_payout"], ["75"]], right_note="Rule made explicit: 300 ÷ 4.",
               evidence="**Pair 03** (same family): NULL in WHERE drops rows, −2.73 %.",
               source=src + "03; Prompt 01 uses COALESCE(settled_amount, 0)", optional=True,
               src59=[34], transisi="Kasus 6: filter tanggal.")
    case_slide(d, 22, "Case 6 · Date filter: BETWEEN drops a day",
               question="How many claims were submitted in **March 2026**?",
               tables=[{"name": "claims", "w": 3.4, "col_w": [0.9, 2.5],
                        "rows": [["claim", "submitted_at"], ["C1", "2026-02-28 23:30"], ["C2", "2026-03-01 08:00"],
                                 ["C3", "2026-03-31 16:45"], ["C4", "2026-04-01 00:00"]]}],
               wrong_sql=("SELECT count(*) AS march_claims\n"
                          "FROM claims\n"
                          "WHERE submitted_at BETWEEN\n"
                          "    '2026-03-01' AND '2026-03-31';"),
               wrong_hl=[4], wrong_res=[["march_claims"], ["1"]], wrong_note="Ends 31 Mar 00:00: C3 lost.",
               right_sql=("SELECT count(*) AS march_claims\n"
                          "FROM claims\n"
                          "WHERE submitted_at >= '2026-03-01'\n"
                          "  AND submitted_at <  '2026-04-01';"),
               right_hl=[3, 4], right_res=[["march_claims"], ["2"]], right_note="Half-open: whole last day.",
               evidence="**Pair 05**: BETWEEN + time zone on TIMESTAMPTZ, −7.75 %.",
               source=src + "05; WORKED_EXAMPLES.md Example D", src59=[35], transisi="Kasus 7: data sensitif.")
    case_slide(d, 23, "Case 7 · Sensitive data: the total leaks names",
               question="Total claimed per customer.",
               tables=[{"name": "customers", "w": 3.7, "col_w": [1.25, 1.45, 1.0],
                        "rows": [["cust_key", "full_name", "region"], ["K1", "A. Wijaya", "JKT"],
                                 ["K2", "B. Santoso", "SBY"]]},
                       {"name": "claims", "w": 2.45, "col_w": [1.25, 1.2],
                        "rows": [["cust_key", "claimed"], ["K1", "100"], ["K2", "70"]]}],
               wrong_sql=("SELECT cu.full_name,\n"
                          "       sum(c.claimed) AS total\n"
                          "FROM claims c\n"
                          "JOIN customers cu USING (cust_key)\n"
                          "GROUP BY cu.full_name;"),
               wrong_hl=[1], wrong_res=[["full_name", "total"], ["A. Wijaya", "100"], ["B. Santoso", "70"]],
               wrong_note="Right numbers, names leak.",
               right_sql=("SELECT c.cust_key,\n"
                          "       sum(c.claimed) AS total\n"
                          "FROM claims c\n"
                          "GROUP BY c.cust_key;"),
               right_hl=[1, 4], right_res=[["cust_key", "total"], ["K1", "100"], ["K2", "70"]],
               right_note="Pseudonymous key, no PII.",
               evidence="**Pair 07** (actual): full_name → permission denied.",
               source=src + "07; 03_Database_Setup/sql/07_roles_and_grants.sql", src59=[36],
               transisi="Tujuh pola ini juga diukur di warehouse proyek.")

    # ------------------------------------------------------------------ 24 seven patterns measured
    s = new(d, "Seven patterns, measured on the project warehouse", SEC["FV"],
            "Project: 15_Execution_Evidence/05_sql/sql_pairs_validation.md; sql/wrong_vs_correct/pairs.yaml; "
            "15_Execution_Evidence/05_sql/pytest_sql.log")
    chips(s, ["ACTUAL EVIDENCE"])
    bot = TB(s, X0, 1.35, CONTENT_W, [["Pair", "Mistake (runs without error)", "Error vs reference", "Fix"],
                                      ["01", "INNER instead of LEFT JOIN", "−24.38 %", "LEFT JOIN from the full side"],
                                      ["02", "fact-to-fact fan-out", "+552.79 %", "aggregate each fact, then join"],
                                      ["03", "NULL in a predicate", "−2.73 %", "IS DISTINCT FROM / COALESCE"],
                                      ["04", "average of averages", "+192.15 %", "sum ÷ count at base grain"],
                                      ["05", "BETWEEN + time zone", "−7.75 %", "explicit zone + half-open range"],
                                      ["06", "DISTINCT on a measure", "−7.76 %", "DISTINCT only on business keys"],
                                      ["07", "sensitive columns", "DENIED", "pseudonymous id + masked view"]],
             col_w=[0.9, 4.0, 2.6, 4.6])
    CALLOUT(s, "Correctness before performance: each pair has an independent reference_sql · pytest 23 passed.",
            y=bot + 0.3, h=0.75, fill="green")
    set_notes(s, compose(24, "Peserta melihat tujuh pasangan salah/benar yang dieksekusi di warehouse dan cara "
                             "membuktikan kebenaran secara independen.", [37, 38],
                         "Bagaimana cek.py M2 memutuskan PASS atau FAIL?"))

    # ------------------------------------------------------------------ 25 cek flow + code
    s = new(d, "How cek.py M2 decides PASS or FAIL", SEC["FV"],
            "Project: 17_Praktikum/cek.py — cek_m2() lines 242–277 (condensed), jalankan_readonly(), qdf(), kolom(), "
            "dekat()")
    chips(s, ["TERMINAL / CLI", "VS CODE"])
    checks = ["**① Runs as msig_analyst without error?**\nFAIL → table or column not granted",
              "**② Columns product_line, claim_count, total_claimed?**\nFAIL → fix the aliases",
              "**③ Both sums = reference for 2026?**\nFAIL → check filter and grain"]
    for i, c in enumerate(checks):
        T(s, X0, 1.35 + i * 1.15, 5.7, 1.08, c, 18, fill="light", rounded=True, anchor="m")
    T(s, X0, 4.85, 5.7, 0.75, "✅ PASS: \"total cocok dengan perhitungan independen\"", 18, bold=True,
      color="white", fill="green", rounded=True, anchor="m")
    code = ("res = jalankan_readonly(sql, ROLE)\n"
            "ref = qdf(REF)  # count + sum, 2026\n"
            "need = {\"product_line\", \"claim_count\",\n"
            "        \"total_claimed\"}\n"
            "if need <= set(res[\"columns\"]):\n"
            "    n = sum(kolom(res, \"claim_count\"))\n"
            "    amt = sum(kolom(res, \"total_claimed\"))\n"
            "    ok = (dekat(n, ref.n[0]) and\n"
            "          dekat(amt, ref.amt[0]))")
    cb = CODE(s, 6.5, 1.35, 6.2, code, highlight=[5, 8, 9])
    T(s, 6.5, cb + 0.05, 6.2, 0.35, "cek.py · cek_m2(), Latihan M2.2 (condensed)", 16, color="grey", italic=True)
    CALLOUT(s, "It compares columns + grand totals with one reference query — not each group.", y=5.75)
    set_notes(s, compose(25, "Peserta memahami alur PASS/FAIL cek_m2() untuk M2.2 dan kodenya.", [39, 40],
                         "Seperti apa output nyatanya sebelum latihan dikerjakan?"))

    # ------------------------------------------------------------------ 26 cek output
    s = new(d, "cek.py M2 output before the exercises", SEC["FV"],
            "Execution: python 17_Praktikum/cek.py M2 (read-only), 2026-12-13, untouched latihan/ files; "
            "17_Praktikum/M2_AI_Assisted_SQL/LAB.md")
    chips(s, ["TERMINAL / CLI", "ACTUAL EVIDENCE"])
    out = ("$ python 17_Praktikum/cek.py M2\n"
           "✅ Metadata aman untuk AI sudah diekstrak\n"
           "✅ Metadata AI tidak memuat email/NIK\n"
           "❌ Latihan M2.2: kolom output sesuai\n"
           "     kolom: ['?column?']\n"
           "❌ M2.3 02_fanout: 14,006,451,720,084\n"
           "     seharusnya 2,207,552,930,015\n"
           "❌ M2.3 03_null: 14,871 vs 16,207\n"
           "❌ M2.3 05_tanggal: 1,064 vs 1,126\n"
           "✅ M2.4: hasil sama dengan query awal\n"
           "❌ M2.4: planner memakai index\n"
           "Ringkasan: 3 lulus, 5 gagal")
    CODE(s, X0, 1.35, 6.9, out)
    for i, (t, c) in enumerate([("✅ passed · ❌ failed, with a ↳ hint line (omitted here)", "light"),
                                ("8 lines, not 9: the M2.2 total check runs only after the columns are right",
                                 "light"),
                                ("Target after the lab: **9 lulus, 0 gagal**", "lt_green")]):
        T(s, 7.75, 1.35 + i * 1.3, 4.95, 1.15, t, 18, fill=c, rounded=True, anchor="m")
    T(s, 7.75, 5.3, 4.95, 0.9, "Reference values change after new pipeline runs.", 18, color="grey")
    set_notes(s, compose(26, "Peserta mengenali format output cek.py M2 dan arti ✅/❌.", [41],
                         "Apa yang dibuktikan cek.py — dan apa yang tidak?"))

    # ------------------------------------------------------------------ 27 limitation
    s = new(d, "What cek.py M2 proves — and what it cannot", SEC["FV"],
            "Project: 17_Praktikum/cek.py — cek_m2(); WORKED_EXAMPLES.md D.6; read-only re-run with "
            "12_Application/learning/sqlcheck.py m22_basic / m22_enhanced (2026-12-13)")
    chips(s, ["ILLUSTRATIVE EXAMPLE", "ACTUAL EVIDENCE"])
    TB(s, X0, 1.35, 6.2, [["Checked (M2.2)", "NOT checked"], ["runs as msig_analyst", "correct JOIN type"],
                          ["3 column names exist", "1 row per product_line"],
                          ["sum(claim_count) = reference", "value per product_line"],
                          ["sum(total_claimed) = reference", "duplicate / missing groups"]], col_w=[3.2, 3.0])
    T(s, 7.0, 1.35, 5.7, 1.3, "**Counter-example:** GROUP BY product_code, aliased as product_line → "
      "**12 rows** instead of 6.", 18, fill="lt_amber", rounded=True, anchor="m")
    TB(s, 7.0, 2.85, 5.7, [["Check", "Result"], ["grand totals 7,176 / 1,040,874,385,005", "PASS"],
                           ["cek.py M2", "LULUS"], ["groups 12 vs 6 (enhanced)", "FAIL"]], col_w=[4.3, 1.4],
       highlight_rows=[3], highlight_fill="lt_red")
    CALLOUT(s, "Passing cek.py M2 is necessary, not sufficient — read the SQL and reconcile per group.",
            y=5.6, h=0.85, fill="red")
    set_notes(s, compose(27, "Peserta memahami batas cek.py M2: kolom wajib + grand total vs satu referensi; bukan "
                             "bukti JOIN, grain, atau nilai per grup; bukan validator universal.", [42],
                         "Streamlit menambahkan cek per grup."))

    # ------------------------------------------------------------------ 28 streamlit
    s = new(d, "Streamlit M2 AI-SQL Validation: per-group checks", SEC["FV"],
            "Project: 12_Application/views/18_m2_sql_validation.py; 12_Application/learning/sqlcheck.py — "
            "run_readonly(), m22_basic(), m22_enhanced(); app.py section E")
    chips(s, ["STREAMLIT UI", "ACTUAL EVIDENCE"])
    T(s, X0, 1.35, CONTENT_W, 0.6, "127.0.0.1:8501 → **E. Workshop M1–M8 → M2 AI-SQL Validation** · tabs ① ② ③",
      18, fill="lt_blue", anchor="m")
    TB(s, X0, 2.15, 7.6, [["Check (sqlcheck.py)", "Wrong date", "product_code"],
                          ["grand totals (= cek_m2)", "FAIL", "PASS"], ["no duplicate groups", "PASS", "PASS"],
                          ["no missing groups", "PASS", "FAIL (6)"], ["no extra groups", "PASS", "FAIL (12)"],
                          ["rows = expected groups", "PASS", "FAIL"], ["per-group values", "FAIL", "FAIL"]],
       col_w=[3.8, 1.8, 2.0], highlight_rows=[6])
    T(s, 8.45, 2.15, 4.25, 3.2, "Same controls as cek.py plus a guard: msig_analyst, READ ONLY, 15 s, "
      "max 200 rows, ROLLBACK, one SELECT/WITH.", 18, fill="lt_amber", rounded=True)
    CALLOUT(s, "Not part of cek.py: the official PASS/FAIL stays cek.py M2.", y=5.75)
    set_notes(s, compose(28, "Peserta melihat halaman Streamlit sebagai enhanced validation per grup di atas "
                             "logika cek.py.", [43], "Uji pemahaman sebelum masuk ke optimasi."))

    # ------------------------------------------------------------------ 29 knowledge check (satu-satunya)
    s = new(d, "Knowledge check: secure, correct, optimized", SEC["FV"])
    qs = ["Why must \"row access DENIED\" be enforced by the database, not the Python code?",
          "Why does read-only access not remove privacy risk?",
          "A query returns 6 plausible rows and no error. Name two independent checks.",
          "Why is adding DISTINCT not a fix for a fan-out join?",
          "cek.py M2 says LULUS. Describe one wrong SQL that would still pass.",
          "What must be verified before calling a query 'optimized'?"]
    for i, q in enumerate(qs):
        yy = 1.35 + i * 0.8
        T(s, X0, yy, 0.7, 0.66, f"Q{i + 1}", 20, bold=True, color="white", fill="purple", align="c", anchor="m",
          rounded=True)
        T(s, 1.45, yy, 11.25, 0.66, q, 20, anchor="m", fill="light", inset=0.1)
    T(s, X0, 6.2, CONTENT_W, 0.35, "Answers: Trainer Teaching Guide (trainer only).", 16, color="grey",
      italic=True)
    set_notes(s, f"""TUJUAN: Mengecek pemahaman konteks aman, eksekusi terbatas, executes ≠ correct, dan optimasi.

CARA MEMBAWAKAN: Beri peserta sekitar 2 menit untuk berdiskusi berpasangan, lalu minta 2–3 jawaban. Q1–Q2 menguji bagian D (konteks aman, eksekusi terbatas), Q3–Q5 menguji bagian F (executes ≠ correct, batas cek.py M2), Q6 menjadi jembatan ke bagian G (optimasi). Poin diskusi ada di Trainer Teaching Guide (khusus trainer) — tidak ada di slide maupun notes ini.

Slide ini menggantikan tiga knowledge check versi sebelumnya (konteks aman, executes ≠ correct, dan ringkasan).

TRANSISI: SQL sudah benar. Sekarang: apakah juga efisien?

DURASI: {fmt_min(MIN[29])} menit""")

    # ------------------------------------------------------------------ 30 execution plan
    s = new(d, "Reading a real execution plan (B2)", SEC["G"],
            "PostgreSQL docs — Using EXPLAIN; Statistics Used by the Planner; Project: 15_Execution_Evidence/05_sql/"
            "plans/B2_non_sargable_*.json")
    chips(s, ["ACTUAL EVIDENCE"])
    CARD(s, X0, 1.35, 5.95, 2.6, "Baseline · 24.08 ms", ["to_char(submission_date) BETWEEN …",
                                                         "Seq Scan on claims", "57,167 rows removed per process"],
         accent="red", fill="lt_red", bullets=True)
    CARD(s, 6.75, 1.35, 5.95, 2.6, "Optimized · 0.088 ms", ["submission_date >= … AND < …",
                                                            "Index Scan ix_bench_claims_subdate",
                                                            "same result, 137× faster"],
         accent="green", fill="lt_green", bullets=True)
    T(s, X0, 4.15, CONTENT_W, 1.15, "**EXPLAIN** shows the estimated plan without running it. **EXPLAIN ANALYZE** "
      "runs it and reports actual rows and time — use the benchmark DB and wrap writes in a rollback.", 18,
      fill="light", rounded=True, anchor="m")
    CALLOUT(s, "The index existed in both — the function on the column made it unusable.", y=5.6)
    set_notes(s, compose(30, "Peserta memahami cara database mengeksekusi SQL dan membaca plan nyata B2 "
                             "(non-sargable vs sargable).", [6, 45, 46], "Berapa besar perbaikannya di semua kasus?"))

    # ------------------------------------------------------------------ 31 measured results
    s = new(d, "Measured before-and-after results", SEC["G"],
            "Project: 15_Execution_Evidence/05_sql/benchmark_results.md / .json; step06c_benchmark_sql.py")
    chips(s, ["ACTUAL EVIDENCE"])
    bot = TB(s, X0, 1.35, CONTENT_W, [["Case", "Pattern", "Baseline ms", "Optimized ms", "Speed-up"],
                                      ["B1", "index for a selective lookup", "6.40", "0.19", "33.68×"],
                                      ["B2", "sargable range filter", "23.32", "0.17", "137.18×"],
                                      ["B3", "remove joins / SELECT *", "21.45", "20.89", "1.03×"],
                                      ["B3b", "fewer columns to client", "376.02", "41.21", "9.12×"],
                                      ["B4", "window, not correlated", "272.67", "93.17", "2.93×"],
                                      ["B5", "pre-aggregation", "31.63", "0.16 (+32.4 build)", "197.69×"]],
             col_w=[1.0, 4.5, 1.9, 2.8, 1.9], highlight_rows=[3])
    T(s, X0, bot + 0.1, CONTENT_W, 0.4, "Synthetic DB: claims 172,576 · PostgreSQL 16.14, Mac arm64 · same result in "
      "every case.", 16, color="grey")
    CALLOUT(s, "B3: no measurable gain (1.03×). Measure — do not assume a rewrite is faster.", y=5.75,
            fill="amber")
    set_notes(s, compose(31, "Peserta membaca hasil benchmark terukur dan bottleneck umum beserta perbaikannya.",
                         [47, 48], "Di mana peran AI dalam optimasi?"))

    # ------------------------------------------------------------------ 32 AI plan analysis
    s = new(d, "AI-assisted plan analysis: hypothesis, then proof", SEC["G"],
            "PostgreSQL docs — Using EXPLAIN; Project: 05_AI_Assisted_SQL/step06c_benchmark_sql.py (warm-up + N runs, "
            "result hash)")
    CARD(s, X0, 1.35, 5.4, 3.0, "Ask AI to…", ["explain the plan in plain words", "spot likely bottlenecks",
                                               "propose a rewrite or an index"], accent="purple", fill="lt_purple",
         bullets=True)
    loop = ["1 Baseline", "2 Capture plan", "3 Measure", "4 Hypothesis", "5 Implement", "6 Re-run",
            "7 Same result?", "8 Compare"]
    for i, t in enumerate(loop):
        x = 6.3 + (i % 2) * 3.25
        y = 1.35 + (i // 2) * 0.76
        T(s, x, y, 3.1, 0.62, t, 18, bold=True, fill="lt_teal", rounded=True, anchor="m", align="c")
    CALLOUT(s, "Security review first: plans can contain literal filter values — redact before using an external AI.",
            y=4.65, h=0.9, fill="red")
    set_notes(s, compose(32, "Peserta memakai AI sebagai pembuat hipotesis optimasi, lalu membuktikannya dengan loop "
                             "bukti.", [49], "Hasilnya: Optimized SQL Patterns, output resmi M2."))

    # ------------------------------------------------------------------ 33 patterns
    s = new(d, "Optimized SQL Patterns (M2 output)", SEC["G"],
            "Project: benchmark_results.md; sql_pairs_validation.md; full catalogue: M2_Optimized_SQL_Patterns.md")
    TB(s, X0, 1.35, CONTENT_W, [["Pattern", "Rule", "Evidence"],
                                ["Grain-aware joins", "aggregate each fact, then join", "pair 02"],
                                ["Sargable range filters", "half-open range, explicit zone", "B2 · pair 05"],
                                ["Index selective lookups", "B-tree on the filter column", "B1"],
                                ["Project needed columns", "no SELECT * to the client", "B3b (B3: no gain)"],
                                ["Window, not correlated", "compute each partition once", "B4"],
                                ["Pre-aggregate for reads", "summary table, mind freshness", "B5"],
                                ["NULL-safe logic", "IS DISTINCT FROM, COALESCE, NULLIF", "pair 03"],
                                ["Weighted aggregates", "sum ÷ count at base grain", "pair 04"],
                                ["DISTINCT on keys only", "never on measures", "pair 06"],
                                ["Privacy-safe projection", "masked views, pseudonymous ids", "pair 07"]],
       col_w=[3.6, 5.3, 3.2], row_h=0.42)
    set_notes(s, compose(33, "Peserta mengenal sepuluh pola SQL teroptimasi beserta buktinya.", [50],
                         "Apakah pola ini berlaku di semua platform?"))

    # ------------------------------------------------------------------ 34 dialects
    s = new(d, "One question, three dialects: test on the target", SEC["H"],
            "Project: 05_AI_Assisted_SQL/dialects/*; dialect_examples_postgresql.json; Oracle SQL Language Reference — "
            "Nulls; BigQuery docs — Optimize query computation")
    chips(s, ["ACTUAL EVIDENCE"])
    TB(s, X0, 1.35, CONTENT_W, [["Topic", "PostgreSQL 16", "Oracle 19c+", "BigQuery"],
                                ["Status", "executed · 9/9 PASS", "reference only", "reference only"],
                                ["Month start", "date_trunc('month', d)", "TRUNC(d, 'MM')", "DATE_TRUNC(d, MONTH)"],
                                ["Empty string", "'' ≠ NULL", "'' treated as NULL", "'' ≠ NULL"],
                                ["Pagination", "LIMIT / OFFSET", "OFFSET … FETCH", "LIMIT (scan still billed)"],
                                ["Main lever", "indexes + plans", "indexes + DBMS_XPLAN", "columns, partitions"]],
       col_w=[2.3, 3.3, 3.2, 3.3])
    CALLOUT(s, "State the dialect in every prompt. An index tip for PostgreSQL may not apply to BigQuery.",
            y=4.4, h=0.9)
    set_notes(s, compose(34, "Peserta tahu perbedaan dialek dan model biaya PostgreSQL, Oracle, BigQuery.", [51, 52],
                         "Sekarang praktik: tiga demo, lalu lab."))

    # ------------------------------------------------------------------ 35–37 demos
    demo(d, 35, "Demo 1 — Safe metadata extraction (step06)",
         "prove the AI context holds structure only; the database refuses rows.",
         "M1 done (warehouse loaded) · VS Code terminal at repo root · venv active.",
         [("Step 1 — Open file", "VS CODE", "`step06_extract_metadata.py`: ALLOWLIST, WAREHOUSE_RESTRICTED"),
          ("Step 2 — Review logic", "VS CODE", "`extract()` → `denied_row_access()` → `inspect()`, then "
                                               "`sanitize()`, `leak_check()`"),
          ("Step 3 — Execute", "TERMINAL / CLI", "`python 05_AI_Assisted_SQL/step06_extract_metadata.py`"),
          ("Step 4 — Inspect output", "TERMINAL / CLI", "PASS · DENIED ×2 · 24 / 299 / 28 · CLEAN"),
          ("Step 5 — Validate", "TERMINAL / CLI", "`python 17_Praktikum/cek.py M2` → two metadata lines ✅"),
          ("Step 6 — Interpret", "VS CODE", "open approved `database_schema.md`: names and types, no values")],
         "Project: 17_Praktikum/M2_AI_Assisted_SQL/LAB.md (M2.1); step06_extract_metadata.py; cek.py cek_m2()",
         [54], "Trainer mendemokan ekstraksi metadata yang aman.", "Demo 2: dari prompt ke SQL AI terverifikasi.")
    demo(d, 36, "Demo 2 — From prompt to verified AI SQL (M2.2)",
         "safe prompt → AI draft → restricted run → independent comparison.",
         "Demo 1 done · an AI chat open · never paste .env, passwords or results.",
         [("Step 1 — Build prompt", "TERMINAL / CLI", "`python 17_Praktikum/M2_AI_Assisted_SQL/buat_prompt.py` → "
                                                      "leak check BERSIH"),
          ("Step 2 — Review prompt", "VS CODE", "`latihan/m2_prompt_siap_tempel.md`: context + question + 3 tables"),
          ("Step 3 — Ask the AI", "BROWSER", "paste the prompt; copy only the SQL into `m2_sql_dari_ai.sql`"),
          ("Step 4 — Run read-only", "TERMINAL / CLI", "`python 17_Praktikum/jalankan_sql.py` … `--tampil`"),
          ("Step 5 — Validate", "TERMINAL / CLI", "`python 17_Praktikum/cek.py M2` → two \"Latihan M2.2\" lines"),
          ("Step 6 — Interpret", "VS CODE", "still read the SQL: date column, join type, grain")],
         "Project: 17_Praktikum/M2_AI_Assisted_SQL/LAB.md (M2.2); buat_prompt.py; jalankan_sql.py; cek.py",
         [55], "Peserta menjalankan loop penuh M2.2.", "Demo 3: cek per grup di Streamlit.")
    demo(d, 37, "Demo 3 — Streamlit per-group validation",
         "compare the cek.py-style grand total with per-group reconciliation.",
         "`make app` running (127.0.0.1:8501) · m2_sql_dari_ai.sql holds real SQL.",
         [("Step 1 — Open", "BROWSER", "sidebar **E. Workshop M1–M8 → M2 AI-SQL Validation**"),
          ("Step 2 — Review", "STREAMLIT UI", "tab ①: question, internal vs approved metadata, prompt, SQL"),
          ("Step 3 — Execute", "STREAMLIT UI", "**▶ Jalankan SQL AI + referensi (read-only)**"),
          ("Step 4 — Inspect", "STREAMLIT UI", "steps 9–13: SQL output, reference, comparison, PASS/FAIL"),
          ("Step 5 — Validate", "STREAMLIT UI", "tab ③: **▶ Jalankan enhanced validation pada SQL M2.2 "
                                                "(read-only)**"),
          ("Step 6 — Interpret", "TERMINAL / CLI", "totals PASS, groups FAIL ⇒ wrong SQL; status = cek.py M2")],
         "Project: 12_Application/views/18_m2_sql_validation.py; learning/sqlcheck.py; Makefile target app",
         [56], "Trainer menunjukkan perbedaan cek grand total dan rekonsiliasi per grup.",
         "Ringkasan lab yang akan dikerjakan peserta.")

    # ------------------------------------------------------------------ 38 hands-on
    s = new(d, "M2 hands-on: what you will run and verify", SEC["J"],
            "Project: 17_Praktikum/M2_AI_Assisted_SQL/LAB.md; buat_prompt.py; latihan/*.sql; 17_Praktikum/cek.py")
    chips(s, ["TERMINAL / CLI", "VS CODE", "STREAMLIT UI"])
    TB(s, X0, 1.35, CONTENT_W, [["Lab", "Run", "Observe"],
                                ["M2.1", "`step06_extract_metadata.py`", "row access DENIED, leak check CLEAN"],
                                ["M2.2", "`buat_prompt.py` → AI → `m2_sql_dari_ai.sql`", "columns + grand total"],
                                ["M2.3", "`step06b_validate_sql_pairs.py`", "fan-out ≈ +553 %, no error"],
                                ["M2.3", "fix `latihan/m2_perbaiki_02_fanout.sql`", "cek.py ❌ → ✅"],
                                ["M2.4", "`latihan/m2_optimasi.sql`", "same result + index used"]],
       col_w=[1.1, 6.3, 4.7])
    T(s, X0, 4.4, 5.95, 1.3, "**20 minutes in class:** Demos 1–3, then M2.2 and one M2.3 fix. LAB.md plans "
      "≈ 90 minutes in total.", 18, fill="lt_amber", rounded=True, anchor="m")
    T(s, 6.75, 4.4, 5.95, 1.3, "**Target:** `python 17_Praktikum/cek.py M2` → 9 lulus, 0 gagal.", 18,
      fill="lt_green", rounded=True, anchor="m")
    set_notes(s, compose(38, "Peserta tahu apa yang dijalankan di lab dan apa yang diamati.", [57],
                         "Rangkuman dan jembatan ke M3."))

    # ------------------------------------------------------------------ 39 summary + next
    s = new(d, "Key takeaways and next: M3 Data Quality", SEC["K"],
            "Project: 05_AI_Assisted_SQL (all), 17_Praktikum/M2_AI_Assisted_SQL")
    flow = [("UNDERSTAND", "blue"), ("PROTECT", "red"), ("WRITE", "purple"), ("REVIEW", "blue"),
            ("VALIDATE", "green"), ("OPTIMIZE", "navy"), ("DELIVER", "teal")]
    fw = (CONTENT_W - 6 * 0.15) / 7
    for i, (t, c) in enumerate(flow):
        T(s, X0 + i * (fw + 0.15), 1.35, fw, 0.6, t, 16, bold=True, color="white", fill=c, align="c", anchor="m",
          rounded=True, inset=0.03)
    T(s, X0, 2.2, CONTENT_W, 1.8, ["**WRITE:** approved context and explicit definitions before generating SQL",
                                   "**REVIEW:** executes ≠ correct — reconcile with an independent reference",
                                   "**OPTIMIZE:** read the plan, measure, prove the same result"], 20,
      bullets=True)
    CALLOUT(s, "AI can generate SQL, but Data Engineers remain responsible for correctness, performance, security "
               "and business meaning.", y=4.2, h=0.95)
    T(s, X0, 5.35, CONTENT_W, 0.95, "**Next — M3: Data Quality & Anomaly Detection.** Correct SQL can still read "
      "missing, duplicate or unusual data.", 18, fill="lt_teal", rounded=True, anchor="m")
    set_notes(s, compose(39, "Merangkum WRITE/REVIEW/OPTIMIZE, workflow terintegrasi, dan menjembatani ke M3.",
                         [53, 58], "M3: bisakah datanya sendiri dipercaya?"))

    # ------------------------------------------------------------------ 40 references
    s = new(d, "References", SEC["R"] + OPT, "Full list with URLs and DOIs: M2_Reference_Register.md")
    left = ["[1] PostgreSQL docs — Using EXPLAIN", "[2] PostgreSQL docs — Planner statistics",
            "[3] PostgreSQL docs — Indexes, multicolumn", "[4] SQLAlchemy 2.0 — Reflection (Inspector)",
            "[5] Claude Code docs — Settings; Data usage", "[6] OWASP LLM02:2025 Sensitive Information"]
    right = ["[7] NIST AI 100-1 (2023), AI RMF 1.0", "[8] Oracle SQL Tuning Guide; SQL Ref. Nulls",
             "[9] BigQuery docs — compute; clustered tables", "[10] Yu et al. 2018 Spider; Li et al. 2023 BIRD",
             "[11] Kimball & Ross 2013; Reis & Housley 2022", "[12] Project: 05_AI_Assisted_SQL, 15_Execution_"
                                                               "Evidence/05_sql, 17_Praktikum/M2"]
    T(s, X0, 1.4, 5.95, 4.6, left, 18)
    T(s, 6.75, 1.4, 5.95, 4.6, right, 18)
    set_notes(s, compose(40, "Sumber yang bisa diverifikasi.", [59], "—"))

    # ------------------------------------------------------------------ urutan final & nomor slide
    for sl in list(d.slides):
        if sl not in _ORDER:
            d.delete(sl)
    for i, sl in enumerate(_ORDER):
        d.move(sl, i)
    for sl in d.slides[1:]:
        if not any(ph.placeholder_format.type == 13 for ph in sl.placeholders):
            sl.shapes._spTree.append(copy.deepcopy(numtpl_el))
    assert len(d.slides) == 40, len(d.slides)
    # toolkit quirk: add_code/add_text("") meninggalkan run kosong 20 pt di baris pertama → tinggi baris 1 ikut 20 pt.
    for sl in d.slides:
        for sh in sl.shapes:
            if sh.has_text_frame:
                for para in sh.text_frame.paragraphs:
                    runs = para.runs
                    if len(runs) > 1:
                        for r in runs:
                            if r.text == "":
                                r._r.getparent().remove(r._r)
    real = [e for e in FIT_ERRORS if not e.startswith("@@")]
    FIT_ERRORS[:] = [e for i, e in enumerate(FIT_ERRORS) if not e.startswith("@@") or
                     (i + 1 < len(FIT_ERRORS) and not FIT_ERRORS[i + 1].startswith("@@"))]
    if real:
        raise SystemExit("FIT-CHECK GAGAL:\n  " + "\n  ".join(FIT_ERRORS))
    return d.save(OUT)


if __name__ == "__main__":
    p = build()
    from pptx import Presentation
    print(f"OK {p.relative_to(ROOT)} · {len(Presentation(str(p)).slides)} slides")

    # Versi Bahasa Indonesia (GUIDE ADDENDUM): layout identik, teks dari build/id_translations.json.
    from translate_deck import build_id  # sys.path sudah memuat 18_Presentation_Tools
    build_id(OUT, HERE / "id_translations.json", ID_PATH)
