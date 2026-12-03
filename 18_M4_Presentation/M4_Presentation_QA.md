# M4 — Presentation QA Report

Deck: `M4_Pipeline_Reliability_MSIG.pptx`
- 38 slides: 37 CORE + 1 OPTIONAL_REFERENCE (references, 0 min).
- 16:9, built with pptxgenjs on a theme with named layouts and sections.
- Charts are native PowerPoint charts. Speaker notes are in Bahasa Indonesia on every slide.

## 1. Technical QA

| Check | Result |
|---|---|
| `validate.py` (schema, relationships, charts) | PASSED |
| Slide count within limit (25–35 preferred, max 50) | 38 — slightly above preferred. The 135-min slot and the required topic list justify it; the references slide is OPTIONAL. |
| Speaker notes present on every slide | 38/38 (structure: TUJUAN, KONSEP, … TRANSISI, DURASI) |
| Timing | Sum of slide minutes = 135 (guided practice 32 + integrated case 3 = 35) |
| Editable | All text, tables and charts are native objects. Screenshots are images (actual captures, cropped only). |
| Fonts | Calibri (theme). Mono: Courier New. |

## 2. Visual QA

Every slide was rendered (LibreOffice → PDF → JPEG) and inspected. The issues below were found and fixed.

| Slide | Issue | Fix |
|---|---|---|
| 4 | Question text 7 hidden behind its capability badge | Badge moved to the left, text in its own box |
| 5, 8, 11, 19, 20, 23, 33 | Titles wrapped to two lines and collided with the section label | Titles shortened |
| 8 | Feedback-loop node ran past the right margin | Circle radius and centre adjusted |
| 14 | Metric names broke mid-word | Smaller font and margins; controlled line break |
| 17 | Metric line wrapped; underline labels misaligned; gauge names wrapped | Monospace size 12, underline offsets recomputed, example names in body font |
| 20 | Note box text overflowed | Box enlarged |
| 22 | Freshness screenshot ran off the slide | Height constrained to 2.05 in; callout repositioned |
| 25 | Capability table hid the last row behind the red banner; "≠" rendered poorly | Narrower rows and columns; wording changed to "not the same as" |
| 28 | Control table overflowed into the closing sentence | Row height and font reduced; caption moved |
| 31 | FAIL-branch arrow pointed the wrong way | Arrow redrawn vertically |
| 34 | Last scenario card overlapped the caption | Row pitch reduced |

Known minor limits:
- Screenshot thumbnails on slide 21 are small. They are meant for recognition, and the full captures are in `15_Execution_Evidence/screenshots`.
- LibreOffice centres titles; PowerPoint uses the layout placeholder alignment.

## 3. Instructional QA

| Requirement (master prompt) | Status |
|---|---|
| Do not start with Prometheus/Grafana | Business impact on slides 3–4; Prometheus first appears on slide 15 |
| Metrics before Prometheus, Prometheus before Grafana, monitoring before alerting, AI last | Order 11–14 → 15–18 → 19–22 → 23–26 → 27–32 → 33 |
| Storyline Business Impact → … → Improve | Slide 2 strip; deck follows it |
| Five capabilities MONITOR/DETECT/ALERT/PREVENT/RECOVER | Cover, agenda, question mapping (4), summary (37) |
| Official syllabus: monitoring, alerting, incident prevention | Sections C–F, G, H |
| Official output: Monitoring Dashboard Concept | Slide 36 + `M4_Monitoring_Dashboard_Concept.md` |
| Knowledge check with answers in notes | Slide 37 (5 questions + 3 bonus; answers in notes and teaching guide §9) |
| Day 1 recap (M1–M4) and transition to M5 | Slide 37 |
| Easy English on slides; detailed Indonesian notes | Yes |
| Guided practice tied to the actual lab | Slide 35 + mapping document |

## 4. Accuracy / honesty QA (no invented artefacts)

| Rule | How it was enforced |
|---|---|
| No invented metric names, PromQL, thresholds, panels, DAG/task names | All are taken from `exporter.py`, `*.yml` rules, dashboard JSON, DAG file and LAB.md. Proposed items are marked [PROPOSED] in the concept document only. |
| Values checked against evidence | 31 families, 2/2 targets UP, 14/14 rules, success ratio 0.698, retries 2, claim_count 37, quality 0.9091, LLM 5/8/2, open incidents 15, and 40 Prometheus panels with data are all from `observability_verification.json`. Scenario D values are from `scenario_D.json`. |
| Correction made during QA | An earlier draft said "48 Prometheus panels". The evidence shows 49 panels (40 Prometheus + 9 PostgreSQL), so this was corrected on slide 21 and in its notes. |
| Screenshot values vs JSON | They differ slightly because they were captured at a different time. They are labelled "at capture" (for example, success ratio 69.4% vs 0.698). |
| Alertmanager / notifications | Stated as not deployed. Only local notification files. |
| Tracing | Stated as not implemented. Airflow history is not called tracing. |
| Short-lived scrape | The deck explicitly says terminated tasks cannot be scraped. |
| Grafana screenshots | Actual captures only. None were fabricated or edited apart from cropping. |
| Illustrative numbers | Marked with an ILLUSTRATIVE badge (slides 4, 7, 13, 15, 24, 27, 29) and listed in the reference register §C. |
| "SLA" thresholds | Called training configuration, not MSIG SLAs. |
| AI | Implemented items (batch anomaly → alert; LLM diagnosis as hypothesis) are separated from concepts (operational anomaly model, failure prediction). |

## 5. Security QA

- No credentials, connection strings, tokens or `.env` values appear on slides, in notes or in the documents. Data-source credentials are described only as "env vars — never shown".
- No trainer-only ground truth or `kunci/` answers appear in the participant-facing slides. The Exercise M4.3 rule shown on slide 23 is the exercise specification from LAB.md, not the answer key file.
- The disclaimer "synthetic training project" is on the cover and in the footer of every slide.
- No change was made to the application or source code.

## 6. Citation QA

- Each content slide has a source line naming external documentation and/or project files.
- The external sources (SRE book/workbook, Prometheus, Grafana, OpenTelemetry, Airflow) were checked online on 3 Dec 2026.
- Isolation Forest and the anomaly survey were verified in M3.
- See `M4_Reference_Register.md`.

## 7. Open items for the trainer

1. LAB.md is 60–75 min but the slot is 32 min. Follow the core/full split, and finish M4.4 as homework.
2. Before class: start observability (`observability.sh start`), and check that there is no orphaned RUNNING run unless you want it as a discussion point.
3. If the native stack is unavailable, show screenshots for slides 18, 22, 25.
