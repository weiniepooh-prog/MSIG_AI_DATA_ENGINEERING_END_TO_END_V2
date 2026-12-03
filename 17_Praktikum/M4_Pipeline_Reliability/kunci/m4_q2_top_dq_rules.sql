-- KUNCI M4.2b
SELECT rule_id, table_name, sum(failed_rows) AS total_failed_rows
FROM monitoring.dq_results
WHERE severity IN ('ERROR', 'CRITICAL')
GROUP BY rule_id, table_name
ORDER BY total_failed_rows DESC, rule_id
LIMIT 5;
