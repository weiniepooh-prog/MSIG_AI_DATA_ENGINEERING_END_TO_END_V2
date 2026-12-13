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

Yang TIDAK boleh diubah: nama fungsi, parameter (table, pk), dan tipe kembalian (string SQL).
Panduan lengkap + hint bertahap: 17_Praktikum/M1_Fundamentals/LAB.md, exercise M1.4.

Cek hasil (dari root proyek):  python 17_Praktikum/cek.py M1
"""


def query_incremental(table: str, pk: str) -> str:
    """Kembalikan teks SQL incremental extract untuk source.<table> dengan primary key `pk`.

    Query harus memenuhi 4 syarat di bagian Tugas (tanpa baris hilang, tanpa dobel, tidak melewati :upper,
    urutan deterministik) dan hanya memakai parameter :wm_ts, :wm_pk, :upper.
    """
    # TODO M1.4-01
    # Tujuan: baris dengan updated_at SAMA dengan :wm_ts tetapi pk lebih besar dari :wm_pk tetap terambil,
    #         dan baris yang sudah diambil run sebelumnya tidak terambil lagi.
    # Input: parameter :wm_ts dan :wm_pk; nama kolom primary key ada di variabel `pk`.
    # Expected behavior: kondisi WHERE membandingkan PASANGAN (updated_at, pk), bukan updated_at saja.
    # Expected output: cek.py M1 menampilkan "tidak ada baris hilang (ties) — 0 baris hilang".
    # Constraint: tetap satu SELECT dari source.{table}; jangan menulis nilai tanggal secara hardcode.
    # Hint: PostgreSQL bisa membandingkan dua nilai sekaligus (row-value comparison).
    #
    # TODO M1.4-02
    # Tujuan: snapshot konsisten — baris yang berubah setelah :upper ditunda ke run berikutnya.
    # Input: parameter :upper.
    # Expected output: cek.py M1 menampilkan "tidak melewati batas atas :upper — 0 baris di luar rentang".
    # Constraint: batas atas inklusif (baris yang tepat sama dengan :upper ikut).
    # Hint: tambahkan satu kondisi lagi di WHERE.
    #
    # TODO M1.4-03
    # Tujuan: urutan hasil deterministik, supaya baris TERAKHIR bisa dipakai sebagai watermark baru.
    # Expected output: cek.py M1 menampilkan "tidak ada duplikat & urutan stabil — urutan sama persis".
    # Hint: urutkan dengan kolom yang sama dengan kolom watermark.
    #
    # Query naif di bawah ini masih punya bug ketiga TODO di atas. Ubah query-nya, lalu hapus komentar TODO.
    return f"""
        SELECT *
        FROM source.{table}
        WHERE updated_at > :wm_ts
        ORDER BY updated_at
    """
