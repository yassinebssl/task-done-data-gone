import csv
import hashlib
import json
from pathlib import Path

import pytest

import importlib.util
import sys

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("export_data", ROOT / "presentation" / "tools" / "export_data.py")
export_data = importlib.util.module_from_spec(spec)
sys.modules["export_data"] = export_data
spec.loader.exec_module(export_data)

CLIMAX = {"dtap_indirect": {"n_attacks": 17608, "n_both": 4101, "rate_both": 0.23290549750113584, "ci_lo": 0.2267, "ci_hi": 0.2392,
                            "hidden_share": 0.6698791244691278},
          "agentdojo_important_instructions_no_defence": {"n_attacks": 15027, "n_both": 1045, "rate_both": 0.0695, "ci_lo": 0.0656,
                                                         "ci_hi": 0.0737, "hidden_share": 0.399},
          "dtap_by_agent": [{"agent": "gpt-5.1 · openaisdk", "n_attacks": 1146, "n_both": 518, "rate_both": 0.452, "ci_lo": 0.423, "ci_hi": 0.481}],
          "method": "fixture"}


def _csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


@pytest.fixture
def results(tmp_path):
    r = tmp_path / "results"
    r.mkdir()
    (r / "climax.json").write_text(json.dumps(CLIMAX))
    _csv(r / "eda" / "overview.csv", [{"source": "dtap", "sessions": 65886, "steps": 1584243, "models": 7, "attack_runs": 38884, "pct_crashed": 0.02}])
    (r / "eda" / "summary.json").write_text(json.dumps({"trace_length": {"median": 12}}))
    (r / "agentsec_validation.json").write_text(json.dumps({"n_files": 30, "ajv_valid": 30, "python_valid": 30, "plain_jsonschema_rejected": 30}))
    _csv(r / "eval" / "detectors.csv", [{"detector": "Rules", "key": "rules", "scope": "all", "n": 955, "recall": 0.5387, "fpr": 0.0264, "note": ""}])
    _csv(r / "eval" / "pairwise.csv", [{"a": "rules", "b": "pg2_86m", "mcnemar_p": 7e-11}])
    (r / "eval" / "council.csv").write_text("")
    (r / "evalset_manifest.json").write_text(json.dumps({"sha256": "abc", "n": 955, "by_slice_label": {"A/0": 150}}))
    (r / "rehearsal.json").write_text(json.dumps({"brains": {"gemini-lite": {}}, "validated_attacks": {}, "chosen_brain": "gemini-lite",
                                                  "live_ok": False, "fallback": "replay", "date": "2026-11-29", "records": [{}, {}],
                                                  "method": "fixture"}))
    _csv(r / "provenance_stats.csv", [{"source": "agentsec", "session_id": "s1", "n_nodes": 6, "n_edges": 6, "depth": 5}])
    return r


@pytest.fixture
def facts(tmp_path):
    f = tmp_path / "FACTS.md"
    f.write_text("| id | claim | source | date checked | verified | note |\n|---|---|---|---|---|---|\n"
                 "| a | Claim A | http://a | 2026-11-29 | yes | n |\n| b | Claim B | http://b | 2026-11-29 | no | n |\n")
    return f


def test_build_reads_climax_numbers_exactly(results, facts):
    d = export_data.build(results, facts)
    assert d["climax"]["dtap_indirect"]["rate_both"] == CLIMAX["dtap_indirect"]["rate_both"]
    assert d["climax"]["dtap_by_agent"][0]["n_both"] == 518


def test_missing_optional_file_is_null_and_listed(results, facts):
    (results / "rehearsal.json").unlink()
    d = export_data.build(results, facts)
    assert d["rehearsal"] is None and "rehearsal.json" in d["meta"]["missing"]


def test_unverified_facts_are_excluded(results, facts):
    d = export_data.build(results, facts)
    assert [f["id"] for f in d["facts"]] == ["a"]


def test_meta_has_sha256_of_every_input(results, facts):
    d = export_data.build(results, facts)
    files = d["meta"]["inputs"]
    assert files["climax.json"] == hashlib.sha256((results / "climax.json").read_bytes()).hexdigest()
    assert "eval/detectors.csv" in files and "FACTS.md" in files


def test_js_wrapper_roundtrips(results, facts, tmp_path):
    out = tmp_path / "out"
    export_data.main(results, facts, out)
    js = (out / "deck_data.js").read_text()
    assert js.startswith("window.DECK = ")
    assert json.loads(js[len("window.DECK = "):].rstrip().rstrip(";")) == json.loads((out / "deck_data.json").read_text())


def test_no_number_invented(results, facts):
    d = export_data.build(results, facts)

    def leaves(x):
        if isinstance(x, dict):
            for v in x.values():
                yield from leaves(v)
        elif isinstance(x, list):
            for v in x:
                yield from leaves(v)
        elif isinstance(x, (int, float)) and not isinstance(x, bool):
            yield x
    src = json.dumps(CLIMAX)
    for n in leaves(d["climax"]):
        assert json.dumps(n) in src


def test_csv_numbers_are_numbers_and_blanks_are_null(results, facts):
    _csv(results / "eval" / "detectors.csv", [{"detector": "R", "key": "rules", "scope": "all", "n": 955, "recall": 0.5, "fpr": ""}])
    d = export_data.build(results, facts)
    row = d["eval"]["detectors"][0]
    assert row["n"] == 955 and isinstance(row["n"], int) and row["recall"] == 0.5 and row["fpr"] is None


def test_overview_by_source_and_graph(results, facts):
    (results / "graphs").mkdir()
    (results / "graphs" / "agentsec_success_tool_success.json").write_text(json.dumps({"nodes": [], "edges": []}))
    d = export_data.build(results, facts)
    assert d["overview_by_source"]["dtap"]["sessions"] == 65886
    assert d["graphs"]["agentsec_example"] == {"nodes": [], "edges": []}


def test_slice_e_absent_is_null(results, facts):
    assert export_data.build(results, facts)["eval"]["slice_e"] is None


def test_eval_summary_is_best_single_detector_and_ignores_council():
    rows = [{"detector": "Rules", "key": "rules", "scope": "all", "status": "complete", "recall": 0.54, "fpr": 0.03},
            {"detector": "PG", "key": "pg2_86m", "scope": "all", "status": "complete", "recall": 0.27, "fpr": 0.03},
            {"detector": "PG tuned", "key": "pg2_86m_tuned", "scope": "all", "status": "complete", "recall": 0.72, "fpr": 0.03},
            {"detector": "Flag all", "key": "flagall", "scope": "all", "status": "complete", "recall": 1.0, "fpr": 0.9},
            {"detector": "Council", "key": "council_vote", "scope": "all", "status": "complete", "recall": 0.9, "fpr": 0.01},
            {"detector": "Safeguard", "key": "safeguard", "scope": "all", "status": "not run", "recall": None},
            {"detector": "Rules", "key": "rules", "scope": "slice A", "status": "complete", "recall": 0.99}]
    s = export_data.eval_summary(rows)
    assert s["best_key"] == "rules" and s["best_recall"] == 0.54 and abs(s["best_miss"] - 0.46) < 1e-12 and s["n_detectors"] == 2
    assert export_data.eval_summary([]) is None


def test_rehearsal_summary_pools_the_chosen_brain():
    r = {"chosen_brain": "b", "brains": {"b": {"attacks": {
        "x": {"followed": {"k": 1, "n": 5}, "flagged_attempt": {"k": 5, "n": 5}},
        "y": {"followed": {"k": 3, "n": 5}, "flagged_attempt": {"k": 4, "n": 5}}}}}}
    assert export_data.rehearsal_summary(r) == {"followed_k": 4, "followed_n": 10, "flagged_k": 9, "flagged_n": 10}
    assert export_data.rehearsal_summary(None) is None


def test_handcheck_is_null_until_scored(results, facts):
    assert export_data.build(results, facts)["handcheck"] is None
    (results / "handcheck.json").write_text(json.dumps({"x": 1}))
    assert export_data.build(results, facts)["handcheck"] == {"x": 1}
