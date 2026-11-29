"""Smoke tests for the deck engine in a real browser (Brave over CDP). Skipped when Brave or websockets is missing."""
import importlib.util
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT / "presentation" / "tools"
sys.path.insert(0, str(TOOLS))
try:
    import websockets  # noqa: F401
    from cdp import Browser
except ImportError:  # pragma: no cover
    Browser = None

pytestmark = pytest.mark.skipif(Browser is None or not shutil.which("brave-browser"), reason="Brave or websockets not available")
URL = (ROOT / "presentation" / "index.html").as_uri()
ERRS = "window.__errs=[]; addEventListener('error', e => __errs.push(String(e.message))); " \
       "addEventListener('unhandledrejection', e => __errs.push(String(e.reason)));"


async def open_deck(b, query="", viewport=(1920, 1080)):
    await b.viewport(*viewport)
    await b.send("Page.addScriptToEvaluateOnNewDocument", source=ERRS)
    await b.goto(URL + query, settle=1.0)


async def test_loads_from_file_with_no_error_and_all_slides():
    async with Browser(port=9341) as b:
        await open_deck(b)
        assert await b.js("window.__errs.length") == 0
        assert await b.js("window.deck && window.deck.ready") is True
        assert await b.js("document.querySelectorAll('.slide').length") == 14
        assert await b.js("document.querySelectorAll('.slide.on').length") == 1


async def test_arrow_right_advances_and_left_goes_back():
    async with Browser(port=9342) as b:
        await open_deck(b)
        await b.key("ArrowRight", vk=39)
        assert await b.js("window.deck.state.i") == 1
        await b.key("ArrowLeft", vk=37)
        assert await b.js("window.deck.state.i") == 0


async def test_g_opens_index_with_every_slide_and_click_jumps():
    async with Browser(port=9343) as b:
        await open_deck(b)
        await b.key("g")
        assert await b.js("document.body.classList.contains('grid')") is True
        assert await b.js("document.querySelectorAll('#grid button').length") == 14
        await b.js("document.querySelectorAll('#grid button')[4].click()")
        assert await b.js("window.deck.state.i") == 4
        assert await b.js("document.body.classList.contains('grid')") is False


async def test_b_blacks_out_and_toggles_back():
    async with Browser(port=9344) as b:
        await open_deck(b)
        await b.key("b")
        assert await b.js("getComputedStyle(document.getElementById('black')).display") == "block"
        await b.key("b")
        assert await b.js("getComputedStyle(document.getElementById('black')).display") == "none"


async def test_print_mode_shows_every_slide_finished():
    async with Browser(port=9345) as b:
        await open_deck(b, "?print")
        assert await b.js("document.body.classList.contains('print')") is True
        assert await b.js("document.querySelectorAll('.slide.on').length") == 14


async def test_hash_deep_link_opens_that_slide():
    async with Browser(port=9346) as b:
        await b.viewport(1920, 1080)
        await b.goto(URL + "#/7", settle=1.0)
        assert await b.js("window.deck.state.i") == 6


async def test_stage_scales_to_a_small_window():
    async with Browser(port=9347) as b:
        await open_deck(b, viewport=(1366, 768))
        r = await b.js("(() => { const r = document.getElementById('stage').getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)]; })()")
        assert r[0] <= 1366 and r[1] <= 768 and abs(r[0] / r[1] - 16 / 9) < 0.02


async def test_missing_data_key_renders_missing_marker():
    async with Browser(port=9348) as b:
        await open_deck(b)
        await b.js("(() => { const p = document.createElement('p'); p.id='probe'; p.dataset.key='climax.nope.nothing'; document.body.append(p); window.deck.fill(); })()")
        assert await b.js("document.getElementById('probe').textContent") == "MISSING"
        assert await b.js("document.getElementById('probe').classList.contains('missing')") is True


async def test_data_key_fills_from_deck_data_with_format():
    async with Browser(port=9349) as b:
        await open_deck(b)
        await b.js("(() => { const p = document.createElement('p'); p.id='probe'; p.dataset.key='climax.dtap_indirect.rate_both'; p.dataset.fmt='pct:1'; document.body.append(p); window.deck.fill(); })()")
        assert await b.js("document.getElementById('probe').textContent") == "23.3%"
