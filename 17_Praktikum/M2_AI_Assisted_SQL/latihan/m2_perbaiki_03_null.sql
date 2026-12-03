-- Latihan M2.3b — Pertanyaan bisnis: "Berapa klaim yang TIDAK ditolak?" (termasuk klaim yang belum dinilai)
-- Kolom warehouse.fact_claim.decision berisi 'APPROVED', 'REJECTED', atau NULL (belum dinilai).
-- TODO: query ini menghasilkan angka terlalu kecil. Perbaiki. Hapus baris TODO ini setelah selesai.
-- Cek: python 17_Praktikum/cek.py M2   (kolom yang dicek: not_rejected_claims)
SELECT count(*) AS not_rejected_claims
FROM warehouse.fact_claim
WHERE decision <> 'REJECTED';
