-- KUNCI Latihan M2.4 — rentang setengah-terbuka [mulai, mulai+1 hari) dengan zona eksplisit (+07 = Asia/Jakarta).
--
-- Mengapa benar
--   Query awal membungkus kolom ber-index dengan fungsi: (updated_at AT TIME ZONE ...)::date. Planner tidak bisa
--   memakai index ix_claims_updated_at_pk (updated_at, claim_id) dan memilih Seq Scan (non-sargable). Versi ini
--   membiarkan kolom apa adanya dan memindahkan konversi ke konstanta, sehingga planner bisa memakai Index (Only) Scan.
--   Hasilnya identik: "tanggal Jakarta = 15 Juni" sama dengan updated_at di [15 Juni 00:00+07, 16 Juni 00:00+07).
-- Cara pemeriksa menilai
--   cek.py M2 menjalankan query awal dan query ini sebagai msig_source_reader (READ ONLY), membandingkan hasil,
--   lalu memeriksa EXPLAIN (ANALYZE, FORMAT JSON): harus ada "Index" dan tidak ada "Seq Scan".
-- Kesalahan umum peserta
--   - updated_at::date = DATE '2026-06-15': masih fungsi pada kolom, dan zonanya zona session.
--   - Batas akhir <= '2026-06-15 23:59:59+07': melewatkan pecahan detik terakhir.
--   - Menulis EXPLAIN ANALYZE di dalam file final: pemeriksa menambahkan EXPLAIN sendiri sehingga gagal.
-- Alternatif yang valid
--   WHERE updated_at >= (DATE '2026-06-15')::timestamp AT TIME ZONE 'Asia/Jakarta'
--     AND updated_at <  (DATE '2026-06-16')::timestamp AT TIME ZONE 'Asia/Jakarta'
--   (konversi tetap di sisi konstanta). Pada tabel kecil selisih waktu bisa tipis; yang dinilai adalah rencananya.
SELECT count(*) AS claims_updated
FROM source.claims
WHERE updated_at >= TIMESTAMPTZ '2026-06-15 00:00:00+07'
  AND updated_at <  TIMESTAMPTZ '2026-06-16 00:00:00+07';
