CREATE TABLE IF NOT EXISTS governance.column_classification (
    schema_name VARCHAR(30), table_name VARCHAR(60), column_name VARCHAR(60), classification VARCHAR(20),
    is_personal BOOLEAN, is_sensitive BOOLEAN, ai_metadata_allowed BOOLEAN, ai_values_allowed BOOLEAN,
    protection_rule VARCHAR(40), description TEXT, updated_at TIMESTAMPTZ DEFAULT now(),
    PRIMARY KEY (schema_name, table_name, column_name));
CREATE TABLE IF NOT EXISTS governance.audit_log (
    audit_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, event_time TIMESTAMPTZ DEFAULT now(),
    actor VARCHAR(80), db_role VARCHAR(60), action VARCHAR(60), object_name VARCHAR(160),
    outcome VARCHAR(10), details JSONB);
CREATE TABLE IF NOT EXISTS governance.model_registry (
    model_name VARCHAR(60), model_version VARCHAR(40), model_type VARCHAR(60), artifact_path TEXT,
    artifact_sha256 CHAR(64), trained_at TIMESTAMPTZ, training_window VARCHAR(60), feature_list JSONB,
    params JSONB, metrics JSONB, status VARCHAR(12) DEFAULT 'CANDIDATE', activated_at TIMESTAMPTZ,
    activated_by VARCHAR(80), notes TEXT, PRIMARY KEY (model_name, model_version));
CREATE TABLE IF NOT EXISTS governance.human_review (
    review_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, item_type VARCHAR(30), item_ref VARCHAR(120),
    run_id VARCHAR(80), summary TEXT, status VARCHAR(12) DEFAULT 'PENDING', requested_at TIMESTAMPTZ DEFAULT now(),
    reviewer VARCHAR(80), decision_notes TEXT, decided_at TIMESTAMPTZ);
CREATE TABLE IF NOT EXISTS governance.llm_interactions (
    interaction_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, run_id VARCHAR(80), incident_id BIGINT,
    mode VARCHAR(30), provider VARCHAR(30), model VARCHAR(80), prompt_sha256 CHAR(64),
    sanitized_input JSONB, injection_flags JSONB, raw_output TEXT, parsed_output JSONB,
    validation_status VARCHAR(20), validation_errors JSONB, latency_ms INTEGER, input_tokens INTEGER,
    output_tokens INTEGER, attempts INTEGER, created_at TIMESTAMPTZ DEFAULT now());
