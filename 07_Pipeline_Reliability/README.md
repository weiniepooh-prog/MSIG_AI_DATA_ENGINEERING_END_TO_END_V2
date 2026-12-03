# 07_Pipeline_Reliability (M4)

**Objective**: monitoring, alerting, incident prevention — dengan Prometheus & Grafana nyata.

| Komponen | Lokasi |
|---|---|
| Instrumentasi task, retry/backoff, timeout, alerts DB | `msig_de/runtime.py` |
| Exporter persisten `:9108` | `msig_de/exporter.py` |
| Prometheus config + 4 recording + 10 alert rules | `13_Infrastructure/prometheus/` |
| 5 Grafana dashboards (as-code) + provisioning | `13_Infrastructure/grafana/` |
| Verifikasi stack live | `step15_collect_pipeline_metrics.py` |

```bash
.venv/bin/python 13_Infrastructure/native/create_readonly_logins.py
bash 13_Infrastructure/native/observability.sh start
.venv/bin/python 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py
```
**Expected / evidence** (`15_Execution_Evidence/07_reliability/`): 31 metric family tanpa label high-cardinality, target UP, rules health OK, datasource OK, 48 panel memberi data; alert yang benar-benar firing: PipelineRunFailed, QualityGateFailed, AbnormalBatchVolume, OpenCriticalIncident. Screenshot: `15_Execution_Evidence/screenshots/grafana_*.png`, `prometheus_*.png`.
Kegagalan/recovery: skenario D (`11_End_To_End_Workshop`). Detail: [../16_Technical_Documentation/reliability_and_observability.md](../16_Technical_Documentation/reliability_and_observability.md), runbook: [../16_Technical_Documentation/runbook_incidents.md](../16_Technical_Documentation/runbook_incidents.md). Next: `08_AI_Integration`.
