"""Database connectivity helpers (SQLAlchemy 2.x + psycopg2).

Context : One authorized database with logically separated schemas
          (source, staging, warehouse, monitoring, governance).
Targets : DB_TARGET=LOCAL    -> local PostgreSQL fallback (default)
          DB_TARGET=SUPABASE -> dedicated Supabase training project (SUPABASE_DB_URL)
Security: Connection strings are built from env vars and are NEVER logged.
          `role_session()` uses SET ROLE so code runs with least-privilege
          permissions (schema separation alone is not a security boundary).
"""
from __future__ import annotations

import getpass
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path
from typing import Iterator

import pandas as pd
from sqlalchemy import URL, create_engine, text
from sqlalchemy.engine import Connection, Engine

from .config import CFG, env

ALLOWED_ROLES = {
    "msig_source_reader", "msig_staging_processor", "msig_publisher", "msig_analyst",
    "msig_monitoring_viewer", "msig_governance_reviewer", "msig_metadata_preparer",
}


def database_url(db_name: str | None = None) -> URL | str:
    target = (env("DB_TARGET", "LOCAL") or "LOCAL").upper()
    if target == "SUPABASE":
        url = env("SUPABASE_DB_URL")
        if not url:
            raise RuntimeError(
                "DB_TARGET=SUPABASE but SUPABASE_DB_URL is empty. Use Supabase Dashboard > Connect > "
                "Session pooler URI. REST keys (sb_publishable/sb_secret) are not Postgres credentials.")
        return url
    return URL.create(
        "postgresql+psycopg2",
        username=env("LOCAL_DB_USER") or getpass.getuser(),
        password=env("LOCAL_DB_PASSWORD") or None,
        host=env("LOCAL_DB_HOST", "localhost"),
        port=int(env("LOCAL_DB_PORT", "5432")),
        database=db_name or env("LOCAL_DB_NAME", "msig_ai_de"),
    )


def describe_target() -> str:
    """Safe, credential-free description of the current target."""
    target = (env("DB_TARGET", "LOCAL") or "LOCAL").upper()
    if target == "SUPABASE":
        return "SUPABASE (dedicated training project)"
    return f"LOCAL PostgreSQL db={env('LOCAL_DB_NAME', 'msig_ai_de')}"


@lru_cache(maxsize=8)
def get_engine(db_name: str | None = None) -> Engine:
    timeout = CFG["database"]["statement_timeout_ms"]
    return create_engine(
        database_url(db_name),
        pool_pre_ping=True,
        connect_args={"options": f"-c statement_timeout={timeout}", "application_name": "msig_de"},
        hide_parameters=True,  # never echo bound values (may contain PII) in errors
    )


@contextmanager
def role_session(role: str, db_name: str | None = None) -> Iterator[Connection]:
    """Open a transaction that runs under a least-privilege role via SET LOCAL ROLE."""
    if role not in ALLOWED_ROLES:
        raise ValueError(f"Role {role} is not an approved application role")
    with get_engine(db_name).begin() as conn:
        conn.execute(text(f"SET LOCAL ROLE {role}"))
        yield conn


def read_sql(sql: str, params: dict | None = None, conn: Connection | None = None) -> pd.DataFrame:
    if conn is not None:
        return pd.read_sql(text(sql), conn, params=params)
    with get_engine().connect() as c:
        return pd.read_sql(text(sql), c, params=params)


def execute(sql: str, params: dict | None = None) -> None:
    with get_engine().begin() as conn:
        conn.execute(text(sql), params or {})


def scalar(sql: str, params: dict | None = None):
    with get_engine().connect() as conn:
        return conn.execute(text(sql), params or {}).scalar()


def run_sql_file(path: Path, conn: Connection | None = None) -> None:
    """Execute a .sql file as one script (psycopg2 supports multi-statement strings)."""
    sql = Path(path).read_text(encoding="utf-8")

    def _run(c: Connection) -> None:
        # raw DBAPI cursor without parameters => '%' in LIKE patterns is not treated as a placeholder
        with c.connection.dbapi_connection.cursor() as cur:
            cur.execute(sql)

    if conn is not None:
        _run(conn)
        return
    with get_engine().begin() as c:
        _run(c)


def copy_dataframe(df: pd.DataFrame, table: str, conn: Connection, columns: list[str] | None = None) -> int:
    """Fast bulk load using PostgreSQL COPY (orders of magnitude faster than INSERTs)."""
    import io
    cols = columns or list(df.columns)
    buf = io.StringIO()
    df[cols].to_csv(buf, index=False, header=False, na_rep="\\N")
    buf.seek(0)
    raw = conn.connection.dbapi_connection
    with raw.cursor() as cur:
        col_sql = ", ".join(f'"{c}"' for c in cols)
        cur.copy_expert(f"COPY {table} ({col_sql}) FROM STDIN WITH (FORMAT csv, NULL '\\N')", buf)
    return len(df)
