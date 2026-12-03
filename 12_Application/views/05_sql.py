"""Page 5 — SQL engineering: FIXED catalog of approved read-only queries, run as msig_analyst, with EXPLAIN."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import json  # noqa: E402
import re  # noqa: E402

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402
from sqlalchemy import text  # noqa: E402

from app_common import ROOT, page_header, read_json  # noqa: E402
from msig_de.db import role_session  # noqa: E402

page_header("SQL Engineering & Execution Plans", "Tidak ada input SQL bebas. Hanya katalog query yang sudah "
            "direview (05_AI_Assisted_SQL/sql/wrong_vs_correct), dieksekusi read-only sebagai msig_analyst.")
SQL_DIR = ROOT / "05_AI_Assisted_SQL" / "sql" / "wrong_vs_correct"
CATALOG = {p.stem: p for p in sorted(SQL_DIR.glob("*.sql"))} if SQL_DIR.exists() else {}
SAFE = re.compile(r"^\s*(--[^\n]*\n\s*)*(SELECT|WITH)\b", re.IGNORECASE)
FORBIDDEN = re.compile(r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|GRANT|TRUNCATE|CREATE|COPY)\b", re.IGNORECASE)

if not CATALOG:
    st.info("Katalog SQL belum tersedia (jalankan stage 05).")
else:
    name = st.selectbox("Query dari katalog", list(CATALOG))
    sql = CATALOG[name].read_text()
    st.code(sql, language="sql")
    body = re.sub(r"--[^\n]*", "", sql).strip().rstrip(";")
    # the only allowed preamble: one session time-zone setting (used by the date-filter teaching pair)
    tz_m = re.match(r"^SET LOCAL TIME ZONE '([A-Za-z_/]+)';\s*", body, re.IGNORECASE)
    tz = tz_m.group(1) if tz_m else None
    if tz_m:
        body = body[tz_m.end():]
    if not SAFE.match(body) or FORBIDDEN.search(body) or ";" in body:
        st.error("Query ditolak oleh guard read-only.")
    else:
        analyze = st.checkbox("EXPLAIN ANALYZE (eksekusi nyata, read-only)", value=False)
        if st.button("Run & explain"):
            try:
                with role_session("msig_analyst") as conn:
                    conn.execute(text("SET LOCAL statement_timeout = 15000"))
                    if tz:
                        conn.execute(text("SELECT set_config('TimeZone', :tz, true)"), {"tz": tz})
                    df = pd.read_sql(text(f"SELECT * FROM ({body}) q LIMIT 200"), conn)
                    plan = conn.execute(text(f"EXPLAIN ({'ANALYZE, ' if analyze else ''}FORMAT JSON) {body}")).scalar()
                st.dataframe(df, hide_index=True, width="stretch")
                p = plan[0] if isinstance(plan, list) else json.loads(plan)[0]
                top = p["Plan"]
                c = st.columns(4)
                c[0].metric("Top node", top["Node Type"])
                c[1].metric("Total cost", f"{top['Total Cost']:.0f}")
                c[2].metric("Plan rows", f"{top['Plan Rows']:,}")
                if analyze:
                    c[3].metric("Execution ms", f"{p.get('Execution Time', 0):.1f}")
                with st.expander("Plan JSON"):
                    st.json(p)
            except Exception as exc:  # noqa: BLE001 — permission denial is an expected teaching outcome
                msg = str(getattr(exc, "orig", exc)).splitlines()[0]
                st.error(f"Ditolak/gagal: {msg}")
                if "permission denied" in msg:
                    st.info("Ini hasil yang diharapkan untuk query yang mengekspos kolom PII: column-level "
                            "privilege msig_analyst menolaknya.")
st.subheader("Hasil benchmark terukur (bench DB, v1/large)")
bench = read_json("15_Execution_Evidence/05_sql/benchmark_results.json")
md = ROOT / "15_Execution_Evidence/05_sql/benchmark_results.md"
if md.exists():
    st.markdown(md.read_text()[:15000])
elif bench:
    st.json(bench)
else:
    st.info("Benchmark belum dijalankan.")
