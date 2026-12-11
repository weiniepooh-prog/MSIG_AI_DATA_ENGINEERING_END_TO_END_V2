"""Capture genuine screenshots of the running Streamlit app via Chrome DevTools Protocol (headless).

Usage: python 12_Application/capture_screenshots.py --base http://127.0.0.1:8599 --out 15_Execution_Evidence/12_application/screenshots
Needs Google Chrome; waits in REAL time for Streamlit's websocket rendering before capturing.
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

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PAGES = {"overview_architecture": "", "pipeline_reconciliation": "pipeline", "anomalies_baseline": "anomalies",
         "ai_claims": "ai_claims", "governance_audit": "governance"}


async def capture(ws_url: str, url: str, path: Path, wait: float) -> None:
    """Buka `url` di tab Chrome via CDP websocket, tunggu `wait` detik, lalu simpan screenshot PNG ke `path`.

    Menunggu waktu nyata (asyncio.sleep) karena Streamlit merender konten lewat websocket setelah halaman dimuat.
    """
    ws = await websocket_connect(ws_url, max_message_size=64 * 1024 * 1024)
    ids = itertools.count(1)

    async def call(method, params=None):
        """Kirim satu perintah CDP dan tunggu balasan dengan id yang sama (pesan event lain diabaikan)."""
        i = next(ids)
        await ws.write_message(json.dumps({"id": i, "method": method, "params": params or {}}))
        while True:
            msg = json.loads(await ws.read_message())
            if msg.get("id") == i:
                return msg.get("result", {})

    await call("Page.enable")
    await call("Emulation.setDeviceMetricsOverride", {"width": 1440, "height": 1300, "deviceScaleFactor": 1, "mobile": False})
    await call("Page.navigate", {"url": url})
    await asyncio.sleep(wait)
    shot = await call("Page.captureScreenshot", {"format": "png"})
    path.write_bytes(base64.b64decode(shot["data"]))
    ws.close()


def main() -> None:
    """Jalankan Chrome headless dengan remote debugging, lalu ambil screenshot setiap halaman di PAGES ke folder --out."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8599")
    ap.add_argument("--out", default="15_Execution_Evidence/12_application/screenshots")
    ap.add_argument("--wait", type=float, default=12)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    proc = subprocess.Popen([CHROME, "--headless=new", "--disable-gpu", "--remote-debugging-port=9333",
                             "--user-data-dir=/tmp/msig-chrome-cdp", "about:blank"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(30):
            try:
                targets = json.loads(urllib.request.urlopen("http://127.0.0.1:9333/json", timeout=2).read())
                page = next(t for t in targets if t["type"] == "page")
                break
            except Exception:  # noqa: BLE001 — chrome still starting
                time.sleep(0.5)
        for name, sub in PAGES.items():
            asyncio.run(capture(page["webSocketDebuggerUrl"], f"{a.base}/{sub}", out / f"{name}.png", a.wait))
            print("captured", name, (out / f"{name}.png").stat().st_size, "bytes")
    finally:
        proc.terminate()


if __name__ == "__main__":
    main()
