-- KUNCI M4.2a — success rate per run_type.
-- Mengapa benar : kolom & urutan sama dengan referensi cek.py (REF_M4); satu baris per run_type, urut run_type.
-- Cara kerja    : count(*) FILTER (WHERE ...) menghitung subset tanpa subquery/CASE; 100.0 (numeric) memaksa
--                 pembagian desimal; NULLIF(count(*), 0) mencegah division by zero; round(..., 1) = 1 desimal.
-- Alasan        : satu kali scan tabel, mudah dibaca on-call, dan sama dengan cara exporter menghitung
--                 msig_pipeline_runs_total per status.
-- Kesalahan umum: 100 * x / y dengan integer → hasil 0 atau terpotong; lupa GROUP BY run_type; nama kolom
--                 berbeda (mis. success_rate) → cek.py gagal di pemeriksaan kolom; menghitung BLOCKED sebagai sukses.
-- Alternatif    : sum(CASE WHEN status = 'SUCCESS' THEN 1 ELSE 0 END) menggantikan FILTER; avg((status = 'SUCCESS')::int)
--                 * 100 juga valid asal dibulatkan 1 desimal (round(...::numeric, 1)).
SELECT run_type,
       count(*)                                     AS total_run,
       count(*) FILTER (WHERE status = 'SUCCESS')   AS run_sukses,
       round(100.0 * count(*) FILTER (WHERE status = 'SUCCESS') / NULLIF(count(*), 0), 1) AS success_rate_pct
FROM monitoring.pipeline_runs
GROUP BY run_type
ORDER BY run_type;
