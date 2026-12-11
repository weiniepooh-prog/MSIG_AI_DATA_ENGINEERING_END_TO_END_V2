"""Capture genuine screenshots of the running tools (Grafana, Prometheus, Airflow) via headless Chrome (CDP).

Output : 15_Execution_Evidence/screenshots/<name>.png
Needs  : Google Chrome; running services (observability.sh start, airflow.sh start).
Airflow: logs in through the login form with AIRFLOW_ADMIN_PASSWORD from .env (sent only to the local browser).
Command: python 13_Infrastructure/capture_tool_screenshots.py [--airflow-run-id RUN_ID]
"""
from __future__ import annotations

import argparse
import asyncio
import base64
import itertools
import json
import subprocess
import time
import urllib.request
from pathlib import Path

from tornado.websocket import websocket_connect

from msig_de.config import PATHS, env

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
OUT = PATHS.evidence / "screenshots"
G = "http://127.0.0.1:3000/d/{uid}?orgId=1&kiosk"


async def session(ws_url):
    """Buka koneksi websocket CDP ke satu tab Chrome dan kembalikan fungsi `call(method, params)` untuk mengirim perintah."""
    ws = await websocket_connect(ws_url, max_message_size=128 * 1024 * 1024)
    ids = itertools.count(1)

    async def call(method, params=None):
        """Kirim satu perintah CDP dan tunggu balasan dengan id yang sama (pesan event lain diabaikan)."""
        i = next(ids)
        await ws.write_message(json.dumps({"id": i, "method": method, "params": params or {}}))
        while True:
            msg = json.loads(await ws.read_message())
            if msg.get("id") == i:
                return msg.get("result", {})
    return call


async def shoot(call, url, path, wait, height=1300, js_before=None):
    """Navigasi ke `url`, tunggu `wait` detik, lalu simpan screenshot PNG selebar 1600 px ke `path`.

    Bila `js_before` diisi, JavaScript itu dijalankan dulu (lalu menunggu lagi) sebelum screenshot diambil.
    """
    await call("Emulation.setDeviceMetricsOverride", {"width": 1600, "height": height, "deviceScaleFactor": 1, "mobile": False})
    await call("Page.navigate", {"url": url})
    await asyncio.sleep(wait)
    if js_before:
        await call("Runtime.evaluate", {"expression": js_before})
        await asyncio.sleep(wait)
    shot = await call("Page.captureScreenshot", {"format": "png"})
    path.write_bytes(base64.b64decode(shot["data"]))
    print("saved", path.relative_to(PATHS.root))


async def main_async(run_id: str | None):
    """Ambil screenshot dashboard Grafana, halaman Prometheus, dan Airflow ke 15_Execution_Evidence/screenshots.

    Login Airflow dilakukan lewat requests (CSRF token + form), lalu cookie sesinya diberikan ke Chrome;
    password hanya diambil dari .env dan dikirim ke server lokal. `run_id` opsional memilih DAG run di Airflow.
    """
    OUT.mkdir(parents=True, exist_ok=True)
    proc = subprocess.Popen([CHROME, "--headless=new", "--disable-gpu", "--remote-debugging-port=9333",
                             "--user-data-dir=/tmp/msig_chrome_profile", "about:blank"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(40):
            try:
                tabs = json.loads(urllib.request.urlopen("http://127.0.0.1:9333/json").read())
                ws_url = next(t["webSocketDebuggerUrl"] for t in tabs if t["type"] == "page")
                break
            except Exception:  # noqa: BLE001
                time.sleep(0.5)
        call = await session(ws_url)
        await call("Page.enable")
        for name, uid in [("grafana_01_pipeline_overview", "msig-pipeline-overview"), ("grafana_02_data_quality", "msig-data-quality"),
                          ("grafana_03_anomalies", "msig-anomalies"), ("grafana_04_freshness_reliability", "msig-freshness-reliability"),
                          ("grafana_05_ai_incidents", "msig-ai-incidents")]:
            await shoot(call, G.format(uid=uid), OUT / f"{name}.png", 12, height=1500)
        await shoot(call, "http://127.0.0.1:9090/targets", OUT / "prometheus_targets.png", 5, height=900)
        await shoot(call, "http://127.0.0.1:9090/alerts", OUT / "prometheus_alerts.png", 5, height=1400)
        q = urllib.request.quote('msig_batch_metric{metric="claim_count"}')
        await shoot(call, f"http://127.0.0.1:9090/query?g0.expr={q}&g0.tab=table", OUT / "prometheus_query.png", 6, height=800)
        # Airflow: log in with an HTTP session (CSRF token + form), then hand the session cookie to Chrome
        import re

        import requests
        hs = requests.Session()
        page = hs.get("http://127.0.0.1:8080/login/", timeout=10).text
        token = re.search(r'name="csrf_token" type="hidden" value="([^"]+)"', page).group(1)
        hs.post("http://127.0.0.1:8080/login/", data={"csrf_token": token, "username": "admin",
                                                       "password": env("AIRFLOW_ADMIN_PASSWORD", required=True)}, timeout=10)
        await call("Network.enable")
        for c in hs.cookies:
            await call("Network.setCookie", {"name": c.name, "value": c.value, "domain": "127.0.0.1", "path": "/"})
        await shoot(call, "http://127.0.0.1:8080/home", OUT / "airflow_dags_list.png", 6, height=900)
        dag = "msig_04_main_ai_pipeline"
        rid = f"&dag_run_id={urllib.request.quote(run_id)}" if run_id else ""
        await shoot(call, f"http://127.0.0.1:8080/dags/{dag}/grid?tab=graph{rid}", OUT / "airflow_main_dag_graph.png", 10, height=1300)
        await shoot(call, f"http://127.0.0.1:8080/dags/{dag}/grid?{rid.lstrip('&')}", OUT / "airflow_main_dag_grid.png", 10, height=1300)
    finally:
        proc.terminate()


def main():
    """Entry point CLI: baca --airflow-run-id lalu jalankan main_async()."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--airflow-run-id")
    asyncio.run(main_async(ap.parse_args().airflow_run_id))


if __name__ == "__main__":
    main()
