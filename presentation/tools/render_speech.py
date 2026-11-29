"""Render speech/templates/*.tmpl.md into speech/*.md, filling {{key|fmt}} from presentation/data/deck_data.json.

  .venv/bin/python presentation/tools/render_speech.py

Same placeholder rules as the slide notes: formats pct:N, int, num:N, raw. A key that does not resolve is written as
MISSING(key) so the speech test fails loudly; no number is ever typed in place of a missing one.
Re-run it whenever deck_data.json changes (for example after the judge run finishes).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLACEHOLDER = re.compile(r"\{\{\s*([\w.\-]+)\s*(?:\|\s*([\w:]+))?\s*\}\}")


def resolve(deck, key: str):
    cur = deck
    for part in key.split("."):
        if cur is None:
            return None
        try:
            cur = cur[int(part)] if isinstance(cur, list) else cur[part]
        except (KeyError, IndexError, ValueError, TypeError):
            return None
    return cur


def fmt_value(v, fmt: str | None) -> str:
    kind, _, arg = (fmt or "raw").partition(":")
    if kind == "pct":
        return f"{v * 100:.{int(arg or 1)}f}%"
    if kind == "int":
        return f"{round(v):,}"
    if kind == "num":
        return f"{float(v):.{int(arg or 2)}f}"
    return str(v)


def fill(text: str, deck: dict) -> str:
    def one(m):
        v = resolve(deck, m.group(1))
        if v is None or (isinstance(v, float) and v != v):
            return f"MISSING({m.group(1)})"
        return fmt_value(v, m.group(2))
    return PLACEHOLDER.sub(one, text)


def render_all(root: Path = ROOT) -> dict[str, str]:
    deck = json.loads((root / "presentation" / "data" / "deck_data.json").read_text(encoding="utf-8"))
    out = {}
    for t in sorted((root / "speech" / "templates").glob("*.tmpl.md")):
        out[t.name.replace(".tmpl.md", ".md")] = fill(t.read_text(encoding="utf-8"), deck)
    return out


def main() -> int:
    rendered = render_all()
    for name, text in rendered.items():
        (ROOT / "speech" / name).write_text(text, encoding="utf-8")
        print("wrote speech/" + name, "MISSING" if "MISSING(" in text else "ok")
    return 1 if any("MISSING(" in t for t in rendered.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
