# Prompt 03 — Premium reconciliation (due vs collected)

[Paste `_common_context.md` first]

**Business question:** For each due month and product, compare premium amount due with amount
collected and list the collection gap.

**Business definitions**
- Due = `fact_premium_schedule.due_amount` where `schedule_status <> 'PENDING'`.
- Collected = sum of `fact_premium_payment.paid_amount` with `payment_status = 'SUCCESS'`, matched by `schedule_id`.
- One schedule can have several payment rows (e.g. failed + successful attempt): **pre-aggregate payments
  per schedule_id before joining** to avoid fan-out.
- Gap = due − collected; collection_rate = collected ÷ due.

**Grain:** due year_month × product_code. Include a reconciliation total row check (grand totals must equal
independent sums of each fact).
