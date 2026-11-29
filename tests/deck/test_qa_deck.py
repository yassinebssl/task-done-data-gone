"""Task 8: the QA gate must catch the faults it claims to catch, on tiny fixture decks, and the PDF must have one page per slide."""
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
pytestmark = pytest.mark.skipif(Browser is None or not shutil.which("brave-browser"), reason="Brave or websockets missing")

spec = importlib.util.spec_from_file_location("qa_deck", TOOLS / "qa_deck.py")
qa = importlib.util.module_from_spec(spec)
sys.modules["qa_deck"] = qa
spec.loader.exec_module(qa)

PAGE = """<!doctype html><meta charset=utf-8><style>
body{margin:0} #stage{position:absolute;left:0;top:0;width:1920px;height:1080px;transform-origin:0 0}
.slide{position:absolute;inset:0;display:none;overflow:visible} .slide.on{display:block} p{margin:0;font-size:28px}
</style><div id=stage>%s</div><script>
const s=[...document.querySelectorAll('.slide')];
function fit(){const k=Math.min(innerWidth/1920,innerHeight/1080);document.getElementById('stage').style.transform='scale('+k+')'}
addEventListener('resize',fit);fit();
window.deck={state:{i:0,n:s.length},go(k){s.forEach((e,i)=>e.classList.toggle('on',i===k));this.state.i=k}};window.deck.go(0);
</script>%s"""


def write(tmp_path, slides, extra=""):
    f = tmp_path / "deck.html"
    f.write_text(PAGE % (slides, extra), encoding="utf-8")
    return f.as_uri()


async def findings(url, port):
    async with Browser(port=port) as b:
        return await qa.scan(b, url, sizes=((1920, 1080),))


async def test_qa_passes_a_clean_deck(tmp_path):
    f, outside = await findings(write(tmp_path, '<section class=slide><p>Plain readable line</p></section>'), 9361)
    assert f == [] and outside == []


async def test_qa_detects_overflow_and_tiny_text(tmp_path):
    slides = ('<section class=slide><p style="font-size:12px">tiny words</p>'
              '<p style="position:absolute;left:1800px;top:100px;width:400px">sticks out of the sheet</p></section>')
    f, _ = await findings(write(tmp_path, slides), 9362)
    kinds = " | ".join(f)
    assert "tiny:" in kinds and "tiny words" in kinds
    assert "overflow:" in kinds


async def test_qa_detects_tiny_text_inside_scaled_svg(tmp_path):
    svg = '<svg viewBox="0 0 400 100" width="400" height="100"><text x="5" y="50" font-size="10">axis label</text></svg>'
    f, _ = await findings(write(tmp_path, f'<section class=slide>{svg}</section>'), 9363)
    assert any("tiny:" in x and "axis label" in x for x in f)


async def test_qa_detects_network_request(tmp_path):
    f, outside = await findings(write(tmp_path, '<section class=slide><p>hello</p></section>',
                                      '<script src="http://example.invalid/x.js"></script>'), 9364)
    assert any("example.invalid" in u for u in outside)


async def test_qa_detects_missing_marker_and_clipped_text(tmp_path):
    slides = ('<section class=slide><p class=missing>MISSING</p>'
              '<p style="width:100px;overflow:hidden;white-space:nowrap">a very long line that gets cut off</p></section>')
    f, _ = await findings(write(tmp_path, slides), 9365)
    kinds = " | ".join(f)
    assert "missing:" in kinds and "clipped:" in kinds


async def test_qa_reports_script_errors(tmp_path):
    f, _ = await findings(write(tmp_path, '<section class=slide><p>hi</p></section>', '<script>setTimeout(() => { throw new Error("boom") }, 100)</script>'), 9366)
    assert any("boom" in x for x in f)


def test_pdf_page_count_counts_pages_not_the_pages_node():
    raw = b"<</Type /Pages /Count 2>> <</Type /Page /Parent 1>> <</Type/Page/Parent 1>> <</Type /Pagesx>>"
    assert qa.pdf_page_count(raw) == 2


async def test_pdf_page_count_equals_slide_count_on_the_real_deck(tmp_path):
    async with Browser(port=9367) as b:
        await b.viewport(1920, 1080)
        await b.goto((ROOT / "presentation" / "index.html").as_uri() + "?print", settle=3.0)
        slides = await b.js("document.querySelectorAll('.slide').length")
        out = tmp_path / "t.pdf"
        await b.pdf(out, 20.0, 11.25)
    assert qa.pdf_page_count(out.read_bytes()) == slides == 14
