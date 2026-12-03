# Library Reference

Versi: `requirements.txt` (range/pin), versi aktual terkunci di `requirements.lock.txt`; Airflow di `requirements-airflow.txt` (constraints resmi 2.10.5 / Python 3.11).

| Library | Versi terpasang | Dipakai di | Alasan |
|---|---|---|---|
| pandas | 2.1.4 | seluruh pipeline | transform, profiling; dibatasi `<2.2` oleh GX 1.x |
| numpy | 1.26.4 | generator, fitur | vectorized synthetic data |
| pyarrow | 17.0.0 | `msig_de/etl.py` | landing zone Parquet per run |
| SQLAlchemy | 2.0.36 | `msig_de/db.py`, metadata extractor | engine, Inspector, transaksi |
| psycopg2-binary | 2.9.10 | driver PostgreSQL | `COPY` bulk load (`copy_expert`) |
| python-dotenv | 1.0.1 | `msig_de/config.py` | secrets dari `.env` lokal |
| PyYAML | 6.0.2 | config, prompts pairs | `config.yaml` |
| pydantic | 2.10.6 | `msig_de/llm.py` | validasi structured output LLM (`DiagnosisModel`) |
| scikit-learn | 1.5.2 | anomaly/risk | IsolationForest, LogisticRegression, RandomForest, metrics |
| joblib | 1.4.2 | model registry | serialisasi artifact (+ verifikasi SHA-256 sebelum load) |
| scipy | 1.14.1 (terpasang; lock file masih mencatat 1.15.3) | statistik | dependency sklearn/ydata |
| ydata-profiling | 4.16.1 | `step08_profile_data.py` | HTML profiling minimal/full |
| setuptools | `<81` | — | ydata 4.16 masih `import pkg_resources` |
| great_expectations | 1.6.4 | `msig_de/gx_suite.py` | expectation suites batch-level (ephemeral context) |
| prometheus-client | 0.21.1 | `msig_de/exporter.py` | custom collector `/metrics` |
| requests | 2.32.3 | OpenRouter REST, Airflow REST, health checks | |
| anthropic | 2.16.0 | `msig_de/llm.py::_call_anthropic` | provider Claude (resmi SDK); tidak dieksekusi (tanpa key) |
| streamlit | 1.49.1 | `12_Application/` | demo UI (telemetry dimatikan: `.streamlit/config.toml`) |
| matplotlib | 3.9.4 | plot anomali | `outputs/anomaly/anomaly_detection_plot.png` |
| sqlparse, tabulate | 0.5.3, 0.9.0 | M2 tooling | |
| pytest | 8.3.4 | `14_Testing/` | |
| apache-airflow[postgres] | 2.10.5 (+ providers-postgres 6.0.0, gunicorn 23.0.0) | `.venv-airflow` | orchestration; `PostgresHook` untuk branch gate |
| confluent-kafka | — (komentar opsional di requirements) | `streaming/kafka_client.py` | KAFKA mode, tidak dieksekusi |

Tools non-Python: PostgreSQL 16.14, Prometheus 3.16.0 (`promtool` untuk validasi rules), Grafana 13.3.2.
