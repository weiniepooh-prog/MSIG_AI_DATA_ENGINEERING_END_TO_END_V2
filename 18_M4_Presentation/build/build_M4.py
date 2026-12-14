"""build_M4.py — regenerate the M4 deck (English + Bahasa Indonesia) from the baseline. Reproducible, idempotent.

Pemakaian (repo root, python3 sistem dengan python-pptx >= 1.0):
    python3 18_M4_Presentation/build/build_M4.py

Input : 18_M4_Presentation/build/baseline/M4_Pipeline_Reliability_MSIG.pptx (deck sebelum enhancement — JANGAN diubah)
        18_M4_Presentation/build/notes_src.json   (speaker notes Bahasa Indonesia per topik, sumber penggabungan notes)
        18_M4_Presentation/build/id_translations.json (kamus EN→ID untuk deck _ID)
Output: 18_M4_Presentation/M4_Pipeline_Reliability_MSIG.pptx     (deck resmi, teks slide English)
        18_M4_Presentation/M4_Pipeline_Reliability_MSIG_ID.pptx  (layout identik, teks slide Bahasa Indonesia)
        18_M4_Presentation/build/slide_meta.json (judul, section, menit, notes per slide → dipakai untuk Markdown)

Versi ini (ADDENDUM 3, 2026-12-13): deck dipadatkan menjadi 38 slide (maks 40) dengan sistem tipografi tunggal —
judul 30 pt satu baris, body 18–20 pt, tabel/kode/label diagram ≥ 16 pt, chip/legend/footer 10–12 pt. Semua slide
konten dibangun ulang sebagai slide bersih; hanya cover baseline yang dipertahankan. Detail yang dipotong dari slide
dipindah ke speaker notes, M4_Slide_Storyboard.md, dan M4_Trainer_Teaching_Guide.md.
Jawaban knowledge check TIDAK ada di slide/notes (deck ikut paket peserta) — ada di M4_Trainer_Teaching_Guide.md §9.

Sumber angka (diverifikasi read-only 2026-12-13): msig_de/runtime.py, pipeline.py, warehouse.py, exporter.py,
logging_utils.py; 00_Project_Configuration/config.yaml › pipeline; 13_Infrastructure/prometheus/*.yml;
13_Infrastructure/grafana/dashboards/*.json; 15_Execution_Evidence/04_fundamentals/step04_full_load_stdout.json,
11_scenarios/scenario_{A,B,C,D}.json, 11_scenarios_run1.log, 07_reliability/*.json; live curl 127.0.0.1:9108/metrics.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from lxml import etree
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "18_Presentation_Tools"))
from msig_deck import (X0, CONTENT_W, Deck, add_arrow, add_callout, add_card, add_chip, add_code,  # noqa: E402
                       add_legend, add_node, add_table, add_text, connect, rgb, set_notes, slide_title)

BASELINE = HERE / "baseline" / "M4_Pipeline_Reliability_MSIG.pptx"
OUT = ROOT / "18_M4_Presentation" / "M4_Pipeline_Reliability_MSIG.pptx"
META_OUT = HERE / "slide_meta.json"
NOTES_SRC = json.loads((HERE / "notes_src.json").read_text(encoding="utf-8"))
SHOT = ROOT / "15_Execution_Evidence" / "screenshots"
GUIDE = "M4_Trainer_Teaching_Guide.md"
E = 914400
BODY, SMALL = 20, 18          # body text; minimum body
TAB = 16                      # tables, code, diagram labels


# ============================================================================================ helpers lokal
def chips(slide, labels, *, y=0.15, right=12.7, size=11):
    """Context chip / evidence tag rata kanan di area header (di atas judul)."""
    x = right
    for lab in reversed(labels):
        w = max(1.2, 0.1 * len(lab) + 0.35)
        x -= w
        add_chip(slide, x, y, lab, w=w, size=size)
        x -= 0.1


def line(slide, x1, y1, x2, y2, *, color="grey", width=1.5, dashed=False):
    """Garis lurus tanpa kepala panah (sumbu timeline / penanda)."""
    cn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    cn.line.color.rgb = rgb(color)
    cn.line.width = Pt(width)
    if dashed:
        etree.SubElement(cn.line._get_or_add_ln(), qn("a:prstDash"), val="dash")
    return cn


def box(slide, x, y, w, h, fill, *, line_color=None, shape=MSO_SHAPE.RECTANGLE, flip_h=False):
    """Bentuk polos berwarna (bar timeline, segitiga freshness)."""
    sh = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = rgb(fill)
    if line_color:
        sh.line.color.rgb = rgb(line_color)
        sh.line.width = Pt(1)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    if flip_h:
        sh._element.spPr.find(qn("a:xfrm")).set("flipH", "1")
    return sh


def node(slide, x, y, w, h, kind, label, sub=None, *, size=TAB):
    """Node diagram (bentuk NODE_KINDS) dengan sub-teks proporsional ≥ 16 pt (bukan Menlo agar muat)."""
    sh = add_node(slide, x, y, w, h, kind, label, size=size)
    if sub:
        p = sh.text_frame.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = sub
        r.font.size = Pt(TAB)
        r.font.color.rgb = rgb("grey")
    return sh


def flow(slide, items, *, y, h, x0=X0, total_w=CONTENT_W, gap=0.45):
    """Alur horizontal node → node (tanpa label panah kecil). items = [(kind, label, sub)]."""
    n = len(items)
    w = (total_w - gap * (n - 1)) / n
    out = []
    for i, it in enumerate(items):
        kind, label, sub = (list(it) + [None])[:3]
        out.append(node(slide, x0 + i * (w + gap), y, w, h, kind, label, sub))
    for a, b in zip(out, out[1:]):
        connect(slide, a, b)
    return out


def pic(slide, path, x, y, w, *, crop_bottom=0.0, crop_right=0.0, crop_top=0.0, crop_left=0.0):
    """Screenshot evidence dengan crop proporsional (0..1)."""
    p = slide.shapes.add_picture(str(path), Inches(x), Inches(y), width=Inches(w))
    p.crop_bottom, p.crop_right, p.crop_top, p.crop_left = crop_bottom, crop_right, crop_top, crop_left
    # pertahankan lebar, sesuaikan tinggi dengan crop
    p.height = int(p.height * (1 - crop_bottom - crop_top) / max(1e-6, (1 - crop_right - crop_left)))
    p.line.color.rgb = rgb("lt_grey")
    return p


def demo(title, section, *, objective, prerequisite, steps, source):
    """Slide demo 7 langkah (spec §11) dengan tipografi deck ini (≥ 16 pt)."""
    s = new(title, section, source)
    add_text(s, X0, 1.3, 5.95, 0.72, f"**Goal:** {objective}", size=TAB, fill="lt_blue", rounded=True, anchor="m")
    add_text(s, 6.75, 1.3, 5.95, 0.72, f"**Before:** {prerequisite}", size=TAB, fill="lt_amber", rounded=True,
             anchor="m")
    top, row = 2.12, (6.55 - 2.12) / len(steps)
    for i, (lab, chip, instr) in enumerate(steps):
        yy = top + i * row
        add_text(s, X0, yy, 2.55, row - 0.07, lab, size=TAB, bold=True, color="white", fill="teal", anchor="m",
                 rounded=True, inset=0.05)
        add_chip(s, 3.25, yy + (row - 0.36) / 2, chip, w=1.75, size=11)
        add_text(s, 5.1, yy, 7.6, row - 0.07, instr, size=TAB, anchor="m", fill="light", inset=0.06)
    return s


SLIDES = []          # (slide, key, minutes, meta)


def new(title, section, source=None):
    assert len(title) <= 55, f"judul > 55 karakter: {title!r}"
    return d.new_slide(title, section, source=source)


def reg(s, key, minutes, notes, meta):
    """Daftarkan slide: notes = dict (key notes → isi) sudah final; meta untuk storyboard."""
    SLIDES.append((s, key, minutes, notes, meta))


# ============================================================================================ notes
ORDER = ['TUJUAN', 'PEMBUKA', 'KONSEP UTAMA & YANG DIJELASKAN', 'ALASAN FUNDAMENTAL', 'MEKANISME TEKNIS',
         'CARA MEMBACA VISUAL', 'CONTOH ASURANSI / PROYEK', 'KATA KUNCI YANG DITEKANKAN', 'PERTANYAAN KE PESERTA',
         'PERTANYAAN PESERTA & JAWABAN', 'MISKONSEPSI UMUM', 'TRANSISI']


def merge(srcs, **over):
    """Gabungkan notes beberapa slide versi 59 (notes_src.json) menjadi satu set notes; override per key."""
    out = {}
    for k in ORDER:
        if k == "CARA MEMBACA VISUAL":      # visual lama tidak berlaku lagi (slide dibangun ulang)
            continue
        vals = [NOTES_SRC[f"v59_{n:02d}"]["notes"].get(k) for n in srcs]
        vals = [v for v in vals if v]
        if not vals:
            continue
        if k in ("TRANSISI",):
            out[k] = vals[-1]
        elif k in ("PEMBUKA", "TUJUAN") and len(vals) > 1:
            out[k] = vals[0] + " " + " ".join(vals[1:])
        else:
            seen, keep = set(), []
            for v in vals:
                if v not in seen:
                    seen.add(v)
                    keep.append(v)
            out[k] = " ".join(keep)
    alias = {"KONSEP": "KONSEP UTAMA & YANG DIJELASKAN", "CONTOH": "CONTOH ASURANSI / PROYEK",
             "VISUAL": "CARA MEMBACA VISUAL", "MEKANISME": "MEKANISME TEKNIS", "PERTANYAAN": "PERTANYAAN KE PESERTA",
             "MISKONSEPSI": "MISKONSEPSI UMUM", "KATA_KUNCI": "KATA KUNCI YANG DITEKANKAN",
             "QA": "PERTANYAAN PESERTA & JAWABAN"}
    for k, v in over.items():
        key = alias.get(k, k)
        if v is None:
            out.pop(key, None)
        else:
            out[key] = v
    return out


# ============================================================================================ build
d = Deck(BASELINE)
BASE = list(d.slides)
COVER = BASE[0]
for sh in COVER.shapes:          # cover: run < 16 pt dinaikkan (kecuali disclaimer = footer)
    if not sh.has_text_frame or sh.text_frame.text.startswith("All data"):
        continue
    for p_ in sh.text_frame.paragraphs:
        for r_ in p_.runs:
            if r_.font.size is not None and r_.font.size.pt < 16:
                r_.font.size = Pt(16)
reg(COVER, "cover", 0.5, merge([1]), dict(objective="Open M4 as the closing module of Day 1.",
                                            visual="Baseline cover (title, schedule, synthetic disclaimer).",
                                            lab="—", doc="—"))

# ---------------------------------------------------------------- 2 objectives + position
s = new("What you will learn in M4 — and why it matters", "Introduction",
        "Official M4 syllabus (MSIG × MAXY); 17_Praktikum/M4_Pipeline_Reliability/LAB.md §2; msig_de/pipeline.py")
add_text(s, X0, 1.35, CONTENT_W, 0.62, "Central question: how do we keep pipelines reliable, detect failures early "
         "and recover safely?", size=SMALL, italic=True, fill="lt_grey", rounded=True, anchor="m", align="c")
add_text(s, X0, 2.15, CONTENT_W, 2.3, [
    "1. Tell apart **SLA vs timeout**, **freshness vs duration**, **retry vs rerun**, **metric vs alert**.",
    "2. Trace one number from a task to a **Grafana panel** and a **Prometheus alert**.",
    "3. Judge from evidence whether a run is **safe to trust**.",
    "4. Draft the **Monitoring Dashboard Concept** — the module output."], size=BODY, para_space=8)
flow(s, [("script", "M1 extract"), ("script", "M3 quality gate"), ("script", "publish + reconcile"),
         ("database", "monitoring.*"), ("service", "observe + alert")], y=4.75, h=0.9)
add_legend(s, ["script", "database", "service"], y=6.05)
reg(s, "objectives", 2, merge([2, 3], TRANSISI="Mulai dari konteks bisnis: kualitas data saja tidak cukup."),
    dict(objective="State the central question, four learning objectives and M4's place in the pipeline.",
         visual="Question banner, four objectives, five-node flow with node-kind legend.", lab="LAB.md §2",
         doc="16_Technical_Documentation/reliability_and_observability.md §1–2"))

# ---------------------------------------------------------------- 3 business context
s = new("Reliable data must also arrive — complete and on time", "A. Business Context",
        "Illustrative scenario; project evidence: 15_Execution_Evidence/11_scenarios/scenario_D.json")
chips(s, ["ILLUSTRATIVE EXAMPLE"])
fl = flow(s, [("database", "Source DB down"), ("script", "Extract fails"), ("database", "Staging incomplete"),
              ("database", "Warehouse not updated"), ("ui", "Report shows yesterday")], y=1.4, h=1.0, gap=0.35)
fl[-1].fill.fore_color.rgb = rgb("lt_red")
add_card(s, X0, 2.75, 5.9, 1.75, "M3 · Data quality", "Is the data trustworthy?", accent="teal", body_size=BODY)
add_card(s, 6.8, 2.75, 5.9, 1.75, "M4 · Pipeline reliability", "Does trustworthy data arrive complete and on time "
         "— every run?", accent="blue", body_size=BODY)
add_chip(s, X0, 4.85, "ACTUAL EVIDENCE")
add_text(s, 2.75, 4.72, 9.95, 0.6, "Scenario D: publish failed → fact_claim **17,820** before and after, watermark "
         "unchanged, rerun SUCCESS.", size=SMALL, anchor="m")
add_callout(s, "Business impact: late claims reporting, decisions on stale numbers, extra investigation.", y=5.65,
            h=0.75, size=SMALL)
reg(s, "business", 3, merge([4, 5]), dict(objective="Separate data quality from pipeline reliability with a failure "
                                                    "chain and real scenario D evidence.",
                                          visual="Five-node failure chain, two pillar cards, evidence strip.",
                                          lab="LAB.md §1", doc="reliability_and_observability.md §3.A"))

# ---------------------------------------------------------------- 4 reliability + failure categories
s = new("Reliability: the expected data, on time, every run", "B. Reliability Fundamentals",
        "Beyer et al. (2016) SRE; project: msig_de/runtime.py (_is_transient), pipeline.py, scenario_B.json, "
        "scenario_D.json, alert_rules.yml")
add_text(s, X0, 1.35, CONTENT_W, 0.7, "**Reliability** = consistently delivering the expected output within agreed "
         "time and quality limits. Each failure type needs its own response:", size=SMALL)
add_table(s, X0, 2.25, CONTENT_W, [
    ["Failure type", "Project example", "Response"],
    ["Source", "transient connection reset in extract", "retry (automatic)"],
    ["Data quality", "gate FAIL in scenario B", "block + quarantine"],
    ["Processing / access", "permission denied on publish (scenario D)", "fail → fix → rerun"],
    ["Contract", "missing column (schema_validation)", "stop, no retry"],
    ["Infrastructure", "exporter cannot read the database", "alert ExporterDatabaseDown"],
], col_w=[2.9, 5.6, 3.6], size=TAB, row_h=0.55)
add_callout(s, "Available ≠ reliable: a pipeline can start daily and still deliver late or incomplete data.",
            y=5.75, h=0.7, size=SMALL)
reg(s, "reliability", 3, merge([6, 7]), dict(objective="Define reliability and map five failure types to project "
                                                       "examples and responses.",
                                             visual="Definition line + failure/response table.", lab="LAB.md §3",
                                             doc="reliability_and_observability.md §2"))

# ---------------------------------------------------------------- 5 SLI SLO SLA
s = new("SLI, SLO, SLA — measure, target, commit", "B. Reliability Fundamentals",
        "Beyer et al. (2016) SRE ch. 4; Beyer et al. (2018) SRE Workbook ch. 2; project: config.yaml › pipeline")
chips(s, ["ILLUSTRATIVE EXAMPLE"])
for i, (t, b, col) in enumerate([("SLI — measure", "share of daily runs published before 08:00", "blue"),
                                 ("SLO — target", "≥ 99% of runs on time per quarter", "teal"),
                                 ("SLA — commit", "formal promise with consequences", "navy")]):
    add_card(s, X0 + i * 4.1, 1.4, 3.9, 2.1, t, b, accent=col, body_size=BODY)
add_text(s, X0, 3.8, CONTENT_W, 1.5, [
    "**Project thresholds** (training config, not MSIG commitments): `duration_sla_seconds` 300 · "
    "`freshness_sla_hours` 26",
    "**MTTD / MTTR** (time to detect / recover): concept only — not computed in the project"], size=SMALL,
    para_space=10)
add_callout(s, "No target without a measurement: define the SLI first, then the alert.", y=5.6, h=0.7, size=SMALL)
reg(s, "sli", 2.5, merge([8]), dict(objective="Define SLI, SLO, SLA and name the project thresholds honestly.",
                                    visual="Three-card ladder + project threshold lines.", lab="LAB.md §3",
                                    doc="reliability_and_observability.md §3.G.3 (SLA)"))

# ---------------------------------------------------------------- 6 vocabulary
s = new("Reliability vocabulary — and where it lives in code", "B. Reliability Fundamentals",
        "msig_de/runtime.py; logging_utils.py; warehouse.py (reconcile); exporter.py; config.yaml › pipeline; "
        "13_Infrastructure/prometheus/alert_rules.yml")
add_table(s, X0, 1.35, CONTENT_W, [
    ["Term", "Meaning", "In this project"],
    ["Logging", "one record per event", "`log_event()` → JSON lines"],
    ["Retry", "new attempt, same run", "`run_task()`: max 3, transient only"],
    ["Backoff", "wait longer each attempt", "1 s × 2^(n−1), cap 8 s, jitter"],
    ["Timeout", "hard stop for one attempt", "600 s → TaskTimeout"],
    ["Duration SLA", "target for the whole run", "300 s → flag + warning alert"],
    ["Freshness", "age of the newest published data", "26 h → alert FreshnessLag"],
    ["Idempotency", "a rerun adds no duplicates", "delete-then-insert per run_id; UPSERT"],
    ["Reconciliation", "every staged row accounted for", "`reconcile()` → PASS / FAIL per table"],
    ["Metric / alert", "a number / a rule that calls a human", "31 msig_ families / 10 alert rules"],
], col_w=[2.5, 4.3, 5.3], size=TAB, row_h=0.5)
reg(s, "vocab", 2.5, merge([9, 10]), dict(objective="Give one-line definitions with the project implementation.",
                                          visual="Three-column glossary table (9 terms).", lab="LAB.md §3",
                                          doc="reliability_and_observability.md §2, §3.G"))

# ---------------------------------------------------------------- 7 duration SLA vs timeout
s = new("Duration SLA vs timeout: one measures, one stops", "B. Reliability Fundamentals",
        "config.yaml › pipeline.task_timeout_seconds 600, duration_sla_seconds 300; msig_de/runtime.py (time_limit); "
        "msig_de/exporter.py; alert_rules.yml (PipelineDurationSLAViolated)")
chips(s, ["ILLUSTRATIVE EXAMPLE"])
add_card(s, X0, 1.35, 5.9, 1.95, "TIMEOUT — stops one attempt", [
    "**600 s** per task attempt", "TaskTimeout → **retry** if attempts left"], accent="red", body_size=SMALL,
    bullets=True)
add_card(s, 6.8, 1.35, 5.9, 1.95, "DURATION SLA — measures the run", [
    "**300 s** for the whole run", "checked **after** the run → warning alert"], accent="amber", body_size=SMALL,
    bullets=True)
tx0, tx1, ty = 1.0, 12.3, 4.7
sc = (tx1 - tx0) / 700
add_text(s, X0, 3.45, 8.0, 0.4, "One run, illustrative: four tasks, 420 s in total", size=TAB, italic=True,
         color="grey")
cx = tx0
for lab, sec, col in [("extract", 60, "teal"), ("transform", 180, "blue"), ("quality + AI", 120, "purple"),
                      ("publish", 60, "green")]:
    b = box(s, cx, ty - 0.55, sec * sc, 0.5, col)
    tf = b.text_frame
    tf.margin_left = tf.margin_right = Inches(0.02)
    tf.text = lab
    tf.paragraphs[0].runs[0].font.size = Pt(TAB)
    tf.paragraphs[0].runs[0].font.color.rgb = rgb("white")
    cx += sec * sc
line(s, tx0, ty, tx1, ty, color="ink", width=1.5)
for t in (0, 300, 420, 600):
    add_text(s, tx0 + t * sc - 0.45, ty + 0.05, 0.9, 0.3, f"{t} s", size=TAB, align="c", color="grey")
line(s, tx0 + 300 * sc, 3.95, tx0 + 300 * sc, ty + 0.05, color="amber", width=2.5, dashed=True)
line(s, tx0 + 600 * sc, 3.95, tx0 + 600 * sc, ty + 0.05, color="red", width=2.5, dashed=True)
add_text(s, tx0 + 600 * sc - 1.4, 3.6, 2.8, 0.32, "timeout: not reached", size=TAB, bold=True, color="red",
         align="c")
add_callout(s, "Run SUCCESS at 420 s → SLA flag = 1 → warning. Nothing was stopped.", y=5.55, h=0.75,
            size=SMALL)
reg(s, "sla_vs_timeout", 2.5, merge([11]), dict(objective="Separate an enforced per-attempt limit from a measured "
                                                         "per-run target.",
                                               visual="Two cards + illustrative 420 s timeline with 300 s / 600 s "
                                                      "markers.", lab="—",
                                               doc="reliability_and_observability.md §3.G.2–G.3"))

# ---------------------------------------------------------------- 8 freshness vs duration
s = new("Freshness vs duration: old data ≠ slow run", "B. Reliability Fundamentals",
        "msig_de/exporter.py (watermark_source_lag_seconds, pipeline_last_run_duration_seconds); "
        "config.yaml › freshness_sla_hours 26; alert_rules.yml (FreshnessLag)")
chips(s, ["ILLUSTRATIVE EXAMPLE"])
add_card(s, X0, 1.35, 5.9, 1.65, "DURATION — how long a run took", "start → end of one run; target 300 s",
         accent="blue", body_size=SMALL)
add_card(s, 6.8, 1.35, 5.9, 1.65, "FRESHNESS — how old the data is", "age of the newest published data; 26 h",
         accent="teal", body_size=SMALL)
ax0, ax1, ay = 1.0, 12.3, 5.55
hs = (ax1 - ax0) / 96
vs = 1.6 / 48
for (st, en) in [(2, 26), (26, 74), (74, 96)]:
    box(s, ax0 + st * hs, ay - (en - st) * vs, (en - st) * hs, (en - st) * vs, "lt_teal", line_color="teal",
        shape=MSO_SHAPE.RIGHT_TRIANGLE, flip_h=True)
line(s, ax0, ay, ax1, ay, color="ink")
line(s, ax0, ay - 26 * vs, ax1, ay - 26 * vs, color="red", dashed=True, width=2)
add_text(s, 8.6, ay - 26 * vs - 0.36, 3.7, 0.32, "26 h threshold", size=TAB, bold=True, color="red", align="r")
for i, day in enumerate(["Mon", "Tue", "Wed", "Thu"]):
    add_text(s, ax0 + i * 24 * hs, ay + 0.05, 1.0, 0.3, day, size=TAB, color="grey")
add_text(s, ax0 + 50 * hs - 1.0, ay + 0.05, 2.0, 0.3, "run missed ✗", size=TAB, bold=True, color="red", align="c")
add_text(s, ax0 + 27 * hs, ay - 1.75, 3.6, 0.65, "data age 24 → 48 h:\nFreshnessLag fires", size=TAB, bold=True,
         color="teal")
add_text(s, X0, 6.05, CONTENT_W, 0.4, "Every run took ~1 minute — the duration SLA never noticed the missed day.",
         size=SMALL, bold=True, align="c")
reg(s, "fresh_vs_duration", 2.5, merge([12]), dict(objective="Show that data age and run length answer different "
                                                            "questions.",
                                                  visual="Two cards + sawtooth data-age chart with 26 h line.",
                                                  lab="LAB.md §3.3, M4.2 q3",
                                                  doc="reliability_and_observability.md §3.G.3"))

# ---------------------------------------------------------------- 9 monitoring vs observability + signals
s = new("Monitoring, observability and the three signals", "C. Monitoring & Observability",
        "OpenTelemetry docs — Signals; project: msig_de/exporter.py, logging_utils.py; Airflow task history")
add_card(s, X0, 1.35, 5.9, 1.6, "Monitoring", "checks conditions we already know", accent="blue", body_size=SMALL)
add_card(s, 6.8, 1.35, 5.9, 1.6, "Observability", "explains new problems from the data we keep", accent="teal",
         body_size=SMALL)
add_table(s, X0, 3.2, CONTENT_W, [
    ["Signal", "Answers", "In this project"],
    ["Metrics", "how many? how often? trend?", "31 msig_ families → Prometheus"],
    ["Logs", "what exactly happened?", "JSON lines per run_id"],
    ["Traces", "where did the time go?", "not implemented (task history only)"],
], col_w=[2.2, 4.6, 5.3], size=TAB, row_h=0.55)
add_callout(s, "A dashboard alone is not observability: you also need logs and run history.", y=5.6, h=0.7,
            size=SMALL)
reg(s, "observability", 4, merge([14, 15, 17]), dict(objective="Distinguish monitoring from observability and "
                                                                 "map metrics/logs/traces to the project.",
                                                       visual="Two definition cards + signal table.",
                                                       lab="LAB.md §3.1",
                                                       doc="reliability_and_observability.md §2, §3.G.1"))

# ---------------------------------------------------------------- 10 log line
s = new("One structured log line, read field by field", "C. Monitoring & Observability",
        "msig_de/logging_utils.py (JsonFormatter.format, log_event); 15_Execution_Evidence/11_scenarios_run1.log "
        "(run inc_20261202T072747_326287)")
chips(s, ["VS CODE", "ACTUAL EVIDENCE"])
add_code(s, X0, 1.35, 5.1, 3.6, "\n".join([
    "payload = {",
    '  "timestamp": ...,',
    '  "severity": ...,',
    '  "run_id": ...,',
    '  "task_id": ...,',
    '  "status": ...,',
    '  "message": sanitize_text(msg),',
    "}"]), highlight=[4, 6, 7], header="logging_utils.py · JsonFormatter")
add_table(s, 5.95, 1.35, 6.75, [
    ["Field", "Actual value (scenario run)"],
    ["severity", "ERROR"],
    ["run_id", "inc_20261202T072747_326287"],
    ["task_id", "incremental_extract"],
    ["status", "RETRY"],
    ["message", "attempt 1 RETRY: TransientError … (host=[REDACTED])"],
], col_w=[1.6, 5.15], size=TAB, row_h=0.55)
add_callout(s, "Filter by run_id — never parse free text. Hosts and secrets are [REDACTED] before writing.",
            y=5.45, h=0.8, size=SMALL)
reg(s, "log", 2, merge([16]), dict(objective="Show how the project writes sanitized JSON logs and read one real line.",
                                   visual="Code excerpt + actual log fields table.", lab="—",
                                   doc="reliability_and_observability.md §3.G.1 (logging terstruktur)"))

# ---------------------------------------------------------------- 11 what to monitor
s = new("What to monitor: start from the question", "D. What to Monitor",
        "15_Execution_Evidence/07_reliability/observability_verification.json (31 families); msig_de/exporter.py")
add_table(s, X0, 1.35, CONTENT_W, [
    ["Question", "Exported metric", "Category"],
    ["Did the last run succeed?", "msig_pipeline_last_run_success", "status"],
    ["Is it slower than usual?", "msig_pipeline_last_run_duration_seconds", "duration"],
    ["Did the expected rows arrive?", 'msig_batch_metric{metric="claim_count"}', "volume"],
    ["Did quality block the run?", "msig_quality_gate_last_decision", "quality"],
    ["Is the data older than 26 h?", "msig_watermark_source_lag_seconds", "freshness"],
    ["Are retries rising?", "msig_task_retries_total", "reliability"],
], col_w=[4.0, 5.9, 2.2], size=TAB, row_h=0.55)
add_callout(s, "Requirement first, metric second. Business data stays in the warehouse — metrics are numbers about "
            "the process.", y=5.45, h=0.85, size=SMALL)
reg(s, "what_to_monitor", 4, merge([18, 19, 22]), dict(objective="Derive metrics from operational questions; six "
                                                                   "categories with real metric names.",
                                                         visual="Question → metric → category table.",
                                                         lab="LAB.md M4.2 (SQL monitoring)",
                                                         doc="M4_Monitoring_Metric_Catalog.md"))

# ---------------------------------------------------------------- 12 reconciliation
s = new("Reconciliation: every staged row accounted for", "D. What to Monitor",
        "msig_de/warehouse.py (reconcile, commit_watermark); 15_Execution_Evidence/04_fundamentals/"
        "step04_full_load_stdout.json (run full_20261202T064024_9fbede)")
chips(s, ["VS CODE", "ACTUAL EVIDENCE"])
add_code(s, X0, 1.35, 6.9, 2.45, "\n".join([
    "expected = staged - quarantined - dups",
    "amt_ok = abs(staged_amt - pub_amt) < 0.01",
    "ok = published == expected and amt_ok",
    'status = "PASS" if ok else "FAIL"',
    "if failures: raise RuntimeError"]), highlight=[1, 3], header="warehouse.py · reconcile() (simplified)")
add_text(s, 7.75, 1.35, 4.95, 2.45, ["**FAIL** on any table:", "watermark is **not** committed — the next run "
                                     "starts from the same point."], size=SMALL, fill="lt_amber", rounded=True,
         anchor="m", para_space=6)
add_table(s, X0, 4.0, CONTENT_W, [
    ["Full load 2026-12-02", "staged", "quarantined", "dups", "published", "status"],
    ["policies", "4,200", "49", "0", "4,151", "PASS"],
    ["premium_payments", "22,727", "335", "113", "22,279", "PASS"],
    ["claims", "17,191", "374", "151", "16,666", "PASS"],
], col_w=[3.3, 1.7, 1.9, 1.4, 2.0, 1.8], size=TAB, row_h=0.45, highlight_rows=[3])
add_text(s, X0, 5.95, CONTENT_W, 0.45, "claims: 17,191 − 374 − 151 = 16,666 → difference 0 → PASS", size=SMALL,
         bold=True, color="teal", align="c")
reg(s, "reconcile", 4, merge([20, 21], KONSEP="Rumus persis dari warehouse.reconcile(): PASS bila published = "
                                                "staged − quarantined − dups, jumlah PK distinct raw = staged, dan "
                                                "|selisih amount| < 0,01. Satu tabel FAIL → RuntimeError → "
                                                "commit_watermark menolak. Baris customers (3.316/10/0/3.306, PASS) "
                                                "ada di evidence yang sama tetapi tidak ditampilkan di slide."),
    dict(objective="Show the exact PASS condition from reconcile() and read real full-load evidence.",
         visual="Code excerpt + consequence box + evidence table.", lab="LAB.md M4.6",
         doc="reliability_and_observability.md §3.G.5 (Reconciliation)"))

# ---------------------------------------------------------------- 13 healthy without terminal + architecture
s = new("Is it healthy? Know it without watching the terminal", "E. Time Series & Prometheus",
        "msig_de/runtime.py; pipeline.py (t_update_metrics); exporter.py; 13_Infrastructure/prometheus/"
        "prometheus.yml, alert_rules.yml; 13_Infrastructure/grafana/dashboards/*.json")
add_text(s, X0, 1.35, CONTENT_W, 0.65, "02:00 the run fails. 08:00 the claims unit opens the report. "
         "Who noticed?", size=BODY, bold=True, color="white", fill="navy", align="c", anchor="m",
         rounded=True)
ar = flow(s, [("script", "Pipeline tasks", "per batch"), ("database", "monitoring.*", "PostgreSQL"),
              ("service", "Exporter", ":9108 /metrics"), ("service", "Prometheus", "scrape + rules"),
              ("service", "Grafana", "dashboards")], y=2.25, h=1.25, gap=0.5)
px = ar[3].left / E + ar[3].width / E / 2
node(s, px - 1.25, 3.85, 2.5, 0.8, "ui", "/alerts")
add_arrow(s, px, 3.5, px, 3.85)
add_text(s, X0, 3.85, 6.9, 1.6, ["Tasks **write** state to tables.", "The exporter **reads** them on every scrape.",
                                 "Prometheus **pulls**, stores, checks rules."], size=SMALL, para_space=4)
add_legend(s, ["script", "database", "service", "ui"], y=6.15)
reg(s, "architecture", 4, merge([23, 24]), dict(objective="Open with the operational question, then trace the "
                                                            "observability chain as Input → Process → Output.",
                                                  visual="Question banner + five-node IPO diagram with node kinds.",
                                                  lab="LAB.md §3.2",
                                                  doc="16_Technical_Documentation/EXECUTION_LIFECYCLES.md §E"))

# ---------------------------------------------------------------- 14 timeline 15+15+30
s = new("When does a failed run become visible?", "E. Time Series & Prometheus",
        "13_Infrastructure/prometheus/prometheus.yml (scrape_interval 15s, evaluation_interval 15s); "
        "13_Infrastructure/grafana/dashboards/*.json (refresh 30s); LAB.md M4.6 Langkah 5")
chips(s, ["EXPECTED OUTPUT"])
cw = (CONTENT_W - 2 * 0.3) / 3
for i, (t, b, col) in enumerate([("scrape · 15 s", "Prometheus pulls /metrics", "amber"),
                                 ("evaluate · 15 s", "alert rules re-checked", "amber"),
                                 ("refresh · 30 s", "Grafana re-runs its queries", "purple")]):
    add_card(s, X0 + i * (cw + 0.3), 1.35, cw, 1.45, t, b, accent=col, body_size=SMALL)
t0x, t1x, ly = 1.1, 12.2, 4.75
ts = (t1x - t0x) / 60
line(s, t0x, ly, t1x, ly, color="ink", width=2)
for t in range(0, 61, 15):
    line(s, t0x + t * ts, ly - 0.08, t0x + t * ts, ly + 0.08, color="ink")
    add_text(s, t0x + t * ts - 0.45, ly + 0.12, 0.9, 0.3, f"{t} s", size=TAB, align="c", color="grey")
for t, txt, col in [(0, "run FAILED", "teal"), (15, "scraped", "amber"), (30, "alert FIRING", "red"),
                    (45, "panel updated", "purple")]:
    box(s, t0x + t * ts - 0.09, ly - 0.09, 0.18, 0.18, col, shape=MSO_SHAPE.OVAL)
    add_text(s, t0x + t * ts - 1.1, 3.95, 2.2, 0.6, txt, size=TAB, bold=True, color=col, align="c", anchor="b")
add_callout(s, "Worst case: alert ≈ 30 s, panel ≈ 45 s. A rule with for: 1m waits one minute longer.", y=5.55,
            h=0.75, size=SMALL)
reg(s, "timeline", 2.5, merge([25]), dict(objective="Define scrape, evaluation and refresh intervals and compute the "
                                                    "worst-case delay.",
                                          visual="Three interval cards + 0–60 s timeline.",
                                          lab="LAB.md M4.6 Langkah 5 (±30 detik)",
                                          doc="M4_Monitoring_Metric_Catalog.md (timing)"))

# ---------------------------------------------------------------- 15 persistent vs per batch + exporter
s = new("Services run all day; the pipeline runs per batch", "E. Time Series & Prometheus",
        "16_Technical_Documentation/EXECUTION_LIFECYCLES.md §D Operational Pipeline, §E Persistent Services; "
        "13_Infrastructure/native/observability.sh; msig_de/exporter.py")
chips(s, ["TERMINAL / CLI"])
add_table(s, X0, 1.35, CONTENT_W, [
    ["", "Pipeline (Lifecycle D)", "Exporter · Prometheus · Grafana (E)"],
    ["Started by", "Airflow DAG or CLI, per batch", "`observability.sh start` — once"],
    ["Lifetime", "seconds to minutes, then exits", "hours to days, until stop"],
    ["State kept in", "PostgreSQL monitoring.*", "Prometheus TSDB, Grafana DB"],
    ["Restart when", "every batch, or rerun after a fix", "only after a config change"],
], col_w=[2.2, 4.7, 5.2], size=TAB, row_h=0.55)
add_text(s, X0, 4.3, CONTENT_W, 1.0, "**Why an exporter?** A batch task has exited before the next scrape. So tasks "
         "write to PostgreSQL and the always-on exporter serves the latest state.", size=SMALL)
add_callout(s, "Never restart Prometheus or Grafana per batch — they must already be watching when a run fails.",
            y=5.55, h=0.8, size=SMALL)
reg(s, "persistent", 4, merge([26, 28]), dict(objective="Separate persistent services (Lifecycle E) from the "
                                                          "per-batch pipeline (Lifecycle D) and justify the exporter.",
                                                visual="Comparison table + exporter rationale + callout.",
                                                lab="LAB.md M4.5 Langkah 4",
                                                doc="16_Technical_Documentation/EXECUTION_LIFECYCLES.md §E (Persistent "
                                                    "Services) vs §D"))

# ---------------------------------------------------------------- 16 time series + metric types
s = new("Time series, metric types and the label rule", "E. Time Series & Prometheus",
        "Prometheus docs — Metric types; Metric and label naming; project: msig_de/exporter.py; "
        "14_Testing/tests/test_integration_pipeline.py::test_exporter_metrics_have_bounded_labels")
add_code(s, X0, 1.35, CONTENT_W, 0.95,
         'msig_pipeline_last_run_success{pipeline="claims_ai_pipeline"}  1', header="name {labels} value")
add_table(s, X0, 2.35, CONTENT_W, [
    ["Type", "Behaviour", "Project example", "Read it with"],
    ["counter", "only goes up (or resets)", "msig_task_retries_total", "increase(…[1h])"],
    ["gauge", "goes up and down", "msig_watermark_source_lag_seconds", "value, threshold"],
    ["histogram", "distribution in buckets", "not used in the project", "—"],
], col_w=[1.8, 3.4, 4.4, 2.5], size=TAB, row_h=0.55)
add_callout(s, "Never claim_id or run_id as a label: every new value creates a new series. Detail stays in "
            "PostgreSQL.", y=4.85, h=0.85, size=SMALL)
reg(s, "metric_types", 3.5, merge([27, 29]), dict(objective="Explain time series, counter vs gauge, and the label "
                                                            "cardinality rule.",
                                                  visual="Sample series line + metric type table + rule callout.",
                                                  lab="LAB.md §3.2", doc="M4_Monitoring_Metric_Catalog.md"))

# ---------------------------------------------------------------- 17 demo 2
s = demo("Demo 2 — Read the exporter's /metrics", "E. Time Series & Prometheus",
         objective="see live pipeline numbers served from monitoring.*",
         prerequisite="`observability.sh status` → exporter HTTP 200",
         steps=[("Step 1 — Open file", "VS CODE", "`msig_de/exporter.py` → class `PipelineCollector`"),
                ("Step 2 — Logic", "VS CODE", "each scrape runs SELECTs as the read-only viewer role"),
                ("Step 3 — Execute", "TERMINAL / CLI", "`curl -s 127.0.0.1:9108/metrics | grep msig_pipeline`"),
                ("Step 4 — Inspect", "TERMINAL / CLI", "`msig_pipeline_last_run_success{…} 1.0`"),
                ("Step 5 — Validate", "TERMINAL / CLI", "count `# TYPE msig_` lines → **31** families"),
                ("Step 6 — Interpret", "DISCUSS", "1 = last finished run SUCCESS; 0 = FAILED or BLOCKED"),
                ("Step 7 — Next", "PROMETHEUS UI", "the same number, with history")],
         source="msig_de/exporter.py; 15_Execution_Evidence/07_reliability/observability_verification.json; "
                "live check 2026-12-13")
reg(s, "demo2", 3, merge([30]), dict(objective="Demonstrate the raw /metrics endpoint and count the 31 families.",
                                     visual="Seven-step demo format with context chips.", lab="LAB.md M4.5 Langkah 5",
                                     doc="EXECUTION_LIFECYCLES.md §E",
                                     demo="`curl -s 127.0.0.1:9108/metrics | grep msig_pipeline` (repo root); count "
                                          "`# TYPE msig_` lines",
                                     expected="`msig_pipeline_last_run_success{pipeline=\"claims_ai_pipeline\"} 1.0` "
                                              "when the last run succeeded; 31 families (verified 2026-12-13)"))

# ---------------------------------------------------------------- 18 prometheus in project
s = new("Prometheus in the project: scrape, store, query", "E. Time Series & Prometheus",
        "13_Infrastructure/prometheus/prometheus.yml, recording_rules.yml, alert_rules.yml; "
        "15_Execution_Evidence/screenshots/prometheus_targets.png; observability_verification.json")
chips(s, ["VS CODE", "PROMETHEUS UI"])
add_code(s, X0, 1.35, 5.9, 2.4, "\n".join([
    "global:",
    "  scrape_interval: 15s",
    "  evaluation_interval: 15s",
    "rule_files: [recording, alert,",
    "             praktikum]",
    "job: msig_pipeline_exporter :9108"]), header="prometheus.yml (excerpt)")
pic(s, SHOT / "prometheus_targets.png", 6.8, 1.35, 5.9, crop_bottom=0.45)
add_table(s, X0, 4.0, 5.9, [
    ["PromQL pattern", "Example"],
    ["select", "msig_pipeline_last_run_success"],
    ["counter rate", "increase(…retries_total[1h])"],
    ["threshold", "…source_lag_seconds > 93600"],
], col_w=[2.0, 3.9], size=TAB, row_h=0.5)
add_text(s, 6.8, 4.0, 5.9, 2.0, ["**At capture:** 2/2 targets UP", "4 recording + 10 alert rules healthy",
                                 "No Alertmanager deployed"], size=SMALL, fill="lt_amber", rounded=True, anchor="m",
         para_space=6)
reg(s, "prometheus", 4, merge([31]), dict(objective="Show the real Prometheus configuration, rules and PromQL "
                                                      "patterns.",
                                            visual="Config excerpt + targets screenshot + PromQL table + evidence box.",
                                            lab="LAB.md M4.5", doc="M4_Monitoring_Metric_Catalog.md"))

# ---------------------------------------------------------------- 19 demo 3
s = demo("Demo 3 — Query Prometheus: series, targets, rules", "E. Time Series & Prometheus",
         objective="history, target health and rule states — no terminal",
         prerequisite="Prometheus on 127.0.0.1:9090 is UP",
         steps=[("Step 1 — Open file", "VS CODE", "`prometheus.yml`: scrape 15s, evaluation 15s"),
                ("Step 2 — Logic", "VS CODE", "`recording_rules.yml`: success ratio = SUCCESS / all runs"),
                ("Step 3 — Execute", "PROMETHEUS UI", "Query `msig_pipeline_last_run_success` → Graph 1 h"),
                ("Step 4 — Inspect", "PROMETHEUS UI", "Status → Targets 2/2 UP · Alerts: 10 rules"),
                ("Step 5 — Validate", "TERMINAL / CLI", "`curl` the /api/v1/query endpoint → value \"1\""),
                ("Step 6 — Interpret", "DISCUSS", "the graph keeps history the terminal never kept"),
                ("Step 7 — Next", "GRAFANA UI", "the same metric as a Grafana panel")],
         source="13_Infrastructure/prometheus/*.yml; observability_verification.json; screenshots/prometheus_query.png")
reg(s, "demo3", 3, merge([32]), dict(objective="Demonstrate a PromQL query, target health and the rule list.",
                                     visual="Seven-step demo format.", lab="LAB.md M4.5 Langkah 5",
                                     doc="M4_Monitoring_Metric_Catalog.md",
                                     demo="http://127.0.0.1:9090 → Query `msig_pipeline_last_run_success`; Status → "
                                          "Targets; Alerts; `curl '127.0.0.1:9090/api/v1/query?query="
                                          "msig_pipeline_last_run_success'`",
                                     expected="value 1 (at preparation); Targets 2/2 UP; 10 alert + 4 recording rules"))

# ---------------------------------------------------------------- 20 grafana query→panel + roles
s = new("Grafana: data source → query → panel → dashboard", "F. Grafana & Dashboards",
        "Grafana docs — Dashboards overview; project: 13_Infrastructure/grafana/provisioning/datasources/"
        "datasources.yml; build_dashboards.py; dashboards/*.json")
chips(s, ["VS CODE", "GRAFANA UI"])
flow(s, [("database", "Data source", "Prometheus · SQL"), ("config", "Query", "PromQL or SQL"),
         ("ui", "Panel", "visual + thresholds"), ("ui", "Dashboard", "refresh 30 s")], y=1.4, h=1.2, gap=0.5)
add_table(s, X0, 3.0, CONTENT_W, [
    ["", "Prometheus", "Grafana"],
    ["Job", "collect, store, query, evaluate rules", "visualise data sources"],
    ["Stores", "time series", "dashboards — not metrics"],
    ["In project", "4 recording + 10 alert rules", "5 dashboards as code (JSON)"],
    ["Alerting", "rules → /alerts", "not configured"],
], col_w=[2.0, 5.3, 4.8], size=TAB, row_h=0.5)
add_callout(s, "Grafana stopped ≠ monitoring stopped: Prometheus still evaluates every rule.", y=5.75, h=0.65,
            size=SMALL)
reg(s, "grafana", 3, merge([33, 34]), dict(objective="Explain Grafana's chain and the role split with Prometheus.",
                                           visual="Four-node flow + role table.", lab="LAB.md M4.5 Langkah 5; M4.4",
                                           doc="M4_Monitoring_Dashboard_Concept.md"))

# ---------------------------------------------------------------- 21 five dashboards
s = new("Five dashboards, one operational question each", "F. Grafana & Dashboards",
        "13_Infrastructure/grafana/dashboards/*.json; 15_Execution_Evidence/screenshots/grafana_01_pipeline_overview"
        ".png; observability_verification.json")
chips(s, ["GRAFANA UI", "ACTUAL EVIDENCE"])
pic(s, SHOT / "grafana_01_pipeline_overview.png", X0, 1.35, 5.4, crop_bottom=0.42)
add_table(s, 6.25, 1.35, 6.45, [
    ["Dashboard", "Question"],
    ["1 Pipeline Overview", "healthy? last success? duration?"],
    ["2 Data Quality", "score, quarantine, gate FAIL"],
    ["3 Anomaly Detection", "volume vs baseline, flags"],
    ["4 Freshness & Reliability", "reconciliation, retries, lag"],
    ["5 AI & Incidents", "LLM calls, incidents, reviews"],
], col_w=[2.85, 3.6], size=TAB, row_h=0.55)
add_text(s, X0, 5.0, CONTENT_W, 0.9, "**At capture:** success ratio 69.4% includes deliberate test failures; "
         "'Runs in progress = 1' — is a run stuck?", size=SMALL, fill="lt_amber", rounded=True, anchor="m")
reg(s, "dashboards", 3.5, merge([35, 36]), dict(objective="Map the five implemented dashboards to their questions and "
                                                        "read the real overview panel critically.",
                                              visual="Dashboard 1 screenshot + question table + capture note.",
                                              lab="LAB.md M4.5 Langkah 5", doc="M4_Monitoring_Dashboard_Concept.md",
                                              demo="Grafana viewer mode: dashboards 1 and 4",
                                              expected="panels as in grafana_01/04 screenshots (values at capture)"))

# ---------------------------------------------------------------- 22 demo 4
s = demo("Demo 4 — Trace a Grafana panel to its query", "F. Grafana & Dashboards",
         objective="a panel is a stored query — Grafana keeps no metrics",
         prerequisite="Grafana on 127.0.0.1:3000 (viewer mode)",
         steps=[("Step 1 — Open file", "VS CODE", "`01_pipeline_overview.json` → panel \"Last run success\""),
                ("Step 2 — Logic", "VS CODE", "stat panel · red < 1, green ≥ 1 · refresh 30s"),
                ("Step 3 — Execute", "GRAFANA UI", "Dashboards → 1. Pipeline Overview"),
                ("Step 4 — Inspect", "GRAFANA UI", "stat \"Last run success\" + table \"Recent pipeline runs\""),
                ("Step 5 — Validate", "GRAFANA UI", "panel menu → Explore: same PromQL, same value"),
                ("Step 6 — Interpret", "DISCUSS", "stat = Prometheus; run table = PostgreSQL"),
                ("Step 7 — Next", "PROMETHEUS UI", "when should a number call a human?")],
         source="13_Infrastructure/grafana/dashboards/01_pipeline_overview.json; "
                "screenshots/grafana_01_pipeline_overview.png")
reg(s, "demo4", 3, merge([37]), dict(objective="Demonstrate a Grafana stat panel and trace it back to PromQL and JSON.",
                                     visual="Seven-step demo format.", lab="LAB.md M4.5 Langkah 5",
                                     doc="M4_Monitoring_Dashboard_Concept.md",
                                     demo="Grafana http://127.0.0.1:3000 → folder \"MSIG AI Data Engineering "
                                          "(synthetic)\" → 1. Pipeline Overview → Explore",
                                     expected="\"Last run success\" = 1 (green) at preparation; Explore shows the same "
                                              "value"))

# ---------------------------------------------------------------- 23 metric vs alert
s = new("Metric vs alert: a number vs a rule that calls", "G. Alerting",
        "msig_de/exporter.py; 13_Infrastructure/prometheus/alert_rules.yml (PipelineRunFailed, ExporterDatabaseDown); "
        "prometheus.yml evaluation_interval 15s")
chips(s, ["ILLUSTRATIVE EXAMPLE"])
add_card(s, X0, 1.35, 5.9, 1.75, "METRIC — observed", ["last_run_success = 1 or 0", "nothing happens by itself"],
         accent="blue", body_size=SMALL, bullets=True)
add_card(s, 6.8, 1.35, 5.9, 1.75, "ALERT — acted on", ["PipelineRunFailed: value == 0", "severity critical → /alerts"],
         accent="red", body_size=SMALL, bullets=True)
gx0, gw = 2.9, 1.6
for j, lab in enumerate(["time", "metric", "alert"]):
    add_text(s, X0, 3.4 + j * 0.6, 2.2, 0.5, lab, size=TAB, bold=True, anchor="m")
for i, (v, st) in enumerate(zip("110001", ["inactive", "inactive", "FIRING", "FIRING", "FIRING", "inactive"])):
    x = gx0 + i * gw
    add_text(s, x, 3.4, gw - 0.1, 0.5, f"t+{i * 15} s", size=TAB, align="c", anchor="m", color="grey")
    add_text(s, x, 4.0, gw - 0.1, 0.5, v, size=SMALL, bold=True, align="c", anchor="m",
             fill="lt_green" if v == "1" else "lt_red")
    add_text(s, x, 4.6, gw - 0.1, 0.5, st, size=TAB, bold=True, align="c", anchor="m",
             color="white" if st == "FIRING" else "grey", fill="red" if st == "FIRING" else "lt_grey")
add_callout(s, "Every alert needs a metric; most metrics never need an alert.", y=5.55, h=0.7, size=SMALL)
reg(s, "metric_vs_alert", 2.5, merge([39]), dict(objective="Distinguish an observed metric from an alert rule with "
                                                           "state and severity.",
                                                 visual="Two cards + sample/state grid.", lab="LAB.md M4.3",
                                                 doc="M4_Monitoring_Dashboard_Concept.md (alert matrix)"))

# ---------------------------------------------------------------- 24 rule anatomy + 10 rules
s = new("Alert rules: anatomy and the ten project rules", "G. Alerting",
        "Prometheus docs — Alerting rules; project: 13_Infrastructure/prometheus/alert_rules.yml; "
        "16_Technical_Documentation/runbook_incidents.md")
chips(s, ["VS CODE", "PROMETHEUS UI"])
add_code(s, X0, 1.35, 5.75, 2.35, "\n".join([
    "- alert: PipelineRunFailed",
    "  expr: last_run_success == 0",
    "  labels: {severity: critical}",
    "  annotations:",
    "    runbook: runbook_incidents.md"]), header="alert_rules.yml (shortened)")
add_text(s, X0, 3.9, 5.75, 2.4, ["**No `for`** → fires on the first evaluation.",
                                 "Only **ExporterDatabaseDown** waits `for: 1m` (pending first).",
                                 "Owner and next steps: in the runbook."], size=SMALL, para_space=8)
add_table(s, 6.6, 1.35, 6.1, [
    ["Rule", "Condition", "Sev"],
    ["PipelineRunFailed", "success == 0", "crit"],
    ["ReconciliationFailed", "status == 0", "crit"],
    ["QualityGateFailed", "gate FAIL", "crit"],
    ["MissingClaimBatch", "claim_count == 0", "crit"],
    ["ExporterDatabaseDown", "db_up == 0, 1m", "crit"],
    ["PipelineDurationSLAViolated", "> 300 s", "warn"],
    ["FreshnessLag", "lag > 26 h", "warn"],
    ["HighDuplicateRate", "rate > 0.1", "warn"],
    ["AbnormalBatchVolume", "flag == 1", "warn"],
    ["OpenCriticalIncident", "open > 0", "warn"],
], col_w=[3.4, 1.9, 0.8], size=TAB, row_h=0.45)
reg(s, "rules", 4, merge([40, 41]), dict(objective="Read one real alert rule and survey all ten project rules.",
                                           visual="Rule excerpt + anatomy notes + ten-rule table.",
                                           lab="LAB.md M4.3 (participants write their own rule)",
                                           doc="16_Technical_Documentation/runbook_incidents.md"))

# ---------------------------------------------------------------- 25 lifecycle + fatigue
s = new("Alert lifecycle, notification and alert fatigue", "G. Alerting",
        "Prometheus docs — Alerting; project: alert_rules.yml; msig_de/incidents.py; "
        "15_Execution_Evidence/07_reliability/alert_firing_history.json; runbook_incidents.md")
chips(s, ["PROMETHEUS UI", "ACTUAL EVIDENCE"])
flow(s, [("ui", "inactive"), ("ui", "pending", "only with for"), ("ui", "firing"), ("human", "investigate"),
         ("ui", "resolved")], y=1.35, h=1.0, gap=0.4)
add_table(s, X0, 2.65, 6.6, [
    ["Capability", "Project"],
    ["Rules evaluated, /alerts", "✓ deployed"],
    ["App alerts → monitoring.alerts", "✓ raise_alert()"],
    ["Notification file (LOCAL_FILE)", "✓ local JSON"],
    ["Alertmanager, Grafana Alerting", "✗ not deployed"],
    ["Email · Teams · Slack · paging", "✗ none"],
], col_w=[4.3, 2.3], size=TAB, row_h=0.5)
add_card(s, 7.45, 2.65, 5.25, 3.0, "Avoid alert fatigue", [
    "page only for deadline or data-integrity risk",
    "the rest → working hours",
    "every alert needs an owner and an action"], accent="amber", body_size=SMALL, bullets=True)
add_text(s, X0, 5.85, CONTENT_W, 0.5, "Do not claim notifications work without evidence.", size=SMALL, bold=True,
         color="red", align="c")
reg(s, "lifecycle", 3, merge([42, 43]), dict(objective="Explain alert states, what is (not) deployed for "
                                                       "notification, and alert fatigue controls.",
                                             visual="State flow + capability table + fatigue card.",
                                             lab="LAB.md M4.6 Langkah 5", doc="runbook_incidents.md"))

# ---------------------------------------------------------------- 26 prevention
s = new("Prevention: leading signals and built-in controls", "H. Incident Prevention & Recovery",
        "Beyer et al. (2016) SRE ch. 6; project: 16_Technical_Documentation/reliability_and_observability.md §1; "
        "msig_de/runtime.py; config.yaml › pipeline")
add_card(s, X0, 1.35, 4.6, 2.1, "LAGGING — it happened", ["failed run", "stale report"], accent="red",
         body_size=SMALL, bullets=True)
add_card(s, X0, 3.65, 4.6, 2.1, "LEADING — risk rising", ["duration creeping up", "retries, watermark lag"],
         accent="green", body_size=SMALL, bullets=True)
add_table(s, 5.5, 1.35, 7.2, [
    ["Control in the project", "Stops"],
    ["schema_validation task", "contract breaks"],
    ["quality_gate → BLOCKED + quarantine", "bad data published"],
    ["timeout 600 s · retry + backoff", "hangs, network blips"],
    ["idempotent load · atomic publish", "duplicates, partial writes"],
    ["watermark after reconciliation", "skipped data"],
], col_w=[4.6, 2.6], size=TAB, row_h=0.6)
add_callout(s, "A control that stops bad data beats an alert that reports it.", y=5.95, h=0.6, size=SMALL)
reg(s, "prevention", 3.5, merge([44, 45]), dict(objective="Contrast leading and lagging indicators and list the "
                                                        "preventive controls built into the project.",
                                              visual="Two indicator cards + controls table.", lab="LAB.md M4.6",
                                              doc="reliability_and_observability.md §1, §3.G.2–G.6"))

# ---------------------------------------------------------------- 27 backoff
s = new("Retry backoff with real values: 3 attempts", "H. Incident Prevention & Recovery",
        "msig_de/runtime.py (run_task, _is_transient); config.yaml › pipeline.retry; "
        "15_Execution_Evidence/11_scenarios_run1.log; msig_common.py (DEFAULT_ARGS)")
chips(s, ["VS CODE", "ACTUAL EVIDENCE"])
add_code(s, X0, 1.35, 6.6, 3.3, "\n".join([
    "for i in range(1, max_attempts + 1):  # 3",
    "    try:",
    "        with time_limit(timeout):  # 600 s",
    "            return fn() or {}",
    "    except Exception as exc:",
    "        if not transient or last: raise",
    "        delay = min(8.0, 1.0 * 2 ** (i - 1))",
    "        time.sleep(delay * (0.5 + random()))"]), highlight=[7, 8],
    header="runtime.py · run_task() (simplified)")
add_table(s, 7.4, 1.35, 5.3, [
    ["Attempt fails", "Then"],
    ["1", "RETRY after 0.5–1.5 s"],
    ["2", "RETRY after 1–3 s"],
    ["3 (last)", "FAILED, no wait"],
], col_w=[1.9, 3.4], size=TAB, row_h=0.55)
add_text(s, 7.4, 3.75, 5.3, 1.0, "Longest wait 4.5 s — the 8 s cap is never reached.", size=SMALL, bold=True)
add_chip(s, X0, 5.05, "ACTUAL EVIDENCE")
add_text(s, 2.75, 4.92, 9.95, 0.6, "Log: RETRY 07:27:47.508 → attempt 2 at 07:27:48.622 = **1.11 s** → SUCCESS",
         size=SMALL, anchor="m")
add_callout(s, "Jitter spreads retries, so tasks do not hit a recovering database at once.", y=5.75, h=0.65,
            size=SMALL)
reg(s, "backoff", 2.5, merge([47], KONSEP=NOTES_SRC["v59_47"]["notes"].get("KONSEP UTAMA & YANG DIJELASKAN", "") +
                                   " Kode di slide disederhanakan: kondisi lengkapnya `not _is_transient(exc) or i == "
                                   "max_attempts` (TransientError, TaskTimeout, OperationalError, koneksi invalid). "
                                   "Airflow menambah 1 retry tingkat proses (retry_delay 5 s, exponential, maks 30 s) "
                                   "kecuali untuk task NO_RETRY."),
    dict(objective="Compute the real wait times from code + config and confirm them in log evidence.",
         visual="Code excerpt + wait table + evidence strip.", lab="—",
         doc="reliability_and_observability.md §3.G.2 (retry dan timeout)"))

# ---------------------------------------------------------------- 28 NO_RETRY
s = new("NO_RETRY: five tasks get exactly one attempt", "H. Incident Prevention & Recovery",
        "msig_de/pipeline.py (NO_RETRY); 09_Airflow_Orchestration/dags/msig_common.py (NO_RETRY_TASKS); "
        "14_Testing/tests/test_airflow_dags.py::test_no_retry_sets_in_sync")
chips(s, ["VS CODE"])
add_code(s, X0, 1.35, CONTENT_W, 1.3, "\n".join([
    'NO_RETRY = {"quality_gate", "warehouse_publish", "reconciliation",',
    '            "commit_watermark", "schema_validation"}']), header="pipeline.py · NO_RETRY (Airflow: retries=0)")
add_table(s, X0, 2.85, CONTENT_W, [
    ["Task", "Why no automatic retry"],
    ["schema_validation", "a missing column gives the same result every time"],
    ["quality_gate", "the data did not change — decide once, then branch"],
    ["warehouse_publish", "diagnose first, then rerun"],
    ["reconciliation", "wrong counts do not fix themselves"],
    ["commit_watermark", "must happen once, after publish + reconciliation"],
], col_w=[3.2, 8.9], size=TAB, row_h=0.47)
add_callout(s, "Retry is for the network, not for the data.", y=5.75, h=0.65, size=SMALL)
reg(s, "no_retry", 2, merge([48]), dict(objective="Explain which tasks never retry automatically and why.",
                                        visual="Code + reason table.", lab="LAB.md M4.6 Langkah 2",
                                        doc="reliability_and_observability.md §3.G.2"))

# ---------------------------------------------------------------- 29 retry vs rerun (+ idempotency)
s = new("Retry vs rerun: same run vs a new run after a fix", "H. Incident Prevention & Recovery",
        "15_Execution_Evidence/11_scenarios/scenario_D.json (transient_run, fatal_run, rerun); "
        "msig_de/warehouse.py; 04_Data_Engineering_Fundamentals/step05_incremental_load.py")
chips(s, ["TERMINAL / CLI", "ACTUAL EVIDENCE"])
add_table(s, X0, 1.35, CONTENT_W, [
    ["", "RETRY (automatic)", "RERUN (person or schedule)"],
    ["Run id", "same run_id, attempt + 1", "new run_id"],
    ["When", "transient error, seconds later", "after the cause is fixed"],
    ["Safe because", "NO_RETRY on state-changing tasks", "idempotent load, watermark kept"],
], col_w=[2.3, 4.8, 5.0], size=TAB, row_h=0.5)
ly1, ly2 = 3.55, 4.5
add_text(s, X0, ly1, 1.7, 0.6, "Retry", size=TAB, bold=True, anchor="m")
add_text(s, X0, ly2, 1.7, 0.6, "Rerun", size=TAB, bold=True, anchor="m")
add_text(s, 2.3, ly1, 2.7, 0.6, "attempt 1 ✗ RETRY", size=TAB, bold=True, color="white", fill="amber", align="c",
         anchor="m", rounded=True)
add_arrow(s, 5.05, ly1 + 0.3, 5.9, ly1 + 0.3)
add_text(s, 5.95, ly1, 2.4, 0.6, "attempt 2 ✓", size=TAB, bold=True, color="white", fill="green", align="c",
         anchor="m", rounded=True)
add_text(s, 8.5, ly1, 4.2, 0.6, "same run …072458_e72dc5", size=TAB, anchor="m")
add_text(s, 2.3, ly2, 2.7, 0.6, "…072500_d59574 ✗", size=TAB, bold=True, color="white", fill="red", align="c",
         anchor="m", rounded=True)
add_arrow(s, 5.05, ly2 + 0.3, 5.9, ly2 + 0.3)
add_text(s, 5.95, ly2, 2.4, 0.6, "…072539_be011c ✓", size=TAB, bold=True, color="white", fill="green", align="c",
         anchor="m", rounded=True)
add_text(s, 8.5, ly2, 4.2, 0.6, "new run, watermark → 2026-07-30", size=TAB, anchor="m")
add_callout(s, "A rerun is safe only because nothing was half-published and the watermark did not move.",
            y=5.55, h=0.75, size=SMALL)
reg(s, "retry_vs_rerun", 2.5, merge([49, 46]), dict(objective="Distinguish an automatic retry (same run_id) from a "
                                                              "rerun (new run_id), with idempotency as the safety "
                                                              "condition.",
                                                    visual="Comparison table + two evidence lanes (scenario D).",
                                                    lab="LAB.md M4.6",
                                                    doc="reliability_and_observability.md §3.G.4 (Idempotency)"))

# ---------------------------------------------------------------- 30 watermark scenario D
s = new("Failure, kept watermark, safe rerun — scenario D", "H. Incident Prevention & Recovery",
        "15_Execution_Evidence/11_scenarios/scenario_D.json (10/10 checks); 14_Testing/tests/"
        "test_integration_pipeline.py; 16_Technical_Documentation/reliability_and_observability.md")
chips(s, ["TERMINAL / CLI", "ACTUAL EVIDENCE"])
steps_ = [("Watermark", "2026-07-29 19:51:38", "navy"), ("Publish", "FAILED: permission denied", "red"),
          ("Kept", "fact_claim 17,820 → 17,820", "amber"), ("Review", "incident + LLM + human", "purple"),
          ("Rerun", "SUCCESS: 83 = 1 + 82", "green")]
w_ = (CONTENT_W - 4 * 0.25) / 5
for i, (t, b, col) in enumerate(steps_):
    add_card(s, X0 + i * (w_ + 0.25), 1.4, w_, 1.9, t, b, accent=col, body_size=TAB)
add_text(s, X0, 3.6, CONTENT_W, 1.1, "After the rerun: fact_claim **17,862**, watermark **2026-07-30 19:54:16** — "
         "committed only after publish **and** reconciliation.", size=SMALL)
add_callout(s, "If the watermark had moved after the failed publish, those changes would never be loaded again.",
            y=4.95, h=0.9, size=SMALL, fill="lt_red", color="ink")
reg(s, "watermark", 2.5, merge([50]), dict(objective="Prove with scenario D that a failed publish keeps the watermark "
                                                     "and the rerun loads exactly once.",
                                           visual="Five evidence cards + rerun result + consequence callout.",
                                           lab="LAB.md M4.6", doc="reliability_and_observability.md §3.G.6 (Watermark)",
                                           demo="Demo 5 (practice): `python 04_Data_Engineering_Fundamentals/"
                                                "step05_incremental_load.py --simulate 1 --inject "
                                                "fatal:warehouse_publish`, then without flags",
                                           expected="run 1 FAILED, fact_claim before = after, watermark unchanged; "
                                                    "rerun SUCCESS, fact_claim grows once (LAB.md M4.6)"))

# ---------------------------------------------------------------- 31 DAG failure path + recovery
s = new("Failure path and safe recovery", "H. Incident Prevention & Recovery",
        "09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py; 03_Database_Setup/sql/05_monitoring_tables.sql; "
        "runbook_incidents.md; Beyer et al. (2018) SRE Workbook ch. 9")
chips(s, ["AIRFLOW UI"])
add_card(s, X0, 1.35, 5.9, 4.2, "When a task fails (Airflow DAG)", [
    "gate FAIL → quarantine_batch → BLOCKED",
    "any main task fails → incident, LLM diagnosis, human review",
    "mark_run_failed exits 1 — the status tells the truth"], accent="navy", body_size=SMALL, bullets=True)
add_card(s, 6.8, 1.35, 5.9, 4.2, "Recovery checklist", [
    "fix the cause, then a controlled rerun",
    "reconciliation PASS, totals match",
    "quality checks pass, freshness restored",
    "update the incident record"], accent="green", body_size=SMALL, bullets=True)
add_callout(s, "Restarting a job is not recovery — validated data is.", y=5.8, h=0.6, size=SMALL)
reg(s, "failure_path", 3.5, merge([51, 52]), dict(objective="Show how the DAG isolates failures, keeps an honest final "
                                                          "status, and what safe recovery checks.",
                                                visual="DAG failure card + recovery checklist card.",
                                                lab="LAB.md M4.6", doc="runbook_incidents.md"))

# ---------------------------------------------------------------- 32 AI
s = new("AI helps investigate; controls stay essential", "I. AI for Reliability",
        "Liu et al. (2008); Chandola et al. (2009); project: msig_de/anomaly_model.py, msig_de/incidents.py, "
        "scenario_D.json; PROJECT_STATUS.md")
add_table(s, X0, 1.35, CONTENT_W, [
    ["AI capability", "Status"],
    ["Batch anomaly detection (robust seasonal + Isolation Forest)", "EXECUTED"],
    ["LLM incident diagnosis — sanitized evidence, validated JSON", "EXECUTED (scenarios B, D)"],
    ["Operational anomaly model (durations, retries)", "CONCEPT ONLY"],
    ["Failure prediction", "CONCEPT ONLY"],
], col_w=[8.4, 3.7], size=TAB, row_h=0.55)
add_text(s, X0, 4.4, CONTENT_W, 0.9, "Limits: false alarms, missed anomalies, wrong hypotheses, sensitive data in "
         "prompts.", size=SMALL)
add_callout(s, "LLM output is a hypothesis — a human verifies and decides.", y=5.55, h=0.7, size=SMALL,
            fill="purple")
reg(s, "ai", 3.5, merge([54]), dict(objective="Separate executed AI capabilities from concepts and state the limits.",
                                    visual="Capability/status table + limits + callout.", lab="— (M3/M5)",
                                    doc="PROJECT_STATUS.md; reliability_and_observability.md §3.G.7"))

# ---------------------------------------------------------------- 33 integrated scenarios
s = new("Four tested scenarios, end to end", "K. Integrated Case",
        "15_Execution_Evidence/11_scenarios/scenario_A–D.json, scenario_summary.md; "
        "15_Execution_Evidence/07_reliability/alert_firing_history.json")
chips(s, ["ACTUAL EVIDENCE"])
add_table(s, X0, 1.35, CONTENT_W, [
    ["Scenario", "What happened", "Signal", "Checks"],
    ["A · Normal", "87 claims, 0 quarantined, 87 published", "PASS", "4/4"],
    ["B · Data quality", "gate FAIL → BLOCKED", "QualityGateFailed", "9/9"],
    ["C · Anomaly", "spike 116 vs 36; missing 0 vs 34.5", "AbnormalBatchVolume", "8/8"],
    ["D · Transient + fatal", "RETRY → SUCCESS; publish FAILED; rerun", "PipelineRunFailed", "10/10"],
    ["Abnormal duration", "rule exists (300 s); runs take ~1 s", "not executed", "concept"],
], col_w=[2.7, 4.9, 3.0, 1.5], size=TAB, row_h=0.6)
add_callout(s, "Each scenario: a signal, an alert or block, a recovery path, stored evidence.", y=5.4, h=0.75,
            size=SMALL)
reg(s, "scenarios", 2, merge([55]), dict(objective="Connect the module to four executed scenarios and one concept.",
                                         visual="Scenario evidence table.", lab="LAB.md M4.6",
                                         doc="15_Execution_Evidence/11_scenarios/scenario_summary.md"))

# ---------------------------------------------------------------- 34 knowledge check (single)
s = new("Knowledge check — six questions", "K. Integrated Case",
        f"Answers and discussion: {GUIDE} §9 (trainer only)")
for i, q in enumerate([
        "A run took 45 s, but the report shows two-day-old data. Duration SLA or freshness?",
        "A run fails at 10:00:00. By about when is PipelineRunFailed firing — and why?",
        "Why is Prometheus not restarted for every pipeline run?",
        "Retry or rerun: which creates a new run_id, and when is each safe?",
        "Claims: staged 17,191, quarantined 374, dups 151. How many published for PASS?",
        "Why must the watermark not advance after a failed batch?"]):
    yy = 1.35 + i * 0.85
    add_text(s, X0, yy, 0.7, 0.72, f"Q{i + 1}", size=BODY, bold=True, color="white", fill="purple", align="c",
             anchor="m", rounded=True)
    add_text(s, 1.45, yy, 11.25, 0.72, q, size=SMALL, anchor="m", fill="light", inset=0.1)
reg(s, "kc", 5, {
    "TUJUAN": "Mengecek pemahaman inti M4 sebelum praktik: freshness vs durasi, timing alert, persistent service, "
              "retry vs rerun, rumus rekonsiliasi, watermark.",
    "KONSEP UTAMA & YANG DIJELASKAN": "Beri 2–3 menit diskusi berpasangan, lalu minta 2–3 jawaban lisan. Jawaban dan "
                                      f"pembahasan ada di {GUIDE} §9 (trainer only, tidak ikut paket peserta). Pertanyaan "
                                      "tambahan (kosakata, NO_RETRY, backoff, Grafana mati) juga ada di sana.",
    "PERTANYAAN KE PESERTA": "Gunakan enam pertanyaan di slide; minta satu peserta menghitung Q5 di papan.",
    "MISKONSEPSI UMUM": "'Run cepat berarti data segar.' Durasi dan freshness adalah dua sinyal berbeda.",
    "TRANSISI": "Sekarang praktik: query, alert, gagal, pulih."},
    dict(objective="Check the core M4 concepts in one round before practice.", visual="Six-question list.",
         lab="LAB.md M4.2–M4.6 Pertanyaan Pemahaman", doc=f"{GUIDE} §9 (trainer only)"))

# ---------------------------------------------------------------- 35 guided practice
s = new("Guided practice (26 min): query, alert, fail, recover", "L. Guided Practice",
        "17_Praktikum/M4_Pipeline_Reliability/LAB.md; latihan/*; 07_Pipeline_Reliability/"
        "step15_collect_pipeline_metrics.py; 13_Infrastructure/native/observability.sh")
chips(s, ["TERMINAL / CLI", "PROMETHEUS UI", "GRAFANA UI"])
add_table(s, X0, 1.35, CONTENT_W, [
    ["Min", "Exercise", "Run / open", "Expected"],
    ["0–7", "M4.2 SQL", "`jalankan_sql.py` m4_q2…sql --tampil", "*_EXISTS rules on top"],
    ["7–12", "M4.3 alert rule", "latihan rule → `cek.py M4`", "checker passes"],
    ["12–16", "M4.5 load rule", "praktikum_rules.yml → reload", "rule at /alerts"],
    ["16–23", "M4.6 fail + rerun", "`step05_incremental_load.py`", "FAILED, then SUCCESS"],
    ["23–26", "M4.4 concept", "latihan/m4_dashboard_konsep.md", "5-panel draft"],
], col_w=[1.0, 2.6, 5.1, 3.4], size=TAB, row_h=0.6)
add_text(s, X0, 5.15, 7.4, 1.2, ["**Core track (all OS):** M4.2, M4.3, M4.6", "**Full track:** M4.5 (services "
                                 "running)"], size=SMALL, para_space=4)
add_text(s, 8.2, 5.15, 4.5, 1.1, "Never project kunci/ or .env. Grafana in viewer mode.", size=TAB, bold=True,
         color="white", fill="red", rounded=True, anchor="m", align="c")
reg(s, "practice", 26, merge([56], KONSEP="LAB.md dirancang 60–75 menit; di kelas tersedia 26 menit di slide ini "
                                          "(Demo 2–4 sudah dibawakan di bagian teori). Jalur Inti (semua OS): M4.2, "
                                          "M4.3, M4.6. Jalur Lengkap (exporter/Prometheus/Grafana native): M4.5 — "
                                          "trainer mendemokan bila peserta tidak bisa menjalankan. Perintah persis "
                                          "ada di LAB.md dan di M4_Trainer_Teaching_Guide.md §4."),
    dict(objective="Run the realistic practice sequence with verified commands and expected outputs.",
         visual="Practice timetable + track note + safety box.", lab="LAB.md §7 (M4.2, M4.3, M4.5, M4.6, M4.4)",
         doc="17_Praktikum/M4_Pipeline_Reliability/LAB.md",
         demo="Follow the table; exact commands in LAB.md",
         expected="see the Expected column; `python 17_Praktikum/cek.py M4` passes"))

# ---------------------------------------------------------------- 36 dashboard concept
s = new("Monitoring Dashboard Concept: the module output", "M. Monitoring Dashboard Concept",
        "13_Infrastructure/grafana/dashboards/*.json; alert_rules.yml; M4_Monitoring_Dashboard_Concept.md; "
        "17_Praktikum/M4_Pipeline_Reliability/latihan/m4_dashboard_konsep.md")
chips(s, ["VS CODE"])
panels = [("1 Health", "last run success · hours since success", "blue"),
          ("2 Performance", "run and task duration · retries", "teal"),
          ("3 Processing & quality", "rows published / quarantined · gate", "amber"),
          ("4 Freshness & anomalies", "watermark lag · claim_count vs baseline", "purple"),
          ("5 Alerts & incidents", "firing alerts · open incidents · reviews", "red")]
pw = (CONTENT_W - 0.3) / 2
for i, (t, b, col) in enumerate(panels):
    if i == 0:
        add_card(s, X0, 1.35, CONTENT_W, 1.25, t, b, accent=col, body_size=SMALL)
        continue
    r_, c_ = divmod(i - 1, 2)
    add_card(s, X0 + c_ * (pw + 0.3), 2.8 + r_ * 1.45, pw, 1.3, t, b, accent=col, body_size=SMALL)
add_text(s, X0, 5.85, CONTENT_W, 0.5, "For the on-call team: healthy? fresh? complete? what to do? — in 30 seconds.",
         size=SMALL, italic=True, align="c")
reg(s, "concept", 3, merge([57]), dict(objective="Present the official output: a five-panel monitoring dashboard "
                                                 "concept.",
                                       visual="Five panel cards (health first).", lab="LAB.md M4.4",
                                       doc="M4_Monitoring_Dashboard_Concept.md; M4_Monitoring_Metric_Catalog.md",
                                       demo="Start Exercise M4.4 `latihan/m4_dashboard_konsep.md`",
                                       expected="five-panel draft (finished after class)"))

# ---------------------------------------------------------------- 37 summary
s = new("Monitor. Detect. Alert. Prevent. Recover.", "N. Summary", None)
caps = [("MONITOR", "collect the signals", "blue"), ("DETECT", "failures + anomalies", "teal"),
        ("ALERT", "call the right person", "amber"), ("PREVENT", "controls first", "green"),
        ("RECOVER", "validate, then trust", "purple")]
cw5 = (CONTENT_W - 4 * 0.2) / 5
for i, (t, b, col) in enumerate(caps):
    add_card(s, X0 + i * (cw5 + 0.2), 1.4, cw5, 1.75, t, b, accent=col, body_size=TAB, title_size=SMALL)
add_text(s, X0, 3.5, CONTENT_W, 1.0, "Day 1: M1 moves data · M2 queries it with AI · M3 protects its quality · "
         "**M4 keeps it reliable and visible**.", size=SMALL)
add_text(s, X0, 4.75, CONTENT_W, 1.3, "**Day 2 · M5 — AI in Data Pipeline & Workflow**\nHow can AI become an "
         "executable step of an automated enterprise workflow?", size=SMALL, color="white", fill="purple",
         rounded=True, anchor="m")
reg(s, "summary", 3.5, merge([58], KONSEP="Ulangi lima kemampuan dalam satu kalimat masing-masing, lalu tutup Hari 1. "
                                        "Knowledge check sudah dilakukan sebelum praktik; bila waktu tersisa, minta "
                                        "peserta menyebut satu metrik dan satu alert yang akan mereka pakai di tim.",
                           PERTANYAAN="'Metrik apa yang pertama kali Anda pasang untuk pipeline tim Anda?'"),
    dict(objective="Summarise the five capabilities, close Day 1 and bridge to M5.",
         visual="Five capability cards + Day-1 line + M5 banner.", lab="LAB.md completion checklist",
         doc=f"{GUIDE}"))

# ---------------------------------------------------------------- 38 references
s = new("References", "References · optional", "See M4_Reference_Register.md")
add_text(s, X0, 1.35, 5.9, 5.1, [
    "[1] Beyer et al. (2016). Site Reliability Engineering. O'Reilly. sre.google/sre-book",
    "[2] Beyer et al. (2018). The Site Reliability Workbook. O'Reilly.",
    "[3] Prometheus docs — overview, metric types, alerting. prometheus.io/docs",
    "[4] Grafana docs — dashboards, alerting (v13.3). grafana.com/docs",
    "[5] OpenTelemetry docs — signals. opentelemetry.io"], size=TAB, para_space=8)
add_text(s, 6.8, 1.35, 5.9, 5.1, [
    "[6] Apache Airflow 2.10.5 docs — tasks, retries, trigger rules.",
    "[7] Liu, Ting, Zhou (2008). Isolation Forest. IEEE ICDM.",
    "[8] Chandola, Banerjee, Kumar (2009). Anomaly Detection: A Survey. ACM CSUR.",
    "[9] Project: msig_de/, 13_Infrastructure/, 15_Execution_Evidence/, 16_Technical_Documentation/, "
    "17_Praktikum/M4_Pipeline_Reliability/"], size=TAB, para_space=8)
reg(s, "references", 0, merge([59]), dict(objective="Optional reference list (0 live minutes).",
                                          visual="Two-column reference list.", lab="—", doc="M4_Reference_Register.md"))

# header blok kode (toolkit: 13 pt) → 16 pt agar tipografi konsisten (kode/tabel ≥ 16 pt)
for sl, *_r in SLIDES:
    for sh in sl.shapes:
        if sh.has_text_frame:
            for p_ in sh.text_frame.paragraphs:
                for r_ in p_.runs:
                    if r_.font.name == "Menlo" and r_.font.size is not None and r_.font.size.pt == 13:
                        r_.font.size = Pt(16)
                        sh.text_frame.margin_top = sh.text_frame.margin_bottom = Inches(0.01)

# ============================================================================================ urutan, hapus baseline
for b in BASE[1:]:
    d.delete(b)
for i, (sl, *_rest) in enumerate(SLIDES):
    d.move(sl, i)
assert len(d.slides) == len(SLIDES) <= 40, len(d.slides)

# notes: hapus rujukan nomor slide lama / 'slide berikutnya' yang tidak lagi tepat
FIX = [(r"sebelum dipakai di slide berikutnya", "sebelum dipakai di slide-slide berikutnya"),
       (r"ada di slide berikutnya", "ada di slide ini"),
       (r"di slide 'Logging in code'", "di slide 'One structured log line'"),
       (r"\(kotak hijau di slide\)", "(lihat tabel rule di slide)"),
       (r" agar diagram tidak membingungkan", ""),
       (r"Demo 2–4 sudah ditunjukkan di slide masing-masing, sehingga menit 14–20 dipakai peserta untuk M4\.5 "
        r"\(memuat rule\)\.", "Demo 2–4 sudah ditunjukkan di bagian teori; menit 12–16 dipakai untuk M4.5 (memuat rule)."),
       (r"blok praktik 32 menit = 26 menit di slide ini \+ Demo 2–4 yang sudah dibawakan di slide 30, 32, 37\.",
        "26 menit di slide praktik (Demo 2–4 sudah dibawakan di bagian teori).")]
total = 0
meta = []
for n, (sl, key, mins, notes, m) in enumerate(SLIDES, 1):
    parts = [f"{k}: {notes[k]}" for k in ORDER if k in notes]
    txt = "\n\n".join(parts + [f"DURASI: {mins:g} menit".replace(".", ",")])
    for a_, b_ in FIX:
        txt = re.sub(a_, b_, txt)
    set_notes(sl, txt)
    total += mins
    src = next((sh.text_frame.text[8:] for sh in sl.shapes if sh.has_text_frame
                and sh.text_frame.text.startswith("Source: ")), "")
    sec = next((sh.text_frame.text for sh in sl.shapes if sh.has_text_frame
                and abs(sh.top / E - 0.2) < 0.06 and sh.text_frame.text.strip()), "")
    meta.append({"n": n, "key": key, "title": slide_title(sl).replace("\n", " "), "section": sec, "minutes": mins,
                 "notes": txt, "meta": m, "source": src})
assert abs(total - 135) < 1e-9, f"total menit {total} ≠ 135"

OUT.parent.mkdir(parents=True, exist_ok=True)
d.save(OUT)
META_OUT.write_text(json.dumps({"slides": meta}, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"wrote {OUT.relative_to(ROOT)}: {len(SLIDES)} slides (baseline 38), minutes {total:g}")

# ============================================================================================ deck Bahasa Indonesia (_ID)
# Layout identik dengan deck English; hanya teks slide diganti dari build/id_translations.json; notes tidak diubah.
from translate_deck import build_id  # noqa: E402

EN_PATH = OUT
ID_PATH = ROOT / "18_M4_Presentation" / "M4_Pipeline_Reliability_MSIG_ID.pptx"
BUILD_DIR = HERE
build_id(EN_PATH, BUILD_DIR / 'id_translations.json', ID_PATH)
