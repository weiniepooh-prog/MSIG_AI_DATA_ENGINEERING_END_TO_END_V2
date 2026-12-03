-- Latihan M6.3 — Least privilege: role untuk AUDITOR internal.
-- Kebutuhan auditor:
--   BOLEH : membaca riwayat run (monitoring.pipeline_runs), hasil DQ (monitoring.dq_results),
--           dan data nasabah yang SUDAH DIMASK (warehouse.v_customer_masked)
--   TIDAK BOLEH : membaca schema source (PII mentah), tabel warehouse.dim_customer, log LLM (governance),
--                 atau MENGUBAH data apa pun (INSERT/UPDATE/DELETE)
-- Jalankan: python 17_Praktikum/jalankan_sql.py 17_Praktikum/M6_Governance_Security/latihan/m6_role_auditor.sql
-- Cek:      python 17_Praktikum/cek.py M6

-- 1) Buat role (idempoten — aman dijalankan berulang). Sudah jadi:
DO $$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'msig_lab_auditor') THEN
    CREATE ROLE msig_lab_auditor NOLOGIN;
  END IF;
END $$;
-- user Anda (pemilik DB) boleh "SET ROLE msig_lab_auditor" untuk menguji
DO $$ BEGIN EXECUTE format('GRANT msig_lab_auditor TO %I', current_user); END $$;

-- 2) TODO: tulis GRANT seminimal mungkin (USAGE pada schema + SELECT pada objek yang dibutuhkan saja).
--    Hapus baris TODO ini setelah selesai.
