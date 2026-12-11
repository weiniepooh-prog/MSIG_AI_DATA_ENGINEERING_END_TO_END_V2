"""Latihan M6.4 — Masking & redaksi sebelum data keluar dari batas aman (dashboard, log, prompt LLM).

Tugas: lengkapi 3 fungsi. Contoh yang harus terpenuhi:
  mask_email("budi.santoso@contoh.co.id")  -> "b***@contoh.co.id"
  mask_phone("081234567890")               -> "0812******90"   (4 digit awal + bintang + 2 digit akhir)
  redaksi_teks("NIK 3175012345678901, email a@b.com, hp 081234567890, key sk-demo-1234567890abcdef")
      -> "NIK [NIK], email [EMAIL], hp [TELEPON], key [SECRET]"
Nilai None harus dikembalikan sebagai None.  Referensi produksi: msig_de/security.py
Cek hasil:  python 17_Praktikum/cek.py M6
"""
import re


def mask_email(email):
    """Samarkan alamat email untuk tampilan (lihat contoh di docstring modul); None tetap None."""
    # TODO: tampilkan huruf pertama user + "***@" + domain
    return email


def mask_phone(phone):
    """Samarkan nomor telepon untuk tampilan (lihat contoh di docstring modul); None tetap None."""
    # TODO: 4 digit awal + "*" sebanyak (panjang - 6) + 2 digit akhir
    return phone


def redaksi_teks(teks):
    """Ganti data sensitif di teks bebas dengan placeholder sebelum masuk log / prompt LLM; None tetap None."""
    # TODO: ganti NIK 16 digit -> [NIK], email -> [EMAIL], nomor HP Indonesia (08 + 8-11 digit) -> [TELEPON],
    #       API key berawalan "sk-" -> [SECRET].  Petunjuk: gunakan re.sub dengan \b batas kata.
    return teks
