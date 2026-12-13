"""build_M2.py — regenerate deck M2 (AI-Assisted SQL Engineering) dari baseline + enhancement.

Input : 18_M2_Presentation/build/baseline/M2_AI_Assisted_SQL_Engineering_MSIG.pptx (deck sebelum enhancement, JANGAN diubah)
Output: 18_M2_Presentation/M2_AI_Assisted_SQL_Engineering_MSIG.pptx (deck resmi; selalu ditulis ulang dari baseline)
Jalankan dari root repo dengan python3 sistem (python-pptx >= 1.0):
    python3 18_M2_Presentation/build/build_M2.py

Isi enhancement (spec §9 M2):
  * metadata pipeline Inspector → internal metadata → sanitization → approved metadata → prompt (diagram IPO) + kode sanitize()
  * restricted execution (role, READ ONLY transaction, statement_timeout, ROLLBACK, guard Streamlit) + kode jalankan_readonly()
  * "executes ≠ correct": worked example (WORKED_EXAMPLES D, SQL ILLUSTRATIVE, hasil eksekusi nyata) + 7 case slide
    (Business Question → Wrong SQL → Wrong Result → Correct SQL → Correct Result) dengan sample table kecil ILLUSTRATIVE
    (BUKAN kunci 17_Praktikum/M2_AI_Assisted_SQL/kunci/)
  * cek.py cek_m2: alur PASS/FAIL, potongan kode, output aktual, keterbatasan jujur; Streamlit M2 AI-SQL Validation
    sebagai enhanced per-group validation
  * 3 demo slide (format spec §11), 2 knowledge check (jawaban di M2_Trainer_Teaching_Guide.md), context chips
Slide lama 21 (contoh AI SQL = solusi M2.2 + angka basi) dan 25 (SQL benar fan-out = kunci M2.3a) dihapus/diganti.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "18_Presentation_Tools"))

from msig_deck import (X0, CONTENT_W, Deck, add_arrow, add_callout, add_card, add_chip, add_code, add_legend, add_node,  # noqa: E402
                       add_table, add_text, connect, demo_slide, knowledge_check_slide, replace_in_slide,
                       set_notes, slide_title)

BASE = HERE / "baseline" / "M2_AI_Assisted_SQL_Engineering_MSIG.pptx"
OUT = ROOT / "18_M2_Presentation" / "M2_AI_Assisted_SQL_Engineering_MSIG.pptx"

SEC_D = "D. SECURE DATABASE UNDERSTANDING"
SEC_E = "E. WRITE — GENERATE SQL"
SEC_F = "F. REVIEW — EXECUTES ≠ CORRECT"
SEC_FV = "F. REVIEW — VALIDATE SQL"
SEC_J = "J. PRACTICAL BRIDGE"


# ------------------------------------------------------------------------------------------- helper lokal
def top_chips(s, labels, y=0.12):
    """Chip konteks/evidence rata kanan di baris label section (di atas judul)."""
    x = 12.7
    for lab in reversed(labels):
        w = max(1.2, 0.105 * len(lab) + 0.35)
        x -= w
        add_chip(s, x, y, lab, w=w, size=11)
        x -= 0.1


def strip(s, x, y, w, text, fill, h=0.34, size=14):
    """Header strip berwarna (mis. '✗ Wrong SQL')."""
    return add_text(s, x, y, w, h, text, size=size, bold=True, color="white", fill=fill, anchor="m", inset=0.06)


def code_h(code: str) -> float:
    """Tinggi blok kode 16 pt (tanpa header) untuk n baris."""
    return max(1.62, 0.26 + len(code.rstrip("\n").split("\n")) * 0.27)


def append_notes(slide, extra: str):
    """Tambahkan paragraf ke speaker notes lama."""
    cur = slide.notes_slide.notes_text_frame.text.rstrip()
    set_notes(slide, cur + "\n\n" + extra.strip())


def caption(s, x, y, w, text):
    add_text(s, x, y, w, 0.28, text, size=13, bold=True, color="grey", font="Menlo")


# ------------------------------------------------------------------------------------------- case slide
def case_slide(deck, title, *, question, tables, wrong_sql, wrong_hl, wrong_res, wrong_note, right_sql, right_hl,
               right_res, right_note, evidence, source, optional=False, notes=""):
    """Satu kasus 'executes ≠ correct': kiri = pertanyaan bisnis + sample tables kecil; kanan = SQL salah + hasil
    salah (merah) di atas, SQL benar + hasil benar (hijau) di bawah. Semua ILLUSTRATIVE (toy data)."""
    sec = SEC_F + ("   ·   OPTIONAL" if optional else "")
    s = deck.new_slide(title, sec, source=source)
    # kiri: pertanyaan + data
    add_text(s, X0, 1.3, 3.9, 0.3, "BUSINESS QUESTION", size=12, bold=True, color="blue", spacing=100)
    add_text(s, X0, 1.6, 3.9, 0.95, question, size=15, fill="lt_blue", rounded=True, anchor="m")
    add_chip(s, X0, 2.66, "ILLUSTRATIVE EXAMPLE", w=2.45, size=11)
    add_text(s, 3.12, 2.66, 1.4, 0.32, "sample data", size=12, italic=True, color="grey", anchor="m")
    y = 3.06
    for tab in tables:
        if tab.get("side_by_side"):
            x = X0
            hmax = 0
            for t in tab["items"]:
                caption(s, x, y, t["w"], t["name"])
                add_table(s, x, y + 0.28, t["w"], t["rows"], col_w=t.get("col_w"), size=15, row_h=0.32)
                hmax = max(hmax, 0.28 + 0.32 * len(t["rows"]))
                x += t["w"] + 0.2
            y += hmax + 0.12
        else:
            caption(s, X0, y, tab["w"], tab["name"])
            add_table(s, X0, y + 0.28, tab["w"], tab["rows"], col_w=tab.get("col_w"), size=15, row_h=0.32)
            y += 0.28 + 0.32 * len(tab["rows"]) + 0.12
    # evidence (proyek) di bawah kiri
    assert y <= 5.78, f"tabel kasus terlalu tinggi: {y:.2f}"
    add_text(s, X0, 5.75, 3.9, 0.8, evidence, size=13, fill="lt_amber", rounded=True, anchor="m")
    # kanan: wrong / right
    xc, wc, xr, wr = 4.7, 5.3, 10.1, 2.6
    yw = 1.3
    hw = code_h(wrong_sql)
    strip(s, xc, yw, wc, "✗  Wrong SQL — runs without any error", "red")
    strip(s, xr, yw, wr, "Wrong result", "red")
    add_code(s, xc, yw + 0.34, wc, hw, wrong_sql, highlight=wrong_hl, size=16)
    _result(s, xr, yw + 0.34, wr, hw, wrong_res, wrong_note, "lt_red")
    yr = yw + 0.34 + hw + 0.14
    hr = code_h(right_sql)
    strip(s, xc, yr, wc, "✓  Correct SQL", "green")
    strip(s, xr, yr, wr, "Correct result", "green")
    add_code(s, xc, yr + 0.34, wc, hr, right_sql, highlight=right_hl, size=16)
    _result(s, xr, yr + 0.34, wr, hr, right_res, right_note, "lt_green")
    assert yr + 0.34 + hr <= 6.58, f"case slide '{title}' terlalu tinggi: {yr + 0.34 + hr:.2f}"
    set_notes(s, notes)
    return s


def _result(s, x, y, w, h, rows, note, fill):
    add_text(s, x, y, w, h, "", fill=fill)
    lens = [max(len(str(r[j])) for r in rows) + 1 for j in range(len(rows[0]))]
    cw = [(w - 0.16) * n / sum(lens) for n in lens]
    add_table(s, x + 0.08, y + 0.08, w - 0.16, rows, col_w=cw, size=15, row_h=0.34, header_fill="grey")
    ty = y + 0.16 + 0.34 * len(rows)
    add_text(s, x + 0.08, ty, w - 0.16, max(0.3, y + h - ty - 0.04), note, size=13, color="ink")


# =========================================================================================== build
def build() -> Path:
    d = Deck(BASE)
    old = d.slides  # urutan baseline (index 0 = slide 1)
    assert len(old) == 38, f"baseline berubah: {len(old)} slide"
    S = {i + 1: s for i, s in enumerate(old)}  # nomor baseline → slide
    assert slide_title(S[21]).startswith("Worked example") and slide_title(S[25]).startswith("Fixing the fan-out")

    new = {}  # nama → slide baru (urutan final ditentukan di ORDER)

    # --------------------------------------------------------------- D1 metadata pipeline (IPO)
    s = d.new_slide("The metadata pipeline: from database catalog to AI prompt", SEC_D,
                    source="Project: 05_AI_Assisted_SQL/step06_extract_metadata.py (extract, sanitize, leak_check); "
                           "17_Praktikum/M2_AI_Assisted_SQL/buat_prompt.py; 15_Execution_Evidence/05_sql/"
                           "metadata_extraction_report.json")
    top_chips(s, ["TERMINAL / CLI", "ACTUAL EVIDENCE"])
    nodes = [("database", "Live catalog", "pg_catalog"),
             ("script", "Inspector", "step06 extract()"),
             ("file", "Internal metadata", "outputs/internal/"),
             ("script", "Sanitization", "sanitize() leak_check()"),
             ("file", "Approved metadata", "ai_workspace/ approved_metadata"),
             ("script", "Prompt builder", "buat_prompt.py")]
    w, gap, y = 1.72, 0.356, 1.45
    shp = []
    for i, (k, lab, sub) in enumerate(nodes):
        shp.append(add_node(s, X0 + i * (w + gap), y, w, 1.3, k, lab, sub, size=15, sub_size=11))
    for a, b in zip(shp, shp[1:]):
        connect(s, a, b, color="navy")
    descr = [("INPUT", "Structure of schemas source + warehouse; no rows"),
             ("PROCESS", "Runs as a catalog-only role; row SELECT → DENIED"),
             ("OUTPUT", "Full copy incl. comments + identity columns — never for AI"),
             ("PROCESS", "Allowlist, drop comments + 4 identity columns, redact secrets, scan"),
             ("OUTPUT", "24 objects · 299 columns · 28 relationships · leak check CLEAN"),
             ("DESTINATION", "Prompt with 3 tables only; you paste it into the AI")]
    for i, (tag, txt) in enumerate(descr):
        x = X0 + i * (w + gap)
        add_text(s, x, 2.9, w, 0.3, tag, size=12, bold=True, color="teal", align="c", spacing=50)
        add_text(s, x, 3.2, w, 1.75, txt, size=15, fill="light", align="c", anchor="m", inset=0.06)
    add_text(s, X0, 5.1, 7.6, 0.85,
             "**Who runs it:** a person in the terminal (`python 05_AI_Assisted_SQL/step06_extract_metadata.py`, "
             "then `buat_prompt.py`). No script calls an AI; the AI never connects to the database.",
             size=15, fill="lt_amber", rounded=True, anchor="m")
    add_text(s, 8.4, 5.1, 4.3, 0.85, "Internal ≠ approved: only the approved copy may enter `ai_workspace/`.",
             size=15, bold=True, color="white", fill="navy", rounded=True, anchor="m", align="c")
    add_legend(s, ["database", "script", "file"], y=6.15)
    set_notes(s, """
TUJUAN: Peserta melihat seluruh perjalanan metadata dalam satu gambar sebelum masuk ke detail tiap langkah.

CARA MEMBUKA: "Slide sebelumnya membedakan metadata dan data. Sekarang: bagaimana metadata itu sampai ke AI tanpa membawa data?"

PENJELASAN (baca dari kiri ke kanan, pakai baris INPUT/PROCESS/OUTPUT):
1) Live catalog = katalog PostgreSQL (pg_catalog) untuk schema source dan warehouse. Isinya struktur, bukan baris.
2) Inspector (SQLAlchemy) dijalankan oleh step06_extract_metadata.py, fungsi extract(). Sesi turun ke role msig_metadata_preparer yang hanya punya USAGE schema, tanpa SELECT tabel. Script membuktikan SELECT baris DITOLAK database (denied_row_access).
3) Internal metadata (outputs/internal/) = salinan lengkap termasuk komentar dan kolom identitas. Ini untuk engineer, tidak untuk AI.
4) sanitize() membuat salinan approved: hanya tabel allowlist, komentar dibuang, 4 kolom identitas dim_customer dibuang, pola rahasia di-redact; leak_check() memindai DSN, IP, API key, nama DB, email.
5) Approved metadata (ai_workspace/approved_metadata/) = satu-satunya yang boleh dibaca AI. Evidence 2026-12-13: 24 objek, 299 kolom, 28 relasi, leak check CLEAN.
6) buat_prompt.py memotong hanya 3 tabel (fact_claim, dim_product, dim_date) — data minimization — lalu manusia menempelkan prompt ke AI.

PERTANYAAN KE PESERTA: "Di kotak mana data nasabah bisa bocor bila salah konfigurasi?" (arahkan ke role dan ke salinan internal).

MISKONSEPSI: "Folder ai_workspace adalah sandbox." Bukan — pengaman sebenarnya adalah isi file (metadata saja), GRANT database, dan review manusia.

TRANSISI: Mari lihat bagaimana Inspector dipanggil di kode.

DURASI: 2 menit
""")
    new["pipeline"] = s

    # --------------------------------------------------------------- D2 sanitize() code
    s = d.new_slide("Sanitization: what changes from internal to approved metadata", SEC_D,
                    source="Project: 05_AI_Assisted_SQL/step06_extract_metadata.py — sanitize(), leak_check(); "
                           "msig_de/security.py — redact_secrets(); metadata_extraction_report.json")
    top_chips(s, ["VS CODE", "ACTUAL EVIDENCE"])
    code = (
        "for c in e[\"columns\"]:\n"
        "    if c.get(\"comment\"):\n"
        "        removed[\"comments\"] += 1  # not copied\n"
        "    if (c[\"classification\"]\n"
        "            .startswith(SENSITIVE_TAGS)\n"
        "            and schema == \"warehouse\"):\n"
        "        removed[\"restricted_columns\"].append(…)\n"
        "        continue            # column dropped\n"
        "    cols.append({\"name\": ..., \"type\": ...,\n"
        "                 \"ai_may_select\": ...})\n"
        "raw = json.dumps(approved)\n"
        "cleaned = redact_secrets(raw)  # DSN, IP, keys")
    add_code(s, X0, 1.3, 6.9, 4.25, code, highlight=[3, 7, 8, 12], size=16,
             header="step06_extract_metadata.py · sanitize() (excerpt)")
    add_table(s, 7.75, 1.3, 4.95, [
        ["Item", "Internal", "Approved"],
        ["table / column comments", "kept", "removed (11)"],
        ["dim_customer full_name, email, phone_number, customer_code", "kept", "removed (4)"],
        ["sensitive `source` columns", "kept", "name only, ai_may_select: false"],
        ["host, DB name, DSN", "—", "not included"],
        ["post-export leak_check()", "—", "CLEAN"],
    ], col_w=[2.25, 0.95, 1.75], size=15, row_h=0.5, highlight_rows=[2])
    add_text(s, X0, 5.7, 6.9, 0.8, "**Input:** internal metadata dict from `extract()` · **Output:** approved "
             "dict + `removed` counts → `metadata_extraction_report.json`", size=15, fill="light", anchor="m")
    add_callout(s, "Sanitize the context, not only the output.", x=7.75, w=4.95, y=5.7, h=0.8, size=17)
    set_notes(s, """
TUJUAN: Peserta bisa menunjuk baris kode yang membuat salinan approved berbeda dari salinan internal.

CARA MEMBACA KODE (bertahap):
1) Loop per kolom. Bila kolom punya comment, counter comments bertambah dan comment TIDAK disalin (entry baru hanya berisi name, type, nullable, classification, ai_may_select).
2) Bila klasifikasi diawali RESTRICTED dan schema warehouse → kolom dicatat di removed["restricted_columns"] lalu continue: kolom itu tidak masuk salinan approved. Di evidence: customer_code, full_name, email, phone_number.
3) Kolom sensitif di schema source tetap tercantum NAMANYA tetapi dengan ai_may_select: false — nama kolom bukan data, dan msig_analyst memang tidak bisa membaca schema source.
4) Seluruh JSON approved lalu dilewatkan redact_secrets() (msig_de/security.py): DSN postgres, IP, API key, host=… diganti [REDACTED_*].
5) Setelah file ditulis, leak_check() memindai folder approved untuk pola DSN/IP/API key/nama DB/email. Hasil evidence: CLEAN, comments_removed 11, secret_patterns_redacted 0.

PERTANYAAN KE PESERTA: "Mengapa komentar tabel dibuang? Bukankah itu membantu AI?" (komentar bisa berisi nama sistem internal, nama orang, catatan bisnis sensitif — tidak terkontrol).

MISKONSEPSI: "Kalau tidak ada baris data, metadata pasti aman." Metadata juga bisa bocorkan informasi; karena itu ada allowlist + review.

TRANSISI: Inilah bentuk JSON approved yang dibaca AI.

DURASI: 1,5 menit
""")
    new["sanitize"] = s

    # --------------------------------------------------------------- D3 restricted execution layers
    s = d.new_slide("Restricted execution: role, read-only transaction, timeout", SEC_D,
                    source="Project: 17_Praktikum/cek.py — jalankan_readonly(); 12_Application/learning/sqlcheck.py — "
                           "guard(), run_readonly(); msig_de/db.py — get_engine(); config.yaml database.statement_timeout_ms; "
                           "WORKED_EXAMPLES.md D.5")
    top_chips(s, ["ACTUAL EVIDENCE"])
    add_table(s, X0, 1.3, CONTENT_W, [
        ["Layer", "How it is done in the project", "What it stops"],
        ["1  Single SELECT / WITH (guard)", "`sqlcheck.guard()` — Streamlit only; cek.py has no keyword guard",
         "multi-statement, DELETE / DROP, RESET ROLE"],
        ["2  Read-only transaction", "`BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY`", "any write, even by a privileged login"],
        ["3  Least-privilege role", "`SET LOCAL ROLE msig_analyst` (column-level GRANT, no schema source)",
         "PII columns, source tables"],
        ["4  statement_timeout", "120 000 ms engine default (config.yaml) · 15 000 ms in Streamlit",
         "runaway queries"],
        ["5  Always ROLLBACK", "`raw.rollback()` in `finally`", "anything persisting"],
    ], col_w=[3.1, 5.6, 3.4], size=15, row_h=0.48)
    add_text(s, X0, 4.45, 7.0, 0.3, "Actual rejections, run with run_readonly() as msig_analyst (2026-12-13)",
             size=13, bold=True, color="grey")
    add_table(s, X0, 4.75, 7.0, [
        ["SQL (illustrative)", "Result", "Stage"],
        ["read dim_customer.full_name", "permission denied for table", "db"],
        ["count(*) from source.claims", "permission denied for schema", "db"],
        ["DELETE … (WORKED_EXAMPLES D.5)", "Hanya SELECT / WITH yang diizinkan", "guard"],
    ], col_w=[2.85, 3.35, 0.8], size=13, row_h=0.4)
    add_callout(s, "These layers stop damage and disclosure. They do NOT prove the numbers are right.",
                x=7.85, w=4.85, y=4.45, h=2.0, size=18, fill="red")
    set_notes(s, """
TUJUAN: Peserta paham apa arti "restricted execution" secara konkret, dan apa batasnya.

CARA MEMBUKA: "SQL dari AI kita perlakukan sebagai kode dari orang asing. Bagaimana cara menjalankannya dengan aman?"

PENJELASAN PER LAPIS:
1) Guard: sqlcheck.guard() di Streamlit membuang komentar, hanya mengizinkan satu statement yang diawali SELECT/WITH/EXPLAIN, dan menolak kata kunci seperti DELETE, DROP, ROLE, SET_CONFIG, PG_SLEEP. Jujur: cek.py TIDAK punya guard ini — ia mengandalkan lapis 2–5.
2) READ ONLY transaction: database sendiri menolak write, walaupun koneksi login sebagai pemilik DB.
3) SET LOCAL ROLE msig_analyst: hak baca hanya tabel warehouse tertentu, kolom non-PII dim_customer (column-level GRANT), view masked; tidak ada akses schema source. Role hanya berlaku sampai transaksi selesai.
4) statement_timeout: get_engine() memasang 120000 ms dari config.yaml untuk semua koneksi; Streamlit memasang 15000 ms per transaksi.
5) ROLLBACK di blok finally: tidak ada yang tersimpan.

BUKTI NYATA: dijalankan read-only hari ini dengan run_readonly(): membaca full_name → permission denied for table dim_customer; membaca source.claims → permission denied for schema source. Penolakan DELETE oleh guard didokumentasikan di WORKED_EXAMPLES D.5.

PESAN KUNCI: Semua lapis ini menjaga keamanan. Tidak satu pun memeriksa apakah angkanya benar. Itu tugas validasi (bagian F).

PERTANYAAN KE PESERTA: "Kalau SQL berhasil dijalankan sebagai msig_analyst, apa yang sudah terbukti?" (hanya: tidak menulis, tidak membaca kolom terlarang).

TRANSISI: Lihat kodenya di cek.py.

DURASI: 2 menit
""")
    new["restricted"] = s

    # --------------------------------------------------------------- D4 restricted execution code
    s = d.new_slide("Reading the code: how cek.py runs your SQL safely", SEC_D,
                    source="Project: 17_Praktikum/cek.py — jalankan_readonly() (lines 43–61); msig_de/db.py — "
                           "get_engine(); 00_Project_Configuration/config.yaml")
    top_chips(s, ["VS CODE"])
    code = (
        "def jalankan_readonly(sql, role, params=None):\n"
        "    raw = _db().raw_connection()\n"
        "    try:\n"
        "        cur = raw.cursor()\n"
        "        cur.execute(\"BEGIN ISOLATION LEVEL \"\n"
        "                    \"REPEATABLE READ READ ONLY\")\n"
        "        cur.execute(f\"SET LOCAL ROLE {role}\")\n"
        "        try:\n"
        "            cur.execute(sql)\n"
        "            cols = [d[0] for d in cur.description]\n"
        "            rows = [... for r in cur.fetchall()]\n"
        "            return {\"ok\": True, \"columns\": cols,\n"
        "                    \"rows\": rows}\n"
        "        except Exception as exc:\n"
        "            return {\"ok\": False, \"error\": ...}\n"
        "    finally:\n"
        "        raw.rollback()")
    add_code(s, X0, 1.3, 7.3, 5.25, code, highlight=[5, 6, 7, 9, 17], size=15,
             header="17_Praktikum/cek.py · jalankan_readonly() (line-wrapped)")
    steps = [("Input", "`sql` text of your file + `role` (msig_analyst, or msig_source_reader for M2.4)"),
             ("Process", "read-only snapshot → drop to role → execute → collect rows"),
             ("Output", "dict `{ok, columns, rows}` or `{ok: False, error}` — an error is a result, not a crash"),
             ("Timeout", "engine option `-c statement_timeout=120000` from `get_engine()`"),
             ("Destination", "`cek_m2()` compares the rows with a reference (next section)")]
    for i, (k, v) in enumerate(steps):
        yy = 1.3 + i * 1.05
        add_text(s, 8.1, yy, 1.45, 0.92, k, size=15, bold=True, color="white", fill="teal", anchor="m",
                 align="c", rounded=True)
        add_text(s, 9.65, yy, 3.05, 0.92, v, size=14, fill="light", anchor="m", inset=0.08)
    set_notes(s, """
TUJUAN: Peserta bisa membaca fungsi yang benar-benar menjalankan SQL mereka di checker.

CARA MEMBACA (ikuti baris yang disorot):
- Baris BEGIN … READ ONLY: transaksi snapshot yang menolak semua write.
- SET LOCAL ROLE {role}: turun ke role terbatas; LOCAL berarti hanya sampai transaksi berakhir.
- cur.execute(sql): SQL Anda dijalankan apa adanya (boleh beberapa statement — tidak ada guard di sini).
- Bila error (mis. permission denied), fungsi mengembalikan {"ok": False, "error": ...}; cek_m2 menampilkannya sebagai FAIL dengan petunjuk.
- finally: raw.rollback() — apa pun yang terjadi, tidak ada yang tersimpan.
Timeout tidak terlihat di fungsi ini: berasal dari get_engine() di msig_de/db.py (connect_args options -c statement_timeout=120000, nilai dari config.yaml database.statement_timeout_ms).

KLARIFIKASI: jalankan_sql.py (dipakai untuk --tampil di LAB) BERBEDA: ia berjalan sebagai user .env (pemilik DB) dan COMMIT. Karena itu permission denied baru terlihat di cek.py. Hanya SELECT yang boleh ada di file latihan.

PERTANYAAN KE PESERTA: "Apa yang terjadi bila file latihan berisi INSERT?" (cek.py: ditolak oleh READ ONLY; jalankan_sql.py: bisa ter-COMMIT — karena itu file latihan hanya boleh SELECT).

TRANSISI: Kita uji pemahaman bagian D.

DURASI: 1,5 menit
""")
    new["restricted_code"] = s

    # --------------------------------------------------------------- KC1
    s = knowledge_check_slide(d, "Knowledge check: secure context and restricted execution", SEC_D, [
        "Why must the proof \"row access DENIED\" come from the database, not from the Python code?",
        "Column names are not data. Why does the approved copy still drop comments and four dim_customer columns?",
        "Which of the two metadata copies may enter ai_workspace — and what is the other one for?",
        "\"It ran as msig_analyst in a READ ONLY transaction, so it is safe and correct.\" Which half is wrong?",
        "Why can a READ ONLY transaction not prevent a privacy leak on its own?",
    ])
    set_notes(s, """
TUJUAN: Mengecek pemahaman bagian D sebelum masuk ke WRITE.

CARA MEMANDU: Beri 2 menit diskusi berpasangan, lalu minta 2–3 pasangan menjawab. Jawaban dan penjelasan ada di M2_Trainer_Teaching_Guide.md (bagian Knowledge check, khusus trainer) — jangan dibacakan dari slide ini.

PETUNJUK DISKUSI (tanpa jawaban): arahkan peserta kembali ke slide pipeline metadata, slide sanitization, dan tabel lapisan restricted execution.

TRANSISI: Konteks sudah aman. Sekarang: bagaimana meminta AI menulis SQL (WRITE).

DURASI: 3 menit
""")
    new["kc1"] = s

    # --------------------------------------------------------------- E worked example (pengganti slide 21 lama)
    s = d.new_slide("Worked example: AI-style SQL that runs, looks right — and is wrong", SEC_E,
                    source="Project: 16_Technical_Documentation/WORKED_EXAMPLES.md (Example D); 17_Praktikum/"
                           "M2_AI_Assisted_SQL/LAB.md (M2.2); buat_prompt.py; 12_Application/learning/sqlcheck.py — m22_basic()")
    top_chips(s, ["ILLUSTRATIVE EXAMPLE", "ACTUAL EVIDENCE"])
    add_text(s, X0, 1.3, CONTENT_W, 0.62,
             "**Lab M2.2 question:** claims **submitted** in 2026 — claim count and total claimed per product_line. "
             "Prompt from `buat_prompt.py`: common context + 3 approved tables, leak check BERSIH.",
             size=16, fill="lt_blue", rounded=True, anchor="m")
    sql = ("SELECT pr.product_line,\n"
           "       count(*) AS claim_count,\n"
           "       sum(f.claimed_amount)\n"
           "         AS total_claimed\n"
           "FROM warehouse.fact_claim f\n"
           "JOIN warehouse.dim_product pr\n"
           "  ON pr.product_key = f.product_key\n"
           "WHERE f.incident_date_key >= 20260101\n"
           "  AND f.incident_date_key <  20270101\n"
           "GROUP BY pr.product_line;")
    add_code(s, X0, 2.05, 6.0, 3.3, sql, highlight=[8, 9], size=16,
             header="ILLUSTRATIVE \"AI\" SQL (deliberately wrong)")
    add_text(s, 6.8, 2.05, 2.9, 0.34, "Executed as msig_analyst", size=13, bold=True, color="white", fill="grey",
             anchor="m", inset=0.06)
    add_table(s, 6.8, 2.39, 2.9, [
        ["product_line", "claims"], ["ACCIDENT", "835"], ["CRITICAL_ILLNESS", "498"], ["EDUCATION", "159"],
        ["HEALTH", "4,248"], ["LIFE", "637"], ["UNIT_LINK", "470"]], col_w=[1.85, 1.05], size=14, row_h=0.36)
    add_text(s, 9.9, 2.05, 2.8, 2.9,
             "No error · 6 rows · right columns · right grain.\n\nLooks finished.\n\n**But the filter uses the "
             "incident date; the question asks for the submission year.**",
             size=15, fill="lt_amber", rounded=True, anchor="m")
    add_table(s, X0, 5.5, 9.1, [
        ["Grand-total check (m22_basic = cek_m2 logic)", "AI SQL", "Reference", "Status"],
        ["claim count", "6,847", "7,176", "FAIL"],
        ["total claimed", "1,004,292,685,005", "1,040,874,385,005", "FAIL"],
    ], col_w=[3.9, 2.0, 2.0, 1.2], size=14, row_h=0.33)
    add_callout(s, "Executes ≠ correct", x=9.9, w=2.8, y=5.5, h=1.0, size=20, fill="red")
    set_notes(s, """
TUJUAN: Membuktikan dengan angka nyata bahwa SQL yang berjalan mulus bisa salah secara bisnis.

STATUS BUKTI: SQL di slide adalah ILLUSTRATIVE EXAMPLE yang sengaja salah (WORKED_EXAMPLES.md Example D) — BUKAN solusi M2.2. Hasil eksekusinya nyata: dijalankan read-only sebagai msig_analyst pada 2026-12-13 terhadap warehouse.fact_claim saat itu. Angka referensi bisa berubah setelah pipeline run baru.

CARA MEMBAWAKAN:
1) Baca pertanyaan bisnis: kata kuncinya "submitted".
2) Tunjukkan SQL: join ke dimensi produk N:1, alias kolom benar, GROUP BY product_line. Tanyakan: "Ada yang salah?" Biarkan peserta mencari 30 detik.
3) Tunjukkan hasil: 6 baris masuk akal, tanpa error.
4) Baru buka perbandingan: grand total 6.847 vs referensi 7.176 klaim — FAIL. Penyebab: incident_date_key = tanggal kejadian. Klaim yang kejadiannya 2025 tetapi diajukan 2026 hilang; incident_date_key juga boleh NULL.

PESAN: database hanya memeriksa sintaks dan hak akses. Kebenaran bisnis harus dibuktikan dengan perbandingan independen.

CATATAN JUJUR: Proyek tidak menyimpan sesi Claude Code yang nyata (generated_sql/ kosong; PROJECT_STATUS: ILLUSTRATIVE_ONLY). Karena itu contoh ini berlabel ILLUSTRATIVE. Jangan menampilkan solusi M2.2 — itu hanya di paket trainer.

PERTANYAAN KE PESERTA: "Seandainya angka referensi tidak ada, bagaimana Anda tahu SQL ini salah?"

TRANSISI: SQL yang sudah benar bisa dipakai ulang sebagai transformasi.

DURASI: 3 menit
""")
    new["worked"] = s

    # --------------------------------------------------------------- F roadmap kasus
    s = d.new_slide("Executes ≠ correct: seven cases, one pattern", SEC_F,
                    source="Cases: illustrative sample tables. Project counterparts: 05_AI_Assisted_SQL/sql/wrong_vs_correct/"
                           "pairs.yaml; 15_Execution_Evidence/05_sql/sql_pairs_validation.md")
    seq = [("Business question", "blue"), ("Wrong SQL", "red"), ("Wrong result", "red"), ("Correct SQL", "green"),
           ("Correct result", "green")]
    bw, bg = 2.1, 0.4
    for i, (lab, col) in enumerate(seq):
        x = X0 + i * (bw + bg)
        add_text(s, x, 1.4, bw, 0.75, lab, size=18, bold=True, color="white", fill=col, align="c", anchor="m",
                 rounded=True)
        if i < 4:
            add_arrow(s, x + bw + 0.03, 1.775, x + bw + bg - 0.03, 1.775, color="navy")
    add_text(s, X0, 2.3, CONTENT_W, 0.45, "Each case uses a tiny sample table, so you can count the rows yourself.",
             size=18, italic=True, color="grey", align="c")
    cases = [("1", "INNER vs LEFT JOIN", "rows without a match vanish"),
             ("2", "Many-to-many fan-out", "joining two facts multiplies rows"),
             ("3", "Duplicates", "DISTINCT on a value is not de-duplication"),
             ("4", "Wrong aggregation", "average of averages ignores group size"),
             ("5", "NULL handling", "aggregates and comparisons skip NULL"),
             ("6", "Wrong date filter", "BETWEEN on a timestamp drops the last day"),
             ("7", "Sensitive data exposure", "a correct total can still leak identities")]
    for i, (n, name, what) in enumerate(cases):
        col, row = i % 4, i // 4
        x, y = X0 + col * 3.05, 2.95 + row * 1.55
        add_text(s, x, y, 0.55, 1.3, n, size=24, bold=True, color="white", fill="navy", align="c", anchor="m",
                 rounded=True)
        add_text(s, x + 0.6, y, 2.3, 1.3, f"**{name}**\n{what}", size=16, fill="light", anchor="m", inset=0.08)
    add_text(s, X0 + 3 * 3.05, 4.5, 2.9, 1.3, "The database checks **syntax and privileges** — not business meaning.",
             size=16, bold=False, color="white", fill="red", anchor="m", rounded=True, inset=0.1)
    add_text(s, X0, 6.05, CONTENT_W, 0.4, "Sample tables = ILLUSTRATIVE EXAMPLE · amber box = matching project "
             "pair executed on the warehouse", size=15, color="grey", align="c")
    set_notes(s, """
TUJUAN: Memberi peta untuk tujuh kasus berikutnya agar peserta tahu pola bacanya.

CARA MEMBAWAKAN: Jelaskan bahwa setiap slide kasus dibaca dengan urutan yang sama: Business question → Wrong SQL → Wrong result → Correct SQL → Correct result. Tabel contohnya sangat kecil (2–5 baris) supaya peserta bisa menghitung sendiri dan melihat MENGAPA hasilnya salah — tidak perlu percaya pada slide.

LABEL: Semua tabel kasus adalah ILLUSTRATIVE EXAMPLE (data mainan). Setiap slide punya kotak amber yang menyebut pasangan SQL proyek yang setara (05_AI_Assisted_SQL/sql/wrong_vs_correct, dieksekusi di warehouse sintetis, evidence snapshot 2026-12-02).

CATATAN TRAINER: SQL benar di slide kasus sengaja ditulis untuk tabel mainan, bukan salinan file latihan/kunci M2.3. Peserta tetap harus mengerjakan M2.3 sendiri.

PERTANYAAN KE PESERTA: "Dari tujuh ini, mana yang pernah Anda temui di laporan nyata?"

TRANSISI: Kasus 1 — jenis JOIN.

DURASI: 1 menit
""")
    new["roadmap"] = s

    # --------------------------------------------------------------- 7 case slides
    src_pairs = "Illustrative sample data (not project data); project counterpart: 15_Execution_Evidence/05_sql/" \
                "sql_pairs_validation.md, pair "
    new["case1"] = case_slide(
        d, "Case 1 · INNER vs LEFT JOIN: policies without claims vanish",
        question="Average number of claims per policy — across **all** policies, including policies with no claim.",
        tables=[{"side_by_side": True, "items": [
            {"name": "policies", "w": 1.3, "rows": [["policy"], ["P1"], ["P2"], ["P3"], ["P4"]]},
            {"name": "claims", "w": 2.4, "rows": [["claim", "policy"], ["C1", "P1"], ["C2", "P1"], ["C3", "P2"],
                                                  ["C4", "P3"]]}]}],
        wrong_sql=("SELECT count(c.claim)::numeric\n"
                   "     / count(DISTINCT p.policy)\n"
                   "       AS avg_claims\n"
                   "FROM policies p\n"
                   "JOIN claims c\n"
                   "  ON c.policy = p.policy;"),
        wrong_hl=[5], wrong_res=[["avg_claims"], ["1.33"]],
        wrong_note="4 claims ÷ 3 policies: P4 silently dropped.",
        right_sql=("SELECT count(c.claim)::numeric\n"
                   "     / count(DISTINCT p.policy)\n"
                   "       AS avg_claims\n"
                   "FROM policies p\n"
                   "LEFT JOIN claims c\n"
                   "  ON c.policy = p.policy;"),
        right_hl=[5], right_res=[["avg_claims"], ["1.00"]],
        right_note="4 ÷ 4. Start FROM the complete side.",
        evidence="**Project pair 01** (warehouse): INNER JOIN shrinks the policy denominator 4,151 → 3,139 "
                 "(−24.38%), no error.",
        source=src_pairs + "01",
        notes="""
TUJUAN: Peserta melihat bahwa INNER JOIN membuang baris yang tidak punya pasangan, sehingga penyebut rata-rata salah.

CARA MEMBAWAKAN:
1) Pertanyaan bisnis: rata-rata klaim per polis untuk SEMUA polis.
2) Hitung bersama dari tabel contoh: 4 polis, 4 klaim. P4 tidak punya klaim. Jawaban yang benar 4 ÷ 4 = 1,00.
3) SQL salah: INNER JOIN hanya menyimpan baris yang cocok. P4 hilang → count(DISTINCT p.policy) = 3 → 1,33. Tidak ada error.
4) SQL benar: LEFT JOIN dari tabel polis. P4 tetap ada dengan c.claim = NULL; count(c.claim) mengabaikan NULL sehingga pembilang tetap 4, penyebut 4.

ATURAN PRAKTIS: Saat pertanyaan berkata "semua X", mulai FROM tabel X yang lengkap lalu LEFT JOIN sisi opsional. INNER JOIN tidak salah — ia salah bila pertanyaannya membutuhkan baris tanpa pasangan.

BUKTI PROYEK: pasangan 01 di warehouse: penyebut 4.151 polis menjadi 3.139 (−24,38%).

PERTANYAAN KE PESERTA: "Kalau di SQL benar kita tulis count(*) alih-alih count(c.claim), hasilnya berapa?" (5 ÷ 4 — baris P4 ikut terhitung sebagai satu baris).

TRANSISI: Kasus 2 — dua tabel fakta.

DURASI: 1,5 menit
""")
    new["case2"] = case_slide(
        d, "Case 2 · Many-to-many fan-out: joining two facts multiplies rows",
        question="For policy P1: total claimed amount and total premium paid.",
        tables=[{"side_by_side": True, "items": [
            {"name": "claims", "w": 1.85, "col_w": [0.8, 1.05], "rows": [["policy", "claimed"], ["P1", "100"],
                                                                        ["P1", "50"]]},
            {"name": "payments", "w": 1.85, "col_w": [0.8, 1.05], "rows": [["policy", "paid"], ["P1", "10"],
                                                                          ["P1", "10"], ["P1", "10"]]}]}],
        wrong_sql=("SELECT sum(c.claimed) AS claimed,\n"
                   "       sum(y.paid)    AS paid\n"
                   "FROM claims c JOIN payments y\n"
                   "  ON y.policy = c.policy\n"
                   "WHERE c.policy = 'P1';"),
        wrong_hl=[3, 4], wrong_res=[["claimed", "paid"], ["450", "60"]],
        wrong_note="2 × 3 = 6 joined rows: claims 3×, payments 2×.",
        right_sql=("WITH c AS (\n"
                   "  SELECT policy, sum(claimed) AS s\n"
                   "  FROM claims GROUP BY policy),\n"
                   "y AS (\n"
                   "  SELECT policy, sum(paid) AS s\n"
                   "  FROM payments GROUP BY policy)\n"
                   "SELECT c.s AS claimed, y.s AS paid\n"
                   "FROM c JOIN y USING (policy)\n"
                   "WHERE policy = 'P1';"),
        right_hl=[3, 6, 8], right_res=[["claimed", "paid"], ["150", "30"]],
        right_note="Aggregate each fact first, then join 1 : 1.",
        evidence="**Project pair 02**: fact-to-fact join per policy inflates total claimed by +552.79%, no error.",
        source=src_pairs + "02",
        notes="""
TUJUAN: Peserta memahami fan-out: join dua tabel 'banyak' lewat kunci yang sama menghasilkan perkalian baris.

CARA MEMBAWAKAN:
1) Jawaban yang benar dari tabel: klaim P1 = 100 + 50 = 150; premi P1 = 3 × 10 = 30.
2) SQL salah: setiap baris klaim bertemu SEMUA baris pembayaran polis yang sama → 2 × 3 = 6 baris. sum(claimed) = (100+50) × 3 = 450; sum(paid) = 30 × 2 = 60. Query berjalan tanpa error.
3) SQL benar: ringkas tiap tabel fakta ke grain yang sama (policy) di CTE, baru join 1 baris : 1 baris.

KENAPA DISTINCT BUKAN SOLUSI: sum(DISTINCT claimed) akan membuang klaim sah yang nominalnya sama (lihat Kasus 3).

BUKTI PROYEK: pasangan 02 di warehouse (fact_claim × fact_premium_payment per policy_key): total klaim +552,79%. Ini juga topik latihan M2.3 — peserta mengerjakannya sendiri pada tabel proyek; slide ini memakai tabel mainan, bukan jawaban latihan.

PERTANYAAN KE PESERTA: "Bagaimana mendeteksi fan-out sebelum melihat totalnya?" (bandingkan jumlah baris sebelum dan sesudah join — join-cardinality check).

TRANSISI: Kasus 3 — duplikat.

DURASI: 1,5 menit
""")
    new["case3"] = case_slide(
        d, "Case 3 · Duplicates: DISTINCT on a measure is not de-duplication",
        question="Total claimed amount, each claim counted once. The feed delivered **C2 twice**.",
        tables=[{"name": "claims_raw", "w": 2.6, "rows": [["claim", "claimed"], ["C1", "100"], ["C2", "100"],
                                                          ["C2", "100"], ["C3", "50"]]}],
        wrong_sql=("SELECT sum(DISTINCT claimed)\n"
                   "       AS total\n"
                   "FROM claims_raw;"),
        wrong_hl=[1], wrong_res=[["total"], ["150"]],
        wrong_note="Values {100, 50}: C2 lost. Plain sum() = 350.",
        right_sql=("SELECT sum(claimed) AS total\n"
                   "FROM (SELECT DISTINCT\n"
                   "        claim, claimed\n"
                   "      FROM claims_raw) d;"),
        right_hl=[2, 3], right_res=[["total"], ["250"]],
        right_note="De-duplicate on the key (claim), then sum.",
        evidence="**Project pair 06**: DISTINCT on claimed_amount drops legitimate equal amounts: −7.76%. "
                 "Staging de-duplicates on claim_number (M1).",
        source=src_pairs + "06", optional=True,
        notes="""
TUJUAN: Peserta membedakan de-duplikasi berdasarkan business key dengan DISTINCT pada nilai ukuran.

CARA MEMBAWAKAN:
1) Hasil yang diharapkan: klaim unik C1, C2, C3 → 100 + 100 + 50 = 250.
2) sum(claimed) biasa = 350 karena C2 terhitung dua kali (duplikat kiriman feed).
3) "Perbaikan" yang sering diusulkan AI: sum(DISTINCT claimed) = 150. Salah, karena DISTINCT bekerja pada NILAI, bukan pada klaim: C1 dan C2 sama-sama 100 sehingga satu hilang.
4) Benar: buang duplikat berdasarkan business key (claim) dulu, baru jumlahkan. Di data nyata duplikat bisa berbeda nilainya (versi update) — pilih versi terbaru per key, misalnya ROW_NUMBER() OVER (PARTITION BY claim ORDER BY updated_at DESC). Di proyek ini dilakukan di staging M1 (dedup per claim_number).

BUKTI PROYEK: pasangan 06: DISTINCT pada claimed_amount −7,76%.

STATUS: OPTIONAL bila waktu sempit — cukup sebut pesan kuncinya.

PERTANYAAN KE PESERTA: "Apa business key klaim di warehouse?" (claim_number — lihat unique constraint di metadata).

TRANSISI: Kasus 4 — agregasi.

DURASI: 1 menit
""")
    new["case4"] = case_slide(
        d, "Case 4 · Average of averages: group size is ignored",
        question="What is the average claimed amount **per claim**, over all claims?",
        tables=[{"name": "claims", "w": 3.3, "rows": [["claim", "region", "claimed"], ["C1", "JKT", "100"],
                                                      ["C2", "JKT", "100"], ["C3", "JKT", "100"],
                                                      ["C4", "SBY", "500"]]}],
        wrong_sql=("SELECT avg(region_avg) AS avg_amt\n"
                   "FROM (SELECT region,\n"
                   "        avg(claimed) AS region_avg\n"
                   "      FROM claims\n"
                   "      GROUP BY region) r;"),
        wrong_hl=[1, 3], wrong_res=[["avg_amt"], ["300"]],
        wrong_note="(100 + 500) ÷ 2: 1 SBY claim = 3 JKT claims.",
        right_sql=("SELECT avg(claimed) AS avg_amt\n"
                   "FROM claims;"),
        right_hl=[1], right_res=[["avg_amt"], ["200"]],
        right_note="Base grain: 800 ÷ 4 claims.",
        evidence="**Project pair 04**: average of per-group averages vs avg(claimed_amount): +192.15%.",
        source=src_pairs + "04", optional=True,
        notes="""
TUJUAN: Peserta tahu bahwa rata-rata dari rata-rata kelompok hanya benar bila semua kelompok berukuran sama.

CARA MEMBAWAKAN:
1) Hasil yang diharapkan: (100+100+100+500) ÷ 4 = 200.
2) SQL salah menghitung rata-rata per region dulu (JKT 100, SBY 500) lalu merata-ratakan dua angka itu → 300. Region dengan satu klaim berbobot sama dengan region dengan tiga klaim.
3) SQL benar: hitung di grain dasar (per klaim): avg(claimed) atau sum(claimed) ÷ count(*).

VARIASI YANG SAMA: rasio (approval rate, payout ratio) juga harus dihitung sebagai sum ÷ sum, bukan rata-rata rasio per kelompok.

BUKTI PROYEK: pasangan 04 di warehouse: +192,15%.

STATUS: OPTIONAL bila waktu sempit.

PERTANYAAN KE PESERTA: "Kapan rata-rata dari rata-rata kebetulan benar?" (bila semua kelompok punya jumlah baris yang sama).

TRANSISI: Kasus 5 — NULL.

DURASI: 1 menit
""")
    new["case5"] = case_slide(
        d, "Case 5 · NULL handling: aggregates silently skip NULLs",
        question="Average payout per submitted claim so far. Unsettled claims have paid **nothing yet** "
                 "(settled = NULL).",
        tables=[{"name": "claims", "w": 2.6, "rows": [["claim", "settled"], ["C1", "100"], ["C2", "200"],
                                                      ["C3", "NULL"], ["C4", "NULL"]]}],
        wrong_sql=("SELECT avg(settled) AS avg_payout\n"
                   "FROM claims;"),
        wrong_hl=[1], wrong_res=[["avg_payout"], ["150"]],
        wrong_note="avg() skips NULL: 300 ÷ 2.",
        right_sql=("SELECT avg(COALESCE(settled, 0))\n"
                   "       AS avg_payout\n"
                   "FROM claims;"),
        right_hl=[1], right_res=[["avg_payout"], ["75"]],
        right_note="Rule made explicit: 300 ÷ 4.",
        evidence="**Same family, pair 03:** in WHERE, NULL <> 'X' is NULL, not TRUE: rows dropped (−2.73%). Lab M2.3.",
        source=src_pairs + "03; Prompt 01 definition sum(COALESCE(settled_amount, 0))", optional=True,
        notes="""
TUJUAN: Peserta sadar bahwa NULL tidak dihitung oleh fungsi agregat dan menghasilkan UNKNOWN pada perbandingan.

CARA MEMBAWAKAN:
1) Aturan bisnis di pertanyaan: klaim yang belum diselesaikan dianggap belum membayar (0). Hasil yang diharapkan: (100+200+0+0) ÷ 4 = 75.
2) avg(settled) mengabaikan baris NULL → 300 ÷ 2 = 150. Query sah, tidak ada error, tetapi menjawab pertanyaan lain ("rata-rata klaim yang sudah dibayar").
3) SQL benar membuat aturan bisnis eksplisit dengan COALESCE(settled, 0). Prompt 01 di proyek memakai definisi yang sama: sum(COALESCE(settled_amount, 0)).

KELUARGA YANG SAMA (kotak amber): di WHERE, NULL <> 'REJECTED' menghasilkan NULL, bukan TRUE, sehingga baris itu terbuang. Ini dilatih di M2.3 — jangan berikan jawabannya di sini; arahkan ke petunjuk LAB dan cek.py.

CATATAN: COALESCE ke 0 bukan selalu benar. Yang menentukan adalah definisi bisnis — itulah mengapa definisi harus ditulis di prompt.

STATUS: OPTIONAL bila waktu sempit.

PERTANYAAN KE PESERTA: "Berapa hasil count(settled) dan count(*) pada tabel ini?" (2 dan 4).

TRANSISI: Kasus 6 — filter tanggal.

DURASI: 1 menit
""")
    new["case6"] = case_slide(
        d, "Case 6 · Date filter: BETWEEN on a timestamp drops the last day",
        question="How many claims were submitted in **March 2026**?",
        tables=[{"name": "claims", "w": 3.4, "rows": [["claim", "submitted_at"], ["C1", "2026-02-28 23:30"],
                                                      ["C2", "2026-03-01 08:00"], ["C3", "2026-03-31 16:45"],
                                                      ["C4", "2026-04-01 00:00"]], "col_w": [0.9, 2.5]}],
        wrong_sql=("SELECT count(*) AS march_claims\n"
                   "FROM claims\n"
                   "WHERE submitted_at BETWEEN\n"
                   "    '2026-03-01' AND '2026-03-31';"),
        wrong_hl=[4], wrong_res=[["march_claims"], ["1"]],
        wrong_note="Ends 31 Mar 00:00: C3 lost.",
        right_sql=("SELECT count(*) AS march_claims\n"
                   "FROM claims\n"
                   "WHERE submitted_at >= '2026-03-01'\n"
                   "  AND submitted_at <  '2026-04-01';"),
        right_hl=[3, 4], right_res=[["march_claims"], ["2"]],
        right_note="[1 Mar, 1 Apr): whole last day.",
        evidence="**Project pair 05** adds the time-zone trap (TIMESTAMPTZ, UTC session vs Jakarta): −7.75%.",
        source=src_pairs + "05; WORKED_EXAMPLES.md Example D (wrong date column)",
        notes="""
TUJUAN: Peserta memahami batas tanggal pada kolom timestamp dan pola half-open range.

CARA MEMBAWAKAN:
1) Jawaban benar dari tabel: C2 dan C3 diajukan di Maret → 2.
2) SQL salah: BETWEEN '2026-03-01' AND '2026-03-31' pada kolom timestamp berarti sampai 31 Maret pukul 00:00. C3 (16:45) terbuang → 1.
3) SQL benar: rentang setengah-terbuka >= awal bulan AND < awal bulan berikutnya. Seluruh hari terakhir ikut, C4 (1 April 00:00) tidak ikut. Pola ini juga sargable: kolom tidak dibungkus fungsi, index bisa dipakai (lihat bagian OPTIMIZE).

DUA JEBAKAN TANGGAL LAIN DI PROYEK:
- Zona waktu: kolom TIMESTAMPTZ + literal tanpa zona ditafsirkan memakai zona session (pasangan 05, latihan M2.3 — peserta mengerjakannya sendiri).
- Kolom tanggal yang salah: worked example tadi memfilter incident_date_key padahal pertanyaannya submission (6.847 vs 7.176).

PERTANYAAN KE PESERTA: "Apakah BETWEEN aman untuk key tanggal integer YYYYMMDD?" (ya, karena tidak ada komponen jam; masalahnya ada pada kolom timestamp).

TRANSISI: Kasus 7 — data sensitif.

DURASI: 1,5 menit
""")
    new["case7"] = case_slide(
        d, "Case 7 · Sensitive data: a correct total can still leak identities",
        question="Total claimed per customer, for a churn analysis by region.",
        tables=[{"name": "customers", "w": 3.9, "rows": [["cust_key", "full_name", "region"],
                                                         ["K1", "A. Wijaya", "JKT"], ["K2", "B. Santoso", "SBY"]],
                 "col_w": [1.15, 1.75, 1.0]},
                {"name": "claims", "w": 2.4, "rows": [["cust_key", "claimed"], ["K1", "100"], ["K2", "70"]]}],
        wrong_sql=("SELECT cu.full_name,\n"
                   "       sum(c.claimed) AS total\n"
                   "FROM claims c\n"
                   "JOIN customers cu USING (cust_key)\n"
                   "GROUP BY cu.full_name;"),
        wrong_hl=[1], wrong_res=[["full_name", "total"], ["A. Wijaya", "100"], ["B. Santoso", "70"]],
        wrong_note="Right numbers, names leak.",
        right_sql=("SELECT c.cust_key, cu.region,\n"
                   "       sum(c.claimed) AS total\n"
                   "FROM claims c\n"
                   "JOIN customers cu USING (cust_key)\n"
                   "GROUP BY c.cust_key, cu.region;"),
        right_hl=[1, 5], right_res=[["cust_key", "region", "total"], ["K1", "JKT", "100"], ["K2", "SBY", "70"]],
        right_note="Pseudonymous key, no PII.",
        evidence="**Pair 07 (ACTUAL):** msig_analyst reading full_name → permission denied. Use v_customer_masked.",
        source=src_pairs + "07; 03_Database_Setup/sql/07_roles_and_grants.sql (column-level GRANT)",
        notes="""
TUJUAN: Peserta melihat bahwa "benar" juga berarti "tidak mengekspos data yang tidak diperlukan".

CARA MEMBAWAKAN:
1) Angka di SQL salah sebenarnya benar (K1 = 100, K2 = 70). Masalahnya: output memuat nama lengkap. Nama itu lalu ikut ke hasil query, screenshot, log, atau prompt AI berikutnya.
2) SQL benar memakai pseudonymous key dan atribut non-PII (region) saja — cukup untuk analisis churn per region.

DI PROYEK: database sendiri menegakkan ini. msig_analyst hanya punya GRANT kolom non-PII pada dim_customer; percobaan read-only hari ini (run_readonly) membaca full_name → "permission denied for table dim_customer" (ACTUAL EVIDENCE). Untuk atribut nasabah gunakan view warehouse.v_customer_masked. Pseudonym tetap data pribadi (msig_de/security.py) — kurangi kolom seminimal mungkin.

PERTANYAAN KE PESERTA: "Kalau Anda menjalankan SQL salah ini dengan user pemilik database, apa yang terjadi?" (berhasil — dan nama keluar. Karena itu eksekusi wajib memakai role terbatas.)

TRANSISI: Tujuh pola ini juga diukur di warehouse proyek — lihat slide berikut.

DURASI: 1,5 menit
""")

    # --------------------------------------------------------------- cek flow
    s = d.new_slide("How cek.py M2 turns your SQL into PASS or FAIL", SEC_FV,
                    source="Project: 17_Praktikum/cek.py — cek_m2() (lines 242–277), jalankan_readonly(), qdf(), dekat()")
    top_chips(s, ["TERMINAL / CLI"])
    a = add_node(s, X0, 1.45, 2.6, 1.15, "file", "AI-generated SQL", "latihan/ m2_sql_dari_ai.sql", size=15)
    b = add_node(s, X0, 3.55, 2.6, 1.15, "script", "Reference SQL", "written by the developer in cek_m2()", size=15)
    ea = add_node(s, 3.65, 1.45, 2.7, 1.15, "database", "Run as msig_analyst", "READ ONLY · ROLLBACK", size=15)
    eb = add_node(s, 3.65, 3.55, 2.7, 1.15, "database", "Run reference", "qdf() · fact_claim", size=15)
    connect(s, a, ea, color="navy")
    connect(s, b, eb, color="navy")
    add_text(s, 3.65, 2.65, 2.7, 0.75, "AI result: rows per product_line", size=14, italic=True, color="grey",
             align="c", anchor="m")
    add_text(s, 3.65, 4.72, 2.7, 0.35, "reference: n claims, amt (2026)", size=14, italic=True, color="grey",
             align="c", anchor="m")
    add_code(s, X0, 5.12, 5.75, 1.43,
             "SELECT count(*) AS n, sum(claimed_amount) AS amt\n"
             "FROM warehouse.fact_claim\n"
             "WHERE submission_date_key >= 20260101\n"
             "  AND submission_date_key <  20270101", size=13)
    checks = [("① Ran without error as msig_analyst?", "FAIL: permission denied → table/column not granted"),
              ("② Columns product_line, claim_count, total_claimed present?", "FAIL: fix aliases (total check skipped)"),
              ("③ sum(claim_count) = n and sum(total_claimed) = amt? (tolerance 1e-6)",
               "FAIL: check 2026 filter and grain")]
    for i, (q, f) in enumerate(checks):
        yy = 1.4 + i * 1.32
        add_text(s, 6.75, yy, 3.75, 1.05, q, size=15, bold=True, fill="lt_amber", rounded=True, anchor="m")
        add_text(s, 10.65, yy, 2.05, 1.05, f, size=12, color="white", fill="red", rounded=True, anchor="m",
                 inset=0.06)
        add_arrow(s, 10.5, yy + 0.52, 10.64, yy + 0.52, color="red", width=1.5)
        if i < 2:
            add_arrow(s, 8.6, yy + 1.06, 8.6, yy + 1.31, color="green", width=2)
    add_text(s, 6.75, 5.4, 3.75, 0.75, "✅ PASS — \"total cocok dengan perhitungan independen\"", size=15,
             bold=True, color="white", fill="green", rounded=True, anchor="m", align="c")
    add_arrow(s, 8.6, 5.1, 8.6, 5.39, color="green", width=2)
    add_text(s, 10.65, 5.4, 2.05, 0.75, "no = ❌ + ↳ petunjuk", size=13, color="red", anchor="m", align="c")
    add_arrow(s, 6.4, 2.0, 6.74, 2.0, color="navy")
    add_arrow(s, 6.4, 4.1, 6.74, 4.6, color="navy")
    set_notes(s, """
TUJUAN: Peserta tahu persis bagaimana checker memutuskan PASS/FAIL untuk Latihan M2.2.

CARA MEMBAWAKAN (kiri ke kanan):
1) Input 1: SQL dari AI di latihan/m2_sql_dari_ai.sql. Dijalankan oleh jalankan_readonly() sebagai msig_analyst, READ ONLY, ROLLBACK.
2) Input 2: Reference SQL yang ditulis developer di dalam cek_m2(): count(*) dan sum(claimed_amount) dari warehouse.fact_claim untuk submission_date_key tahun 2026. Dijalankan lewat qdf() (engine default, read-only SELECT). Ini kriteria validasi, bukan "jawaban SQL" — SQL peserta tidak harus mirip.
3) Tiga keputusan berurutan:
   ① SQL bisa dijalankan sebagai msig_analyst? Bila tidak → FAIL dengan petunjuk "permission denied = AI memakai tabel/kolom yang tidak diizinkan".
   ② Kolom wajib ada? Bila tidak → FAIL, dan cek total TIDAK dijalankan (karena itu output awal hanya 8 baris, bukan 9).
   ③ Jumlah semua claim_count = n DAN jumlah semua total_claimed = amt, dengan toleransi relatif 1e-6 (fungsi dekat()). Bila ya → PASS.
4) Setiap FAIL dicetak dengan "↳ petunjuk".

Untuk M2.3 polanya serupa: satu check_column dari pairs.yaml (dijumlah bila check_aggregate = sum) dibandingkan dengan reference_sql. M2.4: hasil sama dengan query awal + EXPLAIN ANALYZE harus memuat "Index" dan tanpa "Seq Scan".

PERTANYAAN KE PESERTA: "Pada keputusan ③, apa yang dijumlahkan?" (semua baris — grand total. Ingat ini untuk slide keterbatasan.)

TRANSISI: Lihat kodenya.

DURASI: 2 menit
""")
    new["cek_flow"] = s

    # --------------------------------------------------------------- cek code
    s = d.new_slide("Reading cek_m2(): the M2.2 comparison in code", SEC_FV,
                    source="Project: 17_Praktikum/cek.py — cek_m2() lines 258–277 (condensed, wrapped); kolom(), dekat()")
    top_chips(s, ["VS CODE"])
    code = (
        "res = jalankan_readonly(baca_sql(d / \"m2_sql_dari_ai.sql\"), \"msig_analyst\")\n"
        "ref = qdf(\"SELECT count(*) AS n, sum(claimed_amount) AS amt FROM warehouse.fact_claim \"\n"
        "          \"WHERE submission_date_key >= 20260101 AND submission_date_key < 20270101\")\n"
        "if not res[\"ok\"]:\n"
        "    lap.cek(\"...bisa dijalankan sebagai msig_analyst\", False, res[\"error\"], ...)\n"
        "else:\n"
        "    cols = set(res[\"columns\"])\n"
        "    need = {\"product_line\", \"claim_count\", \"total_claimed\"}\n"
        "    if lap.cek(\"Latihan M2.2: kolom output sesuai\", need <= cols, ...):\n"
        "        n = sum(kolom(res, \"claim_count\"))\n"
        "        amt = sum(v or 0 for v in kolom(res, \"total_claimed\"))\n"
        "        lap.cek(\"Latihan M2.2: total cocok dengan perhitungan independen\",\n"
        "                dekat(n, ref.n[0]) and dekat(amt, float(ref.amt[0] or 0)), ...)")
    add_code(s, X0, 1.3, CONTENT_W, 3.9, code, highlight=[8, 10, 11, 13], size=15,
             header="17_Praktikum/cek.py · cek_m2() — Latihan M2.2 block")
    cards = [("Input", "your `.sql` file + one fixed reference query (count + sum, year 2026)"),
             ("Compares", "3 column names exist · **sum over all rows** of claim_count and total_claimed"),
             ("Output", "✅ / ❌ line with ↳ petunjuk · summary \"x lulus, y gagal\" · `--json` for Streamlit")]
    for i, (k, v) in enumerate(cards):
        x = X0 + i * 4.1
        add_card(s, x, 5.32, 3.9, 1.23, k, v, accent="teal", body_size=14, title_size=15)
    set_notes(s, """
TUJUAN: Peserta membaca kode checker sendiri dan melihat bahwa yang dibandingkan adalah grand total.

CARA MEMBACA KODE (ikuti baris yang disorot):
- Baris 1–3: SQL peserta dijalankan sebagai msig_analyst; reference dihitung terpisah langsung dari fact_claim.
- Baris 8: need = tiga nama kolom wajib. need <= cols artinya "semua kolom wajib ada" (kolom ekstra boleh).
- Baris 10–11: kolom() mengambil semua nilai satu kolom; sum(...) menjumlahkan SEMUA baris. Distribusi per product_line tidak dilihat sama sekali.
- Baris 13: dekat() = toleransi relatif 1e-6 terhadap referensi.
lap.cek() mencetak ✅/❌ dan petunjuk; lap.ringkas() mencetak ringkasan "x lulus, y gagal, z dilewati". Opsi --json menulis hasil terstruktur yang dibaca Streamlit.

KLARIFIKASI: Checker tidak membandingkan teks SQL dengan file kunci. Dua SQL berbeda bisa sama-sama lulus.

PERTANYAAN KE PESERTA: "Dari kode ini, apakah checker tahu bila ada dua baris untuk product_line yang sama?" (tidak — baris itu hanya ikut dijumlahkan).

TRANSISI: Seperti apa output nyatanya?

DURASI: 1,5 menit
""")
    new["cek_code"] = s

    # --------------------------------------------------------------- cek actual output
    s = d.new_slide("cek.py M2 in action: actual output before the exercises", SEC_FV,
                    source="Execution: python 17_Praktikum/cek.py M2 (read-only), 2026-12-13, untouched latihan/ files; "
                           "17_Praktikum/M2_AI_Assisted_SQL/LAB.md (expected outputs)")
    top_chips(s, ["TERMINAL / CLI", "ACTUAL EVIDENCE"])
    out = ("$ python 17_Praktikum/cek.py M2\n"
           "=== M2 AI-Assisted SQL Engineering ===\n"
           "✅ Metadata aman untuk AI sudah diekstrak\n"
           "✅ Metadata untuk AI tidak memuat email/NIK — 0 temuan\n"
           "❌ Latihan M2.2: kolom output sesuai\n"
           "     kolom: ['?column?']\n"
           "❌ Latihan M2.3 m2_perbaiki_02_fanout.sql\n"
           "     hasil 14,006,451,720,084.00\n"
           "     seharusnya 2,207,552,930,015.00\n"
           "❌ … m2_perbaiki_03_null.sql  14,871 vs 16,207\n"
           "❌ … m2_perbaiki_05_tanggal.sql  1,064 vs 1,126\n"
           "✅ Latihan M2.4: hasil sama dengan query awal\n"
           "❌ Latihan M2.4: planner memakai index\n"
           "Ringkasan …: 3 lulus, 5 gagal, 0 dilewati")
    add_code(s, X0, 1.3, 7.6, 5.25, out, size=15, header="Terminal · repo root (abridged; ↳ petunjuk lines omitted)")
    tips = [("✅", "check passed"),
            ("❌ + ↳", "failed — the hint line says what to look at"),
            ("8 lines, not 9", "M2.2 total check runs only after the columns are right"),
            ("Target", "after the lab: **9 lulus, 0 gagal**")]
    for i, (k, v) in enumerate(tips):
        yy = 1.3 + i * 1.12
        add_text(s, 8.45, yy, 1.6, 0.98, k, size=15, bold=True, color="white", fill="navy", anchor="m", align="c",
                 rounded=True)
        add_text(s, 10.15, yy, 2.55, 0.98, v, size=15, fill="light", anchor="m", inset=0.08)
    add_text(s, 8.45, 5.85, 4.25, 0.7, "Reference values change after new pipeline runs — compare with "
             "\"seharusnya\", not with numbers in the slides.", size=13, italic=True, color="grey")
    set_notes(s, """
TUJUAN: Peserta tahu cara membaca output cek.py sebelum mulai praktik.

STATUS BUKTI: ACTUAL EVIDENCE — dijalankan read-only pada 2026-12-13 dengan file latihan yang belum dikerjakan. Output diringkas: judul pasangan dipotong dengan "…" dan baris "↳ petunjuk" tidak ditampilkan; isi angka dan status apa adanya.

CARA MEMBACA:
- Dua baris pertama ✅: metadata approved sudah ada dan tidak memuat pola email/NIK.
- M2.2 ❌ "kolom output sesuai": file masih berisi SELECT 1 → kolom ?column?. Karena kolom gagal, cek total M2.2 tidak dijalankan; itulah sebabnya hanya 8 baris status (target akhir 9).
- M2.3 ❌ tiga kali: "hasil" = angka query salah, "seharusnya" = referensi independen dari pairs.yaml. Fan-out membuat total klaim ~6× lebih besar.
- M2.4: hasil sudah sama (44 vs 44) karena query awal memang benar secara logika; yang gagal adalah rencana eksekusi (masih Seq Scan).

PENTING: angka referensi mengikuti isi warehouse saat itu. Bila pipeline dijalankan ulang, angka berubah — bandingkan dengan "seharusnya" di layar Anda sendiri.

PERTANYAAN KE PESERTA: "Mengapa M2.4 'hasil sama' sudah lulus padahal latihan belum dikerjakan?"

TRANSISI: PASS di sini berarti apa — dan tidak berarti apa?

DURASI: 1,5 menit
""")
    new["cek_out"] = s

    # --------------------------------------------------------------- cek limitation
    s = d.new_slide("What cek.py M2 proves — and what it cannot", SEC_FV,
                    source="Project: 17_Praktikum/cek.py — cek_m2(); WORKED_EXAMPLES.md D.6; read-only re-run with "
                           "12_Application/learning/sqlcheck.py m22_basic / m22_enhanced (2026-12-13)")
    top_chips(s, ["ACTUAL EVIDENCE"])
    add_table(s, X0, 1.3, 6.6, [
        ["Checked by cek_m2 (M2.2)", "NOT checked"],
        ["runs as msig_analyst, READ ONLY", "correct JOIN type"],
        ["3 required column names exist", "correct grain (1 row per product_line)"],
        ["sum(claim_count) = reference", "correct value per product_line"],
        ["sum(total_claimed) = reference", "no duplicate / missing / extra groups"],
        ["reference = one predefined query", "SQL semantics in general"],
    ], col_w=[3.3, 3.3], size=16, row_h=0.56)
    add_text(s, 7.45, 1.3, 5.25, 0.36, "Counter-example (ILLUSTRATIVE SQL, real run)", size=14, bold=True,
             color="white", fill="grey", anchor="m", inset=0.08)
    add_text(s, 7.45, 1.66, 5.25, 1.0, "`GROUP BY product_code` aliased as `product_line` → **12 rows** "
             "(UL-INV, HS-GOLD, …) instead of 6 product lines.", size=15, fill="light", anchor="m", inset=0.1)
    add_table(s, 7.45, 2.8, 5.25, [
        ["Check", "Result"],
        ["columns present", "PASS"],
        ["7,176 = 7,176 claims", "PASS"],
        ["1,040,874,385,005 = same", "PASS → cek.py LULUS"],
        ["groups 12 vs 6 (enhanced)", "FAIL"],
    ], col_w=[3.0, 2.25], size=15, row_h=0.44, highlight_rows=[3, 4], highlight_fill="lt_red")
    add_callout(s, "Passing cek.py M2 is necessary, not sufficient. It is not a universal SQL validator: read "
                "the SQL and reconcile per group.", y=5.4, h=1.1, size=18)
    set_notes(s, """
TUJUAN: Menyampaikan keterbatasan checker secara jujur — spec modul mewajibkan ini.

PENJELASAN:
- cek_m2 untuk M2.2 hanya memastikan SQL bisa jalan sebagai msig_analyst, tiga kolom wajib ada, dan GRAND TOTAL jumlah klaim serta total claimed sama dengan satu query referensi yang sudah ditentukan developer.
- Ia TIDAK membuktikan join type yang benar, grain yang benar, nilai per product_line yang benar, tidak adanya grup duplikat/hilang/ekstra, atau makna SQL secara umum. Untuk M2.3 sama: satu kolom (dijumlah) dibandingkan satu angka referensi.

CONTOH NYATA (ILLUSTRATIVE SQL, dijalankan read-only 2026-12-13, juga di WORKED_EXAMPLES D.6): SQL yang filter tanggalnya benar tetapi GROUP BY product_code dan memberi alias product_line menghasilkan 12 baris kode produk. Grand total tetap 7.176 klaim dan 1.040.874.385.005 → cek.py M2.2 LULUS. Padahal jawabannya salah grain. Enhanced validation di Streamlit menangkapnya: grup hilang 6, grup ekstra 12, kardinalitas 12 vs 6 → FAIL. Streamlit juga mencatat contoh lain: SQL yang menukar angka antar product_line tetap lulus bila totalnya sama.

PESAN: Lulus cek.py = syarat perlu, bukan bukti cukup. Tetap baca SQL (human review) dan lakukan rekonsiliasi per grup.

MISKONSEPSI: "Checker otomatis = SQL pasti benar." Checker hanya sebaik kriteria yang ditulis developer.

TRANSISI: Bagaimana Streamlit menambah pemeriksaan per grup?

DURASI: 2 menit
""")
    new["cek_limit"] = s

    # --------------------------------------------------------------- Streamlit enhanced validation
    s = d.new_slide("Streamlit M2 AI-SQL Validation: per-group checks on top", SEC_FV,
                    source="Project: 12_Application/views/18_m2_sql_validation.py; 12_Application/learning/sqlcheck.py — "
                           "run_readonly(), m22_basic(), m22_enhanced(); app.py section E")
    top_chips(s, ["STREAMLIT UI", "ACTUAL EVIDENCE"])
    add_text(s, X0, 1.3, CONTENT_W, 0.5, "http://127.0.0.1:8501  →  **E. Workshop M1–M8  →  M2 AI-SQL Validation**",
             size=17, fill="lt_blue", rounded=True, anchor="m", align="c")
    tabs = ["① Alur 14 langkah (M2.2): question → metadata → prompt → SQL → run → compare",
            "② Wrong vs Correct SQL (pairs.yaml): run all 7 pairs read-only",
            "③ Batasan checker & enhanced validation"]
    for i, t in enumerate(tabs):
        add_text(s, X0 + i * 4.07, 1.95, 3.95, 0.8, t, size=14, fill="light", line="blue", anchor="m", inset=0.08)
    add_table(s, X0, 2.9, 8.2, [
        ["Check (sqlcheck.py)", "Wrong date column", "product_code grain"],
        ["grand totals (m22_basic = cek_m2 logic)", "FAIL", "PASS"],
        ["no duplicate groups", "PASS", "PASS"],
        ["no missing groups", "PASS", "FAIL (6)"],
        ["no extra groups", "PASS", "FAIL (12)"],
        ["cardinality: rows = expected groups", "PASS (6 vs 6)", "FAIL (12 vs 6)"],
        ["per-group reconciliation", "FAIL", "FAIL"],
    ], col_w=[4.0, 2.1, 2.1], size=15, row_h=0.47, highlight_rows=[6])
    add_text(s, 9.0, 2.9, 3.7, 3.3,
             "**Same controls as cek.py, plus a guard:** msig_analyst · READ ONLY · statement_timeout 15 s · "
             "max 200 rows · ROLLBACK · one SELECT/WITH.\n\n**Not part of cek.py.** Official PASS/FAIL stays "
             "`cek.py M2`. The expected per-group query is shown in Trainer Mode only.",
             size=14, fill="lt_amber", rounded=True, anchor="m", inset=0.12)
    add_text(s, X0, 6.25, 8.2, 0.3, "Both SQL variants are ILLUSTRATIVE (WORKED_EXAMPLES D.5–D.6); results from "
             "read-only runs on 2026-12-13.", size=12, italic=True, color="grey")
    set_notes(s, """
TUJUAN: Menunjukkan enhancement per grup yang menutup celah checker, dan di mana menemukannya.

LOKASI: Streamlit (make app, http://127.0.0.1:8501) → section E. Workshop M1–M8 → halaman "M2 AI-SQL Validation". Tiga tab: ① alur 14 langkah M2.2, ② Wrong vs Correct SQL dari pairs.yaml, ③ Batasan checker & enhanced validation.

PENJELASAN TABEL (dua SQL ILLUSTRATIVE dari WORKED_EXAMPLES, dijalankan read-only 2026-12-13):
- Kolom "Wrong date column" = worked example tadi (incident_date_key). Grand total FAIL; grup lengkap 6 vs 6, tetapi per-group reconciliation FAIL karena setiap angka per lini produk salah.
- Kolom "product_code grain" = contoh pada slide keterbatasan. Grand total PASS (cek.py lulus), tetapi enhanced menemukan 6 grup hilang, 12 grup ekstra, kardinalitas 12 vs 6.
Enhanced validation = m22_enhanced(): grup duplikat, grup hilang, grup ekstra, kardinalitas, rekonsiliasi count & amount per product_line terhadap expected yang dihitung independen dari business requirement.

KONTROL EKSEKUSI: sama dengan cek.py (msig_analyst, READ ONLY, ROLLBACK) ditambah guard satu statement SELECT/WITH, timeout 15 detik, maksimal 200 baris. Halaman tidak punya input SQL bebas — ia membaca file latihan.

JUJUR: Enhanced validation BUKAN bagian cek.py; status resmi tetap cek.py M2. Query expected per grup hanya terlihat di Trainer Mode, karena hampir sama dengan solusi. Ingat: Trainer Mode/Participant Preview adalah pemisahan tampilan, bukan security boundary.

TRANSISI: Uji pemahaman bagian F.

DURASI: 2 menit
""")
    new["streamlit"] = s

    # --------------------------------------------------------------- KC2
    s = knowledge_check_slide(d, "Knowledge check: executes ≠ correct", SEC_FV, [
        "A query returns 6 plausible rows and no error. Name two independent checks before you trust it.",
        "In Case 1, what happens to the average if LEFT JOIN becomes INNER JOIN — and why?",
        "Why is adding DISTINCT not a fix for the fan-out in Case 2?",
        "cek.py M2 says LULUS. Describe one wrong SQL that would still pass, and what catches it.",
        "Why compare against an independent reference query instead of a stored \"correct SQL\" text?",
    ])
    set_notes(s, """
TUJUAN: Mengecek pemahaman bagian F (executes ≠ correct, checker dan keterbatasannya).

CARA MEMANDU: Pilih 3 pertanyaan bila waktu sempit (Q1, Q3, Q4). Minta peserta menjawab dengan menunjuk slide kasus atau slide checker yang relevan. Jawaban dan penjelasan: M2_Trainer_Teaching_Guide.md bagian Knowledge check (khusus trainer).

TRANSISI: Setelah SQL terbukti benar, baru kita boleh membuatnya cepat — OPTIMIZE.

DURASI: 3 menit
""")
    new["kc2"] = s

    # --------------------------------------------------------------- demo slides
    new["demo1"] = demo_slide(
        d, "Demo 1 — Safe metadata extraction (step06)", SEC_J,
        objective="prove the AI context holds structure only and the database itself refuses row access.",
        prerequisite="M1 done (warehouse loaded) · VS Code terminal at repo root · venv active.",
        steps=[("Step 1 — Open file", "VS CODE", "`05_AI_Assisted_SQL/step06_extract_metadata.py` — docstring, "
                "`ALLOWLIST`, `WAREHOUSE_RESTRICTED`"),
               ("Step 2 — Review logic", "VS CODE", "`extract()`: SET LOCAL ROLE msig_metadata_preparer → "
                "`denied_row_access()` → `inspect(conn)`; then `sanitize()`, `leak_check()`"),
               ("Step 3 — Execute", "TERMINAL / CLI", "`python 05_AI_Assisted_SQL/step06_extract_metadata.py`"),
               ("Step 4 — Inspect output", "TERMINAL / CLI", "JSON: \"status\": \"PASS\", row_access_check DENIED ×2, "
                "24 / 299 / 28, raw_records_exported 0, CLEAN"),
               ("Step 5 — Validate", "TERMINAL / CLI", "`python 17_Praktikum/cek.py M2` → ✅ metadata extracted · "
                "✅ no email/NIK (0 temuan)"),
               ("Step 6 — Interpret", "VS CODE", "open `ai_workspace/approved_metadata/database_schema.md`: names "
                "and types, no values; dim_customer identity columns absent"),
               ("Step 7 — Next", "TERMINAL / CLI", "`python 17_Praktikum/M2_AI_Assisted_SQL/buat_prompt.py` → Demo 2")],
        source="Project: 17_Praktikum/M2_AI_Assisted_SQL/LAB.md (M2.1); step06_extract_metadata.py; cek.py cek_m2()",
        size=15)
    set_notes(new["demo1"], """
TUJUAN DEMO: Membuktikan secara langsung bahwa metadata untuk AI tidak berisi baris data dan bahwa database menolak akses baris untuk role ekstraksi.

PERSIAPAN: M1 selesai (warehouse terisi), terminal VS Code di root repo, venv aktif. step06 hanya membaca katalog (transaksi di-rollback) tetapi MENULIS file JSON/MD ke outputs/internal, ai_workspace/approved_metadata dan evidence 05_sql — aman untuk diulang.

LANGKAH: ikuti 7 langkah di slide. Saat Step 4, tunjuk tiga baris: row_access_check (DENIED dua kali), raw_records_exported 0, post_export_leak_check CLEAN. Saat Step 6, buka database_schema.md dan cari "full_name" di bagian warehouse.dim_customer — tidak ada.

YANG BISA SALAH: role "msig_metadata_preparer" does not exist → step02 belum dijalankan (ulangi M1.1). "status": "FAIL" → role ternyata bisa membaca baris; hentikan dan jangan kirim metadata ke AI.

PERTANYAAN KE PESERTA: "Apa yang akan Anda tunjukkan ke tim compliance sebagai bukti?"

DURASI: 4 menit
""")
    new["demo2"] = demo_slide(
        d, "Demo 2 — From prompt to verified AI SQL (Lab M2.2)", SEC_J,
        objective="run the full loop: safe prompt → AI draft → restricted execution → independent comparison.",
        prerequisite="Demo 1 done · an AI chat open · never paste .env, passwords or query results.",
        steps=[("Step 1 — Open file", "TERMINAL / CLI", "`python 17_Praktikum/M2_AI_Assisted_SQL/buat_prompt.py` → "
                "\"Prompt ditulis … 3 tabel\", leak check BERSIH"),
               ("Step 2 — Review logic", "VS CODE", "`latihan/m2_prompt_siap_tempel.md`: common context + question "
                "+ metadata of 3 tables only"),
               ("Step 3 — Execute", "BROWSER", "paste the whole prompt into the AI chat; copy only the SQL into "
                "`latihan/m2_sql_dari_ai.sql` (replace SELECT 1;)"),
               ("Step 4 — Inspect output", "TERMINAL / CLI", "`python 17_Praktikum/jalankan_sql.py` + path of "
                "`m2_sql_dari_ai.sql` + `--tampil` (LAB M2.2 Langkah 4)"),
               ("Step 5 — Validate", "TERMINAL / CLI", "`python 17_Praktikum/cek.py M2` → two \"Latihan M2.2\" "
                "lines ✅, or ❌ with ↳ petunjuk"),
               ("Step 6 — Interpret", "VS CODE", "still read the SQL: date column, join type, grain. "
                "LULUS = columns + grand totals match"),
               ("Step 7 — Next", "STREAMLIT UI", "check the same SQL per group in M2 AI-SQL Validation → Demo 3")],
        source="Project: 17_Praktikum/M2_AI_Assisted_SQL/LAB.md (M2.2); buat_prompt.py; jalankan_sql.py; cek.py",
        size=15)
    set_notes(new["demo2"], """
TUJUAN DEMO: Menjalankan alur WRITE → VALIDATE seperti yang akan dikerjakan peserta di M2.2.

CATATAN PENTING:
- buat_prompt.py tidak memanggil AI dan tidak membuka koneksi database; ia menimpa latihan/m2_prompt_siap_tempel.md. Jangan edit file prompt itu manual.
- Hanya isi file prompt yang dikirim ke AI. Jangan menempelkan isi .env, password, atau hasil query (raw records).
- Perintah lengkap Step 4: python 17_Praktikum/jalankan_sql.py 17_Praktikum/M2_AI_Assisted_SQL/latihan/m2_sql_dari_ai.sql --tampil
- jalankan_sql.py (Step 4) berjalan sebagai user .env (pemilik DB) lalu COMMIT. Karena itu file latihan hanya boleh SELECT, dan permission denied baru terlihat di cek.py (Step 5) yang memakai msig_analyst READ ONLY.
- Jangan pernah membuka atau menampilkan SQL di folder kunci/ saat demo; bila AI menghasilkan SQL yang gagal, gunakan baris "↳ petunjuk" dan minta AI memperbaikinya — catat apa yang diperbaiki.

INTERPRETASI (Step 6): LULUS berarti kolom dan grand total cocok. Tetap baca SQL-nya: kolom tanggal mana yang difilter, jenis join, satu baris per product_line? Lanjutkan ke Demo 3 untuk cek per grup.

PERTANYAAN KE PESERTA: "SQL Anda berbeda dengan teman, keduanya lulus. Mana yang benar?"

DURASI: 5 menit
""")
    new["demo3"] = demo_slide(
        d, "Demo 3 — Streamlit M2 AI-SQL Validation (per-group check)", SEC_J,
        objective="compare the cek.py-style grand total with the per-group reconciliation for the same SQL.",
        prerequisite="`make app` running (http://127.0.0.1:8501) · m2_sql_dari_ai.sql holds SQL, not SELECT 1;",
        steps=[("Step 1 — Open", "BROWSER", "http://127.0.0.1:8501 → sidebar **E. Workshop M1–M8 → "
                "M2 AI-SQL Validation**"),
               ("Step 2 — Review logic", "STREAMLIT UI", "tab ①: business question, metadata internal vs approved, "
                "sanitization diff, prompt, SQL file"),
               ("Step 3 — Execute", "STREAMLIT UI", "click **▶ Jalankan SQL AI + referensi (read-only)** "
                "(msig_analyst · READ ONLY · 15 s · ROLLBACK)"),
               ("Step 4 — Inspect output", "STREAMLIT UI", "steps 9–13: SQL output, reference output, "
                "comparison table, PASS/FAIL preview"),
               ("Step 5 — Validate", "STREAMLIT UI", "tab ③: **▶ Jalankan enhanced validation pada SQL M2.2 "
                "(read-only)** → per-group table"),
               ("Step 6 — Interpret", "STREAMLIT UI", "grand totals PASS but per-group FAIL ⇒ the SQL is wrong "
                "even though cek.py passes"),
               ("Step 7 — Next", "TERMINAL / CLI", "official status: `python 17_Praktikum/cek.py M2`; continue "
                "with M2.3 fixes")],
        source="Project: 12_Application/views/18_m2_sql_validation.py; learning/sqlcheck.py; Makefile target app",
        size=15)
    set_notes(new["demo3"], """
TUJUAN DEMO: Memperlihatkan bahwa satu SQL bisa lulus grand total tetapi gagal per grup, memakai halaman Streamlit yang sama dengan yang dipakai peserta.

PERSIAPAN: make app (Streamlit di 127.0.0.1:8501). Halaman membaca file latihan/m2_sql_dari_ai.sql; tidak ada kotak input SQL bebas. Tombol hanya MEMBACA; refresh halaman tidak menjalankan ulang.

LANGKAH: ikuti slide. Di tab ① tunjuk langkah 5 (selisih internal → approved) agar peserta melihat kolom yang dibuang. Di tab ③, setelah enhanced validation, baca tabel pemeriksaan: duplikat, hilang, ekstra, kardinalitas, per-group.

TIPS TRAINER: Untuk menunjukkan kasus "lulus cek.py tetapi salah grain", pakai contoh product_code dari WORKED_EXAMPLES D.6 di laptop trainer — jangan memakai SQL kunci di layar peserta. Sumber "kunci/ (trainer)" di halaman ini hanya muncul di Trainer Mode dan bukan untuk diproyeksikan saat peserta masih mengerjakan.

JUJUR: Status resmi tetap cek.py M2. Enhanced validation adalah fitur tambahan.

DURASI: 4 menit
""")

    # =============================================================== perbaikan slide lama
    # slide 14 (Inspector): label evidence
    top_chips(S[14], ["ACTUAL EVIDENCE"])
    append_notes(S[14], "TAMBAHAN (enhancement): Slide berikutnya memperlihatkan kode sanitize(); slide sebelumnya "
                        "adalah peta pipeline lengkap. Angka di kartu kanan = evidence metadata_extraction_report.json "
                        "(ekstraksi 2026-12-13).")
    top_chips(S[16], ["ACTUAL EVIDENCE"])
    top_chips(S[9], ["ILLUSTRATIVE EXAMPLE", "ACTUAL EVIDENCE"])
    top_chips(S[24], ["ACTUAL EVIDENCE"])
    replace_in_slide(S[24], "Seven SQL mistakes that run without errors",
                     "The seven patterns, measured on the project warehouse", count_required=1)
    append_notes(S[24], "TAMBAHAN (enhancement): Slide ini sekarang datang SETELAH tujuh slide kasus dengan tabel "
                        "contoh. Gunakan sebagai bukti bahwa pola yang sama terjadi di warehouse proyek (evidence "
                        "snapshot 2026-12-02, sql_pairs_validation.md). Angka 'seharusnya' di cek.py hari ini bisa "
                        "berbeda karena isi warehouse berubah. Pasangan 02, 03, 05 adalah topik latihan M2.3 — "
                        "jangan tampilkan SQL benar dari folder kunci.")
    top_chips(S[28], ["ACTUAL EVIDENCE"])
    top_chips(S[30], ["ACTUAL EVIDENCE"])
    # slide 26: klarifikasi cek.py
    replace_in_slide(S[26], "cek.py compares AI SQL with a reference in a READ ONLY transaction",
                     "cek.py: required columns + grand totals vs a reference (not per group)", count_required=1)
    append_notes(S[26], "TAMBAHAN (enhancement): cek.py M2 hanya membandingkan kolom wajib dan grand total dengan "
                        "satu query referensi; ia tidak membuktikan join, grain, atau nilai per grup. Detailnya ada "
                        "di slide 'What cek.py M2 proves — and what it cannot' dan Streamlit M2 AI-SQL Validation.")
    # slide 36: label LAB yang benar + chips + tanpa kunci
    sl = S[36]
    top_chips(sl, ["TERMINAL / CLI", "VS CODE", "STREAMLIT UI"])
    replace_in_slide(sl, "Step 1 · Safe metadata", "M2.1 · Safe metadata", count_required=1)
    replace_in_slide(sl, "Step 3 · Seven pitfalls", "M2.3 · Observe 7 pairs", count_required=1)
    replace_in_slide(sl, "Observe: AI result = independent reference",
                     "Observe: columns + grand total = reference", count_required=1)
    replace_in_slide(sl, "Trainer demo: Steps 1 and 3", "Trainer demo: Demos 1–3 (M2.1, M2.2, Streamlit)",
                     count_required=1)
    replace_in_slide(sl, "latihan/*.sql; kunci/*.sql; 17_Praktikum/cek.py", "latihan/*.sql; 17_Praktikum/cek.py",
                     count_required=1)
    set_notes(sl, """
TUJUAN: Peserta tahu apa yang dijalankan sendiri di slot praktik dan bagaimana memverifikasinya.

KONSEP UTAMA & PENJELASAN: LAB.md M2 dirancang ±90 menit (M2.1 15, M2.2 25, M2.3 30, M2.4 20), sedangkan slot praktik di sesi ini 20 menit. Rekomendasi: trainer sudah mendemokan M2.1 dan alur M2.2 (Demo 1–3); peserta mengerjakan M2.2 (prompt aman → SQL dari AI → cek.py) dan satu perbaikan M2.3 (misalnya fan-out). M2.4 (optimasi non-sargable dengan EXPLAIN ANALYZE) didemokan trainer atau dijadikan pekerjaan lanjutan. Target akhir cek.py M2: 9 lulus, 0 gagal.

ATURAN: Asisten AI bebas (Claude, ChatGPT, Copilot, Gemini), tetapi hanya isi m2_prompt_siap_tempel.md yang boleh ditempel. Hasil SELECT * adalah raw records — jangan ditempel ke AI publik. step06b menjalankan 7 pasangan SQL contoh (bukan SQL Anda); cek.py memeriksa SQL Anda.

KONTEKS EKSEKUSI: semua perintah di slide dijalankan di TERMINAL VS Code dari root repo dengan venv aktif; file .sql diedit di VS CODE; pemeriksaan per grup tersedia di STREAMLIT UI (M2 AI-SQL Validation).

BILA PESERTA BUNTU: ikuti Hint 1–3 di LAB.md dan baris "↳ petunjuk" dari cek.py. Solusi referensi hanya ditunjukkan trainer setelah Hint 3, tidak diproyeksikan ke seluruh kelas.

TRANSISI: Ringkasan dan jembatan ke M3.

DURASI: 20 menit
""")
    # slide 37: notes tanpa jawaban
    set_notes(S[37], """
TUJUAN: Merangkum WRITE · REVIEW · OPTIMIZE dan menguji pemahaman inti.

CARA MEMBAWAKAN: Ulangi tiga kemampuan dan empat prinsip (Correct, Efficient, Secure, Reliable). Ajukan Q1–Q5 ke kelas; minta jawaban yang merujuk ke slide atau bukti tertentu (mis. pipeline metadata, Case 2, slide keterbatasan cek.py, benchmark B3). Jawaban dan penjelasan lengkap ada di M2_Trainer_Teaching_Guide.md bagian Knowledge check (khusus trainer) — speaker notes ini ikut dibagikan ke peserta, jadi jawaban tidak ditulis di sini.

OUTPUT RESMI: Optimized SQL Patterns (M2_Optimized_SQL_Patterns.md).

JEMBATAN KE M3: SQL yang benar dan efisien tetap bisa membaca data yang hilang, duplikat, tidak valid, atau tidak biasa. M3 membahas data quality gate dan anomaly detection agar datanya sendiri bisa dipercaya.

DURASI: 4 menit
""")
    # slide 2: catatan struktur baru
    append_notes(S[2], "TAMBAHAN (enhancement): Deck kini memuat 7 slide kasus 'executes ≠ correct', bagian cek.py "
                       "M2 + keterbatasannya, 3 demo, dan 2 knowledge check. Slide berlabel OPTIONAL boleh dilewati "
                       "agar tetap 75 menit — lihat alokasi waktu di M2_Trainer_Teaching_Guide.md.")

    # =============================================================== hapus & urutkan
    d.delete(S[21])
    d.delete(S[25])
    order = ([S[i] for i in range(1, 14)] +
             [new["pipeline"], S[14], new["sanitize"], S[15], S[16], S[17], new["restricted"],
              new["restricted_code"], new["kc1"]] +
             [S[18], S[19], S[20], new["worked"], S[22]] +
             [S[23], new["roadmap"], new["case1"], new["case2"], new["case3"], new["case4"], new["case5"],
              new["case6"], new["case7"], S[24], S[26], new["cek_flow"], new["cek_code"], new["cek_out"],
              new["cek_limit"], new["streamlit"], new["kc2"]] +
             [S[i] for i in range(27, 36)] +
             [new["demo1"], new["demo2"], new["demo3"], S[36], S[37], S[38]])
    assert len(order) == len(d.slides), (len(order), len(d.slides))
    for i, sl in enumerate(order):
        d.move(sl, i)
    add_slide_numbers(d, S[2])
    return d.save(OUT)


def add_slide_numbers(d, template):
    """Slide baru dari Deck.new_slide() tidak membawa placeholder nomor slide (layout punya, slide tidak).
    Salin elemen placeholder SLIDE_NUMBER dari slide lama (field slidenum → otomatis mengikuti urutan)."""
    import copy
    src = [ph for ph in template.placeholders if ph.placeholder_format.type == 13]
    assert src, "template tanpa nomor slide"
    for sl in d.slides:
        if not any(ph.placeholder_format.type == 13 for ph in sl.placeholders):
            sl.shapes._spTree.append(copy.deepcopy(src[0]._element))


if __name__ == "__main__":
    p = build()
    from pptx import Presentation
    print(f"OK {p.relative_to(ROOT)} · {len(Presentation(str(p)).slides)} slides")

    # Versi Bahasa Indonesia (ADDENDUM GUIDE_PPT): layout identik, teks dari build/id_translations.json.
    from translate_deck import build_id  # sys.path sudah memuat 18_Presentation_Tools
    BUILD_DIR = ROOT / "18_M2_Presentation" / "build"
    EN_PATH = OUT
    ID_PATH = ROOT / "18_M2_Presentation" / "M2_AI_Assisted_SQL_Engineering_MSIG_ID.pptx"
    build_id(EN_PATH, BUILD_DIR / "id_translations.json", ID_PATH)
