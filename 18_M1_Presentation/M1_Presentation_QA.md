# M1 — Presentation Quality Assurance

Decks:
- `M1_Data_Engineering_Fundamentals_MSIG.pptx` (English slide text, Indonesian speaker notes)
- `M1_Data_Engineering_Fundamentals_MSIG_ID.pptx` (identical layout and slide numbers; slide text in Indonesian; speaker notes unchanged)

Both are produced by `build/build_M1.py`, which always starts from the untouched `build/baseline/` copy. Reviewed and rebuilt 13 December 2026.

## 1. Summary

| Check | Result |
|---|---|
| Slide count | **37 → 60**: 1 baseline slide deleted ("Getting incremental right", replaced by a detailed sequence), 24 new slides added, about 20 baseline slides corrected (text and/or notes) |
| Core / optional | 55 core · 5 optional (5, 7, 11, 43, 51) · references slide 60 |
| Delivery time | Speaker-note durations across all 60 slides add up to **≈ 136 min**. The M1 slot is **90 min**, so use the 90-minute path in `M1_Trainer_Teaching_Guide.md` §3 (compress sections C/D, merge demos 30/44 into the hands-on steps, move knowledge checks to the wrap-up). The full deck is a deep-dive superset; this is a known gap |
| Static lint (`lint_deck.py`) | EN: **0 ERROR**, 23 WARN, 60 INFO · ID: **0 ERROR**, 22 WARN, 60 INFO |
| Render-based visual QA | English: an intermediate build was rendered and **all 60 slides were viewed**; the issues found were fixed (see §8), but **render-based visual QA was NOT DONE on the final version** (rendering disabled at user request, 13 Dec 2026). Indonesian deck: **never rendered**; static lint only |
| Speaker notes | 60 / 60 slides, about 10,700 words, Bahasa Indonesia. New slides follow TUJUAN / PEMBUKA / PENJELASAN / CARA MEMBACA KODE / CONTOH / PERTANYAAN / MISKONSEPSI / TRANSISI / DURASI |
| Participant safety | No knowledge-check answers in slides or notes. They used to be in baseline slides 25, 29 and 36 (old numbering); those were removed and the answers moved to the Trainer guide §8. The `kunci/` path was removed from the participant-visible mapping |
| Placeholder text | None |

## 2. Curriculum alignment (official M1 syllabus)

| Syllabus topic | Slides | Depth |
|---|---|---|
| Data pipeline lifecycle | 5–15 | Terms, lifecycle, sources, three layers, data contract (`contracts.py`), config + SQLAlchemy roles (`config.yaml`, `db.py`), OLTP/OLAP, ETL/ELT, real transformations, IPO of one batch run (file and function per stage), star schema and grain |
| Full / incremental / watermark | 16–31 | Basics → ties (illustrative table) → composite code in `etl.py` with real tie evidence → safety lag timeline → upper bound code → late data / overlap / clock skew → commit rule (Scenario D) → `commit_watermark()` code → idempotency → upsert code and evidence → reconciliation formula from code with real numbers → recap → CLI/GUI context → demo → knowledge check |
| Batch vs streaming | 32–45 | Models, choice, state vs event, Kafka, Producer → Broker → Consumer → Destination in code, offset commit timing, crash evidence, outbox concept and code, CDC concept and `debezium_consumer.py`, hybrid (optional), demo, knowledge check |
| Orchestration basics | 46–51 | Unchanged baseline content (renumbered) |
| Expected output: Pipeline Architecture Overview | 2, 57, 58 | Worksheet `17_Praktikum/M1_Fundamentals/latihan/m1_arsitektur.md` |

## 3. Technical accuracy (numbers on new or corrected slides)

| Fact | Source | Tag |
|---|---|---|
| Composite watermark, upper bound `now() - make_interval(secs => :s)`, sort, proposed watermark | `msig_de/etl.py` lines 72–95 | VS CODE |
| `safety_lag_seconds: 5`, `overlap_minutes: 10`, `watermark_strategy: composite` | `00_Project_Configuration/config.yaml` lines 28–31 | VS CODE |
| 152 shared `updated_at` values, 310 claims, max 8 at 2026-06-30 16:59:00 UTC | read-only SELECT on `source.claims`, 13 Dec 2026 | ACTUAL EVIDENCE |
| Commit only if publish AND reconciliation SUCCESS; never moves backwards | `msig_de/warehouse.py::commit_watermark` | VS CODE |
| Scenario D: watermark held at 2026-07-29 19:51:38+07; 17,820 = 17,820 distinct; rerun → 2026-07-30 19:54:16+07, 17,862 rows | `15_Execution_Evidence/11_scenarios/scenario_D.json` | ACTUAL EVIDENCE |
| Upsert `ON CONFLICT (claim_id) … WHERE EXCLUDED.source_updated_at >= …` | `msig_de/warehouse.py` `UPSERTS['fact_claim']` | VS CODE |
| 75 rows = 35 new + 40 updates; 16,666 → 16,701; rerun 0 | `15_Execution_Evidence/04_fundamentals/incremental_inc_20261202T064050_d2dacd.json` | ACTUAL EVIDENCE |
| Reconciliation published = staged − quarantined − duplicates (4 tables, full run `full_20261202T064024_9fbede`) | `msig_de/warehouse.py::reconcile` lines 208–254; `full_load_full_20261202T064024_9fbede.json` | ACTUAL EVIDENCE |
| Streaming: 3,818 + 65 = 3,883; crash after 40 (offsets 0/0/0); restart 3,888 read / 3,843 inserted / 43 dup / 2 DLQ; replay 0 inserted; p50 ≈ 30 ms, p95 ≈ 59 ms; 8/8 checks | `15_Execution_Evidence/04_streaming/streaming_demo_results.json` (2026-12-12, LOCAL_LOG) | ACTUAL EVIDENCE |
| Outbox relay: 8 calls (7 × 500 + 318) | same file; `streaming/producer.py::relay_outbox` | ACTUAL EVIDENCE |
| CDC parser: 6 hand-written samples → UPSERTED ×3, STALE_OR_DUPLICATE_SKIPPED, DELETED, TOMBSTONE_IGNORED | `debezium_parser_samples_run.json`, `cdc/debezium_consumer.py` | ACTUAL EVIDENCE (samples) |
| Streamlit has 21 pages | `12_Application/app.py` | VS CODE |

Small tables (claims 101–105, ties 101–105, claim 501, 10:00:08 timeline) are tagged ILLUSTRATIVE EXAMPLE on the slide.

## 4. Discrepancies found and fixed (presentation corrected; code not changed)

1. Streaming numbers were out of date: 682/747 events, p50 31 ms, p95 56 ms, batch 2.5 s. They are now 3,818/3,883, 30/59 ms and ≈ 1.2 s (run of 2026-12-12).
2. Scenario D numbers were out of date (watermark 2026-07-10, 17,069/17,112). They are now updated from `scenario_D.json`.
3. The deck said Streamlit had 12 pages; `app.py` defines 21.
4. Knowledge-check answers were in participant-visible notes on old slides 25, 29 and 36. They have been moved to the Trainer guide §8.
5. Overclaims:
   - Old slide 15 said "reconciliation proves nothing is missing" and "clock skew → upper bound + reconciliation".
   - Old slide 22 said reconciliation proves nothing is missing.
   - In the code, `source_count` is stored but not compared. The deck now says reconciliation proves every **extracted** row is accounted for, and treats clock skew as a documented limitation.
6. The GUIDE section name "D. Pipeline Execution" is actually "D. End-to-End Pipeline Execution" in `app.py`.
7. Debezium docs (3.7 stable) vs the 2.7 label inside the sample evidence: the deck cites the docs version.
8. LAB.md marks the M1.4 solution as REFERENCE, and `msig_de/etl.py` already shows the correct composite query. Slide 19 shows that code, so the exercise is effectively demonstrated. This is a pedagogical trade-off, recorded for the trainer.

## 5. Text and visual balance

Every new slide pairs a concept with a diagram, table, timeline, flow, or code excerpt with highlighted lines.
- New slides: body text ≥ 18 pt (cards 17–18 pt), code and tables ≥ 16 pt.
- Demo slides use 15 pt step text (toolkit `demo_slide`).
- Baseline slides that were kept still use 11–14 pt in dense diagrams (DAG slide 48, Kafka slide 35, comparison tables 33 and 43). They were not split, to keep the baseline structure.

## 6. Static lint warnings (final build)

EN WARN (23), all "possible overflow" estimates:
- slide 15: mart descriptions (baseline)
- slide 16: illustration text (baseline)
- slide 21: two config/code lines
- slide 24: Scenario D callout
- slide 30: 7 demo steps
- slide 37: code
- slide 44: 7 demo steps
- slide 45: Q2
- slide 47: Airflow capability card (baseline)

The intermediate render showed all of these fitting visually, except that slide 21's config line looked tight but readable.

ID WARN (22): the same slides as EN. The Indonesian strings that caused extra warnings were shortened instead of changing layout:
- slide 4, 5, 7, 8, 9 titles/body
- slide 17 callout
- titles on 25, 26, 38, 42
- slide 31 Q2
- slide 37 header
- slide 56 card

None of the remaining ID warnings has been confirmed visually, because rendering was disabled.

## 7. References

See `M1_Reference_Register.md`. Its slide numbers were renumbered for the 60-slide deck, and they apply to both the EN and the `_ID` deck. Project code and read-only evidence were added as P4–P6.

## 8. Visual QA log (intermediate English render r1, all 60 slides viewed, before rendering was disabled)

| Slide | Issue | Fix in final build (not re-rendered) |
|---|---|---|
| 10 | Both code blocks touched their bottom edge | Cards 1.15 in high; code heights 1.75/1.7; callout moved to y 6.15; card text shortened |
| 14 | IPO sub-labels wrapped (`msig_de/warehouse.py`, `monitoring.reconciliation`) | Sub-labels shortened to file names; `monitoring` + `.reconciliation`/`.watermarks`; "Run by" line shortened |
| 19 | Last code line touched the bottom | Code height 3.6; evidence boxes moved to y 5.05 |
| 20 | Empty band under the title | Added the line "Example: the run starts when the database clock shows 10:00:08." |
| 36 | Arrow labels clipped; broker/destination sub-labels wrapped | Labels `append`/`read`/`INSERT`; subs shortened; details moved into the cards |
| 40 | Arrow label "publish" clipped | Label changed to `send` |
| 42 | `STALE_OR_DUPLICATE_SKIPPED` wrapped in the table | Code narrowed to 5.9 in (one line split); Action column widened to 3.15 in |
| 43 | Overclaim "reconciliation proves nothing is missing" | Text corrected |
| 1–9, 11–13, 15–18, 21–35, 37–39, 41, 44–60 | No blocking issue | — |

## 9. Known limitations / remaining gaps

1. Render-based visual QA was NOT DONE for the final version of either deck (disabled at user request). The fixes in §8 were checked only by static lint. The `_ID` deck was never rendered.
2. The full deck needs about 136 min; the 90-minute path depends on the trainer compressing it (Trainer guide §3).
3. Kafka, Debezium, Docker and Supabase were not executed. Streaming evidence comes from LOCAL_LOG, and CDC evidence comes from 6 hand-written samples.
4. Baseline slides that were kept still contain 11–14 pt text in dense diagrams.
5. `cek.py M1` (read-only, 13 Dec 2026): 7 pass, 4 fail. The fails are because M1.4 and the worksheet are not filled yet, which is expected before the lab.
6. A PowerPoint lock file (`~$M1_…pptx`) was present. If the deck is open in PowerPoint, close it and reopen it to see the new version.
