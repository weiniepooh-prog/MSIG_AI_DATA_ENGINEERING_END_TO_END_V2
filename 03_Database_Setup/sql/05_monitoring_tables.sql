CREATE TABLE IF NOT EXISTS monitoring.pipeline_runs (
    run_id VARCHAR(80) PRIMARY KEY, pipeline_name VARCHAR(60) NOT NULL, run_type VARCHAR(20) NOT NULL,
    dataset_version VARCHAR(10), orchestrator VARCHAR(20) DEFAULT 'python', status VARCHAR(20) NOT NULL,
    gate_decision VARCHAR(20), started_at TIMESTAMPTZ NOT NULL DEFAULT now(), ended_at TIMESTAMPTZ,
    duration_seconds NUMERIC(12,3), error_summary TEXT, scenario VARCHAR(60));
CREATE TABLE IF NOT EXISTS monitoring.task_runs (
    run_id VARCHAR(80) NOT NULL, task_id VARCHAR(60) NOT NULL, attempt INTEGER NOT NULL DEFAULT 1,
    status VARCHAR(20) NOT NULL, started_at TIMESTAMPTZ NOT NULL DEFAULT now(), ended_at TIMESTAMPTZ,
    duration_seconds NUMERIC(12,3), rows_in BIGINT, rows_out BIGINT, error_message TEXT,
    PRIMARY KEY (run_id, task_id, attempt));
CREATE TABLE IF NOT EXISTS monitoring.watermarks (
    table_name VARCHAR(60) PRIMARY KEY, last_updated_at TIMESTAMPTZ NOT NULL, last_pk BIGINT NOT NULL,
    committed_run_id VARCHAR(80), committed_at TIMESTAMPTZ DEFAULT now());
CREATE TABLE IF NOT EXISTS monitoring.watermark_pending (
    run_id VARCHAR(80) NOT NULL, table_name VARCHAR(60) NOT NULL, low_updated_at TIMESTAMPTZ,
    low_pk BIGINT, new_updated_at TIMESTAMPTZ, new_pk BIGINT, upper_bound TIMESTAMPTZ,
    rows_extracted BIGINT, created_at TIMESTAMPTZ DEFAULT now(), PRIMARY KEY (run_id, table_name));
CREATE TABLE IF NOT EXISTS monitoring.metrics (
    metric_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, run_id VARCHAR(80), task_id VARCHAR(60),
    metric_name VARCHAR(80) NOT NULL, metric_value DOUBLE PRECISION, unit VARCHAR(20), labels JSONB DEFAULT '{}',
    recorded_at TIMESTAMPTZ DEFAULT now());
CREATE INDEX IF NOT EXISTS ix_metrics_name_time ON monitoring.metrics (metric_name, recorded_at DESC);
CREATE TABLE IF NOT EXISTS monitoring.batch_metrics (
    batch_date DATE PRIMARY KEY, claim_count INTEGER, total_claimed_amount NUMERIC(20,2),
    mean_claimed_amount NUMERIC(18,2), median_claimed_amount NUMERIC(18,2), missing_rate NUMERIC(8,5),
    duplicate_rate NUMERIC(8,5), invalid_rate NUMERIC(8,5), late_arrival_rate NUMERIC(8,5),
    product_volume JSONB, freshness_hours NUMERIC(10,2), computed_run_id VARCHAR(80), computed_at TIMESTAMPTZ DEFAULT now());
CREATE TABLE IF NOT EXISTS monitoring.anomaly_results (
    anomaly_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, batch_date DATE NOT NULL, run_id VARCHAR(80),
    detector VARCHAR(40) NOT NULL, model_version VARCHAR(40), anomaly_score DOUBLE PRECISION,
    threshold DOUBLE PRECISION, is_anomaly BOOLEAN NOT NULL, detected_at TIMESTAMPTZ DEFAULT now(),
    review_status VARCHAR(20) DEFAULT 'PENDING_REVIEW', details JSONB,
    UNIQUE (batch_date, detector, model_version));
CREATE TABLE IF NOT EXISTS monitoring.dq_results (
    result_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, run_id VARCHAR(80) NOT NULL,
    table_name VARCHAR(60), rule_id VARCHAR(80), rule_engine VARCHAR(20), severity VARCHAR(10),
    evaluated_rows BIGINT, failed_rows BIGINT, failure_rate NUMERIC(8,5), passed BOOLEAN,
    details JSONB, evaluated_at TIMESTAMPTZ DEFAULT now());
CREATE TABLE IF NOT EXISTS monitoring.reconciliation (
    recon_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, run_id VARCHAR(80) NOT NULL,
    table_name VARCHAR(60), source_count BIGINT, extracted_count BIGINT, staged_count BIGINT,
    quarantined_count BIGINT, deduplicated_count BIGINT, published_count BIGINT,
    source_amount NUMERIC(22,2), published_amount NUMERIC(22,2), difference BIGINT,
    status VARCHAR(10), checked_at TIMESTAMPTZ DEFAULT now());
CREATE TABLE IF NOT EXISTS monitoring.alerts (
    alert_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, run_id VARCHAR(80), alert_name VARCHAR(80),
    severity VARCHAR(10), message TEXT, status VARCHAR(12) DEFAULT 'FIRING', created_at TIMESTAMPTZ DEFAULT now(),
    resolved_at TIMESTAMPTZ);
CREATE TABLE IF NOT EXISTS monitoring.incidents (
    incident_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, run_id VARCHAR(80), task_id VARCHAR(60),
    severity VARCHAR(10), title VARCHAR(200), sanitized_evidence JSONB, status VARCHAR(20) DEFAULT 'OPEN',
    llm_interaction_id BIGINT, created_at TIMESTAMPTZ DEFAULT now(), resolved_at TIMESTAMPTZ);
