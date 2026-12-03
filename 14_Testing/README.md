# 14_Testing

```bash
.venv/bin/python -m pytest 14_Testing/tests -q            # 95 passed (15_Execution_Evidence/14_testing/)
.venv/bin/python -m pytest 14_Testing/tests -q -m "not integration"
```

| File | Jenis | Tests |
|---|---|---|
| `test_unit_synthetic.py` | determinism, V1≠V2, issues, V3 drift | 4 |
| `test_unit_security.py` | redaksi, injeksi, pseudonymization, masking | 4 |
| `test_unit_schema_dq.py` | schema drift, rules DQ | 4 |
| `test_unit_ai.py` | structured output, mock label, leakage, as-of features, no look-ahead, confusion | 6 |
| `test_integration_pipeline.py` | idempotency, failed publish → watermark tetap → recovery, watermark guard, permission denied, cardinality exporter (DB nyata) | 8 |
| `test_airflow_dags.py` | DagBag (venv Airflow), struktur & trigger rules main DAG | 2 |
| `test_sql_correctness.py`, `test_sql_secure_metadata.py` | M2 | 16 + 7 |
| `test_streaming_local_log.py`, `test_streaming_debezium_parser.py`, `test_docker_compose_static.py` | streaming & infra statis | 6 + 4 + 7 |
| `test_app_pages.py` | Streamlit AppTest read-only | 27 |

`conftest.py` memaksa `LLM_MODE=OFFLINE_MOCK` (test tidak memanggil API berbayar). Test integrasi memodifikasi data **sintetis** dan sebaiknya tidak dijalankan bersamaan dengan DAG Airflow.
