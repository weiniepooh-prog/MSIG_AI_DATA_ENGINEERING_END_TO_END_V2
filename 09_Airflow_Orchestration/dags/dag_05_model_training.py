"""DAG 5 — Model training (separate from routine inference).

prepare_history → [train_anomaly_candidate | train_risk_candidate] (parallel) → evaluate_candidates
(acceptance gates) → activate_models (controlled: activates only if dag_run.conf.activate == true;
otherwise the candidates stay CANDIDATE in governance.model_registry awaiting human approval).
"""
from datetime import datetime

from airflow import DAG
from msig_common import DEFAULT_ARGS, training_task

with DAG("msig_05_model_training", description="Train/evaluate/register ML models with controlled activation",
         start_date=datetime(2026, 1, 1), schedule="@weekly", catchup=False, default_args=DEFAULT_ARGS,
         tags=["msig", "M5", "mlops"], doc_md=__doc__) as dag:
    prep = training_task("prepare_history")
    anomaly = training_task("train_anomaly", "train_anomaly_candidate")
    risk = training_task("train_risk", "train_risk_candidate")
    evaluate = training_task("evaluate", "evaluate_candidates", retries=0)
    activate = training_task("activate", "activate_models",
                             extra="--activate {{ dag_run.conf.get('activate', 'false') | string | lower }}", retries=0)
    prep >> [anomaly, risk] >> evaluate >> activate
