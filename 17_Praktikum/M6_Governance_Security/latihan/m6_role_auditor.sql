-- Latihan M6.3 — Least privilege: role untuk AUDITOR internal.
-- Kebutuhan auditor:
--   BOLEH : membaca riwayat run (monitoring.pipeline_runs), hasil DQ (monitoring.dq_results),
--           dan data nasabah yang SUDAH DIMASK (warehouse.v_customer_masked)
--   TIDAK BOLEH : membaca schema source (PII mentah), tabel warehouse.dim_customer, log LLM (governance),
--                 atau MENGUBAH data apa pun (INSERT/UPDATE/DELETE)
--
-- PERHATIAN: file ini mengubah database (CREATE ROLE, GRANT, REVOKE = DDL/hak akses). Dijalankan sebagai user
-- .env (pemilik DB) dalam SATU transaksi: semua sukses → COMMIT, ada error → semua di-ROLLBACK.
-- Aman dijalankan berulang (idempoten): bagian 2 selalu mereset hak akses dulu, lalu bagian 3 memberi ulang.
--
-- Jalankan: python 17_Praktikum/jalankan_sql.py 17_Praktikum/M6_Governance_Security/latihan/m6_role_auditor.sql
-- Cek:      python 17_Praktikum/cek.py M6        (menguji SET ROLE msig_lab_auditor, selalu ROLLBACK)
-- Panduan:  17_Praktikum/M6_Governance_Security/LAB.md › M6.3

-- 1) Buat role (sudah jadi). NOLOGIN = "kartu akses" yang tidak bisa dipakai login langsung; manusia/aplikasi
--    memakainya lewat SET ROLE setelah diberi keanggotaan.
DO $$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'msig_lab_auditor') THEN
    CREATE ROLE msig_lab_auditor NOLOGIN;
  END IF;
END $$;
-- user Anda (pemilik DB) dijadikan anggota role agar boleh "SET ROLE msig_lab_auditor" untuk menguji
DO $$ BEGIN EXECUTE format('GRANT msig_lab_auditor TO %I', current_user); END $$;

-- 2) Reset ke deny-by-default (sudah jadi). Membatalkan GRANT dari percobaan sebelumnya, termasuk jalan pintas
--    yang terlalu luas, sehingga hasil cek selalu mencerminkan isi bagian 3 saja.
REVOKE ALL ON ALL TABLES IN SCHEMA source, staging, warehouse, monitoring, governance FROM msig_lab_auditor;
REVOKE ALL ON SCHEMA source, staging, warehouse, monitoring, governance FROM msig_lab_auditor;

-- 3) TODO M6.3-01 — GRANT seminimal mungkin
-- Tujuan: auditor bisa membaca TEPAT 3 objek di daftar BOLEH, dan tidak lebih.
-- Input: kebutuhan auditor di header file ini.
-- Expected behavior: 3 uji ALLOWED di cek.py diizinkan; 5 uji DENIED tetap ditolak.
-- Expected output: python 17_Praktikum/cek.py M6 → semua baris "Latihan M6.3 ..." bertanda ✅.
-- Constraint: hanya hak baca. Hindari GRANT ALL, "ON ALL TABLES IN SCHEMA", dan apa pun pada schema source /
--             governance. Untuk membaca objek, role butuh DUA hal: izin masuk schema dan izin baca objeknya.
-- Hint: lihat pola GRANT untuk msig_analyst di 03_Database_Setup/sql/07_roles_and_grants.sql.
-- Hapus baris berawalan "TODO" setelah selesai (pemeriksa tidak membaca file ini, hanya hak akses di DB).
