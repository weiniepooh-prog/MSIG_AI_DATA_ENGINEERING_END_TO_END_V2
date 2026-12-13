# MSIG AI Data Engineering — End-to-End V2 (SYNTHETIC training project)
# Run `make help`. All targets run from the project root. Native mode (no Docker) is the executed path.
PY := .venv/bin/python
VERSION ?= v1
SIZE ?= medium

.PHONY: help setup data db load bootstrap full incremental profile dq train detect enrich diagnose validate-ai \
        governance retention scenarios obs-start obs-stop obs-status obs-verify dashboards airflow-init airflow-start \
        airflow-stop airflow-validate app test test-unit streaming clean-runtime data-large

help:          ## list targets
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-16s %s\n", $$1, $$2}'

setup:         ## create .venv and install pinned dependencies (Python 3.11)
	python3.11 -m venv .venv && $(PY) -m pip install -U pip && $(PY) -m pip install -r requirements.txt && $(PY) -m pip install -e .
	@test -f .env || (cp .env.example .env && echo "Created .env from .env.example — fill it locally")

data:          ## generate synthetic datasets v1/v2/v3 × small/medium (+ v1 large: make data-large)
	$(PY) 02_Synthetic_Data/step01_generate_synthetic_data.py --all
data-large:    ## generate v1 large dataset (~1.3M rows) for the benchmark DB
	$(PY) 02_Synthetic_Data/step01_generate_synthetic_data.py --version v1 --size large

db:            ## (re)create schemas, tables, roles, grants (+ benchmark DB) — DESTROYS project schemas
	$(PY) 03_Database_Setup/step02_create_database_schema.py --reset --bench
	$(PY) 13_Infrastructure/native/create_readonly_logins.py

load:          ## load VERSION/SIZE into the source schema
	$(PY) 03_Database_Setup/step03_load_source_data.py --version $(VERSION) --size $(SIZE)

full:          ## full load (19-task pipeline, FULL mode)
	$(PY) 04_Data_Engineering_Fundamentals/step04_full_load.py

train:         ## train + activate both ML models
	$(PY) 06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py --activate
	$(PY) 08_AI_Integration/step13_train_claim_risk_model.py --activate

bootstrap: data db load full train   ## everything needed before demos (core mode)

incremental:   ## simulate 1 business day, run incremental, then prove idempotency
	$(PY) 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --rerun

profile:       ## YData profiling reports (minimal + full for claims)
	$(PY) 06_Data_Quality_Anomaly_Detection/step08_profile_data.py --mode minimal
	$(PY) 06_Data_Quality_Anomaly_Detection/step08_profile_data.py --mode full --tables claims --sample 8000

dq:            ## Great Expectations + rules + checklist for the latest run
	$(PY) 06_Data_Quality_Anomaly_Detection/step10_validate_data_quality.py

detect:        ## anomaly inference over all batches
	$(PY) 06_Data_Quality_Anomaly_Detection/step12_detect_anomaly.py

enrich:        ## risk scoring of the latest run
	$(PY) 08_AI_Integration/step14_enrich_claim_data.py

diagnose:      ## LLM diagnosis of the latest failed/blocked run (LLM_MODE from .env)
	$(PY) 08_AI_Integration/step17_analyze_incident.py

validate-ai:   ## structured-output + injection validation cases
	$(PY) 08_AI_Integration/step18_validate_ai_output.py

governance:    ## allowed/denied role tests, masking, secrets & log hygiene (writes audit log)
	$(PY) 10_AI_Governance_Security/step19_execute_governance_checks.py

retention:     ## retention dry-run + verified pg_dump backup (add ARGS=--apply to purge)
	$(PY) 10_AI_Governance_Security/step19b_retention_and_backup.py $(ARGS)

scenarios:     ## end-to-end scenarios A–G + V3
	$(PY) 11_End_To_End_Workshop/step20_run_end_to_end.py

streaming:     ## local event-log streaming demo (Kafka substitute) + outbox relay
	$(PY) 04_Data_Engineering_Fundamentals/streaming/run_streaming_demo.py

dashboards:    ## regenerate Grafana dashboards JSON
	$(PY) 13_Infrastructure/grafana/build_dashboards.py

obs-start:     ## start exporter + Prometheus + Grafana (native, Homebrew binaries)
	bash 13_Infrastructure/native/observability.sh start
obs-stop:
	bash 13_Infrastructure/native/observability.sh stop
obs-status:
	bash 13_Infrastructure/native/observability.sh status
obs-verify:    ## verify scrape, rules, alerts, datasources, dashboards
	$(PY) 07_Pipeline_Reliability/step15_collect_pipeline_metrics.py

airflow-init:  ## create airflow_meta DB, migrate, admin user (+ macOS workarounds)
	bash 09_Airflow_Orchestration/airflow.sh init
airflow-start:
	bash 09_Airflow_Orchestration/airflow.sh start
airflow-stop:
	bash 09_Airflow_Orchestration/airflow.sh stop
airflow-validate: ## run the Airflow validation matrix (real DAG runs)
	$(PY) 09_Airflow_Orchestration/validate_airflow.py

app:           ## Streamlit demo UI on http://127.0.0.1:8501
	.venv/bin/streamlit run 12_Application/app.py --server.port 8501 --server.address 127.0.0.1

test-unit:     ## fast unit tests (no DB writes)
	$(PY) -m pytest 14_Testing/tests -q -m "not integration" -p no:cacheprovider
test:          ## full test suite (integration tests write synthetic data; LLM forced OFFLINE_MOCK)
	$(PY) -m pytest 14_Testing/tests -q -p no:cacheprovider

clean-runtime: ## remove runtime run folders/logs (keeps evidence)
	rm -rf 13_Infrastructure/runtime/runs 13_Infrastructure/runtime/logs
