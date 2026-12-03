"""Create the read-only LOGIN role used by Grafana's PostgreSQL datasource (password from .env, never printed).

msig_grafana_reader is a member of msig_monitoring_viewer → SELECT on monitoring.* only.
Command: python 13_Infrastructure/native/create_readonly_logins.py
"""
from sqlalchemy import text

from msig_de.config import env
from msig_de.db import get_engine

pw = env("GRAFANA_PG_PASSWORD", required=True)
with get_engine().begin() as c:
    exists = c.execute(text("SELECT 1 FROM pg_roles WHERE rolname = 'msig_grafana_reader'")).scalar()
    verb = "ALTER" if exists else "CREATE"
    # password passed as a literal is unavoidable for CREATE ROLE; quote_literal prevents injection
    lit = c.execute(text("SELECT quote_literal(:p)"), {"p": pw}).scalar()
    c.exec_driver_sql(f"{verb} ROLE msig_grafana_reader LOGIN PASSWORD {lit} CONNECTION LIMIT 5")
    c.exec_driver_sql("GRANT msig_monitoring_viewer TO msig_grafana_reader")
print("msig_grafana_reader ready (member of msig_monitoring_viewer)")
