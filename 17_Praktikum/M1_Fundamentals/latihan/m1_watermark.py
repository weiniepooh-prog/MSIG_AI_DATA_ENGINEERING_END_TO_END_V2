"""Latihan M1.4 — Incremental extract dengan composite watermark.

Konteks
  Pipeline incremental hanya mengambil baris yang BERUBAH sejak run terakhir. Posisi terakhir disimpan di
  monitoring.watermarks sebagai pasangan (last_updated_at, last_pk).

Tugas
  Lengkapi fungsi query_incremental() agar:
    1. tidak ada baris yang HILANG walaupun banyak baris punya updated_at yang SAMA persis (ties),
    2. tidak ada baris yang terambil DUA KALI,
    3. tidak mengambil baris yang lebih baru dari batas atas :upper (snapshot yang konsisten),
    4. urutannya stabil (deterministik).
  Parameter yang tersedia saat query dijalankan: :wm_ts (timestamp watermark), :wm_pk (primary key watermark),
  :upper (batas atas).

Cek hasil:  python 17_Praktikum/cek.py M1
"""


def query_incremental(table: str, pk: str) -> str:
    """Kembalikan teks SQL incremental extract untuk source.<table> dengan primary key `pk`.

    Query harus memenuhi 4 syarat di bagian Tugas (tanpa baris hilang, tanpa dobel, tidak melewati :upper,
    urutan deterministik) dan hanya memakai parameter :wm_ts, :wm_pk, :upper.
    """
    # TODO: query naif di bawah ini punya bug — baris dengan updated_at SAMA dengan watermark akan hilang,
    #       dan tidak ada batas atas. Ganti dengan versi composite watermark (lihat LAB.md Langkah 4).
    return f"""
        SELECT *
        FROM source.{table}
        WHERE updated_at > :wm_ts
        ORDER BY updated_at
    """
