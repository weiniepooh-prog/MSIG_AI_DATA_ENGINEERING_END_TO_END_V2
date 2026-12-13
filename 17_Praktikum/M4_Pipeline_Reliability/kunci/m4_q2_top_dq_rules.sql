-- KUNCI M4.2b — 5 rule ERROR/CRITICAL dengan baris gagal terbanyak (lintas semua run).
-- Mengapa benar : filter severity sebelum agregasi, group per rule_id + table_name, urutan tie-break rule_id
--                 membuat hasil deterministik (sama persis dengan REF_M4).
-- Cara kerja    : monitoring.dq_results punya satu baris per rule per run (engine CUSTOM dan GX); sum(failed_rows)
--                 menjumlahkan semua run. Severity yang dipakai adalah severity SETELAH eskalasi (ERROR > 5% → CRITICAL).
-- Alasan        : on-call butuh daftar pendek masalah paling besar untuk dibawa ke pemilik sistem sumber.
--                 Hasil saat ini didominasi rule referential integrity (*_EXISTS: baris anak tanpa induk).
-- Kesalahan umum: lupa tie-break rule_id → urutan baris dengan total sama bisa berbeda; memakai count(*) bukan
--                 sum(failed_rows); filter di HAVING bukan WHERE (hasil sama tetapi lebih lambat); LIMIT sebelum ORDER BY.
-- Alternatif    : WHERE severity <> 'WARNING' AND severity <> 'INFO' memberi hasil sama selama domain severity
--                 hanya INFO/WARNING/ERROR/CRITICAL; FETCH FIRST 5 ROWS ONLY menggantikan LIMIT 5.
SELECT rule_id, table_name, sum(failed_rows) AS total_failed_rows
FROM monitoring.dq_results
WHERE severity IN ('ERROR', 'CRITICAL')
GROUP BY rule_id, table_name
ORDER BY total_failed_rows DESC, rule_id
LIMIT 5;
