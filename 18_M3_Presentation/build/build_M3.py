"""build_M3.py — membangun ulang deck M3 dari baseline (idempotent).

Input : 18_M3_Presentation/build/baseline/M3_Data_Quality_and_Anomaly_Detection_MSIG.pptx (TIDAK diubah)
        18_M3_Presentation/build/data/m3_chart_data.json (snapshot read-only dari extract_m3_data.py)
Output: 18_M3_Presentation/M3_Data_Quality_and_Anomaly_Detection_MSIG.pptx

Pemakaian (repo root, python3 sistem dengan python-pptx 1.0.2):
    python3 18_M3_Presentation/build/build_M3.py

Semua perubahan slide ada di file ini: koreksi angka slide lama (evidence terbaru skenario A/B/C, model ACTIVE
v20261202064039), penggantian data chart native, speaker notes Bahasa Indonesia, dan slide baru (perbedaan lima
kontrol, anatomi rule, CLM_LATE_REPORTING, eskalasi, contoh B/C, split training, tanda skor, threshold kuantil,
kinerja model, decide_gate, demo, knowledge check). Kunci jawaban knowledge check TIDAK ada di deck/notes —
lihat M3_Trainer_Teaching_Guide.md.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "18_Presentation_Tools"))

from pptx.chart.data import CategoryChartData, XyChartData  # noqa: E402
from pptx.util import Pt  # noqa: E402

from msig_deck import (X0, CONTENT_W, Deck, add_callout, add_card, add_chip, add_code, add_flow, add_legend,  # noqa: E402
                       add_node, add_table, add_text, add_arrow, connect, demo_slide, knowledge_check_slide, rgb,
                       replace_in_slide, set_notes, slide_title)

BASE = HERE / "baseline" / "M3_Data_Quality_and_Anomaly_Detection_MSIG.pptx"
OUT = ROOT / "18_M3_Presentation" / "M3_Data_Quality_and_Anomaly_Detection_MSIG.pptx"
DATA = json.loads((HERE / "data" / "m3_chart_data.json").read_text())
KC_NOTE = "Answers and discussion: M3_Trainer_Teaching_Guide.md §9 (trainer only)."


# ----------------------------------------------------------------------------------------------- helpers lokal
def rep(slide, old, new, n=1):
    """replace_in_slide yang gagal keras bila jumlah paragraf yang cocok ≠ n (baseline berubah → build berhenti)."""
    return replace_in_slide(slide, old, new, count_required=n)


def set_title(slide, text):
    """Ganti judul placeholder dengan mempertahankan format run pertama."""
    for ph in slide.placeholders:
        if ph.placeholder_format.type in (1, 3):
            p = ph.text_frame.paragraphs[0]
            p.runs[0].text = text
            for r in p.runs[1:]:
                r._r.getparent().remove(r._r)
            return
    raise ValueError("slide tanpa judul")


def chart_of(slide):
    """Chart native pertama di slide."""
    return next(sh.chart for sh in slide.shapes if sh.has_chart)


def set_chart_title(chart, text):
    """Ganti teks judul chart, pertahankan format run pertama."""
    p = chart.chart_title.text_frame.paragraphs[0]
    p.runs[0].text = text
    for r in p.runs[1:]:
        r._r.getparent().remove(r._r)


def append_notes(slide, extra):
    """Tambahkan baris PEMBUKA/TANYAKAN/MISKONSEPSI ke notes lama (notes lama tetap dipakai)."""
    tf = slide.notes_slide.notes_text_frame
    tf.text = tf.text.rstrip() + "\n\n" + extra.strip()


def notes_replace(slide, old, new):
    """Ganti potongan teks di speaker notes; gagal keras bila potongan tidak ada."""
    tf = slide.notes_slide.notes_text_frame
    assert old in tf.text, f"notes '{slide_title(slide)[:40]}': '{old[:40]}' tidak ditemukan"
    tf.text = tf.text.replace(old, new)


def tag(slide, label, x=10.55, y=0.2, w=2.15):
    """Chip evidence/konteks di pojok kanan atas (sejajar label section)."""
    return add_chip(slide, x, y, label, w=w, size=11)


def reorder(deck, ordered):
    """Susun ulang seluruh deck mengikuti list objek slide `ordered` (harus memuat semua slide)."""
    lst = deck.prs.slides._sldIdLst
    by_part = {deck.prs.slides.part.related_part(el.get(
        "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")): el for el in lst}
    els = [by_part[s.part] for s in ordered]
    assert len(els) == len(lst), f"reorder: {len(els)} ≠ {len(lst)}"
    for el in list(lst):
        lst.remove(el)
    for el in els:
        lst.append(el)


def add_slide_numbers(src, slides):
    """new_slide() (msig_deck) tidak menambah placeholder nomor slide → salin dari slide baseline."""
    import copy
    ph = next(sh for sh in src.shapes if sh.is_placeholder and sh.placeholder_format.type == 13)
    for sl in slides:
        if not any(sh.is_placeholder and sh.placeholder_format.type == 13 for sh in sl.shapes):
            sl.shapes._spTree.append(copy.deepcopy(ph._element))


# Menit per slide pada jalur 90 menit (urutan deck final, 58 slide; total = 90). Ditulis ke baris DURASI notes.
DUR_90 = [0.5, 1.5, 1, 2, 1, 1, 1, 0.5, 1.5, 2, 1.5, 2, 1, 1.5, 1, 1, 1, 1.5, 1.5, 2.5, 1, 2, 1.5, 0, 2, 1.5, 1.5, 2,
          1, 2, 1, 1.5, 1.5, 1, 0.5, 1, 1, 1.5, 1.5, 1.5, 1, 0, 1, 2, 1, 1.5, 1, 2, 1.5, 1.5, 1, 0, 0, 0, 20, 1, 2.5, 0]
OPTIONAL = {24, 42, 58}
DEMOS = {52, 53, 54}


def set_durations(deck):
    """Selaraskan baris DURASI di notes dengan rencana 90 menit (lihat M3_Trainer_Teaching_Guide.md §3)."""
    import re
    assert len(DUR_90) == len(deck.slides) and abs(sum(DUR_90) - 90) < 1e-9, (len(DUR_90), sum(DUR_90))
    for i, sl in enumerate(deck.slides, 1):
        m = DUR_90[i - 1]
        txt = f"{m:g}".replace(".", ",") + " menit"
        if i in OPTIONAL:
            txt = "0 menit (opsional; ±1,5 menit hanya jika waktu tersisa)"
        elif i in DEMOS:
            txt = "0 menit tambahan — dijalankan di dalam slot praktik 20 menit (slide 55), ±3 menit"
        tf = sl.notes_slide.notes_text_frame
        body = tf.text
        new = re.sub(r"DURASI:[^\n]*", "DURASI: " + txt, body) if "DURASI:" in body else body.rstrip() + "\nDURASI: " + txt
        tf.text = new


SRC_BM = "monitoring.batch_metrics + ACTIVE model v20261202064039, recomputed read-only (build/extract_m3_data.py)"


# ============================================================================================ build
def build() -> Path:
    deck = Deck(BASE)
    old = {i + 1: s for i, s in enumerate(deck.slides)}   # nomor slide baseline → objek slide
    new = {}

    fix_old_slides(old)
    new.update(intro_slides(deck))
    new.update(control_slides(deck))
    new.update(rule_slides(deck))
    new.update(anomaly_slides(deck))
    new.update(gate_and_demo_slides(deck))

    order = [old[1], old[2], new["objectives"], old[3], old[4], old[5], old[6], old[7], old[8],
             new["five"], new["one_batch"], old[9],
             old[10], old[11], old[12], old[13], old[14],
             old[15], new["rule_code"], new["rule_sample"], old[16], new["late"], old[17], old[18], old[19],
             new["escalation"], new["example_b"], new["kc1"],
             old[20], old[21], old[22], old[23], new["z_vs_robust"], old[24], old[25], old[26], new["split"],
             old[27], new["sign"], new["quantile"], old[28], old[29], old[30], new["example_c"], old[31],
             new["performance"], old[32], new["kc2"],
             new["gate_code"], old[33], old[34], new["demo1"], new["demo2"], new["demo3"],
             old[35], old[36], old[37], old[38]]
    add_slide_numbers(old[2], new.values())
    reorder(deck, order)
    set_durations(deck)
    return deck.save(OUT)


# ============================================================================================ slide lama
def fix_old_slides(o):
    """Koreksi slide baseline: angka basi → evidence terbaru, data chart, notes, chip konteks."""
    # --- slide 7 (levels)
    rep(o[7], "116 vs baseline 22", "116 vs same-weekday baseline 36")
    notes_replace(o[7], "TUJUAN:", "TUJUAN:")  # sanity: notes ada
    # --- slide 11 (statistics)
    rep(o[11], "IDR 132.5 m vs 9.0 m", "IDR 134.3 m vs 9.1 m")
    rep(o[11], "Daily claim arrivals: mean 31.7 · median 32 · SD 13.6 · Q1 23.25 · Q3 39 · max 124",
        "Daily claim arrivals (581 days): mean 31.9 · median 32 · SD 14.0 · Q1 24 · Q3 39 · max 124")
    rep(o[11], "outputs/anomaly/anomaly_training_scores.csv", "monitoring.batch_metrics (read-only, 2026-12-13)")
    notes_replace(o[11], "≈ Rp132,5 juta", "≈ Rp134,3 juta")
    notes_replace(o[11], "≈ Rp9,0 juta", "≈ Rp9,1 juta")
    # --- slide 20 (anomaly types)
    rep(o[20], "4 Jul: 116 claims arrive; baseline 22 (scenario C)",
        "27 Jul: 116 claims arrive; same-weekday baseline 36 (scenario C)")
    # --- slide 21 (baselines chart)
    cb = DATA["chart_baseline"]
    ch = chart_of(o[21])
    cd = CategoryChartData()
    cd.categories = cb["cats"]
    cd.add_series("Daily claim arrivals", cb["count"])
    cd.add_series("28-day moving average (past days)", cb["ma"])
    cd.add_series("Upper range: MA + 3 SD", cb["upper"])
    cd.add_series("Same-weekday median (4 weeks)", cb["seasonal"])
    ch.replace_data(cd)
    set_chart_title(ch, "Actual synthetic batch metrics, 8 Jun – 4 Aug 2026")
    rep(o[21], "▲ Spike 4 Jul: 116 (same-weekday baseline 22)   ▼ Drop 5 Jul: 0 (baseline 17)",
        "▲ Spike 27 Jul: 116 (same-weekday baseline 36)   ▼ Drop 28 Jul: 0 (baseline 34.5)")
    rep(o[21], "outputs/anomaly/anomaly_training_scores.csv (latest V1 training output)", SRC_BM)
    set_notes(o[21], NOTES_OLD[21])
    # --- slide 22 (z-score): hapus bocoran solusi M3.4 dari notes
    notes_replace(o[22], "menjadi shift(1).rolling(window) dan mengganti std 0 dengan NaN",
                  "sehingga baseline hanya memakai hari-hari sebelumnya (ikuti hint di LAB.md; solusi hanya di "
                  "panduan trainer)")
    # --- slide 23 (robust worked example) → batch 27/28 Jul 2026 (scenario_C.json)
    rep(o[23], "Q1 23.25", "Q1 24")
    rep(o[23], "fence 62.6", "fence 61.5")
    rep(o[23], "All 554 daily counts (global view, for illustration): IQR = 15.75 · upper fence = Q3 + 1.5·IQR = 62.6.",
        "All 581 daily counts (global view, for illustration): IQR = 15 · upper fence = Q3 + 1.5·IQR = 61.5.")
    rep(o[23], "4 Jul 2026 · volume spike", "27 Jul 2026 · volume spike")
    rep(o[23], "x = 116, baseline = 22, MAD = 1.5", "x = 116, baseline = 36, MAD = 2.5")
    rep(o[23], "1.4826 × 1.5 = 2.22 < √22 = 4.69 → scale 4.69", "1.4826 × 2.5 = 3.71 < √36 = 6.00 → scale 6.00")
    rep(o[23], "(116 − 22) / 4.69 = 20.04", "(116 − 36) / 6.00 = 13.33")
    rep(o[23], "5 Jul 2026 · missing batch", "28 Jul 2026 · missing batch")
    rep(o[23], "x = 0, baseline = 17, MAD = 2.5", "x = 0, baseline = 34.5, MAD = 3.0")
    rep(o[23], "1.4826 × 2.5 = 3.71 < √17 = 4.12 → scale 4.12", "1.4826 × 3.0 = 4.45 < √34.5 = 5.87 → scale 5.87")
    rep(o[23], "(0 − 17) / 4.12 = −4.12", "(0 − 34.5) / 5.87 = −5.87")
    set_notes(o[23], NOTES_OLD[23])
    # --- slide 24 (scatter)
    sc = DATA["scatter"]
    ch = chart_of(o[24])
    xy = XyChartData()
    s1, s2 = xy.add_series("Not flagged by Isolation Forest"), xy.add_series("Flagged by Isolation Forest")
    for x, y, f in zip(sc["x"], sc["y"], sc["flag"]):
        (s2 if f else s1).add_data_point(x, y)
    ch.replace_data(xy)
    ch.category_axis.minimum_scale = -4.0   # titik 28 Jul (log_count_ratio −3.57) tidak terpotong
    set_chart_title(ch, f"Actual: {DATA['days_scored']} daily batches, two of six model features")
    rep(o[24], "outputs/anomaly/anomaly_training_scores.csv", SRC_BM)
    append_notes(o[24], "CATATAN DATA: scatter dihitung ulang read-only pada 2026-12-13 dengan model ACTIVE "
                 f"v20261202064039 ({DATA['days_scored']} hari setelah warm-up; {DATA['if_flagged']} hari ditandai IF).")
    # --- slide 26 (features table)
    rep(o[26], "2026-07-04", "2026-07-27")
    rep(o[26], "1.627", "1.151")
    rep(o[26], "1.081", "0.408")
    rep(o[26], "2026-07-05", "2026-07-28")
    rep(o[26], "−2.890", "−3.570")
    rep(o[26], "Actual rows from outputs/anomaly/anomaly_training_scores.csv (rates rounded).",
        "Actual rows: build_features() on monitoring.batch_metrics, read-only (rates rounded).")
    rep(o[26], "~17k claims → 554 daily rows", "~18.6k claims → 581 daily rows")
    rep(o[26], "outputs/anomaly/anomaly_training_scores.csv", "monitoring.batch_metrics (read-only)")
    notes_replace(o[26], "~554 hari", "~581 hari (567 setelah warm-up)")
    # --- slide 28 (score distribution) → model ACTIVE
    set_title(o[28], "Actual IF scores: most days are negative; threshold 0.0475")
    h = DATA["hist"]
    ch = chart_of(o[28])
    cd = CategoryChartData()
    cd.categories = [f"{e:+.2f}" if e else "0.00" for e in h["edges"]]
    cd.add_series("days", h["days"])
    ch.replace_data(cd)
    ser = ch.plots[0].series[0]
    for i, e in enumerate(h["edges"]):
        pt = ser.points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = rgb("red" if e >= 0.06 else ("amber" if e >= 0.04 else "8FA3B8"))
    set_chart_title(ch, f"Actual scores, {DATA['days_scored']} daily batches (ACTIVE v20261202064039)")
    rep(o[28], "Threshold 0.0485 = 95th percentile of training scores → 25 of 554 days flagged",
        f"Threshold 0.0475 = 95th percentile of training scores → {DATA['if_flagged']} of "
        f"{DATA['days_scored']} days flagged")
    rep(o[28], "Evidence run v20261202064039: threshold 0.0475. Retraining after new days → 0.0485. "
               "Thresholds belong to a model version.",
        "The threshold is frozen in the artefact. Re-scoring the 410 training days on today's batch_metrics "
        "gives q0.95 = 0.0440, not 0.0475: a threshold belongs to one model version and data snapshot.")
    rep(o[28], "outputs/anomaly/anomaly_training_scores.csv", "15_Execution_Evidence/06_dq_anomaly/step11_train_anomaly.json; "
        "batch_metrics re-scored read-only")
    set_notes(o[28], NOTES_OLD[28])
    # --- slide 31 (evaluation)
    rep(o[31], "Scenario C: spike 116 vs 22 and missing batch 0 vs 17 caught by robust_seasonal, not by IF.",
        "Scenario C: the 27 Jul spike (116 vs 36) was caught by robust_seasonal only; the 28 Jul missing batch "
        "(0 vs 34.5) by both.")
    notes_replace(o[31], "Di skenario C, spike 116 vs baseline 22 dan missing batch 0 vs 17 ditangkap robust seasonal "
                         "(skor 20,04 dan 4,12) tetapi tidak oleh IF.",
                  "Di skenario C (evidence 11 Des 2026), spike 27 Juli 116 vs baseline 36 ditangkap robust seasonal "
                  "(13,33) tetapi tidak oleh IF (−0,052 < 0,0475); missing batch 28 Juli (0 vs 34,5) ditangkap "
                  "keduanya (robust 5,87; IF 0,061).")
    # --- slide 32 (calibration chart)
    q = DATA["quantiles_rescored"]
    ch = chart_of(o[32])
    cd = CategoryChartData()
    cd.categories = [f"q0.90 → {q['0.9'][0]:.4f}", f"q0.95 → {q['0.95'][0]:.4f}", f"q0.99 → {q['0.99'][0]:.4f}"]
    cd.add_series(f"days flagged (of {DATA['days_scored']})", [q["0.9"][1], q["0.95"][1], q["0.99"][1]])
    ch.replace_data(cd)
    set_chart_title(ch, "Alerts per threshold (training-score quantile, re-scored today)")
    rep(o[32], "outputs/anomaly/anomaly_training_scores.csv", SRC_BM)
    set_notes(o[32], NOTES_OLD[32])
    # --- slide 34 (integrated scenarios) → evidence 11 Dec 2026
    rep(o[34], "A · Normal batch (3 Jul)", "A · Normal batch (25 Jul)")
    rep(o[34], "Input: 87 claims extracted · 1 quarantined · 86 published",
        "Input: 87 claims extracted · 0 quarantined · 87 published")
    rep(o[34], "Detection: rules pass; no anomaly", "Detection: rules pass; nothing quarantined")
    rep(o[34], "B · Deterministic failure (9 Jul)", "B · Deterministic failure (26 Jul)")
    rep(o[34], "Input: 35% claims injected negative / invalid status",
        "Input: ~35% of new claims injected negative + invalid status")
    rep(o[34], "C · Anomaly, rules pass (4–5 Jul)", "C · Anomaly, rules pass (27–28 Jul)")
    rep(o[34], "Input: spike 116 vs 22 · missing batch 0 vs 17", "Input: spike 116 vs 36 · missing batch 0 vs 34.5")
    rep(o[34], "Detection: robust_seasonal 20.04 / 4.12 flagged; IF not flagged",
        "Detection: robust 13.33 / 5.87 flagged; IF flags 28 Jul only")
    set_notes(o[34], NOTES_OLD[34])
    # --- slide 35 (guided practice): demo-nummer selaras dengan slide demo baru + chip konteks
    rep(o[35], "Demo 1 · profiling", "Demo 1a · profiling")
    rep(o[35], "Demo 2 · rules + gate", "Demo 1b · rules + gate")
    rep(o[35], "Demo 3–5 · statistics + IF", "Demo 2 · statistics + IF")
    rep(o[35], "scenario B evidence (Demo 6)", "scenario B evidence (Demo 3)")
    chips = ["TERMINAL / CLI", "TERMINAL / CLI", "VS CODE", "TERMINAL / CLI", "TERMINAL / CLI"]
    rows = [sh for sh in o[35].shapes if sh.has_text_frame and abs(sh.left / 914400 - 6.1) < 0.01]
    for sh, chip in zip(sorted(rows, key=lambda s: s.top), chips):
        sh.width = int(5.15 * 914400)
        add_chip(o[35], 11.35, sh.top / 914400 + 0.21, chip, w=1.35, size=10)
    set_notes(o[35], NOTES_OLD[35])
    # --- slide 37 (summary): jawaban knowledge check dipindah ke panduan trainer
    set_notes(o[37], NOTES_OLD[37])
    # --- tambahan PEMBUKA / TANYAKAN / MISKONSEPSI untuk notes lama yang tetap dipakai
    for k, extra in NOTES_EXTRA.items():
        append_notes(o[k], extra)


# ============================================================================================ slide baru
def intro_slides(deck):
    """Slide tujuan pembelajaran + posisi M3 di pipeline (Input → Process → Output)."""
    s = deck.new_slide("What you will be able to do after M3", "Introduction · Learning objectives",
                       source="17_Praktikum/M3_Data_Quality_Anomaly/LAB.md §2; msig_de/pipeline.py (MAIN_TASKS)")
    objs = ["**1** Tell apart schema validation, profiling, DQ validation, anomaly detection and the quality gate.",
            "**2** Read a rule result: Rule ID, severity, action, rule fired, quarantine, escalation, gate decision.",
            "**3** Explain how a daily batch is scored (robust seasonal, Isolation Forest) and why a flag ≠ rejection.",
            "**4** Read model scores, thresholds and evaluation results honestly (score ≠ probability).",
            "**5** Add a governed rule (Lab M3.3) and verify it with `python 17_Praktikum/cek.py M3`."]
    add_text(s, X0, 1.3, CONTENT_W, 2.75, objs, size=19, para_space=7)
    add_text(s, X0, 4.05, 6, 0.32, "Where M3 sits inside every pipeline run (M1 → M3 → M4)", size=14, bold=True,
             color="grey")
    add_flow(s, [("database", "staging.stg_claims", "after M1 transform"),
                 ("script", "Profile · GX · rules", "step08 · GX · quality"),
                 ("model", "Batch metrics + anomaly", "anomaly*.py"),
                 ("script", "Quality gate", "decide_gate()"),
                 ("database", "warehouse or quarantine", "publish · hold")],
             y=4.42, h=1.3, size=14, sub_size=11)
    add_legend(s, ["database", "script", "model"], y=6.0)
    set_notes(s, """TUJUAN: Peserta tahu lima kemampuan yang diharapkan setelah M3 dan posisi M3 di pipeline.
PEMBUKA: "M1 memindahkan data, M2 memastikan query benar. Sekarang pertanyaannya: apakah data yang kita pindahkan layak dipercaya?"
KONSEP: Bacakan lima tujuan secara singkat. Tekankan tujuan 1 (lima kontrol yang sering tertukar) dan 3 (anomali memicu review, bukan penolakan) — dua miskonsepsi paling umum.
CARA MEMBACA VISUAL: Alur bawah = task yang berjalan di SETIAP run pipeline: staging.stg_claims (database, hasil transform M1) → profil + Great Expectations + custom rules (script) → metrik batch + skor anomali (model) → quality gate (script) → warehouse atau quarantine (database). Bentuk node mengikuti legenda yang sama di semua modul.
TANYAKAN KE PESERTA: "Dari lima kotak ini, mana yang menurut Anda boleh menghentikan publikasi?" (jawaban dibahas di slide 10 dan 49).
MISKONSEPSI: "Profiling dan anomaly detection ikut memblok data" — tidak; hanya gate (berdasarkan rule) yang memutuskan.
TRANSISI: Mulai dari risiko bisnis: kenapa pipeline hijau belum tentu data benar.
DURASI: 1 menit""")
    return {"objectives": s}


def control_slides(deck):
    """Dua slide perbedaan lima kontrol: tabel konsep + satu batch nyata (skenario B) melewati kelimanya."""
    s = deck.new_slide("Five controls that are often confused", "B. Data quality fundamentals",
                       source="msig_de/schema_validation.py; step08_profile_data.py; msig_de/quality.py; msig_de/gx_suite.py; "
                              "msig_de/anomaly_model.py; LAB.md M3 §3.1")
    rows = [["Control", "Question it answers", "Project implementation", "Output", "On failure"],
            ["**Schema validation**", "Does the batch have the contracted columns and types?",
             "schema_validation.py (task schema_validation)", "pass / drift report",
             "missing column → run stops; extra column → WARNING"],
            ["**Profiling**", "What does the data look like?", "step08_profile_data.py (YData)", "HTML report, alerts",
             "nothing — informs humans only"],
            ["**DQ validation**", "Is each row (and the batch) acceptable?", "quality.py 33 rules + gx_suite.py 22",
             "monitoring.dq_results", "QUARANTINE · DEDUP · FLAG · RECORD"],
            ["**Anomaly detection**", "Is today's batch unusual vs history?", "anomaly.py · anomaly_model.py",
             "monitoring.anomaly_results", "PENDING_REVIEW + alert, never blocks"],
            ["**Quality gate**", "May this batch be published?", "quality.decide_gate()",
             "PASS · PASS_WITH_WARNINGS · FAIL", "FAIL → run BLOCKED, watermark not committed"]]
    add_table(s, X0, 1.32, CONTENT_W, rows, col_w=[2.05, 2.75, 2.75, 2.15, 2.4], size=15, header_size=16, row_h=0.66)
    add_callout(s, "Profiling observes · rules decide rows · anomalies trigger review · the gate decides the batch",
                y=5.92, h=0.6, size=19)
    set_notes(s, """TUJUAN: Peserta bisa membedakan lima kontrol yang paling sering tertukar.
PEMBUKA: "Lima kata ini sering dipakai bergantian di rapat: schema check, profiling, validation, anomaly, gate. Di proyek ini masing-masing punya tugas, file, output, dan konsekuensi berbeda."
KONSEP (baca per baris, kolom 'On failure' paling penting):
- Schema validation: membandingkan kolom/tipe landing dengan data contract (msig_de/contracts.py). Kolom hilang atau tipe salah = breaking → task gagal dan run berhenti. Kolom tambahan = WARNING.
- Profiling: deskripsi untuk manusia (YData). Tidak ada keputusan; alert YData bukan pelanggaran rule.
- DQ validation: 33 custom rule per baris + 22 expectation GX per batch. Hasil di monitoring.dq_results; baris yang gagal diberi action.
- Anomaly detection: menilai perilaku satu HARI kedatangan dibanding histori. Hasil di monitoring.anomaly_results dengan review_status PENDING_REVIEW. Tidak pernah memblok.
- Quality gate: satu keputusan per batch dari hasil rule (custom + GX).
CONTOH: Klaim bernilai negatif → DQ validation (CLM_AMOUNT_POSITIVE). Hari dengan 0 klaim → anomaly detection. Kolom claim_type hilang dari file → schema validation.
TANYAKAN KE PESERTA: "Klaim meninggal sebesar sum assured, sangat besar. Kontrol mana yang bereaksi?" (profiling melihatnya sebagai outlier; rule tidak gagal bila ≤ 5× sum assured; anomaly mungkin menaikkan median harian).
MISKONSEPSI: "Kalau GX success, berarti tidak ada baris buruk" — GX memakai toleransi mostly; baris buruk tetap dikarantina oleh custom rule.
TRANSISI: Lihat satu batch nyata melewati kelimanya.
DURASI: 2 menit""")

    b = deck.new_slide("One real batch through the five controls (scenario B)", "B. Data quality fundamentals",
                       source="15_Execution_Evidence/11_scenarios/scenario_B.json; 16_Technical_Documentation/WORKED_EXAMPLES.md "
                              "Example B (run inc_20261211T072342_b14c06)")
    tag(b, "ACTUAL EVIDENCE")
    nodes = add_flow(b, [("script", "schema_validation", "task 4"), ("script", "profile", "task 7"),
                         ("script", "great_expectations", "task 8"), ("model", "anomaly_inference", "task 10"),
                         ("script", "quality_gate", "evaluate() + decide_gate()")],
                     y=1.4, h=1.05, size=12, sub_size=11, gap=0.4)
    said = [("Columns match the contract → continue", "green"),
            ("Observations only — no decision", "grey"),
            ("2 GX checks: 13 of 72 unexpected → CRITICAL", "amber"),
            ("Abnormal batch alert (WARNING) → review only", "purple"),
            ("2 custom rules 13/72 = 18% → CRITICAL → FAIL", "red")]
    for nd, (txt, col) in zip(nodes, said):
        x, w = nd.left / 914400, nd.width / 914400
        add_text(b, x, 2.65, w, 1.55, txt, size=15, fill="light", line=col, anchor="m", align="c", inset=0.08)
    add_text(b, X0, 4.4, CONTENT_W, 1.3,
             ["**Result:** run BLOCKED · 27 rows in staging.quarantine (14 unique claims) + 1 batch-hold row "
              "QUALITY_GATE_FAIL · watermark **not** committed → the recovery run re-extracted the same changes.",
              "Example record: claim 18145, claimed_amount −250,774,000, claim_status RECEIVED → QUARANTINED."],
             size=16, fill="lt_grey", rounded=True, inset=0.12)
    add_callout(b, "Only the rule results (custom + GX) decided the outcome; the anomaly alert did not.", y=5.88, h=0.6,
                size=18)
    set_notes(b, """TUJUAN: Melihat lima kontrol bekerja pada satu batch nyata, dalam urutan task pipeline yang sebenarnya.
PEMBUKA: "Ini batch skenario B, 26 Juli 2026 (simulasi): sistem upstream mengirim klaim dengan nilai negatif dan status di luar domain."
KONSEP: Baca kiri ke kanan sesuai urutan task di msig_de/pipeline.py: schema_validation (task ke-4) lolos; profile (task ke-7) hanya membuat ringkasan; great_expectations (task ke-8) menemukan 13 dari 72 nilai tak terduga pada claimed_amount dan claim_status (expectation CRITICAL, mostly 0.95 → gagal); anomaly_inference (task ke-10) menulis alert WARNING abnormal_batch_detected; quality_gate menjalankan custom rules (evaluate) lalu decide_gate. Custom rule CLM_AMOUNT_POSITIVE dan CLM_STATUS_VALID gagal 13/72 = 18,06% > 5% → naik dari ERROR ke CRITICAL → FAIL.
HASIL: run BLOCKED; 27 baris quarantine (satu baris per kombinasi record × rule; 14 klaim unik); satu baris penahan batch QUALITY_GATE_FAIL; watermark tidak di-commit sehingga run recovery mengekstrak ulang perubahan yang sama dan SUCCESS setelah upstream diperbaiki.
SUMBER: scenario_B.json (gate, critical_rules 4, quarantined_records 27) dan WORKED_EXAMPLES.md Example B langkah 3–15.
TANYAKAN KE PESERTA: "Seandainya alert anomali tidak muncul, apakah keputusan gate berubah?" (tidak — gate hanya membaca dq_results).
MISKONSEPSI: "Baris yang valid di batch ini tetap terbit" — tidak; gate FAIL menahan seluruh batch, termasuk 54 baris VALID.
TRANSISI: Di mana saja kontrol ini ditempatkan sepanjang pipeline M1? Empat checkpoint.
DURASI: 2 menit""")
    return {"five": s, "one_batch": b}


def rule_slides(deck):
    """Anatomi rule (kode + sample data), CLM_LATE_REPORTING, eskalasi, contoh B, knowledge check 1."""
    out = {}
    # --- anatomy: code
    s = deck.new_slide("Anatomy of a rule in msig_de/quality.py", "E. Rule-based validation",
                       source="msig_de/quality.py (class Rule, RULES, evaluate)")
    add_chip(s, 10.55, 0.2, "VS CODE", w=2.15, size=11)
    code = """@dataclass
class Rule:
    rule_id: str       # stable ID
    table: str         # e.g. "claims"
    severity: str      # INFO … CRITICAL
    action: str        # QUARANTINE|DEDUP|FLAG|RECORD
    description: str   # → quarantine.reason
    check: Callable    # True = row FAILS

RULES = [ ...
  Rule("CLM_AMOUNT_POSITIVE", "claims", "ERROR",
       "QUARANTINE", "claimed_amount > 0",
       lambda d, r: d["claimed_amount"].isna()
                    | (d["claimed_amount"] <= 0)),"""
    add_code(s, X0, 1.3, 7.7, 5.2, code, highlight=[3, 5, 6, 8, 11, 12, 13, 14],
             header="msig_de/quality.py · class Rule / RULES")
    cards = [("Rule ID", "Stable name in dq_results, quarantine and _dq_issues.", "navy"),
             ("Severity", "INFO · WARNING · ERROR · CRITICAL. ERROR may escalate.", "amber"),
             ("Action", "Failing row: QUARANTINE · DEDUP · FLAG · RECORD.", "teal"),
             ("check(d, r)", "d = run rows, r = reference sets. **True = row FAILS** (rule fired).", "purple")]
    for i, (t, body, col) in enumerate(cards):
        add_card(s, 8.5, 1.3 + i * 1.3, 4.2, 1.2, t, body, accent=col, title_size=16, body_size=15)
    set_notes(s, """TUJUAN: Peserta bisa membaca satu definisi rule dan tahu arti setiap field.
PEMBUKA: "Setiap rule di proyek adalah satu objek Rule dengan enam field. Kalau Anda bisa membaca satu, Anda bisa membaca 33."
CARA MEMBACA KODE (bertahap): (1) baris 'rule_id' = nama stabil, muncul di monitoring.dq_results, staging.quarantine, dan kolom _dq_issues di staging; (2) 'severity' = seberapa serius, menentukan konsekuensi; (3) 'action' = apa yang terjadi pada baris yang gagal; (4) 'check' = fungsi yang mengembalikan Series boolean, True pada baris yang GAGAL. Lalu tunjuk contoh CLM_AMOUNT_POSITIVE: tabel claims, ERROR, QUARANTINE, gagal bila claimed_amount kosong atau ≤ 0.
ISTILAH: 'Rule fired' = check() bernilai True untuk sebuah baris; rule_id ditambahkan ke _dq_issues baris itu. Argumen d = DataFrame staging tabel tersebut untuk run ini; r = reference set dari warehouse (mis. policy_ids) ditambah baris valid batch ini (_extend_refs).
TANYAKAN KE PESERTA: "Kenapa check mengembalikan True untuk baris yang gagal, bukan yang lolos?" (agar jumlah gagal = fail.sum()).
MISKONSEPSI: "Severity dan action itu sama" — tidak: CLM_DUPLICATE_CLAIM_NUMBER berseverity WARNING tetapi action DEDUP.
TRANSISI: Lihat apa yang terjadi pada lima baris contoh.
DURASI: 2 menit""")
    out["rule_code"] = s

    # --- anatomy: sample data
    s = deck.new_slide("Rule anatomy on sample data: from rule fired to gate", "E. Rule-based validation",
                       source="msig_de/quality.py (evaluate, decide_gate); config.yaml › data_quality; sample rows are illustrative")
    tag(s, "ILLUSTRATIVE EXAMPLE")
    rows = [["claim_id", "amount", "claim_status", "claim_type", "Rule fired", "Severity · action", "`_dq_status`"],
            ["9001", "12,500,000", "SUBMITTED", "OUTPATIENT", "—", "—", "VALID → published"],
            ["9002", "−250,000", "SUBMITTED", "OUTPATIENT", "CLM_AMOUNT_POSITIVE", "ERROR · QUARANTINE", "QUARANTINED"],
            ["9003", "8,000,000", "PENDING", "SURGERY", "CLM_STATUS_VALID", "ERROR · QUARANTINE", "QUARANTINED"],
            ["9004", "3,200,000", "SUBMITTED", "(null)", "CLM_TYPE_PRESENT", "WARNING · RECORD", "WARNING → published"],
            ["9005*", "12,500,000", "SUBMITTED", "OUTPATIENT", "CLM_DUPLICATE_CLAIM_NUMBER", "WARNING · DEDUP", "DUPLICATE"]]
    add_table(s, X0, 1.32, CONTENT_W, rows, col_w=[0.95, 1.45, 1.5, 1.45, 3.35, 1.95, 1.45], size=14, header_size=14,
              row_h=0.46, highlight_rows=[2, 3])
    add_text(s, X0, 4.4, CONTENT_W, 0.3, "* 9005 re-sends the claim_number of 9001; the lowest claim_id is kept.",
             size=13, italic=True, color="grey")
    cards = [("1 · Quarantine", "9002, 9003 (ERROR) and 9005 (DEDUP, kept for audit) are copied to "
                                "staging.quarantine with rule_id and reason.", "teal"),
             ("2 · Escalation check", "CLM_AMOUNT_POSITIVE: 1 of 5 rows = 20% > 5%, but only 1 row (< 5) → stays "
                                      "ERROR.", "amber"),
             ("3 · Gate decision", "No CRITICAL; ERROR + WARNING failed → **PASS_WITH_WARNINGS**. 9001 and 9004 "
                                   "are published.", "navy")]
    for i, (t, body, col) in enumerate(cards):
        add_card(s, X0 + i * 4.1, 4.85, 3.9, 1.7, t, body, accent=col, title_size=17, body_size=15)
    set_notes(s, """TUJUAN: Peserta mengikuti satu batch kecil dari rule fired → severity → action → quarantine → eskalasi → keputusan gate.
PEMBUKA: "Lima klaim, empat rule berbeda. Mari kita jalankan evaluate() di kepala."
CARA MEMBACA: Ini CONTOH ILUSTRATIF (bukan data proyek), tetapi logikanya persis kode quality.evaluate():
- 9001 lolos semua rule → VALID.
- 9002 claimed_amount negatif → CLM_AMOUNT_POSITIVE (ERROR, QUARANTINE) → QUARANTINED, disalin ke staging.quarantine.
- 9003 status PENDING tidak ada di domain {SUBMITTED, UNDER_ASSESSMENT, APPROVED, REJECTED, SETTLED} → CLM_STATUS_VALID → QUARANTINED.
- 9004 claim_type kosong → CLM_TYPE_PRESENT (WARNING, RECORD) → status WARNING, tetap terbit (allow_warnings: true).
- 9005 claim_number sama dengan 9001 → CLM_DUPLICATE_CLAIM_NUMBER (WARNING, DEDUP) → DUPLICATE; baris disalin ke quarantine untuk audit, yang dipertahankan claim_id terkecil.
ESKALASI: 1/5 = 20% memang > 5%, tetapi syarat kedua (minimal 5 baris gagal) tidak terpenuhi, jadi tetap ERROR. Ini mencegah batch kecil diblok karena satu baris.
GATE: tidak ada CRITICAL; ada ERROR dan WARNING yang gagal → PASS_WITH_WARNINGS.
TANYAKAN KE PESERTA: "Berapa baris yang masuk staging.quarantine?" (3: dua QUARANTINE + satu DEDUP).
MISKONSEPSI: "WARNING berarti baris ditahan" — tidak, WARNING terbit dan dicatat.
TRANSISI: Siapa yang memutuskan severity sebuah rule? Itu keputusan bisnis.
DURASI: 2,5 menit""")
    out["rule_sample"] = s

    # --- CLM_LATE_REPORTING
    s = deck.new_slide("Lab M3.3 rule CLM_LATE_REPORTING: late is recorded, not rejected",
                       "E. Rule-based validation · Lab M3.3",
                       source="17_Praktikum/M3_Data_Quality_Anomaly/LAB.md M3.3 (criteria); msig_de/quality.py "
                              "(load_extra_rules); sample rows are illustrative")
    tag(s, "ILLUSTRATIVE EXAMPLE")
    add_text(s, X0, 1.3, CONTENT_W, 0.72,
             "**Criteria (LAB.md):** days = submission_date − incident_date · late if days **> 14** (exactly 14 is not "
             "late) · a missing date does not fail · severity **WARNING** · action **RECORD**",
             size=17, fill="lt_blue", rounded=True, anchor="m")
    rows = [["Claim", "incident_date", "submission_date", "Days", "> 14?", "Result", "Severity · action", "Outcome"],
            ["A", "2026-07-01", "2026-07-10", "9", "no", "pass", "—", "published"],
            ["B", "2026-07-01", "2026-07-15", "14", "no (= 14)", "pass", "—", "published"],
            ["C", "2026-07-01", "2026-07-16", "15", "yes", "fired", "WARNING · RECORD", "published + recorded"],
            ["D", "2026-05-02", "2026-07-20", "79", "yes", "fired", "WARNING · RECORD", "published + recorded"],
            ["E", "(null)", "2026-07-20", "—", "n/a", "pass", "—", "published"],
            ["F", "2026-07-22", "2026-07-19", "−3", "no", "pass", "→ CLM_INCIDENT_BEFORE_SUBMISSION (ERROR)",
             "quarantined"]]
    add_table(s, X0, 2.15, CONTENT_W, rows, col_w=[0.75, 1.45, 1.6, 0.7, 1.05, 0.85, 3.45, 2.25], size=14,
              header_size=14, row_h=0.42, highlight_rows=[3, 4])
    add_callout(s, "Late ≠ invalid ≠ fraud: a late report is a timeliness signal for the claims unit, not a bad record.",
                y=5.95, h=0.58, size=18)
    set_notes(s, """TUJUAN: Peserta memahami perilaku rule CLM_LATE_REPORTING (Lab M3.3) sebelum mengerjakannya, tanpa melihat solusi kode.
PEMBUKA: "Unit klaim ingin tahu klaim yang dilaporkan lebih dari 14 hari setelah kejadian. Apakah itu data salah?"
KRITERIA (dari LAB.md M3.3): selisih hari = submission_date − incident_date; gagal (rule fired) bila > 14; tepat 14 bukan terlambat; tanggal kosong tidak dianggap gagal; rule_id, table, severity WARNING dan action RECORD sudah ditentukan di template dan tidak boleh diubah.
CARA MEMBACA TABEL (contoh ILUSTRATIF): A dan B lolos (B tepat 14 hari = batas). C (15 hari) dan D (79 hari) fired → status WARNING, tetap terbit, tercatat di monitoring.dq_results dan checklist. E tanggal kejadian kosong → tidak gagal untuk rule ini. F: incident setelah submission → selisih negatif, rule ini tidak fired, tetapi rule lain CLM_INCIDENT_BEFORE_SUBMISSION (ERROR, QUARANTINE) yang menangkapnya. Satu baris bisa memicu beberapa rule.
KENAPA WARNING + RECORD: keterlambatan pelaporan bisa sah (pasien dirawat lama, dokumen menyusul). Itu sinyal ketepatan waktu dan bahan analisis proses, bukan bukti data invalid dan bukan bukti fraud. Klaim tidak masuk staging.quarantine karena rule ini.
CARA MENGAKTIFKAN (LAB.md): lengkapi TODO di latihan/m3_rule_baru.py; tambahkan baris MSIG_EXTRA_RULES di .env lokal; jalankan step05 --simulate 1 lalu step10; validasi dengan python 17_Praktikum/cek.py M3. Jangan menampilkan folder kunci/ atau .env di proyektor.
TANYAKAN KE PESERTA: "Apa yang terjadi pada batch kalau rule ini diberi ERROR + QUARANTINE?" (diskusikan; jawaban dan angka nyata ada di panduan trainer).
MISKONSEPSI: "Rule fired = latihan saya salah" — tidak; '❌ fail' di checklist berarti ada klaim terlambat.
TRANSISI: Bagaimana framework deklaratif seperti Great Expectations menuliskan rule?
DURASI: 2,5 menit""")
    out["late"] = s

    # --- escalation
    s = deck.new_slide("Escalation: an ERROR becomes CRITICAL when it is systemic", "E. Rule-based validation",
                       source="msig_de/quality.py (evaluate); config.yaml › data_quality.max_error_rate_before_critical 0.05; "
                              "scenario_B.json")
    add_chip(s, 10.55, 0.2, "VS CODE", w=2.15, size=11)
    code = """fail = rule.check(df, ref).fillna(False).astype(bool)
n_fail, n = int(fail.sum()), len(df)
rate = n_fail / n if n else 0.0
severity = rule.severity
if (severity == "ERROR" and rate > dq_cfg["max_error_rate_before_critical"]
        and n_fail >= 5):
    severity = "CRITICAL"  # systemic problem, not isolated bad records"""
    add_code(s, X0, 1.3, CONTENT_W, 2.45, code, highlight=[5, 6, 7], header="msig_de/quality.py · evaluate()")
    cases = [("Run B · CLM_POLICY_EXISTS", "1 of 72 rows = 1.39% ≤ 5% → stays **ERROR**: the row is quarantined, the "
              "batch continues.", "teal", "ACTUAL EVIDENCE"),
             ("Run B · CLM_AMOUNT_POSITIVE", "13 of 72 = 18.06% > 5% and 13 ≥ 5 → **CRITICAL** → gate FAIL, batch "
              "blocked.", "red", "ACTUAL EVIDENCE"),
             ("Small batch", "4 of 50 rows = 8% > 5%, but 4 < 5 rows → stays **ERROR**: one or two bad rows never block "
              "a small batch.", "amber", "ILLUSTRATIVE EXAMPLE")]
    for i, (t, body, col, tg) in enumerate(cases):
        x = X0 + i * 4.1
        add_card(s, x, 3.95, 3.9, 2.0, t, body, accent=col, title_size=16, body_size=16)
        add_chip(s, x + 0.15, 5.6, tg, w=2.3, size=10)
    add_callout(s, "Only ERROR escalates. WARNING never does; CRITICAL already blocks.", y=6.05, h=0.5, size=17)
    set_notes(s, """TUJUAN: Peserta memahami aturan eskalasi ERROR → CRITICAL dan dua syaratnya.
PEMBUKA: "Satu klaim negatif = record buruk. Delapan belas persen klaim negatif = sistem upstream rusak. Kode harus bisa membedakan keduanya."
CARA MEMBACA KODE: (1) fail = Series boolean dari check(); (2) n_fail dan rate = jumlah dan proporsi gagal; (3) severity awal = severity rule; (4) baris yang disorot: bila severity ERROR DAN rate > max_error_rate_before_critical (0,05 di config.yaml) DAN n_fail ≥ 5 → CRITICAL. Severity setelah eskalasi yang ditulis ke dq_results; severity awal disimpan di details.base_severity.
CONTOH: Kartu 1 dan 2 adalah EVIDENCE run B (inc_20261211T072342_b14c06): CLM_POLICY_EXISTS 1/72 tetap ERROR; CLM_AMOUNT_POSITIVE 13/72 = 18,06% naik ke CRITICAL. Kartu 3 ILUSTRATIF: 4 dari 50 = 8%, tetapi kurang dari 5 baris → tetap ERROR.
KENAPA ADA SYARAT 5 BARIS: tanpa itu, batch kecil (mis. 10 klaim) akan diblok hanya karena 1 baris buruk (10%).
TANYAKAN KE PESERTA: "Di file mana angka 5% diatur, dan apakah berlaku untuk rule WARNING?" (config.yaml › data_quality; tidak, hanya ERROR).
MISKONSEPSI: "CRITICAL hanya bisa ditulis manual di definisi rule" — CRITICAL juga bisa hasil eskalasi.
TRANSISI: Lihat seluruh hasil run B dan keputusan gate-nya.
DURASI: 2 menit""")
    out["escalation"] = s

    # --- worked example B
    s = deck.new_slide("Worked example B: 13 of 72 claims fail and the batch is blocked", "E. Rule-based validation",
                       source="15_Execution_Evidence/11_scenarios/scenario_B.json; 13_Infrastructure/runtime/runs/"
                              "inc_20261211T072342_b14c06/gate.json; WORKED_EXAMPLES.md Example B")
    tag(s, "ACTUAL EVIDENCE")
    rows = [["Rule", "Engine", "Base severity", "Failed / rows", "Rate", "Final severity", "Effect"],
            ["CLM_AMOUNT_POSITIVE", "CUSTOM", "ERROR", "13 / 72", "18.06%", "CRITICAL", "blocks batch"],
            ["CLM_STATUS_VALID", "CUSTOM", "ERROR", "13 / 72", "18.06%", "CRITICAL", "blocks batch"],
            ["claimed_amount between 1 … 1e11", "GX", "CRITICAL", "13 / 72", "18.06%", "CRITICAL", "blocks batch"],
            ["claim_status in set", "GX", "CRITICAL", "13 / 72", "18.06%", "CRITICAL", "blocks batch"],
            ["CLM_POLICY_EXISTS", "CUSTOM", "ERROR", "1 / 72", "1.39%", "ERROR", "row quarantined"],
            ["CLM_AMOUNT_ABOVE_SA_WARN", "CUSTOM", "WARNING", "4 / 72", "5.56%", "WARNING", "recorded"]]
    add_table(s, X0, 1.32, CONTENT_W, rows, col_w=[3.55, 1.05, 1.5, 1.5, 1.05, 1.6, 1.85], size=15, header_size=15,
              row_h=0.45, highlight_rows=[1, 2, 3, 4])
    add_text(s, X0, 4.65, 5.95, 1.85,
             ["**decide_gate() → FAIL** (gate.json)", "critical_rules: 4 · error_rules_quarantined: CLM_POLICY_EXISTS",
              "quarantined_records: 27 (14 unique claims)", "policy: block_on [CRITICAL], max_error_rate 0.05"],
             size=16, fill="lt_red", rounded=True, inset=0.12)
    add_text(s, 6.75, 4.65, 5.95, 1.85,
             ["**What happened next**", "run `BLOCKED` · batch-hold row `QUALITY_GATE_FAIL`",
              "watermark not committed · no reconciliation row",
              "recovery run re-extracted the same changes → SUCCESS"],
             size=16, fill="lt_green", rounded=True, inset=0.12)
    set_notes(s, """TUJUAN: Membaca hasil validasi nyata sebuah batch yang diblok, dari rule sampai tindak lanjut.
PEMBUKA: "Ini bukti, bukan ilustrasi: run inc_20261211T072342_b14c06, skenario B."
CARA MEMBACA TABEL: kolom Base severity = severity di definisi rule/expectation; Final severity = setelah eskalasi. Dua custom rule ERROR gagal 13/72 = 18,06% → CRITICAL. Dua expectation GX yang memang CRITICAL juga gagal (13 nilai tak terduga; mostly 0.95 tidak terpenuhi). CLM_POLICY_EXISTS hanya 1 baris → tetap ERROR (baris dikarantina). CLM_AMOUNT_ABOVE_SA_WARN = WARNING, hanya dicatat.
GATE (gate.json, ditulis pipeline.t_quality_gate dari return decide_gate): decision FAIL, 4 critical_rules (2 custom + 2 GX berprefix GX:), 27 quarantined_records (satu baris per record × rule; 14 klaim unik), policy = salinan blok data_quality config saat run.
TINDAK LANJUT: gate_branch → quarantine_batch (penanda *batch* QUALITY_GATE_FAIL), incident + diagnosis LLM + human review (M5/M6). commit_watermark tidak dijalankan dan tidak ada baris reconciliation; run recovery memakai low watermark yang sama sehingga data tidak hilang.
TANYAKAN KE PESERTA: "Kenapa 54 baris VALID di batch ini juga tidak terbit?" (gate FAIL menahan seluruh batch).
MISKONSEPSI: "27 quarantined = 27 klaim" — 27 baris quarantine untuk 14 klaim unik (claim 18145 muncul dua kali karena dua rule).
TRANSISI: Cek pemahaman bagian rules sebelum masuk anomali.
DURASI: 2,5 menit""")
    out["example_b"] = s

    # --- knowledge check 1
    s = knowledge_check_slide(deck, "Knowledge check 1: profiling, rules and escalation", "E. Rule-based validation",
                              ["A profile says claimed_amount is 'highly skewed'. Should the pipeline block the batch?",
                               "CLM_STATUS_VALID fails on 3 of 200 rows. What happens to those rows and to the batch?",
                               "The same rule fails on 30 of 200 rows. What changes, and which config key decides it?",
                               "Why is CLM_LATE_REPORTING WARNING + RECORD and not ERROR + QUARANTINE?",
                               "GX says claim_type in-set: 0 failed, yet 85 values are missing. How is that possible?"],
                              note=KC_NOTE)
    set_notes(s, """TUJUAN: Menguji pemahaman bagian profiling + rules (bukan hafalan).
CARA MEMANDU: Tampilkan semua pertanyaan, beri 2 menit diskusi berpasangan, lalu minta 2–3 pasangan menjawab. Untuk Q2/Q3 minta peserta menghitung rate dan menyebut kedua syarat eskalasi. Untuk Q5 arahkan ke slide Great Expectations (NULL tidak dinilai expectation in-set).
JAWABAN: tidak ditulis di notes karena deck ikut paket peserta — lihat M3_Trainer_Teaching_Guide.md §9 (Knowledge check 1).
TRANSISI: Rule menjawab 'valid atau tidak'. Pertanyaan berikutnya: apakah perilaku batch hari ini normal? Itu anomaly detection.
DURASI: 3 menit""")
    out["kc1"] = s
    return out


def anomaly_slides(deck):
    """Z-score vs robust, split training, tanda skor, threshold kuantil, contoh C, kinerja model, knowledge check 2."""
    out = {}
    d27, d28 = DATA["days"][1], DATA["days"][2]
    # --- z vs robust
    s = deck.new_slide("Same days, two detectors: the z-score is masked, robust is not",
                       "F. Statistical anomaly detection", source="msig_de/anomaly.py (build_features, statistical_detectors); "
                       + SRC_BM)
    tag(s, "ACTUAL EVIDENCE")
    add_text(s, X0, 1.3, CONTENT_W, 0.5, "z = (x − MA28) / SD28    robust z = (x − weekday median) / max(1.4826·MAD, √baseline)",
             size=15, font="Menlo", fill="lt_grey", anchor="m")
    rows = [["Batch day", "Claims", "MA28 / SD28", "z-score", "|z| > 3?", "Baseline / MAD", "Robust z", "> 3.5?"],
            ["27 Jul 2026", "116", f"{d27['ma']:.2f} / {d27['sd']:.2f}", "4.10", "yes", "36 / 2.5", "13.33", "yes"],
            ["28 Jul 2026", "0", f"{d28['ma']:.2f} / {d28['sd']:.2f}", "−1.76", "**no**", "34.5 / 3.0", "−5.87", "yes"]]
    add_table(s, X0, 2.0, CONTENT_W, rows, col_w=[1.75, 1.05, 1.95, 1.3, 1.25, 1.95, 1.45, 1.4], size=17, header_size=16,
              row_h=0.55, highlight_rows=[2])
    add_card(s, X0, 3.95, 5.95, 2.0, "Why the z-score misses 28 Jul",
             "The 116-claim spike entered the 28-day window: SD grew from 18.8 to 23.8, so a day with **zero** claims "
             "is only 1.76 SD away (masking).", accent="red", body_size=17, title_size=17)
    add_card(s, 6.75, 3.95, 5.95, 2.0, "Why robust_seasonal catches it",
             "Median and MAD of the same weekday ignore one extreme day; √baseline stops tiny MADs. It also flags any "
             "zero-claim day.", accent="green", body_size=17, title_size=17)
    add_callout(s, "Same data, same day — the choice of baseline decides whether a missing feed is noticed.", y=6.05,
                h=0.5, size=17)
    set_notes(s, f"""TUJUAN: Peserta melihat langsung kenapa proyek memakai baseline robust per hari-minggu, bukan z-score rata-rata bergerak.
PEMBUKA: "Dua detektor, dua hari yang sama. Satu menangkap keduanya, satu melewatkan hari tanpa klaim."
CARA MEMBACA: Rumus di atas sama dengan kode statistical_detectors(): moving_average_zscore = (x − MA28)/SD28 dengan MA dan SD dari 28 hari SEBELUMNYA (shift(1)); robust_seasonal = (x − median 4 hari-sama sebelumnya) / max(1,4826·MAD, √baseline).
27 Juli: (116 − {d27['ma']:.2f}) / {d27['sd']:.2f} = 4,10 > 3 → keduanya menandai. 28 Juli: (0 − {d28['ma']:.2f}) / {d28['sd']:.2f} = −1,76 → z-score TIDAK menandai, karena lonjakan sehari sebelumnya ikut masuk jendela 28 hari dan membesarkan SD (18,8 → 23,8). Ini contoh 'masking'. Robust: (0 − 34,5)/max(4,45; 5,87) = −5,87 → ditandai (dan volume 0 selalu ditandai).
SUMBER ANGKA: dihitung ulang read-only pada 2026-12-13 dari monitoring.batch_metrics (sama dengan skor yang tersimpan di monitoring.anomaly_results dan scenario_C.json: robust 13,333 dan 5,874).
TANYAKAN KE PESERTA: "Kalau Anda on-call dan hanya memakai z-score, apa yang terjadi besok pagi?" (feed hilang tidak terdeteksi).
MISKONSEPSI: "|z| > 3 berlaku universal" — ambang harus dikalibrasi, dan baseline yang tercemar membuat ambang apa pun gagal.
TRANSISI: Kapan statistik cukup, dan kapan ML bisa menambah nilai?
DURASI: 2 menit""")
    out["z_vs_robust"] = s

    # --- training split
    s = deck.new_slide("Training set: a chronological split, never a random one", "H. Feature engineering",
                       source="msig_de/anomaly_model.py (train); config.yaml › anomaly.train_test_split_date, dataset.history_end; "
                              "15_Execution_Evidence/06_dq_anomaly/step11_train_anomaly.json")
    tag(s, "ACTUAL EVIDENCE")
    segs = [(0.6, 0.55, "lt_grey", "grey", "14 d"), (1.15, 6.1, "lt_purple", "purple", "TRAINING · 410 days · 2025-01-15 → 2026-02-28"),
            (7.25, 1.6, "lt_blue", "blue", "TEST · 61 d\nMar–Apr"), (8.85, 1.65, "lt_amber", "amber", "gradual drift\n61 d · May–Jun"),
            (10.5, 2.2, "white", "grey", "after history_end\ninference only")]
    for x, w, fill, line, txt in segs:
        add_text(s, x, 1.45, w, 0.9, txt, size=14, bold=True, fill=fill, line=line, align="c", anchor="m", inset=0.04)
    for x, lbl in [(0.6, "2025-01-01"), (7.25, "2026-03-01 split"), (10.5, "2026-06-30")]:
        add_text(s, x - 0.05, 2.4, 2.4, 0.3, f"▲ {lbl}", size=12, color="grey")
    code = """train_mask = feats["batch_date"] < split
model.fit(feats.loc[train_mask, IF_FEATURES].fillna(0.0))
scores = _if_score(model, feats[IF_FEATURES])
threshold = float(np.quantile(scores[train_mask.values], p["threshold_quantile"]))"""
    add_code(s, X0, 2.8, CONTENT_W, 1.65, code, size=15, highlight=[1, 2, 4], header="msig_de/anomaly_model.py · train()")
    cards = [("Training set", "410 daily rows, 6 features, **no labels**. Fit + threshold use only these days.", "purple"),
             ("Test period", "61 later days scored by the frozen model; compared with trainer-only labels "
                             "(4 injected anomaly days).", "blue"),
             ("Reported apart", "61 gradual-drift days (May–Jun) and days after history_end: a different "
                                "phenomenon.", "amber")]
    for i, (t, body, col) in enumerate(cards):
        add_card(s, X0 + i * 4.1, 4.6, 3.9, 1.9, t, body, accent=col, title_size=17, body_size=16)
    set_notes(s, """TUJUAN: Peserta tahu persis data apa yang dipakai untuk melatih model dan kenapa split-nya kronologis.
PEMBUKA: "Kalau kita mengacak hari sebelum split, model 'melihat masa depan'. Di produksi itu mustahil."
CARA MEMBACA TIMELINE: batch harian mulai 2025-01-01; 14 hari pertama dibuang karena baseline belum ada (warm-up). Training = hari < train_test_split_date 2026-03-01 (config.yaml) = 410 hari. Test = Maret–April 2026 = 61 hari (hari drift dikeluarkan). Mei–Juni 2026 = gradual drift (61 hari), dilaporkan terpisah. Setelah history_end 2026-06-30 hanya ada hari skenario/inference.
CARA MEMBACA KODE: train_mask memilih hari training; model.fit hanya pada baris itu (fillna(0.0): rasio log 0 = sama dengan baseline); skor dihitung untuk semua hari; threshold = kuantil 0,95 skor hari TRAINING (label tidak dipakai).
SUMBER: step11_train_anomaly.json — test_period tp+fp+fn+tn = 61; full_period = 471 = 410 + 61; gradual_drift_days_flagged '…/61'.
TANYAKAN KE PESERTA: "Kenapa label ground truth tidak dipakai untuk memilih threshold?" (label jarang ada di produksi; memakainya membuat evaluasi bias).
MISKONSEPSI: "Data besar = training besar" — 18 ribu klaim hanya menjadi 410 baris training karena grain-nya hari.
TRANSISI: Bagaimana Isolation Forest mengubah 6 fitur menjadi skor?
DURASI: 2 menit""")
    out["split"] = s

    # --- sign flip
    s = deck.new_slide("Why the project flips the sign of decision_function()", "I. Isolation Forest",
                       source="msig_de/anomaly_model.py (_if_score, infer); scikit-learn 1.5 IsolationForest API; scenario_C.json")
    add_chip(s, 10.55, 0.2, "VS CODE", w=2.15, size=11)
    code = """def _if_score(model, X: pd.DataFrame) -> np.ndarray:
    return -model.decision_function(X.fillna(0.0))   # higher = more anomalous"""
    add_code(s, X0, 1.3, CONTENT_W, 1.2, code, highlight=[2], header="msig_de/anomaly_model.py · _if_score()")
    steps = [("score_samples()", "lower = more abnormal"), ("decision_function()", "score_samples − offset_ · < 0 = outlier"),
             ("project score", "−decision_function · higher = more odd")]
    for i, (a, b) in enumerate(steps):
        add_text(s, X0 + i * 4.1, 2.7, 3.9, 0.85, [f"**{a}**", b], size=15, fill="lt_purple", rounded=True, anchor="m",
                 align="c")
        if i < 2:
            add_arrow(s, X0 + i * 4.1 + 3.9, 3.12, X0 + (i + 1) * 4.1, 3.12, color="purple")
    # number line
    y, x0, x1 = 4.55, 1.2, 12.2
    lo, hi = -0.10, 0.10
    px = lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0)  # noqa: E731
    add_arrow(s, x0, y, x1, y, color="ink", width=2)
    add_text(s, px(DATA["threshold"]), 3.85, px(hi) - px(DATA["threshold"]), 0.55, "flag: score > 0.0475", size=14,
             bold=True, color="white", fill="red", anchor="m", align="c")
    for v in (-0.10, -0.05, 0.0, 0.05, 0.10):
        add_text(s, px(v) - 0.4, y + 0.08, 0.8, 0.3, f"{v:+.2f}" if v else "0", size=13, color="grey", align="c")
    for v, lbl, col in [(d27["score"], "27 Jul −0.052\nnot flagged", "blue"), (d28["score"], "28 Jul +0.061\nflagged", "red")]:
        add_text(s, px(v) - 0.11, y - 0.11, 0.22, 0.22, "", fill=col, rounded=True)
        add_text(s, px(v) - 0.9, y + 0.4, 1.8, 0.6, lbl, size=14, bold=True, color=col, align="c")
    add_text(s, x0, y + 0.4, 3.0, 0.4, "← more normal", size=14, italic=True, color="grey")
    add_callout(s, "A negative score is normal, not an error · a score is not a probability: −0.052 ≠ “5% chance”",
                y=5.9, h=0.62, size=18)
    set_notes(s, """TUJUAN: Peserta paham arah skor Isolation Forest di proyek dan kenapa tanda dibalik.
PEMBUKA: "scikit-learn punya tiga fungsi dengan arah berbeda. Ini sumber kebingungan nomor satu."
CARA MEMBACA KODE: _if_score() memanggil model.decision_function(X) lalu memberi tanda minus. NaN diisi 0,0 (rasio log 0 = sama dengan baseline).
ARAH SKOR (scikit-learn 1.5): score_samples → makin rendah makin abnormal. decision_function = score_samples − offset_ (offset_ = −0,5 untuk contamination='auto'); negatif = outlier menurut sklearn. Proyek membalik: skor = −decision_function, sehingga makin TINGGI makin anomali — konsisten dengan robust z (makin besar makin aneh) dan mudah dibandingkan dengan threshold 'score > threshold'.
GARIS BILANGAN: titik biru 27 Juli = −0,052 → di sisi normal, tidak ditandai. Titik merah 28 Juli = +0,061 > 0,0475 → ditandai (scenario_C.json). Catatan: predict() sklearn akan menyebut semua skor > 0 sebagai outlier; proyek memakai ambang yang lebih ketat (kuantil 0,95 skor training = 0,0475).
SKOR BUKAN PROBABILITAS: skor adalah ukuran relatif seberapa mudah satu hari diisolasi oleh pohon acak, hanya bermakna di dalam satu versi model. −0,052 tidak berarti '5% peluang anomali', dan 0,061 tidak berarti '6% peluang fraud'.
TANYAKAN KE PESERTA: "Satu hari skornya −0,12. Apakah model salah?" (jawaban di panduan trainer, Knowledge check 2).
MISKONSEPSI: "Skor negatif = error/bug" — negatif justru normal.
TRANSISI: Dari mana angka 0,0475 berasal? Dari kuantil skor training.
DURASI: 2 menit""")
    out["sign"] = s

    # --- quantile threshold
    s = deck.new_slide("How the threshold is computed from training scores", "I. Isolation Forest",
                       source="msig_de/anomaly_model.py (train: np.quantile); config.yaml › threshold_quantile 0.95; "
                              "step11_train_anomaly.json (threshold 0.047546)")
    tag(s, "ILLUSTRATIVE EXAMPLE")
    vals = [-0.16, -0.15, -0.14, -0.14, -0.13, -0.12, -0.12, -0.11, -0.10, -0.09,
            -0.08, -0.07, -0.06, -0.05, -0.03, -0.01, 0.01, 0.03, 0.05, 0.13]
    add_text(s, X0, 1.3, CONTENT_W, 0.4, "20 training-day scores, sorted (illustrative values):", size=17, bold=True)
    for i, v in enumerate(vals):
        r, c = divmod(i, 10)
        top = i == 19
        add_text(s, X0 + c * 1.21, 1.8 + r * 0.62, 1.12, 0.52, f"{v:+.2f}", size=17, bold=top, font="Menlo",
                 fill="lt_red" if top else ("lt_amber" if i == 18 else "lt_grey"), line="red" if top else None,
                 align="c", anchor="m", inset=0.02)
    steps = ["**1** Fit the model on training days only.",
             "**2** Score the same training days.",
             "**3** Sort the scores.",
             "**4** q0.95: position 0.95 × 19 = 18.05 → **0.054**",
             "**5** Store threshold with the model version.",
             "**6** Inference: flag a new day if score > threshold."]
    add_text(s, X0, 3.2, 7.4, 2.6, steps, size=17, para_space=5)
    add_card(s, 8.2, 3.2, 4.5, 2.6, "Actual (ACTIVE model)",
             ["v20261202064039 · 410 training days", "threshold_quantile 0.95", "threshold **0.047546**",
              "by design ≈ 5% of training days score above it"], accent="green", body_size=16, title_size=17)
    add_callout(s, "No labels are used: the threshold is an alert budget (≈ 5% of normal history), not an accuracy target.",
                y=5.95, h=0.58, size=17)
    set_notes(s, """TUJUAN: Peserta bisa menjelaskan bagaimana threshold dipilih tanpa label.
PEMBUKA: "Model tidak tahu mana hari yang 'benar-benar' anomali. Jadi threshold dipilih dari distribusi skor masa lalu."
CONTOH ILUSTRATIF: 20 skor hari training sudah diurutkan. np.quantile dengan interpolasi linear: posisi = 0,95 × (20 − 1) = 18,05 → antara nilai ke-19 (0,05) dan ke-20 (0,13): 0,05 + 0,05 × 0,08 = 0,054. Hanya 1 dari 20 hari training (5%) di atas threshold. Hari baru dengan skor 0,061 akan ditandai; −0,052 tidak.
AKTUAL: model ACTIVE v20261202064039 dilatih pada 410 hari; threshold tersimpan 0,047546 (step11_train_anomaly.json, juga tercatat di kolom threshold monitoring.anomaly_results).
MAKNA: kuantil 0,95 = 'anggaran alert': secara desain sekitar 5% hari normal di masa lalu akan melewati threshold. Itu bukan target akurasi dan bukan probabilitas.
TANYAKAN KE PESERTA: "Kalau tim on-call hanya sanggup 1 investigasi per minggu, kuantil berapa yang Anda pilih?" (bahas trade-off di slide kalibrasi).
MISKONSEPSI: "Threshold 0,0475 berarti 4,75%" — tidak; itu nilai skor, bukan persentase.
TRANSISI: Lihat distribusi skor aktual seluruh hari.
DURASI: 2 menit""")
    out["quantile"] = s

    # --- worked example C
    s = deck.new_slide("Worked example C: detectors disagree, the run still publishes", "J. Training vs inference",
                       source="15_Execution_Evidence/11_scenarios/scenario_C.json; monitoring.anomaly_results (read-only); "
                              "WORKED_EXAMPLES.md Example C")
    tag(s, "ACTUAL EVIDENCE")
    rows = [["Batch day", "Claims", "Baseline", "Detector (version)", "Score", "Threshold", "Flag", "review_status"],
            ["27 Jul 2026", "116", "36", "robust_seasonal (rules-v1)", "13.333", "3.5", "true", "PENDING_REVIEW"],
            ["27 Jul 2026", "116", "36", "isolation_forest (v…064039)", "−0.052", "0.0475", "false", "NOT_REQUIRED"],
            ["28 Jul 2026", "0", "34.5", "robust_seasonal (rules-v1)", "5.874", "3.5", "true", "PENDING_REVIEW"],
            ["28 Jul 2026", "0", "34.5", "isolation_forest (v…064039)", "0.061", "0.0475", "true", "PENDING_REVIEW"]]
    add_table(s, X0, 1.32, CONTENT_W, rows, col_w=[1.5, 0.95, 1.1, 3.0, 1.05, 1.2, 0.85, 2.45], size=15, header_size=15,
              row_h=0.48, highlight_rows=[2])
    cards = [("Why IF missed 27 Jul", "Only log_count_ratio (1.151) is extreme; the other five features look normal, so "
                                      "the day is not isolated quickly.", "purple"),
             ("Effect on the run", "Both runs SUCCESS, gate PASS_WITH_WARNINGS; 116 claims published; alert "
                                   "abnormal_batch_detected (WARNING).", "green"),
             ("Different scales", "Robust z is in MAD units; the IF score is relative. Never compare 13.3 with "
                                  "−0.05.", "amber")]
    for i, (t, body, col) in enumerate(cards):
        add_card(s, X0 + i * 4.1, 3.95, 3.9, 1.95, t, body, accent=col, title_size=16, body_size=16)
    add_callout(s, "A flag creates a review task (PENDING_REVIEW), not a gate decision.", y=6.0, h=0.55, size=18)
    set_notes(s, """TUJUAN: Membaca hasil anomaly detection nyata dan memahami bahwa anomali tidak memblok publikasi.
PEMBUKA: "Skenario C: tanggal 27 Juli tiba 116 klaim, padahal Senin biasanya sekitar 36. Besoknya 0 klaim."
CARA MEMBACA TABEL: satu baris per (hari, detektor). robust_seasonal memakai model_version 'rules-v1' dan threshold tetap 3,5; isolation_forest memakai versi model ACTIVE v20261202064039 dan threshold 0,0475. 27 Juli: robust 13,333 > 3,5 → true, PENDING_REVIEW; IF −0,052 < 0,0475 → false, NOT_REQUIRED. 28 Juli: keduanya menandai.
KENAPA BERBEDA: robust sangat sensitif terhadap lonjakan volume dibanding hari-sama minggu lalu. IF menilai 6 fitur sekaligus; pada 27 Juli hanya log_count_ratio = ln(117/37) = 1,151 yang ekstrem, rate kualitas nol → titik belum cukup terisolasi. Pada 28 Juli log_count_ratio = −3,57 sangat ekstrem → IF juga menandai.
EFEK: run C (inc_20261211T072457_73ef9b) SUCCESS, gate PASS_WITH_WARNINGS, klaim dipublikasikan; alert WARNING abnormal_batch_detected. Keputusan manusia disimpan dengan mengubah review_status (halaman Streamlit F → Anomali & Baseline); UPSERT inference mempertahankan keputusan manusia selama flag tidak berubah.
TEMUAN JUJUR (WORKED_EXAMPLES C.6): t_anomaly_inference hanya membuat alert untuk 20 anomali pertama; pada run C 20 alert jatuh ke tanggal historis, sehingga alert untuk 27 Juli baru muncul di run berikutnya. Baris anomaly_results tetap benar → selalu cek halaman anomali, jangan hanya alert.
TANYAKAN KE PESERTA: "Detektor mana yang benar?" (keduanya hanya sinyal; manusia yang memutuskan setelah investigasi).
MISKONSEPSI: "Anomali = batch ditolak" dan "skor 13,3 lebih yakin daripada 0,061" — skala berbeda.
TRANSISI: Seberapa baik kedua detektor secara keseluruhan? Lihat evaluasi.
DURASI: 2,5 menit""")
    out["example_c"] = s

    # --- performance & limitations
    s = deck.new_slide("Model performance: what the evidence proves and its limits", "K. Evaluation",
                       source="15_Execution_Evidence/06_dq_anomaly/step11_train_anomaly.json (ACTIVE v20261202064039); "
                              "06_Data_Quality_Anomaly_Detection/outputs/anomaly/anomaly_model_evaluation.json")
    tag(s, "ACTUAL EVIDENCE")
    rows = [["Detector", "Test: 61 days, 4 anomalies (P / R / F1)", "Full window: 471 days, 14 anomalies (P / R / F1)", "Drift days flagged"],
            ["robust_seasonal", "0.800 / 1.000 / **0.889**", "0.462 / 0.857 / 0.600", "6 / 61"],
            ["isolation_forest", "0.500 / 0.250 / **0.333**", "0.304 / 0.500 / 0.378", "4 / 61"],
            ["moving_average_zscore", "1.000 / 0.250 / 0.400", "1.000 / 0.429 / 0.600", "2 / 61"],
            ["rolling_iqr", "1.000 / 0.250 / 0.400", "0.875 / 0.500 / 0.636", "2 / 61"],
            ["global_zscore", "1.000 / 0.250 / 0.400", "1.000 / 0.286 / 0.444", "2 / 61"]]
    add_table(s, X0, 1.32, CONTENT_W, rows, col_w=[2.7, 3.7, 4.0, 1.7], size=16, header_size=15, row_h=0.46,
              highlight_rows=[1, 2])
    add_text(s, X0, 4.3, 5.95, 2.25,
             ["**What it shows**", "On this synthetic history a seasonality-aware robust baseline beat Isolation "
              "Forest (test F1 0.889 vs 0.333).", "Point detectors barely see gradual drift (≤ 6 of 61 days)."],
             size=16, fill="lt_green", rounded=True, inset=0.12)
    add_text(s, 6.75, 4.3, 5.95, 2.25,
             ["**Limitations**", "4 test anomalies: one day moves F1 a lot · labels synthetic, trainer-only.",
              "A later retrain on dataset v2 (not ACTIVE here): IF test F1 0.571 vs robust 0.500 — the winner can flip.",
              "Synthetic success ≠ production readiness."],
             size=15, fill="lt_red", rounded=True, inset=0.12)
    set_notes(s, """TUJUAN: Menyajikan kinerja model secara transparan, termasuk batasannya.
PEMBUKA: "Manajemen bertanya: apakah AI lebih baik dari statistik? Jawabannya harus angka, bukan keyakinan."
CARA MEMBACA TABEL: P = precision = TP/(TP+FP): dari semua alert, berapa yang benar. R = recall = TP/(TP+FN): dari semua anomali, berapa yang tertangkap. F1 = rata-rata harmonik. Kolom Test = 61 hari setelah split (4 anomali injeksi); Full window = 471 hari jendela evaluasi (14 anomali), sudah tanpa hari drift. Semua angka dari step11_train_anomaly.json = model yang ACTIVE di database saat ini (v20261202064039).
YANG DITUNJUKKAN: robust_seasonal unggul (test F1 0,889 vs IF 0,333; full 0,600 vs 0,378). Detektor sederhana punya precision 1,0 tetapi recall rendah (menangkap sedikit). Gradual drift (Mei–Juni) hampir tidak tertangkap detektor titik mana pun — butuh drift monitoring terpisah (konseptual).
BATASAN: test window hanya 4 anomali → satu hari benar/salah mengubah F1 besar; label sintetis, trainer-only, tidak pernah dipakai untuk fit/threshold. Output training terakhir di outputs/anomaly/anomaly_model_evaluation.json (dataset v2, model v20261211072558 — tidak ACTIVE di database ini) justru memberi IF test F1 0,571 vs robust 0,500 (full window: IF 0,308 vs robust 0,500). Jadi 'pemenang' bisa berganti antar dataset (sesuai pesan LAB.md M3.5). Keberhasilan di data sintetis ≠ kesiapan produksi.
TANYAKAN KE PESERTA: "Dengan bukti ini, apakah Anda akan mematikan Isolation Forest?" (diskusi: bisa tetap sebagai detektor sekunder multivariat, tetapi keputusan harus berbasis evaluasi berkala).
MISKONSEPSI: "Precision 1,0 = detektor terbaik" — recall-nya 0,25.
TRANSISI: Threshold juga keputusan operasional: berapa alert yang sanggup kita review?
DURASI: 2,5 menit""")
    out["performance"] = s

    # --- knowledge check 2
    s = knowledge_check_slide(deck, "Knowledge check 2: anomaly scores and decisions", "K. Evaluation",
                              ["Isolation Forest gives a day the score −0.12. Is the model wrong? Is the day anomalous?",
                               "27 Jul: robust 13.33 (flag), IF −0.052 (no flag). Which is right, and what happens to the batch?",
                               "Should every anomaly make the pipeline FAIL? Give one business reason.",
                               "Why is the threshold taken from training scores instead of from labels?",
                               "On 28 Jul (0 claims) the moving-average z-score is only −1.76. Why did it miss the day?"],
                              note=KC_NOTE)
    set_notes(s, """TUJUAN: Menguji pemahaman arah skor, threshold, dan peran anomali terhadap gate.
CARA MEMANDU: Minta peserta menjawab Q1 dan Q2 secara individu (tulis 1 kalimat), lalu diskusikan Q3–Q5 bersama. Q5 menghubungkan kembali ke slide 'z-score is masked'.
JAWABAN: tidak ditulis di notes (deck ikut paket peserta) — lihat M3_Trainer_Teaching_Guide.md §9 (Knowledge check 2).
TRANSISI: Kita sudah punya hasil rule dan hasil anomali. Siapa yang memutuskan batch terbit? decide_gate().
DURASI: 3 menit""")
    out["kc2"] = s
    return out


def gate_and_demo_slides(deck):
    """decide_gate code + pohon keputusan, tiga demo terstruktur (spec §11)."""
    out = {}
    s = deck.new_slide("decide_gate(): only rule results decide whether a batch publishes",
                       "L. Quality gate & quarantine", source="msig_de/quality.py (decide_gate); config.yaml › data_quality")
    add_chip(s, 10.55, 0.2, "VS CODE", w=2.15, size=11)
    code = """if critical:                                  # failed rule with severity in block_on
    decision = "FAIL"
elif warnings and not CFG["data_quality"]["allow_warnings"]:
    decision = "FAIL"
elif warnings or errors:
    decision = "PASS_WITH_WARNINGS"
else:
    decision = "PASS\""""
    add_code(s, X0, 1.25, CONTENT_W, 2.8, code, size=14, highlight=[1, 2, 5, 6], header="msig_de/quality.py · decide_gate()")
    qs = [("Any failed rule in block_on?\n(custom after escalation, or GX)", "FAIL", "red"),
          ("WARNING failed and\nallow_warnings = false?", "FAIL", "red"),
          ("Any WARNING or\nERROR failed?", "PASS_WITH_WARNINGS", "amber")]
    for i, (q, res, col) in enumerate(qs):
        x = X0 + i * 3.35
        n = add_node(s, x, 4.15, 2.75, 0.95, "script", q, size=13)
        add_text(s, x + 0.2, 5.4, 2.35, 0.42, f"yes → {res}", size=12, bold=True, color="white", fill=col,
                 align="c", anchor="m", rounded=True)
        add_arrow(s, x + 1.375, 5.1, x + 1.375, 5.4, color=col)
        if i < 2:
            add_arrow(s, x + 2.75, 4.62, x + 3.35, 4.62, label="no", color="grey")
    add_arrow(s, X0 + 2 * 3.35 + 2.75, 4.62, 10.5, 4.62, label="no", color="grey")
    add_text(s, 10.5, 4.37, 2.2, 0.5, "PASS", size=16, bold=True, color="white", fill="green", align="c", anchor="m",
             rounded=True)
    add_text(s, 10.0, 5.1, 2.7, 0.8, ["**Reads:** dq_results (CUSTOM + GX)", "**Never:** anomaly_results"],
             size=12, fill="lt_grey", inset=0.06)
    add_callout(s, "Anomaly scores never enter decide_gate(): a normal score cannot rescue a CRITICAL failure.",
                y=6.0, h=0.55, size=17)
    set_notes(s, """TUJUAN: Peserta tahu tepat input dan logika keputusan gate, dan bahwa hasil anomali tidak ikut.
PEMBUKA: "Semua kontrol sebelumnya menghasilkan sinyal. Hanya satu fungsi yang memutuskan publikasi."
CARA MEMBACA KODE: Sebelum potongan ini, decide_gate() membaca hasil GX dari monitoring.dq_results (rule_engine 'GX') dan mengumpulkan: critical = rule custom + expectation GX yang gagal dengan severity di block_on (default [CRITICAL]; custom memakai severity SETELAH eskalasi); warnings = rule custom WARNING yang gagal; errors = rule custom ERROR yang gagal. Lalu: ada critical → FAIL; ada warning dan allow_warnings false → FAIL; ada warning/error → PASS_WITH_WARNINGS; selain itu PASS. Kegagalan GX berseverity WARNING tidak memengaruhi keputusan.
POHON KEPUTUSAN: baca kiri ke kanan; 'yes' turun ke hasil, 'no' lanjut ke kanan.
YANG TIDAK DIBACA: monitoring.anomaly_results. Itu sebabnya skenario C tetap SUCCESS walau ditandai, dan skenario B tetap FAIL walau skor anomalinya apa pun.
KONFIGURASI: block_on, allow_warnings, max_error_rate_before_critical, quarantine_on ada di config.yaml › data_quality — asumsi pelatihan, bukan kebijakan MSIG.
TANYAKAN KE PESERTA: "Perusahaan memutuskan WARNING tidak boleh lolos. Apa yang diubah?" (allow_warnings: false — pertanyaan LAB M3.2).
MISKONSEPSI: "Skor anomali normal bisa membatalkan pelanggaran kritis" — tidak pernah.
TRANSISI: Apa yang terjadi pada data yang gagal? Quarantine dan reprocessing.
DURASI: 2 menit""")
    out["gate_code"] = s

    out["demo1"] = demo_slide(
        deck, "Demo 1 — Profiling and rule validation on the latest FULL run", "N. Demonstration",
        objective="profiling only describes; rules + gate decide (PASS_WITH_WARNINGS).",
        prerequisite="Lab M1 FULL run SUCCESS · venv active · terminal at repo root.",
        steps=[("Step 1 — Open file", "VS CODE", "msig_de/quality.py → RULES, evaluate(), decide_gate(); "
                "config.yaml › data_quality"),
               ("Step 2 — Review logic", "VS CODE", "rule fired → escalation (> 5% and ≥ 5 rows) → quarantine → gate; "
                "step08 drops RESTRICTED columns before profiling"),
               ("Step 3 — Execute", "TERMINAL / CLI", "python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py "
                "--run-type FULL"),
               ("Step 4 — Inspect output", "VS CODE", "JSON keys gate, critical, quarantined; open outputs/dq/data_quality_checklist.md"),
               ("Step 5 — Validate", "DATABASE CLIENT", "SELECT rule_id, severity, failed_rows FROM monitoring.dq_results "
                "WHERE run_id = '<run_id>' AND NOT passed;"),
               ("Step 6 — Interpret", "STREAMLIT UI", "F. Monitoring → Profiling & Data Quality: many rules fail, none "
                "CRITICAL → PASS_WITH_WARNINGS"),
               ("Step 7 — Next", "VS CODE", "Exercise M3.3 — CLM_LATE_REPORTING (LAB.md)")],
        size=14, source="17_Praktikum/M3_Data_Quality_Anomaly/LAB.md M3.1–M3.2; 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py")
    set_notes(out["demo1"], """TUJUAN DEMO: Membuktikan bahwa profiling hanya mendeskripsikan, sedangkan rule + gate yang memutuskan.
PERSIAPAN: Lab M1 selesai (run FULL SUCCESS). Jalankan step08 --mode minimal sebelum kelas bila waktu sempit (Demo 1a di slide praktik).
LANGKAH: (1) Buka msig_de/quality.py di VS Code: tunjukkan RULES (33 rule), evaluate() dan decide_gate(); buka config.yaml bagian data_quality. (2) Jelaskan alur rule fired → eskalasi → quarantine → gate; sebutkan bahwa step08 tidak men-SELECT kolom RESTRICTED. (3) Terminal di root repo: python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py --run-type FULL. PERHATIAN: perintah ini menulis ulang monitoring.dq_results, staging.quarantine, dan status _dq_* untuk run tersebut (idempotent per run); warehouse tidak berubah. (4) Baca JSON: gate PASS_WITH_WARNINGS, critical kosong, jumlah quarantined; buka checklist. (5) Validasi dengan query SQL di slide (ganti <run_id> dengan run_id dari output). (6) Streamlit F. Monitoring & Observability → Profiling & Data Quality: tabel rule yang sama. (7) Lanjut ke latihan M3.3.
OUTPUT YANG BENAR: gate PASS_WITH_WARNINGS; critical = []; rule seperti CLM_POLICY_EXISTS/CLM_DUPLICATE_CLAIM_NUMBER gagal tetapi tidak CRITICAL. Angka berbeda antar laptop.
JIKA GAGAL: 'n/a (no rows)' → pastikan memakai --run-type FULL; gate FAIL → ada data rusak dari skenario modul lain (wajar bila skenario M5 sudah dijalankan).
TANYAKAN KE PESERTA: "Rule mana yang paling banyak gagal dan apa action-nya?"
DURASI: 3 menit (bagian dari slot praktik 20 menit)""")

    out["demo2"] = demo_slide(
        deck, "Demo 2 — Anomaly scores, threshold and human review", "N. Demonstration",
        objective="show how a day is scored and flagged, and that the run is not blocked.",
        prerequisite="ACTIVE model batch_anomaly_iforest (step11 --activate before class).",
        steps=[("Step 1 — Open file", "VS CODE", "msig_de/anomaly_model.py → _if_score(), infer(); "
                "msig_de/anomaly.py → statistical_detectors()"),
               ("Step 2 — Review logic", "VS CODE", "score = −decision_function, flag if > model threshold; robust: |z| > 3.5 "
                "or 0 claims; flag → PENDING_REVIEW"),
               ("Step 3 — Execute", "TERMINAL / CLI", "python 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py "
                "(upserts anomaly_results; safe to repeat)"),
               ("Step 4 — Inspect output", "STREAMLIT UI", "F. Monitoring → Anomali & Baseline → batch 2026-07-27"),
               ("Step 5 — Validate", "DATABASE CLIENT", "SELECT detector, anomaly_score, is_anomaly, review_status FROM "
                "monitoring.anomaly_results WHERE batch_date = '2026-07-27';"),
               ("Step 6 — Interpret", "STREAMLIT UI", "robust 13.33 > 3.5 flagged · IF −0.052 < 0.0475 not flagged · run "
                "stays SUCCESS → review, not rejection"),
               ("Step 7 — Next", "TERMINAL / CLI", "LAB M3.5–M3.6, then python 17_Praktikum/cek.py M3 (model ACTIVE, "
                "inference rows > 0)")],
        size=14, source="17_Praktikum/M3_Data_Quality_Anomaly/LAB.md M3.5–M3.6; WORKED_EXAMPLES.md Example C; 12_Application/views/07_anomalies.py")
    set_notes(out["demo2"], """TUJUAN DEMO: Menunjukkan bagaimana satu hari batch diberi skor, kenapa ditandai, dan bahwa run tidak diblok.
PERSIAPAN: Model ACTIVE harus ada. step11 --activate menulis versi baru ke governance.model_registry dan mengubah model ACTIVE — jalankan SEBELUM kelas, bukan di depan peserta. Saat deck ini dibuat, model ACTIVE = v20261202064039 (threshold 0,0475). Jika Anda melatih ulang, threshold dan skor IF akan berbeda; skor robust (rules-v1) tidak berubah.
LANGKAH: (1) Buka _if_score() dan infer(); tunjukkan statistical_detectors(). (2) Ulangi aturan flag. (3) Terminal: python 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py — menulis (upsert) monitoring.anomaly_results; aman diulang; keputusan review manusia dipertahankan. (4) Streamlit F. Monitoring & Observability → Anomali & Baseline, pilih 2026-07-27. (5) Jalankan query SQL di slide (read-only). (6) Interpretasi: lihat slide Worked example C. (7) Lanjut LAB M3.5–M3.6 dan cek.py M3.
OUTPUT YANG BENAR: dua baris untuk 2026-07-27 — robust_seasonal 13,333 true PENDING_REVIEW; isolation_forest −0,052 false NOT_REQUIRED (dengan model v20261202064039).
JIKA GAGAL: model_version NO_ACTIVE_MODEL → step11 belum dijalankan dengan --activate.
TANYAKAN KE PESERTA: "Siapa di organisasi Anda yang seharusnya meninjau PENDING_REVIEW, dan dalam berapa jam?"
DURASI: 3 menit""")

    out["demo3"] = demo_slide(
        deck, "Demo 3 — A blocked batch: tracing gate FAIL in the evidence", "N. Demonstration",
        objective="trace scenario B from failed rules to FAIL, quarantine and an uncommitted watermark.",
        prerequisite="Scenario evidence exists; read-only — do not re-run scenarios in class.",
        steps=[("Step 1 — Open file", "VS CODE", "15_Execution_Evidence/11_scenarios/scenario_B.json → block gate"),
               ("Step 2 — Review logic", "VS CODE", "quality.decide_gate(): failed rule in block_on → FAIL; "
                "pipeline.gate_branch → quarantine_batch"),
               ("Step 3 — Execute", "TERMINAL / CLI", "cat 13_Infrastructure/runtime/runs/inc_20261211T072342_b14c06/gate.json"),
               ("Step 4 — Inspect output", "DATABASE CLIENT", "SELECT rule_id, severity, failed_rows FROM monitoring.dq_results "
                "WHERE run_id = 'inc_20261211T072342_b14c06' AND NOT passed;"),
               ("Step 5 — Validate", "DATABASE CLIENT", "SELECT count(*) FROM monitoring.reconciliation WHERE run_id = "
                "'inc_20261211T072342_b14c06'; → 0"),
               ("Step 6 — Interpret", "STREAMLIT UI", "D → Step 5–13 per Run ID: 4 critical rules → FAIL → BLOCKED; "
                "watermark not committed"),
               ("Step 7 — Next", "VS CODE", "M4: monitor these signals (alerts, Grafana); M5: incident + LLM diagnosis")],
        size=14, source="WORKED_EXAMPLES.md Example B; 15_Execution_Evidence/11_scenarios/scenario_B.json; msig_de/quality.py; msig_de/pipeline.py")
    set_notes(out["demo3"], """TUJUAN DEMO: Menelusuri batch yang diblok dari rule yang gagal sampai watermark yang tidak di-commit, hanya dengan membaca evidence (read-only).
PERSIAPAN: Tidak perlu menjalankan skenario (step20 menulis ke source/staging/warehouse; jangan jalankan di kelas). Semua file dan baris database sudah ada.
LANGKAH: (1) Buka scenario_B.json, tunjukkan blok gate: decision FAIL, 4 critical_rules, quarantined_records 27. (2) Tunjukkan decide_gate() dan gate_branch di pipeline.py. (3) Terminal: cat gate.json run B (isi sama dengan blok gate). (4) Query dq_results run B: CLM_AMOUNT_POSITIVE dan CLM_STATUS_VALID CRITICAL 13/72, CLM_POLICY_EXISTS ERROR 1/72, dua expectation GX CRITICAL. (5) Query reconciliation → 0 baris, bukti commit_watermark tidak dijalankan. (6) Streamlit D. End-to-End Pipeline Execution → Step 5–13 per Run ID, pilih run inc_20261211T072342_b14c06: cabang quarantine_batch. (7) Jembatan ke M4/M5.
OUTPUT YANG BENAR: angka sama dengan slide Worked example B.
TANYAKAN KE PESERTA: "Bagaimana kita yakin data run B tidak hilang setelah upstream diperbaiki?" (watermark tidak maju; run recovery mengekstrak ulang perubahan yang sama).
DURASI: 3 menit""")
    return out


# ============================================================================================ notes
NOTES_OLD = {
    21: """TUJUAN: Peserta memahami baseline historis dan rentang harapan dinamis.
PEMBUKA: "Biasanya ~1.000 klaim per hari (ilustrasi). Hari ini 100 — feed terlambat? Besok 10.000 — kirim ulang atau kejadian massal? Keduanya perlu dicek."
KONSEP: Baseline = perilaku referensi dari hari-hari SEBELUMNYA (shift(1), tanpa look-ahead). Threshold tetap ditentukan bisnis (contoh proyek: rate kualitas > 10% di robust_seasonal). Threshold dinamis dihitung dari histori dan bergerak bersama data — tidak butuh ML.
CARA MEMBACA CHART (data nyata, dihitung ulang read-only 2026-12-13 dari monitoring.batch_metrics): garis biru = kedatangan klaim harian; garis gelap = rata-rata 28 hari sebelumnya; garis abu = MA + 3 SD; garis oranye = median hari-sama 4 minggu. 27 Juli (116 klaim) melampaui pita atas; 28 Juli (0 klaim) jatuh jauh di bawah baseline hari-sama (34,5). Keduanya injeksi skenario C. Lonjakan (~116) dan hari nol yang terlihat di awal Juli (4–5 Jul) adalah injeksi skenario C dari run SEBELUMNYA (data sintetis yang dijalankan ulang); evidence terbaru memakai 27–28 Juli.
MASKING: setelah lonjakan, SD 28 hari ikut membesar sehingga pita atas melebar; hari ekstrem berikutnya lebih sulit ditandai. Itu alasan slide 'z-score is masked'.
CATATAN DATA: nilai 19–24 Juli identik (37 klaim) karena simulator dijalankan berulang dengan seed tetap oleh test — artefak data sintetis, bukan bug pipeline (WORKED_EXAMPLES C.6).
TANYAKAN KE PESERTA: "Kenapa baseline hari-sama (oranye) lebih masuk akal untuk klaim daripada rata-rata 28 hari?" (pola mingguan: Minggu sepi, Senin ramai).
MISKONSEPSI: "Histori otomatis bersih" — histori bisa sudah berisi anomali dan mencemari baseline.
TRANSISI: Bagaimana mengukur 'seberapa jauh' dari normal? Z-score.
DURASI: 3 menit""",
    23: """TUJUAN: Peserta paham statistik robust dan bisa mengikuti perhitungan proyek pada evidence terbaru.
PEMBUKA: "Median dan kuartil tidak terpengaruh beberapa nilai ekstrem. Mari hitung skor robust untuk dua hari skenario C."
KONSEP: IQR = Q3 − Q1 (sebaran 50% data tengah); pagar Tukey Q1 − 1,5·IQR dan Q3 + 1,5·IQR. MAD = median |x − median|; dikalikan 1,4826 agar sebanding dengan SD pada data normal. Ambang robust z 3,5 mengikuti rekomendasi Iglewicz & Hoaglin.
IQR (kiri, global, ilustratif): seluruh 581 hari: Q1 24, median 32, Q3 39, IQR 15, pagar atas 61,5 → 116 jauh di luar. Proyek sendiri (rolling_iqr) memakai 28 hari sebelumnya saja.
ROBUST SEASONAL (kanan, evidence scenario_C.json): baseline = median volume hari-sama 4 minggu sebelumnya; skala = max(1,4826·MAD, √baseline) — lantai √baseline mencegah pembagian dengan angka ~0 pada hari bervolume kecil.
27 Juli: 4 Senin sebelumnya 41, 32, 35, 37 → baseline 36, MAD 2,5 → 1,4826×2,5 = 3,71 < √36 = 6 → skala 6 → (116 − 36)/6 = 13,33 > 3,5 → ditandai, PENDING_REVIEW.
28 Juli: baseline 34,5, MAD 3,0 → 4,45 < √34,5 = 5,87 → (0 − 34,5)/5,87 = −5,87 → |z| > 3,5 → ditandai (hari tanpa kedatangan juga selalu ditandai).
SUMBER: scenario_C.json (robust 13,333 dan 5,874; run tetap SUCCESS) dan WORKED_EXAMPLES.md Example C.5.
TANYAKAN KE PESERTA: "Kenapa skala tidak memakai MAD saja?" (MAD bisa sangat kecil → skor meledak; lantai √baseline menstabilkan).
MISKONSEPSI: "Skor 13,33 artinya 13 kali lebih anomali" — itu jarak dalam satuan skala robust, bukan rasio.
TRANSISI: Bandingkan langsung z-score biasa dan robust pada dua hari yang sama.
DURASI: 3 menit""",
    28: f"""TUJUAN: Peserta membaca distribusi skor aktual dan posisi threshold model ACTIVE.
PEMBUKA: "Ini semua hari yang diberi skor oleh model yang sedang ACTIVE. Perhatikan: sebagian besar skor negatif."
CARA MEMBACA CHART: Histogram {DATA['days_scored']} hari (setelah warm-up), skor = −decision_function dari model v20261202064039, dihitung ulang read-only pada 2026-12-13. Batang abu = jauh di bawah threshold; batang amber = bin yang memuat threshold 0,0475; batang merah = di atas threshold. {DATA['if_flagged']} hari ditandai (sama dengan jumlah is_anomaly di monitoring.anomaly_results untuk detector isolation_forest).
PARAMETER: n_estimators 300 = jumlah pohon; max_samples auto = min(256, n) per pohon; contamination auto = offset −0,5; random_state 42 = reproducible untuk audit; threshold_quantile 0,95.
TABEL ARAH SKOR: ringkasan slide sebelumnya — score_samples rendah = abnormal; decision_function negatif = outlier; predict −1/+1 (tidak dipakai); skor proyek = −decision_function.
THRESHOLD MILIK VERSI MODEL: threshold 0,0475 dihitung saat training (2 Des 2026) dari batch_metrics saat itu dan disimpan di artefak. Jika 410 hari training diberi skor ulang dengan batch_metrics hari ini, kuantil 0,95 = 0,0440 — berbeda karena metrik beberapa hari dihitung ulang setelah skenario. Threshold tidak berubah sampai model dilatih ulang dan diaktifkan.
TANYAKAN KE PESERTA: "Kenapa kebanyakan hari bernilai negatif?" (kebanyakan hari normal; negatif = sisi normal).
MISKONSEPSI: "Skor anomali = probabilitas" — bukan; tidak ada kalibrasi peluang.
TRANSISI: Kenapa Isolation Forest dan bukan algoritma lain? (opsional) — lalu training vs inference.
DURASI: 1,5 menit""",
    32: f"""TUJUAN: Peserta memahami trade-off threshold: sensitivitas vs beban investigasi.
PEMBUKA: "Threshold bukan angka ajaib; itu keputusan operasional."
CARA MEMBACA CHART: Untuk model ACTIVE, 410 skor hari training diberi skor ulang (read-only, 2026-12-13); threshold dipasang di kuantil 0,90 / 0,95 / 0,99 ({DATA['quantiles_rescored']['0.9'][0]} / {DATA['quantiles_rescored']['0.95'][0]} / {DATA['quantiles_rescored']['0.99'][0]}), lalu dihitung berapa dari {DATA['days_scored']} hari yang akan menjadi alert: {DATA['quantiles_rescored']['0.9'][1]} / {DATA['quantiles_rescored']['0.95'][1]} / {DATA['quantiles_rescored']['0.99'][1]}. Tanpa label. Dari 59 ke 7 alert = beban investigasi berbeda ~8 kali. (Threshold tersimpan di artefak = 0,0475 → 25 hari.)
KONSEP: Threshold lebih rendah → lebih sensitif, lebih banyak alarm palsu, alert fatigue. Lebih tinggi → lebih sedikit alert, lebih banyak masalah terlewat.
KETERBATASAN & KONTROL: histori kotor, perilaku normal berubah, musiman, observasi sedikit, model tidak menjelaskan akar masalah, drift. Kontrol: monitoring, umpan balik manusia, review threshold, retraining terkontrol, versioning model.
TANYAKAN KE PESERTA: "Berapa alert per minggu yang realistis untuk tim Anda?"
MISKONSEPSI: "Ada threshold universal" — tidak ada.
TRANSISI: Cek pemahaman bagian anomali.
DURASI: 1,5 menit""",
    34: """TUJUAN: Peserta melihat semua komponen bekerja bersama, dengan bukti eksekusi terbaru (11 Des 2026).
PEMBUKA: "Tiga hari bisnis simulasi, tiga perilaku berbeda, satu pipeline yang sama."
KONSEP: Telusuri arsitektur kiri ke kanan, lalu tiga skenario:
A (25 Juli, run inc_20261211T072338_5d9da6): batch normal; 87 klaim diekstrak, 0 dikarantina, 87 dipublikasikan; rekonsiliasi PASS; scenario_A.json 4/4 checks.
B (26 Juli, run inc_20261211T072342_b14c06): simulator memberi peluang ~35% tiap klaim baru menjadi negatif/status invalid (13 dari 32 klaim baru; 72 baris termasuk update); 13/72 = 18,06% > 5% → ERROR naik ke CRITICAL; + 2 expectation GX CRITICAL; gate FAIL; run BLOCKED; incident + diagnosis LLM (M5); scenario_B.json 9/9.
C (27–28 Juli): spike 116 vs baseline 36 → robust 13,33 (IF −0,052 tidak menandai); missing batch 0 vs 34,5 → robust 5,87 dan IF 0,061 menandai; run tetap SUCCESS → PENDING_REVIEW + alert; scenario_C.json 8/8.
TEKNOLOGI: PostgreSQL 16 lokal; target Supabase siap di kode tetapi BLOCKED_BY_CREDENTIALS. Orkestrasi Airflow dibahas di M5.
TANYAKAN KE PESERTA: "Skenario mana yang paling berbahaya bila tidak ada kontrol?"
MISKONSEPSI: "Skenario C gagal karena ada anomali" — tidak, run SUCCESS; anomali menunggu review.
TRANSISI: Saatnya demonstrasi dan praktik.
DURASI: 1,5 menit""",
    35: """TUJUAN: Praktik terpandu yang realistis untuk 20 menit; nomor demo sama dengan slide Demo 1–3.
PEMBUKA: "LAB.md dirancang ±90 menit. Di slot ini trainer mendemokan langkah berat, peserta mengerjakan satu latihan inti: M3.3."
PEMBAGIAN WAKTU: 0–3 Demo 1a profiling (step08 --mode minimal, buka claims_full.html); 3–6 Demo 1b rules + gate (step10 --run-type FULL, buka checklist); 6–15 peserta mengerjakan M3.3 (rule CLM_LATE_REPORTING) lalu step05 --simulate 1 + step10; 15–18 Demo 2 statistik + IF (step11 --activate sebelum kelas, step12); 18–20 Demo 3 + cek.py M3 + diskusi. M3.4 sebagai tindak lanjut.
PERINTAH (LAB.md, terminal di root repo, venv aktif): python 06_Data_Quality_Anomaly_Detection/step08_profile_data.py --mode minimal; python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py --run-type FULL; python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1; python 06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py --activate; python 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py; python 17_Praktikum/cek.py M3. Chip di kanan tiap baris = tempat menjalankan (TERMINAL / CLI) atau membuka file (VS CODE).
DAMPAK DATABASE: step10 menulis ulang dq_results/quarantine untuk run itu; step05 --simulate 1 menulis 1 hari simulasi + 1 run incremental sampai warehouse; step11 --activate mengganti model ACTIVE; step12 upsert anomaly_results.
HASIL UJI COBA LAB.md: CLM_LATE_REPORTING gagal pada 11 klaim, gate tetap PASS_WITH_WARNINGS, klaim tetap terbit; cek.py M3: 10 lulus. Angka peserta akan berbeda.
KATA KUNCI: Jangan menampilkan folder kunci/, file .env, atau 02_Synthetic_Data/trainer_only/ di proyektor. MSIG_EXTRA_RULES tetap aktif sampai baris di .env dihapus/dikomentari.
TROUBLESHOOTING (LAB.md): 'rule ikut dievaluasi pipeline' gagal → baris MSIG_EXTRA_RULES belum ada atau incremental belum dijalankan; checklist 'n/a (no rows)' → pakai --run-type FULL atau --simulate 1.
TRANSISI: Output dari semua ini: Data Quality Checklist.
DURASI: 20 menit""",
    37: """TUJUAN: Merangkum modul dan menguji pemahaman inti.
PEMBUKA: "Empat kata yang kita bawa ke M4: Understand, Define, Detect, Protect."
RANGKUMAN: Understand = profiling (observasi, bukan keputusan). Define = rule-based validation (Rule ID, severity, action, eskalasi). Detect = statistik + AI (robust seasonal, Isolation Forest; skor bukan probabilitas). Protect = quality gate (hanya rule yang memutuskan; anomali → review manusia).
CARA MEMANDU KNOWLEDGE CHECK: Tampilkan lima pertanyaan, beri peserta 1 menit, minta jawaban singkat dari beberapa peserta, lalu konfirmasi. Jawaban yang disarankan ada di M3_Trainer_Teaching_Guide.md §9 (tidak ditulis di notes karena deck ikut paket peserta).
OUTPUT RESMI: Data Quality Checklist (slide sebelumnya; template + contoh di M3_Data_Quality_Checklist.md).
TRANSISI: Kita sekarang bisa menilai kualitas data dan mendeteksi perilaku tidak biasa. Tetapi kontrol ini harus berjalan andal setiap kali pipeline dieksekusi. Pertanyaan berikutnya: bagaimana memonitor kesehatan seluruh pipeline, mengenali kegagalan, mengirim alert, dan mencegah insiden? Itulah M4 — Pipeline Reliability.
DURASI: 3 menit""",
}

NOTES_EXTRA = {
    1: "PEMBUKA: \"Siapa di sini pernah melihat dashboard yang angkanya salah padahal job-nya hijau?\"\nTANYAKAN KE PESERTA: minta satu contoh nyata (tanpa data rahasia).",
    2: "PEMBUKA: \"Pipeline kita sudah jalan (M1) dan SQL kita sudah benar (M2). Apakah itu cukup?\"\nTANYAKAN KE PESERTA: \"Dari delapan kotak di atas, mana yang paling sering dilupakan tim Anda?\"\nMISKONSEPSI: \"Data quality = cleansing\" — cleansing hanya satu aktivitas.",
    3: "PEMBUKA: \"Query benar + data salah = angka salah, dengan status hijau.\"\nTANYAKAN KE PESERTA: \"Siapa yang bertanggung jawab bila dashboard salah tetapi job SUCCESS?\"",
    4: "PEMBUKA: \"Data sintetis proyek sengaja diberi masalah yang terdokumentasi — mari lihat jumlahnya.\"\nTANYAKAN KE PESERTA: \"Masalah mana yang paling mahal bila lolos ke laporan regulator?\"",
    5: "PEMBUKA: \"Data yang sama bisa 'bagus' untuk satu laporan dan 'buruk' untuk keputusan lain.\"\nTANYAKAN KE PESERTA: \"Untuk laporan apa total klaim bulanan sudah cukup?\"",
    6: "PEMBUKA: \"Tujuh dimensi, masing-masing dengan cara ukur dan kontrol proyek.\"\nTANYAKAN KE PESERTA: \"Dimensi mana yang TIDAK bisa dibuktikan hanya dari data itu sendiri?\" (accuracy).",
    7: "PEMBUKA: \"Satu nilai, satu baris, satu tabel, satu hari kiriman — empat level berbeda.\"\nTANYAKAN KE PESERTA: \"Bisakah semua baris valid tetapi batch tetap bermasalah?\" (ya: 0 klaim atau 116 vs baseline 36).\nCATATAN DATA: angka batch diperbarui ke evidence skenario C terbaru (27 Juli 2026: 116 klaim vs baseline hari-sama 36).",
    8: "PEMBUKA: \"Ini perbedaan paling penting di modul: invalid ≠ unusual.\"\nTANYAKAN KE PESERTA: \"Klaim DEATH sebesar sum assured — invalid atau unusual?\"",
    9: "PEMBUKA: \"Empat checkpoint, bukan satu pemeriksaan besar di akhir.\"\nTANYAKAN KE PESERTA: \"Kenapa watermark hanya di-commit setelah rekonsiliasi?\"",
    10: "PEMBUKA: \"Sebelum menulis rule, kenali datanya — tetapi profil tidak memutuskan apa pun.\"\nTANYAKAN KE PESERTA: \"'0,5% claim_type kosong' — itu observasi atau keputusan?\"",
    11: "PEMBUKA: \"Lima klaim: 5, 7, 8, 10, 500 juta. Berapa rata-ratanya? Berapa mediannya?\"\nTANYAKAN KE PESERTA: \"Mana yang lebih jujur menggambarkan klaim tipikal?\"\nCATATAN DATA: statistik kedatangan harian diperbarui dari monitoring.batch_metrics (581 hari, read-only 2026-12-13).",
    12: "PEMBUKA: \"Setiap metrik butuh definisi, rumus, satuan, dan denominator.\"\nTANYAKAN KE PESERTA: \"Duplikat menurut YData 0, menurut bisnis 153 — mana yang benar?\" (tergantung grain).",
    13: "PEMBUKA: \"Ini laporan YData asli dari proyek. Kita belajar membacanya, bukan sekadar menjalankannya.\"\nTANYAKAN KE PESERTA: \"Kenapa diagnosis_code tidak ada di laporan?\" (RESTRICTED dibuang sebelum profiling).",
    14: "PEMBUKA: \"Temuan profil bukan rule. Rule butuh investigasi, diskusi bisnis, dan persetujuan.\"\nTANYAKAN KE PESERTA: \"Siapa yang berhak memutuskan claim_type wajib atau tidak?\"",
    15: "PEMBUKA: \"Sembilan jenis rule, semuanya ada contohnya di katalog proyek.\"\nTANYAKAN KE PESERTA: \"CLM_LATE_REPORTING (Lab M3.3) masuk jenis yang mana?\" (cross-field / timeliness).",
    16: "PEMBUKA: \"Rule teknis bisa diturunkan dari contract; rule bisnis butuh pemilik.\"\nTANYAKAN KE PESERTA: \"Bolehkah GenAI langsung menambahkan rule ke pipeline?\" (tidak: AI drafts, humans approve, pipeline enforces).\nMISKONSEPSI: \"Rule yang lebih ketat selalu lebih aman\" — rule salah bisa mengkarantina data sah.",
    17: "PEMBUKA: \"Great Expectations: deklaratif, per batch, dengan toleransi mostly.\"\nTANYAKAN KE PESERTA: \"Kalau 20 baris di luar rentang tetapi success = true, apakah baris itu terbit?\" (tidak — custom rule mengkarantinanya).",
    18: "PEMBUKA: \"Slide referensi — pilih alat berdasarkan lokasi data, kompleksitas, dan pelaporan.\"\nTANYAKAN KE PESERTA: \"Rekonsiliasi paling murah dikerjakan di mana?\" (SQL di database).",
    19: "PEMBUKA: \"Banyak rule gagal, tetapi gate PASS_WITH_WARNINGS. Kenapa?\"\nTANYAKAN KE PESERTA: \"Apa yang membuat ERROR menjadi CRITICAL?\" (> 5% DAN ≥ 5 baris — dibahas detail dua slide lagi).",
    20: "PEMBUKA: \"Anomali bukan satu jenis: point, contextual, collective.\"\nTANYAKAN KE PESERTA: \"Drift +60% selama 61 hari — kenapa sulit ditangkap detektor titik?\"\nCATATAN DATA: contoh point diperbarui ke 27 Juli 2026 (116 vs baseline 36, scenario_C.json).",
    22: "PEMBUKA: \"Z-score = jarak dari normal dalam satuan simpangan baku.\"\nTANYAKAN KE PESERTA: \"Apa yang terjadi pada σ bila ada satu hari ekstrem di jendela?\" (membesar → masking).",
    24: "PEMBUKA: \"Statistik sering cukup. ML berguna bila kombinasi metrik yang aneh.\"\nTANYAKAN KE PESERTA: \"Titik merah di tengah awan — kenapa ditandai?\" (kombinasi atau fitur rate yang tidak tampil di dua sumbu ini).",
    25: "PEMBUKA: \"Tentukan dulu pertanyaannya: klaim aneh, batch aneh, atau pipeline aneh?\"\nTANYAKAN KE PESERTA: \"Apakah model M3 bisa dipakai mendeteksi fraud per klaim?\" (tidak; itu tujuan lain, M5).",
    26: "PEMBUKA: \"Model tidak melihat klaim; model melihat satu baris per hari.\"\nTANYAKAN KE PESERTA: \"Berapa baris training yang tersisa dari ~18 ribu klaim?\" (410 hari).\nCATATAN DATA: baris contoh diperbarui ke 27/28 Juli 2026, dihitung ulang read-only dengan build_features().",
    27: "PEMBUKA: \"Titik yang aneh cepat terpisah sendirian oleh potongan acak.\"\nTANYAKAN KE PESERTA: \"Kenapa butuh banyak pohon, bukan satu?\" (potongan acak → rata-rata stabil).",
    29: "PEMBUKA: \"Slide opsional: tidak ada algoritma yang selalu terbaik.\"\nTANYAKAN KE PESERTA: \"Data kita punya pola mingguan kuat — metode mana yang paling eksplisit menanganinya?\"",
    30: "PEMBUKA: \"Training sesekali, inference setiap run — dua fase yang berbeda.\"\nTANYAKAN KE PESERTA: \"Kenapa model tidak dilatih ulang di setiap run?\" (stabil, berversi, dapat diaudit).\nMISKONSEPSI: \"Inference boleh menghitung fitur sedikit berbeda\" — fitur harus identik dan urutannya sama (disimpan di artefak).",
    31: "PEMBUKA: \"Hasil jujur: di proyek ini statistik robust mengalahkan Isolation Forest.\"\nTANYAKAN KE PESERTA: \"Kenapa F1 test (4 anomali) tidak boleh disimpulkan berlebihan?\"\nCATATAN DATA: kalimat skenario C diperbarui ke evidence 11 Des 2026 (27/28 Juli).",
    33: "PEMBUKA: \"Gate memutuskan; quarantine menyimpan bukti.\"\nTANYAKAN KE PESERTA: \"Kenapa data gagal tidak boleh dihapus diam-diam?\" (audit dan investigasi).",
    36: "PEMBUKA: \"Checklist menghubungkan requirement tertulis dengan kontrol yang benar-benar dieksekusi.\"\nTANYAKAN KE PESERTA: \"Untuk tugas presentasi, tiga rule mana yang paling penting bagi bisnis menurut Anda?\" (contoh pilihan ada di panduan trainer).",
    38: "PEMBUKA: tidak dibacakan; tunjukkan bahwa semua sumber bisa diverifikasi.\nTANYAKAN KE PESERTA: —",
}


if __name__ == "__main__":
    p = build()
    print(f"wrote {p.relative_to(ROOT)}")

    # --- versi Bahasa Indonesia (GUIDE_PPT ADDENDUM): layout identik, hanya teks slide diterjemahkan; notes tetap
    from translate_deck import build_id  # noqa: E402
    EN_PATH, BUILD_DIR = OUT, HERE
    ID_PATH = OUT.with_name(OUT.stem + "_ID.pptx")
    build_id(EN_PATH, BUILD_DIR / "id_translations.json", ID_PATH)
    print(f"wrote {ID_PATH.relative_to(ROOT)}")
