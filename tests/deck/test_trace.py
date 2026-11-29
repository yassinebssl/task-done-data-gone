import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("trace_numbers", ROOT / "presentation" / "tools" / "trace_numbers.py")
tn = importlib.util.module_from_spec(spec)
sys.modules["trace_numbers"] = tn
spec.loader.exec_module(tn)

DECK = {"climax": {"dtap": {"rate_both": 0.233}, "rows": [{"n": 4101}]}}


def page(tmp_path, body):
    p = tmp_path / "index.html"
    p.write_text(f"<html><body>{body}<script>var x = 12345;</script></body></html>")
    s = tmp_path / "SLIDE_SOURCES.md"
    s.write_text("| s01 | text | source |\n")
    return p, s


def test_typed_number_without_entry_fails(tmp_path):
    p, s = page(tmp_path, '<section class="slide" id="s01"><p>23% of runs failed</p></section>')
    out = tn.check(p, DECK, [], s)
    assert any("23%" in o for o in out)


def test_typed_number_with_entry_passes(tmp_path):
    p, s = page(tmp_path, '<section class="slide" id="s01"><p>23% of runs failed</p></section>')
    assert tn.check(p, DECK, [{"slide_id": "s01", "text": "23%", "source": "results/x"}], s) == []


def test_data_key_resolves_and_is_exempt(tmp_path):
    p, s = page(tmp_path, '<section class="slide" id="s01"><p><span data-key="climax.dtap.rate_both">23.3%</span> and '
                          '<span data-key="climax.rows.0.n">4,101</span></p></section>')
    assert tn.check(p, DECK, [], s) == []


def test_unresolved_data_key_is_reported(tmp_path):
    p, s = page(tmp_path, '<section class="slide" id="s01"><p data-key="climax.nope">1</p></section>')
    assert any("MISSING key climax.nope" in o for o in tn.check(p, DECK, [], s))


def test_slide_missing_from_sources_md_fails(tmp_path):
    p, s = page(tmp_path, '<section class="slide" id="s02"><p>No numbers.</p></section>')
    assert any("s02" in o and "SLIDE_SOURCES" in o for o in tn.check(p, DECK, [], s))


def test_script_digits_band_and_years_are_ignored(tmp_path):
    p, s = page(tmp_path, '<section class="slide" id="s01"><p>Seminar, November 2026, CVE-2025-32711 on 2025-06-11.</p>'
                          '<div class="band"><span class="num">01 / 14</span></div></section>')
    out = tn.check(p, DECK, [{"slide_id": "s01", "text": "CVE-2025-32711", "source": "docs/FACTS.md"}], s)
    assert out == []
