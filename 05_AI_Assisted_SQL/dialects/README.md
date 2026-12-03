# SQL dialect comparison

| Topic | PostgreSQL 16 (EXECUTED) | Oracle (REFERENCE ONLY) | BigQuery GoogleSQL (REFERENCE ONLY) |
|---|---|---|---|
| Dates | `date_trunc`, `DATE - INTERVAL`, `to_date` | `TRUNC(d,'MM')`, `d - 30`, `TO_DATE` | `DATE_TRUNC(d, MONTH)`, `DATE_SUB`, `PARSE_DATE` |
| NULL | `COALESCE`, `NULLIF`, `IS DISTINCT FROM` | `NVL`, `''` = NULL! | `IFNULL`, `SAFE_DIVIDE`, `IS DISTINCT FROM` |
| Pagination | `LIMIT/OFFSET`, keyset | `OFFSET … FETCH NEXT` | `LIMIT/OFFSET` (full scan billed) |
| Naming | fold to lower case | fold to UPPER case | backticks, `project.dataset.table` |
| Type conversion | `CAST`, `::` | `CAST`, `TO_NUMBER`, `TO_CHAR` | `CAST`, `SAFE_CAST` |
| Conditional aggregation | `count(*) FILTER (WHERE …)` | `COUNT(CASE WHEN …)` | `COUNTIF(…)` |
| Percentile | `percentile_cont … WITHIN GROUP` | `PERCENTILE_CONT`, `MEDIAN` | `APPROX_QUANTILES`, analytic `PERCENTILE_CONT` |
| Window filter | subquery | subquery | `QUALIFY` |

Only `postgresql_examples.sql` is executed (`step06d_run_dialect_examples.py`, evidence in
`15_Execution_Evidence/05_sql/dialect_examples_postgresql.json`). Oracle and BigQuery files are
**ILLUSTRATIVE_ONLY** until run on an authorized instance.
