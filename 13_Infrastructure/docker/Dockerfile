# Python application image (pipeline scripts, exporter, Streamlit). Linux venv at /opt/msig/.venv so the
# Airflow DAGs' "$PROJECT/.venv/bin/python" path resolves inside containers too.
FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PATH=/opt/msig/.venv/bin:$PATH
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*
WORKDIR /opt/msig
COPY requirements.txt pyproject.toml ./
COPY msig_de ./msig_de
RUN python -m venv /opt/msig/.venv && /opt/msig/.venv/bin/pip install --no-cache-dir -r requirements.txt \
    && /opt/msig/.venv/bin/pip install --no-cache-dir -e .
RUN useradd --create-home --uid 10001 msig && chown -R msig /opt/msig
USER msig
CMD ["python", "-c", "print('msig-ai-de app image: choose a command in docker-compose.yml')"]
