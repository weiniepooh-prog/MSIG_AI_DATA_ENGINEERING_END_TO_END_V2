"""DAG 4 — Main AI-enhanced claims pipeline (M5/M7).

Main path (independent tasks, visible in Graph View):
 initialize → source_availability → incremental_extract → schema_validation → raw_staging → transform →
 [profile | great_expectations | batch_metrics → anomaly_inference] → quality_gate → gate_branch →
 claim_risk_classification → enrich → warehouse_publish → refresh_data_marts → reconciliation →
 commit_watermark → update_metrics → finalize
Blocked path (gate FAIL): quarantine_batch → create_incident → llm_diagnosis → human_review → notify → mark_run_blocked
Failure path (any main task FAILED, trigger_rule=one_failed): incident_on_failure → llm_diagnosis_on_failure →
 human_review_on_failure → notify_on_failure → mark_run_failed
mark_run_blocked / mark_run_failed exit non-zero on purpose: a handled failure must still leave the DAG run
FAILED (no all_done leaf masks upstream failure). Watermark commit sits strictly after reconciliation.
dag_run.conf: {"mode": "INCREMENTAL"|"FULL", "inject": "transient:TASK"|"fatal:TASK"|"airflow_retry:TASK"}
"""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import BranchPythonOperator
from airflow.utils.trigger_rule import TriggerRule
from msig_common import DEFAULT_ARGS, PROJECT, PY, RUN, gate_decision, pipeline_task

MAIN = ["source_availability", "incremental_extract", "schema_validation", "raw_staging", "transform", "profile",
        "great_expectations", "batch_metrics", "anomaly_inference", "quality_gate", "claim_risk_classification",
        "enrich", "warehouse_publish", "refresh_data_marts", "reconciliation", "commit_watermark", "update_metrics",
        "finalize"]


def _branch(run_id=None, **_):
    """Callable BranchPythonOperator: pilih jalur berdasarkan keputusan quality gate run ini.

    PASS / PASS_WITH_WARNINGS -> claim_risk_classification (jalur utama); selain itu -> quarantine_batch (jalur blocked).
    """
    d = gate_decision(run_id)
    return "claim_risk_classification" if d in ("PASS", "PASS_WITH_WARNINGS") else "quarantine_batch"


def _finish(status):
    """Buat task mark_run_<status> yang mencatat status akhir run lalu sengaja exit 1.

    Tujuannya agar DAG run tetap berstatus FAILED walau kegagalan sudah ditangani (tidak tersamarkan jadi success).
    """
    return BashOperator(
        task_id=f"mark_run_{status.lower()}",
        bash_command=(f'cd "{PROJECT}" && "{PY}" -c "from msig_de.runtime import finish_run, safe_run_id;'
                      f"finish_run(safe_run_id('{{{{ run_id }}}}'), '{status}', 'Handled by failure branch')\" "
                      f"&& echo 'Run marked {status}; failing this task so the DAG run is not reported as success' "
                      "&& exit 1"),
        retries=0, trigger_rule=TriggerRule.ALL_SUCCESS)


with DAG("msig_04_main_ai_pipeline", description="AI-enhanced claims pipeline (detect / enrich / diagnose)",
         start_date=datetime(2026, 1, 1), schedule=timedelta(days=1), catchup=False, max_active_runs=1,
         default_args=DEFAULT_ARGS, tags=["msig", "M5", "M7", "ai"], doc_md=__doc__) as dag:
    init = pipeline_task("initialize", "--mode {{ dag_run.conf.get('mode', 'INCREMENTAL') }} --scenario airflow_main "
                         "--orchestrator airflow {% if dag_run.conf.get('inject') %}--inject "
                         "{{ dag_run.conf.get('inject') }}{% endif %}")
    t = {name: pipeline_task(name) for name in MAIN}
    branch = BranchPythonOperator(task_id="gate_branch", python_callable=_branch,
                                  op_kwargs={"run_id": "{{ run_id }}"})
    init >> t["source_availability"] >> t["incremental_extract"] >> t["schema_validation"] >> t["raw_staging"] \
        >> t["transform"] >> [t["profile"], t["great_expectations"], t["batch_metrics"]]
    t["batch_metrics"] >> t["anomaly_inference"]
    [t["profile"], t["great_expectations"], t["anomaly_inference"]] >> t["quality_gate"] >> branch
    branch >> t["claim_risk_classification"] >> t["enrich"] >> t["warehouse_publish"] >> t["refresh_data_marts"] \
        >> t["reconciliation"] >> t["commit_watermark"] >> t["update_metrics"] >> t["finalize"]
    # blocked path
    blocked = [pipeline_task(n) for n in ("quarantine_batch", "create_incident", "llm_diagnosis", "human_review", "notify")]
    branch >> blocked[0]
    for a, b in zip(blocked, blocked[1:]):
        a >> b
    blocked[-1] >> _finish("BLOCKED")
    # technical failure path
    inc = BashOperator(task_id="incident_on_failure", trigger_rule=TriggerRule.ONE_FAILED, retries=0,
                       bash_command=(f'cd "{PROJECT}" && "{PY}" -m msig_de.pipeline task create_incident --run-id {RUN} '
                                     '--error "Airflow task failure (see task logs)"'))
    diag = BashOperator(task_id="llm_diagnosis_on_failure", retries=0, bash_command=(
        f'cd "{PROJECT}" && "{PY}" -m msig_de.pipeline task llm_diagnosis --run-id {RUN}'))
    review = BashOperator(task_id="human_review_on_failure", retries=0, bash_command=(
        f'cd "{PROJECT}" && "{PY}" -m msig_de.pipeline task human_review --run-id {RUN}'))
    note = BashOperator(task_id="notify_on_failure", retries=0, bash_command=(
        f'cd "{PROJECT}" && "{PY}" -m msig_de.pipeline task notify --run-id {RUN}'))
    [init, *t.values()] >> inc >> diag >> review >> note >> _finish("FAILED")
