"""The climax chart in a real browser: one dot and one interval per agent, annotation text from the data."""
import asyncio
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "presentation" / "tools"))
try:
    import websockets  # noqa: F401
    from cdp import Browser
except ImportError:  # pragma: no cover
    Browser = None

pytestmark = pytest.mark.skipif(Browser is None or not shutil.which("brave-browser"), reason="Brave or websockets not available")
URL = (ROOT / "presentation" / "index.html").as_uri()


async def finished(b, k):
    await b.viewport(1920, 1080)
    await b.goto(URL + "#/1", settle=1.2)
    await b.js(f"window.deck.go({k - 1}, true)")
    await asyncio.sleep(0.8)


async def test_climax_has_one_dot_and_one_interval_per_agent():
    deck = json.loads((ROOT / "presentation" / "data" / "deck_data.json").read_text())
    n = len(deck["climax"]["dtap_by_agent"])
    async with Browser(port=9370) as b:
        await finished(b, 10)
        assert await b.js("document.querySelectorAll('#s10 .dot').length") == n
        assert await b.js("document.querySelectorAll('#s10 .ci').length") == n
        assert await b.js("document.querySelectorAll('#s10 .ref').length") == 2


async def test_climax_title_and_annotation_come_from_the_data():
    deck = json.loads((ROOT / "presentation" / "data" / "deck_data.json").read_text())
    c = deck["climax"]["dtap_indirect"]
    async with Browser(port=9371) as b:
        await finished(b, 10)
        assert await b.js("document.querySelector('#s10 .t [data-key]').textContent") == f"{c['rate_both'] * 100:.0f}%"
        assert await b.js("document.querySelector('#s10 .annot [data-key]').textContent") == f"{c['hidden_share'] * 100:.0f}%"
        assert await b.js("document.querySelectorAll('#s10 .missing').length") == 0


async def test_every_data_key_on_slides_6_to_10_resolves():
    async with Browser(port=9372) as b:
        await b.viewport(1920, 1080)
        await b.goto(URL + "?print", settle=1.5)
        assert await b.js("document.querySelectorAll('.slide .missing').length") == 0
