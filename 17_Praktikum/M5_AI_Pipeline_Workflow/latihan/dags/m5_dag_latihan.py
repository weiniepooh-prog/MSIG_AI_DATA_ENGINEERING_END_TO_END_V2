"""Latihan M5.5 (Jalur Lengkap: macOS / Linux / Windows-WSL2) — DAG AI-enhanced buatan sendiri.

DAG ini memanggil task pipeline yang SAMA dengan DAG utama (python -m msig_de.pipeline task <id>).
Tugas: sambungkan 3 peran AI + jalur kegagalan di bagian TODO A–D (LAB.md Langkah 6).
  Detect  : batch_metrics → anomaly_inference → quality_gate
  Enrich  : setelah gate PASS → claim_risk_classification → enrich → warehouse_publish ...
  Diagnose: bila gate FAIL → quarantine → create_incident → llm_diagnosis → human_review → notify
Salin file ini ke 09_Airflow_Orchestration/dags/ agar muncul di Airflow UI.
Cek struktur:  python 17_Praktikum/cek.py M5
"""
from datetime import datetime

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import BranchPythonOperator
from airflow.utils.trigger_rule import TriggerRule
from msig_common import DEFAULT_ARGS, PROJECT, PY, RUN, gate_decision, pipeline_task

TASKS = ["source_availability", "incremental_extract", "schema_validation", "raw_staging", "transform", "profile",
         "great_expectations", "batch_metrics", "anomaly_inference", "quality_gate", "claim_risk_classification",
         "enrich", "warehouse_publish", "refresh_data_marts", "reconciliation", "commit_watermark", "update_metrics",
         "finalize"]


def _branch(run_id=None, **_):
    """Callable BranchPythonOperator: kembalikan task_id cabang berikutnya berdasarkan keputusan quality gate."""
    d = gate_decision(run_id)
    # TODO A: kembalikan "claim_risk_classification" bila d adalah PASS atau PASS_WITH_WARNINGS,
    #         selain itu kembalikan "quarantine_batch". (Saat ini SELALU lanjut = gate tidak berfungsi!)
    return "claim_risk_classification"


def _tandai(status):
    """Tandai run BLOCKED/FAILED lalu exit 1 supaya DAG run tidak tampil 'success' palsu."""
    return BashOperator(
        task_id=f"mark_run_{status.lower()}", retries=0,
        bash_command=(f'cd "{PROJECT}" && "{PY}" -c "from msig_de.runtime import finish_run, safe_run_id;'
                      f"finish_run(safe_run_id('{{{{ run_id }}}}'), '{status}', 'Handled by failure branch')\" && exit 1"))


with DAG("msig_lab_m5_ai_pipeline", description="Praktikum M5 — AI-enhanced workflow",
         start_date=datetime(2026, 1, 1), schedule=None, catchup=False, max_active_runs=1,
         default_args=DEFAULT_ARGS, tags=["msig", "praktikum", "M5"]) as dag:
    init = pipeline_task("initialize", "--mode INCREMENTAL --scenario praktikum_m5 --orchestrator airflow")
    t = {name: pipeline_task(name) for name in TASKS}
    branch = BranchPythonOperator(task_id="gate_branch", python_callable=_branch, op_kwargs={"run_id": "{{ run_id }}"})

    # Jalur data (sudah jadi)
    init >> t["source_availability"] >> t["incremental_extract"] >> t["schema_validation"] >> t["raw_staging"] \
        >> t["transform"] >> [t["profile"], t["great_expectations"], t["batch_metrics"]]

    # TODO B (Detect): sambungkan batch_metrics → anomaly_inference, lalu [profile, great_expectations,
    #                  anomaly_inference] → quality_gate → branch

    # TODO C (Enrich): branch → claim_risk_classification → enrich → warehouse_publish → refresh_data_marts
    #                  → reconciliation → commit_watermark → update_metrics → finalize

    # Jalur gate FAIL (Diagnose) — sudah jadi
    blocked = [pipeline_task(n) for n in ("quarantine_batch", "create_incident", "llm_diagnosis", "human_review", "notify")]
    branch >> blocked[0]
    for a, b in zip(blocked, blocked[1:]):
        a >> b
    blocked[-1] >> _tandai("BLOCKED")

    # TODO D (kegagalan teknis): buat BashOperator task_id="incident_on_failure" dengan
    #        trigger_rule=TriggerRule.ONE_FAILED yang menjalankan:
    #        cd "{PROJECT}" && "{PY}" -m msig_de.pipeline task create_incident --run-id {RUN} --error "Airflow task failure"
    #        Hubungkan SEMUA task jalur utama (init + t.values()) ke task ini, lalu ke _tandai("FAILED").
