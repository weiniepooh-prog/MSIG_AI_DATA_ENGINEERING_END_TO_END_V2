"""Regression tests for issues found while verifying 17_Praktikum in a clean environment, plus the praktikum hooks."""
import json
import logging
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

from msig_de.llm import validate_output
from msig_de.logging_utils import JsonFormatter
from msig_de.quality import RULES, Rule, active_rules, load_extra_rules

ROOT = Path(__file__).resolve().parents[2]
PRAKTIKUM = ROOT / "17_Praktikum"


def test_log_record_with_large_numbers_stays_valid_json():
    """Memastikan JsonFormatter tetap menghasilkan JSON valid untuk angka besar, sekaligus meredaksi angka
    mirip NIK, email, dan API key, karena dulu log seperti ini memicu JSONDecodeError."""
    rec = logging.LogRecord("t", logging.INFO, "x", 1, "Task ok", (), None)
    rec.data = {"source_amount": 8897314000.0, "nik_like": 3175012345678901, "email": "a@b.com",
                "nested": {"api_key": "sk-or-v1-" + "a" * 30}, "rows": [1, 2]}
    out = json.loads(JsonFormatter().format(rec))          # must not raise (previously: JSONDecodeError)
    assert out["data"]["source_amount"] == 8897314000.0
    assert out["data"]["nik_like"] == "[REDACTED_NUMBER]"
    assert out["data"]["email"] == "[REDACTED_EMAIL]"
    assert "sk-or-v1" not in json.dumps(out)


def _diag(evidence):
    """Buat string JSON diagnosis LLM contoh dengan nilai supporting_evidence yang bisa diatur."""
    return json.dumps({"incident_summary": "Gate FAIL karena nominal negatif", "severity": "high",
                       "observed_evidence": ["gate FAIL"],
                       "possible_root_causes": [{"hypothesis": "Feed upstream rusak", "likelihood": "high",
                                                 "supporting_evidence": evidence}],
                       "recommended_investigation": ["cek quarantine"], "suggested_remediation": ["perbaiki feed"],
                       "uncertainty": "sedang", "human_review_required": True})


def test_llm_list_evidence_is_joined_but_objects_rejected():
    """Memastikan supporting_evidence berupa list digabung menjadi satu string dan likelihood dinormalisasi,
    sedangkan evidence berupa object ditolak oleh validasi."""
    m, errs = validate_output(_diag(["CLM_AMOUNT_POSITIVE 7 rows", "9.5%"]))
    assert m is not None and m.possible_root_causes[0].supporting_evidence == "CLM_AMOUNT_POSITIVE 7 rows; 9.5%"
    assert m.possible_root_causes[0].likelihood == "HIGH"
    m2, errs2 = validate_output(_diag({"x": 1}))
    assert m2 is None and any("supporting_evidence" in e for e in errs2)


def test_extra_rules_hook(monkeypatch):
    """Memastikan tanpa MSIG_EXTRA_RULES hanya aturan bawaan yang aktif, dan dengan variabel itu aturan tambahan
    praktikum (CLM_LATE_REPORTING) dimuat sebagai Rule dan bekerja benar pada data contoh."""
    monkeypatch.delenv("MSIG_EXTRA_RULES", raising=False)
    assert load_extra_rules() == [] and active_rules() == RULES
    monkeypatch.setenv("MSIG_EXTRA_RULES", "17_Praktikum/M3_Data_Quality_Anomaly/kunci/m3_rule_baru.py")
    extra = load_extra_rules()
    assert [r.rule_id for r in extra] == ["CLM_LATE_REPORTING"] and isinstance(extra[0], Rule)
    df = pd.DataFrame({"incident_date": ["2026-06-01", "2026-06-01", None],
                       "submission_date": ["2026-06-10", "2026-06-20", "2026-06-20"]})
    assert extra[0].check(df, {}).fillna(False).tolist() == [False, True, False]


@pytest.mark.parametrize("modul", ["M1_Fundamentals", "M2_AI_Assisted_SQL", "M3_Data_Quality_Anomaly",
                                   "M4_Pipeline_Reliability", "M5_AI_Pipeline_Workflow", "M6_Governance_Security",
                                   "M7_Workshop", "M8_Presentasi"])
def test_praktikum_module_has_lab_and_matching_files(modul):
    """Memastikan setiap modul praktikum punya LAB.md dan isi folder latihan sepadan dengan folder kunci,
    agar peserta mengerjakan file yang sama dengan jawaban trainer."""
    d = PRAKTIKUM / modul
    assert (d / "LAB.md").exists()
    def files(base):
        """Kumpulkan path relatif semua file di bawah base, kecuali __pycache__ dan prompt siap tempel M2."""
        return {p.relative_to(base) for p in base.rglob("*")
                if p.is_file() and "__pycache__" not in p.parts and p.name != "m2_prompt_siap_tempel.md"}
    lat, kun = files(d / "latihan"), files(d / "kunci")
    assert lat and lat == kun, f"latihan/kunci tidak sepadan: {lat ^ kun}"


def test_participant_package_excludes_secrets_and_keys(tmp_path):
    """Memastikan paket ZIP peserta berhasil dibuat tanpa .env, folder kunci, trainer_only, maupun .venv,
    namun tetap menyertakan LAB.md, agar jawaban dan rahasia tidak ikut terbagikan."""
    out = tmp_path / "peserta.zip"
    p = subprocess.run([sys.executable, str(PRAKTIKUM / "buat_paket_peserta.py"), "--out", str(out)],
                       capture_output=True, text=True, cwd=ROOT)
    assert p.returncode == 0, p.stdout + p.stderr
    import zipfile
    names = zipfile.ZipFile(out).namelist()
    assert not any(n.endswith("/.env") for n in names)
    assert not any("/kunci/" in n for n in names)
    assert not any("/trainer_only/" in n or "/.venv" in n for n in names)
    assert any(n.endswith("17_Praktikum/M1_Fundamentals/LAB.md") for n in names)
