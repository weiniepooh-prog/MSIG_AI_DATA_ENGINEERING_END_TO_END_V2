# M2 — Presentation QA Report

Decks (built together by `python3 18_M2_Presentation/build/build_M2.py`; cover kept from `build/baseline/`, slides 2–40 built by code):

| Deck | Slides | Slide text | Speaker notes |
|---|---|---|---|
| `M2_AI_Assisted_SQL_Engineering_MSIG.pptx` | 40 | English | Bahasa Indonesia |
| `M2_AI_Assisted_SQL_Engineering_MSIG_ID.pptx` | 40 (same layout, order and numbering) | Bahasa Indonesia (technical terms, file/function/table names, commands, status values and chip labels stay English) | identical to the English deck |

16:9 (13.333 × 7.5 in) · planned 75 min (incl. Demos 1–3 and hands-on). QA date: 2026-12-13.
History: baseline 38 slides → v59 (59 slides: 23 added, 2 deleted) → **final 40 slides** (condensation 59 → 40 at user request: max 40 slides, larger typography; cut detail moved to notes, Storyboard and Trainer Guide; three knowledge checks merged into one on slide 29).

> **Visual QA status: render-based visual QA NOT DONE for the final version (disabled at user request); static lint only** (plus the build's own fit-check). The earlier 59-slide EN deck was rendered and viewed; the 40-slide EN and ID decks were never rendered.

## 1. Checks performed

| Check | Method | Result |
|---|---|---|
| Reproducible build | `build_M2.py` reads `build/baseline/` (never modified); shared `msig_deck.py` not edited (local helpers only) | PASS |
| Slide budget | ≤ 40 slides, EN = ID; 1 cover, 1 objectives, 3 demos (35–37), 1 knowledge check (29), 1 hands-on (38), 1 takeaways + next (39), 1 references (40) | PASS (40 / 40) |
| Typography | Calibri, code Menlo; titles 30 pt bold one line (max 53 chars EN / 54 ID); section label 11 pt; body 20 pt (min 18); tables, code, case sample tables 16 pt; chips / legend / source / slide number 10–12 pt; ≤ 6 bullets per list | PASS (build asserts every body run ≥ 16 pt and every title ≤ 55 chars) |
| Build fit-check | `build_M2.py` estimates text/table/code height for every box and aborts on overflow; scratch `fitcheck.py` re-checks the saved decks (titles, table bottoms, mono width, text height) | 0 violations EN, 0 ID |
| Static lint, EN | `python3 18_Presentation_Tools/lint_deck.py --min-body 16 <EN deck>` | **0 ERROR, 0 WARN**, 40 INFO (only runs < 16 pt: 11 pt section labels / chips / legend, 10 pt source, 12 pt cover kicker) |
| Static lint, ID | same, ID deck | **0 ERROR, 0 WARN**, 40 INFO (same categories) |
| ID completeness | `build_id()` → "0 paragraf belum diterjemahkan"; 621 entries in `build/id_translations.json` (re-extracted for the 40-slide deck; unused v59 entries dropped); `**bold**` / `` `code` `` markup preserved | PASS |
| ID overflow | ID strings that did not fit were shortened (e.g. slide 5 "Nama kolom tak memberi tahu AI:", case source lines 17–23) | PASS (static) |
| ID notes unchanged | Python check: notes of all 40 slide pairs EN = ID | PASS |
| Visual QA (render) | **NOT DONE for the final version** — PowerPoint/Keynote rendering disabled at user request (GUIDE ADDENDUM 2) | NOT DONE (static only) |
| Answer keys | Lint ANSWER_RE on notes; manual check: knowledge-check discussion points only in `M2_Trainer_Teaching_Guide.md` §9; no `kunci/*.sql` content in slides/notes; case SQL written new (ILLUSTRATIVE); slide 39 notes no longer pose the old summary questions | PASS |
| Factual fidelity | Every number traced to an evidence file or a read-only run of 2026-12-13 (§2, `M2_Reference_Register.md`) | PASS |
| Evidence tags | ACTUAL EVIDENCE / ILLUSTRATIVE EXAMPLE chips and context chips (TERMINAL / CLI, VS CODE, STREAMLIT UI, BROWSER) | PASS |
| Security | `.env` and `13_Infrastructure/docker/secrets/*` never opened; only read-only SELECT via `run_readonly()` / `cek.py M2`; no DB writes, no pipeline/airflow/service actions | PASS |
| Timing | Per-slide minutes in Storyboard / Trainer Guide sum to 75; optional slides 19, 20, 21, 40 save 1,5 min | PASS |

## 2. Evidence numbers used on slides (source check)

| Slide(s) | Numbers | Source |
|---|---|---|
| 6, 17–24 | Pair errors 01 −24.38 % (4,151 → 3,139), 02 +552.79 %, 03 −2.73 %, 04 +192.15 %, 05 −7.75 %, 06 −7.76 %, 07 DENIED | `15_Execution_Evidence/05_sql/sql_pairs_validation.md` (snapshot 2026-12-02) |
| 9–11, 35 | PASS, DENIED ×2, 24 objects / 299 columns / 28 relationships, 11 comments removed, 4 restricted columns, 0 raw records, CLEAN | `15_Execution_Evidence/05_sql/metadata_extraction_report.json` (2026-12-13); `step06_extract_metadata.py` |
| 8 | claim_status distribution, k = 10 | `approved_metadata/data_profile_ai_approved.json` |
| 12 | statement_timeout 120 000 ms / 15 000 ms; rejections "permission denied for table" (full_name), "permission denied for schema" (source.claims), guard message | `config.yaml`, `sqlcheck.py`; read-only `run_readonly()` runs 2026-12-13 |
| 15 | ILLUSTRATIVE incident_date SQL: 6 rows (ACCIDENT 835 … UNIT_LINK 470); 6,847 vs 7,176; 1,004,292,685,005 vs 1,040,874,385,005 → FAIL | read-only run with `sqlcheck.m22_basic` 2026-12-13 |
| 24, 38 | pytest 23 passed | `15_Execution_Evidence/05_sql/pytest_sql.log` |
| 26 | cek.py M2: 3 lulus, 5 gagal; ['?column?']; 14,006,451,720,084 vs 2,207,552,930,015; 14,871 vs 16,207; 1,064 vs 1,126; M2.4 44 vs 44 | `python 17_Praktikum/cek.py M2` 2026-12-13 (untouched latihan files) |
| 27–28, 37 | product_code grain: 12 rows, totals 7,176 / 1,040,874,385,005 PASS; enhanced missing 6, extra 12, cardinality 12 vs 6 FAIL | read-only runs `m22_basic` / `m22_enhanced` 2026-12-13 |
| 30–31 | B1 33.68×, B2 137.18×, B3 1.03×, B3b 9.12×, B4 2.93×, B5 197.69× (+32.4 ms build); plan details | `benchmark_results.md`, `plans/*.json` |
| 34 | PostgreSQL 9/9 PASS | `dialect_examples_postgresql.json` |

## 3. Lint interpretation

No WARN remain on either deck. INFO entries list runs below 16 pt; all of them are section labels, chips, legend, source lines, slide numbers or the cover kicker (allowed 10–12 pt). Two toolkit quirks were handled in the build: `add_code` / empty `add_text` leave an empty 20 pt run (removed by a post-pass, which cleared all code-block WARN), and `Deck.new_slide` has no slide-number placeholder (copied locally from the baseline layout). Static checks cannot exclude small rendering differences (font substitution, line wrap in narrow boxes), because no render was made.

## 4. Condensation log (59 → 40)

| Final slide(s) | Change |
|---|---|
| 3, 4, 6, 7, 8, 11, 12, 13, 16, 24, 25, 30, 31, 34, 39 | Merged 2–3 v59 slides each; slide shows the core visual, the merged slides' full notes are kept in the notes under `[v59 title]` headers |
| 29 | One knowledge check (6 questions) replaces v59 slides 22, 44 and 58; discussion points in Trainer Guide §9 |
| 17–23 | Cases redrawn at 16–18 pt; Case 7 correct SQL simplified (per customer key, no join to customers) |
| 40 | References cut to 12 short entries at 18 pt; full list in `M2_Reference_Register.md` |
| 1 | Baseline cover kept; disclaimer shortened, small text raised to ≥ 12/16 pt |

Full mapping v59 → final: `M2_Slide_Storyboard.md`, section "Slide mapping v59 → final (40)".

## 5. Known limitations (honest status)

1. **No render-based visual QA of the final EN or ID deck** (disabled at user request). Static lint 0 ERROR / 0 WARN and build fit-check only.
2. **Claude Code workspace not executed** (PROJECT_STATUS: ILLUSTRATIVE_ONLY; `generated_sql/` empty). There is no recorded AI transcript: the old baseline "qwen trial 5,842 / 684,335,026,000" no longer exists in LAB.md (now 7,176 / 1,040,874,385,005), so that slide was replaced by an ILLUSTRATIVE worked example (slide 15).
3. **cek.py M2 limitation is taught explicitly** (slides 25–28): required columns + grand totals vs one predefined reference; not a JOIN, grain or per-group proof; not a universal validator. cek.py has no keyword guard (the guard exists only in Streamlit `sqlcheck.guard`).
4. **Dense module** — 40 slides in 75 min; Cases 3–5 (19–21) and references (40) are optional.
5. **LAB.md discrepancy (not edited):** LAB.md says the benchmark has "1,3 juta baris"; evidence shows claims 172,576 / payments 227,835 / policies 42,000. Slides use the evidence.
6. **Slide 34 keeps `IS DISTINCT FROM`** from `dialects/` (pattern-level, also in cek.py's own hint) — accepted, not a kunci leak.
7. **Oracle and BigQuery not executed** — reference SQL only. Benchmark is machine-specific (PostgreSQL 16.14, Mac arm64).

## 6. Pre-delivery checklist for the trainer

- [ ] Page through both decks once in PowerPoint (not render-checked); pay attention to the case slides 17–23, demos 35–37 and the ID deck's longer strings.
- [ ] M1 lab environment ready (warehouse loaded, read-only roles created); `make app` running for Demo 3.
- [ ] `python 17_Praktikum/cek.py M2` runs on the trainer laptop (expect 3 lulus / 5 gagal on untouched files).
- [ ] Keep `kunci/` and the Trainer Guide §9 off the projector; never share them with participants.
- [ ] Do not open `.env` or `05_AI_Assisted_SQL/outputs/internal/` on the projector.
