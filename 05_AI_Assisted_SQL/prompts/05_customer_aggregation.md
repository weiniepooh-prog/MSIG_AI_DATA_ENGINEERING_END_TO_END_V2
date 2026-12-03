# Prompt 05 — Customer-level aggregation (privacy-safe)

[Paste `_common_context.md` first]

**Business question:** Per customer (pseudonymous), number of policies, number of claims in the last
365 days, total claimed amount and premium collected — then summarize by age_band and region.

**Constraints**
- Identify customers only with `customer_pseudo_id`; never name, email, phone or customer_code.
- Final output must be aggregated by age_band × region and **suppress groups with fewer than 10 customers**
  (`HAVING count(*) >= 10`).
- Aggregate claims and payments separately per customer_key before joining (two facts!).
- "Last 365 days" relative to the latest `submission_date_key` in fact_claim (not `now()`), so results are reproducible.

**Grain:** age_band × region.
