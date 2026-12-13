"""DAG integrity checks executed with the Airflow virtualenv (DagBag import, structure, trigger rules)."""
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
AF_PY = ROOT / ".venv-airflow" / "bin" / "python"
SCRIPT = r'''
import json, os
os.environ.setdefault("AIRFLOW__CORE__LOAD_EXAMPLES", "False")
from airflow.models import DagBag
b = DagBag(dag_folder=os.environ["DAGS"], include_examples=False)
out = {"errors": {k: str(v)[:300] for k, v in b.import_errors.items()}, "dags": {}}
for d in b.dags.values():
    out["dags"][d.dag_id] = {"tasks": sorted(t.task_id for t in d.tasks),
        "rules": {t.task_id: str(t.trigger_rule) for t in d.tasks},
        "down": {t.task_id: sorted(t.downstream_task_ids) for t in d.tasks}}
print(json.dumps(out))
'''


@pytest.fixture(scope="module")
def bag():
    """Fixture: memuat DagBag lewat virtualenv Airflow terpisah dan mengembalikan ringkasan JSON
    (error import, daftar task, trigger rule, dan task downstream per DAG). Skip bila venv Airflow tidak ada."""
    if not AF_PY.exists():
        pytest.skip("Airflow virtualenv not installed")
    env = {"DAGS": str(ROOT / "09_Airflow_Orchestration" / "dags"), "PATH": "/usr/bin:/bin",
           "AIRFLOW__CORE__DAGS_FOLDER": str(ROOT / "09_Airflow_Orchestration" / "dags"),
           "AIRFLOW_HOME": str(ROOT / "09_Airflow_Orchestration" / "airflow_home"),
           "AIRFLOW__DATABASE__SQL_ALCHEMY_CONN": "sqlite:////tmp/msig_dagbag_test.db",
           "OBJC_DISABLE_INITIALIZE_FORK_SAFETY": "YES"}
    p = subprocess.run([str(AF_PY), "-c", SCRIPT], env=env, capture_output=True, text=True, timeout=300)
    assert p.returncode == 0, p.stderr[-2000:]
    return json.loads(p.stdout.strip().splitlines()[-1])


def test_no_import_errors_and_five_dags(bag):
    """Memastikan semua DAG ter-import tanpa error dan kelima DAG utama (msig_01..msig_05) terdaftar,
    karena DAG yang gagal import diam-diam tidak akan pernah dijadwalkan Airflow."""
    assert bag["errors"] == {}
    assert {"msig_01_basic_etl", "msig_02_incremental_watermark", "msig_03_data_quality", "msig_04_main_ai_pipeline",
            "msig_05_model_training"} <= set(bag["dags"])


def test_main_dag_structure(bag):
    """Memastikan DAG utama punya semua task wajib, commit_watermark hanya setelah reconciliation,
    handler insiden memakai trigger one_failed, dan profiling/GE/metrics berjalan paralel setelah transform."""
    d = bag["dags"]["msig_04_main_ai_pipeline"]
    required = ["initialize", "source_availability", "incremental_extract", "schema_validation", "raw_staging", "transform",
                "profile", "great_expectations", "batch_metrics", "anomaly_inference", "quality_gate",
                "claim_risk_classification", "enrich", "warehouse_publish", "refresh_data_marts", "reconciliation",
                "commit_watermark", "update_metrics", "finalize", "quarantine_batch", "create_incident", "llm_diagnosis",
                "human_review", "notify"]
    assert set(required) <= set(d["tasks"])
    # watermark strictly after reconciliation (the other edge is the one_failed incident handler)
    assert d["down"]["reconciliation"] == ["commit_watermark", "incident_on_failure"]
    assert d["down"]["warehouse_publish"] == ["incident_on_failure", "refresh_data_marts"]
    assert d["rules"]["incident_on_failure"] == "one_failed"
    assert "all_done" not in {d["rules"][t] for t in ("finalize", "mark_run_failed", "mark_run_blocked")}
    assert {"profile", "great_expectations", "batch_metrics"} <= set(d["down"]["transform"])   # parallel branch


def test_no_retry_sets_in_sync():
    """Memastikan daftar task tanpa retry di DAG (msig_common.NO_RETRY_TASKS) sama dengan pipeline.NO_RETRY.
    Dibaca sebagai teks agar tidak butuh venv Airflow; bila berbeda, Airflow bisa me-retry task yang mengubah
    state penting (gate, publish, rekonsiliasi, watermark)."""
    import ast
    import re

    from msig_de.pipeline import NO_RETRY
    src = (Path(__file__).resolve().parents[2] / "09_Airflow_Orchestration" / "dags" / "msig_common.py").read_text()
    m = re.search(r"^NO_RETRY_TASKS = (\{.*?\})$", src, re.M)
    assert m, "NO_RETRY_TASKS tidak ditemukan di msig_common.py"
    assert ast.literal_eval(m.group(1)) == NO_RETRY
