"""build_M8.py — membangun ulang KEDUA deck M8 dari baseline (idempotent).

Pemakaian (repo root, python3 sistem dengan python-pptx >= 1.0; tidak butuh .venv):
    python3 18_M8_Presentation/build/build_M8.py

Input (tidak pernah diubah):
    18_M8_Presentation/build/baseline/M8_Presentation_and_Discussion_MSIG.pptx        (15 slide)
    18_M8_Presentation/build/baseline/M8_Participant_Final_Presentation_Template.pptx (8 slide)
Output (path resmi):
    18_M8_Presentation/M8_Presentation_and_Discussion_MSIG.pptx        (deck trainer, 23 slide)
    18_M8_Presentation/M8_Participant_Final_Presentation_Template.pptx (template kelompok, 13 slide)
    + versi Bahasa Indonesia *_ID.pptx untuk keduanya (translate_deck.build_id, kamus build/id_translations*.json)

Tipografi (GUIDE_PPT ADDENDUM 3): judul 30 pt satu baris, body 18–20 pt, tabel/kode ≥ 16 pt; hanya chip/label/
footer ≤ 12 pt. fit_check() di akhir build menggagalkan build bila ada perkiraan overflow (render dinonaktifkan).

Juga memeriksa (read-only) bahwa M8_Participant_Evaluation_Scorecard.xlsx konsisten dengan
M8_Technical_Assessment_Rubric.md (kategori E1–E8 + bobot). Scorecard TIDAK diubah bila konsisten; bila tidak
konsisten build gagal keras supaya perbaikan dilakukan sadar (lihat check_scorecard()).

Aturan konten (lihat 18_Presentation_Tools/msig_deck.py + GUIDE_PPT):
- Teks slide berbahasa Inggris; speaker notes Bahasa Indonesia; notes ikut paket peserta → TANPA arah jawaban.
  Arah jawaban diskusi ada di M8_Technical_Discussion_Question_Bank.md dan M8_Trainer_Facilitation_Guide.md
  (keduanya trainer-only, dikecualikan buat_paket_peserta.py).
- Semua angka berasal dari 15_Execution_Evidence/* atau 16_Technical_Documentation/known_limitations.md dan diberi
  label ACTUAL EVIDENCE / EXPECTED OUTPUT / SIMULATED RESULT / ILLUSTRATIVE EXAMPLE.
- Item PROPOSED ENHANCEMENT / PRODUCTION RECOMMENDATION tidak pernah disajikan sebagai fitur yang sudah ada.
"""
from __future__ import annotations

import copy
import io
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "18_Presentation_Tools"))

from msig_deck import (  # noqa: E402
    X0, CONTENT_W, Deck, add_callout, add_card, add_chip, add_code, add_flow, add_legend, add_table, add_text,
    rgb, set_notes, slide_title,
)
from pptx.util import Inches, Pt  # noqa: E402

MOD = ROOT / "18_M8_Presentation"
BASE = HERE / "baseline"
TRAINER = "M8_Presentation_and_Discussion_MSIG.pptx"
TEMPLATE = "M8_Participant_Final_Presentation_Template.pptx"

LIMITS = "16_Technical_Documentation/known_limitations.md"
SCEN = "15_Execution_Evidence/11_scenarios"


# ============================================================================================ helper lokal
def ensure_slide_numbers(deck, ref_slide) -> int:
    """Workaround: Deck.new_slide (msig_deck) tidak menyalin placeholder nomor slide dari layout, sehingga slide
    baru tanpa nomor. Salin elemen placeholder sldNum (field slidenum, otomatis mengikuti urutan) dari slide lama."""
    def has_num(sl):
        return any(sh.is_placeholder and sh.placeholder_format.type == 13 for sh in sl.shapes)
    src = next(sh._element for sh in ref_slide.shapes if sh.is_placeholder and sh.placeholder_format.type == 13)
    n = 0
    for sl in deck.slides:
        if not has_num(sl):
            sl.shapes._spTree.append(copy.deepcopy(src))
            n += 1
    return n


def chip_row(s, x, y, labels, *, w=None, gap=0.15, size=12):
    """Deretan chip horizontal; kembalikan x akhir."""
    for lab in labels:
        sh = add_chip(s, x, y, lab, w=w, size=size)
        x += sh.width / 914400 + gap
    return x


def prompt_box(s, x, y, w, h, heading, prompt, *, head_size=18, size=16, fill="lt_grey", accent="navy"):
    """Kotak isian template: heading tebal + prompt abu-abu miring dalam [kurung] untuk diganti kelompok."""
    add_text(s, x, y, w, h, "", fill=fill, rounded=True)
    add_text(s, x + 0.15, y + 0.08, w - 0.3, 0.4, heading, size=head_size, bold=True, color=accent)
    return add_text(s, x + 0.15, y + 0.5, w - 0.3, h - 0.58, prompt, size=size, italic=True, color="grey")


def evidence_strip(s, tag, text, *, y=5.72, h=0.82, fill="lt_green"):
    """Pita 'EVIDENCE REQUIRED' + tag evidence (spec §10) + apa & di mana buktinya."""
    add_text(s, X0, y, CONTENT_W, h, "", fill=fill, rounded=True)
    add_chip(s, X0 + 0.12, y + 0.07, "EVIDENCE REQUIRED", color="navy", w=2.45, size=12)
    add_chip(s, X0 + 0.12, y + 0.43, tag, w=2.45, size=12)
    add_text(s, X0 + 2.75, y + 0.04, CONTENT_W - 2.9, h - 0.08, text, size=16, anchor="m")


def code_header_label(s, header):
    """add_code (msig_deck) memberi header 13 pt; ADDENDUM 3: label ≤ 12 pt atau teks ≥ 16 pt. Bar header setinggi
    0.38 in tidak muat 16 pt → jadikan label 12 pt (seperti chip)."""
    for sh in s.shapes:
        if sh.has_text_frame and sh.text_frame.text == header:
            for r in sh.text_frame.paragraphs[0].runs:
                r.font.size = Pt(12)


def bracket_table(s, x, y, w, header, n_rows, col_w, *, size=16, row_h=0.45, fill_cells=None):
    rows = [header] + [[(fill_cells[j] if fill_cells else "[ ]") for j in range(len(header))] for _ in range(n_rows)]
    return add_table(s, x, y, w, rows, col_w=col_w, size=size, row_h=row_h)


# ============================================================================================ TRAINER DECK
# ADDENDUM 3 (tipografi): semua slide konten dibangun ulang sebagai slide baru yang bersih (judul 30 pt satu baris,
# body 18–20 pt, tabel/kode ≥ 16 pt, chip/legend/footer 10–12 pt, ≤ 6 bullet, ±45 kata). Dari baseline hanya cover
# yang dipertahankan (teks dipersingkat lalu ukuran dinaikkan); screenshot referensi diambil dari baseline slide 5.
SEC_OPEN, SEC_PRES, SEC_EVAL, SEC_DISC, SEC_FB, SEC_CLOSE = (
    "Opening", "Participant presentation", "Validation & evaluation", "Discussion", "Feedback & production", "Close")


def set_para(shape, lines, size, *, bold=None):
    """Ganti teks shape baseline per paragraf (format run pertama dipertahankan) dan set ukuran font."""
    tf = shape.text_frame
    paras = list(tf.paragraphs)
    lines = [lines] if isinstance(lines, str) else list(lines)
    assert len(paras) >= len(lines), (shape.text_frame.text, lines)
    for p, ln in zip(paras, lines):
        runs = list(p.runs)
        runs[0].text = ln
        for r in runs[1:]:
            r._r.getparent().remove(r._r)
        runs[0].font.size = Pt(size)
        if bold is not None:
            runs[0].font.bold = bold
    for p in paras[len(lines):]:
        p._p.getparent().remove(p._p)


def bullets(s, x, y, w, h, items, *, size=20, **kw):
    return add_text(s, x, y, w, h, items, size=size, bullets=True, para_space=10, **kw)


def build_trainer() -> Path:
    d = Deck(BASE / TRAINER)
    assert len(d.slides) == 15, "baseline trainer deck harus 15 slide"
    old = list(d.slides)
    cover = old[0]

    # screenshot referensi dari baseline "Demonstrate behaviour" (blob gambar, tanpa file baru di repo)
    shots = [io.BytesIO(sh.image.blob) for sh in d.find("Demonstrate behaviour").shapes if sh.shape_type == 13]
    assert len(shots) == 3

    # ---------------------------------------------------------------- 1 cover (baseline, dipersingkat)
    by_text = {sh.text_frame.text.split("\n")[0][:20]: sh for sh in cover.shapes if sh.has_text_frame}
    set_para(by_text["APPLIED AI ENTERPRIS"], "APPLIED AI ENTERPRISE TRAINING PROGRAM — AI FOR DATA ENGINEERING", 16)
    set_para(by_text["Do not only show wha"], "Explain why, demonstrate how, prove what is validated — and name "
             "what must improve.", 20)
    set_para(by_text["Day 2 · 14.45–16.15 "], ["Day 2 · 14.45–16.15 · 90 minutes", "Output: Final Presentation"], 18)
    set_para(by_text["MSIG Life × MAXY Aca"], "MSIG Life × MAXY Academy", 18)
    for k in ("1  EXPLAIN", "2  DEMONSTRATE", "3  VALIDATE", "4  EVALUATE", "5  DISCUSS", "6  IMPROVE"):
        set_para(by_text[k], k, 18)
    set_para(by_text["Synthetic training p"], "Synthetic training data. Reference results belong to the trainer, "
             "not to any group.", 16)

    # ---------------------------------------------------------------- 2 business question + objectives
    s = d.new_slide("Can we trust the claims report?", SEC_OPEN,
                    source="17_Praktikum/M8_Presentasi/LAB.md §1 (business problem) · §2 (learning objectives)")
    add_text(s, X0, 1.4, 5.8, 4.2, "", fill="lt_blue", rounded=True)
    add_text(s, X0 + 0.25, 1.55, 5.3, 0.5, "Management asks", size=20, bold=True, color="navy")
    add_text(s, X0 + 0.25, 2.2, 5.3, 3.2, ["1.  Can the claims report be trusted?", "2.  What happens when it fails?",
                                           "3.  What is missing for production?"], size=20, para_space=18)
    add_text(s, 6.7, 1.4, 6.0, 4.2, "", fill="light", rounded=True, line="teal")
    add_text(s, 6.95, 1.55, 5.5, 0.5, "After M8 you can", size=20, bold=True, color="teal")
    bullets(s, 6.95, 2.2, 5.5, 3.2, ["Tell one story: problem → production plan", "Back every claim with evidence",
                                     "Separate implemented from proposed", "Explain AI's role and its limits"])
    add_callout(s, "Output: the Final Presentation — every claim with evidence", y=5.9, size=20)

    # ---------------------------------------------------------------- 3 eight modules → one prototype
    s = d.new_slide("From eight modules to one working prototype", SEC_OPEN,
                    source="PROJECT_STATUS.md · 17_Praktikum/M8_Presentasi/LAB.md (evidence sources per module)")
    mods = [("M1", "architecture"), ("M2", "AI-assisted SQL"), ("M3", "DQ checklist"), ("M4", "dashboard concept"),
            ("M5", "AI workflow"), ("M6", "governance checklist"), ("M7", "scenario worksheet")]
    bw, gap = 1.6, (CONTENT_W - 7 * 1.6) / 6
    for i, (m, out) in enumerate(mods):
        add_text(s, X0 + i * (bw + gap), 1.4, bw, 1.35, [f"**{m}**", out], size=16, fill="lt_blue", align="c",
                 anchor="m", rounded=True, inset=0.06)
    add_text(s, 3.9, 3.0, 5.5, 0.75, "M8 · Final Presentation", size=22, bold=True, color="white", fill="navy",
             align="c", anchor="m", rounded=True)
    add_text(s, X0, 4.05, CONTENT_W, 1.5, "", fill="lt_amber", rounded=True)
    add_chip(s, X0 + 0.2, 4.2, "TRAINER REFERENCE", color="amber", w=2.6)
    add_text(s, X0 + 0.2, 4.6, CONTENT_W - 0.4, 0.85, "39/39 scenario expectations · 107 tests passed (full suite, "
             "3 Dec 2026) · praktikum 89/89 (macOS). Not participant results.", size=18)
    add_callout(s, "Groups connect evidence they already produced — no new material.", y=5.9, size=20)

    # ---------------------------------------------------------------- 4 show / explain / validate + 90 menit
    s = d.new_slide("Show it, explain it, prove it — in 90 minutes", SEC_OPEN,
                    source="17_Praktikum/M8_Presentasi/LAB.md M8.4 (schedule options per group count)")
    for i, (k, v, col) in enumerate([("VALIDATE", "evidence vs expected", "teal"), ("EXPLAIN", "why it works",
                                     "blue"), ("SHOW", "the output", "grey")]):
        add_text(s, X0, 1.4 + i * 0.95, 4.6, 0.8, f"**{k}**  {v}", size=20, color="white", fill=col, anchor="m",
                 rounded=True, inset=0.15)
    add_text(s, X0, 4.35, 4.6, 0.5, "All three are assessed.", size=18, italic=True, color="grey")
    add_text(s, 5.6, 1.4, 7.1, 0.45, "90 minutes", size=18, bold=True, color="navy")
    xx = 5.6
    for mins, col in [(10, "grey"), (40, "teal"), (20, "blue"), (15, "purple"), (5, "navy")]:
        ww = 7.1 * mins / 90
        add_text(s, xx, 1.9, ww - 0.04, 0.55, str(mins), size=16, bold=True, color="white", fill=col, align="c",
                 anchor="m", inset=0.02)
        xx += ww
    add_text(s, 5.6, 2.5, 7.1, 0.4, "brief · present · questions · feedback · close", size=16, color="grey")
    add_table(s, 5.6, 3.05, 7.1, [["Groups", "Present", "Discuss"], ["4", "10 min", "5 min"],
                                  ["5–6", "7 min", "3–5 min"], ["7+", "5 min lightning", "selected demos"]],
              col_w=[1.6, 2.75, 2.75], size=16, row_h=0.5)
    add_callout(s, "Wrap-up & Next Steps (16.15–17.00) is a separate session.", y=5.9, size=20)

    # ---------------------------------------------------------------- 5–6 struktur 12 bagian
    hdr = ["#", "Part", "What to show", "Evidence required"]
    cw = [0.6, 2.7, 4.9, 3.9]
    s = d.new_slide("12-part presentation (1/2): problem to AI", SEC_PRES,
                    source="17_Praktikum/M8_Presentasi/LAB.md M8.2 · latihan/m8_kerangka_presentasi.md (17 sections)")
    add_table(s, X0, 1.4, CONTENT_W, [hdr,
              ["1", "Business problem", "Problem, objective, success criterion", "M7 worksheet §1–2"],
              ["2", "Architecture", "Diagram; every box labelled", "`m1_arsitektur.md`"],
              ["3", "Data flow", "One run_id: source → staging → warehouse", "Your reconciliation"],
              ["4", "Implementation", "Commands run; your M7.13 change", "Changed file + output"],
              ["5", "Data quality", "Failed rule, gate decision, quarantine", "`gate` in scenario JSON"],
              ["6", "AI integration", "SQL, DETECT · ENRICH · DIAGNOSE, LLM mode", "`cek.py M2`; `llm.mode`"]],
              col_w=cw, size=16, row_h=0.6)
    add_callout(s, "One template slide per part. Start from the problem, not the tools.", y=5.9, size=20)

    s = d.new_slide("12-part presentation (2/2): operations to production", SEC_PRES,
                    source="17_Praktikum/M8_Presentasi/LAB.md M8.2–M8.3 · M8_Production_Readiness_Gap_Analysis.md "
                           "Part B")
    add_table(s, X0, 1.4, CONTENT_W, [hdr,
              ["7", "Monitoring", "Metrics, alerts, retry, safe rerun", "Grafana or task_runs"],
              ["8", "Governance", "Three controls + one honest gap", "`cek.py M6`; M6 checklist"],
              ["9", "Execution evidence", "Predicted vs actual; normal + failure", "`checks` in scenario JSON"],
              ["10", "Challenges", "What did not work, and why", "Error or failed check"],
              ["11", "Lessons learned", "What you would change next time", "Linked to a challenge"],
              ["12", "Production", "Workshop vs production; priorities", "Gap Analysis Part B"]],
              col_w=cw, size=16, row_h=0.6)
    add_callout(s, "7-minute slot: merge parts 3+4 and 7+8. Parts 10–11 share a slide.", y=5.9, size=20)

    # ---------------------------------------------------------------- 7 demo perilaku (screenshot referensi)
    s = d.new_slide("Demonstrate behaviour, not navigation", SEC_PRES,
                    source="15_Execution_Evidence/screenshots/airflow_main_dag_graph.png, grafana_01_pipeline_overview.png"
                           " · 15_Execution_Evidence/12_application/screenshots/pipeline_reconciliation.png")
    caps = ["Airflow — msig_04 DAG graph", "Grafana — pipeline overview", "Streamlit — runs by scenario"]
    for i, (img, cap) in enumerate(zip(shots, caps)):
        x = X0 + i * 4.1
        pic = s.shapes.add_picture(img, Inches(x), Inches(1.4), width=Inches(3.9))
        if pic.height > Inches(2.2):  # batasi tinggi, pertahankan rasio
            ratio = Inches(2.2) / pic.height
            pic.height, pic.width = Inches(2.2), int(pic.width * ratio)
        add_text(s, x, 3.7, 3.9, 0.4, cap, size=16, bold=True)
        add_chip(s, x, 4.12, "TRAINER REFERENCE", color="amber", w=2.4)
    add_text(s, X0, 4.65, 5.95, 1.0, "**Live:** read-only steps only — `cek.py M7`, scenario JSON, one Streamlit "
             "page.", size=18, fill="lt_blue", rounded=True, anchor="m")
    add_text(s, 6.75, 4.65, 5.95, 1.0, "**Must show one failure:** detection → policy → recovery or review.",
             size=18, fill="lt_amber", rounded=True, anchor="m")
    add_callout(s, "Explain what the output means — do not navigate source code.", y=5.9, size=20)

    # ---------------------------------------------------------------- 8 resep demo read-only
    s = d.new_slide("Demo recipe: one claim, one run_id, seven steps", SEC_PRES,
                    source=f"{SCEN}/scenario_B.json · 17_Praktikum/cek.py (cek_m7) · 12_Application/views/20_run_trace.py")
    add_text(s, X0, 1.35, CONTENT_W, 0.5, "**Read-only:** no pipeline rerun. Prerequisite: `cek.py M7` passes.",
             size=18, fill="lt_amber", rounded=True, anchor="m")
    steps = [("1 Open", "VS CODE", "`scenario_<X>.json` of your group"),
             ("2 Review", "VS CODE", "`checks[]` and the run_id"),
             ("3 Execute", "TERMINAL / CLI", "`python 17_Praktikum/cek.py M7` (read-only)"),
             ("4 Inspect", "STREAMLIT UI", "H. Execution History → Run ID Traceability"),
             ("5 Validate", "DATABASE CLIENT", "count vs count DISTINCT claim_number"),
             ("6 Interpret", "PRESENTATION", "9/9 = tested scenario behaved per policy"),
             ("7 Cite", "PRESENTATION", "run_id + evidence file in the slide footer")]
    for i, (lab, chip, instr) in enumerate(steps):
        yy = 2.0 + i * 0.64
        add_text(s, X0, yy, 1.9, 0.56, lab, size=16, bold=True, color="white", fill="teal", anchor="m",
                 rounded=True, inset=0.08)
        add_chip(s, 2.65, yy + 0.12, chip, w=2.1, size=11)
        add_text(s, 4.9, yy, 7.8, 0.56, instr, size=16, anchor="m", fill="light", inset=0.1)

    # ---------------------------------------------------------------- 9 peran AI
    s = d.new_slide("Why AI is there — and when it is not needed", SEC_PRES,
                    source=f"{LIMITS} (MP-1, MP-4, LL-1–LL-4) · PROJECT_STATUS.md · M5 AI Use Case Catalog")
    for i, (role, what, limit) in enumerate([
            ("DETECT", "Anomaly score → investigate, not reject", "Limit: robust baseline beat IF (F1 0.889 vs 0.333)"),
            ("ENRICH", "Risk score → advisory only", "Limit: ROC-AUC 0.6738 on synthetic labels"),
            ("DIAGNOSE", "LLM hypotheses → human review", "Limit: 37–135 s latency; can be wrong")]):
        x = X0 + i * 4.1
        add_card(s, x, 1.4, 3.9, 2.5, role, [what, f"**{limit}**"], accent=["blue", "teal", "purple"][i],
                 title_size=20, body_size=18)
    add_text(s, X0, 4.1, CONTENT_W, 0.7, "Ask: could rules do this without AI? Which LLM mode ran?",
             size=20, bold=True, color="navy", anchor="m")
    add_callout(s, "Knowing when AI is not needed earns credit — more models do not.", y=5.9, size=20)

    # ---------------------------------------------------------------- 10 label evidence + sitasi
    s = d.new_slide("Label every number: actual, expected or example", SEC_PRES,
                    source=f"{SCEN}/scenario_B.json (gate, run inc_20261211T072342_b14c06) · LAB.md M7.12 · "
                           f"{LIMITS} LL-1, IN-2")
    rows = [("ACTUAL EVIDENCE", "From a run you can name", "scenario_B.json: gate FAIL, 27 quarantined"),
            ("EXPECTED OUTPUT", "What should happen — not proof", "LAB M7.12: rerun SUCCESS, difference 0"),
            ("SIMULATED RESULT", "Real run, stand-in component", "OFFLINE_MOCK (rules-v1); LOCAL_LOG"),
            ("ILLUSTRATIVE EXAMPLE", "Invented to show a format", "Rubric example score 4.30")]
    for i, (tag, meaning, ex) in enumerate(rows):
        yy = 1.4 + i * 0.66
        add_chip(s, X0, yy + 0.13, tag, w=2.75, size=12)
        add_text(s, 3.5, yy, 4.0, 0.58, meaning, size=16, anchor="m", fill="light", inset=0.08)
        add_text(s, 7.65, yy, 5.05, 0.58, ex, size=16, anchor="m", fill="lt_grey", inset=0.08)
    add_code(s, X0, 4.15, CONTENT_W, 1.55,
             "Source: run inc_20261211T072342_b14c06 (BLOCKED) · RECORDED\n"
             f"        {SCEN}/scenario_B.json\n"
             "        → checks 9/9 · gate.decision FAIL",
             header="Slide footer · how to cite evidence (trainer reference run)", size=16, highlight=[1])
    code_header_label(s, "Slide footer · how to cite evidence (trainer reference run)")
    add_callout(s, "No run_id or file → say “not verified”.", y=5.9, size=20)

    # ---------------------------------------------------------------- 11 self-check
    s = d.new_slide("Before you present: six-point self-check", SEC_PRES,
                    source="17_Praktikum/M8_Presentasi/LAB.md M8.1–M8.5 (checklist, deductions) · cek.py cek_m8")
    for i, c in enumerate(["Every number cites a run_id or file",
                           "Every component labelled IMPLEMENTED, CONCEPTUAL or MOCK",
                           "LLM mode stated: REAL_API, OFFLINE_MOCK or not run",
                           "One failure case: detection → policy → recovery",
                           "Your own numbers — not copied from LAB.md",
                           "`cek.py M8` passes (no TODO left in the kerangka)"]):
        yy = 1.4 + i * 0.72
        add_text(s, X0, yy, 0.62, 0.6, "☐", size=24, bold=True, color="white", fill="teal", align="c", anchor="m",
                 rounded=True)
        add_text(s, 1.4, yy, 11.3, 0.6, c, size=20, anchor="m", fill="light", inset=0.12)
    add_text(s, X0, 5.85, CONTENT_W, 0.5, "cek.py M8 checks completeness only. The rubric judges quality.",
             size=18, italic=True, color="grey")

    # ---------------------------------------------------------------- 12 klaim → uji → bukti
    s = d.new_slide("Claim → test → evidence → conclusion", SEC_EVAL,
                    source=f"{SCEN}/scenario_B.json · scenario_summary.md · ISO/IEC 25010:2023 (acceptance criteria)")
    for i, (k, v, col) in enumerate([("CLAIM", "Pipeline blocks a corrupted claims feed", "grey"),
                                     ("TEST", "step20 --scenarios B", "blue"),
                                     ("EVIDENCE", "scenario_B.json: 9/9", "teal"),
                                     ("CONCLUSION", "Tested scenario behaved per policy", "navy")]):
        add_card(s, X0 + i * 3.08, 1.4, 2.86, 1.6, k, v, accent=col, title_size=16, body_size=18)
    add_text(s, X0, 3.1, CONTENT_W, 0.45, "…not “all corrupted feeds are handled”. One passed test is not proof of "
             "everything.", size=18, italic=True, color="grey")
    add_table(s, X0, 3.65, CONTENT_W, [["Test scenario", "Expected", "Actual", "Evidence", "Status"],
                                       ["B · corrupted feed (ref.)", "gate FAIL, quarantine",
                                        "as expected", "scenario_B.json 9/9", "Passed"],
                                       ["Your scenario", "", "", "", ""], ["Your failure case", "", "", "", ""]],
              col_w=[3.1, 3.3, 1.8, 2.5, 1.4], size=16, row_h=0.5)
    add_callout(s, "An honestly reported failed test is a learning outcome.", y=5.95, h=0.6, size=20)

    # ---------------------------------------------------------------- 13 rubrik E1–E8 + bobot
    s = d.new_slide("Eight assessment areas, weighted score out of 5", SEC_EVAL,
                    source="M8_Technical_Assessment_Rubric.md §1, §3 (proposed instructional rubric) · NIST AI 100-1 · "
                           "Breck et al. 2017")
    add_table(s, X0, 1.4, CONTENT_W, [["Area", "Weight", "Look for"],
              ["E1 Business relevance", "10%", "problem, outcome, fit"],
              ["E2 Data engineering", "15%", "flow, layers, grain, dependencies"],
              ["E3 SQL & data quality", "15%", "correct joins, rules, reconciliation, gate"],
              ["E4 AI integration", "20%", "right use case, validation, real vs mock"],
              ["E5 Reliability & monitoring", "10%", "failure handling, safe rerun, metrics"],
              ["E6 Governance & security", "10%", "privacy, access, secrets, human review"],
              ["E7 Prototype & evidence", "15%", "expected vs actual, honest limits"],
              ["E8 Communication", "5%", "storyline, answers, time"]],
              col_w=[3.7, 1.3, 7.1], size=16, row_h=0.46)
    add_callout(s, "Final = Σ (score 1–5 × weight). Polish and tool count are not assessed.", y=5.95, h=0.6, size=20)

    # ---------------------------------------------------------------- 14 pengurang nilai + pemetaan rubrik
    s = d.new_slide("What lowers a score — in either rubric", SEC_EVAL,
                    source="17_Praktikum/M8_Presentasi/LAB.md M8.5 · M8_Technical_Assessment_Rubric.md §5–§7")
    add_text(s, X0, 1.4, 5.6, 0.55, "Always deducted (LAB M8.5)", size=20, bold=True, color="white", fill="red",
             anchor="m", rounded=True)
    bullets(s, X0, 2.05, 5.6, 2.3, ["Conceptual component claimed as running", "LLM mode not stated",
                                    "LAB or reference numbers shown as yours"],
            size=18, fill="lt_red", rounded=True, inset=0.15)
    add_text(s, X0, 4.5, 5.6, 1.15, "**Not penalised:** an unavailable optional service — but no execution credit.",
             size=18, fill="lt_green", rounded=True, inset=0.12, anchor="m")
    add_table(s, 6.5, 1.4, 6.2, [["LAB.md criterion", "Weight", "E1–E8"],
                                 ["Business problem", "15%", "E1"], ["Technical evidence", "25%", "E2 E3 E5 E7"],
                                 ["AI role & limits", "20%", "E4"], ["Governance & security", "20%", "E6"],
                                 ["Group modification", "10%", "E7"], ["Communication", "10%", "E8"]],
              col_w=[3.0, 1.2, 2.0], size=16, row_h=0.5)
    add_callout(s, "The trainer announces ONE rubric before the first group.", y=5.95, h=0.6, size=20)

    # ---------------------------------------------------------------- 15–16 pertanyaan diskusi (tanpa jawaban)
    def questions(title, qs):
        s = d.new_slide(title, SEC_DISC)
        for i, q in enumerate(qs):
            yy = 1.4 + i * 0.76
            add_text(s, X0, yy, 0.7, 0.64, f"Q{i + 1}", size=20, bold=True, color="white", fill="purple",
                     align="c", anchor="m", rounded=True)
            add_text(s, 1.45, yy, 11.25, 0.64, q, size=20, anchor="m", fill="light", inset=0.12)
    questions("Discussion (1/2): data, SQL, quality and AI", [
        "How do you know a rerun did not duplicate data?",
        "Why commit the watermark after reconciliation, not extract?",
        "How did you verify the grain of AI-generated SQL?",
        "Why may an anomaly-flagged batch still be published?",
        "What does a negative Isolation Forest score mean?",
        "Which LLM suggestion did you reject? Which mode ran?"])
    questions("Discussion (2/2): operations, governance, production", [
        "Which task failure is retried, and which stops the run?",
        "What must never reach an LLM prompt — and what prevents it?",
        "Which governance control is hardest in your organisation?",
        "What changes at 100× the data, or near-real-time?",
        "What must change before these DAGs run on Composer?",
        "What needs high availability first — and what does not?"])

    # ---------------------------------------------------------------- 17 feedback
    s = d.new_slide("Feedback: specific, evidenced, prioritised", SEC_FB,
                    source="M8_Project_Feedback_Template.md")
    for i, (k, v) in enumerate([("1 Strengths", "specific, not generic"), ("2 Observed gaps", "with evidence"),
                                ("3 Improvements", "concrete and testable"),
                                ("4 Priority", "Critical · High · Medium · Low")]):
        add_card(s, X0 + (i % 2) * 3.55, 1.4 + (i // 2) * 2.15, 3.35, 1.95, k, v, accent="teal", title_size=18,
                 body_size=18)
    add_text(s, 7.9, 1.4, 4.8, 0.5, "Classify each point", size=20, bold=True, color="navy")
    for i, t in enumerate(["Confirmed defect", "Potential risk", "Architectural trade-off", "Optional enhancement"]):
        add_text(s, 7.9, 2.0 + i * 0.85, 4.8, 0.7, t, size=18, anchor="m", fill="light", inset=0.12)
    add_callout(s, "A personal preference is not a confirmed defect.", y=5.95, h=0.6, size=20)

    # ---------------------------------------------------------------- 18 lima label keterbatasan
    s = d.new_slide("Five labels for every limitation", SEC_FB,
                    source=f"{LIMITS} §1 (classification), SC-4, SC-8, IN-2, LL-1, IN-10, MI-10, MI-11, MI-13, MI-14")
    add_table(s, X0, 1.4, CONTENT_W, [
        ["Label", "Meaning", "Project example (ID)"],
        ["EXISTING IMPLEMENTATION", "Works, with a known limit", "Reconciliation: 4 of 11 tables (SC-4)"],
        ["DEMONSTRATION", "For learning, not production load", "Synchronous Streamlit buttons (SC-8)"],
        ["SIMULATION", "Local stand-in", "LOCAL_LOG, not Kafka (IN-2); OFFLINE_MOCK (LL-1)"],
        ["PROPOSED ENHANCEMENT", "Not in the code", "Drift monitoring (MI-10); Composer (IN-10)"],
        ["PRODUCTION RECOMMENDATION", "Needed before production", "Alertmanager, TLS, secret manager (MI-11/13/14)"]],
        col_w=[3.7, 3.6, 4.8], size=16, row_h=0.68, highlight_rows=[4, 5])
    add_callout(s, "Highlighted rows do NOT exist in the repository — never sell them as built.", y=5.9, size=20)

    # ---------------------------------------------------------------- 19–20 workshop vs production
    whdr = ["Aspect", "Workshop — in the repo", "Production — NOT in the repo"]

    def wp_slide(title, rows, ids):
        s = d.new_slide(title, SEC_FB, source=f"{LIMITS} §10 (workshop vs production) · {ids}")
        add_chip(s, X0 + 1.9, 1.35, "ACTUAL EVIDENCE", w=2.4)
        add_chip(s, X0 + 6.9, 1.35, "PROPOSED ONLY", color="amber", w=2.4)
        add_table(s, X0, 1.8, CONTENT_W, [whdr] + rows, col_w=[1.9, 5.0, 5.2], size=16, row_h=0.7)
        add_text(s, X0, 6.0, CONTENT_W, 0.5, "A gap list, not a certification: needs depend on risk, regulation, scale.",
                 size=18, italic=True, color="grey")

    wp_slide("Workshop vs production (1/2): data and platform", [
        ["Data", "Synthetic, fixed seed, simulated clock (SD-1, SD-3)", "Real data; contracts with source systems"],
        ["Database", "Local single-node PostgreSQL; owner login + SET ROLE (SE-5)",
         "Managed DB with HA; per-service logins"],
        ["Orchestration", "Local Airflow + runner; DAG 01–03 lack a failure path (IN-8)",
         "Managed Airflow; failure path in every DAG"],
        ["Streaming", "LOCAL_LOG stand-in; Kafka / Debezium BLOCKED (IN-2, ME-1)",
         "Real Kafka / CDC — only if near-real-time is needed"],
        ["Backup", "Manual pg_dump; no schedule (IN-11)", "Scheduled offsite backups; restore tests"]],
        "SD-1, SD-3, SE-5, IN-8, IN-2, ME-1, IN-11")
    wp_slide("Workshop vs production (2/2): AI, ops, security", [
        ["LLM", "OFFLINE_MOCK default; REAL_API via OpenRouter only; 37–135 s (LL-2, LL-3)",
         "Approved provider, data terms, quality evaluation"],
        ["Models", "Manual training, `--activate`; no validation set (MP-3)",
         "Validation set, approval, drift monitoring"],
        ["Observability", "Local Prometheus + Grafana; alerts in UI only (IN-1, SE-4)", "Alertmanager → on-call; TLS; SSO"],
        ["Security", "`.env` in plain text; text-based SQL guard (SE-9, SQ-3)",
         "Secret manager, network policy, central audit"],
        ["UI", "Local Streamlit; Trainer Mode", "Not intended for production"]],
        "LL-2, LL-3, MP-3, IN-1, SE-4, SE-9, SQ-3")

    # ---------------------------------------------------------------- 21 peluang
    s = d.new_slide("Opportunities: start from the problem, not the model", SEC_FB,
                    source="NIST AI 100-1 (MAP: context and intended use) · M5 AI Use Case Catalog")
    add_table(s, X0, 1.4, 8.1, [["AI-assisted development", "AI-enabled pipelines", "AI-powered DataOps"],
                                ["SQL drafting & review", "DQ anomaly detection", "Incident investigation"],
                                ["Test case generation", "Enrichment & classification", "Early warning"],
                                ["Documentation", "Document extraction", "Root-cause support"]],
              col_w=[2.7, 2.7, 2.7], size=16, row_h=0.62, header_size=16)
    add_text(s, X0, 4.1, 8.1, 0.5, "Hypothetical examples — not MSIG systems or priorities.", size=16,
             italic=True, color="grey")
    add_text(s, 9.0, 1.4, 3.7, 3.25, "", fill="light", rounded=True, line="teal")
    add_text(s, 9.2, 1.5, 3.3, 0.5, "Screen every idea", size=20, bold=True, color="teal")
    add_text(s, 9.2, 2.1, 3.3, 2.4, ["1. Business problem?", "2. Data available?", "3. Is AI necessary?",
                                     "4. Risks, approvals?"], size=18, para_space=10)
    add_callout(s, "Many good opportunities need better SQL or rules, not a model.", y=5.9, size=20)

    # ---------------------------------------------------------------- 22 penutup
    s = d.new_slide("Final Presentation delivered — what improves next", SEC_CLOSE,
                    source="17_Praktikum/M8_Presentasi/LAB.md · Wrap-up & Next Steps (separate session)")
    add_text(s, X0, 1.4, 6.6, 0.5, "Key learning outcomes", size=20, bold=True, color="navy")
    bullets(s, X0, 2.0, 6.6, 3.6, ["Tell one story: problem → evidence", "Separate showing, explaining, validating",
                                   "Judge where AI adds value — and where not", "Report failures and limits honestly",
                                   "Turn feedback into prioritised changes"])
    add_text(s, 7.6, 1.4, 5.1, 4.2, ["**Next: Wrap-up & Next Steps**", "16.15–17.00 · separate session",
                                     "Reflection · action plan"], size=20, fill="lt_blue", rounded=True, inset=0.25,
             para_space=14)
    add_callout(s, "Collect each group's presentation, scorecard and feedback record.", y=5.9, size=20)

    # ---------------------------------------------------------------- 23 referensi
    s = d.new_slide("References", "References · optional")
    add_text(s, X0, 1.4, 5.95, 4.9, [
        "[1] NIST (2023). AI RMF 1.0, NIST AI 100-1. doi:10.6028/NIST.AI.100-1",
        "[2] ISO/IEC 25010:2023. SQuaRE — Product quality model. iso.org/standard/78176",
        "[3] Breck et al. (2017). The ML Test Score. IEEE Big Data.",
        "[4] Sculley et al. (2015). Hidden Technical Debt in ML Systems. NeurIPS."], size=16, para_space=10)
    add_text(s, 6.75, 1.4, 5.95, 4.9, [
        "[5] OWASP (2025). Top 10 for LLM Applications. genai.owasp.org",
        "[6] Apache Airflow 2.10 docs. airflow.apache.org/docs",
        "[7] M1–M7 Reference Registers (18_M*_Presentation)",
        "[8] Project: PROJECT_STATUS.md · known_limitations.md · EXECUTION_LIFECYCLES.md · 15_Execution_Evidence",
        "Rubric weights: proposed instructional rubric, not from an external framework."], size=16, para_space=10)

    # ---------------------------------------------------------------- hapus slide baseline selain cover
    ensure_slide_numbers(d, old[2])
    for sl in old[1:]:
        d.delete(sl)
    expected = ["M8 — Presentation", "Can we trust", "From eight modules", "Show it, explain it",
                "12-part presentation (1/2)", "12-part presentation (2/2)", "Demonstrate behaviour", "Demo recipe",
                "Why AI is there", "Label every number", "Before you present", "Claim → test", "Eight assessment areas",
                "What lowers a score", "Discussion (1/2)", "Discussion (2/2)", "Feedback:", "Five labels",
                "Workshop vs production (1/2)", "Workshop vs production (2/2)", "Opportunities",
                "Final Presentation delivered", "References"]
    titles = [slide_title(s).replace("\n", " ") for s in d.slides]
    assert len(titles) == len(expected) == len(TRAINER_NOTES), (len(titles), len(TRAINER_NOTES), titles)
    for t, e in zip(titles, expected):
        assert t.startswith(e), (t, e)

    for s, txt in zip(d.slides, TRAINER_NOTES):
        set_notes(s, txt)
    return d.save(MOD / TRAINER)


# ============================================================================================ TEMPLATE DECK
def tsec(n, name, ker):
    return f"Part {n} · {name}  ·  Kerangka {ker}"


def build_template() -> Path:
    d = Deck(BASE / TEMPLATE)
    assert len(d.slides) == 8, "baseline template harus 8 slide"
    old = list(d.slides)
    src_ph = "[run_id · evidence file path] — replace before presenting"

    # T1 — read first (how to fill)
    s = d.new_slide("Read first: how to fill this template", "Read first · group guide · delete before presenting",
                    source="17_Praktikum/M8_Presentasi/LAB.md M8.2 · latihan/m8_kerangka_presentasi.md · "
                           "M8_Technical_Assessment_Rubric.md")
    steps = ["**1  Fill the kerangka first**, then copy into these slides",
             "**2  One slide per part** — 12 parts; 10 + 11 share one",
             "**3  Replace every [bracket]** with your own content",
             "**4  Label every number** with an evidence chip",
             "**5  Cite run_id + file** in each Source footer"]
    for i, t in enumerate(steps):
        add_text(s, X0, 1.4 + i * 0.8, 7.4, 0.68, t, size=18, anchor="m", fill="light", inset=0.12)
    add_text(s, 8.25, 1.4, 4.45, 0.5, "Label every component", size=20, bold=True, color="navy")
    for i, (lab, col, txt) in enumerate([("IMPLEMENTED & RUN", "green", "you ran it; run_id exists"),
                                         ("CONCEPTUAL ONLY", "grey", "designed, not deployed"),
                                         ("MOCK", "purple", "OFFLINE_MOCK, LOCAL_LOG")]):
        yy = 2.0 + i * 0.95
        add_chip(s, 8.25, yy, lab, color=col, w=2.6, size=12)
        add_text(s, 8.25, yy + 0.37, 4.45, 0.5, txt, size=16, color="ink")
    add_callout(s, "No number, file or screenshot? Write “not verified”. 7-min slot: merge 3+4, 7+8.", y=5.95,
                h=0.6, size=18)

    # T2 — read first (evidence labels + citation)
    s = d.new_slide("Read first: label and cite every piece of evidence", "Read first · group guide",
                    source=f"{SCEN}/scenario_B.json (trainer reference run — use YOUR own run_id) · {LIMITS} §1")
    for i, (tag, txt) in enumerate([
            ("ACTUAL EVIDENCE", "From a named run: run_id, evidence file, screenshot"),
            ("EXPECTED OUTPUT", "LAB.md table or your M7 prediction — not proof"),
            ("SIMULATED RESULT", "Real run, stand-in: OFFLINE_MOCK, LOCAL_LOG"),
            ("ILLUSTRATIVE EXAMPLE", "Invented to explain a format — never a result")]):
        yy = 1.35 + i * 0.7
        add_chip(s, X0, yy + 0.14, tag, w=2.75, size=12)
        add_text(s, 3.5, yy, 9.2, 0.6, txt, size=18, anchor="m", fill="light", inset=0.1)
    add_code(s, X0, 4.15, CONTENT_W, 1.65,
             "Source: run inc_<date>T<time>_<id> (BLOCKED) · LIVE | RECORDED\n"
             f"        {SCEN}/scenario_<X>.json\n"
             "        → checks 9/9 · gate.decision FAIL · llm.mode REAL_API",
             header="Source footer pattern (replace with your run)", size=16, highlight=[1])
    code_header_label(s, "Source footer pattern (replace with your run)")
    add_callout(s, "Predicted (EXPECTED) and actual (ACTUAL) sit side by side in Part 9.", y=5.9, h=0.6, size=18)

    # T3 — Part 1
    s = d.new_slide("[Group name] — [business problem in one line]", tsec(1, "Business problem", "§1–2"),
                    source=src_ph)
    prompt_box(s, X0, 1.35, 5.95, 2.05, "Business scenario", "[Insurance scenario, e.g. a corrupted claims feed. "
               "Who is affected?]")
    prompt_box(s, 6.75, 1.35, 5.95, 2.05, "Current challenge", "[What goes wrong today, and what does it cost?]")
    prompt_box(s, X0, 3.55, 5.95, 2.0, "Objective & success criterion", "[What must it achieve? How will you check "
               "it — with a number?]")
    prompt_box(s, 6.75, 3.55, 5.95, 2.0, "Prediction before the run", "[Copy M7 worksheet §2 — written BEFORE the "
               "run. Do not edit.]")
    evidence_strip(s, "EXPECTED OUTPUT", "M7 worksheet §1 (scenario) and §2 (prediction). The prediction is "
                   "EXPECTED OUTPUT — the actual result belongs in Part 9.", fill="lt_blue")

    # T4 — Part 2
    s = d.new_slide("End-to-end architecture: [one-line summary]", tsec(2, "Architecture", "§3"), source=src_ph)
    add_text(s, X0, 1.35, CONTENT_W, 0.4, "Editable skeleton — replace with your diagram (`m1_arsitektur.md`)",
             size=16, italic=True, color="grey")
    add_flow(s, [("database", "Source DB", "source.*"), ("script", "Pipeline", "pipeline.py"),
                 ("database", "Staging", "staging.*"), ("script", "DQ + AI", "quality_gate"),
                 ("database", "Warehouse", "warehouse.*"), ("service", "Monitoring", "Grafana")],
             y=1.9, h=1.2, gap=0.3, size=16, sub_size=16)
    add_legend(s, ["database", "script", "service", "ui"], y=3.25)
    prompt_box(s, X0, 3.7, 8.0, 1.85, "Our architecture", "[Mark where DETECT, ENRICH and DIAGNOSE run. Put a "
               "label chip on every box. Which boxes did YOU run?]")
    add_text(s, 8.8, 3.7, 3.9, 1.85, "", fill="light", rounded=True)
    for i, (lab, col) in enumerate([("IMPLEMENTED & RUN", "green"), ("CONCEPTUAL ONLY", "grey"), ("MOCK", "purple")]):
        add_chip(s, 9.0, 3.85 + i * 0.55, lab, color=col, w=2.6, size=12)
    evidence_strip(s, "ACTUAL EVIDENCE", "Name the run_id that exercised each IMPLEMENTED box. Cloud Composer is "
                   "CONCEPTUAL — an adaptation plan, not deployed.")

    # T5 — Part 3
    s = d.new_slide("Data flow for [run_id]: source → staging → warehouse", tsec(3, "Data flow", "§4–5"),
                    source=src_ph)
    add_flow(s, [("database", "Source", "source.claims"), ("script", "Incremental extract", None),
                 ("database", "Staging", "raw_staging"), ("script", "Gate", "quality_gate"),
                 ("database", "Publish", "warehouse.*")], y=1.4, h=1.05, gap=0.3, size=16, sub_size=16)
    add_text(s, X0, 2.62, 8.3, 0.38, "Reconciliation: published = extracted − quarantined − dedup.",
             size=16, bold=True, color="navy")
    bracket_table(s, X0, 3.02, 8.3, ["Table", "Extracted", "Quarantined", "Dedup.", "Published", "Diff.", "Status"],
                  2, [1.5, 1.25, 1.4, 1.0, 1.25, 0.8, 1.1], size=16, row_h=0.45)
    add_text(s, X0, 4.5, 8.3, 0.75, "From: Streamlit → D. Pipeline & Rekonsiliasi, or `reconciliation` in your "
             "evidence JSON", size=16, italic=True, color="grey")
    prompt_box(s, 9.1, 2.62, 3.6, 2.93, "Watermark", "[claims watermark before → after. Did it advance only after "
               "a successful publish?]", size=16)
    evidence_strip(s, "ACTUAL EVIDENCE", "Reconciliation rows and watermark before/after for ONE named run_id "
                   "(`04_fundamentals/incremental_<run_id>.json` or scenario_<X>.json).")

    # T6 — Part 4
    s = d.new_slide("How we built it: files, functions and commands we ran", tsec(4, "Technical implementation",
                    "§5 · M7 §13"), source=src_ph)
    prompt_box(s, X0, 1.35, 5.95, 2.1, "Commands we ran  (TERMINAL / CLI)", "[command + working directory, e.g. step20 --scenarios <X> from the repo "
               "root]", size=16)
    prompt_box(s, 6.75, 1.35, 5.95, 2.1, "Files and functions involved", "[file path · function · one-line purpose — only what you used or "
               "changed]", size=16)
    prompt_box(s, X0, 3.6, CONTENT_W, 1.95, "Our own modification (M7.13)", "[What you changed (rule, alert, task, role, prompt) → "
               "file → proof it works → production risk and approver]", size=16)
    evidence_strip(s, "ACTUAL EVIDENCE", "Changed file path + output proving the change works (M7 worksheet §13). "
                   "Unchanged reference code is not your contribution.")

    # T7 — Part 5
    s = d.new_slide("Data quality: failed rules and the gate decision", tsec(5, "Data quality", "§7"),
                    source=src_ph)
    add_text(s, X0, 1.35, 7.3, 0.38, "Failed rules in your run", size=18, bold=True, color="navy")
    bracket_table(s, X0, 1.78, 7.3, ["rule_id", "Severity", "Failed rows", "Action"], 3, [2.8, 1.5, 1.5, 1.5],
                  size=16, row_h=0.46)
    prompt_box(s, 8.1, 1.35, 4.6, 2.05, "Gate decision", "[PASS · PASS_WITH_WARNINGS · FAIL — and which policy "
               "setting caused it]", size=16)
    prompt_box(s, X0, 3.75, 7.3, 1.8, "What happened to the bad rows?", "[quarantined? held? published? How many — "
               "and where did you see it?]", size=16)
    prompt_box(s, 8.1, 3.55, 4.6, 2.0, "Business meaning", "[What would have reached the report without the "
               "gate?]", size=16)
    evidence_strip(s, "ACTUAL EVIDENCE", "`gate` block in scenario_<X>.json, or Streamlit → F. Monitoring & "
                   "Observability → Profiling & Data Quality for your run_id.")

    # T8 — Part 6
    s = d.new_slide("AI integration: value, validation and limits", tsec(6, "AI integration",
                    "§6, §8, §11"), source=src_ph)
    add_table(s, X0, 1.35, CONTENT_W, [
        ["", "AI-assisted SQL", "DETECT (anomaly)", "ENRICH (risk score)", "DIAGNOSE (LLM)"],
        ["Input", "[ ]", "[ ]", "[ ]", "[ ]"], ["Output", "[ ]", "[ ]", "[ ]", "[ ]"],
        ["How we validated", "[ ]", "[ ]", "[ ]", "[ ]"], ["Who decides / acts", "[ ]", "[ ]", "[ ]", "[ ]"],
        ["Real · mock · not run", "[ ]", "[ ]", "[ ]", "[ ]"]],
        col_w=[2.5, 2.4, 2.4, 2.4, 2.4], size=16, row_h=0.5)
    prompt_box(s, X0, 4.5, 5.95, 1.1, "When is AI NOT needed here?", "[answer]", size=16)
    prompt_box(s, 6.75, 4.5, 5.95, 1.1, "One AI error we caught", "[what · how we noticed · what we did]", size=16)
    evidence_strip(s, "ACTUAL EVIDENCE", "`llm.mode` + `llm_diagnosis` in scenario_<X>.json; `cek.py M2` for SQL. "
                   "OFFLINE_MOCK output is a SIMULATED RESULT (rules, not an LLM).")

    # T9 — Part 7
    s = d.new_slide("Monitoring: healthy or failing — how we know", tsec(7, "Monitoring",
                    "§9–10"), source=src_ph)
    prompt_box(s, X0, 1.35, 5.95, 2.6, "Workflow  (AIRFLOW UI or runner)", "[Graph view or task list · which task "
               "failed or retried · retry vs no-retry]", size=16)
    prompt_box(s, 6.75, 1.35, 5.95, 2.6, "Monitoring  (GRAFANA / PROMETHEUS UI)", "[2–3 metrics or alerts and what "
               "each value means for the business]", size=16)
    prompt_box(s, X0, 4.1, CONTENT_W, 1.45, "Failure handling", "[What failed or was injected → alert or incident "
               "→ retry / safe rerun → did the data stay consistent? (no duplicates, difference 0)]", size=16)
    evidence_strip(s, "ACTUAL EVIDENCE", "Screenshot labelled LIVE or RECORDED with a time, or task attempts for "
                   "your run_id (Streamlit → H. Run ID Traceability).")

    # T10 — Part 8
    s = d.new_slide("Governance: three evidenced controls, one honest gap", tsec(8, "Governance & security",
                    "§12"), source=src_ph)
    for i in range(3):
        prompt_box(s, X0 + i * 3.05, 1.35, 2.9, 4.2, f"Control {i + 1}", "[privacy · access · secrets · AI output "
                   "validation · human review]\n\nEvidence: [file / check]", size=16)
    prompt_box(s, 9.75, 1.35, 2.95, 4.2, "Remaining gap", "[one honest risk that is NOT solved — and who should own "
               "it]", size=16, fill="lt_amber", accent="amber")
    evidence_strip(s, "ACTUAL EVIDENCE", "`m6_governance_checklist.md` + `cek.py M6` output. Never show `.env`, "
                   "credentials or personal data on a slide.")

    # T11 — Part 9
    s = d.new_slide("Execution evidence: predicted vs actual, scenario [X]", tsec(9, "Execution evidence",
                    "§13–14"), source=src_ph)
    add_chip(s, 3.0, 1.35, "EXPECTED OUTPUT", w=2.4)
    add_chip(s, 5.55, 1.35, "ACTUAL EVIDENCE", w=2.4)
    add_table(s, X0, 1.75, CONTENT_W, [
        ["Check", "Prediction", "Actual", "Evidence (run_id · file)", "Status"],
        ["[run status]", "[ ]", "[ ]", "[ ]", "[ ]"], ["[gate decision]", "[ ]", "[ ]", "[ ]", "[ ]"],
        ["[rerun duplicates]", "[ ]", "[ ]", "[ ]", "[ ]"], ["[your check]", "[ ]", "[ ]", "[ ]", "[ ]"]],
        col_w=[2.4, 2.55, 2.55, 3.1, 1.5], size=16, row_h=0.48)
    add_text(s, X0, 4.2, CONTENT_W, 0.4, "Status: Passed · Failed · Partial · Not executed · No evidence · N/A",
             size=16, italic=True, color="grey")
    prompt_box(s, X0, 4.62, 5.95, 0.98, "Normal case", "[expected vs what happened]", size=16)
    prompt_box(s, 6.75, 4.62, 5.95, 0.98, "Failure case", "[detection → policy → stop/continue → recovery]",
               size=16)
    evidence_strip(s, "ACTUAL EVIDENCE", "`checks` (expectation · passed · actual) in scenario_<X>.json + `cek.py "
                   "M7` output. Mark the demo LIVE or RECORDED.")

    # T12 — Parts 10–11
    s = d.new_slide("Challenges we hit and what we learned", "Parts 10–11 · Challenges & lessons learned  ·  "
                    "Kerangka §15", source=src_ph)
    add_text(s, X0, 1.35, 7.3, 0.38, "Part 10 · Challenges", size=18, bold=True, color="navy")
    bracket_table(s, X0, 1.78, 7.3, ["Challenge", "Evidence (error / failed check)", "What we did"], 3,
                  [2.3, 2.7, 2.3], size=16, row_h=0.62)
    add_text(s, 8.1, 1.35, 4.6, 0.38, "Part 11 · Lessons learned", size=18, bold=True, color="teal")
    add_text(s, 8.1, 1.78, 4.6, 3.75, ["[Lesson 1 — linked to a challenge]", "[Lesson 2]",
                                       "[What we would do differently]"],
             size=16, italic=True, color="grey", bullets=True, fill="light", rounded=True, inset=0.15, para_space=12)
    add_text(s, X0, 4.4, 7.3, 1.15, "A failed test reported honestly — with its cause — is good evidence, not "
             "something to hide.", size=16, italic=True, color="grey", fill="lt_amber", rounded=True, inset=0.12)
    evidence_strip(s, "ACTUAL EVIDENCE", "Error output, failed check (✗ in step20) or screenshot for each "
                   "challenge. A lesson without a challenge behind it is an opinion.")

    # T13 — Part 12
    s = d.new_slide("From workshop to production: what we would change first", tsec(12, "Production "
                    "recommendations", "§16–17"), source=src_ph)
    add_table(s, X0, 1.35, CONTENT_W, [
        ["Area", "Workshop (what we ran)", "Production need", "Priority", "Who approves"],
        ["[ ]", "[ ]", "[ ]", "[C / H / M / L]", "[ ]"], ["[ ]", "[ ]", "[ ]", "[ ]", "[ ]"],
        ["[ ]", "[ ]", "[ ]", "[ ]", "[ ]"]],
        col_w=[1.9, 3.0, 3.3, 2.0, 1.9], size=16, row_h=0.6)
    add_text(s, X0, 3.9, CONTENT_W, 1.65,
             ["Use known gaps: `M8_Production_Readiness_Gap_Analysis.md` Part B, `known_limitations.md` §10–11.",
              "Cloud Composer, Alertmanager receiver, secret manager, drift monitoring: NOT in the repository.",
              "Say why the change matters for the business — and which ones need near-real-time at all."],
             size=16, bullets=True, fill="light", rounded=True, inset=0.15, para_space=6)
    evidence_strip(s, "PROPOSED ONLY", "Every row here is a proposal. Label it PROPOSED; base it on a "
                   "real gap you observed (cite the limitation ID or your evidence).", fill="lt_amber")
    # chip warna amber untuk tag non-standar
    for sh in s.shapes:
        if sh.has_text_frame and sh.text_frame.text == "PROPOSED ONLY":
            sh.fill.fore_color.rgb = rgb("amber")

    ensure_slide_numbers(d, old[0])
    for sl in old:
        d.delete(sl)
    assert len(d.slides) == 13, len(d.slides)
    for sl, txt in zip(d.slides, TEMPLATE_NOTES):
        set_notes(sl, txt)
    return d.save(MOD / TEMPLATE)


# ============================================================================================ SCORECARD CHECK
def check_scorecard() -> str:
    """Read-only: kategori + bobot di scorecard harus sama dengan rubrik .md. Tidak menulis apa pun."""
    import openpyxl
    rub = (MOD / "M8_Technical_Assessment_Rubric.md").read_text(encoding="utf-8")
    want = {m.group(1): (m.group(2).strip(), int(m.group(3)) / 100)
            for m in re.finditer(r"^\| (E\d) \| ([^|]+?) \| (\d+)% \|", rub, re.M)}
    wb = openpyxl.load_workbook(MOD / "M8_Participant_Evaluation_Scorecard.xlsx")
    ws = wb["Weights"]
    got = {ws.cell(r, 1).value: (ws.cell(r, 2).value, ws.cell(r, 3).value) for r in range(5, 13)}
    assert len(want) == 8 and want == got, f"scorecard ≠ rubric:\n{want}\n{got}"
    sc = wb["Scorecard"]
    for j, eid in enumerate(sorted(want)):
        assert str(sc.cell(5, 4 + j).value).startswith(eid), sc.cell(5, 4 + j).value
    return "scorecard consistent with rubric (E1–E8, weights 10/15/15/20/10/10/15/5) — not modified"


# ============================================================================================ NOTES
_N = "\n"


def note(**kw):
    order = [("tujuan", "TUJUAN"), ("pembuka", "PEMBUKA"), ("jelaskan", "YANG DIJELASKAN TRAINER"),
             ("visual", "CARA MEMBACA VISUAL"), ("contoh", "CONTOH"), ("fasilitasi", "INSTRUKSI FASILITASI"),
             ("tanya", "PERTANYAAN KE PESERTA"), ("evaluasi", "PANDUAN EVALUASI"),
             ("miskonsepsi", "MISKONSEPSI UMUM"), ("durasi", "DURASI"), ("transisi", "TRANSISI")]
    return (_N * 2).join(f"{lab}: {kw[k]}" for k, lab in order if k in kw)


TRAINER_NOTES = [
    # 1
    note(tujuan="Membuka sesi M8 dan menetapkan ekspektasi.",
         pembuka="'Selama M1–M7 kita membangun. Hari ini kita membuktikan.'",
         jelaskan="M8 bukan kuliah baru dan bukan workshop membangun aplikasi. Setiap kelompok menunjukkan apa yang "
                  "dibangun di M7, menjelaskan alasannya, membuktikan hasilnya dengan bukti, lalu menerima masukan. "
                  "Enam aktivitas di kanan (EXPLAIN → IMPROVE) adalah alur sesi ini.",
         fasilitasi="Sebutkan jam selesai 16.15. Wrap-up & Next Steps (16.15–17.00) adalah sesi terpisah; refleksi "
                    "pribadi dan rencana aksi tidak dibahas di M8.",
         durasi="0,5 menit", transisi="Apa pertanyaan bisnis yang harus dijawab presentasi Anda?"),
    # 2
    note(tujuan="Memberi konteks bisnis dan tujuan pembelajaran M8.",
         pembuka="'Bayangkan kepala unit klaim masuk ruangan. Ia tidak bertanya tools apa yang Anda pakai.'",
         jelaskan="Tiga pertanyaan di kiri diambil dari LAB M8 §1: apakah laporan klaim bisa dipercaya, apa yang "
                  "terjadi bila ada masalah, dan apa yang masih kurang untuk produksi. Lima tujuan di kanan sama "
                  "dengan LAB M8 §2. Empat tujuan di kanan meringkas LAB M8 §2 (lengkapnya: bercerita runtut, "
                  "mendukung klaim dengan bukti, memisahkan implemented vs proposed, menjelaskan peran dan batas AI "
                  "termasuk satu AI error, menjawab pertanyaan dan memakai feedback). Output resmi M8 adalah Final "
                  "Presentation.",
         tanya="'Dari tiga pertanyaan ini, mana yang paling sulit dijawab kelompok Anda saat ini?'",
         miskonsepsi="'Presentasi yang bagus = banyak fitur.' Yang dinilai adalah klaim yang dapat dibuktikan.",
         durasi="1 menit", transisi="Dari mana bukti itu berasal? Dari output M1 sampai M7."),
    # 3
    note(tujuan="Peserta melihat bahwa M8 merangkai output semua modul.",
         jelaskan="Setiap modul menghasilkan output yang sekarang menjadi bukti: arsitektur M1, SQL M2, checklist "
                  "data quality M3, konsep dashboard M4, AI workflow M5, governance checklist M6, dan lembar kerja "
                  "skenario M7. Kelompok tidak membuat materi baru; mereka merangkai bukti yang sudah ada.",
         visual="Tujuh kotak atas = modul M1–M7 beserta outputnya; semuanya bermuara di Final Presentation. Kotak "
                "kuning berlabel TRAINER REFERENCE = angka implementasi referensi.",
         evaluasi="Angka 39/39 ekspektasi skenario, 107 tes lulus (full suite 3 Des 2026) dan 89/89 cek praktikum "
                  "adalah hasil IMPLEMENTASI REFERENSI trainer, bukan pencapaian peserta.",
         miskonsepsi="'Karena referensi sudah 39/39, semua kelompok otomatis berhasil.' Tiap kelompok menjalankan di "
                     "laptop dan database masing-masing; hanya bukti kelompok yang dinilai.",
         durasi="0,5 menit", transisi="Bagaimana 90 menit ini dibagi?"),
    # 4
    note(tujuan="Menetapkan standar presentasi (show, explain, validate) dan jadwal.",
         jelaskan="Showing = menampilkan layar. Explaining = menjelaskan arsitektur, mekanisme, dan keputusan. "
                  "Validating = membuktikan dengan data bahwa sistem berperilaku sesuai harapan. Penilaian menuntut "
                  "ketiganya. Bilah 90 menit: briefing 10, presentasi 40, pertanyaan 20, feedback 15, penutup 5. "
                  "Tabel jadwal = opsi LAB M8.4 (4 kelompok 10+5; 5–6 kelompok 7+3–5; 7+ kelompok lightning 5 menit).",
         fasilitasi="Tanyakan jumlah kelompok, pilih baris jadwal, tunjuk timekeeper (kartu sisa 2 menit). 7+ "
                    "kelompok: lightning 5 menit dan 2–3 demo terpilih; semua kelompok tetap tampil.",
         evaluasi="Bila demo live gagal, kelompok memakai screenshot, log, atau scenario_<X>.json berlabel RECORDED. "
                  "Jangan memotong nilai karena layanan opsional (API LLM) tidak tersedia, tetapi jangan memberi "
                  "kredit eksekusi untuk hal yang tidak dijalankan.",
         durasi="1 menit", transisi="Apa saja yang harus ada di presentasi kelompok?"),
    # 5
    note(tujuan="Memberi struktur presentasi kelompok 12 bagian (bagian 1–6) dan bukti yang wajib.",
         jelaskan="Dua belas bagian ini adalah struktur wajib M8: business problem, architecture, data flow, "
                  "technical implementation, data quality, AI integration, monitoring, governance, execution "
                  "evidence, challenges, lessons learned, production recommendations. Sumber tiap bagian di "
                  "m8_kerangka_presentasi.md (17 bagian, diperiksa cek.py M8): bagian 1 = §1–2, 2 = §3, 3 = §4–5, "
                  "4 = §5 + lembar kerja M7 §13, 5 = §7, 6 = §6, §8, §11. Template kelompok punya satu slide per "
                  "bagian dan menyebut § kerangka di label section-nya.",
         contoh="Bagian 3 (data flow) bukan diagram generik; tunjukkan jumlah baris extracted/published untuk SATU "
                "run_id milik kelompok.",
         tanya="'Untuk bagian 6, bukti apa yang Anda punya bahwa SQL buatan AI benar?'",
         miskonsepsi="'Satu bagian = satu menit bicara tentang tools.' Setiap bagian = satu klaim + satu bukti.",
         durasi="1 menit", transisi="Enam bagian berikutnya: dari operasi sampai produksi."),
    # 6
    note(tujuan="Menyelesaikan struktur 12 bagian (bagian 7–12).",
         jelaskan="Bagian 9 (execution evidence) adalah inti presentasi: prediksi sebelum run vs hasil aktual, satu "
                  "kasus normal dan satu kasus gagal. Bagian 10 dan 11 berbagi satu slide di template. Bagian 12 "
                  "memakai Gap Analysis Part B dan known_limitations.md; semua isinya USULAN. Sumber kerangka: "
                  "7 = §9–10, 8 = §12, 9 = §13–14, 10–11 = §15, 12 = §16–17.",
         fasilitasi="Untuk slot 7 menit, gabungkan bagian 3+4 dan 7+8 (setara dengan bagian bertanda * di LAB M8.2).",
         tanya="'Kalau waktu Anda hanya 5 menit, bagian mana yang tidak boleh hilang?' (LAB M8.4 menyebut bagian "
               "1, 3, 13, 17 kerangka.)",
         miskonsepsi="'Lessons learned = kesan pribadi.' Pelajaran harus terkait tantangan yang punya bukti.",
         durasi="1 menit", transisi="Bagaimana mendemonstrasikan perilaku sistem dalam waktu singkat?"),
    # 7
    note(tujuan="Demo kelompok fokus pada perilaku sistem dan maknanya.",
         jelaskan="Delapan langkah demo: skenario, perilaku yang diharapkan, input, jalankan/tunjukkan, output, "
                  "makna, bukti, keterbatasan. Jangan menelusuri kode. LAB M8 menyatakan semua exercise M8 tidak "
                  "menulis ke database, jadi demo live hanya langkah read-only: cek.py M7, membuka scenario JSON, "
                  "atau satu halaman Streamlit. Menjalankan ulang step20 saat sesi menulis ke DB dan, dengan LLM "
                  "REAL_API, skenario B tercatat 75 detik di scenario_summary.md — hanya dengan izin trainer.",
         visual="Tiga screenshot adalah bukti REFERENSI trainer (chip TRAINER REFERENCE): graph DAG "
                "msig_04_main_ai_pipeline di Airflow, dashboard Grafana pipeline overview, dan halaman Streamlit "
                "'Pipeline & Rekonsiliasi'. Kotak kiri = aturan demo live read-only; kotak kanan = wajib satu kasus "
                "gagal (deteksi → kebijakan → pemulihan atau review).",
         evaluasi="Kelompok yang menjelaskan perilaku saat gagal (deteksi, bukti, kebijakan, lanjut/berhenti, "
                  "pemulihan) menunjukkan pemahaman lebih dalam daripada yang hanya menunjukkan run sukses.",
         miskonsepsi="'Dashboard yang menarik = sistem yang benar.' Dashboard menampilkan; validasi butuh expected "
                     "vs actual.",
         durasi="0,5 menit", transisi="Resep demo tujuh langkah yang aman (read-only)."),
    # 8
    note(tujuan="Memberi resep demo terstruktur yang bisa diikuti tanpa menebak.",
         jelaskan="Langkah 1–2 di VS Code: buka scenario_<X>.json milik kelompok, baca array checks (expectation, "
                  "passed, actual) dan run_id pada blok run. Langkah 3 di terminal (root proyek): cek.py M7 hanya "
                  "membaca. Langkah 4 di Streamlit: H. Execution History & Evidence → Run ID Traceability, pilih "
                  "run_id. Langkah 5 di database client: query count vs count distinct claim_number. Langkah 6–7: "
                  "tafsirkan dan cantumkan run_id + file di footer slide.",
         contoh="Run referensi trainer: inc_20261211T072342_b14c06 (BLOCKED) dan rerun inc_20261211T072456_24fa5c "
                "(SUCCESS) di scenario_B.json, checks 9/9.",
         tanya="'Bila count dan count distinct berbeda, apa artinya untuk laporan klaim?'",
         miskonsepsi="'9/9 berarti pipeline benar untuk semua kasus.' Artinya skenario yang diuji berperilaku sesuai "
                     "kebijakan.",
         durasi="1 menit", transisi="Bagaimana menjelaskan peran AI dengan jujur?"),
    # 9
    note(tujuan="Kelompok menilai AI secara jujur, bukan sebagai hiasan.",
         jelaskan="DETECT: input metrik batch (volume, missing, duplikat), model Isolation Forest + baseline "
                  "statistik, output skor anomali; keputusan = investigasi, bukan menolak. Fakta proyek: pada test window baseline robust seasonal mengalahkan Isolation Forest "
                  "(F1 0,889 vs 0,333; known_limitations MP-4). ENRICH = skor risiko advisory (LR, ROC-AUC 0,6738 "
                  "pada data sintetis; MP-1). DIAGNOSE = LLM dari konteks tersanitasi; mode REAL_API atau "
                  "OFFLINE_MOCK wajib disebut; latensi REAL_API 37–135 detik (LL-3).",
         tanya="'Bagian mana dari pipeline Anda yang bisa diselesaikan tanpa AI?' (arah jawaban: Trainer Guide §6 "
               "/ Question Bank §4–5).",
         evaluasi="Jangan memberi nilai lebih karena lebih banyak model. Nilai lebih untuk kelompok yang tahu kapan "
                  "AI tidak perlu dan menunjukkan contoh AI keliru beserta kontrolnya.",
         miskonsepsi="'Mock membuktikan integrasi LLM.' OFFLINE_MOCK adalah aturan (rules-v1), bukan LLM, dan harus "
                     "diberi label.",
         durasi="0,5 menit", transisi="Setiap angka butuh label: bukti aktual, ekspektasi, simulasi, atau contoh."),
    # 10
    note(tujuan="Peserta membedakan ACTUAL EVIDENCE, EXPECTED OUTPUT, SIMULATED RESULT, ILLUSTRATIVE EXAMPLE dan "
                "tahu cara mengutip run_id.",
         jelaskan="ACTUAL EVIDENCE dihasilkan run yang bisa disebut namanya. EXPECTED OUTPUT adalah apa yang "
                  "seharusnya terjadi (tabel LAB, prediksi M7 §2) — bukan bukti. SIMULATED RESULT adalah run nyata "
                  "dengan komponen pengganti (OFFLINE_MOCK, LOCAL_LOG). ILLUSTRATIVE EXAMPLE dibuat untuk "
                  "menjelaskan format. Blok kode menunjukkan pola footer: run_id + status, path file evidence, field "
                  "yang dikutip, dan label LIVE/RECORDED.",
         contoh="Run referensi inc_20261211T072342_b14c06: gate FAIL dengan 4 rule CRITICAL, 27 record "
                "dikarantina (scenario_B.json, blok gate).",
         tanya="'Prediksi Anda di lembar kerja M7 §2 termasuk kategori mana?'",
         miskonsepsi="'Angka dari LAB.md boleh dipakai sebagai hasil.' Itu EXPECTED OUTPUT dan dikenai pengurangan "
                     "nilai bila disajikan sebagai hasil sendiri.",
         durasi="1 menit", transisi="Enam cek cepat sebelum kelompok tampil."),
    # 11
    note(tujuan="Memberi checklist mandiri sebelum presentasi.",
         jelaskan="Enam butir ini merangkum LAB M8.1–M8.5: setiap angka punya run_id/file, label komponen, mode LLM, "
                  "satu kasus gagal, angka milik sendiri, dan cek.py M8 lulus. cek.py M8 hanya memeriksa bahwa "
                  "kerangka tidak lagi berisi TODO; kualitas dinilai dengan rubrik.",
         fasilitasi="Biarkan slide ini tampil selama kelompok bersiap. Minta setiap kelompok mencentang sendiri.",
         tanya="'Butir mana yang belum bisa Anda centang sekarang?'",
         durasi="0,5 menit", transisi="Dari klaim ke kesimpulan: peran uji dan bukti."),
    # 12
    note(tujuan="Peserta membedakan klaim, uji, bukti, dan kesimpulan tervalidasi.",
         jelaskan="Klaim adalah pernyataan. Uji membandingkan dengan ekspektasi. Bukti adalah artefak yang dapat "
                  "diperiksa ulang (scenario JSON, log, tabel monitoring). Kesimpulan dibatasi pada skenario yang "
                  "diuji. Satu uji lulus tidak membuktikan kebenaran untuk semua kemungkinan.",
         visual="Empat kartu = alur klaim → uji → bukti → kesimpulan. Baris referensi pada tabel adalah hasil "
                "trainer (skenario B 9/9); baris kelompok kosong dan diisi saat presentasi (template Part 9). Status "
                "yang dipakai: Passed, Failed, Partially passed, Not executed, Evidence unavailable, Not applicable.",
         tanya="'Apa bukti bahwa rerun Anda tidak menggandakan data?' (arah jawaban: Trainer Guide §6).",
         evaluasi="Uji gagal yang dilaporkan jujur dengan analisis penyebab layak dinilai baik (E7). 'Lulus' tanpa "
                  "bukti dinilai rendah.",
         durasi="0,5 menit", transisi="Delapan area penilaian."),
    # 13 (gabungan area penilaian + bobot)
    note(tujuan="Peserta tahu apa yang dinilai dan bagaimana skor dihitung.",
         jelaskan="Delapan kategori E1–E8 dan bobotnya sama persis dengan M8_Technical_Assessment_Rubric.md dan sheet "
                  "Weights di scorecard Excel. Kolom 'Look for' meringkas deskriptor rubrik §3. Skor per kategori 1–5 "
                  "(1 Insufficient, 2 Developing, 3 Competent, 4 Proficient, 5 Excellent); skor akhir = Σ(skor × "
                  "bobot). Contoh ILLUSTRATIVE di rubrik §4 menghasilkan 4,30 dan bukan nilai peserta mana pun. "
                  "Tampilan visual atau jumlah teknologi bukan kriteria.",
         fasilitasi="Sebelum sesi, pilih satu rubrik: 8 kategori (scorecard Excel) atau 6 kriteria LAB M8.5 "
                    "(15/25/20/20/10/10). Target ≥ 4,0 hanya bila dikonfirmasi silabus resmi MAXY (sel Weights!C16).",
         evaluasi="Bobot adalah usulan instruksional; NIST AI RMF dan ML Test Score hanya mendukung prinsip validasi "
                  "dan akuntabilitas. Skor tetap kosong sampai kelompok tampil; catat pemahaman terpisah dari status "
                  "eksekusi.",
         durasi="0,5 menit", transisi="Apa yang selalu menurunkan nilai, di rubrik mana pun?"),
    # 14
    note(tujuan="Menjelaskan pengurang nilai yang selalu berlaku dan kesetaraan kedua rubrik.",
         jelaskan="Tiga pengurang dari LAB M8.5: mengklaim komponen konseptual (Cloud Composer) sebagai berjalan, "
                  "tidak menyebut mode LLM, dan menyajikan angka LAB/referensi sebagai hasil sendiri. Kotak hijau "
                  "berasal dari aturan fairness rubrik §5. Tabel kanan = pemetaan rubrik §6; detail pengurang di "
                  "rubrik §7.",
         tanya="'Kelompok Anda tidak punya API key LLM. Apa yang harus Anda katakan di slide AI?'",
         miskonsepsi="'Tidak menjalankan REAL_API = nilai rendah.' Yang dinilai adalah kejujuran label dan "
                     "pemahaman; kredit eksekusi hanya untuk yang benar-benar dijalankan.",
         fasilitasi="Umumkan rubrik yang dipakai, lalu mulai presentasi kelompok (blok 40 menit).",
         durasi="0,5 menit", transisi="Setelah semua kelompok tampil: pertanyaan teknis."),
    # 15
    note(tujuan="Menguji penalaran teknis (data, SQL, quality, AI), bukan hafalan.",
         jelaskan="Enam pertanyaan ini terlihat oleh peserta (sebagian sama dengan contoh di LAB M8.4). Pilih 2–3 "
                  "per kelompok sesuai skenarionya. Selalu lanjutkan dengan 'tunjukkan buktinya'.",
         fasilitasi="Arah jawaban TIDAK ada di notes ini karena notes ikut paket peserta. Buka "
                    "M8_Technical_Discussion_Question_Bank.md atau M8_Trainer_Facilitation_Guide.md §6 (trainer only).",
         evaluasi="Catat kualitas jawaban di kolom catatan scorecard pada kategori terkait (E2–E5), bukan skor "
                  "terpisah. Bila kelompok tidak tahu, lempar ke kelompok lain atau jadikan rekomendasi.",
         durasi="10 menit (separuh blok pertanyaan teknis 20 menit)", transisi="Pertanyaan operasi, governance, produksi."),
    # 16
    note(tujuan="Menguji penalaran tentang operasi, governance, dan kesiapan produksi.",
         jelaskan="Pertanyaan 4–6 menjembatani ke slide workshop vs production. Pertanyaan 3 terbuka: tidak ada "
                  "jawaban tunggal; nilai alasannya.",
         fasilitasi="Arah jawaban di Question Bank §6–9 (trainer only). Tindak lanjut wajib: 'tunjukkan buktinya'.",
         evaluasi="Kelompok yang membedakan 'sudah ada di repo' vs 'usulan' saat menjawab pertanyaan 5–6 "
                  "menunjukkan kematangan (E6/E7).",
         durasi="10 menit", transisi="Mengubah jawaban dan temuan menjadi feedback yang bisa ditindaklanjuti."),
    # 17
    note(tujuan="Feedback berguna untuk perbaikan nyata.",
         jelaskan="Mulai dari kekuatan spesifik, lalu celah teramati beserta buktinya, rekomendasi konkret, dan "
                  "prioritas. Bedakan cacat terkonfirmasi, risiko potensial, trade-off arsitektur, peningkatan opsional.",
         contoh="Contoh ILLUSTRATIVE (bukan kelompok nyata): area AI — hipotesis LLM diterima tanpa verifikasi; "
                "bukti: lembar kerja M7 tanpa cek run history; rekomendasi: tandai fakta vs hipotesis dan verifikasi "
                "terhadap dq_results; prioritas High (potential risk). Format lengkap: M8_Project_Feedback_Template.md.",
         miskonsepsi="'Saya lebih suka dbt' bukan cacat; sebut sebagai trade-off atau opsi.",
         durasi="4 menit (± 2–3 menit feedback per kelompok dalam blok 15 menit)",
         transisi="Sebelum bicara produksi: lima label untuk setiap keterbatasan."),
    # 18
    note(tujuan="Peserta memakai klasifikasi known_limitations.md §1 agar tidak mengklaim usulan sebagai fitur.",
         jelaskan="Lima label: EXISTING IMPLEMENTATION (ada, dengan batas), DEMONSTRATION (untuk belajar), "
                  "SIMULATION (pengganti lokal), PROPOSED ENHANCEMENT (belum ada di kode), PRODUCTION RECOMMENDATION "
                  "(wajib sebelum produksi, belum ada di kode). Dua baris terakhir disorot: tidak ada di repository.",
         contoh="Cloud Composer (IN-10) adalah PROPOSED: tidak ada resource cloud yang diprovisi. Kafka (IN-2) "
                "adalah SIMULATION lewat LOCAL_LOG; runtime broker BLOCKED.",
         tanya="'Komponen mana di arsitektur Anda yang termasuk SIMULATION?'",
         miskonsepsi="'Ada file konfigurasi Docker/Kafka di repo, jadi sudah jalan.' Ada kode ≠ dieksekusi; lihat "
                     "known_limitations §12 (ME-1, ME-2).",
         durasi="3 menit", transisi="Perbandingan workshop vs production, aspek per aspek."),
    # 19
    note(tujuan="Membandingkan implementasi workshop dengan arsitektur production-ready (data dan platform).",
         jelaskan="Kolom tengah = yang ADA di repo (ACTUAL EVIDENCE, dengan ID keterbatasan). Kolom kanan = "
                  "rekomendasi produksi yang TIDAK ada di repo. Sumber: known_limitations.md §10. Kebutuhan produksi "
                  "tergantung kekritisan, regulasi, risiko, dan skala — ini daftar celah, bukan sertifikasi.",
         tanya="'Dari lima baris ini, mana yang paling mendesak untuk use case Anda — dan mana yang tidak perlu?'",
         miskonsepsi="'Production = semua kotak kanan wajib.' Streaming nyata hanya perlu bila bisnis butuh "
                     "near-real-time.",
         durasi="4 menit", transisi="Aspek AI, operasi, dan keamanan."),
    # 20
    note(tujuan="Melanjutkan perbandingan workshop vs production (AI, operasi, keamanan).",
         jelaskan="LLM REAL_API hanya pernah dijalankan via OpenRouter (qwen/qwen3.8-flash); provider Anthropic tidak "
                  "dieksekusi (LL-2). Model risiko tidak punya validation set (MP-3). Alert hanya terlihat di UI; "
                  "Grafana anonim Viewer aktif (IN-1, SE-4). Secret di .env plain text (SE-9).",
         tanya="'Siapa di organisasi Anda yang harus menyetujui baris LLM sebelum produksi?'",
         evaluasi="Kelompok yang menyebut celah produksi spesifik (dengan ID atau bukti) menunjukkan kematangan. "
                  "Gap analysis bukan sertifikasi kesiapan produksi.",
         durasi="3 menit", transisi="Di mana peluang penerapannya — mulai dari masalah, bukan model."),
    # 21
    note(tujuan="Menghubungkan hasil pelatihan ke peluang nyata secara kritis.",
         jelaskan="Semua contoh hipotetis; kita tidak mengasumsikan sistem atau prioritas internal MSIG. Setiap ide "
                  "disaring empat pertanyaan di slide, terutama 'apakah AI benar-benar perlu?'. Versi lengkap tujuh "
                  "pertanyaan: masalah bisnis, ketersediaan data, perlu AI, arsitektur, risiko, bukti nilai, "
                  "persetujuan & sumber daya.",
         tanya="'Di mana Anda TIDAK akan memakai AI?' (arah jawaban: Trainer Guide §6).",
         fasilitasi="Batasi 3–5 menit. Rencana aksi pribadi dibahas di Wrap-up & Next Steps (16.15–17.00).",
         durasi="1 menit", transisi="Ringkasan dan penutup."),
    # 22
    note(tujuan="Menutup M8 dan menyerahkan ke sesi Wrap-up.",
         jelaskan="Rangkum: kelompok telah menjelaskan masalah, mendemonstrasikan solusi, membuktikan hasil, "
                  "menerima evaluasi, mendiskusikan keputusan, dan menyusun perbaikan. Output resmi M8 — Final "
                  "Presentation — terkumpul.",
         fasilitasi="Kumpulkan file presentasi kelompok, scorecard, dan catatan feedback. Jangan memulai refleksi "
                    "pribadi — itu milik Wrap-up & Next Steps pukul 16.15.",
         durasi="5 menit", transisi="Masuk ke sesi terpisah Wrap-up & Next Steps (16.15–17.00)."),
    # 23
    note(tujuan="Daftar rujukan (opsional).",
         jelaskan="Rujukan eksternal hanya mendukung prinsip evaluasi (validasi, kualitas, akuntabilitas). Bobot "
                  "rubrik adalah usulan instruksional. Fakta proyek bersumber dari 15_Execution_Evidence dan "
                  "16_Technical_Documentation/known_limitations.md.",
         durasi="0 menit (opsional)", transisi="Akhir deck."),
]

_T = "PANDUAN KELOMPOK"
TEMPLATE_NOTES = [
    note(tujuan="Slide panduan — HAPUS sebelum presentasi.",
         jelaskan="Template ini mengikuti 12 bagian presentasi M8. Isi dulu kerangka "
                  "17_Praktikum/M8_Presentasi/latihan/m8_kerangka_presentasi.md (diperiksa cek.py M8), lalu salin "
                  "isinya ke slide. Ganti semua teks dalam [kurung]. Beri label setiap komponen: IMPLEMENTED & RUN, "
                  "CONCEPTUAL ONLY, atau MOCK.",
         miskonsepsi="cek.py M8 tidak membaca deck ini; ia hanya memastikan kerangka tidak berisi TODO.",
         durasi="Dibaca saat persiapan (±2 menit)"),
    note(tujuan="Slide panduan — HAPUS sebelum presentasi.",
         jelaskan="Empat label evidence: ACTUAL EVIDENCE (dari run yang bisa disebut run_id-nya), EXPECTED OUTPUT "
                  "(yang seharusnya terjadi, misalnya prediksi M7 §2 atau tabel LAB), SIMULATED RESULT (run nyata "
                  "dengan pengganti seperti OFFLINE_MOCK atau LOCAL_LOG), ILLUSTRATIVE EXAMPLE (contoh format). "
                  "Pola footer: run_id + status + LIVE/RECORDED, path file evidence, field yang dikutip.",
         miskonsepsi="Run_id di contoh adalah pola. Pakai run_id dari scenario_<X>.json atau file "
                     "04_fundamentals/incremental_<run_id>.json milik kelompok Anda sendiri.",
         durasi="Dibaca saat persiapan (±2 menit)"),
    note(tujuan="Part 1 — business problem (kerangka §1–2).",
         jelaskan="Mulai dari masalah bisnis, bukan daftar tools. Kriteria keberhasilan harus bisa diperiksa "
                  "(angka). Kotak 'Prediction before the run' disalin dari lembar kerja M7 §2 dan tidak diubah.",
         miskonsepsi="Prediksi bukan bukti; hasil aktualnya ditampilkan di Part 9.", durasi="±50 detik"),
    note(tujuan="Part 2 — architecture (kerangka §3).",
         jelaskan="Skeleton diagram dapat diedit: ganti dengan diagram dari m1_arsitektur.md. Tandai posisi DETECT, "
                  "ENRICH, DIAGNOSE dan beri chip label pada setiap kotak. Cloud Composer, Kafka, Alertmanager "
                  "receiver tidak dijalankan di proyek ini — beri label CONCEPTUAL bila Anda menggambarnya.",
         durasi="±45 detik"),
    note(tujuan="Part 3 — data flow (kerangka §4–5).",
         jelaskan="Isi tabel rekonsiliasi untuk SATU run_id: extracted, quarantined, deduplicated, published, "
                  "difference, status. Tunjukkan watermark sebelum dan sesudah run.",
         miskonsepsi="Diagram teknologi tanpa angka bukan data flow.", durasi="±40 detik"),
    note(tujuan="Part 4 — technical implementation (kerangka §5, lembar kerja M7 §13).",
         jelaskan="Tulis command yang benar-benar Anda jalankan (beserta working directory), file/function yang "
                  "terlibat, dan modifikasi kelompok dari M7.13 beserta buktinya.",
         miskonsepsi="Kode referensi yang tidak Anda ubah atau jalankan bukan kontribusi kelompok.", durasi="±40 detik"),
    note(tujuan="Part 5 — data quality (kerangka §7).",
         jelaskan="Tabel rule yang gagal (rule_id, severity, failed rows, action), keputusan gate, dan nasib baris "
                  "bermasalah. Sumber: blok gate di scenario_<X>.json atau halaman Profiling & Data Quality.",
         durasi="±40 detik"),
    note(tujuan="Part 6 — AI integration (kerangka §6, §8, §11).",
         jelaskan="Isi matriks per peran AI: input, output, cara validasi, siapa yang memutuskan, dan status "
                  "real/mock/not run. Sebutkan kapan AI tidak diperlukan dan satu kesalahan AI yang Anda tangkap.",
         miskonsepsi="OFFLINE_MOCK bukan LLM; output-nya SIMULATED RESULT dan wajib diberi label.", durasi="±60 detik"),
    note(tujuan="Part 7 — monitoring (kerangka §9–10).",
         jelaskan="Tunjukkan workflow (Airflow atau runner), 2–3 metrik/alert dan artinya, serta penanganan "
                  "kegagalan: retry, safe rerun, konsistensi data. Beri label screenshot LIVE atau RECORDED.",
         durasi="±45 detik"),
    note(tujuan="Part 8 — governance & security (kerangka §12).",
         jelaskan="Tiga kontrol terpenting beserta buktinya (checklist M6, output cek.py M6) dan satu celah yang "
                  "jujur. Jangan pernah menampilkan .env, kredensial, atau data pribadi.",
         durasi="±40 detik"),
    note(tujuan="Part 9 — execution evidence (kerangka §13–14).",
         jelaskan="Kolom Prediction = EXPECTED OUTPUT (dari M7 §2); kolom Actual = ACTUAL EVIDENCE (dari checks di "
                  "scenario_<X>.json). Isi status dengan salah satu kategori di bawah tabel. Tampilkan satu kasus "
                  "normal dan satu kasus gagal.",
         miskonsepsi="Uji yang gagal tidak perlu disembunyikan; laporkan beserta penyebabnya.", durasi="±90 detik"),
    note(tujuan="Part 10–11 — challenges & lessons learned (kerangka §15).",
         jelaskan="Setiap tantangan punya bukti (error, ✗ di step20, screenshot) dan tindakan yang diambil. Setiap "
                  "pelajaran terkait dengan tantangan di kiri.",
         durasi="±30 detik"),
    note(tujuan="Part 12 — production recommendations (kerangka §16–17).",
         jelaskan="Setiap baris adalah USULAN. Dasarkan pada celah nyata (Gap Analysis Part B, known_limitations.md "
                  "§10–11) dan sebutkan siapa yang harus menyetujui. Cloud Composer hanya rencana adaptasi.",
         miskonsepsi="Menyebut usulan sebagai fitur yang sudah ada mengurangi nilai (LAB M8.5).", durasi="±40 detik"),
]


# ============================================================================================ FIT CHECK (statis)
def fit_check(path: Path, *, limit=1.0) -> list[str]:
    """Pengganti visual QA (render dinonaktifkan, ADDENDUM 2): perkiraan overflow teks per shape (heuristik
    lint_deck.est_overflow, ambang lebih ketat 1.0) + perkiraan tinggi sel tabel vs tinggi baris + judul satu baris
    + tidak ada run < 16 pt selain chip/footer/label section (≤ 12 pt)."""
    import math
    from pptx import Presentation
    from pptx.util import Emu
    from lint_deck import est_overflow
    issues = []
    for i, s in enumerate(Presentation(str(path)).slides, 1):
        for sh in s.shapes:
            if sh.has_text_frame and est_overflow(sh) > limit:
                issues.append(f"{path.name} s{i}: text {est_overflow(sh):.2f}× {sh.text_frame.text[:50]!r}")
            if sh.has_text_frame and not sh.text_frame.text.startswith("Source:"):
                for para in sh.text_frame.paragraphs:
                    for r in para.runs:
                        if r.font.size and 12 < r.font.size.pt < 16 and r.text.strip():
                            issues.append(f"{path.name} s{i}: run {r.font.size.pt} pt {r.text[:40]!r}")
            if getattr(sh, "has_table", False) and sh.has_table:
                tbl = sh.table
                for ri, row in enumerate(tbl.rows):
                    for ci, cell in enumerate(row.cells):
                        w = Emu(tbl.columns[ci].width).pt - 11.5
                        need = 4.3
                        for para in cell.text_frame.paragraphs:
                            txt = "".join(r.text for r in para.runs)
                            size = max([r.font.size.pt for r in para.runs if r.font.size] or [18])
                            mono = any((r.font.name or "").lower() == "menlo" for r in para.runs)
                            need += max(1, math.ceil(len(txt) * size * (0.6 if mono else 0.5) / w)) * size * 1.2
                        if need > Emu(row.height).pt * limit + 0.5:
                            issues.append(f"{path.name} s{i}: cell r{ri}c{ci} {need:.0f}>{Emu(row.height).pt:.0f}pt "
                                          f"{cell.text_frame.text[:40]!r}")
    return issues


def main() -> None:
    print(check_scorecard())
    print("trainer :", build_trainer().relative_to(ROOT))
    print("template:", build_template().relative_to(ROOT))
    # Versi Bahasa Indonesia (_ID) dari kedua deck — layout identik, hanya teks slide yang diterjemahkan
    # (kamus build/id_translations*.json; build gagal bila ada teks English baru tanpa terjemahan).
    from translate_deck import build_id
    build_id(MOD / TRAINER, HERE / "id_translations.json", MOD / TRAINER.replace(".pptx", "_ID.pptx"))
    build_id(MOD / TEMPLATE, HERE / "id_translations_template.json", MOD / TEMPLATE.replace(".pptx", "_ID.pptx"))
    issues = []
    for f in (TRAINER, TEMPLATE):
        issues += fit_check(MOD / f) + fit_check(MOD / f.replace(".pptx", "_ID.pptx"))
    print("\n".join(issues) if issues else "fit check: OK (4 decks)")
    if issues and "--no-fit-fail" not in sys.argv:
        raise SystemExit(f"fit check: {len(issues)} issue(s)")


if __name__ == "__main__":
    main()
