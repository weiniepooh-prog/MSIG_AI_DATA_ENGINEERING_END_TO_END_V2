-- KUNCI M4.2c — umur watermark per tabel (jam).
-- Mengapa benar : umur dihitung dari committed_at (kapan pipeline terakhir sukses memajukan watermark), sama dengan
--                 metrik exporter msig_watermark_age_seconds; cek.py memberi toleransi 0.2 jam karena now() bergeser.
-- Cara kerja    : now() - committed_at = interval; extract(epoch FROM interval) = detik; / 3600 = jam;
--                 ::numeric diperlukan karena round(x, 1) di PostgreSQL tidak menerima double precision.
-- Alasan        : last_updated_at adalah posisi data source (bisa lama untuk tabel yang jarang berubah, mis. products),
--                 jadi BUKAN ukuran kesehatan pipeline. committed_at selalu diperbarui setiap run sukses.
-- Kesalahan umum: memakai last_updated_at → umur ratusan hari untuk tabel master; lupa ::numeric → error
--                 "function round(double precision, integer) does not exist"; membagi 60 (menit) bukan 3600.
-- Alternatif    : round((extract(epoch FROM age(now(), committed_at)) / 3600)::numeric, 1) — age() aman di sini
--                 karena extract(epoch) mengubah interval total ke detik.
SELECT table_name,
       last_updated_at,
       round((extract(epoch FROM now() - committed_at) / 3600)::numeric, 1) AS umur_jam
FROM monitoring.watermarks
ORDER BY table_name;
