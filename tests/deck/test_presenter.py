"""Task 7: notes data, talk timer marks and the presenter window kept in sync with the deck."""
import asyncio
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PRES = ROOT / "presentation"
sys.path.insert(0, str(PRES / "tools"))
try:
    import websockets  # noqa: F401
    from cdp import Browser
except ImportError:  # pragma: no cover
    Browser = None

needs_node = pytest.mark.skipif(not shutil.which("node"), reason="node not available")
needs_brave = pytest.mark.skipif(Browser is None or not shutil.which("brave-browser"), reason="Brave or websockets missing")
URL = (PRES / "index.html").as_uri()


def node(expr: str):
    """Evaluate a JS expression with window.NOTES, TalkTimer and TalkText loaded; return the JSON result."""
    code = ("global.window = global; require(%r); require(%r);" % (str(PRES / "data" / "notes.js"), str(PRES / "js" / "timer.js"))
            + "console.log(JSON.stringify(%s))" % expr)
    out = subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def slide_ids():
    import re
    return re.findall(r'<section class="slide" id="(s\d+)"', (PRES / "index.html").read_text(encoding="utf-8"))


@needs_node
def test_notes_cover_every_slide_and_minutes_sum_to_13():
    notes = node("window.NOTES")
    assert sorted(notes) == sorted(slide_ids())
    for sid, n in notes.items():
        assert n["speaker"] in ("Anes", "Yassine", "Both"), sid
        assert n["say"].strip() and n["block"], sid
    assert 12.5 <= sum(n["minutes"] for n in notes.values()) <= 13.5


@needs_node
def test_blocks_follow_the_timing_table():
    got = {b["id"]: b["minutes"] for b in node("TalkTimer.blocks(window.NOTES)")}
    assert got == {"hook": 1.0, "record": 1.5, "rising": 3.0, "climax": 1.5, "council": 1.5, "demo": 3.0, "resolution": 1.5}


@needs_node
@pytest.mark.parametrize("seconds,block,state", [
    (20, "hook", "ok"), (35, "hook", "amber"), (59, "hook", "amber"), (74, "hook", "amber"), (76, "hook", "red"),
    (100, "record", "ok"), (150, "record", "amber")])
def test_timer_marks_match_plan(seconds, block, state):
    assert node(f"TalkTimer.phaseAt({seconds}, {block!r})")["state"] == state


@needs_node
def test_timer_turns_red_at_the_hard_limit_whatever_the_block():
    assert node("TalkTimer.phaseAt(901, 'resolution')")["state"] == "red"


@needs_node
def test_note_placeholders_fill_from_deck_and_missing_stays_visible():
    out = node("[TalkText.fill('a {{x.y|pct:1}} b {{x.n|int}} c {{x.nope|int}}', {x: {y: 0.2329, n: 17608}})]")[0]
    assert out == "a 23.3% b 17,608 c MISSING(x.nope)"


@needs_node
def test_every_note_placeholder_resolves_against_deck_data():
    deck = json.loads((PRES / "data" / "deck_data.json").read_text())
    notes = node("window.NOTES")
    import re
    missing = []
    for sid, n in notes.items():
        for key in re.findall(r"\{\{\s*([\w.\-]+)", n["say"]):
            cur = deck
            for part in key.split("."):
                cur = cur[int(part)] if isinstance(cur, list) else (cur or {}).get(part)
            if cur is None:
                missing.append((sid, key))
    assert not missing, missing


@needs_brave
async def test_presenter_syncs_slide_over_the_opener_bridge_and_buttons_drive_the_deck():
    async with Browser(port=9343) as b:
        await b.viewport(1920, 1080)
        await b.goto(URL, settle=2.0)
        await b.key("p", vk=80)                                   # opens presenter.html as a popup
        p = await b.attach("presenter.html")
        await asyncio.sleep(1.5)
        assert "Slide 01 of 14" in await p.js("document.querySelector('#meta').textContent")
        assert "Both" in await p.js("document.querySelector('#meta').textContent")
        assert await p.js("document.querySelector('#say').textContent.length") > 40
        assert "MISSING" not in await p.js("document.querySelector('#say').textContent")
        await b.key("ArrowRight", vk=39); await asyncio.sleep(1.5)     # step 2 of slide 1
        await b.key("ArrowRight", vk=39); await asyncio.sleep(1.0)     # slide 2
        assert "Slide 02 of 14" in await p.js("document.querySelector('#meta').textContent")
        assert await p.js("document.querySelector('#now-title').textContent.length") > 10    # slide title came over
        await asyncio.sleep(2.5)                                    # let the entrance finish: Next during an animation only skips it
        before = await b.js("JSON.stringify([window.deck.state.i, window.deck.state.step])")
        await p.js("document.querySelector('#b-next').click()"); await asyncio.sleep(1.2)
        assert await b.js("JSON.stringify([window.deck.state.i, window.deck.state.step])") != before   # a click in the presenter moves the main deck
        await p.close()


@needs_brave
async def test_previews_are_embeds_without_chrome_and_finished():
    async with Browser(port=9344) as b:
        await b.viewport(1920, 1080)
        await b.goto(URL + "?embed#/10", settle=2.0)
        assert await b.js("document.body.classList.contains('embed')") is True
        assert await b.js("window.deck.state.i") == 9
        assert await b.js("getComputedStyle(document.querySelector('#notes')).display") == "none"


@needs_brave
async def test_popup_blocked_falls_back_to_the_notes_strip_with_n():
    async with Browser(port=9345) as b:
        await b.viewport(1920, 1080)
        await b.goto(URL, settle=2.0)
        await b.key("n", vk=78)
        assert await b.js("document.body.classList.contains('notes')") is True
        txt = await b.js("document.querySelector('#notes').textContent")
        assert "Anes" in txt and len(txt) > 60
