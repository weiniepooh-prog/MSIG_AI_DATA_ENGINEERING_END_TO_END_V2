import hashlib

from msig_de.synthetic import Generator


def _hash(df):
    return hashlib.sha256(df.to_csv(index=False).encode()).hexdigest()


def test_generation_is_deterministic_per_seed():
    a, b = Generator("v1", "small"), Generator("v1", "small")
    a.run(); b.run()
    assert _hash(a.tables["claims"]) == _hash(b.tables["claims"])


def test_v1_and_v2_differ_but_share_schema():
    a, b = Generator("v1", "small"), Generator("v2", "small")
    a.run(); b.run()
    assert list(a.tables["claims"].columns) == list(b.tables["claims"].columns)
    assert _hash(a.tables["claims"]) != _hash(b.tables["claims"])


def test_issues_injected_and_ground_truth_separate():
    g = Generator("v1", "small"); g.run()
    kinds = set(g.truth["injected_issues"]["issue_type"])
    assert {"duplicate", "orphan_fk", "invalid_amount", "invalid_status", "missing_value", "invalid_date"} <= kinds
    assert "true_label" not in g.tables["claims"].columns          # labels never leak into the claims feed
    assert set(g.truth["daily_anomaly_labels"]["anomaly_type"]) >= {"volume_spike", "missing_batch", "amount_shift"}


def test_v3_has_controlled_schema_drift():
    g = Generator("v3", "small"); g.run()
    assert "claim_channel" in g.tables["claims"].columns and "claimed_amount" not in g.tables["claims"].columns
