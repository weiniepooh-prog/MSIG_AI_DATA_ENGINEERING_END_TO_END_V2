-- Latihan M2.3c — Pertanyaan bisnis: "Berapa klaim yang terakhir di-update selama Juni 2026 menurut jam Jakarta?"
-- Kolom source_updated_at bertipe TIMESTAMPTZ. Session database peserta bisa saja memakai zona waktu UTC.
--
-- TODO M2.3-03
-- Tujuan: memperbaiki dua bug sekaligus: zona waktu dan batas akhir tanggal.
-- Input: warehouse.fact_claim.source_updated_at (TIMESTAMPTZ).
-- Expected behavior: menghitung seluruh 1–30 Juni 2026 jam Jakarta (+07), termasuk sepanjang hari 30 Juni,
--                    dan hasilnya TIDAK bergantung pada zona waktu session.
-- Expected output: satu baris, kolom claims_updated_in_june (alias jangan diubah).
-- Constraint: biarkan baris SET LOCAL TIME ZONE 'UTC' — query Anda harus tetap benar walau session UTC.
--             Jangan membungkus kolom source_updated_at dengan fungsi (supaya index tetap bisa dipakai).
-- Hint: '2026-06-30' sebagai batas akhir BETWEEN berarti jam berapa? Dan jam itu menurut zona mana?
-- Tes: python 17_Praktikum/jalankan_sql.py 17_Praktikum/M2_AI_Assisted_SQL/latihan/m2_perbaiki_05_tanggal.sql --tampil
-- Cek: python 17_Praktikum/cek.py M2   (kolom yang dicek: claims_updated_in_june)
-- Hapus blok TODO ini setelah selesai.
SET LOCAL TIME ZONE 'UTC';
SELECT count(*) AS claims_updated_in_june
FROM warehouse.fact_claim
WHERE source_updated_at BETWEEN '2026-06-01' AND '2026-06-30';
