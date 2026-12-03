-- KUNCI M4.2c — extract(epoch FROM interval) = detik; /3600 = jam. Metrik exporter msig_watermark_age_seconds
-- menghitung hal yang sama untuk Prometheus.
SELECT table_name,
       last_updated_at,
       round((extract(epoch FROM now() - committed_at) / 3600)::numeric, 1) AS umur_jam
FROM monitoring.watermarks
ORDER BY table_name;
