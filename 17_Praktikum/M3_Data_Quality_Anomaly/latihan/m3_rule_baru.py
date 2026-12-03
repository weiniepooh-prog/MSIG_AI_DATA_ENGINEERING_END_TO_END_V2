"""Latihan M3.3 — Menambah custom data-quality rule ke pipeline.

Konteks
  Rule engine ada di msig_de/quality.py (33 rule). Setiap rule = objek Rule:
    Rule(rule_id, table, severity, action, description, check)
  - severity : INFO | WARNING | ERROR | CRITICAL   (ERROR → baris di-QUARANTINE, CRITICAL → batch diblok)
  - action   : RECORD | FLAG | QUARANTINE | DEDUP
  - check    : fungsi (d, r) -> pd.Series boolean, True pada baris yang GAGAL.
               d = DataFrame staging tabel tersebut, r = data referensi (tidak dipakai di latihan ini).

Tugas
  Unit klaim meminta indikator "klaim terlambat dilaporkan": klaim yang submission_date-nya lebih dari
  14 hari setelah incident_date. Ini BUKAN data salah (jangan di-quarantine) → cukup WARNING + RECORD.
  Lengkapi RULES_TAMBAHAN di bawah.

Aktifkan di pipeline (LAB.md Langkah 5):  MSIG_EXTRA_RULES=17_Praktikum/M3_Data_Quality_Anomaly/latihan/m3_rule_baru.py
Cek hasil:  python 17_Praktikum/cek.py M3
"""
import pandas as pd

from msig_de.quality import Rule

RULES_TAMBAHAN = [
    Rule(
        rule_id="CLM_LATE_REPORTING",
        table="claims",
        severity="WARNING",
        action="RECORD",
        description="claim dilaporkan > 14 hari setelah incident_date",
        # TODO: ganti lambda di bawah. Hitung selisih hari submission_date - incident_date lalu bandingkan dengan 14.
        check=lambda d, r: pd.Series(False, index=d.index),
    ),
]
