-- KUNCI M4.2a — FILTER menghitung subset tanpa subquery; NULLIF mencegah pembagian dengan nol.
SELECT run_type,
       count(*)                                     AS total_run,
       count(*) FILTER (WHERE status = 'SUCCESS')   AS run_sukses,
       round(100.0 * count(*) FILTER (WHERE status = 'SUCCESS') / NULLIF(count(*), 0), 1) AS success_rate_pct
FROM monitoring.pipeline_runs
GROUP BY run_type
ORDER BY run_type;
