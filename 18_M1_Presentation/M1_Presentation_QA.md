# M1 — Presentation Quality Assurance

## Decks

- `M1_Data_Engineering_Fundamentals_MSIG.pptx`: English slide text, Indonesian speaker notes.
- `M1_Data_Engineering_Fundamentals_MSIG_ID.pptx`: the same 39 slides in the same order, layout and numbering. Slide text is Indonesian; speaker notes are unchanged.

Both decks are produced by `build/build_M1.py`. The script always starts from the untouched `build/baseline/` copy.
Reviewed and rebuilt on 13 December 2026, including the ADDENDUM 3 condensation and typography pass.

## 1. Summary

| Check | Result |
|---|---|
| Slide count | Baseline **37** → enhanced **60** → condensed **39** (ADDENDUM 3: max 40). EN and `_ID` are identical in count and order |
| Condensation | 21 slides merged or deleted. Their notes content moved into the target slide's notes as **MATERI TAMBAHAN**, and into the Storyboard (condensation map plus "Detail moved from removed slides") and Trainer guide §7–§8 |
| Rebuilt slides | 21 baseline slides (2–4, 6, 8, 10–13, 16, 19, 21, 23, 25, 27, 29, 32, 34, 35, 36, 37) were rebuilt as clean new slides; only the cover is still a baseline slide |
| Core / optional | 38 core · 1 optional (39 References) |
| Delivery time | Speaker-note durations add up to exactly **90 min**, including the 20-min hands-on |
| Typography | Titles: one line, 30 pt bold, ≤ 55 characters EN (longest 55) and ≤ 58 characters ID. Body text is 18–20 pt; tables and code are ≥ 16 pt; flow sub-labels and demo steps are 16 pt. Runs below 16 pt are limited to section labels (11 pt), Source footers (10 pt) and chips, legend and arrow labels (11–12 pt). The knowledge-check footnote is 12 pt. Code is in Menlo; all other text uses the theme font |
| Static lint (`lint_deck.py --min-body 16`) | EN: **0 ERROR, 0 WARN**, 39 INFO (only 10–12 pt runs, all of the kinds listed above) · ID: **0 ERROR, 0 WARN**, 39 INFO (same; the 10 pt runs are the "Sumber:" footers) |
| Render-based visual QA | **NOT DONE for the final version** (rendering disabled at user request). The earlier 60-slide English build was rendered and all slides were viewed, but the 39-slide decks have never been rendered. Checked by static lint plus conservative text lengths only |
| Speaker notes | 39 / 39 slides, about 8,600 words, Bahasa Indonesia. TRANSISI was rewritten for the new order; DURASI was reset |
| Participant safety | No knowledge-check answers in slides or notes. The answers to the single knowledge-check slide (37), plus the earlier extra questions, are only in Trainer guide §8 |
| Translations | `build/id_translations.json`: 606 strings in use, 0 missing |

## 2. Curriculum alignment (official M1 syllabus)

| Syllabus topic | Slides | Depth |
|---|---|---|
| Data pipeline lifecycle | 5–12 | Lifecycle, layers, data contract, config + SQLAlchemy roles, ETL/ELT, real transformations, IPO of one batch run, star schema and grain |
| Full / incremental / watermark | 13–21 | Full vs incremental with evidence, ties, composite code with real ties, safety lag + upper bound code, late data/overlap/clock skew, `commit_watermark()` + Scenario D, upsert + evidence, reconciliation with real numbers and its limits, demo |
| Batch vs streaming | 22–30 | Models + choice, Kafka concepts, Producer → Broker → Consumer → Destination in code, offset commit timing, crash evidence, outbox, CDC concept + consumer code, demo |
| Orchestration basics | 31–33 | Why, DAG/task/dependency with the project DAG, real Airflow evidence (10/10) |
| Expected output: Pipeline Architecture Overview | 2, 36, 38 | Worksheet `17_Praktikum/M1_Fundamentals/latihan/m1_arsitektur.md` |

## 3. Technical accuracy

All numbers are unchanged from the verified 60-slide version; see `M1_Reference_Register.md` (P2, P4–P6).
- **Watermark and reconciliation:** composite/upper-bound code from `etl.py` lines 72–95; `safety_lag_seconds: 5`; ties (152 / 310 / max 8); Scenario D (2026-07-29 19:51 → 2026-07-30 19:54); 75 = 35 + 40 and 16,666 → 16,701 with rerun 0; reconciliation for 4 tables from `full_load_full_20261202T064024_9fbede.json`.
- **Streaming:** 3,818 + 65 = 3,883; crash after 40; 43 duplicates; 2 DLQ; replay 0; p50 ≈ 30 ms; 8 relay calls; 6 CDC samples.
- **Airflow:** matrix 10/10.

## 4. Discrepancies found (presentation fixed; code not changed)

1. Streaming numbers were outdated (682/747 events, 31/56 ms, 2.5 s).
2. Scenario D numbers were outdated.
3. The deck said Streamlit has 12 pages; `app.py` defines 21.
4. Knowledge-check answers were in participant notes.
5. Reconciliation and clock skew were overclaimed. `source_count` is stored but never compared, and clock skew is only a documented limitation.
6. The GUIDE uses the Streamlit name "D. Pipeline Execution"; the actual section is "D. End-to-End Pipeline Execution".
7. Debezium docs are version 3.7, while the sample label says 2.7.
8. The M1.4 reference logic is visible in `msig_de/etl.py` and is shown on slide 15.

## 5. Static lint and how warnings were resolved (no rendering)

- **Code headers:** bumped from 13 to 16 pt, with vertical margins set to 0 so they fit in one line.
- **Demo slides:** use a build-local layout (`my_demo`, rows 0.74 in, max 6 steps). Step 7 of each demo moved to the notes as LANGKAH LANJUTAN.
- **Consumer code (slide 25):** block enlarged.
- **Over-long body text:** shortened on slides 11, 17, 27 and 31.

## 6. References

See `M1_Reference_Register.md`, renumbered for the 39-slide deck and valid for both EN and `_ID`. Slide 39 lists the 13 sources in short form.

## 7. Visual QA history

| When | What | Status |
|---|---|---|
| 13 Dec, 60-slide intermediate EN build | Rendered; all 60 slides viewed. Issues on slides (old numbers) 10, 14, 19, 20, 36, 40, 42, 43 fixed in code | Fixes never re-rendered |
| 13 Dec, final 39-slide EN + ID | Rendering disabled at user request (ADDENDUM 2) | **render-based visual QA NOT DONE for the final version (disabled at user request); static lint only** |

## 8. Known limitations / remaining gaps

1. There is no visual confirmation of the 21 rebuilt slides or the new demo layout. Diagram geometry has not been checked by eye: the star schema (12), Kafka partitions (23), DAG rows (32) and the Airflow screenshot scale (33). Render once before delivery when rendering is allowed again.
2. Some slides exceed the target of about 45 body words because they are diagram labels or lists by design: the demos (21, 30), the knowledge check (37) and the references (39).
3. Kafka, Debezium, Docker and Supabase were not executed. Streaming evidence comes from LOCAL_LOG, and CDC evidence from 6 hand-written samples.
4. `cek.py M1` (read-only run, 13 Dec 2026) gave 7 pass and 4 fail. The fails are expected before the lab: M1.4 and the worksheet are not filled in yet.
5. A PowerPoint lock file (`~$M1_…pptx`) is present. Close and reopen PowerPoint to see the new deck.
