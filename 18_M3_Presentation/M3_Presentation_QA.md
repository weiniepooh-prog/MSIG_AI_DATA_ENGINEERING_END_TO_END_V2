# M3 — Presentation QA Report

**Deck:** `M3_Data_Quality_and_Anomaly_Detection_MSIG.pptx`
- 38 slides (35 CORE, 2 OPTIONAL_REFERENCE and 1 reference list)
- 16:9 (13.333 × 7.5 in)
- English slide text; Bahasa Indonesia speaker notes
- Planned 90 minutes: 65 concept, 20 guided practice, 5 summary

## 1. Summary of checks

| Area | Method | Result |
|---|---|---|
| Slide count | ≤ 50 required, 25–35 preferred | 38 — within the maximum, 3 above the preferred range (see §6) |
| Teaching duration | sum of DURASI in notes | 90 min; optional slides 18 and 29 have 0 live minutes |
| File validity | `scripts/office/validate.py` | PASS — "All validations PASSED!" |
| Editability | pptxgenjs: theme, layouts, sections, native text/shapes/tables/charts | PASS. Charts on slides 11, 21, 24, 28, 31 and 32 are native and editable. The only images are three cropped screenshots of the actual YData report (slide 13). |
| Visual render | LibreOffice → PDF → JPEG; every slide inspected on contact sheets; changed slides re-rendered | PASS after fixes (§4) |
| Speaker notes | 38 of 38 slides; headings TUJUAN · KONSEP · ALASAN · MEKANISME · VISUAL · CONTOH · ISTILAH · KATA KUNCI · MISKONSEPSI · PERTANYAAN & JAWABAN · TRANSISI · DURASI (fields used where relevant) | PASS |
| Security | No credentials, `.env` contents, host names or raw customer records shown. RESTRICTED columns stay excluded. Trainer-only ground truth (`02_Synthetic_Data/trainer_only/`) and `kunci/` answers do not appear on slides. Only aggregate evaluation metrics are shown. | PASS |
| Positioning | The cover disclaimer states the content is synthetic and for training only. The footer on every slide repeats this. MSIG thresholds and policies are labelled as training assumptions. | PASS |

## 2. Curriculum alignment

| Requirement | Where |
|---|---|
| Official syllabus: data profiling | Slides 10–14 (and the lab) |
| Official syllabus: anomaly detection with AI | Slides 24–32 |
| Supporting foundations: rule-based validation and statistics | 15–19, 20–23 |
| Expected output: Data Quality Checklist | Slide 36 + `M3_Data_Quality_Checklist.md` |
| Storyline Business risk → … → Protect | Slide 2 chevrons. Order: business (3–4) → fundamentals (5–8) → checkpoints (9) → profiling (10–14) → rules (15–19) → statistics (20–23) → ML (24–29) → training/inference/evaluation (30–32) → gate (33) → integrated case (34) → practice (35) → checklist (36) → summary/M4 (37) |
| Profiling before validation; statistics before ML; algorithm before code; training before inference | Yes. No Python code is shown on slides. |
| Module boundaries | M4 (Prometheus/Grafana) and M5 (Airflow, claim risk, LLM) are only referenced. M6 governance appears only for rule ownership and model activation. |
| Mandatory visual concepts (26) | All covered. Several are combined: e.g. profiling vs validation vs anomaly detection on slides 2/8/10, fixed vs dynamic threshold on slide 21, and quarantine workflow + decision matrix on slide 33. |

## 3. Technical accuracy checks

| Topic | Check | Result |
|---|---|---|
| Statistics | mean/median example (5, 7, 8, 10, 500 → 106 / 8); z = (1,500 − 1,000)/100 = 5; IQR 39 − 23.25 = 15.75, upper fence 62.6; robust z (116 − 22)/√22 = 20.04 and (0 − 17)/√17 = −4.12, which match the evidence scores 20.041 / 4.123; scale floor confirmed (1.4826 × MAD < √baseline on both days) | Correct |
| Metrics | 85/17,633 = 0.48%; 153/17,633 = 0.87%; 1 − 18/17,633 = 99.90%; 1 − 222/17,633 = 98.74% | Correct |
| GX | GX Core 1.x terminology only. The project's actual objects are listed. Validation Definitions and Checkpoints are named as existing but not used. `mostly` and NULL behaviour are illustrated with actual results. | Correct (no 0.x API mixing) |
| Isolation Forest | Mechanism follows Liu et al. 2008/2012. Score conventions are checked against the scikit-learn 1.5 docs. The project's custom score (−decision_function, higher = more anomalous) is explained. "Not a probability" is stated. | Correct |
| Parameters | n_estimators 300, max_samples auto, contamination auto, random_state 42, threshold_quantile 0.95, split 2026-03-01: all from `config.yaml` | Matches implementation |
| Features | 6 IF features from `IF_FEATURES`; batch grain = arrival day (Asia/Jakarta); shift(1) | Matches implementation |
| Evaluation | All P/R/F1 and confusion counts from `step11_train_anomaly.json`. Full window = 471 days (TP + FP + FN + TN). | Matches evidence |
| Gate | Decisions FAIL / PASS_WITH_WARNINGS / PASS and the escalation rule match `decide_gate` and `evaluate` | Matches implementation |
| Scenarios | A (87/1/86), B (13 of 72 rows, 18.1%, 4 critical rules, BLOCKED) and C (116 vs 22, 0 vs 17; IF not flagged) match the scenario JSON files | Matches evidence |

## 4. Visual QA fix log

| Slide | Issue found in render | Fix |
|---|---|---|
| 2 | "90-minute plan" label overlapped the third approach card | Cards shortened, label moved |
| 4 | Last table row wrapped and pushed into the caption | Shorter value "0 / 116", column widths adjusted |
| 6 | Rule ID wrapped in the "Project control" column | Column widths rebalanced |
| 7 | Indented level rows caused overlap between the example and rule columns | Fixed column grid, shorter examples, 12 pt mono for rule IDs |
| 13 | Screenshot crop showed a stray "V" from the next panel | Re-cropped the dataset-statistics image |
| 16 | "Monitored" lifecycle chip overlapped the business-rule card | Ring centre and radius adjusted |
| 17 | Expectation name broke mid-word; GX note missing after stray-text cleanup | Name split at a word boundary; note re-added as visible text |
| 21 | Spike/drop callouts covered the chart lines | Callouts moved into the caption under the chart; masking note added |
| 23 | Lower whisker of the boxplot not drawn | Whisker drawn from the lower fence (floored at 0) to Q1 |
| 24 | Scatter axes crossed in the middle of the plot, with labels over the points | Axes set to cross at the minimum values |
| 25 | Long italic notes overflowed the lane | Shortened to "→ M5" / "→ M4" |
| 26 | Box title "monitoring.batch_metrics" wrapped | Renamed to "batch_metrics" with the schema in the subtitle |
| 27 | Panel 1 already isolated the outlier, contradicting the panel-2 caption | Split sequence redrawn (split 1 isolates nothing; split 2 isolates the outlier) |
| 28 | Parameter list cramped | Re-laid as two columns, 12 pt |
| 30 | Training → inference arrow crossed the inference label | Label split; vertical arrow to "load ACTIVE model" |
| 36 | Checklist table cells wrapped; caption touched the table | Column widths and short evidence labels; caption moved |
| 12, 17 | Hidden 1-pt helper text runs | Removed |

## 5. Text and visual balance

- Every slide has a visual element: a diagram, a native chart, a table, a screenshot or worked-number cards.
- The main body text is 13–17 pt. Titles are 30 pt.
- Some dense tables use 10.5–13 pt: slides 4, 6, 11, 18, 19, 26, 28, 29 and 36. They are readable on a projector, but a PDF handout is recommended for large rooms.
- Code is not shown. Commands appear only on the practice slide (35).

## 6. Known limitations

1. **Slide count 38** is above the preferred 25–35 (the maximum is 50). Slides 18 and 29 are optional with 0 live minutes; with them skipped, the live path is 35 content slides plus references.
2. **Two model versions exist.**
   - The evaluation numbers (slide 31) come from the evidence run `v20261202064039`, with threshold 0.0475.
   - The score histogram, scatter, time series and threshold sweep (slides 21, 24, 28 and 32) come from the latest V1 training output `v20261202074956`, with threshold 0.0485. That output is shared and is overwritten on retraining.
   - On the latest training, the IF test F1 is 0.40. This is noted in the guide.
3. **Isolation Forest underperforms the robust baseline** on this synthetic data. The test window holds only 4 anomalies, so the metrics are sensitive. The cause of the IF miss in scenario C is stated in the notes as a hypothesis, not as a verified finding.
4. **Per-rule counts come from run `dag1_basic_etl__143409`.** Other runs (e.g. LAB.md, or the V1 full-load evidence with 17,191 extracted claims) differ slightly. Slides always name the run they use.
5. **Not implemented (shown as conceptual):**
   - owner per quarantined record
   - automated record-level correction → revalidation → reprocessing
   - accuracy checks against source documents
   - drift monitoring
   - LOF, One-Class SVM and time-series detectors
   - GX Validation Definitions and Checkpoints
6. **Lab length.** LAB.md is about 90 minutes; the slot covers M3.3 hands-on plus trainer demos. M3.4 is a follow-up.
7. **Database.** Local PostgreSQL 16 was executed; the Supabase target is BLOCKED_BY_CREDENTIALS. In the V1 full-load evidence, anomaly inference ran before any model was active (NO_ACTIVE_MODEL).
8. **Standards checked at catalogue/abstract level.** ISO/IEC 25012 and DAMA-DMBOK2 were not read in full text. The claims made are limited accordingly.
9. **Render fonts.** QA used LibreOffice with safe fonts (Calibri/Cambria substitutes). Minor spacing differences are possible in PowerPoint.
10. **Thresholds and policies are training assumptions.** This covers the 5% escalation, 5× sum assured, the severity mapping and |z| > 3 / 3.5. They are not MSIG policy.

## 7. Trainer pre-delivery checklist

- [ ] Lab M1 completed on the trainer laptop; `python 17_Praktikum/cek.py M3` runs.
- [ ] step11 executed once so that an ACTIVE model exists before inference demos.
- [ ] Browser can open `06_Data_Quality_Anomaly_Detection/outputs/profiling/claims_full.html`.
- [ ] Do not project `.env`, `02_Synthetic_Data/trainer_only/`, or `17_Praktikum/M3_Data_Quality_Anomaly/kunci/`.
- [ ] Remind participants that the `MSIG_EXTRA_RULES` line goes into their own local `.env` (no secrets are involved in that line).
