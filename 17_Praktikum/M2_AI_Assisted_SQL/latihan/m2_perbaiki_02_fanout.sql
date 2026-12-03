-- Latihan M2.3a — Pertanyaan bisnis: "Total klaim (claimed_amount) dan total premi yang berhasil dibayar
--                  (payment_status = 'SUCCESS') per product_line."
-- Query di bawah dibuat oleh AI dan TERLIHAT benar, tetapi total klaimnya jauh terlalu besar.
-- TODO: temukan penyebabnya (lihat grain tabel fakta) lalu tulis ulang query-nya. Hapus baris TODO ini setelah selesai.
-- Cek: python 17_Praktikum/cek.py M2   (kolom yang dicek: total_claimed, dijumlahkan semua baris)
SELECT pr.product_line,
       sum(f.claimed_amount) AS total_claimed,
       sum(pay.paid_amount)  AS total_paid
FROM warehouse.fact_claim f
JOIN warehouse.fact_premium_payment pay ON pay.policy_key = f.policy_key
JOIN warehouse.dim_product pr ON pr.product_key = f.product_key
WHERE pay.payment_status = 'SUCCESS'
GROUP BY pr.product_line
ORDER BY pr.product_line;
