"""Persistent Prometheus exporter for pipeline telemetry (M4).

Why an exporter? Pipeline tasks are short-lived processes; Prometheus *pulls* metrics, so a terminated
script cannot be scraped. Tasks persist run history in PostgreSQL (monitoring.*); this long-running
process converts the latest state into Prometheus metrics on every scrape.
Cardinality rule: labels are bounded enums only (pipeline, task, table, severity, detector, mode,
status). NEVER claim/customer/policy IDs or raw values — those belong in PostgreSQL, not Prometheus.
Runs under the least-privilege role msig_monitoring_viewer.

Command: python -m msig_de.exporter            (serves http://localhost:9108/metrics)
"""
from __future__ import annotations

import time

from prometheus_client import start_http_server
from prometheus_client.core import REGISTRY, CounterMetricFamily, GaugeMetricFamily
from sqlalchemy import text

from .config import CFG, env
from .db import role_session
from .logging_utils import get_logger, log_event

log = get_logger("exporter")


def _g(name, doc, labels=()):
    """Buat GaugeMetricFamily dengan prefix "msig_" pada nama metrik dan daftar label yang diberikan."""
    return GaugeMetricFamily(f"msig_{name}", doc, labels=list(labels))


class PipelineCollector:
    """Custom collector Prometheus: setiap scrape membaca state terbaru dari PostgreSQL (schema monitoring/governance).

    Didaftarkan ke REGISTRY di main(); prometheus_client memanggil collect() pada setiap request /metrics.
    """

    def __init__(self):
        """Inisialisasi penghitung scrape error (in-memory, kembali ke 0 saat exporter restart)."""
        self.scrape_errors = 0

    def collect(self):
        """Yield semua metric family untuk satu scrape, ditambah metrik kesehatan exporter itu sendiri.

        Query DB dijalankan dengan role read-only msig_monitoring_viewer. Bila DB gagal, error dicatat ke log,
        msig_exporter_db_up = 0 dan scrape_errors bertambah, tetapi exporter tetap melayani (tidak crash).
        Selalu yield: exporter_db_up, exporter_scrape_errors (counter), exporter_scrape_duration_seconds.
        """
        t0 = time.time()
        up = _g("exporter_db_up", "1 if the monitoring database could be queried")
        try:
            with role_session("msig_monitoring_viewer") as c:
                yield from self._collect(c)
            up.add_metric([], 1)
        except Exception as exc:  # noqa: BLE001 — exporter must keep serving even when DB is down
            self.scrape_errors += 1
            up.add_metric([], 0)
            log_event(log, f"scrape failed: {exc}", level="ERROR", stage="exporter", status="ERROR")
        yield up
        err = CounterMetricFamily("msig_exporter_scrape_errors", "Scrape errors since exporter start")
        err.add_metric([], self.scrape_errors)
        yield err
        d = _g("exporter_scrape_duration_seconds", "Time spent collecting metrics")
        d.add_metric([], time.time() - t0)
        yield d

    def _collect(self, c):
        """Query tabel monitoring.* dan governance.human_review lalu yield metric family per area.

        Area: pipeline runs & SLA durasi, quality gate, task (durasi/failure/retry), metrik volume & kualitas,
        DQ/karantina/rekonsiliasi, watermark, batch metrics & anomaly, risk enrichment, LLM, incident,
        human review, alert. Label hanya enum terbatas (lihat aturan cardinality di docstring modul).
        `c` = koneksi DB yang sudah terbuka dari collect().
        """
        q = lambda sql: c.execute(text(sql)).fetchall()  # noqa: E731
        sla_dur = CFG["pipeline"]["duration_sla_seconds"]
        # ---- pipeline overview
        runs = CounterMetricFamily("msig_pipeline_runs", "Pipeline runs by final status", labels=["pipeline", "status"])
        for p, s, n in q("SELECT pipeline_name, status, count(*) FROM monitoring.pipeline_runs GROUP BY 1, 2"):
            runs.add_metric([p, s], n)
        yield runs
        last = _g("pipeline_last_run_success", "1 if the latest finished run succeeded, 0 if failed/blocked", ["pipeline"])
        dur = _g("pipeline_last_run_duration_seconds", "Duration of the latest finished run", ["pipeline"])
        last_ok = _g("pipeline_last_success_timestamp_seconds", "Unix time of the latest successful run", ["pipeline"])
        sla = _g("pipeline_duration_sla_violation", "1 if the latest run exceeded the duration SLA", ["pipeline"])
        for p, s, dsec in q("""SELECT DISTINCT ON (pipeline_name) pipeline_name, status, duration_seconds
                               FROM monitoring.pipeline_runs WHERE status <> 'RUNNING'
                               ORDER BY pipeline_name, started_at DESC"""):
            last.add_metric([p], 1 if s == "SUCCESS" else 0)
            dur.add_metric([p], float(dsec or 0))
            sla.add_metric([p], 1 if float(dsec or 0) > sla_dur else 0)
        for p, ts in q("SELECT pipeline_name, EXTRACT(EPOCH FROM max(ended_at)) FROM monitoring.pipeline_runs "
                       "WHERE status = 'SUCCESS' GROUP BY 1"):
            last_ok.add_metric([p], float(ts or 0))
        running = _g("pipeline_running_runs", "Runs currently RUNNING")
        running.add_metric([], q("SELECT count(*) FROM monitoring.pipeline_runs WHERE status = 'RUNNING'")[0][0])
        yield from (last, dur, last_ok, sla, running)
        gate = _g("quality_gate_last_decision", "Latest gate decision (1 = this decision)", ["decision"])
        row = q("SELECT gate_decision FROM monitoring.pipeline_runs WHERE gate_decision IS NOT NULL ORDER BY started_at DESC LIMIT 1")
        for dname in ("PASS", "PASS_WITH_WARNINGS", "FAIL"):
            gate.add_metric([dname], 1 if row and row[0][0] == dname else 0)
        yield gate
        # ---- tasks
        tdur = _g("task_last_duration_seconds", "Duration of the latest successful attempt per task", ["task"])
        for t, d in q("""SELECT DISTINCT ON (task_id) task_id, duration_seconds FROM monitoring.task_runs
                         WHERE status = 'SUCCESS' ORDER BY task_id, started_at DESC"""):
            tdur.add_metric([t], float(d or 0))
        tfail = CounterMetricFamily("msig_task_failures", "Failed task attempts", labels=["task"])
        tretry = CounterMetricFamily("msig_task_retries", "Retried task attempts", labels=["task"])
        for t, f, r in q("""SELECT task_id, count(*) FILTER (WHERE status = 'FAILED'), count(*) FILTER (WHERE status = 'RETRY')
                            FROM monitoring.task_runs GROUP BY 1"""):
            tfail.add_metric([t], f)
            tretry.add_metric([t], r)
        yield from (tdur, tfail, tretry)
        # ---- latest-run volume & quality metrics recorded by the pipeline
        lastm = _g("run_metric", "Latest value of pipeline-recorded metrics", ["metric"])
        for name, v in q("""SELECT DISTINCT ON (metric_name) metric_name, metric_value FROM monitoring.metrics
                            WHERE metric_name IN ('rows_extracted_total','rows_published_total','rows_quarantined_total',
                                                  'duplicates_removed_total','quality_score','watermark_lag_hours')
                            ORDER BY metric_name, recorded_at DESC"""):
            lastm.add_metric([name], float(v or 0))
        yield lastm
        comp = _g("table_completeness_ratio", "Latest profiled completeness per table", ["table"])
        for t, v in q("""SELECT DISTINCT ON (labels->>'table') labels->>'table', metric_value FROM monitoring.metrics
                         WHERE metric_name = 'completeness_ratio' ORDER BY labels->>'table', recorded_at DESC"""):
            comp.add_metric([t], float(v))
        yield comp
        dq = _g("dq_failed_rows_last_run", "Failed rows per table and severity in the latest run", ["table", "severity", "engine"])
        for t, s, e, n in q("""SELECT table_name, severity, rule_engine, sum(failed_rows) FROM monitoring.dq_results
                               WHERE run_id = (SELECT run_id FROM monitoring.dq_results ORDER BY evaluated_at DESC LIMIT 1)
                               GROUP BY 1, 2, 3"""):
            dq.add_metric([t, s, e], float(n or 0))
        yield dq
        quar = _g("quarantine_records", "Quarantined records by table and review status", ["table", "review_status"])
        for t, s, n in q("SELECT table_name, review_status, records FROM monitoring.v_quarantine_counts"):
            quar.add_metric([t, s], n)
        yield quar
        rec = _g("reconciliation_last_status", "1 = PASS, 0 = FAIL for the latest reconciliation per table", ["table"])
        for t, s in q("""SELECT DISTINCT ON (table_name) table_name, status FROM monitoring.reconciliation
                         ORDER BY table_name, checked_at DESC"""):
            rec.add_metric([t], 1 if s == "PASS" else 0)
        yield rec
        # ---- freshness / watermarks
        wm = _g("watermark_age_seconds", "Seconds since the watermark was last committed", ["table"])
        for t, age in q("SELECT table_name, EXTRACT(EPOCH FROM now() - committed_at) FROM monitoring.watermarks"):
            wm.add_metric([t], float(age or 0))
        yield wm
        lag = _g("watermark_source_lag_seconds", "Source max(updated_at) minus committed watermark (latest run)", ["table"])
        for t, v in q("""SELECT DISTINCT ON (labels->>'table') labels->>'table', metric_value FROM monitoring.metrics
                         WHERE metric_name = 'watermark_source_lag_seconds' ORDER BY labels->>'table', recorded_at DESC"""):
            lag.add_metric([t], float(v))
        yield lag
        # ---- batch volume & anomalies (latest batch only => bounded cardinality)
        bm = q("""SELECT claim_count, mean_claimed_amount, median_claimed_amount, duplicate_rate, invalid_rate,
                         missing_rate, late_arrival_rate, EXTRACT(EPOCH FROM batch_date::timestamp)
                  FROM monitoring.batch_metrics ORDER BY batch_date DESC LIMIT 1""")
        b = _g("batch_metric", "Metrics of the latest claim batch (arrival day)", ["metric"])
        if bm:
            names = ["claim_count", "mean_claimed_amount", "median_claimed_amount", "duplicate_rate", "invalid_rate",
                     "missing_rate", "late_arrival_rate", "batch_date_epoch"]
            for n, v in zip(names, bm[0]):
                b.add_metric([n], float(v or 0))
        yield b
        an = _g("anomaly_latest_score", "Anomaly score of the latest scored batch", ["detector"])
        af = _g("anomaly_latest_flag", "1 if the latest scored batch is anomalous", ["detector"])
        for d, s, f in q("""SELECT DISTINCT ON (detector) detector, anomaly_score, is_anomaly FROM monitoring.anomaly_results
                            ORDER BY detector, batch_date DESC, detected_at DESC"""):
            an.add_metric([d], float(s or 0))
            af.add_metric([d], 1 if f else 0)
        yield from (an, af)
        pend = _g("anomalies_pending_review", "Anomalies awaiting human review", ["detector"])
        for d, n in q("SELECT detector, count(*) FROM monitoring.anomaly_results WHERE review_status = 'PENDING_REVIEW' GROUP BY 1"):
            pend.add_metric([d], n)
        yield pend
        # ---- AI enrichment / LLM / incidents
        risk = _g("risk_category_claims_last_run", "Claims per risk category in the latest enrichment", ["category"])
        for cat, v in q("""SELECT DISTINCT ON (labels->>'category') labels->>'category', metric_value FROM monitoring.metrics
                           WHERE metric_name = 'risk_category_count' ORDER BY labels->>'category', recorded_at DESC"""):
            risk.add_metric([cat], float(v))
        yield risk
        inf = _g("inference_last_duration_seconds", "Duration of the latest AI inference tasks", ["task"])
        for t, d in q("""SELECT DISTINCT ON (task_id) task_id, duration_seconds FROM monitoring.task_runs
                         WHERE task_id IN ('anomaly_inference','claim_risk_classification','llm_diagnosis')
                           AND status = 'SUCCESS' ORDER BY task_id, started_at DESC"""):
            inf.add_metric([t], float(d or 0))
        yield inf
        llm = CounterMetricFamily("msig_llm_requests", "LLM diagnosis requests", labels=["mode", "status"])
        llm_d = _g("llm_last_duration_seconds", "Latency of the latest LLM diagnosis", ["mode"])
        for m, s, n in q("""SELECT labels->>'mode', labels->>'status', count(*) FROM monitoring.metrics
                            WHERE metric_name = 'llm_duration_seconds' GROUP BY 1, 2"""):
            llm.add_metric([m or "unknown", s or "unknown"], n)
        for m, v in q("""SELECT DISTINCT ON (labels->>'mode') labels->>'mode', metric_value FROM monitoring.metrics
                         WHERE metric_name = 'llm_duration_seconds' ORDER BY labels->>'mode', recorded_at DESC"""):
            llm_d.add_metric([m or "unknown"], float(v))
        yield from (llm, llm_d)
        inc = _g("incidents", "Incidents by status and severity", ["status", "severity"])
        for s, sev, n in q("SELECT status, severity, count(*) FROM monitoring.incidents GROUP BY 1, 2"):
            inc.add_metric([s, sev], n)
        yield inc
        hr = _g("human_reviews", "Human review items by status and type", ["status", "item_type"])
        for s, t, n in q("SELECT status, item_type, count(*) FROM governance.human_review GROUP BY 1, 2"):
            hr.add_metric([s, t], n)
        yield hr
        al = _g("alerts_firing", "Application alerts currently FIRING", ["alert", "severity"])
        for a, s, n in q("SELECT alert_name, severity, count(*) FROM monitoring.alerts WHERE status = 'FIRING' GROUP BY 1, 2"):
            al.add_metric([a, s], n)
        yield al


def main() -> None:
    """Jalankan exporter: daftarkan PipelineCollector dan layani HTTP /metrics di 127.0.0.1.

    Port dari env EXPORTER_PORT (default config observability.exporter_port). Proses berjalan terus;
    loop sleep hanya menjaga main thread tetap hidup, server HTTP berjalan di thread terpisah.
    """
    port = int(env("EXPORTER_PORT", str(CFG["observability"]["exporter_port"])))
    REGISTRY.register(PipelineCollector())
    start_http_server(port, addr="127.0.0.1")
    log_event(log, f"Exporter listening on 127.0.0.1:{port}/metrics", stage="exporter", status="RUNNING")
    while True:
        time.sleep(3600)


if __name__ == "__main__":
    main()
