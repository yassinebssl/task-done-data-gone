"""Quality gates for the deck, run on the installed Brave through tools/cdp.py. Adapted from the FootballIQ deck tooling.

  .venv/bin/python presentation/tools/qa_deck.py [--url file:///.../index.html] [--pdf]

For every slide, shown finished, at 1366x768 and 1920x1080 it reports:
  - overflow: an element sticking out of its slide sheet
  - tiny text: visible text rendered under MIN_PX (in stage pixels, SVG text measured through its screen matrix)
  - clipped: a text box whose content is cut off by overflow: hidden
  - missing: a MISSING marker (a data key that did not resolve)
  - console / script errors
It also lists every network request that is not file: or data: (the deck must work offline).
--pdf prints ?print to presentation/slides.pdf and checks that the page count equals the slide count.
Exit code is 1 when anything was found. Screenshots go to presentation/qa/<width>/NN.png (git-ignored).
The page under test needs window.deck.go(k, true) and window.deck.state.n (our engine provides both).
"""
from __future__ import annotations

import argparse
import asyncio
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cdp import Browser  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
QA = ROOT / "qa"
MIN_PX = 20

CHECK_JS = r"""((minPx) => {
  const slide = document.querySelector('.slide.on');
  const stage = document.getElementById('stage') || document.body;
  const scale = stage.getBoundingClientRect().width / 1920 || 1;
  const box = slide.getBoundingClientRect();
  const out = { overflow: [], tiny: [], clipped: [], missing: [] };
  const vis = (el) => { const cs = getComputedStyle(el); return cs.visibility !== 'hidden' && cs.display !== 'none' && Number(cs.opacity) > 0.05; };
  const label = (el) => `${el.tagName.toLowerCase()}.${String(el.className.baseVal ?? el.className)}`.slice(0, 50);
  for (const el of slide.querySelectorAll('*')) {
    if (!vis(el) || el.closest('[aria-hidden="true"]') && !el.closest('svg')) continue;
    const r = el.getBoundingClientRect();
    if (!r.width && !r.height) continue;
    if (!el.closest('.allow-overflow') && (r.right > box.right + 2 || r.bottom > box.bottom + 2 || r.left < box.left - 2 || r.top < box.top - 2))
      out.overflow.push(label(el) + ` ${Math.round(r.right - box.right)}/${Math.round(r.bottom - box.bottom)}`);
    const own = [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
    if (!own) continue;
    let px = parseFloat(getComputedStyle(el).fontSize);
    const ctm = el instanceof SVGElement && el.getScreenCTM ? el.getScreenCTM() : null;
    px = ctm ? px * Math.hypot(ctm.a, ctm.b) : px * scale;
    px = px / scale;                                           // stage pixels
    if (px < minPx - 0.1) out.tiny.push(`${label(el)} ${px.toFixed(1)}px "${el.textContent.trim().slice(0, 28)}"`);
    if (!(el instanceof SVGElement) && getComputedStyle(el).overflow === 'hidden' && (el.scrollWidth > el.clientWidth + 2 || el.scrollHeight > el.clientHeight + 2))
      out.clipped.push(el.textContent.trim().slice(0, 40));
    if (/\bMISSING\b/.test(el.textContent) && !el.children.length) out.missing.push(label(el));
  }
  return out;
})"""


async def scan(b: Browser, url: str, min_px: int = MIN_PX, shots: Path | None = None, sizes=((1366, 768), (1920, 1080))):
    """Return (findings, requests_outside_file). findings is a list of 'WxH slide NN kind: detail' strings."""
    findings: list[str] = []
    await b.send("Page.addScriptToEvaluateOnNewDocument",
                 source="window.__errs=[]; addEventListener('error', e => __errs.push(String(e.message))); "
                        "addEventListener('unhandledrejection', e => __errs.push(String(e.reason)));")
    for w, h in sizes:
        await b.viewport(w, h)
        await b.goto(url, settle=2.0)
        n = await b.js("window.deck.state.n")
        for k in range(n):
            await b.js(f"window.deck.go({k}, true)")
            await asyncio.sleep(0.4)
            res = await b.js(f"({CHECK_JS})({min_px})")
            if shots:
                (shots / str(w)).mkdir(parents=True, exist_ok=True)
                await b.screenshot(shots / str(w) / f"{k + 1:02d}.png")
            for kind, items in res.items():
                for it in items:
                    findings.append(f"{w}x{h} slide {k + 1:02d} {kind}: {it}")
        for e in await b.js("window.__errs"):
            findings.append(f"{w}x{h} script error: {e}")
    urls = await b.js("performance.getEntriesByType('resource').map(e => e.name)")
    outside = [u for u in urls if not u.startswith(("file:", "data:", "blob:"))]
    return findings, outside


def pdf_page_count(raw: bytes) -> int:
    return len(re.findall(rb"/Type\s*/Page(?![s\w])", raw))


async def run(url: str, pdf: bool) -> int:
    problems = 0
    async with Browser(port=9334) as b:
        findings, outside = await scan(b, url, shots=QA)
        for f in findings:
            print(f)
        problems += len(findings)
        print("requests outside file: and data:", outside or "none")
        problems += len(outside)
        if pdf:
            await b.viewport(1920, 1080)
            await b.goto(url + "?print", settle=3)
            slides = await b.js("document.querySelectorAll('.slide').length")
            out = ROOT / "slides.pdf"
            await b.pdf(out, 20.0, 11.25)
            count = pdf_page_count(out.read_bytes())
            print(f"slides.pdf: {out.stat().st_size // 1024} KB, {count} pages, deck has {slides} slides")
            if count != slides:
                problems += 1
    print("FINDINGS:", problems)
    return problems


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default=(ROOT / "index.html").as_uri())
    ap.add_argument("--pdf", action="store_true")
    a = ap.parse_args()
    sys.exit(1 if asyncio.run(run(a.url, a.pdf)) else 0)
