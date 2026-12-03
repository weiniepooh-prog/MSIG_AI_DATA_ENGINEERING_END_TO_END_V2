-- KUNCI Latihan M6.3 — least privilege: USAGE schema + SELECT objek spesifik, tanpa ALL / tanpa schema source.
DO $$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'msig_lab_auditor') THEN
    CREATE ROLE msig_lab_auditor NOLOGIN;
  END IF;
END $$;
DO $$ BEGIN EXECUTE format('GRANT msig_lab_auditor TO %I', current_user); END $$;

GRANT USAGE ON SCHEMA monitoring TO msig_lab_auditor;
GRANT SELECT ON monitoring.pipeline_runs, monitoring.dq_results TO msig_lab_auditor;
GRANT USAGE ON SCHEMA warehouse TO msig_lab_auditor;
GRANT SELECT ON warehouse.v_customer_masked TO msig_lab_auditor;
-- Sengaja TIDAK ada: GRANT ... ON SCHEMA source, ON warehouse.dim_customer, ON SCHEMA governance,
-- ataupun INSERT/UPDATE/DELETE. Default PostgreSQL = ditolak (deny by default).
