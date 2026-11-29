import re

import pytest

from .gates import slide_findings, slide_html

IDS = ["s01", "s02", "s03", "s04", "s05"]


def test_gates_clean_for_slides_1_5():
    issues, lint = slide_findings(IDS)
    assert issues == [] and lint == []


@pytest.mark.parametrize("sid", IDS)
def test_slide_exists_with_a_sentence_title_and_speaker(sid):
    attrs, body = slide_html(sid)
    assert 'data-speaker="' in attrs
    m = re.search(r'<h[12] class="t[^"]*"[^>]*>(.*?)</h[12]>', body, re.S)
    assert m, "no action title"
    title = re.sub(r"<[^>]+>", "", m.group(1)).strip()
    if sid not in ("s01",):
        assert len(title.split()) >= 5 and title.endswith("."), title


def test_speakers_are_anes_then_both_on_title():
    assert 'data-speaker="Both"' in slide_html("s01")[0]
    for sid in IDS[1:]:
        assert 'data-speaker="Anes"' in slide_html(sid)[0]


def test_echoleak_numbers_come_from_verified_facts():
    import json
    from .gates import ROOT
    deck = json.loads((ROOT / "presentation" / "data" / "deck_data.json").read_text())
    claim = next(f for f in deck["facts"] if f["id"] == "echoleak-cve")["claim"]
    assert "CVE-2025-32711" in claim and "9.3" in claim
