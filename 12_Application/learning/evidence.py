"""Evidence per Run ID. Setiap fungsi memfilter run_id secara eksplisit — evidence run berbeda tidak dicampur.

Sumber:
  * tabel ber-run_id: monitoring.pipeline_runs, task_runs, dq_results, anomaly_results, reconciliation,
    watermark_pending, incidents, alerts, metrics; governance.llm_interactions, human_review; staging.quarantine
    (agregat saja, payload berisi PII); staging.enriched_claims (agregat).
  * file run: <13_Infrastructure/runtime>/runs/<run_id>/*.json (context, gate, schema_validation, profile, gx).
  * current state (BUKAN historis per run): monitoring.watermarks, warehouse.*, staging.stg_* — staging dan
    warehouse di-overwrite/upsert oleh run berikutnya, jadi hanya baris dengan _run_id/loaded_run_id = run ini
    yang dihitung, dan selalu diberi label "current state".

Role baca: msig_monitoring_viewer (monitoring), msig_governance_reviewer (governance + quarantine). Hitungan
staging/warehouse per run memakai koneksi aplikasi tetapi HANYA agregat count(*) (tidak ada nilai baris).
"""
from __future__ import annotations

import json

import pandas as pd

from app_common import query

from learning import status as S

MON = "msig_monitoring_viewer"
GOV = "msig_governance_reviewer"


def runs(limit: int = 200) -> pd.DataFrame:
    """Daftar run terbaru (untuk Run ID selector)."""
    return query("SELECT run_id, run_type, orchestrator, scenario, status, gate_decision, started_at, ended_at, "
                 "round(duration_seconds::numeric, 1) AS duration_s, error_summary FROM monitoring.pipeline_runs "
                 "ORDER BY started_at DESC LIMIT :n", {"n": limit}, MON)


def run_row(run_id: str) -> dict | None:
    """Satu baris monitoring.pipeline_runs untuk run_id, atau None."""
    df = query("SELECT * FROM monitoring.pipeline_runs WHERE run_id = :r", {"r": run_id}, MON)
    return None if df.empty else df.iloc[0].to_dict()


def tasks(run_id: str) -> pd.DataFrame:
    """Semua attempt task untuk run_id (urut waktu mulai)."""
    return query("SELECT task_id, attempt, status, started_at, ended_at, round(duration_seconds::numeric, 2) AS duration_s, "
                 "rows_in, rows_out, left(error_message, 300) AS error FROM monitoring.task_runs WHERE run_id = :r "
                 "ORDER BY started_at, attempt", {"r": run_id}, MON)


def task_status_map(run_id: str, task_ids: list[str]) -> dict[str, str]:
    """Status baku per task (attempt terakhir). Run tidak ada → EVIDENCE NOT AVAILABLE untuk semua task."""
    run = run_row(run_id)
    df = tasks(run_id) if run else pd.DataFrame()
    out = {}
    for t in task_ids:
        rows = df[df["task_id"] == t].to_dict("records") if not df.empty else []
        out[t] = S.task_status(rows, run.get("status") if run else None)
    return out


def run_file(run_id: str, name: str):
    """Baca <runtime>/runs/<run_id>/<name>.json tanpa membuat folder baru. None bila tidak ada."""
    from msig_de.config import PATHS
    p = PATHS.runtime / "runs" / run_id / f"{name}.json"
    if not p.exists():
        return None
    try:
        from app_common import scrub
        return scrub(json.loads(p.read_text()))
    except (ValueError, OSError):
        return None


def run_files(run_id: str) -> list[str]:
    """Nama file artefak di folder run (tanpa membuat folder)."""
    from msig_de.config import PATHS
    d = PATHS.runtime / "runs" / run_id
    return sorted(p.name for p in d.iterdir()) if d.exists() else []


def dq(run_id: str) -> pd.DataFrame:
    """Hasil DQ (GX + custom) untuk run_id."""
    return query("SELECT table_name, rule_id, rule_engine, severity, evaluated_rows, failed_rows, "
                 "round(failure_rate::numeric, 4) AS failure_rate, passed FROM monitoring.dq_results WHERE run_id = :r "
                 "ORDER BY passed, severity, table_name, rule_id", {"r": run_id}, MON)


def anomalies(run_id: str) -> pd.DataFrame:
    """Skor anomali yang DIHITUNG pada run_id (satu run bisa menilai beberapa batch_date)."""
    return query("SELECT batch_date, detector, model_version, round(anomaly_score::numeric, 4) AS anomaly_score, "
                 "round(threshold::numeric, 4) AS threshold, is_anomaly, review_status FROM monitoring.anomaly_results "
                 "WHERE run_id = :r ORDER BY batch_date DESC, detector LIMIT 500", {"r": run_id}, MON)


def reconciliation(run_id: str) -> pd.DataFrame:
    """Baris monitoring.reconciliation untuk run_id."""
    return query("SELECT table_name, source_count, extracted_count, staged_count, quarantined_count, deduplicated_count, "
                 "published_count, difference, status FROM monitoring.reconciliation WHERE run_id = :r ORDER BY 1",
                 {"r": run_id}, MON)


def watermark_pending(run_id: str) -> pd.DataFrame:
    """Watermark pending (low → new) yang dicatat incremental_extract untuk run_id."""
    return query("SELECT table_name, low_updated_at, low_pk, new_updated_at, new_pk, upper_bound, rows_extracted "
                 "FROM monitoring.watermark_pending WHERE run_id = :r ORDER BY 1", {"r": run_id}, MON)


def watermark_committed_by(run_id: str) -> pd.DataFrame:
    """Watermark CURRENT STATE yang terakhir di-commit oleh run_id (kosong bila run lain sudah meng-commit
    sesudahnya atau run ini tidak commit)."""
    return query("SELECT table_name, last_updated_at, last_pk, committed_at FROM monitoring.watermarks "
                 "WHERE committed_run_id = :r ORDER BY 1", {"r": run_id}, MON)


def watermarks_current() -> pd.DataFrame:
    """Semua watermark saat ini (current state, bukan historis)."""
    return query("SELECT table_name, last_updated_at, last_pk, committed_run_id, committed_at FROM monitoring.watermarks "
                 "ORDER BY 1", None, MON)


def incidents(run_id: str) -> pd.DataFrame:
    """Incident untuk run_id (evidence sudah disanitasi saat dibuat)."""
    return query("SELECT incident_id, task_id, severity, title, status, llm_interaction_id, created_at, resolved_at "
                 "FROM monitoring.incidents WHERE run_id = :r ORDER BY created_at", {"r": run_id}, MON)


def llm(run_id: str) -> pd.DataFrame:
    """Interaksi LLM untuk run_id: mode aktual, validasi, dan output terparse (input tersimpan sudah disanitasi)."""
    return query("SELECT interaction_id, incident_id, mode, provider, model, validation_status, validation_errors, "
                 "injection_flags, latency_ms, input_tokens, output_tokens, attempts, parsed_output, sanitized_input, "
                 "created_at FROM governance.llm_interactions WHERE run_id = :r ORDER BY created_at", {"r": run_id}, GOV)


def reviews(run_id: str) -> pd.DataFrame:
    """Item human review untuk run_id."""
    return query("SELECT review_id, item_type, item_ref, summary, status, reviewer, decided_at FROM governance.human_review "
                 "WHERE run_id = :r ORDER BY requested_at", {"r": run_id}, GOV)


def alerts(run_id: str) -> pd.DataFrame:
    """Alert yang dipicu run_id."""
    return query("SELECT alert_name, severity, message, status, created_at FROM monitoring.alerts WHERE run_id = :r "
                 "ORDER BY created_at", {"r": run_id}, MON)


def metrics(run_id: str) -> pd.DataFrame:
    """Metrik yang dicatat run_id (record_metric)."""
    return query("SELECT task_id, metric_name, metric_value, unit FROM monitoring.metrics WHERE run_id = :r "
                 "ORDER BY task_id, metric_name", {"r": run_id}, MON)


def quarantine_summary(run_id: str) -> pd.DataFrame:
    """Agregat quarantine per tabel/rule untuk run_id (payload PII tidak pernah dibaca)."""
    return query("SELECT table_name, rule_id, severity, count(*) AS records FROM staging.quarantine WHERE run_id = :r "
                 "GROUP BY 1, 2, 3 ORDER BY records DESC", {"r": run_id}, GOV)


def enriched_summary(run_id: str) -> pd.DataFrame:
    """Agregat risk category untuk run_id dari staging.enriched_claims (hitungan saja)."""
    return query("SELECT claim_risk_category, model_version, count(*) AS claims, round(avg(claim_risk_score)::numeric, 4) "
                 "AS avg_score FROM staging.enriched_claims WHERE run_id = :r GROUP BY 1, 2 ORDER BY 1",
                 {"r": run_id}, None)


STAGING_TABLES = ["claims", "policies", "customers", "premium_payments", "premium_schedules", "claim_assessments",
                  "claim_settlements", "claim_investigation_outcomes", "beneficiaries", "agents", "products"]
WAREHOUSE_TABLES = ["dim_customer", "dim_policy", "dim_product", "dim_agent", "fact_claim", "fact_premium_payment",
                    "fact_premium_schedule"]


def staging_counts(run_id: str) -> pd.DataFrame:
    """CURRENT STATE: jumlah baris raw_/stg_ yang masih ber-_run_id = run ini (bisa 0 bila run berikutnya
    sudah menimpa staging). Hanya count(*)."""
    parts = []
    for t in STAGING_TABLES:
        parts.append(f"SELECT '{t}' AS table_name, (SELECT count(*) FROM staging.raw_{t} WHERE _run_id = :r) AS raw_rows, "
                     f"(SELECT count(*) FROM staging.stg_{t} WHERE _run_id = :r) AS stg_rows, "
                     f"(SELECT count(*) FROM staging.stg_{t} WHERE _run_id = :r AND _dq_status <> 'VALID') AS stg_not_valid")
    return query(" UNION ALL ".join(parts), {"r": run_id}, None)


def warehouse_counts(run_id: str) -> pd.DataFrame:
    """CURRENT STATE: baris warehouse yang terakhir ditulis (loaded_run_id) oleh run ini. Hanya count(*)."""
    parts = [f"SELECT '{t}' AS table_name, (SELECT count(*) FROM warehouse.{t} WHERE loaded_run_id = :r) AS rows_loaded_by_run, "
             f"(SELECT count(*) FROM warehouse.{t}) AS rows_total" for t in WAREHOUSE_TABLES]
    return query(" UNION ALL ".join(parts), {"r": run_id}, None)
