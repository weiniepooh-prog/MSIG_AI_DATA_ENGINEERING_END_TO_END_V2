-- Latihan M2.3a — Pertanyaan bisnis: "Total klaim (claimed_amount) dan total premi yang berhasil dibayar
--                  (payment_status = 'SUCCESS') per product_line."
-- Query di bawah dibuat oleh AI dan TERLIHAT benar, tetapi total klaimnya jauh terlalu besar.
--
-- TODO M2.3-01
-- Tujuan: menemukan penyebab total_claimed membengkak tanpa error, lalu menulis ulang query.
-- Input: warehouse.fact_claim (1 baris per klaim), warehouse.fact_premium_payment (1 baris per pembayaran),
--        warehouse.dim_product.
-- Expected behavior: total_claimed per product_line, dijumlahkan semua baris, sama dengan total claimed_amount
--                    seluruh fact_claim.
-- Expected output: kolom product_line, total_claimed, total_paid (alias jangan diubah).
-- Constraint: satu statement SELECT (boleh WITH); schema warehouse saja.
-- Hint: hitung berapa baris pembayaran yang ikut ter-join untuk SATU klaim. Apa akibatnya pada sum()?
-- Tes: python 17_Praktikum/jalankan_sql.py 17_Praktikum/M2_AI_Assisted_SQL/latihan/m2_perbaiki_02_fanout.sql --tampil
-- Cek: python 17_Praktikum/cek.py M2   (kolom yang dicek: total_claimed, dijumlahkan semua baris)
-- Hapus blok TODO ini setelah selesai.
SELECT pr.product_line,
       sum(f.claimed_amount) AS total_claimed,
       sum(pay.paid_amount)  AS total_paid
FROM warehouse.fact_claim f
JOIN warehouse.fact_premium_payment pay ON pay.policy_key = f.policy_key
JOIN warehouse.dim_product pr ON pr.product_key = f.product_key
WHERE pay.payment_status = 'SUCCESS'
GROUP BY pr.product_line
ORDER BY pr.product_line;
