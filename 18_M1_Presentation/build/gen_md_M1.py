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

### Knowledge check: incremental load and watermark (slide {kc_inc})
1. **Timestamp-only bisa kehilangan baris** karena `updated_at > :wm_ts` membuang baris dengan timestamp SAMA dengan watermark yang belum terambil (ties). Query tetap sukses, tidak ada error — kehilangan bersifat diam-diam. `>=` mengambilnya tetapi membaca ulang baris lama (duplikat).
2. **(10:00:00, 102):** baris dengan updated_at = 10:00:00 dan pk > 102 (103, 104), lalu semua baris dengan updated_at > 10:00:00 (105), selama ≤ `:upper`. 101 dan 102 tidak diambil lagi.
3. **now() database:** satu jam untuk semua tabel dalam satu run (snapshot konsisten), sama dengan jam yang menulis/memvalidasi data di database; jam laptop/worker bisa berbeda (clock skew) dan berbeda antar mesin Airflow.
4. **Rekonsiliasi PASS tidak membuktikan** tidak ada baris sumber yang terlewat: `reconcile()` membandingkan staging (raw/stg) dengan warehouse; `source_count` disimpan tetapi tidak dibandingkan. Ia membuktikan setiap baris yang DIEKSTRAK tercatat (published + quarantined + duplicates). Kelengkapan extract dijaga watermark (composite + upper bound), idealnya ditambah rekonsiliasi sumber per periode.
5. **Gagal di warehouse_publish:** publish atomik (rollback), task reconciliation/commit_watermark tidak sukses → `commit_watermark()` menolak; watermark tetap nilai lama. Run berikutnya membaca ulang perubahan yang sama dari watermark lama; upsert idempoten mencegah dobel (Scenario D: 2026-07-29 19:51:38+07 tetap → rerun maju ke 2026-07-30 19:54:16+07).
6. **Update status tidak menambah baris** karena grain fact_claim = satu baris per claim_id dan publish memakai `ON CONFLICT (claim_id) DO UPDATE` (dengan guard `source_updated_at`). Evidence: 35 klaim baru + 40 update → fact_claim +35.

### Knowledge check: streaming, offsets, outbox and CDC (slide {kc_st})
1. **Consumer** memproses event (validasi, tulis ke tabel). Broker (LocalLog/Kafka) hanya menerima, menyimpan durable per partition dengan offset, dan menyediakan event untuk dibaca; tidak menghapus setelah dibaca (retention), tidak mentransformasi.
2. **Crash sebelum commit:** offset masih di posisi lama (0/0/0) → saat restart 40 event dikirim ulang (at-least-once) → `INSERT … ON CONFLICT (event_id) DO NOTHING` melewatinya (duplicates_skipped) → tabel tetap 3.883 baris unik, tidak ada yang hilang.
3. **Commit sebelum write:** bila crash setelah commit dan sebelum write, event yang belum ditulis tidak akan dibaca lagi → data hilang (at-most-once).
4. **Outbox satu transaksi:** agar baris klaim dan event commit/rollback bersama; tanpa itu (dual write) crash di antara dua langkah menghasilkan event hilang atau event "hantu" untuk data yang di-rollback.
5. **CDC (WAL)** menghilangkan masalah ties, late commit (urutan commit di log, bukan timestamp), clock skew (tidak bergantung jam aplikasi), dan menangkap hard DELETE. Masih perlu: idempotent apply (guard LSN), pengelolaan replication slot.
6. **Replay inserted 0** karena semua event_id sudah ada di `staging.stream_claim_events` (PK event_id) → semua dihitung duplicates_skipped; sink idempoten.

### Knowledge check and bridge to M2 (slide {kc_end})
- **Q1 Staging:** area terisolasi untuk inspeksi, cleansing, validasi, karantina, dan reprocessing tanpa mengganggu sumber atau mengotori warehouse; menyimpan data apa adanya (landing/raw) untuk diproses ulang.
- **Q2 Batch vs streaming:** ketika bisnis menerima delay (laporan harian/bulanan, rekonsiliasi), dan kesederhanaan/biaya lebih penting daripada latensi.
- **Q3 Kafka vs Debezium:** Debezium menangkap perubahan dari WAL (CDC) dan bertindak sebagai producer; Kafka menyimpan dan mendistribusikan event ke consumer.
- **Q4 Watermark tidak boleh maju setelah batch gagal:** data batch itu belum terpublikasi; jika watermark maju, perubahan itu tidak akan pernah diambil lagi (hilang diam-diam). Ditegakkan `warehouse.commit_watermark()`.
- **Q5 DAG vs task:** DAG = workflow lengkap beserta dependensi dan jadwal; task = satu unit kerja di dalamnya (mis. incremental_extract).
- **Bonus:** AI-assisted = AI membantu saat menulis kode (development time, M2); AI-enabled = model AI berjalan di dalam pipeline saat runtime (anomaly_inference, claim_risk_classification, M3/M5).
"""


def main():
    by_key = {m["new_key"]: m["no"] for m in MAN if m["new_key"]}
    kc_end = next(m["no"] for m in MAN if m["title"].startswith("Knowledge check and bridge"))
    # ------------------------------------------------------------------ storyboard
    out = ["# M1 — Data Engineering Fundamentals · Slide Storyboard", "",
           f"Deck: `M1_Data_Engineering_Fundamentals_MSIG.pptx` (English) dan `M1_Data_Engineering_Fundamentals_MSIG_ID.pptx` "
           f"(Bahasa Indonesia, layout & nomor slide identik) · **{len(MAN)} slide** · 16:9 · 90 menit (termasuk 20 menit praktik). "
           "Dibangun ulang oleh `build/build_M1.py` dari `build/baseline/` — jangan edit PPTX manual. File ini "
           "digenerate oleh `build/gen_md_M1.py` dari `build/slide_manifest.json` (selalu sinkron dengan deck).",
           "", "Audience: trainer dan peserta (participant-safe: tidak berisi kunci jawaban). Last verified: 2026-12-13.",
           "", "Storyline: WHY (masalah bisnis) → WHAT (lifecycle, layers, contract) → HOW (watermark step by step, "
           "idempotency, reconciliation; streaming producer → broker → consumer → destination, offset, outbox, CDC) → "
           "IMPLEMENTATION (kode etl.py / warehouse.py / consumer.py) → OUTPUT (evidence) → VALIDATION (cek.py) → "
           "HANDS-ON (LAB M1).", "",
           "| # | Title | Section | Status | Duration |", "|---|---|---|---|---|"]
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
                f"**Duration:** {m['duration']}" + (f" · **New in enhancement**" if m['new_key'] else ""),
                f"- **Learning objective:** {field(n, 'TUJUAN')}",
                f"- **Detailed explanation:** {field(n, 'PENJELASAN')}"]
        if field(n, "CARA MEMBACA KODE"):
            out.append(f"- **How to read the code:** {field(n, 'CARA MEMBACA KODE')}")
        ex = field(n, "CONTOH") or field(n, "CONTOH ASURANSI")
        if ex:
            out.append(f"- **Example:** {ex}")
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
    body.append(KC_ANSWERS.format(kc_inc=by_key["kc_inc"], kc_st=by_key["kc_st"], kc_end=kc_end))
    tg.write_text(head + "\n".join(body))
    print("storyboard + trainer guide regenerated:", len(MAN), "slides")


if __name__ == "__main__":
    main()
