"""Schema validation against the data contract (drift detection).

Rules
-----
* missing contract column        -> BREAKING (CRITICAL): pipeline must stop for that table
* unexpected (added) column      -> ADDITIVE (WARNING): ignored by the typed load, reported
* renamed column                 -> appears as missing + added => BREAKING
* type check (sample-based)      -> values that cannot be cast to the contract type => BREAKING
"""
from __future__ import annotations

import pandas as pd

from .contracts import TABLES, column_names, column_types


def validate_columns(table: str, actual: list[str]) -> dict:
    expected = column_names(table)
    missing = [c for c in expected if c not in actual]
    added = [c for c in actual if c not in expected and not c.startswith("_")]
    severity = "CRITICAL" if missing else ("WARNING" if added else "OK")
    return {"table": table, "missing_columns": missing, "added_columns": added,
            "severity": severity, "compatible": not missing}


def _castable(series: pd.Series, pg_type: str) -> pd.Series:
    s = series.dropna().astype(str)
    s = s[s != ""]
    t = pg_type.upper()
    if t.startswith(("INTEGER", "SMALLINT", "BIGINT")):
        return pd.to_numeric(s, errors="coerce").notna() & (pd.to_numeric(s, errors="coerce") % 1 == 0)
    if t.startswith("NUMERIC"):
        return pd.to_numeric(s, errors="coerce").notna()
    if t.startswith(("DATE", "TIMESTAMP")):
        return pd.to_datetime(s, errors="coerce", utc=True, format="mixed").notna()
    return pd.Series(True, index=s.index)


def validate_dataframe(table: str, df: pd.DataFrame, sample: int = 5000) -> dict:
    result = validate_columns(table, list(df.columns))
    types = column_types(table)
    bad_types = {}
    part = df.head(sample)
    for col in [c for c in types if c in part.columns]:
        ok = _castable(part[col], types[col])
        if len(ok) and not ok.all():
            bad_types[col] = {"expected": types[col], "uncastable_in_sample": int((~ok).sum()),
                              "example_count_only": True}
    result["type_violations"] = bad_types
    if bad_types:
        result["severity"], result["compatible"] = "CRITICAL", False
    result["row_count"] = int(len(df))
    result["contract_description"] = TABLES[table]["description"]
    return result
