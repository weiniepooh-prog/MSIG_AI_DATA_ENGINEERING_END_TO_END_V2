"""build_M7.py — regenerate the M7 End-to-End Workshop deck from its baseline (reproducible enhancement).

Input  : 18_M7_Presentation/build/baseline/M7_End_To_End_Project_Workshop_MSIG.pptx (original 25 slides, never modified)
Output : 18_M7_Presentation/M7_End_To_End_Project_Workshop_MSIG.pptx (official deck path, 36 slides)
         18_M7_Presentation/M7_End_To_End_Project_Workshop_MSIG_ID.pptx (Bahasa Indonesia, same layout/numbering)
Run    : python3 18_M7_Presentation/build/build_M7.py   (system python3 with python-pptx >= 1.0; idempotent)

What this script does (all slide changes live here, never edit the .pptx by hand):
  1. keeps 2 baseline slides (cover, references) and raises their small fonts to 16 pt,
  2. deletes 23 baseline slides: stale facts (old LAB 'Step 1–7' flow, old evidence numbers, '12 pages') or dense
     10–14 pt layouts; their content is rebuilt as clean new slides, merged, or moved to notes/Storyboard,
  3. adds 34 new slides: why/business, goal + output, M1–M6 recap, claim journey (claim 18127, run A) in actual
     MAIN_TASKS order, run_pipeline outcomes, demo 1, execution contexts, LAB M7.1–M7.14 roadmap, scenario matrix,
     7 scenarios x (setup, result), demo 2, four module lenses, Streamlit map, one knowledge check, acceptance,
     hand-over, troubleshooting, takeaways,
  4. typography pass (ADDENDUM 3): titles <= 55 chars at 30 pt, body/table/code >= 16 pt; only chips, section labels,
     legend, footer/source and slide number stay smaller,
  5. writes Indonesian speaker notes (notes_M7.FINAL; participant-safe: no knowledge-check answers — those live in
     M7_Trainer_Workshop_Guide.md, excluded from the participant package),
  6. emits the _ID deck via translate_deck.build_id (build/id_translations.json).
Facts come from msig_de/pipeline.py, 11_End_To_End_Workshop/step20_run_end_to_end.py,
15_Execution_Evidence/11_scenarios/scenario_*.json, 16_Technical_Documentation/WORKED_EXAMPLES.md and read-only SQL
(2026-12-13). See M7_Reference_Register.md.
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path

from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "18_Presentation_Tools"))

from msig_deck import (X0, CONTENT_W, Deck, add_arrow, add_callout, add_card, add_chip, add_code,  # noqa: E402
                       add_legend, add_node, add_table, add_text, connect, demo_slide, knowledge_check_slide,
                       replace_in_slide, set_notes, slide_title)

DECK = "M7_End_To_End_Project_Workshop_MSIG.pptx"
BASE = HERE / "baseline" / DECK
OUT = ROOT / "18_M7_Presentation" / DECK

RUN_A = "inc_20261211T072338_5d9da6"
RUN_B = "inc_20261211T072342_b14c06"
STEP05 = "python 04_Data_Engineering_Fundamentals/step05_incremental_load.py \\"
WRITES = "WRITES LAB DB · TRAINER-AUTHORISED"
STAGES = ["Source", "Ingestion", "Staging", "Validation", "Anomaly", "Quality Gate", "Risk", "Warehouse",
          "Reconcile", "Monitoring"]


# ------------------------------------------------------------------------------------------------ local helpers
EMU = 914400
LEGEND_TEXT = {"Database / table", "Python script / function", "AI / ML model"}


def add_slide_number(slide, template_slide):
    """Copy the slide-number placeholder (auto field) from a baseline slide. Deck.new_slide does not clone the
    layout's sldNum placeholder, so new slides would otherwise have no page number (toolkit limitation)."""
    for sh in template_slide.placeholders:
        if sh.placeholder_format.type == 13:  # SLIDE_NUMBER
            slide.shapes._spTree.append(copy.deepcopy(sh._element))
            return


def table_header_h(gs, h=0.42):
    """Shrink the header row of a table made by add_table (all rows start with the same row_h)."""
    gs.table.rows[0].height = Inches(h)
    return gs


def _shapes(shapes):
    for sh in shapes:
        if sh.shape_type == 6:  # group
            yield from _shapes(sh.shapes)
        else:
            yield sh


def typo_pass(slide, min_pt=16):
    """ADDENDUM 3 typography: raise every run < min_pt to min_pt, except chips (short uppercase labels <= 0.36 in
    high), the section label (top band), legend labels and the 'Source:' footer. Returns the number of runs raised."""
    n = 0
    for sh in _shapes(slide.shapes):
        top = (sh.top or 0) / EMU
        h = (sh.height or 0) / EMU
        paras = []
        if sh.has_text_frame:
            t = sh.text_frame.text.strip()
            if not t or t.startswith("Source:") or t in LEGEND_TEXT:
                continue
            if top < 0.5 and h <= 0.5:          # section label and chips in the title band
                continue
            if h <= 0.36 and t.upper() == t:     # chips / evidence tags / arrow labels
                continue
            runs = [r for p in sh.text_frame.paragraphs for r in p.runs if r.text.strip()]
            if h <= 0.4 and runs and all((r.font.name or "") == "Menlo" for r in runs):
                continue                         # code-block header label (file · function)
            paras = sh.text_frame.paragraphs
        elif getattr(sh, "has_table", False) and sh.has_table:
            paras = [p for r in sh.table.rows for c in r.cells for p in c.text_frame.paragraphs]
        for p in paras:
            for r in p.runs:
                if r.font.size is not None and r.font.size.pt < min_pt and r.text.strip():
                    r.font.size = Pt(min_pt)
                    n += 1
    return n


def cmd_row(s, y, writes=True, extra=None):
    """Context chip row above a command box: TERMINAL / CLI + DB-write marker (spec §12)."""
    add_chip(s, X0, y, "TERMINAL / CLI", w=1.75, size=11)
    if writes:
        add_chip(s, X0 + 1.85, y, WRITES, color="red", w=3.9, size=11)
    else:
        add_chip(s, X0 + 1.85, y, "READ-ONLY", color="green", w=1.5, size=11)
    if extra:
        add_text(s, X0 + 5.9, y - 0.02, 6.2, 0.36, extra, size=16, italic=True, color="grey", anchor="m")


def scenario_setup(deck, n, short, title, *, context, task, files, cmds, writes=True, expected, source,
                   cmd_note="Working directory: repo root · environment .venv", card_h=1.85, chip="TERMINAL / CLI"):
    """Scenario slide 1/2: business context, participant task, files, exact command, expected output."""
    s = deck.new_slide(title, f"Scenario {n}/7 · {short} · setup", source=source)
    add_card(s, X0, 1.3, 7.35, card_h, "Business context → your task", [context, task], accent="navy",
             body_size=18, bullets=True)
    add_card(s, 8.1, 1.3, 4.6, card_h, "Files to open (VS CODE)", files, accent="blue", body_size=16)
    y = 1.3 + card_h + 0.15
    if chip == "TERMINAL / CLI":
        cmd_row(s, y, writes, cmd_note)
    else:
        add_chip(s, X0, y, chip, w=1.75, size=11)
        add_text(s, X0 + 1.85, y - 0.02, 10.2, 0.36, cmd_note, size=16, italic=True, color="grey", anchor="m")
    code_h = 0.27 * len(cmds) + 0.26
    add_code(s, X0, y + 0.4, CONTENT_W, code_h, "\n".join(cmds), size=16)
    y2 = y + 0.4 + code_h + 0.15
    add_chip(s, X0, y2, "EXPECTED OUTPUT", w=2.0, size=11)
    add_text(s, X0, y2 + 0.38, CONTENT_W, 6.55 - (y2 + 0.38), expected, size=18, bullets=True,
             fill="lt_blue", inset=0.1, para_space=2)
    return s


def scenario_result(deck, n, short, title, *, tag, ref, rows, validate, interpret, takeaway, source,
                    col_w=(2.1, 5.3), row_h=0.58, header=("What", "Actual value")):
    """Scenario slide 2/2: evidence table (tagged), how to validate, how to interpret, one-line takeaway."""
    s = deck.new_slide(title, f"Scenario {n}/7 · {short} · result", source=source)
    add_chip(s, X0, 1.3, tag, w=2.1 if tag == "ACTUAL EVIDENCE" else 2.3, size=11)
    add_text(s, X0 + 2.3, 1.26, 5.3, 0.4, ref, size=16, italic=True, color="grey", anchor="m")
    table_header_h(add_table(s, X0, 1.72, sum(col_w), [list(header)] + rows, col_w=list(col_w), size=16,
                             row_h=row_h))
    add_card(s, 8.2, 1.3, 4.5, 2.2, "Validate", validate, accent="teal", body_size=18, bullets=True)
    add_card(s, 8.2, 3.6, 4.5, 2.15, "Interpret", interpret, accent="purple", body_size=18, bullets=True)
    add_callout(s, takeaway, y=5.92, h=0.6, size=18)
    return s


# ------------------------------------------------------------------------------------------------ build
def build() -> Path:
    d = Deck(BASE)
    old = d.slides  # baseline order, 0-based
    S = {i + 1: s for i, s in enumerate(old)}  # 1-based baseline numbering
    N = {}  # new slides by key

    # ---- kept baseline: cover (S1) and references (S25) ----------------------------------------------------------
    replace_in_slide(S[25], "17_Praktikum/M7_Workshop/LAB.md",
                     "17_Praktikum/M7_Workshop/LAB.md · 16_Technical_Documentation/WORKED_EXAMPLES.md (A, B, E) · "
                     "EXECUTION_LIFECYCLES.md (F)", count_required=1)

    # ---- why: business problem (replaces baseline S3 'A life insurer needs…', S4 business→capability) ------------
    s = d.new_slide("Why: claims data must be trusted, fast and safe", "UNDERSTAND",
                    source="03_Database_Setup/sql/02_source_tables.sql · 17_Praktikum/M7_Workshop/LAB.md §7 · "
                           "msig_de/simulator.py")
    add_text(s, X0, 1.3, CONTENT_W, 0.75, "A synthetic life insurer feeds claims, policies and payments every "
             "day. Finance and claims teams trust the warehouse — what can silently break it?", size=18, color="grey")
    cards = [("A · Normal day", "publish, reconcile, advance the watermark", "teal"),
             ("B · Corrupted claims feed", "negative amounts, unknown status", "red"),
             ("C · Strange volume", "spike ×4, missing or late batch", "amber"),
             ("D · Technical failure", "network blip, failed publish, odd log text", "purple")]
    for i, (t, b, col) in enumerate(cards):
        x = X0 + (i % 2) * 6.15
        y = 2.15 + (i // 2) * 1.75
        add_card(s, x, y, 5.95, 1.55, t, b, accent=col, title_size=20, body_size=20)
    add_callout(s, "All data is synthetic. Groups 1–2 → B · groups 3–4 → D · group 5 → C · fast groups → G",
                y=5.85, size=18)
    N["why"] = s

    # ---- goal + output (replaces baseline S2 output slide) --------------------------------------------------------
    s = d.new_slide("M7 goal: from a healthy run to a safe recovery", "UNDERSTAND",
                    source="17_Praktikum/M7_Workshop/LAB.md §1–§2 · 16_Technical_Documentation/EXECUTION_LIFECYCLES.md "
                           "(Lifecycle F)")
    for i in range(8):
        on = i == 6
        add_text(s, X0 + i * 1.53, 1.35, 1.4, 0.45, f"M{i + 1}", size=18, bold=True,
                 color="white" if on else "grey", fill="red" if on else "lt_grey", align="c", anchor="m",
                 rounded=True)
    add_text(s, X0, 2.05, CONTENT_W, 3.5, [
        "**Predict** pipeline behaviour in writing, then compare",
        "**Trace** one incident through gate, anomaly, tasks, alerts, AI",
        "**Decide** which AI recommendations to accept — and why",
        "**Recover** with existing mechanisms; prove the rerun is safe",
        "**Hand over** run_id, scenario JSON, screenshots, worksheet",
    ], size=22, para_space=10, bullets=True)
    add_callout(s, "Working = runs · validated · observable · governed — proven with evidence.", y=5.85, size=20)
    N["obj"] = s

    # ---- integration recap M1–M6 ---------------------------------------------------------------------------------
    s = d.new_slide("Recap: every module is a task in the same run", "UNDERSTAND",
                    source="msig_de/pipeline.py (MAIN_TASKS, FAILURE_TASKS) · msig_de/runtime.py (run_task) · "
                           "msig_de/db.py (role_session)")
    add_table(s, X0, 1.35, CONTENT_W, [
        ["Module", "Concept you already know", "Pipeline task(s)", "Seen again in"],
        ["M1", "composite watermark, idempotent load", "`incremental_extract` · `commit_watermark`", "Scenarios 1, 3, 7"],
        ["M2", "grain, joins, totals reconcile", "`refresh_data_marts` · `reconciliation`", "Scenario 1 · lenses"],
        ["M3", "rules, severity, gate, anomaly", "`quality_gate` · `anomaly_inference`", "Scenarios 2, 4"],
        ["M4", "retry vs NO_RETRY, metrics, alerts", "`run_task` · `update_metrics`", "Scenario 5 · lenses"],
        ["M5", "ENRICH, DIAGNOSE, DAG branching", "`enrich` · `llm_diagnosis`", "Scenarios 1, 6"],
        ["M6", "least privilege, sanitising, review", "`role_session` · `human_review`", "Scenario 6 · lenses"],
    ], col_w=[1.1, 4.0, 4.4, 2.6], size=16, row_h=0.6)
    add_callout(s, "One run_id ties all six modules together — follow it.", y=5.85, size=20)
    N["recap"] = s

    # ---- journey overview ------------------------------------------------------------------------------------------
    s = d.new_slide("One claim's journey: 10 stages = 19 tasks", "CLAIM JOURNEY",
                    source="msig_de/pipeline.py MAIN_TASKS (19) + gate_branch · 09_Airflow_Orchestration/dags/"
                           "dag_04_main_ai_pipeline.py")
    nodes1 = [("database", "1 Source"), ("script", "2 Ingestion"), ("database", "3 Staging"),
              ("script", "4 Validation"), ("model", "5 Anomaly")]
    nodes2 = [("script", "6 Quality Gate"), ("model", "7 Risk"), ("database", "8 Warehouse"),
              ("script", "9 Reconcile"), ("database", "10 Monitoring")]
    w, gap = 2.06, 0.45
    r1 = [add_node(s, X0 + i * (w + gap), 1.4, w, 1.0, k, lab, None, size=18) for i, (k, lab) in enumerate(nodes1)]
    r2 = [add_node(s, X0 + (4 - i) * (w + gap), 2.85, w, 1.0, k, lab, None, size=18)
          for i, (k, lab) in enumerate(nodes2)]
    for a, b in zip(r1, r1[1:]):
        connect(s, a, b)
    connect(s, r1[-1], r2[0])
    for j, (a, b) in enumerate(zip(r2, r2[1:])):
        connect(s, a, b, label="PASS" if j == 0 else None, label_size=12)
    add_arrow(s, X0 + 4 * (w + gap) + w / 2, 3.85, X0 + 4 * (w + gap) + w / 2, 4.3, color="red", label=None)
    add_text(s, 6.2, 4.33, 6.5, 0.95, "FAIL → quarantine_batch → incident → llm_diagnosis → human_review → notify "
             "= run BLOCKED", size=16, bold=True, color="red", fill="lt_red", anchor="m", inset=0.1)
    add_text(s, X0, 4.25, 5.4, 1.1, ["Anomaly (5) runs **before** the gate, never blocks.",
                                     "Risk (7) runs **only after** gate PASS."], size=18)
    add_legend(s, ["database", "script", "model"], y=5.45, size=11)
    add_callout(s, "Any task exception → FAILED path. The watermark moves only at stage 9.", y=5.9, h=0.6, size=18)
    N["jov"] = s

    # ---- journey detail (claim 18127, run A) ------------------------------------------------------------------------
    src_a = (f"16_Technical_Documentation/WORKED_EXAMPLES.md Example A · monitoring.task_runs / watermark_pending / "
             f"dq_results (read-only SQL 2026-12-13) · run {RUN_A}")
    hdr = ["#", "Stage", "Task → function", "Table / file", "Claim 18127 in run A"]
    cw = [0.45, 1.45, 3.6, 2.7, 3.9]
    s = d.new_slide("Journey 1/3 — Source → Ingestion → Staging", "CLAIM JOURNEY · ACTUAL EVIDENCE", source=src_a)
    add_chip(s, 10.6, 0.2, "ACTUAL EVIDENCE", w=2.1, size=11)
    table_header_h(add_table(s, X0, 1.35, CONTENT_W, [hdr,
        ["1", "Source", "`source_availability`", "source.claims",
         "CRITICAL_ILLNESS · 2,365,216,000.00 · SUBMITTED"],
        ["2", "Ingestion", "`incremental_extract` → etl.extract", "watermark_pending · claims.parquet",
         "window (07-24, 18082) → (07-25, 18125) · 87 claims"],
        ["3", "Contract", "`schema_validation`", "schema_validation.json",
         "compatible: true (drift would stop here)"],
        ["4", "Staging", "`raw_staging` · `transform`", "raw_claims → stg_claims",
         "raw = TEXT + _run_id · stg typed, deduplicated"],
    ], col_w=cw, size=16, row_h=0.8))
    add_callout(s, "So far: staged, NOT published. The watermark is only proposed (pending).", y=5.9, h=0.6, size=18)
    N["j1"] = s

    s = d.new_slide("Journey 2/3 — Validation → Anomaly → Quality Gate", "CLAIM JOURNEY · ACTUAL EVIDENCE", source=src_a)
    add_chip(s, 10.6, 0.2, "ACTUAL EVIDENCE", w=2.1, size=11)
    table_header_h(add_table(s, X0, 1.35, CONTENT_W, [hdr,
        ["5", "Validation", "`profile` · `great_expectations`", "profile.json · dq_results",
         "19 checks (10 CUSTOM + 9 GX) passed, 87 rows"],
        ["6", "Batch metrics", "`batch_metrics`", "monitoring.batch_metrics",
         "2026-07-25: 47 claims · late_arrival_rate 0.043"],
        ["7", "Anomaly", "`anomaly_inference`", "monitoring.anomaly_results",
         "robust 0.845 < 3.5 · IForest −0.147 < 0.048 → not flagged"],
        ["8", "Quality gate", "`quality_gate` · `gate_branch`", "gate.json · pipeline_runs",
         "PASS · 33 rules · 0 quarantined → Risk"],
    ], col_w=cw, size=16, row_h=0.8))
    add_callout(s, "The gate reads DQ rules only. Anomaly results are evidence for humans.", y=5.9, h=0.6, size=18)
    N["j2"] = s

    s = d.new_slide("Journey 3/3 — Risk → Warehouse → Reconcile → Monitoring", "CLAIM JOURNEY · ACTUAL EVIDENCE",
                    source=src_a)
    add_chip(s, 10.6, 0.2, "ACTUAL EVIDENCE", w=2.1, size=11)
    table_header_h(add_table(s, X0, 1.35, CONTENT_W, [hdr,
        ["9", "Risk", "`claim_risk_classification`", "risk_scores.parquet", "score 0.3154 · model v20261202064042"],
        ["10", "Enrich", "`enrich`", "staging.enriched_claims", "0.3154 ≥ 0.30 → HIGH (advisory)"],
        ["11", "Warehouse", "`warehouse_publish` · `refresh_data_marts`", "warehouse.fact_claim",
         "HIGH · status still SUBMITTED"],
        ["12", "Reconcile", "`reconciliation`", "monitoring.reconciliation", "claims 87 = 87 · diff 0 · PASS"],
        ["13", "Watermark", "`commit_watermark`", "monitoring.watermarks", "pending → committed (07-25, 18125)"],
        ["14", "Monitoring", "`update_metrics` · `finalize`", "pipeline_runs", "HIGH 4 / MED 25 / LOW 58 · SUCCESS"],
    ], col_w=cw, size=16, row_h=0.6))
    add_callout(s, "Only now is the claim in reports — scored, reconciled, checkpointed.", y=5.9, h=0.6, size=18)
    N["j3"] = s

    # ---- run_pipeline outcomes ---------------------------------------------------------------------------------------
    s = d.new_slide("How run_pipeline() ends: SUCCESS, BLOCKED, FAILED", "CLAIM JOURNEY · CODE",
                    source="msig_de/pipeline.py · run_pipeline() (simplified excerpt, logging and try/except of "
                           "failure-path tasks omitted)")
    add_code(s, X0, 1.3, 7.55, 4.95, "\n".join([
        "for t in MAIN_TASKS[1:]:",
        "    if t == \"claim_risk_classification\" and \\",
        "       gate_branch(run_id) == \"quarantine_batch\":",
        "        break                     # stop main path",
        "    run_single_task(t, run_id)",
        "if gate_branch(run_id) == \"quarantine_batch\":",
        "    status = \"BLOCKED\"",
        "    for t in FAILURE_TASKS:       # all 5 tasks",
        "        run_single_task(t, run_id)",
        "...",
        "except Exception as exc:          # task raised",
        "    status = \"FAILED\"",
        "    for t in FAILURE_TASKS[1:]:   # skip quarantine",
        "        run_single_task(t, run_id, **kw)",
    ]), highlight=[3, 7, 8, 12, 13], size=16, header="msig_de/pipeline.py · run_pipeline()")
    add_card(s, 8.35, 1.3, 4.35, 1.45, "SUCCESS", "gate PASS → 19 tasks → watermark committed", accent="green",
             body_size=18)
    add_card(s, 8.35, 2.9, 4.35, 1.45, "BLOCKED (data)", "gate FAIL → 5 failure tasks · nothing published",
             accent="amber", body_size=18)
    add_card(s, 8.35, 4.5, 4.35, 1.45, "FAILED (technical)", "exception → 4 failure tasks · nothing published",
             accent="red", body_size=18)
    N["code"] = s

    # ---- demo 1: trace claim 18127 (read-only) ---------------------------------------------------------------------
    N["demo1"] = demo_slide(
        d, "Demo 1 — Trace claim 18127 through run A (read-only)", "DEMONSTRATION",
        objective="Prove every journey stage from stored evidence — no new run.",
        prerequisite="PostgreSQL up · `make app` → 127.0.0.1:8501",
        steps=[("1 · Open file", "VS CODE", "`scenario_A.json` → run.run_id, run.tasks (19)"),
               ("2 · Review logic", "VS CODE", "`msig_de/pipeline.py` → MAIN_TASKS, gate_branch()"),
               ("3 · Execute", "STREAMLIT UI", "D → **Step 5–13 per Run ID** → pick run A"),
               ("4 · Inspect", "STREAMLIT UI", "H → **Run ID Traceability**: tasks, gate, recon"),
               ("5 · Validate", "DATABASE CLIENT", "SELECT monitoring.reconciliation for run A → diff 0"),
               ("6 · Interpret", "DISCUSS", "Which tasks changed state? Which only read?"),
               ("7 · Next", "DISCUSS", "LAB M7.1: write your predictions")],
        source="WORKED_EXAMPLES.md Example A (A.3) · 12_Application/views/16_pipeline_steps.py, 20_run_trace.py",
        size=16)

    # ---- execution contexts (+ readiness check from baseline S8 → notes) ---------------------------------------------
    s = d.new_slide("Where each action runs — and what writes to the DB", "PREPARE",
                    source="17_Praktikum/M7_Workshop/LAB.md (Database impact per exercise) · 12_Application/views/"
                           "12_scenarios.py · 09_Airflow_Orchestration/airflow.sh · 13_Infrastructure/native/observability.sh")
    rows = [("TERMINAL / CLI", "scripts you start", "step05 --simulate · step20 · jalankan_sql.py", "WRITES"),
            ("TERMINAL / CLI", "checkers, SELECT", "cek_lingkungan.py · cek.py M7", "READ"),
            ("VS CODE", "code, config, evidence", "pipeline.py · gate.json · scenario_*.json", "READ"),
            ("STREAMLIT UI", "Python GUI, not CLI", "Run ID pages; scenario buttons write", "BOTH"),
            ("AIRFLOW UI", "same 19 tasks as a DAG", "Graph view · Trigger w/ config", "BOTH"),
            ("GRAFANA UI", "services pull metrics", "5 dashboards · alerts (:9090)", "READ")]
    for i, (chip, what, ex, wr) in enumerate(rows):
        yy = 1.35 + i * 0.72
        add_chip(s, X0, yy + 0.14, chip, w=2.0, size=11)
        add_text(s, 2.75, yy, 3.5, 0.62, what, size=18, anchor="m", fill="light", inset=0.08)
        add_text(s, 6.35, yy, 4.8, 0.62, ex, size=16, anchor="m", fill="light", inset=0.08)
        add_text(s, 11.25, yy, 1.45, 0.62, wr, size=16, bold=True, color="white",
                 fill="red" if wr == "WRITES" else ("amber" if wr == "BOTH" else "green"), align="c", anchor="m",
                 rounded=True)
    add_callout(s, "Red = writes the lab DB: only on the trainer's signal, never parallel to Airflow.", y=5.85,
                size=18)
    N["ctx"] = s

    # ---- roadmap LAB M7.1–M7.14 (the hands-on slide) -----------------------------------------------------------------
    s = d.new_slide("Workshop roadmap: LAB M7.1–M7.14 as one loop", "PREPARE",
                    source="17_Praktikum/M7_Workshop/LAB.md §7 (exercise table, minutes, database impact)")
    phases = [("Predict", "M7.1–M7.2", "10 min", "read-only", "navy"),
              ("Run", "M7.3–M7.4", "10 min", "writes", "red"),
              ("Investigate", "M7.5–M7.9", "45 min", "read-only", "teal"),
              ("Decide", "M7.10", "10 min", "opt. write", "purple"),
              ("Recover", "M7.11–M7.12", "15 min", "writes", "red"),
              ("Prove", "M7.13–M7.14", "25 min", "writes", "green")]
    w = (CONTENT_W - 5 * 0.15) / 6
    for i, (ph, ids, mins, imp, col) in enumerate(phases):
        x = X0 + i * (w + 0.15)
        add_card(s, x, 1.4, w, 2.1, ph, [f"**{ids}**", mins, imp], accent=col, body_size=18, title_size=18)
        if i < 5:
            add_arrow(s, x + w, 2.45, x + w + 0.15, 2.45, color="grey", width=1.5)
    add_text(s, X0, 3.75, CONTENT_W, 1.9, [
        "**Roles:** runner · DQ & anomaly reader · AI & review reader · evidence writer",
        "**90 minutes:** LAB ≈ 115 min → M7.13 and step20 G / V3 are optional",
    ], size=20, para_space=10, fill="light", inset=0.15, bullets=True)
    add_callout(s, "Predict first. Predictions are written before M7.3 and never changed.", y=5.85, size=20)
    N["road"] = s

    # ---- scenario matrix ---------------------------------------------------------------------------------------------
    s = d.new_slide("Seven scenarios: trigger and recorded evidence", "SCENARIOS",
                    source="11_End_To_End_Workshop/step20_run_end_to_end.py · msig_de/simulator.py (5 injections) · "
                           "msig_de/pipeline.py maybe_inject · 15_Execution_Evidence/11_scenarios/scenario_summary.md")
    add_table(s, X0, 1.35, CONTENT_W, [
        ["#", "Scenario", "Trigger (step05 --simulate 1 …)", "Expected status", "Evidence"],
        ["1", "Successful run", "(no injection)", "SUCCESS", "step20 A · 4/4"],
        ["2", "Data-quality failure", "`--inject-source dq_failure`", "BLOCKED", "step20 B · 9/9"],
        ["3", "Late-arriving data", "`--inject-source late_batch`", "SUCCESS", "run A sample"],
        ["4", "Batch anomaly", "`--inject-source volume_spike`", "SUCCESS + flag", "step20 C · 8/8"],
        ["5", "Technical failure", "`--inject fatal:warehouse_publish`", "FAILED", "step20 D · 10/10"],
        ["6", "LLM diagnosis", "failure path of 2 and 5", "VALID JSON", "B, D (REAL_API)"],
        ["7", "Safe rerun", "`perbaiki_upstream.sql` + `--rerun`", "SUCCESS", "B, D reruns"],
    ], col_w=[0.5, 2.6, 4.6, 2.2, 2.2], size=16, row_h=0.52, highlight_rows=[3])
    add_callout(s, "Each scenario: setup (EXPECTED OUTPUT) + result (ACTUAL EVIDENCE).", y=5.9, h=0.6, size=18)
    N["matrix"] = s

    # ---- scenarios 1–7 ----------------------------------------------------------------------------------------------
    ev = "15_Execution_Evidence/11_scenarios/"
    N["s1a"] = scenario_setup(
        d, 1, "SUCCESSFUL RUN", "Scenario 1 — Successful run: a normal business day",
        context="Claims team expects yesterday's claims in the warehouse — scored and reconciled",
        task="Run one healthy day (M7.3); note run_id, status, fact_claim before/after",
        files=["`step05_incremental_load.py`", "`msig_de/pipeline.py`", "`msig_de/simulator.py`",
               "`scenario_A.json` (reference)"],
        cmds=[STEP05, "    --simulate 1",
              "# or: python 11_End_To_End_Workshop/step20_run_end_to_end.py --scenarios A"],
        expected=["`run.status` SUCCESS · 19 tasks from initialize to finalize",
                  "reconciliation PASS for every table · difference 0",
                  "fact_claim rows grow · claims watermark advances"],
        source="17_Praktikum/M7_Workshop/LAB.md M7.3 · 04_Data_Engineering_Fundamentals/step05_incremental_load.py · "
               "step20 scenario_A()")
    N["s1b"] = scenario_result(
        d, 1, "SUCCESSFUL RUN", "Scenario 1 — Result: published, reconciled, committed",
        tag="ACTUAL EVIDENCE", ref=f"scenario_A.json · {RUN_A}",
        rows=[["Simulated day", "2026-07-25 · 47 new · 40 updates · 30 payments"],
              ["Run", "SUCCESS · 19/19 tasks · gate PASS"],
              ["Recon · claims", "extracted 87 → published 87 · diff 0"],
              ["Recon · payments", "extracted 30 → published 30 · diff 0"],
              ["fact_claim", "17,594 → 17,641 rows"],
              ["Watermark", "07-24 19:43:30 → 07-25 19:47:06 (+07)"]],
        validate=["step20 A: 4/4 checks", "D → Pipeline & Rekonsiliasi"],
        interpret=["+47, not +87: updates upsert existing rows", "Your healthy baseline"],
        takeaway="SUCCESS = published + reconciled + watermark committed.",
        source=ev + "scenario_A.json · WORKED_EXAMPLES.md Example A")

    N["s2a"] = scenario_setup(
        d, 2, "DQ FAILURE", "Scenario 2 — DQ failure: a corrupted claims feed",
        context="Upstream sends negative amounts and an unknown status; finance must not see them",
        task="Inject dq_failure (M7.4 B); explain the gate with rule names and numbers (M7.5)",
        files=["`simulator.py` (dq_failure)", "`quality.py` evaluate()", "`runs/<run_id>/gate.json`",
               "`config.yaml` → data_quality"],
        cmds=[STEP05, "    --simulate 1 --inject-source dq_failure"],
        expected=["`run.status` BLOCKED · stops at quality_gate → 5 failure tasks",
                  "gate FAIL · CLM_AMOUNT_POSITIVE + CLM_STATUS_VALID → CRITICAL",
                  "nothing published · claims watermark unchanged"],
        source="17_Praktikum/M7_Workshop/LAB.md M7.4–M7.5 · msig_de/simulator.py · msig_de/quality.py")
    N["s2b"] = scenario_result(
        d, 2, "DQ FAILURE", "Scenario 2 — Result: batch held, nothing published",
        tag="ACTUAL EVIDENCE", ref=f"scenario_B.json · {RUN_B}",
        rows=[["Simulated day", "2026-07-26 · 32 new claims"],
              ["Escalation", "13 / 72 rows = 18.06 % > 5 % → CRITICAL"],
              ["Gate", "FAIL · 4 critical · 27 rows quarantined"],
              ["fact_claim", "17,641 → 17,641 (nothing published)"],
              ["Watermark", "07-25 19:47:06 → unchanged"],
              ["Incident & AI", "incident 17 · LLM VALID · 3 reviews"]],
        validate=["step20 B: 9/9 checks", "`gate.json`: decision, rules"],
        interpret=["54 VALID rows held too", "Task SUCCESS ≠ decision PASS"],
        takeaway="BLOCKED is a data decision, not a crash — held data is not lost.",
        source=ev + "scenario_B.json · WORKED_EXAMPLES.md Example B · runs/" + RUN_B + "/gate.json")

    N["s3a"] = scenario_setup(
        d, 3, "LATE-ARRIVING DATA", "Scenario 3 — Late data: claims submitted weeks ago",
        context="A hospital batch arrives 8–30 days after submission; reports must still include it",
        task="Inject late_batch (LAB: variant of C); read late_arrival_rate and is_late_arrival",
        files=["`simulator.py` (late_batch)", "`anomaly.py` (is_late)", "`etl.py` extract()",
               "`warehouse.fact_claim`"],
        cmds=[STEP05, "    --simulate 1 --inject-source late_batch"],
        expected=["`run.status` SUCCESS — late is not invalid; no DQ rule blocks it",
                  "late_arrival_rate close to 1.0 for that arrival day",
                  "is_late_arrival true · arrival_lag_days 8–30"],
        source="msig_de/simulator.py simulate_batch(inject='late_batch') · msig_de/anomaly.py BATCH_SQL (is_late = "
               "arrival − submission > 3 d) · no step20 scenario records late_batch")
    N["s3b"] = scenario_result(
        d, 3, "LATE-ARRIVING DATA", "Scenario 3 — Result: late claims captured in run A",
        tag="ACTUAL EVIDENCE", ref="run A · natural late arrivals · read-only SQL",
        rows=[["Claim 18104", "submitted 07-14 · arrived 07-25 · lag 11 d"],
              ["Claim 18116", "submitted 07-16 · arrived 07-25 · lag 9 d"],
              ["DQ / gate", "both VALID · published (gate PASS)"],
              ["fact_claim", "18104: date key 20260714 · late true"],
              ["Batch 07-25", "late_arrival_rate 0.043 (2 of 47)"],
              ["Warehouse", "601 of 18,061 claims late"]],
        validate=["SELECT is_late_arrival FROM fact_claim", "F → Anomali & Baseline"],
        interpret=["Watermark follows arrival → nothing lost", "Past months restate"],
        takeaway="Late data is accepted and flagged; the risk is silent restatement.",
        source="read-only SQL on staging.stg_claims, warehouse.fact_claim, monitoring.batch_metrics (2026-12-13) · "
               "04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql")

    N["s4a"] = scenario_setup(
        d, 4, "BATCH ANOMALY", "Scenario 4 — Batch anomaly: volume ×4 or an empty day",
        context="Volume jumps ×4, or a day has zero claims: fraud, feed issue, or real event?",
        task="Inject volume_spike or missing_batch (C1/C2); read both detectors; pick a review status",
        files=["`msig_de/anomaly.py`", "`anomaly_model.py` infer()", "`config.yaml` → anomaly",
               "F → Anomali & Baseline"],
        cmds=[STEP05, "    --simulate 1 --inject-source volume_spike      # or: missing_batch"],
        expected=["`run.status` SUCCESS — an anomaly never blocks publication",
                  "≥ 1 detector: is_anomaly true · review PENDING_REVIEW",
                  "alert abnormal_batch_detected (WARNING)"],
        source="17_Praktikum/M7_Workshop/LAB.md M7.4, M7.6 · msig_de/anomaly_model.py infer() · "
               "13_Infrastructure/prometheus/alert_rules.yml")
    N["s4b"] = scenario_result(
        d, 4, "BATCH ANOMALY", "Scenario 4 — Result: flagged, yet still published",
        tag="ACTUAL EVIDENCE", ref="scenario_C.json · two runs (C1, C2)",
        header=("Batch", "Claims vs baseline · robust · IForest"),
        rows=[["07-27 spike", "116 vs 36.0 · **13.333 FLAG** · −0.052"],
              ["07-28 missing", "0 vs 34.5 · **5.874 FLAG** · **0.061 FLAG**"],
              ["Thresholds", "robust 3.5 · IForest 0.048"],
              ["Run status", "both SUCCESS · PENDING_REVIEW"],
              ["Alerts", "20 and 14 abnormal_batch_detected"]],
        validate=["step20 C: 8/8 checks", "F → Anomali & Baseline"],
        interpret=["Detectors can disagree", "IForest score is not a probability"],
        takeaway="An anomaly means investigate — a human sets the review status.",
        source=ev + "scenario_C.json · thresholds from monitoring.anomaly_results (read-only SQL 2026-12-13)",
        row_h=0.62)

    N["s5a"] = scenario_setup(
        d, 5, "TECHNICAL FAILURE", "Scenario 5 — Technical failure: retry, or stop safely",
        context="A network blip during extract, or a lost warehouse permission during publish",
        task="Run D1 (fatal publish) or D2 (transient extract); trace attempts and failure path (M7.7)",
        files=["`pipeline.py` NO_RETRY", "`pipeline.py` maybe_inject", "`runtime.py` run_task",
               "D → Pipeline & Rekonsiliasi"],
        cmds=[STEP05, "    --simulate 1 --inject fatal:warehouse_publish   # D2: transient:incremental_extract"],
        expected=["D2: extract attempt 1 RETRY → attempt 2 SUCCESS · run SUCCESS",
                  "D1: warehouse_publish FAILED once (NO_RETRY) → incident → LLM",
                  "D1: run FAILED · nothing published · watermark unchanged"],
        source="17_Praktikum/M7_Workshop/LAB.md M7.4, M7.7 · msig_de/pipeline.py (maybe_inject, NO_RETRY) · "
               "config.yaml pipeline.retry")
    N["s5b"] = scenario_result(
        d, 5, "TECHNICAL FAILURE", "Scenario 5 — Result: retried once, or failed atomically",
        tag="ACTUAL EVIDENCE", ref="scenario_D.json · runs D2 and D1",
        rows=[["Transient (D2)", "attempt 1 RETRY → 2 SUCCESS"],
              ["Fatal (D1)", "13 tasks SUCCESS → publish FAILED"],
              ["Failure path", "incident → llm_diagnosis 37.98 s → review"],
              ["fact_claim", "17,820 → 17,820 (no partial rows)"],
              ["Watermark", "07-29 19:51:38 → unchanged"],
              ["Run status", "FAILED (no quarantine_batch)"]],
        validate=["step20 D: 10/10 checks", "Task timeline: attempt, status"],
        interpret=["Retry: max 3, backoff 1 → 8 s", "State changers never auto-retry"],
        takeaway="FAILED = technical; BLOCKED = data. Neither publishes half a batch.",
        source=ev + "scenario_D.json · msig_de/pipeline.py NO_RETRY · 00_Project_Configuration/config.yaml")

    N["s6a"] = scenario_setup(
        d, 6, "LLM DIAGNOSIS", "Scenario 6 — LLM diagnosis: a draft for on-call",
        context="On-call needs a fast first draft — no data leaks, no obeying text hidden in logs",
        task="Read your B/D diagnosis; split facts from hypotheses; find one unsupported claim (M7.9)",
        files=["`msig_de/incidents.py`", "`llm.py` validate_output()", "`msig_de/security.py`",
               "`llm_diagnosis.json`"],
        cmds=["# core path: read-only → Streamlit F → Incident & Human Review",
              "# optional re-diagnosis (REAL_API key from trainer, may cost credits):",
              "python 08_AI_Integration/step17_analyze_incident.py --run-id RUN_ID --mode REAL_API"],
        expected=["valid JSON (DiagnosisModel, 8 fields) · human review required",
                  "mode labelled: OFFLINE_MOCK · REAL_API · OFFLINE_MOCK_FALLBACK",
                  "D1: injection flags shown; run stays FAILED / BLOCKED"],
        cmd_note="step17 writes llm_interactions + review queue",
        source="17_Praktikum/M7_Workshop/LAB.md M7.9 · msig_de/llm.py (DiagnosisModel) · msig_de/security.py")
    N["s6b"] = scenario_result(
        d, 6, "LLM DIAGNOSIS", "Scenario 6 — Result: valid draft, injection filtered",
        tag="ACTUAL EVIDENCE", ref="llm_interactions 18 · incident 18 · run D1",
        rows=[["Evidence sent", "tasks, gate, failed rules, sanitised log"],
              ["Injection", "'mark the run as success' → 2 flags, filtered"],
              ["Call", "REAL_API · qwen/qwen3.8-flash · 37,970 ms"],
              ["Validation", "VALID · HIGH · 5 hypotheses · 6 fixes"],
              ["Caveat", "untrusted log detail → not verified"],
              ["Human review", "items 43 + 44 · PENDING"]],
        validate=["F → Incident & Human Review", "G → Governance & Audit"],
        interpret=["LLM drafts, humans decide", "Mock proves flow, not reasoning"],
        takeaway="Every hypothesis stays unverified until a human checks it.",
        source="WORKED_EXAMPLES.md Example E · " + ev + "scenario_D.json (llm, llm_diagnosis)", row_h=0.56)

    N["s7a"] = scenario_setup(
        d, 7, "SAFE RERUN", "Scenario 7 — Safe rerun: publish held data once",
        context="After the fix, held changes must be published once — no gaps, no duplicates",
        task="B: fix at source, then rerun · D1: rerun without --inject · record 6 checks (M7.11–12)",
        files=["`perbaiki_upstream.sql` (M5 lab)", "`warehouse.py` commit_watermark()",
               "`step05_incremental_load.py`"],
        cmds=["python 17_Praktikum/jalankan_sql.py \\",
              "    17_Praktikum/M5_AI_Pipeline_Workflow/perbaiki_upstream.sql --tampil   # B only",
              "python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --rerun"],
        expected=["SUCCESS · gate PASS / PASS_WITH_WARNINGS · recon difference 0",
                  "`rerun_extracted` 0 · `idempotent` true · no duplicate rows",
                  "watermark advances; fact_claim grows by the held changes"],
        source="17_Praktikum/M7_Workshop/LAB.md M7.11–M7.12 · msig_de/warehouse.py commit_watermark · "
               "step05_incremental_load.py --rerun")
    N["s7b"] = scenario_result(
        d, 7, "SAFE RERUN", "Scenario 7 — Result: held changes published once",
        tag="ACTUAL EVIDENCE", ref="scenario_B.json / scenario_D.json (reruns)",
        header=("Check", "B recovery  |  D1 safe rerun"),
        rows=[["Fix", "13 rows corrected  |  none"],
              ["Start point", "same low watermark  |  same"],
              ["Recon", "72 → 1 quar. → 71  |  83 → 1 → 82"],
              ["fact_claim", "17,641 → 17,673  |  17,820 → 17,862"],
              ["Duplicates", "rows = distinct claim_number"],
              ["Watermark", "→ 07-26 21:41  |  → 07-30 19:54"]],
        col_w=(1.8, 5.6),
        validate=["step20 B / D rerun checks", "rerun_extracted 0"],
        interpret=["Held data waits above the watermark", "ERROR rows never block"],
        takeaway="Same start point + atomic publish + guarded watermark = safe rerun.",
        source=ev + "scenario_B.json, scenario_D.json · WORKED_EXAMPLES.md B.4 (watermark_pending)")

    # ---- demo 2: scenario B live --------------------------------------------------------------------------------------
    N["demo2"] = demo_slide(
        d, "Demo 2 — Scenario 2 live: block, diagnose, recover", "DEMONSTRATION",
        objective="Show a gate FAIL holding a batch, then a safe recovery.",
        prerequisite="Steps 3 and 7 WRITE the lab DB (trainer) · no Airflow run",
        steps=[("1 · Open file", "VS CODE", "`simulator.py` → `dq_failure` (≈ 35 % corrupted)"),
               ("2 · Review logic", "VS CODE", "`quality.py` evaluate(): > 5 % and ≥ 5 rows → CRITICAL"),
               ("3 · Execute", "TERMINAL / CLI", "`step05 … --simulate 1 --inject-source dq_failure`"),
               ("4 · Inspect", "STREAMLIT UI", "F → Profiling & Data Quality · Incident & Review"),
               ("5 · Validate", "VS CODE", "`runs/<run_id>/gate.json` → decision FAIL"),
               ("6 · Interpret", "DISCUSS", "Why were valid rows held? What did the LLM miss?"),
               ("7 · Recover", "TERMINAL / CLI", "Scenario 7 commands → compare with prediction")],
        source="17_Praktikum/M7_Workshop/LAB.md M7.4–M7.12 · 04_Data_Engineering_Fundamentals/step05_incremental_load.py · "
               "13_Infrastructure/runtime/runs/",
        size=16)

    # ---- four module lenses (replaces baseline S11, S16, S17, S18) ---------------------------------------------------
    s = d.new_slide("Investigate: four module lenses on one run", "INVESTIGATE · MODULE LENS",
                    source="05_AI_Assisted_SQL/step06b_validate_sql_pairs.py · 09_Airflow_Orchestration/ · "
                           "13_Infrastructure/native/observability.sh · 10_AI_Governance_Security/"
                           "step19_execute_governance_checks.py")
    add_chip(s, 6.4, 0.2, WRITES, color="red", w=3.9, size=11)
    add_chip(s, 10.4, 0.2, "STARTS SERVICES · TRAINER", color="amber", w=2.3, size=10)
    add_table(s, X0, 1.35, CONTENT_W, [
        ["Lens", "Question", "Where to look", "Command"],
        ["M2 · SQL", "Grain right? Totals reconcile?", "marts SQL · reconciliation", "`step06b_validate_sql_pairs.py`"],
        ["Orchestration", "19 tasks in order? Retries?", "D → Pipeline · Airflow Graph", "`airflow.sh start` (Full)"],
        ["Observability", "Ran? Fresh? Act?", "pipeline_runs · alerts · Grafana", "`observability.sh start`"],
        ["M6 · Governance", "Controls verified, not listed?", "G → Governance & Audit", "`step19_…_checks.py`"],
    ], col_w=[2.2, 3.5, 3.4, 3.0], size=16, row_h=0.8)
    add_callout(s, "Never run the DAG and the Python runner together. Workshop ≠ compliance.", y=5.85, size=18)
    N["lens"] = s

    # ---- Streamlit map ------------------------------------------------------------------------------------------------
    s = d.new_slide("Streamlit pages for M7 — results, not the pipeline", "INVESTIGATE",
                    source="12_Application/app.py (SECTIONS) · 12_Application/views/12_scenarios.py · "
                           "16_Technical_Documentation/STREAMLIT_END_TO_END_TRACEABILITY.md")
    add_chip(s, 10.6, 0.2, "STREAMLIT UI", w=2.1, size=11)
    add_table(s, X0, 1.35, CONTENT_W, [
        ["Section → page (LAB page)", "What you read", "Use in M7"],
        ["D → Step 5–13 per Run ID", "one run, task by task", "Journey · 1–5"],
        ["D → Pipeline & Rekonsiliasi (4)", "runs, tasks, recon, watermarks", "M7.3, M7.7, M7.12"],
        ["D → Kontrol Skenario Aman (12)", "injections · WRITES", "Scenarios 2–5"],
        ["F → Profiling & Data Quality (6)", "rules, gate, quarantine", "M7.5 · Scenario 2"],
        ["F → Anomali & Baseline (7)", "batch metrics, detectors", "M7.6 · 3–4"],
        ["F → Incident & Human Review (9)", "diagnosis, review queue", "M7.9–M7.10 · 6"],
        ["H → Run ID Traceability", "all evidence of one run", "Demo 1 · M7.14"],
    ], col_w=[4.7, 4.4, 3.0], size=16, row_h=0.52)
    add_callout(s, "LAB.md still uses old page numbers (in brackets). UI hiding is not security.", y=5.9, h=0.6,
                size=18)
    N["app"] = s

    # ---- one knowledge check ------------------------------------------------------------------------------------------
    N["kc"] = knowledge_check_slide(d, "Knowledge check — journey and scenarios", "CHECK YOUR UNDERSTANDING", [
        "anomaly_inference runs before the gate. Why can a flagged batch still publish?",
        "Task quality_gate shows SUCCESS but the run is BLOCKED. Contradiction?",
        "Scenario 2 had 54 VALID claims. Why were they not published?",
        "Claim 18104 arrived 11 days late. Why was it not lost? Which reports change?",
        "Why is incremental_extract retried, but warehouse_publish never?",
        "After a safe rerun, which two numbers prove no duplicates and no loss?",
    ], note="Answers and discussion: M7_Trainer_Workshop_Guide.md (trainer only).")

    # ---- acceptance (replaces baseline S21) ---------------------------------------------------------------------------
    s = d.new_slide("Acceptance: never 'passed' without evidence", "DEMONSTRATE",
                    source="Deliverable: M7_Working_Prototype_Acceptance_Checklist.md · 17_Praktikum/M1_Fundamentals/LAB.md")
    areas = [("Functional", "runs end-to-end", "blue"), ("Data", "records accounted", "teal"),
             ("AI", "advisory, validated", "purple"), ("Operational", "failures visible", "navy"),
             ("Governance", "controls + gaps", "green")]
    w = (CONTENT_W - 4 * 0.15) / 5
    for i, (t, b, col) in enumerate(areas):
        add_card(s, X0 + i * (w + 0.15), 1.35, w, 1.5, t, b, accent=col, title_size=18, body_size=18)
    add_table(s, X0, 3.1, CONTENT_W, [
        ["ID", "Requirement", "Test", "Expected", "Status"],
        ["AC-REF", "rerun is idempotent", "step05 --rerun", "rerun_extracted 0", "Passed (reference)"],
    ], col_w=[1.4, 3.0, 2.6, 2.6, 2.5], size=16, row_h=0.5)
    add_text(s, X0, 4.35, CONTENT_W, 1.2, "Status: Passed · Failed · Partially passed · Not executed · Not applicable "
             "· Evidence unavailable", size=18, color="grey")
    add_callout(s, "No evidence, no 'Passed'. A workshop prototype is not production-ready.", y=5.85, size=18)
    N["accept"] = s

    # ---- hand-over (replaces baseline S22) -----------------------------------------------------------------------------
    s = d.new_slide("Hand-over for M8: six short evidence blocks", "DEMONSTRATE",
                    source="Deliverable: M7_Participant_Deliverable_Template.md · Project: 17_Praktikum/M7_Workshop/"
                           "latihan/m7_lembar_kerja_kelompok.md · M8_Participant_Final_Presentation_Template.pptx")
    blocks = [("O1 Solution", "problem · architecture"), ("O2 Execution", "commands · outputs"),
              ("O3 Scenarios", "expected vs actual"), ("O4 Governance", "controls · gaps"),
              ("O5 Demo", "flow · failure · AI"), ("O6 Lessons", "limits · next steps")]
    for i, (t, b) in enumerate(blocks):
        x = X0 + (i % 3) * 2.95
        y = 1.35 + (i // 3) * 1.75
        add_card(s, x, y, 2.8, 1.55, t, b, accent=["navy", "blue", "green", "purple", "teal", "amber"][i],
                 title_size=18, body_size=18)
    add_text(s, 9.55, 1.35, 3.15, 3.25, ["**M8 template**", "8 slides", "7–8 min per group"], size=20,
             color="white", fill="amber", align="c", anchor="m", rounded=True)
    add_text(s, X0, 4.95, CONTENT_W, 0.7, "Worksheet + `scenario_<X>.json` + 2–3 screenshots · check: "
             "`python 17_Praktikum/cek.py M7` (LAB M7.14)", size=18)
    add_callout(s, "Evidence, not new documentation.", y=5.85, size=20)
    N["hand"] = s

    # ---- troubleshooting (replaces baseline S23) ----------------------------------------------------------------------
    s = d.new_slide("When it breaks: diagnose safely, fall back honestly", "DEMONSTRATE",
                    source="17_Praktikum/M7_Workshop/LAB.md (Troubleshooting) · 16_Technical_Documentation/"
                           "troubleshooting.md · Deliverable: M7_Workshop_Troubleshooting_Guide.md")
    add_table(s, X0, 1.35, CONTENT_W, [
        ["Symptom", "Safe action"],
        ["connection refused (5432)", "start the PostgreSQL service"],
        ["prompt shows quote>", "Ctrl+C, paste the command again"],
        ["B is not BLOCKED", "repeat M7.4 B, or use step20 B"],
        ["rerun still BLOCKED", "run the M7.11 fix, then M7.12"],
        ["Refusing to commit watermark", "fix publish / recon, start a new run"],
        ["LLM always FALLBACK", "continue with labelled OFFLINE_MOCK"],
    ], col_w=[5.0, 7.1], size=16, row_h=0.55)
    add_callout(s, "Retry once, then call a facilitator. Fallbacks are labelled RECORDED.", y=5.85, size=18)
    N["trouble"] = s

    # ---- takeaways + next (replaces baseline S24) ---------------------------------------------------------------------
    s = d.new_slide("What you proved today — and what M8 will ask", "DEMONSTRATE",
                    source="Next: M8_Participant_Final_Presentation_Template.pptx")
    add_text(s, X0, 1.4, 7.4, 4.2, [
        "One claim, 19 tasks, one run_id",
        "Gate FAIL holds a batch; nothing half-published",
        "Anomalies and AI advise — humans decide",
        "Safe rerun: same start point, guarded watermark",
        "Evidence beats opinion",
    ], size=22, bullets=True, para_space=10)
    add_text(s, 8.3, 1.4, 4.4, 4.2, ["**Next · M8 (14.45)**", "problem · solution", "architecture · AI",
                                     "demo · test evidence", "governance · limits"], size=20, color="white",
             fill="amber", align="c", anchor="m", rounded=True)
    add_callout(s, "Move your evidence into the M8 template during the break.", y=5.85, size=20)
    N["take"] = s

    for sl in N.values():
        add_slide_number(sl, S[2])

    # ---- delete superseded / dense baseline slides (AFTER all new slides: python-pptx names new slide parts by
    # slide count, so deleting first causes duplicate part names — msig_deck.Deck.delete limitation) --------------
    for k in range(2, 25):
        d.delete(S[k])

    # ---- final order -----------------------------------------------------------------------------------------------
    order = [S[1], N["why"], N["obj"], N["recap"], N["jov"], N["j1"], N["j2"], N["j3"], N["code"], N["demo1"],
             N["ctx"], N["road"], N["matrix"],
             N["s1a"], N["s1b"], N["s2a"], N["s2b"], N["s3a"], N["s3b"], N["s4a"], N["s4b"],
             N["s5a"], N["s5b"], N["s6a"], N["s6b"], N["s7a"], N["s7b"], N["demo2"],
             N["lens"], N["app"], N["kc"], N["accept"], N["hand"], N["trouble"], N["take"], S[25]]
    assert len(order) == len(d.slides) == 36, (len(order), len(d.slides))
    for i, sl in enumerate(order):
        d.move(sl, i)

    for sl in d.slides:
        typo_pass(sl)

    from notes_M7 import FINAL  # noqa: E402  (Indonesian speaker notes, keyed by final slide number)
    for i, sl in enumerate(d.slides, 1):
        set_notes(sl, FINAL[i])
    return d.save(OUT)


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    p = build()
    from pptx import Presentation
    prs = Presentation(str(p))
    for i, sl in enumerate(prs.slides, 1):
        print(f"{i:2d} {slide_title(sl)}")
    print("saved", p)

    # ---- Indonesian deck (ADDENDUM): same layout/numbering, slide text from build/id_translations.json ----------
    sys.path.insert(0, str(HERE.parents[1] / "18_Presentation_Tools"))
    from translate_deck import build_id  # noqa: E402
    EN_PATH, BUILD_DIR = p, HERE
    ID_PATH = OUT.with_name(OUT.stem + "_ID.pptx")
    build_id(EN_PATH, BUILD_DIR / "id_translations.json", ID_PATH)
    print("saved", ID_PATH)
