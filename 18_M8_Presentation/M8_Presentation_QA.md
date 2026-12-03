# M8 — Presentation Quality Assurance

**QA date:** 3 December 2026

**Files checked**
- `M8_Presentation_and_Discussion_MSIG.pptx` — 15 slides: 14 CORE + 1 optional references
- `M8_Participant_Final_Presentation_Template.pptx` — 8 slides
- `M8_Participant_Evaluation_Scorecard.xlsx`

## 1. Count and duration

| Check | Result |
|---|---|
| Trainer deck in the preferred 10–15 range, max 50 | ✓ 15 |
| Participant template ≈ 6–8 slides | ✓ 8 |
| 90-minute plan | ✓ Briefing 10 (slides 1–9) + presentations 40 + questions 20 (slide 10) + feedback 15 (slides 11–13) + close 5 (slide 14) = 90 |
| Wrap-up session kept separate | ✓ Slides 3, 13 and 14 and the guide name 16.15–17.00 as a separate session |
| Schedules for 4 / 5 / 6 / 7+ groups and a contingency plan | ✓ Slide 3 + guide §3, §5 |

## 2. Curriculum alignment

- **Official syllabus:** "Share results and receive feedback". **Official output:** Final Presentation. Both are preserved on the cover, slide 3 and slide 14.
- **Storyline order:**
  1. Problem
  2. Solution and architecture
  3. Demonstration
  4. AI
  5. Evidence
  6. Evaluation
  7. Questions
  8. Feedback
  9. Production gap
  10. Opportunities
  11. Close and hand-over to Wrap-up
- **Six activities covered:** EXPLAIN, DEMONSTRATE, VALIDATE, EVALUATE, DISCUSS, IMPROVE.
- **No repeated lectures:** M1–M6 are not re-taught. Content is limited to evaluation and discussion.

## 3. Assessment quality

| Check | Result |
|---|---|
| Weights total 100% | ✓ The workbook checks this (`Weights!C14` shows "OK") |
| Illustrative calculation | ✓ 0.40 + 0.60 + 0.75 + 0.80 + 0.40 + 0.40 + 0.75 + 0.20 = **4.30**. Matches the deck, the rubric document and the workbook "Guide" sheet (computed by formula) |
| Workbook formulas | ✓ 52 formulas, 0 errors (LibreOffice recalculation) |
| Final score shows only when all 8 scores exist | ✓ Tested on a copy: 8 scores → 4.30 "Meets target"; 7 scores → blank |
| Score input validation | ✓ Whole numbers 1–5 with an error message; drop-down lists for execution status, category, priority and point type |
| No fabricated participant scores | ✓ All scorecard inputs are blank; the illustrative example appears only on the Guide sheet, labelled ILLUSTRATIVE |
| Reference vs participant achievement kept apart | ✓ Slide 2 warning; "TRAINER REFERENCE" badges on slide 5; fairness rules in the rubric §5 |
| Rubric source stated honestly | ✓ Weights are labelled as the proposed instructional rubric from the master prompt, not an external framework |
| Official rubric precedence | ⚠ `LAB.md` contains a 6-criterion rubric (15/25/20/20/10/10). The trainer must pick one before the session. Mapping is in rubric §6 |
| ≥ 4.0 target | ⚠ Not found in the provided syllabus or project. Shown as "to be confirmed"; editable cell `Weights!C16` |

## 4. Project consistency (facts and their sources)

| Fact | Source |
|---|---|
| 39/39 scenario expectations; 107 tests passed; praktikum 89/89 (macOS) | `PROJECT_STATUS.md` |
| Scenario B 9/9; per-scenario timings | `scenario_summary.md` (B = 138.2 s with REAL_API LLM; LAB clean-environment run 1.4 s) |
| IF F1 0.333 vs robust baseline 0.889; risk ROC-AUC ≈ 0.67; LLM latency 36–135 s; no HA, TLS or Alertmanager receiver | `known_limitations.md` |
| REAL_API executed (B, D, Airflow); Anthropic provider not executed; mock labelled; Composer illustrative; Supabase blocked; Kafka/Docker blocked; Streamlit write actions not executed | `PROJECT_STATUS.md` |
| 12 Streamlit pages; commands | `12_Application/README.md`, `M7 LAB.md` |
| Screenshots | Real files from `15_Execution_Evidence`, labelled TRAINER REFERENCE; no secrets visible (checked visually) |

**Participant deliverables:** none were found in the project folders, so all participant materials are blank templates.

## 5. Visual QA

All 23 slides (15 trainer + 8 template) were rendered and inspected.

| Slide | Issue | Fix |
|---|---|---|
| 5 | Screenshots overlapped their captions | Image height capped |
| 8, 14 | Titles wrapped | Shortened |
| 9 | ILLUSTRATIVE badge overlapped the table total row | Row height reduced |
| 13 | Last filter step clipped | Spacing reduced |
| Template | A line-colour error at build time | Fixed |

**Fonts**
- **Trainer deck:** body 13–16 pt; 41 of 321 text runs are below 13 pt (footer, source lines, badges, screenshot captions).
- **Template:** placeholders are 14 pt.
- **Remaining gap:** this is still below the master prompt's preferred 18–24 pt for body text, though larger than M6. Main cards and takeaways use 14–17 pt.
- **Screenshots:** reduced in size, so their internal text is not projector-readable. They show what evidence looks like; the trainer should open the originals when detail matters.

## 6. References

- ISO/IEC 25010:2023 verified on iso.org.
- NIST AI 100-1, Breck et al. 2017, Sculley et al. 2015, OWASP LLM 2025 and Airflow docs carried over from the M5/M6 verification.
- No business impact, productivity or performance claims are made.

## 7. Speaker notes

- All 15 trainer slides have Bahasa Indonesia notes.
- Each note covers: objective, explanation, facilitation, visual, participant responsibilities, evaluation guidance, discussion questions with answer direction, misconceptions, feedback, duration, transition.
- Template slides carry short group guidance notes.

## 8. Known limitations

- No actual participant outputs were available. All evaluations stay blank until the session.
- The M7 trainer deck (`18_M7_Presentation`) was not found on the device. M8 relies on the M7 LAB and project evidence instead.
- Praktikum was verified on macOS only. Windows groups may need recorded evidence for Airflow.
