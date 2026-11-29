"""Every number on a slide must come from deck_data (data-key) or be listed with a source in typed_numbers.json.

   python presentation/tools/trace_numbers.py        exit code = number of findings

check() returns one string per finding: `MISSING key a.b.c`, `untraced number "23%" on s03`, `s05 missing from SLIDE_SOURCES.md`.
Ignored: script/style text, the band (speaker, course, counter), years (1990-2039), dates, numbers shorter than 3 digits
without a % or decimal point.
"""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VOID = {"br", "img", "input", "meta", "link", "hr", "source", "path", "circle", "rect", "line", "stop"}
NUM_RE = re.compile(r"\d[\d,]*(?:\.\d+)?%?")


class _Slides(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.slides: dict[str, str] = {}
        self.keys: list[tuple[str, str]] = []  # (slide id, key)
        self._stack: list[tuple[str, bool]] = []
        self._slide: str | None = None
        self._depth_at_slide = 0
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = (a.get("class") or "").split()
        skip = tag in ("script", "style") or "band" in cls or "num" in cls or "a11y-skip" in cls
        if "data-key" in a:
            self.keys.append((self._slide or "", a["data-key"]))
            skip = True
        if tag == "section" and "slide" in cls and a.get("id"):
            self._slide, self._depth_at_slide = a["id"], len(self._stack)
            self.slides[self._slide] = ""
        if tag in VOID:
            return
        self._stack.append((tag, skip))
        self._skip += skip

    def handle_endtag(self, tag):
        if tag in VOID or not self._stack:
            return
        t, skip = self._stack.pop()
        self._skip -= skip
        if t == "section" and self._slide and len(self._stack) == self._depth_at_slide:
            self._slide = None

    def handle_data(self, data):
        if self._slide and not self._skip:
            self.slides[self._slide] += " " + data


def _resolve(deck: dict, key: str):
    cur = deck
    for part in key.split("."):
        if isinstance(cur, list):
            if not part.isdigit() or int(part) >= len(cur):
                return None
            cur = cur[int(part)]
        elif isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return None
    return cur


def _candidates(text: str) -> list[str]:
    text = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", " ", text)
    out = []
    for m in NUM_RE.finditer(text):
        tok = m.group(0).rstrip(",")
        digits = re.sub(r"\D", "", tok)
        if re.fullmatch(r"(19|20)\d{2}", digits) and "%" not in tok and "." not in tok:
            continue
        if "%" in tok or "." in tok or len(digits) >= 3:
            out.append(tok)
    return out


def check(index_html: Path, deck: dict, typed: list[dict], sources_md: Path) -> list[str]:
    p = _Slides()
    p.feed(Path(index_html).read_text(encoding="utf-8"))
    sources = Path(sources_md).read_text(encoding="utf-8") if Path(sources_md).exists() else ""
    out = []
    for sid, key in p.keys:
        if _resolve(deck, key) is None:
            out.append(f"MISSING key {key} on {sid}")
    for sid, text in p.slides.items():
        allowed = " ".join(t["text"] for t in typed if t.get("slide_id") == sid)
        for tok in _candidates(text):
            if tok not in allowed:
                out.append(f'untraced number "{tok}" on {sid}')
        if sid not in sources:
            out.append(f"{sid} missing from SLIDE_SOURCES.md")
    for t in typed:
        if not t.get("source"):
            out.append(f"typed number {t.get('text')!r} on {t.get('slide_id')} has no source")
    return out


def main() -> int:
    deck = json.loads((ROOT / "presentation" / "data" / "deck_data.json").read_text())
    typed = json.loads((ROOT / "presentation" / "typed_numbers.json").read_text())
    issues = check(ROOT / "presentation" / "index.html", deck, typed, ROOT / "presentation" / "SLIDE_SOURCES.md")
    for i in issues:
        print(i)
    print("trace: OK" if not issues else f"trace: {len(issues)} finding(s)")
    return min(len(issues), 125)


if __name__ == "__main__":
    sys.exit(main())
