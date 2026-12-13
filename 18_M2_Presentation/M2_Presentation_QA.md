# M2 — Presentation QA Report

Decks (built together by `python3 18_M2_Presentation/build/build_M2.py`, always from `build/baseline/`):

| Deck | Slides | Slide text | Speaker notes |
|---|---|---|---|
| `M2_AI_Assisted_SQL_Engineering_MSIG.pptx` | 59 | English | Bahasa Indonesia |
| `M2_AI_Assisted_SQL_Engineering_MSIG_ID.pptx` | 59 (same layout, order and numbering) | Bahasa Indonesia (technical terms, file/function/table names, commands, status values and chip labels stay English) | identical to the English deck |

16:9 (13.333 × 7.5 in) · planned 75 min (incl. 20-min practical with Demos 1–3). QA date: 2026-12-13. Baseline: 38 slides → 59 slides (23 added, 2 deleted, ~10 modified).

## 1. Checks performed

| Check | Method | Result |
|---|---|---|
| Reproducible build | `build_M2.py` starts from `build/baseline/`; baseline never modified; shared `msig_deck.py` not edited (local helpers only) | PASS |
| Static lint, EN | `python3 18_Presentation_Tools/lint_deck.py <EN deck>` | **0 ERROR**, 42 WARN (heuristic "possible overflow", see §3), 59 INFO |
| Static lint, ID | `python3 18_Presentation_Tools/lint_deck.py <ID deck>` | **0 ERROR**, 40 WARN (every one also appears in the EN deck with the same ratio, i.e. box-geometry heuristics), 59 INFO |
| ID completeness | `build_id()` → "0 paragraf belum diterjemahkan"; 1,044 unique paragraphs in `build/id_translations.json`; `**bold**` / `` `code` `` markup counts identical for all entries | PASS |
| ID notes unchanged | Python check: notes text of all 59 slide pairs EN = ID | PASS |
| Visual QA, EN | `render_deck.py --dpi 80` + 2×2 contact sheets; every slide viewed (render 1, render 2 and final render 3); fixes in §4 | PASS for the final EN build (render 3 made before rendering was disabled; slides changed after render 2 were re-viewed in render 3) |
| Visual QA, ID | **Render-based visual QA NOT DONE for the final ID deck** (PowerPoint rendering disabled at user request, GUIDE ADDENDUM 2); static lint only. Substitute: ID strings compared with EN lengths; every string > 12 % longer was reviewed and the tight ones shortened (titles ≤ 66 chars, KC questions ≤ EN length, demo labels, slide 14/32/47 notes) | NOT DONE (static only) |
| Answer keys | Lint ANSWER_RE on notes; manual check: KC answers only in `M2_Trainer_Teaching_Guide.md` §9; no `kunci/*.sql` content or path in slides/notes; case SQL written new (ILLUSTRATIVE) | PASS |
| Factual fidelity | Every number traced to an evidence file or a read-only run of 2026-12-13 (§2, `M2_Reference_Register.md`) | PASS |
| Evidence tags | ACTUAL EVIDENCE / ILLUSTRATIVE EXAMPLE chips and context chips (TERMINAL / CLI, VS CODE, STREAMLIT UI, BROWSER) on new slides | PASS |
| Security | `.env` and `13_Infrastructure/docker/secrets/*` never opened; only read-only SELECT via `run_readonly()` / `cek.py M2`; no DB writes, no pipeline/airflow/service actions | PASS |
| Timing | Per-slide minutes in Storyboard / Trainer Guide sum to 75; optional slides 6, 12, 27, 32, 33, 34, 52, 59 save 3,5 min | PASS (tight; see §5) |

## 2. Evidence numbers used on slides (source check)

| Slide(s) | Numbers | Source |
|---|---|---|
| 9, 30–37 | Pair errors 01 −24.38 % (4,151 → 3,139), 02 +552.79 %, 03 −2.73 %, 04 +192.15 %, 05 −7.75 %, 06 −7.76 %, 07 DENIED | `15_Execution_Evidence/05_sql/sql_pairs_validation.md` (snapshot 2026-12-02) |
| 14–16 | PASS, DENIED ×2, 24 objects / 299 columns / 28 relationships, 11 comments removed, 4 restricted columns, 0 raw records, CLEAN | `15_Execution_Evidence/05_sql/metadata_extraction_report.json` (2026-12-13); `step06_extract_metadata.py` |
| 18 | claim_status distribution, k = 10 | `approved_metadata/data_profile_ai_approved.json` |
| 20 | statement_timeout 120 000 ms / 15 000 ms; rejections "permission denied for table" (full_name), "permission denied for schema" (source.claims), guard message | `config.yaml`, `sqlcheck.py`; read-only `run_readonly()` runs 2026-12-13 |
| 26 | ILLUSTRATIVE incident_date SQL: 6 rows (ACCIDENT 835 … UNIT_LINK 470); 6,847 vs 7,176; 1,004,292,685,005 vs 1,040,874,385,005 → FAIL | read-only run with `sqlcheck.m22_basic` 2026-12-13 |
| 38, 57 | pytest 23 passed | `15_Execution_Evidence/05_sql/pytest_sql.log` |
| 41 | cek.py M2: 3 lulus, 5 gagal; ['?column?']; 14,006,451,720,084 vs 2,207,552,930,015; 14,871 vs 16,207; 1,064 vs 1,126; M2.4 44 vs 44 | `python 17_Praktikum/cek.py M2` 2026-12-13 (untouched latihan files) |
| 42–43 | product_code grain: 12 rows, totals 7,176 / 1,040,874,385,005 PASS; enhanced missing 6, extra 12, cardinality 12 vs 6 FAIL | read-only runs `m22_basic` / `m22_enhanced` 2026-12-13 |
| 46–48 | B1 33.68×, B2 137.18×, B3 1.03×, B3b 9.12×, B4 2.93×, B5 197.69× (+32.4 ms build); plan details | `benchmark_results.md`, `plans/*.json` |
| 51 | PostgreSQL 9/9 PASS | `dialect_examples_postgresql.json` |

## 3. Lint WARN interpretation

All WARN are "kemungkinan overflow" heuristics (text length × font vs box). On the EN deck, each warned slide was checked visually in the renders and fits (e.g. slides 16, 22, 26, 31, 35, 36, 44, 54–56). The ID deck has the same warnings with the same ratios, so they reflect box geometry, not translation length. One ID-only warning (slide 14, "Siapa menjalankan …") was removed by shortening the string. Because the ID deck was not rendered, small 2-line wraps in narrow boxes (demo step labels, case result notes) cannot be excluded. Check slides 14, 22, 30–36, 44 and 54–56 in PowerPoint before delivery.

## 4. Fix log (visual QA, EN)

| Slide(s) | Issue | Fix |
|---|---|---|
| all new | No slide number (toolkit `Deck.new_slide` lacks the placeholder) | Local `add_slide_numbers()` copies the SLIDE_NUMBER placeholder |
| 30–36 | Result notes overflowed; case 4 title wrapped; case 2 evidence overflow; case 7 table too tall, header "cust_key" wrapped | Min code height 1.62 in, shorter notes and title, side-by-side sample tables, smaller sample, proportional result-table columns |
| 20 | Rejection table overflow | Plain 4-row table @13 pt |
| 39–40 | Caption hidden; cards overflow | Caption moved; code height 3.9 in, cards at y 5.32 |
| 55 | Step 4 text too long | Shortened; full command in notes |
| 14, 26 | Node text / header too long | Shortened |

## 5. Known limitations (honest status)

1. **ID deck not visually checked** (rendering disabled at user request). Static lint 0 ERROR only.
2. **Claude Code workspace not executed** (PROJECT_STATUS: ILLUSTRATIVE_ONLY; `generated_sql/` empty). There is no recorded AI transcript: the old baseline "qwen trial 5,842 / 684,335,026,000" no longer exists in LAB.md (now 7,176 / 1,040,874,385,005), so that slide was replaced by an ILLUSTRATIVE worked example (slide 26).
3. **cek.py M2 limitation is taught explicitly** (slides 39–43): required columns + grand totals vs one predefined reference; not a JOIN, grain or per-group proof; not a universal validator. cek.py has no keyword guard (the guard exists only in Streamlit `sqlcheck.guard`).
4. **Baseline text sizes.** Many baseline slides keep 12–14 pt text (not bumped, to avoid re-layout); new slides use ≥ 15 pt for body/tables and ≥ 13 pt for evidence boxes.
5. **Slide count 59** — dense for 75 min; optional slides are marked, and Cases 3–5 can be skipped.
6. **LAB.md discrepancy (not edited):** LAB.md says the benchmark has "1,3 juta baris"; evidence shows claims 172,576 / payments 227,835 / policies 42,000. Slides use the evidence.
7. **Slide 51 keeps `IS DISTINCT FROM`** from `dialects/` (pattern-level, also in cek.py's own hint) — accepted, not a kunci leak.
8. **Oracle and BigQuery not executed** — reference SQL only. Benchmark is machine-specific (PostgreSQL 16.14, Mac arm64).

## 6. Pre-delivery checklist for the trainer

- [ ] M1 lab environment ready (warehouse loaded, read-only roles created); `make app` running for Demo 3.
- [ ] `python 17_Praktikum/cek.py M2` runs on the trainer laptop (expect 3 lulus / 5 gagal on untouched files).
- [ ] If using the ID deck: page through slides 14, 22, 30–36, 44, 54–56 in PowerPoint once (not render-checked).
- [ ] Keep `kunci/` and the Trainer Guide §9 off the projector; never share them with participants.
- [ ] Do not open `.env` or `05_AI_Assisted_SQL/outputs/internal/` on the projector.
