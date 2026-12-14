# Presentation Audit Report — M1–M8

Laporan review dan enhancement seluruh materi presentasi `18_M1_Presentation` … `18_M8_Presentation`. Disusun dari audit 8 agent per modul plus verifikasi integrasi koordinator.

- **Audience:** trainer, maintainer materi, reviewer.
- **Prerequisites:** —
- **Last verified:** 2026-12-13.

## 1. Ringkasan angka

| Item | Jumlah |
|---|---|
| PPTX ditemukan (awal) | 9 deck (M1–M7 masing-masing 1, M8: 2) |
| PPTX direview | 9 (semua) |
| PPTX sekarang | 18 = 9 English + 9 Bahasa Indonesia (`_ID`) |
| Markdown di folder presentasi | 58 ditemukan; semua direview; slide reference diselaraskan dengan penomoran baru |
| Slide sebelum enhancement (9 deck) | 271 |
| Slide sesudah (9 deck English; versi ID identik) | 304 (setiap deck ≤ 40; template M8 ≤ 15) |
| Slide baseline yang dipertahankan (teks diperbarui) | 14 (umumnya cover; M3 + 4 slide chart; M7 + slide referensi) |
| Slide baru/dibangun ulang | 290 per bahasa |
| Slide baseline yang dihapus/digabung | 257 (isinya dibangun ulang atau dipindah ke notes/Storyboard) |

| Deck | Sebelum | Tahap enhancement | Final (EN = ID) |
|---|---|---|---|
| `M1_Data_Engineering_Fundamentals_MSIG.pptx` | 37 | 60 | 39 |
| `M2_AI_Assisted_SQL_Engineering_MSIG.pptx` | 38 | 59 | 40 |
| `M3_Data_Quality_and_Anomaly_Detection_MSIG.pptx` | 38 | 58 | 40 |
| `M4_Pipeline_Reliability_MSIG.pptx` | 38 | 59 | 38 |
| `M5_AI_in_Data_Pipeline_and_Workflow_MSIG.pptx` | 37 | 58 | 38 |
| `M6_AI_Governance_and_Security_MSIG.pptx` | 35 | 58 | 37 |
| `M7_End_To_End_Project_Workshop_MSIG.pptx` | 25 | 46 | 36 |
| `M8_Presentation_and_Discussion_MSIG.pptx` | 15 | 24 | 23 |
| `M8_Participant_Final_Presentation_Template.pptx` | 8 | 13 | 13 |

Alur pengerjaan: (1) audit setiap slide, notes, dan Markdown terhadap kode, config, evidence, LAB.md, dan cek.py; (2) enhancement mengikuti alur WHY → WHAT → HOW → IMPLEMENTATION → OUTPUT → VALIDATION → HANDS-ON; (3) atas permintaan user, setiap deck dipadatkan menjadi ≤ 40 slide dengan tipografi baru; (4) atas permintaan user, dibuat versi Bahasa Indonesia `_ID` per deck.

## 2. Cara build & verifikasi

- Build reproducible: `python3 18_Mx_Presentation/build/build_Mx.py`. Deck dibangun dari `build/baseline/` (salinan asli, tidak diubah) dan menghasilkan versi English + `_ID` sekaligus. Kedelapan build dijalankan ulang oleh koordinator dan semuanya sukses.
- Toolkit bersama: [18_Presentation_Tools/](../18_Presentation_Tools/README.md) (`msig_deck.py`, `translate_deck.py`, `lint_deck.py`, `render_deck.py`).

| Pemeriksaan (18 deck) | Hasil |
|---|---|
| Jumlah slide EN = ID | Sama di semua deck |
| Maks 40 slide | Terpenuhi (maks 40: M2, M3) |
| Integritas file (zip, nama part ganda) | 0 masalah |
| `lint_deck.py --min-body 16` | 0 ERROR, 0 WARN di semua deck; INFO tersisa hanya label section/chip/legend/footer 10–12 pt |
| Nomor slide | Ada di semua slide kecuali cover (sama seperti baseline) |
| Terjemahan | 0 paragraf belum diterjemahkan |
| Kunci jawaban di slide/notes (cocokkan baris `17_Praktikum/*/kunci/**`) | 0 kebocoran. Satu kecocokan di M5 adalah urutan task generik yang juga ada di `pipeline.py`, `dag_04`, dan LAB.md |
| Jawaban knowledge check | Hanya ada di `*Trainer*` guide (tidak ikut paket peserta). Notes ikut paket peserta, jadi tidak memuat jawaban |

**Visual QA (jujur):** versi tahap enhancement (46–60 slide) sudah di-render lewat PowerPoint dan setiap slide dilihat oleh agent, lalu diperbaiki. Atas permintaan user, render kemudian dimatikan karena memunculkan jendela/dialog PowerPoint. **Versi final (≤ 40 slide, EN dan ID) belum di-render;** yang dijalankan hanya lint statis dan fit check. Sebelum dipakai di kelas, buka setiap deck sekali di PowerPoint, terutama slide yang disebut di §5.

## 3. Audit per modul

| Module | File | Original Issue | Enhancement | Technical Verification | Visual QA | Status |
|---|---|---|---|---|---|---|
| M1 | M1_Data_Engineering_Fundamentals_MSIG.pptx (condensation) | 60 slides, too long; baseline slides at 10–14 pt | 21 slides merged/deleted (detail → notes "MATERI TAMBAHAN" + Storyboard map); 21 baseline slides rebuilt as clean slides (body 18–20, tables/code ≥ 16, titles 1 line ≤ 55 chars); one knowledge-check slide; one takeaways+M2 slide; demos max 6 steps | Same evidence numbers as the verified 60-slide version; lint 0/0 | NOT rendered (disabled); static lint only | DONE (visual gap) |
| M1 | M1_Data_Engineering_Fundamentals_MSIG_ID.pptx (condensation) | Must match the 39-slide EN deck | 325 new strings translated (606 in use, 0 missing); titles ≤ 58 chars | build_id: 0 untranslated | NOT rendered (disabled); lint 0 ERROR / 0 WARN | DONE (visual gap) |
| M1 | All M1 .md | Slide numbers for 60 slides | Storyboard + Trainer §7/§8 regenerated (39); Trainer §1–6, Mapping, Reference Register, QA renumbered/rewritten; KC answers merged into one section + extra discussion questions | gen_md_M1.py | n/a | DONE |
| M1 | M1_Data_Engineering_Fundamentals_MSIG.pptx — old 2 | Time plan did not match new depth | Plan redrawn (5/12/15/15/10/5/20/8 = 90) | Section durations in Trainer guide | viewed r1 OK | DONE |
| M1 | deck — old 13/14 (new 16/23) | Generic footer; Scenario D numbers outdated | Specific evidence files; numbers from scenario_D.json; title "Commit rule" | scenario_D.json, 04_fundamentals JSON | viewed r1 OK | DONE |
| M1 | deck — old 15 | Shallow incremental slide; overclaims (reconciliation "proves nothing missing", clock skew solved) | Deleted; replaced by new 17–31 sequence | etl.py, warehouse.py, config.yaml read | new slides viewed r1; fixes not re-rendered | DONE |
| M1 | deck — old 17 (new 33) | p50 31 / p95 56 ms, batch 2.5 s outdated | 30 / 59 ms, ≈ 1.2 s | streaming_demo_results.json 2026-12-12 | viewed r1 OK | DONE |
| M1 | deck — old 20 (new 39) | 682 events / 747 rows | 3,818 / 3,883 | same | viewed r1 OK | DONE |
| M1 | deck — old 22 (new 43) | "reconciliation proves nothing is missing" | "checks every extracted row is accounted for" | warehouse.reconcile (source_count not compared) | text change not re-rendered | DONE |
| M1 | deck — old 32 (new 55) | Streamlit "12 pages" | 21 pages | 12_Application/app.py | viewed r1 OK | DONE |
| M1 | deck — notes old 25, 29, 36 (new 48, 52, 59) | Knowledge-check answers in participant notes | Answers moved to Trainer guide §8 | grep notes: no answers | n/a | DONE |
| M1 | deck — new 9, 10 | No data contract / config / SQLAlchemy | contract + config/db code slides | contracts.py, config.yaml l.28–31, db.py l.92–95 | r1: 10 code touched bottom → fixed (not re-rendered) | DONE |
| M1 | deck — new 14 | No IPO diagram | 3-row add_flow with file/function subs + legend | pipeline.py MAIN_TASKS | r1: wrapped subs → shortened (not re-rendered) | DONE |
| M1 | deck — new 17–24 | Watermark sequence missing | basics, ties table, etl.py code + real ties (152/310/8), lag timeline, upper bound code, late/overlap/clock skew, commit code | etl.py l.72–95; read-only SELECT; warehouse.commit_watermark | r1: 19, 20 fixed (not re-rendered) | DONE |
| M1 | deck — new 25–28 | Idempotency/upsert/reconciliation not shown from code | idem table, upsert code + 75=35+40, reconcile formula + 4-table real numbers + limitation, recap | warehouse.py l.117–140, 208–254; JSON evidence | r1 OK | DONE |
| M1 | deck — new 29–31 | No CLI/GUI context, demo, KC | context chips, demo_slide, 6-question KC (answers in Trainer guide) | LAB.md M1.2–M1.4 | r1 OK | DONE |
| M1 | deck — new 36–38, 40, 42 | Streaming not mapped to code; offset timing; outbox/CDC from code | P→B→C→D flow, offset commit, crash evidence table, outbox components, apply_change + 6 samples | producer.py, local_log.py, consumer.py, simulator.py, debezium_consumer.py; evidence JSON | r1: 36, 40, 42 fixed (not re-rendered) | DONE |
| M1 | deck — new 44–45 | No streaming demo/KC | demo_slide + KC | LAB.md M1.3 | r1 OK | DONE |
| M1 | M1_Data_Engineering_Fundamentals_MSIG_ID.pptx | Did not exist | Built via translate_deck build_id; 1,114 strings translated; overflow-prone ID strings shortened (14) | 0 untranslated; titles ≤ 62 chars; notes unchanged | **NOT rendered (disabled); static lint 0 ERROR / 22 WARN, same slides as EN** | DONE (visual QA gap) |
| M1 | M1_Slide_Storyboard.md | 37-slide, old numbers | Regenerated per slide from manifest (participant-safe) | gen_md_M1.py | n/a | DONE |
| M1 | M1_Trainer_Teaching_Guide.md | 37 slides, timing, no KC answers section | §1–6 rewritten (60 slides, 90-min path vs ≈136 min full), §7 per-slide notes, §8 KC answers | manifest | n/a | DONE |
| M1 | M1_Concept_to_Practicum_Mapping.md | Old slide numbers, 747 rows / 31 ms, kunci path | Renumbered, new rows contract/config, streaming numbers, Streamlit pages, kunci removed | evidence JSON, app.py | n/a | DONE |
| M1 | M1_Reference_Register.md | Old slide numbers | Renumbered; P4–P6 code/read-only evidence; _ID deck note | — | n/a | DONE |
| M1 | M1_Presentation_QA.md | 37-slide QA, LibreOffice claims | Honest QA: lint, partial render, visual QA not done on final, _ID | — | n/a | DONE |
| M2 | M2_AI_Assisted_SQL_Engineering_MSIG.pptx (condensation) | 59 slides too long; 12–15 pt text | 40 slides: baseline cover + 39 rebuilt slides (titles 30 pt one line ≤ 53 chars, body 20/18, tables/code 16); merged v59 notes kept under `[v59 title]` headers (build/notes_v59.json) | build asserts (≥ 16 pt, title ≤ 55, fit); lint 0/0 | NOT rendered | DONE (visual gap) |
| M2 | M2_..._MSIG_ID.pptx | New requirement: Indonesian deck | id_translations.json re-extracted for 40 slides (621 entries, 0 missing); tech terms/commands/status/chips English; long ID strings shortened (slide 5, case sources) | build_id 0 untranslated; lint 0/0; notes EN = ID (40/40) | NOT rendered | DONE (visual gap) |
| M2 | baseline slide 21 | kunci SQL on slide + stale qwen trial 5,842 / 684,335,026,000 (no longer in LAB.md) | replaced by ILLUSTRATIVE worked example (final slide 15): 6,847 vs 7,176 FAIL, read-only run | sqlcheck.m22_basic read-only 2026-12-13 | v59 rendered | DONE |
| M2 | baseline slide 25 | kunci M2.3a solution | deleted | grep kunci | n/a | DONE |
| M2 | baseline notes (summary / KC) | KC answers in participant notes | answers only in Trainer guide §9; one KC slide (29) replaces v59 22/44/58; slide 39 notes no longer pose questions | lint ANSWER_RE; grep | n/a | DONE |
| M2 | new slides | spec §9 M2 gaps: metadata pipeline IPO, restricted execution, executes ≠ correct, 7 ILLUSTRATIVE cases (5-step pattern), cek_m2 code/flow/limitation, Streamlit per-group, 3 demos, KC, context chips | slides 9–12, 15–28, 29, 35–37 | code read (cek.py, sqlcheck.py, step06, db.py); read-only runs; no kunci SQL | v59 rendered; final not | DONE |
| M2 | all .md | 59/38-slide numbering; Mapping had qwen line + "answers in kunci/" | Storyboard (40 + v59→40 map + "detail moved to notes") and Trainer guide §2–4, §7–9 regenerated; Register + Mapping renumbered; QA rewritten; Optimized_SQL_Patterns checked (no kunci/qwen) | gen_md40.py; grep slide refs | n/a | DONE |
| M3 | M3_..._MSIG.pptx (condensation) | 58 slides too long; baseline slides at 12–15 pt | 40 slides: cover + 4 native-chart baseline slides (text rebuilt ≥ 16 pt) + 35 newly built slides; merged detail → notes "DETAIL TAMBAHAN" (from build/data/m3_notes_v58.json) | lint 0/0; titles ≤ 52 chars; ≤ 6 bullets | NOT rendered | DONE (visual gap) |
| M3 | M3_..._MSIG_ID.pptx | New requirement: Indonesian deck | 652 strings in id_translations.json, 0 missing; tech terms/commands/status/chips kept English; titles ≤ 51 chars | build_id: 0 untranslated; lint 0/0 | NOT rendered | DONE (visual gap) |
| M3 | baseline 21/24/28/32 (→ 18/20/26/30) | Charts from stale training output (v20261202074956, 0.0485, 4–5 Jul) | replace_data from read-only snapshot (ACTIVE v20261202064039, 0.047546; 27–28 Jul) | extract_m3_data.py; values = scenario_C.json / DB | NOT rendered | DONE |
| M3 | baseline 3–23 etc. | stale scenario C/A numbers (116 vs 22 → 20.04, 0 vs 17 → 4.12, 1 quarantined/86) | 27 Jul 116 vs 36 → 13.33; 28 Jul 0 vs 34.5 → 5.87; A 87/0/87 | scenario_A/B/C.json (11 Dec) | n/a | DONE |
| M3 | notes baseline z-score slide | M3.4 kunci solution text | removed | grep | n/a | DONE |
| M3 | notes baseline summary | KC answers in participant notes | moved to Trainer guide §9 | lint: no answer patterns | n/a | DONE |
| M3 | new slides | §9 M3 gaps (5 controls, rule anatomy, CLM_LATE_REPORTING, escalation, z vs robust, split, sign flip, quantile, performance+limits, gate code, 3 demos, KC) | slides 6–7, 12–17, 19, 22, 24–25, 29, 31, 33–36 | code/config/evidence read; LAB.md criteria; no kunci code | r1 (58-slide stage) only | DONE |
| M3 | all .md | 38-slide numbering; stale numbers; B5 example answer in participant checklist | Storyboard + Trainer §2–4, §8–10 regenerated (40); Mapping/Register renumbered + P18–P21; Checklist B3 fixed, B5 answer moved to Trainer §9; QA rewritten | gen scripts in scratch/M3/md | n/a | DONE |
| M4 | 18_M4_Presentation/M4_Pipeline_Reliability_MSIG.pptx | Baseline 38 slide: angka skenario D/A/C salah, rumus rekonsiliasi salah, kunci M4.3 bocor di slide, font kecil | Dirombak: 38 → 59 (enhanced) → 38 final (ADDENDUM 3); cover dipertahankan, 37 slide konten dibangun ulang; judul 30 pt satu baris, body 20 pt, tabel/kode ≥16 pt, ≤6 bullet; total 135 menit | Semua angka/nama dicek ke kode, config, alert_rules.yml, prometheus.yml, evidence scenario_A–D.json, run log, observability_verification.json | Render NOT DONE untuk versi final (dinonaktifkan atas permintaan user); static lint 0 ERROR / 0 WARN (--min-body 16); geom_check bersih (1 baris tabel slide 10 tumbuh 0,04 in) | Done (visual render pending) |
| M4 | 18_M4_Presentation/M4_Pipeline_Reliability_MSIG_ID.pptx | Belum ada | Dibuat via translate_deck.build_id; 38 slide identik; 0 paragraf belum diterjemahkan; judul ID ≤57 karakter | Sama dengan EN (hanya teks diterjemahkan) | Render NOT DONE; lint 0 ERROR / 0 WARN | Done (visual render pending) |
| M4 | build/build_M4.py, notes_src.json, id_translations.json, slide_meta.json | Builder lama 59 slide | Ditulis ulang untuk 38 slide; notes v59 di-merge; regex pembersih rujukan slide | Build sukses, assert menit = 135, assert judul ≤55 | — | Done |
| M4 | M4_Slide_Storyboard.md | Rujukan 59 slide | Regenerasi 38 slide (gen_md.py), detail yang dipotong dipindah ke sini | Nomor slide sesuai slide_meta.json | — | Done |
| M4 | M4_Trainer_Teaching_Guide.md | Rujukan 59 slide; "slot praktik 32 menit" | Regenerasi; §9 kunci KC slide 34 + bank soal lama; §4 praktik 26 menit + kunci M4.3 | Trainer-only (tidak di paket peserta) | — | Done |
| M4 | M4_Concept_to_Practicum_Mapping.md, M4_Monitoring_Metric_Catalog.md, M4_Monitoring_Dashboard_Concept.md | Kunci M4.3 bocor; label running_runs salah; 17.069 | Kebocoran dihapus; fakta exporter dikoreksi; 17.820 | exporter.py, scenario_D.json | — | Done |
| M4 | M4_Reference_Register.md, M4_Presentation_QA.md | Belum menyebut deck _ID / status QA visual | Diperbarui; pernyataan QA visual jujur | — | — | Done |
| M5 | deck — slide 2 (old 2, v2 3) | No objectives slide; roadmap dense | Objectives + M1→M6 position | LAB.md §2 | v2 viewed; v3 not rendered | DONE |
| M5 | deck — 3–5 (old 3–9) | 7 dense baseline slides, 10–12 pt | Merged into 3 slides (automation vs AI, simplest approach, lifecycle) | dag_01/04, model_registry.py | not rendered | DONE |
| M5 | deck — 6, 9, 17 | Use cases lacked the 9 attributes / IPO | Use-case cards (problem, IPO nodes, output → table, model, human, limits) | anomaly.py, risk.py, llm.py, incidents.py | v2 fixed sub-labels; v3 not rendered | DONE |
| M5 | deck — 7 (Example C) | Scenario C numbers wrong (116 vs 22) | Worked example C, 116 vs 36, robust 13.33, IF −0.052 | WORKED_EXAMPLES C, scenario_C.json | not rendered | DONE |
| M5 | deck — 10–16 | Claim-risk depth missing | train vs infer, target/label timeline, 9 features with claim 18127, leakage, actual metrics, score→threshold→category, registry/DAG 05 | step13 JSON, read-only SQL, risk.py, model_registry.py, training_tasks.py | not rendered | DONE |
| M5 | deck — 14 | Baseline chart/matrix at 10–11 pt | Clean tables 18 pt (RF ROC 0.656 from baseline chart) | step13 JSON | not rendered | DONE |
| M5 | deck — 18–22 | Chain not explicit; 50.9 s wrong; "all VALID" wrong | Chain + table, sanitize, contract+validation, modes table (38.0 s; 13 OK, #8 parse error), Example E | scenario_D, llm_interactions #18, step18 | not rendered | DONE |
| M5 | deck — 23–27 | Airflow vocabulary, CLI, DAG 04 flow, ONE_FAILED missing/inaccurate | vocabulary + script→task, DAG vs pipeline + pipeline_task + real rendered command, 5-stage DAG 04, 3 path strips + evidence, DAG 05 + 10/10 | dag_04/05, msig_common.py, Airflow logs, matrix JSON | slide 25 highest overflow risk; not rendered | DONE |
| M5 | deck — 28–30 | Dense baseline tables | Rebuilt at 16–18 pt; ENRICH failure policy merged into 28 | code + scenario_E | not rendered | DONE |
| M5 | deck — 31–35 | No demo slides; 3 KC slides | 3 demos (7 steps), practice table, ONE KC slide (6 Q; answers + reserve Q in Trainer §9) | LAB.md M5.1–M5.5 | not rendered | DONE |
| M5 | deck — 36–38 | Small fonts in matrix/summary/references | Rebuilt 16–20 pt | — | not rendered | DONE |
| M5 | M5_AI_in_Data_Pipeline_and_Workflow_MSIG_ID.pptx | Did not exist | build_id via id_translations.json (636 strings; titles ≤ 57 chars; shortened strings for overflow) | 0 untranslated; notes unchanged; lint 0/0 | **NOT rendered (disabled); static lint only** | DONE (visual QA gap) |
| M5 | M5_Slide_Storyboard.md | 37-slide, English | Regenerated (38 slides, per-slide fields, 90 min) | gen_docs_M5.py | n/a | DONE |
| M5 | M5_Trainer_Teaching_Guide.md | Old numbering, no per-KC answers | §2–4, §8, §9 rewritten; §11 regenerated | notes_M5.py | n/a | DONE |
| M5 | M5_AI_Use_Case_Catalog.md | Stale numbers | 9-attribute table + fixes | evidence JSON, SQL | n/a | DONE |
| M5 | M5_AI_Enhanced_Workflow.md | No deck mapping | §10 mapping | — | n/a | DONE |
| M5 | M5_Concept_to_Practicum_Mapping.md, M5_Reference_Register.md | Old numbers (register §A still baseline numbering) | Renumbered to 38, _ID note, new sources | remap_old_slides.py | n/a | DONE |
| M5 | M5_Presentation_QA.md | 37-slide QA, rendered claims | Honest v3 QA | — | n/a | DONE |
| M6 | 18_M6_Presentation/M6_AI_Governance_and_Security_MSIG.pptx | 35 slide padat (body 11–15 pt, tabel 10–12 pt); klasifikasi/role tidak ditampilkan dari kode nyata; tanpa matriks catalog, guard SQL, validasi LLM, slide "bukan batas keamanan", keterbatasan, demo, KC terstruktur; 5 angka salah | Edisi final **37 slide** (ADDENDUM 3): cover dipertahankan, 36 slide isi dibangun ulang (tipografi 30/20/16 pt, ≤6 bullet); 3 demo (B, C opsional, A), 1 KC (6 pertanyaan), chip konteks/evidence; detail dipotong → notes + Storyboard | Angka dari kode/evidence/query read-only 13 Des 2026; fungsi murni dijalankan lokal pada string fiktif; lint --min-body 16: 0 ERROR, 0 WARN | Render-based visual QA NOT DONE untuk versi final (dinonaktifkan atas permintaan user); static lint only. Edisi 58 slide sebelumnya dirender & dilihat seluruhnya, tetapi layout final baru | DONE (visual QA tertunda) |
| M6 | 18_M6_Presentation/M6_AI_Governance_and_Security_MSIG_ID.pptx | Belum ada versi Indonesia | Dibangun via translate_deck.build_id; 583 entri kamus (0 paragraf belum diterjemahkan); judul ID ≤ 58 karakter | lint --min-body 16: 0 ERROR, 0 WARN; struktur identik EN (37 slide) | Render-based visual QA NOT DONE (dinonaktifkan atas permintaan user); static lint only | DONE (visual QA tertunda) |
| M6 | build/build_M6.py, build/notes_v58.json, build/id_translations.json | Tidak ada build reproducible | Build idempoten dari baseline; notes disusun dari notes_v58 (bebas jawaban) + materi gabungan; assert ≤40 slide, ≤6 bullet, callout ≤88 karakter, tanpa pola jawaban | python3 build_M6.py sukses; durasi lengkap 90 / inti 84,5 menit | — | DONE |
| M6 | M6_Slide_Storyboard.md | Penomoran 35 slide, bahasa Inggris | Ditulis ulang (Bahasa Indonesia) per slide: tujuan, penjelasan, sumber, contoh, demo/output, detail yang dipindah, pertanyaan (tanpa jawaban), tautan LAB/Streamlit | Digenerate dari notes deck final | — | DONE |
| M6 | M6_Trainer_Teaching_Guide.md | Penomoran 35 slide; jawaban KC lama | §2–§4 alur/waktu/demo 37 slide; §5 fakta terverifikasi; §8 status jujur; §9 jawaban KC slide 32 + cadangan + 5 KC ringkasan lama; §10 jawaban semua pertanyaan diskusi; §11 = speaker notes | Khusus trainer (dikecualikan dari paket peserta) | — | DONE |
| M6 | M6_Presentation_QA.md | QA edisi 35 slide | Ditulis ulang: riwayat edisi, hasil lint, status visual QA jujur, ketidaksesuaian, gap | — | — | DONE |
| M6 | M6_Reference_Register.md, M6_Concept_to_Practicum_Mapping.md, M6_Security_Control_Matrix.md, M6_AI_Risk_Register.md, M6_Governance_Checklist.md | Nomor slide lama; matriks izin hanya dari script; angka usang | Nomor slide 37; sumber baru (bagian G); matriks izin AKTUAL dari catalog; tabel bukan-batas & keterbatasan; bagian "Pembaruan 13 Des 2026"; R-03 diperbaiki | Read-only | — | DONE (isi lama tetap bahasa Inggris) |
| M7 | M7_End_To_End_Project_Workshop_MSIG.pptx | 25 slides; LAB flow "Step 1–7" stale vs LAB M7.1–M7.14; stale numbers (28 quarantined, 134.9/50.9 s, C 22/20.0/17/4.1, E 80, "12 pages", 39/39); no claim journey; no scenario setup/result; fonts 10–14 pt | 36 slides: why, goal, M1–M6 recap, claim 18127 journey in MAIN_TASKS order (3 tables ACTUAL EVIDENCE), run_pipeline outcomes, 2 demos, contexts, LAB roadmap, matrix, 7 scenarios × setup/result (EXPECTED vs ACTUAL), 4 lenses in 1, Streamlit map, 1 KC, acceptance, hand-over, troubleshooting, takeaways; typography ≥16 pt, titles ≤55 chars | lint --min-body 16: 0 ERROR / 0 WARN; facts vs pipeline.py, scenario_*.json, WORKED_EXAMPLES, read-only SQL 2026-12-13 | v1 (46) rendered r1+r2, all slides viewed and fixed; **final 36: render-based visual QA NOT DONE (disabled at user request); static lint only** | Done (render pending) |
| M7 | M7_End_To_End_Project_Workshop_MSIG_ID.pptx | did not exist | Indonesian deck via translate_deck.build_id + build/id_translations.json (all strings filled; technical terms/commands/chips English); notes identical | lint --min-body 16: 0 ERROR / 0 WARN (slide 11 string shortened); 0 untranslated | v1 ID lint only; **render-based visual QA NOT DONE (disabled)** | Done (render pending) |
| M7 | build/build_M7.py, build/notes_M7.py | — | reproducible build from baseline; typo_pass; FINAL notes 1–36 (detail of merged slides kept in notes) | idempotent rebuild OK | — | Done |
| M7 | M7_Slide_Storyboard.md | 25-slide, English | regenerated for 36 slides (Indonesian; section, chips, evidence tag, source, duration, transition) | generated from deck + notes | — | Done |
| M7 | M7_Trainer_Workshop_Guide.md | 25-slide, stale numbers (138.2 s, 28 rows, 12 pages) | 90-min plan, checkpoints M7.x, per-slide guidance 1–36, KC answers (6 on slide + 5 extra discussion) | numbers re-checked vs evidence | — | Done |
| M7 | M7_Presentation_QA.md / M7_Reference_Register.md | 25-slide refs | rewritten; _ID deck mentioned; slide refs renumbered | — | — | Done |
| M7 | M7_Scenario_Testing_Matrix.md / M7_Workshop_Execution_Map.md / M7_Application_Walkthrough.md | stale numbers, old step refs, 12 pages | rewritten / renumbered to 36 slides; 22-page map incl. old LAB page numbers | vs app.py, LAB.md | — | Done |
| M7 | M7_Workshop_Troubleshooting_Guide.md / Acceptance_Checklist / Deliverable_Template | "langkah 1–4C", 138.2 s, fact_claim 17006, worksheet §1–§6 | LAB M7.x mapping, LAB troubleshooting rows, current evidence numbers, worksheet §1–§14 mapping | vs LAB.md, worksheet, scenario_B.json | — | Done |
| Deck | Baseline | Final | Modified | Added | Deleted | Lint ERROR | Visual QA |
| M8_Presentation_and_Discussion_MSIG.pptx | 15 | 24 | 4 content (2,3,5,6) + refs slide; notes rewritten on all | 12 | 3 | 0 (12 WARN) | all 24 viewed in render r1/r2/r3 before stop |
| M8_Participant_Final_Presentation_Template.pptx | 8 | 13 | — (rebuilt) | 13 | 8 | 0 (6 WARN) | all 13 viewed (r1/r2/r3) before stop |
| M8_Presentation_and_Discussion_MSIG_ID.pptx | — | 24 | — | 24 (build_id, 447 entries, 0 missing) | — | 0 (13 WARN) | all 24 viewed (r3ti) before stop |
| M8_Participant_Final_Presentation_Template_ID.pptx | — | 13 | — | 13 (build_id, 173 entries, 0 missing) | — | 0 (5 WARN) | all 13 viewed (r3pi) before stop |
| M8_Participant_Evaluation_Scorecard.xlsx | — | — | NOT modified (check_scorecard: consistent with rubric) | | | | |
| Deck | Before | After | Notes |
| Trainer EN / ID | 24 | 23 | "Eight areas" + "Weighted score" merged; every content slide rebuilt as a clean new slide; only the baseline cover kept (shortened, sizes raised) |
| Template EN / ID | 13 | 13 | Sizes raised (prompts/tables/strips 16, headings 18), 5 titles shortened to one line, T-1 rewritten, flow nodes 16 pt |

## 4. Discrepancy teknis utama (deck lama vs kode/evidence) — sudah dikoreksi di deck

- **Angka evidence usang** di banyak deck: skenario A 86 → 87 published; skenario C 116 vs 22 → 116 vs 36 (robust 13.33); missing batch 0 vs 34.5 (5.87); streaming 682/747 → 3.818/3.883 event; fact_claim skenario D 17.069 → 17.820; latency LLM 37–135 s; threshold IF 0.0485 → 0.0475 (model ACTIVE v20261202064039).
- **Klaim berlebihan:** reconciliation tidak membandingkan `source_count`; clock skew adalah limitation, bukan sudah diselesaikan; "semua output LLM VALID" (sebenarnya 13 OK + 1 parse error); "1 dari 3 hipotesis" (sebenarnya 6).
- **Fakta exporter salah:** `running_runs` tanpa label, `watermark_source_lag` dari `monitoring.metrics`, dan `task_failures` hanya menghitung attempt yang gagal.
- **Streamlit:** deck lama menyebut 12 halaman; sekarang 22 dengan section A–H.
- **Kebocoran jawaban di baseline:** kunci SQL M2 (slide 21, 25), aturan jawaban M4.3, snippet kunci M3.4 di notes, dan jawaban knowledge check di notes M1/M3/M4/M8. Semuanya dihapus dari deck dan dokumen peserta, lalu dipindah ke Trainer guide.
- **Klasifikasi/role (M6):** "INTERNAL amounts" → CONFIDENTIAL; nomor telepon berspasi ternyata tidak di-redact; step06 menghapus kolom identitas warehouse, bukan "restricted columns".
- **Jadwal:** M8 "5 grup 8+4 menit" → "5–6 grup 7+3–5 menit" sesuai LAB M8.4.

Temuan yang **hanya dicatat** (kode/LAB tidak diubah):
- LAB M2 menyebut "1,3 juta baris", padahal evidence 172.576 klaim.
- `cek.py` tidak punya keyword guard.
- `cek_m7` membaca semua `scenario_*.json`, termasuk evidence trainer.
- LAB M7 masih memakai nomor halaman Streamlit lama.
- Tidak ada skenario late-arriving di step20.
- `etl.py` sudah memuat query M1.4 yang benar, sehingga membuka kode = melihat solusi.
- M6: `income_band` SENSITIVE tetapi di-grant ke analyst; tabel `staging.stream_*` tanpa grant; `customer_code` INTERNAL tetapi diperlakukan sebagai identitas.

## 5. Remaining gaps

1. **Render final belum dilakukan** (dimatikan atas permintaan user). Area berisiko yang disebut agent:
   - M1: slide 12, 23, 32, 33 dan layout demo.
   - M2: case 17–23, demo 35–37.
   - M3: demo 33–35, tabel 7 kolom, font di dalam native chart.
   - M4: crop screenshot slide 18 dan 21.
   - M5: slide 6, 9, 17, 25, 29, 31–33.
   - M6: slide 8, 11, 13, 16, 17, 23, 24, 33.
   - M7: slide skenario.
   - M8: slide 5–7, 13, 18–20.
   - Semua deck `_ID` (teks Indonesia lebih panjang).
2. **Target ±45 kata per slide** belum tercapai di slide demo, skenario, knowledge check, dan tabel padat (50–90 kata).
3. **Durasi:** M4 sekitar 135 menit; LAB M7 sekitar 115 menit untuk slot 90 menit (bagian opsional sudah ditandai). M1, M3, dan M6 sudah pas 90 menit.
4. Sebagian Markdown pendukung (Mapping/Register/Checklist M3, M6, M8) isi lamanya masih berbahasa Inggris; nomor slide dan faktanya sudah diperbarui.
5. Kafka, Debezium, dan Supabase tidak pernah dijalankan. Materi streaming memakai evidence local log substitute.
6. M4 `id_translations.json` menyimpan sekitar 1.099 entri `_unused` (tidak berbahaya).
7. File kunci `~$M1_…pptx` masih ada. Tutup lalu buka ulang PowerPoint untuk melihat deck M1 terbaru.

## 6. Status akhir

**DONE dengan catatan:** 18 deck (9 English + 9 Bahasa Indonesia) dibangun ulang secara reproducible, masing-masing ≤ 40 slide, dengan tipografi konsisten, lint bersih, tanpa kebocoran jawaban, dan sudah sinkron dengan kode, praktikum, Streamlit, serta dokumentasi. Visual QA versi final **belum** dilakukan (render dimatikan atas permintaan user).
