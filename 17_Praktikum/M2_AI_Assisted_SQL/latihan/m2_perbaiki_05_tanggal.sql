-- Latihan M2.3c — Pertanyaan bisnis: "Berapa klaim yang terakhir di-update selama Juni 2026 menurut jam Jakarta?"
-- Kolom source_updated_at bertipe TIMESTAMPTZ. Session database peserta bisa saja memakai zona waktu UTC.
-- TODO: query ini menghasilkan angka yang salah. Perbaiki (zona waktu + batas tanggal). Hapus baris TODO ini.
-- Cek: python 17_Praktikum/cek.py M2   (kolom yang dicek: claims_updated_in_june)
SET LOCAL TIME ZONE 'UTC';
SELECT count(*) AS claims_updated_in_june
FROM warehouse.fact_claim
WHERE source_updated_at BETWEEN '2026-06-01' AND '2026-06-30';
