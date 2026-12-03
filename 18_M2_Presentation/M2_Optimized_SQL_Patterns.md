# M2 — Optimized SQL Patterns

Official expected output of **M2 — AI-Assisted SQL Engineering** (MSIG Life × MAXY Academy).
All SQL comes from the training project `MSIG_AI_DATA_ENGINEERING_END_TO_END_V2` (synthetic data). Every pattern is backed by project evidence:

- **MEASURED** — timed by `05_AI_Assisted_SQL/step06c_benchmark_sql.py` on the synthetic v1/large benchmark DB (`msig_ai_de_bench`: claims 172,576 · premium payments 227,835 · policies 42,000 · customers 33,165), PostgreSQL 16.14 on Mac arm64, median of 5 warm runs after 1 warm-up, result hash compared. Source: `15_Execution_Evidence/05_sql/benchmark_results.md`, plans in `15_Execution_Evidence/05_sql/plans/`.
- **VALIDATED** — wrong vs correct pair executed by `05_AI_Assisted_SQL/step06b_validate_sql_pairs.py` as `msig_analyst` in one REPEATABLE READ READ ONLY snapshot and compared with an independent `reference_sql`. Source: `15_Execution_Evidence/05_sql/sql_pairs_validation.md`.

Timings are machine- and data-specific. Compare ratios, not absolute milliseconds. No pattern is universally faster: always measure on your own data and platform.

## Summary

| # | Pattern | Principle | Evidence | Result |
|---|---|---|---|---|
| 1 | Grain-aware joins (aggregate each fact, then join) | Correct | VALIDATED pair 02 | wrong query +552.79% |
| 2 | Sargable, half-open range filters with explicit time zone | Efficient + Correct | MEASURED B2 · VALIDATED pair 05 | 23.32 → 0.17 ms (137.18×); wrong date filter −7.75% |
| 3 | Index for selective lookups | Efficient | MEASURED B1 | 6.40 → 0.19 ms (33.68×) |
| 4 | Project only the columns you need | Efficient + Secure | MEASURED B3b, B3 | 376.02 → 41.21 ms (9.12×); B3 rewrite 1.03× (no gain) |
| 5 | Window function instead of correlated subqueries | Efficient | MEASURED B4 | 272.67 → 93.17 ms (2.93×) |
| 6 | Pre-aggregated summary for repeated reads | Efficient | MEASURED B5 | 31.63 → 0.16 ms (197.69×) + 32.4 ms build |
| 7 | NULL-safe predicates and arithmetic | Correct | VALIDATED pair 03 | wrong query −2.73% |
| 8 | Weighted aggregates at the base grain | Correct | VALIDATED pair 04 | wrong query +192.15% |
| 9 | DISTINCT only on business keys | Correct | VALIDATED pair 06 | wrong query −7.76% |
| 10 | Privacy-safe projection (masked views, pseudonymous IDs) | Secure | VALIDATED pair 07 | wrong query DENIED by column privileges |
| 11 | Keep the right rows: LEFT JOIN for "all parents" | Correct | VALIDATED pair 01 | wrong query −24.38% |

---

## 1. Grain-aware joins: aggregate each fact, then join

- **Engineering problem:** two fact tables share a key (`policy_key`) but each has many rows per key. Joining them row-to-row multiplies rows (N:M fan-out) and inflates every SUM. The query runs without any error.
- **Original approach** (`sql/wrong_vs_correct/02_many_to_many_fanout_wrong.sql`):
  ```sql
  SELECT pr.product_line, sum(f.claimed_amount) AS total_claimed, sum(pay.paid_amount) AS total_paid
  FROM warehouse.fact_claim f
  JOIN warehouse.fact_premium_payment pay ON pay.policy_key = f.policy_key
  JOIN warehouse.dim_product pr ON pr.product_key = f.product_key
  GROUP BY pr.product_line ORDER BY pr.product_line;
  ```
- **Improved approach** (`02_many_to_many_fanout_correct.sql`):
  ```sql
  WITH c AS (SELECT product_key, sum(claimed_amount) AS total_claimed FROM warehouse.fact_claim GROUP BY product_key),
       p AS (SELECT product_key, sum(paid_amount) AS total_paid FROM warehouse.fact_premium_payment
             WHERE payment_status = 'SUCCESS' GROUP BY product_key)
  SELECT pr.product_line, COALESCE(sum(c.total_claimed), 0) AS total_claimed, COALESCE(sum(p.total_paid), 0) AS total_paid
  FROM warehouse.dim_product pr
  LEFT JOIN c ON c.product_key = pr.product_key
  LEFT JOIN p ON p.product_key = pr.product_key
  GROUP BY pr.product_line ORDER BY pr.product_line;
  ```
- **Fundamental reasoning:** each CTE returns at most one row per `product_key` (the common grain), so the join cannot multiply rows. Dimension joins (N:1) are safe.
- **Applicable dialects:** all (CTEs exist in PostgreSQL, Oracle, BigQuery).
- **Limitations:** the common grain must exist in both facts; choosing it is a business decision. Pre-aggregation removes row-level detail.
- **Validation:** grand total of `total_claimed` = `SELECT sum(claimed_amount) FROM warehouse.fact_claim`; compare row counts before and after each join.
- **Evidence:** reference 1,854,570,632,000 · correct 1,854,570,632,000 · wrong 12,106,381,082,000 (+552.79%). PASS.

## 2. Sargable, half-open range filters with explicit time zone

- **Engineering problem:** a function on a filtered column (`to_char(submission_date, …)`, `(updated_at AT TIME ZONE …)::date`) prevents index use; `BETWEEN` with a date literal on a timestamp silently stops at 00:00 of the last day and uses the session time zone.
- **Original approach (performance, B2):**
  ```sql
  SELECT count(*), sum(claimed_amount) FROM source.claims
  WHERE to_char(submission_date, 'YYYY-MM-DD') BETWEEN '2026-03-02' AND '2026-03-04';
  ```
- **Improved approach (B2):**
  ```sql
  SELECT count(*), sum(claimed_amount) FROM source.claims
  WHERE submission_date >= DATE '2026-03-02' AND submission_date < DATE '2026-03-05';
  ```
- **Original approach (correctness, pair 05):** `WHERE source_updated_at BETWEEN '2026-06-01' AND '2026-06-30'` (session zone UTC).
- **Improved approach (pair 05):**
  ```sql
  WHERE source_updated_at >= TIMESTAMPTZ '2026-06-01 00:00:00+07'
    AND source_updated_at <  TIMESTAMPTZ '2026-07-01 00:00:00+07';
  ```
- **Fundamental reasoning:** the planner can match a range on the raw column to a B-tree index; a half-open interval `[start, next_start)` includes the whole last day for any time precision; an explicit offset removes dependence on session settings.
- **Applicable dialects:** all. BigQuery benefits when the column is the partitioning column (partition pruning) rather than through indexes.
- **Limitations:** benefit requires a suitable index (or partitioning); on a small table or a low-selectivity range a Seq Scan can still be chosen and can be optimal.
- **Validation:** same result before and after (count and sum); EXPLAIN ANALYZE shows `Index Scan` with `Index Cond` instead of `Seq Scan … Filter`.
- **Evidence:** B2 median 23.32 → 0.17 ms (137.18×), equivalent. Plan: baseline Parallel Seq Scan, 57,167 rows removed by filter per process, 24.08 ms; optimized Index Scan on `ix_bench_claims_subdate`, 0.088 ms. Pair 05: reference 1,562 · correct 1,562 · wrong 1,441 (−7.75%). Lab M2.4 applies the same pattern to `source.claims.updated_at` (index `ix_claims_updated_at_pk`).

## 3. Index for selective lookups

- **Engineering problem:** looking up a few rows (claims of 25 policies out of 172,576 claims) with no index forces a full scan.
- **Original / improved approach:** identical SQL —
  ```sql
  SELECT claim_id, claim_status, claimed_amount FROM source.claims
  WHERE policy_id = ANY(:policy_ids) ORDER BY claim_id;
  ```
  improved by `CREATE INDEX ix_bench_claims_policy ON source.claims (policy_id); ANALYZE source.claims;`
- **Fundamental reasoning:** a B-tree lets the database walk a few levels to the matching entries instead of reading and discarding most rows. Benefit grows with selectivity.
- **Applicable dialects:** PostgreSQL, Oracle (B-tree indexes). Not applicable to BigQuery in the same way (use partitioning and clustering).
- **Limitations:** storage cost; every INSERT/UPDATE/DELETE must maintain the index; low-selectivity filters gain little; for composite indexes put the most-filtered columns first (leftmost). Remove unused indexes.
- **Validation:** same result; plan changes from `Seq Scan … Rows Removed by Filter` to `Bitmap Index Scan` / `Index Scan`; check write workload impact separately.
- **Evidence:** B1 median 6.40 → 0.19 ms (33.68×), 74 rows, equivalent. Plan: Seq Scan removed 57,501 rows per process (5.09 ms) → Bitmap Index Scan (0.025 ms).

## 4. Project only the columns you need

- **Engineering problem:** `SELECT *` across joined tables sends wide rows to the client (transfer, deserialization) and exposes personal data.
- **Original approach (B3b):**
  ```sql
  SELECT c.*, p.*, cu.* FROM source.claims c
  JOIN source.policies p ON p.policy_id = c.policy_id
  JOIN source.customers cu ON cu.customer_id = p.customer_id
  WHERE c.submission_date >= DATE '2026-01-01' ORDER BY c.claim_id;
  ```
- **Improved approach (B3b):** `SELECT c.claim_id, c.claim_status, c.claimed_amount FROM …` (same joins and filter).
- **Fundamental reasoning:** less data read, sorted, transferred and materialized; also data minimization (Secure).
- **Applicable dialects:** all. In BigQuery, columnar storage means selected columns directly drive bytes processed; `LIMIT` on `SELECT *` does not reduce data read.
- **Limitations:** inside the database the planner may already prune unused columns. **B3** (removing a `SELECT *` subquery and an unused LEFT JOIN, aggregating inside the DB) showed **no measurable gain (21.45 → 20.89 ms, 1.03×)** because PostgreSQL already pruned columns and removed the unneeded LEFT JOIN. The gain in B3b comes from what is shipped to the client.
- **Validation:** equivalence on the projected columns (claim_id, claim_status, claimed_amount) — the method used in B3b.
- **Evidence:** B3b 376.02 → 41.21 ms (9.12×), 60,108 rows, equivalent on projection. B3 1.03× (reported as "no gain").

## 5. Window function instead of correlated subqueries

- **Engineering problem:** a correlated subquery runs once per outer row; two of them per row multiply the work.
- **Original approach (B4):**
  ```sql
  SELECT c.claim_id,
         (SELECT count(*)            FROM source.claims c2 WHERE c2.policy_id = c.policy_id) AS n,
         (SELECT sum(claimed_amount) FROM source.claims c3 WHERE c3.policy_id = c.policy_id) AS total
  FROM source.claims c WHERE c.submission_date >= DATE '2026-01-01' ORDER BY c.claim_id;
  ```
- **Improved approach (B4):**
  ```sql
  SELECT claim_id, n, total FROM (
    SELECT claim_id, submission_date,
           count(*)            OVER (PARTITION BY policy_id) AS n,
           sum(claimed_amount) OVER (PARTITION BY policy_id) AS total
    FROM source.claims) w
  WHERE submission_date >= DATE '2026-01-01' ORDER BY claim_id;
  ```
- **Fundamental reasoning:** the window computes each partition once in a single pass. Note the filter is applied **after** the window so that `n` and `total` still count all claims of the policy (same semantics as the subqueries).
- **Applicable dialects:** PostgreSQL, Oracle, BigQuery (window functions supported; BigQuery also has `QUALIFY`).
- **Limitations:** the window version reads the whole table before filtering; if only a very small subset of rows is needed and an index exists, the correlated form can be competitive. Measure.
- **Validation:** identical result hash; plan shows no per-row `SubPlan`.
- **Evidence:** B4 272.67 → 93.17 ms (2.93×), 60,357 rows, equivalent.

## 6. Pre-aggregated summary for repeated reads

- **Engineering problem:** the same monthly aggregation over a large fact (premium payments × policies × products) is recomputed on every dashboard read.
- **Original approach (B5):**
  ```sql
  SELECT date_trunc('month', pp.payment_date)::date AS month, pr.product_line, count(*), sum(pp.paid_amount)
  FROM source.premium_payments pp
  JOIN source.policies p  ON p.policy_id = pp.policy_id
  JOIN source.products pr ON pr.product_code = p.product_code
  WHERE pp.payment_status = 'SUCCESS' GROUP BY 1, 2 ORDER BY 1, 2;
  ```
- **Improved approach (B5):** build once (`CREATE TABLE … AS SELECT …` the same aggregation), then read `SELECT month, product_line, payments, collected FROM public.bench_payment_monthly ORDER BY 1, 2;`. In the pipeline this is what the data marts (`refresh_data_marts.sql`) do.
- **Fundamental reasoning:** move repeated work to a scheduled build; reads touch a small table.
- **Applicable dialects:** all (tables, materialized views; BigQuery materialized views / scheduled queries).
- **Limitations:** one-off build cost (32.4 ms here), extra storage, and **freshness**: results are only as current as the last refresh. Needs a refresh step in orchestration and a reconciliation check.
- **Validation:** read result equals on-the-fly result at build time; reconciliation (mart total = fact total) after each refresh.
- **Evidence:** B5 31.63 → 0.16 ms (197.69×), 114 rows, equivalent; build 32.4 ms.

## 7. NULL-safe predicates and arithmetic

- **Engineering problem:** `decision <> 'REJECTED'` returns NULL (not TRUE) when `decision` is NULL, so unassessed claims vanish.
- **Original approach (pair 03):** `SELECT count(*) FROM warehouse.fact_claim WHERE decision <> 'REJECTED';`
- **Improved approach:** `SELECT count(*) FROM warehouse.fact_claim WHERE decision IS DISTINCT FROM 'REJECTED';`; use `COALESCE(settled_amount, 0)` in sums when the business rule says NULL = 0; `NULLIF(denominator, 0)` for safe division.
- **Fundamental reasoning:** SQL three-valued logic: comparisons with NULL are UNKNOWN and filtered out.
- **Applicable dialects:** PostgreSQL and BigQuery support `IS DISTINCT FROM`; Oracle needs `decision IS NULL OR decision <> 'REJECTED'` (Oracle also treats `''` as NULL). BigQuery: `SAFE_DIVIDE`, `IFNULL`. Oracle: `NVL`.
- **Limitations:** whether NULL means 0, "unknown" or "not applicable" is a business definition — document it.
- **Validation:** reference = `count(*) − count(*) FILTER (WHERE decision = 'REJECTED')`.
- **Evidence:** reference 14,889 · correct 14,889 · wrong 14,482 (−2.73%). PASS.

## 8. Weighted aggregates at the base grain

- **Engineering problem:** averaging group averages gives every group equal weight regardless of size.
- **Original approach (pair 04):** `SELECT round(avg(avg_amount), 2) FROM (SELECT product_key, avg(claimed_amount) AS avg_amount FROM warehouse.fact_claim GROUP BY product_key) t;`
- **Improved approach:** `SELECT round(sum(total_amount) / sum(n), 2) FROM (SELECT product_key, sum(claimed_amount) AS total_amount, count(*) AS n FROM warehouse.fact_claim GROUP BY product_key) t;` (equivalently `avg(claimed_amount)` over the base table).
- **Fundamental reasoning:** carry additive components (sum and count) up the hierarchy; ratios and averages are not additive.
- **Applicable dialects:** all.
- **Limitations:** an unweighted average can be the intended KPI ("average product") — define it explicitly.
- **Validation:** reference `round(avg(claimed_amount), 2)` from the fact table.
- **Evidence:** reference 111,045,484.22 · correct 111,045,484.22 · wrong 324,421,790.69 (+192.15%). PASS.

## 9. DISTINCT only on business keys

- **Engineering problem:** `DISTINCT` used to "remove duplicates" before summing collapses different claims that happen to share the same (product, amount).
- **Original approach (pair 06):** `SELECT sum(claimed_amount) FROM (SELECT DISTINCT f.product_key, f.claimed_amount FROM warehouse.fact_claim f) x;`
- **Improved approach:** sum at the fact grain (`fact_claim` is already one row per claim, `claim_number` deduplicated in the pipeline). If duplicates are a concern, deduplicate on the business key (`claim_number`), never on measures.
- **Fundamental reasoning:** duplicates are defined by identity, not by equal values.
- **Applicable dialects:** all.
- **Limitations:** fix duplicates at their source or in staging (M1 dedup rule) rather than in every query.
- **Validation:** reference `sum(claimed_amount)` of the fact; unique-key check on `claim_number`.
- **Evidence:** reference 1,854,570,632,000 · correct equal · wrong 1,710,591,669,000 (−7.76%). PASS.

## 10. Privacy-safe projection

- **Engineering problem:** analysis queries select direct identifiers (name, email, phone) next to claim amounts.
- **Original approach (pair 07):** `SELECT c.full_name, c.email, c.phone_number, f.claim_number, f.claimed_amount FROM warehouse.fact_claim f JOIN warehouse.dim_customer c ON … LIMIT 10;`
- **Improved approach:** `SELECT v.customer_pseudo_id, v.claim_number, v.claimed_amount, v.region, v.product_line FROM warehouse.v_claims_analyst v ORDER BY v.claimed_amount DESC LIMIT 10;`
- **Fundamental reasoning:** data minimization; pseudonymous IDs keep analysis possible; least privilege enforces it (column-level grants).
- **Applicable dialects:** all (views + grants; BigQuery column-level policy tags).
- **Limitations:** pseudonymous data can still be re-identifiable in small groups — aggregate and suppress small cells (Prompt 05 uses `HAVING count(*) >= 10`).
- **Validation:** forbidden columns absent from output; query executed as `msig_analyst` (the wrong query is DENIED by column privileges).
- **Evidence:** wrong query DENIED; approved view OK. PASS.

## 11. Keep the right rows: LEFT JOIN when every parent must count

- **Engineering problem:** "average number of claims per policy" with INNER JOIN drops policies without claims, shrinking the denominator.
- **Original approach (pair 01):** `… FROM warehouse.dim_policy p JOIN warehouse.fact_claim f ON f.policy_key = p.policy_key;`
- **Improved approach:** `… FROM warehouse.dim_policy p LEFT JOIN warehouse.fact_claim f ON f.policy_key = p.policy_key;` with `count(f.claim_id)` (ignores the outer-join NULLs).
- **Fundamental reasoning:** join type decides which rows survive; the denominator must contain all policies.
- **Applicable dialects:** all.
- **Limitations:** LEFT JOIN changes NULL handling downstream; filters on the right table must move into the `ON` clause.
- **Validation:** `policies_in_denominator` = `SELECT count(*) FROM warehouse.dim_policy`.
- **Evidence:** reference 4,151 · correct 4,151 · wrong 3,139 (−24.38%). PASS.

---

## How to apply these patterns with AI

1. Give the AI the approved metadata, the business definitions, the required grain and the dialect (see `05_AI_Assisted_SQL/prompts/_common_context.md`).
2. Ask the AI to explain grain, joins, NULL handling and assumptions with its SQL.
3. Review against the checklist in `05_AI_Assisted_SQL/README.md`.
4. Run read-only (`msig_analyst`) and compare with an independent reference query.
5. For performance: capture EXPLAIN ANALYZE, treat AI suggestions as hypotheses, re-measure several runs, verify identical results.
