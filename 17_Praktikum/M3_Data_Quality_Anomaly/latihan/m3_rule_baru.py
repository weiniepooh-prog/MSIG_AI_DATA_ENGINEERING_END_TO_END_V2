"""Latihan M3.3 — Menambah custom data-quality rule ke pipeline.

Konteks
  Rule engine ada di msig_de/quality.py (33 rule bawaan). Setiap rule = objek Rule:
    Rule(rule_id, table, severity, action, description, check)
  - severity : INFO | WARNING | ERROR | CRITICAL   (ERROR → baris di-QUARANTINE, CRITICAL → batch diblok)
  - action   : RECORD | FLAG | QUARANTINE | DEDUP
  - check    : fungsi (d, r) -> pd.Series boolean, True pada baris yang GAGAL.
               d = DataFrame staging tabel tersebut, r = data referensi (tidak dipakai di latihan ini).
  Nilai ambang & kebijakan severity (block_on, allow_warnings, quarantine_on) TIDAK ditulis di sini, tetapi di
  00_Project_Configuration/config.yaml › data_quality.

Tugas
  Unit klaim meminta indikator "klaim terlambat dilaporkan": klaim yang submission_date-nya lebih dari
  14 hari setelah incident_date. Ini BUKAN data salah (jangan di-quarantine) → cukup WARNING + RECORD.
  Lengkapi bagian bertanda TODO M3.3-01 saja.

Aktifkan di pipeline (LAB M3, Exercise M3.3 Langkah 4):
  MSIG_EXTRA_RULES=17_Praktikum/M3_Data_Quality_Anomaly/latihan/m3_rule_baru.py
Cek hasil (dari root proyek):  python 17_Praktikum/cek.py M3
"""
import pandas as pd

from msig_de.quality import Rule

RULES_TAMBAHAN = [
    Rule(
        # Jangan ubah rule_id, table, severity, action: pemeriksa cek.py mencari nilai-nilai ini.
        rule_id="CLM_LATE_REPORTING",
        table="claims",
        severity="WARNING",
        action="RECORD",
        description="claim dilaporkan > 14 hari setelah incident_date",
        # TODO M3.3-01
        # Tujuan: tandai klaim yang dilaporkan lebih dari 14 hari setelah tanggal kejadian.
        # Input: d = DataFrame staging claims; kolom submission_date dan incident_date bisa bertipe teks/objek.
        # Expected behavior: kembalikan pd.Series boolean, satu nilai per baris d (index sama dengan d),
        #                    True = baris GAGAL (terlambat > 14 hari), False = tidak terlambat.
        # Expected output: cek.py M3 menampilkan "gagal: N baris · seharusnya N" (N sama).
        # Constraint: tepat 14 hari BUKAN terlambat (pakai "lebih dari"); baris dengan tanggal kosong
        #             tidak boleh dianggap gagal (rule lain yang menangani NULL); jangan menulis ke database.
        # Hint: ubah kedua kolom ke tipe tanggal pandas dulu, lalu ambil selisihnya dalam satuan hari.
        check=lambda d, r: pd.Series(False, index=d.index),
    ),
]
