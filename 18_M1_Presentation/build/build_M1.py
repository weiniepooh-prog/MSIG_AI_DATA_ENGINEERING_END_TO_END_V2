"""build_M1.py — bangun ulang deck M1 dari baseline (reproducible, idempotent).

Input : 18_M1_Presentation/build/baseline/M1_Data_Engineering_Fundamentals_MSIG.pptx (TIDAK pernah diubah)
Output: 18_M1_Presentation/M1_Data_Engineering_Fundamentals_MSIG.pptx
        18_M1_Presentation/build/slide_manifest.json (urutan final: nomor, judul, section, status, menit, notes)
Jalankan dari root repo dengan python3 sistem (python-pptx >= 1.0):
    python3 18_M1_Presentation/build/build_M1.py

Isi skrip:
  1. koreksi slide lama berdasarkan kode/evidence aktual (angka streaming, Scenario D, jumlah halaman Streamlit, ...)
  2. slide baru: data contract, config + SQLAlchemy, IPO batch, urutan watermark (basics → ties → composite di etl.py
     → safety lag/upper bound → late data/overlap/clock skew → commit rule → idempotency/upsert → reconciliation →
     recap), konteks eksekusi CLI/GUI, demo + knowledge check, streaming Producer → Broker → Consumer → Destination,
     offset commit, crash evidence, outbox & CDC di kode
  3. speaker notes (Bahasa Indonesia, tanpa kunci jawaban — notes ikut paket peserta)
  4. urutan final + manifest untuk sinkronisasi Markdown (gen_md_M1.py)
Semua angka berasal dari 15_Execution_Evidence/* atau query read-only (lihat Source footer tiap slide).
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "18_Presentation_Tools"))
from msig_deck import (C, X0, CONTENT_W, Deck, add_arrow, add_callout, add_card, add_chip, add_code,  # noqa: E402
                       add_flow, add_legend, add_node, add_table, add_text, connect, demo_slide,
                       knowledge_check_slide, replace_in_slide, set_notes, slide_text, slide_title)
from pptx.oxml.ns import qn  # noqa: E402
from pptx.util import Emu  # noqa: E402

HERE = Path(__file__).resolve().parent
BASE = HERE / "baseline" / "M1_Data_Engineering_Fundamentals_MSIG.pptx"
OUT = ROOT / "18_M1_Presentation" / "M1_Data_Engineering_Fundamentals_MSIG.pptx"
MANIFEST = HERE / "slide_manifest.json"

d = Deck(BASE)
SLIDENUM_XML = None
for _sh in d.slides[1].shapes:
    if "Slide Number" in _sh.name:
        SLIDENUM_XML = copy.deepcopy(_sh._element)


# ============================================================================================ helpers
def top_chips(s, labels):
    """Chip konteks/evidence di kanan atas (sejajar label section)."""
    x = 12.7
    for lab in reversed(labels):
        w = max(1.2, 0.105 * len(lab) + 0.4)
        x -= w
        add_chip(s, x, 0.14, lab, w=w, size=11)
        x -= 0.1


def add_slidenum(s):
    """Salin placeholder nomor slide dari slide baseline (layout CONTENT tidak meng-clone sldNum).
    No-op bila slide sudah punya placeholder sldNum (toolkit Deck.new_slide versi baru sudah menyalinnya)."""
    if any(sh.is_placeholder and "SLIDE_NUMBER" in str(sh.placeholder_format.type) for sh in s.shapes):
        return
    el = copy.deepcopy(SLIDENUM_XML)
    ids = [int(e.get("id")) for e in s.shapes._spTree.iter() if e.tag == qn("p:cNvPr")]
    el.find(".//" + qn("p:cNvPr")).set("id", str(max(ids + [1]) + 1))
    s.shapes._spTree.append(el)


def elbow(s, x1, y1, x2, y2, ymid, color="grey"):
    """Panah siku: turun dari (x1,y1) ke ymid, horizontal ke x2, turun ke (x2,y2) dengan kepala panah."""
    from msig_deck import MSO_CONNECTOR, Inches, Pt, etree, rgb
    for (a, b, c_, d_, head) in ((x1, y1, x1, ymid, False), (x1, ymid, x2, ymid, False), (x2, ymid, x2, y2, True)):
        cn = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(a), Inches(b), Inches(c_), Inches(d_))
        cn.line.color.rgb = rgb(color)
        cn.line.width = Pt(2)
        if head:
            etree.SubElement(cn.line._get_or_add_ln(), qn("a:tailEnd"), type="triangle", w="med", len="med")


def note_sub(slide, old, new):
    """Ganti teks di speaker notes; gagal keras bila teks lama tidak ditemukan (baseline berubah)."""
    tf = slide.notes_slide.notes_text_frame
    txt = tf.text
    assert old in txt, f"notes '{slide_title(slide)[:40]}': '{old[:50]}' tidak ditemukan"
    tf.text = txt.replace(old, new)


def notes(*, tujuan, pembuka, penjelasan, contoh=None, kode=None, tanya, miskonsepsi=None, transisi, durasi):
    """Format speaker notes standar (Bahasa Indonesia). TANPA kunci jawaban knowledge check / praktikum."""
    parts = [f"TUJUAN: {tujuan}", f"PEMBUKA: {pembuka}", f"PENJELASAN: {penjelasan}"]
    if kode:
        parts.append(f"CARA MEMBACA KODE: {kode}")
    if contoh:
        parts.append(f"CONTOH: {contoh}")
    parts.append(f"PERTANYAAN KE PESERTA: {tanya}")
    if miskonsepsi:
        parts.append(f"MISKONSEPSI UMUM: {miskonsepsi}")
    parts += [f"TRANSISI: {transisi}", f"DURASI: {durasi}"]
    return "\n\n".join(parts)


def para(s, x, y, w, h, lines, size=18, **kw):
    return add_text(s, x, y, w, h, lines, size=size, **kw)


def my_demo(deck, title, section, *, objective, prerequisite, steps, source=None, size=16):
    """Seperti msig_deck.demo_slide, tetapi baris lebih tinggi (0.74 in) agar instruksi 2 baris @16 pt muat
    (ADDENDUM 3: tidak ada teks < 16 pt; maks 6 langkah)."""
    assert len(steps) <= 6
    s_ = deck.new_slide(title, section, source=source)
    add_text(s_, X0, 1.3, 6.0, 0.7, f"**Demo objective:** {objective}", size=16, fill="lt_blue", rounded=True,
             anchor="m", inset=0.06)
    add_text(s_, 6.75, 1.3, 5.95, 0.7, f"**Prerequisite:** {prerequisite}", size=16, fill="lt_amber",
             rounded=True, anchor="m", inset=0.06)
    top, row = 2.1, 0.74
    for i, (lab, chip, instr) in enumerate(steps):
        yy = top + i * row
        add_text(s_, X0, yy, 2.15, row - 0.06, lab, size=size, bold=True, color="white", fill="teal", anchor="m",
                 rounded=True, inset=0.06)
        add_chip(s_, 2.85, yy + (row - 0.38) / 2, chip, w=1.95, size=11)
        add_text(s_, 4.9, yy, 7.8, row - 0.06, instr, size=size, anchor="m", fill="light", inset=0.05)
    return s_


NEW = {}   # key -> slide


def new(key, title, section, source, chips=()):
    s = d.new_slide(title, section, source=source)
    add_slidenum(s)
    if chips:
        top_chips(s, list(chips))
    NEW[key] = s
    return s


# ============================================================================================ baseline slides
B = {i + 1: s for i, s in enumerate(d.slides)}   # nomor baseline -> slide

# ---- slide 2: rencana waktu baru (deck kini lebih detail di watermark & streaming)
s2 = B[2]
for sh in list(s2.shapes):
    if Emu(sh.top).inches >= 5.1 and Emu(sh.top).inches < 6.65:
        sh._element.getparent().remove(sh._element)
plan = [(5, "Intro"), (12, "Lifecycle & layers"), (15, "Incremental & watermark"), (15, "Streaming & CDC"),
        (10, "Orchestration"), (5, "AI + arch."), (20, "Hands-on lab"), (8, "Wrap-up")]
add_text(s2, X0, 5.15, 6.0, 0.3, "90-minute plan (minutes)", size=12, color="grey", bold=True)
x = X0
cols = ["navy", "teal", "blue", "purple", "green", "amber", "red", "grey"]
for (m, lab), col in zip(plan, cols):
    w = CONTENT_W * m / 90 - 0.04
    add_text(s2, x, 5.5, w, 0.45, str(m), size=14, bold=True, color="white", fill=col, align="c", anchor="m")
    add_text(s2, x, 6.0, w, 0.55, lab, size=11, color="ink", align="c")
    x += w + 0.04
note_sub(s2, "VISUAL: Timeline di bawah menunjukkan 20 menit praktik terpandu.",
         "VISUAL: Timeline di bawah (versi enhancement): 5 intro · 12 lifecycle & layers · 15 incremental & "
         "watermark · 15 streaming & CDC · 10 orkestrasi · 5 AI + arsitektur · 20 praktik terpandu · 8 penutup "
         "(demo + knowledge check). Slide opsional ditandai OPTIONAL; lewati bila waktu mepet.")
note_sub(s2, "PERTANYAAN PESERTA: 'Apakah kita akan coding?' — Jawab: hanya menjalankan script yang sudah ada dan "
             "satu latihan kecil SQL watermark; fokusnya memahami konsep.",
         "PERTANYAAN PESERTA: 'Apakah kita akan coding?' — Jawab: menjalankan script yang sudah ada, membaca kode "
         "inti (etl.py, warehouse.py, consumer.py), dan satu latihan kecil SQL watermark (M1.4).")

# ---- slide 13: footer evidence spesifik
replace_in_slide(B[13], "Source: Project: 15_Execution_Evidence/04_fundamentals/full_load_*.json, incremental_*.json",
                 "Source: 15_Execution_Evidence/04_fundamentals/full_load_full_20261202T064024_9fbede.json; "
                 "incremental_inc_20261202T064050_d2dacd.json (runs of 2 Dec 2026)", count_required=1)
note_sub(B[13], "TRANSISI: Bagaimana pipeline tahu data mana yang 'baru'? Dengan watermark.",
         "SUMBER ANGKA: full load run full_20261202T064024_9fbede dan incremental run inc_20261202T064050_d2dacd "
         "(rerun inc_20261202T064052_8b9daa). Database Anda bisa menunjukkan angka lain bila sudah menjalankan "
         "simulasi tambahan — itu normal.\n\nTRANSISI: Bagaimana pipeline tahu data mana yang 'baru'? Dengan "
         "watermark. Kita bahas langkah demi langkah: konsep, ties, kode, safety lag, commit, idempotency, "
         "rekonsiliasi.")

# ---- slide 14 (watermark commit flow): angka Scenario D terbaru
s14 = B[14]
replace_in_slide(s14, "claims watermark unchanged (2026-07-10 19:51:38)",
                 "claims watermark unchanged (2026-07-29 19:51:38+07)", count_required=1)
replace_in_slide(s14, "(fact_claim 17,069 rows = 17,069 distinct claim numbers)",
                 "(fact_claim 17,820 rows = 17,820 distinct claim numbers)", count_required=1)
replace_in_slide(s14, "watermark advanced to 2026-07-11, 17,112 rows, still no duplicates.",
                 "watermark advanced to 2026-07-30 19:54:16+07, 17,862 rows, still no duplicates.", count_required=1)
replace_in_slide(s14, "Watermark: the checkpoint of verified progress",
                 "Commit rule: the watermark moves only after success", count_required=1)
note_sub(s14, "safe rerun sukses → watermark maju ke 2026-07-11 dan fact_claim tetap tanpa duplikat.",
         "safe rerun sukses → watermark maju ke 2026-07-30 19:54:16+07 dan fact_claim tetap tanpa duplikat "
         "(17.820 → 17.862 baris, semuanya claim_number unik). Evidence: 15_Execution_Evidence/11_scenarios/"
         "scenario_D.json (run gagal inc_20261211T072500_d59574, rerun inc_20261211T072539_be011c).")
note_sub(s14, "publish dipaksa gagal → run FAILED → watermark klaim tetap 2026-07-10 19:51:38",
         "publish dipaksa gagal → run FAILED → watermark klaim tetap 2026-07-29 19:51:38+07")
note_sub(s14, "PERTANYAAN PESERTA: 'Kenapa butuh pk, bukan hanya timestamp?' — Jawab: lihat slide berikutnya (ties).",
         "PERTANYAAN KE PESERTA: 'Apa yang terjadi pada run berikutnya bila watermark tetap W0?' Biarkan peserta "
         "menjawab dengan istilah 'extract ulang' dan 'upsert'.")
note_sub(s14, "TRANSISI: Watermark timestamp-only punya beberapa jebakan. Mari kita lihat.",
         "TRANSISI: Aturan ini ditegakkan oleh kode — slide berikut menunjukkan commit_watermark().")

# ---- slide 17: angka streaming terbaru (streaming_demo_results.json, run 2026-12-12)
s17 = B[17]
replace_in_slide(s17, "p50 ≈ 31 ms", "p50 ≈ 30 ms", count_required=1)
replace_in_slide(s17, "p95 ≈ 56 ms", "p95 ≈ 59 ms", count_required=1)
replace_in_slide(s17, "Batch run ≈ 2.5 s, but freshness = schedule: hourly ≈ 3,600 s, daily ≈ 86,400 s",
                 "Batch run ≈ 1.2 s (p50), but freshness = schedule: hourly ≈ 3,601 s, daily ≈ 86,401 s",
                 count_required=1)
note_sub(s17, "Angka nyata dari demo LOCAL_LOG di proyek: p50 ≈ 31 ms, p95 ≈ 56 ms untuk 100 event. Sedangkan "
              "batch pipeline incremental berjalan sekitar 2,5 detik, tetapi freshness ditentukan jadwal: hourly ≈ "
              "3.600 detik, daily ≈ 86.400 detik.",
         "Angka nyata dari demo LOCAL_LOG (15_Execution_Evidence/04_streaming/streaming_demo_results.json, run "
         "2026-12-12): p50 ≈ 30 ms, p95 ≈ 59 ms untuk 100 event (25 event/detik, consumer poll 50 ms). Batch "
         "pipeline incremental: durasi run p50 ≈ 1,2 detik (58 run incremental SUCCESS), tetapi freshness "
         "ditentukan jadwal: hourly ≈ 3.601 detik, daily ≈ 86.401 detik (interval + durasi run).")

# ---- slide 20: evidence outbox terbaru
s20 = B[20]
replace_in_slide(s20, "Outbox relay published 682 events", "Outbox relay published 3,818 events", count_required=1)
replace_in_slide(s20, "747 rows = expected: no loss, no duplicates",
                 "3,883 rows = expected: no loss, no duplicates", count_required=1)
note_sub(s20, "relay outbox mengirim 682 event; consumer di-crash setelah 40 record, restart → 43 duplikat di-skip "
              "(40 redelivery + 3 retry producer), 2 masuk DLQ, total 747 sesuai ekspektasi",
         "relay outbox mengirim 3.818 event (8 panggilan: 7 × 500 + 318); ditambah 60 + 5 event sintetis = 3.883 "
         "event valid unik. Consumer di-crash setelah 40 record, restart → 43 duplikat di-skip (40 redelivery + 3 "
         "retry producer), 2 masuk DLQ (1 invalid schema, 1 tidak bisa di-parse), total 3.883 baris sesuai "
         "ekspektasi")
note_sub(s20, "TRANSISI: Bagaimana jika aplikasi tidak bisa diubah? Gunakan CDC.",
         "TRANSISI: Mari bedah outbox ini komponen per komponen di kode proyek.")

# ---- slide 22: rekonsiliasi tidak membuktikan "nothing is missing" (source_count tidak dibandingkan)
replace_in_slide(B[22], "reconciliation proves nothing is missing.",
                 "reconciliation checks every extracted row is accounted for.", count_required=1)

# ---- slide 21 (CDC) transition
note_sub(B[21], "TRANSISI: Mari bandingkan kedua pendekatan, lalu lihat bagaimana batch dan streaming bisa digabung.",
         "TRANSISI: Bagaimana consumer CDC di proyek memproses envelope ini? Lihat debezium_consumer.py.")

# ---- slide 19 transition
note_sub(B[19], "TRANSISI: Event masuk ke Kafka lewat dua pendekatan integrasi.",
         "TRANSISI: Sekarang petakan empat peran ini ke file nyata di proyek.")

# ---- slide 22 transition (setelah CDC → demo streaming)
note_sub(B[22], "TRANSISI: Kita sekarang punya banyak task. Siapa yang mengatur urutannya? Orkestrasi.",
         "TRANSISI: Mari lihat demo streaming yang benar-benar dieksekusi, lalu uji pemahaman.")

# ---- slide 25 & 29: hapus jawaban knowledge check dari notes (notes ikut paket peserta)
note_sub(B[25], "PERTANYAAN PESERTA: 'Apa beda DAG dan Task?' — Jawab: DAG adalah resep/workflow lengkap; Task adalah "
                "satu langkah dalam resep. Ini salah satu pertanyaan knowledge check.",
         "PERTANYAAN KE PESERTA: 'Apa beda DAG dan Task?' — ini pertanyaan knowledge check di akhir modul; minta "
         "peserta menjawab sendiri. Jawaban: M1_Trainer_Teaching_Guide.md (trainer only).")
note_sub(B[29], "PERTANYAAN PESERTA: 'Apa beda AI-assisted development dan AI-enabled pipeline?' — Jawab: kapan AI "
                "dipakai — saat menulis kode vs saat pipeline berjalan. Ini pertanyaan knowledge check.",
         "PERTANYAAN KE PESERTA: 'Apa beda AI-assisted development dan AI-enabled pipeline?' — pertanyaan bonus "
         "knowledge check; petunjuk: perhatikan label waktu di tiap kolom. Jawaban: Trainer guide.")

# ---- slide 32: jumlah halaman Streamlit aktual (12_Application/app.py SECTIONS = 21 halaman, 8 section)
replace_in_slide(B[32], "Streamlit (12 pages), BI", "Streamlit (21 pages), BI", count_required=1)
note_sub(B[32], "konsumsi (Streamlit 12 halaman, BI)", "konsumsi (Streamlit 21 halaman dalam 8 section A–H, BI)")

# ---- slide 34: notes tanpa menyinggung isi kunci
note_sub(B[34], "CONTOH ASURANSI: Kunci latihan M1.4 tersedia untuk trainer di folder kunci/.",
         "CATATAN: Solusi referensi latihan dipegang trainer dan tidak dibagikan di slide/notes. Arahkan peserta ke "
         "hint bertahap di LAB.md M1.4.")
replace_in_slide(B[34], "Step 6: participants (about 10 min)", "Step 6: participants (M1.4 + M1.5)", count_required=1)

# ---- slide 36: notes berisi jawaban knowledge check → pindah ke Trainer guide
set_notes(B[36], notes(
    tujuan="Memastikan konsep kunci dipahami dan menjembatani ke M2.",
    pembuka="Tampilkan pertanyaan satu per satu; minta 1–2 peserta menjawab dengan kata-kata sendiri.",
    penjelasan="Pertanyaan merangkum staging, batch vs streaming, Kafka vs Debezium, aturan commit watermark, DAG vs "
               "task, dan AI-assisted vs AI-enabled. Kunci jawaban dan pembahasan ada di "
               "M1_Trainer_Teaching_Guide.md bagian Knowledge check (trainer only — tidak ikut paket peserta).",
    tanya="Untuk Q4, minta peserta menunjuk slide commit rule dan Scenario D sebagai bukti.",
    miskonsepsi="Menjawab dengan definisi hafalan tanpa contoh dari proyek. Minta selalu satu contoh nyata.",
    transisi="Sekarang kita paham cara kerja pipeline. Langkah berikutnya: bagaimana AI membantu Data Engineer "
             "menulis, mereview, dan mengoptimasi SQL yang dipakai di pipeline tersebut — itu M2.",
    durasi="3 menit"))

# ---- slide 12 notes transition
note_sub(B[12], "TRANSISI: Warehouse harus selalu diperbarui. Apakah kita salin semuanya setiap hari?",
         "TRANSISI: Grain menentukan key upsert nanti (claim_id). Warehouse harus selalu diperbarui — apakah kita "
         "salin semuanya setiap hari?")

# ---- slide 8 notes transition → data contract
note_sub(B[8], "TRANSISI: Sistem sumber dan warehouse dibuat untuk pekerjaan berbeda: OLTP vs OLAP.",
         "TRANSISI: Dari mana pipeline tahu kolom dan tipe yang benar di setiap layer? Dari data contract.")

# ---- slide 11 transition → IPO
note_sub(B[11], "TRANSISI: Baris yang sudah bersih dimodelkan menjadi star schema.",
         "TRANSISI: Mari rangkai semua langkah ini menjadi satu alur Input → Process → Output per file.")

# ---- slide 34 (hands-on) transition stays; slide 37 references notes
note_sub(B[37], "Angka proyek berasal dari folder 15_Execution_Evidence.",
         "Angka proyek berasal dari folder 15_Execution_Evidence dan query read-only (13 Desember 2026). Kode yang "
         "dikutip: msig_de/etl.py, warehouse.py, contracts.py, db.py, config.yaml, "
         "04_Data_Engineering_Fundamentals/streaming/*.")

# ============================================================================================ NEW slides
SRC_ETL = "msig_de/etl.py · extract()"

# ---- N: data contract ------------------------------------------------------------------------------
s = new("contract", "Data contract: the agreed shape of every source table", "B. DATA PIPELINE LIFECYCLE",
        "msig_de/contracts.py (TABLES, column_names, column_types); msig_de/schema_validation.py; msig_de/etl.py::_cast",
        chips=["VS CODE"])
add_code(s, X0, 1.3, CONTENT_W, 2.75, '''"claims": {
  "description": "Claims submitted via the claims intake feed (no FK ...).",
  "pk": ["claim_id"], "business_key": ["claim_number"], "fks": {},
  "columns": [
    ("claim_id", "INTEGER", False, I, "Surrogate key"),
    ("claimed_amount", "NUMERIC(18,2)", True, C, "Amount claimed (IDR)"),
    ("updated_at", "TIMESTAMPTZ", False, I,
     "Last modification time (watermark column)"),''',
         header="msig_de/contracts.py · TABLES['claims'] (excerpt, re-indented)", highlight=[3, 7, 8], size=16)
cards = [("Defines", "columns, types, nullability, PK + business key, sensitivity label", "navy"),
         ("Schema check", "`schema_validation` task: missing column → CRITICAL, run stops; extra column → WARNING", "red"),
         ("Typed load", "`transform` casts raw TEXT with `column_types()`; failed casts are counted", "teal"),
         ("Reused by", "DDL, data dictionary, PII classification, AI metadata allowlist", "purple")]
for i, (t, b, col) in enumerate(cards):
    add_card(s, X0 + i * 3.06, 4.2, 2.92, 2.35, t, b, accent=col, body_size=18, title_size=18)
set_notes(s, notes(
    tujuan="Peserta tahu apa itu data contract dan di mana pipeline memakainya.",
    pembuka="Tanya: 'Kalau tim aplikasi klaim mengganti nama kolom claimed_amount, kapan kita tahu?' Data contract "
            "membuat jawabannya: di task schema_validation, sebelum data masuk staging.",
    penjelasan="Data contract = deskripsi tabel yang disepakati: kolom, tipe, nullable, primary key, business key, "
               "dan label sensitivitas. Di proyek kontrak ini adalah dict Python TABLES di msig_de/contracts.py "
               "(single source of truth). Satu kontrak dipakai berkali-kali: DDL source dibuat dari sini, task "
               "schema_validation (schema_validation.validate_dataframe) membandingkan file landing dengan kontrak — "
               "kolom hilang = CRITICAL dan run berhenti, kolom tambahan = WARNING; transform memakai column_types() "
               "untuk casting TEXT → tipe; data dictionary, klasifikasi PII, dan allowlist metadata AI (M2) juga "
               "dibaca dari sini.",
    kode="Baris 3: pk claim_id dipakai sebagai kolom kedua watermark dan key upsert. Baris 7: updated_at diberi "
         "deskripsi 'watermark column' — kontrak juga mendokumentasikan kolom mana yang dipakai incremental.",
    contoh="Dataset V3 sengaja punya schema drift; step03 menolak memuatnya ke V1 (exit code 2, SCHEMA_DRIFT).",
    tanya="Mengapa kontrak ditulis sekali di kode, bukan disalin di tiap script?",
    miskonsepsi="'Data contract = dokumen Word.' Di proyek kontrak bisa dieksekusi: dipakai untuk validasi otomatis.",
    transisi="Selain kontrak, kode juga membaca konfigurasi dan terhubung ke database. Mari lihat keduanya.",
    durasi="1,5 menit"))

# ---- N: config + SQLAlchemy -------------------------------------------------------------------------
s = new("config", "Config and SQLAlchemy: YAML settings, role-based access",
        "B. DATA PIPELINE LIFECYCLE",
        "00_Project_Configuration/config.yaml (pipeline); msig_de/config.py (CFG); msig_de/db.py (get_engine, role_session)",
        chips=["VS CODE"])
para(s, X0, 1.3, 5.95, 1.15, ["**Configuration:** settings that change without code changes (`config.yaml` → `CFG`). Secrets: only `.env`."], size=18, fill="lt_amber", rounded=True)
para(s, 6.75, 1.3, 5.95, 1.15, ["**SQLAlchemy:** Python library: connection pool (`Engine`) + SQL with bind parameters (`:upper`)."], size=18, fill="lt_blue",
     rounded=True)
add_code(s, X0, 2.55, CONTENT_W, 1.75, '''pipeline:
  watermark_strategy: composite   # composite (updated_at, pk) | overlap
  overlap_minutes: 10             # used when strategy == overlap (with dedup)
  safety_lag_seconds: 5           # upper bound = now() - lag (avoid in-flight txns)''',
         header="00_Project_Configuration/config.yaml · lines 28–31 (comment spacing reduced)", size=16, highlight=[2, 4])
add_code(s, X0, 4.4, CONTENT_W, 1.7, '''    if role not in ALLOWED_ROLES:
        raise ValueError(f"Role {role} is not an approved application role")
    with get_engine(db_name).begin() as conn:
        conn.execute(text(f"SET LOCAL ROLE {role}"))''',
         header="msig_de/db.py · role_session() — lines 92–95", size=16, highlight=[4])
add_callout(s, "Every task opens a transaction under a least-privilege role (e.g. extract = msig_staging_processor).",
            y=6.15, h=0.45, size=16)
set_notes(s, notes(
    tujuan="Peserta membedakan configuration, secret, dan koneksi database, serta mengenal SQLAlchemy.",
    pembuka="'Di mana angka 5 detik safety lag ditulis?' Bukan di etl.py, tetapi di config.yaml.",
    penjelasan="config.yaml berisi pengaturan non-rahasia: strategi watermark (composite), overlap_minutes (10, "
               "hanya untuk strategi overlap), safety_lag_seconds (5). msig_de/config.py memuatnya sekali menjadi "
               "dict CFG. Rahasia (password database, API key) hanya ada di .env dan tidak pernah di-log. SQLAlchemy "
               "adalah library Python untuk koneksi database: get_engine() membuat Engine (pool koneksi, "
               "statement_timeout dari config, hide_parameters agar nilai PII tidak muncul di error). role_session() "
               "membuka transaksi lalu SET LOCAL ROLE ke role least-privilege; role berlaku sampai transaksi selesai.",
    kode="Baca config dulu: dua baris yang disorot dipakai di slide watermark (strategi dan safety lag). Lalu "
         "db.py: role harus ada di ALLOWED_ROLES; .begin() = commit otomatis bila sukses, rollback bila error; "
         "SET LOCAL ROLE membuat task hanya punya hak role tersebut.",
    tanya="Apa risikonya bila safety_lag_seconds ditulis langsung (hardcode) di beberapa file?",
    miskonsepsi="'Schema terpisah sudah aman.' Hak akses ditegakkan oleh role (GRANT), bukan oleh nama schema.",
    transisi="Kembali ke konsep: sistem operasional vs analitik, lalu ETL vs ELT.",
    durasi="1,5 menit"))

# ---- N: IPO batch run --------------------------------------------------------------------------------
s = new("ipo_batch", "One batch run: input → process → output, file by file", "B. DATA PIPELINE LIFECYCLE",
        "msig_de/pipeline.py (MAIN_TASKS); msig_de/etl.py; msig_de/quality.py; msig_de/warehouse.py",
        chips=["VS CODE"])
r1 = add_flow(s, [("database", "source.*", "11 tables"), ("script", "extract()", "etl.py"),
                  ("file", "landing", "Parquet"), ("script", "load_raw()", "etl.py"),
                  ("database", "staging.raw_*", "all TEXT")], y=1.35, h=1.05, gap=0.42, size=16, sub_size=16)
r2 = add_flow(s, [("script", "transform()", "etl.py"), ("database", "staging.stg_*", "typed"),
                  ("script", "quality_gate", "quality.py"), ("script", "publish()", "warehouse.py"),
                  ("database", "warehouse.*", "dims, facts")], y=2.85, h=1.05, gap=0.42, size=16, sub_size=16)
r3 = add_flow(s, [("script", "reconcile()", "warehouse.py"),
                  ("database", "monitoring", "reconciliation"),
                  ("script", "commit_watermark", "warehouse.py"),
                  ("database", "monitoring", "watermarks")], y=4.35, h=1.05, gap=0.5, size=16, sub_size=16)
for a_, b_ in ((r1[-1], r2[0]), (r2[-1], r3[0])):
    ax, ay, aw, ah = (Emu(v).inches for v in (a_.left, a_.top, a_.width, a_.height))
    bx, by, bw, bh = (Emu(v).inches for v in (b_.left, b_.top, b_.width, b_.height))
    elbow(s, ax + aw / 2, ay + ah, bx + bw / 2, by, ay + ah + 0.22)
add_text(s, X0, 5.55, CONTENT_W, 0.5, "**Run by:** CLI `step04`/`step05` or DAG `msig_02_incremental_watermark`", size=18, color="ink")
add_legend(s, ["database", "script", "file"], y=6.2)
set_notes(s, notes(
    tujuan="Peserta bisa menunjuk file dan function yang bertanggung jawab di setiap tahap batch run.",
    pembuka="'Kalau angka di warehouse salah, file mana yang Anda buka pertama?' Diagram ini adalah peta jawabannya.",
    penjelasan="Baris 1: extract() membaca source.* dengan watermark dan menulis landing Parquet per run "
               "(13_Infrastructure/runtime/runs/<run_id>/landing), load_raw() memuatnya ke staging.raw_* (semua "
               "TEXT). Baris 2: transform() melakukan casting, cleansing, dedup PK ke staging.stg_*, quality gate "
               "memutuskan PASS/FAIL (M3), publish() melakukan upsert ke warehouse dalam satu transaksi. Baris 3: "
               "reconcile() mencocokkan staging vs warehouse dan menulis monitoring.reconciliation, lalu "
               "commit_watermark() memindahkan watermark usulan ke monitoring.watermarks. config.yaml memberi "
               "parameter (strategi watermark, safety lag). Yang menjalankan: CLI step04/step05 atau Airflow DAG; "
               "keduanya memanggil function yang sama di msig_de/pipeline.py.",
    contoh="Di Streamlit → D. End-to-End Pipeline Execution → Step 5–13 per Run ID, setiap kotak ini terlihat per run.",
    tanya="Tahap mana yang menyimpan data 'apa adanya' sehingga bisa diproses ulang tanpa meminta ulang ke sumber?",
    miskonsepsi="'Airflow memindahkan data.' Airflow hanya memanggil task; data dipindahkan oleh function Python/SQL.",
    transisi="Data yang sudah bersih dimodelkan menjadi star schema. Apa arti satu baris fakta?",
    durasi="2 menit"))

# ---- N: watermark basics ---------------------------------------------------------------------------
s = new("wm_basics", "Watermark: remember where the last good run stopped",
        "C. FULL LOAD, INCREMENTAL LOAD, WATERMARK", "Illustrative example; storage: monitoring.watermarks "
        "(03_Database_Setup/sql/05_monitoring_tables.sql)", chips=["ILLUSTRATIVE EXAMPLE"])
para(s, X0, 1.3, 5.2, 2.3, ["A **watermark** is a bookmark in the **data**:",
                            "the last change that was processed successfully.",
                            "Next run reads only what comes after it."], size=20, fill="lt_blue", rounded=True)
para(s, X0, 3.75, 5.2, 2.0, ["It is **not** the time the job ran.",
                             "It is saved per table in `monitoring.watermarks`."], size=20, fill="lt_amber",
     rounded=True)
add_table(s, 6.1, 1.3, 6.6, [["claim_id", "updated_at", "Run 1", "Run 2"],
                             ["101", "08:00:00", "read", "—"], ["102", "09:15:00", "read", "—"],
                             ["103", "09:59:30", "read ← watermark", "—"], ["104", "10:20:00", "not yet", "read"],
                             ["105", "10:45:00", "not yet", "read"]],
          col_w=[1.3, 1.6, 2.3, 1.4], size=18, row_h=0.5, highlight_rows=[3])
add_code(s, 6.1, 4.55, 6.6, 1.15, "SELECT ... FROM source.claims\nWHERE updated_at > '09:59:30'",
         header="Run 2, naive version", size=16)
add_callout(s, "Run 2 reads only 104 and 105 — fast. But what if several rows share 09:59:30?", y=5.95, h=0.55,
            size=18)
set_notes(s, notes(
    tujuan="Peserta memahami watermark sebagai bookmark posisi data, sebelum masuk ke jebakannya.",
    pembuka="Analogi: pembatas buku. Besok Anda lanjut membaca dari halaman setelah pembatas, bukan dari jam "
            "terakhir Anda membaca.",
    penjelasan="Tabel ilustratif: run 1 membaca klaim 101–103; baris terakhir (103, 09:59:30) menjadi watermark. Run "
               "2 hanya meminta baris setelah 09:59:30, sehingga hanya 104 dan 105 diproses. Di proyek watermark "
               "disimpan per tabel di monitoring.watermarks sebagai pasangan (last_updated_at, last_pk). Query naif di "
               "kanan bawah memakai timestamp saja — itulah yang akan kita perbaiki.",
    contoh="Angka nyata dari proyek ada di slide berikutnya; slide ini sengaja memakai data kecil buatan.",
    tanya="Kalau watermark adalah 'jam job terakhir berjalan', apa yang terjadi pada baris yang dibuat saat job "
          "sedang berjalan?",
    miskonsepsi="'Watermark = waktu eksekusi job.' Salah — watermark adalah posisi DATA terakhir yang terverifikasi.",
    transisi="Masalah pertama: banyak baris dengan updated_at yang sama persis (ties).",
    durasi="1 menit"))

# ---- N: ties (illustrative) ------------------------------------------------------------------------
s = new("wm_ties", "Ties: a timestamp-only watermark silently loses rows",
        "C. FULL LOAD, INCREMENTAL LOAD, WATERMARK",
        "Illustrative example; logic as in msig_de/etl.py docstring (failure mode 1: ties)",
        chips=["ILLUSTRATIVE EXAMPLE"])
para(s, X0, 1.3, CONTENT_W, 0.75, ["A **watermark** = the last change a successful run read. Five claims "
     "share one second; run 1 stopped after claim 102."], size=18)
add_table(s, X0, 2.1, CONTENT_W, [["claim_id", "updated_at", "Run 1", "Run 2: updated_at > 10:00:00",
                                   "Run 2: (updated_at, claim_id) > (10:00:00, 102)"],
                                  ["101", "10:00:00", "read", "—", "—"],
                                  ["102", "10:00:00", "read ← watermark", "—", "—"],
                                  ["103", "10:00:00", "not yet", "**LOST**", "read"],
                                  ["104", "10:00:00", "not yet", "**LOST**", "read"],
                                  ["105", "10:01:00", "not yet", "read", "read"]],
          col_w=[1.35, 1.55, 2.2, 3.1, 3.9], size=17, row_h=0.5, highlight_rows=[3, 4], highlight_fill="lt_red")
para(s, X0, 5.35, 5.9, 1.2, ["`>` skips 103–104 forever.", "`>=` re-reads 101–102: duplicates."], size=18,
     fill="lt_red", rounded=True)
para(s, 6.75, 5.35, 5.95, 1.2, ["**Row-value comparison** `(a, b) > (x, y)`:",
                                "a > x, **or** a = x **and** b > y."], size=18, fill="lt_green", rounded=True)
set_notes(s, notes(
    tujuan="Peserta melihat dengan contoh kecil mengapa timestamp saja tidak cukup.",
    pembuka="Tunjuk kolom keempat: dua baris hilang, dan tidak ada error sama sekali. Itulah yang membuatnya berbahaya.",
    penjelasan="Lima klaim punya updated_at yang sama. Run 1 berhenti setelah klaim 102 (misalnya karena 103–104 baru "
               "commit sesaat kemudian, atau batch dibaca per halaman). Query timestamp-only 'updated_at > 10:00:00' "
               "melewati semua baris 10:00:00 — 103 dan 104 hilang selamanya. Mengganti ke '>=' membaca ulang 101–102 "
               "(duplikat). Composite watermark menyimpan pasangan (updated_at, pk): baris dengan timestamp sama "
               "tetapi pk lebih besar tetap terambil, yang sudah diambil tidak terambil lagi. PostgreSQL mendukung "
               "row-value comparison: (a, b) > (x, y) artinya a > x, atau a = x dan b > y.",
    contoh="Batch job malam di sistem klaim sering meng-update ratusan baris pada detik yang sama.",
    tanya="Mengapa '>=' juga salah, walaupun tidak ada baris yang hilang?",
    miskonsepsi="'Ties jarang terjadi, abaikan saja.' Slide berikut menunjukkan ties nyata di data proyek.",
    transisi="Bagaimana etl.py menuliskannya, dan seberapa sering ties terjadi di data kita?",
    durasi="2 menit"))

# ---- N: composite in etl.py ------------------------------------------------------------------------
s = new("wm_code", "Composite watermark in etl.py: (updated_at, pk)", "C. FULL LOAD, INCREMENTAL LOAD, WATERMARK",
        "msig_de/etl.py lines 79–95; read-only SQL on source.claims (13 Dec 2026); 17_Praktikum/cek.py (cek_m1)",
        chips=["VS CODE", "ACTUAL EVIDENCE"])
add_code(s, X0, 1.3, CONTENT_W, 3.6, '''wm_ts, wm_pk = get_watermark(conn, t)
if mode == "FULL" or wm_ts is None:
    where = "updated_at <= :upper"
elif strategy == "overlap":
    ...  # alternative strategy, see slide "Late data, overlap re-read ..."
else:
    where = f"(updated_at, {pk}) > (:wm_ts, :wm_pk) AND updated_at <= :upper"
df = pd.read_sql(text(f"SELECT ... WHERE {where} ORDER BY updated_at, {pk}"), ...)
if len(df):
    last = df.iloc[-1]
    new_ts, new_pk = last["updated_at"], int(last[pk])''',
         header="msig_de/etl.py · extract() — lines 79–95 (excerpt; '...' = omitted)", highlight=[7, 8, 11],
         size=16)
para(s, X0, 5.05, 6.3, 1.5, ["① `get_watermark` = committed pair from `monitoring.watermarks`",
                             "② tie rows with a larger pk are still read",
                             "③ sorted → last row = proposed new watermark"], size=18, fill="lt_teal", rounded=True)
para(s, 7.05, 5.05, 5.65, 1.5, ["**Ties are real:** 310 claims share 152 `updated_at` values (max 8).",
                                "`cek.py M1` tests M1.4 on a tie."], size=18, fill="lt_green", rounded=True)
set_notes(s, notes(
    tujuan="Peserta bisa membaca implementasi composite watermark di extract() dan menghubungkannya dengan latihan M1.4.",
    pembuka="Ini kode yang benar-benar berjalan setiap incremental run. Kita baca dari atas ke bawah.",
    penjelasan="extract() dipanggil task incremental_extract (msig_de/pipeline.py) dengan role msig_staging_processor. "
               "Untuk setiap tabel di config pipeline.incremental_tables: ambil watermark COMMITTED; bila mode FULL atau "
               "belum ada watermark → baca semua s.d. :upper; bila strategi overlap → baca ulang jendela (dibahas "
               "nanti); default composite → (updated_at, pk) > (:wm_ts, :wm_pk) AND updated_at <= :upper. Hasil "
               "diurutkan (updated_at, pk), ditulis ke landing Parquet sebagai teks, dan baris terakhir diusulkan "
               "sebagai watermark baru di monitoring.watermark_pending — BELUM di-commit.",
    kode="Baris 7 (sorot): kondisi composite + batas atas dalam satu WHERE. Baris 8: ORDER BY kolom yang sama dengan "
         "watermark — tanpa ini 'baris terakhir' tidak bermakna. Baris 11: pasangan baru (new_ts, new_pk). Baris 8 "
         "aslinya lebih panjang (conn, params=params) dan dipotong dengan '...'.",
    contoh="Bukti read-only 13 Desember 2026 (SELECT updated_at, count(*) FROM source.claims GROUP BY 1 HAVING "
           "count(*) > 1): 152 nilai updated_at dipakai bersama oleh 310 klaim; kelompok terbesar 8 klaim pada "
           "2026-06-30 16:59:00 UTC (23:59 WIB). cek.py M1 sengaja memilih watermark di tengah kelompok ties seperti "
           "ini untuk menguji query latihan M1.4.",
    tanya="Kalau ORDER BY hanya updated_at, mengapa watermark baru bisa salah?",
    miskonsepsi="'Composite watermark menyelesaikan semua masalah incremental.' Ia hanya menyelesaikan ties; late "
                "commit dan clock skew butuh kontrol lain.",
    transisi="Apa arti :upper? Itu batas atas dengan safety lag.",
    durasi="2 menit"))

# ---- N: safety lag timeline ------------------------------------------------------------------------
s = new("wm_lag", "Safety lag: stop a few seconds before now()", "C. FULL LOAD, INCREMENTAL LOAD, WATERMARK",
        "Illustrative timeline; msig_de/etl.py lines 72–74; 00_Project_Configuration/config.yaml (safety_lag_seconds: 5)",
        chips=["ILLUSTRATIVE EXAMPLE"])
ax0, ax1, ay = 0.9, 12.4, 2.75
add_text(s, X0, 1.35, CONTENT_W, 0.45, "Example: the run starts when the database clock shows 10:00:08.", size=18)
add_text(s, 1.6, ay - 0.42, 7.6, 0.42, "extracted in this run: (W0, upper]", size=16, bold=True, color="white",
         fill="green", align="c", anchor="m")
add_text(s, 9.2, ay - 0.42, 2.3, 0.42, "next run", size=16, bold=True, color="white", fill="amber", align="c",
         anchor="m")
add_arrow(s, ax0, ay, ax1, ay, color="ink", width=2.5)
for xx, lab, sub in ((1.6, "W0", "committed\nwatermark"), (9.2, "upper", "= now() − 5 s\n10:00:03"),
                     (11.5, "now()", "DB clock\n10:00:08")):
    add_arrow(s, xx, ay + 0.35, xx, ay, color="ink", width=2)
    add_text(s, xx - 1.0, ay + 0.38, 2.0, 0.35, lab, size=18, bold=True, align="c")
    add_text(s, xx - 1.15, ay + 0.72, 2.3, 0.7, sub, size=16, color="grey", align="c")
for xx in (3.0, 4.6, 6.1, 7.9):
    add_node(s, xx - 0.13, ay - 0.13 + 0.0, 0.26, 0.26, "database", "", size=6)
add_node(s, 10.2, ay - 0.13, 0.26, 0.26, "script", "", size=6)
add_text(s, 10.0, ay - 1.0, 1.6, 0.5, "changed 2 s ago", size=16, color="amber", align="c")
para(s, X0, 4.3, 5.95, 1.1, ["**Covered:** commits within 5 s of their `updated_at`."], size=18,
     fill="lt_green", rounded=True)
para(s, 6.75, 4.3, 5.95, 1.1, ["**Not covered:** later commits with an older `updated_at`."], size=18,
     fill="lt_red", rounded=True)
add_code(s, X0, 5.55, CONTENT_W, 0.95, "upper = now() - make_interval(secs => :s)  -- s = safety_lag_seconds: 5",
         header="msig_de/etl.py lines 72–74 · 00_Project_Configuration/config.yaml line 31", size=16)
set_notes(s, notes(
    tujuan="Peserta memahami mengapa extract berhenti beberapa detik sebelum 'sekarang' dan apa batasnya.",
    pembuka="Bayangkan transaksi yang sudah menulis updated_at = 10:00:06 tetapi belum commit saat kita membaca. "
            "Kita tidak melihatnya — kalau watermark melompat melewatinya, baris itu hilang.",
    penjelasan="Timeline ilustratif: run mulai saat now() database = 10:00:08. upper = now() − 5 detik = 10:00:03. "
               "Baris di (W0, upper] diambil (hijau). Baris yang berubah dalam 5 detik terakhir (kuning) ditunda ke "
               "run berikutnya — tidak hilang, karena updated_at-nya lebih besar dari watermark baru. Transaksi "
               "pendek yang commit dalam 5 detik sudah terlihat saat batas atas tercapai. Batasnya: transaksi yang "
               "commit jauh lebih lambat dari 5 detik dengan updated_at lama tetap bisa tertinggal di belakang "
               "watermark (late-arriving data).",
    contoh="Feed rumah sakit mengirim batch yang tertunda 48 jam dengan updated_at asli — safety lag 5 detik tidak "
           "menolong; perlu overlap re-read atau CDC.",
    tanya="Kalau safety lag dinaikkan menjadi 1 jam, apa untung dan ruginya?",
    miskonsepsi="'Safety lag = jaminan tidak ada data terlambat.' Hanya mengurangi risiko untuk transaksi pendek.",
    transisi="Bagaimana upper dihitung di kode? Satu baris SQL dan satu nilai config.",
    durasi="1,5 menit"))

# ---- N: upper bound code ---------------------------------------------------------------------------
s = new("wm_upper", "Upper bound in code: one database clock, one config value",
        "C. FULL LOAD, INCREMENTAL LOAD, WATERMARK",
        "msig_de/etl.py lines 72–74, 87, 100–104; 00_Project_Configuration/config.yaml line 31",
        chips=["VS CODE"])
add_code(s, X0, 1.3, CONTENT_W, 1.35, '''with role_session("msig_staging_processor") as conn:
    upper = conn.execute(text("SELECT now() - make_interval(secs => :s)"),
                         {"s": CFG["pipeline"]["safety_lag_seconds"]}).scalar()''',
         header=SRC_ETL + " — lines 72–74", highlight=[2, 3], size=16)
add_code(s, X0, 2.8, CONTENT_W, 0.85, "  safety_lag_seconds: 5    # upper bound = now() - lag (avoid in-flight txns)",
         header="00_Project_Configuration/config.yaml · line 31", size=16)
para(s, X0, 3.85, CONTENT_W, 2.7, [
    "`now()` is computed by **PostgreSQL**: one clock for all 11 tables of the run, not the laptop clock.",
    "`safety_lag_seconds` comes from config: change the policy without changing code.",
    "`upper` caps every table: `... AND updated_at <= :upper`; it is stored in `monitoring.watermark_pending.upper_bound`.",
    "Rows newer than `upper` are picked up by the next run — they lie after the new watermark.",
    "Limitation: commits later than the lag with an older timestamp can still be missed."], size=18, bullets=True)
set_notes(s, notes(
    tujuan="Peserta bisa menjelaskan asal setiap komponen batas atas dan batasnya.",
    pembuka="Tiga baris kode, lima hal yang perlu dipahami.",
    penjelasan="upper dihitung sekali per run di dalam transaksi role_session('msig_staging_processor'). now() berasal "
               "dari database (di PostgreSQL now() = waktu mulai transaksi), jadi semua tabel dibatasi titik waktu "
               "yang sama → snapshot konsisten antar tabel. safety_lag_seconds = 5 dibaca dari config. upper dipakai "
               "di WHERE setiap tabel dan disimpan di kolom upper_bound tabel monitoring.watermark_pending untuk audit. "
               "Baris yang lebih baru dari upper diambil run berikutnya. Batas: safety lag tidak menjamin semua "
               "late-arriving data tertangkap.",
    kode="Baris 1: transaksi + role. Baris 2: SQL now() − interval. Baris 3: nilai lag dari CFG (config.yaml) "
         "sebagai bind parameter :s — bukan string yang digabung.",
    contoh="Di Streamlit → D. End-to-End Pipeline Execution → Step 5–13 per Run ID, buka langkah incremental_extract "
           "untuk melihat upper_bound dan rows_extracted per tabel.",
    tanya="Mengapa memakai jam database, bukan datetime.now() di Python?",
    miskonsepsi="'upper = waktu run selesai.' upper dihitung di awal extract dan sengaja mundur 5 detik.",
    transisi="Masalah yang tersisa: data yang benar-benar terlambat dan jam yang tidak sinkron.",
    durasi="1,5 menit"))

# ---- N: late data / overlap / clock skew -----------------------------------------------------------
s = new("wm_late", "Late data, overlap re-read and clock skew", "C. FULL LOAD, INCREMENTAL LOAD, WATERMARK",
        "msig_de/etl.py docstring + line 84; 00_Project_Configuration/config.yaml (watermark_strategy, overlap_minutes)",
        chips=["VS CODE"])
add_card(s, X0, 1.3, 3.9, 4.45, "Late-arriving data",
         ["Row arrives with an `updated_at` **older** than the watermark.", "Composite + lag cannot see it."], accent="red", body_size=18)
add_card(s, 4.7, 1.3, 3.9, 4.45, "Overlap re-read",
         ["Strategy `overlap`: re-read the last `overlap_minutes: 10`.", "Dedup + upsert make it harmless. "
          "Default: `composite`."], accent="amber", body_size=18)
add_card(s, 8.8, 1.3, 3.9, 4.45, "Clock skew",
         ["Server clocks disagree on `updated_at`.", "Mitigate: one DB clock, overlap, or CDC."], accent="purple", body_size=18)
add_callout(s, "No timestamp watermark is perfect; CDC reads the transaction log instead.", y=5.95,
            h=0.55, size=18)
set_notes(s, notes(
    tujuan="Peserta mengenal tiga sumber kehilangan data yang tidak diselesaikan composite watermark, dan pilihan "
           "mitigasinya.",
    pembuka="Docstring etl.py sendiri mencatat tiga failure mode: ties, late commits, clock skew. Ties sudah selesai; "
            "sekarang dua sisanya.",
    penjelasan="Late-arriving data: baris dengan updated_at lebih tua dari watermark (transaksi panjang, feed "
               "tertunda) tidak akan pernah terbaca oleh (updated_at, pk) > watermark. Overlap re-read: strategi "
               "alternatif di kode (config pipeline.watermark_strategy: overlap) membaca ulang jendela "
               "updated_at > :wm_ts − overlap_minutes (10 menit). Baris yang terbaca ulang tidak menimbulkan dobel "
               "karena transform menyisakan versi terakhir per PK dan publish memakai upsert idempoten — biayanya "
               "membaca ulang setiap run. Default proyek tetap composite. Clock skew: bila beberapa server aplikasi "
               "menulis updated_at dengan jam berbeda beberapa detik, server berjam cepat bisa mendorong watermark "
               "melewati baris dari server berjam lambat. Proyek tidak menyelesaikan clock skew secara penuh "
               "(dicatat sebagai keterbatasan di docstring etl.py); mitigasi umum: timestamp dibuat database (satu "
               "jam), overlap window, atau CDC yang membaca urutan WAL.",
    contoh="Feed klaim dari TPA tertunda 48 jam → overlap 10 menit pun tidak cukup; pilih CDC atau rekonsiliasi "
           "terhadap sumber per periode.",
    tanya="Untuk feed yang sering terlambat beberapa menit, strategi mana yang Anda pilih dan mengapa?",
    miskonsepsi="'Rekonsiliasi akan menangkap baris yang terlewat saat extract.' Rekonsiliasi di proyek "
                "membandingkan staging vs warehouse, bukan sumber vs warehouse (lihat slide rekonsiliasi).",
    transisi="Setelah extract, kapan watermark baru boleh disimpan? Hanya setelah sukses.",
    durasi="2 menit"))

# ---- N: commit_watermark code ----------------------------------------------------------------------
s = new("wm_commit_code", "commit_watermark(): no success, no new watermark",
        "C. FULL LOAD, INCREMENTAL LOAD, WATERMARK",
        "msig_de/warehouse.py::commit_watermark lines 264–279; 15_Execution_Evidence/11_scenarios/scenario_D.json",
        chips=["VS CODE", "ACTUAL EVIDENCE"])
add_code(s, X0, 1.3, CONTENT_W, 3.2, '''ok = conn.execute(text("""
    SELECT count(DISTINCT task_id) FROM monitoring.task_runs
    WHERE run_id = :r AND status = 'SUCCESS'
      AND task_id IN ('warehouse_publish', 'reconciliation')"""), ...).scalar()
if ok != 2:
    raise RuntimeError("Refusing to commit watermark: publish and reconciliation ...")
# INSERT INTO monitoring.watermarks ... SELECT ... FROM monitoring.watermark_pending
WHERE (EXCLUDED.last_updated_at, EXCLUDED.last_pk)
   >= (monitoring.watermarks.last_updated_at, monitoring.watermarks.last_pk)''',
         header="msig_de/warehouse.py · commit_watermark() (excerpt; SQL re-wrapped)", highlight=[5, 6, 8, 9],
         size=16)
f = add_flow(s, [("database", "watermark_pending", "from extract()"),
                 ("script", "commit_watermark()", "2 tasks SUCCESS?"),
                 ("database", "monitoring.watermarks", "never backwards")], y=4.65, h=1.1, gap=0.6,
             size=16, sub_size=16)
add_callout(s, "Scenario D: publish failed → watermark stayed 2026-07-29 19:51; rerun → 2026-07-30 19:54.",
            y=5.95, h=0.55, size=18, fill="green")
set_notes(s, notes(
    tujuan="Peserta melihat bahwa aturan 'commit hanya setelah sukses' ditegakkan oleh kode, bukan oleh disiplin "
           "operator.",
    pembuka="'Siapa yang menjamin watermark tidak maju setelah publish gagal?' Bukan Airflow — function ini sendiri.",
    penjelasan="commit_watermark() menghitung di monitoring.task_runs apakah warehouse_publish DAN reconciliation "
               "berstatus SUCCESS untuk run ini. Bila tidak dua-duanya → RuntimeError, watermark tetap. Bila lolos, "
               "watermark usulan dari monitoring.watermark_pending di-upsert ke monitoring.watermarks, dengan syarat "
               "pasangan baru tidak lebih kecil dari yang lama (watermark tidak pernah mundur). Task commit_watermark "
               "juga ada di daftar NO_RETRY. Scenario D membuktikannya: publish dipaksa gagal → run FAILED → "
               "watermark klaim tetap 2026-07-29 19:51:38+07 → safe rerun SUCCESS → watermark maju ke 2026-07-30 "
               "19:54:16+07.",
    kode="Baris 1–4: query guard (SQL dibungkus ulang agar muat; isinya sama). Baris 5–6: tolak bila hasil ≠ 2. Baris "
         "7: komentar ringkasan INSERT … SELECT (dihilangkan). Baris 8–9: syarat ON CONFLICT — row-value comparison "
         "lagi, kali ini untuk mencegah mundur.",
    tanya="Mengapa guard memeriksa reconciliation juga, bukan hanya warehouse_publish?",
    miskonsepsi="'Kalau run gagal, kita perlu menghapus data setengah jadi.' Publish berjalan dalam satu transaksi; "
                "data parsial tidak pernah terlihat, dan rerun cukup mengulang dari watermark lama.",
    transisi="Rerun mengulang batch yang sama. Mengapa tidak menimbulkan dobel? Idempotency.",
    durasi="1,5 menit"))

# ---- N: idempotency concept ------------------------------------------------------------------------
s = new("idem", "Idempotency: running twice must give the same warehouse", "C. FULL LOAD, INCREMENTAL LOAD, WATERMARK",
        "Illustrative example; grain of fact_claim = one row per claim_id (01_Architecture/star_schema.md)",
        chips=["ILLUSTRATIVE EXAMPLE"])
para(s, X0, 1.3, CONTENT_W, 0.9, "Retries, reruns and at-least-once delivery mean the **same batch will be "
     "processed more than once**. The result must not change.", size=19)
add_table(s, X0, 2.3, CONTENT_W, [["Batch input (claim 501)", "Plain INSERT", "UPSERT on claim_id + version guard"],
                                  ["Run A: SUBMITTED, updated 09:00", "1 row", "1 row · SUBMITTED"],
                                  ["Run A again (retry)", "2 rows ✗ duplicate", "1 row · unchanged"],
                                  ["Run B: APPROVED, updated 11:00", "3 rows ✗", "1 row · APPROVED"],
                                  ["Late copy: SUBMITTED, updated 09:00", "4 rows ✗", "1 row · APPROVED kept"]],
          col_w=[4.2, 3.3, 4.6], size=18, row_h=0.55, highlight_rows=[2, 4])
add_callout(s, "The grain decides the key: fact_claim = one row per claim_id → an update replaces, never adds.",
            y=5.6, h=0.7, size=18)
set_notes(s, notes(
    tujuan="Peserta memahami idempotency dengan contoh, sebelum melihat SQL upsert.",
    pembuka="Tanya: 'Airflow me-retry task publish. Berapa kali klaim 501 muncul di laporan?'",
    penjelasan="Idempotent = dijalankan berulang menghasilkan state akhir yang sama. Contoh ilustratif: INSERT biasa "
               "menambah baris setiap kali (dobel). UPSERT pada claim_id menyisipkan bila belum ada, memperbarui bila "
               "sudah ada — dan guard versi (source_updated_at) menolak salinan lama yang datang terlambat sehingga "
               "status APPROVED tidak tertimpa SUBMITTED. Grain fact_claim = satu baris per klaim; karena itu update "
               "status tidak menambah baris.",
    contoh="Ini juga yang membuat strategi overlap aman: baris yang dibaca ulang hanya di-upsert ulang.",
    tanya="Apa yang terjadi pada laporan klaim bulanan bila publish tidak idempoten dan Airflow me-retry 3 kali?",
    miskonsepsi="'Idempotent = exactly-once delivery.' Idempotency adalah sifat penulisan (sink); pesan boleh datang "
                "lebih dari sekali, hasilnya tetap sekali.",
    transisi="Lihat SQL upsert yang sebenarnya di warehouse.py dan buktinya.",
    durasi="1,5 menit"))

# ---- N: upsert code + evidence ---------------------------------------------------------------------
s = new("upsert", "Upsert: insert new, update newer, ignore older",
        "C. FULL LOAD, INCREMENTAL LOAD, WATERMARK",
        "msig_de/warehouse.py UPSERTS['fact_claim'] lines 117–140; etl.py load_raw/transform; "
        "15_Execution_Evidence/04_fundamentals/incremental_inc_20261202T064050_d2dacd.json",
        chips=["VS CODE", "ACTUAL EVIDENCE"])
add_code(s, X0, 1.3, CONTENT_W, 2.6, '''INSERT INTO warehouse.fact_claim (claim_id, ..., source_updated_at, loaded_run_id)
SELECT s.claim_id, ..., s.updated_at, :r
FROM staging.stg_claims s JOIN warehouse.dim_policy dp ON dp.policy_id = s.policy_id
WHERE s._run_id = :r AND s._dq_status IN ('VALID','WARNING') AND NOT s._is_duplicate
ON CONFLICT (claim_id) DO UPDATE SET claim_status = EXCLUDED.claim_status, ...
WHERE EXCLUDED.source_updated_at >= warehouse.fact_claim.source_updated_at''',
         header="msig_de/warehouse.py · UPSERTS['fact_claim'] (excerpt; '...' = omitted)", highlight=[5, 6],
         size=16)
for i, (t, b) in enumerate([("Staging", "delete-then-insert per `_run_id`"),
                            ("Transform", "latest version per PK wins"),
                            ("Publish", "one transaction, `msig_publisher`")]):
    add_card(s, X0 + i * 4.07, 4.05, 3.95, 1.25, t, b, accent="teal", body_size=18)
add_callout(s, "Evidence: 75 claim rows extracted (35 new + 40 updates) → fact_claim 16,666 → 16,701. "
            "Rerun: 0 rows extracted, still 16,701, same amount.", y=5.45, h=1.05, size=18, fill="green")
set_notes(s, notes(
    tujuan="Peserta bisa membaca upsert yang membuat publish idempoten dan melihat buktinya.",
    pembuka="Ingat tabel klaim 501 tadi. Ini SQL yang mewujudkan kolom kanan.",
    penjelasan="warehouse.publish() menjalankan daftar UPSERTS dalam satu transaksi dengan role msig_publisher. Untuk "
               "fact_claim: ambil baris stg_claims milik run ini yang VALID/WARNING dan bukan duplikat; bila claim_id "
               "sudah ada → UPDATE, tetapi hanya bila source_updated_at baru ≥ yang lama (versi lama yang terlambat "
               "tidak menimpa). Tiga lapis idempotency lain: load_raw dan transform menghapus dulu baris _run_id yang "
               "sama lalu menulis ulang; transform menyisakan versi terakhir per PK dalam batch; publish atomik. "
               "Evidence incremental run inc_20261202T064050_d2dacd: 75 baris klaim diekstrak (35 klaim baru + 40 "
               "update), 1 dikarantina, 74 dipublikasikan; fact_claim 16.666 → 16.701 (+35 = hanya klaim baru). "
               "Rerun inc_20261202T064052_8b9daa: 0 baris diekstrak, fact_claim tetap 16.701, total amount sama "
               "(idempotent: true).",
    kode="Baris 4: hanya baris lolos kualitas yang dipublikasikan. Baris 5 (sorot): ON CONFLICT pada grain key. Baris "
         "6 (sorot): guard versi — inilah yang membuat urutan kedatangan tidak penting.",
    contoh="Streamlit → D. End-to-End Pipeline Execution → Pipeline & Rekonsiliasi memperlihatkan run dan jumlah "
           "baris per run.",
    tanya="Mengapa 40 update klaim tidak menambah jumlah baris fact_claim?",
    miskonsepsi="'Dedup cukup di warehouse.' Dedup terjadi di beberapa lapis: transform (per PK), DQ rule duplikat "
                "(claim_number), dan upsert.",
    transisi="Idempotent saja belum cukup: kita juga harus membuktikan tidak ada baris yang hilang di perjalanan.",
    durasi="2 menit"))

# ---- N: reconciliation -----------------------------------------------------------------------------
s = new("recon", "Reconciliation: every extracted row is accounted for", "C. FULL LOAD, INCREMENTAL LOAD, WATERMARK",
        "msig_de/warehouse.py::reconcile lines 208–254; 15_Execution_Evidence/04_fundamentals/"
        "full_load_full_20261202T064024_9fbede.json",
        chips=["ACTUAL EVIDENCE", "STREAMLIT UI"])
para(s, X0, 1.3, CONTENT_W, 1.2, ["**reconcile()** per table and run: `published = staged − quarantined − duplicates`",
                                  "PASS needs: difference = 0 **and** amounts equal. FAIL → error → watermark not "
                                  "committed."], size=18, fill="lt_blue", rounded=True)
add_table(s, X0, 2.65, CONTENT_W, [["Table (full load)", "Extracted", "Published", "Quarantined", "Duplicates",
                                    "Difference", "Status"],
                                   ["customers", "3,316", "3,306", "10", "0", "0", "PASS"],
                                   ["policies", "4,200", "4,151", "49", "0", "0", "PASS"],
                                   ["premium_payments", "22,727", "22,279", "335", "113", "0", "PASS"],
                                   ["claims", "17,191", "16,666", "374", "151", "0", "PASS"]],
          col_w=[2.6, 1.55, 1.55, 1.75, 1.6, 1.6, 1.45], size=17, row_h=0.46, highlight_rows=[4])
para(s, X0, 5.15, 5.95, 1.4, ["**Claims:** 17,191 = 16,666 + 374 + 151.", "Quarantined = failed rules; "
                              "duplicates = dedup rule."], size=18, fill="lt_green", rounded=True)
para(s, 6.75, 5.15, 5.95, 1.4, ["**Limit:** compares staging with warehouse; a source row extract never read "
                                "is invisible here."], size=18, fill="lt_red", rounded=True)
set_notes(s, notes(
    tujuan="Peserta bisa membaca tabel rekonsiliasi, tahu formulanya dari kode, dan tahu batasnya.",
    pembuka="Status SUCCESS hanya berarti tidak ada error. Rekonsiliasi menjawab: ke mana perginya setiap baris?",
    penjelasan="warehouse.reconcile() berjalan untuk 4 tabel (customers, policies, premium_payments, claims). Per "
               "tabel: staged = jumlah baris stg_* run ini; extracted_count = distinct PK di raw_* (harus sama dengan "
               "staged); expected = staged − quarantined − duplicates; published = baris warehouse dengan "
               "loaded_run_id = run ini. PASS bila difference = 0, raw = staged, dan total amount staged valid = "
               "amount warehouse (selisih < 0,01). Hasil ditulis ke monitoring.reconciliation; ada FAIL → "
               "RuntimeError → commit_watermark tidak berjalan. Angka nyata full load run "
               "full_20261202T064024_9fbede: claims 17.191 = 16.666 published + 374 quarantined + 151 duplicates. "
               "Quarantined = gagal rule ERROR/CRITICAL (staging.quarantine); duplicates = ditandai rule dedup, "
               "misalnya claim_number yang dikirim dua kali. Batas penting: source_count disimpan untuk audit tetapi "
               "tidak dibandingkan, jadi rekonsiliasi membuktikan tidak ada yang hilang SETELAH extract; kelengkapan "
               "extract dijaga oleh watermark (dan idealnya rekonsiliasi terhadap sumber per periode).",
    contoh="Incremental run inc_20261202T064050_d2dacd: claims 75 = 74 + 1 + 0, PASS. Database Anda (run lebih baru) "
           "bisa menunjukkan angka lain — bacalah dengan formula yang sama.",
    tanya="Kalau difference = 0 tetapi amount berbeda, apa kemungkinan penyebabnya?",
    miskonsepsi="'Rekonsiliasi PASS = tidak ada data sumber yang terlewat.' Tidak — lihat kotak merah.",
    transisi="Mari rangkum semua jebakan incremental dan kontrolnya dalam satu tabel.",
    durasi="2 menit"))

# ---- N: recap table --------------------------------------------------------------------------------
s = new("recap", "Incremental pitfalls and the control for each (recap)", "C. FULL LOAD, INCREMENTAL LOAD, WATERMARK",
        "msig_de/etl.py; msig_de/warehouse.py; 00_Project_Configuration/config.yaml; Akidau et al. (2015) for "
        "event-time watermark")
add_table(s, X0, 1.3, CONTENT_W, [["Problem", "Control", "Where", "Status here"],
                                  ["Ties (same updated_at)", "Composite (updated_at, pk)", "etl.extract()",
                                   "Default"],
                                  ["In-flight / late commits", "Upper bound now() − 5 s", "etl.extract() + config",
                                   "Mitigates"],
                                  ["Data older than watermark", "Overlap re-read, or CDC", "strategy overlap; cdc/",
                                   "Optional · CDC not run"],
                                  ["Clock skew", "One clock, overlap, CDC", "—", "Known limitation"],
                                  ["Reruns, redelivery", "Idempotent upsert + dedup", "publish(), transform()",
                                   "Proven (rerun 0)"],
                                  ["Failed batch", "Commit after publish + reconcile", "commit_watermark()",
                                   "Proven (Scenario D)"]],
          col_w=[3.1, 3.6, 3.0, 2.4], size=17, row_h=0.56)
para(s, X0, 5.55, CONTENT_W, 0.95, "Not the same word: a **batch watermark** is a checkpoint of verified progress; "
     "an **event-time watermark** in stream processing estimates how complete events up to a time are, so windows "
     "can close (Akidau et al., 2015).", size=16, italic=True, color="grey")
set_notes(s, notes(
    tujuan="Merangkum section C dalam satu tabel masalah → kontrol → lokasi kode → status.",
    pembuka="Minta peserta menutup kolom 'Control' dan menebaknya dari kolom 'Problem'.",
    penjelasan="Ties → composite watermark (default). Late commit pendek → batas atas now() − 5 detik (mitigasi, "
               "bukan jaminan). Data lebih tua dari watermark → overlap re-read (opsional di config) atau CDC (kode "
               "ada, tidak dieksekusi karena Docker tidak tersedia). Clock skew → tidak diselesaikan penuh; "
               "keterbatasan yang didokumentasikan. Rerun/redelivery → upsert idempoten + dedup, terbukti rerun 0 "
               "baris. Batch gagal → commit setelah publish + reconcile, terbukti Scenario D. Catatan istilah: "
               "watermark di stream processing (event-time watermark, Dataflow/Flink) adalah konsep berbeda.",
    tanya="Kontrol mana yang menurut Anda paling sering dilupakan di pipeline buatan sendiri?",
    miskonsepsi="'Satu kontrol cukup.' Setiap kontrol menutup satu kelas masalah; mereka saling melengkapi.",
    transisi="Sebelum demo, pastikan kita tahu DI MANA setiap perintah dijalankan.",
    durasi="1 menit"))

# ---- N: execution context --------------------------------------------------------------------------
s = new("context", "Where does it run? A .py file is not always a CLI", "C. FULL LOAD, INCREMENTAL LOAD, WATERMARK",
        "12_Application/app.py; 09_Airflow_Orchestration/dags/dag_02_incremental_watermark.py; "
        "17_Praktikum/M1_Fundamentals/LAB.md")
rows = [("TERMINAL / CLI", "Run a program once, read its JSON output",
         "`python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --rerun`"),
        ("VS CODE", "Read or edit source code", "read `msig_de/etl.py` · edit `latihan/m1_watermark.py`"),
        ("DATABASE CLIENT", "Run read-only SQL", "`SELECT * FROM monitoring.watermarks;`"),
        ("STREAMLIT UI", "Python that renders a web GUI (service :8501)", "D. End-to-End Pipeline Execution → "
         "Pipeline & Rekonsiliasi"),
        ("AIRFLOW UI", "Scheduled runs, task states, logs (:8080)", "DAG `msig_02_incremental_watermark` (hourly)")]
for i, (chip, what, ex) in enumerate(rows):
    yy = 1.35 + i * 0.86
    add_chip(s, X0, yy + 0.2, chip, w=2.3, size=12)
    add_text(s, 3.05, yy, 3.6, 0.76, what, size=17, anchor="m", fill="light", inset=0.08)
    add_text(s, 6.75, yy, 5.95, 0.76, ex, size=16, anchor="m", fill="light", inset=0.08)
add_callout(s, "Same language, different contexts: step05 = CLI script · msig_de/etl.py = library · app.py = GUI "
            "service · DAG = scheduled task.", y=5.8, h=0.72, size=17)
set_notes(s, notes(
    tujuan="Peserta tahu di mana setiap perintah dijalankan dan di mana output diperiksa.",
    pembuka="'Semua file ini .py — apakah semuanya dijalankan dari terminal?' Tidak.",
    penjelasan="TERMINAL / CLI: program sekali jalan (step04, step05, run_streaming_demo.py, cek.py) dari root repo "
               "dengan venv aktif (atau .venv/bin/python). VS CODE: membaca kode inti (msig_de/etl.py — referensi, "
               "jangan diedit) dan mengedit file latihan. DATABASE CLIENT: query read-only (psql, DBeaver, atau "
               "Streamlit DB Explorer). STREAMLIT UI: aplikasi Python yang menghasilkan GUI web; berjalan sebagai "
               "persistent service di 127.0.0.1:8501 (make app). AIRFLOW UI: scheduler adalah persistent service; "
               "DAG adalah scheduled task yang memanggil function pipeline yang sama.",
    contoh="msig_de/etl.py tidak pernah dijalankan langsung — ia library yang dipanggil oleh step05, Airflow, dan "
           "Streamlit Execution Control.",
    tanya="Kalau Streamlit mati, apakah pipeline Airflow ikut berhenti? Mengapa?",
    miskonsepsi="'Streamlit = backend pipeline.' Streamlit hanya membaca monitoring tables dan menjalankan perintah "
                "allowlist; pipeline tetap msig_de.pipeline.",
    transisi="Sekarang demo: incremental run, rerun, dan watermark.",
    durasi="1 menit"))

# ---- N: demo incremental ---------------------------------------------------------------------------
s = my_demo(d, "Demo: incremental run, rerun and watermark commit", "C. FULL LOAD, INCREMENTAL LOAD, WATERMARK",
               objective="Only changes are read, a rerun reads nothing, the watermark moves only after success.",
               prerequisite="M1.1–M1.2 done (full load SUCCESS); PostgreSQL up; repo root; venv active.",
               steps=[("1 · Open file", "VS CODE",
                       "`step05_incremental_load.py` docstring; `msig_de/etl.py` → `extract()`"),
                      ("2 · Review logic", "VS CODE",
                       "composite WHERE + `upper` (etl.py 72–89); `commit_watermark()` guard"),
                      ("3 · Execute", "TERMINAL / CLI",
                       "`python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --rerun`"),
                      ("4 · Inspect output", "TERMINAL / CLI",
                       "JSON: `after`, `rerun_extracted`, `idempotent`, `watermarks_after`"),
                      ("5 · Validate", "DATABASE CLIENT",
                       "`SELECT * FROM monitoring.watermarks;` then `python 17_Praktikum/cek.py M1`"),
                      ("6 · Interpret", "STREAMLIT UI",
                       "Pipeline & Rekonsiliasi: only new claims added; rerun 0 rows; PASS")],
               source="17_Praktikum/M1_Fundamentals/LAB.md (M1.3); 04_Data_Engineering_Fundamentals/step05_incremental_load.py",
               size=16)
add_slidenum(s)
NEW["demo_inc"] = s
set_notes(s, notes(
    tujuan="Mendemonstrasikan incremental, idempotency, dan commit watermark secara langsung.",
    pembuka="Kita buktikan tiga klaim dari section C dengan satu perintah.",
    penjelasan="Langkah 1–2: tunjukkan docstring step05 dan baris composite/upper di etl.py. Langkah 3: jalankan dari "
               "root repo. PERHATIAN: --simulate 1 menulis 1 hari bisnis ke schema source dan memajukan "
               "source.simulation_clock (tidak bisa di-undo tanpa mengulang M1.1) — lakukan sekali sebagai demo "
               "trainer. Langkah 4: baca JSON — simulated (klaim baru, update, pembayaran), before/after "
               "fact_claim_rows, rerun_extracted harus 0, idempotent true, watermarks_after berisi committed_run_id "
               "rerun. Langkah 5: query monitoring.watermarks dan jalankan cek.py M1 (baris 'Incremental load SUCCESS', "
               "'Rerun idempoten', 'Watermark ter-commit'). Langkah 6: Streamlit → D. End-to-End Pipeline Execution → "
               "Pipeline & Rekonsiliasi untuk tabel rekonsiliasi dan watermark. Langkah 7: lanjut ke latihan M1.4.",
    contoh="Expected output (contoh dari evidence 2 Des 2026, angka Anda berbeda): before 16.666 → after 16.701 → "
           "after_rerun 16.701; rerun_extracted 0; idempotent true.",
    tanya="Sebelum menekan Enter: tebak, berapa baris yang diekstrak oleh rerun?",
    miskonsepsi="'Angka harus sama dengan slide.' Angka bergantung pada jam simulasi database Anda; yang harus sama "
                "adalah polanya (rerun 0, idempotent true, rekonsiliasi PASS).",
    transisi="Uji pemahaman section C.",
    durasi="4 menit (demo trainer)"))

# ---- N: KC incremental -----------------------------------------------------------------------------
s = knowledge_check_slide(d, "Knowledge check: incremental load and watermark",
                          "C. FULL LOAD, INCREMENTAL LOAD, WATERMARK", [
                              "Why can a timestamp-only watermark lose rows even though every query succeeds?",
                              "Five claims share 10:00:00; the watermark is (10:00:00, 102). Which rows come next?",
                              "Why is the upper bound computed with the database's now(), not the laptop clock?",
                              "Reconciliation is PASS. Does that prove no source row was missed?",
                              "A run fails at warehouse_publish. What happens to the watermark and the next run?",
                              "Why does a claim status update not add a row to fact_claim?"])
add_slidenum(s)
NEW["kc_inc"] = s
set_notes(s, notes(
    tujuan="Mengecek pemahaman section C (watermark, safety lag, idempotency, rekonsiliasi).",
    pembuka="Diskusi berpasangan 2 menit, lalu minta jawaban dari beberapa pasangan.",
    penjelasan="Pertanyaan menguji pemahaman, bukan hafalan. Kunci jawaban dan pembahasan ada di "
               "M1_Trainer_Teaching_Guide.md bagian Knowledge check (trainer only).",
    tanya="Minta peserta menunjuk slide/kode yang mendukung jawabannya.",
    transisi="Section D: batch vs streaming.",
    durasi="3 menit"))

# ---- N: streaming IPO ------------------------------------------------------------------------------
s = new("st_ipo", "Producer → Broker → Consumer → Destination in our code", "D. BATCH AND STREAMING",
        "04_Data_Engineering_Fundamentals/streaming/producer.py, local_log.py, kafka_client.py, consumer.py, "
        "sql/01_stream_tables.sql", chips=["VS CODE"])
st = add_flow(s, [("script", "Producer", "producer.py"),
                  ("service", "Broker", "local_log.py"),
                  ("script", "Consumer", "consumer.py"),
                  ("database", "Destination", "staging table")],
              y=1.35, h=1.2, gap=0.75, labels=["append", "read", "INSERT"], size=18, sub_size=16)
defs = [("`send()` with key `aggregate_id`: one claim → one partition.", "teal"),
        ("Keeps events per partition with offsets. Kafka not run here.", "green"),
        ("`poll()`: read, validate, write, **then** commit the offset.", "teal"),
        ("`stream_claim_events`: PK `event_id` makes rewrites harmless.", "blue")]
w4 = (CONTENT_W - 0.75 * 3) / 4
for i, (txt, col) in enumerate(defs):
    para(s, X0 + i * (w4 + 0.75), 2.8, w4, 2.4, txt, size=18, fill="light", line=col, rounded=True)
add_text(s, X0, 5.4, CONTENT_W, 0.7, "**Run by:** `run_streaming_demo.py` (CLI). Offsets: "
         "`staging.stream_consumer_offsets`.", size=18)
add_legend(s, ["script", "service", "database"], y=6.25)
set_notes(s, notes(
    tujuan="Peserta bisa memetakan Producer, Broker, Consumer, dan Destination ke file nyata dan tahu siapa memproses event.",
    pembuka="Empat kata yang sering dipakai tanpa definisi. Kita beri setiap kata satu file.",
    penjelasan="Producer (producer.py, send/relay_outbox): menulis event ke broker dengan key = aggregate_id — key yang "
               "sama selalu masuk partition yang sama (zlib.crc32(key) % 3 di local_log.py), sehingga urutan per klaim "
               "terjaga. Broker: di demo LocalLog (local_log.py) — pengganti lokal Kafka berbasis file JSONL per "
               "partition, offset = nomor baris; Kafka asli ada di kafka_client.py tetapi tidak dijalankan (tidak ada "
               "Docker). Broker hanya menyimpan dan menyediakan event; ia tidak memproses. Consumer (consumer.py, "
               "LocalConsumer.poll): membaca mulai offset yang sudah di-commit, memvalidasi event (event_contract.py), "
               "menulis ke destination, lalu commit offset. Destination: staging.stream_claim_events (PK event_id). "
               "Offset per consumer group disimpan di staging.stream_consumer_offsets; record invalid ke file DLQ.",
    contoh="Yang memproses event adalah consumer, bukan broker.",
    tanya="Kalau dua consumer group membaca topic yang sama, apakah mereka saling mengganggu offset?",
    miskonsepsi="'Broker membersihkan atau mengubah data.' Tidak — itu pekerjaan consumer atau stream processor.",
    transisi="Kapan tepatnya consumer commit offset? Itu menentukan apa akibat crash.",
    durasi="2 menit"))

# ---- N: offsets ------------------------------------------------------------------------------------
s = new("st_offset", "Consumer offset: commit after writing, not before", "D. BATCH AND STREAMING",
        "04_Data_Engineering_Fundamentals/streaming/consumer.py lines 32–38, 124–136; kafka_client.py (run)",
        chips=["VS CODE", "ILLUSTRATIVE EXAMPLE"])
add_card(s, X0, 1.3, 5.95, 1.95, "Commit BEFORE write: at-most-once",
         ["read 0–9 → commit 10 → crash while writing", "restart at 10 → events 0–9 **lost**"], accent="red",
         body_size=18)
add_card(s, 6.75, 1.3, 5.95, 1.95, "Commit AFTER write: at-least-once (our code)",
         ["read 0–9 → write 0–9 → crash before commit", "restart at 0 → 0–9 again → skipped by `event_id`"],
         accent="green", body_size=18)
add_code(s, X0, 3.4, CONTENT_W, 3.15, '''INSERT_SQL = text("""INSERT INTO staging.stream_claim_events (event_id, ...) ...
ON CONFLICT (event_id) DO NOTHING""")
...
            n = c.execute(INSERT_SQL, {...}).rowcount
            stats["inserted" if n else "duplicates_skipped"] += 1
...
    if recs:
        self.commit(p, recs[-1]["offset"] + 1)       # commit AFTER the writes''',
         header="consumer.py · INSERT_SQL + LocalConsumer.poll() (excerpt, de-indented)", highlight=[2, 8], size=16)
set_notes(s, notes(
    tujuan="Peserta memahami consumer offset dan mengapa urutan write → commit menentukan loss vs duplicate.",
    pembuka="Offset = nomor halaman terakhir yang sudah Anda baca dan catat. Kapan Anda menulis nomor itu di buku "
            "catatan: sebelum atau sesudah menyalin isinya?",
    penjelasan="Consumer offset = posisi berikutnya yang akan dibaca consumer group di setiap partition. Bila offset "
               "di-commit SEBELUM data ditulis lalu crash, event yang belum ditulis tidak akan dibaca lagi → hilang "
               "(at-most-once). Kode proyek commit SETELAH semua record partition ditulis (consumer.py baris 135): crash "
               "di antaranya membuat event dikirim ulang (at-least-once), dan INSERT … ON CONFLICT (event_id) DO NOTHING "
               "membuang duplikatnya — hasil efektif sekali. Mode Kafka (kafka_client.py) sama: enable.auto.commit = "
               "False dan c.commit(asynchronous=False) setelah handle_batch menulis ke PostgreSQL; producer Kafka "
               "dikonfigurasi idempotent (enable.idempotence, acks=all).",
    kode="Baris 2: sink idempoten. Baris 4–5: rowcount 0 berarti event sudah ada → dihitung duplicates_skipped. Baris "
         "8: commit offset berikutnya = offset terakhir + 1, setelah loop write selesai.",
    tanya="Mengapa at-least-once + sink idempoten lebih mudah dicapai daripada exactly-once murni?",
    miskonsepsi="'Event dihapus dari broker setelah dibaca.' Tidak — offset hanya posisi; event tetap ada sesuai "
                "retention, sehingga replay mungkin.",
    transisi="Apakah ini benar-benar bekerja? Lihat hasil crash test yang dieksekusi.",
    durasi="2 menit"))

# ---- N: crash evidence -----------------------------------------------------------------------------
s = new("st_crash", "Crash test: no loss, no duplicates (local log)", "D. BATCH AND STREAMING",
        "15_Execution_Evidence/04_streaming/streaming_demo_results.json (run 2026-12-12 01:56 UTC; LOCAL_LOG mode, not Kafka)",
        chips=["ACTUAL EVIDENCE", "TERMINAL / CLI"])
add_table(s, X0, 1.3, CONTENT_W, [["Step", "What happened", "Rows in sink"],
                                  ["Produce", "3,818 outbox + 65 synthetic = 3,883 valid unique; +1 invalid, "
                                              "+1 poison, +3 producer retries", "—"],
                                  ["Crash", "consumer stopped after 40 records; committed offsets still 0 / 0 / 0", "40"],
                                  ["Restart", "read 3,888 · inserted 3,843 · duplicates skipped 43 · dead-lettered 2",
                                   "3,883"],
                                  ["Replay from earliest", "read 3,888 · inserted 0 · duplicates skipped 3,886", "3,883"]],
          col_w=[2.5, 7.6, 2.0], size=17, row_h=0.62, highlight_rows=[3])
for i, (t, b, col) in enumerate([("43 duplicates", "40 redelivered after the crash + 3 producer retries", "teal"),
                                 ("2 dead-lettered", "1 schema-invalid + 1 unparseable record", "amber"),
                                 ("8 / 8 checks true", "no loss, no duplicates, replay idempotent", "green")]):
    add_card(s, X0 + i * 4.07, 4.6, 3.95, 1.9, t, b, accent=col, body_size=18)
set_notes(s, notes(
    tujuan="Peserta membaca bukti nyata bahwa commit-after-write + sink idempoten bekerja.",
    pembuka="Ini bukan simulasi di slide — angka dari run_streaming_demo.py yang dieksekusi 12 Desember 2026.",
    penjelasan="Producer menulis 3.818 event dari outbox + 60 event v1 + 5 event v2 = 3.883 event valid unik, "
               "ditambah 1 event invalid, 1 record poison (bukan JSON), dan 3 duplikat retry producer. Consumer "
               "di-crash setelah 40 record: 40 baris sudah di tabel, offset belum di-commit (0/0/0). Restart: membaca "
               "3.888 record dari awal, 3.843 baru disisipkan, 43 duplikat dibuang (40 redelivery + 3 retry), 2 ke "
               "DLQ; total 3.883 = ekspektasi. Replay dari earliest: 0 baris baru. Semua 8 check bernilai true dan "
               "dibaca oleh cek.py M1. Label penting: LOCAL_LOG adalah pengganti lokal Kafka, bukan Kafka.",
    contoh="Latensi dari run yang sama: p50 30,2 ms, p95 59,0 ms untuk 100 event (lihat slide 'Choose by business need').",
    tanya="Dari angka restart, bagaimana Anda tahu tidak ada event yang hilang?",
    miskonsepsi="'Duplikat di log = duplikat di tabel.' Duplikat di log wajar (at-least-once); tabel tetap unik "
                "karena PK event_id.",
    transisi="Dari mana event outbox itu berasal? Pola transactional outbox.",
    durasi="2 menit"))

# ---- N: outbox in code -----------------------------------------------------------------------------
s = new("st_outbox", "Transactional outbox: no dual write", "D. BATCH AND STREAMING",
        "msig_de/simulator.py (_outbox, simulate_batch); streaming/producer.py::relay_outbox; "
        "streaming/sql/01_stream_tables.sql", chips=["VS CODE", "ACTUAL EVIDENCE"])
ob = add_flow(s, [("script", "Business write", "simulator.py"), ("database", "claims + outbox_events", "source.*"),
                  ("script", "Relay", "relay_outbox()"), ("service", "Event log", "local_log.py"),
                  ("script", "Consumer", "dedup event_id")], y=1.35, h=1.15, gap=0.45,
              labels=["1 txn", "read", "send", "poll"], size=16, sub_size=16)
para(s, X0, 2.75, CONTENT_W, 3.0, [
    "**Problem:** write DB, then publish → a crash in between loses the event.",
    "**1** One transaction: claim row **and** outbox row (`_outbox(conn, …)`).",
    "**2** Relay reads committed rows after `(created_at, event_id)`.",
    "**3** Sends with key `aggregate_id`, then saves its marker.",
    "**4** Crash before the marker → re-sent → skipped by `event_id`."], size=18)
add_callout(s, "Evidence: 3,818 events relayed in 8 calls (7 × 500 + 318); 3,818 distinct in the sink.",
            y=5.95, h=0.55, size=18, fill="green")
set_notes(s, notes(
    tujuan="Peserta bisa menjelaskan transactional outbox dari kode proyek, komponen demi komponen.",
    pembuka="Masalahnya dual write: tulis ke DB lalu kirim event — crash di tengah membuat keduanya tidak sepakat.",
    penjelasan="(1) msig_de/simulator.py simulate_batch membuka satu transaksi (get_engine().begin()); setiap tulisan "
               "bisnis memanggil _outbox(conn, …) dengan koneksi yang sama sehingga baris klaim dan baris "
               "source.outbox_events commit atau rollback bersama. (2) producer.py relay_outbox membaca outbox yang "
               "sudah commit setelah progress marker dengan composite key (created_at, event_id), ORDER BY, LIMIT 500 — "
               "pola composite watermark yang sama dengan section C. (3) Relay mengirim event dengan key aggregate_id, "
               "lalu menyimpan progress di staging.stream_outbox_relay_progress (demo tidak pernah menulis ke schema "
               "source). (4) Bila relay crash setelah mengirim tetapi sebelum progress tersimpan, event dikirim ulang "
               "(at-least-once) dan consumer membuangnya via event_id. Evidence: 3.818 event dalam 8 panggilan relay, "
               "3.818 event_id unik di sink (check outbox_relay_resumes_without_rerelay = true).",
    contoh="Simulasi 1 hari bisnis 2026-07-01 menghasilkan 105 outbox event (35 klaim baru + 40 perubahan status + 30 "
           "pembayaran) — evidence incremental_inc_20261202T064050_d2dacd.json.",
    tanya="Mengapa relay menyimpan progress di tabel sendiri, bukan meng-update kolom published_at di source?",
    miskonsepsi="'Outbox menjamin exactly-once.' Outbox menjamin tidak ada event yang HILANG; duplikat tetap mungkin "
                "dan ditangani consumer idempoten.",
    transisi="Bagaimana bila aplikasi tidak bisa diubah sama sekali? Change Data Capture.",
    durasi="2 menit"))

# ---- N: CDC consumer in code -----------------------------------------------------------------------
s = new("st_cdc", "CDC consumer in our code: parse, then apply by LSN", "D. BATCH AND STREAMING",
        "04_Data_Engineering_Fundamentals/streaming/cdc/debezium_consumer.py; "
        "15_Execution_Evidence/04_streaming/debezium_parser_samples_run.json (hand-written samples)",
        chips=["VS CODE", "ACTUAL EVIDENCE"])
add_code(s, X0, 1.3, 5.9, 3.95, '''if ev is None:
    return "TOMBSTONE_IGNORED"
k = tuple(sorted(ev.key.items()))
cur = mirror.get(k)
if (cur and ev.lsn <= cur["lsn"]
        and not ev.snapshot):
    return "STALE_OR_DUPLICATE_SKIPPED"
if ev.op == "d":
    mirror.pop(k, None)
    return "DELETED"
mirror[k] = {"row": ev.after,
             "lsn": ev.lsn}
return "UPSERTED"''', header="apply_change() (simplified)", highlight=[5, 7], size=16)
add_table(s, 6.65, 1.3, 6.05, [["Sample file", "op", "Action"],
                             ["01_snapshot_read", "r", "UPSERTED"], ["02_insert", "c", "UPSERTED"],
                             ["03_update", "u", "UPSERTED"], ["04_update_redelivered", "u", "STALE_OR_DUPLICATE_SKIPPED"],
                             ["05_delete", "d", "DELETED"], ["06_tombstone", "—", "TOMBSTONE_IGNORED"]],
          col_w=[2.4, 0.5, 3.15], size=16, row_h=0.5, highlight_rows=[4])
add_callout(s, "LSN = position in the WAL; older or repeated LSN → skipped. Tested on 6 hand-written samples; "
            "Debezium + Kafka not run.", y=5.45, h=1.05, size=18)
set_notes(s, notes(
    tujuan="Peserta memahami bagaimana consumer CDC mengubah envelope Debezium menjadi state tabel yang benar.",
    pembuka="Debezium mengirim before/after untuk setiap perubahan. Siapa yang memutuskan baris mana yang menang?",
    penjelasan="parse_change() mengubah pesan Debezium menjadi ChangeEvent: op (c insert, u update, d delete, r "
               "snapshot read), before/after, key, dan metadata source termasuk LSN (posisi di WAL) dan txId. "
               "apply_change() menerapkan ke mirror per primary key: pesan None (tombstone setelah delete, untuk log "
               "compaction) diabaikan; bila LSN event ≤ LSN yang sudah diterapkan dan bukan snapshot → "
               "STALE_OR_DUPLICATE_SKIPPED (redelivery at-least-once atau urutan tertukar tidak merusak state); op d → "
               "hapus; selain itu upsert. Evidence: 6 sampel buatan tangan (bukan dari connector live) menghasilkan "
               "aksi seperti tabel, termasuk 04_update_redelivered yang dilewati. Status: connector config "
               "SYNTAX_CHECKED_ONLY; Kafka + Debezium BLOCKED_BY_INFRASTRUCTURE.",
    kode="Kode disederhanakan untuk slide: pemeriksaan 'lsn is not None' dihilangkan. Baris 5–7 (sorot): guard LSN — "
         "padanan CDC dari guard source_updated_at di upsert warehouse. Mode Kafka (run_kafka) commit offset per "
         "pesan SETELAH apply.",
    contoh="Jalankan sendiri (read-only, tanpa database): python 04_Data_Engineering_Fundamentals/streaming/cdc/"
           "debezium_consumer.py --samples",
    tanya="Masalah watermark mana di section C yang hilang bila kita membaca WAL, bukan updated_at?",
    miskonsepsi="'Debezium = Kafka.' Debezium membaca WAL dan bertindak sebagai producer; Kafka menyimpan event.",
    transisi="Bandingkan CDC dengan application events, dan arsitektur hibrida.",
    durasi="2 menit"))

# ---- N: demo streaming -----------------------------------------------------------------------------
s = my_demo(d, "Demo: streaming crash, restart and replay", "D. BATCH AND STREAMING",
               objective="Producer → log → consumer → table survives a crash and a replay without loss or duplicates.",
               prerequisite="PostgreSQL up; source.outbox_events filled by M1.3 simulation; repo root; venv active.",
               steps=[("1 · Open file", "VS CODE",
                       "`streaming/run_streaming_demo.py` → docstring steps 1–8"),
                      ("2 · Review logic", "VS CODE",
                       "`consumer.py` → `poll()`: insert, **then** commit the offset"),
                      ("3 · Execute", "TERMINAL / CLI",
                       "`python 04_Data_Engineering_Fundamentals/streaming/run_streaming_demo.py`"),
                      ("4 · Inspect output", "TERMINAL / CLI",
                       "JSON: `crash`, `restart_after_crash`, `replay_from_earliest`, `checks`"),
                      ("5 · Validate", "DATABASE CLIENT",
                       "`SELECT count(DISTINCT event_id) FROM staging.stream_claim_events;`"),
                      ("6 · Interpret", "TERMINAL / CLI",
                       "rows = expected unique events; replay inserted 0")],
               source="17_Praktikum/M1_Fundamentals/LAB.md (M1.3); 04_Data_Engineering_Fundamentals/streaming/README.md",
               size=16)
add_slidenum(s)
NEW["demo_st"] = s
set_notes(s, notes(
    tujuan="Mendemonstrasikan streaming lokal end-to-end beserta crash, restart, dan replay.",
    pembuka="Kita akan sengaja 'membunuh' consumer di tengah jalan dan melihat apakah ada data hilang atau dobel.",
    penjelasan="Langkah 1–2: tunjukkan urutan skenario di docstring dan baris commit-after-write di consumer.py. "
               "Langkah 3: jalankan dari root repo. Demo mereset HANYA tabel demo staging.stream_* dan folder "
               "13_Infrastructure/runtime/stream_log/, membaca source.outbox_events read-only, dan menulis evidence "
               "15_Execution_Evidence/04_streaming/streaming_demo_results.json. Langkah 4: baca blok crash "
               "(offset 0/0/0), restart_after_crash (duplicates_skipped > 0), replay_from_earliest (inserted 0), "
               "streaming_latency, checks. Langkah 5: count(*) harus sama dengan count(DISTINCT event_id) untuk topic "
               "insurance.claims.events; cek.py M1 menampilkan 'Demo streaming dijalankan … 8/8 cek'. Langkah 6: "
               "interpretasi. Langkah 7 opsional: parser CDC dengan sampel.",
    contoh="Expected output (contoh run 12 Des 2026): rows 3.883 = expected_valid_unique_events, 43 duplikat di-skip, "
           "replay inserted 0, p50 ≈ 30 ms. Jumlah event bergantung pada isi outbox di database Anda.",
    tanya="Setelah demo: apa yang harus berubah di kode agar demo ini kehilangan data?",
    miskonsepsi="'Ini Kafka.' Ini LOCAL_LOG — pengganti lokal dengan konsep yang sama (topic, partition, offset).",
    transisi="Uji pemahaman section D.",
    durasi="4 menit (demo trainer)"))

# ---- N: KC streaming -------------------------------------------------------------------------------
s = knowledge_check_slide(d, "Knowledge check: streaming, offsets, outbox and CDC", "D. BATCH AND STREAMING", [
    "Who processes an event: the broker or the consumer? What does the broker do?",
    "The consumer crashes after writing 40 events but before committing offsets. What happens next?",
    "What would go wrong if offsets were committed before the database write?",
    "Why must the outbox row be written in the same transaction as the claim row?",
    "CDC reads the WAL. Which watermark problems from section C does that remove?",
    "Why can a replay from the earliest offset insert 0 new rows?"])
add_slidenum(s)
NEW["kc_st"] = s
set_notes(s, notes(
    tujuan="Mengecek pemahaman producer/broker/consumer, offset, outbox, dan CDC.",
    pembuka="Gunakan diagram slide 'Producer → Broker → Consumer → Destination' sebagai alat bantu menjawab.",
    penjelasan="Kunci jawaban dan pembahasan ada di M1_Trainer_Teaching_Guide.md bagian Knowledge check (trainer only).",
    tanya="Untuk Q2, minta peserta menyebut angka dari slide crash test.",
    transisi="Section E: orkestrasi — siapa yang menjalankan semua task ini sesuai urutan dan jadwal?",
    durasi="3 menit"))

# ============================================================================================ CONDENSE (ADDENDUM 3)
# Maks 40 slide + tipografi konsisten (body 18–20 pt, tabel/kode ≥ 16 pt, judul 1 baris 30 pt). Slide baseline
# yang padat dibangun ulang sebagai slide baru yang bersih; detail yang dihapus dipindah ke speaker notes
# (paragraf "MATERI TAMBAHAN") dan ke Storyboard / Trainer guide (gen_md_M1.py).
import re  # noqa: E402

from pptx.util import Inches, Pt  # noqa: E402


def ntext(sl):
    return sl.notes_slide.notes_text_frame.text if sl.has_notes_slide else ""


def nfield(txt, key):
    m = re.search(rf"^{re.escape(key)}:\s*(.*?)(?=\n\n[A-ZÀ-Ý &()]+:|\Z)", txt, re.S | re.M)
    return m.group(1).strip() if m else ""


def drop_fields(txt, keys):
    paras = [p for p in txt.split("\n\n") if p.split(":", 1)[0].strip() not in keys]
    return "\n\n".join(paras)


def set_field(sl, key, value):
    """Ganti (atau tambahkan) paragraf 'KEY: ...' di notes."""
    txt = ntext(sl)
    paras = txt.split("\n\n")
    for i, p in enumerate(paras):
        if p.split(":", 1)[0].strip() == key:
            paras[i] = f"{key}: {value}"
            break
    else:
        paras.append(f"{key}: {value}")
    set_notes(sl, "\n\n".join(paras))


def absorb(target, src):
    """Pindahkan inti notes slide yang dihapus ke notes slide tujuan (sebelum TRANSISI)."""
    st = ntext(src)
    core = " ".join(x for x in (nfield(st, "PENJELASAN"), nfield(st, "CARA MEMBACA KODE"), nfield(st, "CONTOH"),
                                nfield(st, "CONTOH ASURANSI")) if x)
    core = re.sub(r"\s+", " ", core)
    title = slide_title(src).replace("\n", " ")
    add = f"MATERI TAMBAHAN: (dari slide '{title}' yang digabung ke sini) {core}"
    paras = ntext(target).split("\n\n")
    idx = next((i for i, p in enumerate(paras) if p.startswith("TRANSISI:")), len(paras))
    paras.insert(idx, add)
    set_notes(target, "\n\n".join(paras))


def base_notes(new_sl, base_sl):
    set_notes(new_sl, drop_fields(ntext(base_sl), {"VISUAL"}))


R_ = {}


def rnew(key, title, section, source, chips=()):
    s_ = new(key, title, section, source, chips)
    R_[key] = s_
    return s_


SA, SB, SC, SD = ("A. WHY DATA ENGINEERING MATTERS", "B. DATA PIPELINE LIFECYCLE",
                  "C. FULL LOAD, INCREMENTAL LOAD, WATERMARK", "D. BATCH AND STREAMING")
SE, SF, SG, SH = "E. ORCHESTRATION BASICS", "F. WHERE AI FITS", "G. PUTTING EVERYTHING TOGETHER", "H. SUMMARY"

# ---- r_plan (B2)
s = rnew("r_plan", "What we will learn in 90 minutes", "INTRODUCTION", "Official M1 syllabus (MSIG × MAXY)")
para(s, X0, 1.3, CONTENT_W, 0.9, "**Central question:** how do we turn operational data into reliable, timely, "
     "analytics-ready information?", size=20, fill="lt_blue", rounded=True)
for i, (t, b, col) in enumerate([("1 · Pipeline lifecycle", "layers, ETL/ELT, full vs incremental, watermark", "teal"),
                                 ("2 · Batch vs streaming", "events, Kafka, offsets, outbox, CDC", "blue"),
                                 ("3 · Orchestration", "Airflow, DAG, task, dependency", "purple")]):
    add_card(s, X0 + i * 4.07, 2.4, 3.95, 1.6, t, b, accent=col, body_size=18)
add_table(s, X0, 4.25, CONTENT_W, [["Intro", "Lifecycle", "Watermark", "Streaming", "Orchestration", "AI + arch.",
                                    "Hands-on", "Wrap-up"], ["5", "15", "18", "17", "7", "4", "20", "4"]],
          size=16, row_h=0.45, zebra=False)
add_text(s, X0, 5.35, CONTENT_W, 0.5, "minutes · then: where can AI improve Data Engineering?", size=18, color="grey")
add_callout(s, "Official output: Pipeline Architecture Overview", y=5.9, h=0.6, size=18)
set_notes(s, notes(
    tujuan="Peserta tahu pertanyaan sentral, tiga topik silabus, alokasi waktu, dan output resmi modul.",
    pembuka="Pertanyaan sentral M1: bagaimana data operasional menjadi informasi yang reliable, timely, dan "
            "analytics-ready?",
    penjelasan="Tiga pilar silabus resmi: data pipeline lifecycle (termasuk full vs incremental dan watermark), batch "
               "vs streaming (event, Kafka, offset, outbox, CDC), dan orchestration basics (Airflow, DAG, task, "
               "dependency). Setelah fondasi kuat baru dibahas di mana AI membantu Data Engineering. Rencana 90 menit: "
               "intro 5, lifecycle & layer 15, watermark 18, streaming & CDC 17, orkestrasi 7, AI + arsitektur 4, "
               "praktik 20, wrap-up 4. Output resmi: Pipeline Architecture Overview (worksheet m1_arsitektur.md).",
    tanya="Siapa yang pernah mendapat laporan dengan angka berbeda dari dua sumber?",
    transisi="", durasi=""))

# ---- r_problem (B3)
s = rnew("r_problem", "The business problem: one claim, many systems", SA,
         "01_Architecture/erd.md; 02_Synthetic_Data/README.md (synthetic data, issues counted in V1)")
add_text(s, X0, 1.3, 5.95, 0.4, "Six operational systems (synthetic)", size=18, bold=True)
add_table(s, X0, 1.75, 5.95, [["System", "Tables"], ["Customer registration", "customers, beneficiaries"],
                              ["Policy administration", "policies, products, agents"],
                              ["Premium billing", "premium_schedules, premium_payments"], ["Claims intake", "claims"],
                              ["Claim assessment", "claim_assessments, investigation outcomes"],
                              ["Claim settlement", "claim_settlements"]], col_w=[2.45, 3.5], size=16, row_h=0.47)
add_text(s, 6.75, 1.3, 5.95, 0.4, "Real issues in our synthetic data", size=18, bold=True)
add_table(s, 6.75, 1.75, 5.95, [["Issue", "Example"], ["Inconsistent values", "claim_status 'APPRVD', 'pending'"],
                                ["Missing values", "claim_type '' (blank)"], ["Duplicates", "same claim_number twice"],
                                ["Broken references", "policy_id not found"], ["Late batches", "a day of claims late"],
                                ["Privacy risk", "national_id, phone, email"]], col_w=[2.3, 3.65], size=16,
          row_h=0.47, highlight_fill="lt_red")
add_callout(s, "The business needs one trusted view: monitoring, reporting, finance, risk, BI, AI.", y=5.85, h=0.65,
            size=18)

# ---- r_de (B4)
s = rnew("r_de", "Data Engineering turns raw data into trusted data", SA, "Reis & Housley (2022), ch. 1–2")
add_flow(s, [("database", "Operational systems"), ("script", "Data Engineering"), ("database", "Trusted data"),
             ("service", "Analytics & AI"), ("ui", "Business decisions")], y=1.35, h=1.0, gap=0.4, size=16)
add_text(s, X0, 2.65, CONTENT_W, 0.45, "What a Data Engineer is responsible for", size=20, bold=True)
para(s, X0, 3.15, 5.95, 2.3, ["Understand sources, design pipelines", "Extract, integrate, transform",
                              "Store data reliably"], size=20, bullets=True)
para(s, 6.75, 3.15, 5.95, 2.3, ["Ensure data quality", "Monitor pipeline reliability",
                                "Keep data secure; serve analytics and AI"], size=20, bullets=True)
add_callout(s, "Goal: data that analysts and AI can trust, with evidence for every run.", y=5.85, h=0.65, size=18)

# ---- r_life (B6)
s = rnew("r_life", "The end-to-end data pipeline lifecycle", SB,
         "Reis & Housley (2022), ch. 2; project task names from msig_de/pipeline.py")
rows_l = [["#", "Stage", "In our project"], ["1", "Generation", "claim submitted"],
          ["2", "Collection", "claims intake feed"], ["3", "Ingestion", "incremental_extract"],
          ["4", "Storage", "staging.raw_* (TEXT)"], ["5", "Transformation", "transform → stg_*"]]
rows_r = [["#", "Stage", "In our project"], ["6", "Quality validation", "quality_gate, quarantine"],
          ["7", "Enrichment", "claim risk category"], ["8", "Serving", "warehouse_publish, marts"],
          ["9", "Consumption", "dashboards, analysts, AI"], ["10", "Monitoring", "reconciliation, metrics"]]
add_table(s, X0, 1.3, 5.95, rows_l, col_w=[0.55, 2.2, 3.2], size=16, row_h=0.5)
add_table(s, 6.75, 1.3, 5.95, rows_r, col_w=[0.55, 2.2, 3.2], size=16, row_h=0.5)
add_text(s, X0, 4.6, CONTENT_W, 0.5, "Read each stage as purpose → input → process → output; monitoring feeds back.",
         size=18)
add_callout(s, "Governance & security cross every stage: roles · PII masking · audit log · human review",
            y=5.6, h=0.75, size=18)

# ---- r_layers (B8)
s = rnew("r_layers", "Source → staging → warehouse: why three layers", SB,
         "01_Architecture/architecture_overview.md; 15_Execution_Evidence/03_database/schema_setup_report.json; "
         "load_report_v1_medium_primary.json", chips=["ACTUAL EVIDENCE"])
lay = [("SOURCE", ["Where data originates", "11 tables · V1 medium 130,760 rows", "feeds without FKs"], "navy"),
       ("STAGING", ["Inspect, clean, isolate", "`raw_*` (TEXT) → `stg_*` (typed)", "quality gate → quarantine"],
        "teal"),
       ("WAREHOUSE", ["Curated for analytics and AI", "5 dims · 3 facts · 3 marts", "13 objects"], "blue")]
cs = []
for i, (t, b, col) in enumerate(lay):
    cs.append(add_card(s, X0 + i * 4.07, 1.3, 3.75, 3.2, t, b, accent=col, body_size=18))
for i in range(2):
    add_arrow(s, X0 + i * 4.07 + 3.78, 2.9, X0 + (i + 1) * 4.07 - 0.03, 2.9, color="ink", width=2.5)
add_text(s, X0, 4.7, CONTENT_W, 0.5, "Plus `monitoring` (12 objects) and `governance` (5 objects).", size=18)
add_callout(s, "One PostgreSQL 16 database, five schemas. Schemas are not a security boundary — roles are.",
            y=5.6, h=0.75, size=18)

# ---- r_etl (B10)
s = rnew("r_etl", "ETL vs ELT: where does transformation happen?", SB,
         "Reis & Housley (2022); Kimball & Ross (2013), ch. 19; msig_de/etl.py; "
         "04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql")
add_text(s, X0, 1.55, 1.0, 0.6, "ETL", size=24, bold=True, anchor="m")
add_flow(s, [("script", "Extract"), ("script", "Transform in engine"), ("script", "Load clean data"),
             ("database", "Target")], x0=1.7, total_w=11.0, y=1.4, h=0.9, gap=0.45, size=16)
add_text(s, X0, 2.85, 1.0, 0.6, "ELT", size=24, bold=True, anchor="m")
add_flow(s, [("script", "Extract"), ("script", "Load raw data"), ("database", "Transform with SQL in target"),
             ("database", "Target")], x0=1.7, total_w=11.0, y=2.7, h=0.9, gap=0.45, size=16)
para(s, X0, 3.95, CONTENT_W, 1.5, ["**In our project, both:**",
                                   "ETL: Python/pandas casts, cleans, dedups (`msig_de/etl.py`)",
                                   "ELT: 3 data marts built with SQL inside PostgreSQL (`refresh_data_marts.sql`)"],
     size=18, fill="lt_teal", rounded=True)
add_callout(s, "Neither is always better: choose by data sensitivity, cost, skills and tools.", y=5.75, h=0.65,
            size=18)

# ---- r_transform (B11)
s = rnew("r_transform", "Transformation in practice: before and after", SB,
         "msig_de/etl.py (STATUS_SYNONYMS); msig_de/quality.py (CLM_* rules); V1 synthetic values",
         chips=["ACTUAL EVIDENCE"])
add_table(s, X0, 1.3, CONTENT_W, [["Column", "Raw (TEXT)", "After (stg)", "Action", "Rule / code"],
                                  ["claimed_amount", "'13172000.0'", "13172000.00", "Type cast", "transform"],
                                  ["claim_status", "'APPRVD'", "'APPROVED'", "Standardized", "STATUS_SYNONYMS"],
                                  ["claim_status", "'pending'", "not in domain", "Quarantined", "CLM_STATUS_VALID"],
                                  ["claim_type", "'' (blank)", "'UNKNOWN'", "Warning", "CLM_TYPE_PRESENT"],
                                  ["claim_number", "sent twice", "one row kept", "Deduplicated",
                                   "CLM_DUPLICATE_CLAIM_NUMBER"],
                                  ["policy_id", "missing policy", "—", "Quarantined", "CLM_POLICY_EXISTS"]],
          col_w=[2.0, 2.0, 2.0, 2.0, 4.1], size=16, row_h=0.52, highlight_rows=[3, 6], highlight_fill="lt_red")
add_callout(s, "Fix only what business rules define. Never guess — quarantine the rest and count it.", y=5.75,
            h=0.65, size=18)

# ---- r_star (B12)
s = rnew("r_star", "Star schema, grain and data marts", SB,
         "Kimball & Ross (2013), 'declare the grain'; 01_Architecture/star_schema.md; "
         "04_Data_Engineering_Fundamentals/sql/refresh_data_marts.sql")
fact = add_node(s, 2.4, 3.05, 3.1, 1.15, "database", "fact_claim", "1 row = 1 claim", size=18, sub_size=16)
for (x_, y_, lab) in ((0.6, 1.4, "dim_date"), (2.85, 1.4, "dim_policy"), (5.1, 1.4, "dim_customer"),
                      (1.3, 5.0, "dim_product"), (4.2, 5.0, "dim_agent")):
    dn = add_node(s, x_, y_, 2.1, 0.7, "database", lab, size=16)
    connect(s, dn, fact, color="grey")
add_text(s, 7.7, 1.3, 5.0, 0.45, "Grain = what ONE row means", size=20, bold=True)
add_table(s, 7.7, 1.85, 5.0, [["Fact", "One row ="], ["fact_claim", "one claim"],
                              ["fact_premium_payment", "one payment"], ["fact_premium_schedule", "one instalment"]],
          col_w=[3.0, 2.0], size=16, row_h=0.45)
para(s, 7.7, 3.85, 5.0, 1.2, ["**Marts (ELT SQL):** monthly claims, premium collection, policy performance."],
     size=18, fill="lt_teal", rounded=True)
para(s, 7.7, 5.25, 5.0, 1.2, ["Wrong grain or join → inflated totals (+552.8% in M2)."], size=18, fill="lt_red",
     rounded=True)

# ---- r_full (B13)
s = rnew("r_full", "Full load vs incremental load", SC,
         "15_Execution_Evidence/04_fundamentals/full_load_full_20261202T064024_9fbede.json; "
         "incremental_inc_20261202T064050_d2dacd.json", chips=["ACTUAL EVIDENCE"])
add_table(s, X0, 1.3, 7.1, [["", "Full load", "Incremental"], ["Volume", "everything", "new / changed rows"],
                            ["Time", "grows with size", "grows with changes"], ["Source load", "heavy scans",
                                                                                "light, indexed"],
                            ["Needs", "nothing extra", "watermark"], ["Recovery", "run again",
                                                                      "never skip or repeat"]],
          col_w=[1.9, 2.4, 2.8], size=16, row_h=0.5)
para(s, X0, 4.6, 7.1, 1.4, ["**Illustration:** 1,000,000 source rows, 10 changed → full reads 1,000,000; "
                            "incremental reads 10."], size=18, fill="lt_amber", rounded=True)
for i, (t, b, col) in enumerate([("Full load · V1 medium", "130,760 rows · 19 tasks · PASS", "navy"),
                                 ("Incremental · 1 day", "+35 new, 40 updated → 16,666 → 16,701", "teal"),
                                 ("Rerun, no new data", "0 rows extracted → idempotent", "green")]):
    add_card(s, 8.0, 1.3 + i * 1.6, 4.7, 1.45, t, b, accent=col, body_size=18)

# ---- r_batch (B16)
s = rnew("r_batch", "Batch vs streaming: two processing models", SD,
         "Kleppmann & Riccomini (2026); 15_Execution_Evidence/04_streaming/streaming_demo_results.json",
         chips=["ACTUAL EVIDENCE"])
add_card(s, X0, 1.3, 5.95, 2.45, "Batch: bounded data, on a schedule",
         ["Accumulate, then process together", "Daily claims report, reconciliation",
          "Freshness = schedule (hourly ≈ 3,601 s)"], accent="navy", body_size=18)
add_card(s, 6.75, 1.3, 5.95, 2.45, "Streaming: unbounded data, per event",
         ["Process each event as it arrives", "Claim monitoring, fraud signals",
          "Measured here: p50 ≈ 30 ms (local log)"], accent="teal", body_size=18)
add_table(s, X0, 3.95, CONTENT_W, [["Criterion", "Batch", "Streaming", "CDC"],
                                   ["Trigger", "schedule", "event arrival", "DB commit log"],
                                   ["Complexity", "low", "broker, offsets", "slots, connector"],
                                   ["Recovery", "rerun from watermark", "replay offsets", "re-snapshot / replay"]],
          col_w=[2.5, 3.2, 3.2, 3.2], size=16, row_h=0.4)
add_callout(s, "Choose by the freshness the business needs, not by fashion.", y=5.85, h=0.65, size=18)

# ---- r_kafka (B19)
s = rnew("r_kafka", "Producer → Kafka → Consumer", SD,
         "Apache Kafka documentation — Introduction (kafka.apache.org/intro); streaming/event_contract.py")
pn = add_node(s, X0, 1.6, 1.9, 1.2, "script", "Producer", "app", size=18, sub_size=16)
tb = add_text(s, 2.95, 1.3, 5.75, 2.25, "", fill="lt_grey", rounded=True)
add_text(s, 3.05, 1.33, 5.5, 0.4, "topic insurance.claims.events", size=16, bold=True)
for r_i, ncell in enumerate((7, 5, 6)):
    yy = 1.8 + r_i * 0.55
    add_text(s, 3.05, yy, 0.6, 0.42, f"P{r_i}", size=16, bold=True, anchor="m")
    for c_i in range(ncell):
        add_text(s, 3.7 + c_i * 0.62, yy, 0.55, 0.42, str(c_i), size=16, align="c", anchor="m", fill="white",
                 line="blue")
connect(s, pn, tb, color="ink")
ga = add_node(s, 9.15, 1.3, 3.55, 1.0, "script", "Consumer group A", "→ staging", size=16, sub_size=16)
gb = add_node(s, 9.15, 2.55, 3.55, 1.0, "script", "Consumer group B", "→ dashboard", size=16, sub_size=16)
add_arrow(s, 8.7, 2.1, 9.15, 1.8, color="ink")
add_arrow(s, 8.7, 2.7, 9.15, 3.05, color="ink")
add_table(s, X0, 3.8, CONTENT_W, [["Term", "Meaning"], ["Topic / partition", "named stream; split for parallelism, "
                                                         "order kept per key"],
                                  ["Offset", "position of an event in a partition"],
                                  ["Consumer group", "consumers sharing the work of one topic"],
                                  ["Retention / replay", "events kept after reading; re-read from an older offset"]],
          col_w=[3.0, 9.1], size=16, row_h=0.42)
add_text(s, X0, 6.0, CONTENT_W, 0.45, "Kafka stores and delivers events; consumers do the cleaning and writing.",
         size=18, bold=True, color="red")

# ---- r_cdc (B21)
s = rnew("r_cdc", "Change Data Capture with Debezium", SD,
         "Debezium PostgreSQL connector docs (3.7); PostgreSQL docs — Logical Decoding; "
         "04_Data_Engineering_Fundamentals/streaming/cdc/samples/03_update.json (hand-written)")
add_flow(s, [("ui", "Claims app"), ("database", "PostgreSQL WAL"), ("service", "Debezium"),
             ("service", "Kafka topic"), ("script", "Consumer")], y=1.35, h=0.85, gap=0.45, size=16)
para(s, X0, 2.45, 5.8, 3.2, ["`wal_level = logical`, slot, `pgoutput`", "Snapshot first (`op = r`), then changes",
                             "`c` insert · `u` update · `d` delete", "Full `before` needs REPLICA IDENTITY FULL",
                             "Drop unused slots: they hold WAL"], size=18, bullets=True)
add_code(s, 6.55, 2.45, 6.15, 3.15, '''{"op": "u",
 "before": {"claim_status":
            "SUBMITTED"},
 "after":  {"claim_status":
            "UNDER_ASSESSMENT"},
 "source": {"table": "claims",
            "lsn": 24200000}}''', header="samples/03_update.json (trimmed)", size=16)
add_callout(s, "CDC = capture committed changes from the log. Status: connector syntax-checked only.", y=5.85,
            h=0.65, size=18)

# ---- r_orch (B23)
s = rnew("r_orch", "Why do we need orchestration?", SE, "Apache Airflow 2.10.5 docs — Core concepts")
add_card(s, X0, 1.3, 5.95, 3.1, "Manual: scripts + cron + memory",
         ["7 scripts started by hand or cron", "Order lives in someone's head", "Failures noticed late, no retry"],
         accent="red", body_size=18)
add_card(s, 6.75, 1.3, 5.95, 3.1, "Orchestrated: explicit and recoverable",
         ["Dependencies declared in code", "Schedule daily · retry 3×", "Stop downstream; status + logs in UI"],
         accent="green", body_size=18)
para(s, X0, 4.6, CONTENT_W, 1.0, "**It answers:** order, parallelism, failure handling, retry, schedule, monitoring.", size=18)
add_callout(s, "Airflow coordinates tools; it does not process the data itself.", y=5.85, h=0.65, size=18)

# ---- r_dag (B25)
s = rnew("r_dag", "DAG, task and dependency", SE,
         "Apache Airflow 2.10.5 docs — Core concepts, DAG Runs; 09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py")
for i, txt in enumerate(["**Directed:** A runs before B", "**Acyclic:** no loops; it ends",
                         "**Graph:** tasks + dependencies"]):
    para(s, X0 + i * 4.07, 1.3, 3.95, 0.8, txt, size=18, fill="lt_blue", rounded=True, anchor="m")
add_text(s, X0, 2.3, CONTENT_W, 0.45, "Project DAG `msig_04_main_ai_pipeline` (simplified)", size=18, bold=True)
d1 = add_flow(s, [("schedule", "incremental_extract"), ("schedule", "transform"), ("schedule", "quality_gate")],
              y=2.85, h=0.75, gap=0.6, size=16)
d2 = add_flow(s, [("schedule", "warehouse_publish"), ("schedule", "reconciliation"),
                  ("schedule", "commit_watermark")], y=4.0, h=0.75, gap=0.6, size=16)
ax, ay, aw, ah = (Emu(v).inches for v in (d1[-1].left, d1[-1].top, d1[-1].width, d1[-1].height))
bx, by, bw, bh = (Emu(v).inches for v in (d2[0].left, d2[0].top, d2[0].width, d2[0].height))
elbow(s, ax + aw / 2, ay + ah, bx + bw / 2, by, ay + ah + 0.2)
para(s, X0, 5.0, CONTENT_W, 0.5, "**Parallel:** `profile` · `great_expectations` · `batch_metrics` → "
     "`anomaly_inference`", size=18)
para(s, X0, 5.55, CONTENT_W, 0.5, "**On FAIL:** `quarantine_batch` → `create_incident` → `llm_diagnosis` → "
     "`human_review`", size=18, color="red")
add_legend(s, ["schedule"], y=6.2)

# ---- r_airflow (B27)
s = rnew("r_airflow", "Airflow in our project: real runs", SE,
         "15_Execution_Evidence/screenshots/airflow_dags_list.png; "
         "15_Execution_Evidence/09_airflow/airflow_validation_matrix.json", chips=["AIRFLOW UI", "ACTUAL EVIDENCE"])
s.shapes.add_picture(str(ROOT / "15_Execution_Evidence/screenshots/airflow_dags_list.png"), Inches(X0),
                     Inches(1.35), width=Inches(6.1))
add_text(s, X0, 4.9, 6.1, 0.8, "5 project DAGs · Airflow 2.10.5 · LocalExecutor · UI at 127.0.0.1:8080", size=18)
add_table(s, 7.0, 1.3, 5.7, [["Validation scenario", "Result"], ["msig_01_basic_etl", "success"],
                             ["msig_02 with / without changes", "success"], ["msig_03_data_quality", "success"],
                             ["msig_04 main run, retry", "success"], ["msig_04 quality gate blocked",
                                                                      "failed (expected)"],
                             ["msig_04 technical failure", "failed (expected)"], ["msig_04 safe rerun", "success"],
                             ["msig_05_model_training", "success"]], col_w=[3.7, 2.0], size=16, row_h=0.45,
          highlight_rows=[5, 6])
add_callout(s, "Validation matrix: 10 / 10 as expected — the failures were planned tests.", y=5.85, h=0.65,
            size=18, fill="green")

# ---- r_ai (B29)
s = rnew("r_ai", "Three roles of AI in Data Engineering", SF,
         "README.md; 01_Architecture/architecture_overview.md; data_flow_and_security_boundaries.md")
for i, (t, b, col) in enumerate([
        ("Build faster", ["**AI-assisted** engineering", "When: development", "SQL, Python, docs, tests", "M2"],
         "blue"),
        ("Process smarter", ["**AI-enabled** pipelines", "When: runtime", "`anomaly_inference`, risk class",
                             "M3 · M5"], "purple"),
        ("Operate better", ["**AI-powered** DataOps", "When: incidents", "`llm_diagnosis` + human review",
                            "M4 · M5"], "teal")]):
    add_card(s, X0 + i * 4.07, 1.3, 3.95, 3.4, t, b, accent=col, body_size=18)
para(s, X0, 4.95, CONTENT_W, 1.5, ["**Not AI:** SQL, scheduling, DQ rules, Kafka, watermarks.",
                                   "Every AI output gets human review; only sanitized metadata leaves the laptop."],
     size=18, fill="lt_amber", rounded=True)

# ---- r_arch (B32)
s = rnew("r_arch", "End-to-end insurance training architecture", SG,
         "01_Architecture/architecture_overview.md; deployment_topology.md; PROJECT_STATUS.md; 12_Application/app.py")
add_callout(s, "ORCHESTRATION · Apache Airflow 2.10.5 · 5 DAGs", y=1.3, h=0.5, size=18)
a1 = add_flow(s, [("database", "Synthetic data", "11 tables"), ("database", "source", "PostgreSQL"),
                  ("script", "Incremental", "watermark"), ("database", "staging", "raw → stg")],
              y=2.0, h=1.0, gap=0.45, size=16, sub_size=16)
a2 = add_flow(s, [("script", "Quality gate", "rules + GX"), ("model", "AI detect", "anomaly, risk"),
                  ("database", "warehouse", "dims, facts"), ("ui", "Consumption", "Streamlit, BI")],
              y=3.4, h=1.0, gap=0.45, size=16, sub_size=16)
ax, ay, aw, ah = (Emu(v).inches for v in (a1[-1].left, a1[-1].top, a1[-1].width, a1[-1].height))
bx, by, bw, bh = (Emu(v).inches for v in (a2[0].left, a2[0].top, a2[0].width, a2[0].height))
elbow(s, ax + aw / 2, ay + ah, bx + bw / 2, by, ay + ah + 0.2)
add_text(s, X0, 4.65, CONTENT_W, 0.5, "**MONITORING** · monitoring schema → Prometheus → Grafana (5 dashboards)",
         size=18, fill="lt_amber", anchor="m")
add_text(s, X0, 5.25, CONTENT_W, 0.5, "**GOVERNANCE** · roles · PII masking · audit log · human review", size=18,
         fill="lt_red", anchor="m")
add_text(s, X0, 5.9, CONTENT_W, 0.55, "Executed: batch, Airflow, monitoring, local event log. Not run: Kafka, "
         "Debezium, Docker, Supabase.", size=18, color="grey")

# ---- r_lab (B34)
s = rnew("r_lab", "M1 hands-on: what you will run and observe", SG,
         "17_Praktikum/M1_Fundamentals/LAB.md; 17_Praktikum/cek.py; 03_Database_Setup; 04_Data_Engineering_Fundamentals",
         chips=["TERMINAL / CLI"])
add_table(s, X0, 1.3, CONTENT_W, [["#", "Step", "Run", "Observe"],
                                  ["1", "Environment", "`17_Praktikum/00_Persiapan/cek_lingkungan.py`", "DB ready"],
                                  ["2", "Source load", "`step03_load_source_data.py --version v1 --size medium`",
                                   "130,760 rows"],
                                  ["3", "Full load", "`step04_full_load.py`", "19 tasks, PASS"],
                                  ["4", "Incremental", "`step05_incremental_load.py --simulate 1 --rerun`",
                                   "rerun extracts 0"],
                                  ["5", "Streaming", "`streaming/run_streaming_demo.py`", "no loss, no dups"],
                                  ["6", "M1.4 + worksheet", "`latihan/m1_watermark.py` · `m1_arsitektur.md`",
                                   "cek.py M1"]],
          col_w=[0.5, 2.3, 6.4, 2.9], size=16, row_h=0.52)
para(s, X0, 5.2, CONTENT_W, 1.3, ["**20 min:** steps 1–4 trainer demo (DB prepared) · 5 quick demo · "
                                  "6 participants.", "**Output:** Pipeline Architecture Overview."], size=18,
     fill="lt_green", rounded=True)

# ---- r_kc (B36 + kc_inc + kc_st)
s = knowledge_check_slide(d, "Knowledge check", SH, [
    "Why can a timestamp-only watermark lose rows even though every query succeeds?",
    "A run fails at warehouse_publish. What happens to the watermark and the next run?",
    "Reconciliation is PASS. Does that prove no source row was missed?",
    "The consumer crashes after writing 40 events, before committing. What happens?",
    "Why must the outbox row be written in the same transaction as the claim row?",
    "What is the difference between an Airflow DAG and a task?"])
add_slidenum(s)
NEW["r_kc"] = R_["r_kc"] = s
set_notes(s, notes(
    tujuan="Mengecek pemahaman inti M1: watermark, commit rule, rekonsiliasi, offset, outbox, DAG vs task.",
    pembuka="Tampilkan satu per satu; minta 1–2 peserta menjawab dengan kata-kata sendiri dan menunjuk slide buktinya.",
    penjelasan="Kunci jawaban dan pembahasan ada di M1_Trainer_Teaching_Guide.md bagian Knowledge check (trainer only "
               "— tidak ikut paket peserta). Pertanyaan tambahan untuk diskusi (dari versi deck yang lebih panjang) "
               "juga ada di sana.",
    tanya="Untuk Q2 dan Q4 minta peserta menyebut angka dari evidence (Scenario D, crash test).",
    miskonsepsi="Menjawab dengan definisi hafalan tanpa contoh dari proyek. Minta selalu satu contoh nyata.",
    transisi="", durasi=""))

# ---- r_end (B35 + bridge B36)
s = rnew("r_end", "Key takeaways and next: M2", SH, "M1 syllabus; 17_Praktikum/M1_Fundamentals/latihan/m1_arsitektur.md")
add_table(s, X0, 1.3, CONTENT_W, [["Question", "M1 answer"], ["Where does data originate?", "operational systems → "
                                                               "`source` schema"],
                                  ["How is it collected and transformed?", "incremental extract → staging → quality gate"],
                                  ["When should it be processed?", "batch or streaming, by freshness need"],
                                  ["How are tasks coordinated?", "Airflow DAGs, tasks, dependencies"],
                                  ["Where can AI help?", "build faster · process smarter · operate better"]],
          col_w=[4.6, 7.5], size=18, row_h=0.52)
add_text(s, X0, 4.6, CONTENT_W, 0.5, "**Official M1 output:** Pipeline Architecture Overview", size=20)
add_callout(s, "Next — M2: AI-Assisted SQL. AI helps write, review and optimise the SQL in these pipelines.",
            y=5.4, h=1.0, size=18)
set_notes(s, notes(
    tujuan="Merangkum lima pertanyaan inti pipeline dan menjembatani ke M2.",
    pembuka="Minta peserta menjawab satu pertanyaan dengan contoh dari run mereka sendiri.",
    penjelasan="Lima pertanyaan yang harus dijawab setiap pipeline: dari mana data berasal (sistem operasional → "
               "schema source), bagaimana dikumpulkan dan ditransformasi (incremental extract, staging, ETL/ELT, "
               "quality gate), kapan diproses (batch atau streaming sesuai kebutuhan freshness), bagaimana task "
               "dikoordinasikan (Airflow DAG), dan di mana AI membantu (build faster, process smarter, operate "
               "better). Output resmi M1: Pipeline Architecture Overview di m1_arsitektur.md.",
    tanya="Bagian mana dari pipeline yang menurut Anda paling sering salah di tempat kerja?",
    transisi="", durasi=""))

# ---- r_refs (B37)
s = rnew("r_refs", "References", "REFERENCES · OPTIONAL", "Full list with URLs: M1_Reference_Register.md")
refs_l = ["[1] Reis & Housley (2022). Fundamentals of Data Engineering. O'Reilly.",
          "[2] Kleppmann & Riccomini (2026). Designing Data-Intensive Applications, 2nd ed.",
          "[3] Kimball & Ross (2013). The Data Warehouse Toolkit, 3rd ed. Wiley.",
          "[4] Akidau et al. (2015). The Dataflow Model. PVLDB 8(12).",
          "[5] Apache Airflow 2.10.5 docs — Architecture; DAG Runs.",
          "[6] Apache Airflow 2.10.5 docs — Data-aware scheduling.",
          "[7] Apache Kafka — Introduction."]
refs_r = ["[8] Debezium — PostgreSQL connector (3.7 stable).",
          "[9] PostgreSQL docs — Logical Decoding Concepts.",
          "[10] Richardson — Pattern: Transactional outbox.",
          "[11] Google Cloud — Managed Service for Apache Airflow.",
          "[12] Pentaho docs — transformations and jobs.",
          "[13] Project: 01_Architecture, 15_Execution_Evidence, PROJECT_STATUS.md."]
para(s, X0, 1.3, 5.95, 5.2, refs_l, size=16, para_space=8)
para(s, 6.75, 1.3, 5.95, 5.2, refs_r, size=16, para_space=8)
set_notes(s, notes(
    tujuan="Daftar sumber untuk pendalaman.",
    pembuka="Slide referensi tidak perlu dipresentasikan.",
    penjelasan="Semua referensi eksternal diverifikasi (lihat M1_Reference_Register.md untuk URL, versi, dan klaim "
               "yang didukung). Angka proyek berasal dari 15_Execution_Evidence dan query read-only 13 Desember 2026.",
    tanya="—", transisi="", durasi=""))

# ---- cover: tipografi
for sh in B[1].shapes:
    if sh.has_text_frame:
        for p_ in sh.text_frame.paragraphs:
            for r_ in p_.runs:
                if r_.font.size is not None and 13 <= r_.font.size.pt < 16:
                    r_.font.size = Pt(16)

# ---- notes: salin notes baseline ke slide rebuild
for key, bno in (("r_problem", 3), ("r_de", 4), ("r_life", 6), ("r_layers", 8), ("r_etl", 10),
                 ("r_transform", 11), ("r_star", 12), ("r_full", 13), ("r_batch", 16), ("r_kafka", 19),
                 ("r_cdc", 21), ("r_orch", 23), ("r_dag", 25), ("r_airflow", 27), ("r_ai", 29), ("r_arch", 32),
                 ("r_lab", 34)):
    base_notes(R_[key], B[bno])

# ---- penggabungan: inti notes slide yang dihapus → slide tujuan
for tgt, src in ((R_["r_life"], B[5]), (R_["r_life"], B[7]), (R_["r_layers"], B[9]),
                 (NEW["wm_ties"], NEW["wm_basics"]), (NEW["wm_lag"], NEW["wm_upper"]),
                 (NEW["wm_commit_code"], B[14]), (NEW["upsert"], NEW["idem"]), (NEW["recon"], NEW["recap"]),
                 (NEW["demo_inc"], NEW["context"]), (R_["r_batch"], B[17]), (R_["r_kafka"], B[18]),
                 (NEW["st_outbox"], B[20]), (NEW["st_cdc"], B[22]), (R_["r_orch"], B[24]),
                 (R_["r_airflow"], B[26]), (R_["r_airflow"], B[28]), (R_["r_ai"], B[30]), (R_["r_ai"], B[31]),
                 (R_["r_arch"], B[33])):
    absorb(tgt, src)

set_field(NEW["demo_inc"], "LANGKAH LANJUTAN", "Setelah demo, peserta mengerjakan Latihan M1.4 di "
          "17_Praktikum/M1_Fundamentals/latihan/m1_watermark.py (dicek dengan python 17_Praktikum/cek.py M1).")
set_field(NEW["demo_st"], "LANGKAH LANJUTAN", "Opsional: python "
          "04_Data_Engineering_Fundamentals/streaming/cdc/debezium_consumer.py --samples (parser CDC pada 6 sampel "
          "buatan tangan).")
FINAL = [("cover", B[1]), ("r_plan", R_["r_plan"]), ("r_problem", R_["r_problem"]), ("r_de", R_["r_de"]),
         ("r_life", R_["r_life"]), ("r_layers", R_["r_layers"]), ("contract", NEW["contract"]),
         ("config", NEW["config"]), ("r_etl", R_["r_etl"]), ("r_transform", R_["r_transform"]),
         ("ipo_batch", NEW["ipo_batch"]), ("r_star", R_["r_star"]), ("r_full", R_["r_full"]),
         ("wm_ties", NEW["wm_ties"]), ("wm_code", NEW["wm_code"]), ("wm_lag", NEW["wm_lag"]),
         ("wm_late", NEW["wm_late"]), ("wm_commit_code", NEW["wm_commit_code"]), ("upsert", NEW["upsert"]),
         ("recon", NEW["recon"]), ("demo_inc", NEW["demo_inc"]), ("r_batch", R_["r_batch"]),
         ("r_kafka", R_["r_kafka"]), ("st_ipo", NEW["st_ipo"]), ("st_offset", NEW["st_offset"]),
         ("st_crash", NEW["st_crash"]), ("st_outbox", NEW["st_outbox"]), ("r_cdc", R_["r_cdc"]),
         ("st_cdc", NEW["st_cdc"]), ("demo_st", NEW["demo_st"]), ("r_orch", R_["r_orch"]), ("r_dag", R_["r_dag"]),
         ("r_airflow", R_["r_airflow"]), ("r_ai", R_["r_ai"]), ("r_arch", R_["r_arch"]), ("r_lab", R_["r_lab"]),
         ("r_kc", R_["r_kc"]), ("r_end", R_["r_end"]), ("r_refs", R_["r_refs"])]
assert len(FINAL) <= 40

DUR = {"cover": "0,5", "r_plan": "1", "r_problem": "2", "r_de": "1,5", "r_life": "2", "r_layers": "3",
       "contract": "1,5", "config": "1,5", "r_etl": "1,5", "r_transform": "1,5", "ipo_batch": "2", "r_star": "2",
       "r_full": "1,5", "wm_ties": "2", "wm_code": "2", "wm_lag": "2", "wm_late": "1,5", "wm_commit_code": "2",
       "upsert": "2", "recon": "2", "demo_inc": "3", "r_batch": "2", "r_kafka": "2,5", "st_ipo": "1,5",
       "st_offset": "1,5", "st_crash": "1,5", "st_outbox": "2", "r_cdc": "2", "st_cdc": "1,5", "demo_st": "2,5",
       "r_orch": "2", "r_dag": "2,5", "r_airflow": "2,5", "r_ai": "2", "r_arch": "2", "r_lab": "20", "r_kc": "3",
       "r_end": "1", "r_refs": "0"}
assert abs(sum(float(v.replace(",", ".")) for v in DUR.values()) - 90) < 0.01
TRANS = {
    "cover": "Mari lihat apa yang akan kita capai dalam 90 menit.",
    "r_plan": "Kita mulai dari masalah bisnis, bukan dari tool.",
    "r_problem": "Siapa yang menjembatani sistem operasional dan kebutuhan bisnis ini? Data Engineering.",
    "r_de": "Pekerjaan itu mengikuti sebuah lifecycle dari data dibuat sampai dipakai.",
    "r_life": "Di proyek, lifecycle ini diwujudkan dalam tiga layer database.",
    "r_layers": "Bagaimana pipeline tahu bentuk tabel sumber yang benar? Data contract.",
    "contract": "Kontrak menentukan bentuk data; config menentukan perilaku pipeline dan hak akses.",
    "config": "Di mana transformasi dijalankan: sebelum load atau di dalam target? ETL vs ELT.",
    "r_etl": "Seperti apa transformasi itu pada data nyata kita?",
    "r_transform": "Sekarang lihat satu batch run utuh: file dan function mana yang bekerja di tiap tahap.",
    "ipo_batch": "Data bersih dimodelkan menjadi star schema. Apa arti satu baris fakta?",
    "r_star": "Berapa banyak data yang diproses setiap run? Full vs incremental.",
    "r_full": "Incremental butuh watermark. Jebakan pertama: timestamp yang sama (ties).",
    "wm_ties": "Bagaimana etl.py menuliskannya, dan seberapa sering ties terjadi di data kita?",
    "wm_code": "Apa arti :upper? Itu batas atas dengan safety lag.",
    "wm_lag": "Safety lag tidak menangkap semua data terlambat. Apa pilihan lainnya?",
    "wm_late": "Kapan watermark baru boleh disimpan? Hanya setelah sukses.",
    "wm_commit_code": "Kalau run diulang setelah gagal, bagaimana warehouse tidak dobel? Upsert idempoten.",
    "upsert": "Bagaimana kita membuktikan tidak ada baris hasil extract yang hilang? Rekonsiliasi.",
    "recon": "Mari lihat semua ini berjalan dalam demo incremental.",
    "demo_inc": "Section D: kapan data harus diproses — batch atau streaming?",
    "r_batch": "Streaming butuh broker. Mari kenali Producer → Kafka → Consumer.",
    "r_kafka": "Sekarang petakan peran ini ke file nyata di proyek.",
    "st_ipo": "Kapan consumer menyimpan offset? Urutan ini menentukan hilang atau dobel.",
    "st_offset": "Apakah benar tidak hilang dan tidak dobel? Lihat bukti crash test.",
    "st_crash": "Bagaimana event masuk ke log tanpa dual write? Transactional outbox.",
    "st_outbox": "Bagaimana jika aplikasi tidak bisa diubah? Change Data Capture.",
    "r_cdc": "Bagaimana consumer CDC di proyek memproses envelope ini?",
    "st_cdc": "Mari lihat demo streaming yang benar-benar dieksekusi.",
    "demo_st": "Section E: siapa yang mengatur urutan semua task ini? Orkestrasi.",
    "r_orch": "Airflow memodelkan urutan itu sebagai DAG.",
    "r_dag": "Bagaimana DAG ini berjalan di proyek kita? Bukti nyata dari Airflow.",
    "r_airflow": "Fondasi sudah lengkap. Di mana AI masuk?",
    "r_ai": "Semua komponen digabung dalam satu arsitektur end-to-end.",
    "r_arch": "Sekarang giliran Anda menjalankannya.",
    "r_lab": "Cek pemahaman sebelum menutup modul.",
    "r_kc": "Rangkuman dan jembatan ke M2.",
    "r_end": "Referensi untuk pendalaman ada di slide terakhir dan di Reference Register.",
    "r_refs": "—"}
for key, sl in FINAL:
    set_field(sl, "TRANSISI", TRANS[key])
    set_field(sl, "DURASI", f"{DUR[key]} menit")
    t = ntext(sl)
    set_notes(sl, "\n\n".join(p for p in t.split("\n\n") if p.strip() and p.strip() not in ("TRANSISI:",
                                                                                             "DURASI:")))
    # urutan: pastikan TRANSISI dan DURASI di akhir
    paras = ntext(sl).split("\n\n")
    tail = [p for p in paras if p.startswith(("TRANSISI:", "DURASI:"))]
    set_notes(sl, "\n\n".join([p for p in paras if not p.startswith(("TRANSISI:", "DURASI:"))] + tail))

# ---- tipografi seragam: run 13–15.9 pt (badan teks, sub-label, header kode, langkah demo) → 16 pt.
# Yang tetap < 16: label section 11, footer Source 10, chip/legend/label panah ≤ 12 (diizinkan ADDENDUM 3).
keep = {id(sl) for _, sl in FINAL}
for _, sl in FINAL[1:]:
    for sh in sl.shapes:
        paras_ = []
        if sh.has_text_frame:
            paras_ = sh.text_frame.paragraphs
        elif getattr(sh, "has_table", False) and sh.has_table:
            paras_ = [p_ for row in sh.table.rows for c_ in row.cells for p_ in c_.text_frame.paragraphs]
        for p_ in paras_:
            for r_ in p_.runs:
                if r_.font.size is not None and 13 <= r_.font.size.pt < 16:
                    r_.font.size = Pt(16)

for _, sl in FINAL[1:]:
    for sh in sl.shapes:
        if sh.has_text_frame and abs(Emu(sh.height).inches - 0.38) < 0.01 and sh.text_frame.paragraphs[0].runs \
                and (sh.text_frame.paragraphs[0].runs[0].font.name or "") == "Menlo":
            tf_ = sh.text_frame
            tf_.margin_top = tf_.margin_bottom = 0
            tf_.word_wrap = False

# ============================================================================================ order
for sl in list(d.slides):
    if id(sl) not in keep:
        d.delete(sl)
ORDER = [sl for _, sl in FINAL]
assert len(ORDER) == len(d.slides), (len(ORDER), len(d.slides))
for i, sl in enumerate(ORDER):
    d.move(sl, i)
KEY_OF = {id(sl): k for k, sl in FINAL}

# nomor slide statis (PowerPoint memperbarui field saat render; nilai cache disetel agar konsisten)
for i, sl in enumerate(d.slides, 1):
    for sh in sl.shapes:
        if "Slide Number" in sh.name:
            for t in sh._element.iter(qn("a:t")):
                t.text = str(i)

# ---- slide 34 (hands-on) teks rujukan nomor slide: tidak ada. Slide 2/notes merujuk judul, bukan nomor.

out = d.save(OUT)

# ============================================================================================ manifest
STATUS_OPT = {"References"}
ORIGIN = {"cover": 1, "r_plan": 2, "r_problem": 3, "r_de": 4, "r_life": 6, "r_layers": 8, "r_etl": 10,
          "r_transform": 11, "r_star": 12, "r_full": 13, "r_batch": 16, "r_kafka": 19, "r_cdc": 21, "r_orch": 23,
          "r_dag": 25, "r_airflow": 27, "r_ai": 29, "r_arch": 32, "r_lab": 34, "r_kc": 36, "r_end": 35,
          "r_refs": 37}
man = []
for i, sl in enumerate(d.slides, 1):
    t = slide_title(sl).replace("\n", " ")
    sec = ""
    for sh in sl.shapes:
        if sh.has_text_frame and abs(Emu(sh.top).inches - 0.2) < 0.02 and Emu(sh.left).inches < 1:
            sec = sh.text_frame.text
            break
    key = KEY_OF.get(id(sl))
    base_no = ORIGIN.get(key)
    nt = sl.notes_slide.notes_text_frame.text if sl.has_notes_slide else ""
    dur = ""
    for line in nt.splitlines():
        if line.startswith("DURASI:"):
            dur = line.split(":", 1)[1].strip()
    man.append({"no": i, "title": t, "section": sec, "new_key": key, "baseline_no": base_no,
                "optional": any(t.startswith(p) for p in STATUS_OPT) or "OPTIONAL" in sec,
                "duration": dur, "notes": nt, "text": slide_text(sl)})
MANIFEST.write_text(json.dumps(man, indent=1, ensure_ascii=False))
print(f"wrote {out.relative_to(ROOT)} · {len(man)} slides · manifest {MANIFEST.relative_to(ROOT)}")

# ---- Indonesian deck (ADDENDUM): layout identik, teks slide dari build/id_translations.json, notes tidak berubah
from translate_deck import build_id  # noqa: E402

ID_PATH = ROOT / "18_M1_Presentation" / "M1_Data_Engineering_Fundamentals_MSIG_ID.pptx"
build_id(OUT, HERE / "id_translations.json", ID_PATH)
print(f"wrote {ID_PATH.relative_to(ROOT)}")
