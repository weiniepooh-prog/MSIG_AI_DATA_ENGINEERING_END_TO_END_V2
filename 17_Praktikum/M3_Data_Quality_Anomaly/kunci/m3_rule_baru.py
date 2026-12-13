"""KUNCI Latihan M3.3 — rule CLM_LATE_REPORTING (WARNING, RECORD: dicatat, baris tetap dipublish).

Mengapa benar
  check mengembalikan Series boolean dengan index yang sama seperti `d`, True pada klaim yang selisih
  submission_date - incident_date-nya > 14 hari. Ini identik dengan referensi independen
  cek.py::_ref_late_reporting, sehingga jumlah baris gagal sama persis.

Cara kerja
  pd.to_datetime mengubah kolom (di staging bisa berupa string/objek date) menjadi datetime64; selisihnya
  Timedelta; .dt.days memberi bilangan hari bulat. Tanggal kosong → NaT → selisih NaN → perbandingan False,
  dan quality.evaluate() masih memanggil .fillna(False) untuk berjaga-jaga.

Alasan pendekatan
  Keterlambatan lapor bukan data salah, melainkan indikator proses bisnis. Karena itu severity WARNING +
  action RECORD: baris diberi status WARNING dan tetap dipublish (config.yaml › data_quality.allow_warnings
  = true), gate menjadi PASS_WITH_WARNINGS, bukan FAIL. Rule ini tidak menyentuh staging.quarantine.

Kesalahan umum peserta
  - Memakai >= 14 (tepat 14 hari ikut terhitung) → jumlah gagal tidak sama dengan referensi.
  - Mengurangkan kolom tanpa pd.to_datetime → TypeError karena kolom bertipe objek/string.
  - Membalik urutan (incident_date - submission_date) → hasil negatif, hampir tidak ada yang gagal.
  - Memberi severity ERROR / action QUARANTINE → klaim sah ikut dikarantina dan tidak masuk warehouse.
  - Mengembalikan list atau skalar, bukan pd.Series dengan index `d`.

Alternatif yang valid
  (pd.to_datetime(d["submission_date"]) - pd.to_datetime(d["incident_date"])) > pd.Timedelta(days=14)
  memberi hasil yang sama untuk kolom bertipe tanggal (tanpa komponen jam).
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
        # selisih hari; baris dengan tanggal NULL menghasilkan NaN → dianggap tidak gagal (rule lain menangani NULL)
        check=lambda d, r: (pd.to_datetime(d["submission_date"]) - pd.to_datetime(d["incident_date"])).dt.days > 14,
    ),
]
