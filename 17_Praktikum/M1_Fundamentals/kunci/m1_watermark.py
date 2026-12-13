"""KUNCI Latihan M1.4 — composite watermark (sama dengan logika msig_de/etl.py › extract, strategi composite).

Mengapa benar
  - (updated_at, pk) > (:wm_ts, :wm_pk) adalah row-value comparison: benar bila updated_at > wm_ts, ATAU
    updated_at = wm_ts DAN pk > wm_pk. Baris yang punya timestamp kembar dengan watermark (ties) tetap terambil,
    dan baris yang sudah diambil (pk <= wm_pk pada timestamp yang sama) tidak terambil dua kali.
  - updated_at <= :upper membekukan snapshot: perubahan yang datang SELAMA extract ditunda ke run berikutnya,
    sehingga watermark baru tidak melompati baris yang belum terbaca.
  - ORDER BY updated_at, pk membuat urutan deterministik; baris terakhir = watermark baru (last_updated_at, last_pk).

Cara pemeriksa menilai
  cek.py M1 memilih watermark tepat di tengah sekelompok ties, menjalankan query ini sebagai msig_source_reader
  dalam transaksi READ ONLY, lalu membandingkan daftar claim_id dengan query referensi (hilang, ekstra, urutan).

Kesalahan umum peserta
  - Memakai updated_at >= :wm_ts: ties tidak hilang, tetapi baris di watermark terambil ulang (duplikat).
  - Menulis (updated_at > :wm_ts OR pk > :wm_pk): salah, mengambil baris lama dengan pk besar.
  - Lupa batas atas (snapshot tidak konsisten), atau memakai < :upper (tidak sesuai kontrak: referensi dan
    msig_de/etl.py memakai <=, jadi baris tepat di batas atas seharusnya ikut run ini).
  - ORDER BY updated_at saja: urutan antar-ties tidak stabil.

Alternatif yang valid
  Bentuk panjang tanpa row-value:
    WHERE (updated_at > :wm_ts OR (updated_at = :wm_ts AND pk > :wm_pk)) AND updated_at <= :upper
  Hasilnya sama; row-value lebih ringkas dan bisa memakai index komposit (updated_at, pk) seperti
  ix_claims_updated_at_pk.
"""


def query_incremental(table: str, pk: str) -> str:
    """Kembalikan SQL incremental extract dengan composite watermark (updated_at, pk) dan batas atas :upper.

    Row-value comparison (updated_at, pk) > (:wm_ts, :wm_pk) menangani ties tanpa dobel; ORDER BY
    updated_at, pk membuat baris terakhir hasil query menjadi watermark baru.
    """
    # (updated_at, pk) > (:wm_ts, :wm_pk) = row-value comparison:
    #   updated_at > wm_ts, ATAU updated_at = wm_ts DAN pk > wm_pk  → ties tidak hilang, tidak dobel.
    # updated_at <= :upper → snapshot tetap walau source terus berubah selama extract.
    # ORDER BY updated_at, pk → urutan deterministik; baris terakhir = watermark baru.
    return f"""
        SELECT *
        FROM source.{table}
        WHERE (updated_at, {pk}) > (:wm_ts, :wm_pk)
          AND updated_at <= :upper
        ORDER BY updated_at, {pk}
    """
