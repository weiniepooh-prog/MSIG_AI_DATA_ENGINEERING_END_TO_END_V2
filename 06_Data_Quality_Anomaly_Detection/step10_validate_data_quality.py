"""step10_validate_data_quality.py — Great Expectations + custom rules, quarantine, gate decision, checklist.

Objective : Deterministic validation with severities INFO/WARNING/ERROR/CRITICAL, quarantine of bad records,
            blocking of critical failures, warnings allowed only under explicit policy (config data_quality).
Input     : staging.stg_* of --run-id (latest run if omitted)
Logic     : 1) msig_de.gx_suite.run_gx (batch-level expectations, GX Core 1.x)
            2) msig_de.quality.evaluate (row-level rules + quarantine + gate)
Output    : monitoring.dq_results, staging.quarantine, outputs/dq/dq_report_<run>.json + data_quality_checklist.md
Command   : python 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py [--run-id RUN_ID | --run-type FULL]
"""
from __future__ import annotations

import argparse
import json

from msig_de.config import CFG, PATHS
from msig_de.db import read_sql, scalar
from msig_de.pipeline import run_single_task
from msig_de.quality import active_rules

ap = argparse.ArgumentParser()
ap.add_argument("--run-id")
ap.add_argument("--run-type", choices=["FULL", "INCREMENTAL"], help="use the latest run of this type (e.g. FULL)")
a = ap.parse_args()
if a.run_id:
    run_id = a.run_id
elif a.run_type:
    run_id = scalar("SELECT run_id FROM monitoring.pipeline_runs WHERE run_type = :t ORDER BY started_at DESC LIMIT 1",
                    {"t": a.run_type})
else:
    run_id = scalar("SELECT run_id FROM monitoring.pipeline_runs ORDER BY started_at DESC LIMIT 1")
gx = run_single_task("great_expectations", run_id)
gate = run_single_task("quality_gate", run_id)
res = read_sql("SELECT rule_engine, table_name, rule_id, severity, evaluated_rows, failed_rows, failure_rate, passed "
               "FROM monitoring.dq_results WHERE run_id = :r ORDER BY rule_engine, table_name, rule_id", {"r": run_id})
out = PATHS.dq / "outputs" / "dq"
out.mkdir(parents=True, exist_ok=True)
(out / f"dq_report_{run_id}.json").write_text(json.dumps({"run_id": run_id, "gx": gx, "gate": gate,
                                                          "results": res.to_dict("records")}, indent=2, default=str))
lines = ["# Data Quality Checklist (generated)", "", f"Run: `{run_id}` — gate decision: **{gate['decision']}**", "",
         f"Policy: block_on={CFG['data_quality']['block_on']}, allow_warnings={CFG['data_quality']['allow_warnings']}, "
         f"ERROR escalates to CRITICAL above {CFG['data_quality']['max_error_rate_before_critical']:.0%} failure rate", "",
         "| Rule | Table | Base severity | Action | Description | Failed rows | Result |", "|---|---|---|---|---|---|---|"]
fr = res.set_index("rule_id")
for r in active_rules():
    row = fr.loc[r.rule_id] if r.rule_id in fr.index else None
    failed = int(row["failed_rows"]) if row is not None else "-"
    ok = "✅ pass" if row is not None and bool(row["passed"]) else ("❌ fail" if row is not None else "n/a (no rows)")
    lines.append(f"| {r.rule_id} | {r.table} | {r.severity} | {r.action} | {r.description} | {failed} | {ok} |")
lines += ["", "## Great Expectations (batch-level)", "", "| Expectation | Table | Severity | Failed rows | Result |",
          "|---|---|---|---|---|"]
for _, r in res[res.rule_engine == "GX"].iterrows():
    lines.append(f"| {r.rule_id} | {r.table_name} | {r.severity} | {r.failed_rows} | {'✅' if r.passed else '❌'} |")
(out / "data_quality_checklist.md").write_text("\n".join(lines))
print(json.dumps({"run_id": run_id, "gate": gate["decision"], "critical": gate["critical_rules"],
                  "quarantined": gate["quarantined_records"], "checklist": "outputs/dq/data_quality_checklist.md"}, indent=2))
