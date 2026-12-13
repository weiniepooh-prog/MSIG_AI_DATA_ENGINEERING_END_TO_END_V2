-- KUNCI Latihan M6.3 — least privilege: USAGE schema + SELECT objek spesifik, tanpa ALL / tanpa schema source.
--
-- Mengapa benar
--   PostgreSQL menolak semua akses yang tidak diberikan (deny by default). Untuk membaca satu objek, role butuh
--   USAGE pada schema-nya DAN SELECT pada objek itu. Di sini hanya 3 objek yang diberi SELECT, sehingga 3 uji
--   ALLOWED di cek.py lulus, sedangkan source.customers, warehouse.dim_customer, governance.llm_interactions,
--   INSERT, dan DELETE tetap ditolak (5 uji DENIED lulus).
--
-- Cara kerja
--   Role NOLOGIN = kartu akses tanpa pemilik; PostgreSQL = satpam yang memeriksa kartu di setiap pintu (schema)
--   dan lemari (tabel/view). Pengguna DB diberi keanggotaan (GRANT msig_lab_auditor TO current_user) agar bisa
--   "memakai kartu" dengan SET ROLE msig_lab_auditor — persis yang dilakukan cek.py (lalu ROLLBACK).
--   v_customer_masked adalah view: auditor cukup diberi SELECT pada view, tanpa hak ke dim_customer di baliknya.
--
-- Alasan pendekatan
--   USAGE pada schema warehouse TIDAK membuka semua tabel warehouse; tanpa SELECT per objek tetap ditolak.
--   Tidak ada GRANT pada schema source/governance, tidak ada INSERT/UPDATE/DELETE.
--
-- Kesalahan umum peserta
--   - Hanya GRANT SELECT tanpa USAGE schema → "permission denied for schema monitoring".
--   - GRANT SELECT ON ALL TABLES IN SCHEMA monitoring, warehouse → dim_customer ikut terbaca (uji DENIED gagal).
--   - GRANT ALL → INSERT/DELETE ikut diizinkan.
--   - Lupa menjalankan file lewat jalankan_sql.py (mengedit file tidak mengubah DB).
--
-- Alternatif yang valid
--   - Dua GRANT SELECT terpisah untuk dua tabel monitoring (hasil sama).
--   - Di produksi: role auditor diberikan ke grup LDAP/IAM, bukan ke user perorangan; masa berlaku dibatasi.
--
-- Dampak: DDL/hak akses (CREATE ROLE, GRANT, REVOKE). Hapus role latihan dengan
--   DROP OWNED BY msig_lab_auditor; DROP ROLE msig_lab_auditor;
DO $$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'msig_lab_auditor') THEN
    CREATE ROLE msig_lab_auditor NOLOGIN;
  END IF;
END $$;
DO $$ BEGIN EXECUTE format('GRANT msig_lab_auditor TO %I', current_user); END $$;

-- reset ke deny-by-default (sama dengan file latihan)
REVOKE ALL ON ALL TABLES IN SCHEMA source, staging, warehouse, monitoring, governance FROM msig_lab_auditor;
REVOKE ALL ON SCHEMA source, staging, warehouse, monitoring, governance FROM msig_lab_auditor;

GRANT USAGE ON SCHEMA monitoring TO msig_lab_auditor;
GRANT SELECT ON monitoring.pipeline_runs, monitoring.dq_results TO msig_lab_auditor;
GRANT USAGE ON SCHEMA warehouse TO msig_lab_auditor;
GRANT SELECT ON warehouse.v_customer_masked TO msig_lab_auditor;
-- Sengaja TIDAK ada: GRANT ... ON SCHEMA source, ON warehouse.dim_customer, ON SCHEMA governance,
-- ataupun INSERT/UPDATE/DELETE. Default PostgreSQL = ditolak (deny by default).
