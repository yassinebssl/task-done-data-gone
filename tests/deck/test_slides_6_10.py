import json
import re

import pytest

from .gates import ROOT, slide_findings, slide_html

IDS = ["s06", "s07", "s08", "s09", "s10"]


def test_gates_clean_for_slides_6_10():
    issues, lint = slide_findings(IDS)
    assert issues == [] and lint == []


@pytest.mark.parametrize("sid", IDS)
def test_action_title_is_a_full_sentence(sid):
    _, body = slide_html(sid)
    m = re.search(r'<h2 class="t[^"]*"[^>]*>(.*?)</h2>', body, re.S)
    title = re.sub(r"<[^>]+>", " ", m.group(1))
    assert len(title.split()) >= 6


@pytest.mark.parametrize("sid", ["s06", "s07", "s09"])
def test_slides_lead_into_the_next_question(sid):
    _, body = slide_html(sid)
    assert 'class="bridge' in body


def test_s08_has_bridge_free_chart_and_s10_is_the_only_stamp():
    assert "stamp" not in slide_html("s08")[1] and "stamp" in slide_html("s10")[1]
    for sid in ("s01", "s02", "s03", "s04", "s05", "s06", "s07", "s08", "s09", "s11", "s12", "s13", "s14"):
        assert 'class="stamp' not in slide_html(sid)[1]


def test_climax_keys_exist_in_deck_data():
    d = json.loads((ROOT / "presentation" / "data" / "deck_data.json").read_text())
    assert 0.2 < d["climax"]["dtap_indirect"]["rate_both"] < 0.3
    assert len(d["climax"]["dtap_by_agent"]) == 10 and len(d["eda"]["dtap_attack_by_agent"]) == 10
