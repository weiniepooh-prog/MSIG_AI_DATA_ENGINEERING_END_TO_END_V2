# Prompt 04 — Policy status overview

[Paste `_common_context.md` first]

**Business question:** Active, lapsed, matured and terminated policy counts and lapse rate by product
and agent region, plus total sum assured of active policies.

**Business definitions**
- Status from `dim_policy.policy_status` (current state, SCD1).
- Lapse rate = LAPSED ÷ all policies of the group.
- Agent region from `dim_agent.region`; policies without agent → 'UNKNOWN' (LEFT JOIN + COALESCE).

**Grain:** product_code × agent_region. Use `count(*) FILTER (WHERE ...)`.
