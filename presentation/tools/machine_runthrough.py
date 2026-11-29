"""Machine run-through of the deck: press the right arrow through every build step of every slide in a real browser, with the
notes and the presenter popup open, and record steps and wall-clock time. Writes results/rehearsal_machine.json.

This measures slide animation only (each step is capped at 1.2 s by the engine), NOT speech. A human timed rehearsal is separate.
"""
from __future__ import annotations

import asyncio
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cdp import Browser  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
URL = (ROOT / "presentation" / "index.html").as_uri()
SETTLE = 1.35      # engine caps a step at 1.2 s; wait a little longer so the next press steps instead of skipping


async def main() -> int:
    async with Browser(port=9370) as b:
        await b.viewport(1920, 1080)
        await b.send("Page.addScriptToEvaluateOnNewDocument", source="window.__errs=[]; addEventListener('error', e => __errs.push(String(e.message)));")
        await b.goto(URL, settle=2.0)
        await b.key("p", vk=80)
        n = await b.js("window.deck.state.n")
        per_slide, t_all = [], time.time()
        for k in range(n):
            t0 = time.time()
            steps = 1
            await asyncio.sleep(SETTLE)
            while True:
                before = await b.js("JSON.stringify([window.deck.state.i, window.deck.state.step])")
                await b.key("ArrowRight", vk=39)
                await asyncio.sleep(SETTLE)
                after = json.loads(await b.js("JSON.stringify([window.deck.state.i, window.deck.state.step])"))
                if after[0] != k:
                    break
                if after == json.loads(before):       # last slide: nothing left to step
                    break
                steps = after[1]
            per_slide.append({"slide": k + 1, "steps": steps, "seconds": round(time.time() - t0, 1)})
        pres = await b.attach("presenter.html")       # attached late: an idle CDP socket that nobody reads drops on the ping timeout
        errs = await b.js("window.__errs")
        notes_ok = await pres.js("document.querySelector('#say').textContent.length > 0 && !document.querySelector('#say').textContent.includes('MISSING')")
        await pres.close()
    out = {"what": "machine run-through: slide animation and navigation only, not speech", "wait_per_step_s": SETTLE,
           "slides": per_slide, "total_s": round(time.time() - t_all, 1), "script_errors": errs, "presenter_notes_ok": notes_ok}
    (ROOT / "results" / "rehearsal_machine.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out))
    return 1 if errs or not notes_ok else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
