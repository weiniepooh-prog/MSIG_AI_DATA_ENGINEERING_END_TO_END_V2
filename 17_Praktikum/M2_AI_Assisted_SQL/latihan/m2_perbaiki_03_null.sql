-- Latihan M2.3b — Pertanyaan bisnis: "Berapa klaim yang TIDAK ditolak?" (termasuk klaim yang belum dinilai)
-- Kolom warehouse.fact_claim.decision berisi 'APPROVED', 'REJECTED', atau NULL (belum dinilai).
--
-- TODO M2.3-02
-- Tujuan: memperbaiki query yang menghasilkan angka terlalu kecil.
-- Input: warehouse.fact_claim.decision.
-- Expected behavior: klaim dengan decision NULL ikut dihitung sebagai "tidak ditolak".
-- Expected output: satu baris, kolom not_rejected_claims (alias jangan diubah).
-- Constraint: satu statement SELECT.
-- Hint: apa hasil ekspresi  NULL <> 'REJECTED'  di SQL? TRUE, FALSE, atau yang lain?
-- Tes: python 17_Praktikum/jalankan_sql.py 17_Praktikum/M2_AI_Assisted_SQL/latihan/m2_perbaiki_03_null.sql --tampil
-- Cek: python 17_Praktikum/cek.py M2   (kolom yang dicek: not_rejected_claims)
-- Hapus blok TODO ini setelah selesai.
SELECT count(*) AS not_rejected_claims
FROM warehouse.fact_claim
WHERE decision <> 'REJECTED';
