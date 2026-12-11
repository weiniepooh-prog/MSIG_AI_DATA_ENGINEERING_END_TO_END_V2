"""Unit test validasi schema dan aturan data quality klaim pada batch kecil buatan tangan."""
import pandas as pd

from msig_de.contracts import column_names
from msig_de.quality import RULES
from msig_de.schema_validation import validate_columns, validate_dataframe


def test_missing_column_is_breaking_and_added_is_warning():
    """Memastikan kolom tambahan hanya menghasilkan WARNING, sedangkan kolom wajib yang hilang dinilai CRITICAL
    dan tidak kompatibel, karena pipeline hilir bergantung pada kolom tersebut."""
    cols = column_names("claims")
    assert validate_columns("claims", cols)["severity"] == "OK"
    assert validate_columns("claims", cols + ["claim_channel"])["severity"] == "WARNING"
    broken = validate_columns("claims", [c for c in cols if c != "claimed_amount"])
    assert broken["severity"] == "CRITICAL" and not broken["compatible"]


def test_type_violation_detected():
    """Memastikan nilai yang tidak sesuai tipe (misalnya claimed_amount "IDR 1,000,000") terdeteksi sebagai pelanggaran tipe."""
    df = pd.DataFrame({c: ["1"] for c in column_names("claims")})
    df["claimed_amount"] = ["IDR 1,000,000"]
    assert validate_dataframe("claims", df)["type_violations"]


def _rule(rid):
    """Ambil objek Rule dari RULES berdasarkan rule_id."""
    return next(r for r in RULES if r.rule_id == rid)


def test_claim_rules_on_toy_batch():
    """Memastikan aturan DQ klaim (polis ada, nominal positif, nomor klaim duplikat, urutan tanggal, status valid)
    menandai tepat baris yang bermasalah pada batch kecil yang jawabannya sudah diketahui."""
    d = pd.DataFrame({"claim_id": [1, 2, 3], "claim_number": ["A", "A", "B"], "policy_id": [10, 10, 99],
                      "claimed_amount": [100.0, 100.0, -5.0], "incident_date": ["2026-01-01", "2026-01-05", "2026-01-01"],
                      "submission_date": ["2026-01-02", "2026-01-02", "2026-01-02"], "claim_status": ["SUBMITTED", "X", "SETTLED"],
                      "claim_type": ["OUTPATIENT", None, "SURGERY"]})
    ref = {"policy_ids": {10}, "sum_assured": {10: 1000.0}, "known_claim_numbers": {}}
    assert _rule("CLM_POLICY_EXISTS").check(d, ref).tolist() == [False, False, True]
    assert _rule("CLM_AMOUNT_POSITIVE").check(d, ref).tolist() == [False, False, True]
    assert _rule("CLM_DUPLICATE_CLAIM_NUMBER").check(d, ref).tolist() == [False, True, False]
    assert _rule("CLM_INCIDENT_BEFORE_SUBMISSION").check(d, ref).tolist() == [False, True, False]
    assert _rule("CLM_STATUS_VALID").check(d, ref).tolist() == [False, True, False]


def test_duplicate_rule_ignores_same_claim_updates():
    """Memastikan update untuk klaim yang sama tidak dianggap duplikat, tetapi nomor klaim yang sama milik
    claim_id berbeda tetap ditandai sebagai duplikat."""
    d = pd.DataFrame({"claim_id": [5], "claim_number": ["A"]})
    assert not _rule("CLM_DUPLICATE_CLAIM_NUMBER").check(d, {"known_claim_numbers": {"A": 5}}).any()
    assert _rule("CLM_DUPLICATE_CLAIM_NUMBER").check(d, {"known_claim_numbers": {"A": 4}}).all()
