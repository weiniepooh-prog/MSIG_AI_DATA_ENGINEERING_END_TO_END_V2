"""Incident lifecycle: create (sanitized evidence) → LLM diagnosis → human review → local notification.

The LLM sees only sanitized evidence + approved schema metadata (names/types, never values).
Nothing in this module changes data, grants, gates or watermarks: remediation is a human decision.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone

import pandas as pd
from sqlalchemy import text

from .config import PATHS
from .contracts import TABLES
from .db import get_engine
from .llm import diagnose
from .runtime import load_json, run_dir, save_json
from .security import sanitize_text

NOTIFY_DIR = PATHS.runtime / "notifications"


def _evidence(run_id: str, error: str | None, failed_task: str | None) -> dict:
    """Mengumpulkan bukti insiden untuk satu run (untuk dikirim ke LLM setelah disanitasi).

    Membaca monitoring.task_runs, monitoring.dq_results (rule gagal, maks. 25), monitoring.anomaly_results
    (maks. 10), dan file gate run. error_message tidak masuk task_history; hanya 3 error terakhir (+ `error`)
    yang masuk `log_excerpt` setelah disanitasi. Metadata schema hanya berisi nama:tipe kolom dari contract
    untuk tabel yang terlibat (selalu termasuk claims). Memakai engine default (tanpa SET ROLE).
    """
    with get_engine().connect() as c:
        tasks = pd.read_sql(text("""SELECT task_id, attempt, status, round(duration_seconds, 2) AS duration_s,
                                           rows_out, error_message FROM monitoring.task_runs WHERE run_id = :r
                                    ORDER BY started_at"""), c, params={"r": run_id})
        dq = pd.read_sql(text("""SELECT table_name, rule_id, rule_engine, severity, failed_rows, evaluated_rows, failure_rate
                                 FROM monitoring.dq_results WHERE run_id = :r AND NOT passed
                                 ORDER BY severity, failed_rows DESC LIMIT 25"""), c, params={"r": run_id})
        anomalies = pd.read_sql(text("""SELECT batch_date, detector, round(anomaly_score::numeric, 3) AS score
                                        FROM monitoring.anomaly_results WHERE run_id = :r AND is_anomaly
                                        ORDER BY batch_date DESC LIMIT 10"""), c, params={"r": run_id})
    errors = [e for e in tasks["error_message"].dropna().tolist()]
    failed = failed_task or (tasks[tasks["status"] == "FAILED"]["task_id"].iloc[-1]
                             if (tasks["status"] == "FAILED").any() else None)
    involved = sorted({r for r in dq["table_name"].dropna()} | {"claims"})
    return {
        "run_id": run_id, "failed_task": failed or ("quality_gate" if load_json(run_id, "gate") else None),
        "gate": load_json(run_id, "gate"),
        "task_history": tasks.drop(columns=["error_message"]).astype(str).to_dict("records"),
        "failed_dq_rules": dq.astype(str).to_dict("records"),
        "anomalies_in_run": anomalies.astype(str).to_dict("records"),
        "approved_schema_metadata": {t: [c[0] + ":" + c[1] for c in TABLES[t]["columns"]] for t in involved if t in TABLES},
        "log_excerpt": sanitize_text("\n".join(errors[-3:] + ([error] if error else [])), 4000),
    }


def create_incident(run_id: str, error: str | None = None, failed_task: str | None = None) -> dict:
    """Membuat insiden baru di monitoring.incidents untuk run yang gagal.

    Severity CRITICAL bila quality gate FAIL, selain itu HIGH. Evidence disimpan sebagai JSONB dan juga ke file
    runtime run (incident.json, incident_evidence.json) untuk langkah diagnosis.
    Returns: dict berisi incident_id, severity, title.
    """
    ev = _evidence(run_id, error, failed_task)
    gate = ev.get("gate") or {}
    severity = "CRITICAL" if gate.get("decision") == "FAIL" else "HIGH"
    title = (f"Quality gate blocked publication ({', '.join(gate.get('critical_rules', [])[:3])})"
             if gate.get("decision") == "FAIL" else f"Pipeline task failure: {ev['failed_task']}")
    with get_engine().begin() as c:
        iid = c.execute(text("""INSERT INTO monitoring.incidents (run_id, task_id, severity, title, sanitized_evidence)
                                VALUES (:r, :t, :s, :ti, CAST(:e AS JSONB)) RETURNING incident_id"""),
                        {"r": run_id, "t": ev["failed_task"], "s": severity, "ti": sanitize_text(title, 200),
                         "e": json.dumps(ev, default=str)}).scalar()
    save_json(run_id, "incident", {"incident_id": iid, "severity": severity, "title": title})
    save_json(run_id, "incident_evidence", ev)
    return {"incident_id": iid, "severity": severity, "title": title}


def diagnose_latest_incident(run_id: str) -> dict:
    """Menjalankan diagnosis LLM untuk insiden yang tercatat pada run ini dan menyimpan hasilnya.

    Dalam satu transaksi: INSERT ke governance.llm_interactions, mengubah status monitoring.incidents menjadi
    IN_REVIEW, dan mencatat metrik llm_duration_seconds di monitoring.metrics. Ringkasan juga disimpan ke file
    llm_diagnosis.json. RuntimeError bila run belum punya insiden.
    """
    inc = load_json(run_id, "incident")
    ev = load_json(run_id, "incident_evidence")
    if not inc or not ev:
        raise RuntimeError("No incident recorded for this run")
    rec = diagnose(ev)
    with get_engine().begin() as c:
        lid = c.execute(text("""INSERT INTO governance.llm_interactions (run_id, incident_id, mode, provider, model,
                prompt_sha256, sanitized_input, injection_flags, raw_output, parsed_output, validation_status,
                validation_errors, latency_ms, input_tokens, output_tokens, attempts)
                VALUES (:r, :i, :mode, :prov, :model, :sha, CAST(:inp AS JSONB), CAST(:flags AS JSONB), :raw,
                        CAST(:parsed AS JSONB), :vs, CAST(:ve AS JSONB), :lat, :it, :ot, :att)
                RETURNING interaction_id"""),
            {"r": run_id, "i": inc["incident_id"], "mode": rec["mode"], "prov": rec["provider"], "model": rec["model"],
             "sha": rec["prompt_sha256"], "inp": json.dumps({"message": rec["sanitized_input"]}),
             "flags": json.dumps(rec["injection_flags"]), "raw": rec["raw_output"],
             "parsed": json.dumps(rec["parsed_output"]), "vs": rec["validation_status"],
             "ve": json.dumps(rec["validation_errors"]), "lat": rec["latency_ms"], "it": rec.get("input_tokens"),
             "ot": rec.get("output_tokens"), "att": rec["attempts"]}).scalar()
        c.execute(text("UPDATE monitoring.incidents SET llm_interaction_id = :l, status = 'IN_REVIEW' "
                       "WHERE incident_id = :i"), {"l": lid, "i": inc["incident_id"]})
        c.execute(text("""INSERT INTO monitoring.metrics (run_id, task_id, metric_name, metric_value, unit, labels)
                          VALUES (:r, 'llm_diagnosis', 'llm_duration_seconds', :v, 's', CAST(:l AS JSONB))"""),
                  {"r": run_id, "v": rec["latency_ms"] / 1000, "l": json.dumps({"mode": rec["mode"],
                                                                                "status": rec["validation_status"]})})
    out = {"interaction_id": lid, **{k: rec[k] for k in ("mode", "provider", "model", "validation_status",
                                                         "validation_errors", "injection_flags", "latency_ms",
                                                         "attempts")},
           "diagnosis": rec["parsed_output"]}
    save_json(run_id, "llm_diagnosis", out)
    return out


def request_human_review(run_id: str) -> dict:
    """Membuat item antrean review manusia di governance.human_review untuk run ini.

    Selalu membuat item INCIDENT dan LLM_DIAGNOSIS; ditambah QUARANTINE_BATCH bila quality gate FAIL.
    Returns: jumlah item yang dibuat.
    """
    inc = load_json(run_id, "incident") or {}
    diag = load_json(run_id, "llm_diagnosis") or {}
    items = [("INCIDENT", str(inc.get("incident_id")), inc.get("title", "")),
             ("LLM_DIAGNOSIS", str(diag.get("interaction_id")),
              f"Review AI diagnosis ({diag.get('mode')}); hypotheses are not facts")]
    if (load_json(run_id, "gate") or {}).get("decision") == "FAIL":
        items.append(("QUARANTINE_BATCH", run_id, "Decide: fix upstream & rerun, or release with documented waiver"))
    with get_engine().begin() as c:
        for t, ref, summary in items:
            c.execute(text("""INSERT INTO governance.human_review (item_type, item_ref, run_id, summary)
                              VALUES (:t, :ref, :r, :s)"""), {"t": t, "ref": ref, "r": run_id, "s": summary})
    return {"review_items": len(items)}


def notify(run_id: str) -> dict:
    """Local notification only (file + alert row). External channels are disabled by default.

    Menulis file JSON ke runtime/notifications/<run_id>.json (termasuk ringkasan AI) dan satu baris ke
    monitoring.alerts berisi severity dan judul insiden.
    """
    NOTIFY_DIR.mkdir(parents=True, exist_ok=True)
    inc = load_json(run_id, "incident") or {}
    diag = (load_json(run_id, "llm_diagnosis") or {}).get("diagnosis") or {}
    msg = {"timestamp": datetime.now(timezone.utc).isoformat(), "channel": "LOCAL_FILE", "run_id": run_id,
           "incident_id": inc.get("incident_id"), "severity": inc.get("severity"), "title": inc.get("title"),
           "ai_summary": diag.get("incident_summary"), "action": "Human review required (governance.human_review)"}
    path = NOTIFY_DIR / f"{run_id}.json"
    path.write_text(json.dumps(msg, indent=2))
    with get_engine().begin() as c:
        c.execute(text("INSERT INTO monitoring.alerts (run_id, alert_name, severity, message) VALUES (:r, 'incident_notification', :s, :m)"),
                  {"r": run_id, "s": inc.get("severity") or "HIGH", "m": sanitize_text(str(inc.get("title")), 500)})
    return {"notification_file": str(path.relative_to(PATHS.root))}
