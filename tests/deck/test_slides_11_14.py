import json
import re

import pytest

from .gates import ROOT, slide_findings, slide_html

IDS = ["s11", "s12", "s13", "s14"]


def test_gates_clean_for_slides_11_14():
    issues, lint = slide_findings(IDS)
    assert issues == [] and lint == []


def test_every_slide_is_covered_in_sources_md():
    issues, _ = slide_findings([f"s{n:02d}" for n in range(1, 15)])
    assert issues == []


def test_preprint_is_labelled_on_the_limits_slide():
    body = slide_html("s13")[1]
    assert re.search(r"preprint", body, re.I)


def test_replay_panel_is_hidden_until_f_and_names_replay():
    body = slide_html("s12")[1]
    assert 'class="fb replay-panel"' in body and "REPLAY" in body


def test_licences_and_attribution_on_the_last_slide():
    body = slide_html("s14")[1]
    for needle in ("CC BY 4.0", "Apache-2.0", "MIT", "Nemotron", "adapted"):
        assert needle in body


def test_best_miss_in_deck_data_matches_detectors_csv():
    d = json.loads((ROOT / "presentation" / "data" / "deck_data.json").read_text())
    rows = [r for r in d["eval"]["detectors"] if r["scope"] == "all" and r["status"] == "complete"]
    best = max(r["recall"] for r in rows if not r["key"].startswith(("council", "vote")) and not r["key"].endswith("_tuned") and r["fpr"] <= 0.05)
    assert abs(d["eval"]["summary"]["best_miss"] - (1 - best)) < 1e-12
