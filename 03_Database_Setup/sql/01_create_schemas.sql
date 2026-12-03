-- Logical separation of concerns. NOTE: schemas are NOT a security boundary by themselves;
-- permissions are enforced in 07_roles_and_grants.sql.
CREATE SCHEMA IF NOT EXISTS source;      -- simulated operational system (synthetic)
CREATE SCHEMA IF NOT EXISTS staging;     -- raw ingestion, cleansing, validation, quarantine, AI processing
CREATE SCHEMA IF NOT EXISTS warehouse;   -- star schema (facts, dimensions) + data marts
CREATE SCHEMA IF NOT EXISTS monitoring;  -- runs, tasks, metrics, watermarks, alerts, incidents, reconciliation
CREATE SCHEMA IF NOT EXISTS governance;  -- classification, audit, model registry, human review, LLM log
REVOKE ALL ON SCHEMA source, staging, warehouse, monitoring, governance FROM PUBLIC;
