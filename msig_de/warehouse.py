"""Warehouse publication (star schema), data-mart refresh, reconciliation, watermark commit.

Idempotency: every write is an UPSERT keyed on the natural/business key, guarded by
`source_updated_at` so an older late-arriving version never overwrites a newer one. Re-running the
same run_id produces the same warehouse state (safe rerun).
Atomicity  : dimensions + facts are published in ONE transaction under the least-privilege
`msig_publisher` role (no access to `source`). Either everything is visible or nothing is.
"""
from __future__ import annotations

import pandas as pd
from sqlalchemy import text

from .config import PATHS
from .db import copy_dataframe, role_session, run_sql_file
from .runtime import QualityGateBlocked
from .security import pseudonymize

VALID = "_run_id = :r AND _dq_status IN ('VALID','WARNING') AND NOT _is_duplicate"

DIM_DATE_SQL = """
INSERT INTO warehouse.dim_date
SELECT to_char(d, 'YYYYMMDD')::int, d::date, extract(year FROM d), extract(quarter FROM d), extract(month FROM d),
       trim(to_char(d, 'Month')), to_char(d, 'YYYY-MM'), extract(day FROM d), extract(isodow FROM d),
       trim(to_char(d, 'Day')), extract(isodow FROM d) IN (6, 7), extract(week FROM d)
FROM generate_series('2015-01-01'::date, '2030-12-31'::date, interval '1 day') d
ON CONFLICT (date_key) DO NOTHING"""

UPSERTS = [
    ("dim_product", f"""
INSERT INTO warehouse.dim_product (product_id, product_code, product_name, product_line, coverage_type,
    min_sum_assured, max_sum_assured, waiting_period_days, product_status, source_updated_at, loaded_run_id)
SELECT product_id, product_code, product_name, product_line, coverage_type, min_sum_assured, max_sum_assured,
       waiting_period_days, product_status, updated_at, :r FROM staging.stg_products WHERE {VALID}
ON CONFLICT (product_id) DO UPDATE SET product_code = EXCLUDED.product_code, product_name = EXCLUDED.product_name,
    product_line = EXCLUDED.product_line, coverage_type = EXCLUDED.coverage_type,
    min_sum_assured = EXCLUDED.min_sum_assured, max_sum_assured = EXCLUDED.max_sum_assured,
    waiting_period_days = EXCLUDED.waiting_period_days, product_status = EXCLUDED.product_status,
    source_updated_at = EXCLUDED.source_updated_at, loaded_run_id = EXCLUDED.loaded_run_id, loaded_at = now()
WHERE EXCLUDED.source_updated_at >= warehouse.dim_product.source_updated_at"""),
    ("dim_agent", f"""
INSERT INTO warehouse.dim_agent (agent_id, agent_code, region, branch_city, channel, hire_date, agent_status,
    source_updated_at, loaded_run_id)
SELECT agent_id, agent_code, region, branch_city, channel, hire_date, agent_status, updated_at, :r
FROM staging.stg_agents WHERE {VALID}
ON CONFLICT (agent_id) DO UPDATE SET agent_code = EXCLUDED.agent_code, region = EXCLUDED.region,
    branch_city = EXCLUDED.branch_city, channel = EXCLUDED.channel, hire_date = EXCLUDED.hire_date,
    agent_status = EXCLUDED.agent_status, source_updated_at = EXCLUDED.source_updated_at,
    loaded_run_id = EXCLUDED.loaded_run_id, loaded_at = now()
WHERE EXCLUDED.source_updated_at >= warehouse.dim_agent.source_updated_at"""),
    ("dim_customer", f"""
INSERT INTO warehouse.dim_customer (customer_id, customer_pseudo_id, customer_code, full_name, email, phone_number,
    gender, birth_year, age_band, city, province, region, occupation, income_band, registration_date,
    is_duplicate_suspect, source_updated_at, loaded_run_id)
SELECT s.customer_id, t.person_token, s.customer_code, s.full_name, s.email, s.phone_number, s.gender,
       extract(year FROM s.date_of_birth),
       CASE WHEN s.date_of_birth IS NULL THEN 'UNKNOWN'
            WHEN age(s.date_of_birth) < interval '30 years' THEN '<30'
            WHEN age(s.date_of_birth) < interval '45 years' THEN '30-44'
            WHEN age(s.date_of_birth) < interval '60 years' THEN '45-59' ELSE '60+' END,
       s.city, s.province, s.region, s.occupation, s.income_band, s.registration_date,
       COALESCE(s._dq_issues LIKE '%CUS_DUPLICATE_PERSON%', FALSE), s.updated_at, :r
FROM staging.stg_customers s JOIN tmp_person_token t ON t.customer_id = s.customer_id
WHERE s._run_id = :r AND s._dq_status IN ('VALID','WARNING') AND NOT s._is_duplicate
ON CONFLICT (customer_id) DO UPDATE SET customer_pseudo_id = EXCLUDED.customer_pseudo_id,
    customer_code = EXCLUDED.customer_code, full_name = EXCLUDED.full_name, email = EXCLUDED.email,
    phone_number = EXCLUDED.phone_number, gender = EXCLUDED.gender, birth_year = EXCLUDED.birth_year,
    age_band = EXCLUDED.age_band, city = EXCLUDED.city, province = EXCLUDED.province, region = EXCLUDED.region,
    occupation = EXCLUDED.occupation, income_band = EXCLUDED.income_band,
    registration_date = EXCLUDED.registration_date, is_duplicate_suspect = EXCLUDED.is_duplicate_suspect,
    source_updated_at = EXCLUDED.source_updated_at, loaded_run_id = EXCLUDED.loaded_run_id, loaded_at = now()
WHERE EXCLUDED.source_updated_at >= warehouse.dim_customer.source_updated_at"""),
    ("dim_policy", f"""
INSERT INTO warehouse.dim_policy (policy_id, policy_number, customer_key, product_key, agent_key, issue_date,
    start_date, end_date, sum_assured, annual_premium, payment_frequency, policy_status, source_updated_at, loaded_run_id)
SELECT s.policy_id, s.policy_number, c.customer_key, p.product_key, a.agent_key, s.issue_date, s.start_date,
       s.end_date, s.sum_assured, s.annual_premium, s.payment_frequency, s.policy_status, s.updated_at, :r
FROM staging.stg_policies s
JOIN warehouse.dim_customer c ON c.customer_id = s.customer_id
JOIN warehouse.dim_product p ON p.product_code = s.product_code
LEFT JOIN warehouse.dim_agent a ON a.agent_id = s.agent_id
WHERE s._run_id = :r AND s._dq_status IN ('VALID','WARNING') AND NOT s._is_duplicate
ON CONFLICT (policy_id) DO UPDATE SET policy_number = EXCLUDED.policy_number, customer_key = EXCLUDED.customer_key,
    product_key = EXCLUDED.product_key, agent_key = EXCLUDED.agent_key, issue_date = EXCLUDED.issue_date,
    start_date = EXCLUDED.start_date, end_date = EXCLUDED.end_date, sum_assured = EXCLUDED.sum_assured,
    annual_premium = EXCLUDED.annual_premium, payment_frequency = EXCLUDED.payment_frequency,
    policy_status = EXCLUDED.policy_status, source_updated_at = EXCLUDED.source_updated_at,
    loaded_run_id = EXCLUDED.loaded_run_id, loaded_at = now()
WHERE EXCLUDED.source_updated_at >= warehouse.dim_policy.source_updated_at"""),
    ("fact_premium_schedule", """
INSERT INTO warehouse.fact_premium_schedule (schedule_id, policy_key, product_key, installment_no, due_date_key,
    due_amount, schedule_status, source_updated_at, loaded_run_id)
SELECT s.schedule_id, dp.policy_key, dp.product_key, s.installment_no, to_char(s.due_date, 'YYYYMMDD')::int,
       s.due_amount, s.schedule_status, s.updated_at, :r
FROM staging.stg_premium_schedules s JOIN warehouse.dim_policy dp ON dp.policy_id = s.policy_id
WHERE s._run_id = :r AND s._dq_status IN ('VALID','WARNING') AND NOT s._is_duplicate
ON CONFLICT (schedule_id) DO UPDATE SET policy_key = EXCLUDED.policy_key, product_key = EXCLUDED.product_key,
    installment_no = EXCLUDED.installment_no, due_date_key = EXCLUDED.due_date_key, due_amount = EXCLUDED.due_amount,
    schedule_status = EXCLUDED.schedule_status, source_updated_at = EXCLUDED.source_updated_at,
    loaded_run_id = EXCLUDED.loaded_run_id, loaded_at = now()
WHERE EXCLUDED.source_updated_at >= warehouse.fact_premium_schedule.source_updated_at"""),
    ("fact_premium_payment", """
INSERT INTO warehouse.fact_premium_payment (payment_id, payment_reference, policy_key, customer_key, product_key,
    schedule_id, payment_date_key, due_date_key, paid_amount, due_amount, days_late, payment_method, payment_status,
    source_updated_at, loaded_run_id)
SELECT s.payment_id, s.payment_reference, dp.policy_key, dp.customer_key, dp.product_key, s.schedule_id,
       to_char(s.payment_date, 'YYYYMMDD')::int, fs.due_date_key, s.paid_amount, fs.due_amount,
       s.payment_date - to_date(fs.due_date_key::text, 'YYYYMMDD'), s.payment_method, s.payment_status, s.updated_at, :r
FROM staging.stg_premium_payments s
JOIN warehouse.dim_policy dp ON dp.policy_id = s.policy_id
LEFT JOIN warehouse.fact_premium_schedule fs ON fs.schedule_id = s.schedule_id
WHERE s._run_id = :r AND s._dq_status IN ('VALID','WARNING') AND NOT s._is_duplicate
ON CONFLICT (payment_id) DO UPDATE SET paid_amount = EXCLUDED.paid_amount, payment_status = EXCLUDED.payment_status,
    payment_date_key = EXCLUDED.payment_date_key, days_late = EXCLUDED.days_late,
    source_updated_at = EXCLUDED.source_updated_at, loaded_run_id = EXCLUDED.loaded_run_id, loaded_at = now()
WHERE EXCLUDED.source_updated_at >= warehouse.fact_premium_payment.source_updated_at"""),
    ("fact_claim", """
INSERT INTO warehouse.fact_claim (claim_id, claim_number, policy_key, customer_key, product_key, agent_key,
    submission_date_key, incident_date_key, claim_type, claim_status, diagnosis_group, claimed_amount,
    arrival_lag_days, is_late_arrival, claim_risk_score, claim_risk_category, risk_model_version,
    risk_inference_timestamp, source_updated_at, loaded_run_id)
SELECT s.claim_id, s.claim_number, dp.policy_key, dp.customer_key, dp.product_key, dp.agent_key,
       to_char(s.submission_date, 'YYYYMMDD')::int, to_char(s.incident_date, 'YYYYMMDD')::int,
       COALESCE(s.claim_type, 'UNKNOWN'), s.claim_status, left(s.diagnosis_code, 1), s.claimed_amount,
       (s.created_at AT TIME ZONE 'Asia/Jakarta')::date - s.submission_date,
       (s.created_at AT TIME ZONE 'Asia/Jakarta')::date - s.submission_date > 3,
       e.claim_risk_score, e.claim_risk_category, e.model_version, e.inference_timestamp, s.updated_at, :r
FROM staging.stg_claims s
JOIN warehouse.dim_policy dp ON dp.policy_id = s.policy_id
LEFT JOIN staging.enriched_claims e ON e.run_id = s._run_id AND e.claim_id = s.claim_id
WHERE s._run_id = :r AND s._dq_status IN ('VALID','WARNING') AND NOT s._is_duplicate
ON CONFLICT (claim_id) DO UPDATE SET claim_status = EXCLUDED.claim_status, claim_type = EXCLUDED.claim_type,
    claimed_amount = EXCLUDED.claimed_amount, policy_key = EXCLUDED.policy_key, customer_key = EXCLUDED.customer_key,
    product_key = EXCLUDED.product_key, agent_key = EXCLUDED.agent_key,
    claim_risk_score = COALESCE(EXCLUDED.claim_risk_score, warehouse.fact_claim.claim_risk_score),
    claim_risk_category = COALESCE(EXCLUDED.claim_risk_category, warehouse.fact_claim.claim_risk_category),
    risk_model_version = COALESCE(EXCLUDED.risk_model_version, warehouse.fact_claim.risk_model_version),
    risk_inference_timestamp = COALESCE(EXCLUDED.risk_inference_timestamp, warehouse.fact_claim.risk_inference_timestamp),
    source_updated_at = EXCLUDED.source_updated_at, loaded_run_id = EXCLUDED.loaded_run_id, loaded_at = now()
WHERE EXCLUDED.source_updated_at >= warehouse.fact_claim.source_updated_at"""),
    ("fact_claim_lifecycle", """
-- latest VALID assessment/settlement per claim across all staged runs, for claims touched by this run
WITH touched AS (
    SELECT claim_id FROM staging.stg_claims WHERE _run_id = :r
    UNION SELECT claim_id FROM staging.stg_claim_assessments WHERE _run_id = :r
    UNION SELECT claim_id FROM staging.stg_claim_settlements WHERE _run_id = :r),
asm AS (SELECT DISTINCT ON (claim_id) claim_id, assessed_amount, decision, assessment_date
        FROM staging.stg_claim_assessments WHERE claim_id IN (SELECT claim_id FROM touched)
          AND _dq_status IN ('VALID','WARNING') ORDER BY claim_id, updated_at DESC),
stl AS (SELECT DISTINCT ON (claim_id) claim_id, settled_amount, settlement_date
        FROM staging.stg_claim_settlements WHERE claim_id IN (SELECT claim_id FROM touched)
          AND _dq_status IN ('VALID','WARNING') ORDER BY claim_id, updated_at DESC)
UPDATE warehouse.fact_claim f
   SET assessed_amount = asm.assessed_amount, decision = asm.decision, assessment_date = asm.assessment_date,
       settled_amount = stl.settled_amount, settlement_date = stl.settlement_date,
       days_to_settle = stl.settlement_date - to_date(f.submission_date_key::text, 'YYYYMMDD')
  FROM touched LEFT JOIN asm USING (claim_id) LEFT JOIN stl USING (claim_id)
 WHERE f.claim_id = touched.claim_id"""),
]


def publish(run_id: str, gate: dict | None) -> dict:
    """Publish valid rows of this run to the star schema in one transaction.

    Ditolak (QualityGateBlocked) bila gate bukan PASS/PASS_WITH_WARNINGS. Token pseudonim nasabah dihitung di
    Python dari staging.stg_customers (role msig_staging_processor), lalu di bawah role msig_publisher: isi
    dim_date, salin token ke temp table tmp_person_token, dan jalankan semua UPSERTS berurutan.
    Returns: jumlah baris per UPSERT dan rows_out (tanpa fact_claim_lifecycle, yang hanya UPDATE).
    """
    if gate is None or gate.get("decision") not in ("PASS", "PASS_WITH_WARNINGS"):
        raise QualityGateBlocked(f"Publication not allowed: gate decision = {gate and gate.get('decision')}")
    counts = {}
    with role_session("msig_staging_processor") as conn:
        cust = pd.read_sql(text("SELECT customer_id, national_id, customer_code FROM staging.stg_customers "
                                "WHERE _run_id = :r"), conn, params={"r": run_id})
    tokens = pd.DataFrame({
        "customer_id": cust["customer_id"],
        "person_token": [pseudonymize(n if n else c, "PER") for n, c in zip(cust["national_id"], cust["customer_code"])]})
    with role_session("msig_publisher") as conn:
        conn.execute(text(DIM_DATE_SQL))
        conn.execute(text("CREATE TEMP TABLE tmp_person_token (customer_id INT, person_token TEXT) ON COMMIT DROP"))
        if len(tokens):
            copy_dataframe(tokens, "tmp_person_token", conn)
        for name, sql in UPSERTS:
            counts[name] = conn.execute(text(sql), {"r": run_id}).rowcount
    return {"upserted": counts, "rows_out": int(sum(v for k, v in counts.items() if k != "fact_claim_lifecycle"))}


def refresh_marts() -> dict:
    """Bangun ulang data mart dari star schema dengan menjalankan sql/refresh_data_marts.sql (role msig_publisher).

    Dipanggil task refresh_data_marts setelah warehouse_publish. Mengembalikan jumlah baris tiap tabel
    mart_claims_monthly, mart_premium_collection_monthly, mart_policy_performance.
    """
    with role_session("msig_publisher") as conn:
        run_sql_file(PATHS.fundamentals / "sql" / "refresh_data_marts.sql", conn)
        counts = {t: conn.execute(text(f"SELECT count(*) FROM warehouse.{t}")).scalar()
                  for t in ("mart_claims_monthly", "mart_premium_collection_monthly", "mart_policy_performance")}
    return {"mart_rows": counts, "rows_out": int(sum(counts.values()))}


RECON_TABLES = {"customers": ("dim_customer", "customer_id", None),
                "policies": ("dim_policy", "policy_id", None),
                "premium_payments": ("fact_premium_payment", "payment_id", "paid_amount"),
                "claims": ("fact_claim", "claim_id", "claimed_amount")}


def reconcile(run_id: str) -> dict:
    """Per-run invariant (4 tables in RECON_TABLES): staged = distinct raw PKs, published = staged - quarantined
    - duplicates, and published amount = valid staged amount.

    Catatan: `source_count` (rows_extracted dari watermark_pending) disimpan untuk audit tetapi TIDAK ikut
    dibandingkan; baris dengan PK NULL dibuang di transform sehingga tidak terhitung di sini.
    Per tabel di RECON_TABLES (role msig_publisher): PASS bila distinct PK di raw = jumlah staged, published
    (baris warehouse dengan loaded_run_id = run ini) = staged - quarantined - dups, dan selisih amount < 0.01.
    Hasil menggantikan baris run ini di monitoring.reconciliation; ada FAIL → RuntimeError (watermark tertahan).
    """
    rows, failures = [], []
    with role_session("msig_publisher") as conn:
        for t, (wt, pk, amt) in RECON_TABLES.items():
            extracted = conn.execute(text("SELECT rows_extracted FROM monitoring.watermark_pending "
                                          "WHERE run_id = :r AND table_name = :t"), {"r": run_id, "t": t}).scalar() or 0
            s = conn.execute(text(f"""SELECT count(*) AS staged,
                    count(*) FILTER (WHERE _dq_status = 'QUARANTINED') AS quarantined,
                    count(*) FILTER (WHERE _is_duplicate AND _dq_status <> 'QUARANTINED') AS dups,
                    COALESCE(sum({amt or 0}) FILTER (WHERE _dq_status IN ('VALID','WARNING') AND NOT _is_duplicate), 0) AS amt
                FROM staging.stg_{t} WHERE _run_id = :r"""), {"r": run_id}).mappings().one()
            raw = conn.execute(text(f"SELECT count(DISTINCT {pk}) FROM staging.raw_{t} WHERE _run_id = :r"),
                               {"r": run_id}).scalar()
            published = conn.execute(text(f"SELECT count(*) FROM warehouse.{wt} WHERE loaded_run_id = :r"),
                                     {"r": run_id}).scalar()
            pub_amt = conn.execute(text(f"SELECT COALESCE(sum({amt or 0}), 0) FROM warehouse.{wt} WHERE loaded_run_id = :r"),
                                   {"r": run_id}).scalar()
            expected = s["staged"] - s["quarantined"] - s["dups"]
            diff = int(published - expected)
            amt_ok = abs(float(s["amt"]) - float(pub_amt)) < 0.01
            ok = diff == 0 and raw == s["staged"] and amt_ok
            row = {"run_id": run_id, "table_name": t, "source_count": int(extracted), "extracted_count": int(raw),
                   "staged_count": int(s["staged"]), "quarantined_count": int(s["quarantined"]),
                   "deduplicated_count": int(s["dups"]), "published_count": int(published),
                   "source_amount": float(s["amt"]), "published_amount": float(pub_amt), "difference": diff,
                   "status": "PASS" if ok else "FAIL"}
            rows.append(row)
            if not ok:
                failures.append(t)
        conn.execute(text("DELETE FROM monitoring.reconciliation WHERE run_id = :r"), {"r": run_id})
        conn.execute(text("""INSERT INTO monitoring.reconciliation (run_id, table_name, source_count, extracted_count,
            staged_count, quarantined_count, deduplicated_count, published_count, source_amount, published_amount,
            difference, status) VALUES (:run_id, :table_name, :source_count, :extracted_count, :staged_count,
            :quarantined_count, :deduplicated_count, :published_count, :source_amount, :published_amount,
            :difference, :status)"""), rows)
    if failures:
        raise RuntimeError(f"Reconciliation FAILED for {failures}; watermark will not be committed")
    return {"tables": rows, "status": "PASS"}


def commit_watermark(run_id: str) -> dict:
    """Commit proposed watermarks ONLY if publication and reconciliation succeeded for this run.

    Syarat dicek dari monitoring.task_runs (role msig_staging_processor). Watermark usulan dari
    monitoring.watermark_pending di-upsert ke monitoring.watermarks hanya bila (last_updated_at, last_pk) tidak
    mundur. Returns: jumlah tabel yang di-commit dan isi watermark terkini.
    """
    with role_session("msig_staging_processor") as conn:
        ok = conn.execute(text("""
            SELECT count(DISTINCT task_id) FROM monitoring.task_runs
            WHERE run_id = :r AND status = 'SUCCESS' AND task_id IN ('warehouse_publish', 'reconciliation')"""),
            {"r": run_id}).scalar()
        if ok != 2:
            raise RuntimeError("Refusing to commit watermark: publish and reconciliation must both succeed first")
        n = conn.execute(text("""
            INSERT INTO monitoring.watermarks (table_name, last_updated_at, last_pk, committed_run_id, committed_at)
            SELECT table_name, new_updated_at, new_pk, run_id, now() FROM monitoring.watermark_pending
            WHERE run_id = :r AND new_updated_at IS NOT NULL
            ON CONFLICT (table_name) DO UPDATE SET last_updated_at = EXCLUDED.last_updated_at,
                last_pk = EXCLUDED.last_pk, committed_run_id = EXCLUDED.committed_run_id, committed_at = now()
            WHERE (EXCLUDED.last_updated_at, EXCLUDED.last_pk) >= (monitoring.watermarks.last_updated_at,
                                                                     monitoring.watermarks.last_pk)"""),
            {"r": run_id}).rowcount
        wm = pd.read_sql(text("SELECT table_name, last_updated_at, last_pk FROM monitoring.watermarks ORDER BY 1"), conn)
    return {"committed_tables": n, "watermarks": wm.astype(str).to_dict("records")}
