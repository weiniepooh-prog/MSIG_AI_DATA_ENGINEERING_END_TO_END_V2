# Wrong vs correct SQL — execution evidence

Executed as `msig_analyst`, single REPEATABLE READ READ ONLY snapshot.

| # | Mistake | Reference | Correct | Wrong | Wrong error | Status |
|---|---|---|---|---|---|---|
| 01 | Incorrect JOIN type (INNER instead of LEFT) | 4,151.00 | 4,151.00 | 3,139.00 | -24.38% | PASS |
| 02 | Many-to-many duplication (fact-to-fact fan-out) | 1,854,570,632,000.00 | 1,854,570,632,000.00 | 12,106,381,082,000.00 | 552.79% | PASS |
| 03 | NULL handling in predicates | 14,889.00 | 14,889.00 | 14,482.00 | -2.73% | PASS |
| 04 | Aggregation (average of averages) | 111,045,484.22 | 111,045,484.22 | 324,421,790.69 | 192.15% | PASS |
| 05 | Date filter on TIMESTAMPTZ (BETWEEN + time zone) | 1,562.00 | 1,562.00 | 1,441.00 | -7.75% | PASS |
| 06 | DISTINCT misuse | 1,854,570,632,000.00 | 1,854,570,632,000.00 | 1,710,591,669,000.00 | -7.76% | PASS |
| 07 | Sensitive column exposure | — | approved view OK | DENIED (column privileges) | — | PASS |

Explanations:
- **01** INNER JOIN removes policies without claims; the denominator must contain all policies.
- **02** Joining claims and payments per policy multiplies rows; pre-aggregate each fact to a common grain.
- **03** Comparisons with NULL yield NULL; use IS DISTINCT FROM or COALESCE.
- **04** Averages of group averages ignore group sizes; compute sum/count at the base grain.
- **05** BETWEEN with a date literal ends at 00:00 of the last day; use explicit zone and a half-open range.
- **06** DISTINCT on measures collapses legitimate equal values; deduplicate on keys, not amounts.
- **07** Never select direct identifiers; use pseudonymous ids and approved masked views (least privilege enforces it).
