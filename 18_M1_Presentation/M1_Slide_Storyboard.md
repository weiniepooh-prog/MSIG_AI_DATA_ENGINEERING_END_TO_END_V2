# M1 — Data Engineering Fundamentals · Slide Storyboard

Deck: `M1_Data_Engineering_Fundamentals_MSIG.pptx` · 37 slides · 16:9 · planned delivery 90 minutes (incl. 20-minute hands-on).
Storyline: Business Problem → Data Engineering Responsibilities → Data Pipeline Lifecycle → Data Processing Architecture (layers, ETL/ELT, star schema, full/incremental, watermark) → Batch and Streaming (events, Kafka, outbox, CDC) → Workflow Orchestration (Airflow) → AI Opportunities → End-to-End Insurance Architecture → Hands-on → Summary → M2.

Status legend: **Core** = must teach · **Optional** = skip if behind schedule (saves 7,5 minutes).

| # | Title | Section | Status | Min |
|---|---|---|---|---|
| 1 | M1 — Data Engineering Fundamentals | Introduction | Core | 0.5 |
| 2 | What we will learn in 90 minutes | Introduction | Core | 1 |
| 3 | The business problem: one claim, many systems | A. Why Data Engineering Matters | Core | 2 |
| 4 | Data Engineering turns operational data into trusted data | A. Why Data Engineering Matters | Core | 1.5 |
| 5 | Pipeline, lifecycle, workflow, task: four different words | B. Data Pipeline Lifecycle | Optional | 1.5 |
| 6 | The end-to-end data pipeline lifecycle | B. Data Pipeline Lifecycle | Core | 2.5 |
| 7 | Data sources: structured, semi-structured, unstructured | B. Data Pipeline Lifecycle | Optional | 1 |
| 8 | Source → Staging → Warehouse: why three layers | B. Data Pipeline Lifecycle | Core | 2.5 |
| 9 | Operational vs analytical systems | B. Data Pipeline Lifecycle | Optional | 1 |
| 10 | ETL vs ELT: where does transformation happen? | B. Data Pipeline Lifecycle | Core | 2 |
| 11 | Transformation in practice: before and after | B. Data Pipeline Lifecycle | Core | 1.5 |
| 12 | Star schema, grain and data marts | B. Data Pipeline Lifecycle | Core | 2.5 |
| 13 | Full load vs incremental load | C. Full Load, Incremental Load, Watermark | Core | 1.5 |
| 14 | Watermark: the checkpoint of verified progress | C. Full Load, Incremental Load, Watermark | Core | 2.5 |
| 15 | Getting incremental right: ties, late data, duplicates | C. Full Load, Incremental Load, Watermark | Core | 1.5 |
| 16 | Batch vs streaming: two processing models | D. Batch and Streaming | Core | 2 |
| 17 | Choose by business need, not by fashion | D. Batch and Streaming | Core | 2 |
| 18 | Database state vs event | D. Batch and Streaming | Core | 1.5 |
| 19 | Producer → Kafka → Consumer | D. Batch and Streaming | Core | 2.5 |
| 20 | Approach 1: application event streaming | D. Batch and Streaming | Core | 2 |
| 21 | Approach 2: Change Data Capture with Debezium | D. Batch and Streaming | Core | 3 |
| 22 | CDC vs application events, and hybrid architecture | D. Batch and Streaming | Optional | 2 |
| 23 | Why do we need orchestration? | E. Orchestration Basics | Core | 2 |
| 24 | Orchestration coordinates; it does not process | E. Orchestration Basics | Core | 2.5 |
| 25 | DAG, task and dependency | E. Orchestration Basics | Core | 3 |
| 26 | How Airflow works | E. Orchestration Basics | Core | 2.5 |
| 27 | Airflow in our project: real screenshots, real runs | E. Orchestration Basics | Core | 3 |
| 28 | Pentaho, Airflow and managed Airflow | E. Orchestration Basics | Optional | 2 |
| 29 | Three roles of AI in Data Engineering | F. Where AI Fits | Core | 2.5 |
| 30 | AI inside the pipeline, and what is not AI | F. Where AI Fits | Core | 2 |
| 31 | Responsible AI across all three roles | F. Where AI Fits | Core | 1.5 |
| 32 | End-to-end insurance training architecture | G. Putting Everything Together | Core | 2.5 |
| 33 | One project, eight modules | G. Putting Everything Together | Core | 1.5 |
| 34 | M1 hands-on: what you will run and observe | G. Putting Everything Together | Core | 20 |
| 35 | Five questions every pipeline must answer | H. Summary | Core | 2 |
| 36 | Knowledge check and bridge to M2 | H. Summary | Core | 3 |
| 37 | References | References | Optional | 0 |

---

## Slide 1 — M1 — Data Engineering Fundamentals

- **Section:** Introduction · **Status:** Core · **Estimated duration:** 0.5 min
- **Learning objective:** Open the module and set the frame: synthetic insurance case, 90 minutes, three syllabus topics.
- **Main content:** Module title, Day 1 slot 09.00–10.30, client/provider, synthetic disclaimer.
- **Visual concept:** Dark cover with a mini pipeline motif (source → staging → warehouse).
- **Reference:** —
- **Transition:** From title to the learning plan.

## Slide 2 — What we will learn in 90 minutes

- **Section:** Introduction · **Status:** Core · **Estimated duration:** 1 min
- **Learning objective:** Show the central question, the three syllabus topics and the time plan.
- **Main content:** Central question; 3 syllabus pillars (lifecycle, batch vs streaming, orchestration); AI as second question; agenda timing incl. 20-min hands-on.
- **Visual concept:** Central-question banner + three pillar cards + timeline bar of the 90 minutes.
- **Reference:** Official M1 syllabus (MSIG × MAXY)
- **Transition:** Start with the business problem, not with a tool.

## Slide 3 — The business problem: one claim, many systems

- **Section:** A. Why Data Engineering Matters · **Status:** Core · **Estimated duration:** 2 min
- **Learning objective:** Participants see that operational data is fragmented and messy before it can support decisions.
- **Main content:** Six operational domains from the project (customers, policies, agents/products, premium schedules & payments, claims, assessments/settlements/investigation outcomes). Business needs (monitoring, reporting, finance, risk, BI, ML/AI). Challenges with REAL synthetic examples: 'APPRVD', 'pending', blank claim_type, resent claim numbers, orphan references.
- **Visual concept:** Enterprise insurance data ecosystem: operational systems on the left, business needs on the right, a 'gap' of challenges in the middle.
- **Reference:** Project: 01_Architecture/erd.md; 02_Synthetic_Data/README.md
- **Transition:** Who closes this gap? Data Engineering.

## Slide 4 — Data Engineering turns operational data into trusted data

- **Section:** A. Why Data Engineering Matters · **Status:** Core · **Estimated duration:** 1.5 min
- **Learning objective:** Define Data Engineering by its responsibilities and position it among related roles.
- **Main content:** Chain: Operational Systems → Data Engineering → Trusted Data → Analytics & AI → Business Decisions. Nine responsibilities. Compact role strip (Data Architect, Data Analyst, Data Scientist, ML Engineer, AI Engineer, DataOps Engineer).
- **Visual concept:** Five-step chain + responsibility grid + role strip.
- **Reference:** Reis & Housley (2022), ch. 1–2
- **Transition:** Responsibilities happen inside a pipeline. What exactly is a pipeline?

## Slide 5 — Pipeline, lifecycle, workflow, task: four different words

- **Section:** B. Data Pipeline Lifecycle · **Status:** Optional · **Estimated duration:** 1.5 min
- **Learning objective:** Separate four terms that participants often mix up.
- **Main content:** Data lifecycle (life of the data), data pipeline (the system that moves and changes data), workflow (ordered set of steps with rules), task (one unit of work). Simple input → usable information visual.
- **Visual concept:** Nested diagram: lifecycle > pipeline > workflow > task, with an insurance example per level.
- **Reference:** Reis & Housley (2022); Apache Airflow 2.10.5 docs — Core concepts
- **Transition:** Now walk through the lifecycle stage by stage.

## Slide 6 — The end-to-end data pipeline lifecycle

- **Section:** B. Data Pipeline Lifecycle · **Status:** Core · **Estimated duration:** 2.5 min
- **Learning objective:** Explain the ten stages with purpose, input, process, output and example; governance spans all stages.
- **Main content:** Generation, collection, ingestion, storage, transformation, quality validation, enrichment, serving, consumption, monitoring & maintenance; governance & security band across all.
- **Visual concept:** Ten-stage flow with a project task under each stage and a governance band underneath.
- **Reference:** Reis & Housley (2022), ch. 2 'The Data Engineering Lifecycle'
- **Transition:** Stage 1–3 start with data sources. What kinds exist?

## Slide 7 — Data sources: structured, semi-structured, unstructured

- **Section:** B. Data Pipeline Lifecycle · **Status:** Optional · **Estimated duration:** 1 min
- **Learning objective:** Classify common source types with insurance examples.
- **Main content:** Relational DB, APIs, CSV, JSON, logs, event streams, documents; structure level; what the project actually uses (CSV → PostgreSQL source schema; JSON events; logs).
- **Visual concept:** Three-column classification with source icons and insurance examples; badge for what the project uses.
- **Reference:** Reis & Housley (2022), ch. 5
- **Transition:** Once collected, data flows through three layers.

## Slide 8 — Source → Staging → Warehouse: why three layers

- **Section:** B. Data Pipeline Lifecycle · **Status:** Core · **Estimated duration:** 2.5 min
- **Learning objective:** Explain the purpose of each layer and why staging is essential, using the real project schemas.
- **Main content:** Source (11 operational tables, synthetic). Staging (landing Parquet per run, raw_* TEXT, stg_* typed, quarantine, enriched_claims). Warehouse (5 dims, 3 facts, 3 marts). Plus monitoring & governance schemas. Logical separation in one PostgreSQL DB for training; separate systems in enterprises.
- **Visual concept:** Three large layer columns with actual table names; staging shows its internal steps; side boxes for monitoring and governance.
- **Reference:** Project: 01_Architecture/architecture_overview.md; 03_Database_Setup/sql/*.sql; 15_Execution_Evidence/03_database/schema_setup_report.json
- **Transition:** Why do the source and the warehouse look so different? OLTP vs OLAP.

## Slide 9 — Operational vs analytical systems

- **Section:** B. Data Pipeline Lifecycle · **Status:** Optional · **Estimated duration:** 1 min
- **Learning objective:** Explain OLTP vs OLAP and where warehouse, lake and lakehouse fit.
- **Main content:** Claims application (OLTP) vs claims analytics dashboard (OLAP); comparison rows; data lake and lakehouse one-liners.
- **Visual concept:** Side-by-side comparison: claims app screen vs monthly claims dashboard; 4 architecture chips.
- **Reference:** Kleppmann & Riccomini (2026), DDIA 2nd ed.; Kimball & Ross (2013)
- **Transition:** Moving data between them requires transformation — ETL or ELT?

## Slide 10 — ETL vs ELT: where does transformation happen?

- **Section:** B. Data Pipeline Lifecycle · **Status:** Core · **Estimated duration:** 2 min
- **Learning objective:** Compare ETL and ELT and show that the project uses both.
- **Main content:** ETL: transform in a processing engine before loading. ELT: load first, transform with SQL inside the target. Comparison rows. Project: Python/pandas transform (ETL style) + refresh_data_marts.sql in PostgreSQL (ELT).
- **Visual concept:** Two horizontal flow diagrams + comparison table + 'in our project' callout.
- **Reference:** Reis & Housley (2022); Kimball & Ross (2013), ch. 19; Project: 04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql
- **Transition:** What does transformation actually do to the data?

## Slide 11 — Transformation in practice: before and after

- **Section:** B. Data Pipeline Lifecycle · **Status:** Core · **Estimated duration:** 1.5 min
- **Learning objective:** Show concrete transformations on real synthetic claim records.
- **Main content:** raw_claims (TEXT) → stg_claims (typed): amount cast to NUMERIC, status upper-cased and synonym-mapped (APPRVD → APPROVED), 'pending' fails domain → quarantine, blank claim_type → recorded warning, published as UNKNOWN; resent claim_number removed by dedup rule.
- **Visual concept:** Before/after table with an action column colored by outcome (green fixed, amber recorded, red quarantined).
- **Reference:** Project: msig_de/etl.py (STATUS_SYNONYMS), msig_de/quality.py (CLM_* rules)
- **Transition:** Clean rows become facts and dimensions: the star schema.

## Slide 12 — Star schema, grain and data marts

- **Section:** B. Data Pipeline Lifecycle · **Status:** Core · **Estimated duration:** 2.5 min
- **Learning objective:** Explain facts, dimensions, grain and marts using the actual warehouse model.
- **Main content:** fact_claim at the centre with dim_date, dim_customer, dim_product, dim_agent, dim_policy. Grain: one row = one unique claim. Other facts: fact_premium_payment, fact_premium_schedule. Marts: mart_claims_monthly, mart_premium_collection_monthly, mart_policy_performance. Double-counting prevention.
- **Visual concept:** Star diagram + grain card + three mart chips with their grain.
- **Reference:** Kimball & Ross (2013), 'declare the grain'; Project: 01_Architecture/star_schema.md
- **Transition:** How do we keep the warehouse up to date? Full load vs incremental load.

## Slide 13 — Full load vs incremental load

- **Section:** C. Full Load, Incremental Load, Watermark · **Status:** Core · **Estimated duration:** 1.5 min
- **Learning objective:** Compare both mechanisms using the 1 million / 10 changed example and the project numbers.
- **Main content:** Illustration: 1,000,000 rows, 10 changed. Comparison: volume, time, source workload, complexity, recovery, consistency. Project: full load of V1 medium (130,760 source rows, 19 tasks SUCCESS); one simulated business day → 35 new claims, 40 claim updates, 30 new payments processed incrementally.
- **Visual concept:** Two bars: full load reads 1,000,000; incremental reads 10. Comparison table. Project evidence card.
- **Reference:** Project: 15_Execution_Evidence/04_fundamentals/full_load_*.json, incremental_*.json
- **Transition:** Incremental needs memory: the watermark.

## Slide 14 — Watermark: the checkpoint of verified progress

- **Section:** C. Full Load, Incremental Load, Watermark · **Status:** Core · **Estimated duration:** 2.5 min
- **Learning objective:** Explain the watermark timeline and why a failed batch must not advance it.
- **Main content:** Timeline: last committed checkpoint → new data → batch extracted → publish + reconciliation → commit. Composite watermark (updated_at, pk) with upper bound now() − 5 s. Proposed at extract, committed only after publish + reconciliation succeed. Scenario D evidence: failed publish → watermark unchanged; safe rerun → watermark advanced, no duplicates.
- **Visual concept:** Timeline with two lanes: success path (green commit) and failure path (red, watermark stays).
- **Reference:** Project: msig_de/etl.py, msig_de/warehouse.py::commit_watermark; 15_Execution_Evidence/11_scenarios/scenario_D.json
- **Transition:** What can still go wrong? Ties, late data and duplicates.

## Slide 15 — Getting incremental right: ties, late data, duplicates

- **Section:** C. Full Load, Incremental Load, Watermark · **Status:** Core · **Estimated duration:** 1.5 min
- **Learning objective:** Show the limits of timestamp-only extraction and the controls that fix them.
- **Main content:** Problems: equal timestamps (ties), late commits / late-arriving data, clock skew, redelivery/duplicates. Controls: composite watermark, safety lag, overlap re-read + dedup, idempotent upsert, reconciliation (extracted = published + quarantined + duplicates; claims 17,191 = 16,666 + 374 + 151). Note: batch watermark ≠ event-time watermark in streaming.
- **Visual concept:** Problem → control mapping; reconciliation equation as a big number card; small side note on event-time watermark.
- **Reference:** Project: 04_Data_Engineering_Fundamentals/README.md; full_load_*.json; Akidau et al. (2015) for event-time watermark
- **Transition:** Watermarks serve batch processing. But what if data must arrive continuously?

## Slide 16 — Batch vs streaming: two processing models

- **Section:** D. Batch and Streaming · **Status:** Core · **Estimated duration:** 2 min
- **Learning objective:** Contrast bounded scheduled processing with continuous event processing.
- **Main content:** Batch: accumulate, schedule, bounded dataset, publish (daily claims report, daily premium reconciliation, monthly policy performance). Streaming: continuous arrival, event-driven, low latency (near-real-time claim monitoring, transaction monitoring, fraud risk signals, operational dashboards).
- **Visual concept:** Two timelines: events piling into buckets processed at 01:00 vs each event processed as it arrives.
- **Reference:** Kleppmann & Riccomini (2026); Akidau et al. (2015)
- **Transition:** Which one should we choose? Compare them honestly.

## Slide 17 — Choose by business need, not by fashion

- **Section:** D. Batch and Streaming · **Status:** Core · **Estimated duration:** 2 min
- **Learning objective:** Compare batch, micro-batch, streaming and CDC on nine criteria with measured project numbers.
- **Main content:** Rows: processing model, trigger, latency/freshness, complexity, infrastructure, recovery, ordering, cost, business fit. Project measurement: local event-log demo p50 ≈ 31 ms, p95 ≈ 56 ms; batch freshness ≈ schedule interval (hourly ≈ 3,600 s).
- **Visual concept:** Comparison matrix with traffic-light cells + measured-latency callout.
- **Reference:** Project: 04_Data_Engineering_Fundamentals/streaming/README.md; 15_Execution_Evidence/04_streaming/streaming_demo_results.json
- **Transition:** Streaming works with events. What exactly is an event?

## Slide 18 — Database state vs event

- **Section:** D. Batch and Streaming · **Status:** Core · **Estimated duration:** 1.5 min
- **Learning objective:** Distinguish state, business event and database change event.
- **Main content:** Stock example: state 100 → 99, UPDATE, timestamp. Insurance: claim 18002 status SUBMITTED → UNDER_ASSESSMENT. State tells 'what is'; an event tells 'what happened'. Business event vs database change event.
- **Visual concept:** Two rows: table snapshot (state) vs event card (before, after, op, timestamp).
- **Reference:** Kafka documentation — Introduction; Project: streaming/cdc/samples/03_update.json (hand-written sample)
- **Transition:** Who sends, stores and reads events? Producer, Kafka, Consumer.

## Slide 19 — Producer → Kafka → Consumer

- **Section:** D. Batch and Streaming · **Status:** Core · **Estimated duration:** 2.5 min
- **Learning objective:** Explain Kafka roles and core concepts: topic, partition, offset, consumer group, retention, replay.
- **Main content:** Producer publishes; Kafka stores events durably in topics split into partitions with offsets; consumers read at their own pace in consumer groups; events are retained by policy, not deleted after reading, so they can be replayed. Kafka does not clean, transform or write to target DBs — consumers do.
- **Visual concept:** Producer box → topic with 3 partitions drawn as numbered logs (offsets) → two consumer groups; retention ruler; 'Kafka does not…' callout.
- **Reference:** Apache Kafka documentation — Introduction (kafka.apache.org/intro)
- **Transition:** How do events enter Kafka? Two integration approaches.

## Slide 20 — Approach 1: application event streaming

- **Section:** D. Batch and Streaming · **Status:** Core · **Estimated duration:** 2 min
- **Learning objective:** Explain app-produced business events, the dual-write problem and the transactional outbox.
- **Main content:** Application → Producer → Kafka → Consumer → Target. App decides payload; needs code changes; separate DB write + publish can diverge (dual write). Outbox: business row + outbox row in one DB transaction, relay publishes later; consumer dedups by event_id. Project: outbox relay + idempotent consumer executed with local log (747 events, 0 loss, 43 duplicates skipped).
- **Visual concept:** Flow diagram with a red 'crash here' marker between DB write and publish; outbox variant below.
- **Reference:** Richardson, Transactional Outbox pattern (microservices.io); Project: streaming/README.md; streaming_demo_results.json
- **Transition:** Approach 2 avoids touching the application: CDC.

## Slide 21 — Approach 2: Change Data Capture with Debezium

- **Section:** D. Batch and Streaming · **Status:** Core · **Estimated duration:** 3 min
- **Learning objective:** Explain CDC, Debezium, snapshot vs streaming and the change event envelope.
- **Main content:** Application → PostgreSQL → transaction log (WAL) → Debezium → Kafka → Consumer → Target. CDC = mechanism; Debezium = a CDC tool. Requires logical decoding (wal_level=logical, replication slot, pgoutput). Initial snapshot (op r) then incremental changes (c/u/d). Before-image completeness depends on REPLICA IDENTITY. JSON before/after example.
- **Visual concept:** Flow diagram + JSON event card for the claim status update.
- **Reference:** Debezium PostgreSQL connector docs (3.7); PostgreSQL docs — Logical Decoding; Project: streaming/cdc/
- **Transition:** Compare both approaches and see how batch and streaming can coexist.

## Slide 22 — CDC vs application events, and hybrid architecture

- **Section:** D. Batch and Streaming · **Status:** Optional · **Estimated duration:** 2 min
- **Learning objective:** Compare the two approaches and show how batch history and recent streams complement each other.
- **Main content:** Comparison: event source, app change, event content, DB dependency, business semantics, ops complexity, privacy, use cases. Hybrid: historical batch with ~48-hour delay + recent events; watermark-based reconciliation prevents gaps and double counting.
- **Visual concept:** Comparison table + hybrid timeline with handover point at the watermark.
- **Reference:** Debezium docs; Kleppmann & Riccomini (2026); illustrative 48-hour scenario
- **Transition:** We now have many tasks. Who coordinates them? Orchestration.

## Slide 23 — Why do we need orchestration?

- **Section:** E. Orchestration Basics · **Status:** Core · **Estimated duration:** 2 min
- **Learning objective:** Show the problems of manually running scripts.
- **Main content:** Seven scripts (extract customers/policies/claims, transform, validate, load, refresh marts). Questions: order? parallel? failure? continue downstream? retry? daily schedule? monitoring? Manual (cron + scripts + emails) vs orchestrated.
- **Visual concept:** Left: tangled script list with question marks. Right: ordered dependency graph with retry, schedule and status.
- **Reference:** Apache Airflow 2.10.5 docs — Core concepts
- **Transition:** Define orchestration precisely.

## Slide 24 — Orchestration coordinates; it does not process

- **Section:** E. Orchestration Basics · **Status:** Core · **Estimated duration:** 2.5 min
- **Learning objective:** Distinguish automation, scheduling, orchestration and processing; list Airflow capabilities and non-capabilities.
- **Main content:** Automation (a script runs without manual steps), scheduling (runs at a time), orchestration (coordinates tasks, dependencies, schedules, conditions, recovery), processing (the actual data work). Airflow capabilities: scheduling, dependencies, parallelism, retry, timeout, branching, backfill, logging, monitoring, data-aware scheduling with Datasets (2.x). Airflow is not an AI model, database, transformation engine or stream processor.
- **Visual concept:** Four nested rings + capability grid + 'Airflow is NOT' strip.
- **Reference:** Apache Airflow 2.10.5 docs — Core concepts; DAG Runs (catchup/backfill); Data-aware scheduling
- **Transition:** Airflow expresses this as a DAG.

## Slide 25 — DAG, task and dependency

- **Section:** E. Orchestration Basics · **Status:** Core · **Estimated duration:** 3 min
- **Learning objective:** Explain Directed, Acyclic, Graph; task, dependency, DAG run, task instance; parallel vs sequential using the project's main DAG.
- **Main content:** Directed (arrows have direction), Acyclic (no loops), Graph (nodes + edges). Task = node; dependency = edge; DAG run = one execution for a date; task instance = one task inside one run. Project DAG msig_04_main_ai_pipeline: sequential extract → transform, then parallel profile | great_expectations | batch_metrics → anomaly_inference, joined at quality_gate, then branch to publish or quarantine.
- **Visual concept:** Simplified, readable redraw of the project DAG with parallel fan-out and fan-in, branch, failure path.
- **Reference:** Apache Airflow 2.10.5 docs — Core concepts, DAG Runs; Project: 09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py
- **Transition:** What happens inside Airflow when this DAG runs?

## Slide 26 — How Airflow works

- **Section:** E. Orchestration Basics · **Status:** Core · **Estimated duration:** 2.5 min
- **Learning objective:** Explain Airflow 2.10 components and the authoring-to-monitoring loop.
- **Main content:** Data Engineer writes Python DAG file (AI assistants can draft it; human reviews) → DAG folder → scheduler (with executor; DAG processor parses files) → workers/executor run tasks → metadata database stores state → webserver UI to trigger, monitor, read logs. Project: Airflow 2.10.5, LocalExecutor, separate metadata DB airflow_meta.
- **Visual concept:** Component architecture diagram with numbered flow.
- **Reference:** Apache Airflow 2.10.5 docs — Architecture overview; Project: 01_Architecture/deployment_topology.md
- **Transition:** See the real Airflow UI from the project.

## Slide 27 — Airflow in our project: real screenshots, real runs

- **Section:** E. Orchestration Basics · **Status:** Core · **Estimated duration:** 3 min
- **Learning objective:** Show verified Airflow UI and validation results; connect to the demo.
- **Main content:** Screenshot: DAG list (5 DAGs, Airflow v2.10.5). Screenshot: grid view of msig_04_main_ai_pipeline. Validation matrix 10/10 (success, retry, quality gate blocked, technical failure, safe rerun, no-change short-circuit, model training). M1 DAGs: msig_01_basic_etl (manual), msig_02_incremental_watermark (hourly).
- **Visual concept:** Two cropped real screenshots + results card.
- **Reference:** Project: 15_Execution_Evidence/screenshots/airflow_*.png; 15_Execution_Evidence/09_airflow/airflow_validation_matrix.json
- **Transition:** Many teams already use Pentaho — how do the two relate?

## Slide 28 — Pentaho, Airflow and managed Airflow

- **Section:** E. Orchestration Basics · **Status:** Optional · **Estimated duration:** 2 min
- **Learning objective:** Position Pentaho vs Airflow and self-managed vs managed Airflow.
- **Main content:** Pentaho Data Integration: visual drag-and-drop, transformations (.ktr) and jobs (.kjb), built-in transformation steps. Airflow: Python DAGs, orchestration, integrates processing tools, visual monitoring. They can coexist (Airflow triggers PDI jobs). Self-managed Airflow (project) vs Google Cloud's Managed Service for Apache Airflow (formerly Cloud Composer): same core concepts, Google operates the infrastructure.
- **Visual concept:** Two-column comparison + coexistence arrow + self-managed vs managed responsibility split.
- **Reference:** Pentaho docs — Transformations (.ktr), Jobs (.kjb); Google Cloud — Managed Service for Apache Airflow (formerly Cloud Composer)
- **Transition:** Now the second question: where can AI help?

## Slide 29 — Three roles of AI in Data Engineering

- **Section:** F. Where AI Fits · **Status:** Core · **Estimated duration:** 2.5 min
- **Learning objective:** Introduce the program-wide framework: Build faster, Process smarter, Operate better.
- **Main content:** Role 1 AI-Assisted Data Engineering (development time, e.g., VS Code + Claude Code: schema understanding, SQL, Python, debugging, docs, tests; human review). Role 2 AI-Enabled Data Pipelines (runtime: DETECT anomalies, ENRICH with risk scores). Role 3 AI-Powered DataOps (operations: DIAGNOSE incidents with an LLM on sanitized evidence; human validation).
- **Visual concept:** Three columns with time-of-use label (development / runtime / operations) and module tags.
- **Reference:** Project: README.md; 01_Architecture/architecture_overview.md
- **Transition:** Where exactly do these AI steps sit in the pipeline, and what is NOT AI?

## Slide 30 — AI inside the pipeline, and what is not AI

- **Section:** F. Where AI Fits · **Status:** Core · **Estimated duration:** 2 min
- **Learning objective:** Place Detect/Enrich/Diagnose on the pipeline; separate AI from deterministic automation.
- **Main content:** Pipeline strip with AI insertion points: anomaly_inference (Detect), claim_risk_classification → enrich (Enrich), llm_diagnosis on failure (Diagnose). Input → inference → output at high level. Not AI: SQL execution, data movement, Airflow scheduling/retry, deterministic DQ rules, Kafka processing, statistical baselines (classical statistics). Traditional AI vs Generative AI vs Agentic AI one-liners.
- **Visual concept:** Pipeline strip with three purple AI markers + two-column 'AI / Not AI' table.
- **Reference:** Project: 01_Architecture/architecture_overview.md §3
- **Transition:** AI adds power and also risk. Responsible use applies to all three roles.

## Slide 31 — Responsible AI across all three roles

- **Section:** F. Where AI Fits · **Status:** Core · **Estimated duration:** 1.5 min
- **Learning objective:** Set the minimum controls before using AI with enterprise data (details in M6).
- **Main content:** Privacy, access control, data minimization, human validation, security, auditability. External AI coding assistants must not get unrestricted production DB access. Local VS Code ≠ local inference. Project controls: metadata-only role, isolated AI workspace, sanitized LLM payloads, prompt-injection detection, human review.
- **Visual concept:** Six control icons + a 'where does my data go?' flow (laptop → cloud LLM API) + project control checklist.
- **Reference:** Project: 01_Architecture/data_flow_and_security_boundaries.md
- **Transition:** Now put everything together into one architecture.

## Slide 32 — End-to-end insurance training architecture

- **Section:** G. Putting Everything Together · **Status:** Core · **Estimated duration:** 2.5 min
- **Learning objective:** Present the implemented architecture left to right with a consistent visual language.
- **Main content:** Synthetic operational data → source schema → batch incremental extract (+ optional event stream) → staging (raw → stg → quality gate → quarantine) → AI Detect/Enrich → warehouse (dims, facts) → marts → analytics/Streamlit. Airflow orchestration band, monitoring band (Prometheus/Grafana), governance band. Legend: storage, movement, processing, AI, orchestration, monitoring, security.
- **Visual concept:** Left-to-right architecture with legend and status badges (executed / not executed).
- **Reference:** Project: 01_Architecture/architecture_overview.md; deployment_topology.md; PROJECT_STATUS.md
- **Transition:** Each training module builds one part of this architecture.

## Slide 33 — One project, eight modules

- **Section:** G. Putting Everything Together · **Status:** Core · **Estimated duration:** 1.5 min
- **Learning objective:** Map each module to its part of the architecture.
- **Main content:** M1 understand architecture; M2 AI for SQL; M3 data quality & anomaly detection; M4 monitoring & reliability; M5 AI integration into workflows; M6 governance & security; M7 end-to-end build; M8 presentation & feedback. Project folders per module.
- **Visual concept:** Architecture silhouette with numbered module badges + table.
- **Reference:** Project: 16_Technical_Documentation/curriculum_mapping.md; README.md folder map
- **Transition:** Let's start with M1 hands-on.

## Slide 34 — M1 hands-on: what you will run and observe

- **Section:** G. Putting Everything Together · **Status:** Core · **Estimated duration:** 20 min
- **Learning objective:** Bridge concepts to the existing M1 practical (20 minutes).
- **Main content:** Six lab steps with real scripts: environment check; schema + source load (V1 medium, 130,760 rows); full load (19 tasks, reconciliation); incremental with --simulate 1 then --rerun (0 extracted); streaming local demo; Exercise M1.4 composite watermark query; worksheet m1_arsitektur.md; self-check with cek.py M1.
- **Visual concept:** Numbered step rail with command chips and 'what to observe' per step.
- **Reference:** Project: 17_Praktikum/ (cek.py, M1_Fundamentals/latihan/*); 03_Database_Setup; 04_Data_Engineering_Fundamentals
- **Transition:** Summarize what we learned.

## Slide 35 — Five questions every pipeline must answer

- **Section:** H. Summary · **Status:** Core · **Estimated duration:** 2 min
- **Learning objective:** Summarize M1 and state the official output.
- **Main content:** 1 Where does data originate? 2 How is it collected and transformed? 3 When should it be processed? 4 How are tasks coordinated? 5 Where can AI improve the process? Official output: Pipeline Architecture Overview (worksheet m1_arsitektur.md).
- **Visual concept:** Five numbered question cards mapped to the topics + output badge.
- **Reference:** —
- **Transition:** Check understanding.

## Slide 36 — Knowledge check and bridge to M2

- **Section:** H. Summary · **Status:** Core · **Estimated duration:** 3 min
- **Learning objective:** Check understanding with five questions and transition to M2.
- **Main content:** Q1 Why do we need a staging layer? Q2 When should we use batch instead of streaming? Q3 Kafka vs Debezium? Q4 Why must a watermark not advance after a failed batch? Q5 DAG vs Task? Bonus: AI-assisted development vs AI-enabled pipeline. Bridge to M2.
- **Visual concept:** Question cards (answers in notes) + bridge banner to M2.
- **Reference:** —
- **Transition:** M2: AI-assisted SQL.

## Slide 37 — References

- **Section:** References · **Status:** Optional · **Estimated duration:** 0 min
- **Learning objective:** Provide verified sources.
- **Main content:** Books, official documentation, research paper, project evidence.
- **Visual concept:** Two-column reference list.
- **Reference:** See M1_Reference_Register.md
- **Transition:** —
