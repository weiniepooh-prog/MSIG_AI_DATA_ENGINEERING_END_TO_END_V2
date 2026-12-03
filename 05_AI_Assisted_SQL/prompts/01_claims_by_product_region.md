# Prompt 01 — Claims by product and region

[Paste `_common_context.md` first]

**Business question:** For each month of 2026, product line and customer region: number of claims,
total claimed amount, total settled amount, and approval rate.

**Business definitions**
- Claim month = month of `submission_date_key` (via `dim_date.year_month`).
- Approval rate = claims with status APPROVED or SETTLED ÷ claims with status APPROVED, SETTLED or REJECTED
  (claims still SUBMITTED/UNDER_ASSESSMENT are excluded from the denominator). Return NULL when the denominator is 0.
- Settled amount: treat NULL `settled_amount` as 0 in the sum.

**Grain of result:** year_month × product_line × region.
**Tables:** fact_claim, dim_date, dim_product, dim_customer (region only).
**Expected checks:** sum of claim_count over all rows = count(*) of fact_claim for 2026.
