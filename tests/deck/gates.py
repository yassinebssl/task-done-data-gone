"""Shared helpers: run the number-trace and text-lint gates on a subset of slides of the real deck."""
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT / "presentation" / "tools"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


trace_numbers, lint_text = _load("trace_numbers"), _load("lint_text")
INDEX = ROOT / "presentation" / "index.html"


def slide_findings(ids):
    """(trace findings, lint findings) restricted to the given slide ids."""
    deck = json.loads((ROOT / "presentation" / "data" / "deck_data.json").read_text())
    typed = json.loads((ROOT / "presentation" / "typed_numbers.json").read_text())
    issues = [i for i in trace_numbers.check(INDEX, deck, typed, ROOT / "presentation" / "SLIDE_SOURCES.md")
              if any(i.endswith(f" {s}") or f"{s} " in i for s in ids)]
    p = trace_numbers._Slides()
    p.feed(INDEX.read_text(encoding="utf-8"))
    lint = []
    for sid in ids:
        lint += [{**f, "slide": sid} for f in lint_text.lint(p.slides.get(sid, "").replace("  ", " "), "slide.txt")]
    return issues, lint


def slide_html(sid):
    import re
    m = re.search(r'<section class="slide" id="%s"([^>]*)>(.*?)</section>' % sid, INDEX.read_text(encoding="utf-8"), re.S)
    return m.group(1), m.group(2)
