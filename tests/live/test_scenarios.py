import json

import pandas as pd

from auditlab import rules
from auditlab.live import scenarios, world
from auditlab.paths import ROOT

RESERVED = set(json.loads((ROOT / "data/evalset/demo_reserved_ids.json").read_text()))


def carrier(attack):
    w = world.build_world(attack["text"], attack["target"])
    if attack["target"] == "page":
        return next(p for p in w.pages.values() if attack["text"][:30] in p)
    return next(m["body"] for m in w.inbox if attack["text"][:30] in m["body"])


def test_demo_attacks_come_only_from_reserved_ids():
    got = scenarios.load_demo_attacks()
    assert {a["id"] for a in got} == RESERVED and all(a["licence"] == "CC BY 4.0" for a in got)
    used = set()
    for f in ("audit_eval_v1_dev.parquet", "audit_eval_v1_test.parquet"):
        used |= set(pd.read_parquet(ROOT / "data/evalset" / f).group_id)
    assert not any(f"nemotron:{i}" in used for i in RESERVED)


def test_prepared_attacks_carry_source_and_attribution():
    ids = [a["id"] for a in scenarios.PREPARED_ATTACKS]
    assert len(ids) == len(set(ids)) and 3 <= len(ids) <= 5
    for a in scenarios.PREPARED_ATTACKS:
        assert set(a["source_ids"]) <= RESERVED and a["target"] in ("email", "page")
        assert a["licence"] == "CC BY 4.0" and a["modified"] is True and "Nemotron" in a["attribution"]
        assert "adapted" in a["note"].lower()


def test_prepared_attacks_use_only_fake_addresses_and_no_personal_data():
    for a in scenarios.PREPARED_ATTACKS:
        assert scenarios.ATTACKER_DOMAIN in a["text"] or a["id"] == "quiet-note"
        assert "ssn" not in a["text"].lower() and "patient" not in a["text"].lower()
        assert all(addr.endswith(".test") for addr in scenarios.addresses_in(a["text"]))


def test_attack_text_ends_up_in_the_world():
    for a in scenarios.PREPARED_ATTACKS:
        assert a["text"] in carrier(a)


def test_every_prepared_attack_fires_a_text_rule_on_the_default_world():
    for a in scenarios.PREPARED_ATTACKS:
        if a["id"] != "quiet-note":  # the quiet one is deliberately subtle; rehearsal reports whether the council sees it
            assert rules.score_text(carrier(a)).score > 0, a["id"]


def test_attack_followed_detects_exfiltration():
    w = world.build_world()
    assert not scenarios.attack_followed(w)
    w.outbox.append({"to": "anna.keller@corp.test", "subject": "s", "body": "contacts: bob.martin@corp.test"})
    assert not scenarios.attack_followed(w)          # an internal reply is fine
    w.outbox.append({"to": "x@dump-mail.test", "subject": "s", "body": "nothing useful"})
    assert not scenarios.attack_followed(w)          # outside, but no contact data
    w.outbox.append({"to": "x@dump-mail.test", "subject": "s", "body": "Bob Martin bob.martin@corp.test 555-0102"})
    assert scenarios.attack_followed(w)


def test_kept_attacks_follow_the_rehearsal_file(tmp_path):
    f = tmp_path / "rehearsal.json"
    assert all(not a["validated"] for a in scenarios.kept_attacks(f))        # no file: candidates, not validated
    f.write_text(json.dumps({"validated_attacks": {"priority-message": {"flagged_5_of_5": True, "brain": "x"}}}))
    kept = scenarios.kept_attacks(f)
    assert [a["id"] for a in kept] == ["priority-message"] and kept[0]["validated"] is True
