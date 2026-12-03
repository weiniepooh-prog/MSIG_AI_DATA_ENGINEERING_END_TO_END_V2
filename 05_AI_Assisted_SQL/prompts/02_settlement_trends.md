# Prompt 02 — Settlement trends

[Paste `_common_context.md` first]

**Business question:** Weekly trend of settlement turnaround: median and 90th percentile of
`days_to_settle`, settled count and settled amount, by product_line, for SETTLED claims.

**Business definitions**
- Settlement week = ISO week of `settlement_date` (`date_trunc('week', settlement_date)`), computed in SELECT only.
- Only `claim_status = 'SETTLED'` and non-NULL `days_to_settle`.
- Use `percentile_cont` (PostgreSQL ordered-set aggregates).

**Grain:** settlement_week × product_line. Add a 4-week moving average of the median using a window function.
