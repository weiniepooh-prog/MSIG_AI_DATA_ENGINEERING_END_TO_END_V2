# M5 — Presentation QA Report

Deck:
- `M5_AI_in_Data_Pipeline_and_Workflow_MSIG.pptx` (English)
- `M5_AI_in_Data_Pipeline_and_Workflow_MSIG_ID.pptx` (Bahasa Indonesia)

Both decks come from `build/build_M5.py`; the `_ID` deck is made by `translate_deck.build_id` using `build/id_translations.json`. The two decks have identical slides, order, numbering and speaker notes.

Deck details:
- 38 slides: 36 CORE, 1 OPTIONAL (Demo 3) and 1 OPTIONAL_REFERENCE (references, 0 minutes).
- 16:9, MSIG theme, Calibri for text and Menlo for code.
- Speaker notes in Bahasa Indonesia on every slide.

Status date: 2026-12-13 (version 3, after ADDENDUM 3).

## 1. History and totals

| Version | Slides | Notes |
|---|---|---|
| Baseline (`build/baseline/`) | 37 | starting point |
| v2 (enhanced) | 58 | +25 new, −4 replaced: use-case cards, worked examples C and E, claim-risk detail, Airflow detail, 3 KCs, 3 demos |
| **v3 (final, ADDENDUM 3)** | **38** | condensed to ≤ 40 slides. Only the baseline cover is kept; the other 37 slides were rebuilt as single, clean slides. Removed detail moved to notes, the Storyboard and the Trainer Guide §11 |

| Item | Result |
|---|---|
| Duration | 90 minutes for CORE slides (Storyboard table). Practice slot 15 minutes = Demo 1 (3) + Demo 2 (4) + practice (8) |
| Speaker notes | 38/38, format TUJUAN · PEMBUKA · PENJELASAN · CONTOH · TANYA PESERTA · MISKONSEPSI · TRANSISI · DURASI. Detail cut from slides is under "Detail yang tidak lagi tampil di slide" |
| Knowledge check | 1 slide (35), 6 questions. Answers and reserve questions are in the Trainer Guide §9 only |

## 2. Curriculum alignment (§9 M5)

| Requirement | Slide |
|---|---|
| Three use cases, each with problem, approach, input, model, processing, output, destination table, human involvement, limits and an IPO diagram | Cards on 6, 9, 17. The full 9 attributes are in `M5_AI_Use_Case_Catalog.md` |
| Claim risk | Training vs inference 10 · target/label 11 · features with calculation (claim 18127) 12 · leakage 13 · actual metrics 14 · score → threshold → category 15 · registry and activation via DAG 05 16 |
| LLM chain Incident → Evidence → Sanitization → LLM → Validation → Human Review | 18. Also 19 (sanitization), 20 (contract and validation), 21 (mock / real / fallback), 22 (example E, no auto-remediation) |
| Airflow | 23 (DAG/task/operator/scheduler/branch), 24 (DAG vs pipeline, `python -m msig_de.pipeline task <id> --run-id`), 25 (actual DAG 04 flow), 26 (gate branching + ONE_FAILED), 27 (DAG 05 + 10/10) |
| Demos, practice, KC | 31–33, 34, 35 |
| Official output AI-Enhanced Workflow | 36 + `M5_AI_Enhanced_Workflow.md` |
| Cloud Composer (concept) | 30 |

## 3. Typography and structure (ADDENDUM 3)

- Titles are 30 pt and one line: English ≤ 51 characters, `_ID` ≤ 57 characters. `build_M5.py` asserts ≤ 55 for English.
- Body text is 18–20 pt. Tables, code and diagram labels are at least 16 pt.
- Only section labels, chips, the legend and the source footer use 10–11 pt.
- The cover keeps a 13 pt program label and a 12 pt disclaimer (footer function). Its 15 pt lines were raised to 16 pt.
- Nodes in diagrams have no 11 pt sub-labels any more. Functions and tables moved to tables or notes.
- Maximum 6 bullets per text block.
- Body words per slide (including node, chip and legend labels) are mostly 40–70, measured by script. Use-case cards and demo slides are at the top of that range because of labels.

## 4. Static checks (final)

| Check | English | `_ID` |
|---|---|---|
| `lint_deck.py --min-body 16` | 0 ERROR · 0 WARN | 0 ERROR · 0 WARN |
| Runs < 16 pt | 11 pt only (section, chips, legend) + cover 12/13 pt | same |
| Shapes below y 6.6 in (besides footer/slide number) | none | — |
| Untranslated paragraphs | — | 0 (636 unique paragraphs in the dictionary) |
| Slide number on new slides | slidenum placeholder copied by `Deck.new_slide` | same |

## 5. Visual QA — honest status

- **Renders done before the stop (v2, 58 slides):**
  - r1: all slides viewed.
  - r2: all slides viewed after the fixes. Fixes covered node sub-labels in the use-case cards and the incident chain, wrapped titles on slides 39 and 53, the slide-17 text, and the FORBIDDEN box.
  - The v2 `_ID` deck was never rendered.
- **Render-based visual QA was NOT DONE for the final version** (v3, 38 slides, English and `_ID`). Rendering was turned off at the user's request (ADDENDUM 2); only static lint was run.
- Overflow risk was reduced by:
  - conservative text lengths;
  - removing long identifiers from narrow boxes;
  - an extra geometry check (no shape outside the content area).
- Remaining risk to check visually when rendering is allowed again:
  - slide 25: task lists in the 5 stage cards (long names such as `claim_risk_classification`);
  - slides 6, 9, 17: node labels inside cylinder/hexagon shapes;
  - slide 29: position of the Grafana screenshot;
  - slides 31–33: demo instructions at 16 pt.

## 6. Technical accuracy

- All numbers are from evidence, read-only SQL or code/config (see Source on each slide and `M5_Reference_Register.md`).
- Corrected against the baseline:
  - scenario D 50.9 s → 38.0 s (37.97 s, interaction 18);
  - scenario A 87 / 0 / 87;
  - scenario C 116 vs 36 and 0 vs 34.5;
  - the LAB M5.4 trial (6 hypotheses);
  - step18: 14 re-validated, 13 OK, #8 parse error;
  - version folders 8 IF / 9 risk; registry 1 ACTIVE + 3 CANDIDATE per model.
- RF ROC-AUC 0.6561 / PR-AUC 0.2637 is taken from the baseline chart, which is based on step13 evidence.

## 7. Security

- No credentials, `.env` or `kunci/` on slides. Slide 34 carries a "Never show .env, API keys or kunci/" banner.
- The notes ship with the participant package, so they contain no KC answers (lint ANSWER_RE: 0 ERROR).
- The trainer-only Spearman metric is not shown.
- The work was read-only: no DB writes, no pipeline/Airflow runs, no external LLM calls during preparation.

## 8. Known limitations and discrepancies

1. `09_Airflow_Orchestration/README.md` says 9/10 runs, while the matrix and `PROJECT_STATUS.md` say 10/10. The deck uses 10/10.
2. LAB.md takes about 90 minutes against a 15-minute slot. The core is M5.1–M5.4 + M5.3; M5.5 is the full track or homework.
3. LAB.md prints numbers from a different retrain (11,028 / 1,938, ROC-AUC 0.6661). That version is not in the registry; the deck uses the ACTIVE v20261202064042.
4. Not implemented: model serving, async inference, Agentic AI, prediction history, drift monitoring, token-cost dashboard, Composer deployment.
5. Toolkit bugs found (reported, not fixed here):
   - `Deck.delete` before `new_slide` reuses partnames (zip "Duplicate name").
   - `translate_deck` drops dictionary keys that start with "_" (e.g. `_evidence()`); worked around with `code` markup.
   - `demo_slide` / `knowledge_check_slide` / `add_code(header=…)` use fixed 11–15 pt sizes, so own helpers were used in `build_M5.py`.
