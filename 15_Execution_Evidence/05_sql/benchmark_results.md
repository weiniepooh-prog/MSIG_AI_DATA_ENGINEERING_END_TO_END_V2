# SQL optimization benchmark (measured)

Database: benchmark DB (synthetic v1/large). Rows: {'claims': 172576, 'premium_payments': 227835, 'policies': 42000, 'customers': 33165}. Runs per query: 5 (median of warm runs). Host: Darwin arm64. PostgreSQL 16.14 (Homebrew).

| Case | Baseline median ms | Optimized median ms | Speed-up | Rows | Equivalent | Baseline plan | Optimized plan |
|---|---|---|---|---|---|---|---|
| B1_indexing | 6.4 | 0.19 | 33.68x | 74 | True | Gather Merge | Sort +idx |
| B2_non_sargable | 23.32 | 0.17 | 137.18x | 1 | True | Aggregate | Aggregate +idx |
| B3_unnecessary_joins_columns | 21.45 | 20.89 | 1.03x | 6 | True | Aggregate +idx | Aggregate +idx |
| B3b_select_star_to_client | 376.02 | 41.21 | 9.12x | 60108 | True | Gather Merge | Sort +idx |
| B4_repeated_computation | 272.67 | 93.17 | 2.93x | 60357 | True | Index Scan +idx | Sort +idx |
| B5_pre_aggregation | 31.63 | 0.16 | 197.69x | 114 | True | Aggregate | Sort |

Notes:
- **B1_indexing** Same SQL; the difference is the B-tree index on the filter column.
- **B2_non_sargable** A function on the column prevents index use; the range predicate can use the index.
- **B3_unnecessary_joins_columns** Finding: NO measurable gain. PostgreSQL already prunes unused subquery columns and removes the LEFT JOIN to agents (unique key, no columns used). Inner joins are kept for semantics. Lesson: measure; do not assume a rewrite is faster.
- **B3b_select_star_to_client** Wide rows cost transfer + deserialization (and over-expose PII). Equivalence checked on the projected columns (claim_id, claim_status, claimed_amount) of both results.
- **B4_repeated_computation** Correlated subqueries re-scan per outer row (two per row here); a window computes each partition once.
- **B5_pre_aggregation** Pre-aggregation trades a one-off build cost (measured separately) and freshness for fast reads. One-off build cost: 32.4 ms.

Timings are specific to this machine and dataset size; they illustrate relative effects only.
