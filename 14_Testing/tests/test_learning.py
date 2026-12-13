"""Tes untuk paket 12_Application/learning (learning dashboard Streamlit).

Unit (tanpa DB): status, otorisasi trainer, allowlist eksekusi + lock anti-duplikat, guard SQL, katalog 15-section,
parser LAB.md, cek.py --json. Integration (DB lokal, read-only): SQL runner role terbatas, evidence per Run ID,
rendering halaman baru di Participant vs Trainer Mode.
"""
from __future__ import annotations

import json
import re
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "12_Application"
sys.path.insert(0, str(APP))

from learning import catalog as C  # noqa: E402
from learning import exec_control as X  # noqa: E402
from learning import sqlcheck as Q  # noqa: E402
from learning import status as S  # noqa: E402


# ------------------------------------------------------------------------------------------------ status
def test_status_vocabulary_is_the_seven_required():
    """Tujuh status baku persis sesuai spesifikasi (tidak ada status lain)."""
    assert list(S.STATUSES) == ["NOT RUN", "RUNNING", "SUCCESS", "FAILED", "BLOCKED", "SKIPPED", "EVIDENCE NOT AVAILABLE"]


def test_no_success_without_evidence():
    """Tanpa run → EVIDENCE NOT AVAILABLE; run ada tapi task tidak tercatat → NOT RUN; attempt terakhir menang."""
    assert S.task_status([], None) == S.NO_EVIDENCE
    assert S.task_status([], "SUCCESS") == S.NOT_RUN
    rows = [{"attempt": 1, "status": "RETRY"}, {"attempt": 2, "status": "SUCCESS"}]
    assert S.task_status(rows, "SUCCESS") == S.SUCCESS
    assert S.from_db(None) == S.NO_EVIDENCE and S.from_db("weird") == S.NO_EVIDENCE
    assert S.from_cek("LEWATI") == S.SKIPPED


# -------------------------------------------------------------------------------------------------- auth
def test_trainer_password_hash_roundtrip():
    """Hash PBKDF2 terverifikasi untuk password benar dan ditolak untuk yang salah / format rusak."""
    from learning.auth import make_hash, verify_password
    h = make_hash("rahasia-trainer", iterations=1000)
    assert verify_password("rahasia-trainer", h)
    assert not verify_password("salah", h)
    assert not verify_password("x", "bukan-format")


def test_trainer_mode_unavailable_by_default(monkeypatch):
    """Tanpa MSIG_TRAINER_PASSWORD_HASH / MSIG_TRAINER_LOCAL → Trainer Mode tidak tersedia; tulis DB ditolak."""
    from learning import auth
    monkeypatch.setattr(auth, "_env", lambda name: "")
    assert auth.trainer_method() is None
    assert auth.can_write() is False


def test_local_trainer_mode_requires_loopback(monkeypatch):
    """MSIG_TRAINER_LOCAL=1 hanya berlaku bila server terikat ke loopback."""
    from learning import auth
    monkeypatch.setattr(auth, "_env", lambda name: "1" if name == auth.LOCAL_ENV else "")
    monkeypatch.setattr(auth, "server_is_loopback", lambda: False)
    assert auth.trainer_method() is None
    monkeypatch.setattr(auth, "server_is_loopback", lambda: True)
    assert auth.trainer_method() == "local"


# ----------------------------------------------------------------------------------------- exec allowlist
def test_allowlist_scripts_exist_and_no_shell():
    """Setiap command allowlist menunjuk file yang ada; tidak ada shell=True di modul eksekusi."""
    for c in X.COMMANDS.values():
        target = c.script[1] if c.script[0] == "bash" else (c.script[0] if c.script[0] != "-m" else None)
        if target:
            assert (ROOT / target).exists(), c.id
    src = (APP / "learning" / "exec_control.py").read_text()
    assert "shell=True" not in src and "os.system" not in src


def test_write_commands_are_trainer_only():
    """Command yang menulis DB wajib trainer_only."""
    for c in X.COMMANDS.values():
        if c.writes_db:
            assert c.trainer_only, c.id


def test_build_argv_rejects_unlisted_values():
    """Parameter di luar enumerasi ditolak (tidak ada injeksi argumen)."""
    cmd = X.COMMANDS["cek_latihan"]
    with pytest.raises(ValueError):
        X.build_argv(cmd, {"modul": "M1; rm -rf /"})
    with pytest.raises(ValueError):
        X.build_argv(cmd, {})
    argv = X.build_argv(cmd, {"modul": "M2"})
    assert argv[1].endswith("17_Praktikum/cek.py") and "M2" in argv and "--json" in argv
    assert str(ROOT) not in X.display_command(argv)


def test_lock_prevents_duplicate_execution(tmp_path, monkeypatch):
    """Lock kedua pada grup yang sama gagal; run() mengembalikan BLOCKED tanpa mengeksekusi."""
    monkeypatch.setattr(X, "LOCKS", tmp_path / "locks")
    monkeypatch.setattr(X, "RUNTIME", tmp_path)
    monkeypatch.setattr(X, "HISTORY", tmp_path / "h.jsonl")
    with X.exclusive("check", "pertama") as a:
        assert a
        with X.exclusive("check", "kedua") as b:
            assert not b
        res = X.run(X.COMMANDS["env_check"], None, "test")
        assert res["status"] == "BLOCKED" and res["exit_code"] is None
    with X.exclusive("check", "ketiga") as c:
        assert c   # lock dilepas setelah blok selesai


def test_stale_lock_is_cleaned(tmp_path, monkeypatch):
    """Lock dengan PID yang sudah mati dianggap basi dan dibersihkan."""
    monkeypatch.setattr(X, "LOCKS", tmp_path)
    (tmp_path / "g.lock").write_text(json.dumps({"pid": 999999, "label": "mati"}))
    assert X.lock_info("g") is None
    assert not (tmp_path / "g.lock").exists()


# ------------------------------------------------------------------------------------------- SQL guard
@pytest.mark.parametrize("sql", [
    "RESET ROLE; SELECT 1", "SELECT 1; SELECT 2", "SET ROLE postgres", "DELETE FROM warehouse.fact_claim",
    "SELECT set_config('role','x',true)", "WITH x AS (DELETE FROM t RETURNING *) SELECT * FROM x",
    "SELECT pg_read_file('/etc/passwd')", "", "-- hanya komentar",
])
def test_sql_guard_rejects(sql):
    """Guard menolak multi-statement, DML/DDL, pergantian role, set_config, file read, dan SQL kosong."""
    assert Q.guard(sql)[2] is not None


@pytest.mark.parametrize("sql", [
    "SELECT 1", "-- komentar\nWITH a AS (SELECT 1 AS x) SELECT x FROM a;",
    "SET LOCAL TIME ZONE 'Asia/Jakarta';\nSELECT now()",
])
def test_sql_guard_accepts_readonly(sql):
    """SELECT/WITH satu statement (dengan preamble zona waktu yang diizinkan) diterima."""
    body, _tz, err = Q.guard(sql)
    assert err is None and body


def test_sql_runner_refuses_owner_or_unknown_role():
    """Runner hanya menerima role terbatas yang di-allowlist."""
    assert Q.run_readonly("SELECT 1", role="postgres")["stage"] == "guard"


# ------------------------------------------------------------------------------------------------ catalog
def test_every_step_has_all_15_sections():
    """15 step, masing-masing 15 section terisi (Mandatory Standard)."""
    assert sorted(C.STEPS) == list(range(1, 16))
    for i, s in C.STEPS.items():
        for key, _title in C.SECTIONS:
            assert s.get(key), f"step {i} section {key} kosong"


def test_catalog_source_references_resolve():
    """Setiap file di 'Source Code' ada, dan function Python yang disebut benar-benar didefinisikan."""
    from learning.render import function_source
    for i, s in C.STEPS.items():
        for f, fns in s["source"]:
            if "*" in f:
                continue
            assert (ROOT / f).exists(), (i, f)
            if f.endswith(".py"):
                for fn in [x.strip().split(" ")[0] for x in fns.split(",")]:
                    if fn and fn != "—":
                        assert function_source(f, fn), (i, f, fn)


def test_lifecycle3_matches_pipeline_source():
    """Graf Lifecycle 3 memuat semua MAIN_TASKS & FAILURE_TASKS, dan setiap task terpetakan ke satu step."""
    from msig_de.pipeline import FAILURE_TASKS, MAIN_TASKS
    nodes, edges = C.pipeline_edges()
    for t in MAIN_TASKS + FAILURE_TASKS:
        assert t in nodes and t in C.TASK_TO_STEP, t
    assert ("gate_branch", "claim_risk_classification", "PASS / PASS_WITH_WARNINGS") in edges
    assert ("gate_branch", "quarantine_batch", "FAIL") in edges
    dag = (ROOT / "09_Airflow_Orchestration/dags/dag_04_main_ai_pipeline.py").read_text()
    assert 't["batch_metrics"] >> t["anomaly_inference"]' in dag   # dependensi paralel yang digambar


def test_task_status_steps_reference_real_tasks():
    """Field 'tasks' di katalog hanya berisi task pipeline yang ada (atau gate_branch)."""
    from msig_de.pipeline import TASK_FUNCS
    for s in C.STEPS.values():
        for t in s["tasks"]:
            assert t in TASK_FUNCS or t == "gate_branch", t


# --------------------------------------------------------------------------------------------- praktikum
def test_lab_md_parsed_for_all_modules():
    """Setiap LAB.md M1–M8 terbaca: section 2 (tujuan) ada dan minimal satu exercise Mx.y."""
    from learning import praktikum as P
    for m in P.MODUL:
        lab = P.parse_lab(m)
        assert not lab["missing"] and 2 in lab["sections"], m
        assert lab["exercises"], m


def test_module_status_not_run_without_checker_output(tmp_path, monkeypatch):
    """Belum ada JSON cek.py → NOT RUN (tidak ada PASS palsu)."""
    from learning import praktikum as P
    monkeypatch.setattr(P, "CEK_OUT", tmp_path)
    assert P.module_status("M1") == S.NOT_RUN
    (tmp_path / "M1_latihan.json").write_text(json.dumps({"laporan": [
        {"judul": "M1 Data Engineering Fundamentals", "items": [], "ringkasan": {"LULUS": 3, "GAGAL": 1, "LEWATI": 0}}]}))
    assert P.module_status("M1") == S.FAILED


def test_cek_json_output_matches_checker(tmp_path):
    """cek.py --json menulis laporan terstruktur yang konsisten dengan exit code (modul M8: hanya baca file)."""
    out = tmp_path / "m8.json"
    p = subprocess.run([sys.executable, str(ROOT / "17_Praktikum/cek.py"), "M8", "--json", str(out)],
                       capture_output=True, text=True, cwd=ROOT, timeout=120)
    data = json.loads(out.read_text())
    gagal = sum(lp["ringkasan"]["GAGAL"] for lp in data["laporan"])
    assert data["exit_code"] == p.returncode == (1 if gagal else 0)
    assert data["laporan"][0]["judul"].startswith("M8 ")


# ------------------------------------------------------------------------------------------- integration
@pytest.mark.integration
def test_sql_runner_enforces_restricted_role():
    """SQL dijalankan sebagai msig_analyst: kolom PII ditolak oleh privilege DB, query sah berjalan."""
    assert "permission denied" in Q.run_readonly("SELECT full_name FROM warehouse.dim_customer")["error"]
    assert Q.run_readonly("SELECT count(*) FROM warehouse.fact_claim")["ok"]


@pytest.mark.integration
def test_m2_reference_matches_answer_key():
    """Kunci M2.2 lolos perbandingan dasar dan enhanced validation (kontrol positif)."""
    key = ROOT / "17_Praktikum/M2_AI_Assisted_SQL/kunci/m2_sql_dari_ai.sql"
    if not key.exists():
        pytest.skip("paket peserta: kunci/ tidak ada")
    res = Q.run_readonly(key.read_text())
    assert all(r["Status"] == "PASS" for r in Q.m22_basic(res))
    assert all(c["status"] == "PASS" for c in Q.m22_enhanced(res)["checks"])


@pytest.mark.integration
def test_enhanced_validation_catches_swapped_groups():
    """SQL dengan grand total benar tetapi distribusi per grup salah: cek dasar PASS, enhanced FAIL."""
    swapped = ("SELECT CASE WHEN pr.product_line = 'LIFE' THEN 'HEALTH' WHEN pr.product_line = 'HEALTH' THEN 'LIFE' "
               "ELSE pr.product_line END AS product_line, count(*) AS claim_count, sum(f.claimed_amount) AS total_claimed "
               "FROM warehouse.fact_claim f JOIN warehouse.dim_product pr ON pr.product_key = f.product_key "
               "WHERE f.submission_date_key >= 20260101 AND f.submission_date_key < 20270101 GROUP BY 1")
    res = Q.run_readonly(swapped)
    assert all(r["Status"] == "PASS" for r in Q.m22_basic(res))
    checks = {c["check"]: c["status"] for c in Q.m22_enhanced(res)["checks"]}
    assert checks["Per-group reconciliation (count & amount per product_line)"] == "FAIL"


@pytest.mark.integration
def test_run_evidence_is_filtered_by_run_id():
    """Evidence task untuk satu run tidak memuat run lain; run fiktif → kosong / EVIDENCE NOT AVAILABLE."""
    from learning import evidence as E
    runs = E.runs(5)
    if runs.empty:
        pytest.skip("belum ada run")
    rid = runs.run_id.iloc[0]
    assert E.run_row(rid)["run_id"] == rid
    assert E.tasks("run_tidak_ada_123").empty and E.dq("run_tidak_ada_123").empty
    assert set(E.task_status_map("run_tidak_ada_123", ["initialize"]).values()) == {S.NO_EVIDENCE}


@pytest.mark.integration
@pytest.mark.parametrize("page", ["17_workshop.py", "18_m2_sql_validation.py", "15_training.py"])
def test_participant_mode_hides_answer_keys(page):
    """Participant Mode (default): isi kunci/ dan SQL referensi tidak dirender di halaman."""
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(APP / "views" / page), default_timeout=90).run()
    assert not at.exception, [e.value for e in at.exception]
    rendered = " ".join(c.value for c in at.code)
    assert "KUNCI Latihan" not in rendered
    assert Q.M22_REFERENCE_TOTAL not in rendered


@pytest.mark.integration
def test_trainer_mode_shows_answer_keys_when_authorized():
    """Sesi terotorisasi trainer (session_state server-side) melihat kunci M2."""
    from streamlit.testing.v1 import AppTest
    if not (ROOT / "17_Praktikum/M2_AI_Assisted_SQL/kunci").exists():
        pytest.skip("paket peserta")
    at = AppTest.from_file(str(APP / "views" / "17_workshop.py"), default_timeout=90)
    at.session_state["_trainer_ok"] = True
    at.session_state["_mode"] = "trainer"
    at.run()
    at.selectbox(key="ws_mod").set_value("M2").run()
    assert not at.exception
    assert any("KUNCI Latihan" in c.value for c in at.code)


SENSITIVE = re.compile(r"[A-Za-z0-9._%+-]+@(?!example\.com)[A-Za-z0-9.-]+\.[A-Za-z]{2,}|\b\d{16}\b|"
                       r"sk-or-v1-[A-Za-z0-9]{8,}|sk-ant-[A-Za-z0-9]{8,}|/Users/(?!\[REDACTED)[A-Za-z]|password\s*=\s*\S+", re.I)
NEW_PAGES = ["13_architecture.py", "14_setup_steps.py", "15_training.py", "16_pipeline_steps.py", "17_workshop.py",
             "18_m2_sql_validation.py", "19_monitoring_steps.py", "20_run_trace.py", "21_exec_control.py",
             "22_walkthrough.py"]


@pytest.mark.integration
@pytest.mark.parametrize("page", NEW_PAGES)
def test_no_sensitive_data_rendered(page):
    """Teks yang dirender (markdown, code, json, tabel) tidak memuat email non-example, NIK, API key, password,
    atau path user lokal."""
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(APP / "views" / page), default_timeout=180).run()
    assert not at.exception
    els = list(at.markdown) + list(at.code) + list(at.caption) + list(at.json) + list(at.error) + list(at.info)
    txt = " ".join(str(e.value) for e in els) + " ".join(df.value.to_string() for df in at.dataframe)
    assert not SENSITIVE.findall(txt), sorted(set(SENSITIVE.findall(txt)))[:5]


@pytest.mark.integration
def test_missing_infrastructure_shows_no_evidence_not_failure(monkeypatch):
    """Exporter/Prometheus/Grafana tidak terjangkau (disimulasikan, service tidak dimatikan) → halaman tetap
    tampil dan status service = EVIDENCE NOT AVAILABLE, bukan exception / SUCCESS palsu."""
    from streamlit.testing.v1 import AppTest
    from learning import viz
    monkeypatch.setattr(viz, "_http", lambda url, timeout=2.0: (False, "URLError"))
    at = AppTest.from_file(str(APP / "views" / "19_monitoring_steps.py"), default_timeout=120).run()
    at.radio(key="mon_step").set_value(15).run()
    assert not at.exception and not at.error
    md = " ".join(m.value for m in at.markdown)
    assert "EVIDENCE NOT AVAILABLE" in md and "🟢 SUCCESS" not in md.split("Exporter")[1][:200]


@pytest.mark.integration
def test_empty_state_without_runs(monkeypatch):
    """Tanpa satu pun pipeline run → pesan EVIDENCE NOT AVAILABLE, tanpa exception."""
    import pandas as pd
    from streamlit.testing.v1 import AppTest
    from learning import evidence as E
    monkeypatch.setattr(E, "runs", lambda limit=200: pd.DataFrame())
    for page in ("16_pipeline_steps.py", "20_run_trace.py"):
        at = AppTest.from_file(str(APP / "views" / page), default_timeout=120).run()
        assert not at.exception, page
        assert any("EVIDENCE NOT AVAILABLE" in i.value for i in at.info), page
