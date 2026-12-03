-- Streaming demo sink tables (namespace staging.stream_*). Re-runnable.
-- Idempotent sink: UNIQUE(event_id) => re-delivered events (at-least-once) are ignored.
CREATE TABLE IF NOT EXISTS staging.stream_claim_events (
    event_id        UUID PRIMARY KEY,
    topic           VARCHAR(120) NOT NULL,
    partition_no    INTEGER NOT NULL,
    offset_no       BIGINT NOT NULL,
    event_type      VARCHAR(60) NOT NULL,
    aggregate_type  VARCHAR(40) NOT NULL,
    aggregate_id    BIGINT NOT NULL,
    schema_version  SMALLINT NOT NULL,
    event_timestamp TIMESTAMPTZ NOT NULL,
    payload         JSONB NOT NULL,
    source_system   VARCHAR(60),
    consumed_at     TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    latency_ms      DOUBLE PRECISION
);
CREATE INDEX IF NOT EXISTS ix_stream_events_topic ON staging.stream_claim_events (topic, partition_no, offset_no);

-- Consumer-group offsets: "next offset to read" per (group, topic, partition) — Kafka semantics.
CREATE TABLE IF NOT EXISTS staging.stream_consumer_offsets (
    consumer_group VARCHAR(80) NOT NULL,
    topic          VARCHAR(120) NOT NULL,
    partition_no   INTEGER NOT NULL,
    next_offset    BIGINT NOT NULL,
    updated_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (consumer_group, topic, partition_no)
);

-- Outbox relay progress kept OUTSIDE the source schema (the demo never writes to source.*).
CREATE TABLE IF NOT EXISTS staging.stream_outbox_relay_progress (
    relay_name      VARCHAR(60) PRIMARY KEY,
    last_created_at TIMESTAMPTZ,
    last_event_id   UUID,
    relayed_count   BIGINT NOT NULL DEFAULT 0,
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
