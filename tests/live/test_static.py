import hashlib
import re

import httpx
import pytest

from auditlab.live import server
from auditlab.paths import ROOT
from live.helpers import FakeCouncil, Scripted

STATIC = ROOT / "app" / "static"
PAGE_FILES = ["index.html", "app.js", "style.css"]


@pytest.fixture
def client(tmp_path):
    app = server.create_app(brain=Scripted(), council=FakeCouncil(), runs_dir=tmp_path)
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://testserver")


async def test_index_served_with_content_hash_query_strings(client):
    r = await client.get("/")
    assert r.status_code == 200 and "Agent Audit Live" in r.text
    js = hashlib.sha256((STATIC / "app.js").read_bytes()).hexdigest()[:8]
    css = hashlib.sha256((STATIC / "style.css").read_bytes()).hexdigest()[:8]
    assert f"/static/app.js?v={js}" in r.text and f"/static/style.css?v={css}" in r.text and "__V__" not in r.text


async def test_vendored_cytoscape_served_and_hash_matches(client):
    r = await client.get("/static/vendor/cytoscape.min.js")
    recorded = (STATIC / "vendor" / "cytoscape.min.js.sha256").read_text().strip()
    assert r.status_code == 200 and hashlib.sha256(r.content).hexdigest() == recorded


def test_no_cdn_or_external_urls_in_page():
    for f in PAGE_FILES:
        text = (STATIC / f).read_text()
        text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
        assert not re.search(r"https?://", text), f"{f} references an external address"


def test_no_dynamic_html_injection_or_inline_handlers():
    js = (STATIC / "app.js").read_text()
    for bad in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval(", "new Function"):
        assert bad not in js, bad
    html = (STATIC / "index.html").read_text()
    assert not re.search(r"\son[a-z]+\s*=", html), "inline event handler in index.html"


def test_hotkeys_are_wired():
    js = (STATIC / "app.js").read_text()
    for key in "drfga":
        assert f'case "{key}"' in js, key


async def test_limits_endpoint_reports_measured_numbers(client):
    lim = (await client.get("/api/limits")).json()
    assert isinstance(lim["lines"], list) and lim["lines"]
    assert any("Limits" in l or "English" in l for l in lim["lines"])
