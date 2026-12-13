-- Latihan M2.4 — Optimasi query (dijalankan pemeriksa sebagai role msig_source_reader).
-- Pertanyaan: "Berapa klaim di source.claims yang di-update pada 15 Juni 2026 (jam Jakarta)?"
-- Ada index ix_claims_updated_at_pk pada source.claims (updated_at, claim_id), tetapi query ini tidak memakainya.
--
-- TODO M2.4-01
-- Tujuan: menulis ulang WHERE agar sargable (index bisa dipakai) dengan hasil yang TETAP SAMA.
-- Input: source.claims.updated_at (TIMESTAMPTZ), tanggal 2026-06-15 jam Jakarta.
-- Expected behavior: jumlah baris sama dengan query awal; rencana eksekusi memakai Index, bukan Seq Scan.
-- Expected output: satu baris, kolom claims_updated (alias jangan diubah).
-- Constraint: satu statement SELECT; jangan menambah EXPLAIN di file final (pemeriksa menambahkannya sendiri).
-- Hint: index tidak bisa dipakai bila kolom dibungkus fungsi/cast. Ubah sisi KONSTANTA, bukan sisi kolom.
-- Tes: python 17_Praktikum/jalankan_sql.py 17_Praktikum/M2_AI_Assisted_SQL/latihan/m2_optimasi.sql --tampil
-- Cek: python 17_Praktikum/cek.py M2   (membandingkan hasil + EXPLAIN ANALYZE)
-- Hapus blok TODO ini setelah selesai.
SELECT count(*) AS claims_updated
FROM source.claims
WHERE (updated_at AT TIME ZONE 'Asia/Jakarta')::date = DATE '2026-06-15';
