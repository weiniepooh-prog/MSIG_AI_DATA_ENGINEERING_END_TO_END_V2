# M1 — Presentation Quality Assurance

Deck: `M1_Data_Engineering_Fundamentals_MSIG.pptx` · reviewed 3 December 2026.

## 1. Summary

| Check | Result |
|---|---|
| Total slide count | **37** (preferred 25–35, strict maximum 50 → within limit; 2 slides above the preferred range because hands-on and references each take one slide) |
| Core / optional | 32 core · 5 optional (5, 7, 9, 22, 28) · plus references |
| Estimated delivery | **90 minutes**: 70 minutes of concepts and short demos + 20 minutes of guided hands-on. Skipping the optional slides frees about 7.5 minutes |
| File validation | `validate.py`: all validations passed (schema, relationships, content types) |
| Rendering | Every slide rendered to an image and inspected; issues found were fixed and the changed slides re-rendered (see §8) |
| Speaker notes | 37 / 37 slides; 6,391 words in Bahasa Indonesia; every instructional slide has objective, explanation, transition and duration |
| Placeholder text | None (`TODO`, `lorem`, `xxx` grep = 0) |

## 2. Curriculum alignment (official M1 syllabus)

| Syllabus topic | Slides | Depth |
|---|---|---|
| Data pipeline lifecycle | 5–15 | Terms, 10 stages with project tasks, sources, three layers, OLTP/OLAP, ETL/ELT, real transformation examples, star schema and grain, full vs incremental, watermark, correctness controls |
| Batch vs streaming | 16–22 | Processing models, 9-criterion comparison with measured numbers, state vs event, Kafka fundamentals, application events and outbox, CDC with Debezium, hybrid |
| Orchestration basics | 23–28 | Problem first, definitions, Airflow capabilities and limits, DAG/task/dependency with the project DAG, Airflow components, real screenshots and validation matrix, Pentaho and managed Airflow |
| Expected output: Pipeline Architecture Overview | 2, 34, 35 | Linked to the worksheet `17_Praktikum/M1_Fundamentals/latihan/m1_arsitektur.md` |

Module boundaries respected: SQL engineering (M2), profiling/GX/Isolation Forest detail (M3), Prometheus/Grafana (M4), AI integration and Composer detail (M5), governance implementation (M6) are only named where the architecture needs them.

## 3. Storyline

- Starts with the business problem (slide 3), not a tool.
- Follows the mandated order: Business Problem → DE responsibilities → lifecycle → processing architecture → batch and streaming → orchestration → AI → end-to-end architecture.
- Components are introduced before the integrated architecture (slide 32).
- Streaming is taught in the required sequence (event → producer → Kafka → consumer → outbox → CDC); Airflow in the required sequence (problem → task/dependency → DAG → execution and monitoring).
- AI appears only after the fundamentals (slides 29–31). The last slide leads into M2.

## 4. Technical accuracy and project consistency

All implementation-specific facts come from the project folder; none were invented.

| Fact used | Source in project |
|---|---|
| 11 source tables; V1 medium 130,760 rows | `02_Synthetic_Data/output/v1/medium/manifest.json`, `15_Execution_Evidence/03_database/load_report_v1_medium_primary.json` |
| Objects per schema 13/25/13/12/5; 8 roles | `15_Execution_Evidence/03_database/schema_setup_report.json` |
| Dirty values 'APPRVD', 'pending', blank claim_type | `02_Synthetic_Data/output/v1/small/source/claims.csv` (counted) |
| Synonym map, domain rule, dedup rule, UNKNOWN | `msig_de/etl.py`, `msig_de/quality.py`, `msig_de/contracts.py` |
| 19 tasks; reconciliation 17,191 = 16,666 + 374 + 151 | `15_Execution_Evidence/04_fundamentals/full_load_full_20261202T064024_9fbede.json` |
| Incremental +35 / 40 / +30; 16,666 → 16,701; rerun 0 | `15_Execution_Evidence/04_fundamentals/incremental_inc_20261202T064050_d2dacd.json` |
| Composite watermark, 5 s safety lag, guarded commit | `msig_de/etl.py`, `msig_de/warehouse.py::commit_watermark`, `config.yaml` |
| Scenario D watermark evidence | `15_Execution_Evidence/11_scenarios/scenario_D.json` |
| Streaming 682 / 747 / 43 duplicates / p50 ≈ 31 ms | `04_Data_Engineering_Fundamentals/streaming/README.md`, `15_Execution_Evidence/04_streaming/streaming_demo_results.json` |
| Topic `insurance.claims.events`, 3 partitions | `streaming/event_contract.py`, `streaming/local_log.py` |
| CDC sample (claim 18002) | `streaming/cdc/samples/03_update.json` (hand-written sample, labelled as such) |
| Airflow 2.10.5, LocalExecutor, airflow_meta, 5 DAGs, main DAG structure, 10/10 matrix | `01_Architecture/deployment_topology.md`, `09_Airflow_Orchestration/dags/*.py`, `15_Execution_Evidence/09_airflow/*.json` |
| Screenshots | `15_Execution_Evidence/screenshots/airflow_dags_list.png`, `airflow_main_dag_graph.png` (cropped, unedited) |
| Robust seasonal F1 0.889 vs Isolation Forest 0.333 (notes only) | `README.md` |
| Governance 36/36 | `01_Architecture/data_flow_and_security_boundaries.md` |

Distinction of status is explicit on the slides: executed (batch pipeline, Airflow, local event log), not executed (Kafka, Debezium, Docker, Supabase), sample/illustrative (CDC JSON, 1,000,000-row example, 48-hour hybrid scenario).

## 5. Text and visual balance

Every slide has a diagram, table, timeline, card layout or screenshot; no slide is plain bullets. Text-heavy content (detailed explanations, Q&A) is in the speaker notes. Approximate balance across the deck: ~45% explanatory text, ~55% visual structure.

Font sizes: titles 30 pt; body and card text mostly 13–16 pt; diagram labels in dense diagrams (DAG, Kafka partitions, code chips) 11–12 pt; captions and sources 10–11 pt. This is smaller than the 18–24 pt body size suggested in the brief for some dense slides (tables on slides 10, 17, 22, 30; DAG on 25). Trade-off chosen: keep one complete idea per slide instead of splitting into more slides. If the room is large, consider splitting slides 17 and 25.

## 6. References

13 external references, all opened and checked on 3 December 2026 (see `M1_Reference_Register.md`), plus project evidence. Citations appear as a "Source:" line at the bottom of each content slide. No DOI, year, statistic or quote was invented. DAMA-DMBOK was not cited (not verified, not needed).

## 7. Speaker notes completeness

Each note has: TUJUAN, PENJELASAN, TRANSISI, DURASI; and, where relevant, VISUAL, CONTOH ASURANSI, ISTILAH & PENEKANAN, MISKONSEPSI UMUM, PERTANYAAN PESERTA with recommended answers. The cover and references slides carry shorter notes by design.

## 8. Visual QA log (issues found and fixed)

| Slide | Issue | Fix |
|---|---|---|
| 1 | Title centered, looked detached from left-aligned text | Left-aligned title placeholder |
| 2 | "Second question" line wrapped into the time-plan label | Shortened to one line |
| 3 | Long table names wrapped inside system cards | 10 pt mono, shortened label |
| 10 | Table touched the closing statement | Reduced row height, moved statement |
| 11 | Rule name `CLM_DUPLICATE_CLAIM_NUMBER` wrapped | Wider column, smaller font in that cell |
| 12 | `dim_customer` box touched the left edge | Re-positioned star diagram |
| 18 | Event text wrapped awkwardly | Re-formatted to three lines |
| 19 | Topic label wrapped over partition row | Shortened label |
| 25 | Task names wrapped in DAG boxes | Box widths computed from task-name length |
| 26 | Dashed arrow crossed the scheduler box text | Re-arranged components (UI under metadata DB) |
| 27 | Validation list wrapped | Proportional font |
| 30 | Table touched the footnote | Moved table up |
| 32 | Legend labels clipped | Wider legend spacing; status note moved into free space |

Rendering was done with LibreOffice; fonts are Calibri (metric-compatible substitute in QA), so PowerPoint rendering should match closely.

## 9. Known limitations

1. **Supabase**: the brief asks for the Supabase PostgreSQL architecture. The project actually executed on **local PostgreSQL 16**; the Supabase target is supported in code but BLOCKED_BY_CREDENTIALS. The deck states this honestly instead of presenting Supabase as running.
2. **Kafka and Debezium** were not executed in the project (no Docker). The deck teaches them conceptually and shows the local-log substitute and hand-written CDC samples.
3. **Airflow UI screenshot of the DAG list** is small on the slide (wide UI). Use live Airflow UI during the demo if available.
4. The full lab guide is `17_Praktikum/M1_Fundamentals/LAB.md` (referenced by `cek.py` as "LAB M1 Langkah N"). An earlier version of this report said it was missing; it exists. Slide 34 summarises the lab; trainers follow LAB.md for exact commands (including Latihan M1.4 and M1.5, checked with `python 17_Praktikum/cek.py M1`).
5. Exercise M1.4 and `cek.py M1` were not re-run during this review; their status comes from the files present.
6. Slide count (37) is slightly above the preferred 25–35 range but well within the 50-slide maximum.
7. Some dense slides use 11–13 pt text (see §5).
