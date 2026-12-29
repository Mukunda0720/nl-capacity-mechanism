"""Screenshots of the top of every dashboard page with headless Chrome over the DevTools protocol.

Needs the app running locally (streamlit run app/streamlit_app.py, port 8501) and Chrome installed.
Run: python scripts/screens.py [chrome.exe path]
Writes report/figures/dashboard/*.png, all in Technical mode.
"""
from __future__ import annotations

import asyncio
import base64
import io
import json
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from PIL import Image
from tornado.websocket import websocket_connect

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "report" / "figures" / "dashboard"
BASE = "http://localhost:8501"
CHROME = sys.argv[1] if len(sys.argv) > 1 else r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PORT = 9333
WIDTH = 1440
TECH = "Technical Deep-Dive"
# Kept height of each picture in pixels: the first one or two sections, so that it stays readable in the report.
KEEP = {"0_story": 1505, "1_auction_lab": 1790, "2_demand_grid": 1575, "3_fairness_flex": 1875}
SHOTS = [("0_story", "", TECH), ("1_auction_lab", "auction-lab", TECH), ("2_demand_grid", "demand-grid", TECH),
         ("3_fairness_flex", "fairness-flex", TECH)]

WAIT_JS = """(() => {
  const run = document.querySelector('[data-testid="stStatusWidget"]');
  const sk = document.querySelectorAll('[data-testid="stSkeleton"]').length;
  const plots = document.querySelectorAll('.js-plotly-plot').length;
  return JSON.stringify({running: !!run, skeleton: sk, plots: plots,
                         h: (document.querySelector('[data-testid="stMain"]') || document.body).scrollHeight});
})()"""


class CDP:
    def __init__(self, ws):
        self.ws, self.i = ws, 0

    async def call(self, method, **params):
        self.i += 1
        mid = self.i
        await self.ws.write_message(json.dumps({"id": mid, "method": method, "params": params}))
        while True:
            msg = json.loads(await self.ws.read_message())
            if msg.get("id") == mid:
                if "error" in msg:
                    raise RuntimeError(msg["error"])
                return msg.get("result", {})

    async def js(self, expr):
        r = await self.call("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=True)
        return r.get("result", {}).get("value")


async def settle(c: CDP, min_wait=6.0, timeout=60.0):
    t0 = time.time()
    await asyncio.sleep(min_wait)
    stable, last = 0, None
    while time.time() - t0 < timeout:
        s = json.loads(await c.js(WAIT_JS))
        key = (s["plots"], s["h"])
        if not s["running"] and s["skeleton"] == 0 and key == last:
            stable += 1
            if stable >= 3:
                return s
        else:
            stable = 0
        last = key
        await asyncio.sleep(1.0)
    return s


async def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    prof = tempfile.mkdtemp(prefix="cdp_")
    proc = subprocess.Popen([CHROME, "--headless=new", f"--remote-debugging-port={PORT}", f"--user-data-dir={prof}",
                             f"--window-size={WIDTH},1000", "--hide-scrollbars", "--force-device-scale-factor=1",
                             "about:blank"])
    try:
        for _ in range(50):
            try:
                tabs = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json").read())
                ws_url = next(t for t in tabs if t["type"] == "page")["webSocketDebuggerUrl"]
                break
            except Exception:
                time.sleep(0.3)
        c = CDP(await websocket_connect(ws_url, max_message_size=200 * 2**20))
        await c.call("Page.enable")
        await c.call("Runtime.enable")
        for name, path, click in SHOTS:
            await c.call("Emulation.setDeviceMetricsOverride", width=WIDTH, height=1000, deviceScaleFactor=1, mobile=False)
            await c.call("Page.navigate", url=f"{BASE}/{path}")
            await settle(c)
            if click:
                ok = await c.js(f"""(() => {{ const b = [...document.querySelectorAll('button, label')]
                    .find(x => x.innerText.trim() === {json.dumps(click)}); if (b) {{ b.click(); return true; }} return false; }})()""")
                if not ok:
                    raise RuntimeError(f"control {click!r} not found")
                await settle(c, 4.0)
            # Streamlit scrolls inside its main container: grow the viewport to the content height
            for _ in range(3):
                h = int(await c.js("Math.max(document.querySelector('[data-testid=\"stMain\"]').scrollHeight, "
                                   "document.querySelector('[data-testid=\"stAppViewContainer\"]').scrollHeight)"))
                await c.call("Emulation.setDeviceMetricsOverride", width=WIDTH, height=h + 40, deviceScaleFactor=1,
                             mobile=False)
                await asyncio.sleep(2.5)
            await settle(c, 1.0)
            shot = await c.call("Page.captureScreenshot", format="png", captureBeyondViewport=False)
            img = Image.open(io.BytesIO(base64.b64decode(shot["data"])))
            img.crop((0, 0, img.width, min(KEEP[name], img.height))).save(OUT / f"{name}.png", optimize=True)
            print(name, h)
    finally:
        proc.terminate()


if __name__ == "__main__":
    asyncio.run(main())
