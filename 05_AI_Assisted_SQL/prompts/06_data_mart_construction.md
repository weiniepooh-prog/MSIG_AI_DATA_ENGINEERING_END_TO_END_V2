# Prompt 06 — Data mart construction (ELT)

[Paste `_common_context.md` first]

**Task:** Write an idempotent ELT script that rebuilds `warehouse.mart_claims_monthly`
(columns are listed in the approved schema) from the star schema.

**Requirements**
- `TRUNCATE` + `INSERT ... SELECT` inside one transaction (or `INSERT ... ON CONFLICT` on the PK).
- Business definitions as in Prompt 01; `high_risk_count` = claims with `claim_risk_category = 'HIGH'`
  (advisory model output — do not use it to filter or decide claims).
- No fact-to-fact joins; only dimension joins.
- Include a validation query: total `claim_count` in the mart equals `count(*)` of fact_claim.

**Grain:** year_month × product_code × region (matches the mart PK).
