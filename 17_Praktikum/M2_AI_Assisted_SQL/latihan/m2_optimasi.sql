-- Latihan M2.4 — Optimasi query (dijalankan sebagai role msig_source_reader).
-- Pertanyaan: "Berapa klaim di source.claims yang di-update pada 15 Juni 2026 (jam Jakarta)?"
-- Ada index ix_claims_updated_at_pk pada source.claims (updated_at, claim_id), tetapi query ini tidak memakainya.
-- TODO: tulis ulang WHERE agar index terpakai (sargable) dan hasilnya TETAP SAMA. Hapus baris TODO ini.
-- Cek: python 17_Praktikum/cek.py M2   (membandingkan hasil + EXPLAIN ANALYZE)
SELECT count(*) AS claims_updated
FROM source.claims
WHERE (updated_at AT TIME ZONE 'Asia/Jakarta')::date = DATE '2026-06-15';
