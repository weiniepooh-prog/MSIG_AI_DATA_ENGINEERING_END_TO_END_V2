"""Latihan M5.5 (Jalur Lengkap: macOS / Linux / Windows-WSL2) — DAG AI-enhanced buatan sendiri.

DAG ini memanggil task pipeline yang SAMA dengan DAG utama (python -m msig_de.pipeline task <id>).
Tugas: sambungkan 3 peran AI + jalur kegagalan di bagian TODO M5.5-A s.d. M5.5-D (LAB.md › M5.5).
Label "TODO A/B/C/D" di output cek.py = TODO M5.5-A/B/C/D di file ini.
  Detect  : batch_metrics → anomaly_inference → quality_gate
  Enrich  : setelah gate PASS → claim_risk_classification → enrich → warehouse_publish ...
  Diagnose: bila gate FAIL → quarantine → create_incident → llm_diagnosis → human_review → notify
JANGAN ubah: dag_id "msig_lab_m5_ai_pipeline", nama task, fungsi _branch / _tandai, dan jalur yang "sudah jadi".
Cek struktur (read-only, memakai .venv-airflow):  python 17_Praktikum/cek.py M5
Menjalankan sungguhan (opsional): salin ke 09_Airflow_Orchestration/dags/ — lihat LAB.md › M5.5 Langkah 4.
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
    # TODO M5.5-A (cek.py: "TODO A") — Branch setelah quality gate
    # Tujuan: hanya batch yang lolos gate boleh lanjut ke Enrich dan publish.
    # Input: d = keputusan gate dari monitoring.pipeline_runs: "PASS", "PASS_WITH_WARNINGS", "FAIL", atau None.
    # Expected output: "claim_risk_classification" untuk PASS / PASS_WITH_WARNINGS; "quarantine_batch" untuk
    #                  keputusan lain, TERMASUK None (tidak diketahui = perlakukan sebagai tidak aman).
    # Constraint: return harus berupa task_id yang ada di DAG ini. Saat ini SELALU lanjut = gate tidak berfungsi!
    # Hint: bandingkan d dengan sebuah tuple berisi dua keputusan yang boleh lanjut.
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

    # TODO M5.5-B (cek.py: "TODO B") — Detect SEBELUM gate
    # Tujuan: skor anomali batch ikut menjadi bukti sebelum keputusan gate (anomali tidak memblokir sendiri).
    # Expected behavior: batch_metrics → anomaly_inference; lalu profile, great_expectations, dan
    #                    anomaly_inference ketiganya → quality_gate → branch.
    # Constraint: pakai objek di dict t (mis. t["batch_metrics"]) dan variabel branch; jangan buat task baru.
    # Hint: operator >> menerima list di sisi kiri untuk fan-in.

    # TODO M5.5-C (cek.py: "TODO C") — Enrich SETELAH gate, watermark PALING AKHIR
    # Tujuan: risk scoring hanya untuk data valid; watermark baru maju setelah publish + reconciliation sukses.
    # Expected behavior: branch → claim_risk_classification → enrich → warehouse_publish → refresh_data_marts
    #                    → reconciliation → commit_watermark → update_metrics → finalize (satu rantai lurus).
    # Hint: rantai >> boleh dipecah ke baris berikutnya dengan backslash (\) di akhir baris.

    # Jalur gate FAIL (Diagnose) — sudah jadi
    blocked = [pipeline_task(n) for n in ("quarantine_batch", "create_incident", "llm_diagnosis", "human_review", "notify")]
    branch >> blocked[0]
    for a, b in zip(blocked, blocked[1:]):
        a >> b
    blocked[-1] >> _tandai("BLOCKED")

    # TODO M5.5-D (cek.py: "TODO D") — Jalur kegagalan teknis (Diagnose saat task crash)
    # Tujuan: bila SATU task jalur utama gagal (bukan gate FAIL, tapi error teknis), tetap buat insiden.
    # Expected behavior: BashOperator task_id="incident_on_failure", trigger_rule=TriggerRule.ONE_FAILED,
    #                    retries=0, menjalankan perintah shell berikut (pola f-string sama seperti _tandai):
    #                    cd "{PROJECT}" && "{PY}" -m msig_de.pipeline task create_incident --run-id {RUN} --error "Airflow task failure"
    #                    SEMUA task jalur utama (init dan semua nilai di dict t) → incident_on_failure → _tandai("FAILED").
    # Constraint: indentasi 4 spasi (di dalam blok with DAG); task_id dan trigger_rule harus persis.
    # Opsional: sisipkan task llm_diagnosis_on_failure (msig_de.pipeline task llm_diagnosis) di antaranya.
    # Hint: [init, *t.values()] menghasilkan list semua task utama.
