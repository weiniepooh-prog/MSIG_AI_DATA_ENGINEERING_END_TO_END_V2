-- KUNCI Latihan M2.4 — rentang setengah-terbuka [mulai, mulai+1 hari) dengan zona eksplisit (+07 = Asia/Jakarta).
-- Tidak ada fungsi yang membungkus kolom → planner bisa memakai index (Index Only Scan).
SELECT count(*) AS claims_updated
FROM source.claims
WHERE updated_at >= TIMESTAMPTZ '2026-06-15 00:00:00+07'
  AND updated_at <  TIMESTAMPTZ '2026-06-16 00:00:00+07';
