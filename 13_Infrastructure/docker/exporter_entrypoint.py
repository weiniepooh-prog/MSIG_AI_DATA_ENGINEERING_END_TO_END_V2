"""Container entrypoint for the Prometheus exporter.

The native exporter (msig_de.exporter.main) binds 127.0.0.1 — correct on a laptop, unreachable from the
Prometheus container. Inside Docker we register the SAME collector and bind 0.0.0.0 (port published only
to 127.0.0.1 on the host by docker-compose.yml).
"""
import time

from prometheus_client import start_http_server
from prometheus_client.core import REGISTRY

from msig_de.exporter import PipelineCollector

REGISTRY.register(PipelineCollector())
start_http_server(9108, addr="0.0.0.0")
while True:
    time.sleep(3600)
