"""jalankan_sql.py — jalankan satu file .sql ke database praktikum (pengganti psql, jalan di Windows/Mac/Linux).

Pemakaian:
    python 17_Praktikum/jalankan_sql.py <file.sql>            # eksekusi sebagai user .env (pemilik DB)
    python 17_Praktikum/jalankan_sql.py <file.sql> --tampil   # tampilkan hasil SELECT terakhir

Kredensial dibaca dari .env (tidak pernah dicetak). Hanya untuk database praktikum lokal.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import _labkit  # noqa: F401  (set sys.path, cwd, UTF-8)
from msig_de.db import describe_target, get_engine


def main() -> None:
    """Eksekusi seluruh isi satu file .sql dalam satu transaksi: COMMIT bila sukses, ROLLBACK semua bila ada error.

    Dengan --tampil, hasil statement terakhir (maks 50 baris) dicetak. Exit code 1 bila gagal.
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--tampil", action="store_true", help="tampilkan hasil statement terakhir (maks 50 baris)")
    a = ap.parse_args()
    path = Path(a.file)
    sql = path.read_text(encoding="utf-8")
    print(f"Target: {describe_target()} · file: {path}")
    raw = get_engine().raw_connection()
    try:
        cur = raw.cursor()
        cur.execute(sql)
        if a.tampil and cur.description:
            cols = [d[0] for d in cur.description]
            print(" | ".join(cols))
            for row in cur.fetchmany(50):
                print(" | ".join("" if v is None else str(v) for v in row))
        raw.commit()
        print("✅ selesai (COMMIT)")
    except Exception as exc:  # noqa: BLE001
        raw.rollback()
        print(f"❌ gagal, semua perubahan di-ROLLBACK: {type(exc).__name__}: {str(exc).splitlines()[0]}")
        raise SystemExit(1)
    finally:
        raw.close()


if __name__ == "__main__":
    main()
