"""KUNCI Latihan M6.4 — masking (untuk tampilan) & redaksi (untuk log / prompt LLM)."""
import re

POLA = [
    (re.compile(r"\bsk-[A-Za-z0-9_\-]{10,}"), "[SECRET]"),              # secret dulu: bisa mengandung angka
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "[EMAIL]"),
    (re.compile(r"\b\d{16}\b"), "[NIK]"),
    (re.compile(r"\b08\d{8,11}\b"), "[TELEPON]"),
]


def mask_email(email):
    """Samarkan email menjadi huruf pertama user + "***@" + domain; tanpa "@" → "***", None tetap None."""
    if email is None:
        return None
    if "@" not in email:
        return "***"
    user, domain = email.split("@", 1)
    return f"{user[:1]}***@{domain}"


def mask_phone(phone):
    """Samarkan nomor telepon: 4 digit awal + bintang + 2 digit akhir; < 6 karakter → "***", None tetap None."""
    if phone is None:
        return None
    if len(phone) < 6:
        return "***"
    return phone[:4] + "*" * (len(phone) - 6) + phone[-2:]


def redaksi_teks(teks):
    """Ganti secret, email, NIK, dan nomor HP di teks dengan placeholder memakai regex POLA (berurutan).

    Urutan penting: secret diproses dulu karena bisa mengandung deret angka yang mirip NIK/telepon.
    """
    if teks is None:
        return None
    for pola, ganti in POLA:
        teks = pola.sub(ganti, teks)
    return teks
