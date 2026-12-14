# Presentation Changelog — M1–M8

Perubahan penting materi presentasi. Ringkasan dan status ada di [PRESENTATION_AUDIT_REPORT.md](PRESENTATION_AUDIT_REPORT.md).

- **Audience:** trainer, maintainer materi.
- **Prerequisites:** —
- **Last verified:** 2026-12-13.

## 2026-12-13 — lintas modul

- **Baru:** toolkit `18_Presentation_Tools/` (build helper bergaya MSIG, render PowerPoint→PNG, lint statis, terjemahan EN→ID). Setiap modul punya `build/build_Mx.py` dan baseline asli di `build/baseline/`.
- **Baru:** deck Bahasa Indonesia `*_ID.pptx` untuk ke-9 deck, dibangun otomatis dari `build/id_translations*.json`.
- **Dipadatkan:** setiap deck ≤ 40 slide (permintaan user). Detail yang dipotong dipindah ke speaker notes, Storyboard, dan Trainer guide.
- **Tipografi:** Calibri (tema) + Menlo untuk kode; judul 30 pt satu baris; isi 18–20 pt; tabel/kode ≥ 16 pt; maks 6 bullet.
- **Konvensi visual:** bentuk node tetap per jenis (database, script, config, model, service, scheduled task, human decision, file, UI) + legenda; chip konteks eksekusi (TERMINAL / CLI, VS CODE, DATABASE CLIENT, STREAMLIT UI, AIRFLOW UI, PROMETHEUS UI, GRAFANA UI); tag evidence (ACTUAL EVIDENCE, ILLUSTRATIVE EXAMPLE, SIMULATED RESULT, EXPECTED OUTPUT).
- **Keamanan materi:** jawaban knowledge check dan kunci praktikum dikeluarkan dari slide/notes (notes ikut paket peserta) dan dipindah ke `*Trainer*` guide.
- **Toolkit fixes:** slide number di slide baru, nama part ganda setelah delete, kunci terjemahan berawalan `_`, ukuran font bawaan demo/code header. Render dinonaktifkan secara default (`MSIG_ALLOW_RENDER=1` untuk mengaktifkan).

## M1

- build/build_M1.py (new): idempotent build from build/baseline/ → 60-slide EN deck + slide_manifest.json + _ID deck (build_id at end).
- Corrections on baseline slides 2, 13, 14, 17, 20, 22, 32, 34, 36; notes transitions 8, 11, 12, 19, 20, 21, 22, 37; KC answers removed from notes 25, 29, 36. Slide 15 deleted.
- 24 new slides: contract, config, ipo_batch, wm_basics, wm_ties, wm_code, wm_lag, wm_upper, wm_late, wm_commit_code, idem, upsert, recon, recap, context, demo_inc, kc_inc, st_ipo, st_offset, st_crash, st_outbox, st_cdc, demo_st, kc_st.
- Visual fixes after intermediate render: slides 10, 14, 19, 20, 36, 40, 42, 43.
- add_slidenum(): no-op when the toolkit already copied the sldNum placeholder (prevents duplicate numbers after the toolkit fix).
- build/id_translations.json: 1,114 EN→ID entries (subagent chunks merged + 10 new keys translated + 14 shortened for overflow).
- M1_Data_Engineering_Fundamentals_MSIG_ID.pptx (new).
- build/gen_md_M1.py (new): regenerates M1_Slide_Storyboard.md and Trainer guide §7–§8 from the manifest.
- M1_Trainer_Teaching_Guide.md §1–6 rewritten (60 slides, 90-min path, honest status); M1_Concept_to_Practicum_Mapping.md, M1_Reference_Register.md renumbered + updated; M1_Presentation_QA.md rewritten.
- Rendering stopped per ADDENDUM 2; final versions verified by static lint only.

#### ADDENDUM 3 — condensation to ≤ 40 slides + typography (13 Dec 2026)
- 60 → 39 slides. Deleted/merged: old(60) 5, 7, 11, 17, 21, 23, 25, 28, 29, 31, 33, 34, 39, 43, 45, 47, 49, 51, 53, 54, 56, 58/59 (→ new takeaways + single KC). Notes of removed slides appended to the target slide as "MATERI TAMBAHAN".
- Rebuilt baseline slides as new clean slides: plan, problem, DE, lifecycle, layers, ETL/ELT, transformation, star schema, full vs incremental, batch vs streaming, Kafka, CDC, orchestration, DAG, Airflow (screenshot + matrix), AI roles, architecture, hands-on, KC, takeaways+M2, references. Cover kept (13–15 pt runs → 16).
- Typography: all runs 13–15.9 pt → 16 pt (code headers with zero vertical margin); flows sub_size 16; demo slides via build-local `my_demo` (rows 0.74 in, 6 steps; step 7 → notes "LANGKAH LANJUTAN"); slide-upper-bound code shown on the safety-lag slide; titles ≤ 55 chars.
- TRANSISI rewritten and DURASI reset for the new order (total 90 min).
- id_translations.json: 325 new entries (2 subagent chunks, reviewed; informal abbreviations fixed).
- gen_md_M1.py: single KC answer section (slide 37) + extra discussion questions; storyboard shows the condensation map, "Detail moved from removed slides" and demo next steps.
- Trainer guide §1–3 rewritten (39 slides, 90-min table); Mapping, Reference Register renumbered 60 → 39; QA rewritten.
- Lint --min-body 16: EN 0/0, ID 0/0 (ERROR/WARN). No rendering (disabled).

## M2

1. Stage 1 (38 → 59): build_M2.py from baseline; kunci SQL/answers removed (baseline 21, 25, KC notes); stale qwen numbers replaced by ILLUSTRATIVE worked example; 23 new slides (metadata pipeline IPO, Inspector, sanitization, restricted execution + code, 7 cases, cek_m2 flow/code/output/limitation, Streamlit M2 validation, 3 demos, KCs); EN rendered r1–r3 and fixed.
2. ID deck: translate_deck extract → id_translations.json filled → build_id appended to build_M2.py.
3. ADDENDUM 2: rendering stopped; static lint only from here.
4. ADDENDUM 3 (59 → 40): build_M2.py rewritten (v59 kept in scratch build_M2_v59.py); baseline cover kept, 39 slides rebuilt with fit-checking helpers (T/TB/CODE/CARD/CALLOUT/case_slide/demo); notes composed from build/notes_v59.json (merged slides keep all v59 notes); one KC slide (29, 6 questions); Case 7 correct SQL simplified; references cut to 12 (full list in Register).
5. Empty-run post-pass added (cleared lint WARN on code blocks); slide-number placeholder copied from baseline.
6. id_translations.json re-extracted (621 entries in use, 0 missing; unused dropped); ID strings shortened where they overflowed; EN case source lines shortened.
7. Markdown: Storyboard regenerated (40, v59→40 map, detail moved to notes); Trainer guide §2–4, §7–9 regenerated (§9 = points for the 6 KC questions on slide 29); Register + Mapping renumbered (qwen line and "answers in kunci/" removed); QA rewritten.
8. Lint final: EN and ID 0 ERROR / 0 WARN / 40 INFO (`--min-body 16`); notes EN = ID; no rendering.

## M3

1. Stage 1 (38 → 58): build_M3.py from baseline; stale numbers corrected to 11 Dec evidence + ACTIVE model; charts from read-only snapshot; 20 new slides (§9 M3); notes rewritten/extended; kunci leak and KC answers removed from notes; render r1 viewed (58 slides) and issues fixed.
2. ID deck: translate_deck extract → 1,155 strings filled → build_id appended to build_M3.py.
3. ADDENDUM 2: rendering stopped; static lint only from here.
4. ADDENDUM 3 (58 → 40): build_M3.py rewritten — cover + 4 chart slides from baseline (text rebuilt ≥ 16 pt), 35 rebuilt slides; local demo()/KC slide at 16–18 pt; merged detail carried into notes from build/data/m3_notes_v58.json; DURASI lines regenerated (total 90).
5. id_translations.json re-extracted (652 in use, 361 new filled, 0 missing; unused entries dropped).
6. Markdown: Storyboard regenerated (40, EN+ID titles, v58 map); Trainer guide §2–4/§8–10 regenerated, §9 answers mapped to the single KC slide; Mapping + Register renumbered (+P18–P21, deck versions); Checklist B3 numbers, B5 answer moved to Trainer; QA rewritten.
7. Lint final: EN and ID 0 ERROR / 0 WARN (`--min-body 16`).

## M4

#### Final (ADDENDUM 3) — 2026-12-13
- Deck dipadatkan 59 → 38 slide (baseline 38). Cover dipertahankan, 37 slide konten dibangun ulang (37 slide konten baseline dihapus).
- Tipografi: judul 30 pt bold satu baris (≤55 karakter EN), body 20 pt (min 18), tabel/kode/label ≥16 pt, ≤6 bullet per slide.
- Knowledge check digabung menjadi satu slide (slide 34, 6 soal); praktik terpandu 26 menit (slide 35).
- Detail yang dipotong dipindah ke speaker notes, M4_Slide_Storyboard.md, dan M4_Trainer_Teaching_Guide.md.
- Semua rujukan nomor slide di Markdown dinomori ulang; "slot praktik 32 menit" → "praktik 26 menit di kelas".
- Deck ID dibangun ulang (38 slide, 0 paragraf belum terjemah).
- Lint --min-body 16: EN dan ID 0 ERROR / 0 WARN. Tanpa render (ADDENDUM 2).

#### ADDENDUM 2
- Semua render PowerPoint/osascript dihentikan; QA visual versi final dinyatakan NOT DONE.

#### ADDENDUM 1
- Menambah deck _ID via translate_deck.build_id.

#### Enhanced (59 slide)
- Koreksi angka skenario A/C/D, rumus rekonsiliasi, fakta exporter; penghapusan kunci M4.3 dan jawaban dari slide/notes/dokumen peserta; demo 2–4 dan bukti nyata ditambahkan.

## M5

- build/build_M5.py — v2: baseline 37 → 58 slides (25 new, 4 replaced, corrections on baseline slides 8, 11, 21, 22).
  v3 (ADDENDUM 3, final): rewritten; keeps only the baseline cover (15 pt → 16 pt) and rebuilds 37 slides as single
  clean slides → **38 slides** (58 → 38). Own helpers for demo/KC/use-case card (toolkit sizes too small); title-length
  assert ≤ 55; Grafana screenshot copied from baseline; build_id at the end → _ID deck.
- build/notes_M5.py — v2 notes for 58 titles kept as OLD_NOTES; v3 NOTES built by merge() (merged slides → merged notes,
  plus "Detail yang tidak lagi tampil di slide" with the cut facts). No KC answers in notes.
- build/id_translations.json — EN→ID dictionary (636 active strings; old v2 strings in "_unused"). Titles ID ≤ 57 chars.
- M5_AI_in_Data_Pipeline_and_Workflow_MSIG.pptx (38) and M5_AI_in_Data_Pipeline_and_Workflow_MSIG_ID.pptx (38).
- build/gen_docs_M5.py (new): regenerates M5_Slide_Storyboard.md (table + per-slide objective/explanation/example/source/
  demo/expected output/questions) and Trainer guide §11 from deck + notes.
- build/remap_old_slides.py (new): slide-number remapping 37→58 and 58→38 for supporting .md files.
- M5_Trainer_Teaching_Guide.md: header, §2 storyline, §3 timing (90 min), §4 demo table, §8 honest status (DB counts,
  step18 #8, LAB retrain discrepancy, registry), §9 KC answers (KC1 6, KC2 5, KC3 6, summary 5 + mapping to slide 35), §11 regenerated.
- M5_AI_Use_Case_Catalog.md: Indonesian 9-attribute summary table; fixed version counts, scenario C numbers, 50.9 → 37.97 s,
  LAB trial wording.
- M5_AI_Enhanced_Workflow.md: §10 deck mapping. M5_Concept_to_Practicum_Mapping.md / M5_Reference_Register.md: renumbered
  to 38 slides (section A of the register was still on baseline numbers — fixed), _ID note, new sources, illustrative list.
- M5_Presentation_QA.md rewritten (v3, typography, static lint, honest visual-QA status, toolkit bugs).
- Rendering stopped per ADDENDUM 2 (v2 renders r1/r2 were done and viewed); v3 verified by static lint only.

## M6

#### 2026-12-13 — edisi ringkas final (ADDENDUM 3)
- 58 → **37 slide** (EN dan _ID identik); batas maks. 40.
- Semua slide isi dibangun ulang: judul 30 pt satu baris, body 20 pt (min 18), tabel & kode 16 pt, ≤ 6 bullet; cover baseline dipertahankan (15 → 16 pt).
- Penggabungan: tujuan + storyline; fundamentals (baseline 4+5); masking + privasi per tahap + tabel teknik; sanitasi metadata + asisten AI; role + authn/authz; grant kolom + before/after analis; hasil uji + least privilege; read-only + read-only≠confidential; secrets + Airflow; risiko AI + register; output LLM + JSON valid + validate_output; keputusan + fairness; audit + metrik + bukti kontrol; regulasi + lampiran framework; skenario + arsitektur; KC1–KC3 → satu KC 6 pertanyaan; Demo A + lab overview; ringkasan tanpa KC (KC lama → Trainer guide).
- Detail yang dipotong dipindah ke speaker notes ("MATERI DARI SLIDE YANG DIGABUNG", "DETAIL YANG DIPINDAH DARI SLIDE KE NOTES") dan Storyboard.
- Durasi: lengkap 90 menit, inti 84,5 menit (opsional: 24, 30, 31).
- build_M6.py ditulis ulang; notes edisi 58 disimpan di build/notes_v58.json; id_translations.json diperbarui (+377 entri).
- Fallback nomor slide lokal dihapus (toolkit new_slide kini menyalin sldNum).
- Lint --min-body 16: EN dan ID 0 ERROR, 0 WARN. Render tidak dijalankan (permintaan user).
- Markdown: Storyboard & Trainer guide ditulis ulang untuk 37 slide; QA ditulis ulang; Reference Register, Concept mapping, Control Matrix (matriks catalog aktual), AI Risk Register, Governance Checklist dinomori ulang/diperbarui.

#### 2026-12-13 — edisi enhancement 58 slide
- +23 slide baru, −3 slide baseline (6, 11, 13); koreksi teks di 4 slide baseline; notes semua slide (tanpa jawaban); versi _ID pertama; render EN + semua slide dilihat (sebelum render dihentikan).

## M7

#### 2026-12-13
- v1: baseline 25 → 46 slides (claim journey, 7 scenarios setup/result, 2 demos, 2 KCs, contexts, roadmap M7.1–M7.14, Streamlit map); stale baseline facts fixed; Indonesian notes; rendered r1/r2 and all slides viewed; fixes (journey table overflow, PASS label, hexagon labels, titles, config.yaml wrap, observability code line).
- ADDENDUM (ID deck): translate_deck extract → id_translations.json filled → build_id appended to build_M7.py → M7_..._ID.pptx.
- ADDENDUM 2: rendering stopped; static lint only from here.
- ADDENDUM 3: 46 → 36 slides. Deleted all dense baseline slides S2–S24 (rebuilt clean or merged); 4 lenses → 1 slide; 2 KCs → 1 (6 questions; 5 moved to notes as optional discussion + Trainer guide answers); readiness/stack/schema/architecture → notes of slides 4/11 + Storyboard; typography pass (titles ≤55 chars, body/table/code ≥16 pt, cards 18 pt, theme font + Menlo only). Notes re-keyed (notes_M7.FINAL). id_translations re-extracted and completed (327 new strings).
- Markdown: Storyboard + Trainer guide regenerated for 36 slides; QA, Reference Register, Scenario Matrix, Execution Map, Application Walkthrough, Troubleshooting Guide, Acceptance Checklist, Deliverable Template updated/renumbered.

## M8

- build/build_M8.py (new): builds trainer (15→24) + template (8→13) from build/baseline/; read-only scorecard check; build_id for _ID decks.
- build/id_translations.json (447), build/id_translations_template.json (173): Indonesian text.
- New decks: *_ID.pptx (24, 13).
- M8_Trainer_Facilitation_Guide.md: rewritten (90-min plan, 12 parts, read-only demo, §6 answer guidance, §10–11 notes, _ID decks).
- M8_Slide_Storyboard.md: rewritten for 24 + 13 slides; _ID decks.
- M8_Presentation_QA.md, M8_Reference_Register.md: rewritten (slide numbers, IDs, lint, visual QA status).
- M8_Technical_Assessment_Rubric.md: evidence column → template Parts; §7 LAB M8.5 deductions; §8 12-part mapping.
- M8_Technical_Discussion_Question_Bank.md: 37–135 s (LL-3); §10 deck-question mapping.
- M8_Production_Readiness_Gap_Analysis.md: 37–135 s; known_limitations IDs per row; PROPOSED note.
- M8_Concept_to_Practicum_Mapping.md (new).
- Scorecard xlsx, M8_Project_Feedback_Template.md: unchanged.

#### 13 Dec 2026 — ADDENDUM 3 (typography, max 40 slides)
- build_M8.py: trainer section rewritten (23 slides; only the cover kept from baseline; helpers set_para, bullets, code_header_label); template sizes and titles; fit_check(); notes renumbered and merged (13+14).
- id_translations*.json: new strings filled; 5 shortened to fit.
- Storyboard, Trainer Guide (schedule, rubric slides, §6 slide numbers, §10/§11 regenerated), QA, Reference Register, Rubric §7, Question Bank §10, Gap Analysis, Concept mapping: slide numbers renumbered (old 13+14 → 13; old n ≥ 15 → n−1).
