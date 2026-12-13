"""KUNCI Latihan M5.5 — DAG AI-enhanced (versi ringkas dari dag_04_main_ai_pipeline.py).

Mengapa benar (sesuai pemeriksaan cek_m5 di 17_Praktikum/cek.py)
  A  _branch(): PASS dan PASS_WITH_WARNINGS → "claim_risk_classification"; FAIL dan None → "quarantine_batch".
  B  batch_metrics → anomaly_inference, lalu profile + great_expectations + anomaly_inference → quality_gate
     → gate_branch.
  C  gate_branch → claim_risk_classification → enrich → warehouse_publish → refresh_data_marts → reconciliation
     → commit_watermark → update_metrics → finalize.
  D  incident_on_failure (trigger_rule one_failed) menerima semua task utama dan berujung ke mark_run_failed.

Cara kerja
  Setiap task hanya menjalankan `python -m msig_de.pipeline task <id> --run-id <run_id Airflow>` lewat
  pipeline_task() di msig_common.py. Logika ada di msig_de; DAG hanya mengatur urutan, branch, retry, dan
  trigger rule. gate_decision() membaca monitoring.pipeline_runs lewat Airflow Connection read-only.

Alasan pendekatan
  - Detect sebelum gate: skor anomali batch menjadi bukti tambahan saat gate diputuskan dan saat insiden
    didiagnosis, tetapi tidak memblokir sendiri.
  - Enrich setelah gate: hanya klaim valid yang diberi skor risiko; batch FAIL tidak membuang compute dan
    tidak menghasilkan skor dari data rusak.
  - commit_watermark setelah reconciliation: watermark hanya maju bila data benar-benar terpublikasi dan cocok,
    sehingga run gagal otomatis mengulang batch yang sama (safe rerun).
  - None → quarantine: keputusan yang tidak diketahui diperlakukan sebagai tidak aman (fail closed).
  - mark_run_* sengaja exit 1 supaya DAG run yang ditangani tetap tampil FAILED, bukan "success" palsu.

Kesalahan umum peserta
  - _branch mengembalikan "quarantine_batch" hanya untuk "FAIL" → None ikut lanjut ke publish.
  - Lupa anomaly_inference → quality_gate (hanya batch_metrics → anomaly_inference) → pemeriksaan B gagal.
  - Memasang claim_risk_classification sebelum quality_gate (Enrich sebelum gate).
  - Bagian D memakai trigger_rule ALL_FAILED / default ALL_SUCCESS, atau hanya menyambungkan sebagian task.
  - Indentasi D keluar dari blok `with DAG(...)` → task tidak masuk DAG.

Alternatif yang valid
  - chain() dari airflow.models.baseoperator untuk rantai panjang.
  - Menambah human_review_on_failure dan notify_on_failure seperti dag_04 (lebih lengkap dari versi ringkas ini).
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
    """Pilih cabang setelah quality gate: lanjut ke risk scoring hanya bila PASS / PASS_WITH_WARNINGS.

    Keputusan lain, termasuk None (tidak diketahui), diarahkan ke quarantine_batch — default yang aman.
    """
    d = gate_decision(run_id)
    # A: hanya PASS / PASS_WITH_WARNINGS yang boleh dipublish; None (tidak diketahui) = aman → quarantine
    return "claim_risk_classification" if d in ("PASS", "PASS_WITH_WARNINGS") else "quarantine_batch"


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

    init >> t["source_availability"] >> t["incremental_extract"] >> t["schema_validation"] >> t["raw_staging"] \
        >> t["transform"] >> [t["profile"], t["great_expectations"], t["batch_metrics"]]

    # B (Detect): model anomali dijalankan SEBELUM gate → hasilnya ikut menjadi bukti keputusan
    t["batch_metrics"] >> t["anomaly_inference"]
    [t["profile"], t["great_expectations"], t["anomaly_inference"]] >> t["quality_gate"] >> branch

    # C (Enrich): risk scoring hanya untuk batch yang lolos gate; watermark di-commit PALING AKHIR setelah rekonsiliasi
    branch >> t["claim_risk_classification"] >> t["enrich"] >> t["warehouse_publish"] >> t["refresh_data_marts"] \
        >> t["reconciliation"] >> t["commit_watermark"] >> t["update_metrics"] >> t["finalize"]

    blocked = [pipeline_task(n) for n in ("quarantine_batch", "create_incident", "llm_diagnosis", "human_review", "notify")]
    branch >> blocked[0]
    for a, b in zip(blocked, blocked[1:]):
        a >> b
    blocked[-1] >> _tandai("BLOCKED")

    # D (Diagnose kegagalan teknis): ONE_FAILED = jalan begitu ada SATU task upstream gagal
    inc = BashOperator(task_id="incident_on_failure", trigger_rule=TriggerRule.ONE_FAILED, retries=0,
                       bash_command=(f'cd "{PROJECT}" && "{PY}" -m msig_de.pipeline task create_incident '
                                     f'--run-id {RUN} --error "Airflow task failure"'))
    diag = BashOperator(task_id="llm_diagnosis_on_failure", retries=0,
                        bash_command=f'cd "{PROJECT}" && "{PY}" -m msig_de.pipeline task llm_diagnosis --run-id {RUN}')
    [init, *t.values()] >> inc >> diag >> _tandai("FAILED")
