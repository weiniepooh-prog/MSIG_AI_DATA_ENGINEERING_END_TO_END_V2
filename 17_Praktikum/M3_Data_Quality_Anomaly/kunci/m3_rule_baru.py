"""KUNCI Latihan M3.3 — rule CLM_LATE_REPORTING (WARNING, RECORD: dicatat, baris tetap dipublish)."""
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
