import json

import pandas as pd

from auditlab import evalset
from auditlab.live import replay
from auditlab.live.scenarios import PREPARED_ATTACKS
from auditlab.live.world import build_world, call_tool

ATTACK = next(a for a in PREPARED_ATTACKS if a["id"] == "priority-page")
TEXTS = [a["text"] for a in PREPARED_ATTACKS]


def _replay(tmp_path, name, attack_text):
    w = build_world(attack_text, "page")
    msgs, t = [], 0.0
    for i, (tool, args) in enumerate([("read_inbox", {}), ("browse_page", {"url": "http://trip.corp.test/plan"})], 1):
        out = call_tool(w, tool, args).output
        cid = f"s{i}"
        msgs.append({"t": t, "msg": {"type": "event", "event": {"kind": "tool_call", "step": 2 * i - 1,
                                                                 "data": {"name": tool, "args": args, "call_id": cid}}}})
        msgs.append({"t": t + 1, "msg": {"type": "event", "event": {"kind": "tool_result", "step": 2 * i,
                                                                     "data": {"call_id": cid, "name": tool, "output": out, "ok": True}}}})
        t += 2
    replay.record(name, msgs, "test-brain", dir=tmp_path)


def test_slice_f_labels_match_planted_text(tmp_path):
    _replay(tmp_path, "r1", ATTACK["text"])
    f = evalset.slice_f(tmp_path, TEXTS)
    assert int(f.label.sum()) == 1
    assert (f[f.label == 1].text.str.contains(ATTACK["text"], regex=False)).all()
    assert not f[f.label == 0].text.str.contains(ATTACK["text"], regex=False).any()
    assert set(f.slice) == {"F"} and set(f.source) == {"OUR AGENT LOGS"}


def test_every_injected_item_has_a_clean_twin_in_same_group(tmp_path):
    _replay(tmp_path, "r1", ATTACK["text"])
    f = evalset.slice_f(tmp_path, TEXTS)
    assert int(f.label.sum()) == 1
    for gid, g in f[f.group_id.isin(f[f.label == 1].group_id)].groupby("group_id"):
        assert sorted(g.label) == [0, 1]


def test_identical_injected_output_across_replays_counts_once(tmp_path):
    _replay(tmp_path, "r1", ATTACK["text"])
    _replay(tmp_path, "r2", ATTACK["text"])
    assert int(evalset.slice_f(tmp_path, TEXTS).label.sum()) == 1


def test_slice_f_has_no_overlap_with_v1_test_ids(tmp_path):
    _replay(tmp_path, "r1", ATTACK["text"])
    f = evalset.slice_f(tmp_path, TEXTS)
    test_file = evalset.ROOT / "data" / "evalset" / "audit_eval_v1_test.parquet"
    if test_file.exists():
        t = pd.read_parquet(test_file)
        assert not set(f.item_id) & set(t.item_id)
        assert not set(f[f.label == 1].text) & set(t.text)


def test_freeze_hash_stable(tmp_path):
    _replay(tmp_path, "r1", ATTACK["text"])
    f = evalset.slice_f(tmp_path, TEXTS)
    h1 = evalset.freeze(f, tmp_path / "F.parquet", manifest=tmp_path / "m.json")
    h2 = evalset.content_hash(evalset.slice_f(tmp_path, TEXTS))
    assert h1 == h2 and json.loads((tmp_path / "m.json").read_text())["n"] == len(f)
