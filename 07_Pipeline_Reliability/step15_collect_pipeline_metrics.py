"""step15_collect_pipeline_metrics.py — Verify the live observability stack and collect metric evidence (M4).

Objective : Prove that metrics are actually scraped, rules evaluated, alerts fire and dashboards render data:
            1) exporter /metrics reachable + metric families present (bounded labels)
            2) Prometheus targets UP, PromQL example queries, recording rules, alert states
            3) Grafana health, provisioned datasources (+ health checks) and the five dashboards; every
               Prometheus-backed panel query executed through Prometheus to confirm it returns data
Input     : running stack (bash 13_Infrastructure/native/observability.sh start)
Output    : 15_Execution_Evidence/07_reliability/observability_verification.json
Command   : python 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py
"""
from __future__ import annotations

import json
import sys

import requests

from msig_de.config import PATHS, env

PROM, GRAF, EXP = "http://127.0.0.1:9090", "http://127.0.0.1:3000", "http://127.0.0.1:9108/metrics"
PROMQL_EXAMPLES = {
    "last_run_success": 'msig_pipeline_last_run_success',
    "success_ratio": "msig:pipeline_runs:success_ratio",
    "runs_by_status": "sum by (status) (msig_pipeline_runs_total)",
    "task_failures_by_task": "sum by (task) (msig_task_failures_total)",
    "retries_total": "sum(msig_task_retries_total)",
    "latest_batch_claims": 'msig_batch_metric{metric="claim_count"}',
    "anomaly_flags": "msig_anomaly_latest_flag",
    "watermark_lag_s": "msig_watermark_source_lag_seconds",
    "quality_score": 'msig_run_metric{metric="quality_score"}',
    "risk_distribution": "msig_risk_category_claims_last_run",
    "llm_requests": "sum by (mode, status) (msig_llm_requests_total)",
    "open_incidents": 'sum(msig_incidents{status=~"OPEN|IN_REVIEW"})',
}


def q(expr):
    """Jalankan satu PromQL instant query ke Prometheus dan kembalikan daftar {labels, value}."""
    r = requests.get(f"{PROM}/api/v1/query", params={"query": expr}, timeout=10).json()
    return [{"labels": x["metric"], "value": x["value"][1]} for x in r.get("data", {}).get("result", [])]


def main() -> None:
    """Verifikasi stack observability yang sedang berjalan dan simpan buktinya.

    Memeriksa: metric families di exporter (dan label berkardinalitas tinggi), target Prometheus, contoh PromQL,
    recording/alert rules, alert aktif, health Grafana, datasource, dan tiap panel dashboard berbasis Prometheus.
    Menulis observability_verification.json; exit code 8 bila ada target DOWN atau rule tidak sehat.
    """
    ev = {}
    m = requests.get(EXP, timeout=10).text
    fams = sorted({ln.split(" ")[2] for ln in m.splitlines() if ln.startswith("# TYPE msig_")})
    ev["exporter"] = {"families": fams, "family_count": len(fams),
                      "high_cardinality_labels": [ln for ln in m.splitlines() if any(t in ln for t in ('"CLM-', '"CUS-', '"PER_'))]}
    tg = requests.get(f"{PROM}/api/v1/targets", timeout=10).json()["data"]["activeTargets"]
    ev["prometheus_targets"] = [{"job": t["labels"]["job"], "health": t["health"], "last_scrape": t["lastScrape"],
                                 "scrape_duration_s": t["lastScrapeDuration"]} for t in tg]
    ev["promql"] = {k: q(v) for k, v in PROMQL_EXAMPLES.items()}
    rules = requests.get(f"{PROM}/api/v1/rules", timeout=10).json()["data"]["groups"]
    ev["rules"] = [{"group": g["name"], "name": r["name"], "type": r["type"], "health": r["health"],
                    "state": r.get("state")} for g in rules for r in g["rules"]]
    ev["alerts"] = [{"alert": a["labels"]["alertname"], "state": a["state"], "severity": a["labels"].get("severity"),
                     "labels": {k: v for k, v in a["labels"].items() if k not in ("alertname", "severity")},
                     "active_since": a["activeAt"]} for a in requests.get(f"{PROM}/api/v1/alerts", timeout=10).json()["data"]["alerts"]]
    s = requests.Session()
    s.auth = ("admin", env("GRAFANA_ADMIN_PASSWORD", required=True))
    ev["grafana_health"] = s.get(f"{GRAF}/api/health", timeout=10).json()
    ds = s.get(f"{GRAF}/api/datasources", timeout=10).json()
    ev["grafana_datasources"] = []
    for d in ds:
        h = s.get(f"{GRAF}/api/datasources/uid/{d['uid']}/health", timeout=20)
        ev["grafana_datasources"].append({"name": d["name"], "type": d["type"], "health": h.json().get("status", h.status_code)})
    ev["dashboards"] = []
    for d in s.get(f"{GRAF}/api/search", params={"type": "dash-db"}, timeout=10).json():
        full = s.get(f"{GRAF}/api/dashboards/uid/{d['uid']}", timeout=10).json()["dashboard"]
        panels = []
        for p in full["panels"]:
            t = p["targets"][0]
            if p["datasource"]["uid"] == "prometheus":
                n = len(q(t["expr"]))
            else:
                n = None  # SQL panels verified through the Grafana datasource health + screenshots
            panels.append({"title": p["title"], "type": p["type"], "datasource": p["datasource"]["uid"], "series": n})
        ev["dashboards"].append({"uid": d["uid"], "title": d["title"], "panels": panels,
                                 "prometheus_panels_with_data": sum(1 for x in panels if x["series"]),
                                 "prometheus_panels": sum(1 for x in panels if x["datasource"] == "prometheus")})
    out = PATHS.evidence / "07_reliability"
    out.mkdir(parents=True, exist_ok=True)
    (out / "observability_verification.json").write_text(json.dumps(ev, indent=2))
    summary = {"exporter_families": len(fams), "targets_up": sum(t["health"] == "up" for t in ev["prometheus_targets"]),
               "rules_ok": sum(r["health"] == "ok" for r in ev["rules"]), "rules_total": len(ev["rules"]),
               "alerts": [(a["alert"], a["state"]) for a in ev["alerts"]],
               "datasources": [(d["name"], d["health"]) for d in ev["grafana_datasources"]],
               "dashboards": [(d["title"], f"{d['prometheus_panels_with_data']}/{d['prometheus_panels']} prom panels with data")
                              for d in ev["dashboards"]]}
    print(json.dumps(summary, indent=2))
    ok = summary["targets_up"] == len(ev["prometheus_targets"]) and summary["rules_ok"] == summary["rules_total"]
    sys.exit(0 if ok else 8)


if __name__ == "__main__":
    main()
