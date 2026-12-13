r"""KUNCI Latihan M6.4 — masking (untuk tampilan) & redaksi (untuk log / prompt LLM).

Mengapa benar
  Keenam kasus KASUS_PRIVASI di cek.py lulus, termasuk None → None dan kasus "claim_id 123456" yang harus
  TIDAK berubah (redaksi tidak boleh berlebihan sampai log tidak berguna untuk investigasi).

Cara kerja
  - mask_email / mask_phone: masking = menyamarkan sebagian nilai untuk TAMPILAN; bentuk data tetap dikenali
    (domain email, prefix operator) sehingga masih berguna untuk analisis.
  - redaksi_teks: redaction = MENGHAPUS nilai sensitif dari teks bebas (log, pesan error, prompt LLM) dan
    menggantinya dengan placeholder berjenis ([NIK], [EMAIL], ...), sehingga pembaca tahu ada data apa tanpa
    melihat nilainya.

Alasan pendekatan
  - Daftar POLA diproses berurutan; secret "sk-..." diproses PERTAMA karena bisa berisi deret angka yang
    kalau diproses belakangan akan terpotong menjadi [NIK]/[TELEPON] dan sisa key bocor.
  - \b (batas kata) mencegah angka di tengah token lain ikut terganti; claim_id 6 digit tidak cocok dengan pola
    16 digit (NIK) maupun 08 + 8-11 digit (HP).

Kesalahan umum peserta
  - Lupa None → None (crash TypeError) atau mengembalikan "None" sebagai string.
  - mask_phone memakai jumlah bintang tetap → panjang hasil salah.
  - Pola telepon terlalu longgar (mis. \d{6,}) → claim_id ikut teredaksi.
  - Urutan pola terbalik (NIK sebelum secret).

Alternatif yang valid
  - Pola telepon produksi di msig_de/security.py juga menerima +62/62 dan memakai lookaround (?<!\d)...(?!\d).
  - Produksi memakai placeholder [REDACTED_*] dan menambah pola password=..., DSN, IP. Latihan ini sengaja ringkas.
  - Pseudonymization (msig_de/security.py pseudonymize, HMAC + PSEUDONYM_SALT) BUKAN pengganti masking: token
    tetap data pribadi karena pemegang salt bisa mencocokkan ulang.
"""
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
