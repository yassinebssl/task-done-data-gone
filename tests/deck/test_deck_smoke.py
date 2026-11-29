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


async def test_arrow_right_steps_through_builds_then_slides_and_left_goes_back():
    import asyncio
    async with Browser(port=9342) as b:
        await open_deck(b)
        await asyncio.sleep(2.0)                      # let the entrance finish
        assert await b.js("JSON.stringify(window.deck.state)") == '{"i":0,"step":1,"n":14}'
        await b.key("ArrowRight", vk=39)               # slide 1 has two build steps
        await asyncio.sleep(1.5)
        assert await b.js("JSON.stringify([window.deck.state.i, window.deck.state.step])") == "[0,2]"
        await b.key("ArrowRight", vk=39)               # last step done: next slide
        await asyncio.sleep(0.5)
        assert await b.js("window.deck.state.i") == 1
        await b.key("ArrowLeft", vk=37)                # back onto slide 1, shown finished
        assert await b.js("JSON.stringify([window.deck.state.i, window.deck.state.step])") == "[0,2]"


async def test_cdp_leaves_no_browser_process_behind():
    import subprocess
    async with Browser(port=9340) as b:
        await b.goto("about:blank", settle=0.2)
    import asyncio
    left = ["?"]
    for _ in range(25):                               # the tree needs a moment to die under load
        left = subprocess.run(["pgrep", "-f", "remote-debugging-port=9340"], capture_output=True, text=True).stdout.split()
        if not left:
            break
        await asyncio.sleep(0.2)
    assert left == []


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


async def test_charts_flow_draws_nodes_and_edges_and_dots_ci_one_dot_per_row():
    async with Browser(port=9350) as b:
        await open_deck(b)
        r = await b.js("""(() => {
          const host = document.createElement('div'); document.body.append(host);
          Charts.flow(host, [{id:'a',label:'A',x:200,y:100},{id:'b',label:'B',x:600,y:100,kind:'flag'}], [{from:'a',to:'b',kind:'taint',label:'x'}]);
          Charts.dotsCI(host, [{label:'m1',value:.2,lo:.1,hi:.3},{label:'m2',value:.4,lo:.3,hi:.5}], {});
          return [host.querySelectorAll('.node').length, host.querySelectorAll('.edge').length, host.querySelectorAll('.dot').length, host.querySelectorAll('.ci').length];
        })()""")
        assert r == [2, 1, 2, 2]
