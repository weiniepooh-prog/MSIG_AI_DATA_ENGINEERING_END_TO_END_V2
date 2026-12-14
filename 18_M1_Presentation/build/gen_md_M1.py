"""gen_md_M1.py — regenerasi bagian per-slide Markdown M1 dari build/slide_manifest.json (hasil build_M1.py).

Menulis:
  * 18_M1_Presentation/M1_Slide_Storyboard.md            (seluruh file; per slide)
  * 18_M1_Presentation/M1_Trainer_Teaching_Guide.md       (bagian '## 7.' dst. diganti; bagian 1–6 dipertahankan
                                                          dari file, plus bagian Knowledge check answers)
Jalankan setelah build:  python3 18_M1_Presentation/build/gen_md_M1.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parent
MAN = json.loads((HERE / "slide_manifest.json").read_text())

DOC = "../16_Technical_Documentation/"
SEC_REFS = {
    "INTRODUCTION": "—",
    "A.": f"[MASTER walkthrough §0]({DOC}MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md)",
    "B.": f"[MASTER walkthrough §2 & §4]({DOC}MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [data_dictionary.md]({DOC}data_dictionary.md) · [configuration_reference.md]({DOC}configuration_reference.md)",
    "C.": f"[MASTER walkthrough §4 Data Ingestion dan ETL, §9 Warehouse]({DOC}MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [step_by_step_execution.md]({DOC}step_by_step_execution.md) · [WORKED_EXAMPLES.md]({DOC}WORKED_EXAMPLES.md)",
    "D.": "[04_Data_Engineering_Fundamentals/streaming/README.md](../04_Data_Engineering_Fundamentals/streaming/README.md) · "
          f"[known_limitations.md]({DOC}known_limitations.md)",
    "E.": f"[airflow_orchestration.md]({DOC}airflow_orchestration.md)",
    "F.": f"[ai_runtime_use_cases.md]({DOC}ai_runtime_use_cases.md) · [governance_and_security.md]({DOC}governance_and_security.md)",
    "G.": f"[MASTER walkthrough §0]({DOC}MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md) · [curriculum_mapping.md]({DOC}curriculum_mapping.md)",
    "H.": f"[curriculum_mapping.md]({DOC}curriculum_mapping.md)",
    "REFERENCES": "[M1_Reference_Register.md](M1_Reference_Register.md)",
}
LAB = "[LAB M1](../17_Praktikum/M1_Fundamentals/LAB.md)"
LAB_BY_SEC = {"B.": f"{LAB} M1.1–M1.2", "C.": f"{LAB} M1.2–M1.4", "D.": f"{LAB} M1.3", "G.": f"{LAB} M1.1–M1.5",
              "H.": f"{LAB} M1.5"}
STREAMLIT = {"B.": "B. Initial Setup → Step 1–4: Config → Source Loading; Database Explorer & ERD",
             "C.": "D. End-to-End Pipeline Execution → Step 5–13 per Run ID; Pipeline & Rekonsiliasi",
             "D.": "— (streaming demo is CLI-only; no Streamlit page)",
             "E.": "H. Execution History & Evidence → Run ID Traceability",
             "G.": "E. Workshop M1–M8 → Modul M1–M8 + cek.py"}


def field(notes: str, key: str) -> str:
    m = re.search(rf"^{key}:\s*(.*?)(?=\n\n[A-ZÀ-Ý &]+:|\Z)", notes, re.S | re.M)
    return m.group(1).strip().replace("\n", " ") if m else ""


def sec_key(sec: str) -> str:
    s = sec.strip().upper()
    for k in SEC_REFS:
        if s.startswith(k):
            return k
    return "REFERENCES" if s.startswith("REFERENCES") else "INTRODUCTION"


def source_of(text: str) -> str:
    for line in text.splitlines():
        if line.startswith("Source:"):
            return line[7:].strip()
    return "—"


KC_ANSWERS = """## 8. Knowledge check — kunci jawaban (TRAINER ONLY)

> File ini tidak ikut paket peserta (`buat_paket_peserta.py` mengecualikan `*Trainer*`). Jangan salin ke slide/notes.

### Knowledge check (slide {kc})
1. **Timestamp-only bisa kehilangan baris** karena `updated_at > :wm_ts` membuang baris dengan timestamp SAMA dengan watermark yang belum terambil (ties). Query tetap sukses, tidak ada error — kehilangan bersifat diam-diam. `>=` mengambilnya tetapi membaca ulang baris lama (duplikat). Solusi proyek: composite `(updated_at, pk)` (slide 14–15).
2. **Gagal di warehouse_publish:** publish atomik (rollback), task reconciliation tidak SUCCESS → `commit_watermark()` menolak (RuntimeError); watermark tetap nilai lama. Run berikutnya membaca ulang perubahan yang sama; upsert idempoten mencegah dobel (Scenario D: 2026-07-29 19:51:38+07 tetap → rerun maju ke 2026-07-30 19:54:16+07).
3. **Rekonsiliasi PASS tidak membuktikan** tidak ada baris sumber yang terlewat: `reconcile()` membandingkan staging dengan warehouse; `source_count` disimpan tetapi tidak dibandingkan. Ia membuktikan setiap baris yang DIEKSTRAK tercatat (published + quarantined + duplicates). Kelengkapan extract dijaga watermark (composite + upper bound).
4. **Crash sebelum commit:** offset masih di posisi lama (0/0/0) → saat restart 40 event dibaca ulang (at-least-once) → `INSERT … ON CONFLICT (event_id) DO NOTHING` melewatinya (43 duplicates skipped = 40 + 3 retry producer) → tabel tetap 3,883 baris unik, tidak ada yang hilang.
5. **Outbox satu transaksi:** baris klaim dan event commit/rollback bersama; tanpa itu (dual write) crash di antara dua langkah menghasilkan event hilang atau event "hantu" untuk data yang di-rollback.
6. **DAG vs task:** DAG = workflow lengkap beserta dependensi dan jadwal (mis. `msig_04_main_ai_pipeline`); task = satu unit kerja di dalamnya (mis. `incremental_extract`). Satu eksekusi DAG = DAG run; satu task dalam run = task instance.

### Pertanyaan diskusi tambahan (dari versi deck sebelumnya; opsional)
- **(10:00:00, 102) — baris mana berikutnya?** updated_at = 10:00:00 dengan pk > 102 (103, 104), lalu semua updated_at > 10:00:00 (105), selama ≤ `:upper`.
- **Mengapa now() database, bukan jam laptop?** Satu jam untuk semua tabel dalam satu run, sama dengan jam yang menulis data; jam worker bisa berbeda (clock skew).
- **Mengapa update status tidak menambah baris fact_claim?** Grain = satu baris per claim_id; `ON CONFLICT (claim_id) DO UPDATE` dengan guard `source_updated_at`. Evidence: 35 baru + 40 update → +35 baris.
- **Broker vs consumer?** Consumer memproses (validasi, tulis); broker hanya menyimpan per partition dengan offset dan menyediakan untuk dibaca (retention), tidak mentransformasi.
- **Commit offset sebelum write?** Crash setelah commit dan sebelum write → event tak pernah dibaca lagi → hilang (at-most-once).
- **Masalah watermark yang dihapus CDC?** Ties, late commit, clock skew (urutan log, bukan timestamp), plus menangkap hard DELETE; tetap perlu apply idempoten (guard LSN) dan pengelolaan replication slot.
- **Replay inserted 0?** Semua event_id sudah ada di `staging.stream_claim_events` (PK) → semua duplicates_skipped.
- **Staging untuk apa?** Area terisolasi untuk inspeksi, cleansing, validasi, karantina, reprocessing; menyimpan data apa adanya.
- **Batch vs streaming?** Batch bila bisnis menerima delay dan biaya/kesederhanaan lebih penting; streaming bila butuh freshness detik.
- **Kafka vs Debezium?** Debezium menangkap perubahan dari WAL (producer CDC); Kafka menyimpan dan mendistribusikan event.
- **AI-assisted vs AI-enabled?** AI-assisted = membantu saat development (M2); AI-enabled = model berjalan di pipeline saat runtime (M3/M5).
"""

CONDENSE_MAP = """## Peta kondensasi (ADDENDUM 3, 13 Des 2026): 60 → 39 slide

Slide yang dihapus tidak menghilangkan materi: inti speaker notes-nya dipindah ke slide tujuan sebagai paragraf **MATERI TAMBAHAN** (lihat "Detail moved from removed slides" per slide di bawah, dan Trainer guide §7).

| Slide versi 60 (dihapus/digabung) | Masuk ke slide (versi 39) |
|---|---|
| 5 Pipeline, lifecycle, workflow, task · 7 Data sources | 5 Lifecycle |
| 11 Operational vs analytical systems | 6 Three layers |
| 17 Watermark basics | 14 Ties |
| 21 Upper bound in code | 16 Safety lag (baris kode ditampilkan) |
| 23 Commit rule (Scenario D) | 18 commit_watermark() |
| 25 Idempotency | 19 Upsert |
| 28 Recap pitfalls | 20 Reconciliation |
| 29 Where does it run (CLI/GUI) | 21 Demo incremental (chip konteks per langkah) |
| 31 KC incremental · 45 KC streaming · 59 KC + bridge | 37 Knowledge check · 38 Key takeaways |
| 33 Choose by business need | 22 Batch vs streaming |
| 34 Database state vs event | 23 Producer → Kafka → Consumer |
| 39 Application event streaming | 27 Transactional outbox |
| 43 CDC vs app events, hybrid | 29 CDC consumer |
| 47 Orchestration coordinates | 31 Why orchestration |
| 49 How Airflow works · 51 Pentaho & managed Airflow | 33 Airflow in our project |
| 53 AI inside the pipeline · 54 Responsible AI | 34 Three roles of AI |
| 56 One project, eight modules | 35 End-to-end architecture |
| 58 Five questions | 38 Key takeaways and next: M2 |

Slide baseline yang dipertahankan dibangun ulang sebagai slide baru dengan tipografi seragam (body 18–20 pt, tabel/kode ≥ 16 pt, judul satu baris 30 pt); hanya cover yang tetap slide baseline.
"""


def main():
    by_key = {m["new_key"]: m["no"] for m in MAN if m["new_key"]}
    # ------------------------------------------------------------------ storyboard
    out = ["# M1 — Data Engineering Fundamentals · Slide Storyboard", "",
           f"Deck: `M1_Data_Engineering_Fundamentals_MSIG.pptx` (English) dan `M1_Data_Engineering_Fundamentals_MSIG_ID.pptx` "
           f"(Bahasa Indonesia, layout & nomor slide identik) · **{len(MAN)} slide** · 16:9 · 90 menit (termasuk 20 menit praktik; durasi notes berjumlah tepat 90 menit). "
           "Dibangun ulang oleh `build/build_M1.py` dari `build/baseline/` — jangan edit PPTX manual. File ini "
           "digenerate oleh `build/gen_md_M1.py` dari `build/slide_manifest.json` (selalu sinkron dengan deck).",
           "", "Audience: trainer dan peserta (participant-safe: tidak berisi kunci jawaban). Last verified: 2026-12-13.",
           "", "Storyline: WHY (masalah bisnis) → WHAT (lifecycle, layers, contract) → HOW (watermark step by step, "
           "idempotency, reconciliation; streaming producer → broker → consumer → destination, offset, outbox, CDC) → "
           "IMPLEMENTATION (kode etl.py / warehouse.py / consumer.py) → OUTPUT (evidence) → VALIDATION (cek.py) → "
           "HANDS-ON (LAB M1).", "",
           CONDENSE_MAP, "| # | Title | Section | Status | Duration |", "|---|---|---|---|---|"]
    for m in MAN:
        out.append(f"| {m['no']} | {m['title']} | {m['section'].split('·')[0].strip()} | "
                   f"{'Optional' if m['optional'] else 'Core'} | {m['duration']} |")
    out.append("")
    for m in MAN:
        sk = sec_key(m["section"])
        n = m["notes"]
        q = field(n, "PERTANYAAN KE PESERTA") or field(n, "PERTANYAAN PESERTA")
        q = re.sub(r"—\s*Jawab:.*", "— diskusikan; jawaban konsep di speaker notes / Trainer guide.", q)
        demo = ""
        if m["title"].startswith("Demo:"):
            demo = " ".join(l for l in m["text"].splitlines() if l and not l.startswith("Source:"))
        out += [f"## Slide {m['no']} — {m['title']}", "",
                f"- **Section:** {m['section']} · **Status:** {'Optional' if m['optional'] else 'Core'} · "
                f"**Duration:** {m['duration']}",
                f"- **Learning objective:** {field(n, 'TUJUAN')}",
                f"- **Detailed explanation:** {field(n, 'PENJELASAN')}"]
        if field(n, "CARA MEMBACA KODE"):
            out.append(f"- **How to read the code:** {field(n, 'CARA MEMBACA KODE')}")
        ex = field(n, "CONTOH") or field(n, "CONTOH ASURANSI")
        if ex:
            out.append(f"- **Example:** {ex}")
        extra = [p_.split(":", 1)[1].strip() for p_ in n.split("\n\n") if p_.startswith("MATERI TAMBAHAN:")]
        for e in extra:
            out.append(f"- **Detail moved from removed slides:** {e}")
        if field(n, "LANGKAH LANJUTAN"):
            out.append(f"- **Next step after the demo:** {field(n, 'LANGKAH LANJUTAN')}")
        out.append(f"- **Relevant source:** {source_of(m['text'])}")
        if demo:
            out.append(f"- **Demo instruction (as on slide):** {demo}")
        if "EXPECTED" in n or "Expected output" in n:
            pass
        out += [f"- **Common participant question:** {q or '—'}",
                f"- **Technical docs:** {SEC_REFS[sk]}",
                f"- **Lab:** {LAB_BY_SEC.get(sk, '—')} · **Streamlit:** {STREAMLIT.get(sk, '—')}", ""]
    (FOLDER / "M1_Slide_Storyboard.md").write_text("\n".join(out))

    # ------------------------------------------------------------------ trainer guide §7 + §8
    tg = FOLDER / "M1_Trainer_Teaching_Guide.md"
    head = tg.read_text().split("\n## 7.")[0].rstrip()
    body = ["", "", "## 7. Penjelasan per slide (identik dengan speaker notes)", ""]
    for m in MAN:
        body += [f"### Slide {m['no']} — {m['title']}",
                 f"_{m['section']} · {'Opsional' if m['optional'] else 'Inti'} · {m['duration']}_", ""]
        for para in m["notes"].split("\n\n"):
            k, _, v = para.partition(":")
            body.append(f"- **{k}:** {v.strip()}" if v and k.isupper() else f"- {para}")
        body.append("")
    body.append(KC_ANSWERS.format(kc=by_key["r_kc"]))
    tg.write_text(head + "\n".join(body))
    print("storyboard + trainer guide regenerated:", len(MAN), "slides")


if __name__ == "__main__":
    main()
