"""step06c_benchmark_sql.py — Measured SQL optimization benchmark (baseline vs optimized).

Objective : Demonstrate optimization techniques with MEASURED evidence only: indexing, non-sargable
            filters, unnecessary columns/joins, repeated computation, pre-aggregation.
Context   : Module M2. Runs ONLY on the authorized benchmark database (msig_ai_de_bench, v1/large ≈1.3m rows).
Input     : source.* in msig_ai_de_bench (load: step03_load_source_data.py --version v1 --size large --db bench)
Config    : --runs N (timed warm runs per query, default 5), --only CASE_ID
Logic     : per case: setup (e.g. CREATE INDEX + ANALYZE) → 1 warm-up + N timed runs per query →
            EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) once per query → result hash (logical equivalence) →
            teardown (drop helper objects; re-runnable). EXPLAIN ANALYZE executes the query, so it is used
            only on these authorized, read-only test queries.
Output    : 15_Execution_Evidence/05_sql/benchmark_results.json, benchmark_results.md, plans/*.json
Logging   : structured JSON log → runtime/logs/step06c.jsonl
Errors    : non-equivalent results are reported as FAIL (an optimization that changes the answer is a bug).
Command   : .venv/bin/python 05_AI_Assisted_SQL/step06c_benchmark_sql.py --runs 5
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import statistics
import time
from decimal import Decimal

from msig_de.config import CFG, PATHS
from msig_de.db import get_engine
from msig_de.logging_utils import get_logger, log_event

log = get_logger("step06c")
EVID = PATHS.evidence / "05_sql"
BENCH_DB = CFG["database"]["benchmark_db_name"]
POLICY_SAMPLE = "SELECT array_agg(policy_id) FROM (SELECT policy_id FROM source.policies ORDER BY policy_id LIMIT 25) s"

CASES = [
    {"id": "B1_indexing", "title": "Index for selective lookup (claims of 25 policies)",
     "setup_baseline": ["DROP INDEX IF EXISTS source.ix_bench_claims_policy"],
     "setup_optimized": ["CREATE INDEX IF NOT EXISTS ix_bench_claims_policy ON source.claims (policy_id)",
                         "ANALYZE source.claims"],
     "baseline": "SELECT claim_id, claim_status, claimed_amount FROM source.claims "
                 "WHERE policy_id = ANY(({p})) ORDER BY claim_id",
     "optimized": "SELECT claim_id, claim_status, claimed_amount FROM source.claims "
                  "WHERE policy_id = ANY(({p})) ORDER BY claim_id",
     "teardown": [], "note": "Same SQL; the difference is the B-tree index on the filter column."},
    {"id": "B2_non_sargable", "title": "Non-sargable date filter vs range predicate",
     "setup_baseline": ["CREATE INDEX IF NOT EXISTS ix_bench_claims_subdate ON source.claims (submission_date)",
                        "ANALYZE source.claims"],
     "setup_optimized": [],
     "baseline": "SELECT count(*), sum(claimed_amount) FROM source.claims WHERE to_char(submission_date, 'YYYY-MM-DD') "
                 "BETWEEN '2026-03-02' AND '2026-03-04'",
     "optimized": "SELECT count(*), sum(claimed_amount) FROM source.claims "
                  "WHERE submission_date >= DATE '2026-03-02' AND submission_date < DATE '2026-03-05'",
     "teardown": ["DROP INDEX IF EXISTS source.ix_bench_claims_subdate"],
     "note": "A function on the column prevents index use; the range predicate can use the index."},
    {"id": "B3_unnecessary_joins_columns", "title": "Unnecessary joins and SELECT * vs minimal query",
     "setup_baseline": [], "setup_optimized": [],
     "baseline": "SELECT x.product_line, count(*), sum(x.claimed_amount) FROM ("
                 " SELECT c.*, p.*, cu.*, pr.product_line AS product_line, a.* FROM source.claims c"
                 " JOIN source.policies p ON p.policy_id = c.policy_id"
                 " JOIN source.customers cu ON cu.customer_id = p.customer_id"
                 " LEFT JOIN source.agents a ON a.agent_id = p.agent_id"
                 " JOIN source.products pr ON pr.product_code = p.product_code) x "
                 "GROUP BY x.product_line ORDER BY 1",
     "optimized": "SELECT pr.product_line, count(*), sum(c.claimed_amount) FROM source.claims c"
                  " JOIN source.policies p ON p.policy_id = c.policy_id"
                  " JOIN source.products pr ON pr.product_code = p.product_code"
                  " WHERE EXISTS (SELECT 1 FROM source.customers cu WHERE cu.customer_id = p.customer_id)"
                  " GROUP BY pr.product_line ORDER BY 1",
     "teardown": [],
     "note": "Finding: NO measurable gain. PostgreSQL already prunes unused subquery columns and removes the "
             "LEFT JOIN to agents (unique key, no columns used). Inner joins are kept for semantics. Lesson: measure; "
             "do not assume a rewrite is faster."},
    {"id": "B3b_select_star_to_client", "title": "SELECT * shipped to the client vs only needed columns",
     "setup_baseline": [], "setup_optimized": [],
     "baseline": "SELECT c.*, p.*, cu.* FROM source.claims c JOIN source.policies p ON p.policy_id = c.policy_id"
                 " JOIN source.customers cu ON cu.customer_id = p.customer_id"
                 " WHERE c.submission_date >= DATE '2026-01-01' ORDER BY c.claim_id",
     "optimized": "SELECT c.claim_id, c.claim_status, c.claimed_amount FROM source.claims c"
                  " JOIN source.policies p ON p.policy_id = c.policy_id"
                  " JOIN source.customers cu ON cu.customer_id = p.customer_id"
                  " WHERE c.submission_date >= DATE '2026-01-01' ORDER BY c.claim_id",
     "equivalence": "projection",
     "teardown": [],
     "note": "Wide rows cost transfer + deserialization (and over-expose PII). Equivalence checked on the projected "
             "columns (claim_id, claim_status, claimed_amount) of both results."},
    {"id": "B4_repeated_computation", "title": "Correlated subquery vs window function",
     "setup_baseline": ["CREATE INDEX IF NOT EXISTS ix_bench_claims_policy ON source.claims (policy_id)",
                        "ANALYZE source.claims"],
     "setup_optimized": [],
     "baseline": "SELECT c.claim_id, (SELECT count(*) FROM source.claims c2 WHERE c2.policy_id = c.policy_id) AS n,"
                 " (SELECT sum(claimed_amount) FROM source.claims c3 WHERE c3.policy_id = c.policy_id) AS total "
                 "FROM source.claims c WHERE c.submission_date >= DATE '2026-01-01' ORDER BY c.claim_id",
     "optimized": "SELECT claim_id, n, total FROM (SELECT claim_id, submission_date,"
                  " count(*) OVER (PARTITION BY policy_id) AS n, sum(claimed_amount) OVER (PARTITION BY policy_id) AS total"
                  " FROM source.claims) w WHERE submission_date >= DATE '2026-01-01' ORDER BY claim_id",
     "teardown": ["DROP INDEX IF EXISTS source.ix_bench_claims_policy"],
     "note": "Correlated subqueries re-scan per outer row (two per row here); a window computes each partition once."},
    {"id": "B5_pre_aggregation", "title": "On-the-fly aggregation vs pre-aggregated summary table",
     "setup_baseline": ["DROP TABLE IF EXISTS public.bench_payment_monthly"],
     "setup_optimized": ["CREATE TABLE public.bench_payment_monthly AS "
                         "SELECT date_trunc('month', pp.payment_date)::date AS month, pr.product_line,"
                         " count(*) AS payments, sum(pp.paid_amount) AS collected FROM source.premium_payments pp"
                         " JOIN source.policies p ON p.policy_id = pp.policy_id"
                         " JOIN source.products pr ON pr.product_code = p.product_code"
                         " WHERE pp.payment_status = 'SUCCESS' GROUP BY 1, 2", "ANALYZE public.bench_payment_monthly"],
     "baseline": "SELECT date_trunc('month', pp.payment_date)::date AS month, pr.product_line, count(*), sum(pp.paid_amount)"
                 " FROM source.premium_payments pp JOIN source.policies p ON p.policy_id = pp.policy_id"
                 " JOIN source.products pr ON pr.product_code = p.product_code"
                 " WHERE pp.payment_status = 'SUCCESS' GROUP BY 1, 2 ORDER BY 1, 2",
     "optimized": "SELECT month, product_line, payments, collected FROM public.bench_payment_monthly ORDER BY 1, 2",
     "teardown": ["DROP TABLE IF EXISTS public.bench_payment_monthly"],
     "note": "Pre-aggregation trades a one-off build cost (measured separately) and freshness for fast reads."},
]


def _norm(v):
    """Normalisasi satu nilai hasil query ke string (angka dibulatkan 2 desimal) agar hash stabil."""
    if isinstance(v, (Decimal, float)):
        return f"{float(v):.2f}"
    return str(v)


def result_hash(rows) -> str:
    """Hitung hash SHA-256 (16 karakter) dari seluruh baris hasil query.

    Dipakai untuk membuktikan query baseline dan optimized menghasilkan data yang sama (ekuivalen secara logis).
    """
    h = hashlib.sha256()
    for r in rows:
        h.update("|".join(_norm(v) for v in r).encode())
        h.update(b"\n")
    return h.hexdigest()[:16]


def timed(cur, sql: str, runs: int) -> tuple[list[float], list]:
    """Jalankan query sekali sebagai warm-up lalu `runs` kali sambil mengukur durasi (ms).

    Mengembalikan (daftar durasi, baris hasil warm-up); baris warm-up dipakai untuk cek ekuivalensi.
    """
    cur.execute(sql)
    rows = cur.fetchall()  # warm-up (also the equivalence result)
    times = []
    for _ in range(runs):
        t0 = time.perf_counter()
        cur.execute(sql)
        cur.fetchall()
        times.append((time.perf_counter() - t0) * 1000)
    return times, rows


def explain(cur, sql: str) -> dict:
    """Jalankan EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) dan ringkas rencana eksekusinya.

    Catatan: ANALYZE benar-benar mengeksekusi query. Mengembalikan plan mentah plus ringkasan
    (waktu eksekusi/planning, node teratas, jenis node, apakah memakai index, blok buffer).
    """
    cur.execute(f"EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) {sql}")
    plan = cur.fetchone()[0][0]

    def nodes(n):
        """Generator rekursif yang menelusuri semua node di pohon plan (node itu sendiri lalu anak-anaknya)."""
        yield n
        for c in n.get("Plans", []):
            yield from nodes(c)
    all_nodes = list(nodes(plan["Plan"]))
    return {"plan": plan, "execution_ms": plan["Execution Time"], "planning_ms": plan["Planning Time"],
            "top_node": plan["Plan"]["Node Type"],
            "node_types": sorted({n["Node Type"] for n in all_nodes}),
            "uses_index": any("Index" in n["Node Type"] for n in all_nodes),
            "shared_hit_blocks": plan["Plan"].get("Shared Hit Blocks"),
            "shared_read_blocks": plan["Plan"].get("Shared Read Blocks")}


def run_case(conn, case: dict, runs: int, plans_dir) -> dict:
    """Jalankan satu kasus benchmark: setup -> ukur baseline, setup -> ukur optimized, lalu teardown.

    Setup/teardown mengubah DB benchmark (CREATE/DROP INDEX/TABLE) dan di-commit. Plan JSON tiap varian
    disimpan ke `plans_dir`. Status PASS hanya bila hasil kedua varian ekuivalen (hash dan jumlah baris sama).
    """
    cur = conn.cursor()
    cur.execute(POLICY_SAMPLE)
    pol = cur.fetchone()[0]
    p = "ARRAY[" + ",".join(str(i) for i in pol) + "]::int[]"
    res = {"id": case["id"], "title": case["title"], "note": case["note"]}
    for variant in ("baseline", "optimized"):
        build_ms = None
        t0 = time.perf_counter()
        for stmt in case[f"setup_{variant}"]:
            cur.execute(stmt)
        conn.commit()
        if case[f"setup_{variant}"]:
            build_ms = round((time.perf_counter() - t0) * 1000, 1)
        sql = case[variant].replace("{p}", p)
        times, rows = timed(cur, sql, runs)
        if case.get("equivalence") == "projection":
            names = [d[0] for d in cur.description]
            idx = [names.index(c) for c in ("claim_id", "claim_status", "claimed_amount")]
            rows = [tuple(r[i] for i in idx) for r in rows]
        ex = explain(cur, sql)
        conn.commit()
        (plans_dir / f"{case['id']}_{variant}.json").write_text(json.dumps(ex["plan"], indent=1))
        res[variant] = {"median_ms": round(statistics.median(times), 2), "min_ms": round(min(times), 2),
                        "max_ms": round(max(times), 2), "runs": runs, "rows_returned": len(rows),
                        "result_hash": result_hash(rows), "setup_ms": build_ms,
                        **{k: v for k, v in ex.items() if k != "plan"}, "sql": sql if len(sql) < 900 else sql[:900] + "..."}
    for stmt in case["teardown"]:
        cur.execute(stmt)
    conn.commit()
    b, o = res["baseline"], res["optimized"]
    res["logically_equivalent"] = b["result_hash"] == o["result_hash"] and b["rows_returned"] == o["rows_returned"]
    res["speedup_x"] = round(b["median_ms"] / o["median_ms"], 2) if o["median_ms"] else None
    res["status"] = "PASS" if res["logically_equivalent"] else "FAIL_NOT_EQUIVALENT"
    return res


def to_markdown(results: list[dict], env: dict) -> str:
    """Render hasil benchmark menjadi tabel Markdown beserta catatan tiap kasus dan info lingkungan."""
    lines = ["# SQL optimization benchmark (measured)", "",
             f"Database: benchmark DB (synthetic v1/large). Rows: {env['row_counts']}. Runs per query: {env['runs']} "
             f"(median of warm runs). Host: {env['machine']}. PostgreSQL {env['server_version']}.", "",
             "| Case | Baseline median ms | Optimized median ms | Speed-up | Rows | Equivalent | Baseline plan | Optimized plan |",
             "|---|---|---|---|---|---|---|---|"]
    for r in results:
        b, o = r["baseline"], r["optimized"]
        lines.append(f"| {r['id']} | {b['median_ms']} | {o['median_ms']} | {r['speedup_x']}x | {o['rows_returned']} | "
                     f"{r['logically_equivalent']} | {b['top_node']}{' +idx' if b['uses_index'] else ''} | "
                     f"{o['top_node']}{' +idx' if o['uses_index'] else ''} |")
    lines += ["", "Notes:"] + [f"- **{r['id']}** {r['note']}" +
                               (f" One-off build cost: {r['optimized']['setup_ms']} ms." if r["id"].startswith("B5") else "")
                               for r in results]
    lines += ["", "Timings are specific to this machine and dataset size; they illustrate relative effects only."]
    return "\n".join(lines) + "\n"


def main() -> None:
    """Entry point CLI: jalankan semua kasus (atau satu via --only) di DB benchmark dan tulis evidence.

    Gagal (SystemExit) bila DB benchmark belum dimuat dataset v1/large (< 100.000 klaim).
    Output: benchmark_results.json, benchmark_results.md, dan folder plans/ di evidence 05_sql.
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=5)
    ap.add_argument("--only")
    a = ap.parse_args()
    plans_dir = EVID / "plans"
    plans_dir.mkdir(parents=True, exist_ok=True)
    conn = get_engine(BENCH_DB).raw_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT count(*) FROM source.claims")
        n_claims = cur.fetchone()[0]
        if n_claims < 100000:
            raise SystemExit("Benchmark DB not loaded with v1/large. Run step03_load_source_data.py --size large --db bench")
        cur.execute("SELECT (SELECT count(*) FROM source.claims), (SELECT count(*) FROM source.premium_payments), "
                    "(SELECT count(*) FROM source.policies), (SELECT count(*) FROM source.customers), "
                    "current_setting('server_version')")
        c, pp, po, cu, ver = cur.fetchone()
        conn.commit()
        env = {"row_counts": {"claims": c, "premium_payments": pp, "policies": po, "customers": cu},
               "server_version": ver, "runs": a.runs, "machine": f"{platform.system()} {platform.machine()}"}
        results = [run_case(conn, case, a.runs, plans_dir) for case in CASES if not a.only or case["id"] == a.only]
    finally:
        conn.close()
    EVID.mkdir(parents=True, exist_ok=True)
    (EVID / "benchmark_results.json").write_text(json.dumps({"environment": env, "results": results}, indent=2, default=str))
    md = to_markdown(results, env)
    (EVID / "benchmark_results.md").write_text(md)
    log_event(log, "Benchmark finished", stage="benchmark", status="SUCCESS",
              data={r["id"]: {"speedup_x": r["speedup_x"], "equivalent": r["logically_equivalent"]} for r in results})
    print(md)


if __name__ == "__main__":
    main()
