"""buat_prompt.py — Latihan M2.2: susun prompt AI yang AMAN (hanya metadata yang sudah disetujui).

Sumber yang dipakai (keduanya tanpa nilai data):
  - 05_AI_Assisted_SQL/prompts/_common_context.md                       (aturan dialek, privasi, grain)
  - 05_AI_Assisted_SQL/ai_workspace/approved_metadata/database_schema.md (hasil step06, kolom RESTRICTED dibuang)
Hanya tabel yang relevan yang disertakan (data minimization).

Pemakaian:
    python 17_Praktikum/M2_AI_Assisted_SQL/buat_prompt.py
    → menulis 17_Praktikum/M2_AI_Assisted_SQL/latihan/m2_prompt_siap_tempel.md  (salin seluruh isinya ke asisten AI)

Catatan:
  - Skrip ini TIDAK memanggil AI dan tidak membuka koneksi database; ia hanya membaca dua file di atas.
  - m2_prompt_siap_tempel.md di-generate ulang (ditimpa) setiap kali skrip dijalankan — jangan diedit manual.
  - Prasyarat: step06_extract_metadata.py sudah dijalankan (exercise M2.1 di LAB.md).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for s in (sys.stdout,):
    try:
        s.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

TABEL = ["warehouse.fact_claim", "warehouse.dim_product", "warehouse.dim_date"]
PERTANYAAN = """**Business question:** For claims SUBMITTED in calendar year 2026: number of claims and total claimed amount
per product line.

**Required output columns (exact names):** product_line, claim_count, total_claimed
**Grain of result:** one row per product_line.
**Expected check:** sum of claim_count over all rows = number of fact_claim rows submitted in 2026."""


def potong_tabel(md: str, nama: str) -> str:
    """Ambil bagian markdown untuk satu tabel (heading "### `<nama>`") dari metadata yang sudah disetujui.

    Berhenti di heading tabel/bagian berikutnya. SystemExit bila tabel tidak ditemukan (metadata belum diekstrak).
    """
    m = re.search(rf"^### `{re.escape(nama)}`.*?(?=^### `|^## |\Z)", md, flags=re.S | re.M)
    if not m:
        raise SystemExit(f"Tabel {nama} tidak ada di metadata — jalankan dulu step06_extract_metadata.py")
    return m.group(0).strip()


def main() -> None:
    """Susun prompt siap tempel: konteks umum + pertanyaan bisnis + metadata HANYA untuk tabel di TABEL.

    Hasil ditulis ke latihan/m2_prompt_siap_tempel.md, lalu dipindai pola email/NIK/API key sebagai cek kebocoran.
    """
    meta_p = ROOT / "05_AI_Assisted_SQL/ai_workspace/approved_metadata/database_schema.md"
    if not meta_p.exists():
        raise SystemExit("Metadata belum ada. Jalankan: python 05_AI_Assisted_SQL/step06_extract_metadata.py")
    konteks = (ROOT / "05_AI_Assisted_SQL/prompts/_common_context.md").read_text(encoding="utf-8")
    konteks = konteks.split("\n", 1)[1].strip()          # buang judul file
    md = meta_p.read_text(encoding="utf-8")
    bagian = "\n\n".join(potong_tabel(md, t) for t in TABEL)
    prompt = (f"{konteks}\n\n---\n\n{PERTANYAAN}\n\n---\n\n## Approved metadata (structure only, no data values)\n\n"
              f"{bagian}\n")
    out = ROOT / "17_Praktikum/M2_AI_Assisted_SQL/latihan/m2_prompt_siap_tempel.md"
    out.write_text(prompt, encoding="utf-8")
    bocor = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|\b\d{16}\b|sk-[A-Za-z0-9-]{10,}", prompt)
    print(f"✅ Prompt ditulis: {out.relative_to(ROOT)} ({len(prompt):,} karakter, {len(TABEL)} tabel)")
    print(f"   Pemeriksaan kebocoran (email/NIK/API key): {'BERSIH' if not bocor else 'DITEMUKAN ' + str(bocor)}")
    print("   Salin SELURUH isi file itu ke asisten AI, lalu tempel SQL jawabannya ke latihan/m2_sql_dari_ai.sql")


if __name__ == "__main__":
    main()
