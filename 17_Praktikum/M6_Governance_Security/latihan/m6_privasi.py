"""Latihan M6.4 — Masking & redaksi sebelum data keluar dari batas aman (dashboard, log, prompt LLM).

Tugas: lengkapi 3 fungsi. Contoh yang harus terpenuhi:
  mask_email("budi.santoso@contoh.co.id")  -> "b***@contoh.co.id"
  mask_phone("081234567890")               -> "0812******90"   (4 digit awal + bintang + 2 digit akhir)
  redaksi_teks("NIK 3175012345678901, email a@b.com, hp 081234567890, key sk-demo-1234567890abcdef")
      -> "NIK [NIK], email [EMAIL], hp [TELEPON], key [SECRET]"
  redaksi_teks("claim_id 123456 gagal di task enrich") -> tidak berubah (jangan meredaksi berlebihan)
Nilai None harus dikembalikan sebagai None.  Referensi produksi: msig_de/security.py
JANGAN ubah nama fungsi dan signature (dipanggil langsung oleh pemeriksa).
Panduan + hint bertahap: 17_Praktikum/M6_Governance_Security/LAB.md › M6.4
Cek hasil:  python 17_Praktikum/cek.py M6
"""
import re


def mask_email(email):
    """Samarkan alamat email untuk tampilan (lihat contoh di docstring modul); None tetap None."""
    # TODO M6.4-01 — Masking email (untuk tampilan)
    # Input: str email, atau None.
    # Expected output: huruf pertama bagian user + "***@" + domain utuh; None → None.
    # Constraint: domain tetap terlihat (berguna untuk analisis); jangan crash bila tidak ada "@".
    # Hint: split pada "@" pertama saja.
    return email


def mask_phone(phone):
    """Samarkan nomor telepon untuk tampilan (lihat contoh di docstring modul); None tetap None."""
    # TODO M6.4-02 — Masking nomor telepon
    # Input: str nomor (mis. "081234567890"), atau None.
    # Expected output: 4 karakter awal + "*" sebanyak (panjang - 6) + 2 karakter akhir; None → None.
    # Constraint: panjang hasil = panjang input; nomor yang terlalu pendek jangan sampai crash.
    # Hint: slicing string [:4] dan [-2:].
    return phone


def redaksi_teks(teks):
    """Ganti data sensitif di teks bebas dengan placeholder sebelum masuk log / prompt LLM; None tetap None."""
    # TODO M6.4-03 — Redaction teks bebas
    # Input: str teks bebas (log, pesan error), atau None.
    # Expected behavior: NIK 16 digit -> [NIK], email -> [EMAIL], nomor HP Indonesia (08 + 8-11 digit) ->
    #                    [TELEPON], API key berawalan "sk-" -> [SECRET]. Angka pendek seperti claim_id tetap.
    # Constraint: urutan penggantian berpengaruh — key "sk-..." bisa berisi deret angka panjang.
    # Hint: re.sub dengan batas kata \b; simpan pasangan (pola, pengganti) dalam list lalu loop.
    return teks
