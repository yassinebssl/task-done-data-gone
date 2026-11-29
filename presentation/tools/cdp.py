"""A tiny Chrome DevTools Protocol driver for the locally installed Brave (Chromium), used instead of Playwright.

Copied from the FootballIQ deck tooling (our own earlier project) and renamed. Playwright is not installed here; Brave
already is and speaks the same protocol. Needs the `websockets` package (in requirements.txt).

Brave runs HEADLESS with a throwaway profile (a temp --user-data-dir), so the user's own Brave profile, cookies and
extensions are never touched, and background networking is switched off. Pages are local (file:// or 127.0.0.1) only.
"""
from __future__ import annotations

import asyncio
import base64
import json
import os
import shutil
import signal
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path

import websockets

BRAVE = shutil.which("brave-browser") or "/usr/bin/brave-browser"


class Browser:
    def __init__(self, port: int = 9333):
        self.port = port
        self.proc = None
        self.ws = None
        self.n = 0
        self.profile = tempfile.mkdtemp(prefix="audit-deck-brave-")

    async def __aenter__(self):
        self.proc = subprocess.Popen(
            [BRAVE, "--headless=new", f"--remote-debugging-port={self.port}", f"--user-data-dir={self.profile}",
             "--no-first-run", "--no-default-browser-check", "--disable-background-networking", "--disable-sync",
             "--disable-component-update", "--disable-extensions", "--hide-scrollbars", "--mute-audio",
             "--force-device-scale-factor=1", "about:blank"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)  # own process group: killed as one
        for _ in range(100):
            try:
                pages = json.load(urllib.request.urlopen(f"http://127.0.0.1:{self.port}/json/list", timeout=1))
                page = next(p for p in pages if p.get("type") == "page")
                break
            except Exception:  # noqa: BLE001 (still starting)
                time.sleep(0.2)
        else:
            raise RuntimeError("Brave did not start")
        self.ws = await websockets.connect(page["webSocketDebuggerUrl"], max_size=64 * 2**20)
        await self.send("Page.enable")
        await self.send("Runtime.enable")
        return self

    async def __aexit__(self, *exc):
        if self.ws:
            await self.ws.close()
        if self.proc:
            try:
                os.killpg(self.proc.pid, signal.SIGTERM)   # the whole tree; terminate() alone leaves renderers running
                self.proc.wait(5)
            except (ProcessLookupError, subprocess.TimeoutExpired):
                try:
                    os.killpg(self.proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
        shutil.rmtree(self.profile, ignore_errors=True)

    async def attach(self, url_part: str, timeout: float = 10):
        """Connect to another page (for example a popup the deck opened) whose URL contains url_part."""
        t0 = time.time()
        while time.time() - t0 < timeout:
            pages = json.load(urllib.request.urlopen(f"http://127.0.0.1:{self.port}/json/list", timeout=2))
            hit = next((p for p in pages if p.get("type") == "page" and url_part in p.get("url", "")), None)
            if hit:
                tab = Tab(await websockets.connect(hit["webSocketDebuggerUrl"], max_size=64 * 2**20))
                await tab.send("Page.enable")
                await tab.send("Runtime.enable")
                return tab
            await asyncio.sleep(0.2)
        raise RuntimeError(f"no page with {url_part!r}")

    async def send(self, method: str, **params):
        self.n += 1
        my = self.n
        await self.ws.send(json.dumps({"id": my, "method": method, "params": params}))
        while True:
            msg = json.loads(await self.ws.recv())
            if msg.get("id") == my:
                if "error" in msg:
                    raise RuntimeError(f"{method}: {msg['error']}")
                return msg.get("result", {})

    async def viewport(self, w: int, h: int, reduced_motion: bool = False):
        await self.send("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=False)
        await self.send("Emulation.setEmulatedMedia", features=[{"name": "prefers-reduced-motion",
                                                                "value": "reduce" if reduced_motion else "no-preference"}])

    async def goto(self, url: str, settle: float = 1.5):
        await self.send("Page.navigate", url=url)
        await self.wait_ready()
        await asyncio.sleep(settle)

    async def wait_ready(self, timeout: float = 20):
        t0 = time.time()
        while time.time() - t0 < timeout:
            if await self.js("document.readyState") == "complete":
                return
            await asyncio.sleep(0.2)

    async def js(self, expr: str):
        r = await self.send("Runtime.evaluate", expression=expr, awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in r:
            raise RuntimeError(f"JS error: {r['exceptionDetails'].get('exception', {}).get('description', r['exceptionDetails'])}")
        return r.get("result", {}).get("value")

    async def key(self, key: str, code: str | None = None, vk: int = 0):
        for t in ("keyDown", "keyUp"):
            await self.send("Input.dispatchKeyEvent", type=t, key=key, code=code or key, windowsVirtualKeyCode=vk,
                            text=key if (t == "keyDown" and len(key) == 1) else "")

    async def screenshot(self, path: Path):
        r = await self.send("Page.captureScreenshot", format="png", captureBeyondViewport=False)
        Path(path).write_bytes(base64.b64decode(r["data"]))

    async def pdf(self, path: Path, width_in: float, height_in: float):
        r = await self.send("Page.printToPDF", paperWidth=width_in, paperHeight=height_in, printBackground=True,
                            marginTop=0, marginBottom=0, marginLeft=0, marginRight=0, preferCSSPageSize=True)
        Path(path).write_bytes(base64.b64decode(r["data"]))


class Tab(Browser):
    """A second page of the same browser; same helpers, no process of its own (the Browser owns and kills it)."""
    def __init__(self, ws):
        self.ws, self.n, self.proc, self.profile = ws, 0, None, None

    async def close(self):
        await self.ws.close()


ARROW = {"ArrowRight": 39, "ArrowLeft": 37}
