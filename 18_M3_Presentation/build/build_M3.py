"""build_M3.py — membangun deck M3 (Data Quality & Anomaly Detection) dari baseline, versi ringkas ≤ 40 slide.

Jalankan dari root repo (python3 sistem, python-pptx 1.0.2):
    python3 18_M3_Presentation/build/build_M3.py

Input  : build/baseline/M3_Data_Quality_and_Anomaly_Detection_MSIG.pptx (JANGAN diubah)
         build/data/m3_chart_data.json  (snapshot read-only dari monitoring.batch_metrics + model ACTIVE,
                                         dibuat oleh build/extract_m3_data.py)
         build/data/m3_notes_v58.json   (speaker notes versi 58 slide yang sudah dikoreksi; detail slide yang
                                         digabung dipindah ke notes slide pengganti — tidak ada fakta yang hilang)
         build/id_translations.json     (kamus EN→ID untuk deck _ID)
Output : 18_M3_Presentation/M3_Data_Quality_and_Anomaly_Detection_MSIG.pptx      (English, 40 slide)
         18_M3_Presentation/M3_Data_Quality_and_Anomaly_Detection_MSIG_ID.pptx   (Bahasa Indonesia, layout identik)

Aturan tipografi (GUIDE_PPT ADDENDUM 3): judul 30 pt satu baris; body 18–20 pt; tabel/kode/diagram ≥ 16 pt; hanya
chip, legenda, label section, footer/source, dan nomor slide boleh < 16 pt. Baseline hanya dipakai untuk cover dan
empat slide chart native (data chart diganti snapshot terbaru); semua teks di slide chart dibangun ulang.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "18_Presentation_Tools"))

from pptx.chart.data import CategoryChartData, XyChartData  # noqa: E402

from msig_deck import (X0, CONTENT_W, Deck, add_arrow, add_callout, add_card, add_chip, add_code,  # noqa: E402
                       add_flow, add_legend, add_node, add_table, add_text, bump_min_font, rgb, replace_in_slide,
                       set_notes)

BASE = HERE / "baseline" / "M3_Data_Quality_and_Anomaly_Detection_MSIG.pptx"
OUT = ROOT / "18_M3_Presentation" / "M3_Data_Quality_and_Anomaly_Detection_MSIG.pptx"
DATA = json.loads((HERE / "data" / "m3_chart_data.json").read_text())
V58 = {int(k): v for k, v in json.loads((HERE / "data" / "m3_notes_v58.json").read_text()).items()}
EMU = 914400
SRC_BM = "monitoring.batch_metrics + ACTIVE model v20261202064039, recomputed read-only (build/extract_m3_data.py)"
B = 18   # ukuran body standar
TB = 16  # ukuran tabel / diagram


# ----------------------------------------------------------------------------------------------- helpers lokal
def rep(slide, old, new, n=1):
    """replace_in_slide yang gagal keras bila jumlah paragraf yang cocok ≠ n."""
    return replace_in_slide(slide, old, new, count_required=n)


def set_title(slide, text):
    """Ganti judul placeholder, pertahankan format run pertama."""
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


def strip_to_chart(slide):
    """Hapus semua shape kecuali judul, nomor slide, label section, source, dan chart — teks dibangun ulang ≥ 16 pt."""
    for sh in list(slide.shapes):
        keep = sh.has_chart or (sh.is_placeholder and sh.placeholder_format.type in (1, 3, 13))
        if sh.has_text_frame and not sh.is_placeholder:
            top = sh.top / EMU
            keep = keep or top < 0.45 or abs(top - 6.68) < 0.05
        if not keep:
            sh._element.getparent().remove(sh._element)


def tag(slide, label, x=10.55, y=0.2, w=2.15):
    """Chip evidence/konteks di pojok kanan atas."""
    return add_chip(slide, x, y, label, w=w, size=11)


def reorder(deck, ordered):
    """Susun ulang seluruh deck mengikuti list objek slide `ordered` (harus memuat semua slide)."""
    lst = deck.prs.slides._sldIdLst
    rid = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
    by_part = {deck.prs.slides.part.related_part(el.get(rid)): el for el in lst}
    els = [by_part[s.part] for s in ordered]
    assert len(els) == len(lst), f"reorder: {len(els)} ≠ {len(lst)}"
    for el in list(lst):
        lst.remove(el)
    for el in els:
        lst.append(el)


DROP = ("TUJUAN", "CARA MEMBACA", "VISUAL", "TRANSISI", "DURASI", "PEMBUKA")


def notes(slide, head, *v58_ids, full=False):
    """Speaker notes = blok baru (head) + detail dari slide versi 58 yang digabung ke slide ini.
    full=True: pakai notes versi 58 apa adanya (slide yang sama, hanya tipografi/ringkasan berubah) + head di akhir."""
    if full:
        assert len(v58_ids) == 1
        txt = V58[v58_ids[0]].rstrip()
        if head:
            txt = txt + "\n" + head.strip()
        set_notes(slide, txt)
        return
    parts = [head.strip()]
    if v58_ids:
        parts.append("DETAIL TAMBAHAN (dipindah dari slide yang digabung, versi 58 slide #"
                     + ", #".join(map(str, v58_ids)) + "):")
        for k in v58_ids:
            for ln in V58[k].split("\n"):
                s = ln.strip()
                if s and not s.startswith(DROP):
                    parts.append(s)
    set_notes(slide, "\n".join(parts).replace("slide 10 dan 49", "slide 6 dan 31"))


def demo(deck, title, *, objective, prerequisite, steps, source):
    """Slide demo 7 langkah (spec §11) dengan ukuran ≥ 16 pt (demo_slide bawaan memakai 15 pt)."""
    s = deck.new_slide(title, "N. Demonstration", source=source)
    add_text(s, X0, 1.3, 6.0, 0.66, f"**Objective:** {objective}", size=TB, fill="lt_blue", rounded=True, anchor="m",
             inset=0.08)
    add_text(s, 6.75, 1.3, 5.95, 0.66, f"**Prerequisite:** {prerequisite}", size=TB, fill="lt_amber", rounded=True,
             anchor="m", inset=0.08)
    top, row = 2.0, 0.65
    for i, (lab, chip, instr) in enumerate(steps):
        yy = top + i * row
        add_text(s, X0, yy, 2.05, row - 0.04, lab, size=TB, bold=True, color="white", fill="teal", anchor="m",
                 rounded=True, inset=0.04)
        add_chip(s, 2.75, yy + (row - 0.36) / 2, chip, w=1.95, size=11)
        add_text(s, 4.8, yy, 7.9, row - 0.04, instr, size=TB, anchor="m", fill="light", inset=0.04)
    return s


# ============================================================================================ build
def build() -> Path:
    deck = Deck(BASE)
    old = {i + 1: s for i, s in enumerate(deck.slides)}
    keep_old = {1, 21, 24, 28, 32}
    S = {}
    S.update(old_slides(old))
    for k, s in old.items():
        if k not in keep_old:
            deck.delete(s)
    S.update(part_intro(deck))
    S.update(part_rules(deck))
    S.update(part_anomaly(deck))
    S.update(part_gate_demo(deck))
    S.update(part_close(deck))
    order = ["cover", "objectives", "business", "dq_fit", "invalid", "five", "one_batch", "checkpoints",
             "profiling", "finding_rule", "rule_types", "rule_code", "rule_sample", "late", "gx", "escalation",
             "example_b", "baseline", "z_robust", "scatter", "features", "split", "iforest", "sign", "quantile",
             "hist", "train_infer", "example_c", "performance", "calib", "gate_code", "quarantine",
             "demo1", "demo2", "demo3", "kc", "lab", "checklist", "takeaways", "references"]
    assert len(order) == len(set(order)) == len(S) <= 40, (len(order), len(S))
    reorder(deck, [S[k] for k in order])
    set_durations(deck)
    return deck.save(OUT)


# Menit per slide pada jalur 90 menit (urutan final, 40 slide). Demo 33–35 berjalan di dalam slot praktik (slide 37).
DUR_90 = [0.5, 2, 2, 2, 2, 2.5, 2, 2, 2.5, 2, 1.5, 2, 2, 2.5, 2, 2.5, 2.5, 2, 2.5, 2, 2, 2, 2, 2, 2, 1.5, 2,
          2.5, 2, 1.5, 2, 1.5, 0, 0, 0, 3, 20, 1.5, 1.5, 0]
DEMOS, REFS = {33, 34, 35}, {40}


def set_durations(deck):
    """Tulis baris DURASI di notes sesuai rencana 90 menit (sama dengan Trainer guide §3)."""
    assert len(DUR_90) == len(deck.slides) and abs(sum(DUR_90) - 90) < 1e-9, (len(DUR_90), sum(DUR_90))
    for i, sl in enumerate(deck.slides, 1):
        txt = f"{DUR_90[i - 1]:g}".replace(".", ",") + " menit"
        if i in DEMOS:
            txt = "0 menit tambahan — dijalankan di dalam slot praktik 20 menit (slide 37), ±3 menit"
        elif i in REFS:
            txt = "0 menit (referensi; tunjukkan hanya bila ditanya)"
        tf = sl.notes_slide.notes_text_frame
        body = re.sub(r"\n?DURASI:[^\n]*", "", tf.text).rstrip()
        tf.text = body + "\nDURASI: " + txt


# ============================================================================================ slide baseline
def old_slides(o):
    """Cover + empat slide chart native dari baseline: data chart = snapshot terbaru; teks dibangun ulang ≥ 16 pt."""
    out = {}
    c = o[1]
    bump_min_font(c, 16, skip_footer=False)
    set_notes(c, V58[1])
    out["cover"] = c

    # --- baseline chart (v58 #30) + jenis anomali (v58 #29)
    s = o[21]
    rep(s, "outputs/anomaly/anomaly_training_scores.csv (latest V1 training output)", SRC_BM)
    strip_to_chart(s)
    set_title(s, "Baselines: what normal looks like for each day")
    cb = DATA["chart_baseline"]
    ch = chart_of(s)
    cd = CategoryChartData()
    cd.categories = cb["cats"]
    cd.add_series("Daily claim arrivals", cb["count"])
    cd.add_series("28-day moving average (past days)", cb["ma"])
    cd.add_series("Upper range: MA + 3 SD", cb["upper"])
    cd.add_series("Same-weekday median (4 weeks)", cb["seasonal"])
    ch.replace_data(cd)
    set_chart_title(ch, "Actual synthetic batch metrics, 8 Jun – 4 Aug 2026")
    add_text(s, X0, 5.95, 8.3, 0.5, "▲ 27 Jul: 116 vs baseline 36     ▼ 28 Jul: 0 vs baseline 34.5", size=TB,
             bold=True, color="red")
    add_card(s, 9.15, 1.35, 3.55, 1.55, "Fixed threshold", "Set by the business, e.g. quality rate > 10%",
             accent="navy", title_size=TB, body_size=B)
    add_card(s, 9.15, 3.05, 3.55, 1.55, "Dynamic threshold", "Computed from past days; moves with the data",
             accent="teal", title_size=TB, body_size=B)
    add_text(s, 9.15, 4.75, 3.55, 1.75, ["**Anomaly types**", "point · contextual (weekday) · collective (drift)"],
             size=B, fill="lt_grey", rounded=True, inset=0.1)
    notes(s, """TUJUAN: Peserta memahami baseline historis, threshold tetap vs dinamis, dan tiga jenis anomali.
PEMBUKA: "Biasanya ~32 klaim per hari. Hari ini 116 — kirim ulang atau kejadian massal? Besok 0 — feed hilang?"
CARA MEMBACA CHART: biru = kedatangan klaim harian; gelap = rata-rata 28 hari sebelumnya; abu = MA + 3 SD; oranye = median hari-sama 4 minggu. 27 Juli (116) menembus pita atas; 28 Juli (0) jatuh jauh di bawah baseline 34,5. Kartu kanan: threshold tetap ditentukan bisnis, threshold dinamis dihitung dari histori. Kotak bawah: point (satu hari ekstrem), contextual (normal di hari Senin, aneh di hari Minggu → baseline hari-sama), collective (drift +60% selama 61 hari tanpa satu hari pun ekstrem).
CATATAN DATA: lonjakan (~116) dan hari nol di awal Juli (4–5 Jul) yang terlihat di chart adalah injeksi skenario C dari run SEBELUMNYA (data sintetis dijalankan ulang); evidence terbaru memakai 27–28 Juli.
TRANSISI: Bagaimana mengukur 'seberapa jauh' dari normal? Z-score vs robust z.""", 29, 30)
    out["baseline"] = s

    # --- scatter (v58 #34) + tujuan deteksi (v58 #35)
    s = o[24]
    rep(s, "outputs/anomaly/anomaly_training_scores.csv", SRC_BM)
    strip_to_chart(s)
    set_title(s, "When statistics are enough, and when ML helps")
    sc = DATA["scatter"]
    ch = chart_of(s)
    xy = XyChartData()
    s1, s2 = xy.add_series("Not flagged by Isolation Forest"), xy.add_series("Flagged by Isolation Forest")
    for x, y, f in zip(sc["x"], sc["y"], sc["flag"]):
        (s2 if f else s1).add_data_point(x, y)
    ch.replace_data(xy)
    ch.category_axis.minimum_scale = -4.0   # titik 28 Jul (log_count_ratio −3.57) tidak terpotong
    set_chart_title(ch, f"Actual: {DATA['days_scored']} daily batches, two of six features")
    add_card(s, 7.45, 1.35, 5.25, 1.75, "Statistics are often enough when",
             "few indicators · stable patterns · interpretability matters", accent="teal", title_size=TB,
             body_size=B)
    add_card(s, 7.45, 3.25, 5.25, 1.75, "ML may add value when",
             "many interacting metrics · unusual combinations · enough history", accent="purple", title_size=TB,
             body_size=B)
    add_text(s, 7.45, 5.15, 5.25, 1.35, ["**Objective here:** is today's **batch** unusual?",
                                         "Not: is this claim fraudulent (M5)."], size=B, fill="lt_grey",
             rounded=True, inset=0.1)
    notes(s, f"""TUJUAN: Peserta tahu kapan statistik cukup, kapan ML menambah nilai, dan bahwa tujuan deteksi M3 adalah level batch.
CARA MEMBACA CHART: setiap titik = satu hari batch ({DATA['days_scored']} hari setelah warm-up), sumbu x = log_count_ratio, sumbu y = fitur kedua. Titik merah = ditandai Isolation Forest (model ACTIVE v20261202064039; {DATA['if_flagged']} hari). Titik merah di tengah awan = kombinasi fitur yang aneh, bukan satu nilai ekstrem — itu nilai tambah multivariat.
TUJUAN DETEKSI: record-level (klaim individual) bukan M3 (→ M5); batch-level = yang diimplementasikan; pipeline-level (durasi run, kegagalan) → M4. Data quality anomaly detection ≠ klasifikasi risiko fraud.
TRANSISI: Model butuh fitur. Apa satu baris data training?""", 34, 35)
    out["scatter"] = s

    # --- histogram skor (v58 #41)
    s = o[28]
    rep(s, "outputs/anomaly/anomaly_training_scores.csv",
        "15_Execution_Evidence/06_dq_anomaly/step11_train_anomaly.json; batch_metrics re-scored read-only")
    strip_to_chart(s)
    set_title(s, "Actual IF scores: most days are negative")
    h = DATA["hist"]
    ch = chart_of(s)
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
    add_text(s, 7.85, 1.35, 4.85, 3.9,
             [f"**Threshold 0.0475** = q0.95 of training scores → {DATA['if_flagged']} of {DATA['days_scored']} "
              "days flagged", "Negative score = normal side", "A score is **not** a probability"],
             size=B, fill="lt_grey", rounded=True, inset=0.12, para_space=10)
    add_callout(s, "The threshold is frozen in the model artefact; re-scoring today gives q0.95 = 0.0440.",
                y=5.55, h=0.8, size=B)
    notes(s, "", 41, full=True)
    out["hist"] = s

    # --- kalibrasi threshold (v58 #47)
    s = o[32]
    rep(s, "outputs/anomaly/anomaly_training_scores.csv", SRC_BM)
    strip_to_chart(s)
    set_title(s, "Threshold calibration: sensitivity vs workload")
    q = DATA["quantiles_rescored"]
    ch = chart_of(s)
    cd = CategoryChartData()
    cd.categories = [f"q0.90 → {q['0.9'][0]:.4f}", f"q0.95 → {q['0.95'][0]:.4f}", f"q0.99 → {q['0.99'][0]:.4f}"]
    cd.add_series(f"days flagged (of {DATA['days_scored']})", [q["0.9"][1], q["0.95"][1], q["0.99"][1]])
    ch.replace_data(cd)
    set_chart_title(ch, "Alerts per threshold (training-score quantile, re-scored)")
    add_text(s, X0, 5.3, 5.6, 1.2, f"q0.90 → {q['0.9'][1]} days vs q0.99 → {q['0.99'][1]} days: "
             "**8× the investigation workload**", size=B, fill="lt_amber", rounded=True, inset=0.1, anchor="m")
    add_card(s, 6.5, 1.35, 2.95, 2.3, "Lower threshold", ["more sensitive", "more false alarms", "alert fatigue"],
             accent="red", title_size=TB, body_size=B)
    add_card(s, 9.75, 1.35, 2.95, 2.3, "Higher threshold", ["fewer alerts", "more missed issues", "business risk"],
             accent="green", title_size=TB, body_size=B)
    add_text(s, 6.5, 3.85, 6.2, 1.25, "**Review regularly:** drift · seasonality · dirty history · human feedback",
             size=B, fill="lt_grey", rounded=True, inset=0.1, anchor="m")
    add_callout(s, "Calibrate on evidence and team capacity.", x=6.5, w=6.2, y=5.3, h=1.2, size=B)
    notes(s, "", 47, full=True)
    out["calib"] = s
    return out


# ============================================================================================ A–D: pembuka & fondasi
def part_intro(deck):
    out = {}
    s = deck.new_slide("What you will learn, and where M3 runs", "Introduction · Objectives",
                       source="17_Praktikum/M3_Data_Quality_Anomaly/LAB.md; msig_de/pipeline.py (MAIN_TASKS)")
    add_text(s, X0, 1.3, CONTENT_W, 2.55,
             ["**1** Separate five controls: schema, profiling, DQ rules, anomaly detection, gate",
              "**2** Read a rule result: severity, action, quarantine, escalation, gate",
              "**3** Explain how a daily batch is scored, and why a flag is not a rejection",
              "**4** Read scores, thresholds and evaluation honestly (score ≠ probability)",
              "**5** Add a governed rule (Lab M3.3) and verify it with cek.py M3"], size=B, para_space=6)
    add_flow(s, [("database", "staging.stg_claims"), ("script", "Profile · GX · rules"),
                 ("model", "Batch metrics + anomaly"), ("script", "Quality gate"),
                 ("database", "Warehouse or quarantine")], y=4.0, h=1.15, size=TB)
    add_legend(s, ["database", "script", "model"], y=5.3)
    add_callout(s, "Every run passes these steps; only the gate decides publication.", y=5.85, h=0.6, size=B)
    notes(s, """TUJUAN: Peserta tahu lima kemampuan yang diharapkan setelah M3, pertanyaan sentral modul, dan posisi M3 di pipeline.
PEMBUKA: "M1 memindahkan data, M2 memastikan query benar. Sekarang: apakah data yang kita pindahkan layak dipercaya?"
CARA MEMBACA VISUAL: lima tujuan di atas; alur bawah = task yang berjalan di SETIAP run: staging.stg_claims → profil + Great Expectations + custom rules → metrik batch + skor anomali → quality gate → warehouse atau quarantine. Bentuk node mengikuti legenda yang sama di semua modul.
TANYAKAN KE PESERTA: "Dari lima kotak ini, mana yang boleh menghentikan publikasi?" (dibahas di slide 6 dan 31).
MISKONSEPSI: "Profiling dan anomaly detection ikut memblok data" — tidak; hanya gate (berdasarkan rule) yang memutuskan.
RENCANA 90 MENIT: konteks & fondasi ±17 menit · profiling & rules ±25 · statistik & AI ±25 · gate ±3,5 · praktik 20 (termasuk tiga demo) · penutup ±3.
TRANSISI: Mulai dari risiko bisnis: pipeline hijau belum tentu data benar.""", 2, 3)
    out["objectives"] = s

    s = deck.new_slide("A green pipeline can still publish wrong data", "A. Business context",
                       source="15_Execution_Evidence/04_fundamentals/step04_full_load_stdout.json; "
                              "outputs/dq/dq_report_dag1_basic_etl__143409.json (17,633 claim rows evaluated)")
    tag(s, "ACTUAL EVIDENCE")
    add_card(s, X0, 1.35, 4.6, 3.15, "V1 full load · run SUCCESS",
             ["17,191 claims extracted", "374 quarantined", "151 duplicates removed", "16,666 published"],
             accent="green", title_size=B, body_size=B)
    rows = [["Problem (simulated)", "Rule", "Failed"],
            ["Same claim sent twice", "CLM_DUPLICATE_CLAIM_NUMBER", "153"],
            ["Unknown or invalid policy", "CLM_POLICY_EXISTS", "222"],
            ["Incident after submission", "CLM_INCIDENT_BEFORE_SUBMISSION", "51"],
            ["Missing claim type", "CLM_TYPE_PRESENT", "85"],
            ["Claimed amount ≤ 0", "CLM_AMOUNT_POSITIVE", "20"],
            ["Unexpected claim status", "CLM_STATUS_VALID", "18"]]
    add_table(s, 5.45, 1.35, 7.25, rows, col_w=[2.85, 3.55, 0.85], size=TB, row_h=0.45)
    add_text(s, X0, 4.7, CONTENT_W, 0.9, "**Who is hurt:** claims reporting · finance reconciliation · dashboards · "
             "ML models · regulatory reports", size=B, anchor="m")
    add_callout(s, "A pipeline can succeed technically while delivering incorrect data.", y=5.85, h=0.6, size=B)
    notes(s, """TUJUAN: Peserta paham bahwa status run SUCCESS (M4) dan query benar (M2) belum menjamin data benar (M3).
CARA MEMBACA: kiri = evidence full load V1: run SUCCESS, tetapi 374 klaim dikarantina dan 151 duplikat dibuang sebelum 16.666 terbit. Kanan = masalah data yang disimulasikan proyek dan jumlah baris gagal pada run dag1_basic_etl__143409 (17.633 baris dievaluasi). Baris bawah = siapa yang terdampak di hilir (ilustratif).
TANYAKAN KE PESERTA: "Kalau duplikat lolos, angka apa di dashboard yang salah?" (jumlah dan total nilai klaim menggelembung).
TRANSISI: Lalu apa arti 'kualitas data'?""", 4, 5)
    out["business"] = s

    s = deck.new_slide("Data quality = fitness for use, in 7 dimensions", "B. Data quality fundamentals",
                       source="Wang & Strong (1996); ISO/IEC 25012:2008; DAMA-DMBOK2 (2017); "
                              "16_Technical_Documentation/data_quality_and_anomaly.md")
    add_text(s, X0, 1.3, CONTENT_W, 0.75, "**Data quality** = the degree to which data meets defined requirements and "
             "is fit for its intended use.", size=B, fill="lt_blue", rounded=True, anchor="m", inset=0.12)
    rows = [["Dimension", "Insurance example", "Project control"],
            ["Completeness", "claim_type is empty", "CLM_TYPE_PRESENT"],
            ["Accuracy", "amount ≠ claim document", "not automated (needs source document)"],
            ["Validity", "status 'APPRVD' or 'pending'", "CLM_STATUS_VALID"],
            ["Uniqueness", "claim_number sent twice", "CLM_DUPLICATE_CLAIM_NUMBER"],
            ["Consistency", "settled > assessed amount", "SET_AMOUNT_LE_ASSESSED"],
            ["Timeliness", "batch late or missing", "freshness SLA 26 h · late_arrival_rate"],
            ["Referential integrity", "claim → unknown policy", "CLM_POLICY_EXISTS"]]
    add_table(s, X0, 2.25, CONTENT_W, rows, col_w=[2.7, 4.3, 5.1], size=TB, row_h=0.44)
    add_text(s, X0, 5.95, CONTENT_W, 0.5, "Same data: fit for an executive trend report, unfit for a single-claim "
             "review.", size=B, italic=True, color="grey")
    notes(s, """TUJUAN: Peserta memahami kualitas data sebagai 'fitness for use' dan tujuh dimensi yang diukur di proyek.
CARA MEMBACA TABEL: per dimensi: contoh asuransi dan kontrol proyek yang mengukurnya. Accuracy butuh pembanding otoritatif (dokumen klaim) — tidak diotomasi di proyek; rekonsiliasi hanya membuktikan jumlah baris, bukan kebenaran nilai.
LEVEL PENILAIAN (dipindah dari slide 'four levels'): field (claim_type kosong), record (incident_date > submission_date), dataset (duplikat claim_number, polis tak dikenal), batch (0 klaim dalam satu hari; 116 vs baseline 36).
TRANSISI: Data yang tidak valid belum tentu tidak biasa — dan sebaliknya.""", 6, 7, 8)
    out["dq_fit"] = s

    s = deck.new_slide("Invalid is not the same as unusual", "B. Data quality fundamentals",
                       source="Chandola et al. (2009); 16_Technical_Documentation/data_quality_and_anomaly.md")
    for j, lbl in enumerate(["TYPICAL", "UNUSUAL"]):
        add_text(s, 2.1 + j * 5.35, 1.35, 5.2, 0.42, lbl, size=TB, bold=True, color="grey", align="c")
    cells = [("VALID", "Outpatient claim IDR 9 m, all rules pass → **Publish**",
              "DEATH claim at full sum assured: rare but valid → **Publish + investigate**", "lt_green", "lt_amber"),
             ("INVALID", "claimed_amount = 0 among small claims → **Quarantine**",
              "35% of a batch negative (scenario B) → **Block + escalate**", "lt_red", "lt_red")]
    for i, (row, a, b, fa, fb) in enumerate(cells):
        yy = 1.85 + i * 1.75
        add_text(s, X0, yy, 1.4, 1.6, row, size=TB, bold=True, color="navy", anchor="m")
        add_text(s, 2.1, yy, 5.2, 1.6, a, size=B, fill=fa, rounded=True, anchor="m", inset=0.15)
        add_text(s, 7.45, yy, 5.25, 1.6, b, size=B, fill=fb, rounded=True, anchor="m", inset=0.15)
    add_callout(s, "Rules decide validity. Anomaly detection only triggers investigation. Anomaly ≠ fraud.",
                y=5.6, h=0.8, size=B)
    notes(s, "", 9, full=True)
    out["invalid"] = s

    s = deck.new_slide("Five controls that are often confused", "B. Data quality fundamentals",
                       source="msig_de/schema_validation.py; step08_profile_data.py; msig_de/quality.py; msig_de/gx_suite.py; "
                              "msig_de/anomaly_model.py")
    rows = [["Control", "Question it answers", "Project implementation", "On failure"],
            ["**Schema validation**", "Contracted columns and types?", "schema_validation.py", "missing column → run stops"],
            ["**Profiling**", "What does the data look like?", "step08_profile_data.py (YData)", "nothing; informs humans"],
            ["**DQ validation**", "Is each row acceptable?", "quality.py 33 + gx_suite.py 22", "QUARANTINE · DEDUP · FLAG · RECORD"],
            ["**Anomaly detection**", "Is today's batch unusual?", "anomaly.py · anomaly_model.py", "PENDING_REVIEW; never blocks"],
            ["**Quality gate**", "May this batch publish?", "quality.decide_gate()", "FAIL → run BLOCKED"]]
    add_table(s, X0, 1.32, CONTENT_W, rows, col_w=[2.4, 3.1, 3.3, 3.3], size=TB, row_h=0.7)
    add_callout(s, "Profiling observes · rules decide rows · anomalies trigger review · the gate decides", y=5.85,
                h=0.6, size=B)
    notes(s, "CATATAN: kolom 'Output' dipindah ke notes: schema → laporan drift; profiling → HTML + alert; "
             "DQ → monitoring.dq_results; anomaly → monitoring.anomaly_results; gate → PASS · PASS_WITH_WARNINGS · FAIL.",
          10, full=True)
    out["five"] = s

    s = deck.new_slide("One real batch through the five controls", "B. Data quality fundamentals",
                       source="15_Execution_Evidence/11_scenarios/scenario_B.json; WORKED_EXAMPLES.md Example B "
                              "(run inc_20261211T072342_b14c06)")
    tag(s, "ACTUAL EVIDENCE")
    nodes = add_flow(s, [("script", "Schema"), ("script", "Profile"), ("script", "GX"), ("model", "Anomaly"),
                         ("script", "Gate")], y=1.4, h=0.85, size=TB, gap=0.4)
    said = [("Columns match the contract → continue", "green"), ("Observations only; no decision", "grey"),
            ("2 checks: 13 of 72 unexpected → CRITICAL", "amber"), ("Alert (WARNING) → review only", "purple"),
            ("2 rules: 13/72 = 18% → CRITICAL → FAIL", "red")]
    for nd, (txt, col) in zip(nodes, said):
        x, w = nd.left / EMU, nd.width / EMU
        add_text(s, x, 2.45, w, 1.7, txt, size=TB, fill="light", line=col, anchor="m", align="c", inset=0.08)
    add_text(s, X0, 4.35, CONTENT_W, 1.3,
             ["**Result:** run BLOCKED · 27 quarantine rows (14 claims) · watermark not committed",
              "Recovery run re-extracted the same changes → SUCCESS"], size=B, fill="lt_grey", rounded=True,
             inset=0.12, anchor="m")
    add_callout(s, "Only rule results (custom + GX) decided; the anomaly alert did not.", y=5.85, h=0.6, size=B)
    notes(s, "CATATAN: node = task schema_validation (4), profile (7), great_expectations (8), anomaly_inference (10), "
             "quality_gate (evaluate + decide_gate). Contoh record: claim 18145, claimed_amount −250.774.000, status "
             "RECEIVED → QUARANTINED.", 11, full=True)
    out["one_batch"] = s

    s = deck.new_slide("Four quality checkpoints in every run", "C. Quality checkpoints",
                       source="msig_de/pipeline.py (MAIN_TASKS); 15_Execution_Evidence/04_fundamentals/step04_full_load_stdout.json")
    cps = [("1 · After ingestion", ["source_availability", "schema_validation"], "navy"),
           ("2 · After transform", ["profile", "great_expectations", "custom rules"], "teal"),
           ("3 · Before publish", ["batch_metrics", "anomaly_inference", "quality_gate"], "amber"),
           ("4 · After publish", ["reconciliation", "commit_watermark"], "green")]
    for i, (t, body, col) in enumerate(cps):
        add_card(s, X0 + i * 3.05, 1.35, 2.9, 2.55, t, body, accent=col, title_size=TB, body_size=B)
    add_text(s, X0, 4.1, CONTENT_W, 1.3, "**Checkpoint 4 evidence (V1 full load):** extracted 17,191 = quarantined 374 "
             "+ deduplicated 151 + published 16,666 → difference 0 → reconciliation PASS", size=B, fill="lt_grey",
             rounded=True, inset=0.12, anchor="m")
    add_callout(s, "The watermark is committed only after every checkpoint succeeds.", y=5.85, h=0.6, size=B)
    notes(s, "", 12, full=True)
    out["checkpoints"] = s

    s = deck.new_slide("Profiling describes; it does not decide", "D. Data profiling",
                       source="step08_profile_data.py; outputs/profiling/claims_full.html (ydata-profiling 4.16.1); "
                              "outputs/dq/dq_report_dag1_basic_etl__143409.json")
    tag(s, "ACTUAL EVIDENCE")
    add_card(s, X0, 1.35, 5.95, 4.2, "Profile finds (claims sample, 8,000 rows)",
             ["claimed_amount skewness γ1 = 20.26", "mean IDR 123.7 m vs max IDR 16.7 bn",
              "claim_status: 67.1% one value", "claim_id 100% distinct → candidate key",
              "RESTRICTED columns are not profiled"], accent="blue", title_size=TB, body_size=B, bullets=True)
    rows = [["DQ metric (run, 17,633 rows)", "Value"], ["Missing rate · claim_type", "0.48%"],
            ["Duplicate rate · claim_number", "0.87%"], ["Validity · claim_status", "99.90%"],
            ["Referential integrity · policy", "98.74%"]]
    add_table(s, 6.75, 1.35, 5.95, rows, col_w=[4.4, 1.55], size=TB, row_h=0.5)
    add_text(s, 6.75, 4.1, 5.95, 1.45, "Every metric needs a definition, formula, denominator and limitation.",
             size=B, fill="lt_grey", rounded=True, inset=0.12, anchor="m")
    add_callout(s, "Profiling gives observations, not verdicts; approved rules decide.", y=5.85, h=0.6, size=B)
    notes(s, """TUJUAN: Peserta membedakan metadata, profiling, dan metrik kualitas, dan tahu bahwa profiling tidak memutuskan.
CARA MEMBACA: kiri = temuan profil YData pada sampel 8.000 klaim (skewness tinggi, rata-rata jauh dari tipikal, status tidak seimbang, claim_id unik); kanan = temuan yang diubah menjadi metrik DQ pada run dag1_basic_etl__143409.
TRANSISI: Bagaimana temuan profil menjadi rule yang disetujui?""", 13, 14, 15, 16)
    out["profiling"] = s
    return out


# ============================================================================================ E: rules
def part_rules(deck):
    out = {}
    s = deck.new_slide("From a profiling finding to an approved rule", "D. Data profiling",
                       source="DAMA-DMBOK2 (2017); NIST AI RMF 1.0; msig_de/quality.py (load_extra_rules)")
    add_flow(s, [("file", "Profiling finding"), ("human", "Investigation"), ("human", "Business decision"),
                 ("config", "Approved rule"), ("script", "Automated validation")], y=1.45, h=1.1, size=TB)
    add_card(s, X0, 2.9, 5.95, 2.0, "claim_type empty in 0.5% of rows",
             "Not mandatory → CLM_TYPE_PRESENT · WARNING · RECORD (published as UNKNOWN)", accent="amber",
             title_size=TB, body_size=B)
    add_card(s, 6.75, 2.9, 5.95, 2.0, "claim_id missing", "Mandatory key → CLM_PK_NOT_NULL · CRITICAL · QUARANTINE",
             accent="red", title_size=TB, body_size=B)
    add_text(s, X0, 5.05, CONTENT_W, 0.6, "History is not a rule: 'max historical amount' may legitimise old errors.",
             size=B, italic=True, color="grey")
    add_callout(s, "AI drafts · humans approve · the pipeline enforces", y=5.85, h=0.6, size=B)
    notes(s, """TUJUAN: Peserta tahu alur dari temuan profil ke rule yang disetujui, dan peran GenAI.
CARA MEMBACA: lima langkah: temuan → investigasi (sumber? proses? sejak kapan?) → keputusan bisnis (wajib untuk penggunaan ini?) → rule disetujui (ID, severity, action, owner, versi) → validasi otomatis di setiap run. Dua contoh hasil keputusan berbeda.
GENAI: boleh menyusun draf rule dari metadata/profil yang disetujui dan me-review kata-kata rule; tidak boleh menciptakan rule tanpa persetujuan atau menegakkannya otomatis. Hook proyek: MSIG_EXTRA_RULES memuat rule tambahan dari file lokal tepercaya; ID harus unik dan severity valid.
TRANSISI: Jenis rule apa saja yang ada di katalog proyek?""", 17, 21)
    out["finding_rule"] = s

    s = deck.new_slide("Rule types in the project catalog", "E. Rule-based validation",
                       source="16_Technical_Documentation/data_quality_and_anomaly.md §3–4; msig_de/quality.py; msig_de/gx_suite.py")
    rows = [["Rule type", "Checks", "Project example"],
            ["Schema", "expected columns and types", "schema_validation · GX column set"],
            ["Completeness", "required values present", "CLM_PK_NOT_NULL · CLM_TYPE_PRESENT"],
            ["Uniqueness", "unique business key", "CLM_DUPLICATE_CLAIM_NUMBER"],
            ["Range", "approved boundaries", "CLM_AMOUNT_POSITIVE · CLM_AMOUNT_VS_SUM_ASSURED*"],
            ["Domain", "value in approved set", "CLM_STATUS_VALID"],
            ["Pattern", "expected format", "GX claim_number regex"],
            ["Cross-field", "related columns agree", "CLM_INCIDENT_BEFORE_SUBMISSION"],
            ["Referential", "reference exists", "CLM_POLICY_EXISTS"],
            ["Reconciliation", "source vs target counts", "task reconciliation"]]
    add_table(s, X0, 1.3, CONTENT_W, rows, col_w=[2.3, 3.5, 6.3], size=TB, row_h=0.42)
    add_text(s, X0, 5.65, CONTENT_W, 0.85, "**33** custom row-level rules + **22** GX batch expectations. "
             "*5× sum assured is a training assumption.", size=B, anchor="m")
    notes(s, """TUJUAN: Peserta mengenali sembilan jenis rule dan contohnya di katalog proyek.
SQL VS PYTHON VS GX (dipindah dari slide opsional): SQL = di dalam database, terbaik untuk tabel besar dan rekonsiliasi (BATCH_METRICS_SQL, rekonsiliasi); custom Python = logika lintas tabel dan aksi (quarantine, dedup) — 33 rule + gate; Great Expectations = definisi deklaratif standar dengan hasil terstruktur — 22 expectation, mostly, meta.severity. Pipeline enterprise biasanya menggabungkan ketiganya.
TRANSISI: Seperti apa satu rule di kode?""", 18, 24)
    out["rule_types"] = s

    s = deck.new_slide("Anatomy of a rule in msig_de/quality.py", "E. Rule-based validation",
                       source="msig_de/quality.py (class Rule, RULES, evaluate)")
    tag(s, "VS CODE")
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
    cards = [("Rule ID", "Stable name in dq_results", "navy"), ("Severity", "INFO · WARNING · ERROR · CRITICAL", "amber"),
             ("Action", "QUARANTINE · DEDUP · FLAG · RECORD", "teal"), ("check(d, r)", "True = row FAILS", "purple")]
    for i, (t, body, col) in enumerate(cards):
        add_card(s, 8.5, 1.3 + i * 1.3, 4.2, 1.2, t, body, accent=col, title_size=TB, body_size=TB)
    notes(s, "", 19, full=True)
    out["rule_code"] = s

    s = deck.new_slide("Rule anatomy on sample data: fired → gate", "E. Rule-based validation",
                       source="msig_de/quality.py (evaluate, decide_gate); config.yaml › data_quality; sample rows are illustrative")
    tag(s, "ILLUSTRATIVE EXAMPLE")
    rows = [["id", "amount", "status", "claim_type", "Rule fired", "Severity · action", "`_dq_status`"],
            ["9001", "12,500,000", "SUBMITTED", "OUTPATIENT", "—", "—", "VALID"],
            ["9002", "−250,000", "SUBMITTED", "OUTPATIENT", "CLM_AMOUNT_POSITIVE", "ERROR · QUARANTINE", "QUARANTINED"],
            ["9003", "8,000,000", "PENDING", "SURGERY", "CLM_STATUS_VALID", "ERROR · QUARANTINE", "QUARANTINED"],
            ["9004", "3,200,000", "SUBMITTED", "(null)", "CLM_TYPE_PRESENT", "WARNING · RECORD", "WARNING"],
            ["9005*", "12,500,000", "SUBMITTED", "OUTPATIENT", "CLM_DUPLICATE_CLAIM_NUMBER", "WARNING · DEDUP", "DUPLICATE"]]
    add_table(s, X0, 1.32, CONTENT_W, rows, col_w=[0.8, 1.4, 1.3, 1.4, 3.25, 2.45, 1.5], size=TB, row_h=0.48,
              highlight_rows=[2, 3])
    cards = [("1 · Quarantine", "9002, 9003 (ERROR) and 9005 (DEDUP) go to staging.quarantine", "teal"),
             ("2 · Escalation", "1 of 5 = 20% > 5%, but fewer than 5 rows → stays ERROR", "amber"),
             ("3 · Gate", "No CRITICAL → **PASS_WITH_WARNINGS**; 9001 and 9004 publish", "navy")]
    for i, (t, body, col) in enumerate(cards):
        add_card(s, X0 + i * 4.1, 4.5, 3.9, 2.0, t, body, accent=col, title_size=TB, body_size=B)
    notes(s, "CATATAN: * 9005 mengirim ulang claim_number milik 9001; yang dipertahankan claim_id terkecil.", 20,
          full=True)
    out["rule_sample"] = s

    s = deck.new_slide("Lab M3.3 CLM_LATE_REPORTING: recorded, not rejected", "E. Rule-based validation · Lab M3.3",
                       source="17_Praktikum/M3_Data_Quality_Anomaly/LAB.md M3.3 (criteria); msig_de/quality.py "
                              "(load_extra_rules); sample rows are illustrative")
    tag(s, "ILLUSTRATIVE EXAMPLE")
    add_text(s, X0, 1.3, CONTENT_W, 0.85, "**Late** if submission − incident **> 14 days** (exactly 14 is not late) · "
             "a missing date does not fail · **WARNING · RECORD**", size=B, fill="lt_blue", rounded=True,
             anchor="m", inset=0.12)
    rows = [["Claim", "incident", "submitted", "Days", "> 14?", "Outcome"],
            ["A", "2026-07-01", "2026-07-10", "9", "no", "pass → published"],
            ["B", "2026-07-01", "2026-07-15", "14", "no (= 14)", "pass → published"],
            ["C", "2026-07-01", "2026-07-16", "15", "yes", "fired · WARNING → published + recorded"],
            ["D", "2026-05-02", "2026-07-20", "79", "yes", "fired · WARNING → published + recorded"],
            ["E", "(null)", "2026-07-20", "—", "n/a", "pass → published"],
            ["F", "2026-07-22", "2026-07-19", "−3", "no", "other rule fires: CLM_INCIDENT_BEFORE_SUBMISSION"]]
    add_table(s, X0, 2.3, CONTENT_W, rows, col_w=[0.75, 1.6, 1.75, 0.75, 1.1, 6.15], size=TB, row_h=0.44,
              highlight_rows=[3, 4])
    add_callout(s, "Late ≠ invalid ≠ fraud: a timeliness signal, not a bad record.", y=5.75, h=0.7, size=B)
    notes(s, "", 22, full=True)
    out["late"] = s

    s = deck.new_slide("Great Expectations: declarative batch checks", "E. Rule-based validation",
                       source="Great Expectations GX Core docs; msig_de/gx_suite.py; requirements.lock.txt "
                              "(great_expectations==1.6.4); outputs/dq/dq_report_dag1_basic_etl__143409.json")
    add_flow(s, [("file", "Requirement"), ("config", "Expectation"), ("database", "Data batch"),
                 ("script", "Validate"), ("file", "Result")], y=1.4, h=1.0, size=TB)
    add_card(s, X0, 2.7, 5.95, 2.6, "Interpret 1 · mostly",
             "claimed_amount: 20 of 17,633 out of range (0.11%) → success, because ≥ 95% pass. Custom rules "
             "quarantine the rows.", accent="teal", title_size=TB, body_size=B)
    add_card(s, 6.75, 2.7, 5.95, 2.6, "Interpret 2 · NULLs",
             "claim_type in-set: 0 failed, yet 85 missing. In-set skips NULLs; CLM_TYPE_PRESENT catches them.",
             accent="amber", title_size=TB, body_size=B)
    add_text(s, X0, 5.5, CONTENT_W, 0.9, "GX Core 1.6.4 · ephemeral context · pandas · 22 expectations · "
             "meta.severity CRITICAL / WARNING", size=B, anchor="m", color="grey")
    notes(s, "", 23, full=True)
    out["gx"] = s

    s = deck.new_slide("Severity policy and escalation to CRITICAL", "E. Rule-based validation",
                       source="msig_de/quality.py (evaluate); config.yaml › data_quality; scenario_B.json")
    tag(s, "VS CODE")
    code = """fail = rule.check(df, ref).fillna(False).astype(bool)
n_fail, n = int(fail.sum()), len(df)
rate = n_fail / n if n else 0.0
severity = rule.severity
if (severity == "ERROR" and rate > dq_cfg["max_error_rate_before_critical"]
        and n_fail >= 5):
    severity = "CRITICAL"  # systemic problem, not isolated bad records"""
    add_code(s, X0, 1.3, CONTENT_W, 2.45, code, highlight=[5, 6, 7], header="msig_de/quality.py · evaluate()")
    sev = [("INFO", "recorded", "grey"), ("WARNING", "published", "amber"), ("ERROR", "quarantined", "red"),
           ("CRITICAL", "gate FAIL", "navy")]
    for i, (a, b, col) in enumerate(sev):
        add_text(s, X0 + i * 3.05, 3.9, 2.9, 0.6, f"**{a}** → {b}", size=TB, fill="light", line=col,
                 anchor="m", align="c", rounded=True)
    cases = [("Run B · CLM_POLICY_EXISTS", "1/72 = 1.4% → stays ERROR", "teal"),
             ("Run B · CLM_AMOUNT_POSITIVE", "13/72 = 18%, ≥ 5 rows → CRITICAL", "red"),
             ("Illustrative · small batch", "4/50 = 8%, < 5 rows → ERROR", "amber")]
    for i, (t, body, col) in enumerate(cases):
        add_card(s, X0 + i * 4.1, 4.7, 3.9, 1.8, t, body, accent=col, title_size=TB, body_size=B)
    notes(s, """KEBIJAKAN SEVERITY (config.yaml › data_quality, asumsi pelatihan; dipindah dari slide 'severity policy'): INFO dicatat; WARNING dicatat dan baris terbit (allow_warnings: true); ERROR baris dikarantina, naik ke CRITICAL bila > 5% dan ≥ 5 baris gagal; CRITICAL → gate FAIL, publikasi diblok. Contoh hasil validasi run dag1_basic_etl__143409: CLM_PK_NOT_NULL 0 gagal; CLM_POLICY_EXISTS 222 (1,26%) → quarantine; CLM_STATUS_VALID 18 (0,10%); CLM_DUPLICATE_CLAIM_NUMBER 153 → dedup; CLM_TYPE_PRESENT 85 → record → gate PASS_WITH_WARNINGS. Lolos semua rule hanya membuktikan data memenuhi cek yang didefinisikan, bukan bahwa data sempurna.""",
          26, full=True)
    out["escalation"] = s

    s = deck.new_slide("Worked example B: 13 of 72 fail, batch blocked", "E. Rule-based validation",
                       source="15_Execution_Evidence/11_scenarios/scenario_B.json; 13_Infrastructure/runtime/runs/"
                              "inc_20261211T072342_b14c06/gate.json; WORKED_EXAMPLES.md Example B")
    tag(s, "ACTUAL EVIDENCE")
    rows = [["Rule", "Engine", "Base sev.", "Failed", "Rate", "Final sev.", "Effect"],
            ["CLM_AMOUNT_POSITIVE", "CUSTOM", "ERROR", "13 / 72", "18.06%", "CRITICAL", "blocks batch"],
            ["CLM_STATUS_VALID", "CUSTOM", "ERROR", "13 / 72", "18.06%", "CRITICAL", "blocks batch"],
            ["GX claimed_amount 1 … 1e11", "GX", "CRITICAL", "13 / 72", "18.06%", "CRITICAL", "blocks batch"],
            ["GX claim_status in set", "GX", "CRITICAL", "13 / 72", "18.06%", "CRITICAL", "blocks batch"],
            ["CLM_POLICY_EXISTS", "CUSTOM", "ERROR", "1 / 72", "1.39%", "ERROR", "row quarantined"],
            ["CLM_AMOUNT_ABOVE_SA_WARN", "CUSTOM", "WARNING", "4 / 72", "5.56%", "WARNING", "recorded"]]
    add_table(s, X0, 1.32, CONTENT_W, rows, col_w=[3.4, 1.15, 1.3, 1.2, 1.2, 1.45, 2.4], size=TB, row_h=0.44,
              highlight_rows=[1, 2, 3, 4])
    add_text(s, X0, 4.6, 5.95, 1.9, ["**decide_gate() → FAIL**", "4 critical rules · 27 quarantine rows (14 claims)",
                                     "policy: block_on [CRITICAL]"], size=B, fill="lt_red", rounded=True, inset=0.12)
    add_text(s, 6.75, 4.6, 5.95, 1.9, ["**What happened next**", "run BLOCKED · batch hold QUALITY_GATE_FAIL",
                                       "watermark not committed → recovery run SUCCESS"], size=B, fill="lt_green",
             rounded=True, inset=0.12)
    notes(s, "", 27, full=True)
    out["example_b"] = s
    return out


# ============================================================================================ F–K: anomali
def part_anomaly(deck):
    out = {}
    d27, d28 = DATA["days"][1], DATA["days"][2]
    s = deck.new_slide("Z-score vs robust z: masking on 28 Jul", "F. Statistical anomaly detection",
                       source="msig_de/anomaly.py (build_features, statistical_detectors); " + SRC_BM)
    tag(s, "ACTUAL EVIDENCE")
    add_text(s, X0, 1.3, CONTENT_W, 0.5, "z = (x − MA28) / SD28    robust z = (x − weekday median) / max(1.4826·MAD, √baseline)",
             size=TB, font="Menlo", fill="lt_grey", anchor="m", inset=0.1)
    rows = [["Batch day", "Claims", "MA28 / SD28", "z-score", "|z| > 3?", "Baseline / MAD", "Robust z", "> 3.5?"],
            ["27 Jul 2026", "116", f"{d27['ma']:.2f} / {d27['sd']:.2f}", "4.10", "yes", "36 / 2.5", "13.33", "yes"],
            ["28 Jul 2026", "0", f"{d28['ma']:.2f} / {d28['sd']:.2f}", "−1.76", "**no**", "34.5 / 3.0", "−5.87", "yes"]]
    add_table(s, X0, 2.0, CONTENT_W, rows, col_w=[1.75, 1.05, 1.95, 1.3, 1.25, 1.95, 1.45, 1.4], size=TB, row_h=0.5,
              highlight_rows=[2])
    add_card(s, X0, 3.75, 5.95, 2.05, "Why the z-score misses 28 Jul",
             "The spike entered the 28-day window: SD 18.8 → 23.8, so zero claims is only 1.76 SD away.",
             accent="red", body_size=B, title_size=TB)
    add_card(s, 6.75, 3.75, 5.95, 2.05, "Why robust z catches it",
             "Weekday median and MAD ignore one extreme day; any zero-claim day is flagged.", accent="green",
             body_size=B, title_size=TB)
    add_callout(s, "The choice of baseline decides whether a missing feed is noticed.", y=5.95, h=0.55, size=B)
    notes(s, """Z-SCORE & ROBUST (dipindah dari slide Z-score dan robust statistics): z = (x − μ)/σ; contoh ilustratif μ 1.000, σ 100, x 1.500 → z = 5. Batas z-score: distribusi menceng, masking oleh nilai ekstrem, pola mingguan, sampel kecil, σ = 0. IQR global 581 hari: Q1 24, median 32, Q3 39, IQR 15, pagar atas 61,5 → 116 jauh di luar (proyek: rolling_iqr 28 hari sebelumnya). Robust: 27 Jul skala max(1,4826×2,5 = 3,71; √36 = 6,00) = 6,00 → (116 − 36)/6,00 = 13,33; 28 Jul skala max(4,45; 5,87) = 5,87 → (0 − 34,5)/5,87 = −5,87. Ambang 3,5 mengikuti Iglewicz & Hoaglin (modified z-score). Latihan M3.4 (detektor tanpa look-ahead): ikuti hint di LAB.md; solusi hanya untuk trainer.""",
          33, full=True)
    out["z_robust"] = s

    s = deck.new_slide("Features: one row per arrival day", "H. Feature engineering",
                       source="msig_de/anomaly.py (BATCH_METRICS_SQL, IF_FEATURES, build_features); config.yaml anomaly.*; "
                              "monitoring.batch_metrics (read-only)")
    tag(s, "ACTUAL EVIDENCE")
    rows = [["Feature", "Meaning", "15 Jan 2025", "27 Jul 2026", "28 Jul 2026"],
            ["claim_count (raw)", "claims arriving that day", "29", "116", "0"],
            ["log_count_ratio", "log((x + 1) / (weekday baseline + 1))", "−0.236", "1.151", "−3.570"],
            ["log_median_ratio", "median amount vs 28-day median", "0.018", "0.408", "0.000"],
            ["missing_rate", "claim_type or amount missing", "0.034", "0.000", "0.000"],
            ["duplicate_rate", "re-sent claim_number", "0.034", "0.000", "0.000"],
            ["invalid_rate", "amount ≤ 0, bad status, bad dates", "0.000", "0.000", "0.000"],
            ["late_arrival_rate", "arrived > 3 days after submission", "0.000", "0.043", "0.000"]]
    add_table(s, X0, 1.3, CONTENT_W, rows, col_w=[2.5, 4.6, 1.65, 1.65, 1.7], size=TB, row_h=0.44,
              highlight_rows=[2])
    add_text(s, X0, 4.95, CONTENT_W, 0.75, "**Grain:** ~18.6k claims → 581 daily rows (567 scored, 410 for training)",
             size=B, fill="lt_grey", rounded=True, anchor="m", inset=0.12)
    add_callout(s, "Features compare today with past days only: no look-ahead.", y=5.9, h=0.6, size=B)
    notes(s, "", 36, full=True)
    out["features"] = s

    s = deck.new_slide("Training set: chronological split, never random", "H. Feature engineering",
                       source="msig_de/anomaly_model.py (train); config.yaml › anomaly.train_test_split_date, dataset.history_end; "
                              "15_Execution_Evidence/06_dq_anomaly/step11_train_anomaly.json")
    tag(s, "ACTUAL EVIDENCE")
    segs = [(0.6, 0.55, "lt_grey", "grey", "14 d"), (1.15, 6.1, "lt_purple", "purple", "TRAINING · 410 days · 2025-01-15 → 2026-02-28"),
            (7.25, 1.6, "lt_blue", "blue", "TEST · 61 d\nMar–Apr"), (8.85, 1.65, "lt_amber", "amber", "drift · 61 d\nMay–Jun"),
            (10.5, 2.2, "white", "grey", "after history_end\ninference only")]
    for x, w, fill, line, txt in segs:
        add_text(s, x, 1.4, w, 0.95, txt, size=TB, bold=True, fill=fill, line=line, align="c", anchor="m", inset=0.04)
    for x, lbl in [(0.6, "2025-01-01"), (7.25, "2026-03-01 split"), (10.5, "2026-06-30")]:
        add_text(s, x - 0.05, 2.4, 2.3, 0.35, f"▲ {lbl}", size=TB, color="grey")
    code = """train_mask = feats["batch_date"] < split
model.fit(feats.loc[train_mask, IF_FEATURES].fillna(0.0))
scores = _if_score(model, feats[IF_FEATURES])
threshold = float(np.quantile(scores[train_mask.values], p["threshold_quantile"]))"""
    add_code(s, X0, 2.85, CONTENT_W, 1.65, code, highlight=[1, 2, 4], header="msig_de/anomaly_model.py · train()")
    cards = [("Training set", "410 days, 6 features, **no labels**", "purple"),
             ("Test period", "61 later days vs 4 labelled anomaly days", "blue"),
             ("Reported apart", "61 gradual-drift days (May–Jun)", "amber")]
    for i, (t, body, col) in enumerate(cards):
        add_card(s, X0 + i * 4.1, 4.7, 3.9, 1.8, t, body, accent=col, title_size=TB, body_size=B)
    notes(s, "", 37, full=True)
    out["split"] = s

    s = deck.new_slide("Isolation Forest: outliers are easy to isolate", "I. Isolation Forest",
                       source="Liu, Ting & Zhou (2008, 2012); scikit-learn 1.5 IsolationForest docs; config.yaml › "
                              "anomaly.isolation_forest")
    add_text(s, X0, 1.35, 6.2, 3.9,
             ["**1** Pick a random feature and a random split value", "**2** Split again until each day is alone",
              "**3** Outliers are isolated after few splits", "**4** 300 trees, each on a random sub-sample",
              "**5** Short average path → high score"], size=B, para_space=10)
    rows = [["Parameter (config.yaml)", "Value"], ["n_estimators", "300"], ["max_samples", "auto = min(256, n)"],
            ["contamination", "auto (offset −0.5)"], ["random_state", "42"], ["threshold_quantile", "0.95"]]
    add_table(s, 7.1, 1.35, 5.6, rows, col_w=[3.0, 2.6], size=TB, row_h=0.5)
    add_callout(s, "Short path = easy to isolate = more anomalous; not a distance from the mean.", y=5.6, h=0.8,
                size=B)
    notes(s, """TUJUAN: Peserta memahami mekanisme isolasi dan parameter yang dipakai proyek.
CARA MEMBACA: kiri = lima langkah algoritma; kanan = parameter di config.yaml › anomaly.isolation_forest.
ALTERNATIF (dipindah dari slide opsional): LOF (kepadatan lokal), One-Class SVM (batas di ruang fitur), metode time-series (dekomposisi musiman, forecasting residual) — hanya konseptual di proyek. Isolation Forest dipilih karena tanpa label, cepat, dan tidak butuh ukuran jarak.
TRANSISI: Arah skor sklearn membingungkan — proyek membalik tandanya.""", 38, 42)
    out["iforest"] = s

    s = deck.new_slide("Why the project flips decision_function()", "I. Isolation Forest",
                       source="msig_de/anomaly_model.py (_if_score, infer); scikit-learn 1.5 IsolationForest API; scenario_C.json")
    tag(s, "VS CODE")
    code = """def _if_score(model, X: pd.DataFrame) -> np.ndarray:
    return -model.decision_function(X.fillna(0.0))   # higher = more anomalous"""
    add_code(s, X0, 1.3, CONTENT_W, 1.2, code, highlight=[2], header="msig_de/anomaly_model.py · _if_score()")
    steps = [("score_samples()", "lower = more abnormal"), ("decision_function()", "< 0 = outlier (sklearn)"),
             ("project score", "−decision_function: higher = odder")]
    for i, (a, b) in enumerate(steps):
        add_text(s, X0 + i * 4.1, 2.7, 3.9, 0.95, [f"**{a}**", b], size=TB, fill="lt_purple", rounded=True,
                 anchor="m", align="c")
        if i < 2:
            add_arrow(s, X0 + i * 4.1 + 3.9, 3.17, X0 + (i + 1) * 4.1, 3.17, color="purple")
    y, x0, x1 = 4.65, 1.2, 12.2
    lo, hi = -0.10, 0.10
    px = lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0)  # noqa: E731
    add_arrow(s, x0, y, x1, y, color="ink", width=2)
    add_text(s, px(DATA["threshold"]), 3.95, px(hi) - px(DATA["threshold"]), 0.5, "flag: score > 0.0475", size=TB,
             bold=True, color="white", fill="red", anchor="m", align="c")
    for v in (-0.10, -0.05, 0.0, 0.05, 0.10):
        add_text(s, px(v) - 0.45, y + 0.08, 0.9, 0.32, f"{v:+.2f}" if v else "0", size=TB, color="grey", align="c")
    for v, lbl, col in [(d27["score"], "27 Jul −0.052\nnot flagged", "blue"), (d28["score"], "28 Jul +0.061\nflagged", "red")]:
        add_text(s, px(v) - 0.11, y - 0.11, 0.22, 0.22, "", fill=col, rounded=True)
        add_text(s, px(v) - 1.0, y + 0.42, 2.0, 0.65, lbl, size=TB, bold=True, color=col, align="c")
    add_callout(s, "Negative = normal, not an error · score ≠ probability", y=5.95, h=0.55, size=B)
    notes(s, "", 39, full=True)
    out["sign"] = s

    s = deck.new_slide("Threshold = quantile of training scores", "I. Isolation Forest",
                       source="msig_de/anomaly_model.py (train: np.quantile); config.yaml › threshold_quantile 0.95; "
                              "step11_train_anomaly.json (threshold 0.047546)")
    tag(s, "ILLUSTRATIVE EXAMPLE")
    vals = [-0.16, -0.15, -0.14, -0.14, -0.13, -0.12, -0.12, -0.11, -0.10, -0.09,
            -0.08, -0.07, -0.06, -0.05, -0.03, -0.01, 0.01, 0.03, 0.05, 0.13]
    add_text(s, X0, 1.3, CONTENT_W, 0.4, "20 training-day scores, sorted (illustrative):", size=B, bold=True)
    for i, v in enumerate(vals):
        r, c = divmod(i, 10)
        top = i == 19
        add_text(s, X0 + c * 1.21, 1.8 + r * 0.62, 1.12, 0.52, f"{v:+.2f}", size=TB, bold=top, font="Menlo",
                 fill="lt_red" if top else ("lt_amber" if i == 18 else "lt_grey"), line="red" if top else None,
                 align="c", anchor="m", inset=0.02)
    steps = ["**1** Fit and score training days only", "**2** Sort the scores",
             "**3** q0.95: position 0.95 × 19 = 18.05 → **0.054**", "**4** Store it with the model version",
             "**5** Flag a new day if score > threshold"]
    add_text(s, X0, 3.2, 7.4, 2.55, steps, size=B, para_space=6)
    add_card(s, 8.2, 3.2, 4.5, 2.55, "Actual (ACTIVE model)",
             ["v20261202064039", "410 training days · q0.95", "threshold **0.047546**"], accent="green",
             body_size=B, title_size=TB)
    add_callout(s, "No labels: the threshold is an alert budget, not an accuracy target.", y=5.9, h=0.6, size=B)
    notes(s, "", 40, full=True)
    out["quantile"] = s

    s = deck.new_slide("Training learns history; inference scores runs", "J. Training vs inference",
                       source="msig_de/anomaly_model.py; step11_train_anomaly_model.py; step12_detect_anomaly.py; "
                              "15_Execution_Evidence/06_dq_anomaly/step11_train_anomaly.json")
    add_card(s, X0, 1.35, 5.95, 3.4, "TRAINING · occasional · step11",
             ["history from batch_metrics", "fit on days < 2026-03-01", "threshold = training q0.95",
              "versioned artefact + registry; --activate"], accent="purple", title_size=TB, body_size=B, bullets=True)
    add_card(s, 6.75, 1.35, 5.95, 3.4, "INFERENCE · every run · step12",
             ["new batch → identical features", "load the ACTIVE model", "score vs stored threshold",
              "write anomaly_results → review"], accent="blue", title_size=TB, body_size=B, bullets=True)
    add_text(s, X0, 4.95, CONTENT_W, 0.8, "**Stored per result:** batch_date · detector · model_version · score · "
             "threshold · is_anomaly · review_status", size=B, fill="lt_grey", rounded=True, anchor="m", inset=0.12)
    add_callout(s, "Train occasionally and versioned; infer every run with the same features.", y=5.9, h=0.6, size=B)
    notes(s, "", 43, full=True)
    out["train_infer"] = s

    s = deck.new_slide("Worked example C: detectors disagree, run publishes", "J. Training vs inference",
                       source="15_Execution_Evidence/11_scenarios/scenario_C.json; monitoring.anomaly_results (read-only); "
                              "WORKED_EXAMPLES.md Example C")
    tag(s, "ACTUAL EVIDENCE")
    rows = [["Batch day", "Claims", "Detector (version)", "Score", "Threshold", "Flag", "review_status"],
            ["27 Jul 2026", "116", "robust_seasonal (rules-v1)", "13.333", "3.5", "true", "PENDING_REVIEW"],
            ["27 Jul 2026", "116", "isolation_forest (v…064039)", "−0.052", "0.0475", "false", "NOT_REQUIRED"],
            ["28 Jul 2026", "0", "robust_seasonal (rules-v1)", "5.874", "3.5", "true", "PENDING_REVIEW"],
            ["28 Jul 2026", "0", "isolation_forest (v…064039)", "0.061", "0.0475", "true", "PENDING_REVIEW"]]
    add_table(s, X0, 1.32, CONTENT_W, rows, col_w=[1.45, 0.95, 3.55, 1.1, 1.3, 0.9, 2.85], size=TB, row_h=0.46,
              highlight_rows=[2])
    cards = [("Why IF missed 27 Jul", "Only log_count_ratio (1.151) is extreme; five features look normal", "purple"),
             ("Effect on the run", "SUCCESS · PASS_WITH_WARNINGS · 116 claims published", "green"),
             ("Different scales", "Robust z is in MAD units; IF score is relative", "amber")]
    for i, (t, body, col) in enumerate(cards):
        add_card(s, X0 + i * 4.1, 3.85, 3.9, 1.95, t, body, accent=col, title_size=TB, body_size=B)
    add_callout(s, "A flag creates a review task (PENDING_REVIEW), not a gate decision.", y=5.95, h=0.55, size=B)
    notes(s, "", 44, full=True)
    out["example_c"] = s

    s = deck.new_slide("Model performance: evidence and limits", "K. Evaluation",
                       source="15_Execution_Evidence/06_dq_anomaly/step11_train_anomaly.json (ACTIVE v20261202064039); "
                              "06_Data_Quality_Anomaly_Detection/outputs/anomaly/anomaly_model_evaluation.json")
    tag(s, "ACTUAL EVIDENCE")
    rows = [["Detector", "Test · P / R / F1", "Full window · P / R / F1", "Drift flagged"],
            ["robust_seasonal", "0.800 / 1.000 / **0.889**", "0.462 / 0.857 / 0.600", "6 / 61"],
            ["isolation_forest", "0.500 / 0.250 / **0.333**", "0.304 / 0.500 / 0.378", "4 / 61"],
            ["moving_average_zscore", "1.000 / 0.250 / 0.400", "1.000 / 0.429 / 0.600", "2 / 61"],
            ["rolling_iqr", "1.000 / 0.250 / 0.400", "0.875 / 0.500 / 0.636", "2 / 61"],
            ["global_zscore", "1.000 / 0.250 / 0.400", "1.000 / 0.286 / 0.444", "2 / 61"]]
    add_table(s, X0, 1.32, CONTENT_W, rows, col_w=[3.0, 3.5, 3.6, 2.0], size=TB, row_h=0.44, highlight_rows=[1, 2])
    add_text(s, X0, 4.0, CONTENT_W, 0.4, "Test = 61 days (4 anomalies) · full window = 471 days (14) · drift = 61 days",
             size=TB, italic=True, color="grey")
    add_text(s, X0, 4.5, 5.95, 2.0, ["**What it shows**", "Robust beat IF: test F1 0.889 vs 0.333",
                                     "Gradual drift barely seen (≤ 6 of 61 days)"], size=B, fill="lt_green",
             rounded=True, inset=0.12)
    add_text(s, 6.75, 4.5, 5.95, 2.0, ["**Limitations**", "Only 4 test anomalies · synthetic labels",
                                       "v2 retrain (not ACTIVE): IF 0.571 vs robust 0.500",
                                       "Synthetic success ≠ production"], size=B, fill="lt_red", rounded=True, inset=0.12)
    notes(s, """CONFUSION MATRIX FULL WINDOW (dipindah dari slide evaluasi): robust_seasonal TP 12 · FP 14 · FN 2 · TN 443 (P 0,462 · R 0,857); isolation_forest TP 7 · FP 16 · FN 7 · TN 441 (P 0,304 · R 0,500). False positive = alert dan investigasi yang tidak perlu; false negative = masalah data lolos.""",
          46, full=True)
    out["performance"] = s
    return out


# ============================================================================================ L–N: gate & demo
def part_gate_demo(deck):
    out = {}
    s = deck.new_slide("decide_gate(): only rule results decide", "L. Quality gate & quarantine",
                       source="msig_de/quality.py (decide_gate); config.yaml › data_quality")
    tag(s, "VS CODE")
    code = """if critical:                                  # failed rule with severity in block_on
    decision = "FAIL"
elif warnings and not CFG["data_quality"]["allow_warnings"]:
    decision = "FAIL"
elif warnings or errors:
    decision = "PASS_WITH_WARNINGS"
else:
    decision = "PASS\""""
    add_code(s, X0, 1.25, CONTENT_W, 2.85, code, highlight=[1, 2, 5, 6], header="msig_de/quality.py · decide_gate()")
    qs = [("Failed rule in block_on?", "yes → FAIL", "red", 2.75),
          ("WARNING and allow_warnings false?", "yes → FAIL", "red", 2.75),
          ("Any WARNING or ERROR?", "yes → PASS_WITH_WARNINGS", "amber", 3.05)]
    for i, (q, res, col, rw) in enumerate(qs):
        x = X0 + i * 3.35
        add_node(s, x, 4.25, 2.75, 0.85, "script", q, size=TB)
        add_text(s, x, 5.3, rw, 0.5, res, size=TB, bold=True, color="white", fill=col, align="c", anchor="m",
                 rounded=True)
        add_arrow(s, x + 1.375, 5.1, x + 1.375, 5.3, color=col)
        if i < 2:
            add_arrow(s, x + 2.75, 4.67, x + 3.35, 4.67, label="no", label_size=TB, color="grey")
    add_arrow(s, X0 + 2 * 3.35 + 2.75, 4.67, 10.5, 4.67, label="no", label_size=TB, color="grey")
    add_text(s, 10.5, 4.42, 2.2, 0.5, "PASS", size=TB, bold=True, color="white", fill="green", align="c",
             anchor="m", rounded=True)
    add_callout(s, "decide_gate() reads monitoring.dq_results only, never anomaly_results.", y=5.95, h=0.55, size=B)
    notes(s, "", 49, full=True)
    out["gate_code"] = s

    s = deck.new_slide("Quarantine keeps evidence; reprocessing is per batch", "L. Quality gate & quarantine",
                       source="msig_de/quality.py (decide_gate); msig_de/pipeline.py (t_quarantine_batch); "
                              "03_Database_Setup/sql/03_staging_tables.sql (staging.quarantine)")
    for j, lbl in enumerate(["Anomaly: NORMAL", "Anomaly: UNUSUAL"]):
        add_text(s, 2.0 + j * 2.35, 1.35, 2.25, 0.42, lbl, size=TB, bold=True, color="grey", align="c")
    cells = [("Rules PASS", "Publish", "Publish + PENDING_REVIEW", "lt_green", "lt_amber"),
             ("CRITICAL", "Block; quarantine rows", "Block + escalate", "lt_red", "lt_red")]
    for i, (row, a, b, fa, fb) in enumerate(cells):
        yy = 1.85 + i * 1.45
        add_text(s, X0, yy, 1.35, 1.3, row, size=TB, bold=True, color="navy", anchor="m")
        add_text(s, 2.0, yy, 2.25, 1.3, a, size=TB, bold=True, fill=fa, rounded=True, anchor="m", align="c", inset=0.08)
        add_text(s, 4.35, yy, 2.25, 1.3, b, size=TB, bold=True, fill=fb, rounded=True, anchor="m", align="c", inset=0.08)
    rows = [["Quarantine workflow", "Status"], ["Quarantine with evidence", "IMPLEMENTED"],
            ["Batch hold + re-extract (watermark)", "IMPLEMENTED"], ["Investigation and owner", "CONCEPTUAL"],
            ["Correction or approval", "CONCEPTUAL"], ["Revalidation per record", "CONCEPTUAL"]]
    add_table(s, 6.9, 1.35, 5.8, rows, col_w=[4.0, 1.8], size=TB, row_h=0.5)
    add_text(s, X0, 4.75, CONTENT_W, 0.9, "**staging.quarantine:** run_id · table · record_pk · rule_id · severity · "
             "reason · payload · review_status. Never delete silently.", size=B, anchor="m")
    add_callout(s, "A normal anomaly score never overrides a critical rule.", y=5.85, h=0.6, size=B)
    notes(s, """TUJUAN: Peserta tahu apa yang terjadi pada data yang gagal, mana yang sudah diimplementasikan dan mana yang konseptual.
CARA MEMBACA: kiri = matriks hasil rule × hasil anomali (di proyek: anomali tidak pernah memblok; PENDING_REVIEW). Kanan = alur quarantine: quarantine dengan evidence dan batch hold + ekstraksi ulang (watermark tidak di-commit) sudah ada; investigasi per record, owner, koreksi/approval, revalidasi per record masih konseptual (kolom owner belum ada).
SKENARIO TERINTEGRASI (dipindah dari slide arsitektur): A (25 Jul) 87 klaim diekstrak · 0 quarantine · 87 terbit, 4/4 cek; B (26 Jul) gate FAIL → BLOCKED, 9/9 cek; C (27–28 Jul) robust 13,33 / 5,87 ditandai, IF hanya 28 Jul, run SUCCESS, 8/8 cek. Target Supabase siap di kode tetapi BLOCKED_BY_CREDENTIALS; eksekusi di PostgreSQL 16 lokal.
TRANSISI: Saatnya demo.""", 50, 51)
    out["quarantine"] = s

    out["demo1"] = demo(
        deck, "Demo 1 — Rules and gate on the latest FULL run",
        objective="profiling describes; rules + gate decide (PASS_WITH_WARNINGS).",
        prerequisite="Lab M1 FULL run SUCCESS · venv active · repo root.",
        steps=[("Step 1 — Open", "VS CODE", "msig_de/quality.py → RULES, evaluate(), decide_gate(); config.yaml › data_quality"),
               ("Step 2 — Logic", "VS CODE", "rule fired → escalation (> 5% and ≥ 5 rows) → quarantine → gate"),
               ("Step 3 — Run", "TERMINAL / CLI", "python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py --run-type FULL"),
               ("Step 4 — Inspect", "VS CODE", "JSON keys gate, critical, quarantined; outputs/dq/data_quality_checklist.md"),
               ("Step 5 — Validate", "DATABASE CLIENT", "SELECT rule_id, severity, failed_rows FROM monitoring.dq_results WHERE run_id = '<run_id>' AND NOT passed;"),
               ("Step 6 — Interpret", "STREAMLIT UI", "F. Monitoring → Profiling & Data Quality: many rules fail, none CRITICAL"),
               ("Step 7 — Next", "VS CODE", "Lab M3.3 — CLM_LATE_REPORTING (LAB.md)")],
        source="17_Praktikum/M3_Data_Quality_Anomaly/LAB.md M3.1–M3.2; 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py")
    notes(out["demo1"], "", 52, full=True)

    out["demo2"] = demo(
        deck, "Demo 2 — Anomaly scores and human review",
        objective="show how a day is scored and flagged, and that the run is not blocked.",
        prerequisite="ACTIVE model (step11 --activate before class).",
        steps=[("Step 1 — Open", "VS CODE", "msig_de/anomaly_model.py → _if_score(), infer(); anomaly.py → statistical_detectors()"),
               ("Step 2 — Logic", "VS CODE", "flag if IF score > threshold, or robust |z| > 3.5, or 0 claims → PENDING_REVIEW"),
               ("Step 3 — Run", "TERMINAL / CLI", "python 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py (safe to repeat)"),
               ("Step 4 — Inspect", "STREAMLIT UI", "F. Monitoring → Anomali & Baseline → batch 2026-07-27"),
               ("Step 5 — Validate", "DATABASE CLIENT", "SELECT detector, anomaly_score, is_anomaly, review_status FROM monitoring.anomaly_results WHERE batch_date = '2026-07-27';"),
               ("Step 6 — Interpret", "STREAMLIT UI", "robust 13.33 flagged · IF −0.052 not flagged · run SUCCESS → review"),
               ("Step 7 — Next", "TERMINAL / CLI", "LAB M3.5–M3.6, then python 17_Praktikum/cek.py M3")],
        source="17_Praktikum/M3_Data_Quality_Anomaly/LAB.md M3.5–M3.6; WORKED_EXAMPLES.md Example C; 12_Application/views/07_anomalies.py")
    notes(out["demo2"], "", 53, full=True)

    out["demo3"] = demo(
        deck, "Demo 3 — Tracing a blocked batch (scenario B)",
        objective="trace scenario B from failed rules to FAIL, quarantine and an uncommitted watermark.",
        prerequisite="Evidence exists; read-only, do not re-run scenarios.",
        steps=[("Step 1 — Open", "VS CODE", "15_Execution_Evidence/11_scenarios/scenario_B.json → block gate"),
               ("Step 2 — Logic", "VS CODE", "quality.decide_gate(): failed rule in block_on → FAIL; gate_branch → quarantine_batch"),
               ("Step 3 — Run", "TERMINAL / CLI", "cat 13_Infrastructure/runtime/runs/inc_20261211T072342_b14c06/gate.json"),
               ("Step 4 — Inspect", "DATABASE CLIENT", "SELECT rule_id, severity, failed_rows FROM monitoring.dq_results WHERE run_id = 'inc_20261211T072342_b14c06' AND NOT passed;"),
               ("Step 5 — Validate", "DATABASE CLIENT", "SELECT count(*) FROM monitoring.reconciliation WHERE run_id = 'inc_20261211T072342_b14c06'; → 0"),
               ("Step 6 — Interpret", "STREAMLIT UI", "D → Step 5–13 per Run ID: 4 critical rules → FAIL → BLOCKED"),
               ("Step 7 — Next", "VS CODE", "M4: monitor these signals; M5: incident + LLM diagnosis")],
        source="WORKED_EXAMPLES.md Example B; 15_Execution_Evidence/11_scenarios/scenario_B.json; msig_de/quality.py; msig_de/pipeline.py")
    notes(out["demo3"], "", 54, full=True)
    return out


# ============================================================================================ penutup
def part_close(deck):
    out = {}
    s = deck.new_slide("Knowledge check", "Knowledge check",
                       source="Answers and discussion: M3_Trainer_Teaching_Guide.md §9 (trainer only)")
    qs = ["A profile says claimed_amount is highly skewed. Block the batch?",
          "CLM_STATUS_VALID fails on 30 of 200 rows. What happens, and which config key decides?",
          "Why is CLM_LATE_REPORTING WARNING + RECORD, not ERROR + QUARANTINE?",
          "IF scores a day −0.12. Is the model wrong? Is the day anomalous?",
          "28 Jul has 0 claims, yet the MA z-score is only −1.76. Why?",
          "Can a normal anomaly score override a CRITICAL rule failure?"]
    for i, q in enumerate(qs):
        yy = 1.35 + i * 0.85
        add_text(s, X0, yy, 0.62, 0.7, f"Q{i + 1}", size=B, bold=True, color="white", fill="purple", align="c",
                 anchor="m", rounded=True)
        add_text(s, 1.35, yy, 11.35, 0.7, q, size=B, anchor="m", fill="light", inset=0.1)
    set_notes(s, """TUJUAN: Menguji pemahaman rules, eskalasi, skor anomali, dan peran gate (bukan hafalan).
CARA MEMANDU: Q1–Q3 diskusi berpasangan 1 menit (minta peserta menghitung rate dan menyebut dua syarat eskalasi untuk Q2); Q4–Q6 jawab individu 1 kalimat lalu bahas bersama. Q5 menghubungkan ke slide 'masking' (slide 19).
JAWABAN: tidak ditulis di notes karena deck ikut paket peserta — lihat M3_Trainer_Teaching_Guide.md §9 (trainer only).
PERTANYAAN CADANGAN (dari knowledge check versi panjang): profiling vs validation; kenapa klaim besar tidak selalu invalid; kapan threshold statistik cukup; kenapa skor anomali bukan probabilitas; kenapa threshold diambil dari skor training, bukan label; apakah setiap anomali harus FAIL.
TRANSISI: Praktik terpandu.""")
    out["kc"] = s

    s = deck.new_slide("Guided practice (20 min): Lab M3.3 hands-on", "N. Guided practice",
                       source="17_Praktikum/M3_Data_Quality_Anomaly/LAB.md; latihan/*.py; 17_Praktikum/cek.py")
    tag(s, "TERMINAL / CLI")
    rows = [["Min", "Who", "Activity", "Command / file"],
            ["0–3", "Trainer", "Demo 1a · profiling", "step08_profile_data.py --mode minimal → claims_full.html"],
            ["3–6", "Trainer", "Demo 1 · rules + gate", "step10_validate_data_quality.py --run-type FULL"],
            ["6–15", "Participants", "Lab M3.3 · new rule", "latihan/m3_rule_baru.py → MSIG_EXTRA_RULES → step05 --simulate 1 → step10"],
            ["15–18", "Trainer", "Demo 2 · scores + review", "step12_detect_anomaly.py (model activated before class)"],
            ["18–20", "All", "Check + Demo 3", "python 17_Praktikum/cek.py M3 · scenario_B.json"]]
    add_table(s, X0, 1.32, CONTENT_W, rows, col_w=[0.95, 1.75, 3.0, 6.4], size=TB, row_h=0.62)
    add_text(s, X0, 5.2, CONTENT_W, 1.3, ["**Expected (LAB.md trial):** CLM_LATE_REPORTING fires on 11 claims · gate "
                                          "PASS_WITH_WARNINGS · cek.py M3: 10 passed",
                                          "Follow-up: Lab M3.4 (Z-score detector without look-ahead)"],
             size=B, fill="lt_green", rounded=True, inset=0.12, anchor="m")
    notes(s, "", 55, full=True)
    out["lab"] = s

    s = deck.new_slide("Data Quality Checklist: requirement → control", "O. Data quality checklist",
                       source="outputs/dq/data_quality_checklist.md; config.yaml; M3_Data_Quality_Checklist.md")
    blocks = [("Dataset", "purpose · source · owner · grain", "navy"),
              ("DQ controls", "rule ID · threshold · severity · action", "teal"),
              ("Anomaly controls", "metric · baseline · model · threshold", "amber"),
              ("Operations", "checkpoint · owner · escalation · evidence", "green")]
    for i, (t, body, col) in enumerate(blocks):
        add_card(s, X0 + i * 3.05, 1.35, 2.9, 2.0, t, body, accent=col, title_size=TB, body_size=B)
    rows = [["Rule ID", "Dimension", "Rule", "Severity", "Action", "Evidence"],
            ["CLM_POLICY_EXISTS", "Ref. integrity", "valid policy", "ERROR*", "quarantine", "dq_results"],
            ["CLM_DUPLICATE_CLAIM_NUMBER", "Uniqueness", "unique number", "WARNING", "dedup", "quarantine"],
            ["robust seasonal (anomaly)", "Volume", "|z| > 3.5", "review", "PENDING_REVIEW", "anomaly_results"]]
    add_table(s, X0, 3.55, CONTENT_W, rows, col_w=[3.4, 1.75, 1.75, 1.25, 1.95, 2.0], size=TB, row_h=0.46)
    add_text(s, X0, 5.55, CONTENT_W, 0.9, "*ERROR escalates above 5% (≥ 5 rows). Template: M3_Data_Quality_Checklist.md",
             size=TB, italic=True, color="grey", anchor="m")
    notes(s, "", 56, full=True)
    out["checklist"] = s

    s = deck.new_slide("Key takeaways and next: M4", "P. Summary")
    blocks = [("UNDERSTAND", "Profiling observes", "blue"), ("DEFINE", "Rules decide rows", "teal"),
              ("DETECT", "Statistics + AI flag days for review", "amber"), ("PROTECT", "The gate decides the batch", "green")]
    for i, (t, body, col) in enumerate(blocks):
        add_text(s, X0 + i * 3.05, 1.35, 2.9, 1.9, [f"**{t}**", body], size=B, color="white", fill=col,
                 rounded=True, align="c", anchor="m", inset=0.12)
    add_text(s, X0, 3.5, 5.95, 1.8, ["**Official output**", "Data Quality Checklist"], size=B, fill="lt_green",
             rounded=True, align="c", anchor="m")
    add_text(s, 6.75, 3.5, 5.95, 1.8, ["**Next · M4 — Pipeline Reliability**",
                                       "Monitor pipeline health, detect failures, alert"], size=B, color="white",
             fill="navy", rounded=True, anchor="m", inset=0.15)
    add_text(s, X0, 5.6, CONTENT_W, 0.8, "Understand the data. Define what is acceptable. Detect what is unusual. "
             "Protect downstream systems.", size=B, bold=True, italic=True, color="navy", align="c", anchor="m")
    notes(s, "PERTANYAAN RINGKASAN (jawaban di Trainer guide §9): profiling vs validation; klaim besar tidak selalu "
             "invalid; kapan threshold statistik cukup; skor normal tidak membatalkan CRITICAL; skor ≠ probabilitas.",
          57, full=True)
    out["takeaways"] = s

    s = deck.new_slide("References", "References", source="Full details and DOIs: M3_Reference_Register.md")
    refs_l = ["[1] Wang & Strong (1996). Beyond Accuracy. JMIS 12(4).", "[2] ISO/IEC 25012:2008. Data quality model.",
              "[3] DAMA International (2017). DAMA-DMBOK, 2nd ed.",
              "[4] Chandola et al. (2009). Anomaly Detection: A Survey. ACM CSUR.",
              "[5] Liu, Ting & Zhou (2008). Isolation Forest. IEEE ICDM.",
              "[6] Liu, Ting & Zhou (2012). Isolation-Based Anomaly Detection.",
              "[7] Iglewicz & Hoaglin (1993). Detect and Handle Outliers."]
    refs_r = ["[8] Leys et al. (2013). Use MAD, not SD, for outliers. JESP.",
              "[9] NIST/SEMATECH e-Handbook: Detection of Outliers.", "[10] scikit-learn 1.5: IsolationForest API.",
              "[11] Great Expectations: GX Core docs.", "[12] YData Profiling docs (minimal mode).",
              "[13] Tukey (1977). Exploratory Data Analysis.",
              "[14] Project: msig_de, 06_Data_Quality_Anomaly_Detection, 15_Execution_Evidence, 17_Praktikum/M3"]
    add_text(s, X0, 1.3, 5.95, 5.2, refs_l, size=TB, para_space=8)
    add_text(s, 6.75, 1.3, 5.95, 5.2, refs_r, size=TB, para_space=8)
    notes(s, "", 58, full=True)
    out["references"] = s
    return out


if __name__ == "__main__":
    p = build()
    print(f"wrote {p.relative_to(ROOT)}")

    # --- versi Bahasa Indonesia (GUIDE_PPT ADDENDUM): layout identik, hanya teks slide diterjemahkan; notes tetap
    from translate_deck import build_id  # noqa: E402
    EN_PATH, BUILD_DIR = OUT, HERE
    ID_PATH = OUT.with_name(OUT.stem + "_ID.pptx")
    build_id(EN_PATH, BUILD_DIR / "id_translations.json", ID_PATH)
    print(f"wrote {ID_PATH.relative_to(ROOT)}")
