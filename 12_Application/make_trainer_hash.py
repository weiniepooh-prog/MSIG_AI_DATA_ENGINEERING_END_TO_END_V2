"""make_trainer_hash.py — buat nilai MSIG_TRAINER_PASSWORD_HASH untuk Trainer Mode Streamlit.

Pemakaian (dari root proyek):
    .venv/bin/python 12_Application/make_trainer_hash.py
Password diketik tanpa tampil (getpass). Salin baris output ke .env (JANGAN commit .env).
Password tidak pernah disimpan; hanya hash PBKDF2-SHA256 (240.000 iterasi, salt acak).
"""
import getpass
import hashlib
import os
import sys


def main() -> None:
    """Minta password dua kali, cetak baris MSIG_TRAINER_PASSWORD_HASH=<hash> untuk ditempel ke .env."""
    pw = getpass.getpass("Password trainer (min 12 karakter): ")
    if len(pw) < 12:
        sys.exit("Password terlalu pendek.")
    if getpass.getpass("Ulangi: ") != pw:
        sys.exit("Password tidak sama.")
    salt, it = os.urandom(16), 240_000
    dk = hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, it)
    print(f"MSIG_TRAINER_PASSWORD_HASH='pbkdf2_sha256${it}${salt.hex()}${dk.hex()}'")  # kutip tunggal: tanpa interpolasi dotenv


if __name__ == "__main__":
    main()
