#!/usr/bin/env bash
# Runs once on first container start (after 01..07 SQL). Creates the read-only Grafana/Airflow-connection login.
set -euo pipefail
psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d msig_ai_de \
  -v grafana_user="$GRAFANA_PG_USER" -v grafana_pw="$GRAFANA_PG_PASSWORD" <<'SQL'
SELECT format('CREATE ROLE %I LOGIN PASSWORD %L CONNECTION LIMIT 5', :'grafana_user', :'grafana_pw')
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = :'grafana_user') \gexec
SELECT format('GRANT msig_monitoring_viewer TO %I', :'grafana_user') \gexec
SQL
