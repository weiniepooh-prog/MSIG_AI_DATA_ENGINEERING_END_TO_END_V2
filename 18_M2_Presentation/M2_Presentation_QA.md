# M2 — Presentation QA Report

Deck: `M2_AI_Assisted_SQL_Engineering_MSIG.pptx` · 38 slides · 16:9 (13.333 × 7.5 in) · English slide text · Bahasa Indonesia speaker notes · planned 75 min (lab 20 min).

## 1. Checks performed

| Check | Method | Result |
|---|---|---|
| File validity | `scripts/office/validate.py` (schema, relationships, content types, charts) | PASS — "All validations PASSED!" |
| Editability | Built with pptxgenjs: native text boxes, shapes, tables and charts; theme + layouts (COVER, CONTENT); sections | PASS — no slide is a flattened image |
| Visual render | LibreOffice → PDF → JPEG (80 dpi); every slide inspected on 4-up contact sheets, problem slides re-rendered individually | PASS after fixes (section 3) |
| Speaker notes | `slide_text.py`: 38/38 slides have notes with TUJUAN … DURASI headings | PASS |
| Placeholder text | grep TODO / lorem / xxx | 0 found |
| Factual fidelity | Every number, table, column, path and command traced to a project file (see `M2_Reference_Register.md` §B, `M2_Concept_to_Practicum_Mapping.md`) | PASS |
| Status labels | Concept / Illustrative / Existing implementation / Validated / Reference only / Not executed shown as badges where relevant | PASS |
| Security | No credentials, host names, DB names of real systems or `.env` contents read or shown; only approved metadata and evidence files used | PASS |
| Positioning | Cover disclaimer: all data, scenarios and architecture are SYNTHETIC, training only, not MSIG Life production; evidence slides labelled "synthetic" | PASS |
| Timing | Sum of DURASI in notes = 75 min | PASS |

## 2. Evidence numbers used on slides (source check)

| Slide(s) | Numbers | Source |
|---|---|---|
| 9, 24, 25 | Pair errors −24.38%, +552.79%, −2.73%, +192.15%, −7.75%, −7.76%, DENIED | `15_Execution_Evidence/05_sql/sql_pairs_validation.md` |
| 14 | 24 objects, 299 columns, 28 relationships, 11 comments removed, 0 raw records, leak check CLEAN | `approved_metadata/metadata_extraction_report.json` |
| 16 | claim_status distribution, k = 10, `__SUPPRESSED__` 8 | `approved_metadata/data_profile_ai_approved.json` |
| 26, 35 | 23 tests passed | `15_Execution_Evidence/05_sql/pytest_sql.log` |
| 28–30 | B1 33.68×, B2 137.18×, B3 1.03×, B3b 9.12×, B4 2.93×, B5 197.69× (+32.4 ms build); plan details | `benchmark_results.md`, `plans/*.json` |
| 33 | PostgreSQL 9/9 PASS | `dialect_examples_postgresql.json` |
| 21, 36 | AI trial 5,842 claims / 684,335,026,000; target 9 passed | `17_Praktikum/M2_AI_Assisted_SQL/LAB.md` |

## 3. Fix log (visual QA)

| Slide | Issue | Fix |
|---|---|---|
| 8 | Star diagram past right margin; relationship label overlapped a line | Shifted diagram left; label moved to "fact → each dim = N:1" |
| 6 | Code block wrapped | Code font 10.5 pt |
| 7 | Empty right panel | Added "Column names alone cannot tell AI" bullets |
| 15 | Text too small | Raised to 12 pt |
| 17 | Numbered items misaligned (margin-array trick) | Rebuilt as box + circle + separate text box |
| 24 | Negative bar data labels collided with category axis | Values moved into category labels; data labels off; axis labels at "low" |
| 25 | Long SQL lines wrapped | Reformatted to short lines, faithful to source SQL |
| 31 | Evidence-loop boxes overlapped | Re-laid circle (centre y 3.45, radius 1.78, box h 0.48) |
| 34 | Text too small | 16 pt |
| 36 | Observe step overflowed | Shortened text |
| several | Stray 1-pt hidden text runs | Removed |

## 4. Known limitations (honest status)

1. **Claude Code workspace not executed.** `ai_workspace/.claude/settings.json` exists, but `PROJECT_STATUS.md` marks the Claude Code session as ILLUSTRATIVE_ONLY and `generated_sql/` is empty. Slides 11 and 17 are labelled accordingly. The only recorded AI-generated SQL is the LAB.md trial (qwen/qwen3.8-flash via OpenRouter).
2. **Lab length.** `LAB.md` is written for ±90 min; the slot is 20 min. Split recommended in the Teaching Guide and Mapping (trainer demos Langkah 1 & 3; participants do M2.2 + one M2.3 fix; M2.4 follow-up).
3. **Oracle and BigQuery not executed** — reference SQL only; only PostgreSQL ran (local PostgreSQL 16; Supabase target was not used).
4. **Benchmark is machine-specific** (PostgreSQL 16.14, Mac arm64, synthetic v1/large). Teach ratios and method, not milliseconds. Participants' numbers will differ.
5. **Run-to-run differences.** Numbers in `LAB.md` can differ slightly from `15_Execution_Evidence` because they come from separate runs of the synthetic generator/load.
6. **Slide count 38** exceeds the preferred 25–35 (within the 50 maximum). Slides 6, 12, 22 and 34 are marked optional and can be skipped (≈10 min saved).
7. **Some dense slides use 11–13 pt** (code and tables). Fine on a projector at normal room size; for large rooms use the PDF handout.
8. **Fonts.** Rendering checked in LibreOffice with safe fonts; minor spacing differences possible in PowerPoint.
9. **No live AI calls in the deck.** AI responses shown are either the recorded LAB.md trial or labelled illustrative examples.

## 5. Pre-delivery checklist for the trainer

- [ ] M1 lab environment ready (warehouse loaded, read-only roles created).
- [ ] `python 17_Praktikum/cek.py M2` runs on the trainer laptop.
- [ ] Bench DB ready if B-case plans will be shown live (otherwise use the evidence files).
- [ ] An AI chat tool available to participants; remind: paste only the generated prompt.
- [ ] Do not open `.env` or `05_AI_Assisted_SQL/outputs/internal/` on the projector.
